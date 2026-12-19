"""Builds Part_I_Report_SimchiLevi2015.pdf (two pages) with ReportLab.

Display equations are rendered with matplotlib mathtext (STIX fonts) into
high-resolution PNGs. Requires: reportlab, matplotlib.
Run: python build_report.py
"""
import os
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (Image, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle, KeepTogether)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Part_I_Report_SimchiLevi2015.pdf")
EQDIR = tempfile.mkdtemp(prefix="eq_")
TEAL = colors.HexColor("#1f5f6b")
BOX = colors.HexColor("#eef3f4")

matplotlib.rcParams["mathtext.fontset"] = "stix"
_n = [0]


def eq(latex, size=10.5, scale=1.0):
    """Render one mathtext string; return a ReportLab Image at true size."""
    _n[0] += 1
    fn = os.path.join(EQDIR, "eq%03d.png" % _n[0])
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, "$" + latex + "$", fontsize=size)
    dpi = 600
    fig.savefig(fn, dpi=dpi, bbox_inches="tight", pad_inches=0.012, transparent=True)
    plt.close(fig)
    from PIL import Image as PI
    w, h = PI.open(fn).size
    return Image(fn, width=w / dpi * 72 * scale, height=h / dpi * 72 * scale)


body = ParagraphStyle("body", fontName="Times-Roman", fontSize=9.8, leading=12.6,
                      alignment=TA_JUSTIFY, spaceAfter=3)
small = ParagraphStyle("small", parent=body, fontSize=8, leading=9.6, spaceAfter=1)
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=16, leading=19,
                    textColor=TEAL, spaceAfter=3)
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.6, leading=13,
                    textColor=TEAL, spaceBefore=4, spaceAfter=2)
boxtitle = ParagraphStyle("bt", parent=body, fontName="Times-Bold", spaceAfter=0)


def P(t, s=body):
    return Paragraph(t, s)


def lp_box(title, rows, note=None):
    """rows: list of (label, latex, quantifier-latex or '')."""
    data = [[P(title, boxtitle), "", ""]]
    for lab, ex, q in rows:
        data.append([P(lab, body), eq(ex), eq(q) if q else ""])
    if note:
        data.append([P(note, small), "", ""])
    t = Table(data, colWidths=[2.0 * cm, 9.3 * cm, 6.0 * cm], hAlign="LEFT")
    st = [("BACKGROUND", (0, 0), (-1, -1), BOX),
          ("SPAN", (0, 0), (-1, 0)),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("ALIGN", (1, 1), (1, -1), "LEFT"),
          ("TOPPADDING", (0, 0), (-1, -1), 0.6),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 0.6),
          ("LEFTPADDING", (0, 0), (-1, -1), 6)]
    if note:
        st.append(("SPAN", (0, len(data) - 1), (-1, len(data) - 1)))
    t.setStyle(TableStyle(st))
    return KeepTogether([t])


def header_footer(c, doc):
    c.saveState()
    w, h = A4
    c.setFont("Helvetica-Bold", 7.5)
    c.setFillColor(TEAL)
    c.drawString(1.8 * cm, h - 1.15 * cm, "IE415 / IE515  |  MATHEMATICAL PROGRAMMING")
    c.setFont("Helvetica", 7.5)
    c.drawRightString(w - 1.8 * cm, h - 1.15 * cm, "FALL 2026  /  PART I")
    c.setStrokeColor(TEAL)
    c.setLineWidth(0.6)
    c.line(1.8 * cm, h - 1.3 * cm, w - 1.8 * cm, h - 1.3 * cm)
    c.setStrokeColor(colors.lightgrey)
    c.line(1.8 * cm, 1.25 * cm, w - 1.8 * cm, 1.25 * cm)
    c.setFillColor(colors.grey)
    c.drawString(1.8 * cm, 0.85 * cm, "Part I  |  Mathematical model assessment")
    c.drawRightString(w - 1.8 * cm, 0.85 * cm, "%d / 2" % doc.page)
    c.restoreState()


