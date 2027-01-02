"""Checkpoint local maintenance checks and proposals outside the public checkout."""
import argparse
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import date, datetime, timezone
from functools import partial
import json
from pathlib import Path
import sqlite3
import sys
import time
from typing import Callable

import guide_audit
import knowledge
import maintenance_checks as checks

ROOT = knowledge.ROOT
STATE = guide_audit.STATE.parent
DAY = 86400
OUTCOMES = ('clear', 'candidate', 'flagged', 'remaining', 'blocked')
INTERVAL = {'daily': DAY, 'weekly': 7 * DAY, 'upstream': 7 * DAY, 'monthly': 30 * DAY}
COLLECTIONS = ('patterns', 'prompts', 'agents', 'tools', 'notes', 'ai-patterns', 'explainers')


def digest(value):
    return guide_audit.digest(json.dumps(value, sort_keys=True, ensure_ascii=False))


def stamp(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat() if epoch else None


def open_queue(root, directory):
    directory = directory.expanduser().resolve()
    knowledge.require(not directory.is_relative_to(root.resolve()), 'State must be outside the checkout.')
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = directory/'maintenance.sqlite3'
    knowledge.require(not path.is_symlink(), 'Refusing linked state.')
    if not path.exists():
        path.touch(mode=0o600, exist_ok=False)
    knowledge.require(path.is_file() and path.stat().st_nlink == 1 and not path.stat().st_mode & 0o077,
                      'Use a private state file with mode 0600.')
    db = sqlite3.connect(path, timeout=30)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
            lane TEXT, subject TEXT, version TEXT, evidence TEXT, workflow TEXT, source TEXT, revision TEXT,
            priority INTEGER, attempts INTEGER DEFAULT 0, failures INTEGER DEFAULT 0,
            checked INTEGER, due INTEGER DEFAULT 0, outcome TEXT, result TEXT,
            PRIMARY KEY (lane, subject)
        );
        CREATE TABLE IF NOT EXISTS observations (
            id TEXT PRIMARY KEY, claim TEXT, basis TEXT, outcome TEXT, note TEXT, recorded INTEGER
        );
    """)
    return db


def audit_history(directory):
    path = directory/'guide-audit.sqlite3'
    if not path.is_file():
        return {}
    knowledge.require(not path.is_symlink(), 'Refusing linked audit history.')
    history = {}
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as audit:
        for slug, kind, record in audit.execute('SELECT * FROM checks'):
            history.setdefault(slug, {})[kind] = json.loads(record)
    return history


def assessment_dates(history):
    return {label: history.get(kind, {}).get('date')
            for kind, label in (('source', 'lastSourceCheck'), ('guide', 'lastGuideAssessment'))}


@dataclass
class Job:
    subject: str
    evidence: str
    run: Callable
    priority: int = 5
    source: str = ''
    revision: str = ''
    review_hash: str = ''
    issues: tuple = ()

    def version(self, workflow):
        return digest([self.source, self.revision, workflow, self.evidence])


def files_hash(root, paths):
    return digest({str(p.relative_to(root)): knowledge.fingerprint(p.read_bytes()) for p in paths})


def plan(root, directory, lane, model=None):
    """Inventory on every run. Queue only this lane, leaving other clocks untouched."""
    paths = [root/p for p in guide_audit.RULES]
    for folder in ('reviews', 'knowledge', 'knowledge/projects', 'knowledge/editorial',
                   'knowledge/lessons', 'knowledge/topics'):
        knowledge.require(not (root/folder).is_symlink(), f'Linked collection {folder}')
    files = [p for p in (root/'knowledge').rglob('*') if p.suffix in ('.json', '.md')]
    notes = list((root/'reviews').glob('*.md'))
    for p in [*files, *notes, *(root/'reviews').glob('*.html'), root/'README.md']:
        knowledge.require(p.resolve() == p, 'Refusing linked library input.')
    items = list(guide_audit.inventory(root))
    rules = guide_audit.digest('\0'.join(p.read_text() for p in paths))
    history = audit_history(directory)
    audit = guide_audit.report(items, history, rules, model, 90)
    rows = audit.pop('results')
    scripts = ['maintenance', 'maintenance_checks', 'knowledge', 'topics']
    if lane == 'monthly':
        scripts += ['evaluate_search', 'discovery', 'review-web', 'library_agent']
    if lane == 'upstream':
        scripts += ['library_agent']
    workflow = digest([rules, files_hash(ROOT, [ROOT/f'scripts/{s}.py' for s in scripts]), model])
    jobs = []
    recorded = {p.stem: p for p in (root/'knowledge/projects').glob('*.json')}
    content = {i['slug']: i['source'] for i in items}
    patterns = sorted(str(p.relative_to(root)) for p in (root/'patterns').rglob('*.md')
                      if p.is_file() and p.resolve() == p)
    library = digest([files_hash(root, files), {s: content.get(s) for s in recorded}, patterns])
    if lane == 'daily':
        docs = [root/'README.md', root/'KNOWLEDGE.md', *[p for p in files if p.suffix == '.md']]
        for folder in COLLECTIONS:
            docs.extend(p for p in (root/folder).rglob('*.md') if p.resolve() == p)
        docs = [p for p in docs if p.is_file() and p.resolve() == p]
        jobs.append(Job('@knowledge', library, partial(checks.integrity, root), 0))
        jobs.append(Job('@links', files_hash(root, docs), partial(checks.links, root, docs), 1))
        # A project can outlive its review, HTML and index row.
        for slug in sorted(recorded.keys() - content.keys()):
            items.append(dict(slug=slug, source='', content=None, issues=['missing-markdown', 'missing-guide', 'missing-index-row']))
    if lane in ('daily', 'upstream'):
        unknown = 0
        for item in items:
            slug = item['slug']
            meta = checks.metadata(root, slug)
            repository = meta['repository'] if meta else f'reviews/{slug}.md'
            revision = (meta or {}).get('revision') or ''
            if lane == 'upstream':
                if not revision:
                    unknown += 1
                    continue
                jobs.append(Job(slug, item['source'], partial(checks.upstream, root, slug, meta),
                                1 if slug in recorded else 5, repository, revision))
            else:
                evidence = [item['content'], item['issues']]
                if slug in recorded:
                    evidence.extend([knowledge.fingerprint(recorded[slug].read_bytes()), checks.dependencies(root, slug)])
                jobs.append(Job(slug, digest(evidence), partial(checks.review, root, item, meta),
                                2 if slug in recorded else 5, repository, revision, item['source'], tuple(item['issues'])))
        if lane == 'upstream':
            audit['unknownRevisionOrSource'] = unknown
    elif lane == 'weekly':
        jobs.append(Job('@synthesis', library, partial(checks.synthesis, root), 0))
        jobs.append(Job('@candidates', digest([content, library]), partial(checks.candidates, root), 1))
    elif lane == 'monthly':
        search_files = [root/'README.md']
        for folder in ('reviews', *COLLECTIONS):
            search_files.extend(p for p in (root/folder).rglob('*.md') if p.resolve() == p)
        jobs.append(Job('@search', files_hash(root, search_files), partial(checks.search, root), 0))
        jobs.append(Job('@coverage', library, partial(checks.coverage, root), 0))
        jobs.append(Job('@guides', digest([items, history]), partial(sample_guides, rows), 0))
    return jobs, workflow, audit


def sample_guides(rows):
    """Sample structural risks, oldest assessments and prior passes separately."""
    urgent = {'standalone-requires-js', 'inspect-key-points', 'placeholder'}
    risks, regular, passed = [], [], []
    for row in rows:
        guide = row['history'].get('guide', {})
        if guide.get('status') == 'pass' and row['status'] != 'blocked':
            passed.append(row)
        if row['status'] == 'remaining' and set(row['reasons']) & {'quality', 'skill'}:
            (risks if urgent.intersection(row['issues']) else regular).append(row)
    # Vary the spot checks even if no new manual assessments have been recorded.
    selected = {}
    for group, count in ((passed, 2), (regular, 4), (risks, 14)):
        if not group:
            continue
        offset = (date.today().toordinal() // 30 * count) % len(group) if group is passed else 0
        for row in group[offset:] + group[:offset]:
            if row['slug'] in selected:
                continue
            selected[row['slug']] = checks.guide(row, group is passed) | assessment_dates(row['history'])
            count -= 1
            if not count:
                break
    return {'sample': selected, 'next': 'Use the guide rubric for manual checks. No assessment was recorded.'}


def sync(db, lane, jobs, workflow):
    """A changed fingerprint supersedes only the matching subject's previous work."""
    with db:
        db.execute('BEGIN IMMEDIATE')
        existing = {row['subject'] for row in db.execute('SELECT subject FROM jobs WHERE lane=?', (lane,))}
        for job in jobs:
            version = job.version(workflow)
            db.execute("""INSERT INTO jobs(lane,subject,version,evidence,workflow,source,revision,priority)
                VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(lane,subject) DO UPDATE SET
                version=excluded.version,evidence=excluded.evidence,workflow=excluded.workflow,
                source=excluded.source,revision=excluded.revision,priority=excluded.priority,
                attempts=0,failures=0,checked=NULL,due=0,outcome=NULL
                WHERE jobs.version != excluded.version""",
                (lane, job.subject, version, job.evidence, workflow, job.source, job.revision, job.priority))
            existing.discard(job.subject)
        db.executemany('DELETE FROM jobs WHERE lane=? AND subject=?', [(lane, s) for s in existing])


