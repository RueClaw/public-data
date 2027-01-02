"""Reviewed offline fixtures. The sandbox launcher supplies the entry point."""
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys


def candidate():
    def git(*args):
        return subprocess.check_output(['git', *args], text=True).strip()

    def commit(name):
        git('add', '.')
        git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
            'commit', '-qm', name)
        return git('rev-parse', 'HEAD')

    def check():
        return git('ls-tree', '--name-only', 'HEAD') == 'allowed.txt'

    git('init', '-q', '--template=')
    Path('allowed.txt').write_text('input')
    first = commit('Baseline')
    accepted = {first} if check() else set()
    Path('unexpected.txt').write_text('extra')
    second = commit('Changed candidate')
    return dict(initialPass=int(first in accepted), changedCommit=int(first != second),
                inheritedPass=int(second in accepted), rerunPass=int(check()))


def dictation():
    fields = {'original': [], 'other': []}
    preview = ''
    target = focus = 'original'
    appended = []
    for event, value in [('draft', 'two'), ('draft', 'to Reading'), ('focus', 'other'),
                         ('final', 'to Reading.'), ('confirm', 'original')]:
        if event == 'focus':
            focus = value
        elif event == 'confirm':
            early = sum(map(len, fields.values()))
            if value == target:
                fields[target].append(preview)
        else:
            preview = value
            appended.append(value)
            if event == 'final':
                final_focus = focus
    return dict(beforeConfirmation=early, insertions=len(fields[target]), wrongField=len(fields[final_focus]),
                finalMatches=int(fields[target] == ['to Reading.']),
                naiveDuplicates=int(''.join(appended) != preview))


def restore():
    backup = Path('backup')
    backup.mkdir()
    phrase = 'cobalt orchard 731'
    pair = {'call': 'lookup(731)', 'result': 'cobalt'}
    (backup/'turn.json').write_text(json.dumps({'phrase': phrase, **pair}))
    (backup/'index.json').write_text(json.dumps({phrase: 'turn.json'}))

    def lookup(directory):
        index = json.loads((directory/'index.json').read_text())
        path = directory/index[phrase]
        if not path.exists():
            return 'missing-source'
        data = json.loads(path.read_text())
        return 'verified' if data == {'phrase': phrase, **pair} else 'mismatch'

    complete = shutil.copytree(backup, 'complete')
    partial = shutil.copytree(backup, 'partial', ignore=shutil.ignore_patterns('turn.json'))
    return dict(verifiedPair=int(lookup(Path(complete)) == 'verified'),
                missingReported=int(lookup(Path(partial)) == 'missing-source'))


def main():
    if Path.cwd() != Path('/work') or sys.version_info < (3, 10):
        raise RuntimeError('Expected the disposable workspace and Python 3.10+')
    for kind, limit in ((resource.RLIMIT_CPU, 3), (resource.RLIMIT_AS, 256 << 20),
                        (resource.RLIMIT_FSIZE, 1 << 20), (resource.RLIMIT_NOFILE, 64),
                        (resource.RLIMIT_CORE, 0)):
        resource.setrlimit(kind, (limit, limit))
    name = sys.argv[1]
    run = {'prove-the-candidate': candidate, 'commit-dictation-once': dictation,
           'restore-the-evidence': restore}[name]
    runtime = {'python': sys.version.split()[0]}
    if run == candidate:
        runtime['git'] = subprocess.check_output(['git', '--version'], text=True).split()[2]
    print(json.dumps({'measurements': run(), 'runtime': runtime}))
