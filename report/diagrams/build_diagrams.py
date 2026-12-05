"""
Generate every report diagram as a .drawio file.

    python build_diagrams.py            # all diagrams
    python build_diagrams.py arch seq   # only names containing these words

Export to PNG afterwards with draw.io desktop:
    draw.io.exe -x -f png -s 2 -b 10 -o ../figures/NAME.png NAME.drawio
"""
import sys
from pathlib import Path

from drawio_lib import (ACTOR, BLUE, BOX, DASH_OPEN, DB, EDGE, EDGE_BOTH, EDGE_STRAIGHT, ELLIPSE, FILE,
                        FONT, GREEN, GREY, LAYER, LINE, RBOX, SUB, TEXT, TEXT_L, Diagram, Sequence)

OUT = Path(__file__).parent
DIAGRAMS = {}


def diagram(fn):
    DIAGRAMS[fn.__name__] = fn
    return fn


# =============================================================================
# Chapter 6 -- architecture
# =============================================================================
@diagram
def arch_highlevel():
    d = Diagram("High-Level Architecture", font_scale=1.9, sy=1.3)
    W = 820
    # Presentation
    d.box("Presentation Layer", 0, 0, W, 110, LAYER)
    for i, n in enumerate(["Pipeline Stages", "Visual Review Tools", "Reporting Interface"]):
        d.box(n, 30 + i * 260, 40, 240, 56, SUB)

    # Perception
    d.box("Perception Layer", 0, 140, W, 105, LAYER)
    for i, n in enumerate(["Frame Extraction", "Garment Annotation", "Garment Segmentation",
                           "Pose Estimation"]):
        d.box(n, 20 + i * 199, 177, 182, 58, SUB)

    # Motion
    d.box("Motion Layer", 0, 275, W, 105, LAYER)
    for i, n in enumerate(["Seed Sampling", "Point Tracking", "Trajectory Quality<br>Control"]):
        d.box(n, 50 + i * 250, 312, 220, 56, SUB)

    # Physics
    d.box("Physics and Feature Layer", 0, 410, W, 105, LAYER)
    for i, n in enumerate(["Material Fitting", "Cloth Simulation", "Feature Extraction"]):
        d.box(n, 50 + i * 250, 447, 220, 56, SUB)

    # Decision
    d.box("Decision Layer", 0, 545, W, 105, LAYER)
    d.box("Feature Analysis", 170, 582, 220, 56, SUB)
    d.box("Classifier", 430, 582, 220, 56, SUB)

    # Persistence
    d.box("Data Persistence Layer", 0, 680, W, 205, LAYER)
    names = ["Frames", "Boxes and masks", "Pose landmarks", "Seed points", "Trajectories, QC report",
             "Material fits", "Simulated points", "Features, verdicts"]
    for i, n in enumerate(names):
        r, c = divmod(i, 4)
        d.box(n, 20 + c * 200, 726 + r * 80, 180, 62, DB + "spacingLeft=8;spacingRight=8;")

    # External models: each sits level with the layer that calls it, so every arrow is a short
    # straight line from the layer's edge and no two arrows cross
    X = 860
    d.box("External Pretrained Models", X, 36, 236, 350,
          LAYER + "fillColor=#ffffff;spacingTop=10;spacingLeft=12;spacingRight=12;")
    # model boxes about the size of the boxes inside the layers, each centred on its arrow
    d.box("SAM2.1", X + 18, 151, 200, 50, BOX)
    d.box("MediaPipe Pose", X + 18, 207, 200, 50, BOX)
    d.box("CoTracker3", X + 18, 303, 200, 50, BOX)
    for y in (176, 232, 328):
        d.line(W, y, X + 20, y, style=EDGE_STRAIGHT)

    # layer-to-layer arrows down the middle
    for y1, y2 in [(110, 140), (245, 275), (380, 410), (515, 545)]:
        d.line(410, y1, 410, y2, style=EDGE_STRAIGHT)
    d.line(410, 650, 410, 680, style=EDGE_STRAIGHT + "startArrow=block;startFill=1;")
    return d


# =============================================================================
# Chapter 6 -- sequence diagrams
# =============================================================================
# =============================================================================
# Chapter 4 -- use case diagram
# =============================================================================
UC_BOUNDARY = FONT + "rounded=0;whiteSpace=wrap;html=1;fillColor=none;verticalAlign=top;spacingTop=6;fontSize=12;"
UC_REL = DASH_OPEN + "labelBackgroundColor=#ffffff;fontSize=10;"


@diagram
def usecase_diagram():
    d = Diagram("Use Cases")
    d.box("<b>Cloth-Physics Fake Video Detection System</b>", 150, 0, 440, 640, UC_BOUNDARY)
    ucs = ["Extract<br>Frames", "Annotate<br>Garment Boxes", "Segment<br>Garments", "Extract<br>Body Pose",
           "Track<br>Garment Points", "Simulate Cloth and<br>Compute Features", "Train and Evaluate<br>Classifier",
           "Analyse<br>a Video"]
    ids = [d.box(u, 260, 60 + i * 72, 220, 52, ELLIPSE) for i, u in enumerate(ucs)]
    res = d.box("Researcher", 30, 250, 30, 55, ACTOR)
    usr = d.box("End User", 30, 555, 30, 55, ACTOR)
    for k, u in enumerate(ids[:7]):   # every line leaves the actor from the same point
        d.edge(res, u, "", LINE, exit=(1, 0.3), entry=(0, 0.5))
    d.edge(usr, ids[7], "", LINE, exit=(1, 0.3), entry=(0, 0.5))
    ext = [("SAM2.1", 2, 110), ("MediaPipe Pose", 3, 250), ("CoTracker3", 4, 390)]
    for name, i, ay in ext:
        a = d.box(f"&laquo;system&raquo;<br>{name}", 690, ay, 30, 55, ACTOR)
        d.edge(a, ids[i], "", LINE, exit=(0, 0.3), entry=(1, 0.5))
    return d


@diagram
def usecase_researcher():
    d = Diagram("Researcher Use Cases")
    d.box("<b>Researcher use cases, decomposed</b>", 170, 0, 900, 690, UC_BOUNDARY)
    W, H = 200, 50
    base = ["Extract<br>Frames", "Annotate<br>Garment Boxes", "Segment<br>Garments", "Extract<br>Body Pose",
            "Track<br>Garment Points", "Simulate Cloth and<br>Compute Features", "Train and Evaluate<br>Classifier"]
    b = [d.box(u, 200, 40 + i * 90, W, H, ELLIPSE) for i, u in enumerate(base)]
    res = d.box("Researcher", 30, 300, 30, 55, ACTOR)
    for k, u in enumerate(b):   # every line leaves the actor from the same point
        d.edge(res, u, "", LINE, exit=(1, 0.3), entry=(0, 0.5))
    seed = d.box("Sample<br>Seed Points", 520, 345, W, H, ELLIPSE)
    qc = d.box("Check<br>Tracking Quality", 520, 450, W, H, ELLIPSE)
    fit = d.box("Fit Cloth<br>Material", 520, 545, W, H, ELLIPSE)
    sep = d.box("Analyse Feature<br>Separation", 520, 625, W, H, ELLIPSE)
    rean = d.box("Re-annotate<br>Garments", 840, 130, W, H, ELLIPSE)
    rev = d.box("Review Results<br>Visually", 840, 470, W, H, ELLIPSE)
    lk = d.box("Track with<br>Lucas&ndash;Kanade (CPU)", 840, 375, W, H, ELLIPSE)
    inc = "&laquo;include&raquo;"
    ex = "&laquo;extend&raquo;"
    d.edge(b[4], seed, inc, UC_REL, exit=(1, 0.3), entry=(0, 0.5))
    d.edge(b[4], qc, inc, UC_REL, exit=(1, 0.8), entry=(0, 0.5))
    d.edge(b[5], fit, inc, UC_REL, exit=(1, 0.7), entry=(0, 0.5))
    d.edge(b[6], sep, inc, UC_REL, exit=(1, 0.7), entry=(0, 0.5))
    d.edge(rean, b[1], ex, UC_REL, exit=(0, 0.5), entry=(1, 0.5))
    d.edge(rev, qc, ex, UC_REL, exit=(0, 0.5), entry=(1, 0.5))
    d.edge(lk, b[4], ex, UC_REL, exit=(0, 0.5), entry=(1, 0.5))
    return d


