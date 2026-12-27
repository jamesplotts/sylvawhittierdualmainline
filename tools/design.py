#!/usr/bin/env python3
"""
Design generator for Sylva/Whittier Dual Mainline (Data/Map.json).

Stage 1: Sylva Depot to Paperboard Throat (~385 m, incl. 46.3 m wooden bridge).
Stage 2: Sylva Depot to Dillsboro Depot (~1,958 m / 1.22 mi, incl. 27.6 m wooden bridge).
- Leaves Sylva Depot's south siding (Nocr, deg 2 -> 3) straight west, keeping S5w1
  (Nocr -> Nj2f) as a built-in east crossover.
- Runs parallel 4.45 m south of the existing mainline past Scott Tie Plant and
  CaptiveScottTie (both north of the main), crosses a new 27.6 m parallel wooden
  bridge alongside Sa9y (flags=2), and ties into Nldf (deg 2 -> 3) at Dillsboro
  Depot East, keeping S3wh (Nldf -> Navi) as a built-in west crossover.
- Zero existing segments split in Stage 2!
"""
import json, math, os
from track import N, S, O, bez, length, min_radius, sample_at_dist, node_obj, tdir

PREFIX = "jamesplotts/swdm/"
OUT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data", "Map.json")


def offset_pt(p, h_deg, pitch_deg, right_m):
    """Offset a point to the right of heading h_deg (+right_m = south when heading ~90 deg east)."""
    h = math.radians(h_deg)
    rx, rz = math.cos(h), -math.sin(h)
    return node_obj([p[0] + rx * right_m, p[1], p[2] + rz * right_m], h_deg, pitch_deg)


def offset_node(nid, right_m):
    n = N[nid]
    return offset_pt(n["position"], n["rotation"][1], n["rotation"][0], right_m)


def oriented_dir(nid, toward_nid):
    """Unit 3D tangent of node nid pointing toward toward_nid, plus (yaw, pitch) in that direction."""
    n = N[nid]
    t = tdir(n["position"], n["rotation"], N[toward_nid]["position"])
    yaw = math.degrees(math.atan2(t[0], t[2])) % 360.0
    pitch = -math.degrees(math.atan2(t[1], math.hypot(t[0], t[2])))
    return t, yaw, pitch


def south_offset_westbound(nid, toward_west_nid, off_m=4.45):
    """Offset node nid to the SOUTH/SE (left when traveling east->west toward toward_west_nid)."""
    p = N[nid]["position"]
    t, yaw, pitch = oriented_dir(nid, toward_west_nid)
    L = math.hypot(t[0], t[2]) or 1.0
    sx, sz = -t[2] / L, t[0] / L
    return node_obj([p[0] + sx * off_m, p[1], p[2] + sz * off_m], yaw, pitch)


def north_offset_westbound(nid, toward_west_nid, off_m=4.45):
    """Offset node nid to the NORTH/NE (right when traveling east->west toward toward_west_nid)."""
    p = N[nid]["position"]
    t, yaw, pitch = oriented_dir(nid, toward_west_nid)
    L = math.hypot(t[0], t[2]) or 1.0
    nx, nz = t[2] / L, -t[0] / L
    return node_obj([p[0] + nx * off_m, p[1], p[2] + nz * off_m], yaw, pitch)


def build_stage1():
    grp = PREFIX + "stage1"
    off = 4.45  # matches Sylva Depot siding spacing (No9a vs Nopo = 4.45 m)

    n_tr2 = offset_node("Ntr2", off)
    n_br_w = offset_node("Nomx", off)
    # Extend Stage 1 wooden bridge 12 m east of N11c along S377 (58.3 m total) so s1-mid's
    # earth embankment stays well clear of Scott's Creek's east bank.
    s377_pts = bez(N["N11c"], N["Ntbb"], 400)
    p_be, h_be, pitch_be = sample_at_dist(s377_pts, 12.0)
    n_br_e = offset_pt(p_be, h_be, pitch_be, off)
    n_tan_e = offset_node("Ntbb", off)

    # Place east switch on Stvw at d=85 m (28.9 m west of N1oo, 10 m west of sy-cross-road).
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
            "flags": 2,  # wooden bridge -> bridge wood/beams & abutments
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
        grp: {"enabled": True, "available": False},
    }
    return groups, nodes, segments


