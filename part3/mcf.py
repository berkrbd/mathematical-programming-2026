"""DIMACS minimum-cost-flow parser and shared sparse LP formulation.

Sign convention: positive node supply means net outgoing flow:
    sum(outgoing) - sum(incoming) = supply.
Variable for each arc is its *original* flow, with bounds lower <= x <= upper.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import gzip

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix


@dataclass(frozen=True)
class MCFInstance:
    name: str
    n_nodes: int
    tail: np.ndarray  # zero-based
    head: np.ndarray  # zero-based
    lower: np.ndarray
    upper: np.ndarray
    cost: np.ndarray
    supply: np.ndarray

    @property
    def n_arcs(self) -> int:
        return len(self.cost)

    def incidence(self) -> csr_matrix:
        """Build a node-arc matrix (+1 at tail, -1 at head), in O(n + m)."""
        m = self.n_arcs
        cols = np.tile(np.arange(m, dtype=np.int64), 2)
        rows = np.concatenate((self.tail, self.head))
        vals = np.concatenate((np.ones(m), -np.ones(m)))
        return coo_matrix((vals, (rows, cols)), shape=(self.n_nodes, m)).tocsr()

    def bounds(self) -> list[tuple[float, float]]:
        return list(zip(self.lower.tolist(), self.upper.tolist()))


def read_dimacs(path: str | Path) -> MCFInstance:
    """Read a standard DIMACS p min n m .min or .min.gz instance.

    Records: n ID supply; a tail head lower upper cost; c comment.
    Zero supply is assumed for nodes without n records. Parallel arcs remain
    separate decision variables. Reject unsupported or malformed records.
    """
    path = Path(path)
    opener = gzip.open if path.suffix == '.gz' else open
    n_nodes = n_arcs_expected = None
    supplies = None
    seen_nodes: set[int] = set()
    tails: list[int] = []
    heads: list[int] = []
    lows: list[int] = []
    ups: list[int] = []
    costs: list[int] = []
    with opener(path, 'rt', encoding='ascii') as fh:
        for line_number, raw in enumerate(fh, 1):
            tokens = raw.split()
            if not tokens or tokens[0] == 'c':
                continue
            tag = tokens[0]
            where = f'{path.name}:{line_number}'
            try:
                if tag == 'p':
                    if n_nodes is not None or len(tokens) != 4 or tokens[1] != 'min':
                        raise ValueError('expected a single p min n m line')
                    n_nodes, n_arcs_expected = map(int, tokens[2:])
                    if n_nodes < 1 or n_arcs_expected < 1:
                        raise ValueError('number of nodes/arcs must be positive')
                    supplies = np.zeros(n_nodes, dtype=float)
                elif tag == 'n':
                    if supplies is None or len(tokens) != 3:
                        raise ValueError('invalid node record or missing problem header')
                    node, quantity = map(int, tokens[1:])
                    if not (1 <= node <= n_nodes) or node in seen_nodes:
                        raise ValueError('invalid or repeated node ID')
                    seen_nodes.add(node)
                    supplies[node - 1] = quantity
                elif tag == 'a':
                    if supplies is None or len(tokens) != 6:
                        raise ValueError('invalid arc record or missing problem header')
                    tail, head, low, up, cost = map(int, tokens[1:])
                    if not (1 <= tail <= n_nodes and 1 <= head <= n_nodes):
                        raise ValueError('arc endpoint is not a valid node')
                    if low > up:
                        raise ValueError('arc lower bound exceeds upper bound')
                    tails.append(tail-1)
                    heads.append(head-1)
                    lows.append(low)
                    ups.append(up)
                    costs.append(cost)
                    if len(tails) > n_arcs_expected:
                        raise ValueError('more arcs than declared')
                else:
                    raise ValueError(f'unsupported DIMACS record {tag!r}')
            except (TypeError, ValueError) as exc:
                raise ValueError(f'{where}: {exc}') from exc
    if supplies is None:
        raise ValueError(f'{path}: missing DIMACS problem line')
    if len(tails) != n_arcs_expected:
        raise ValueError(f'{path}: declared {n_arcs_expected} arcs, read {len(tails)}')
    if not np.isclose(np.sum(supplies), 0, atol=1e-8):
        raise ValueError(f'{path}: supplies do not sum to zero: {sum(supplies)}')
    return MCFInstance(name=path.name.removesuffix('.gz').removesuffix('.min'),
                       n_nodes=n_nodes, tail=np.asarray(tails, dtype=np.int64),
                       head=np.asarray(heads, dtype=np.int64),
                       lower=np.asarray(lows, dtype=float),
                       upper=np.asarray(ups, dtype=float),
                       cost=np.asarray(costs, dtype=float), supply=supplies)


def check_solution(instance: MCFInstance, x: np.ndarray, *, tol: float=1e-6) -> dict:
    """Independently check node balances, arc bounds and objective."""
    x = np.asarray(x, dtype=float)
    if x.shape != (instance.n_arcs,) or not np.all(np.isfinite(x)):
        raise ValueError('flow vector must be finite and have one value per arc')
    balance_error = instance.incidence() @ x - instance.supply
    max_balance_error = float(np.max(np.abs(balance_error)))
    lower_violation = float(np.max(np.maximum(instance.lower - x, 0)))
    upper_violation = float(np.max(np.maximum(x - instance.upper, 0)))
    max_bound_error = max(lower_violation, upper_violation)
    return {'objective': float(instance.cost @ x),
            'max_balance_error': max_balance_error,
            'max_bound_violation': max_bound_error,
            'feasible': max(max_balance_error, max_bound_error) <= tol}