@diagram
def usecase_enduser():
    d = Diagram("End User Use Cases")
    d.box("<b>Analyse a Video, decomposed</b>", 150, 0, 650, 560, UC_BOUNDARY)
    W, H = 200, 50
    usr = d.box("End User", 30, 205, 30, 55, ACTOR)
    an = d.box("<b>Analyse<br>a Video</b>", 200, 205, W, 60, ELLIPSE)
    d.edge(usr, an, "", LINE, exit=(1, 0.3), entry=(0, 0.5))
    inc_names = ["Extract<br>Frames", "Annotate<br>Garment Boxes", "Segment<br>Garments", "Extract<br>Body Pose",
                 "Track<br>Garment Points", "Simulate Cloth and<br>Compute Features", "Classify<br>Video"]
    inc = [d.box(u, 560, 30 + i * 72, W, H, ELLIPSE) for i, u in enumerate(inc_names)]
    for u in inc:
        d.edge(an, u, "&laquo;include&raquo;", UC_REL + "labelPosition=right;", exit=(1, 0.5), entry=(0, 0.5))
    dl = d.box("Download<br>Report", 200, 440, W, H, ELLIPSE)
    d.edge(dl, an, "&laquo;extend&raquo;", UC_REL, exit=(0.5, 0), entry=(0.5, 1))
    for name, i, ay in [("SAM2.1", 2, 40), ("MediaPipe Pose", 3, 190), ("CoTracker3", 4, 340)]:
        a = d.box(f"&laquo;system&raquo;<br>{name}", 880, ay, 30, 55, ACTOR)
        d.edge(a, inc[i], "", LINE, exit=(0, 0.3), entry=(1, 0.5))
    return d


# =============================================================================
# Chapter 6 -- remaining sequence diagrams
# =============================================================================
# =============================================================================
# Chapter 6 -- subsystem architecture
# =============================================================================
@diagram
def arch_perception():
    d = Diagram("Perception Subsystem", font_scale=1.45, sy=1.4)
    d.box("", 0, 0, 720, 285, LAYER)
    ds = d.box("Video dataset<br>real, fake", 20, 52, 85, 65, DB)
    fe = d.box("Frame Extraction", 135, 60, 150, 50, SUB)
    fr = d.box("Frames", 315, 55, 80, 60, DB)
    ga = d.box("Garment Annotation", 425, 60, 150, 50, SUB)
    pj = d.box("Garment<br>boxes", 605, 60, 95, 50, FILE)
    sg = d.box("SAM2.1 Video<br>Segmentation", 425, 200, 150, 50, SUB)
    mk = d.box("Garment masks<br>upper, lower", 605, 192, 95, 65, DB)
    ps = d.box("MediaPipe Pose<br>Estimation", 135, 200, 150, 50, SUB)
    pd = d.box("Pose<br>landmarks", 20, 195, 85, 60, DB)
    d.edge(ds, fe); d.edge(fe, fr); d.edge(fr, ga); d.edge(ga, pj); d.edge(sg, mk); d.edge(ps, pd)
    d.edge(fr, sg, "", EDGE, exit=(0.5, 1), entry=(0.3, 0), points=[(355, 160), (470, 160)])
    d.edge(fr, ps, "", EDGE, exit=(0.5, 1), entry=(0.5, 0), points=[(355, 160), (210, 160)])
    d.edge(pj, sg, "", EDGE, exit=(0.5, 1), entry=(0.7, 0), points=[(652, 160), (530, 160)])
    return d


@diagram
def arch_presentation():
    d = Diagram("Presentation Subsystem", font_scale=1.65, sy=1.6)
    d.box("", 0, 0, 820, 275, LAYER)
    cli = d.box("Pipeline Stages", 20, 60, 170, 50, SUB)
    proc = d.box("Processing Pipeline", 250, 60, 170, 50, GREY)
    st = d.box("Data store", 480, 52.5, 95, 65, DB)  # centred on y = 85, level with its neighbours
    vr = d.box("Visual Review Tools", 630, 60, 170, 50, SUB)
    # the dotted group keeps a 20-unit margin inside the subsystem border on every side
    d.box("Reporting Interface", 20, 148, 780, 107,
          FONT + "rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=none;dashed=1;strokeColor=#6c8ebf;"
          "verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontStyle=1;fontSize=11;")
    up = d.box("Upload Screen", 35, 190, 140, 50, SUB)
    mk = d.box("Mark Garments Screen", 215, 190, 150, 50, SUB)
    an = d.box("Analysis Screen", 405, 190, 150, 50, SUB)
    rs = d.box("Result Screen", 595, 190, 190, 50, SUB)
    d.edge(cli, proc, "", EDGE); d.edge(proc, st, "", EDGE)
    d.edge(st, vr, "", EDGE, exit=(1, 0.5), entry=(0, 0.5))
    d.edge(up, mk, "", EDGE); d.edge(mk, an, "", EDGE); d.edge(an, rs, "", EDGE)
    # as in the perception diagram, each arrow leaves and enters at the centre of an edge and turns
    # only on one shared horizontal channel (y = 132); the two routes never overlap or cross
    d.edge(an, proc, "", EDGE, exit=(0.5, 0), entry=(0.5, 1), points=[(480, 132), (335, 132)])
    d.edge(st, rs, "", EDGE, exit=(0.5, 1), entry=(0.5, 0), points=[(527.5, 132), (690, 132)])
    return d


@diagram
def arch_motion():
    d = Diagram("Motion Subsystem", font_scale=1.45, sy=1.4)
    d.box("", 0, 0, 720, 285, LAYER)
    fr = d.box("Frames", 455, -100, 90, 60, DB)
    mk = d.box("Garment<br>masks", 20, 52, 85, 65, DB)
    ss = d.box("Seed Sampling", 135, 60, 150, 50, SUB)
    sp = d.box("Seed<br>points", 315, 60, 80, 50, FILE)
    tr = d.box("Point Tracking", 425, 60, 150, 50, SUB)
    tj = d.box("Trajectories<br>and visibility", 605, 52, 95, 65, DB)
    qc = d.box("Trajectory Quality<br>Control", 425, 200, 150, 50, SUB)
    rp = d.box("Quality report<br>pass / review", 215, 200, 115, 50, FILE)
    d.edge(mk, ss); d.edge(ss, sp); d.edge(sp, tr); d.edge(tr, tj)
    d.edge(fr, tr, "", EDGE, exit=(0.5, 1), entry=(0.5, 0))
    d.edge(tj, qc, "", EDGE, exit=(0.5, 1), entry=(1, 0.5), points=[(652, 225)])
    d.edge(mk, qc, "", EDGE, exit=(0.5, 1), entry=(0.3, 0), points=[(62, 165), (470, 165)])
    d.edge(qc, rp, "", EDGE, exit=(0, 0.5), entry=(1, 0.5))
    return d


@diagram
def arch_physics():
    d = Diagram("Physics and Feature Subsystem", font_scale=1.45, sy=1.4)
    d.box("", 0, 0, 720, 285, LAYER)
    po = d.box("Pose<br>landmarks", 455, -100, 90, 60, DB)
    tj = d.box("Accepted<br>trajectories", 20, 52, 85, 65, DB)
    mf = d.box("Material Fitting", 135, 60, 150, 50, SUB)
    mt = d.box("Material<br>fits", 315, 60, 80, 50, FILE)
    cs = d.box("Cloth Simulation", 425, 60, 150, 50, SUB)
    sm = d.box("Simulated<br>trajectories", 605, 52, 95, 65, DB)
    fe = d.box("Feature Extraction", 425, 200, 150, 50, SUB)
    nm = d.box("Torso-Length<br>Normalisation", 225, 200, 120, 50, SUB)
    ft = d.box("Feature<br>table", 20, 193, 85, 65, DB)
    d.edge(tj, mf); d.edge(mf, mt); d.edge(mt, cs); d.edge(cs, sm)
    d.edge(po, cs, "", EDGE, exit=(0.5, 1), entry=(0.5, 0))
    d.edge(po, mf, "", EDGE, exit=(0, 0.5), entry=(0.5, 0), points=[(210, -70)])
    d.edge(sm, fe, "", EDGE, exit=(0.5, 1), entry=(1, 0.5), points=[(652, 225)])
    d.edge(tj, fe, "", EDGE, exit=(0.5, 1), entry=(0.3, 0), points=[(62, 160), (470, 160)])
    d.edge(fe, nm, "", EDGE, exit=(0, 0.5), entry=(1, 0.5))
    d.edge(nm, ft, "", EDGE, exit=(0, 0.5), entry=(1, 0.5))
    return d


