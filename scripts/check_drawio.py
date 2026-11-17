"""Geometric overlap check for a hand-placed draw.io file.

Checks: sibling boxes don't intersect, children sit inside their container,
every edge is a single straight segment, no edge crosses a third box,
and no two edges share a collinear stretch or cross each other.
"""
import re
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
cells = {c.get("id"): c for c in root.iter("mxCell")}
box, parent, containers = {}, {}, set()

def absolute(cid):
    c = cells[cid]
    g = c.find("mxGeometry")
    x, y, w, h = (float(g.get(k, 0)) for k in ("x", "y", "width", "height"))
    p = c.get("parent")
    if p in box:
        x += box[p][0]
        y += box[p][1]
    return (x, y, x + w, y + h)

for cid, c in cells.items():
    if c.get("vertex") == "1":
        parent[cid] = c.get("parent")
        if "swimlane" in c.get("style", ""):
            containers.add(cid)
# containers first so children resolve against them
for cid in sorted(parent, key=lambda i: i not in containers):
    box[cid] = absolute(cid)

problems = []
ids = list(box)
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        if parent[a] == b or parent[b] == a:
            continue
        A, B = box[a], box[b]
        if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]:
            problems.append(f"boxes overlap: {a} / {b}")
for cid, p in parent.items():
    if p in box:
        C, P = box[cid], box[p]
        header = 30
        if not (C[0] >= P[0] and C[2] <= P[2] and C[1] >= P[1] + header and C[3] <= P[3]):
            problems.append(f"{cid} is outside container {p}")

def port(style, key, default):
    m = re.search(rf"{key}=([\d.]+)", style)
    return float(m.group(1)) if m else default

segments = {}
for cid, c in cells.items():
    if c.get("edge") != "1":
        continue
    s, t = box[c.get("source")], box[c.get("target")]
    st = c.get("style", "")
    scx, scy = (s[0] + s[2]) / 2, (s[1] + s[3]) / 2
    tcx, tcy = (t[0] + t[2]) / 2, (t[1] + t[3]) / 2
    if "exitX" in st:
        x1 = s[0] + port(st, "exitX", .5) * (s[2] - s[0])
        y1 = s[1] + port(st, "exitY", .5) * (s[3] - s[1])
        x2 = t[0] + port(st, "entryX", .5) * (t[2] - t[0])
        y2 = t[1] + port(st, "entryY", .5) * (t[3] - t[1])
    elif abs(scx - tcx) < 1:      # stacked: vertical line between facing sides
        x1 = x2 = scx
        y1, y2 = (s[3], t[1]) if scy < tcy else (s[1], t[3])
    elif abs(scy - tcy) < 1:      # side by side: horizontal line
        y1 = y2 = scy
        x1, x2 = (s[2], t[0]) if scx < tcx else (s[0], t[2])
    else:
        problems.append(f"edge {cid} is not straight (centres not aligned)")
        continue
    if abs(x1 - x2) > 1 and abs(y1 - y2) > 1:
        problems.append(f"edge {cid} bends: ({x1},{y1}) -> ({x2},{y2})")
        continue
    seg = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
    segments[cid] = seg
    for bid, B in box.items():
        if bid in (c.get("source"), c.get("target")) or bid in containers:
            continue
        if seg[0] < B[2] and B[0] < seg[2] and seg[1] < B[3] and B[1] < seg[3] or (
            seg[0] == seg[2] and B[0] < seg[0] < B[2] and seg[1] < B[3] and B[1] < seg[3]) or (
            seg[1] == seg[3] and B[1] < seg[1] < B[3] and seg[0] < B[2] and B[0] < seg[2]):
            problems.append(f"edge {cid} crosses box {bid}")

eids = list(segments)
for i, a in enumerate(eids):
    for b in eids[i + 1:]:
        A, B = segments[a], segments[b]
        if A[0] <= B[2] and B[0] <= A[2] and A[1] <= B[3] and B[1] <= A[3]:
            problems.append(f"edges touch or cross: {a} / {b}")

print(f"{len(box)} shapes, {len(segments)} edges checked")
print("\n".join(problems) if problems else "OK: no overlaps or crossings")
sys.exit(1 if problems else 0)
