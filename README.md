# Sylva/Whittier Dual Mainline

![Twin Cowee Bridges and Tunnels](docs/cowee-twin-tunnels.jpg)

A staged track and milestone mod for Railroader 0.6 (Maintenance of Way) that adds a continuous second mainline track between **Sylva Paperboard** and **East Whittier Yard / Interchange**, divided into **7 sequential Track Construction Milestones** separated by existing sidings plus **2 regional Signal Delivery Milestones**.

Each track stage must be constructed by the player with a Maintenance of Way (MoW) work train and materials (ballast, ties, rail, wooden bridge materials, and tunnel explosives/portals where applicable) before the next stage unlocks. Starting from the adjacent siding lets your MoW train build outward without backing up mainline traffic.

In **Sandbox mode**, all dual-mainline track and signal milestones are enabled automatically.

## Stages

### Stage 1 — Sylva Depot to Paperboard (~0.24 mi / 397 m)
- **Prerequisite:** *East to Dillsboro & Sylva* (`s1`)
- **Survey / Start Cost:** $250
- **Layout:** Extends straight east from the east end of Sylva Depot's south siding (`No9a`), crosses Scott's Creek on a **new 58.3 m parallel wooden bridge** (requiring bridge beams/wood and abutments), runs 4.45 m south of the existing mainline (`S377`), and ties back in on the curve west of the Sylva wye (`N1oo`), clear of the road crossing.
- **Operations:** Keeps the existing Sylva Depot east turnout (`Sqq3`) as a west-end crossover and stays completely clear of Sylva Coal & Lumber (`Sve0`) and the **Sylva Paperboard Tie-In** (`sylvatie`) mod on the north side of the main. Park your MoW train on the Sylva Depot south siding to build east off the active mainline.

### Stage 2 — Sylva Depot to Dillsboro (~1.28 mi / 2,063 m)
- **Prerequisite:** *Dual Mainline 1: Sylva Depot to Paperboard* (`swdm-stage1`)
- **Survey / Start Cost:** $500
- **Layout:** Leaves the west end of Sylva Depot's south siding (`Nocr`) straight west, runs 4.45 m south of the existing mainline past Scott Tie Plant (and the **Captive Scott Tie Service** spurs on the north side), adds a **55 m backing crossover just east of `Nscu`** so trains on the south track can back straight across into the Scott Tie Plant spur (`Spug`), crosses a **new 27.6 m parallel wooden bridge** beside `Sa9y` (requiring bridge beams/wood and abutments), and ties into Dillsboro Depot's south main at `Nldf`.
- **Operations:** Keeps `S5w1` (`Nocr` ↔ `Nj2f`) as the east crossover, `s2-tie-xo` as the Scott Tie Plant access crossover, and `S3wh` (`Nldf` ↔ `Navi`) as the west crossover so both tracks run continuously through Sylva Depot and Dillsboro Depot.

### Stage 3 — Dillsboro Depot to Dillsboro Yard (~0.17 mi / 273 m)
- **Prerequisite:** *Dual Mainline 2: Sylva Depot to Dillsboro* (`swdm-stage2`)
- **Survey / Start Cost:** $250
- **Layout:** Leaves Dillsboro Depot's north siding (`Nahq`) straight southwest, passes under the US-441 highway overpass (`Noie`) 4.45 m north of the main, and merges into `Ntky0olv6` just past Dillsboro Yard's east switch (`Nmt7`).
- **Operations:** Zero existing segments split; keeps `Ssag` (`Nahq` ↔ `Njl4`) and `Stky0n9lg` (`Nmt7` ↔ `Ntky0olv6`) as crossovers at both ends.

### Stage 4 — Dillsboro Yard to West Dillsboro (~0.22 mi / 350 m)
- **Prerequisite:** *Dual Mainline 3: Dillsboro Depot to Dillsboro Yard* (`swdm-stage3`)
- **Survey / Start Cost:** $250
- **Layout:** Branches off `Sjkz` 60 m southeast of Dillsboro Yard's west switch (`N4jx`), runs 4.45 m northeast of the mainline past `N4jx`, `Nxfb`, `Nfqs`, and `N6cv`, and ties directly into West Dillsboro Passing Siding's northeast track (`N5ur`).
- **Operations:** Keeps `Ssua` (`N5ur` ↔ `N6cv`) as the west crossover and stays completely clear of Dillsboro Yard, Dillsboro Engine Service, and Dillsboro Sanity. Park your MoW train on West Dillsboro Siding (`S3uf`) to build east off the mainline.