@diagram
def arch_decision():
    d = Diagram("Decision Subsystem", font_scale=1.45, sy=1.4)
    d.box("", 0, 0, 720, 285, LAYER)
    ri = d.box("Data store", 600, -110, 105, 70, DB)
    ft = d.box("Feature<br>table", 20, 52, 85, 65, DB)
    ag = d.box("Video-Level<br>Aggregation", 135, 60, 150, 50, SUB)
    vf = d.box("Video<br>features", 315, 60, 80, 50, FILE)
    cl = d.box("Classifier", 425, 60, 150, 50, SUB)
    vd = d.box("Verdict and<br>confidence", 605, 60, 95, 50, FILE)
    sa = d.box("Separation Analysis", 135, 200, 150, 50, SUB)
    sr = d.box("Separation<br>report", 20, 200, 85, 50, FILE)
    ev = d.box("Evaluation", 425, 200, 150, 50, SUB)
    er = d.box("Evaluation<br>report", 605, 200, 95, 50, FILE)
    d.edge(ft, ag); d.edge(ag, vf); d.edge(vf, cl); d.edge(cl, vd)
    d.edge(vd, ri, "", EDGE, exit=(0.5, 0), entry=(0.5, 1))
    d.edge(vf, sa, "", EDGE, exit=(0.5, 1), entry=(0.5, 0), points=[(355, 160), (210, 160)])
    d.edge(sa, sr, "", EDGE, exit=(0, 0.5), entry=(1, 0.5))
    d.edge(cl, ev, "", EDGE, exit=(0.5, 1), entry=(0.5, 0))
    d.edge(ev, er, "", EDGE, exit=(1, 0.5), entry=(0, 0.5))
    return d


@diagram
def arch_persistence():
    d = Diagram("Data Persistence Subsystem", font_scale=1.45, sy=1.4)
    d.box("", 0, 0, 720, 285, LAYER)
    root = d.box("Data<br>store", 20, 100, 85, 65, DB)
    real = d.box("Real videos", 150, 70, 120, 40, BLUE)
    fake = d.box("AI-generated<br>videos", 150, 160, 120, 40, BLUE)
    per = d.box("One area<br>per video", 320, 112, 110, 45, BLUE)
    clf = d.box("Trained<br>classifier", 20, 205, 85, 50, FILE)
    d.edge(root, real, "", EDGE, exit=(1, 0.3), entry=(0, 0.5))
    d.edge(root, fake, "", EDGE, exit=(1, 0.7), entry=(0, 0.5))
    d.edge(real, per, "", EDGE, exit=(1, 0.5), entry=(0, 0.3))
    d.edge(fake, per, "", EDGE, exit=(1, 0.5), entry=(0, 0.7))
    d.edge(root, clf, "", EDGE, exit=(0.5, 1), entry=(0.5, 0))
    items = ["Frames", "Garment boxes, masks, pose landmarks",
             "Seed points, trajectories, quality report",
             "Material fits, simulated trajectories, features",
             "Verdict, confidence, report"]
    for i, t in enumerate(items):
        # inner padding keeps the text clear of the edges and of the folded corner
        b = d.box(t, 470, 40 + i * 46, 235, 38, FILE + "spacingLeft=10;spacingRight=16;")
        d.edge(per, b, "", EDGE, exit=(1, 0.5), entry=(0, 0.5))
    return d


# =============================================================================
# Chapter 6 -- component diagrams (master + one per subsystem)
# =============================================================================
CPKG = FONT + ("shape=folder;fontStyle=1;spacingTop=20;tabWidth=60;tabHeight=16;tabPosition=left;html=1;"
               "whiteSpace=wrap;verticalAlign=top;align=left;spacingLeft=10;fillColor=none;strokeColor=#000000;fontSize=12;")
CCOMP = FONT + ("shape=module;jettyWidth=10;jettyHeight=6;html=1;whiteSpace=wrap;align=center;verticalAlign=middle;"
                "spacingLeft=10;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=11;")
CPAD = "spacingLeft=16;spacingRight=8;"
CLIB = CCOMP.replace("fillColor=#dae8fc;strokeColor=#6c8ebf;", "fillColor=#ffffff;strokeColor=#000000;") + CPAD
CSUBSYS = CCOMP.replace("fillColor=#dae8fc;strokeColor=#6c8ebf;", "fillColor=#f5f5f5;strokeColor=#666666;") + CPAD
# Labels sit beside their arrows, never on them, so every arrow stays visible: to the right of a
# vertical arrow (the label starts just right of the line) and above a horizontal one.
BESIDE_V = "labelBackgroundColor=none;align=left;verticalAlign=middle;spacingLeft=8;"
BESIDE_V_LEFT = "labelBackgroundColor=none;align=right;verticalAlign=middle;spacingRight=8;"  # left of the line
BESIDE_H = "labelBackgroundColor=none;verticalAlign=bottom;spacingBottom=3;"
CDEP = DASH_OPEN + "edgeStyle=orthogonalEdgeStyle;labelBackgroundColor=none;"
CFLOW = EDGE + BESIDE_V           # vertical flows between consecutive components
CRW = EDGE_BOTH + BESIDE_H        # horizontal read / write arrows to the data store


def _component_view(title, comps, flows, above, below, ch=70, gap=70):
    """One subsystem, laid out vertically so that it stays readable at report width: the libraries
    (or other subsystems) it uses on the left, its components stacked in a package in the middle,
    and the subsystem it reads and writes as a vertical bar on the right.

    comps : [(key, name, provides)]
    flows : [(from_key, to_key, operation)]  between consecutive components
    above : [dict(label=, ops={key: operation}, style=, part=(i, n) or y=, h=, edge_style=)]  boxes on the left,
            joined to each listed component by an arrow labelled with the operation it performs
    below : (label, [(key, operation)])  the bar on the right and what each component reads / writes

    The gaps either side of the package are wide enough that every label sits between the
    boundaries, clear of the package and of the boxes beside it.
    """
    LW, GL, CW, GR, BW = C_LW, C_GL, C_CW, C_GR, C_BW
    d = Diagram(title, font_scale=1.55)
    n = len(comps)
    cx = LW + GL
    top = 60
    H = top + n * ch + (n - 1) * gap + 25
    d.box(title, cx - PKG_PAD, 0, CW + 2 * PKG_PAD, H, CPKG)
    ids, ys = {}, {}
    for i, (k, name, provides) in enumerate(comps):
        ys[k] = top + i * (ch + gap)
        ids[k] = d.box(f"&laquo;component&raquo;<br><b>{name}</b>", cx, ys[k], CW, ch, CCOMP)
    for a, b, op in flows:
        d.edge(ids[a], ids[b], op, CFLOW, exit=(0.5, 1), entry=(0.5, 0))
    for spec in above:
        ops = spec["ops"]
        y0, y1 = min(ys[k] for k in ops), max(ys[k] for k in ops) + ch
        if "y" in spec:
            by, bh = ys[next(iter(ops))] + spec["y"], spec["h"]
        else:
            i, cnt = spec.get("part", (0, 1))
            bh = (y1 - y0 - 10 * (cnt - 1)) / cnt
            by = y0 + i * (bh + 10)
        box = d.box(spec["label"], 0, by, LW, bh, spec.get("style", CLIB))
        for k, op in ops.items():
            lo, hi = max(ys[k], by), min(ys[k] + ch, by + bh)
            ym = (lo + hi) / 2
            # labels centred in the visible gap, not on the whole edge (which starts inside the package)
            d.edge(ids[k], box, op, spec.get("edge_style", CDEP + BESIDE_H),
                   exit=(0, (ym - ys[k]) / ch), entry=(1, (ym - by) / bh), offset=(-PKG_PAD / 2, 0))
    if below:                             # None when the caller draws its own right-hand side
        label, edges = below
        bx = cx + CW + GR
        bar = d.box(label, bx, top, BW, H - top - 25, CSUBSYS)
        for k, op in edges:
            ym = ys[k] + ch / 2
            d.edge(ids[k], bar, op, CRW, exit=(1, 0.5), entry=(0, (ym - top) / (H - top - 25)),
                   offset=(PKG_PAD / 2, 0))
    _frame(d)
    return d, ids, ys, H


