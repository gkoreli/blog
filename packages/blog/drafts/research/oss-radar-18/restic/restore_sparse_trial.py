"""Check sparse restores over readable, write-only, and empty destinations."""

from hashlib import file_digest
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile


FILE_NAME = 'sample.bin'
ZERO_PREFIX_SIZE = 256 * 1024
SNAPSHOT_BYTES = bytes(ZERO_PREFIX_SIZE) + b'snapshot-payload' * 12
OLD_BYTES = b'x' * len(SNAPSHOT_BYTES)


def observe(binary, root):
    password = root / 'password'
    password.write_text('disposable repository password\n')
    args = [str(binary), '--repo', str(root / 'repository'),
            '--password-file', str(password), '--no-cache']

    def run(*command, check=True):
        return subprocess.run([*args, *command], cwd=root, capture_output=True,
                              check=check, timeout=60)

    source = root / 'source'
    source.mkdir()
    source_file = source / FILE_NAME
    source_file.write_bytes(SNAPSHOT_BYTES)
    source_file.chmod(0o640)
    os.utime(source_file, (1704067200, 1704067200))
    run('init')
    messages = run('backup', '--json', 'source').stdout.splitlines()
    snapshot = next(item['snapshot_id'] for item in map(json.loads, messages)
                    if item['message_type'] == 'summary')

    cases = (
        ('sparse_write_only', 0o200, True, False),
        ('sparse_write_only_verified', 0o200, True, True),
        ('dense_write_only_verified', 0o200, False, True),
        ('sparse_readable_verified', 0o600, True, True),
        ('sparse_empty_verified', None, True, True),
    )
    observations = {}
    for name, mode, sparse, verify in cases:
        target = root / name
        target.mkdir()
        existing = target / FILE_NAME
        could_read_before = None
        if mode is not None:
            existing.write_bytes(OLD_BYTES)
            os.utime(existing, (1706745600, 1706745600))
            existing.chmod(mode)
            try:
                existing.read_bytes()
            except PermissionError:
                could_read_before = False
            else:
                could_read_before = True
        options = []
        if sparse:
            options.append('--sparse')
        if verify:
            options.append('--verify')
        result = run('restore', f'{snapshot}:/source', '--target', str(target),
                     '--overwrite', 'always', *options, check=False)
        output = (result.stdout + result.stderr).decode('utf-8', errors='replace')
        verified = re.search(r'finished verifying (\d+) files', output)
        mismatch = re.search(r'Unexpected content in .+?, starting at offset (\d+)', output)
        actual = existing.read_bytes()
        prefix = actual[:ZERO_PREFIX_SIZE]
        observations[name] = {
            'mode_before': f'{mode:04o}' if mode is not None else None,
            'could_read_before': could_read_before,
            'sparse': sparse, 'verify': verify, 'exit_status': result.returncode,
            'size_after': len(actual), 'zero_prefix_bytes': prefix.count(0),
            'prefix_equals_old': prefix == OLD_BYTES[:ZERO_PREFIX_SIZE],
            'payload_matches': actual[ZERO_PREFIX_SIZE:] == SNAPSHOT_BYTES[ZERO_PREFIX_SIZE:],
            'all_bytes_match': actual == SNAPSHOT_BYTES,
            'completed_verification': int(verified.group(1)) if verified else None,
            'verification_mismatch_offset': int(mismatch.group(1)) if mismatch else None,
        }

    with binary.open('rb') as artifact:
        digest = file_digest(artifact, 'sha256').hexdigest()
    return {
        'restic': run('version').stdout.decode().strip(),
        'system': platform.system(), 'architecture': platform.machine(),
        'binary_sha256': digest,
        'snapshot_size': len(SNAPSHOT_BYTES), 'snapshot_zero_prefix_size': ZERO_PREFIX_SIZE,
        'repository_bytes_match': run('dump', snapshot, f'/source/{FILE_NAME}').stdout == SNAPSHOT_BYTES,
        'cases': observations,
    }


if __name__ == '__main__':
    binary = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix='restic-sparse-') as temp:
        print(json.dumps(observe(binary, Path(temp)), indent=2))
