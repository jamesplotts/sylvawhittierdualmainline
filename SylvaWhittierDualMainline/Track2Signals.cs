using System;
using System.Collections.Generic;
using HarmonyLib;
using Helpers;
using Track;
using Track.Signals;
using UnityEngine;

namespace SylvaWhittierDualMainline
{
    internal sealed class SpanSlice
    {
        public string SegmentId;
        public float StartFrac; // 0..1 along a->b
        public float EndFrac;   // 0..1 along a->b

        public SpanSlice(string segId, float startFrac = 0f, float endFrac = 1f)
        {
            SegmentId = segId;
            StartFrac = startFrac;
            EndFrac = endFrac;
        }
    }

    internal sealed class BlockSpec
    {
        public string BlockId;
        public SpanSlice[] Spans;
    }

    internal sealed class SignalSpec
    {
        public string SignalId;
        public string DisplayName;
        public string SegmentId;
        public float FracFromA;          // 0..1 along segment a->b (where a->b is always Westbound)
        public CTCDirection Direction;   // Left = Westbound (a->b), Right = Eastbound (b->a)
        public int ProtectedBlockIndex;  // index into StageSignalGroup.Blocks
    }

    internal sealed class StageSignalGroup
    {
        public string GroupName;
        public string ModulePath;
        public string SignalFeatureId;
        public string TemplateSignalPath;
        public string ProbeSegmentId;
        public float OutsideSign; // +1 = right of westbound (NE/N), -1 = left of westbound (SW/S)
        public BlockSpec[] Blocks;       // ordered west-to-east (Left-to-Right)
        public SignalSpec[] Signals;     // ordered west-to-east (Left-to-Right)
    }

    /// <summary>
    /// Creates and synchronizes real ABS/CTC Track 2 semaphore signals and occupancy blocks across
    /// Stages 2-7 (10 blocks, 20 signals). Each stage's signal group only activates when ALL THREE hold:
    ///   1. The parent base-game CTC module (TV-BC-CW-DB-SY Module or TV-WH Module) is active,
    ///   2. That Dual Mainline stage's Track 2 segments are enabled and available, AND
    ///   3. The regional Dual Mainline signal milestone MapFeature (swdm-sig-tv-sy for Stages 2-6,
    ///      swdm-sig-tv-wh for Stage 7) is unlocked (auto-enabled in Sandbox).
    ///
    /// Stage 1 (Sylva Depot -> Paperboard) lies east of "Begin CTC Sylva" (yard limits) and stays
    /// unsignaled, matching base Railroader.
    /// </summary>
    internal static class Track2Signals
    {
        private const string P = "jamesplotts/swdm/";
        private const string ModSyTv = "CTC/TV-BC-CW-DB-SY Module";
        private const string ModTvWh = "CTC/TV-WH Module";
        private const string TplSyTv = "CTC/TV-BC-CW-DB-SY Module/CW-BC/CW-BC E";
        private const string TplTvWh = "CTC/TV-WH Module/TV-WH W";
        private const float LateralOffsetM = 3.2f;

        private static SpanSlice[] FullSegs(params string[] shortIds)
        {
            var arr = new SpanSlice[shortIds.Length];
            for (int i = 0; i < shortIds.Length; i++)
            {
                arr[i] = new SpanSlice(P + shortIds[i], 0f, 1f);
            }
            return arr;
        }