# widths of the component views: left boxes, left gap, components, right gap, right bar
C_LW, C_GL, C_CW, C_GR, C_BW = 170, 175, 260, 200, 145
PKG_PAD = 25                            # space between a package edge and the components inside it


def _frame(d):
    """An invisible strip spanning the outer columns of every component diagram. Nothing is drawn
    beyond them, so each diagram is cropped to the same width, filling the text width between the
    margins, and printed at the same scale."""
    d.box("", 0, 0, C_LW + C_GL + C_CW + C_GR + C_BW, 1,
          "rounded=0;html=1;fillColor=none;strokeColor=none;")
USE = "&laquo;use&raquo;"
PROCESSING = ["Perception", "Motion", "Physics and Feature", "Decision"]
subsystem = lambda name: f"&laquo;subsystem&raquo;<br><b>{name}</b>"


STORE = "&laquo;subsystem&raquo;<br><b>Data Persistence Subsystem</b>"


@diagram
def component_master():
    d = Diagram("Master Component Diagram", font_scale=1.55)
    LW, GL, CW, GR, BW = C_LW, C_GL, C_CW, C_GR, C_BW
    cx, ch, step = LW + GL, 70, 180
    rows = [("pe", "Perception", "frames, masks, landmarks"),
            ("mo", "Motion", "accepted trajectories"),
            ("ph", "Physics and Feature", "feature table"),
            ("de", "Decision", "verdict, confidence")]
    top = 170
    ids, ys = {}, {}
    hs = {"pe": 180}                      # Perception sits beside its three libraries
    y = top
    for k, name, what in rows:
        ys[k] = y
        ids[k] = d.box(subsystem(name), cx, y, CW, hs.get(k, ch), CCOMP)
        y += hs.get(k, ch) + step - ch
    bottom = ys["de"] + ch
    pr = d.box(subsystem("Presentation"), cx, 0, CW, 90, CCOMP)
    bx = cx + CW + GR
    st = d.box(subsystem("Data Persistence"),
               bx, top, BW, bottom - top, CSUBSYS.replace("fillColor=#f5f5f5", "fillColor=#dae8fc"))
    d.edge(ids["pe"], ids["mo"], "pass frames, masks,<br>landmarks", CFLOW, exit=(0.5, 1), entry=(0.5, 0))
    d.edge(ids["mo"], ids["ph"], "pass accepted<br>trajectories", CFLOW, exit=(0.5, 1), entry=(0.5, 0))
    d.edge(ids["ph"], ids["de"], "pass feature<br>table", CFLOW, exit=(0.5, 1), entry=(0.5, 0))
    for k in ys:
        ym = ys[k] + hs.get(k, ch) / 2
        d.edge(ids[k], st, "read inputs<br>write results", CRW, exit=(1, 0.5),
               entry=(0, (ym - top) / (bottom - top)))
    d.edge(pr, ids["pe"], "run stages", CDEP + BESIDE_V, exit=(0.5, 1), entry=(0.5, 0))
    d.edge(pr, st, "read verdict, report", CDEP + BESIDE_H, exit=(1, 0.5), entry=(0.5, 0),
           points=[(bx + BW / 2, 45)])

    # libraries on the left, beside the subsystems that use them
    def lib(name, y, h, users):
        lb = d.box(f"&laquo;library&raquo;<br><b>{name}</b>", 0, y, LW, h, CLIB)
        for u, op in users.items():
            hu = hs.get(u, ch)
            ym = max(ys[u], y) / 2 + min(ys[u] + hu, y + h) / 2
            d.edge(ids[u], lb, USE, CDEP + BESIDE_H, exit=(0, (ym - ys[u]) / hu), entry=(1, (ym - y) / h))
    pe = ys["pe"]
    lib("OpenCV", pe, 52, {"pe": "decode video"})
    lib("SAM2.1", pe + 64, 52, {"pe": "segment garments"})
    lib("MediaPipe Pose", pe + 128, 52, {"pe": "detect pose"})
    lib("CoTracker3", ys["mo"] + 10, 70, {"mo": "track points"})
    lib("NumPy / SciPy", ys["ph"], ys["de"] + ch - ys["ph"], {"ph": "simulate cloth", "de": "classify video"})
    _frame(d)
    return d


@diagram
def component_presentation():
    d, ids, ys, H = _component_view(
        "Presentation Subsystem",
        [("run", "Pipeline Runner", "command-line programs"),
         ("rev", "Visual Review Tools", "mask, pose and track overlays"),
         ("up", "Upload Screen", "uploaded video"),
         ("mk", "Garment Marking Screen", "garment boxes"),
         ("an", "Analysis Screen", "stage progress"),
         ("rs", "Result Screen", "verdict, timestamps, report")],
        [("up", "mk", "send video"), ("mk", "an", "send boxes"), ("an", "rs", "show result")],
        [dict(label=STORE, style=CSUBSYS, edge_style=CRW,
              ops={"rev": "read results", "up": "save video", "rs": "read verdict,<br>report"})],
        None)
    # the four processing subsystems, stacked in pipeline order to the right of the components
    cr = C_LW + C_GL + C_CW                # right edge of the components
    bx, bw, top, bottom = cr + C_GR, C_BW, 60, H - 25
    bh = 100
    step = (bottom - top - bh) / 3
    subs = [d.box(subsystem(n), bx, top + i * step, bw, bh, CSUBSYS) for i, n in enumerate(PROCESSING)]
    for a, b, op in zip(subs, subs[1:], ["pass masks,<br>landmarks", "pass<br>trajectories", "pass feature<br>table"]):
        # centred arrows, labelled on their left so the labels stay inside the diagram width
        # the label block sits left of the line, but its lines read left-aligned like every other label
        d.edge(a, b, f'<div style="text-align:left">{op}</div>', EDGE + BESIDE_V_LEFT, exit=(0.5, 1),
               entry=(0.5, 0))
    # both entry points start the pipeline at Perception; the Analysis Screen's arrow rises in the
    # free channel left of the subsystems, so the two arrows never cross
    ry, ay = ys["run"] + 35, ys["an"] + 35
    d.edge(ids["run"], subs[0], "run stages", CDEP + BESIDE_H, exit=(1, 0.5), entry=(0, (ry - top) / bh),
           offset=(PKG_PAD / 2, 0))
    d.edge(ids["an"], subs[0], "", CDEP, exit=(1, 0.5), entry=(0, 0.8),
           points=[(bx - 60, ay), (bx - 60, top + 0.8 * bh)])
    # centred between the package edge and the rising part of the arrow
    d.text("run stages", cr + PKG_PAD, ay - 24, C_GR - 60 - PKG_PAD, 20, TEXT + "fontSize=11;")
    x0, y0 = C_LW + C_GL - 20, ys["up"] - 34
    d.box("Reporting Interface", x0, y0, C_CW + 40, ys["rs"] + 70 + 16 - y0,
          FONT + "rounded=0;whiteSpace=wrap;html=1;fillColor=none;dashed=1;strokeColor=#6c8ebf;"
          "verticalAlign=top;align=left;spacingLeft=6;spacingTop=2;fontStyle=1;fontSize=11;")
    return d


@diagram
def component_perception():
    d, *_ = _component_view(
        "Perception Subsystem",
        [("im", "Input Module", "frames"),
         ("at", "Annotation Tool", "garment boxes"),
         ("sg", "Segmentation Module", "garment masks"),
         ("pe", "Pose Extraction Module", "body landmarks")],
        [("im", "at", "pass frames"), ("at", "sg", "pass garment<br>boxes")],
        [dict(label="&laquo;library&raquo;<br><b>OpenCV</b>",
              ops={"im": USE, "at": USE}),
         dict(label="&laquo;library&raquo;<br><b>SAM2.1</b>", ops={"sg": USE}),
         dict(label="&laquo;library&raquo;<br><b>MediaPipe Pose</b>", ops={"pe": USE})],
        (STORE, [("im", "read videos<br>write frames"), ("at", "write boxes"),
                 ("sg", "read frames<br>write masks"), ("pe", "read frames<br>write landmarks")]))
    return d