def build_stage2():
    grp = PREFIX + "stage2"
    off = 4.45

    # Mainline nodes from Sylva Depot West (Nj2f) to Dillsboro approach (Nss3)
    chain = [
        "Nj2f", "N6hy", "Nrji", "Nscu", "Nqu3", "Ntky0mm38",
        "Ns1w", "Ngm4", "N0in", "Nnwt", "Nul0", "N9hw", "Nss3", "Navi",
    ]
    node_names = [
        "s2-nj2f", "s2-n6hy", "s2-nrji", "s2-nscu", "s2-nqu3", "s2-tie-w",
        "s2-ns1w", "s2-ngm4", "s2-n0in", "s2-nnwt", "s2-br-e", "s2-br-w", "s2-nss3",
    ]

    nodes = {}
    for i, name in enumerate(node_names):
        nodes[PREFIX + name] = south_offset_westbound(chain[i], chain[i + 1], off)

    # Node directly opposite Navi (4.45 m SE) so Stage 2 stays full 4.45 m clear of Navi switch,
    # then merges cleanly into s2-west-sw (30 m west of Nldf on S2kj, L=64.3 m, R=181 m, dy=-0.009 cm).
    nodes[PREFIX + "s2-navi"] = south_offset_westbound("Navi", "Nldf", off)
    s2kj_w = bez(N["Nldf"], N["Nceu"], 400)  # westbound Nldf -> Nceu
    pw_sw, hw_sw, pitchw_sw = sample_at_dist(s2kj_w, 30.0)
    nodes[PREFIX + "s2-west-sw"] = node_obj(pw_sw, hw_sw, pitchw_sw)

    # Scott Tie Plant crossover (east of Nscu along straight S27l):
    # Allows trains on Track 2 (south, opposite Scott Tie Plant) to back west across onto
    # Track 1 just east of Nscu and straight into the Scott Tie Plant spur (Spug).
    s27l_e_pts = bez(N["Nscu"], N["Nrji"], 400)  # Nscu -> Nrji (eastbound)
    pn_xo, hn_xo, pitchn_xo = sample_at_dist(s27l_e_pts, 30.0)
    nodes[PREFIX + "s2-tie-xo-n"] = node_obj(pn_xo, hn_xo, pitchn_xo)

    ps_xo_base, hs_xo, pitchs_xo = sample_at_dist(s27l_e_pts, 85.0)  # 55 m crossover length
    nodes[PREFIX + "s2-tie-xo-s"] = offset_pt(ps_xo_base, hs_xo, pitchs_xo, off)

    segments = {
        # Split S27l at s2-tie-xo-n preserving base a->b orientation (Nscu -> Nrji)
        "S27l": {
            "a": PREFIX + "s2-tie-xo-n",
            "b": "Nrji",
            "groupId": "sy-db",
        },
        PREFIX + "s27l-west": {
            "a": "Nscu",
            "b": PREFIX + "s2-tie-xo-n",
            "groupId": "sy-db",
        },
        # East tie-in straight west off Nocr (Sylva Depot south siding; S5w1 stays as crossover)
        PREFIX + "s2-east": {
            "a": "Nocr",
            "b": PREFIX + "s2-nj2f",
            "groupId": grp,
        },
        PREFIX + "s2-01": {"a": PREFIX + "s2-nj2f", "b": PREFIX + "s2-n6hy", "groupId": grp},
        PREFIX + "s2-02": {"a": PREFIX + "s2-n6hy", "b": PREFIX + "s2-nrji", "groupId": grp},
        PREFIX + "s2-03": {"a": PREFIX + "s2-nrji", "b": PREFIX + "s2-tie-xo-s", "groupId": grp},
        PREFIX + "s2-03-w": {"a": PREFIX + "s2-tie-xo-s", "b": PREFIX + "s2-nscu", "groupId": grp},
        PREFIX + "s2-tie-xo": {
            "a": PREFIX + "s2-tie-xo-s",
            "b": PREFIX + "s2-tie-xo-n",
            "groupId": grp,
            "priority": -1,
        },
        PREFIX + "s2-04": {"a": PREFIX + "s2-nscu", "b": PREFIX + "s2-nqu3", "groupId": grp},
        PREFIX + "s2-05": {"a": PREFIX + "s2-nqu3", "b": PREFIX + "s2-tie-w", "groupId": grp},
        PREFIX + "s2-06": {"a": PREFIX + "s2-tie-w", "b": PREFIX + "s2-ns1w", "groupId": grp},
        PREFIX + "s2-07": {"a": PREFIX + "s2-ns1w", "b": PREFIX + "s2-ngm4", "groupId": grp},
        PREFIX + "s2-08": {"a": PREFIX + "s2-ngm4", "b": PREFIX + "s2-n0in", "groupId": grp},
        PREFIX + "s2-09": {"a": PREFIX + "s2-n0in", "b": PREFIX + "s2-nnwt", "groupId": grp},
        PREFIX + "s2-10": {"a": PREFIX + "s2-nnwt", "b": PREFIX + "s2-br-e", "groupId": grp},
        PREFIX + "s2-bridge": {
            "a": PREFIX + "s2-br-e",
            "b": PREFIX + "s2-br-w",
            "groupId": grp,
            "flags": 2,  # 27.6 m parallel wooden bridge alongside Sa9y
        },
        PREFIX + "s2-11": {"a": PREFIX + "s2-br-w", "b": PREFIX + "s2-nss3", "groupId": grp},
        PREFIX + "s2-12": {"a": PREFIX + "s2-nss3", "b": PREFIX + "s2-navi", "groupId": grp},
        # Split S2kj 30 m west of Nldf (both halves stay in sy-db) so s2-west stays full 4.45 m clear of Navi
        "S2kj": {
            "a": "Nceu",
            "b": PREFIX + "s2-west-sw",
            "groupId": "sy-db",
        },
        PREFIX + "s2kj-east": {
            "a": PREFIX + "s2-west-sw",
            "b": "Nldf",
            "groupId": "sy-db",
        },
        # West tie-in into s2-west-sw (Dillsboro Depot east; S2kj-east + S3wh stays as 64 m crossover to Navi)
        PREFIX + "s2-west": {
            "a": PREFIX + "s2-navi",
            "b": PREFIX + "s2-west-sw",
            "groupId": grp,
        },
    }

    groups = {
        grp: {"enabled": True, "available": False},
    }
    return groups, nodes, segments


