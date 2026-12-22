using System;
using Game.Scripting.Modding;
using HarmonyLib;
using Newtonsoft.Json.Linq;

namespace SylvaWhittierDualMainline
{
    /// <summary>
    /// Optional compatibility adjustments applied to merged Map.json data after all mods'
    /// Data.rl scripts run, only when the target third-party/companion object is present.
    /// </summary>
    [HarmonyPatch(typeof(MapDataScriptManager), nameof(MapDataScriptManager.ExecuteOnMapData))]
    internal static class ModCompatPatch
    {
        internal static bool HasCaptiveScottTiePlantRoad { get; private set; }

        private static void Postfix(JObject mapJson)
        {
            HasCaptiveScottTiePlantRoad = false;
            if (mapJson == null)
            {
                return;
            }

            try
            {
                AdjustCaptiveScottTieCrossing(mapJson);
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Error($"ModCompatPatch failed: {ex}");
            }
        }

        /// <summary>
        /// When CaptiveScottTie is installed, its access road (jamesplotts/cst/plant-road)
        /// ramped upward from Track 1 (point c, y=613.71) right across Stage 2's Track 2
        /// (point b, y=613.95, 24 cm above Track 2's 613.715 railhead), burying Track 2 under
        /// the roadway, and its south highway junction (point a) stopped short of the shifted
        /// sy-w-main-st-hwy. Flatten point b to rail-tie level (y=613.71) 2.05 m south of
        /// Track 2 so the grade crossing stays dead level across both tracks, and extend point a
        /// south to meet the shifted highway cleanly.
        /// </summary>
        private static void AdjustCaptiveScottTieCrossing(JObject mapJson)
        {
            JObject objects = mapJson["objects"] as JObject;
            JObject plantRoad = objects?["jamesplotts/cst/plant-road"] as JObject;
            JObject points = (plantRoad?["params"] as JObject)?["points"] as JObject;
            if (points == null)
            {
                return;
            }

            JObject ptA = points["a"] as JObject;
            JObject ptB = points["b"] as JObject;
            if (ptA == null || ptB == null)
            {
                return;
            }

            HasCaptiveScottTiePlantRoad = true;
            ptA["position"] = new JArray(4.035, 0.440, -17.737);
            ptB["position"] = new JArray(1.401, -0.490, -6.347);
            ModEntry.Log?.Info("Adjusted CaptiveScottTie 'jamesplotts/cst/plant-road' grade crossing to stay level across both Stage 2 tracks and meet shifted sy-w-main-st-hwy.");
        }
    }
}
