"""Our illustrative single-tier TTR / TTS instance (not Ford data).

Solves the ST time-to-recover LP and the corresponding time-to-survive LP
with HiGHS (via SciPy) and prints the optimal plan, the dual values and the
optimal loss for a range of plant capacities.
Requires: scipy>=1.9
"""
from scipy.optimize import linprog

D = {"Sedan": 70, "SUV": 60}      # weekly demand d_j
S = {"Sedan": 20, "SUV": 10}      # finished-goods inventory s_j
F = {"Sedan": 4, "SUV": 6}        # loss per unit f_j (thousand USD)
TTR = 2.0                         # weeks


def ttr_lp(cap, t=TTR):
    # variables: y_Sedan, y_SUV, l_Sedan, l_SUV
    c = [0, 0, F["Sedan"], F["SUV"]]
    A = [[-1, 0, -1, 0],            # y_S + l_S >= d_S t - s_S
         [0, -1, 0, -1],            # y_U + l_U >= d_U t - s_U
         [1, 1, 0, 0]]              # y_S + y_U <= c t
    b = [-(D["Sedan"] * t - S["Sedan"]), -(D["SUV"] * t - S["SUV"]), cap * t]
    return linprog(c, A_ub=A, b_ub=b, bounds=[(0, None)] * 4, method="highs")


def tts_lp(cap):
    # variables: y_Sedan, y_SUV, t ; maximize t with no lost demand
    A = [[-1, 0, D["Sedan"]], [0, -1, D["SUV"]], [1, 1, -cap]]
    b = [S["Sedan"], S["SUV"], 0]
    return linprog([0, 0, -1], A_ub=A, b_ub=b, bounds=[(0, None)] * 3, method="highs")


if __name__ == "__main__":
    r = ttr_lp(80)
    print("TTR LP: y_S=%.0f y_U=%.0f l_S=%.0f l_U=%.0f  Z*=%.0f k$" % (*r.x, r.fun))
    print("duals (<= form, k$ per unit):", r.ineqlin.marginals)
    for total in [100, 108, 110, 112, 160, 200, 230, 240]:
        print("capacity over horizon %3d -> Z* = %.0f k$" % (total, ttr_lp(total / TTR).fun))
    for t in [0.3, 0.6, 0.8, 1.0, 2.0, 3.0]:
        print("t = %.1f weeks -> z*(t) = %.0f k$  (formula max(0, 200t-120) = %.0f)"
              % (t, ttr_lp(80, t).fun, max(0.0, 200 * t - 120)))
    r = tts_lp(80)
    print("TTS LP: t*=%.2f weeks (y_S=%.0f, y_U=%.0f)" % (r.x[2], r.x[0], r.x[1]))
