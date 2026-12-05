"""
Tiny helper for writing draw.io (diagrams.net) files from Python.

Every diagram in the report is built with these helpers so that fonts, colours
and arrow styles match the sample reports: Helvetica, flat boxes, orthogonal
labelled arrows, plain black-and-white UML, and light-blue (#dae8fc) layered
containers for architecture diagrams.
"""
import re
from xml.sax.saxutils import escape

FONT = "fontFamily=Helvetica;"

# --- Shared styles ---------------------------------------------------------
BOX = FONT + "rounded=0;whiteSpace=wrap;html=1;fontSize=12;"
RBOX = FONT + "rounded=1;whiteSpace=wrap;html=1;fontSize=12;arcSize=12;"
TEXT = FONT + "text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;strokeColor=none;fillColor=none;fontSize=12;"
TEXT_L = FONT + "text;html=1;align=left;verticalAlign=middle;whiteSpace=wrap;strokeColor=none;fillColor=none;fontSize=11;"

LAYER = (FONT + "rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;"
         "verticalAlign=top;align=center;fontStyle=1;fontSize=13;spacingTop=4;")
SUB = FONT + "rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor=#A9C4EB;strokeColor=#6c8ebf;fontSize=11;"
BLUE = FONT + "rounded=0;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=12;"
GREEN = FONT + "rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;fontSize=11;"
GREY = FONT + "rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor=#f5f5f5;strokeColor=#666666;fontColor=#333333;fontSize=11;"
DB = FONT + ("shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=8;"
             "fillColor=#ffffff;strokeColor=#000000;fontSize=11;")
FILE = FONT + ("shape=note;whiteSpace=wrap;html=1;backgroundOutline=1;size=10;fillColor=#ffffff;"
               "strokeColor=#000000;fontSize=10;")
ACTOR = FONT + "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontSize=12;"
ELLIPSE = FONT + "ellipse;whiteSpace=wrap;html=1;fontSize=11;"
FRAME = (FONT + "shape=umlFrame;whiteSpace=wrap;html=1;pointerEvents=0;width=60;height=22;fontSize=11;"
         "fillColor=none;")

EDGE = FONT + ("edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
               "endArrow=block;endFill=1;fontSize=11;strokeColor=#000000;")
EDGE_STRAIGHT = FONT + "rounded=0;html=1;endArrow=block;endFill=1;fontSize=11;strokeColor=#000000;"
EDGE_BOTH = EDGE + "startArrow=block;startFill=1;"
LINE = FONT + "rounded=0;html=1;endArrow=none;fontSize=11;strokeColor=#000000;"
DASH_OPEN = FONT + "rounded=0;html=1;endArrow=open;endFill=0;dashed=1;fontSize=11;strokeColor=#000000;"


def _merge(style: str) -> str:
    """Collapse repeated keys in a style string so the last setting wins, as the style helpers
    intend (e.g. TEXT + "fontSize=17;"); draw.io itself would use the first occurrence."""
    out = {}
    for tok in filter(None, style.split(";")):
        key = tok.split("=", 1)[0]
        out[key] = tok
    return ";".join(out.values()) + ";"


def html(s: str) -> str:
    """Escape a label for an html=1 cell (allow <br>, <b>, <i>, <u>)."""
    return s


