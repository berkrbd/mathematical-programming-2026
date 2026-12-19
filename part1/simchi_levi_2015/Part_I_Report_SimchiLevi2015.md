# Part I – Disruption Risk at Ford: TTR and TTS LPs

*IE415 / IE515 Mathematical Programming · Fall 2026 · Simchi-Levi et al. (2015) [1, 2]*

## 1. Background

In this part, we studied the linear programs that Simchi-Levi et al. built for Ford [1, 2]. Ford has over 50 plants and about 4,400 Tier 1 supplier sites [2, p. 2]. Rare disruptions such as the 2011 Thailand floods are costly, but their probabilities cannot be estimated, so the authors ask: if a node is down for a given time, how much does Ford lose after reacting in the best way? A node is a part or process at one site, and the answer is one linear program (LP) per node. At Ford this found 2,600 sites with nonzero impact (up to \$2.5 billion), 1,500 of which had not been prioritized before [2, pp. 19–20]. The work won the 2014 INFORMS Wagner Prize [3].

## 2. Mathematical formulation

**Single-tier time-to-recover (ST-TTR) LP.** One LP is solved for each disruption scenario $n$ (we drop the index); the notation is given in Table 1.

*Table 1. Notation of the ST-TTR model [2, Appendix A].*

| Symbol | Meaning | Symbol | Meaning |
|:--|:--|:--|:--|
| $A$, $V$ | plants (supplier sites), vehicles | $d_j$ | demand for vehicle $j$ (vehicles/week) |
| $F$ | plant–vehicle links still working | $s_j$ | finished-goods inventory of $j$ (vehicles) |
| $t$ | time to recover, TTR (weeks, given) | $f_j$ | impact of one lost unit, e.g. margin (\$/vehicle) |
| $c_i$ | capacity of plant $i$ (vehicles/week) | $y_{ij}$ | production of $j$ at plant $i$ (variable, $\geq 0$) |
|  |  | $l_j$ | lost demand for $j$ (variable, $\geq 0$) |

The model minimizes the weighted lost sales during the disruption:

$$\min \sum_{j\in V} f_j l_j \text{  s.t.  } \sum_{i:(i,j)\in F} y_{ij} + l_j \geq d_j t - s_j \text{ } \forall j\in V, \text{  } \sum_{j:(i,j)\in F} y_{ij} \leq c_i t \text{ } \forall i\in A, \text{  } y, l \geq 0.$$

These are the demand and capacity constraints; $d_j t$ and $c_i t$ are in vehicles.

**Multi-tier (MT) extension.** The real network follows the bill of materials (BOM). Three new constraints link the node production $u_j$ and the flows $y_{ij}$ from node $i$ to node $j$ (demand and capacity stay as in ST):

$$u_j \leq \sum_{i\in P_{jk}} \frac{y_{ij}}{r_{kj}} \text{ } \forall \text{ part type } k \text{ of } j, \text{  } \sum_{j} y_{ij} \leq u_i + s_i \text{ } \forall i, \text{  } u_j = 0 \text{ } \forall j\in S^{(n)}.$$

These are the BOM, outflow and disruption constraints, where $r_{kj}$ is the number of type-$k$ parts per unit of $j$, so the scarcest part limits the output.

**Time-to-survive (TTS) LP.** Here $t$ becomes a variable, $l$ is dropped (no lost demand) and $t$ is maximized subject to the MT constraints; it stays linear because $t$ multiplies only data. If TTS < TTR, demand will be lost and the node needs attention.

## 3. Illustrative example

We built a small example to check our understanding (not Ford data). One plant makes 80 cars per week and its TTR is 2 weeks. A sedan and an SUV have demands of 70 and 60 per week, inventories of 20 and 10, and margins of \$4k and \$6k. The LP is

$$\min\; 4l_S + 6l_U \text{  s.t.  } y_S + l_S \geq 120, \text{ } y_U + l_U \geq 110, \text{ } y_S + y_U \leq 160, \text{ } y, l \geq 0.$$

HiGHS gives $y_U = 110$, $y_S = 50$ and $l_S = 70$, a loss of \$280k (the SUV is protected first). The TTS LP gives $t^* = 0.6$ weeks, well below the TTR of 2 weeks.

## 4. Duality and optimality (our analysis)

For ST-TTR, an optimal solution always exists: $y = 0$, $l_j = \max(0, d_j t - s_j)$ is feasible and the objective is bounded below by zero, so every scenario has an optimal vertex. With multipliers $\pi_j \geq 0$ for demand and $\mu_i \geq 0$ for capacity, minimizing the Lagrangian over $y, l \geq 0$ gives the dual

$$\max \sum_{j} \pi_j (d_j t - s_j) - \sum_{i} \mu_i c_i t \text{  s.t.  } \pi_j \leq f_j \text{ } \forall j, \text{  } \pi_j \leq \mu_i \text{ } \forall (i,j)\in F, \text{  } \pi, \mu \geq 0.$$

In words, a lost car is never worth more than its margin, and plant capacity is worth at least as much as any car it can make. In our example, $\pi = \mu = 4$ satisfies the KKT conditions and complementary slackness, and the dual value $4\cdot 120 + 4\cdot 110 - 4\cdot 160 = 280$ equals the primal value (strong duality). One more unit of capacity saves \$4k.

Since $t$ appears only on the right-hand side, the optimal loss $z(t)$ is convex and piecewise linear in $t$. In our example $z(t) = \max(0, 200t - 120)$, and TTS = 0.6 is exactly the breakpoint where $z$ leaves zero; the TTS LP finds it in one solve. Since car counts are integers, the LP is a continuous relaxation, but with thousands of cars the rounding gap is negligible.

## 5. Strengths and weaknesses

The main strength is that no probabilities of rare events are needed, only data Ford already has. It is also prescriptive: the optimal $y$ and $l$ are the contingency plan, not just a risk score. The model is small and easy to explain to managers, and TTS turns an unreliable input (the supplier-reported TTR) into an output.

On the weak side, there are no time periods, so production late in the window may serve early demand, and lead times are ignored. Free rerouting and a perfect response make the loss a lower bound. Only lost sales are priced; with zero production, holding and expediting costs the plan may use all stock and capacity, although adding these as linear costs would keep it an LP. Each node has one known TTR and is disrupted alone, so joint disruptions must be listed by hand, and the BOM and TTR data are weakest at lower tiers. Finally, the TTS LP is unbounded if spare capacity fully covers the node, so a cap on $t$ is needed.

## 6. Practical solvability

Each scenario is one sparse LP, solvable in polynomial time by interior-point (barrier) methods, and a full study solves about 4,500 of them. Ford ran them in a decision support system with a Java–CPLEX engine and reran them as inventory changed, which the authors credit to the tractability of the LPs [2, pp. 16–18]. Scenarios differ only in which $u_j = 0$, so we think dual simplex could warm-start each solve from the previous one. The paper gives no solve times, and the limit is the data and the assumptions, not the computation.

## References

[1] Simchi-Levi, D., Schmidt, W., Wei, Y., Zhang, P. Y., Combs, K., Ge, Y., Gusikhin, O., Sanders, M. & Zhang, D. (2015). Identifying risks and mitigating disruptions in the automotive supply chain. *Interfaces*, 45(5), 375–390. doi:10.1287/inte.2015.0804.

[2] Author's final manuscript of [1], hdl.handle.net/1721.1/101782 (page numbers refer to this version).

[3] INFORMS (2014). 2014 Wagner Prize press release, informs.org.