### Stage 5 — West Dillsboro to Barkers Creek (~2.03 mi / 3,260 m)
- **Prerequisite:** *Dual Mainline 4: Dillsboro Yard to West Dillsboro* (`swdm-stage4`)
- **Survey / Start Cost:** $750
- **Layout:** Runs **100% along the NE (north/outside) side with zero track crossings**: leaves West Dillsboro Passing Siding's northeast track (`N9rz`), crosses the Tuckasegee River on a **new 118.0 m wooden North Cowee East Bridge** (`flags = 2`), bores a **new 367.2 m North Cowee Tunnel** (`flags = 8`, requiring blasting/explosives and tunnel portals with 65–70 m separation from the original portals), crosses the river bend west of the tunnel on a **new 35.5 m wooden North Cowee West Bridge** (`flags = 2`), adds a **60.4 m Cowee West mainline crossover** (`s5-cowee-xo`) at `N9s8`, runs 4.45 m NE along the valley opposite Barkers Creek Pulpwood Spur (`Sl75`) with a **55.4 m backing crossover east of `Nnns`**, crosses a **new 35.4 m parallel wooden bridge** beside `S2aq` (`flags = 2`), and ties directly into Barkers Creek Passing Siding's northeast track (`Nson`).
- **Operations:** Keeps `Skm6` (`N9rz` ↔ `N3d7`), `s5-cowee-xo` (`N9s8`), `s5-bc-xo` (Pulpwood Spur access), and `Sv8d` (`Nson` ↔ `Nn83`) as clean crossovers, letting MoW trains build from either West Dillsboro Siding or Barkers Creek Siding off the active mainline.

### Stage 6 — Barkers Creek to Wilmot (~2.72 mi / 4,383 m)
- **Prerequisite:** *Dual Mainline 5: West Dillsboro to Barkers Creek* (`swdm-stage5`)
- **Survey / Start Cost:** $750
- **Layout:** Leaves Barkers Creek Passing Siding's southwest track (`N97g`), runs 4.45 m south/southwest of the mainline along the river valley (100% clear of the Tuckasegee River, Wilmot Station, and Sley Mica & Schist on the northeast side; all mainline curves `R ≥ 184 m`), adds a **60 m backing crossover into `N4a4`** (58 m east of `N28g`) so trains on the south track can back west straight into Sley Mica & Schist (`S92v`), and ties directly into Wilmot Passing Siding's southwest track (`Nwrb`).
- **Operations:** Zero existing segments split; keeps `Sn4t` (`N97g` ↔ `N8ua`), `s6-schist-xo` (`N4a4`), and `Soe2` (`Nwrb` ↔ `Nfif`) as crossovers, letting MoW trains build from either Barkers Creek Siding or Wilmot Siding off the active mainline.

### Stage 7 — Wilmot to East Whittier (~1.62 mi / 2,610 m — Final Stage)
- **Prerequisite:** *Dual Mainline 6: Barkers Creek to Wilmot* (`swdm-stage6`)
- **Survey / Start Cost:** $500
- **Layout:** Leaves Wilmot Passing Siding's southwest track (`Stky0uaua`, `s7-east-sw`) onto a 4.45 m south/southwest parallel track past `Nd8q`, runs along the south side of the river valley completely clear of the Tuckasegee River, parallel highways, and **BMR East Whittier Yard**'s north drill track, and ties straight into **`Ntky0mkx8`** right alongside East Whittier Yard / Interchange's parallel yard tracks (keeping `Stky05gr6` as a built-in yard crossover).
- **Operations:** Keeps `S7so` (`Nss8` ↔ `Nd8q`) as the Wilmot West crossover while Wilmot's northeast passing siding stays free for MoW staging. Works seamlessly on both vanilla East Whittier Yard and `bmr-east-whittier-yard`.

## Signal Milestones & Features
- **Dual Mainline Signals: Sylva to Wilmot** (`swdm-sig-tv-sy`, $4,500): Requires Stage 6 + base *Signals: Thomas Valley to Sylva*; deliver **4× `XM*` boxcars of Signal Parts** to Wilmot Signal Staging to activate full Track 2 ABS/CTC semaphore signals across Stages 2–6 (plus the conditional Dillsboro through-track).
- **Dual Mainline Signals: Wilmot to East Whittier** (`swdm-sig-tv-wh`, $2,000): Requires Stage 7 + base *Signals: Whittier to Bryson*; deliver **2× `XM*` boxcars of Signal Parts** to Wilmot Signal Staging to activate Track 2 ABS/CTC semaphore signals across Stage 7.
- **Automatic Dillsboro Through-Track:** When Stages 3 & 4 are active and Dillsboro Yard, Dillsboro Engine Service, and `DillsboroSanity` are all off (e.g., fresh Sandbox), a smooth 924 m north-side connecting track automatically bridges Dillsboro — and hides automatically the moment any of those expansions is enabled.
- **Full Scene & Mod Compatibility:** Automatically relocates fouling lineside signs, whistle posts, mileposts, CTC masts (symmetric 2+2 layout), overpass abutments, and grade crossing pads/whistle triggers; shifts parallel roads & Scott's Creek clear of Track 2; and works cleanly alongside `SylvaTie`, `CaptiveScottTie`, `DillsboroSanity`, and `bmr-east-whittier-yard`.

Total across all 7 stages: **~8.2 miles (~13.2 km)** of new second mainline track from Sylva Paperboard to East Whittier Yard / Interchange.

## Installation

