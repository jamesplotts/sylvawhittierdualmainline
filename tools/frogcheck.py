#!/usr/bin/env python3
"""
Standalone verification of Data/Map.json for Sylva/Whittier Dual Mainline:
- Validates graph integrity (all segment node refs exist, all touched node degrees in 1..3)
- Checks 3D frog intersections (< 2.0 cm vertical error) on all new/affected switches
- Verifies clearances against Sylva Coal & Lumber (Sve0) and SylvaTie (if present)
- Verifies bridge flags on bridge segments
"""
import json, math, os, sys
from track import N, S, bez, length, min_radius, check_frog

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, "Data", "Map.json")
SYLVATIE_PATH = "/home/jamesp/railroadermods/sylvatie/Data/Map.json"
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

    touched_nodes = set(mod["graph"]["nodes"]) | {"No9a", "Ngcv", "Ntbb", "N1oo"}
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
        ("No9a", "Sqq3", P + "s1-west"),
        (P + "s1-east-sw", "Stvw", P + "s1-east"),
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

    # 3. Verify wooden bridge flag
    br = allS.get(P + "s1-bridge")
    if not br or br.get("flags") != 2:
        errors.append("s1-bridge missing flags=2 (wooden bridge)")
    else:
        print(f"BRDG OK  {P + 's1-bridge':32s}: flags=2 (wooden bridge)")

    # 4. Clearance check against Sve0 (Sylva Coal & Lumber) and SylvaTie
    s1_segs = [k for k, v in mod["graph"]["segments"].items() if v.get("groupId") == P + "stage1"]
    s1_pts = []
    for sk in s1_segs:
        s1_pts.extend(bez(allN[allS[sk]["a"]], allN[allS[sk]["b"]], 60))

    sve0_pts = bez(allN[allS["Sve0"]["a"]], allN[allS["Sve0"]["b"]], 60)
    d_sve0 = min(math.hypot(a[0] - b[0], a[2] - b[2]) for a in s1_pts for b in sve0_pts)
    print(f"CLR  OK  {'vs Sve0 (Coal & Lumber)':32s}: min_dist={d_sve0:.2f} m")
    if d_sve0 < 4.0:
        errors.append(f"Too close to Sve0: {d_sve0:.2f} m")

    if os.path.exists(SYLVATIE_PATH):
        st = json.load(open(SYLVATIE_PATH))
        # Check for node/segment ID clashes with SylvaTie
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
            print(f"CLR  OK  {'vs ' + tsid:32s}: min_dist={d_t:.2f} m")
            if d_t < 4.0:
                errors.append(f"Too close to {tsid}: {d_t:.2f} m")

    if errors:
        print("\nERRORS:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