def build_stage3():
    """
    Stage 3: Dillsboro Depot to Dillsboro Yard (~273 m / 0.17 mi, East end of Dillsboro Yard).
    - Leaves Dillsboro Depot's north siding (Nahq, deg 2 -> 3) straight SW, keeping Ssag
      (Nahq <-> Njl4) as a built-in east crossover.
    - Passes under the center of the US-441 highway overpass (Noie) at 4.45 m north of the
      mainline and merges into Ntky0olv6 (deg 2 -> 3, 65 m west of Nmt7), keeping Stky0n9lg
      (Nmt7 <-> Ntky0olv6) as a built-in west crossover right at the Dillsboro Yard east throat.
    - Zero existing segments split in Stage 3!
    """
    grp = PREFIX + "stage3"
    off = 4.45

    nodes = {
        PREFIX + "s3-njl4": north_offset_westbound("Njl4", "Noie", 5.65),
        PREFIX + "s3-noie": north_offset_westbound("Noie", "Nmt7", off),
        PREFIX + "s3-nmt7": north_offset_westbound("Nmt7", "Ntky0olv6", off),
    }

    segments = {
        PREFIX + "s3-east": {"a": "Nahq", "b": PREFIX + "s3-njl4", "groupId": grp},
        PREFIX + "s3-01": {"a": PREFIX + "s3-njl4", "b": PREFIX + "s3-noie", "groupId": grp},
        PREFIX + "s3-02": {"a": PREFIX + "s3-noie", "b": PREFIX + "s3-nmt7", "groupId": grp},
        PREFIX + "s3-west": {"a": PREFIX + "s3-nmt7", "b": "Ntky0olv6", "groupId": grp},
    }

    groups = {
        grp: {"enabled": True, "available": False},
    }
    return groups, nodes, segments


def build_stage4():
    """
    Stage 4: Dillsboro Yard to West Dillsboro Siding (~350 m / 0.22 mi, West end of Dillsboro Yard).
    - Splits Sjkz 60 m SE of N4jx (both halves stay in sy-db so base track is intact pre-Stage 4)
      for an R=150 m turnout (dy=0.000 cm) onto the NE side of the mainline past Dillsboro Yard's
      west switch (N4jx).
    - Runs 4.45 m NE of N4jx -> Nxfb -> Nfqs -> N6cv and ties into West Dillsboro Passing Siding's
      NE track (N5ur, deg 2 -> 3), keeping Ssua (N5ur <-> N6cv) as a built-in west crossover.
    - Stays completely clear of Dillsboro Yard (SW), Dillsboro Engine Service, and DillsboroSanity.
    """
    grp = PREFIX + "stage4"
    off = 4.45

    sjkz_pts = bez(N["N4jx"], N["Nhnf"], 400)  # N4jx -> Nhnf (SE)
    p_sw, h_sw, pitch_sw = sample_at_dist(sjkz_pts, 60.0)
    n_east_sw = node_obj(p_sw, (h_sw + 180.0) % 360.0, -pitch_sw)

    nodes = {
        PREFIX + "s4-east-sw": n_east_sw,
        PREFIX + "s4-n4jx": north_offset_westbound("N4jx", "Nxfb", off),
        PREFIX + "s4-nfqs": north_offset_westbound("Nfqs", "N6cv", off),
        PREFIX + "s4-n6cv": north_offset_westbound("N6cv", "N5ur", off),
    }

    segments = {
        # Split Sjkz at s4-east-sw preserving base a->b orientation (N4jx -> Nhnf)
        "Sjkz": {"a": PREFIX + "s4-east-sw", "b": "Nhnf", "groupId": "sy-db"},
        PREFIX + "sjkz-west": {"a": "N4jx", "b": PREFIX + "s4-east-sw", "groupId": "sy-db"},
        # Stage 4 new track
        PREFIX + "s4-east": {"a": PREFIX + "s4-east-sw", "b": PREFIX + "s4-n4jx", "groupId": grp},
        PREFIX + "s4-01": {"a": PREFIX + "s4-n4jx", "b": PREFIX + "s4-nfqs", "groupId": grp},
        PREFIX + "s4-02": {"a": PREFIX + "s4-nfqs", "b": PREFIX + "s4-n6cv", "groupId": grp},
        PREFIX + "s4-west": {"a": PREFIX + "s4-n6cv", "b": "N5ur", "groupId": grp},
    }

    groups = {
        grp: {"enabled": True, "available": False},
    }
    return groups, nodes, segments