1. Enable **Preferences → Features → Experimental → Allow Unsafe DLL Mods** in Railroader.
2. Install the release `.zip` with [Switchyard](https://github.com/jamesplotts/switchyard) or extract the `SylvaWhittierDualMainline/` folder into `Documents/Railroader/Mods/`.
3. Enable **Sylva/Whittier Dual Mainline** on the main menu **Mods** screen.

Safe to add to both new and existing Career saves (Stage 1 appears under **Company → Milestones** once *East to Dillsboro & Sylva* is completed).

## Changelog

### 0.14.3 (2026-12-27)
- **Fixed uncarved earth/rock lump in Scott's Creek at Dillsboro East (`tools/design.py`, `Data/Map.json`):**
  - Widened `db-scotts-creek` point `vv` from `8.77 m` to `20.0 m` (matching `vj = 21.0 m` and `wh = 27.7 m`) and lowered its elevation `0.31 m` (`600.99 → 600.68`, smoothly between `vj = 600.94` and `wh = 600.27`). Because `RiverPath` carves terrain using flat-bottom radius `(width - 10) / 2`, the old `8.77 m` width had a negative carved radius (`-0.61 m`), leaving an uncarved mound in mid-channel after shifting the creek SE.

### 0.14.2 (2026-12-27)
- **Shifted Scott's Creek clear of Stage 2's embankment at Dillsboro East (`tools/design.py`, `Data/Map.json`):**
  - Shifted `db-scotts-creek` spline control points `vv` (`+9.2 m E, -7.7 m N`, ~`12.0 m` SE) and `wh` (`+3.1 m E, -2.6 m N`, ~`4.0 m` SE) where Stage 2 (`s2-12` / `s2-west`) ties into the Dillsboro siding (`s2-navi` / `s2-west-sw`).
  - Increases Track 2 clearance from `7.03 m` centerline / `+1.02 m` water's edge to `>= 19.52 m` centerline / `>= +10.87 m` water's edge so Track 2's embankment no longer fills the riverbed.

### 0.14.1 (2026-12-22)
- **Full grade-crossing `Crossing Pad` audit & fixes (`SceneryAdjuster.cs`, `ModCompatPatch.cs`):**
  - Added conditional native `7.0 m` **`SWDM_CrossingPad_ScottTie`** (`TrackCurveMeshBuilder` + `TrackMarker(Crossing)`) on Stage 2 Track 2 (`jamesplotts/swdm/s2-06` @ `138.54 m`) whenever **Captive Scott Tie Service** (`jamesplotts/cst/plant-road`) is installed, so both tracks at Scott Tie Plant have crossing track sections and AI whistle triggers.
  - Tightened **`SWDM_CrossingPad_Barkers`** (`s5-26-w`: `78.52 m → 76.82 m`, fixing a `1.70 m` off-center shift) and **`SWDM_CrossingPad_Wilmot`** (`s6-22`: `128.18 m → 128.86 m`, fixing a `0.68 m` offset) to exact 2D road-centerline intersections.
  - Removed inherited `TrackRelativePosition` on cloned `Crossing Pad`s, matched native `(0, -0.40, 0)` Y offset, and hooked `TrackConditionController.SetConstructionState` so Track 2 crossing pads and signals activate immediately in Career mode as soon as MoW finishes building a stage (no reload required).

### 0.14.0 (2026-12-21)
- **Rerouted Cowee onto a 100% NE North Cowee Tunnel alignment and restored Barkers Creek valley opposite the Pulpwood Spur (`tools/design.py`, `Data/Map.json`, `Track2Signals.cs`, `SceneryAdjuster.cs`):**
  - Leaves West Dillsboro's NE track (`N9rz`, `Frog dy = +0.002 cm`, `Skm6` east crossover) onto a **118.0 m wooden North Cowee East Bridge** (`flags = 2`, `R = 167 m`, abutments `-3.21 m` / `-3.09 m`), through a **367.2 m North Cowee Tunnel** (`flags = 8`, `R = 478 m`, min cover `+8.6 m`, portals **`64.8 m` NE of `Nfgs`** at `+3.31 m` and **`69.5 m` NE of `Nder`** at `+4.05 m` — completely clear of base `TunnelRockForm` `±21.7 m` rock collars), and across a **35.5 m wooden North Cowee West Bridge** (`flags = 2`, `R = 292 m`, abutments `-3.38 m` / `-2.35 m`) directly onto `4.45 m` NE at `Ntky0wv29` — **zero track crossings and zero single-track sections**.
  - Fully restored the Cowee West → Barkers Creek valley back to the NE side opposite Barkers Creek Pulpwood Spur (`s5-cowee-xo` at `N9s8`, `s5-bc-xo` backing crossover on `Sgtv`, `35.4 m` parallel wooden bridge beside `S2aq`, straight into `Nson` with `Frog dy = 0.000 cm`), along with Stage 5 NE Track 2 signals (`OutsideSign = +1f`) and NE scenery/crossing pad placements.

### 0.13.0 (2026-12-21)
- **Eliminated the track crossing west of Cowee Tunnel — Stage 5 is now 100% SW from West Dillsboro to Barkers Creek (`tools/design.py`, `Data/Map.json`, `Track2Signals.cs`, `SceneryAdjuster.cs`):**
  - Removed the Cowee West diamond crossing at `Ntky0wv29` (`Ntky0wv29` returns to untouched vanilla Track 1). South Cowee Tunnel's west portal (`[20318, 600.80, -574]`, `+3.1 m` slope, `45.4 m` SW of `Nder`) now curves cleanly onto `4.45 m` **SW** of Track 1 (`minR ≥ 130 m`), with a `65.0 m` SW Cowee West crossover (`s5-cowee-xo` at `N9s8`, frogs `dy = +0.030 cm` / `-0.206 cm`).
  - Runs `4.45 m` **SW** along the entire Cowee–Barkers Creek valley (`minR = 158.8 m`, completely away from the Tuckasegee River and gentler terrain than NE), includes the `55 m` backing crossover (`s5-bc-xo`) on `Sgtv`, swings smoothly `11.1 m` SW around Barkers Creek Pulpwood Spur (`Sl75`/`Spgl`), crosses Barkers Creek on a `36.0 m` parallel wooden bridge (`flags = 2`, `R = 326 m`, abutments `-3.18 m` / `-1.35 m`), and ties directly into Barkers Creek Passing Siding's **SW track (`Nla5`, `Frog dy = 0.000 cm`)**, keeping `Sren` (`Nla5 <-> Nn83`) as the built-in crossover.
  - Updated Stage 5 Track 2 signals (`OutsideSign = -1f` SW), updated `SWDM_CrossingPad_Barkers` (`s5-26-w` @ `94.10 m`), shifted `CTC CW-BC E` to Track 1's NE outside (`3.51 m` clear of Track 1, staggered `6.50 m` from unshifted `CW-BC W`), and removed 6 now-unneeded NE shifts from `SceneryAdjuster.cs`.

### 0.12.2 (2026-12-21)
- **Fixed terrain hump at the Sylva-side abutment of South Cowee Bridge (`tools/design.py`, `Data/Map.json`):** Previously, `s5-sw-bre` (`[20676, 602.28, -762]`) sat on the upper terrace where natural terrain is `+0.57 m` above the railhead, so Railroader's bridge grading taper left an uncut hump of gravel/dirt across the tracks at the bridge start. Moved `s5-sw-bre` `17.5 m` west onto the river-bank drop-off (`[20667, 602.28, -747]`, `yaw = 329°`, natural ground `-3.23 m` below rail — matching base Cowee Bridge's `Nrt5` at `-3.81 m` and all other mod bridges `-1.30` to `-7.36 m`), so `s5-01` cuts cleanly through the terrace and grades a crisp fill embankment straight onto the `79.6 m` wooden trestle while smoothing both curves (`s5-01 minR: 153 m -> 249 m`, `s5-cowee-bridge minR: 123 m -> 146 m`).

