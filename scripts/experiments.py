"""Run offline lesson checks or keep a private, revision-specific project trial history."""
import argparse
from contextlib import closing
from datetime import date
import json
from pathlib import Path
import platform
import sqlite3
import sys
import time

import experiment_runner as runner
import knowledge
from knowledge import ROOT, require
import maintenance

STAGES = ('sourceReview', 'installation', 'basicFunction', 'useCase')
ENVIRONMENT = {
    'system': ('linux', 'macos', 'windows', 'other', 'unknown'),
    'architecture': ('x86_64', 'arm64', 'other', 'unknown'),
    'network': ('offline', 'local', 'internet', 'unknown'),
}
METRICS = ('attempts', 'successes', 'latencyMs', 'durationMs', 'peakMemoryMiB', 'errors')
NOTES = ('procedure', 'expected', 'limitations', 'environmentNotes', 'failure', 'reason')


def template(root, slug):
    source, _ = knowledge.source(root, slug)
    return knowledge.trial_template(slug, source['revision'])


def manual(root, data):
    """Construct the shareable portion exclusively from typed fields and verified references."""
    require(isinstance(data, dict) and isinstance(data.get('project'), str), 'Expected a project trial.')
    slug = data['project']
    source, _ = knowledge.source(root, slug)
    knowledge.keys(data, knowledge.trial_template(slug, source['revision']), 'trial')
    require(data['revision'] == source['revision'], 'Check the tested revision against the reviewed commit.')
    tested = date.fromisoformat(data['tested'])
    require(tested <= date.today(), 'The test date cannot be in the future.')
    recheck = data['recheck']
    if recheck is not None:
        require(date.fromisoformat(recheck) >= tested, 'Recheck must be on or after the test.')
    env, stages, metrics = data['environment'], data['stages'], data['measurements']
    knowledge.keys(env, ENVIRONMENT, 'environment')
    require(all(env[k] in allowed for k, allowed in ENVIRONMENT.items()), 'Unknown environment category.')
    knowledge.keys(stages, STAGES, 'stages')
    require(all(s in ('unknown', 'pass', 'fail', 'blocked') for s in stages.values())
            and any(s != 'unknown' for s in stages.values()), 'Supply at least one assessed stage.')
    require(isinstance(metrics, dict) and all(k in METRICS and type(v) in (float, int) and 0 <= v <= 1e12
            for k, v in metrics.items()), 'Use finite, nonnegative numeric measurements with supported units.')
    for k in ('attempts', 'successes', 'errors'):
        require(k not in metrics or type(metrics[k]) is int, 'Counts must be whole numbers.')
    if 'successes' in metrics:
        require(metrics['successes'] <= metrics.get('attempts', -1), 'Supply at least as many attempts as successes.')
    require(all(isinstance(data[k], str) and len(data[k]) <= 2000 for k in NOTES), 'Use short private notes.')
    require(all(data[k].strip() for k in ('procedure', 'expected', 'limitations')),
            'Record the steps, expected outcome and limitations.')
    if 'fail' in stages.values() or 'blocked' in stages.values():
        require(data['failure'].strip(), 'Explain the failure or blocker.')
    decision = data['decision']
    require(decision in ('undecided', 'adopt', 'reject', 'defer'), 'Unknown decision.')
    require(decision == 'undecided' or data['reason'].strip(), 'Record why the decision changed.')
    report = dict(version=1, kind='project', subject=slug, tested=tested.isoformat(), stages=stages.copy(),
                  sources={slug: dict(revision=source['revision'], review=source['review_sha256'])},
                  environment=env.copy(), measurements=metrics.copy())
    claim, finding = data['claim'], data['finding']
    if claim is not None or finding is not None:
        require(isinstance(claim, str) and claim.startswith(slug + '/')
                and finding in ('supports', 'contradicts', 'inconclusive'), 'Choose a claim and finding together.')
        require(any(stages[k] in ('pass', 'fail') for k in ('basicFunction', 'useCase')),
                'A claim observation requires a functional or use-case test.')
        projects, lessons, _ = knowledge.read_collection(root)
        basis = maintenance.claim_basis(projects, claim)
        require(basis, 'Unknown claim.')
        report.update(claim=claim, finding=finding, basis=basis,
                      lessons=[k for k, lesson in lessons.items() if claim in lesson['evidence']])
    private = {k: data[k] for k in (*NOTES, 'decision', 'recheck')}
    return report, private


def run(root, name):
    plan = runner.recipe(root, name, knowledge.read_collection(root))
    architecture = {'x86_64': 'x86_64', 'aarch64': 'arm64'}.get(platform.machine(), 'other')
    result = runner.sandbox(name)
    report = dict(plan, version=1, tested=date.today().isoformat(),
                  environment=dict(system='linux' if platform.system() == 'Linux' else 'other',
                                   architecture=architecture, network='offline'), **result)
    return report, {}


def open_book(root, directory):
    db = maintenance.open_queue(root, directory)
    db.execute("""CREATE TABLE IF NOT EXISTS experiments (
        id INTEGER PRIMARY KEY, kind TEXT NOT NULL, subject TEXT NOT NULL,
        report TEXT NOT NULL, private TEXT NOT NULL, recorded INTEGER NOT NULL)""")
    return db