def build_stage5():
    """
    Stage 5: West Dillsboro to Barkers Creek (~3,260 m / 2.03 mi, North Cowee Bridges & North Cowee Tunnel).
    - Runs 100% on the NE (north/outside) side from West Dillsboro (N9rz) all the way to Barkers Creek
      (Nson) with ZERO track crossings and ZERO single-track sections!
    - Leaves West Dillsboro Passing Siding's NE track (N9rz, deg 2 -> 3, Frog dy=+0.002 cm), keeping
      Skm6 (N9rz <-> N3d7) as a built-in east crossover.
    - Curves gently NE across a 118.0 m wooden North Cowee East Bridge (flags=2, R=167 m, abutments
      -3.21 m / -3.09 m), bores a 367.2 m North Cowee Tunnel (flags=8, R=478 m, min cover +8.6 m,
      portals 64.8 m NE of Nfgs / 69.5 m NE of Nder — completely clear of base TunnelRockForm +-21.7 m
      rock collars!), crosses the Tuckasegee River bend on a 35.5 m wooden North Cowee West Bridge
      (flags=2, R=292 m, abutments -3.38 m / -2.35 m), and rejoins 4.45 m NE of Track 1 at Ntky0wv29.
    - Adds a 60 m Cowee West crossover (s5-cowee-xo) at N9s8, runs 4.45 m NE along the river valley
      opposite Barkers Creek Pulpwood Spur (with a 55.4 m backing crossover s5-bc-xo on Sgtv), crosses
      a 35.4 m parallel wooden bridge beside S2aq (flags=2), and ties straight into Barkers Creek
      Passing Siding's NE track (Nson, deg 2 -> 3, Frog dy=0.000 cm), keeping Sv8d as west crossover.
    """
    grp = PREFIX + "stage5"

    chain = [
        "N3d7", "Ngfy", "Nrt5", "Nen8", "Nfgs", "Nder", "Nh6i",
        "Ntky0fu3p", "Ntky0wv29", "N9s8", "Ns8i", "Nsmh", "N2wu", "Nurm",
        "N9ph", "N2vz", "Nosq", "Nhfo", "Njdo", "Ntq5", "Noms", "Nstz",
        "N2hd", "Nuj8", "N3z0", "Nl0e", "Nnns", "Nbfe", "Nxub", "N2vn", "Nn83",
    ]

    nodes = {}
    n_ne_n3d7 = north_offset_westbound("N3d7", "Ngfy", 4.45)
    n_ne_ngfy = north_offset_westbound("Ngfy", "Nrt5", 4.45)
    n_ne_wv29 = north_offset_westbound("Ntky0wv29", "N9s8", 4.45)

    # North Cowee Tunnel portals (+3.31 m East @ 64.8 m NE of Nfgs; +4.05 m West @ 69.5 m NE of Nder)
    n_tune = node_obj([20638.0, 602.28, -580.0], 308.0, 0.0)
    n_tunw = node_obj([20294.0, 600.80, -478.0], 266.0, 0.0)

    # Sample exact East Bridge abutments on NE Ngfy -> East Portal (d=150m [-3.21m] -> d=268m [-3.09m])
    pe_curve = bez(n_ne_ngfy, n_tune, 400)
    p_ebre, h_ebre, pit_ebre = sample_at_dist(pe_curve, 150.0)
    p_ebrw, h_ebrw, pit_ebrw = sample_at_dist(pe_curve, 268.0)

    # Sample exact West Bridge abutments on West Portal -> NE Ntky0wv29 (d=9.5m [-3.38m] -> d=45.0m [-2.35m])
    pw_curve = bez(n_tunw, n_ne_wv29, 400)
    p_wbre, h_wbre, pit_wbre = sample_at_dist(pw_curve, 9.5)
    p_wbrw, h_wbrw, pit_wbrw = sample_at_dist(pw_curve, 45.0)

    nodes[PREFIX + "s5-00-n3d7"] = n_ne_n3d7
    nodes[PREFIX + "s5-01-ngfy"] = n_ne_ngfy
    nodes[PREFIX + "s5-ne-bre"]  = node_obj(p_ebre, h_ebre, pit_ebre)
    nodes[PREFIX + "s5-ne-brw"]  = node_obj(p_ebrw, h_ebrw, pit_ebrw)
    nodes[PREFIX + "s5-ne-tune"] = n_tune
    nodes[PREFIX + "s5-ne-tunw"] = n_tunw
    nodes[PREFIX + "s5-ne-wbre"] = node_obj(p_wbre, h_wbre, pit_wbre)
    nodes[PREFIX + "s5-ne-wbrw"] = node_obj(p_wbrw, h_wbrw, pit_wbrw)

    # NE river-valley track from Ntky0wv29 (index 8) through Nn83 (index 30), 4.45 m NE of Track 1
    ne_start = 8  # "Ntky0wv29"
    node_ids = {}
    for i in range(ne_start, len(chain)):
        nid = chain[i]
        nxt = chain[i + 1] if i < len(chain) - 1 else "Nla5"
        new_id = f"{PREFIX}s5-{i:02d}-{nid.lower()}"
        nodes[new_id] = north_offset_westbound(nid, nxt, 4.45)
        node_ids[i] = new_id

    # Cowee West mainline crossover: N9s8 (base deg 2 -> 3) <-> s5-cowee-xo-ne (60 m west of s5-09-n9s8)
    s09_pts = bez(nodes[node_ids[9]], nodes[node_ids[10]], 400)
    p_cxo, h_cxo, pitch_cxo = sample_at_dist(s09_pts, 60.0)
    nodes[PREFIX + "s5-cowee-xo-ne"] = node_obj(p_cxo, h_cxo, pitch_cxo)

    # Barkers Creek Pulpwood backing crossover east of Nnns along Sgtv (145.1 m, group s1):
    sgtv_e_pts = bez(N["Nnns"], N["Nl0e"], 400)  # Nnns -> Nl0e (SE)
    ps_xo, hs_xo, pitchs_xo = sample_at_dist(sgtv_e_pts, 35.0)
    nodes[PREFIX + "s5-bc-xo-sw"] = node_obj(ps_xo, hs_xo, pitchs_xo)

    pn_xo_base, hn_xo, pitchn_xo = sample_at_dist(sgtv_e_pts, 90.0)
    hr_xo = math.radians(hn_xo)
    nodes[PREFIX + "s5-bc-xo-ne"] = node_obj(
        [pn_xo_base[0] - math.cos(hr_xo) * 4.45, pn_xo_base[1], pn_xo_base[2] + math.sin(hr_xo) * 4.45],
        hn_xo,
        pitchn_xo,
    )

    segments = {
        # Split Sgtv at s5-bc-xo-sw preserving base a->b orientation (Nnns -> Nl0e)
        "Sgtv": {"a": PREFIX + "s5-bc-xo-sw", "b": "Nl0e", "groupId": "s1"},
        PREFIX + "sgtv-west": {"a": "Nnns", "b": PREFIX + "s5-bc-xo-sw", "groupId": "s1"},
        # 100% NE Stage 5: West Dillsboro (N9rz) -> North Cowee East Bridge -> North Cowee Tunnel ->
        # North Cowee West Bridge -> NE river valley opposite Pulpwood Spur -> Barkers Creek (Nson)
        PREFIX + "s5-east":          {"a": "N9rz",               "b": PREFIX + "s5-00-n3d7", "groupId": grp},
        PREFIX + "s5-01":            {"a": PREFIX + "s5-00-n3d7","b": PREFIX + "s5-01-ngfy", "groupId": grp},
        PREFIX + "s5-02":            {"a": PREFIX + "s5-01-ngfy","b": PREFIX + "s5-ne-bre",  "groupId": grp},
        PREFIX + "s5-cowee-bridge":  {"a": PREFIX + "s5-ne-bre", "b": PREFIX + "s5-ne-brw",  "groupId": grp, "flags": 2},
        PREFIX + "s5-04":            {"a": PREFIX + "s5-ne-brw", "b": PREFIX + "s5-ne-tune", "groupId": grp},
        PREFIX + "s5-cowee-tunnel":  {"a": PREFIX + "s5-ne-tune","b": PREFIX + "s5-ne-tunw", "groupId": grp, "flags": 8},
        PREFIX + "s5-06":            {"a": PREFIX + "s5-ne-tunw","b": PREFIX + "s5-ne-wbre", "groupId": grp},
        PREFIX + "s5-cowee-w-bridge":{"a": PREFIX + "s5-ne-wbre","b": PREFIX + "s5-ne-wbrw", "groupId": grp, "flags": 2},
        PREFIX + "s5-07":            {"a": PREFIX + "s5-ne-wbrw","b": node_ids[8],           "groupId": grp},
        PREFIX + "s5-08":            {"a": node_ids[8],          "b": node_ids[9],           "groupId": grp},
    }
    for i in range(9, len(chain) - 1):
        u, v = chain[i], chain[i + 1]
        if (u, v) == ("N9s8", "Ns8i"):
            segments[PREFIX + "s5-09"] = {"a": node_ids[i], "b": PREFIX + "s5-cowee-xo-ne", "groupId": grp}
            segments[PREFIX + "s5-09-w"] = {"a": PREFIX + "s5-cowee-xo-ne", "b": node_ids[i + 1], "groupId": grp}
            segments[PREFIX + "s5-cowee-xo"] = {
                "a": "N9s8",
                "b": PREFIX + "s5-cowee-xo-ne",
                "groupId": grp,
                "priority": -1,
            }
            continue
        elif (u, v) == ("Nl0e", "Nnns"):
            segments[f"{PREFIX}s5-{i + 1:02d}"] = {"a": node_ids[i], "b": PREFIX + "s5-bc-xo-ne", "groupId": grp}
            segments[f"{PREFIX}s5-{i + 1:02d}-w"] = {"a": PREFIX + "s5-bc-xo-ne", "b": node_ids[i + 1], "groupId": grp}
            segments[PREFIX + "s5-bc-xo"] = {
                "a": PREFIX + "s5-bc-xo-ne",
                "b": PREFIX + "s5-bc-xo-sw",
                "groupId": grp,
                "priority": -1,
            }
            continue
        elif (u, v) == ("Nxub", "N2vn"):
            sid = PREFIX + "s5-barkers-bridge"
            seg = {"a": node_ids[i], "b": node_ids[i + 1], "groupId": grp, "flags": 2}
        else:
            sid = f"{PREFIX}s5-{i + 1:02d}"
            seg = {"a": node_ids[i], "b": node_ids[i + 1], "groupId": grp}
        segments[sid] = seg

    segments[PREFIX + "s5-west"] = {"a": node_ids[len(chain) - 1], "b": "Nson", "groupId": grp}

    groups = {
        grp: {"enabled": True, "available": False},
    }
    return groups, nodes, segments