### 0.12.1 (2026-12-21)
- **Fixed the "X" crossover on the east side of Cowee Tunnel (`tools/design.py`, `Data/Map.json`, `SceneryAdjuster.cs`):** In `0.11.0`–`0.12.0`, `s5-east` remained tied to West Dillsboro Siding's NE track (`N9rz`) while aiming onto the SW approach (`s5-sw-01`), causing it to cross diagonally over `Sj2c` (`Nxvg <-> N3d7`) in an "X" shape. Re-anchored `s5-east` onto West Dillsboro's **SW track (`Nxvg`, deg 2 → 3)** running **dead straight (`68.3 m`, `349.8°`, `5.54 m` parallel to `Skm6`)** into `s5-sw-01` (`Frog Nxvg dy = -0.185 cm`, `s5-01 minR = 152.8 m`), so both the north track (`N9rz -> Skm6 -> N3d7 -> Base Cowee`) and south track (`Sthz -> Nxvg -> s5-east -> South Cowee`) run straight through with `Sj2c` (`Nxvg <-> N3d7`) as a single clean crossover. Adjusted `Loc: Cowee (W)` (`4.16 m` clear of Track 2) and `CTC CW-W Enter` (`3.50 m` clear of Track 1).

### 0.12.0 (2026-12-20)
- **Eliminated the Cowee West single-track section (`tools/design.py`, `Data/Map.json`, `Track2Signals.cs`):** Replaced the `69 m` shared track between `Ntky0wv29` and `N9s8` with a real **16.3° steel railroad diamond crossing** at `Ntky0wv29` / `s5-diamond` (`isDiamond: true`, acute frogs `dy = -0.011 cm` / `-0.002 cm`, `minR ≥ 178 m`, zero base segments split, and automatically stays plain Track 1 in Career until Stage 5 is built) so Stage 5 is 100% continuous double track from West Dillsboro to Barkers Creek, plus a dedicated **60.4 m mainline crossover (`s5-cowee-xo`)** at `N9s8` just west of the diamond (`minR = 123 m`, frogs `dy = +0.25 cm` / `+0.07 cm`).

