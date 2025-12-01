from datetime import datetime, date
from collections import defaultdict

DATE_FMT = "%Y-%m-%d"

def parse_date(d):
    if d is None:
        return None
    if isinstance(d, date):
        return d
    try:
        return datetime.strptime(str(d), DATE_FMT).date()
    except Exception:
        return None

def days_until(due_date):
    d = parse_date(due_date)
    if d is None:
        return None
    today = date.today()
    return (d - today).days

def detect_cycles_and_inbounds(tasks):
    id_to_task = {str(t['id']): t for t in tasks}
    graph = {}
    inbound = defaultdict(int)
    for t in tasks:
        tid = str(t['id'])
        deps = t.get('dependencies') or []
        graph[tid] = [str(x) for x in deps if x is not None]
        for d in graph[tid]:
            inbound[d] += 1

    visited = set()
    onstack = set()
    stack = []
    cycles = []

    def dfs(u):
        visited.add(u)
        onstack.add(u)
        stack.append(u)
        for v in graph.get(u, []):
            if v not in id_to_task:
                continue
            if v not in visited:
                dfs(v)
            elif v in onstack:
                idx = stack.index(v)
                cycles.append(stack[idx:].copy())
        stack.pop()
        onstack.remove(u)

    for node in graph:
        if node not in visited:
            dfs(node)

    return {'inbound': dict(inbound), 'cycles': cycles}
