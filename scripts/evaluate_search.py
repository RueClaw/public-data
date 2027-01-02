"""Offline discovery smoke test against the checkout. Print ranks for known useful sources."""
import json
from library import web, AgentService

# Keep examples independent of the ranking code. Other useful hits can coexist.
CASES = {
    'parallel coding agents worktrees': ['reviews/emdash.md', 'reviews/worktrunk.md',
                                         'patterns/git-derived-agent-worker-scope-gate.md'],
    'git write scope': ['patterns/git-derived-agent-worker-scope-gate.md'],
    'speech recognition offline': ['reviews/tinyasr.md'],
    'agent memory gateway': ['patterns/agent-memory-gateway.md'],
    'agent memory context management': ['patterns/local-personal-ai-memory-harness.md'],
}


def evaluate(root):
    items = web.catalog(root)
    service = AgentService(root, web.catalog)
    results = {}
    try:
        for query, expected in CASES.items():
            hits = service.search(items, query)
            ranks = {hit['id']: rank for rank, hit in enumerate(hits, 1)}
            results[query] = {path: ranks.get(path) for path in expected}
    finally:
        service.close()
    ranks = [rank for case in results.values() for rank in case.values()]
    found = sum(rank is not None and rank <= 10 for rank in ranks)
    return {'top10': found, 'expected': len(ranks), 'ranks': results}


def main():
    result = evaluate(web.ROOT)
    print(json.dumps(result, indent=2))
    return int(result['top10'] != result['expected'])


if __name__ == '__main__':
    raise SystemExit(main())
