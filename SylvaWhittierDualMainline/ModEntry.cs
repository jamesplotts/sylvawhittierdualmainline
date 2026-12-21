using HarmonyLib;
using Railroader.Modding;

namespace SylvaWhittierDualMainline
{
    // Entry point for Railroader 0.6's built-in mod loader.
    // Track geometry lives in Data/Map.json (merged via Scripts/Data.rl);
    // this DLL registers the matching MapFeatures and chained TrackConstructionMilestones
    // so each dual-mainline stage is built in order with a MOW work train (and auto-enabled in Sandbox).
    public sealed class ModEntry : IModEntryPoint
    {
        internal static IModLogger Log;
        private const string HarmonyId = "jamesplotts.sylvawhittierdualmainline";
        private Harmony _harmony;

        public void OnModLoad(IModContext context)
        {
            Log = context.Log;
            _harmony = new Harmony(HarmonyId);
            _harmony.PatchAll(typeof(ModEntry).Assembly);
            Log.Info("Sylva/Whittier Dual Mainline loaded.");
        }

        public void OnModUnload()
        {
            SplitSegmentFixer.Reset();
            DillsboroBypassController.Reset();
            _harmony?.UnpatchAll(HarmonyId);
            _harmony = null;
            Log = null;
        }
    }
}