### 0.11.0 (2026-12-20)
- **Rerouted Stage 5 Cowee Bridge & South Cowee Tunnel onto the inside (SW) of the curve (`tools/design.py`, `Data/Map.json`):**
  - Base Railroader has no dual tunnel portal asset — each `Tunnel Portal Prefab` carries a `43.4 m` wide (`±21.7 m`) `TunnelRockForm` rock collar mesh with a single cutout, so closely spaced parallel portals overlapped each other's rock forms.
  - Stage 5 now leaves West Dillsboro (`N9rz`, built-in crossover `Skm6`) straight on the **SW (inside)** side of the curve across a new **96.7 m wooden Cowee Bridge** (`flags=2`, ~55 m SW of base Cowee Bridge) and through a new **304.5 m South Cowee Tunnel** (`flags=8`, `minR = 252.5 m`).
  - Both new tunnel portals sit **`72.1 m` SW of `Nfgs`** (East) and **`54.3 m` SW of `Nder`** (West) — well beyond the `43.4 m` combined `TunnelRockForm` reach, on natural `+2.5–5.1 m` slopes so both portals get 100% native punched rock holes with zero overlap.
  - Ties back into Track 1 at `Ntky0wv29` (frog `dy = +0.11 cm`, zero base splits) and uses `Stky07oxz` (`Ntky0wv29 <-> N9s8`, 69 m) as a universal Cowee West crossover before branching onto the existing NE river-valley track at `N9s8` (frog `dy = +0.44 cm`) to Barkers Creek.
- **Updated Stage 5 signals & scenery (`Track2Signals.cs`, `SceneryAdjuster.cs`):** Added dedicated South Cowee Tunnel block & signals (`SWDM_Signals_Stage5_Cowee`, 1 block / 2 signals on SW outside, plus `swdm-s5-cowee-ne-wb` at Cowee West NE) and shifted `Loc: Cowee (W)` and `CTC CW-W Enter` cleanly clear of the new SW approach.

### 0.10.0 (2026-12-20)
- **Fixed Cowee Tunnel portal terrain holes (`tools/design.py`, `Data/Map.json`):** Previously, Stage 5's parallel Cowee Tunnel portals (`s5-04-nfgs` and `s5-05-nder`) sat inside the steep `+13–16 m` cliff face above Railroader's `TunnelHelper` `+6 m` terrain hole-punching ceiling, leaving solid rock walls behind both portals. Extended `s5-cowee-tunnel` (`335.6 m`, `minR = 296 m`, `7.93 m` clear of base `S17u`) outward onto the natural `+2–4 m` rock slope on both ends (`32 m` SE of `Nfgs`, `34 m` W of `Nder`, `14.0 m` NE) with smooth yaw-blended approaches (`minR ≥ 142 m`) so Railroader's native `TunnelHelper` punches crisp, full holes straight through the rock behind both portals.
- **Added automatic Dillsboro Through-Track (`DillsboroBypassController.cs`, `Data/Map.json`, `Track2Signals.cs`):** Added a smooth `924 m` parallel north-side connecting track (`jamesplotts/swdm/dillsboro-bypass`, `minR = 294 m`, zero base segments split) linking Stage 3 (`s3-nmt7`) straight into Stage 4 (`s4-n4jx`), complete with its own ABS/CTC signal block (`SWDM_Signals_DillsboroBypass`). Automatically enables when Stages 3 & 4 are active and Dillsboro Yard (`db-yard`), Dillsboro Engine Service (`db-engsvc`/`db-engsvc-lead`), and `DillsboroSanity` side tracks are off — and automatically hides the moment any of those expansions is enabled.

### 0.9.0 (2026-12-20)
- **Added two regional Dual Mainline Signal Milestones (`Milestones.cs`, `Data/Map.json`, `Track2Signals.cs`):**
  - **Dual Mainline Signals: Sylva to Wilmot** (`swdm-sig-tv-sy`, $4,500): requires Stage 6 (`swdm-stage6`) and base *Signals: Thomas Valley to Sylva* (`sig-tv-sy`); deliver **4× `XM*` boxcars of Signal Parts (`rr/signal-parts`)** to Wilmot Signal Staging to unlock Track 2 ABS/CTC signals across Stages 2–6 (8 blocks, 16 signals). Auto-enabled in Sandbox.
  - **Dual Mainline Signals: Wilmot to East Whittier** (`swdm-sig-tv-wh`, $2,000): requires Stage 7 (`swdm-stage7`) and base *Signals: Whittier to Bryson* (`sctc`); deliver **2× `XM*` boxcars of Signal Parts (`rr/signal-parts`)** to Wilmot Signal Staging to unlock Track 2 ABS/CTC signals across Stage 7 (2 blocks, 4 signals). Auto-enabled in Sandbox.
  - Added dedicated `ProgressionIndustryComponent`s (`wilmot-sig-staging.swdm-tv-sy` and `wilmot-sig-staging.swdm-tv-wh`) on the existing Wilmot Signal Staging spans (`Sip2`/`S92v`) so there is zero conflict with the base game's `sig-tv-sy` milestone or between the two milestones.
- **Symmetric 2+2 CTC mast layout (`SceneryAdjuster.cs`):** Relocated all 8 shifted base-game Track 1 CTC masts (`SY-W EB`, `CW-E Enter`, `CW-BC W`, `BC-E Enter`, `BC-W Enter`, `BC-TV E`, `TV-W Enter`, `TV-WH E`) onto **Track 1's own outside** (`3.50 m` clear of Track 1, `7.95 m` clear of Track 2, staggered `5.94–7.58 m` from partner Track 1 masts) instead of across Track 2 — replacing the lopsided 3+1 groupings at `TV-WH`, `BC-TV`, and `CW-BC` with a clean **2-on-Track-1 / 2-on-Track-2** layout where every signal stands directly beside the track it governs.