bullet = ParagraphStyle("bullet", parent=body, leftIndent=12, bulletIndent=2, spaceAfter=1.5)


def B(t):
    return Paragraph(t, bullet, bulletText="\u2022")


S = []
S.append(P("Disruption risk at Ford: TTR and TTS linear programs", h1))
S.append(P("Paper: Simchi-Levi et al. (2015), <i>Interfaces</i> 45(5), 375&#8211;390 [1, 2] | Group: Resul and Eray"))

S.append(P("1. Background", h2))
S.append(P(
    "Ford has over 50 plants and about 4,400 Tier 1 supplier sites [2, p. 2]. Rare disruptions such as the 2011 "
    "Thailand floods are costly, but their probabilities cannot be estimated reliably. The authors therefore ask "
    "a different question: <i>if a node is down for a given time, how much does Ford lose after reacting in the "
    "best way?</i> A node is a part or process at one site. The answer comes from one linear program (LP) per "
    "node. At Ford this found 2,600 sites with nonzero impact (up to $2.5 billion), 1,500 of them not prioritized "
    "before [2, pp. 19&#8211;20]. The work won the 2014 INFORMS Wagner Prize [3]."))

S.append(P("2. The model [2, Appendices A and B]", h2))
S.append(P(
    "<b>Single-tier time-to-recover (ST-TTR) LP.</b> One LP is solved for each disruption scenario <i>n</i> "
    "(index dropped below). Notation:"))
_rows = [
    ("<i>A</i>, <i>V</i>", "plants (supplier sites) and final products (vehicles)", "sets"),
    ("<i>F</i>", "plant-vehicle links still working in the scenario", "set"),
    ("<i>t</i>", "time to recover (TTR) of the disrupted node", "weeks, given"),
    ("<i>c<sub>i</sub></i>", "production capacity of plant <i>i</i>", "vehicles/week"),
    ("<i>d<sub>j</sub></i>", "demand for vehicle <i>j</i>", "vehicles/week"),
    ("<i>s<sub>j</sub></i>", "finished-goods inventory of vehicle <i>j</i>", "vehicles"),
    ("<i>f<sub>j</sub></i>", "impact of one lost unit, e.g. profit margin", "$/vehicle"),
    ("<i>y<sub>ij</sub></i>", "production of <i>j</i> at plant <i>i</i> during the disruption", "variable, &#8805; 0"),
    ("<i>l<sub>j</sub></i>", "lost demand for <i>j</i> during the disruption", "variable, &#8805; 0"),
]
_cell = ParagraphStyle("cell", parent=body, fontSize=9, leading=12.4, spaceAfter=0, alignment=0)
_hdr = ParagraphStyle("hdr", parent=_cell, fontName="Times-Bold")
_data = [[P("Symbol", _hdr), P("Meaning", _hdr), P("Type / unit", _hdr)]] + \
        [[P(a, _cell), P(b, _cell), P(c, _cell)] for a, b, c in _rows]