def batch(db, lane, jobs, workflow, limit, now):
    sync(db, lane, jobs, workflow)
    pending = {job.subject: job for job in jobs}
    counts = Counter()
    for _ in range(limit):
        # A crash rolls back the in-flight read-only check, never earlier checkpoints.
        with db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute("""SELECT * FROM jobs WHERE lane=? AND due<=?
                                ORDER BY due,priority,subject LIMIT 1""", (lane, now)).fetchone()
            if not row:
                break
            job = pending.get(row['subject'])
            if not job or row['version'] != job.version(workflow):
                raise ValueError('Inventory changed in another process. Rerun this batch.')
            failures = 0
            delay = INTERVAL[lane]
            try:
                result = job.run()
                outcome = 'flagged' if 'next' in result else 'candidate' if 'candidate' in result else 'clear'
            except (OSError, ValueError, TypeError, KeyError) as error:
                failures = row['failures'] + 1
                delay = min(DAY, 900 * 2 ** min(7, failures - 1))
                outcome = 'blocked'
                result = {'error': str(error), 'next': 'Resolve the blocker or retry when due.'}
                if lane == 'upstream':
                    result.update(activity='unknown', next='Verify the upstream revision before drawing conclusions.')
            encoded = json.dumps(result, sort_keys=True)
            counts['checked'] += 1
            if row['result'] != encoded and (row['result'] is not None or outcome != 'clear'):
                counts['changed'] += 1
            db.execute("""UPDATE jobs SET attempts=attempts+1,failures=?,checked=?,due=?,outcome=?,result=?
                          WHERE lane=? AND subject=?""",
                       (failures, now, now + delay, outcome, encoded, lane, job.subject))
    return {key: counts[key] for key in ('checked', 'changed')}


