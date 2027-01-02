"""Disposable local search index and links derived from declared project sources."""
from collections import defaultdict
from pathlib import Path
import re
import sqlite3


def link_projects(items):
    """Relate patterns and reviews by GitHub project, never by title or prose."""
    sources = defaultdict(lambda: defaultdict(list))
    for item in items:
        if item['section'] not in ('patterns', 'reviews'):
            continue
        match = re.fullmatch(r'https?://github\.com/([\w.-]+/[\w.-]+?)(?:\.git)?/?(?:[?#].*)?',
                             item['source'], re.I)
        if match:
            sources[match[1].lower()][item['section']].append(item)
    for group in sources.values():
        for review in group['reviews']:
            for pattern in group['patterns']:
                review.setdefault('related', []).append(pattern['id'])
                pattern.setdefault('related', []).append(review['id'])


STOP = set('a an and are can do find for from help how i in is me of on or that the things to what which with'.split())
START, END = '\x01', '\x02'
MARKED = re.compile(START + '(.*?)' + END)


def evidence(marked, summary):
    """Pick a line with the most distinct matching words, including stem variants."""
    best, number, offset, excerpt = 0, None, 0, summary
    for n, line in enumerate(marked.split('\n'), 1):
        if START not in line:
            continue
        score = len(set(MARKED.findall(line.lower())))
        if score > best:
            best, number = score, n
            offset = max(0, line.index(START) - 70)
            excerpt = line.replace(START, '').replace(END, '')
    return {'line': number, 'excerpt': ('…' if offset else '') + excerpt[offset:offset+590].strip()}


class SearchIndex:
    """One immutable catalog snapshot. Callers serialize use across HTTP threads."""

    def __init__(self, root, items, inbox=False):
        self.items = items
        self.inbox = inbox
        self.db = sqlite3.connect(':memory:', check_same_thread=False)
        try:
            self.db.execute("""CREATE VIRTUAL TABLE docs USING fts5(
                title, summary, body, tokenize="porter unicode61 tokenchars '+#'")""")
        except sqlite3.OperationalError as error:
            if 'no such module: fts5' not in str(error):
                raise
            # Some system Python builds omit FTS5. Keep literal search usable.
            self.db.close()
            self.db = None
            self.documents = {}
        root = Path(root).resolve()
        for index, item in enumerate(items):
            if (item['section'] == 'inbox') != inbox:
                continue
            path = root / item['path']
            if path.is_symlink() or not path.resolve().is_relative_to(root) or not path.is_file():
                continue
            title = item['title'] + ' ' + item['sourceName']
            summary = ' '.join(item[key] for key in ('description', 'stack', 'license'))
            body = path.read_text(encoding='utf-8', errors='replace').replace(START, ' ').replace(END, ' ')
            if self.db is None:
                self.documents[index] = title, summary, body
            else:
                self.db.execute('INSERT INTO docs(rowid,title,summary,body) VALUES(?,?,?,?)',
                                (index, title, summary, body))
        if self.db:
            self.db.commit()

    def close(self):
        if self.db:
            self.db.close()

    def search(self, query, *, compact=False):
        # Bound work and quote literal tokens so punctuation and FTS operators
        # in questions cannot become query syntax.
        tokens = list(dict.fromkeys(re.findall(r'[^\W_]+(?:\+\+|#)?', query.lower())))
        terms = [t for t in tokens if t not in STOP][:24] or tokens[:1]
        if not terms:
            return []
        if self.db is None:
            pattern = re.compile('|'.join(map(re.escape, terms)), re.I)
            ranked = self._literal(terms)
        else:
            # Short searches specify constraints. Long questions usually
            # include words absent from the relevant source.
            joiner = ' AND ' if len(terms) <= 4 else ' OR '
            expression = joiner.join(f'"{term}"' for term in terms)
            if len(terms) == 1 and len(terms[0]) >= 3:
                expression += f' OR title:"{terms[0]}"*'
            ranked = self.db.execute('SELECT rowid, -bm25(docs,4,2,1) AS score FROM docs '
                                     'WHERE docs MATCH ? ORDER BY score DESC, rowid', (expression,))
        results = []
        for index, score in ranked:
            item = self.items[index]
            hit = {'id': item['id']} if compact else dict(item, score=score)
            # The card grid needs every ID for filtering and pagination. Limit
            # passage extraction to the same leading results as the agent API.
            if len(results) < 20:
                if self.db is None:
                    marked = pattern.sub(lambda m: START + m[0] + END, self.documents[index][2])
                else:
                    marked, = self.db.execute('SELECT highlight(docs,2,?,?) FROM docs '
                                              'WHERE docs MATCH ? AND rowid=?',
                                              (START, END, expression, index)).fetchone()
                hit.update(evidence(marked, item['description']))
            results.append(hit)
            if not compact and len(results) == 20:
                break
        return results

    def _literal(self, terms):
        scores = []
        for index, fields in self.documents.items():
            weights = [4, 2, 1]
            header, summary, body = (text.lower() for text in fields)
            matches = [sum(weight for weight, text in zip(weights, (header, summary, body)) if term in text)
                       for term in terms]
            if any(matches) and (len(terms) > 4 or all(matches)):
                scores.append((index, sum(matches)))
        return sorted(scores, key=lambda row: -row[1])
