"""Pass current findings between scheduled jobs and collect private evidence drafts."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
import sys
import time
from zoneinfo import ZoneInfo

import knowledge
from knowledge import ROOT, require
import maintenance
import maintenance_checks

BACKFILL_LIMIT = 5


def initialize(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS review_picks (
            day TEXT PRIMARY KEY, created INTEGER NOT NULL, picks TEXT NOT NULL, completed TEXT
        );
        CREATE TABLE IF NOT EXISTS review_drafts (
            slug TEXT, fingerprint TEXT, added INTEGER NOT NULL, active INTEGER NOT NULL,
            packet TEXT, draft TEXT, deferred INTEGER DEFAULT 0, PRIMARY KEY(slug,fingerprint)
        );
        CREATE TABLE IF NOT EXISTS review_baseline (initialized INTEGER PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS review_backfill (
            slug TEXT, fingerprint TEXT, assigned TEXT, PRIMARY KEY(slug,fingerprint)
        );
        -- Migrate the existing baseline without resetting any private work.
        INSERT OR IGNORE INTO review_backfill(slug,fingerprint)
            SELECT slug,fingerprint FROM review_drafts WHERE packet IS NULL;
    """)


def day(now):
    return datetime.fromtimestamp(now, ZoneInfo('America/Los_Angeles')).date().isoformat()


def ranked(db, jobs, workflow, history, now):
    """Use current daily results. Ignore old comparisons even for the same repository."""
    rows = {(r['lane'], r['subject']): r for r in db.execute(
        "SELECT * FROM jobs WHERE lane IN ('daily','upstream') AND due>? AND outcome!='blocked'", (now,))}
    recent = set()
    for row in db.execute('SELECT picks,completed FROM review_picks WHERE day<? AND created>?',
                          (day(now), now - 7 * maintenance.DAY)):
        recent.update(p['slug'] for p in json.loads(row['picks']))
        recent.add(row['completed'])
    choices = []
    for job in jobs:
        slug = job.subject
        daily = rows.get(('daily', slug))
        if (not knowledge.SLUG.fullmatch(slug) or not daily or daily['version'] != job.version(workflow)
                or {'missing-index-row', 'missing-markdown'}.intersection(job.issues)):
            continue
        previous = history.get(slug, {})
        if any(check['status'] == 'blocked' for check in previous.values()):
            continue
        latest = max((check['date'] for check in previous.values()), default='')
        result = json.loads(daily['result'])
        reasons = []
        if 'recheck-evidence' in result['issues']:
            reasons.append('recheck-evidence')
        if result['brokenLinks']:
            reasons.append('broken-links')
        if any(check['status'] == 'repair' for check in previous.values()):
            reasons.append('recorded-repair')
        upstream = rows.get(('upstream', slug))
        activity = None
        if (upstream and upstream['outcome'] == 'flagged' and job.revision
                and upstream['revision'] == job.revision and upstream['source'] == job.source
                and upstream['evidence'] == job.review_hash):
            comparison = json.loads(upstream['result'])
            activity = {k: comparison[k] for k in ('activity', 'commitsAhead')}
        source_date = previous.get('source', {}).get('date', '')
        if not reasons and (source_date if activity else latest) >= day(now - 14 * maintenance.DAY):
            continue
        urgent = [issue for issue in job.issues if issue in ('placeholder', 'inspect-key-points', 'standalone-requires-js')]
        priority = 0 if reasons else 1 if activity else 2 if urgent else 3
        if activity:
            reasons.append('inspect-upstream')
        reasons.extend(urgent)
        if 'missing-guide' in job.issues:
            reasons.append('missing-guide')
        if not reasons:
            continue
        item = dict(slug=slug, reasons=reasons, upstream=activity, revision=job.revision or None,
                    version=daily['version'])
        choices.append(((slug in recent, priority, latest, slug), item))
    return [item for _, item in sorted(choices)]