def build_stage6():
    """
    Stage 6: Barkers Creek to Wilmot (~4,347 m / 2.70 mi).
    - Leaves Barkers Creek Passing Siding's SW track (N97g, deg 2 -> 3), keeping Sn4t
      (N97g <-> N8ua) as a built-in east crossover.
    - Runs 4.45 m SW/S of the entire mainline (100% clear of the Tuckasegee River on the
      NE side, Wilmot Station, and Sley Mica & Schist on the NE side; all mainline curves
      R >= 184 m, spacing 4.45-4.48 m).
    - Adds a 60 m backing crossover from Track 2 SW into existing degree-2 node N4a4
      (58 m east of N28g) so trains on the south track can back west straight into Sley
      Mica & Schist (S92v).
    - Ties straight into Wilmot Passing Siding's SW track (Nwrb, deg 2 -> 3), keeping Soe2
      (Nwrb <-> Nfif) as a built-in west crossover.
    - Zero existing segments split in Stage 6!
    """
    grp = PREFIX + "stage6"
    off = 4.45

    chain = [
        "Nvsj", "Nkxw", "Niyi", "Njy4", "N0bs", "N7tp", "N5pp", "N1f1",
        "Nl96", "Nunu", "Ndi1", "N6fz", "Ng49", "Nuy4", "N228", "Nbt1", "Nimb",
        "N2fl", "Nef4", "Nu2v", "N4a4", "N28g", "N385", "Nvcv", "N1ql", "Ntky09f9o", "Nfif",
    ]

    nodes = {}
    # East turnout on Sekk 35 m south of N97g (68.7 m south of N8ua) so Stage 6 reaches full
    # 4.45 m SW separation BEFORE N8ua (s6-00-n8ua), eliminating the pinch at N8ua (R=280 m turnout).
    sekk_s = bez(N["N97g"], N["Nt3b"], 400)  # southbound N97g -> Nt3b
    pe_sw, he_sw, pitche_sw = sample_at_dist(sekk_s, 35.0)
    nodes[PREFIX + "s6-east-sw"] = node_obj(pe_sw, (he_sw + 180.0) % 360.0, -pitche_sw)

    n8ua_sw = south_offset_westbound("N8ua", "Nvsj", off)
    n8ua_sw["rotation"][0] = 0.0
    nodes[PREFIX + "s6-00-n8ua"] = n8ua_sw

    node_ids = []
    for i, nid in enumerate(chain):
        nxt = chain[i + 1] if i < len(chain) - 1 else "Nwrb"
        new_id = f"{PREFIX}s6-{i:02d}-{nid.lower()}"
        nodes[new_id] = south_offset_westbound(nid, nxt, off)
        node_ids.append(new_id)

    # Sley Mica & Schist backing crossover: connects existing degree-2 node N4a4 (58 m east of N28g)
    # to a new switch 60 m east of N4a4 along Snt3 on Track 2 SW.
    snt3_e = bez(N["N4a4"], N["Nu2v"], 400)  # eastbound from N4a4 -> Nu2v
    ps_base, hs, pitchs = sample_at_dist(snt3_e, 60.0)
    nodes[PREFIX + "s6-schist-xo-sw"] = offset_pt(ps_base, hs, pitchs, off)

    segments = {
        # Split Sekk 35 m south of N97g (both halves stay in s1)
        "Sekk": {
            "a": PREFIX + "s6-east-sw",
            "b": "Nt3b",
            "groupId": "s1",
            "speedLimit": 45,
        },
        PREFIX + "sekk-north": {
            "a": "N97g",
            "b": PREFIX + "s6-east-sw",
            "groupId": "s1",
            "speedLimit": 45,
        },
        PREFIX + "s6-east": {"a": PREFIX + "s6-east-sw", "b": PREFIX + "s6-00-n8ua", "groupId": grp},
        PREFIX + "s6-00": {"a": PREFIX + "s6-00-n8ua", "b": node_ids[0], "groupId": grp},
    }
    for i in range(len(node_ids) - 1):
        u, v = chain[i], chain[i + 1]
        if (u, v) == ("Nu2v", "N4a4"):
            segments[f"{PREFIX}s6-{i + 1:02d}"] = {"a": node_ids[i], "b": PREFIX + "s6-schist-xo-sw", "groupId": grp}
            segments[f"{PREFIX}s6-{i + 1:02d}-w"] = {"a": PREFIX + "s6-schist-xo-sw", "b": node_ids[i + 1], "groupId": grp}
            segments[PREFIX + "s6-schist-xo"] = {
                "a": PREFIX + "s6-schist-xo-sw",
                "b": "N4a4",
                "groupId": grp,
                "priority": -1,
            }
        else:
            segments[f"{PREFIX}s6-{i + 1:02d}"] = {"a": node_ids[i], "b": node_ids[i + 1], "groupId": grp}

    segments[PREFIX + "s6-west"] = {"a": node_ids[-1], "b": "Nwrb", "groupId": grp}

    groups = {
        grp: {"enabled": True, "available": False},
    }
    return groups, nodes, segments