### 0.8.1 (2026-12-20)
- **Fixed Scott Tie Plant road crossing covering Track 2 (`ModCompatPatch.cs`):** When **Captive Scott Tie** (`CaptiveScottTie`) is installed, its access road (`jamesplotts/cst/plant-road`) ramped upward from Track 1 (`y = 613.71`) directly across Stage 2's Track 2 (`y = 613.95`, 24 cm above the `613.715` railhead), burying Track 2 under the roadway. Added a conditional post-merge patch on `MapDataScriptManager.ExecuteOnMapData` that activates only when `jamesplotts/cst/plant-road` is present — flattening point `b` to `y = 613.71` (`-0.08 m` offset = flush with ties across both tracks) 2.05 m south of Track 2 and extending point `a` south to meet the shifted `sy-w-main-st-hwy` cleanly.

### 0.8.0 (2026-12-20)
- **Fixed missing river water across the entire map (`SplitSegmentFixer.cs`):** Splitting `Stvw` at `85.02 m` for Stage 1 left Sylva's `Crossing Unprotected - Allen (1)/Crossing Pad` marker at `Stvw + 91.00 m`, causing `TrackCurveMeshBuilder.GetCurves()` to throw `ArgumentException` inside `UnityEngine.CullingGroup.SendEvents` on every culling pass and abort the callback before `Helpers.RiverBuilder` could build river water splines. Added `SplitSegmentFixer` (Harmony patches on `Graph.RebuildCollections`, `TrackCurveMeshBuilder.GetCurves`, `TrackMarker.OnEnable`, and `TrackSpan.OnEnable`) to automatically migrate all scene `TrackMarker`s and `TrackSpan`s across all 7 split segments (`Stvw`, `S2kj`, `Stky0uaua`, `S27l`, `Sjkz`, `Sgtv`, `Sekk`) onto the exact right half with adjusted distances, and aligned `a -> b` polarity on `S27l`, `Sjkz`, and `Sgtv` to match base `Map.json`.
- **Unblocked Scott's Creek at the Sylva east end (Stage 1):** Extended Stage 1's parallel wooden bridge (`s1-bridge`) 12 m east (`46.3 m -> 58.3 m`) and shifted `db-scotts-creek` points `ld`, `kr`, `kl`, `kf` smoothly south (narrowing `kl` from `28 m` to `13 m`), keeping the creek centered directly beneath both `Srrh` and `s1-bridge` while giving `s1-mid`'s earth embankment `≥ +5.58 m` clear of the water edge (was `-5.96 m` damming the channel).
- **Shifted parallel roads clear of Track 2 along the entire corridor:** Adjusted `sy-mill-st` (`≥ 11.86 m` clear, Stage 2), `sy-w-main-st-hwy` (`≥ 9.41 m` clear, was `4.46 m`, Stage 2), `wm-wilmont-rds` (`≥ 13.29 m` clear, was `1.10 m`, Stage 6), and `road` (`≥ 9.18 m` clear, was `2.65 m`, Stage 7) in `Data/Map.json` so no parallel road spline encroaches on or covers Track 2 anywhere across the 8.1-mile dual mainline.

### 0.7.5 (2026-12-20)
- Eliminated the single-track gap at the East Whittier Yard / Interchange east approach: extended Stage 7's continuous double track past `Ntky0wvtf` and past the `Njk9` yard throat switch (`4.45 m` clear vanilla / `4.16 m` BMR) straight into **`Ntky0mkx8`** right alongside East Whittier Yard's parallel interchange tracks (`75 m` turnout, `R = 202 m` vanilla / `R = 244 m` BMR, frog `dy = 0.000 cm` in both, zero west-end segment splits, keeping `Stky05gr6` as the built-in yard crossover).
- Shifted the south highway spline (`road` points `z`, `zn`, `zu`, `zx`, `zz`, `zzh`) smoothly **3.5–6.5 m south** in `Data/Map.json` so the highway stays **`≥ 9.1 m`** clear of Track 2 all the way to `Ntky0mkx8` (and `≥ 7.2 m` along `S2bi`).
- Updated Stage 7 Track 2 west signal block (`swdm-s7-blk-w`) to cover the extended `s7-11` and `s7-12` segments into East Whittier Interchange.

### 0.7.4 (2026-12-20)
- Fixed the Thomas Valley (Wilmot) Siding north tie-in squeeze in Stage 7 (`s7-east` previously branched from `Nss8` right beside `S7so` on a tight `R = 113 m` curve, staying `< 4 m` from `S7so` almost all the way to `Nd8q`): moved the Stage 7 east turnout **25 m south onto `Stky0uaua`** (`s7-east-sw`, `18.6 m` north of `TV-W Main`, `R = 163 m`, frog `dy = -0.003 cm`) so Track 2 reaches **full `4.45 m` separation 15 m BEFORE `Nd8q`** (`s7-pre-nd8q`) and runs dead-straight parallel past `Nd8q`.