_t = Table(_data, colWidths=[2.0 * cm, 10.6 * cm, 4.3 * cm], hAlign="LEFT")
_t.setStyle(TableStyle([
    ("LINEABOVE", (0, 0), (-1, 0), 0.8, TEAL), ("LINEBELOW", (0, 0), (-1, 0), 0.5, TEAL),
    ("LINEBELOW", (0, -1), (-1, -1), 0.8, TEAL),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BOX]),
    ("TOPPADDING", (0, 0), (-1, -1), 0.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
S.append(_t)
S.append(Spacer(1, 4))
S.append(lp_box("ST-TTR", [
    ("minimize", r"\sum_{j\in V} f_j\, l_j", r"\mathrm{weighted\ lost\ sales}"),
    ("subject to", r"\sum_{i:(i,j)\in F} y_{ij} + l_j \;\geq\; d_j\, t - s_j", r"\forall j\in V \quad \mathrm{(demand)}"),
    ("", r"\sum_{j:(i,j)\in F} y_{ij} \;\leq\; c_i\, t", r"\forall i\in A \quad \mathrm{(capacity)}"),
    ("", r"y,\; l \geq 0", ""),
]))
S.append(Spacer(1, 3))
S.append(P(
    "<i>d<sub>j</sub>t</i> is the demand during the disruption and <i>c<sub>i</sub>t</i> the capacity, so both "
    "sides are in vehicles. <b>Multi-tier (MT) extension.</b> The real network follows the bill of materials. "
    "Node production <i>u<sub>j</sub></i> and flows <i>y<sub>ij</sub></i> from node <i>i</i> to node <i>j</i> "
    "are linked by three new constraints:"))
S.append(lp_box("MT-TTR: new constraints (demand and capacity as in ST)", [
    ("", r"u_j \;\leq\; \sum_{i\in P_{jk}} y_{ij}/r_{kj}", r"\forall\ \mathrm{part\ type}\ k\ \mathrm{of}\ j \quad \mathrm{(BOM)}"),
    ("", r"\sum_{j} y_{ij} \;\leq\; u_i + s_i", r"\forall i \quad \mathrm{(outflow)}"),
    ("", r"u_j = 0", r"\forall j\in S^{(n)} \quad \mathrm{(disrupted)}"),
]))
S.append(Spacer(1, 3))
S.append(P(
    "<i>r<sub>kj</sub></i> is the number of type-<i>k</i> parts per unit of <i>j</i>, so the scarcest part limits "
    "output. <b>Time-to-survive (TTS) LP.</b> Make <i>t</i> a variable, drop <i>l</i> (no lost demand allowed) and "
    "maximize <i>t</i> subject to the MT constraints. The model stays linear because <i>t</i> is multiplied only "
    "by data. If TTS &lt; TTR, demand will be lost and the node needs attention."))

S.append(P("3. Our example (not Ford data)", h2))
S.append(P(
    "One plant, 80 cars/week, TTR = 2 weeks. Sedan and SUV: demand 70 and 60/week, inventory 20 and 10, "
    "margin $4k and $6k. The LP is min 4<i>l<sub>S</sub></i> + 6<i>l<sub>U</sub></i> s.t. <i>y<sub>S</sub></i> + "
    "<i>l<sub>S</sub></i> &#8805; 120, <i>y<sub>U</sub></i> + <i>l<sub>U</sub></i> &#8805; 110, "
    "<i>y<sub>S</sub></i> + <i>y<sub>U</sub></i> &#8804; 160. HiGHS: <i>y<sub>U</sub></i> = 110, "
    "<i>y<sub>S</sub></i> = 50, <i>l<sub>S</sub></i> = 70, loss $280k (the SUV is protected first). The TTS LP "
    "gives <i>t</i>* = 0.6 weeks, well below the TTR of 2."))

S.append(P("4. Duality and optimality (our analysis)", h2))
B_ = [
    "<b>Optimum exists.</b> <i>y</i> = 0, <i>l<sub>j</sub></i> = max(0, <i>d<sub>j</sub>t</i> &#8722; "
    "<i>s<sub>j</sub></i>) is always feasible and the objective is &#8805; 0, so every scenario has an optimal vertex.",
    "<b>Lagrangian dual.</b> With multipliers <i>&#960;<sub>j</sub></i> &#8805; 0 (demand) and "
    "<i>&#956;<sub>i</sub></i> &#8805; 0 (capacity), minimizing the Lagrangian over <i>y</i>, <i>l</i> &#8805; 0 "
    "gives:",
]
for b in B_:
    S.append(B(b))
S.append(lp_box("Dual of ST-TTR", [
    ("maximize", r"\sum_{j} \pi_j\,(d_j t - s_j) \;-\; \sum_{i} \mu_i\, c_i t", ""),
    ("subject to", r"\pi_j \leq f_j,\qquad \pi_j \leq \mu_i,\qquad \pi,\mu \geq 0", r"\forall j,\ \forall (i,j)\in F"),
]))
S.append(Spacer(1, 3))
for b in [
    "<b>Meaning.</b> A lost car is never worth more than its margin; a plant's capacity is worth at least as much "
    "as any car it can make. In our example <i>&#960;</i> = <i>&#956;</i> = 4 satisfies KKT and complementary "
    "slackness, and the dual value 4&#183;120 + 4&#183;110 &#8722; 4&#183;160 = 280 equals the primal "
    "(strong duality): one more unit of capacity saves $4k.",
    "<b>TTS as a breakpoint.</b> <i>t</i> appears only on the right-hand side, so the optimal loss "
    "<i>z</i>(<i>t</i>) is convex and piecewise linear. Here <i>z</i>(<i>t</i>) = max(0, 200<i>t</i> &#8722; 120): "
    "TTS = 0.6 is where it leaves zero, and the TTS LP finds it in one solve.",
    "<b>Relaxation.</b> Car counts are integers, so the LP is the continuous relaxation of an integer model; with "
    "thousands of cars the rounding gap is negligible.",
]:
    S.append(B(b))

S.append(P("5. Strengths and weaknesses (our view)", h2))
S.append(P("<b>Strengths</b>", body))
for b in [
    "Needs no probabilities of rare events, only data Ford already has.",
    "Prescriptive: the optimal <i>y</i> and <i>l</i> are the contingency plan, not just a score.",
    "Small and transparent: in ST an objective and two constraint families; easy to explain to managers.",
    "TTS turns an unreliable input (supplier-reported TTR) into an output.",
]:
    S.append(B(b))
S.append(P("<b>Weaknesses</b>", body))
for b in [
    "No time periods: production late in the window may serve early demand; lead times are ignored.",
    "Optimistic: free rerouting and a perfect response, so the loss is a lower bound on the real loss.",
    "Only lost sales are priced: production, inventory holding and expediting costs are zero, so the plan "
    "may use every unit of stock and capacity. Adding them as linear cost terms would keep it an LP (our point).",
    "One known TTR per node and one node at a time; joint disruptions must be listed by hand.",
    "Results depend on BOM and TTR data, which are weakest at lower tiers.",
    "The TTS LP is unbounded if spare capacity covers the node fully; a cap on <i>t</i> is needed (our point).",
]:
    S.append(B(b))

S.append(P("6. Is it practically solvable?", h2))
S.append(P(
    "Yes. Each scenario is one sparse LP, solvable in polynomial time by interior-point (barrier) methods, and a "
    "full study solves about 4,500 of them. Ford ran the models in a decision support system with a Java&#8211;CPLEX "
    "engine and reran them as inventory changed; the authors credit this to the tractability of the LPs "
    "[2, pp. 16&#8211;18]. Scenarios differ only in which <i>u<sub>j</sub></i> = 0, so dual simplex could "
    "warm-start each from the last (our suggestion). The paper gives no solve times. The limit is data and "
    "assumptions, not computation."))

S.append(P("References", h2))
S.append(P(
    "[1] Simchi-Levi, D., Schmidt, W., Wei, Y., Zhang, P. Y., Combs, K., Ge, Y., Gusikhin, O., Sanders, M., "
    "&amp; Zhang, D. (2015). Identifying risks and mitigating disruptions in the automotive supply chain. "
    "<i>Interfaces</i>, 45(5), 375&#8211;390. doi:10.1287/inte.2015.0804.", small))
S.append(P("[2] Author's final manuscript of [1], hdl.handle.net/1721.1/101782; page numbers refer to this version.", small))
S.append(P("[3] INFORMS (2014). 2014 Wagner Prize press release, informs.org.", small))

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                        topMargin=1.6 * cm, bottomMargin=1.5 * cm,
                        title="Part I - Disruption risk exposure at Ford (Simchi-Levi et al. 2015)",
                        author="IE415 / IE515 project group")
doc.build(S, onFirstPage=header_footer, onLaterPages=header_footer)
print(OUT)