@diagram
def component_motion():
    d, *_ = _component_view(
        "Motion Subsystem",
        [("ss", "Seed Sampler", "seed points every 15 frames"),
         ("tr", "Point Tracker", "trajectories, visibility"),
         ("qc", "Trajectory QC", "quality report")],
        [("ss", "tr", "pass seed<br>points"), ("tr", "qc", "pass<br>trajectories")],
        [dict(label="&laquo;library&raquo;<br><b>CoTracker3</b>", ops={"tr": USE}, y=-25, h=55),
         dict(label="&laquo;library&raquo;<br><b>OpenCV</b>", ops={"tr": USE},
              y=40, h=55),
         dict(label="&laquo;library&raquo;<br><b>NumPy</b>", ops={"qc": USE})],
        (STORE, [("ss", "read masks<br>write seed points"), ("tr", "read frames<br>write trajectories"),
                 ("qc", "read masks<br>write report")]),
        )
    return d


@diagram
def component_physics():
    d, *_ = _component_view(
        "Physics and Feature Subsystem",
        [("mf", "Material Fitter", "stiffness, damping, skill"),
         ("cs", "Cloth Simulator", "simulated trajectories"),
         ("fe", "Feature Extractor", "physics features"),
         ("nm", "Scale Normaliser", "feature table")],
        [("mf", "cs", "pass material"), ("cs", "fe", "pass simulated<br>trajectories"),
         ("fe", "nm", "pass raw<br>features")],
        [dict(label="&laquo;library&raquo;<br><b>NumPy</b>",
              ops={"mf": USE, "cs": USE,
                   "fe": USE, "nm": USE})],
        (STORE, [("mf", "read trajectories,<br>pose, write fits"), ("cs", "read trajectories,<br>pose, write<br>simulated"),
                 ("fe", "read observed<br>trajectories"), ("nm", "read pose<br>write feature table")]),
        )
    return d


@diagram
def component_decision():
    d, *_ = _component_view(
        "Decision Subsystem",
        [("ag", "Video Aggregator", "video-level features"),
         ("cl", "Classifier", "verdict, confidence"),
         ("ev", "Evaluator", "evaluation report"),
         ("sa", "Separation Analyser", "AUC, confound checks")],
        [("ag", "cl", "pass video<br>features"), ("cl", "ev", "pass<br>predictions")],
        [dict(label="&laquo;library&raquo;<br><b>NumPy</b>",
              ops={"ag": USE, "cl": USE, "ev": USE}),
         dict(label="&laquo;library&raquo;<br><b>SciPy</b>", ops={"sa": USE})],
        (STORE, [("ag", "read feature table<br>write video<br>features"), ("cl", "read model<br>write verdict"),
                 ("ev", "write report"), ("sa", "read video features<br>write report")]))
    return d


@diagram
def component_persistence():
    d, ids, ys, _ = _component_view(
        "Data Persistence Subsystem",
        [("fs", "File Store", "real and AI-generated classes"),
         ("va", "Per-Video Area", "results of every stage"),
         ("md", "Model Store", "trained classifier"),
         ("lg", "Logs", "failure log, troubleshooting log")],
        [("fs", "va", "create area<br>per video")],
        [],
        ("&laquo;subsystem&raquo;<br><b>Presentation Subsystem</b>",
         [("va", "read results")]))
    ch, bh, x1 = 70, 60, C_LW + 25               # x1: the channel where the arrows into the Per-Video Area join
    va, md = (ys[k] + ch / 2 for k in ("va", "md"))
    # evenly spaced, with Motion level with the Per-Video Area and Decision level with the Model Store
    mids = [va - (md - va) / 2, va, va + (md - va) / 2, md]
    subs = [d.box(subsystem(n), 30, m - bh / 2, C_LW - 30, bh, CSUBSYS) for n, m in zip(PROCESSING, mids)]
    # Perception, Motion and Physics and Feature read their inputs and write their results per video
    d.edge(subs[1], ids["va"], "read inputs<br>write results", CRW, exit=(1, 0.5), entry=(0, 0.5),
           offset=(-PKG_PAD / 2, 0))
    for sb, m in ((subs[0], mids[0]), (subs[2], mids[2])):
        d.edge(sb, ids["va"], "", CRW, exit=(1, 0.5), entry=(0, 0.5), points=[(x1, m), (x1, va)])
    # Decision saves and loads the trained classifier
    d.edge(subs[3], ids["md"], "save, load<br>classifier", CRW, exit=(1, 0.5), entry=(0, 0.5),
           offset=(-PKG_PAD / 2, 0))
    # every subsystem appends to the logs: down one shared channel on the left, then a single bend
    # straight into the left side of Logs
    yl = ys["lg"] + ch / 2
    for i, (sb, m) in enumerate(zip(subs, mids)):
        d.edge(sb, ids["lg"], "", EDGE + BESIDE_H, exit=(0, 0.5),
               entry=(0, 0.5), points=[(8, m), (8, yl)])
    # the label is centred over the horizontal run, between the bend and the package edge
    x_end = C_LW + C_GL - 25
    d.text("append failures to logs", 8, yl - 24, x_end - 8, 20, TEXT + "fontSize=11;")  # as the arrow labels
    return d


# =============================================================================
# Chapter 6 -- class diagram
# =============================================================================
# =============================================================================
# Chapter 4 -- data design (ER)
# =============================================================================
# =============================================================================
# Chapter 5 -- methodology figures
# =============================================================================
@diagram
def method_pipeline():
    """The eight stages as panels, in the style of method_full_pipeline: a short arrow between
    panels, a connector from the end of the first row to the start of the second, and a numbered
    title under each panel. Each panel names only the tool or method; Section 5.4 explains them."""
    d = Diagram("Pipeline")
    W, H, G, ROW, PER_ROW = 170, 110, 55, 215, 4
    PANEL = FONT + "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#ffffff;fontSize=17;spacingLeft=6;spacingRight=6;"
    stages = [
        ("Frame Extraction", "OpenCV", "30 fps, 512 px wide"),
        ("Garment Segmentation", "SAM2.1", "box prompts"),
        ("Pose Estimation", "MediaPipe Pose", "33 landmarks"),
        ("Point Tracking", "CoTracker3", "re-seeded every 15 frames"),
        ("Quality Control", "Track checks", "visibility, mask, jumps"),
        ("Cloth Simulation", "Mass-spring", "driven by the skeleton"),
        ("Feature Extraction", "Physics features", "departure from physics"),
        ("Classification", "Logistic regression", "real or<br>AI-generated"),
    ]
    pos = []
    for i, (title, tool, note) in enumerate(stages):
        r, c = divmod(i, PER_ROW)
        x, y = c * (W + G), r * ROW
        pos.append((x, y))
        d.box(f"<b>{tool}</b><br>{note}", x, y, W, H, PANEL)
        d.text(f"{i + 1}. {title}", x - 20, y + H + 4, W + 40, 56, TEXT + "fontSize=18;")
        if c < PER_ROW - 1:
            d.line(x + W + 6, y + H / 2, x + W + G - 6, y + H / 2, style=EDGE_STRAIGHT)
    # row 1 -> row 2: from the last panel of row 1 down and back to the first panel of row 2
    xe, ye = pos[PER_ROW - 1]
    d.line(xe + W + 6, ye + H / 2, W / 2, ROW - 4, style=EDGE_STRAIGHT,
           points=[(xe + W + 28, ye + H / 2), (xe + W + 28, ROW - 22), (W / 2, ROW - 22)])
    return d


def _person(d, x, y, shirt="#7ea6e0", trousers="#999999", skin="#f5d5b5", stroke="#555555"):
    S = f"html=1;strokeColor={stroke};"
    d.box("", x + 58, y + 8, 24, 24, "ellipse;" + S + f"fillColor={skin};")
    d.box("", x + 38, y + 34, 12, 38, "rounded=1;" + S + f"fillColor={shirt};")
    d.box("", x + 90, y + 34, 12, 38, "rounded=1;" + S + f"fillColor={shirt};")
    d.box("", x + 50, y + 32, 40, 44, "rounded=0;" + S + f"fillColor={shirt};")
    d.box("", x + 52, y + 76, 17, 40, "rounded=0;" + S + f"fillColor={trousers};")
    d.box("", x + 71, y + 76, 17, 40, "rounded=0;" + S + f"fillColor={trousers};")