def build_stage7():
    """
    Stage 7: Wilmot Passing Siding West to East Whittier Yard / Interchange East (~2,403 m / 1.49 mi).
    - Leaves Wilmot Passing Siding's SW main track (Nss8, deg 2 -> 3) straight onto a
      4.45 m SW parallel second track opposite Nd8q (flat y=568.48, frog dy=0.000 cm),
      keeping S7so (Nss8 <-> Nd8q) as a built-in east crossover while Wilmot's NE passing
      siding (Nhes <-> Ntky0pl67) stays free for MoW staging.
    - Runs 4.45 m SW/S of the entire mainline past the Tuckasegee River (on the NE side)
      and clear of the south highway (road >= 4.0 m) and BMR East Whittier Yard's north
      drill track (Ssc50hzl6, >= 10.9 m clear).
    - Converges smoothly over 80 m (R=266 m) into existing degree-2 node Ntky0wvtf at the
      East Whittier Yard east approach (87 m east of vanilla Njk9, 58 m east of BMR Njk9).
    - Zero existing segments split in Stage 7! Works identically with or without
      bmr-east-whittier-yard.
    """
    grp = PREFIX + "stage7"
    off = 4.45

    chain = [
        "Nd8q", "N2cc", "Nju2", "N9kh", "N6og", "Ntky0530h",
        "Nyww", "N64h", "N9m4", "Ntky0qmh8", "Ntky0wvtf", "Njk9",
    ]

    nodes = {}
    # Move east turnout 25 m south of Nss8 onto Stky0uaua (18.6 m north of TV-W Main) so Stage 7
    # reaches full 4.45 m SW separation 15 m BEFORE Nd8q (s7-pre-nd8q) on a smooth R=163 m curve
    # (frog=20.9 m, dy=-0.003 cm) and runs straight parallel past Nd8q.
    uaua_s = bez(N["Nss8"], N["Nv9t"], 400)  # southbound Nss8 -> Nv9t
    pe_sw, he_sw, pitche_sw = sample_at_dist(uaua_s, 25.0)
    nodes[PREFIX + "s7-east-sw"] = node_obj(pe_sw, (he_sw + 180.0) % 360.0, -pitche_sw)

    s7so_s = bez(N["Nd8q"], N["Nss8"], 200)  # southbound Nd8q -> Nss8
    p_pre, h_pre_s, _ = sample_at_dist(s7so_s, 15.0)
    h_pre = (h_pre_s + 180.0) % 360.0
    hr_pre = math.radians(h_pre)
    nodes[PREFIX + "s7-pre-nd8q"] = node_obj(
        [p_pre[0] - math.cos(hr_pre) * off, p_pre[1], p_pre[2] + math.sin(hr_pre) * off],
        h_pre,
        0.0,
    )

    node_ids = []
    for i, nid in enumerate(chain):
        nxt = chain[i + 1] if i < len(chain) - 1 else "Ntky0mkx8"
        new_id = f"{PREFIX}s7-{i:02d}-{nid.lower()}"
        nobj = south_offset_westbound(nid, nxt, off)
        # Keep Nd8q offset flat (pitch=0.0) matching Nd8q's base grade break
        if nid == "Nd8q":
            nobj["rotation"][0] = 0.0
        nodes[new_id] = nobj
        node_ids.append(new_id)

    # Extend continuous double track all the way past Ntky0wvtf and Njk9 into Ntky0mkx8
    # (East Whittier Yard / Interchange south main, deg 2 -> 3 in both vanilla and BMR!).
    # Turn node at d=75 m east of Ntky0mkx8 along Stky05gr6, offset 4.45 m south (R=202 m vanilla /
    # R=244 m BMR, frog dy=0.000 cm in both, full 4.45 m clear past Njk9).
    st5_e = bez(N["Ntky0mkx8"], N["Njk9"], 400)  # eastbound Ntky0mkx8 -> Njk9
    pw_base, hw, pitchw = sample_at_dist(st5_e, 75.0)
    nodes[PREFIX + "s7-west-turn"] = offset_pt(pw_base, hw, pitchw, off)

    segments = {
        # Split Stky0uaua 25 m south of Nss8 (both halves stay in s1)
        "Stky0uaua": {
            "a": "Nv9t",
            "b": PREFIX + "s7-east-sw",
            "groupId": "s1",
            "speedLimit": 45,
        },
        PREFIX + "uaua-north": {
            "a": PREFIX + "s7-east-sw",
            "b": "Nss8",
            "groupId": "s1",
            "speedLimit": 45,
        },
        PREFIX + "s7-east": {"a": PREFIX + "s7-east-sw", "b": PREFIX + "s7-pre-nd8q", "groupId": grp},
        PREFIX + "s7-00": {"a": PREFIX + "s7-pre-nd8q", "b": node_ids[0], "groupId": grp},
    }
    for i in range(len(node_ids) - 1):
        segments[f"{PREFIX}s7-{i + 1:02d}"] = {"a": node_ids[i], "b": node_ids[i + 1], "groupId": grp}
    segments[PREFIX + "s7-12"] = {"a": node_ids[-1], "b": PREFIX + "s7-west-turn", "groupId": grp}
    segments[PREFIX + "s7-west"] = {"a": PREFIX + "s7-west-turn", "b": "Ntky0mkx8", "groupId": grp}

    groups = {
        grp: {"enabled": True, "available": False},
    }
    return groups, nodes, segments