        private static readonly StageSignalGroup[] Groups =
        {
            // Stage 2: Sylva Depot W <-> Dillsboro Depot E (south track, 2 blocks split at Scott Tie XO)
            // Signals sit strictly outside the block they protect so an approaching train never trips its own signal Red.
            new StageSignalGroup
            {
                GroupName = "SWDM_Signals_Stage2",
                ModulePath = ModSyTv,
                SignalFeatureId = StageCatalog.SigFeatureTvSy,
                TemplateSignalPath = TplSyTv,
                ProbeSegmentId = P + "s2-06",
                OutsideSign = -1f, // south side (left of WB)
                Blocks = new[]
                {
                    new BlockSpec
                    {
                        BlockId = "swdm-s2-blk-w",
                        Spans = FullSegs("s2-12", "s2-11", "s2-bridge", "s2-10", "s2-09", "s2-08", "s2-07", "s2-06", "s2-05", "s2-04"),
                    },
                    new BlockSpec
                    {
                        BlockId = "swdm-s2-blk-e",
                        Spans = FullSegs("s2-03-w", "s2-tie-xo", "s2-03", "s2-02", "s2-01"),
                    },
                },
                Signals = new[]
                {
                    new SignalSpec { SignalId = "swdm-s2-w-eb",   DisplayName = "SWDM S2 Dillsboro E (EB)", SegmentId = P + "s2-west", FracFromA = 0.15f, Direction = CTCDirection.Right, ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s2-mid-eb", DisplayName = "SWDM S2 Scott Tie (EB)",   SegmentId = P + "s2-04",   FracFromA = 0.08f, Direction = CTCDirection.Right, ProtectedBlockIndex = 1 },
                    new SignalSpec { SignalId = "swdm-s2-mid-wb", DisplayName = "SWDM S2 Scott Tie (WB)",   SegmentId = P + "s2-03-w", FracFromA = 0.92f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s2-e-wb",   DisplayName = "SWDM S2 Sylva W (WB)",     SegmentId = P + "s2-east", FracFromA = 0.85f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 1 },
                },
            },

            // Stage 3: Dillsboro Depot W <-> Dillsboro Yard E (north track, 1 block)
            new StageSignalGroup
            {
                GroupName = "SWDM_Signals_Stage3",
                ModulePath = ModSyTv,
                SignalFeatureId = StageCatalog.SigFeatureTvSy,
                TemplateSignalPath = TplSyTv,
                ProbeSegmentId = P + "s3-01",
                OutsideSign = +1f, // north side (right of WB)
                Blocks = new[]
                {
                    new BlockSpec
                    {
                        BlockId = "swdm-s3-blk",
                        Spans = FullSegs("s3-02", "s3-01"),
                    },
                },
                Signals = new[]
                {
                    new SignalSpec { SignalId = "swdm-s3-w-eb", DisplayName = "SWDM S3 Dillsboro Yard E (EB)", SegmentId = P + "s3-west", FracFromA = 0.15f, Direction = CTCDirection.Right, ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s3-e-wb", DisplayName = "SWDM S3 Dillsboro W (WB)",      SegmentId = P + "s3-east", FracFromA = 0.85f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 0 },
                },
            },

            // Conditional Dillsboro Through-Track (auto-active only when Dillsboro Yard & Engine Service are off)
            new StageSignalGroup
            {
                GroupName = "SWDM_Signals_DillsboroBypass",
                ModulePath = ModSyTv,
                SignalFeatureId = StageCatalog.SigFeatureTvSy,
                TemplateSignalPath = TplSyTv,
                ProbeSegmentId = P + "dills-04",
                OutsideSign = +1f, // N/NE side (right of WB)
                Blocks = new[]
                {
                    new BlockSpec
                    {
                        BlockId = "swdm-dills-blk",
                        Spans = FullSegs("dills-07", "dills-06", "dills-05", "dills-04", "dills-03", "dills-02"),
                    },
                },
                Signals = new[]
                {
                    new SignalSpec { SignalId = "swdm-dills-w-eb", DisplayName = "SWDM Dillsboro Bypass W (EB)", SegmentId = P + "dills-08", FracFromA = 0.15f, Direction = CTCDirection.Right, ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-dills-e-wb", DisplayName = "SWDM Dillsboro Bypass E (WB)", SegmentId = P + "dills-01", FracFromA = 0.85f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 0 },
                },
            },

            // Stage 4: Dillsboro Yard W <-> West Dillsboro Siding (NE track, 1 block)
            new StageSignalGroup
            {
                GroupName = "SWDM_Signals_Stage4",
                ModulePath = ModSyTv,
                SignalFeatureId = StageCatalog.SigFeatureTvSy,
                TemplateSignalPath = TplSyTv,
                ProbeSegmentId = P + "s4-01",
                OutsideSign = +1f, // NE side (right of WB)
                Blocks = new[]
                {
                    new BlockSpec
                    {
                        BlockId = "swdm-s4-blk",
                        Spans = FullSegs("s4-02", "s4-01"),
                    },
                },
                Signals = new[]
                {
                    new SignalSpec { SignalId = "swdm-s4-w-eb", DisplayName = "SWDM S4 Cowee E (EB)",          SegmentId = P + "s4-west", FracFromA = 0.15f, Direction = CTCDirection.Right, ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s4-e-wb", DisplayName = "SWDM S4 Dillsboro Yard W (WB)", SegmentId = P + "s4-east", FracFromA = 0.85f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 0 },
                },
            },

            // Stage 5 East: North Cowee Bridges & North Cowee Tunnel (NE track, 1 block)
            new StageSignalGroup
            {
                GroupName = "SWDM_Signals_Stage5_Cowee",
                ModulePath = ModSyTv,
                SignalFeatureId = StageCatalog.SigFeatureTvSy,
                TemplateSignalPath = TplSyTv,
                ProbeSegmentId = P + "s5-cowee-tunnel",
                OutsideSign = +1f, // NE side (right of WB)
                Blocks = new[]
                {
                    new BlockSpec
                    {
                        BlockId = "swdm-s5-blk-cowee",
                        Spans = FullSegs("s5-cowee-w-bridge", "s5-06", "s5-cowee-tunnel", "s5-04", "s5-cowee-bridge", "s5-02", "s5-01"),
                    },
                },
                Signals = new[]
                {
                    new SignalSpec { SignalId = "swdm-s5-cowee-w-eb", DisplayName = "SWDM S5 Cowee W (EB)", SegmentId = P + "s5-07",   FracFromA = 0.15f, Direction = CTCDirection.Right, ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s5-e-wb",       DisplayName = "SWDM S5 Cowee E (WB)", SegmentId = P + "s5-east", FracFromA = 0.85f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 0 },
                },
            },

            // Stage 5 West: Cowee West XO <-> Barkers Creek (NE track, 2 blocks split at s5-15/s5-16 opposite CW-BC E/W)
            new StageSignalGroup
            {
                GroupName = "SWDM_Signals_Stage5",
                ModulePath = ModSyTv,
                SignalFeatureId = StageCatalog.SigFeatureTvSy,
                TemplateSignalPath = TplSyTv,
                ProbeSegmentId = P + "s5-15",
                OutsideSign = +1f, // NE side (right of WB)
                Blocks = new[]
                {
                    new BlockSpec
                    {
                        BlockId = "swdm-s5-blk-w",
                        Spans = FullSegs("s5-30", "s5-barkers-bridge", "s5-28", "s5-27", "s5-26-w", "s5-bc-xo", "s5-26", "s5-25", "s5-24", "s5-23", "s5-22", "s5-21", "s5-20", "s5-19", "s5-18", "s5-17", "s5-16"),
                    },
                    new BlockSpec
                    {
                        BlockId = "swdm-s5-blk-e",
                        Spans = FullSegs("s5-15", "s5-14", "s5-13", "s5-12", "s5-11", "s5-10", "s5-09-w", "s5-cowee-xo", "s5-09"),
                    },
                },
                Signals = new[]
                {
                    new SignalSpec { SignalId = "swdm-s5-w-eb",       DisplayName = "SWDM S5 Barkers E (EB)", SegmentId = P + "s5-west", FracFromA = 0.15f, Direction = CTCDirection.Right, ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s5-mid-eb",     DisplayName = "SWDM S5 Cowee-BC (EB)",  SegmentId = P + "s5-16",   FracFromA = 0.06f, Direction = CTCDirection.Right, ProtectedBlockIndex = 1 },
                    new SignalSpec { SignalId = "swdm-s5-mid-wb",     DisplayName = "SWDM S5 Cowee-BC (WB)",  SegmentId = P + "s5-15",   FracFromA = 0.94f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s5-cowee-ne-wb",DisplayName = "SWDM S5 Cowee W (WB)",   SegmentId = P + "s5-08",   FracFromA = 0.82f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 1 },
                },
            },

            // Stage 6: Barkers Creek W <-> Wilmot E (SW/S track, 2 blocks split at s6-14/s6-15 opposite BC-TV E/W)
            new StageSignalGroup
            {
                GroupName = "SWDM_Signals_Stage6",
                ModulePath = ModSyTv,
                SignalFeatureId = StageCatalog.SigFeatureTvSy,
                TemplateSignalPath = TplSyTv,
                ProbeSegmentId = P + "s6-14",
                OutsideSign = -1f, // SW/S side (left of WB)
                Blocks = new[]
                {
                    new BlockSpec
                    {
                        BlockId = "swdm-s6-blk-w",
                        Spans = FullSegs("s6-26", "s6-25", "s6-24", "s6-23", "s6-22", "s6-21", "s6-20-w", "s6-schist-xo", "s6-20", "s6-19", "s6-18", "s6-17", "s6-16", "s6-15"),
                    },
                    new BlockSpec
                    {
                        BlockId = "swdm-s6-blk-e",
                        Spans = FullSegs("s6-14", "s6-13", "s6-12", "s6-11", "s6-10", "s6-09", "s6-08", "s6-07", "s6-06", "s6-05", "s6-04", "s6-03", "s6-02", "s6-01", "s6-00"),
                    },
                },
                Signals = new[]
                {
                    new SignalSpec { SignalId = "swdm-s6-w-eb",   DisplayName = "SWDM S6 Wilmot E (EB)",  SegmentId = P + "s6-west", FracFromA = 0.15f, Direction = CTCDirection.Right, ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s6-mid-eb", DisplayName = "SWDM S6 BC-Wilmot (EB)", SegmentId = P + "s6-15",   FracFromA = 0.05f, Direction = CTCDirection.Right, ProtectedBlockIndex = 1 },
                    new SignalSpec { SignalId = "swdm-s6-mid-wb", DisplayName = "SWDM S6 BC-Wilmot (WB)", SegmentId = P + "s6-14",   FracFromA = 0.95f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s6-e-wb",   DisplayName = "SWDM S6 Barkers W (WB)", SegmentId = P + "s6-east", FracFromA = 0.85f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 1 },
                },
            },

            // Stage 7: Wilmot W <-> East Whittier (SW/S track, 2 blocks split at s7-08 midpoint opposite TV-WH E/W)
            new StageSignalGroup
            {
                GroupName = "SWDM_Signals_Stage7",
                ModulePath = ModTvWh,
                SignalFeatureId = StageCatalog.SigFeatureTvWh,
                TemplateSignalPath = TplTvWh,
                ProbeSegmentId = P + "s7-08",
                OutsideSign = -1f, // SW/S side (left of WB)
                Blocks = new[]
                {
                    new BlockSpec
                    {
                        BlockId = "swdm-s7-blk-w",
                        Spans = new[]
                        {
                            new SpanSlice(P + "s7-12", 0f, 1f),
                            new SpanSlice(P + "s7-11", 0f, 1f),
                            new SpanSlice(P + "s7-10", 0f, 1f),
                            new SpanSlice(P + "s7-09", 0f, 1f),
                            new SpanSlice(P + "s7-08", 0.46f, 1f),
                        },
                    },
                    new BlockSpec
                    {
                        BlockId = "swdm-s7-blk-e",
                        Spans = new[]
                        {
                            new SpanSlice(P + "s7-08", 0f, 0.46f),
                            new SpanSlice(P + "s7-07", 0f, 1f),
                            new SpanSlice(P + "s7-06", 0f, 1f),
                            new SpanSlice(P + "s7-05", 0f, 1f),
                            new SpanSlice(P + "s7-04", 0f, 1f),
                            new SpanSlice(P + "s7-03", 0f, 1f),
                            new SpanSlice(P + "s7-02", 0f, 1f),
                            new SpanSlice(P + "s7-01", 0f, 1f),
                            new SpanSlice(P + "s7-00", 0f, 1f),
                        },
                    },
                },
                Signals = new[]
                {
                    new SignalSpec { SignalId = "swdm-s7-w-eb",   DisplayName = "SWDM S7 E Whittier (EB)", SegmentId = P + "s7-west", FracFromA = 0.15f, Direction = CTCDirection.Right, ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s7-mid-eb", DisplayName = "SWDM S7 TV-WH (EB)",      SegmentId = P + "s7-08",   FracFromA = 0.48f, Direction = CTCDirection.Right, ProtectedBlockIndex = 1 },
                    new SignalSpec { SignalId = "swdm-s7-mid-wb", DisplayName = "SWDM S7 TV-WH (WB)",      SegmentId = P + "s7-08",   FracFromA = 0.44f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 0 },
                    new SignalSpec { SignalId = "swdm-s7-e-wb",   DisplayName = "SWDM S7 Wilmot W (WB)",   SegmentId = P + "s7-east", FracFromA = 0.85f, Direction = CTCDirection.Left,  ProtectedBlockIndex = 1 },
                },
            },
        };

        public static void SyncAll()
        {
            try
            {
                Graph graph = Graph.Shared;
                if (graph == null)
                {
                    return;
                }

                foreach (StageSignalGroup spec in Groups)
                {
                    SyncGroup(graph, spec);
                }
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Error($"Track2Signals.SyncAll failed: {ex}");
            }
        }

        private static void SyncGroup(Graph graph, StageSignalGroup spec)
        {
            Transform moduleTransform = SceneryAdjuster.FindFirstByPath(spec.ModulePath);
            if (moduleTransform == null)
            {
                return;
            }

            TrackSegment probe = graph.GetSegment(spec.ProbeSegmentId);
            if (probe == null)
            {
                return;
            }

            bool stageUnlocked = probe.GroupEnabled && probe.Available;
            bool moduleActive = moduleTransform.gameObject.activeInHierarchy;
            bool signalMilestoneActive = StageCatalog.IsSignalFeatureActive(spec.SignalFeatureId);
            bool shouldBeActive = stageUnlocked && moduleActive && signalMilestoneActive;

            Transform existing = moduleTransform.Find(spec.GroupName);
            GameObject groupGo;
            if (existing == null)
            {
                if (!shouldBeActive)
                {
                    return;
                }

                Transform template = SceneryAdjuster.FindFirstByPath(spec.TemplateSignalPath);
                if (template == null)
                {
                    ModEntry.Log?.Warning($"Track2Signals: template '{spec.TemplateSignalPath}' not found for {spec.GroupName}.");
                    return;
                }

                groupGo = BuildGroup(graph, moduleTransform, template.gameObject, spec);
                if (groupGo == null)
                {
                    return;
                }

                groupGo.SetActive(true);
                ModEntry.Log?.Info($"Activated Track 2 ABS/CTC signals '{spec.GroupName}' ({spec.Blocks.Length} blocks, {spec.Signals.Length} signals).");
            }
            else
            {
                groupGo = existing.gameObject;
                if (groupGo.activeSelf != shouldBeActive)
                {
                    groupGo.SetActive(shouldBeActive);
                    ModEntry.Log?.Info($"Set Track 2 signals '{spec.GroupName}' active={shouldBeActive}.");
                }
            }
        }

        private static GameObject BuildGroup(Graph graph, Transform parentModule, GameObject templateSignal, StageSignalGroup spec)
        {
            var groupGo = new GameObject(spec.GroupName);
            groupGo.SetActive(false);
            groupGo.transform.SetParent(parentModule, false);

            var inter = groupGo.AddComponent<CTCIntermediate>();
            inter.blocks = new List<CTCBlock>(spec.Blocks.Length);
            inter.signals = new List<CTCSignal>(spec.Signals.Length);
            inter.nextSignalLeft = null;
            inter.nextSignalRight = null;

            // 1. Build CTCBlocks and their TrackSpans
            foreach (BlockSpec bspec in spec.Blocks)
            {
                var blkGo = new GameObject(bspec.BlockId);
                blkGo.transform.SetParent(groupGo.transform, false);

                var blk = blkGo.AddComponent<CTCBlock>();
                blk.id = bspec.BlockId;
                blk.thrownSwitchesSetOccupied = true;

                int spanIdx = 0;
                foreach (SpanSlice slice in bspec.Spans)
                {
                    TrackSegment seg = graph.GetSegment(slice.SegmentId);
                    if (seg == null)
                    {
                        continue;
                    }

                    float len = seg.GetLength();
                    float d0 = Mathf.Clamp(len * slice.StartFrac, 0f, len);
                    float d1 = Mathf.Clamp(len * slice.EndFrac, 0f, len);
                    if (d1 - d0 < 0.2f)
                    {
                        continue;
                    }

                    var spanGo = new GameObject($"{bspec.BlockId}_span_{spanIdx++}");
                    spanGo.transform.SetParent(blkGo.transform, false);

                    var span = spanGo.AddComponent<TrackSpan>();
                    span.id = $"{bspec.BlockId}_s{spanIdx}";
                    span.lower = new Location(seg, d0, TrackSegment.End.A);
                    span.upper = new Location(seg, len - d1, TrackSegment.End.B);
                    span.OrientEndpointsInward();
                }

                inter.blocks.Add(blk);
            }

            // 2. Clone and position CTCAutoSignals (inactive during setup)
            bool tplWasActive = templateSignal.activeSelf;
            templateSignal.SetActive(false);
            try
            {
                foreach (SignalSpec sspec in spec.Signals)
                {
                    TrackSegment seg = graph.GetSegment(sspec.SegmentId);
                    if (seg == null)
                    {
                        continue;
                    }

                    float len = seg.GetLength();
                    float distFromA = Mathf.Clamp(len * sspec.FracFromA, 1f, Mathf.Max(1f, len - 1f));

                    // Westbound reference pose (a -> b) determines Track 2's "outside" perpendicular
                    Location wbLoc = new Location(seg, distFromA, TrackSegment.End.A);
                    Graph.PositionRotation wbPr = graph.GetPositionRotation(wbLoc);
                    Vector3 wbFwd = wbPr.Rotation * Vector3.forward;
                    Vector3 wbRight = Vector3.Cross(Vector3.up, wbFwd).normalized;
                    Vector3 mastGamePos = wbPr.Position + wbRight * (spec.OutsideSign * LateralOffsetM);

                    // Travel-aligned Location for the TrackMarker (sameDirection: true in AutoEngineerPlanner)
                    Location sigLoc = (sspec.Direction == CTCDirection.Left)
                        ? wbLoc
                        : new Location(seg, len - distFromA, TrackSegment.End.B);
                    Graph.PositionRotation sigPr = graph.GetPositionRotation(sigLoc);
                    Vector3 travelFwd = sigPr.Rotation * Vector3.forward;
                    Vector3 faceOncoming = new Vector3(-travelFwd.x, 0f, -travelFwd.z);
                    if (faceOncoming.sqrMagnitude < 0.0001f)
                    {
                        faceOncoming = Vector3.forward;
                    }

                    GameObject sigGo = UnityEngine.Object.Instantiate(templateSignal, groupGo.transform);
                    sigGo.name = sspec.DisplayName;
                    sigGo.transform.position = mastGamePos.GameToWorld();
                    sigGo.transform.rotation = Quaternion.LookRotation(faceOncoming.normalized, Vector3.up);
                    sigGo.SetActive(true);

                    // Remove any SwdmAdjustedMarker cloned from template if present
                    SwdmAdjustedMarker adj = sigGo.GetComponent<SwdmAdjustedMarker>();
                    if (adj != null)
                    {
                        UnityEngine.Object.Destroy(adj);
                    }

                    TrackMarker marker = sigGo.GetComponent<TrackMarker>();
                    if (marker != null)
                    {
                        marker.id = sspec.SignalId;
                        marker.type = TrackMarkerType.Signal;
                        marker.Location = sigLoc;
                    }

                    CTCAutoSignal autoSig = sigGo.GetComponent<CTCAutoSignal>();
                    if (autoSig != null)
                    {
                        autoSig.id = sspec.SignalId;
                        autoSig.direction = sspec.Direction;
                        autoSig.headConfiguration = SignalHeadConfiguration.Single;
                        autoSig.interlockingRouteMapping = new List<int>();
                        autoSig.blocks = new List<CTCBlock> { inter.blocks[sspec.ProtectedBlockIndex] };
                        inter.signals.Add(autoSig);
                    }
                }
            }
            finally
            {
                templateSignal.SetActive(tplWasActive);
            }

            return groupGo;
        }
    }

    [HarmonyPatch(typeof(CTCMapFeatureTarget), "OnEnable")]
    internal static class CtcModuleEnablePatch
    {
        private static void Postfix()
        {
            Track2Signals.SyncAll();
        }
    }

    [HarmonyPatch(typeof(CTCMapFeatureTarget), "OnDisable")]
    internal static class CtcModuleDisablePatch
    {
        private static void Postfix()
        {
            Track2Signals.SyncAll();
        }
    }
}