@diagram
def method_full_pipeline():
    """Every stage of the pipeline as a picture, in the panel style of method_tracking."""
    d = Diagram("Full pipeline")
    PANEL = "rounded=0;html=1;strokeColor=#000000;"
    W, H, G, ROW = 140, 125, 50, 232
    titles = ["1. Input frame", "2. Box prompts", "3. Garment mask<br>(SAM2.1)", "4. Body pose<br>(MediaPipe Pose)",
              "5. Seed points<br>(8&times;8 grid)", "6. Tracks<br>(CoTracker3)", "7. Cloth simulation<br>(mass-spring)",
              "8. Residual<br>(observed vs simulated)", "9. Physics features", "10. Verdict"]
    pos = []
    for i, t in enumerate(titles):
        r, c = divmod(i, 5)
        x, y = c * (W + G), r * ROW
        pos.append((x, y))
        bg = "#000000" if i == 2 else "#ffffff"
        d.box("", x, y, W, H, PANEL + f"fillColor={bg};")
        d.text(t, x - 22, y + H + 4, W + 44, 64, TEXT + "fontSize=17;")
        if c < 4:
            d.line(x + W + 6, y + H / 2, x + W + G - 6, y + H / 2, style=EDGE_STRAIGHT)
    # row 1 -> row 2: from the last panel of row 1 down and back to the first of row 2
    xe, ye = pos[4]
    d.line(xe + W + 6, ye + H / 2, W / 2, ROW - 4, style=EDGE_STRAIGHT,
           points=[(xe + W + 28, ye + H / 2), (xe + W + 28, ROW - 22), (W / 2, ROW - 22)])

    garment = lambda x, y, st: (d.box("", x + 38, y + 38, 12, 38, st), d.box("", x + 90, y + 38, 12, 38, st),
                                d.box("", x + 50, y + 36, 40, 44, st))
    LIGHT = "rounded=0;html=1;fillColor=#e6e6e6;strokeColor=#999999;"
    DOT = "ellipse;html=1;fillColor=#000000;strokeColor=none;"
    RED = "ellipse;html=1;fillColor=#d6001c;strokeColor=none;"
    BLUE_DOT = "ellipse;html=1;fillColor=#1f5fa6;strokeColor=none;"
    pts = lambda x: [(x + 44, 50), (x + 44, 66), (x + 96, 50), (x + 96, 66)] + \
        [(x + 57 + c * 13, 44 + r * 12) for r in range(3) for c in range(3)]

    # 1 input, 2 prompts
    x, y = pos[0]; _person(d, x, y + 4)
    x, y = pos[1]; _person(d, x, y + 4)
    red = "rounded=0;html=1;fillColor=none;strokeColor=#d6001c;dashed=1;strokeWidth=2;"
    d.box("", x + 34, y + 30, 72, 46, red); d.box("", x + 48, y + 76, 44, 44, red)
    # 3 mask
    x, y = pos[2]
    M = "rounded=0;html=1;fillColor=#ffffff;strokeColor=none;"
    d.box("", x + 38, y + 38, 12, 38, M); d.box("", x + 90, y + 38, 12, 38, M); d.box("", x + 50, y + 36, 40, 44, M)
    # 4 pose skeleton
    x, y = pos[3]
    J = {"head": (70, 18), "neck": (70, 36), "ls": (52, 38), "rs": (88, 38), "le": (42, 58), "re": (98, 58),
         "lw": (40, 78), "rw": (100, 78), "lh": (60, 80), "rh": (80, 80), "lk": (58, 100), "rk": (82, 100),
         "la": (58, 118), "ra": (82, 118)}
    BONE = "html=1;endArrow=none;strokeColor=#b85450;strokeWidth=3;"
    for a, b in [("head", "neck"), ("ls", "rs"), ("ls", "le"), ("le", "lw"), ("rs", "re"), ("re", "rw"),
                 ("ls", "lh"), ("rs", "rh"), ("lh", "rh"), ("lh", "lk"), ("lk", "la"), ("rh", "rk"), ("rk", "ra")]:
        d.line(x + J[a][0], y + J[a][1], x + J[b][0], y + J[b][1], style=BONE)
    for (jx, jy) in J.values():
        d.box("", x + jx - 4, y + jy - 4, 8, 8, "ellipse;html=1;fillColor=#f8cecc;strokeColor=#b85450;")
    # 5 seeds
    x, y = pos[4]; garment(x, y, LIGHT)
    for px, py in pts(x):
        d.box("", px - 3, y + py - 3, 6, 6, RED)
    # 6 tracks
    x, y = pos[5]; dx, dy = 10, 4
    d.box("", x + 38 + dx, y + 38 + dy, 12, 38, LIGHT); d.box("", x + 90 + dx, y + 38 + dy, 12, 38, LIGHT)
    d.box("", x + 50 + dx, y + 36 + dy, 40, 44, LIGHT)
    for px, py in pts(x):
        d.line(px, y + py, px + dx, y + py + dy, style="html=1;endArrow=none;strokeColor=#1f5fa6;strokeWidth=1.5;")
        d.box("", px + dx - 3, y + py + dy - 3, 6, 6, DOT)
    # 7 cloth simulation: anchors on a limb, free particles joined by springs, gravity arrow
    x, y = pos[6]
    d.line(x + 20, y + 22, x + 120, y + 30, style="html=1;endArrow=none;strokeColor=#b85450;strokeWidth=4;")
    grid = [[(x + 30 + c * 27, y + 40 + r * 24) for c in range(4)] for r in range(3)]
    SPR = "html=1;endArrow=none;strokeColor=#000000;"
    for r in range(3):
        for c in range(4):
            gx, gy = grid[r][c]
            if c < 3: d.line(gx, gy, grid[r][c + 1][0], grid[r][c + 1][1], style=SPR)
            if r < 2: d.line(gx, gy, grid[r + 1][c][0], grid[r + 1][c][1], style=SPR)
    for r in range(3):
        for c in range(4):
            gx, gy = grid[r][c]
            if r == 0:
                d.box("", gx - 4, gy - 4, 8, 8, "rounded=0;html=1;fillColor=#000000;strokeColor=none;")
            else:
                d.box("", gx - 4, gy - 4, 8, 8, "ellipse;html=1;fillColor=#ffffff;strokeColor=#000000;strokeWidth=1.5;")
    d.line(x + 125, y + 70, x + 125, y + 110, style="html=1;endArrow=block;endFill=1;strokeColor=#1f5fa6;strokeWidth=2;")
    d.text("g", x + 108, y + 80, 16, 20, TEXT + "fontSize=16;fontColor=#1f5fa6;fontStyle=2;")
    # 8 residual: observed vs simulated curves and the gap
    x, y = pos[7]
    obs = [(15, 95), (35, 60), (55, 40), (75, 45), (95, 75), (115, 90), (130, 80)]
    sim = [(15, 95), (35, 80), (55, 70), (75, 70), (95, 82), (115, 92), (130, 88)]
    for seq, st in [(obs, "html=1;endArrow=none;strokeColor=#000000;strokeWidth=2;"),
                    (sim, "html=1;endArrow=none;strokeColor=#1f5fa6;strokeWidth=2;dashed=1;")]:
        for (a1, b1), (a2, b2) in zip(seq, seq[1:]):
            d.line(x + a1, y + b1, x + a2, y + b2, style=st)
    d.line(x + 55, y + 44, x + 55, y + 66, style="html=1;startArrow=block;endArrow=block;startSize=4;endSize=4;"
                                                  "strokeColor=#d6001c;strokeWidth=1.5;")
    d.text("r", x + 58, y + 42, 16, 20, TEXT + "fontSize=16;fontColor=#d6001c;fontStyle=2;")
    # 9 features: bar chart
    x, y = pos[8]
    d.line(x + 18, y + 108, x + 125, y + 108, style="html=1;endArrow=none;strokeColor=#000000;")
    for k, (h, col) in enumerate([(60, "#1f5fa6"), (35, "#6c8ebf"), (75, "#1f5fa6"), (25, "#6c8ebf"), (50, "#1f5fa6")]):
        d.box("", x + 24 + k * 20, y + 108 - h, 14, h, f"rounded=0;html=1;fillColor={col};strokeColor=none;")
    # 10 verdict
    x, y = pos[9]
    d.box("REAL", x + 15, y + 10, 110, 34, FONT + "rounded=1;html=1;fillColor=#d5e8d4;strokeColor=#82b366;"
          "fontSize=18;fontStyle=1;fontColor=#2d7a2d;")
    d.box("AI-generated", x + 15, y + 50, 110, 30, FONT + "rounded=1;html=1;fillColor=#ffffff;strokeColor=#cccccc;"
          "fontSize=15;fontColor=#999999;dashed=1;")
    d.text("+ confidence,<br>timestamps", x, y + 84, W, 38, TEXT + "fontSize=15;")
    return d