def build_road_adjustments():
    """
    Shift splines that would otherwise overlap Track 2 or get blocked by Track 2's embankment:
    - `db-scotts-creek` (Stage 1 Sylva & Stage 2 Dillsboro East): shifts `ld`, `kr`, `kl`, `kf` south
      and normalizes `kl` width (28 -> 13 m) so Scott's Creek flows cleanly under both `Srrh` and
      `s1-bridge` without being dammed by `s1-mid`'s earth embankment; shifts `vv` and `wh` SE so
      Scott's Creek clears Stage 2's embankment (`s2-12` / `s2-west` at Dillsboro East) by >= +10.8 m
      water's edge (>= 19.5 m centerline).
    - `sy-mill-st` (Stage 2 East): shifts `g`, `j`, `n` south (>= 11.7 m clear).
    - `sy-w-main-st-hwy` (Stage 2 Scott Tie & valley): shifts `fo`..`qs` south (>= 9.3 m clear).
    - `wm-wilmont-rds` (Stage 6 Wilmot): shifts `e`, `i`, `n`, `r` south (>= 16.2 m clear).
    - `road` (Stage 7 East Whittier): shifts `z`..`zzn` south (>= 9.5 m clear).
    """
    objects = {}

    def shift_pts(oid, deltas):
        rpts = O[oid]["params"]["points"]
        out_pts = {}
        for k, spec in deltas.items():
            pt = rpts[k]
            lp = list(pt["position"])
            dx, dz = spec[0], spec[1]
            lp[0] = round(lp[0] + dx, 4)
            if len(spec) >= 4 and spec[3] is not None:
                lp[1] = round(lp[1] + spec[3], 4)
            lp[2] = round(lp[2] + dz, 4)
            entry = {"position": lp}
            if len(spec) >= 3 and spec[2] is not None:
                entry["width"] = spec[2]
            out_pts[k] = entry
        objects[oid] = {"params": {"points": out_pts}}

    shift_pts("db-scotts-creek", {
        "ld": (0.0, -7.0, 9.0),
        "kr": (0.0, -10.0, 12.0),
        "kl": (0.0, -14.0, 13.0),
        "kf": (0.0, -4.0, 11.3),
        # Stage 2 Dillsboro East (s2-12 / s2-west): shift creek SE clear of Track 2 embankment,
        # widen vv (8.77 -> 20.0 m; RiverPath carves bed radius (width - 10)/2, so < 10 m left
        # an uncarved lump of earth/rocks in mid-channel), and smooth vv's elevation between vj & wh.
        "vv": (9.2, -7.7, 20.0, -0.31),
        "wh": (3.1, -2.6),
    })
    shift_pts("sy-mill-st", {
        "g": (0.0, -6.5),
        "j": (0.0, -6.5),
        "n": (0.0, -4.5),
    })
    shift_pts("sy-w-main-st-hwy", {
        "fo": (-2.0, -6.0),
        "hl": (0.0, -6.5),
        "jh": (0.5, -7.0),
        "ld": (1.2, -7.5),
        "nb": (1.2, -6.5),
        "ow": (1.5, -6.5),
        "qs": (1.5, -6.5),
    })
    shift_pts("wm-wilmont-rds", {
        "e": (0.0, -4.0),
        "i": (0.0, -10.0),
        "n": (0.0, -14.0),
        "r": (0.0, -5.0),
    })
    shift_pts("road", {
        "z":   (-1.87, -5.70),
        "zn":  (-1.31, -6.37),
        "zu":  (-0.53, -6.48),
        "zx":  (-0.44, -5.48),
        "zz":  (-0.89, -4.92),
        "zzh": (-0.65, -4.50),
        "zzn": (-0.93, -4.91),
    })
    return objects