def handoff(db, jobs, workflow, history, now, prepare=False, prefer=None):
    today = day(now)
    row = db.execute('SELECT * FROM review_picks WHERE day=?', (today,)).fetchone()
    result = dict(day=today, candidates=[])
    if row and row['completed']:
        return dict(result, completed=row['completed'])
    if not prepare and (not row or not 0 <= now - row['created'] < 4 * 3600):
        return dict(result, fallback='No fresh handoff. Use the normal review audit.')
    choices = ranked(db, jobs, workflow, history, now)
    if prepare:
        if prefer:
            require(any(p['slug'] == prefer for p in choices), 'Preferred review needs a current actionable finding.')
            choices.sort(key=lambda p: p['slug'] != prefer)
        picks = choices[:3]
        with db:
            db.execute("""INSERT INTO review_picks(day,created,picks) VALUES(?,?,?)
                ON CONFLICT(day) DO UPDATE SET created=excluded.created,picks=excluded.picks
                WHERE review_picks.completed IS NULL""", (today, now, json.dumps(picks)))
    else:
        current = {p['slug']: p for p in choices}
        picks = [p for p in json.loads(row['picks']) if current.get(p['slug']) == p]
    if not picks:
        result['fallback'] = 'No current candidates. Use the normal review audit.'
    return dict(result, candidates=picks)


def finish(db, slug, now):
    require(knowledge.SLUG.fullmatch(slug), 'Invalid review slug.')
    with db:
        db.execute("""INSERT INTO review_picks(day,created,picks,completed) VALUES(?,?,'[]',?)
                   ON CONFLICT(day) DO UPDATE SET completed=excluded.completed
                   WHERE review_picks.completed IS NULL""", (day(now), now, slug))
        done = db.execute('SELECT completed FROM review_picks WHERE day=?', (day(now),)).fetchone()[0]
        require(done == slug, 'Another review already completed this handoff.')
    return dict(day=day(now), completed=done)


def evidence(text):
    """Locate review passages. Never turn a matching heading into a verified claim."""
    lines = text.splitlines()
    headings = []
    fence = None
    for n, line in enumerate(lines):
        if fence:
            if re.fullmatch(r' {0,3}' + fence + r'[ \t]*', line):
                fence = None
        elif match := re.match(r' {0,3}(`{3,}|~{3,})', line):
            fence = match[1][0] + '{' + str(len(match[1])) + ',}'
        elif match := re.fullmatch(r'#{2,6} +(.+?) *', line):
            headings.append((n, match[1]))
    counts = Counter(title for _, title in headings)
    locations = []
    for i, (n, title) in enumerate(headings):
        if counts[title] != 1:
            continue
        stop = headings[i+1][0] if i+1 < len(headings) else len(lines)
        first = next((j for j in range(n+1, stop) if lines[j].strip()), None)
        if first is not None:
            locations.append(dict(section=title, line=first+1, excerpt=lines[first][:320]))
    return locations


def uncurated(root, slug):
    meta, text = knowledge.source(root, slug)
    require(meta['revision'] and meta['license'], 'Missing revision or license.')
    record = root/'knowledge/projects'/f'{slug}.json'
    require(not record.exists() and not record.is_symlink(), 'Use the linked knowledge refresh procedure.')
    return meta, text


def evidence_packet(meta, text):
    return knowledge.encode(dict(source=meta, evidence=evidence(text)))


def scan(db, root, now, baseline=False, target=None):
    """Snapshot eligible reviews once. Later additions and revisions get private packets."""
    if target:
        require(knowledge.SLUG.fullmatch(target), 'Invalid slug.')
        slugs = [target]
    else:
        inventory = knowledge.inventory(root)
        slugs = inventory['candidates']
    counts = Counter()
    with db:
        db.execute('BEGIN IMMEDIATE')
        initialized = db.execute('SELECT 1 FROM review_baseline').fetchone()
        if baseline:
            require(not initialized, 'Baseline already exists. Run scan instead.')
            db.execute('INSERT INTO review_baseline VALUES(?)', (now,))
        else:
            require(initialized, 'Initialize the existing collection with baseline before scanning.')
        known = {r['slug']: r for r in db.execute(
            'SELECT slug,fingerprint,packet IS NOT NULL AS extracted FROM review_drafts WHERE active=1')}
        for slug in slugs:
            meta, text = uncurated(root, slug)
            fingerprint = meta['review_sha256']
            row = known.pop(slug, None)
            if row and row['fingerprint'] == fingerprint and (row['extracted'] or not target):
                counts['unchanged'] += 1
                continue
            packet = None if baseline else evidence_packet(meta, text)
            if baseline:
                db.execute('INSERT INTO review_backfill(slug,fingerprint) VALUES(?,?)', (slug, fingerprint))
            db.execute('UPDATE review_drafts SET active=0 WHERE slug=?', (slug,))
            db.execute("""INSERT INTO review_drafts(slug,fingerprint,added,active,packet) VALUES(?,?,?,1,?)
                          ON CONFLICT(slug,fingerprint) DO UPDATE SET
                          added=excluded.added,active=1,packet=excluded.packet""", (slug, fingerprint, now, packet))
            counts['baseline' if baseline else 'extracted'] += 1
        if not target:
            # Curated, removed or newly ambiguous reviews must leave the active queue.
            db.executemany('UPDATE review_drafts SET active=0 WHERE slug=?', [(s,) for s in known])
            counts['retired'] = len(known)
            counts.update(inventory['counts'])
    return dict(counts, **drafts(db, 5, current_only=True))