@diagram
def method_tracking():
    d = Diagram("Tracking")
    PANEL = "rounded=0;html=1;strokeColor=#000000;"
    W, H, G = 140, 125, 50
    titles = ["Input frame", "Box prompts", "Garment mask<br>(SAM2.1)", "Seed points<br>(8&times;8 grid)",
              "Tracks<br>(CoTracker3)"]
    for i, t in enumerate(titles):
        x = i * (W + G)
        bg = "#000000" if i == 2 else "#ffffff"
        d.box("", x, 0, W, H, PANEL + f"fillColor={bg};")
        d.text(t, x - 10, H + 5, W + 20, 34, TEXT + "fontSize=11;")
        if i < len(titles) - 1:
            d.line(x + W + 6, H / 2, x + W + G - 6, H / 2, style=EDGE_STRAIGHT)
    # 1 input
    _person(d, 0, 4)
    # 2 prompts
    x = W + G
    _person(d, x, 4)
    red = "rounded=0;html=1;fillColor=none;strokeColor=#d6001c;dashed=1;strokeWidth=2;"
    d.box("", x + 34, 30, 72, 46, red)
    d.box("", x + 48, 76, 44, 44, red)
    # 3 mask (upper garment)
    x = 2 * (W + G)
    M = "rounded=0;html=1;fillColor=#ffffff;strokeColor=none;"
    d.box("", x + 38, 38, 12, 38, M); d.box("", x + 90, 38, 12, 38, M); d.box("", x + 50, 36, 40, 44, M)
    # 4 seed points: a grid sampled inside the garment mask
    x = 3 * (W + G)
    S = "rounded=0;html=1;fillColor=#e6e6e6;strokeColor=#999999;"
    SEED = "ellipse;html=1;fillColor=#d6001c;strokeColor=none;"
    d.box("", x + 38, 38, 12, 38, S); d.box("", x + 90, 38, 12, 38, S); d.box("", x + 50, 36, 40, 44, S)
    seeds = [(x + 44, 50), (x + 44, 66), (x + 96, 50), (x + 96, 66)] + \
            [(x + 57 + c * 13, 44 + r * 12) for r in range(3) for c in range(3)]
    for px, py in seeds:
        d.box("", px - 3, py - 3, 6, 6, SEED)
    # 5 tracks: points on the garment with short trails as it moves
    x = 4 * (W + G)
    L = "rounded=0;html=1;fillColor=#e6e6e6;strokeColor=#999999;"
    DOTS = "ellipse;html=1;fillColor=#000000;strokeColor=none;"
    dx, dy = 10, 4
    d.box("", x + 38 + dx, 38 + dy, 12, 38, L); d.box("", x + 90 + dx, 38 + dy, 12, 38, L)
    d.box("", x + 50 + dx, 36 + dy, 40, 44, L)
    pts = [(x + 44, 50), (x + 44, 66), (x + 96, 50), (x + 96, 66)] + \
          [(x + 57 + c * 13, 44 + r * 12) for r in range(3) for c in range(3)]
    for px, py in pts:
        d.line(px, py, px + dx, py + dy, style="html=1;endArrow=none;strokeColor=#1f5fa6;strokeWidth=1.5;")
        d.box("", px + dx - 3, py + dy - 3, 6, 6, DOTS)
    return d


@diagram
def method_massspring():
    d = Diagram("Mass spring", font_scale=1.15)
    BONE = "html=1;endArrow=none;strokeColor=#b85450;strokeWidth=6;"
    JOINT = "ellipse;html=1;fillColor=#f8cecc;strokeColor=#b85450;strokeWidth=2;"
    joints = {"shoulder": (60, 60), "elbow": (300, 80), "wrist": (500, 65)}
    d.line(*joints["shoulder"], *joints["elbow"], style=BONE)
    d.line(*joints["elbow"], *joints["wrist"], style=BONE)
    for name, (jx, jy) in joints.items():
        d.box("", jx - 11, jy - 11, 22, 22, JOINT)
        d.text(f"<i>{name}</i>", jx - 40, jy - 40, 80, 20, TEXT + "fontSize=11;")
    # particles: rows below the upper arm
    xs = [90, 160, 230, 300]
    ys = [115, 170, 225]
    pos = {(r, c): (xs[c], ys[r] + (0 if r == 0 else 6 * c)) for r in range(3) for c in range(4)}
    SPR = "html=1;endArrow=none;strokeColor=#000000;strokeWidth=1;"
    for (r, c), (x, y) in pos.items():
        if c + 1 < 4:
            d.line(x, y, *pos[(r, c + 1)], style=SPR)
        if r + 1 < 3:
            d.line(x, y, *pos[(r + 1, c)], style=SPR)
        if r + 1 < 3 and c + 1 < 4 and (r + c) % 2 == 0:
            d.line(x, y, *pos[(r + 1, c + 1)], style=SPR + "dashed=1;")
    for (r, c), (x, y) in pos.items():
        if r == 0:
            d.box("", x - 7, y - 7, 14, 14, "rounded=0;html=1;fillColor=#000000;strokeColor=#000000;")
            d.line(x, y, x, y - 30 - (c * 4 if c < 3 else -10),
                   style="html=1;endArrow=none;dashed=1;strokeColor=#b85450;")
        else:
            d.box("", x - 7, y - 7, 14, 14, "ellipse;html=1;fillColor=#ffffff;strokeColor=#000000;strokeWidth=2;")
    # forces on one free particle
    gx, gy = pos[(2, 2)]
    d.line(gx, gy + 9, gx, gy + 60, "", EDGE_STRAIGHT + "strokeColor=#1f5fa6;strokeWidth=2;fontColor=#1f5fa6;")
    d.text("<i>F</i><sub>grav</sub> = (0, <i>g</i>)", gx + 5, gy + 35, 110, 20, TEXT_L + "fontColor=#1f5fa6;")
    sx, sy = pos[(1, 3)]
    tx, ty = pos[(1, 2)]
    d.line(sx - 9, sy, sx - 45, sy - 3, "", EDGE_STRAIGHT + "strokeColor=#d79b00;strokeWidth=2;")
    d.text("<i>F</i><sub>spring</sub> = <i>k</i><sub>s</sub>(|<i>x</i><sub>j</sub> &minus; <i>x</i><sub>i</sub>| &minus; <i>L</i><sub>ij</sub>)",
           sx + 12, sy - 12, 190, 24, TEXT_L + "fontColor=#d79b00;")
    # legend
    lx, ly, cw = 20, 325, 255
    d.box("", lx, ly, 2 * cw + 20, 112, "rounded=0;html=1;fillColor=#ffffff;strokeColor=#666666;")
    d.box("", lx + 15, ly + 15, 12, 12, "rounded=0;html=1;fillColor=#000000;")
    d.text("Anchor particle (follows skeleton)", lx + 35, ly + 9, cw - 40, 24, TEXT_L)
    d.box("", lx + 15, ly + 49, 12, 12, "ellipse;html=1;fillColor=#ffffff;strokeWidth=2;")
    d.text("Free particle (simulated)", lx + 35, ly + 43, cw - 40, 24, TEXT_L)
    d.line(lx + 12, ly + 89, lx + 30, ly + 89, style=SPR)
    d.text("Spring, rest length <i>L</i><sub>ij</sub>", lx + 35, ly + 77, cw - 40, 24, TEXT_L)
    d.line(lx + cw + 12, ly + 21, lx + cw + 30, ly + 21, style=BONE.replace("strokeWidth=6", "strokeWidth=4"))
    d.text("Skeleton (MediaPipe)", lx + cw + 35, ly + 9, cw - 40, 24, TEXT_L)
    d.text("Damping: <i>v</i> &larr; <i>v</i>(1 &minus; <i>c</i>&Delta;<i>t</i>)", lx + cw + 12, ly + 43, cw - 20, 24, TEXT_L)
    return d


