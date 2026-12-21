using System;
using System.Collections.Generic;
using System.Reflection;
using HarmonyLib;
using Track;
using UnityEngine;

namespace SylvaWhittierDualMainline
{
    internal sealed class SplitSpec
    {
        public string KeptId;
        public string ChildId;
        public bool KeptOwnsOriginalA;
    }

    /// <summary>
    /// Migrates scene TrackMarkers and TrackSpans whose original base segment was split by
    /// Sylva/Whittier Dual Mainline (e.g. Stvw's Crossing Pad at d=90.996 m when Stvw is split
    /// at 85.02 m). Without this, TrackCurveMeshBuilder throws ArgumentException inside
    /// CullingGroup.SendEvents, aborting the scenery culling callback before RiverBuilder can
    /// build river water splines.
    /// </summary>
    internal static class SplitSegmentFixer
    {
        private const string P = "jamesplotts/swdm/";

        private static readonly SplitSpec[] Splits =
        {
            new SplitSpec { KeptId = "Stvw",      ChildId = P + "stvw-east",  KeptOwnsOriginalA = true  },
            new SplitSpec { KeptId = "S2kj",      ChildId = P + "s2kj-east",  KeptOwnsOriginalA = true  },
            new SplitSpec { KeptId = "Stky0uaua", ChildId = P + "uaua-north", KeptOwnsOriginalA = true  },
            new SplitSpec { KeptId = "S27l",      ChildId = P + "s27l-west",  KeptOwnsOriginalA = false },
            new SplitSpec { KeptId = "Sjkz",      ChildId = P + "sjkz-west",  KeptOwnsOriginalA = false },
            new SplitSpec { KeptId = "Sgtv",      ChildId = P + "sgtv-west",  KeptOwnsOriginalA = false },
            new SplitSpec { KeptId = "Sekk",      ChildId = P + "sekk-north", KeptOwnsOriginalA = false },
        };

        private static readonly Dictionary<string, SplitSpec> SplitByKeptId = BuildMap();
        private static readonly HashSet<int> MigratedMarkers = new HashSet<int>();
        private static readonly HashSet<int> MigratedSpans = new HashSet<int>();
        private static Graph _lastGraph;

        private static readonly FieldInfo MarkerLocationField = AccessTools.Field(typeof(TrackMarker), "_location");
        private static readonly FieldInfo SpanLowerField = AccessTools.Field(typeof(TrackSpan), "_lower");
        private static readonly FieldInfo SpanUpperField = AccessTools.Field(typeof(TrackSpan), "_upper");

        public static void Reset()
        {
            MigratedMarkers.Clear();
            MigratedSpans.Clear();
            _lastGraph = null;
        }

        private static void EnsureGraph(Graph graph)
        {
            if (graph != _lastGraph)
            {
                MigratedMarkers.Clear();
                MigratedSpans.Clear();
                _lastGraph = graph;
            }
        }

        private static Dictionary<string, SplitSpec> BuildMap()
        {
            var dict = new Dictionary<string, SplitSpec>(StringComparer.Ordinal);
            foreach (SplitSpec s in Splits)
            {
                dict[s.KeptId] = s;
            }
            return dict;
        }

        public static void MigrateAll(Graph graph)
        {
            if (graph == null)
            {
                return;
            }
            EnsureGraph(graph);

            try
            {
                int markerCount = 0;
                TrackMarker[] markers = UnityEngine.Object.FindObjectsByType<TrackMarker>(FindObjectsInactive.Include, FindObjectsSortMode.None);
                for (int i = 0; i < markers.Length; i++)
                {
                    if (MigrateMarker(markers[i], graph))
                    {
                        markerCount++;
                    }
                }

                int spanCount = 0;
                TrackSpan[] spans = UnityEngine.Object.FindObjectsByType<TrackSpan>(FindObjectsInactive.Include, FindObjectsSortMode.None);
                for (int i = 0; i < spans.Length; i++)
                {
                    if (MigrateSpan(spans[i], graph))
                    {
                        spanCount++;
                    }
                }

                if (markerCount > 0 || spanCount > 0)
                {
                    ModEntry.Log?.Info($"SplitSegmentFixer migrated {markerCount} TrackMarker(s) and {spanCount} TrackSpan(s) across split segments.");
                }
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Error($"SplitSegmentFixer.MigrateAll failed: {ex}");
            }
        }

        public static bool MigrateMarker(TrackMarker marker, Graph graph = null)
        {
            if (marker == null || MarkerLocationField == null)
            {
                return false;
            }
            if (graph == null)
            {
                graph = Graph.Shared;
                if (graph == null)
                {
                    return false;
                }
            }
            EnsureGraph(graph);

            int id = marker.GetInstanceID();
            if (MigratedMarkers.Contains(id))
            {
                return false;
            }

            SerializableLocation loc = (SerializableLocation)MarkerLocationField.GetValue(marker);
            if (!TryRemap(graph, loc, out SerializableLocation remapped))
            {
                return false;
            }

            MigratedMarkers.Add(id);
            if (remapped.segmentId != loc.segmentId || Mathf.Abs(remapped.distance - loc.distance) > 0.0001f || remapped.end != loc.end)
            {
                MarkerLocationField.SetValue(marker, remapped);
                marker.InvalidateCache();
                if (marker.isActiveAndEnabled && !string.IsNullOrEmpty(marker.id)
                    && graph.TryResolveLocation(remapped, out Location resolved) && resolved.IsValid)
                {
                    graph.RemoveNamedLocation(marker.id);
                    graph.AddNamedLocation(marker.id, resolved, (int)marker.type, marker);
                }
                ModEntry.Log?.Info($"Migrated TrackMarker '{marker.name}' ({marker.id}): {loc.segmentId}+{loc.distance:F2}m({loc.end}) -> {remapped.segmentId}+{remapped.distance:F2}m({remapped.end}).");
                return true;
            }
            return false;
        }

