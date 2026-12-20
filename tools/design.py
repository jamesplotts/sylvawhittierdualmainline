#!/usr/bin/env python3
"""
Design generator for Sylva/Whittier Dual Mainline (Data/Map.json).

Stage 1: Sylva Depot to Paperboard Throat (~385 m, incl. 46.3 m wooden bridge).
- Runs parallel 4.45 m south of the existing mainline from Sylva Depot's south siding
  (No9a) straight east across a new parallel wooden bridge beside Srrh (flags=2),
  parallel to S377, and curves into a new turnout on Stvw west of N1oo (and clear
  of the sy-cross-road grade crossing).
- Keeps Sqq3 (No9a -> Ngcv) as a built-in west crossover and stays clear of
  Sylva Coal & Lumber (Sve0) and SylvaTie (sylvatie) on the north side of S377.
- All Stage 1 new segments live in group "jamesplotts/swdm/stage1" so the
  TrackConstructionMilestone can hide them until started, stake them for MOW
  construction (including wooden bridge beams/abutments), and enable them in Sandbox.
"""
import json, math, os
from track import N, S, bez, length, min_radius, sample_at_dist, node_obj, check_frog

PREFIX = "jamesplotts/swdm/"
OUT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data", "Map.json")


def offset_pt(p, h_deg, pitch_deg, south_m):
    """Offset a point to the right (+south_m when heading east ~90 deg)."""
    h = math.radians(h_deg)
    rx, rz = math.cos(h), -math.sin(h)
    return node_obj([p[0] + rx * south_m, p[1], p[2] + rz * south_m], h_deg, pitch_deg)


def offset_node(nid, south_m):
    n = N[nid]
    return offset_pt(n["position"], n["rotation"][1], n["rotation"][0], south_m)


def build_stage1():
    grp = PREFIX + "stage1"
    off = 4.45  # matches Sylva Depot siding spacing (No9a vs Nopo = 4.45 m)

    # Parallel nodes 4.45 m south of existing mainline nodes
    n_tr2 = offset_node("Ntr2", off)
    n_br_w = offset_node("Nomx", off)
    n_br_e = offset_node("N11c", off)
    n_tan_e = offset_node("Ntbb", off)

    # Sample Stvw (Ntbb -> N1oo, 113.93 m) for the east curve and tie-in switch.
    # Place east switch at d=85 m (28.9 m west of N1oo, 10 m west of sy-cross-road).
    stvw_pts = bez(N["Ntbb"], N["N1oo"], 400)
    p_c, h_c, pitch_c = sample_at_dist(stvw_pts, 30.0)
    n_curve = offset_pt(p_c, h_c, pitch_c, off)

    p_sw, h_sw, pitch_sw = sample_at_dist(stvw_pts, 85.0)
    n_east_sw = node_obj(p_sw, h_sw, pitch_sw)

    nodes = {
        PREFIX + "s1-tr2": n_tr2,
        PREFIX + "s1-br-w": n_br_w,
        PREFIX + "s1-br-e": n_br_e,
        PREFIX + "s1-tan-e": n_tan_e,
        PREFIX + "s1-curve": n_curve,
        PREFIX + "s1-east-sw": n_east_sw,
    }

    # Split Stvw at s1-east-sw, keeping the original Stvw id on the west half (both in sy-db
    # so existing track stays intact before Stage 1 is started).
    segments = {
        "Stvw": {
            "a": "Ntbb",
            "b": PREFIX + "s1-east-sw",
            "groupId": "sy-db",
        },
        PREFIX + "stvw-east": {
            "a": PREFIX + "s1-east-sw",
            "b": "N1oo",
            "groupId": "sy-db",
        },
        # Stage 1 new double-track segments (all in jamesplotts/swdm/stage1)
        PREFIX + "s1-west": {
            "a": "No9a",
            "b": PREFIX + "s1-tr2",
            "groupId": grp,
        },
        PREFIX + "s1-br-approach": {
            "a": PREFIX + "s1-tr2",
            "b": PREFIX + "s1-br-w",
            "groupId": grp,
        },
        PREFIX + "s1-bridge": {
            "a": PREFIX + "s1-br-w",
            "b": PREFIX + "s1-br-e",
            "groupId": grp,
            "flags": 2,  # TrackSegment.Flags.Bridge (wooden bridge -> requires bridge beams/wood & abutments)
        },
        PREFIX + "s1-mid": {
            "a": PREFIX + "s1-br-e",
            "b": PREFIX + "s1-tan-e",
            "groupId": grp,
        },
        PREFIX + "s1-curve-seg": {
            "a": PREFIX + "s1-tan-e",
            "b": PREFIX + "s1-curve",
            "groupId": grp,
        },
        PREFIX + "s1-east": {
            "a": PREFIX + "s1-curve",
            "b": PREFIX + "s1-east-sw",
            "groupId": grp,
        },
    }

    groups = {
        grp: {
            "enabled": True,
            "available": False,
        }
    }

    return groups, nodes, segments


def main():
    groups, nodes, segments = build_stage1()
    out = {
        "graph": {
            "groups": groups,
            "nodes": nodes,
            "segments": segments,
        }
    }

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")

    # Print summary metrics
    allN = dict(N)
    allN.update(nodes)
    total_s1 = 0.0
    print("=== Generated Data/Map.json ===")
    for sid, s in segments.items():
        pts = bez(allN[s["a"]], allN[s["b"]], 120)
        L = length(pts)
        R = min_radius(pts)
        dy = allN[s["b"]]["position"][1] - allN[s["a"]]["position"][1]
        grade = 100.0 * abs(dy) / L if L > 0 else 0.0
        if s["groupId"] == PREFIX + "stage1":
            total_s1 += L
        flg = f" flags={s['flags']}" if "flags" in s else ""
        print(f"  {sid:32s} len={L:6.2f}m  minR={R:8.1f}m  grade={grade:.2f}%  grp={s['groupId']}{flg}")
    print(f"Total Stage 1 construction length: {total_s1:.2f} m ({total_s1 / 1609.344:.3f} mi)")


if __name__ == "__main__":
    main()
