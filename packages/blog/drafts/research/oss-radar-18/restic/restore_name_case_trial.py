"""Compare restic restore and delete decisions on differently cased names."""

from hashlib import file_digest
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile


BACKUP_NAME = 'Inventory.txt'
ALIAS_NAME = 'inventory.txt'
BACKUP_BYTES = 'snapshot contents\n'
LOCAL_BYTES = 'separate contents\n'
FIXTURE_MTIME = 1704067200


def observe(binary, root):
    password = root / 'password'
    password.write_text('disposable repository password\n')
    args = [str(binary), '--repo', str(root / 'repository'),
            '--password-file', str(password), '--no-cache']

    def run(*command, check=True):
        return subprocess.run([*args, *command], cwd=root, capture_output=True,
                              text=True, check=check, timeout=60)

    source = root / 'source'
    source.mkdir()
    source_file = source / BACKUP_NAME
    source_file.write_text(BACKUP_BYTES)
    os.utime(source_file, (FIXTURE_MTIME, FIXTURE_MTIME))
    alias = source / ALIAS_NAME
    shared_inode = alias.exists() and alias.samefile(source_file)

    run('init')
    messages = run('backup', '--json', 'source').stdout.splitlines()
    snapshot = next(item['snapshot_id'] for item in map(json.loads, messages)
                    if item['message_type'] == 'summary')
    cases = (
        ('alias_delete', ALIAS_NAME, BACKUP_BYTES, FIXTURE_MTIME, True, False, 'if-changed'),
        ('exact_spelling_delete', BACKUP_NAME, BACKUP_BYTES, FIXTURE_MTIME, True, False, 'if-changed'),
        ('alias_without_delete', ALIAS_NAME, BACKUP_BYTES, FIXTURE_MTIME, False, False, 'if-changed'),
        ('alias_changed_contents_delete', ALIAS_NAME, LOCAL_BYTES, FIXTURE_MTIME + 60, True, False, 'if-changed'),
        ('alias_delete_dry_run', ALIAS_NAME, BACKUP_BYTES, FIXTURE_MTIME, True, True, 'if-changed'),
        ('empty_target_delete', None, None, None, True, False, 'if-changed'),
        ('alias_default_overwrite_delete', ALIAS_NAME, BACKUP_BYTES, FIXTURE_MTIME + 60, True, False, None),
    )
    observations = {}
    for name, filename, contents, mtime, delete, dry_run, overwrite in cases:
        target = root / name
        target.mkdir()
        if filename is not None:
            existing = target / filename
            existing.write_text(contents)
            os.utime(existing, (mtime, mtime))
        options = ['--dry-run'] if dry_run else ['--verify']
        if delete:
            options.append('--delete')
        if overwrite:
            options.extend(('--overwrite', overwrite))
        restored = run('restore', f'{snapshot}:/source', '--target', str(target),
                       '--verbose=2', *options, check=False)
        output = restored.stdout + '\n' + restored.stderr
        verified = re.search(r'finished verifying (\d+) files', output)
        observations[name] = {
            'destination_before': filename, 'contents_before': contents, 'mtime_before': mtime,
            'overwrite_argument': overwrite, 'delete': delete, 'dry_run': dry_run,
            'exit_status': restored.returncode,
            'destination_after': {entry.name: entry.read_text() for entry in sorted(target.iterdir())},
            'verified_files': int(verified.group(1)) if verified else None,
            'reported_unchanged_snapshot_file': f'unchanged /{BACKUP_NAME}' in output,
            'reported_deleting_alias': bool(re.search(r'(?m)^deleted .+/inventory[.]txt\b', output)),
            'reported_missing_file': 'no such file or directory' in output,
        }

    dumped = run('dump', snapshot, f'/source/{BACKUP_NAME}').stdout
    with binary.open('rb') as artifact:
        digest = file_digest(artifact, 'sha256').hexdigest()
    return {
        'restic': run('version').stdout.strip(),
        'binary_sha256': digest,
        'system': platform.system(), 'architecture': platform.machine(),
        'case_variants_share_inode': shared_inode,
        'snapshot_name': BACKUP_NAME, 'snapshot_mtime': FIXTURE_MTIME,
        'snapshot_contents_after_all_restores': dumped,
        'cases': observations,
    }


if __name__ == '__main__':
    binary = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix='restic-name-case-') as temp:
        print(json.dumps(observe(binary, Path(temp)), indent=2))