        public static bool MigrateSpan(TrackSpan span, Graph graph = null)
        {
            if (span == null || SpanLowerField == null || SpanUpperField == null)
            {
                return false;
            }
            if (graph == null)
            {
                graph = Graph.Shared;
                if (graph == null)
                {
                    return false;
                }
            }
            EnsureGraph(graph);

            int id = span.GetInstanceID();
            if (MigratedSpans.Contains(id))
            {
                return false;
            }

            SerializableLocation lo = (SerializableLocation)SpanLowerField.GetValue(span);
            SerializableLocation hi = (SerializableLocation)SpanUpperField.GetValue(span);

            bool touchedLo = TryRemap(graph, lo, out SerializableLocation newLo);
            bool touchedHi = TryRemap(graph, hi, out SerializableLocation newHi);
            if (!touchedLo && !touchedHi)
            {
                return false;
            }

            MigratedSpans.Add(id);
            bool changed = false;
            if (touchedLo && (newLo.segmentId != lo.segmentId || Mathf.Abs(newLo.distance - lo.distance) > 0.0001f))
            {
                SpanLowerField.SetValue(span, newLo);
                changed = true;
            }
            if (touchedHi && (newHi.segmentId != hi.segmentId || Mathf.Abs(newHi.distance - hi.distance) > 0.0001f))
            {
                SpanUpperField.SetValue(span, newHi);
                changed = true;
            }
            if (changed)
            {
                span.InvalidateCache();
            }
            return changed;
        }

        private static bool TryRemap(Graph graph, SerializableLocation loc, out SerializableLocation remapped)
        {
            remapped = loc;
            if (string.IsNullOrEmpty(loc.segmentId) || !SplitByKeptId.TryGetValue(loc.segmentId, out SplitSpec spec))
            {
                return false;
            }

            TrackSegment kept = graph.GetSegment(spec.KeptId);
            TrackSegment child = graph.GetSegment(spec.ChildId);
            if (kept == null || child == null)
            {
                return false;
            }

            float keptLen = kept.GetLength();
            float childLen = child.GetLength();
            if (keptLen <= 0.01f || childLen <= 0.01f)
            {
                return false;
            }

            bool fromA = loc.end == TrackSegment.End.A;
            if (spec.KeptOwnsOriginalA)
            {
                if (fromA)
                {
                    if (loc.distance > keptLen)
                    {
                        remapped = new SerializableLocation(spec.ChildId, Mathf.Clamp(loc.distance - keptLen, 0f, childLen), TrackSegment.End.A);
                    }
                }
                else
                {
                    if (loc.distance <= childLen)
                    {
                        remapped = new SerializableLocation(spec.ChildId, Mathf.Clamp(loc.distance, 0f, childLen), TrackSegment.End.B);
                    }
                    else
                    {
                        remapped = new SerializableLocation(spec.KeptId, Mathf.Clamp(loc.distance - childLen, 0f, keptLen), TrackSegment.End.B);
                    }
                }
            }
            else
            {
                if (fromA)
                {
                    if (loc.distance <= childLen)
                    {
                        remapped = new SerializableLocation(spec.ChildId, Mathf.Clamp(loc.distance, 0f, childLen), TrackSegment.End.A);
                    }
                    else
                    {
                        remapped = new SerializableLocation(spec.KeptId, Mathf.Clamp(loc.distance - childLen, 0f, keptLen), TrackSegment.End.A);
                    }
                }
                else
                {
                    if (loc.distance > keptLen)
                    {
                        remapped = new SerializableLocation(spec.ChildId, Mathf.Clamp(loc.distance - keptLen, 0f, childLen), TrackSegment.End.B);
                    }
                }
            }

            return true;
        }
    }

    [HarmonyPatch(typeof(Graph), nameof(Graph.RebuildCollections))]
    internal static class GraphRebuildCollectionsPatch
    {
        private static void Postfix(Graph __instance)
        {
            SplitSegmentFixer.MigrateAll(__instance);
        }
    }

    [HarmonyPatch(typeof(TrackCurveMeshBuilder), "GetCurves")]
    internal static class TrackCurveMeshBuilderGetCurvesPatch
    {
        private static void Prefix(TrackCurveMeshBuilder __instance)
        {
            if (__instance != null)
            {
                SplitSegmentFixer.MigrateMarker(__instance.GetComponent<TrackMarker>());
            }
        }
    }

    [HarmonyPatch(typeof(TrackMarker), "OnEnable")]
    internal static class TrackMarkerOnEnablePatch
    {
        private static void Prefix(TrackMarker __instance)
        {
            if (__instance != null)
            {
                SplitSegmentFixer.MigrateMarker(__instance);
            }
        }
    }

    [HarmonyPatch(typeof(TrackSpan), "OnEnable")]
    internal static class TrackSpanOnEnablePatch
    {
        private static void Prefix(TrackSpan __instance)
        {
            if (__instance != null)
            {
                SplitSegmentFixer.MigrateSpan(__instance);
            }
        }
    }
}