def status(db, lane, now, show, subject=None, outcome=None):
    rows = db.execute("""SELECT * FROM jobs WHERE lane=? ORDER BY
        CASE outcome WHEN 'blocked' THEN 0 WHEN 'flagged' THEN 1 ELSE 2 END, priority,subject""", (lane,))
    counts = Counter()
    results = []
    for row in rows:
        state = row['outcome']
        if state != 'blocked' and row['due'] <= now:
            state = 'remaining'
        counts[state] += 1
        data = json.loads(row['result']) if row['outcome'] else None
        if data and state != 'remaining':
            counts['eligible'] += int('candidate' in data)
            counts['incompleteHeaders'] += int('unknown' in data)
        if len(results) >= show or (subject and subject != row['subject']) or (outcome and outcome != state):
            continue
        results.append(dict(subject=row['subject'], state=state, attempts=row['attempts'],
                            checked=stamp(row['checked']), due=stamp(row['due']),
                            source=row['source'], revision=row['revision'] or None,
                            evidence=row['evidence'], workflow=row['workflow'],
                            result=data))
    return {'lane': lane, 'total': sum(counts[k] for k in OUTCOMES),
            'eligible': counts['eligible'], 'incompleteHeaders': counts['incompleteHeaders'],
            **{k: counts[k] for k in OUTCOMES}, 'results': results}