class Diagram:
    """A draw.io page.

    font_scale multiplies every font size when the file is written, and sy stretches every
    y coordinate and height, so a diagram can be made readable at report width without
    redrawing it: larger text wraps onto more lines inside boxes that grow taller, while the
    width of the diagram, which sets how far it is shrunk on the page, stays the same.
    """
    def __init__(self, name: str, font_scale: float = 1.0, sy: float = 1.0):
        self.name = name
        self.cells: list[str] = []
        self.n = 0
        self.font_scale = font_scale
        self.sy = sy

    def _id(self) -> str:
        self.n += 1
        return f"c{self.n}"

    def _pts(self, points):
        return [(px, py * self.sy) for px, py in points] if points else points

    # --- vertices --------------------------------------------------------
    def box(self, label, x, y, w, h, style=BOX, parent="1"):
        # stick-figure actors keep their proportions; everything else stretches with sy
        y, h = (y * self.sy, h) if "umlActor" in style else (y * self.sy, h * self.sy)
        cid = self._id()
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{_merge(style)}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return cid

    def text(self, label, x, y, w, h, style=TEXT):
        return self.box(label, x, y, w, h, style)

    # --- edges -----------------------------------------------------------
    def edge(self, src, tgt, label="", style=EDGE, points=None, exit=None, entry=None, offset=None):
        """offset: (dx, dy) shift of the label from the middle of the edge."""
        cid = self._id()
        points = self._pts(points)
        st = style
        if exit:
            st += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            st += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        pts = ""
        if points:
            pts = '<Array as="points">' + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points) + "</Array>"
        if offset:
            pts += f'<mxPoint x="{offset[0]}" y="{offset[1]}" as="offset"/>'
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{_merge(st)}" edge="1" parent="1" '
            f'source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')
        return cid

    def line(self, x1, y1, x2, y2, label="", style=EDGE_STRAIGHT, points=None):
        """Free edge between two coordinates (not attached to cells)."""
        y1, y2, points = y1 * self.sy, y2 * self.sy, self._pts(points)
        cid = self._id()
        pts = ""
        if points:
            pts = '<Array as="points">' + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points) + "</Array>"
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{_merge(style)}" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/>'
            f'<mxPoint x="{x2}" y="{y2}" as="targetPoint"/>{pts}</mxGeometry></mxCell>')
        return cid

    # --- UML helpers -----------------------------------------------------
    def uml_class(self, name, attrs, methods, x, y, w, stereotype=None, fill="#ffffff"):
        """Three-compartment class box. Returns the id of the header cell and total height."""
        line_h = 16
        head_h = 40 if stereotype else 26
        head = (f"<i>&laquo;{stereotype}&raquo;</i><br><b>{name}</b>" if stereotype else f"<b>{name}</b>")
        base = FONT + f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor=#000000;"
        hid = self.box(head, x, y, w, head_h, base + "fontSize=12;")
        cy = y + head_h
        if attrs is not None:
            ah = max(1, len(attrs)) * line_h + 8
            self.box("<br>".join(attrs) if attrs else "", x, cy, w, ah,
                     base + "align=left;verticalAlign=top;spacingLeft=6;spacingTop=2;fontSize=10;")
            cy += ah
        if methods is not None:
            mh = max(1, len(methods)) * line_h + 8
            self.box("<br>".join(methods) if methods else "", x, cy, w, mh,
                     base + "align=left;verticalAlign=top;spacingLeft=6;spacingTop=2;fontSize=10;")
            cy += mh
        # an invisible box covering the whole class so edges can attach to it
        cover = self.box("", x, y, w, cy - y, "rounded=0;html=1;fillColor=none;strokeColor=none;")
        return cover, cy - y

    # --- output ----------------------------------------------------------
    def xml(self) -> str:
        body = "".join(self.cells)
        if self.font_scale != 1.0:
            k = self.font_scale
            body = re.sub(r"fontSize=(\d+(?:\.\d+)?)", lambda m: f"fontSize={round(float(m[1]) * k, 1)}", body)
            body = re.sub(r"font-size:(\d+(?:\.\d+)?)px", lambda m: f"font-size:{round(float(m[1]) * k, 1)}px", body)
        return ('<mxfile host="drawio"><diagram name="' + escape(self.name) + '">'
                '<mxGraphModel dx="1200" dy="800" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" '
                'arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0" background="#ffffff">'
                '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + body +
                '</root></mxGraphModel></diagram></mxfile>')