### 0.7.3 (2026-12-20)
- Fixed the Barkers Creek Siding north tie-in pinch in Stage 6 (`s6-east` was passing `2.71 m` from switch `N8ua` due to short `Sn4t = 33.7 m`): moved the Stage 6 east turnout 35 m south onto `Sekk` (`s6-east-sw`, `R = 280 m`, frog `dy = +0.72 cm`) so Track 2 reaches full **`4.45 m`** separation before `N8ua` (`s6-00-n8ua`).
- Audited all 12 siding tie-ins across Stages 1–7 and caught & fixed the matching pinch at Dillsboro Depot East in Stage 2 (`Navi` was `2.66 m` due to short `S3wh = 34.1 m`): moved the Stage 2 west turnout 30 m west onto `S2kj` (`s2-west-sw`, `R = 173 m`, frog `dy = -0.11 cm`) so Track 2 reaches full **`4.45 m`** separation past `Navi` (`s2-navi`).
- Added automated adjacent-switch clearance verification (`≥ 4.0 m`) for all 12 siding tie-ins to `tools/frogcheck.py` (all 12 now `4.45–5.65 m`).

### 0.7.2 (2026-12-20)
- Added full working **ABS/CTC Track 2 Semaphore Signals & Block Occupancy** (`Track2Signals.cs`) across Stages 2–7 (**10 occupancy blocks, 20 animated semaphore signals**):
  - Each stage's Track 2 signal group stays hidden until **both** the base-game CTC milestone for that territory (`TV-BC-CW-DB-SY Module` for Stages 2–6; `TV-WH Module` for Stage 7) **and** that Dual Mainline stage are unlocked — works regardless of unlock order and in Sandbox mode.
  - Protects every section end, mid-block intermediate boundary (Scott Tie Plant XO, Cowee–Barkers Creek, Barkers Creek–Wilmot, Wilmot–East Whittier), Cowee Bridge/Tunnel, and all 3 industry backing crossovers (`thrownSwitchesSetOccupied = true`).
  - Full live Green/Yellow/Red semaphore aspects, `CTCSignalPickable` tooltips, `SignalStorage` multiplayer sync, and Auto Engineer (AI Road Mode) compliance; Stage 1 east of Sylva's `Begin CTC Sylva` sign stays unsignaled yard territory matching base Railroader.
  - Updated `SceneryAdjuster` to refresh `CTCSignalCuller` bounds when relocating existing CTC masts.

### 0.7.1 (2026-12-20)
- Audited the entire `level5` game scene against all 8.10 miles of new dual-mainline track and added automatic runtime clearance adjustments (`SceneryAdjuster.cs`):
  - **Grade Crossings (Barkers Creek & Wilmot):** Slid both fouling crossbuck signs (`Sign-Crossing0`) outward along their road shoulders (`5.5 m` and `5.7 m` clear of Track 2) and cloned Track 2 `Crossing Pad` meshes + `TrackMarker(Crossing)` triggers onto `s5-26-w` and `s6-22` (activating cleanly with Stage 5 / Stage 6 so road planks cover both tracks and AI / Auto Engineer trains blow their whistle & bell on Track 2).
  - **Whistle Signs, Mileposts & Location/Yard Signs:** Shifted 3 fouling whistle signs (`Sylva Allen W`, `Barkers E`, `Wilmot E`), 3 mileposts (`T-48`, `T-50`, `T-54`), and 6 location/yard limit signs (`Loc: Sylva W`, `Yard Limit`, `Loc: Cowee E`, `Loc: Barker's E & W`, `Loc: Wilmot W`) cleanly outside Track 2 (`3.17–4.16 m`).
  - **CTC Signals:** Shifted all 8 fouling CTC signal masts (`SY-W EB`, `CW-E Enter`, `CW-BC W`, `BC-E Enter`, `BC-W Enter`, `BC-TV E`, `TV-W Enter`, `TV-WH E`) cleanly outside Track 2 (`3.00–3.92 m`), even while the CTC module is inactive.
  - **Highway Overpass Abutments:** Shifted the two highway overpass concrete abutments fouling Track 2 (`Old Home Town Road Bridge` in Stage 2 and `US-441 / Dillsboro Road Bridge 1` in Stage 3) outward along their bridge decks to open clean double-track bays.

### 0.7.0 (2026-12-20)
- Added final Stage 7: **Dual Mainline 7: Wilmot to East Whittier** (~1.49 mi / 2,397 m), chained onto Stage 6 (`swdm-stage6`), $500 survey fee, auto-enabled in Sandbox.
- Completes the full **8.10-mile (13,030 m)** Sylva Paperboard to East Whittier Yard / Interchange dual mainline across all 7 sequential Track Construction Milestones.
- Zero existing segments split (`Nss8` and `Ntky0wvtf` turnouts, frog `dy = 0.000 cm` / `-0.008 cm`), verified all 20 switch frogs (< 0.5 cm), and full compatibility with both vanilla East Whittier Yard and `bmr-east-whittier-yard` (`≥ 6.49 m` clear at `Ntky0wvtf`, `≥ 10.9 m` clear of north drill track `Ssc50hzl6`).

