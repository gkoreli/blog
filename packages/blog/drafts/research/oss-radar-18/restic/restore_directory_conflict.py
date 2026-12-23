"""Compare restic overwrite policies in a disposable local repository."""

from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile


SNAPSHOT_TIME = 1704067200
DESTINATION_TIME = 1706745600
SNAPSHOT_BYTES = 'saved in snapshot\n'
DESTINATION_BYTES = 'present only at destination\n'


def observe(binary, root):
    password = root / 'password'
    password.write_text('disposable repository password\n')
    restic = [str(binary), '--repo', str(root / 'repository'),
              '--password-file', str(password), '--no-cache']

    def run(*arguments, check=True):
        return subprocess.run([*restic, *arguments], cwd=root,
                              capture_output=True, text=True, check=check, timeout=60)

    run('init')
    snapshots = {}
    for label, is_directory in (('tree', True), ('plain', False)):
        path = root / label / 'notes'
        if is_directory:
            path.mkdir(parents=True)
            (path / 'child.txt').write_text(SNAPSHOT_BYTES)
        else:
            path.parent.mkdir()
            path.write_text(SNAPSHOT_BYTES)
        os.utime(path, (SNAPSHOT_TIME, SNAPSHOT_TIME))
        messages = run('backup', '--json', label).stdout.splitlines()
        summary = next(item for item in map(json.loads, messages) if item['message_type'] == 'summary')
        snapshots[label] = summary['snapshot_id']
        listing = run('ls', '--json', snapshots[label]).stdout.splitlines()
        entry = next(item for item in map(json.loads, listing) if item.get('path') == f'/{label}/notes')
        assert datetime.fromisoformat(entry['mtime']).timestamp() == SNAPSHOT_TIME

    cases = (
        ('directory_never', 'tree', 'never', True, False),
        ('directory_if_newer', 'tree', 'if-newer', True, False),
        ('directory_never_dry_run', 'tree', 'never', True, True),
        ('regular_file_never', 'plain', 'never', True, False),
        ('regular_file_if_newer', 'plain', 'if-newer', True, False),
        ('regular_file_always', 'plain', 'always', True, False),
        ('empty_target_never', 'tree', 'never', False, False),
    )
    observations = {}
    for name, snapshot, policy, existing, dry_run in cases:
        target = root / name
        target.mkdir()
        path = target / 'notes'
        if existing:
            path.write_text(DESTINATION_BYTES)
            os.utime(path, (DESTINATION_TIME, DESTINATION_TIME))
            assert path.stat().st_mtime == DESTINATION_TIME
        arguments = ('--dry-run',) if dry_run else ('--verify',)
        restored = run('restore', f'{snapshots[snapshot]}:/{snapshot}',
                       '--target', str(target), '--overwrite', policy,
                       '--verbose=2', *arguments, check=False)
        output = restored.stdout + '\n' + restored.stderr
        if path.is_dir():
            after = {'type': 'directory'}
            child = path / 'child.txt'
            if child.is_file():
                after['child_contents'] = child.read_text()
        elif path.is_file():
            after = {'type': 'regular_file', 'contents': path.read_text()}
        else:
            after = {'type': 'missing'}
        verified = re.search(r'finished verifying (\d+) files', output)
        observations[name] = {
            'snapshot_entry': 'directory' if snapshot == 'tree' else 'regular_file',
            'overwrite': policy, 'existing_file': existing, 'dry_run': dry_run,
            'exit_status': restored.returncode, 'destination_after': after,
            'verified_files': int(verified.group(1)) if verified else None,
            'reported_not_a_directory': 'not a directory' in output.lower(),
        }

    return {
        'restic': run('version').stdout.strip(),
        'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
        'system': platform.system(), 'architecture': platform.machine(),
        'snapshot_mtime': SNAPSHOT_TIME, 'existing_file_mtime': DESTINATION_TIME,
        'cases': observations,
    }


if __name__ == '__main__':
    binary = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix='restic-directory-conflict-') as temp:
        print(json.dumps(observe(binary, Path(temp)), indent=2))