def save(db, report, private):
    now = int(time.time())
    with db:
        db.execute('BEGIN IMMEDIATE')
        previous = db.execute('SELECT id FROM experiments WHERE kind=? AND subject=? ORDER BY id DESC LIMIT 1',
                              (report['kind'], report['subject'])).fetchone()
        if previous:
            private['previous'] = previous['id']
        cursor = db.execute('INSERT INTO experiments(kind,subject,report,private,recorded) VALUES (?,?,?,?,?)',
                            (report['kind'], report['subject'], knowledge.encode(report), knowledge.encode(private), now))
        trial = cursor.lastrowid
        if 'claim' in report:
            note = f"Experiment {trial} on {report['tested']}. Inspect the private trial before changing any claim."
            maintenance.store_observation(db, report['claim'], report['basis'], report['finding'], note, now)
    return summary(trial, report, private)


def summary(trial, report, private):
    info = dict(id=trial, kind=report['kind'], subject=report['subject'], tested=report['tested'],
                previous=private.get('previous'))
    if report['kind'] == 'lesson':
        info.update(status=report['status'], measurements=report.get('measurements'), expected=report['expected'],
                    limitations=report['limitations'])
        if 'reason' in report:
            info['reason'] = report['reason']
    else:
        stages = report['stages']
        info.update(stages=stages, tried=any(stages[k] in ('pass', 'fail') for k in STAGES[1:]),
                    failedOn=report['tested'] if 'fail' in stages.values() else None, recheck=private['recheck'])
        if 'claim' in report:
            info.update(claim=report['claim'], finding=report['finding'], lessons=report['lessons'])
    return info


def history(db, subject=None, due=False):
    results = []
    seen = set()
    for row in db.execute('SELECT * FROM experiments ORDER BY id DESC'):
        if subject and subject != row['subject']:
            continue
        info = summary(row['id'], json.loads(row['report']), json.loads(row['private']))
        if due:
            if info['kind'] != 'project' or row['subject'] in seen:
                continue
            seen.add(row['subject'])
            if not info['recheck'] or date.fromisoformat(info['recheck']) > date.today():
                continue
        results.append(info)
    return results


def get(db, trial, private=False):
    row = db.execute('SELECT * FROM experiments WHERE id=?', (trial,)).fetchone()
    require(row, 'Unknown experiment.')
    report = json.loads(row['report'])
    if private:
        return dict(id=row['id'], recorded=maintenance.stamp(row['recorded']),
                    report=report, private=json.loads(row['private']))
    return report


def compare(first, second):
    require(isinstance(second, dict) and first['kind'] == second.get('kind')
            and first['subject'] == second.get('subject'), 'Compare two results for the same subject and kind.')
    required = {'version', 'kind', 'subject', 'tested', 'environment', 'sources'}
    if first['kind'] == 'lesson':
        required.update(('lesson', 'worker', 'basis', 'claims', 'procedure', 'expected', 'limitations', 'status'))
        optional = {'runtime', 'measurements', 'reason'}
    else:
        required.update(('stages', 'measurements'))
        optional = {'claim', 'finding', 'basis', 'lessons'}
    require(second.get('version') == 1 and required <= second.keys() <= required | optional,
            'Supply a version 1 export, without private trial data.')
    # Compare data only. A received report never selects executable code.
    changes = {k: [first.get(k), second.get(k)] for k in sorted(first.keys() | second.keys())
               if k != 'tested' and first.get(k) != second.get(k)}
    return dict(subject=first['subject'], dates=[first['tested'], second.get('tested')], differences=changes,
                sameEvidence=not changes.keys() & {'lesson', 'worker', 'basis', 'sources', 'claim'})


def stdin_json():
    raw = sys.stdin.read(32769)
    require(len(raw) <= 32768, 'Input exceeds 32 KiB.')
    return json.loads(raw, object_pairs_hook=knowledge.unique_keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir', type=Path, default=maintenance.STATE)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('recipes', help='Inspect the pinned lesson protocols and expected measurements.')
    sub.add_parser('run', help='Run a reviewed offline lesson fixture.').add_argument('recipe', choices=runner.RECIPES)
    sub.add_parser('template', help='Print a blank project trial.').add_argument('project')
    sub.add_parser('record', help='Read a completed private project trial from stdin.')
    listing = sub.add_parser('history', help='Summarize previous experiments.')
    listing.add_argument('subject', nargs='?')
    listing.add_argument('--due', action='store_true')
    for cmd, help_text in [('show', 'Include private notes and decisions.'), ('export', 'Print a redacted result.'),
                           ('compare', 'Compare with a local ID or a redacted result from stdin.')]:
        p = sub.add_parser(cmd, help=help_text)
        p.add_argument('id', type=int)
        if cmd == 'compare':
            p.add_argument('other', nargs='?', type=int)
    args = parser.parse_args()
    cmd = args.command
    try:
        if cmd == 'recipes':
            collection = knowledge.read_collection(ROOT)
            result = [runner.recipe(ROOT, name, collection) if runner.available(ROOT, name)
                      else dict(subject=name, status='blocked', reason='Recheck lesson and worker pins.')
                      for name in runner.RECIPES]
        elif cmd == 'template':
            result = template(ROOT, args.project)
        else:
            with closing(open_book(ROOT, args.state_dir)) as db:
                if cmd == 'record':
                    result = save(db, *manual(ROOT, stdin_json()))
                elif cmd == 'run':
                    result = save(db, *run(ROOT, args.recipe))
                elif cmd == 'history':
                    result = history(db, args.subject, args.due)
                elif cmd == 'compare':
                    other = get(db, args.other) if args.other is not None else stdin_json()
                    result = compare(get(db, args.id), other)
                else:
                    result = get(db, args.id, private=cmd == 'show')
        print(knowledge.encode(result), end='')
        return int(cmd == 'run' and result['status'] != 'pass')
    except (OSError, sqlite3.Error, ValueError, TypeError, OverflowError) as error:
        parser.exit(1, knowledge.encode({'error': str(error)}))


if __name__ == '__main__':
    raise SystemExit(main())