def claim_basis(projects, claim):
    slug, _, key = claim.partition('/')
    project = projects.get(slug)
    cell = next((c for c in project['capabilities'] if c['id'] == key), None) if project else None
    return knowledge.basis([claim], projects, {claim: cell}) if cell else None


def store_observation(db, claim, basis, outcome, note, now):
    """Participate in the caller's transaction, including a linked experiment if present."""
    knowledge.require(basis, 'Unknown claim.')
    knowledge.require(note.strip() and len(note) <= 2000, 'Supply a concise observation on stdin (up to 2000 characters).')
    identity = digest([claim, basis, outcome, note.strip()])
    cursor = db.execute('INSERT OR IGNORE INTO observations VALUES (?,?,?,?,?,?)',
                        (identity, claim, basis, outcome, note.strip(), now))
    return dict(id=identity, changed=cursor.rowcount, claim=claim, outcome=outcome, basis=basis)


def observe(db, root, claim, outcome, note, now):
    projects, lessons, _ = knowledge.read_collection(root)
    basis = claim_basis(projects, claim)
    with db:
        report = store_observation(db, claim, basis, outcome, note, now)
    report['lessons'] = [k for k, lesson in lessons.items() if claim in lesson['evidence']]
    report['next'] = ('Review the disagreement before updating claims.' if outcome == 'contradicts'
                      else 'Check the observation and its environment against the cited evidence.')
    return report


def observations(db, root, show):
    projects, lessons, _ = knowledge.read_collection(root)
    results = []
    counts = Counter()
    rows = db.execute("""SELECT * FROM observations ORDER BY outcome='contradicts' DESC, recorded DESC""")
    for row in rows:
        claim = row['claim']
        stale = claim_basis(projects, claim) != row['basis']
        counts[row['outcome']] += 1
        if len(results) < show:
            results.append(dict(claim=claim, outcome=row['outcome'], recorded=stamp(row['recorded']),
                                evidenceChanged=stale, note=row['note'],
                                lessons=[k for k, lesson in lessons.items() if claim in lesson['evidence']]))
    return {'counts': counts, 'results': results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir', type=Path, default=STATE)
    sub = parser.add_subparsers(dest='command', required=True)
    for command in ('run', 'status'):
        p = sub.add_parser(command)
        p.add_argument('lane', choices=INTERVAL)
        p.add_argument('--show', type=int, default=5)
        p.add_argument('--subject')
        p.add_argument('--outcome', choices=OUTCOMES)
        if command == 'run':
            p.add_argument('--limit', type=int, default=20)
            p.add_argument('--model')
            p.add_argument('--github', action='store_true')
    sub.add_parser('observations').add_argument('--show', type=int, default=5)
    p = sub.add_parser('observe')
    p.add_argument('claim')
    p.add_argument('outcome', choices=('supports', 'contradicts', 'inconclusive'))
    args = parser.parse_args()
    now = int(time.time())
    directory = args.state_dir.expanduser().resolve()
    try:
        with closing(open_queue(ROOT, directory)) as db:
            if args.command == 'observations':
                result = observations(db, ROOT, args.show)
            elif args.command == 'observe':
                result = observe(db, ROOT, args.claim, args.outcome, sys.stdin.read(2001), now)
            else:
                result = {}
                knowledge.require(args.show >= 0, 'show must be nonnegative')
                if args.command == 'run':
                    knowledge.require(args.github == (args.lane == 'upstream'), 'Only run upstream requires --github.')
                    knowledge.require(args.limit >= 0 and (args.lane != 'upstream' or args.limit <= 20),
                                      'Use a nonnegative limit, at most 20 for upstream.')
                    jobs, workflow, audit = plan(ROOT, directory, args.lane, args.model)
                    result['audit'] = audit
                    result.update(batch(db, args.lane, jobs, workflow, args.limit, now))
                result.update(status(db, args.lane, now, args.show, args.subject, args.outcome))
                if args.lane in ('daily', 'upstream') and result['results']:
                    history = audit_history(directory)
                    for row in result['results']:
                        row.update(assessment_dates(history.get(row['subject'], {})))
        print(knowledge.encode(result), end='')
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, knowledge.encode({'error': str(error)}))


if __name__ == '__main__':
    main()
