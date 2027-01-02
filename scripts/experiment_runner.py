"""Only run pinned first-party lesson fixtures. No project or review supplies code."""
import json
from pathlib import Path
import platform
import re
import subprocess

import knowledge
from knowledge import require

WORKER = Path(__file__).with_name('experiment_fixtures.py')
WORKER_SHA = '12b1aa0e679e24126eb123aa2a9a2c0e2556c8a77d6b9fea2a790f751711f2dc'
# Review the procedure and its dependencies again before replacing either pin.
RECIPES = {
    'commit-dictation-once': (
        '4049b2bd4cb20df32e195937654da7d122fd5843e1db7d927f7b531d269e7252',
        dict(beforeConfirmation=0, insertions=1, wrongField=0, finalMatches=1, naiveDuplicates=1),
        'Synthetic events and two in-memory fields. No microphone, recognizer or desktop integration.'),
    'prove-the-candidate': (
        '18726649d9aa0e2d06c353347440681fa5a5ca09c8616eefc99bae3b4753eb5f',
        dict(initialPass=1, changedCommit=1, inheritedPass=0, rerunPass=0),
        'Local Git and a file allowlist. No upstream runner, merge service or CI.'),
    'restore-the-evidence': (
        'ccba4719135315f3341b69e0804d94060639ac68e33369fa6acac1ca1632c373',
        dict(verifiedPair=1, missingReported=1),
        'Synthetic file index and tool pair. No database, cloud resources or model.'),
}


def available(root, name):
    if name not in RECIPES:
        return False
    try:
        path = root/'knowledge/lessons'/f'{name}.json'
        return (knowledge.fingerprint(path.read_bytes()) == RECIPES[name][0]
                and knowledge.fingerprint(WORKER.read_bytes()) == WORKER_SHA)
    except OSError:
        return False


def recipe(root, name, collection):
    projects, lessons, _ = collection
    pin, expected, limitations = RECIPES[name]
    lesson = lessons.get(name)
    require(lesson and available(root, name),
            f'{name} changed. Review the recipe and evidence before running it.')
    sources = {}
    for claim in lesson['evidence']:
        slug = claim.split('/')[0]
        source = projects[slug]['source']
        sources[slug] = dict(revision=source['revision'], review=source['review_sha256'])
    return dict(kind='lesson', subject=name, lesson=pin, worker=WORKER_SHA,
                basis=lesson['basis_sha256'], claims=lesson['evidence'], sources=sources,
                procedure=lesson['first_experiment'], expected=expected, limitations=limitations)


def sandbox(name):
    require(name in RECIPES, 'Unknown recipe.')
    worker = WORKER.read_bytes()
    require(knowledge.fingerprint(worker) == WORKER_SHA, 'Fixture changed. Review it before execution.')
    if platform.system() != 'Linux' or not Path('/usr/bin/bwrap').is_file():
        return {'status': 'blocked', 'reason': 'Requires Linux and Bubblewrap.'}
    cmd = ['/usr/bin/bwrap', '--unshare-all', '--unshare-user', '--disable-userns',
           '--die-with-parent', '--new-session', '--cap-drop', 'ALL', '--clearenv',
           '--ro-bind', '/usr/lib', '/usr/lib', '--symlink', 'usr/lib', '/lib',
           '--ro-bind', '/usr/bin/python3', '/usr/bin/python3',
           '--dev', '/dev', '--size', '8388608', '--tmpfs', '/work', '--chdir', '/work',
           '--setenv', 'PATH', '/usr/bin', '--setenv', 'HOME', '/work',
           '--setenv', 'GIT_CONFIG_NOSYSTEM', '1']
    if Path('/lib64').exists():
        cmd.extend(['--ro-bind', '/lib64', '/lib64'])
    if name == 'prove-the-candidate':
        cmd.extend(['--ro-bind', '/usr/bin/git', '/usr/bin/git'])
    cmd.extend(['/usr/bin/python3', '-I', '-S', '-B', '-', name])
    try:
        result = subprocess.run(cmd, input=worker + b'\nmain()\n', env={}, cwd='/', timeout=10,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
        data = json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return {'status': 'blocked', 'reason': 'Sandbox exceeded ten seconds.'}
    except (OSError, subprocess.CalledProcessError, ValueError):
        return {'status': 'blocked', 'reason': 'Check Bubblewrap, user namespaces and system runtime availability.'}
    expected = RECIPES[name][1]
    measured, runtime = data['measurements'], data['runtime']
    require(measured.keys() == expected.keys() and all(type(n) is int and 0 <= n <= 100 for n in measured.values()),
            'Unexpected measurements.')
    require(runtime.keys() == ({'python', 'git'} if name == 'prove-the-candidate' else {'python'})
            and all(re.fullmatch(r'[0-9.]{1,32}', v) for v in runtime.values()), 'Unexpected runtime version.')
    return dict(status='pass' if measured == expected else 'fail', measurements=measured, runtime=runtime)