@diagram
def method_residual():
    d = Diagram("Residual", font_scale=1.2)
    ox, oy, W, H = 60, 300, 520, 260
    AX = "html=1;endArrow=block;endFill=1;strokeColor=#000000;"
    d.line(ox, oy, ox + W, oy, style=AX)
    d.line(ox, oy, ox, oy - H, style=AX)
    d.text("time (frames)", ox + W - 120, oy + 8, 120, 20, TEXT)
    d.text("position", ox - 60, oy - H - 25, 80, 20, TEXT)
    t = [90, 150, 210, 270, 330, 390, 450, 510]
    obs = [200, 150, 115, 120, 160, 205, 215, 190]
    sim = [200, 172, 160, 168, 180, 196, 200, 196]
    rig = [200, 196, 192, 196, 200, 204, 206, 202]
    def poly(vals, style):
        pts = list(zip(t, vals))
        d.line(*pts[0], *pts[-1], style=style, points=pts[1:-1])
    poly(rig, "html=1;endArrow=none;strokeColor=#808080;strokeWidth=2;dashed=1;dashPattern=1 3;")
    poly(sim, "html=1;endArrow=none;strokeColor=#1f5fa6;strokeWidth=2;dashed=1;")
    poly(obs, "html=1;endArrow=none;strokeColor=#000000;strokeWidth=2;")
    for x, y in zip(t, obs):
        d.box("", x - 4, y - 4, 8, 8, "ellipse;html=1;fillColor=#000000;strokeColor=none;")
    # residual marker at t=210
    d.line(214, 119, 214, 156, style="html=1;startArrow=block;startFill=1;endArrow=block;endFill=1;strokeColor=#d6001c;endSize=5;startSize=5;")
    d.text("residual <i>r</i>", 218, 125, 80, 20, TEXT_L + "fontColor=#d6001c;")
    # legend
    lx, ly, cw = 20, oy + 40, 285
    d.box("", lx, ly, 2 * cw, 82, "rounded=0;html=1;fillColor=#ffffff;strokeColor=#666666;")
    d.line(lx + 12, ly + 22, lx + 52, ly + 22, style="html=1;endArrow=none;strokeColor=#000000;strokeWidth=2;")
    d.text("Observed (tracked) point", lx + 60, ly + 10, cw - 65, 24, TEXT_L)
    d.line(lx + cw + 12, ly + 22, lx + cw + 52, ly + 22, style="html=1;endArrow=none;strokeColor=#1f5fa6;strokeWidth=2;dashed=1;")
    d.text("Simulated (physics) point", lx + cw + 60, ly + 10, cw - 65, 24, TEXT_L)
    d.line(lx + 12, ly + 58, lx + 52, ly + 58, style="html=1;endArrow=none;strokeColor=#808080;strokeWidth=2;dashed=1;dashPattern=1 3;")
    d.text("Rigid baseline (glued to body)", lx + 60, ly + 46, cw - 65, 24, TEXT_L)
    d.text("skill = <i>E</i><sub>rigid</sub> / <i>E</i><sub>physics</sub>", lx + cw, ly + 46, cw, 24, TEXT)
    return d


# =============================================================================
# Chapter 4 -- proposed GUI wireframes
# =============================================================================
APP_W, APP_H = 720, 450
BTN = FONT + "rounded=1;arcSize=15;html=1;fillColor=#e6e6e6;strokeColor=#666666;fontSize=12;"
BTN_P = FONT + "rounded=1;arcSize=15;html=1;fillColor=#4d4d4d;strokeColor=#4d4d4d;fontColor=#ffffff;fontSize=12;fontStyle=1;"
WF_TEXT = TEXT_L + "fontSize=12;"


def _app(name, step):
    d = Diagram(name)
    d.box("", 0, 0, APP_W, APP_H, "rounded=0;html=1;fillColor=#ffffff;strokeColor=#666666;")
    d.box("", 0, 0, APP_W, 28, "rounded=0;html=1;fillColor=#e6e6e6;strokeColor=#666666;")
    for i, c in enumerate(["#cccccc"] * 3):
        d.box("", 10 + i * 16, 9, 10, 10, f"ellipse;html=1;fillColor={c};strokeColor=#999999;")
    d.box("localhost:8501", 70, 5, 300, 18, FONT + "rounded=1;html=1;fillColor=#ffffff;strokeColor=#bbbbbb;fontSize=10;align=left;spacingLeft=6;")
    d.text("<b>Cloth-Physics Fake Video Detector</b>", 20, 38, 400, 26, WF_TEXT + "fontSize=16;")
    steps = ["1 Upload", "2 Mark garments", "3 Processing", "4 Results"]
    for i, s in enumerate(steps):
        style = WF_TEXT + ("fontStyle=5;" if i + 1 == step else "fontColor=#999999;")
        d.text(s, 20 + i * 130, 66, 125, 20, style)
    d.line(20, 90, APP_W - 20, 90, style="html=1;endArrow=none;strokeColor=#cccccc;")
    return d


def _image_placeholder(d, x, y, w, h):
    d.box("", x, y, w, h, "rounded=0;html=1;fillColor=#f5f5f5;strokeColor=#999999;")


# =============================================================================
# Chapter 4 -- GUI navigation flow
# =============================================================================
@diagram
def gui_navigation():
    d = Diagram("Navigation Flow")
    LANE = FONT + ("rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#999999;dashed=1;"
                   "verticalAlign=top;align=left;spacingLeft=8;spacingTop=4;fontStyle=1;fontSize=11;")
    SCR = BLUE.replace("fontSize=12;", "fontSize=11;")
    STEP = GREY
    FLOW = EDGE + "labelBackgroundColor=#ffffff;fontSize=10;"
    # End user lane: DripDetector screens
    d.box("End User: DripDetector reporting interface", 60, 0, 1050, 200, LANE)
    d.box("End User", -20, 70, 30, 50, ACTOR)
    up = d.box("<b>Upload Video</b><br>screen", 80, 70, 130, 55, SCR)
    mk = d.box("<b>Mark the Garments</b><br>screen", 260, 70, 140, 55, SCR)
    an = d.box("<b>Analysis</b> screen<br>Capture &rarr; Isolate &rarr; Follow<br>&rarr; Simulate &rarr; Decide",
               450, 62, 210, 70, SCR)
    rs = d.box("<b>Result</b> screen<br>Real or AI-generated,<br>confidence, timestamps", 710, 62, 170, 70, SCR)
    dl = d.box("<b>Download<br>Report</b>", 940, 70, 120, 55, SCR)
    d.line(15, 97, 80, 97, style=EDGE_STRAIGHT)
    d.edge(up, mk, "video", FLOW)
    d.edge(mk, an, "two boxes", FLOW)
    d.edge(an, rs, "verdict", FLOW)
    d.edge(rs, dl, "", FLOW)
    d.edge(rs, up, "Analyse another video", FLOW, exit=(0.5, 1), entry=(0.5, 1), points=[(795, 170), (145, 170)])
    # Researcher lane: command-line programs and annotation window
    d.box("Researcher: command-line programs and annotation window", 60, 230, 1050, 150, LANE)
    d.box("Researcher", -20, 280, 30, 50, ACTOR)
    names = ["Extract<br>frames", "Annotation window<br>(draw two boxes)", "Segment and<br>estimate pose",
             "Track points and<br>check quality", "Simulate and<br>compute features", "Train and<br>evaluate classifier"]
    xs = [80, 235, 400, 555, 725, 895]
    ws = [110, 120, 115, 130, 130, 145]
    ids = [d.box(n, x, 280, w, 55, STEP) for n, x, w in zip(names, xs, ws)]
    d.line(15, 307, 80, 307, style=EDGE_STRAIGHT)
    for a, b in zip(ids, ids[1:]):
        d.edge(a, b, "", FLOW)
    rv = d.box("Review overlays<br>(when flagged)", 560, 345, 120, 30, STEP.replace("fontSize=11;", "fontSize=9;"))
    d.edge(ids[3], rv, "", FLOW.replace("endArrow=block", "endArrow=block") + "dashed=1;", exit=(0.5, 1), entry=(0.5, 0))
    return d


# =============================================================================
def main():
    wanted = sys.argv[1:]
    for name, fn in DIAGRAMS.items():
        if wanted and not any(w in name for w in wanted):
            continue
        (OUT / f"{name}.drawio").write_text(fn().xml(), encoding="utf-8")
        print("wrote", name)


if __name__ == "__main__":
    main()
