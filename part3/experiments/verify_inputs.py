"""Independently check the supplied integer DIMACS benchmark files.

For nonnegative original arc costs only, find a min-cost flow by successive
shortest augmenting paths in the residual graph. Not an LP benchmark and not
a replacement for rerunning HiGHS/CLP. Uses integer arithmetic and verifies
primal feasibility and nonnegative residual reduced costs at the end.
"""
from hashlib import sha256
from pathlib import Path
from heapq import heappop, heappush
import argparse
import json

REFERENCE = {"gridgen_8_08a": (257, 2056, 16000, 141446956),
             "gridgen_sr_08a": (257, 4112, 16000, 70160974),
             "road_flow_01_DC_a": (9559, 29768, 9720, 96472800)}


def read(path):
    header, supplies, arcs = None, {}, []
    for line in path.read_text(encoding="ascii").splitlines():
        fields = line.split()
        if not fields or fields[0] == "c":
            continue
        if fields[0] == "p":
            assert header is None and fields[1] == "min" and len(fields) == 4
            header = tuple(map(int, fields[2:]))
        elif fields[0] == "n":
            i, b = map(int, fields[1:])
            assert i not in supplies
            supplies[i] = b
        elif fields[0] == "a":
            arcs.append(tuple(map(int, fields[1:])))
        else:
            raise ValueError(f"Unknown record: {fields[0]}")
    n, m = header
    assert len(arcs) == m and all(1 <= i <= n for i in supplies)
    b = [supplies.get(i, 0) for i in range(1, n+1)]
    assert sum(b) == 0
    assert all(1 <= i <= n and 1 <= j <= n and 0 <= l <= u and c >= 0
               for i,j,l,u,c in arcs)
    return n, b, arcs


def solve(n, supply, arcs):
    source, sink = n, n+1
    graph = [[] for _ in range(n+2)]

    def add(u, v, cap, cost):
        # Self-loops with nonnegative cost are handled separately.
        f = [v, len(graph[v]), cap, cost]
        r = [u, len(graph[u]), 0, -cost]
        graph[u].append(f)
        graph[v].append(r)
        return f

    b = supply.copy()
    refs = []
    for i,j,l,u,c in arcs:
        i -= 1; j -= 1
        b[i] -= l; b[j] += l
        refs.append(add(i, j, u-l, c) if i != j else None)
    target = sum(max(0, bi) for bi in b)
    for i, bi in enumerate(b):
        if bi > 0:
            add(source,i,bi,0)
        elif bi < 0:
            add(i,sink,-bi,0)

    pot = [0]*(n+2)
    sent = 0
    augmentations = 0
    while sent < target:
        d = [None]*(n+2)
        d[source] = 0
        previous = [None]*(n+2)
        heap = [(0, source)]
        while heap:
            dist, u = heappop(heap)
            if d[u] != dist:
                continue
            for k,(v, rev, cap, cost) in enumerate(graph[u]):
                if not cap:
                    continue
                rc = cost+pot[u]-pot[v]
                assert rc >= 0
                nd = dist+rc
                if d[v] is None or nd < d[v]:
                    d[v] = nd
                    previous[v] = (u,k)
                    heappush(heap,(nd,v))
        if d[sink] is None:
            raise ValueError("Infeasible: no augmenting path to remaining demand")
        far = max(x for x in d if x is not None)
        pot = [p+(v if v is not None else far) for p,v in zip(pot,d)]
        delta = target-sent
        v = sink
        while v != source:
            u,k = previous[v]
            delta = min(delta,graph[u][k][2])
            v = u
        v = sink
        while v != source:
            u,k = previous[v]
            e = graph[u][k]
            e[2] -= delta
            graph[v][e[1]][2] += delta
            v = u
        sent += delta
        augmentations += 1

    flow = [l if ref is None else u-ref[2] for (_,_,l,u,_),ref in zip(arcs,refs)]
    balance = [0]*n
    for (i,j,l,u,c),x in zip(arcs,flow):
        assert l <= x <= u
        balance[i-1] += x; balance[j-1] -= x
    assert balance == supply
    # A feasible flow is optimal when its residual graph has no negative-cost
    # cycle; globally nonnegative reduced costs certify this condition.
    reduced = [cost+pot[i]-pot[v] for i, edges in enumerate(graph)
               for v,rev,cap,cost in edges if cap]
    minimum = min(reduced, default=0)
    assert minimum >= 0
    return sum(c*x for (_,_,_,_,c),x in zip(arcs,flow)), augmentations, minimum


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, required=True)
    args = p.parse_args()
    for name, expected in REFERENCE.items():
        path = args.data/(name+".min")
        n,b,arcs = read(path)
        obj,aug,min_rc = solve(n,b,arcs)
        observed = (n,len(arcs),sum(max(0,bi) for bi in b),obj)
        assert observed == expected, (name, observed, expected)
        print(json.dumps(dict(instance=name, sha256=sha256(path.read_bytes()).hexdigest(),
                              nodes=n, arcs=len(arcs), supply=observed[2], objective=obj,
                              balance_error=0, bound_error=0, minimum_residual_reduced_cost=min_rc,
                              augmentations=aug)), flush=True)


if __name__ == "__main__":
    main()
