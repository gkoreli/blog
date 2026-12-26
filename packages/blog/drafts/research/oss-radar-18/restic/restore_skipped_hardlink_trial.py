"""Compare restored hard links when the overwrite policy skips one path."""

from hashlib import file_digest
import json
import os
from pathlib import Path
import platform
import re
import stat
import subprocess
import sys
import tempfile


SNAPSHOT_CONTENTS = 'stored in snapshot\n'
LOCAL_CONTENTS = 'saved only locally\n'
SNAPSHOT_TIME = 1704067200
LOCAL_TIME = 1706745600
NAMES = ('alpha.txt', 'beta.txt')


def write_sample(path, contents, mtime, mode):
    path.write_text(contents)
    path.chmod(mode)
    os.utime(path, (mtime, mtime))


def read_sample(path):
    info = path.stat()
    return {
        'contents': path.read_text(),
        'mode': f'{stat.S_IMODE(info.st_mode):04o}',
        'mtime': int(info.st_mtime),
    }


def observe(binary, root):
    password = root / 'password'
    password.write_text('disposable repository password\n')
    args = [str(binary), '--repo', str(root / 'repository'),
            '--password-file', str(password), '--no-cache']

    def run(*command, check=True):
        return subprocess.run([*args, *command], cwd=root, capture_output=True,
                              text=True, check=check, timeout=60)

    run('init')
    snapshots = {}
    for label in ('linked', 'independent'):
        source = root / label
        source.mkdir()
        first, second = (source / name for name in NAMES)
        write_sample(first, SNAPSHOT_CONTENTS, SNAPSHOT_TIME, 0o640)
        if label == 'linked':
            os.link(first, second)
        else:
            write_sample(second, SNAPSHOT_CONTENTS, SNAPSHOT_TIME, 0o640)
        messages = run('backup', '--json', label).stdout.splitlines()
        snapshots[label] = next(item['snapshot_id'] for item in map(json.loads, messages)
                                if item['message_type'] == 'summary')

    cases = (
        ('linked_never_first_exists', 'linked', 'never', NAMES[0]),
        ('linked_if_newer_first_exists', 'linked', 'if-newer', NAMES[0]),
        ('linked_always_first_exists', 'linked', 'always', NAMES[0]),
        ('independent_never_first_exists', 'independent', 'never', NAMES[0]),
        ('linked_never_second_exists', 'linked', 'never', NAMES[1]),
        ('linked_never_empty', 'linked', 'never', None),
    )
    observations = {}
    for label, source, policy, seed in cases:
        target = root / label
        target.mkdir()
        before = {}
        if seed is not None:
            write_sample(target / seed, LOCAL_CONTENTS, LOCAL_TIME, 0o600)
            before[seed] = read_sample(target / seed)
        result = run('restore', f'{snapshots[source]}:/{source}', '--target', str(target),
                     '--overwrite', policy, '--verify', check=False)
        verified = re.search(r'finished verifying (\d+) files', result.stdout + result.stderr)
        after = {name: read_sample(target / name) for name in NAMES if (target / name).is_file()}
        linked_after = len(after) == 2 and (target / NAMES[0]).samefile(target / NAMES[1])
        observations[label] = {
            'snapshot': source, 'overwrite': policy, 'before': before, 'after': after,
            'paths_share_inode': linked_after, 'exit_status': result.returncode,
            'verified_files': int(verified.group(1)) if verified else None,
        }

    snapshot_contents = {
        name: run('dump', snapshots['linked'], f'/linked/{name}').stdout for name in NAMES
    }
    with binary.open('rb') as executable:
        digest = file_digest(executable, 'sha256').hexdigest()
    return {
        'restic': run('version').stdout.strip(),
        'binary_sha256': digest,
        'system': platform.system(), 'architecture': platform.machine(),
        'snapshot_contents_after_all_restores': snapshot_contents,
        'cases': observations,
    }


if __name__ == '__main__':
    binary = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix='restic-skipped-hardlink-') as temp:
        print(json.dumps(observe(binary, Path(temp)), indent=2))
