"""Compare Dockerfile filtering and Directory.filter on a small host directory."""

import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile


BUILD_QUERY = '''
{
  host {
    directory(path: ".") {
      dockerBuild(dockerfile: "Dockerfile") {
        directory(path: "/output") {
          entries
          settings: directory(path: "settings") {
            entries
            active: file(path: "active.ini") { contents }
          }
        }
      }
    }
  }
}
'''

FILTER_QUERY = '''
{
  host {
    directory(path: ".") {
      filter(exclude: ["**/scratch.txt", "!settings"]) {
        entries
        settings: directory(path: "settings") { entries }
      }
    }
  }
}
'''

INPUTS = {
    'scratch.txt': 'root temporary value\n',
    'index.txt': 'entry visible to the build\n',
    'settings/scratch.txt': 'nested temporary value\n',
    'settings/active.ini': 'mode=active\n',
}


def query(binary, context, selection):
    environment = {
        'PATH': os.environ['PATH'], 'HOME': os.environ['HOME'], 'CI': '1',
        'NO_COLOR': '1', 'DAGGER_NO_NAG': '1',
    }
    command = subprocess.run([binary, '--progress=plain', 'query'], cwd=context,
                             text=True, input=selection, env=environment,
                             capture_output=True, timeout=100)
    if command.returncode:
        raise RuntimeError(command.stderr[-1100:])
    return json.loads(command.stdout)['host']['directory']


def write_context(context, instruction, ignore):
    context.mkdir(parents=True)
    for name, contents in INPUTS.items():
        path = context / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding='utf-8')
    (context / 'Dockerfile').write_text(f'FROM scratch\n{instruction}\n', encoding='utf-8')
    if ignore:
        (context / '.dockerignore').write_text('**/scratch.txt\n!settings\n', encoding='utf-8')


def compare_selection(binary, output):
    observations = {}
    for label, instruction in (
        ('dockerignore', 'COPY . /output/'),
        ('copy_exclude', 'COPY --exclude=**/scratch.txt --exclude=!settings . /output/'),
    ):
        context = output / label
        write_context(context, instruction, ignore=label == 'dockerignore')
        if label == 'dockerignore':
            observations['directory_filter'] = query(binary, context, FILTER_QUERY)['filter']
        observations[label] = query(binary, context, BUILD_QUERY)['dockerBuild']['directory']
    return observations


def native_docker_selection(output):
    context = output / 'context'
    write_context(context, 'COPY . /output/', ignore=True)
    image_id = output / 'image-id'
    build = subprocess.run(
        ['docker', 'build', '--network=none', '--iidfile', image_id, context],
        check=False, capture_output=True, text=True, timeout=100,
    )
    if build.returncode:
        raise RuntimeError(build.stderr[-1100:])
    # Export the image filesystem from a container that never runs.
    container_id = subprocess.check_output(
        ['docker', 'create', image_id.read_text().strip(), '/unused'],
        text=True, timeout=30,
    ).strip()
    filesystem = subprocess.check_output(['docker', 'export', container_id], timeout=30)
    with tarfile.open(fileobj=io.BytesIO(filesystem)) as archive:
        return sorted(
            item.name.removeprefix('./').removeprefix('output/')
            for item in archive if item.isfile() and item.name.removeprefix('./').startswith('output/')
        )


if __name__ == '__main__':
    if sys.argv[1] == '--native-docker':
        print(json.dumps(native_docker_selection(Path(sys.argv[2]).resolve()), indent=2))
    else:
        binary, output = (Path(arg).resolve() for arg in sys.argv[1:])
        print(json.dumps(compare_selection(binary, output), indent=2))
