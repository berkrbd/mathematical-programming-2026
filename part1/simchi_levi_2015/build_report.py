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
    return t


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


S = []
S.append(P("Disruption risk exposure at Ford: time-to-recover and time-to-survive LPs", h1))
S.append(P("Model review: Simchi-Levi et al. (2015) [1, 2] | Group: Resul and Eray"))

S.append(P("1. Background and problem definition", h2))
S.append(P(
    "Ford operates more than 50 plants that use about 35 billion parts per year to build six million "
    "vehicles; its 1,400 Tier 1 suppliers operate 4,400 manufacturing sites, with up to 10 supplier tiers "
    "[2, p. 2]. Disruptions such as the 2011 Thailand floods are rare but costly, and their probabilities are "
    "hard to estimate. Legacy practice therefore monitored a few high-spend suppliers, while a classical "
    "risk analysis of all sites was estimated to take two to three years [2, p. 6]. Simchi-Levi et al. "
    "reverse the order of analysis: they first measure the <i>impact</i> of losing a node, regardless of "
    "cause, by computing the firm's optimal response with a linear program (LP), and only then spend "
    "effort on probabilities for the exposed nodes. A node is a part or process at a supplier or Ford "
    "site; an edge is a material flow. The work received the 2014 INFORMS Daniel H. Wagner Prize for "
    "Excellence in Operations Research Practice [3]."))

S.append(P("2. Mathematical formulation", h2))
S.append(P(
    "<b>Single-tier time-to-recover (TTR) model</b> [2, App. A]. Plants <i>i</i> &#8712; <i>A</i> build "
    "vehicles <i>j</i> &#8712; <i>V</i>. In scenario <i>n</i>, <i>F</i><super>(n)</super> is the set of "
    "plant-product edges still alive and <i>t</i><super>(n)</super> is the node's TTR, a <i>given</i> "
    "duration. Parameters: capacity <i>c<sub>i</sub></i> per unit time, demand <i>d<sub>j</sub></i> per "
    "unit time, finished-goods inventory <i>s<sub>j</sub></i>, and impact <i>f<sub>j</sub></i> of one lost "
    "unit (e.g. profit margin). Decisions: cumulative production <i>y<sub>ij</sub></i> over the TTR and lost "
    "demand <i>l<sub>j</sub></i>, both continuous."))
S.append(lp_box("Model ST-TTR (one LP per disruption scenario n)", [
    ("minimize", r"\sum_{j\in V} f_j\, l_j^{(n)}", ""),
    ("subject to", r"\sum_{i:(i,j)\in F^{(n)}} y_{ij}^{(n)} + l_j^{(n)} \;\geq\; d_j\, t^{(n)} - s_j",
     r"\forall j\in V \quad \mathrm{(demand)}"),
    ("", r"\sum_{j:(i,j)\in F^{(n)}} y_{ij}^{(n)} \;\leq\; c_i\, t^{(n)}",
     r"\forall i\in A \quad \mathrm{(capacity)}"),
    ("", r"y_{ij}^{(n)} \geq 0,\quad l_j^{(n)} \geq 0", ""),
]))
S.append(Spacer(1, 3))
S.append(P(
    "The optimal value is the scenario's performance impact (PI); dividing by the largest PI gives the "
    "risk-exposure index. At Ford each scenario removes one node, so the LP is solved once per node. "
    "<b>Multi-tier (MT) extension.</b> Production <i>u<sub>j</sub></i> of every node and flows "
    "<i>y<sub>ij</sub></i> along the bill of materials (BOM) replace plant-product production; "
    "<i>P<sub>jk</sub></i> holds the upstream nodes of part type <i>k</i>, <i>r<sub>kj</sub></i> is the "
    "number of type-<i>k</i> parts per unit of <i>j</i>, <i>S</i><super>(n)</super> are the disrupted nodes, "
    "<i>V<sub>j</sub></i> the final nodes of vehicle type <i>j</i> and <i>A</i><sub>&#945;</sub> the nodes "
    "made at site &#945;."))
