#!/usr/bin/env python3
"""
Standalone verification of Data/Map.json for Sylva/Whittier Dual Mainline:
- Validates graph integrity (all segment node refs exist, all touched node degrees in 1..3)
- Checks 3D frog intersections (< 2.0 cm vertical error) on all new/affected switches
- Verifies bridge flags on wooden bridge segments
- Verifies clearances against Sylva Coal & Lumber (Sve0), SylvaTie, and CaptiveScottTie
"""
import json, math, os, sys
from track import N, S, bez, length, min_radius, check_frog

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, "Data", "Map.json")
SYLVATIE_PATH = "/home/jamesp/railroadermods/sylvatie/Data/Map.json"
CST_PATH = "/home/jamesp/railroadermods/captivescotttie/Data/Map.json"
DS_PATH = "/home/jamesp/railroadermods/dillsborosanity/Data/Map.json"
BMR_EWY_PATH = "/home/jamesp/.local/share/Steam/steamapps/compatdata/1683150/pfx/drive_c/users/steamuser/Documents/Railroader/Mods/bmr-east-whittier-yard/Data/Map.json"
P = "jamesplotts/swdm/"


def main():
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

    errors = []

    # 1. Node refs & degrees
    deg = {}
    for sk, sv in allS.items():
        if sv["a"] not in allN:
            errors.append(f"Segment {sk} missing node a={sv['a']}")
        if sv["b"] not in allN:
            errors.append(f"Segment {sk} missing node b={sv['b']}")
        deg[sv["a"]] = deg.get(sv["a"], 0) + 1
        deg[sv["b"]] = deg.get(sv["b"], 0) + 1

    touched_nodes = set(mod["graph"]["nodes"]) | {
        "No9a", "Ngcv", "Ntbb", "N1oo",
        "Nocr", "Nj2f", "Nldf", "Navi", "Nrji", "Nscu",
        "Nahq", "Njl4", "Nmt7", "Ntky0olv6",
        "Nhnf", "N4jx", "N5ur", "N6cv",
        "N9rz", "Nxvg", "N3d7", "Nl0e", "Nnns", "Nson", "Nn83",
        "N97g", "N8ua", "N4a4", "Nwrb", "Nfif",
        "Nss8", "Nd8q", "Ntky0wvtf", "Ntky0qmh8", "Njk9", "Ntky0mkx8",
    }
    for nk in sorted(touched_nodes):
        if nk not in allN:
            continue
        d = deg.get(nk, 0)
        if d < 1 or d > 3:
            errors.append(f"Node {nk} has invalid degree {d}")
        else:
            print(f"DEG  OK  {nk:32s}: degree={d}")

    # 2. 3D Frog checks
    def seg_from(sw, sid, n=400):
        s = allS[sid]
        pts = bez(allN[s["a"]], allN[s["b"]], n)
        return pts if s["a"] == sw else pts[::-1]

    switches = [
        # Stage 1
        ("No9a", "Sqq3", P + "s1-west"),
        (P + "s1-east-sw", "Stvw", P + "s1-east"),
        # Stage 2
        ("Nocr", "S5w1", P + "s2-east"),
        (P + "s2-tie-xo-n", "S27l", P + "s2-tie-xo"),
        (P + "s2-tie-xo-s", P + "s2-03-w", P + "s2-tie-xo"),
        (P + "s2-west-sw", P + "s2kj-east", P + "s2-west"),
        # Stage 3 (Dillsboro Depot -> Dillsboro Yard East) + Dillsboro Conditional Bypass
        ("Nahq", "Ssag", P + "s3-east"),
        (P + "s3-nmt7", P + "dills-01", P + "s3-west"),
        ("Ntky0olv6", "Stky0n9lg", P + "s3-west"),
        # Stage 4 (Dillsboro Yard West -> West Dillsboro Siding) + Dillsboro Conditional Bypass
        (P + "s4-east-sw", P + "sjkz-west", P + "s4-east"),
        (P + "s4-n4jx", P + "dills-08", P + "s4-east"),
        ("N5ur", "Ssua", P + "s4-west"),
        # Stage 5 (West Dillsboro SW -> South Cowee Bridge & Tunnel -> Diamond @ Ntky0wv29 -> Cowee West XO -> Barkers Creek)
        ("Nxvg", "Sj2c", P + "s5-east"),
        ("N9s8", "S3wp", P + "s5-cowee-xo"),
        (P + "s5-cowee-xo-ne", P + "s5-09", P + "s5-cowee-xo"),
        (P + "s5-bc-xo-sw", "Sgtv", P + "s5-bc-xo"),
        (P + "s5-bc-xo-ne", P + "s5-26-w", P + "s5-bc-xo"),
        ("Nson", "Sv8d", P + "s5-west"),
        # Stage 6 (Barkers Creek -> Wilmot, Sley Mica & Schist XO)
        (P + "s6-east-sw", P + "sekk-north", P + "s6-east"),
        ("N4a4", "Snt3", P + "s6-schist-xo"),
        (P + "s6-schist-xo-sw", P + "s6-20-w", P + "s6-schist-xo"),
        ("Nwrb", "Soe2", P + "s6-west"),
        # Stage 7 (Wilmot West -> East Whittier Yard / Interchange)
        (P + "s7-east-sw", P + "uaua-north", P + "s7-east"),
        ("Ntky0mkx8", "Stky05gr6", P + "s7-west"),
    ]
    for sw, s1, s2 in switches:
        hits = check_frog(seg_from(sw, s1), seg_from(sw, s2))
        if not hits:
            errors.append(f"Switch {sw} ({s1} vs {s2}): no frog crossing found")
        else:
            name, dist, ya, yb, diff_cm = hits[0]
            print(f"FROG OK  {sw:32s}: {name} at {dist:5.1f}m, dy={diff_cm:+.3f} cm")
            if abs(diff_cm) >= 2.0:
                errors.append(f"Switch {sw}: frog vertical diff {diff_cm:.2f} cm >= 2.0 cm")

    # 2b. Verify Cowee West diamond crossing (Ntky0wv29 <-> s5-diamond)
    da, db = allN.get("Ntky0wv29"), allN.get(P + "s5-diamond")
    if not da or not db or not da.get("isDiamond") or not db.get("isDiamond"):
        errors.append("Cowee West diamond nodes missing isDiamond=true")
    else:
        sep = math.dist(da["position"], db["position"])
        if sep >= 0.1:
            errors.append(f"Cowee West diamond nodes separated by {sep:.3f} m >= 0.1 m")
        for lbl, s1, s2 in [("Diamond E", "Stky039f4", P + "s5-07"), ("Diamond W", "Stky07oxz", P + "s5-08")]:
            sw1 = "Ntky0wv29"
            sw2 = P + "s5-diamond"
            hits = check_frog(seg_from(sw1, s1), seg_from(sw2, s2))
            if not hits:
                errors.append(f"{lbl}: no acute diamond frog found")
            else:
                name, dist, ya, yb, diff_cm = hits[0]
                print(f"DIAM OK  {lbl:32s}: {name} at {dist:5.2f}m, dy={diff_cm:+.3f} cm")
                if abs(diff_cm) >= 2.0:
                    errors.append(f"{lbl}: diamond frog vertical diff {diff_cm:.2f} cm >= 2.0 cm")

    # 3. Verify wooden bridge (flags=2) and tunnel (flags=8) flags
    for bseg in (P + "s1-bridge", P + "s2-bridge", P + "s5-cowee-bridge", P + "s5-barkers-bridge"):
        br = allS.get(bseg)
        if not br or br.get("flags") != 2:
            errors.append(f"{bseg} missing flags=2 (wooden bridge)")
        else:
            L = length(bez(allN[br["a"]], allN[br["b"]], 60))
            print(f"BRDG OK  {bseg:32s}: flags=2 (wooden bridge, {L:.1f} m)")

    for tseg in (P + "s5-cowee-tunnel",):
        tn = allS.get(tseg)
        if not tn or tn.get("flags") != 8:
            errors.append(f"{tseg} missing flags=8 (tunnel / explosives)")
        else:
            L = length(bez(allN[tn["a"]], allN[tn["b"]], 60))
            print(f"TUNL OK  {tseg:32s}: flags=8 (tunnel w/ blasting & portals, {L:.1f} m)")

    # 4. Clearance checks vs Sve0, SylvaTie, and CaptiveScottTie
    def stage_pts(grp):
        pts = []
        for sk, sv in mod["graph"]["segments"].items():
            if sv.get("groupId") == grp:
                pts.extend(bez(allN[sv["a"]], allN[sv["b"]], 60))
        return pts

    s1_pts = stage_pts(P + "stage1")
    s2_pts = stage_pts(P + "stage2")

    sve0_pts = bez(allN[allS["Sve0"]["a"]], allN[allS["Sve0"]["b"]], 60)
    d_sve0 = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s1_pts for b in sve0_pts)
    print(f"CLR  OK  {'S1 vs Sve0 (Coal & Lumber)':32s}: min_dist={d_sve0:.2f} m")
    if d_sve0 < 4.0:
        errors.append(f"Stage 1 too close to Sve0: {d_sve0:.2f} m")

    if os.path.exists(SYLVATIE_PATH):
        st = json.load(open(SYLVATIE_PATH))
        node_clash = set(mod["graph"]["nodes"]) & set(st["graph"]["nodes"])
        seg_clash = set(mod["graph"]["segments"]) & set(st["graph"]["segments"])
        if node_clash:
            errors.append(f"Node clash with SylvaTie: {node_clash}")
        if seg_clash:
            errors.append(f"Segment clash with SylvaTie: {seg_clash}")
        stN = dict(allN)
        stN.update(st["graph"]["nodes"])
        for tsid in ("jamesplotts/sylvatie/tie-1", "jamesplotts/sylvatie/tie-2"):
            s = st["graph"]["segments"][tsid]
            tpts = bez(stN[s["a"]], stN[s["b"]], 60)
            d_t = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s1_pts for b in tpts)
            print(f"CLR  OK  {'S1 vs ' + tsid.split('/')[-1]:32s}: min_dist={d_t:.2f} m")
            if d_t < 4.0:
                errors.append(f"Stage 1 too close to {tsid}: {d_t:.2f} m")

    if os.path.exists(CST_PATH):
        cst = json.load(open(CST_PATH))
        node_clash = set(mod["graph"]["nodes"]) & set(cst["graph"]["nodes"])
        seg_clash = set(mod["graph"]["segments"]) & set(cst["graph"]["segments"])
        if node_clash:
            errors.append(f"Node clash with CaptiveScottTie: {node_clash}")
        if seg_clash:
            errors.append(f"Segment clash with CaptiveScottTie: {seg_clash}")
        cstN = dict(allN)
        for k, v in cst["graph"]["nodes"].items():
            if v is not None and "position" in v:
                cstN[k] = v
        min_cst = 1e9
        for csid, s in cst["graph"]["segments"].items():
            if s is None or s["a"] not in cstN or s["b"] not in cstN:
                continue
            cpts = bez(cstN[s["a"]], cstN[s["b"]], 30)
            d_c = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s2_pts for b in cpts)
            min_cst = min(min_cst, d_c)
        print(f"CLR  OK  {'S2 vs CaptiveScottTie':32s}: min_dist={min_cst:.2f} m")
        if min_cst < 4.0:
            errors.append(f"Stage 2 too close to CaptiveScottTie: {min_cst:.2f} m")

    s3_pts = stage_pts(P + "stage3")
    s4_pts = stage_pts(P + "stage4")
    if os.path.exists(DS_PATH):
        ds = json.load(open(DS_PATH))
        node_clash = set(mod["graph"]["nodes"]) & set(ds["graph"]["nodes"])
        seg_clash = set(mod["graph"]["segments"]) & set(ds["graph"]["segments"])
        if node_clash:
            errors.append(f"Node clash with DillsboroSanity: {node_clash}")
        if seg_clash:
            errors.append(f"Segment clash with DillsboroSanity: {seg_clash}")
        dsN = dict(allN)
        for k, v in ds["graph"]["nodes"].items():
            if v is not None and "position" in v:
                dsN[k] = v
        min_ds = 1e9
        for dsid, s in ds["graph"]["segments"].items():
            if s is None or dsid in ("Ssb4", "jamesplotts/dillsborosanity/main-west") or s["a"] not in dsN or s["b"] not in dsN:
                continue
            dpts = bez(dsN[s["a"]], dsN[s["b"]], 25)
            d_d = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s4_pts for b in dpts)
            min_ds = min(min_ds, d_d)
        print(f"CLR  OK  {'S4 vs DillsboroSanity':32s}: min_dist={min_ds:.2f} m")
        if min_ds < 4.5:
            errors.append(f"Stage 4 too close to DillsboroSanity: {min_ds:.2f} m")
    dby_pts = [p for sk, s in S.items() if s.get("groupId") == "db-yard" for p in bez(N[s["a"]], N[s["b"]], 25)]
    d_dby3 = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s3_pts for b in dby_pts)
    d_dby4 = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s4_pts for b in dby_pts)
    print(f"CLR  OK  {'S3 vs Dillsboro Yard':32s}: min_dist={d_dby3:.2f} m")
    print(f"CLR  OK  {'S4 vs Dillsboro Yard':32s}: min_dist={d_dby4:.2f} m")

    s5_pts = stage_pts(P + "stage5")
    bc_pts = [p for sk in ("Sl75", "Spgl") for p in bez(N[S[sk]["a"]], N[S[sk]["b"]], 30)]
    d_bc = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s5_pts for b in bc_pts)
    print(f"CLR  OK  {'S5 vs Barkers Pulpwood Spur':32s}: min_dist={d_bc:.2f} m")
    if d_bc < 4.0:
        errors.append(f"Stage 5 too close to Barkers Creek Pulpwood Spur: {d_bc:.2f} m")

    s6_pts = stage_pts(P + "stage6")
    sch_pts = [p for sk in ("S92v", "Ssnb", "Sip2") for p in bez(N[S[sk]["a"]], N[S[sk]["b"]], 30)]
    d_sch = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s6_pts for b in sch_pts)
    print(f"CLR  OK  {'S6 vs Sley Mica & Schist':32s}: min_dist={d_sch:.2f} m")
    if d_sch < 4.0:
        errors.append(f"Stage 6 too close to Sley Mica & Schist: {d_sch:.2f} m")

    s7_pts = stage_pts(P + "stage7")
    if os.path.exists(BMR_EWY_PATH):
        bmr = json.load(open(BMR_EWY_PATH))
        node_clash = set(mod["graph"]["nodes"]) & set(bmr["graph"]["nodes"])
        seg_clash = set(mod["graph"]["segments"]) & set(bmr["graph"]["segments"])
        if node_clash:
            errors.append(f"Node clash with bmr-east-whittier-yard: {node_clash}")
        if seg_clash:
            errors.append(f"Segment clash with bmr-east-whittier-yard: {seg_clash}")
        bmrN = dict(allN)
        for k, v in bmr["graph"]["nodes"].items():
            if v is not None and "position" in v:
                bmrN[k] = v
        min_bmr = 1e9
        for bsid, s in bmr["graph"]["segments"].items():
            if s is None or bsid in S or s.get("a") not in bmrN or s.get("b") not in bmrN:
                continue
            pa, pb = bmrN[s["a"]]["position"], bmrN[s["b"]]["position"]
            if pa[0] < 13300 and pb[0] < 13300:
                continue
            bpts = bez(bmrN[s["a"]], bmrN[s["b"]], 25)
            d_b = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s7_pts for b in bpts)
            min_bmr = min(min_bmr, d_b)
        print(f"CLR  OK  {'S7 vs BMR East Whittier Yard':32s}: min_dist={min_bmr:.2f} m")
        if min_bmr < 4.5:
            errors.append(f"Stage 7 too close to bmr-east-whittier-yard: {min_bmr:.2f} m")

    # 5. Adjacent siding-switch clearance checks across all 12 tie-ins (must be >= 4.0 m)
    adj_sw_checks = [
        ("S1 W vs Ngcv", P + "s1-west", "Ngcv"),
        ("S2 E vs Nj2f", P + "s2-east", "Nj2f"),
        ("S2 W vs Navi", P + "s2-west", "Navi"),
        ("S3 E vs Njl4", P + "s3-east", "Njl4"),
        ("S3 W vs Nmt7", P + "s3-west", "Nmt7"),
        ("S4 E vs N4jx", P + "s4-east", "N4jx"),
        ("S4 W vs N6cv", P + "s4-west", "N6cv"),
        ("S5 E vs N3d7", P + "s5-east", "N3d7"),
        ("S5 W vs Nn83", P + "s5-west", "Nn83"),
        ("S6 E vs N8ua", P + "s6-east", "N8ua"),
        ("S6 W vs Nfif", P + "s6-west", "Nfif"),
        ("S7 E vs Nd8q", P + "s7-00", "Nd8q"),
        ("S7 W vs Njk9", P + "s7-12", "Njk9"),
    ]
    for label, seg_id, sw_nid in adj_sw_checks:
        sv = allS[seg_id]
        pts = bez(allN[sv["a"]], allN[sv["b"]], 120)
        ps = allN[sw_nid]["position"]
        d = min(math.hypot(p[0] - ps[0], p[2] - ps[2]) for p in pts)
        print(f"SWC  OK  {label:32s}: clr={d:.2f} m")
        if d < 4.0:
            errors.append(f"{label} pinch at switch {sw_nid}: {d:.2f} m < 4.0 m")

    if errors:
        print("\nERRORS:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
