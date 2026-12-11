"""Compare cache restoration after a generator rewrites its own source.

Run with: python3 -B mise_source_rewrite_trial.py OLD_MISE NEW_MISE FRESH_DIRECTORY
"""

import json
import os
from pathlib import Path
import platform
import sys

from mtime_inputs_trial import CACHE_RESTORE, FIRST, SECOND, STAMP, identify, run


def trial(mise, root, *, content_freshness, source_changes):
    project = root / 'project'
    source = project / 'src/input.txt'
    result = project / 'dist/result.txt'
    source.parent.mkdir(parents=True)
    result.parent.mkdir()
    command = 'cat src/input.txt > dist/result.txt && cp dist/result.txt src/input.txt'
    if source_changes:
        command += " && printf 'edition-B\\n' > src/input.txt"
    command += " && printf 'body\\n' >> runs.log"
    (project / 'mise.toml').write_text(
        '[settings]\nexperimental = true\n'
        f'task.source_freshness_hash_contents = {str(content_freshness).lower()}\n'
        '[tasks.generate]\nsources = ["src/input.txt"]\noutputs = ["dist/result.txt"]\n'
        'cache = { enabled = true }\n'
        f'run = {json.dumps(command)}\n'
    )
    env = {'PATH': '/usr/bin:/bin', 'HOME': os.environ['HOME'], 'LANG': 'C',
           'NO_COLOR': '1', 'CI': '1', 'MISE_CHECK_FOR_UPDATE': 'false',
           'MISE_NOT_FOUND_AUTO_INSTALL': 'false', 'MISE_TRUSTED_CONFIG_PATHS': str(project)}
    for directory in ('cache', 'config', 'data', 'state'):
        path = root / directory
        path.mkdir()
        env[f'MISE_{directory.upper()}_DIR'] = str(path)

    def generate(label):
        source.write_text(FIRST)
        os.utime(source, (STAMP, STAMP))
        before = source.stat()
        _, log = run(project, root/f'{label}.log', [mise, 'run', 'generate'], env)
        restored = CACHE_RESTORE.search(log)
        observed_source = source.read_text()
        expected_source = SECOND if source_changes else FIRST
        assert observed_source == expected_source and result.read_text() == FIRST
        return {
            'output': result.read_text(),
            'post_run_source': observed_source,
            'mtime_changed': source.stat().st_mtime_ns != before.st_mtime_ns,
            'declined_to_store_changed_source': 'changed while the task ran' in log,
            'restored_key': restored[1] if restored else None,
            'body_runs': (project/'runs.log').read_text().count('\n'),
        }

    initial = generate('initial')
    result.unlink()
    rerun = generate('rerun')
    return {'content_freshness': content_freshness, 'source_changes': source_changes,
            'initial': initial, 'rerun_after_output_removal': rerun}


def main(old, new, root):
    root.mkdir()
    versions = {}
    for binary, label in ((old, 'previous'), (new, 'current')):
        version_root = root / label
        versions[label] = {
            'binary': identify(binary, '--version'),
            'same_bytes_content_freshness': trial(binary, version_root/'same-bytes', content_freshness=True, source_changes=False),
            'same_bytes_default_freshness': trial(binary, version_root/'default', content_freshness=False, source_changes=False),
            'changed_bytes_content_freshness': trial(binary, version_root/'different-bytes', content_freshness=True, source_changes=True),
        }
    print(json.dumps({'system': platform.system(), 'kernel': platform.release(),
                      'arch': platform.machine(), 'versions': versions}, indent=2))


if __name__ == '__main__':
    main(*(Path(argument).resolve() for argument in sys.argv[1:]))