### 0.6.0 (2026-12-20)
- Added Stage 6: **Dual Mainline 6: Barkers Creek to Wilmot** (~2.70 mi / 4,347 m), chained onto Stage 5 (`swdm-stage5`), $750 survey fee, auto-enabled in Sandbox.
- Includes a 60 m backing crossover (`s6-schist-xo`, `R = 120 m`) into existing node `N4a4` east of `N28g` for direct Sley Mica & Schist access from the south mainline.
- Zero existing segments split across all 2.70 miles (`N97g`, `N4a4`, and `Nwrb` turnouts), verified all 18 switch frogs (< 0.5 cm), and full clearance from the Tuckasegee River, Wilmot Station, and Sley Mica & Schist.

### 0.5.1 (2026-12-20)
- Added a 55.4 m backing crossover (`s5-bc-xo`, `R = 108 m`, frogs `dy = -0.20 cm` / `-0.06 cm`) 35 m southeast of `Nnns` (27 m clear of the `bc-barkers` road crossing) so trains on the north track can back straight across into Barkers Creek Pulpwood Spur (`Sl75`).

### 0.5.0 (2026-12-20)
- Added Stage 5: **Dual Mainline 5: West Dillsboro to Barkers Creek** (~1.94 mi / 3,124 m), chained onto Stage 4 (`swdm-stage4`), $750 survey fee, auto-enabled in Sandbox.
- Includes a 60.0 m parallel wooden Cowee Bridge (`flags = 2`), a 268.9 m parallel Cowee Tunnel bore (`flags = 8`, explosives/blasting & portals) widened to 8.0 m centers for clean twin portals, and a 35.4 m parallel wooden bridge east of Barkers Creek (`flags = 2`).
- Zero existing segments split (`N9rz` and `Nson` turnouts with built-in crossovers `Skm6` and `Sv8d`), verified 3D switch frogs (`dy = +0.002 cm` / `0.000 cm`), and full clearance from the Tuckasegee River and Barkers Creek Pulpwood Spur.

### 0.4.0 (2026-12-20)
- Replaced the Dillsboro North Bypass with two short, clean Dillsboro Yard approach stages:
  - **Stage 3: Dillsboro Depot to Dillsboro Yard** (~0.17 mi / 273 m, $250, `Nahq` → `Ntky0olv6`, zero segment splits).
  - **Stage 4: Dillsboro Yard to West Dillsboro** (~0.22 mi / 350 m, $250, `s4-east-sw` on `Sjkz` → `N5ur`, frog `dy = 0.000 cm` / `-0.006 cm`).
- Verified all 10 switch frogs (< 0.5 cm) and full clearance from Dillsboro Yard, Engine Service, and Dillsboro Sanity.

### 0.3.0 (2026-12-20)
- Added Stage 3: **Dual Mainline 3: Dillsboro North Bypass** (~0.86 mi / 1,377 m) connecting Dillsboro Depot's north siding (`Nahq`) around the north side of Dillsboro Engine Service to West Dillsboro Passing Siding (`N5ur`).
- Chained onto Stage 2 (`swdm-stage2`), $250 survey fee, auto-enabled in Sandbox mode.
- Zero existing segments split, verified 3D switch frogs (< 0.03 cm vertical error), all bypass curves `R ≥ 233 m`, and full clearance from Dillsboro Yard, Dillsboro Engine Service, and Dillsboro Sanity.

### 0.2.1 (2026-12-20)
- Added a 55 m trailing/backing crossover (`s2-tie-xo`, `R = 126 m`, frog `dy = ±0.016 cm`) just east of the Scott Tie Plant switch (`Nscu`) in Stage 2 so trains on the south mainline can back across directly into the Scott Tie Plant spur (`Spug`).

### 0.2.0 (2026-12-20)
- Added Stage 2: **Dual Mainline 2: Sylva Depot to Dillsboro** (~1.25 mi / 2,008 m including a 27.6 m parallel wooden bridge alongside `Sa9y`).
- Chained onto Stage 1 (`swdm-stage1`), $500 survey fee, full MoW track and wooden bridge material requirements, auto-enabled in Sandbox mode.
- Zero existing segments split (`Nocr` and `Nldf` turnouts with built-in crossovers `S5w1` and `S3wh`), verified 3D switch frogs (< 0.1 cm vertical error), and full clearance from Scott Tie Plant and Captive Scott Tie Service.

### 0.1.0 (2026-12-20)
- Initial release with Stage 1: **Dual Mainline 1: Sylva Depot to Paperboard** (~385 m including a 46.3 m parallel wooden bridge over Scott's Creek).
- Chained native `TrackConstructionMilestone` requiring *East to Dillsboro & Sylva* (`s1`), $250 survey fee, full MoW track and wooden bridge material requirements, and auto-enabled in Sandbox mode.
- Verified 3D switch frogs (< 0.5 cm vertical error) and full compatibility with Sylva Paperboard Tie-In (`sylvatie`) and Sylva Coal & Lumber.
