#!/usr/bin/env python3
"""
Overhead CAD-style blueprint renderer for Sylva/Whittier Dual Mainline.
Renders Stage 1 full overview + zoomed-in West (Depot/Bridges) and East (Paperboard/Wye) detail panels.
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
from track import m, N, S, O, bez, length

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, "Data", "Map.json")
SYLVATIE_PATH = "/home/jamesp/railroadermods/sylvatie/Data/Map.json"
OUT_STAGE1 = os.path.join(ROOT, "bin", "Screenshots", "stage1_overhead.png")
P = "jamesplotts/swdm/"


def load_merged():
    mod = json.load(open(MAP_PATH))
    allN = dict(N)
    for k, v in mod["graph"]["nodes"].items():
        if v is None:
            allN.pop(k, None)
        else:
            allN[k] = v
    allS = dict(S)
    for k, v in mod["graph"]["segments"].items():
        if v is None:
            allS.pop(k, None)
        else:
            allS[k] = v

    stN, stS = {}, {}
    if os.path.exists(SYLVATIE_PATH):
        st = json.load(open(SYLVATIE_PATH))
        stN = dict(N)
        stN.update(st["graph"]["nodes"])
        stS = {k: v for k, v in st["graph"]["segments"].items() if "tie" in k}
    return mod, allN, allS, stN, stS


def draw_dashed(d, pts, fill, width=3, step=10):
    acc = 0.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg_l = math.hypot(x1 - x0, y1 - y0)
        if int(acc / step) % 2 == 0:
            d.line([(x0, y0), (x1, y1)], fill=fill, width=width)
        acc += seg_l


def draw_bridge_ties(d, pts, color, width=2, half_w=5):
    for i in range(1, len(pts) - 1, 2):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        cx, cy = pts[i]
        d.line([(cx - nx * half_w, cy - ny * half_w), (cx + nx * half_w, cy + ny * half_w)], fill=color, width=width)


def draw_roads(d, tp, x0, x1, z0, z1, scale):
    road_ids = ["sy-w-main-st-1", "sy-cross-road", "sy-chipper-curve", "sy-spring-st", "sy-allen-st-1", "sy-paperboard-road"]
    for rid in road_ids:
        obj = O.get(rid)
        if not obj:
            continue
        op = obj.get("position", [0, 0, 0])
        pts_dict = obj.get("params", {}).get("points", {})
        if not pts_dict:
            continue
        # Order points by key name (Railroader orders road points alphabetically by key)
        wpts = []
        for k in sorted(pts_dict.keys()):
            pt = pts_dict[k]
            if not pt or "position" not in pt:
                continue
            rp = pt["position"]
            wx, wy, wz = op[0] + rp[0], op[1] + rp[1], op[2] + rp[2]
            wpts.append((wx, wy, wz))
        if len(wpts) < 2:
            continue
        # Only draw segments near view box
        for i in range(len(wpts) - 1):
            a, b = wpts[i], wpts[i + 1]
            if max(a[0], b[0]) < x0 - 40 or min(a[0], b[0]) > x1 + 40:
                continue
            if max(a[2], b[2]) < z0 - 40 or min(a[2], b[2]) > z1 + 40:
                continue
            rw = max(4, int(6.5 * scale))
            d.line([tp(a), tp(b)], fill=(52, 56, 62), width=rw)
            d.line([tp(a), tp(b)], fill=(72, 76, 82), width=max(1, rw - 4))


def draw_panel(im, box, bounds, mod, allN, allS, stN, stS, title, show_labels, font, small, title_font):
    px0, py0, px1, py1 = box
    pw, ph = px1 - px0, py1 - py0
    x0, x1, z0, z1 = bounds

    # Uniform scale preserving aspect ratio
    sx = pw / (x1 - x0)
    sz = ph / (z1 - z0)
    scale = min(sx, sz)
    cx_w = (x0 + x1) / 2.0
    cz_w = (z0 + z1) / 2.0
    cx_p = (px0 + px1) / 2.0
    cy_p = (py0 + py1) / 2.0

    def tp(p):
        return (cx_p + (p[0] - cx_w) * scale, cy_p - (p[2] - cz_w) * scale)

    # Create panel sub-image for clean clipping
    sub = Image.new("RGB", (pw, ph), (22, 24, 28))
    d = ImageDraw.Draw(sub)

    def tps(p):
        gx, gy = tp(p)
        return (gx - px0, gy - py0)

    # Subtle 50m coordinate grid
    grid_step = 50 if (x1 - x0) > 400 else 20
    gx = math.floor(x0 / grid_step) * grid_step
    while gx <= x1:
        sx_i = tps((gx, 0, z0))[0]
        d.line([(sx_i, 0), (sx_i, ph)], fill=(32, 35, 41), width=1)
        gx += grid_step
    gz = math.floor(z0 / grid_step) * grid_step
    while gz <= z1:
        sy_i = tps((x0, 0, gz))[1]
        d.line([(0, sy_i), (pw, sy_i)], fill=(32, 35, 41), width=1)
        gz += grid_step

    # Draw roads
    draw_roads(d, tps, x0, x1, z0, z1, scale)

    # Draw downtown / depot / paperboard landmarks
    for oid, obj in O.items():
        p = obj.get("position")
        if not p or not (x0 - 20 <= p[0] <= x1 + 20 and z0 - 20 <= p[2] <= z1 + 20):
            continue
        if oid == "agent-sylva":
            x, y = tps(p)
            r = max(6, int(5 * scale))
            d.rectangle([x - r * 2.2, y - r * 0.9, x + r * 2.2, y + r * 0.9], fill=(65, 85, 110), outline=(140, 175, 215), width=2)
            d.text((x, y + r + 8), "Sylva Depot", font=small, fill=(175, 205, 235), anchor="mt")
        elif oid.startswith("sy-downtown-storefront") or oid.startswith("sy-store"):
            x, y = tps(p)
            r = max(3, int(3.5 * scale))
            d.rectangle([x - r, y - r, x + r, y + r], fill=(45, 48, 55), outline=(70, 75, 85), width=1)

    # Draw base tracks (non-Stage1 first)
    s1_grp = P + "stage1"
    for sk, sv in allS.items():
        if sv.get("groupId") == s1_grp:
            continue
        na, nb = allN[sv["a"]], allN[sv["b"]]
        pa, pb = na["position"], nb["position"]
        if max(pa[0], pb[0]) < x0 - 40 or min(pa[0], pb[0]) > x1 + 40:
            continue
        if max(pa[2], pb[2]) < z0 - 40 or min(pa[2], pb[2]) > z1 + 40:
            continue
        pts = [tps(p) for p in bez(na, nb, 60)]
        grp = sv.get("groupId", "")
        is_br = (sv.get("flags") or 0) & 2
        if is_br:
            draw_bridge_ties(d, pts, (145, 115, 78), width=2, half_w=max(4, int(2.0 * scale)))
            d.line(pts, fill=(210, 185, 145), width=max(3, int(1.6 * scale)))
        elif grp == "sylva-paperboard":
            d.line(pts, fill=(95, 155, 110), width=max(2, int(1.2 * scale)))
        elif sk in ("S2f1", "Svhn", "Sr40"):
            d.line(pts, fill=(140, 140, 165), width=max(2, int(1.2 * scale)))
        else:
            d.line(pts, fill=(215, 220, 228), width=max(3, int(1.5 * scale)))

    # Draw SylvaTie (optional companion mod) in dashed cyan
    for sk, sv in stS.items():
        na, nb = stN[sv["a"]], stN[sv["b"]]
        pts = [tps(p) for p in bez(na, nb, 80)]
        draw_dashed(d, pts, fill=(70, 215, 235), width=max(2, int(1.4 * scale)), step=10)

    # Draw Stage 1 NEW tracks on top!
    for sk, sv in allS.items():
        if sv.get("groupId") != s1_grp:
            continue
        na, nb = allN[sv["a"]], allN[sv["b"]]
        pts = [tps(p) for p in bez(na, nb, 80)]
        is_br = (sv.get("flags") or 0) & 2
        if is_br:
            draw_bridge_ties(d, pts, (255, 185, 45), width=2, half_w=max(5, int(2.4 * scale)))
            d.line(pts, fill=(255, 200, 60), width=max(4, int(2.0 * scale)))
        else:
            d.line(pts, fill=(255, 90, 54), width=max(4, int(1.9 * scale)))

    # Highlight key switch / landmark nodes
    for nid, label, dx, dy, col in show_labels:
        node = allN.get(nid)
        if not node:
            continue
        x, y = tps(node["position"])
        if not (0 <= x <= pw and 0 <= y <= ph):
            continue
        r = 5 if scale > 2.5 else 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(20, 20, 20), width=1)
        # Draw leader line if offset
        if abs(dx) > 10 or abs(dy) > 10:
            d.line([(x, y), (x + dx * 0.78, y + dy * 0.78)], fill=(140, 145, 155), width=1)
        d.text((x + dx, y + dy), label, font=small, fill=col, anchor="mm")

    # Panel title bar
    d.rectangle([0, 0, pw, 30], fill=(16, 18, 22))
    d.text((12, 15), title, font=title_font, fill=(235, 240, 248), anchor="lm")

    # Scale bar in bottom-right
    bar_m = 50 if (x1 - x0) > 400 else 20
    bar_px = bar_m * scale
    bx1, by1 = pw - 18, ph - 18
    bx0 = bx1 - bar_px
    d.line([(bx0, by1), (bx1, by1)], fill=(200, 205, 215), width=3)
    d.line([(bx0, by1 - 5), (bx0, by1 + 2)], fill=(200, 205, 215), width=2)
    d.line([(bx1, by1 - 5), (bx1, by1 + 2)], fill=(200, 205, 215), width=2)
    d.text(((bx0 + bx1) / 2, by1 - 12), f"{bar_m} m", font=small, fill=(200, 205, 215), anchor="mm")

    # Border
    d.rectangle([0, 0, pw - 1, ph - 1], outline=(60, 66, 76), width=2)
    im.paste(sub, (px0, py0))


def main():
    mod, allN, allS, stN, stS = load_merged()

    W, H = 1800, 1180
    im = Image.new("RGB", (W, H), (14, 16, 20))
    d = ImageDraw.Draw(im)

    h1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    title_f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    small_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)

    # Header
    d.text((22, 18), "Sylva/Whittier Dual Mainline  —  Stage 1 Overhead Track Plan (v0.1.0)", font=h1, fill=(240, 244, 250))
    d.text((22, 46), "385.1 m (0.24 mi) new track  |  4.45 m track centers  |  46.3 m parallel wooden bridge (flags=2)  |  Prereq: East to Dillsboro & Sylva ($250)", font=small, fill=(165, 175, 190))

    # Legend bar (top right)
    legend = [
        ((255, 90, 54), "Stage 1 New Track"),
        ((255, 200, 60), "Stage 1 New Wooden Bridge (46.3m)"),
        ((215, 220, 228), "Existing Mainline / Siding"),
        ((70, 215, 235), "SylvaTie Mod (dashed)"),
        ((95, 155, 110), "Paperboard Yard"),
    ]
    d.rectangle([970, 10, W - 18, 66], fill=(22, 24, 28), outline=(55, 60, 70), width=1)
    row1 = legend[:3]
    row2 = legend[3:]
    lx = 985
    for col, txt in row1:
        d.line([(lx, 26), (lx + 22, 26)], fill=col, width=5)
        d.text((lx + 28, 26), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 28
    lx = 985
    for col, txt in row2:
        d.line([(lx, 49), (lx + 22, 49)], fill=col, width=5)
        d.text((lx + 28, 49), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 28
    # Compass N
    d.text((W - 42, 38), "N ↑", font=title_f, fill=(200, 210, 225), anchor="mm")

    # Top panel: Full Stage 1 overview (Sylva Depot -> Paperboard throat)
    overview_labels = [
        ("Nj2f", "Sylva Depot W (Nj2f)", 55, -26, (215, 220, 228)),
        ("Nopo", "Old Main (Nopo)", -35, -30, (215, 220, 228)),
        ("No9a", "Depot Siding Switch (No9a)", 45, 42, (255, 130, 95)),
        ("Nmfi", "Coal & Lumber (Sve0)", 24, -30, (210, 185, 145)),
        ("Ngcv", "Crossover (Ngcv)", 8, -14, (215, 220, 228)),
        (P + "s1-br-w", "NEW Wooden Bridge (46.3m)", 42, 36, (255, 200, 60)),
        ("Ntbb", "Ntbb", 0, -28, (215, 220, 228)),
        (P + "s1-east-sw", "East Tie-In (s1-east-sw)", 18, 38, (255, 130, 95)),
        ("N1oo", "Sylva Wye (N1oo)", 55, 24, (215, 220, 228)),
        ("Nxjz", "Paperboard Stub (Nxjz)", -58, -28, (70, 215, 235)),
        ("Nyi1", "Paperboard Throat (Nyi1)", -55, -26, (215, 220, 228)),
    ]
    draw_panel(
        im,
        (20, 78, W - 20, 610),
        (24330, 25230, -985, -815),
        mod, allN, allS, stN, stS,
        "FULL STAGE 1 OVERVIEW  —  Sylva Depot (West)  →  Scott's Creek Bridges  →  Paperboard Throat (East)",
        overview_labels,
        small_b, small, title_f,
    )

    # Bottom-Left panel: Zoom on West Tie-in (Sylva Depot, Sqq3 crossover, Coal & Lumber, parallel wooden bridges)
    west_labels = [
        ("Nopo", "Nopo (North Depot Track)", -35, -30, (215, 220, 228)),
        ("No9a", "No9a (New Turnout, dy=+0.03cm)", 22, 36, (255, 130, 95)),
        ("Ngcv", "Ngcv (Sqq3 Crossover)", 12, -52, (215, 220, 228)),
        ("Nmfi", "Coal & Lumber Bridge (8.1m clear)", 40, -32, (210, 185, 145)),
        ("Nomx", "Old Bridge Srrh (46.3m)", 55, -34, (210, 185, 145)),
        (P + "s1-br-w", "New Wood Bridge West (s1-br-w)", -45, 42, (255, 200, 60)),
        (P + "s1-br-e", "New Wood Bridge East (s1-br-e)", 62, 42, (255, 200, 60)),
    ]
    draw_panel(
        im,
        (20, 626, W // 2 - 8, H - 18),
        (24620, 24865, -972, -895),
        mod, allN, allS, stN, stS,
        "WEST DETAIL  —  Sylva Depot Siding (No9a), Sqq3 Crossover & Parallel Wooden Bridges",
        west_labels,
        small_b, small, title_f,
    )

    # Bottom-Right panel: Zoom on East Tie-in (Ntbb, s1-curve, s1-east-sw, sy-cross-road, N1oo, SylvaTie)
    east_labels = [
        ("Ntbb", "Ntbb", 0, -38, (215, 220, 228)),
        (P + "s1-tan-e", "s1-tan-e (4.45m south)", -10, 34, (255, 130, 95)),
        (P + "s1-curve", "s1-curve (R=444m)", 18, 34, (255, 130, 95)),
        (P + "s1-east-sw", "s1-east-sw (dy=+0.41cm, 10m W of road)", 28, 50, (255, 130, 95)),
        ("N1oo", "N1oo (Sylva Wye Switch)", 54, 24, (215, 220, 228)),
        ("Nxjz", "Nxjz (SylvaTie -> Paperboard)", -60, -32, (70, 215, 235)),
        ("Nvoz", "Nvoz", -26, -18, (215, 220, 228)),
        ("Na0z", "Sylva Wye (Na0z)", 38, 22, (165, 165, 195)),
    ]
    draw_panel(
        im,
        (W // 2 + 8, 626, W - 20, H - 18),
        (24945, 25165, -965, -875),
        mod, allN, allS, stN, stS,
        "EAST DETAIL  —  East Tie-In (s1-east-sw), Road Crossing, Sylva Wye & SylvaTie Clearance",
        east_labels,
        small_b, small, title_f,
    )

    os.makedirs(os.path.dirname(OUT_STAGE1), exist_ok=True)
    im.save(OUT_STAGE1)
    print("Saved:", OUT_STAGE1)


if __name__ == "__main__":
    main()