S.append(lp_box("Model MT-TTR", [
    ("minimize", r"\sum_{j\in V} f_j\, l_j", ""),
    ("subject to", r"u_j - \sum_{i\in P_{jk}} y_{ij}/r_{kj} \;\leq\; 0",
     r"\forall k\in N^-(j),\ j\in D \quad \mathrm{(M1\ BOM)}"),
    ("", r"\sum_{j\in N^+(i)} y_{ij} - u_i \;\leq\; s_i", r"\forall i\in U \quad \mathrm{(M2\ outflow)}"),
    ("", r"u_j = 0", r"\forall j\in S^{(n)} \quad \mathrm{(M3\ disruption)}"),
    ("", r"l_j + \sum_{k\in V_j} u_k \;\geq\; d_j\, t^{(n)}", r"\forall j\in V \quad \mathrm{(M4\ demand)}"),
    ("", r"\sum_{k\in A_\alpha} u_k \;\leq\; c_\alpha\, t^{(n)}", r"\forall \alpha\in A \quad \mathrm{(M5\ capacity)}"),
    ("", r"l,\; u,\; y \geq 0", ""),
]))
S.append(Spacer(1, 3))
S.append(P(
    "(M1) lets the scarcest input limit output and (M2) bounds outflow by production plus inventory. "
    "<b>Time-to-survive (TTS) model</b> [2, App. B]. The horizon becomes a decision variable and no loss "
    "is allowed:"))
S.append(lp_box("Model TTS", [
    ("maximize", r"t^{(n)}", ""),
    ("subject to", r"\mathrm{(M1)\!-\!(M3)},\qquad \sum_{k\in V_j} u_k \geq d_j\, t^{(n)}\ \ \forall j\in V,"
                   r"\qquad \sum_{k\in A_\alpha} u_k \leq c_\alpha\, t^{(n)}\ \ \forall \alpha\in A", ""),
    ("", r"u,\; y,\; t^{(n)} \geq 0", ""),
]))
S.append(Spacer(1, 3))
S.append(P(
    "Since <i>t</i> multiplies only constants, the model stays linear and one LP replaces a search over many "
    "TTR values. If TTS &gt; TTR, the firm survives the disruption without lost demand; nodes with small TTS "
    "need accurate TTR data from the supplier. All models are LPs with continuous variables; there are no "
    "integer variables. The authors also give a lexicographic procedure that returns a Pareto-efficient "
    "allocation when the TTR is only known to lie in a ranked finite set [2, App. A]."))

S.append(P("3. Interpretation of reported results", h2))
S.append(P(
    "Of 4,534 sites analysed, 2,773 had zero impact and 408 very high impact [2, Fig. 2]. The model found "
    "2,600 Tier 1 sites with nonzero vehicle-volume impact, up to $2.5 billion in lost revenue, including "
    "1,500 sites that the legacy process had not prioritized; over 400 monitored sites had insignificant "
    "exposure. It also flagged a low-cost sensor with high vehicle exposure [2, pp. 19&#8211;21]. Impact "
    "was not correlated with spend [2, Fig. 3]. The figures are masked company data, not an independent audit."))

S.append(P("4. Strengths and limitations (our view)", h2))
S.append(P(
    "<b>Strengths.</b> The model avoids the weakest input, the probability of rare events, and asks a "
    "question that data can answer. It is prescriptive: the optimal <i>y</i> and <i>l</i> form a contingency "
    "plan, not only a score. The LPs are transparent (objective plus two constraint families in ST), easy to "
    "explain to procurement staff, and scale to the full network. TTS turns an uncertain parameter into "
    "an output that tells managers where TTR accuracy matters. Dual values come for free and price scarce "
    "capacity or inventory; the paper does not report them, so this is our addition."))