# --- Sequence diagram builder ------------------------------------------------
class Sequence:
    """
    Simple sequence-diagram layout in the GeoSync / ParkEase style:
    :Lifeline header boxes (or a stick-figure actor), dashed lifelines,
    activation bars, solid call arrows and dashed open return arrows.
    """
    def __init__(self, name, participants, gap=175, head_w=130):
        self.d = Diagram(name)
        self.parts = participants          # list of (key, label, kind) kind in {"actor","box"}
        self.gap = gap
        self.head_w = head_w
        self.x = {key: 40 + head_w / 2 + i * gap for i, (key, _, _) in enumerate(participants)}
        self.top = 20
        self.y0 = 112 if participants[0][2] == "actor" else 95   # first message y
        self.msgs = []                     # (kind, a, b, label)
        self.frames = []                   # (label, guard, first_idx, last_idx)

    def call(self, a, b, label):
        self.msgs.append(("call", a, b, label)); return len(self.msgs) - 1

    def ret(self, a, b, label):
        self.msgs.append(("ret", a, b, label)); return len(self.msgs) - 1

    def self_call(self, a, label):
        self.msgs.append(("self", a, a, label)); return len(self.msgs) - 1

    def frame(self, kind, guard, first, last, inset=0):
        self.frames.append((kind, guard, first, last, inset))

    def build(self) -> Diagram:
        d = self.d
        step = 42
        ys = []
        y = self.y0
        # a message that opens a loop frame gets extra room above it for the frame's [guard] label
        starts = {}
        for _, _, first, _, _ in self.frames:
            starts[first] = starts.get(first, 0) + 1
        for i, (kind, *_) in enumerate(self.msgs):
            y += 18 * starts.get(i, 0)
            ys.append(y)
            y += step + (22 if kind == "self" else 0)
        bottom = y + 20

        # headers + lifelines
        for key, label, kind in self.parts:
            cx = self.x[key]
            if kind == "actor":
                d.box(label, cx - 15, self.top, 30, 45, ACTOR)
                line_top = self.top + 82
            else:
                d.box(label, cx - self.head_w / 2, self.top, self.head_w, 40, BOX)
                line_top = self.top + 40
            d.line(cx, line_top, cx, bottom, style=LINE + "dashed=1;")

        # activation bars: the first participant is active throughout; every other
        # participant is active from an incoming call until it returns.
        first_key = self.parts[0][0]
        extra = lambda i: 22 if self.msgs[i][0] == "self" else 0
        for key, _, _ in self.parts:
            idx = [i for i, (_, a, b, _) in enumerate(self.msgs) if key in (a, b)]
            if not idx:
                continue
            if key == first_key:
                d.box("", self.x[key] - 5, ys[idx[0]] - 6, 10, ys[idx[-1]] + extra(idx[-1]) + 16 - ys[idx[0]], BOX)
                continue
            start, last, sent = None, None, False
            for i, (kind, a, b_, _) in enumerate(self.msgs):
                if key not in (a, b_):
                    continue
                incoming = kind == "call" and b_ == key and a != key
                if start is not None and incoming and not sent:
                    # previous call was one-way (no reply, no outgoing work): close its bar
                    d.box("", self.x[key] - 5, start, 10, ys[last] - start + 12, BOX)
                    start = None
                if start is None:
                    start, sent = ys[i], False
                if a == key and kind != "ret":
                    sent = True
                last = i
                if kind == "ret" and a == key:
                    d.box("", self.x[key] - 5, start, 10, ys[i] - start + 6, BOX)
                    start = None
            if start is not None:
                d.box("", self.x[key] - 5, start, 10, ys[last] + extra(last) + 12 - start, BOX)

        # frames (loop / opt)
        for kind, guard, first, last, inset in self.frames:
            keys = set()
            for i in range(first, last + 1):
                keys.update([self.msgs[i][1], self.msgs[i][2]])
            xs = [self.x[k] for k in keys]
            x1, x2 = min(xs) - 95 + inset, max(xs) + 95 + 230 * (max(xs) == min(xs)) - inset
            y1 = ys[first] - 46 + inset // 3
            y2 = ys[last] + (22 if self.msgs[last][0] == "self" else 0) + 16 - inset // 3
            d.box(kind, x1, y1, x2 - x1, y2 - y1, FRAME)
            d.text(f"[{guard}]", min(xs) + 12, y1 + 3, len(guard) * 6 + 16, 18, TEXT_L + "fontSize=10;fillColor=#ffffff;whiteSpace=nowrap;")

        # messages
        for (kind, a, b, label), y in zip(self.msgs, ys):
            xa, xb = self.x[a], self.x[b]
            if kind == "self":
                d.line(xa + 5, y, xa + 5, y + 22, style=EDGE_STRAIGHT,
                       points=[(xa + 40, y), (xa + 40, y + 22)])
                d.text(label, xa + 44, y + 1, len(label) * 6.6 + 8, 20, TEXT_L + "fillColor=#ffffff;whiteSpace=nowrap;")
                continue
            off = 5 if xb > xa else -5
            style = (DASH_OPEN if kind == "ret" else EDGE_STRAIGHT) + "verticalAlign=bottom;labelBackgroundColor=#ffffff;"
            d.line(xa + off, y, xb - off, y, label=label, style=style)
        return d