def drafts(db, limit, state='pending', current_only=False):
    rows = db.execute("""SELECT slug, CASE WHEN draft IS NOT NULL THEN 'drafted'
                       WHEN deferred THEN 'deferred' ELSE 'pending' END AS state FROM review_drafts
                       LEFT JOIN review_backfill USING(slug,fingerprint)
                       WHERE active=1 AND packet IS NOT NULL AND (NOT ? OR assigned IS NULL)
                       ORDER BY added DESC,slug""", (current_only,)).fetchall()
    counts = Counter(row['state'] for row in rows)
    return dict(pending=counts['pending'], drafted=counts['drafted'], deferred=counts['deferred'],
                slugs=[row['slug'] for row in rows if row['state'] == state][:limit])


def historical_rows(db):
    return db.execute("""SELECT slug,fingerprint,assigned,
        CASE WHEN active=0 THEN 'retired' WHEN draft IS NOT NULL THEN 'drafted'
             WHEN deferred THEN 'deferred' WHEN packet IS NULL THEN 'unstarted'
             ELSE 'pending' END AS state
        FROM review_backfill JOIN review_drafts USING(slug,fingerprint)
        ORDER BY slug""").fetchall()


def backfill_status(db, now):
    today = day(now)
    rows = historical_rows(db)
    counts = Counter(row['state'] for row in rows)
    batch = [row for row in rows if row['assigned'] == today]
    return dict(day=today, total=len(rows), assignedToday=len(batch),
                unstarted=counts['unstarted'], pending=counts['pending'],
                remaining=counts['unstarted'] + counts['pending'], drafted=counts['drafted'],
                deferred=counts['deferred'], retired=counts['retired'],
                slugs=[r['slug'] for r in batch if r['state'] == 'pending'])


def backfill(db, root, now, limit=BACKFILL_LIMIT):
    """Reserve today's work atomically. A retry resumes the same Pacific day's batch."""
    require(1 <= limit <= BACKFILL_LIMIT, f'Choose a daily limit from 1 to {BACKFILL_LIMIT}.')
    scan(db, root, now)
    today = day(now)
    with db:
        db.execute('BEGIN IMMEDIATE')
        rows = historical_rows(db)
        slots = max(0, limit - sum(row['assigned'] == today for row in rows))
        waiting = [r for r in rows if r['assigned'] != today and r['state'] in ('pending', 'unstarted')]
        if slots and waiting:
            hints = {h['slug'] for h in maintenance_checks.candidates(root)['possibleAdditions']}
            waiting.sort(key=lambda r: (r['state'] != 'pending', r['slug'] not in hints, r['slug']))
            for row in waiting[:slots]:
                slug, fingerprint = row['slug'], row['fingerprint']
                meta, text = uncurated(root, slug)
                require(meta['review_sha256'] == fingerprint, 'Review changed during backfill. Rerun after scan.')
                if row['state'] == 'unstarted':
                    db.execute('UPDATE review_drafts SET packet=?,added=? WHERE slug=? AND fingerprint=?',
                               (evidence_packet(meta, text), now, slug, fingerprint))
                db.execute('UPDATE review_backfill SET assigned=? WHERE slug=? AND fingerprint=?',
                           (today, slug, fingerprint))
        return backfill_status(db, now)


def show(db, root, slug):
    meta, _ = uncurated(root, slug)
    row = db.execute('SELECT * FROM review_drafts WHERE slug=? AND active=1', (slug,)).fetchone()
    require(row and row['packet'] and row['fingerprint'] == meta['review_sha256'],
            'Missing or stale extraction. Run scan first.')
    return dict(json.loads(row['packet']), slug=slug, deferred=bool(row['deferred']),
                draft=json.loads(row['draft']) if row['draft'] else None)


