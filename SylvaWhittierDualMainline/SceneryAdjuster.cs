using System;
using System.Collections.Generic;
using Game.Mow;
using Game.Progression;
using HarmonyLib;
using Helpers;
using Track;
using Track.Signals;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace SylvaWhittierDualMainline
{
    /// <summary>
    /// Tag component attached to scene objects already shifted by SceneryAdjuster
    /// so save reloads never apply an offset twice.
    /// </summary>
    internal sealed class SwdmAdjustedMarker : MonoBehaviour
    {
    }

    internal sealed class ShiftSpec
    {
        public string Label;
        public string HierarchyPath;
        public float ExpectedX;
        public float ExpectedZ;
        public float ShiftX;
        public float ShiftZ;
    }

    internal sealed class CrossingPadSpec
    {
        public string CloneName;
        public string SourcePath;
        public string MarkerId;
        public string SegmentId;
        public float DistanceFromA;
        public bool RequireCaptiveScottTie;
    }

    internal static class SceneryAdjuster
    {
        // All scene objects (crossing signs, whistle signs, mileposts, location/yard signs,
        // CTC signal masts, and two highway overpass abutments) verified from level5 to sit inside
        // the clearance envelope of Stages 1-7 Track 2.
        private static readonly ShiftSpec[] Shifts =
        {
            // Grade crossing crossbucks (slid straight back along road shoulder)
            new ShiftSpec { Label = "Barkers Creek Crossbuck (NE)", HierarchyPath = "World/Roads Barkers/Crossing Unprotected/Sign-Crossing0 (1)", ExpectedX = 18426.54f, ExpectedZ = 188.58f, ShiftX = 5.66f, ShiftZ = 1.98f },
            new ShiftSpec { Label = "Wilmot Crossbuck (S)",         HierarchyPath = "World/Roads Wilmot/Crossing Unprotected/Sign-Crossing0 (2)",  ExpectedX = 16513.36f, ExpectedZ = 2287.51f, ShiftX = -0.47f, ShiftZ = -2.46f },

            // Whistle signs
            new ShiftSpec { Label = "Sylva Allen Whistle W",   HierarchyPath = "World/Roads Sylva/Crossing Unprotected - Allen (1)/Whistle Sign W", ExpectedX = 24857.18f, ExpectedZ = -936.76f, ShiftX = 0.06f, ShiftZ = -4.45f },
            new ShiftSpec { Label = "Barkers Creek Whistle E", HierarchyPath = "World/Roads Barkers/Crossing Unprotected/Whistle Sign E",           ExpectedX = 18694.14f, ExpectedZ = -140.89f, ShiftX = 3.06f, ShiftZ = 3.23f },
            new ShiftSpec { Label = "Wilmot Whistle E",        HierarchyPath = "World/Roads Wilmot/Crossing Unprotected/Whistle Sign E",            ExpectedX = 16188.52f, ExpectedZ = 2280.74f, ShiftX = 0.99f, ShiftZ = -4.34f },

            // Mile posts
            new ShiftSpec { Label = "MilePost T-48", HierarchyPath = "World/Mile Posts/T-48", ExpectedX = 21988.3f, ExpectedZ = -1594.4f, ShiftX = -1.84f, ShiftZ = 4.05f },
            new ShiftSpec { Label = "MilePost T-50", HierarchyPath = "World/Mile Posts/T-50", ExpectedX = 19454.9f, ExpectedZ = -439.4f,  ShiftX = 1.27f,  ShiftZ = 4.26f },
            new ShiftSpec { Label = "MilePost T-54", HierarchyPath = "World/Mile Posts/T-54", ExpectedX = 15908.2f, ExpectedZ = 2248.4f,  ShiftX = -0.44f, ShiftZ = -4.43f },

            // Station location & yard limit signs (disambiguated by expected game XZ)
            new ShiftSpec { Label = "Loc: Sylva (W)",      HierarchyPath = "World/Signs/Loc: Sylva",                                  ExpectedX = 24343.8f, ExpectedZ = -923.7f,  ShiftX = -0.33f, ShiftZ = -4.44f },
            new ShiftSpec { Label = "Sylva Yard Limit",    HierarchyPath = "World/Large Scenery/Sylva/Sylva Signs/Yard Limit Trackside", ExpectedX = 24333.2f, ExpectedZ = -921.6f, ShiftX = -0.37f, ShiftZ = -4.79f },
            new ShiftSpec { Label = "Loc: Cowee (E)",      HierarchyPath = "World/Signs/Loc: Cowee",                                  ExpectedX = 21010.6f, ExpectedZ = -1352.8f, ShiftX = 3.28f,  ShiftZ = 3.01f },
            new ShiftSpec { Label = "Loc: Barker's (E)",   HierarchyPath = "World/Signs/Loc: Barker's",                               ExpectedX = 18456.7f, ExpectedZ = 160.5f,   ShiftX = 2.84f,  ShiftZ = 3.42f },
            new ShiftSpec { Label = "Loc: Barker's (W)",   HierarchyPath = "World/Signs/Loc: Barker's",                               ExpectedX = 17793.5f, ExpectedZ = 1187.6f,  ShiftX = -4.45f, ShiftZ = -0.17f },
            new ShiftSpec { Label = "Loc: Wilmot (W)",     HierarchyPath = "World/Signs/Loc: Wilmot",                                 ExpectedX = 16376.9f, ExpectedZ = 2296.2f,  ShiftX = -0.17f, ShiftZ = -4.45f },

            // CTC signal masts relocated onto Track 1's own outside (3.50 m clear of Track 1,
            // 7.95 m clear of Track 2, staggered 5.94-7.58 m from partner Track 1 masts) so every
            // track's signals stand strictly beside the track they govern (symmetric 2+2 at intermediates).
            new ShiftSpec { Label = "CTC SY-W EB",    HierarchyPath = "CTC/TV-BC-CW-DB-SY Module/SY-W/SY-W EB",        ExpectedX = 24336.4f, ExpectedZ = -922.7f,  ShiftX =  6.99f, ShiftZ =  6.39f },
            new ShiftSpec { Label = "CTC CW-E Enter", HierarchyPath = "CTC/TV-BC-CW-DB-SY Module/CW-E/CW-E Enter",     ExpectedX = 21001.4f, ExpectedZ = -1343.6f, ShiftX = -5.32f, ShiftZ = -4.71f },
            new ShiftSpec { Label = "CTC CW-BC W",    HierarchyPath = "CTC/TV-BC-CW-DB-SY Module/CW-BC/CW-BC W",       ExpectedX = 19437.1f, ExpectedZ = -434.1f,  ShiftX =  4.40f, ShiftZ = -8.13f },
            new ShiftSpec { Label = "CTC BC-E Enter", HierarchyPath = "CTC/TV-BC-CW-DB-SY Module/BC-E/BC-E Enter",     ExpectedX = 18260.6f, ExpectedZ = 354.5f,   ShiftX = -6.17f, ShiftZ = -3.41f },
            new ShiftSpec { Label = "CTC BC-W Enter", HierarchyPath = "CTC/TV-BC-CW-DB-SY Module/BC-W/BC-W Enter",     ExpectedX = 17793.8f, ExpectedZ = 1182.4f,  ShiftX =  7.08f, ShiftZ =  0.62f },
            new ShiftSpec { Label = "CTC BC-TV E",    HierarchyPath = "CTC/TV-BC-CW-DB-SY Module/BC-TV/BC-TV E",       ExpectedX = 17664.3f, ExpectedZ = 2327.0f,  ShiftX = -0.45f, ShiftZ =  9.57f },
            new ShiftSpec { Label = "CTC TV-W Enter", HierarchyPath = "CTC/TV-BC-CW-DB-SY Module/TV-W/TV-W Enter",     ExpectedX = 15142.0f, ExpectedZ = 3004.0f,  ShiftX =  7.10f, ShiftZ = -0.12f },
            new ShiftSpec { Label = "CTC TV-WH E",    HierarchyPath = "CTC/TV-WH Module/TV-WH E",                      ExpectedX = 14036.8f, ExpectedZ = 4188.8f,  ShiftX =  6.88f, ShiftZ =  5.88f },

            // Highway overpass abutments (shifted along bridge deck axis to open a clean double-track bay)
            new ShiftSpec { Label = "Old Home Town Rd Bridge Abutment", HierarchyPath = "World/Roads Dillsboro/Old Home Town Road Bridge/Road Bridge Abutment", ExpectedX = 22829.91f, ExpectedZ = -1046.40f, ShiftX = 7.35f, ShiftZ = -3.15f },
            new ShiftSpec { Label = "US-441 Overpass Abutment (N)",     HierarchyPath = "World/Roads Dillsboro/Dillsboro Road Bridge 1/Road Bridge Abutment",   ExpectedX = 22030.67f, ExpectedZ = -1571.96f, ShiftX = -1.54f, ShiftZ = 4.23f },
        };

        // Cloned Crossing Pads + AI Crossing Whistle TrackMarkers for grade crossings crossed by Track 2
        // (exact 2D road-centerline intersections: Barkers Creek, Wilmot, and conditional Scott Tie Plant).
        private static readonly CrossingPadSpec[] CrossingPads =
        {
            new CrossingPadSpec
            {
                CloneName = "SWDM_CrossingPad_ScottTie",
                SourcePath = "World/Roads Sylva/Crossing Unprotected - Allen (1)/Crossing Pad",
                MarkerId = "swdm-crossing-scotttie",
                SegmentId = "jamesplotts/swdm/s2-06",
                DistanceFromA = 138.54f,
                RequireCaptiveScottTie = true,
            },
            new CrossingPadSpec
            {
                CloneName = "SWDM_CrossingPad_Barkers",
                SourcePath = "World/Roads Barkers/Crossing Unprotected/Crossing Pad",
                MarkerId = "swdm-crossing-barkers",
                SegmentId = "jamesplotts/swdm/s5-26-w",
                DistanceFromA = 76.82f,
            },
            new CrossingPadSpec
            {
                CloneName = "SWDM_CrossingPad_Wilmot",
                SourcePath = "World/Roads Wilmot/Crossing Unprotected/Crossing Pad",
                MarkerId = "swdm-crossing-wilmot",
                SegmentId = "jamesplotts/swdm/s6-22",
                DistanceFromA = 128.86f,
            },
        };

        public static void ApplyAll()
        {
            try
            {
                int shifted = 0;
                foreach (ShiftSpec spec in Shifts)
                {
                    Transform target = FindByPathAndProximity(spec.HierarchyPath, spec.ExpectedX, spec.ExpectedZ, 12f);
                    if (target == null)
                    {
                        continue;
                    }
                    if (target.GetComponent<SwdmAdjustedMarker>() != null)
                    {
                        continue;
                    }

                    // Adding a world-space horizontal delta is invariant under WorldTransformer floating-origin offsets.
                    target.position += new Vector3(spec.ShiftX, 0f, spec.ShiftZ);
                    if (target.gameObject.activeInHierarchy)
                    {
                        target.GetComponent<CTCSignalCuller>()?.RequestUpdateCullingPosition();
                    }
                    target.gameObject.AddComponent<SwdmAdjustedMarker>();
                    shifted++;
                }

                if (shifted > 0)
                {
                    ModEntry.Log?.Info($"SceneryAdjuster shifted {shifted} lineside signs, signals, and overpass abutments clear of Track 2.");
                }

                SyncCrossingPads();
                Track2Signals.SyncAll();
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Error($"SceneryAdjuster failed: {ex}");
            }
        }

        public static void SyncCrossingPads()
        {
            Graph graph = Graph.Shared;
            if (graph == null)
            {
                return;
            }

            foreach (CrossingPadSpec spec in CrossingPads)
            {
                TrackSegment seg = graph.GetSegment(spec.SegmentId);
                if (seg == null)
                {
                    continue;
                }

                bool shouldBeActive = seg.GroupEnabled && seg.Available
                    && (!spec.RequireCaptiveScottTie || ModCompatPatch.HasCaptiveScottTiePlantRoad);
                Transform orig = FindFirstByPath(spec.SourcePath);
                if (orig == null || orig.parent == null)
                {
                    continue;
                }

                Transform existing = orig.parent.Find(spec.CloneName);
                GameObject padGo;
                bool created = false;
                if (existing == null)
                {
                    if (!shouldBeActive)
                    {
                        continue;
                    }

                    bool origWasActive = orig.gameObject.activeSelf;
                    orig.gameObject.SetActive(false);
                    try
                    {
                        padGo = UnityEngine.Object.Instantiate(orig.gameObject, orig.parent);
                    }
                    finally
                    {
                        orig.gameObject.SetActive(origWasActive);
                    }

                    padGo.name = spec.CloneName;
                    padGo.SetActive(false);

                    // Remove TrackRelativePosition copied from the template so it never fights our placement.
                    TrackRelativePosition relPos = padGo.GetComponent<TrackRelativePosition>();
                    if (relPos != null)
                    {
                        UnityEngine.Object.Destroy(relPos);
                    }

                    float clampedDist = Mathf.Clamp(spec.DistanceFromA, 0.5f, Mathf.Max(0.5f, seg.GetLength() - 0.5f));
                    Location loc = new Location(seg, clampedDist, TrackSegment.End.A);
                    Graph.PositionRotation pr = graph.GetPositionRotation(loc);
                    // Match native Crossing Pad's TrackRelativePosition offset (0, -0.40, 0).
                    padGo.transform.position = (pr.Position + new Vector3(0f, -0.40f, 0f)).GameToWorld();
                    padGo.transform.rotation = Quaternion.identity;

                    TrackMarker marker = padGo.GetComponent<TrackMarker>();
                    if (marker != null)
                    {
                        marker.id = spec.MarkerId;
                        marker.type = TrackMarkerType.Crossing;
                        marker.Location = loc;
                    }

                    created = true;
                }
                else
                {
                    padGo = existing.gameObject;
                }

                if (padGo.activeSelf != shouldBeActive)
                {
                    padGo.SetActive(shouldBeActive);
                    if (shouldBeActive)
                    {
                        TrackCurveMeshBuilder builder = padGo.GetComponent<TrackCurveMeshBuilder>();
                        builder?.Generate();
                        ModEntry.Log?.Info($"Activated Track 2 crossing pad & whistle trigger '{spec.CloneName}' on {spec.SegmentId} (created={created}).");
                    }
                }
            }
        }

        internal static Transform FindFirstByPath(string path)
        {
            List<Transform> matches = FindAllByPath(path);
            return matches.Count > 0 ? matches[0] : null;
        }

        private static Transform FindByPathAndProximity(string path, float expectedGameX, float expectedGameZ, float maxDist)
        {
            List<Transform> matches = FindAllByPath(path);
            Transform best = null;
            float bestDistSq = maxDist * maxDist;

            foreach (Transform t in matches)
            {
                Vector3 gp = t.position.WorldToGame();
                float dx = gp.x - expectedGameX;
                float dz = gp.z - expectedGameZ;
                float dSq = dx * dx + dz * dz;
                if (dSq < bestDistSq)
                {
                    bestDistSq = dSq;
                    best = t;
                }
            }
            return best;
        }

        private static List<Transform> FindAllByPath(string path)
        {
            var results = new List<Transform>();
            if (string.IsNullOrEmpty(path))
            {
                return results;
            }

            string[] parts = path.Split('/');
            int sceneCount = SceneManager.sceneCount;
            for (int s = 0; s < sceneCount; s++)
            {
                Scene scene = SceneManager.GetSceneAt(s);
                if (!scene.isLoaded)
                {
                    continue;
                }

                GameObject[] roots = scene.GetRootGameObjects();
                for (int r = 0; r < roots.Length; r++)
                {
                    if (roots[r].name == parts[0])
                    {
                        CollectRecursive(roots[r].transform, parts, 1, results);
                    }
                }
            }
            return results;
        }

        private static void CollectRecursive(Transform current, string[] parts, int index, List<Transform> results)
        {
            if (index >= parts.Length)
            {
                results.Add(current);
                return;
            }

            string wanted = parts[index];
            int count = current.childCount;
            for (int i = 0; i < count; i++)
            {
                Transform child = current.GetChild(i);
                if (child.name == wanted)
                {
                    CollectRecursive(child, parts, index + 1, results);
                }
            }
        }
    }

    [HarmonyPatch(typeof(MapFeatureManager), nameof(MapFeatureManager.HandleSnapshotProperties))]
    internal static class MapFeatureManagerSnapshotPatch
    {
        private static void Postfix()
        {
            SceneryAdjuster.ApplyAll();
        }
    }

    [HarmonyPatch(typeof(MapFeatureManager), "HandleFeatureEnablesChanged")]
    internal static class MapFeatureManagerChangedPatch
    {
        private static void Postfix()
        {
            SceneryAdjuster.SyncCrossingPads();
            Track2Signals.SyncAll();
        }
    }

    [HarmonyPatch(typeof(TrackConditionController), nameof(TrackConditionController.SetConstructionState))]
    internal static class TrackConstructionStateChangedPatch
    {
        private static void Postfix(TrackSegment segment)
        {
            if (segment != null && !string.IsNullOrEmpty(segment.id)
                && segment.id.StartsWith("jamesplotts/swdm/", StringComparison.Ordinal))
            {
                SceneryAdjuster.SyncCrossingPads();
                Track2Signals.SyncAll();
            }
        }
    }
}
