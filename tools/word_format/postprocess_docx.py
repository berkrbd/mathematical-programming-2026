"""Post-process a pandoc docx so it matches the Part II report layout."""
import sys, zipfile, shutil, copy
from lxml import etree
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
ns = {"w": W, "m": M}
q = lambda t: "{%s}%s" % (W, t)

def el(tag, **attrs):
    e = etree.Element(q(tag))
    for k, v in attrs.items():
        e.set(q(k), v)
    return e

def ppr(p):
    x = p.find(q("pPr"))
    if x is None:
        x = el("pPr"); p.insert(0, x)
    return x

def setsp(p, **kw):
    pp = ppr(p)
    for o in pp.findall(q("spacing")): pp.remove(o)
    s = el("spacing", **kw)
    # spacing must come after pStyle/keepNext
    idx = 0
    for i, c in enumerate(pp):
        if c.tag in (q("pStyle"), q("keepNext"), q("keepLines")): idx = i + 1
    pp.insert(idx, s)

def jc(p, v):
    pp = ppr(p)
    for o in pp.findall(q("jc")): pp.remove(o)
    pp.append(el("jc", val=v))

def runsz(p, sz):
    for r in p.iter(q("r")):
        rp = r.find(q("rPr"))
        if rp is None:
            rp = el("rPr"); r.insert(0, rp)
        for o in rp.findall(q("sz")): rp.remove(o)
        rp.append(el("sz", val=str(sz)))

def text(p):
    return "".join(p.itertext())

def style(p):
    s = p.find("w:pPr/w:pStyle", ns)
    return s.get(q("val")) if s is not None else None


ORDER = {
 "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
 "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath",
 "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription",
 "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
}
def normalize(root):
    for tag, order in ORDER.items():
        idx = {n: i for i, n in enumerate(order.split())}
        for e in root.iter(q(tag)):
            kids = list(e)
            seen = {}
            for k in kids:  # drop duplicate singletons, keep last
                seen[k.tag] = k
            kids = [k for k in kids if seen[k.tag] is k]
            kids.sort(key=lambda k: idx.get(etree.QName(k).localname, 999))
            for k in list(e): e.remove(k)
            for k in kids: e.append(k)

def main(src, dst, widths=None):
    tcount = [0]
    shutil.copy(src, dst)
    z = zipfile.ZipFile(src)
    root = etree.fromstring(z.read("word/document.xml"))
    body = root.find(q("body"))
    paras = list(body)
    in_refs = False
    for i, p in enumerate(paras):
        if p.tag == q("p"):
            st = style(p); t = text(p)
            if st == "Heading1":
                jc(p, "center")
                # subtitle = next paragraph
                nxt = p.getnext()
                while nxt is not None and nxt.tag != q("p"): nxt = nxt.getnext()
                setsp(nxt, after="240"); jc(nxt, "center")
            if st == "Heading2":
                in_refs = t.strip() == "References"
                continue
            if in_refs and st in ("BodyText", "FirstParagraph"):
                setsp(p, after="60", line="240", lineRule="auto"); runsz(p, 19)
            if t.startswith(("Table ",)) and p.getnext() is not None and p.getnext().tag == q("tbl"):
                pp = ppr(p)
                for c in list(pp): pp.remove(c)
                pp.append(el("pStyle", val="BodyText")); pp.append(el("keepNext"))
                pp.append(el("spacing", before="100", after="60"))
                runsz(p, 20)
            if t.startswith(("Note:",)):
                runsz(p, 19); setsp(p, before="40", after="100")
        elif p.tag == q("tbl"):
            tp = p.find(q("tblPr"))
            wl = widths[tcount[0]] if widths and tcount[0] < len(widths) else None
            tcount[0] += 1
            if wl:
                g = p.find(q("tblGrid"))
                for c in list(g): g.remove(c)
                for w_ in wl: g.append(el("gridCol", w=str(w_)))
            for c in list(tp):
                if c.tag not in (q("tblStyle"),): tp.remove(c)
            tp.append(el("tblW", type="auto", w="0")); tp.append(el("jc", val="center"))
            look = el("tblLook", firstRow="1", lastRow="0", firstColumn="0", lastColumn="0", noHBand="0", noVBand="0", val="0020")
            tp.append(look)
            b = el("tblBorders")
            for side in ("top", "bottom", "insideH"):
                b.append(el(side, val="single", sz="4", color="B0B0B0"))
            tp.append(b)
            for ri, tr in enumerate(p.findall(q("tr"))):
                trp = tr.find(q("trPr"))
                if trp is None:
                    trp = el("trPr"); tr.insert(0, trp)
                trp.append(el("cantSplit"))
                for tc in tr.findall(q("tc")):
                    tcp = tc.find(q("tcPr"))
                    if tcp is None:
                        tcp = el("tcPr"); tc.insert(0, tcp)
                    if wl:
                        for o in tcp.findall(q("tcW")): tcp.remove(o)
                        ci = list(tr.findall(q("tc"))).index(tc)
                        tcp.insert(0, el("tcW", type="dxa", w=str(wl[ci])))
                    tcp.append(el("vAlign", val="center"))
                    if ri == 0: tcp.append(el("shd", fill="E6E6E6"))
                    nrows = len(p.findall(q("tr")))
                    for cp in tc.findall(q("p")):
                        if ri < nrows - 1:
                            ppr(cp).append(el("keepNext"))
                        setsp(cp, after="40", before="40", line="240", lineRule="auto")
                        runsz(cp, 20)
                        if ri == 0:
                            for r in cp.iter(q("r")):
                                rp = r.find(q("rPr"))
                                if rp.find(q("b")) is None: rp.insert(0, el("b"))
    normalize(root)
    out = zipfile.ZipFile(dst + ".tmp", "w", zipfile.ZIP_DEFLATED)
    for it in z.infolist():
        data = z.read(it.filename)
        if it.filename == "word/document.xml":
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        out.writestr(it, data)
    out.close(); shutil.move(dst + ".tmp", dst)

import json
main(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else None)