def build_ops_additions():
    """Add dedicated ProgressionIndustryComponents on Wilmot Signal Staging for the two
    Dual Mainline regional signal DeliveryMilestones (zero conflict with base sig-tv-sy)."""
    return {
        "areas": {
            "wilmot": {
                "industries": {
                    "wilmot-sig-staging": {
                        "components": {
                            "swdm-tv-sy": {
                                "kind": "ProgressionIndustryComponent",
                                "name": "Wilmot Signal Staging (Dual Mainline: Sylva-Wilmot)",
                                "trackSpans": ["a-0", "a-1"],
                                "carTypeFilter": "*",
                            },
                            "swdm-tv-wh": {
                                "kind": "ProgressionIndustryComponent",
                                "name": "Wilmot Signal Staging (Dual Mainline: Wilmot-Whittier)",
                                "trackSpans": ["a-0", "a-1"],
                                "carTypeFilter": "*",
                            },
                        }
                    }
                }
            }
        }
    }


def build_dillsboro_bypass():
    """
    Conditional Dillsboro through-track (~924 m, group jamesplotts/swdm/dillsboro-bypass).
    Connects Stage 3's north track (s3-nmt7) straight along the north/NE side of the mainline
    (4.45 m centers, minR = 294 m, zero base segments split) into Stage 4's NE track (s4-n4jx).
    Starts disabled in Map.json; DillsboroBypassController.cs automatically enables it when
    Stages 3 & 4 are active AND Dillsboro Yard, Dillsboro Engine Service, and DillsboroSanity
    side tracks are all disabled — and hides it automatically whenever any of those are enabled.
    """
    grp = PREFIX + "dillsboro-bypass"
    base_chain = ["Ntky0olv6", "Ntky00ai9", "Ndig", "N5ko", "Nho9", "Nlbz", "Nhnf"]
    nodes = {}
    mid_ids = []
    for i, nid in enumerate(base_chain):
        nxt = base_chain[i + 1] if i + 1 < len(base_chain) else "N4jx"
        new_id = f"{PREFIX}dills-{i + 1:02d}-{nid.lower()}"
        nodes[new_id] = north_offset_westbound(nid, nxt, 4.45)
        mid_ids.append(new_id)

    full_ids = [PREFIX + "s3-nmt7"] + mid_ids + [PREFIX + "s4-n4jx"]
    segments = {}
    for i in range(len(full_ids) - 1):
        segments[f"{PREFIX}dills-{i + 1:02d}"] = {
            "a": full_ids[i],
            "b": full_ids[i + 1],
            "groupId": grp,
        }

    groups = {
        grp: {"enabled": False, "available": False},
    }
    return groups, nodes, segments


def main():
    groups, nodes, segments = {}, {}, {}
    for builder in (build_stage1, build_stage2, build_stage3, build_stage4, build_dillsboro_bypass, build_stage5, build_stage6, build_stage7):
        g, n, s = builder()
        groups.update(g)
        nodes.update(n)
        segments.update(s)

    out = {
        "graph": {
            "groups": groups,
            "nodes": nodes,
            "segments": segments,
        },
        "ops": build_ops_additions(),
        "objects": build_road_adjustments(),
    }

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")

    allN = dict(N)
    allN.update(nodes)
    totals = {}
    print("=== Generated Data/Map.json ===")
    for sid, s in segments.items():
        pts = bez(allN[s["a"]], allN[s["b"]], 120)
        L = length(pts)
        R = min_radius(pts)
        dy = allN[s["b"]]["position"][1] - allN[s["a"]]["position"][1]
        grade = 100.0 * abs(dy) / L if L > 0 else 0.0
        gid = s["groupId"]
        totals[gid] = totals.get(gid, 0.0) + L
        flg = f" flags={s['flags']}" if "flags" in s else ""
        print(f"  {sid:32s} len={L:6.2f}m  minR={R:10.1f}m  grade={grade:.2f}%  grp={gid}{flg}")
    print("\n=== Stage Totals ===")
    for gid, tot in sorted(totals.items()):
        if gid.startswith(PREFIX):
            print(f"  {gid:28s}: {tot:7.2f} m ({tot / 1609.344:.3f} mi)")


if __name__ == "__main__":
    main()
