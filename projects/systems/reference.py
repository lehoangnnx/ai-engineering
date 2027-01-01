"""Small reference implementations for the seven contracts, not production services."""
from collections import defaultdict
from math import isfinite


def evidence(edges, tenant, groups, supplier, day):
    # Each path must be fully visible at read time.
    adjacency = defaultdict(list)
    for key, org, group, start, end, src, kind, dst in edges:
        if org == tenant and group in groups and start <= day < end:
            adjacency[src, kind].append((key, dst))
    return sorted({(first, second)
                   for first, part in adjacency[supplier, 'supplies']
                   for second, _ in adjacency[part, 'used_by']})


def refund(state, event):
    # Order identity, authority and amount are injected by the host, not free text.
    result = state.copy()
    action, rev, actor = event
    if state['status'] == 'recorded' or rev != state['rev']:
        return result, None
    if action == 'approve' and actor == 'manager' and state['status'] == 'pending':
        result['status'] = 'approved'
    elif action == 'edit' and actor == 'staff':
        result.update(rev=rev + 1, status='pending')
    elif (action == 'record' and actor == 'service' and
          state['status'] == 'approved' and state['eligible']):
        result['status'] = 'recorded'
        return result, (state['tenant'], state['id'], rev)
    return result, None


def invoice(lines, tax, total):
    if not lines or any(type(n) is not int or n < 0 for n in (tax, total)):
        return False
    ids, subtotal = set(), 0
    for key, qty, price, amount in lines:
        if type(key) is not str or not key.strip() or key in ids:
            return False
        if any(type(n) is not int or n < 0 for n in (qty, price, amount)):
            return False
        if not qty or qty * price != amount:
            return False
        ids.add(key)
        subtotal += amount
    return subtotal + tax == total


def sales(db, tenant, spec):
    # Only one intent. The model never supplies SQL identifiers or SQL fragments.
    if (type(spec) is not dict or set(spec) != {'metric', 'city'}
            or spec['metric'] != 'paid_vnd' or type(spec['city']) is not str
            or not spec['city'].strip()):
        return None
    rows = db.execute("""
        SELECT o.category, SUM(o.amount)
          FROM orders AS o
         WHERE o.tenant=? AND o.city=?
           AND EXISTS (SELECT 1 FROM events AS e
                        WHERE e.tenant=o.tenant AND e.oid=o.oid AND e.kind='paid')
         GROUP BY o.category ORDER BY o.category
    """, (tenant, spec['city']))
    return [tuple(row) for row in rows]


def review(diff_paths, exit_code, results, required):
    # Canonical paths and immutable results come from the trusted runner.
    return (set(diff_paths) == {'src/price.py'} and type(exit_code) is int
            and exit_code == 0 and bool(required)
            and set(required) <= results.keys()
            and all(value == 'passed' for value in results.values()))


def playout(events):
    # Turn numbers increase strictly. "interrupt" invalidates only its own turn.
    latest, active, played = -1, None, []
    for op, turn, text in events:
        if op == 'begin' and turn > latest:
            latest = active = turn
        elif op == 'interrupt' and turn == active:
            active = None
        elif op == 'audio' and turn == active:
            played.append(text)
    return played


def rank(products, k):
    def finite(x):
        return type(x) in (int, float) and isfinite(x) and 0 <= x <= 1
    if type(k) is not int or k <= 0:
        return []
    best = {}
    for sku, available, similarity, intent in products:
        if available is True and finite(similarity) and finite(intent):
            score = 7 * similarity + 3 * intent
            best[sku] = max(best.get(sku, -1), score)
    return sorted(best, key=lambda sku: (-best[sku], sku))[:k]

