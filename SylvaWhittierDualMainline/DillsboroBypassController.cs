using System;
using System.Collections.Generic;
using Game.Progression;
using HarmonyLib;
using Track;

namespace SylvaWhittierDualMainline
{
    /// <summary>
    /// Automatically shows or hides the conditional Dillsboro through-track
    /// (jamesplotts/swdm/dillsboro-bypass, 924 m along the north/NE side of the mainline between
    /// Stage 3's s3-nmt7 and Stage 4's s4-n4jx):
    ///   - ENABLED when Stages 3 &amp; 4 are active AND Dillsboro Yard (db-yard), Dillsboro Engine
    ///     Service (db-engsvc / db-engsvc-lead), and DillsboroSanity side tracks are all off.
    ///   - HIDDEN automatically whenever any of those Dillsboro yard/engine-house expansions is
    ///     enabled, so there is never a track conflict and s3-nmt7 / s4-n4jx revert cleanly to
    ///     plain curves into the yard throat crossovers.
    /// </summary>
    [HarmonyPatch(typeof(MapFeatureManager), "UpdateGraphGroups")]
    internal static class DillsboroBypassController
    {
        private const string BypassGroupId = "jamesplotts/swdm/dillsboro-bypass";
        private const string DillsboroSanityPrefix = "jamesplotts/dillsborosanity/";
        private const string DillsboroSanityMainSplit = "jamesplotts/dillsborosanity/main-west";

        private static bool? _lastState;

        private static void Postfix(Graph graph, ref bool __result)
        {
            if (graph == null)
            {
                return;
            }

            try
            {
                bool s3Ready = IsSegmentReady(graph, "jamesplotts/swdm/s3-01");
                bool s4Ready = IsSegmentReady(graph, "jamesplotts/swdm/s4-01");

                bool yardOn = IsSegmentEnabled(graph, "Soup"); // db-yard
                bool engOn = IsSegmentEnabled(graph, "Stky038gc") // db-engsvc-lead
                    || IsSegmentEnabled(graph, "Scfr");           // db-engsvc
                bool dsOn = HasEnabledDillsboroSanitySideTrack(graph);

                bool wantBypass = s3Ready && s4Ready && !yardOn && !engOn && !dsOn;

                bool changed = false;
                changed |= graph.SetGroupEnabled(BypassGroupId, wantBypass);
                changed |= graph.SetGroupAvailable(BypassGroupId, wantBypass);
                if (changed)
                {
                    __result = true;
                }

                if (_lastState != wantBypass)
                {
                    _lastState = wantBypass;
                    if (wantBypass)
                    {
                        ModEntry.Log?.Info("DillsboroBypassController enabled Dillsboro through-track (Dillsboro Yard & Engine Service are off).");
                    }
                    else
                    {
                        ModEntry.Log?.Info($"DillsboroBypassController hid Dillsboro through-track (s3={s3Ready}, s4={s4Ready}, yard={yardOn}, engSvc={engOn}, dillsboroSanity={dsOn}).");
                    }
                }
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Error($"DillsboroBypassController failed: {ex}");
            }
        }

        public static void Reset()
        {
            _lastState = null;
        }

        private static bool IsSegmentReady(Graph graph, string segId)
        {
            TrackSegment seg = graph.GetSegment(segId);
            return seg != null && seg.GroupEnabled && seg.Available;
        }

        private static bool IsSegmentEnabled(Graph graph, string segId)
        {
            TrackSegment seg = graph.GetSegment(segId);
            return seg != null && seg.GroupEnabled;
        }

        private static bool HasEnabledDillsboroSanitySideTrack(Graph graph)
        {
            foreach (TrackSegment seg in graph.Segments)
            {
                if (seg == null || string.IsNullOrEmpty(seg.id))
                {
                    continue;
                }
                if (seg.id.StartsWith(DillsboroSanityPrefix, StringComparison.Ordinal)
                    && !string.Equals(seg.id, DillsboroSanityMainSplit, StringComparison.Ordinal)
                    && seg.GroupEnabled)
                {
                    return true;
                }
            }
            return false;
        }
    }
}