S.append(P(
    "<b>Limitations.</b> (i) <i>No time dimension:</i> quantities are cumulative over <i>t</i>, so the model "
    "assumes that production late in the window can serve demand early in it, and lead times are ignored "
    "by assumption. (ii) <i>Optimistic response:</i> rerouting and changeover costs are set to zero, flexibility "
    "on all live edges is instant, and Ford is assumed to react optimally; the PI is therefore a lower "
    "bound on the real loss. (iii) <i>Deterministic scenarios:</i> one known TTR per node and single-node "
    "removal; correlated disruptions (a regional flood) must be listed by hand, and the Pareto procedure "
    "covers only a finite TTR set. (iv) <i>Linear loss:</i> each lost unit costs <i>f<sub>j</sub></i>; lost market "
    "share or contract penalties are excluded (the authors mention a convex extension). (v) <i>Data:</i> "
    "results rely on BOM, routing, inventory and supplier-reported TTR data, which are weakest exactly at "
    "lower tiers. (vi) In TTS, a node whose loss is fully covered by spare capacity gives an unbounded LP, "
    "so an upper limit on <i>t</i> is needed in practice; this point is ours."))

S.append(P("5. Our illustrative instance", h2))
S.append(P(
    "One plant with capacity 80 vehicles/week remains for a TTR of 2 weeks. Sedan and SUV demands are 70 "
    "and 60 per week, inventories 20 and 10, and losses $4k and $6k per unit (our numbers, not Ford data). "
    "The ST LP is min 4<i>l<sub>S</sub></i> + 6<i>l<sub>U</sub></i> s.t. <i>y<sub>S</sub></i> + "
    "<i>l<sub>S</sub></i> &#8805; 120, <i>y<sub>U</sub></i> + <i>l<sub>U</sub></i> &#8805; 110, "
    "<i>y<sub>S</sub></i> + <i>y<sub>U</sub></i> &#8804; 160. HiGHS gives <i>y<sub>U</sub></i> = 110, "
    "<i>y<sub>S</sub></i> = 50, <i>l<sub>S</sub></i> = 70 and a loss of $280k: scarce capacity protects the "
    "SUV first. The capacity dual is $4k per vehicle while the total over the window is between 110 and "
    "230; below 110 it rises to $6k, and above 230 it is zero. The TTS LP gives <i>t</i>* = 0.6 weeks "
    "(130<i>t</i> &#8722; 30 &#8804; 80<i>t</i>), so TTR = 2 &gt; TTS = 0.6 and mitigation is needed."))

S.append(P("6. Practical solvability and conclusion", h2))
S.append(P(
    "Each scenario is one sparse LP, solvable in polynomial time by interior-point methods and in practice "
    "quickly by simplex. Size grows linearly with nodes and BOM edges, and a full study solves one LP per "
    "node (about 4,500 for the Tier 1 sites). Consecutive scenarios differ only in which <i>u<sub>j</sub></i> "
    "are fixed to zero, so dual simplex can warm-start from the previous basis; this is our suggestion. "
    "Ford integrated the models into a decision support system (SQL Server, a Java graph ETL, a Java&#8211;CPLEX "
    "risk model and Tableau) and its specialists reran them regularly as inventory changed; the authors "
    "credit this frequency to the tractability of the LPs [2, pp. 16&#8211;18]. The paper reports no solve "
    "times, so we cannot quote them. We judge the model practically solvable and already proven in use; "
    "its accuracy, not its solvability, is limited by data quality and by assumptions (i)&#8211;(iii)."))

S.append(P("References", h2))
S.append(P(
    "[1] Simchi-Levi, D., Schmidt, W., Wei, Y., Zhang, P. Y., Combs, K., Ge, Y., Gusikhin, O., Sanders, M., "
    "&amp; Zhang, D. (2015). Identifying risks and mitigating disruptions in the automotive supply chain. "
    "<i>Interfaces</i>, 45(5), 375&#8211;390. doi:10.1287/inte.2015.0804.", small))
S.append(P(
    "[2] Author's final manuscript of [1], MIT Open Access Articles, hdl.handle.net/1721.1/101782. Page "
    "numbers in this report refer to this version; the appendix LPs carry no equation numbers.", small))
S.append(P(
    "[3] INFORMS (2014). INFORMS awards Wagner Prize to Ford Motor, researchers for identifying risks, "
    "reducing disruption in auto supply chain. Press release, informs.org.", small))

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                        topMargin=1.6 * cm, bottomMargin=1.5 * cm,
                        title="Part I - Disruption risk exposure at Ford (Simchi-Levi et al. 2015)",
                        author="IE415 / IE515 project group")
doc.build(S, onFirstPage=header_footer, onLaterPages=header_footer)
print(OUT)