def defer(db, root, slug, fingerprint):
    with db:
        db.execute('BEGIN IMMEDIATE')
        packet = show(db, root, slug)
        require(not packet['draft'] and packet['source']['review_sha256'] == fingerprint, 'Not a current pending draft.')
        db.execute('UPDATE review_drafts SET deferred=1 WHERE slug=? AND active=1', (slug,))
    return dict(slug=slug, status='needs manual assessment')


def save(db, root, slug, data):
    """Validate one private proposal, including claims outside the pilot taxonomy."""
    meta, text = uncurated(root, slug)
    knowledge.keys(data, ('review_sha256', 'topic', 'capability', 'lesson', 'first_experiment'), 'draft')
    require(data['review_sha256'] == meta['review_sha256'], 'Review changed since extraction.')
    vocab, _ = knowledge.taxonomy(root)
    require(data['topic'] is None or data['topic'] in vocab['topics'], 'Unknown topic. Use null outside the pilot.')
    require(knowledge.words(data['lesson']) and knowledge.words(data['first_experiment']), 'Missing lesson or experiment.')
    claim = data['capability']
    require(isinstance(claim, dict) and claim.get('verification') != 'observed-test',
            'Draft a cited capability. Test observations require separate review.')
    headings = re.findall(r'^#{2,6} +(.+?) *$', text, re.M)
    knowledge.check_capabilities(slug, [claim], vocab, meta, text, headings)
    with db:
        db.execute('BEGIN IMMEDIATE')
        packet = show(db, root, slug)
        require(packet['source'] == meta, 'Review changed during extraction.')
        require(set(claim['sections']) <= {p['section'] for p in packet['evidence']}, 'Cite nonempty sections.')
        require(packet['draft'] is None or packet['draft'] == data, 'A proposal already exists for this review.')
        db.execute('UPDATE review_drafts SET draft=?,deferred=0 WHERE slug=? AND active=1', (knowledge.encode(data), slug))
    return dict(slug=slug, changed=packet['draft'] is None, status='awaiting editorial review')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir', type=Path, default=maintenance.STATE)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('prepare').add_argument('--prefer')
    sub.add_parser('shortlist')
    for command in ('finish', 'show', 'save'):
        sub.add_parser(command).add_argument('slug')
    hold = sub.add_parser('defer')
    hold.add_argument('slug')
    hold.add_argument('fingerprint')
    sub.add_parser('baseline')
    sub.add_parser('scan').add_argument('--slug')
    batch = sub.add_parser('backfill', help='Resume the bounded historical batch or inspect its progress.')
    mode = batch.add_mutually_exclusive_group()
    mode.add_argument('--limit', type=int, default=BACKFILL_LIMIT)
    mode.add_argument('--status', action='store_true')
    listing = sub.add_parser('drafts')
    listing.add_argument('--state', choices=('pending', 'drafted', 'deferred'), default='pending')
    listing.add_argument('--limit', type=int, default=10)
    args = parser.parse_args()
    directory = args.state_dir.expanduser().resolve()
    cmd = args.command
    try:
        with closing(maintenance.open_queue(ROOT, directory)) as db:
            initialize(db)
            now = int(time.time())
            if cmd in ('prepare', 'shortlist'):
                jobs, workflow, _ = maintenance.plan(ROOT, directory, 'daily')
                result = handoff(db, jobs, workflow, maintenance.audit_history(directory), now,
                                 cmd == 'prepare', getattr(args, 'prefer', None))
            elif cmd == 'finish':
                result = finish(db, args.slug, now)
            elif cmd in ('baseline', 'scan'):
                result = scan(db, ROOT, now, cmd == 'baseline', getattr(args, 'slug', None))
            elif cmd == 'backfill':
                result = backfill_status(db, now) if args.status else backfill(db, ROOT, now, args.limit)
            elif cmd == 'drafts':
                require(args.limit >= 0, 'Limit must be nonnegative.')
                result = drafts(db, args.limit, args.state)
            elif cmd == 'show':
                result = show(db, ROOT, args.slug)
            elif cmd == 'defer':
                result = defer(db, ROOT, args.slug, args.fingerprint)
            else:
                raw = sys.stdin.read(16385)
                require(len(raw) <= 16384, 'Draft exceeds 16 KiB.')
                result = save(db, ROOT, args.slug, json.loads(raw, object_pairs_hook=knowledge.unique_keys))
        print(knowledge.encode(result), end='')
    except (ValueError, TypeError, OSError, sqlite3.Error) as error:
        parser.exit(1, knowledge.encode({'error': str(error)}))


if __name__ == '__main__':
    main()
