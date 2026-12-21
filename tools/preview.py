#!/usr/bin/env python3
"""
Overhead CAD-style blueprint renderer for Sylva/Whittier Dual Mainline.
Renders:
  - bin/Screenshots/stage1_overhead.png
  - bin/Screenshots/stage2_overhead.png
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
from track import m, N, S, O, bez, length

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, "Data", "Map.json")
SYLVATIE_PATH = "/home/jamesp/railroadermods/sylvatie/Data/Map.json"
CST_PATH = "/home/jamesp/railroadermods/captivescotttie/Data/Map.json"
DS_PATH = "/home/jamesp/railroadermods/dillsborosanity/Data/Map.json"
BMR_EWY_PATH = "/home/jamesp/.local/share/Steam/steamapps/compatdata/1683150/pfx/drive_c/users/steamuser/Documents/Railroader/Mods/bmr-east-whittier-yard/Data/Map.json"
OUT_STAGE1 = os.path.join(ROOT, "bin", "Screenshots", "stage1_overhead.png")
OUT_STAGE2 = os.path.join(ROOT, "bin", "Screenshots", "stage2_overhead.png")
OUT_STAGE3 = os.path.join(ROOT, "bin", "Screenshots", "stage3_overhead.png")
OUT_STAGE5 = os.path.join(ROOT, "bin", "Screenshots", "stage5_overhead.png")
OUT_STAGE6 = os.path.join(ROOT, "bin", "Screenshots", "stage6_overhead.png")
OUT_STAGE7 = os.path.join(ROOT, "bin", "Screenshots", "stage7_overhead.png")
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

    # Apply mod road/object point overrides into O for accurate preview rendering
    for oid, ov in mod.get("objects", {}).items():
        if oid in O and isinstance(ov, dict):
            pts_ov = ov.get("params", {}).get("points", {})
            pts_dst = O[oid].get("params", {}).get("points", {})
            for pk, pv in pts_ov.items():
                if pk in pts_dst and isinstance(pv, dict):
                    for k, v in pv.items():
                        pts_dst[pk][k] = v

    compN = dict(N)
    compS = {}
    if os.path.exists(SYLVATIE_PATH):
        st = json.load(open(SYLVATIE_PATH))
        compN.update(st["graph"]["nodes"])
        for k, v in st["graph"]["segments"].items():
            if "tie" in k:
                compS[k] = v
    if os.path.exists(CST_PATH):
        cst = json.load(open(CST_PATH))
        for k, v in cst["graph"]["nodes"].items():
            if v is not None and "position" in v:
                compN[k] = v
        for k, v in cst["graph"]["segments"].items():
            if v is not None and k.startswith("jamesplotts/cst/"):
                compS[k] = v
    if os.path.exists(DS_PATH):
        ds = json.load(open(DS_PATH))
        for k, v in ds["graph"]["nodes"].items():
            if v is not None and "position" in v:
                compN[k] = v
        for k, v in ds["graph"]["segments"].items():
            if v is not None and k.startswith("jamesplotts/dillsborosanity/") and k != "jamesplotts/dillsborosanity/main-west":
                compS[k] = v
    if os.path.exists(BMR_EWY_PATH):
        bmr = json.load(open(BMR_EWY_PATH))
        for k, v in bmr["graph"]["nodes"].items():
            if v is not None and "position" in v:
                compN[k] = v
        for k, v in bmr["graph"]["segments"].items():
            if v is not None and k not in S and v.get("a") in compN and v.get("b") in compN:
                compS[k] = v
    return mod, allN, allS, compN, compS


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
    # Rivers first (soft dark river blue)
    for rid, obj in O.items():
        if obj.get("builtinId") != "river":
            continue
        op = obj.get("position", [0, 0, 0])
        pts_dict = obj.get("params", {}).get("points", {})
        if not pts_dict:
            continue
        wpts = []
        for k in sorted(pts_dict.keys()):
            pt = pts_dict[k]
            if not pt or "position" not in pt:
                continue
            rp = pt["position"]
            wpts.append((op[0] + rp[0], op[1] + rp[1], op[2] + rp[2], pt.get("width", 28.0)))
        for i in range(len(wpts) - 1):
            a, b = wpts[i], wpts[i + 1]
            if max(a[0], b[0]) < x0 - 80 or min(a[0], b[0]) > x1 + 80:
                continue
            if max(a[2], b[2]) < z0 - 80 or min(a[2], b[2]) > z1 + 80:
                continue
            rw = max(6, int(((a[3] + b[3]) * 0.5) * scale))
            d.line([tp(a), tp(b)], fill=(25, 44, 66), width=rw)
            if rw > 8:
                d.line([tp(a), tp(b)], fill=(31, 56, 84), width=rw - 6)

    for rid, obj in O.items():
        if obj.get("builtinId") != "road":
            continue
        op = obj.get("position", [0, 0, 0])
        pts_dict = obj.get("params", {}).get("points", {})
        if not pts_dict:
            continue
        wpts = []
        for k in sorted(pts_dict.keys()):
            pt = pts_dict[k]
            if not pt or "position" not in pt:
                continue
            rp = pt["position"]
            wpts.append((op[0] + rp[0], op[1] + rp[1], op[2] + rp[2]))
        if len(wpts) < 2:
            continue
        for i in range(len(wpts) - 1):
            a, b = wpts[i], wpts[i + 1]
            if max(a[0], b[0]) < x0 - 40 or min(a[0], b[0]) > x1 + 40:
                continue
            if max(a[2], b[2]) < z0 - 40 or min(a[2], b[2]) > z1 + 40:
                continue
            rw = max(3, int(6.5 * scale))
            d.line([tp(a), tp(b)], fill=(52, 56, 62), width=rw)
            if rw > 4:
                d.line([tp(a), tp(b)], fill=(72, 76, 82), width=rw - 4)


def draw_panel(im, box, bounds, allN, allS, compN, compS, highlight_grp, prev_grps, title, show_labels, small, title_font):
    px0, py0, px1, py1 = box
    pw, ph = px1 - px0, py1 - py0
    x0, x1, z0, z1 = bounds

    sx = pw / (x1 - x0)
    sz = ph / (z1 - z0)
    scale = min(sx, sz)
    cx_w = (x0 + x1) / 2.0
    cz_w = (z0 + z1) / 2.0
    cx_p = (px0 + px1) / 2.0
    cy_p = (py0 + py1) / 2.0

    def tps(p):
        return (cx_p - px0 + (p[0] - cx_w) * scale, cy_p - py0 - (p[2] - cz_w) * scale)

    sub = Image.new("RGB", (pw, ph), (22, 24, 28))
    d = ImageDraw.Draw(sub)

    span_x = x1 - x0
    grid_step = 200 if span_x > 1200 else (50 if span_x > 400 else 20)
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

    draw_roads(d, tps, x0, x1, z0, z1, scale)

    # Landmarks
    for oid, obj in O.items():
        p = obj.get("position")
        if not p or not (x0 - 30 <= p[0] <= x1 + 30 and z0 - 30 <= p[2] <= z1 + 30):
            continue
        if oid in ("agent-sylva", "agent-dillsboro", "agent-wilmot"):
            x, y = tps(p)
            r = max(5, int(4.5 * scale))
            d.rectangle([x - r * 2.0, y - r * 0.85, x + r * 2.0, y + r * 0.85], fill=(65, 85, 110), outline=(140, 175, 215), width=2)
            lbl = {"agent-sylva": "Sylva Depot", "agent-dillsboro": "Dillsboro Depot", "agent-wilmot": "Wilmot Station"}[oid]
            dy_lbl = -(r + 14) if oid == "agent-wilmot" else (r + 8)
            d.text((x, y + dy_lbl), lbl, font=small, fill=(175, 205, 235), anchor="mt")
        elif oid.startswith("sy-downtown-storefront") or oid.startswith("sy-store"):
            x, y = tps(p)
            r = max(2, int(3.2 * scale))
            d.rectangle([x - r, y - r, x + r, y + r], fill=(45, 48, 55), outline=(70, 75, 85), width=1)

    hl_set = {highlight_grp} if isinstance(highlight_grp, str) else set(highlight_grp)

    # Base tracks
    for sk, sv in allS.items():
        grp = sv.get("groupId", "")
        if grp in hl_set or grp in prev_grps:
            continue
        na, nb = allN[sv["a"]], allN[sv["b"]]
        pa, pb = na["position"], nb["position"]
        if max(pa[0], pb[0]) < x0 - 60 or min(pa[0], pb[0]) > x1 + 60:
            continue
        if max(pa[2], pb[2]) < z0 - 60 or min(pa[2], pb[2]) > z1 + 60:
            continue
        pts = [tps(p) for p in bez(na, nb, 60)]
        is_br = (sv.get("flags") or 0) & 2
        is_tun = (sv.get("flags") or 0) & 8
        if is_br:
            draw_bridge_ties(d, pts, (145, 115, 78), width=2, half_w=max(4, int(2.0 * scale)))
            d.line(pts, fill=(210, 185, 145), width=max(3, int(1.6 * scale)))
        elif is_tun:
            d.line(pts, fill=(115, 105, 130), width=max(6, int(3.2 * scale)))
            draw_dashed(d, pts, fill=(215, 220, 228), width=max(2, int(1.3 * scale)), step=8)
        elif grp in ("sylva-paperboard", "db-yard", "dby-ext-2st"):
            d.line(pts, fill=(95, 155, 110), width=max(2, int(1.2 * scale)))
        elif grp in ("db-engsvc", "db-engsvc-lead"):
            d.line(pts, fill=(145, 150, 215), width=max(2, int(1.2 * scale)))
        elif grp == "db-rock":
            d.line(pts, fill=(170, 130, 85), width=max(2, int(1.1 * scale)))
        elif sk in ("S2f1", "Svhn", "Sr40"):
            d.line(pts, fill=(140, 140, 165), width=max(2, int(1.2 * scale)))
        else:
            d.line(pts, fill=(215, 220, 228), width=max(2, int(1.4 * scale)))

    # Draw Dillsboro turntable if in view
    tt = m["graph"]["turntables"].get("tt-dillsboro", {}).get("position")
    if tt and x0 - 30 <= tt[0] <= x1 + 30 and z0 - 30 <= tt[2] <= z1 + 30:
        tx, ty = tps(tt)
        tr = max(6, int(15.0 * scale))
        d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], outline=(215, 175, 95), width=2)

    # Companion mods (SylvaTie, CaptiveScottTie) in dashed cyan
    for sk, sv in compS.items():
        na, nb = compN[sv["a"]], compN[sv["b"]]
        pa, pb = na["position"], nb["position"]
        if max(pa[0], pb[0]) < x0 - 60 or min(pa[0], pb[0]) > x1 + 60:
            continue
        if max(pa[2], pb[2]) < z0 - 60 or min(pa[2], pb[2]) > z1 + 60:
            continue
        pts = [tps(p) for p in bez(na, nb, 60)]
        draw_dashed(d, pts, fill=(70, 215, 235), width=max(2, int(1.3 * scale)), step=9)

    # Earlier Dual Mainline stages in muted purple
    for sk, sv in allS.items():
        if sv.get("groupId") not in prev_grps:
            continue
        na, nb = allN[sv["a"]], allN[sv["b"]]
        pts = [tps(p) for p in bez(na, nb, 60)]
        d.line(pts, fill=(160, 115, 245), width=max(3, int(1.6 * scale)))

    # Highlighted stage track & bridges
    for sk, sv in allS.items():
        if sv.get("groupId") not in hl_set:
            continue
        na, nb = allN[sv["a"]], allN[sv["b"]]
        pa, pb = na["position"], nb["position"]
        if max(pa[0], pb[0]) < x0 - 60 or min(pa[0], pb[0]) > x1 + 60:
            continue
        if max(pa[2], pb[2]) < z0 - 60 or min(pa[2], pb[2]) > z1 + 60:
            continue
        pts = [tps(p) for p in bez(na, nb, 80)]
        is_br = (sv.get("flags") or 0) & 2
        is_tun = (sv.get("flags") or 0) & 8
        if is_br:
            draw_bridge_ties(d, pts, (255, 185, 45), width=2, half_w=max(5, int(2.4 * scale)))
            d.line(pts, fill=(255, 200, 60), width=max(4, int(2.0 * scale)))
        elif is_tun:
            d.line(pts, fill=(140, 60, 175), width=max(7, int(3.5 * scale)))
            draw_dashed(d, pts, fill=(255, 130, 235), width=max(3, int(1.7 * scale)), step=8)
        else:
            d.line(pts, fill=(255, 90, 54), width=max(3, int(1.8 * scale)))

    # Key node labels
    for nid, label, dx, dy, col in show_labels:
        node = allN.get(nid)
        if not node:
            continue
        x, y = tps(node["position"])
        if not (0 <= x <= pw and 0 <= y <= ph):
            continue
        r = 5 if scale > 2.0 else 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(20, 20, 20), width=1)
        if abs(dx) > 10 or abs(dy) > 10:
            d.line([(x, y), (x + dx * 0.78, y + dy * 0.78)], fill=(140, 145, 155), width=1)
        d.text((x + dx, y + dy), label, font=small, fill=col, anchor="mm")

    d.rectangle([0, 0, pw, 30], fill=(16, 18, 22))
    d.text((12, 15), title, font=title_font, fill=(235, 240, 248), anchor="lm")

    bar_m = 200 if span_x > 1200 else (50 if span_x > 400 else 20)
    bar_px = bar_m * scale
    bx1, by1 = pw - 18, ph - 18
    bx0 = bx1 - bar_px
    d.line([(bx0, by1), (bx1, by1)], fill=(200, 205, 215), width=3)
    d.line([(bx0, by1 - 5), (bx0, by1 + 2)], fill=(200, 205, 215), width=2)
    d.line([(bx1, by1 - 5), (bx1, by1 + 2)], fill=(200, 205, 215), width=2)
    d.text(((bx0 + bx1) / 2, by1 - 12), f"{bar_m} m", font=small, fill=(200, 205, 215), anchor="mm")

    d.rectangle([0, 0, pw - 1, ph - 1], outline=(60, 66, 76), width=2)
    im.paste(sub, (px0, py0))


def render_stage2(allN, allS, compN, compS):
    W, H = 1800, 1200
    im = Image.new("RGB", (W, H), (14, 16, 20))
    d = ImageDraw.Draw(im)

    h1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    title_f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)

    d.text((22, 18), "Sylva/Whittier Dual Mainline  —  Stage 2 Overhead Track Plan (v0.2.1)", font=h1, fill=(240, 244, 250))
    d.text((22, 46), "2,063 m (1.28 mi) new track  |  4.45 m centers  |  27.6 m wood bridge (flags=2)  |  Scott Tie backing crossover  |  Prereq: Stage 1 ($500)", font=small, fill=(165, 175, 190))

    d.rectangle([970, 10, W - 18, 66], fill=(22, 24, 28), outline=(55, 60, 70), width=1)
    row1 = [
        ((255, 90, 54), "Stage 2 New Track"),
        ((255, 200, 60), "Stage 2 New Wood Bridge (27.6m)"),
        ((215, 220, 228), "Existing Mainline / Sidings"),
    ]
    row2 = [
        ((160, 115, 245), "Stage 1 Track"),
        ((70, 215, 235), "CaptiveScottTie / SylvaTie (dashed)"),
    ]
    lx = 985
    for col, txt in row1:
        d.line([(lx, 26), (lx + 22, 26)], fill=col, width=5)
        d.text((lx + 28, 26), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 26
    lx = 985
    for col, txt in row2:
        d.line([(lx, 49), (lx + 22, 49)], fill=col, width=5)
        d.text((lx + 28, 49), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 26
    d.text((W - 42, 38), "N ↑", font=title_f, fill=(200, 210, 225), anchor="mm")

    # Top panel: Full Stage 2 corridor (Dillsboro Depot -> Scott Tie Plant -> Sylva Depot)
    overview_labels = [
        ("Nldf", "West Tie-In (Nldf)", 45, 34, (255, 130, 95)),
        (P + "s2-br-e", "NEW Wood Bridge (27.6m)", 60, 34, (255, 200, 60)),
        ("N0in", "Broad Curve (R=236m)", 0, -28, (215, 220, 228)),
        ("Nscu", "Scott Tie Plant + CaptiveScottTie (North)", -30, -52, (70, 215, 235)),
        ("Nocr", "East Tie-In (Nocr)", -20, 32, (255, 130, 95)),
        ("No9a", "Stage 1 ->", 22, -24, (160, 115, 245)),
    ]
    draw_panel(
        im,
        (20, 78, W - 20, 620),
        (22250, 24800, -1520, -830),
        allN, allS, compN, compS,
        P + "stage2", {P + "stage1"},
        "FULL STAGE 2 OVERVIEW  —  Dillsboro Depot (West)  →  Scott Tie Plant  →  Sylva Depot (East)",
        overview_labels, small, title_f,
    )

    # Bottom-Left: West Detail (Dillsboro Depot East, s2-west-sw/Navi crossover, new 27.6m wooden bridge)
    west_labels = [
        ("Nceu", "Nceu (to Locust Pin Co.)", 72, 26, (215, 220, 228)),
        ("Nj85", "Dillsboro N Siding", -18, -36, (215, 220, 228)),
        (P + "s2-west-sw", "s2-west-sw (R=173m, dy=-0.11cm)", 92, 34, (255, 130, 95)),
        ("Navi", "Navi (4.45m clear!)", -52, -28, (215, 220, 228)),
        (P + "s2-navi", "s2-navi (4.45m SE)", 74, 24, (255, 130, 95)),
        ("N9hw", "Old Bridge Sa9y (27.6m)", -70, -24, (210, 185, 145)),
        (P + "s2-br-e", "NEW Wood Bridge (27.6m)", 55, 42, (255, 200, 60)),
    ]
    draw_panel(
        im,
        (20, 636, 610, H - 18),
        (22430, 22770, -1425, -1115),
        allN, allS, compN, compS,
        P + "stage2", {P + "stage1"},
        "WEST DETAIL  —  Dillsboro East (Nldf/Navi) & Wood Bridges",
        west_labels, small, title_f,
    )

    # Bottom-Center: Scott Tie Plant & backing crossover detail
    mid_labels = [
        ("Nscu", "Scott Tie Switch (Nscu -> Spug)", -48, -46, (215, 220, 228)),
        (P + "s2-tie-xo-n", "XO North (30m E, dy=-0.02cm)", -10, -24, (255, 130, 95)),
        (P + "s2-tie-xo-s", "XO South (55m, R=126m, dy=+0.02cm)", -35, 36, (255, 130, 95)),
        (P + "s2-nscu", "Track 2 South (6.7m clear of CST)", -35, 48, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (622, 636, 1188, H - 18),
        (23590, 24020, -1025, -860),
        allN, allS, compN, compS,
        P + "stage2", {P + "stage1"},
        "SCOTT TIE PLANT  —  Backing Crossover (Track 2 -> Spug)",
        mid_labels, small, title_f,
    )

    # Bottom-Right: East Detail (Sylva Depot West, Nocr/Nj2f S5w1 crossover, sy-mill-st clearance)
    east_labels = [
        ("Nxfl", "Nxfl (Sylva Depot North)", 30, -32, (215, 220, 228)),
        ("Nocr", "Nocr (New Turnout, dy=0.00cm)", 10, 48, (255, 130, 95)),
        ("Nj2f", "Nj2f (S5w1 Crossover)", -42, -32, (215, 220, 228)),
        (P + "s2-nj2f", "s2-nj2f (6.5m N of Mill St)", -46, 26, (255, 130, 95)),
        (P + "s2-n6hy", "s2-n6hy (4.45m S)", 18, 28, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (1200, 636, W - 20, H - 18),
        (24200, 24500, -985, -865),
        allN, allS, compN, compS,
        P + "stage2", {P + "stage1"},
        "EAST DETAIL  —  Sylva Depot West (Nocr / S5w1)",
        east_labels, small, title_f,
    )

    os.makedirs(os.path.dirname(OUT_STAGE2), exist_ok=True)
    im.save(OUT_STAGE2)
    print("Saved:", OUT_STAGE2)


def render_stage3_4(allN, allS, compN, compS):
    W, H = 1800, 1200
    im = Image.new("RGB", (W, H), (14, 16, 20))
    d = ImageDraw.Draw(im)

    h1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    title_f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)

    d.text((22, 18), "Sylva/Whittier Dual Mainline  —  Stages 3 & 4 Overhead Track Plan (v0.4.0)", font=h1, fill=(240, 244, 250))
    d.text((22, 46), "Stage 3: Dillsboro Depot -> Yard E (273 m, $250)  |  Stage 4: Yard W -> West Dillsboro (350 m, $250)  |  Dillsboro Yard untouched", font=small, fill=(165, 175, 190))

    d.rectangle([970, 10, W - 18, 66], fill=(22, 24, 28), outline=(55, 60, 70), width=1)
    row1 = [
        ((255, 90, 54), "Stage 3 & 4 New Track"),
        ((215, 220, 228), "Existing Main / Sidings"),
        ((95, 155, 110), "Dillsboro Yard"),
    ]
    row2 = [
        ((145, 150, 215), "Engine Service"),
        ((70, 215, 235), "DillsboroSanity (dashed)"),
        ((160, 115, 245), "Stage 2 Track"),
    ]
    lx = 985
    for col, txt in row1:
        d.line([(lx, 26), (lx + 22, 26)], fill=col, width=5)
        d.text((lx + 28, 26), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 26
    lx = 985
    for col, txt in row2:
        d.line([(lx, 49), (lx + 22, 49)], fill=col, width=5)
        d.text((lx + 28, 49), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 26
    d.text((W - 42, 38), "N ↑", font=title_f, fill=(200, 210, 225), anchor="mm")

    # Top panel: Full Dillsboro overview showing BOTH Stage 3 (right) and Stage 4 (left)!
    # Pass highlight_grp as a tuple/set? Let's temporarily highlight stage3 and put stage4 in a set - wait draw_panel checks equality,
    # so let's make draw_panel accept a set for highlight_grp!
    overview_labels = [
        ("N5ur", "Stage 4 West (N5ur, West Dillsboro Siding)", 115, -16, (255, 130, 95)),
        (P + "s4-east-sw", "Stage 4 East (s4-east-sw)", 75, -24, (255, 130, 95)),
        ("Nlbz", "Dillsboro Yard & Engine Service (untouched)", 0, 42, (95, 155, 110)),
        ("Ntky0olv6", "Stage 3 West (Ntky0olv6)", -40, -34, (255, 130, 95)),
        ("Nahq", "Stage 3 East (Nahq)", -25, -28, (255, 130, 95)),
        ("Nldf", "<- Stage 2", 36, 20, (160, 115, 245)),
    ]
    draw_panel(
        im,
        (20, 78, W - 20, 620),
        (20830, 22600, -1775, -1230),
        allN, allS, compN, compS,
        {P + "stage3", P + "stage4"}, {P + "stage1", P + "stage2"},
        "FULL DILLSBORO OVERVIEW  —  Stage 4 West End (350 m)  |  Dillsboro Yard  |  Stage 3 East End (273 m)",
        overview_labels, small, title_f,
    )

    # Bottom-Left: Stage 4 Detail (Dillsboro Yard West -> West Dillsboro Siding)
    west_labels = [
        ("N5ur", "N5ur (New Turnout, dy=-0.01cm)", 105, -16, (255, 130, 95)),
        ("N6cv", "N6cv (Ssua Crossover)", -74, 24, (215, 220, 228)),
        (P + "s4-nfqs", "s4-nfqs (4.45m NE)", 72, -18, (255, 130, 95)),
        ("N4jx", "Dillsboro Yard W (N4jx, SW)", -88, 22, (95, 155, 110)),
        (P + "s4-east-sw", "s4-east-sw (R=150m, dy=0.00cm)", 102, -20, (255, 130, 95)),
        ("Nhnf", "Nhnf (77.5m SE)", -62, 22, (215, 220, 228)),
    ]
    draw_panel(
        im,
        (20, 636, W // 2 - 8, H - 18),
        (20870, 21310, -1650, -1240),
        allN, allS, compN, compS,
        {P + "stage4"}, {P + "stage1", P + "stage2", P + "stage3"},
        "STAGE 4 DETAIL  —  Dillsboro Yard West (s4-east-sw)  →  West Dillsboro Siding (N5ur)",
        west_labels, small, title_f,
    )

    # Bottom-Right: Stage 3 Detail (Dillsboro Depot West -> Dillsboro Yard East)
    east_labels = [
        ("Nahq", "Nahq (New Turnout, dy=-0.03cm)", -20, -38, (255, 130, 95)),
        ("Njl4", "Njl4 (Ssag Crossover)", 28, 36, (215, 220, 228)),
        (P + "s3-njl4", "s3-njl4 (5.65m N)", -28, -32, (255, 130, 95)),
        ("Noie", "US-441 Overpass (60m wide)", -24, -36, (190, 195, 205)),
        ("Nmt7", "Dillsboro Yard E (Nmt7, S)", 36, 36, (95, 155, 110)),
        ("Ntky0olv6", "Ntky0olv6 (New Turnout, dy=-0.01cm)", -22, -38, (255, 130, 95)),
        ("Npzd", "db-yard Lead (Npzd, South)", 30, 36, (95, 155, 110)),
    ]
    draw_panel(
        im,
        (W // 2 + 8, 636, W - 20, H - 18),
        (21860, 22300, -1700, -1420),
        allN, allS, compN, compS,
        {P + "stage3"}, {P + "stage1", P + "stage2", P + "stage4"},
        "STAGE 3 DETAIL  —  Dillsboro Depot (Nahq)  →  US-441 Overpass  →  Dillsboro Yard E (Ntky0olv6)",
        east_labels, small, title_f,
    )

    os.makedirs(os.path.dirname(OUT_STAGE3), exist_ok=True)
    im.save(OUT_STAGE3)
    print("Saved:", OUT_STAGE3)


def render_stage5(allN, allS, compN, compS):
    W, H = 1800, 1200
    im = Image.new("RGB", (W, H), (14, 16, 20))
    d = ImageDraw.Draw(im)

    h1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    title_f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)

    d.text((22, 18), "Sylva/Whittier Dual Mainline  —  Stage 5 Overhead Track Plan (v0.5.1)", font=h1, fill=(240, 244, 250))
    d.text((22, 46), "3,179 m (1.98 mi)  |  60m Cowee Bridge + 269m Cowee Tunnel (8m, explosives) + Barkers Pulpwood XO + 35m Bridge  |  Prereq: Stage 4 ($750)", font=small, fill=(165, 175, 190))

    d.rectangle([970, 10, W - 18, 66], fill=(22, 24, 28), outline=(55, 60, 70), width=1)
    row1 = [
        ((255, 90, 54), "Stage 5 New Track"),
        ((255, 200, 60), "New Wooden Bridges (flags=2)"),
        ((255, 130, 235), "New Cowee Tunnel (flags=8)"),
    ]
    row2 = [
        ((215, 220, 228), "Existing Mainline / Sidings"),
        ((31, 56, 84), "Tuckasegee River"),
    ]
    lx = 985
    for col, txt in row1:
        d.line([(lx, 26), (lx + 22, 26)], fill=col, width=5)
        d.text((lx + 28, 26), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 22
    lx = 985
    for col, txt in row2:
        d.line([(lx, 49), (lx + 22, 49)], fill=col, width=5)
        d.text((lx + 28, 49), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 26
    d.text((W - 42, 38), "N ↑", font=title_f, fill=(200, 210, 225), anchor="mm")

    # Top panel: Full Stage 5 overview (Barkers Creek Siding -> Cowee Tunnel & Bridge -> West Dillsboro Siding)
    overview_labels = [
        ("Nson", "West Tie-In: Barkers Creek (Nson)", 115, 22, (255, 130, 95)),
        (P + "s5-28-nxub", "NEW Barkers Wood Bridge (35m)", 115, -24, (255, 200, 60)),
        ("Nnns", "Pulpwood Spur (SW)", -72, 24, (215, 220, 228)),
        ("Nosq", "River Valley Parallel (4.45m NE)", 0, 32, (255, 130, 95)),
        (P + "s5-04-nfgs", "NEW Cowee Tunnel (269m, 8m centers, explosives)", -85, -38, (255, 150, 240)),
        (P + "s5-02-nrt5", "NEW Cowee Wood Bridge (60m)", -115, 10, (255, 200, 60)),
        ("N9rz", "East Tie-In: West Dillsboro (N9rz)", -125, -14, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (20, 78, W - 20, 620),
        (18050, 20880, -1000, 520),
        allN, allS, compN, compS,
        {P + "stage5"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4"},
        "FULL STAGE 5 OVERVIEW  —  Barkers Creek Siding (Nson)  ←  Cowee Tunnel & Bridge  ←  West Dillsboro (N9rz)",
        overview_labels, small, title_f,
    )

    # Bottom-Left: Barkers Creek Detail (Nson, Nn83, Barkers Bridge, Pulpwood Spur + Backing Crossover)
    west_labels = [
        ("Nson", "Nson (New Turnout, dy=0.00cm)", 110, -18, (255, 130, 95)),
        ("Nn83", "Nn83 (Sv8d Crossover)", -78, 22, (215, 220, 228)),
        (P + "s5-28-nxub", "NEW Barkers Wood Bridge (35.4m)", 105, -26, (255, 200, 60)),
        ("Nnns", "Pulpwood Spur (Nnns, SW)", -88, 24, (215, 220, 228)),
        (P + "s5-bc-xo-sw", "XO SW (35m SE, dy=-0.20cm)", -96, 30, (255, 130, 95)),
        (P + "s5-bc-xo-ne", "XO NE (55m, dy=-0.06cm)", 92, -26, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (20, 636, 595, H - 18),
        (18140, 18580, 75, 490),
        allN, allS, compN, compS,
        {P + "stage5"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4"},
        "WEST DETAIL  —  Barkers Creek Siding, Bridge & Pulpwood XO",
        west_labels, small, title_f,
    )

    # Bottom-Center: Cowee Bridge & Cowee Tunnel Twin Bores Detail!
    mid_labels = [
        (P + "s5-02-nrt5", "NEW Cowee Bridge (60m, flags=2)", -125, 14, (255, 200, 60)),
        (P + "s5-03-nen8", "Widen 4.45m -> 8.0m NE", -115, 26, (255, 130, 95)),
        (P + "s5-04-nfgs", "NEW Cowee Tunnel E Portal (8m)", 22, -48, (255, 150, 240)),
        (P + "s5-05-nder", "NEW Tunnel W Portal (flags=8)", 12, -36, (255, 150, 240)),
        ("Nder", "Old Cowee Tunnel (264m)", -52, 34, (215, 220, 228)),
        (P + "s5-07-ntky0fu3p", "Taper 8m -> 4.45m", 0, -28, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (607, 636, 1215, H - 18),
        (20160, 20810, -790, -420),
        allN, allS, compN, compS,
        {P + "stage5"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4"},
        "COWEE DETAIL  —  Parallel Wood Bridge (60m) & Twin Tunnel (8m centers)",
        mid_labels, small, title_f,
    )

    # Bottom-Right: West Dillsboro West End Detail (N9rz, Nxvg, N3d7, Cowee Bridge approach)
    east_labels = [
        ("N9rz", "N9rz (New Turnout, dy=+0.002cm)", 118, 12, (255, 130, 95)),
        ("Nxvg", "West Dillsboro SW Siding", -96, 16, (215, 220, 228)),
        ("N3d7", "N3d7 (Skm6 Crossover)", -84, 10, (215, 220, 228)),
        (P + "s5-00-n3d7", "s5-00 (4.45m NE, R=194m)", 98, -10, (255, 130, 95)),
        (P + "s5-02-nrt5", "NEW Cowee Bridge (60m)", 92, -16, (255, 200, 60)),
    ]
    draw_panel(
        im,
        (1227, 636, W - 20, H - 18),
        (20560, 20870, -965, -650),
        allN, allS, compN, compS,
        {P + "stage5"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4"},
        "EAST DETAIL  —  West Dillsboro (N9rz / Skm6) & Cowee Bridge",
        east_labels, small, title_f,
    )

    os.makedirs(os.path.dirname(OUT_STAGE5), exist_ok=True)
    im.save(OUT_STAGE5)
    print("Saved:", OUT_STAGE5)


def render_stage6(allN, allS, compN, compS):
    W, H = 1800, 1200
    im = Image.new("RGB", (W, H), (14, 16, 20))
    d = ImageDraw.Draw(im)

    h1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    title_f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)

    d.text((22, 18), "Sylva/Whittier Dual Mainline  —  Stage 6 Overhead Track Plan (v0.6.0)", font=h1, fill=(240, 244, 250))
    d.text((22, 46), "4,347 m (2.70 mi)  |  4.45 m south centers (clear of river & Wilmot)  |  Sley Mica & Schist backing XO  |  Zero splits  |  Prereq: Stage 5 ($750)", font=small, fill=(165, 175, 190))

    d.rectangle([970, 10, W - 18, 66], fill=(22, 24, 28), outline=(55, 60, 70), width=1)
    row1 = [
        ((255, 90, 54), "Stage 6 New Track & Schist XO"),
        ((215, 220, 228), "Existing Mainline / Sidings"),
    ]
    row2 = [
        ((31, 56, 84), "Tuckasegee River (North/NE)"),
        ((160, 115, 245), "Earlier Stages"),
    ]
    lx = 985
    for col, txt in row1:
        d.line([(lx, 26), (lx + 22, 26)], fill=col, width=5)
        d.text((lx + 28, 26), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 30
    lx = 985
    for col, txt in row2:
        d.line([(lx, 49), (lx + 22, 49)], fill=col, width=5)
        d.text((lx + 28, 49), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 30
    d.text((W - 42, 38), "N ↑", font=title_f, fill=(200, 210, 225), anchor="mm")

    # Top panel: Full Stage 6 overview (Wilmot Siding -> Wilmot Station/Schist -> Big River Bend -> Barkers Creek W)
    overview_labels = [
        ("Nwrb", "West Tie-In: Wilmot Siding (Nwrb)", 115, 28, (255, 130, 95)),
        ("N28g", "Wilmot / Sley Schist (N)", -20, -34, (215, 220, 228)),
        ("N4a4", "Schist Backing XO (N4a4)", 30, 32, (255, 130, 95)),
        ("Nbt1", "South of Mainline (R >= 184m)", 0, 34, (255, 130, 95)),
        ("Nl96", "Big River Bend (Tuckasegee NE)", -120, 10, (255, 130, 95)),
        ("N97g", "East Tie-In: Barkers Creek W (N97g)", -115, -14, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (20, 78, W - 20, 620),
        (15450, 18580, 1020, 2620),
        allN, allS, compN, compS,
        {P + "stage6"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4", P + "stage5"},
        "FULL STAGE 6 OVERVIEW  —  Wilmot Siding (Nwrb)  ←  Wilmot / Schist  ←  River Bend  ←  Barkers Creek (N97g)",
        overview_labels, small, title_f,
    )

    # Bottom-Left: Wilmot Siding East Detail (Nwrb, Nfif, Soe2 crossover, Nvzw)
    west_labels = [
        ("Nvzw", "Wilmot NE Siding (Nvzw)", 68, -24, (215, 220, 228)),
        ("Nwrb", "Nwrb (New Turnout, dy=+0.01cm)", -68, 34, (255, 130, 95)),
        ("Nfif", "Nfif (Soe2 Crossover)", 48, -28, (215, 220, 228)),
        (P + "s6-26-nfif", "s6-nfif (4.45m SW, R=259m)", -25, 34, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (20, 636, 595, H - 18),
        (15500, 15920, 2180, 2530),
        allN, allS, compN, compS,
        {P + "stage6"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4", P + "stage5"},
        "WEST DETAIL  —  Wilmot Siding East (Nwrb / Soe2)",
        west_labels, small, title_f,
    )

    # Bottom-Center: Wilmot Station, Sley Mica & Schist & Backing Crossover (N4a4)
    mid_labels = [
        ("N79s", "Sley Mica & Schist Spur (North)", 0, -28, (215, 220, 228)),
        ("N28g", "Schist Switch (N28g)", 0, -28, (215, 220, 228)),
        ("N4a4", "XO North (N4a4, dy=-0.21cm)", 22, -36, (255, 130, 95)),
        (P + "s6-schist-xo-sw", "XO South (60m, R=120m, dy=-0.06cm)", -10, 40, (255, 130, 95)),
        (P + "s6-21-n28g", "Stage 6 South (4.45m S, clear of Wilmot)", -20, 36, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (607, 636, 1215, H - 18),
        (16420, 16840, 2190, 2400),
        allN, allS, compN, compS,
        {P + "stage6"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4", P + "stage5"},
        "WILMOT DETAIL  —  Sley Mica & Schist Backing Crossover (N4a4)",
        mid_labels, small, title_f,
    )

    # Bottom-Right: Barkers Creek West End Detail (s6-east-sw, N97g, Nkih, N8ua, s6-00-n8ua)
    east_labels = [
        ("Nkih", "Barkers NE Siding (Nkih)", 96, 12, (215, 220, 228)),
        (P + "s6-east-sw", "s6-east-sw (35m S, R=280m)", -105, 16, (255, 130, 95)),
        ("N8ua", "N8ua (4.45m clear!)", 82, -6, (215, 220, 228)),
        (P + "s6-00-n8ua", "s6-00-n8ua (4.45m SW)", -96, -12, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (1227, 636, W - 20, H - 18),
        (17640, 17960, 1020, 1320),
        allN, allS, compN, compS,
        {P + "stage6"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4", P + "stage5"},
        "EAST DETAIL  —  Barkers Creek North (s6-east-sw / N8ua — 4.45m Clear)",
        east_labels, small, title_f,
    )

    os.makedirs(os.path.dirname(OUT_STAGE6), exist_ok=True)
    im.save(OUT_STAGE6)
    print("Saved:", OUT_STAGE6)


def render_stage7(allN, allS, compN, compS):
    W, H = 1800, 1200
    im = Image.new("RGB", (W, H), (14, 16, 20))
    d = ImageDraw.Draw(im)

    h1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    title_f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)

    d.text((22, 18), "Sylva/Whittier Dual Mainline  —  Stage 7 Overhead Track Plan (v0.7.5)", font=h1, fill=(240, 244, 250))
    d.text((22, 46), "2,621 m (1.63 mi)  |  Continuous double track straight into East Whittier Interchange (Ntky0mkx8)  |  South highway shifted >= 9.1 m clear  |  Prereq: Stage 6 ($500)", font=small, fill=(165, 175, 190))

    d.rectangle([970, 10, W - 18, 66], fill=(22, 24, 28), outline=(55, 60, 70), width=1)
    row1 = [
        ((255, 90, 54), "Stage 7 New Track (Final)"),
        ((215, 220, 228), "Existing Mainline / Sidings"),
    ]
    row2 = [
        ((70, 215, 235), "BMR East Whittier Yard (dashed)"),
        ((31, 56, 84), "Tuckasegee River (North/NE)"),
    ]
    lx = 985
    for col, txt in row1:
        d.line([(lx, 26), (lx + 22, 26)], fill=col, width=5)
        d.text((lx + 28, 26), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 30
    lx = 985
    for col, txt in row2:
        d.line([(lx, 49), (lx + 22, 49)], fill=col, width=5)
        d.text((lx + 28, 49), txt, font=small, fill=(220, 225, 232), anchor="lm")
        lx += 28 + len(txt) * 7 + 30
    d.text((W - 42, 38), "N ↑", font=title_f, fill=(200, 210, 225), anchor="mm")

    # Top panel: Full Stage 7 overview (East Whittier Yard -> Valley Tangents -> Wilmot Siding West)
    overview_labels = [
        ("Ntky0mkx8", "West Tie-In: East Whittier Interchange (Ntky0mkx8)", -40, 34, (255, 130, 95)),
        ("N9m4", "BMR North Drill Track (dashed cyan)", 25, -34, (70, 215, 235)),
        ("N64h", "4.45 m South Parallel (R >= 208 m)", -10, 34, (255, 130, 95)),
        ("N6og", "770 m Valley Straight (Sa37)", -115, 22, (255, 130, 95)),
        ("Nss8", "East Tie-In: Thomas Valley North (s7-east-sw)", -145, -14, (255, 130, 95)),
    ]
    draw_panel(
        im,
        (20, 78, W - 20, 620),
        (13120, 15320, 2820, 4560),
        allN, allS, compN, compS,
        {P + "stage7"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4", P + "stage5", P + "stage6"},
        "FULL STAGE 7 OVERVIEW  —  East Whittier Interchange (Ntky0mkx8)  ←  River Valley  ←  Thomas Valley North (s7-east-sw)",
        overview_labels, small, title_f,
    )

    # Bottom-Left: East Whittier Yard / Interchange Detail (Ntky0mkx8, Njk9, shifted road, BMR yard!)
    west_labels = [
        ("Ntky0mkx8", "Ntky0mkx8 (New Turnout, dy=0.00cm)", 15, 42, (255, 130, 95)),
        (P + "s7-west-turn", "s7-west-turn (75m, R=202m / 244m BMR)", 35, 48, (255, 130, 95)),
        ("Njk9", "Njk9 Yard Throat (4.45m clear!)", 18, -56, (215, 220, 228)),
        (P + "s7-10-ntky0wvtf", "Shifted Highway (road >= 9.1m S clear)", 20, 42, (175, 182, 195)),
        ("Ntky0qmh8", "BMR North Drill Ssc50hzl6 (10.9m clear)", -55, -36, (70, 215, 235)),
    ]
    draw_panel(
        im,
        (20, 636, W // 2 - 8, H - 18),
        (13180, 13720, 4195, 4405),
        allN, allS, compN, compS,
        {P + "stage7"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4", P + "stage5", P + "stage6"},
        "WEST DETAIL  —  Continuous Double Track into East Whittier Interchange (Ntky0mkx8) & Shifted Highway",
        west_labels, small, title_f,
    )

    # Bottom-Right: Wilmot / Thomas Valley Siding North End Detail (s7-east-sw, Nss8, Nhes, s7-pre-nd8q, Nd8q, N2cc)
    east_labels = [
        ("Nhes", "Thomas Valley NE Siding (Nhes, MoW staging)", 165, 10, (215, 220, 228)),
        (P + "s7-east-sw", "s7-east-sw (25m S, R=163m, dy=0.00cm)", -160, 14, (255, 130, 95)),
        ("Nd8q", "Nd8q (4.45m clear!)", 100, -10, (215, 220, 228)),
        (P + "s7-pre-nd8q", "s7-pre-nd8q (4.45m SW, 15m before Nd8q)", -165, -8, (255, 130, 95)),
        ("N2cc", "Mainline Westbound (Ssl8)", 110, -14, (215, 220, 228)),
    ]
    draw_panel(
        im,
        (W // 2 + 8, 636, W - 20, H - 18),
        (14980, 15320, 2870, 3170),
        allN, allS, compN, compS,
        {P + "stage7"}, {P + "stage1", P + "stage2", P + "stage3", P + "stage4", P + "stage5", P + "stage6"},
        "EAST DETAIL  —  Thomas Valley / Wilmot Siding North (s7-east-sw / Nd8q — 4.45m Clear)",
        east_labels, small, title_f,
    )

    os.makedirs(os.path.dirname(OUT_STAGE7), exist_ok=True)
    im.save(OUT_STAGE7)
    print("Saved:", OUT_STAGE7)


def main():
    mod, allN, allS, compN, compS = load_merged()
    render_stage2(allN, allS, compN, compS)
    render_stage3_4(allN, allS, compN, compS)
    render_stage5(allN, allS, compN, compS)
    render_stage6(allN, allS, compN, compS)
    render_stage7(allN, allS, compN, compS)


if __name__ == "__main__":
    main()
