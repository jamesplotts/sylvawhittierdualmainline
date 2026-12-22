using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Game.Progression;
using HarmonyLib;
using Model.Ops;
using Track.Signals;
using UnityEngine;

namespace SylvaWhittierDualMainline
{
    internal sealed class StageDef
    {
        public string MilestoneId;
        public string FeatureId;
        public string TrackGroupId;
        public string PrerequisiteId;
        public string Title;
        public string Description;
        public int Cost;
    }

    internal sealed class SignalMilestoneDef
    {
        public string MilestoneId;
        public string FeatureId;
        public string[] PrerequisiteIds;
        public string Title;
        public string Description;
        public int Cost;
        public int SignalPartsCarCount;
        public string IndustryComponentId;
    }

    internal static class StageCatalog
    {
        public const string SigFeatureTvSy = "swdm-sig-tv-sy";
        public const string SigFeatureTvWh = "swdm-sig-tv-wh";

        // Base game milestone "s1" = "East to Dillsboro & Sylva".
        // Each subsequent dual-mainline stage chains onto the previous stage's MilestoneId.
        public static readonly StageDef[] Stages =
        {
            new StageDef
            {
                MilestoneId = "swdm-stage1",
                FeatureId = "swdm-stage1",
                TrackGroupId = "jamesplotts/swdm/stage1",
                PrerequisiteId = "s1",
                Title = "Dual Mainline 1: Sylva Depot to Paperboard",
                Description = "Survey and construct the first dual-mainline section east of Sylva Depot (~0.24 miles, including a parallel wooden bridge over Scott's Creek). Shifts the mainline onto Sylva Depot's south track while leaving the old north depot track parallel to the Paperboard throat. Stage your MoW train on the Sylva Depot siding to build east without blocking mainline traffic.",
                Cost = 250
            },
            new StageDef
            {
                MilestoneId = "swdm-stage2",
                FeatureId = "swdm-stage2",
                TrackGroupId = "jamesplotts/swdm/stage2",
                PrerequisiteId = "swdm-stage1",
                Title = "Dual Mainline 2: Sylva Depot to Dillsboro",
                Description = "Survey and construct the second dual-mainline section from Sylva Depot west past Scott Tie Plant to Dillsboro Depot (~1.28 miles, including a 27.6 m parallel wooden bridge east of Dillsboro and a backing crossover at Scott Tie Plant). Extends straight west off Sylva Depot's south siding and ties into Dillsboro Depot's south track while keeping crossovers at both ends. Stage your MoW train on Sylva Depot's south siding or completed Stage 1 track to build west off the mainline.",
                Cost = 500
            },
            new StageDef
            {
                MilestoneId = "swdm-stage3",
                FeatureId = "swdm-stage3",
                TrackGroupId = "jamesplotts/swdm/stage3",
                PrerequisiteId = "swdm-stage2",
                Title = "Dual Mainline 3: Dillsboro Depot to Dillsboro Yard",
                Description = "Survey and construct the short dual-mainline section on the east side of Dillsboro Yard (~0.17 miles). Extends west from Dillsboro Depot's north siding under the US-441 overpass and ties into the mainline past the Dillsboro Yard east switch while keeping crossovers at both ends. Stage your MoW train on Dillsboro Depot's north siding to build west off the mainline.",
                Cost = 250
            },
            new StageDef
            {
                MilestoneId = "swdm-stage4",
                FeatureId = "swdm-stage4",
                TrackGroupId = "jamesplotts/swdm/stage4",
                PrerequisiteId = "swdm-stage3",
                Title = "Dual Mainline 4: Dillsboro Yard to West Dillsboro",
                Description = "Survey and construct the short dual-mainline section on the west side of Dillsboro Yard (~0.22 miles). Doubles the mainline from just east of the Dillsboro Yard west switch along the northeast side into West Dillsboro Passing Siding while keeping a crossover at West Dillsboro. Stage your MoW train on West Dillsboro Siding to build east off the mainline.",
                Cost = 250
            },
            new StageDef
            {
                MilestoneId = "swdm-stage5",
                FeatureId = "swdm-stage5",
                TrackGroupId = "jamesplotts/swdm/stage5",
                PrerequisiteId = "swdm-stage4",
                Title = "Dual Mainline 5: West Dillsboro to Barkers Creek",
                Description = "Survey and construct the mountain dual-mainline section from West Dillsboro through Cowee to Barkers Creek (~2.03 miles). Runs continuously along the north/northeast side with zero track crossings: leaves West Dillsboro's north track across a 118 m wooden North Cowee Bridge, bores a 367 m North Cowee Tunnel (requiring explosives/blasting and tunnel portals), crosses the river bend on a 36 m wooden bridge west of the tunnel, adds a Cowee West crossover and a backing crossover opposite Barkers Creek Pulpwood Spur, crosses a 35 m parallel wooden bridge east of Barkers Creek, and ties into Barkers Creek's north siding. Stage your MoW train on West Dillsboro Siding or Barkers Creek Siding to build off the mainline.",
                Cost = 750
            },
            new StageDef
            {
                MilestoneId = "swdm-stage6",
                FeatureId = "swdm-stage6",
                TrackGroupId = "jamesplotts/swdm/stage6",
                PrerequisiteId = "swdm-stage5",
                Title = "Dual Mainline 6: Barkers Creek to Wilmot",
                Description = "Survey and construct the river-valley dual-mainline section from Barkers Creek Passing Siding west past Wilmot Station and Sley Mica & Schist to Wilmot Siding (~2.70 miles). Runs along the south side completely clear of the Tuckasegee River and Wilmot industries, with a backing crossover east of Wilmot for Sley Mica & Schist. Stage your MoW train on Barkers Creek Siding or Wilmot Siding to build off the mainline.",
                Cost = 750
            },
            new StageDef
            {
                MilestoneId = "swdm-stage7",
                FeatureId = "swdm-stage7",
                TrackGroupId = "jamesplotts/swdm/stage7",
                PrerequisiteId = "swdm-stage6",
                Title = "Dual Mainline 7: Wilmot to East Whittier",
                Description = "Survey and construct the final dual-mainline section from Wilmot Passing Siding west to the East Whittier Yard / Interchange east approach (~1.49 miles). Runs along the south side completely clear of the Tuckasegee River and East Whittier north yard leads, tying straight into the East Whittier Yard approach while keeping a crossover at Wilmot West. Stage your MoW train on Wilmot Passing Siding or East Whittier Yard to finish the full Sylva-to-East Whittier double track.",
                Cost = 500
            }
        };

        // Two regional signal DeliveryMilestones matching the base game's CTC modules
        // (sig-tv-sy = Thomas Valley to Sylva, sctc = Whittier to Bryson).
        public static readonly SignalMilestoneDef[] SignalMilestones =
        {
            new SignalMilestoneDef
            {
                MilestoneId = "swdm-sig-tv-sy",
                FeatureId = SigFeatureTvSy,
                PrerequisiteIds = new[] { "swdm-stage6", "sig-tv-sy" },
                Title = "Dual Mainline Signals: Sylva to Wilmot",
                Description = "Install ABS/CTC semaphore signals and block occupancy detection along the new second mainline track from Sylva West through Dillsboro, Cowee, and Barkers Creek to Wilmot (Stages 2–6: 8 blocks, 16 signals). Deliver 4 boxcars of Signal Parts to Wilmot Signal Staging.",
                Cost = 4500,
                SignalPartsCarCount = 4,
                IndustryComponentId = "wilmot-sig-staging.swdm-tv-sy",
            },
            new SignalMilestoneDef
            {
                MilestoneId = "swdm-sig-tv-wh",
                FeatureId = SigFeatureTvWh,
                PrerequisiteIds = new[] { "swdm-stage7", "sctc" },
                Title = "Dual Mainline Signals: Wilmot to East Whittier",
                Description = "Install ABS/CTC semaphore signals and block occupancy detection along the new second mainline track from Wilmot West to East Whittier Interchange (Stage 7: 2 blocks, 4 signals). Deliver 2 boxcars of Signal Parts to Wilmot Signal Staging.",
                Cost = 2000,
                SignalPartsCarCount = 2,
                IndustryComponentId = "wilmot-sig-staging.swdm-tv-wh",
            },
        };

        public static string SignalGateName(string featureId) => "SWDM_SignalGate_" + featureId;

        public static bool IsSignalFeatureActive(string featureId)
        {
            if (string.IsNullOrEmpty(featureId))
            {
                return true;
            }
            MapFeatureManager mgr = MapFeatureManager.Shared;
            if (mgr == null)
            {
                return false;
            }
            Transform gate = mgr.transform.Find(SignalGateName(featureId));
            return gate != null && gate.gameObject.activeInHierarchy;
        }
    }

    [HarmonyPatch(typeof(MapFeatureManager), "Awake")]
    internal static class MapFeatureManagerAwakePatch
    {
        private static void Prefix(MapFeatureManager __instance)
        {
            if (__instance == null)
            {
                return;
            }

            var existing = new HashSet<string>(
                __instance.GetComponentsInChildren<MapFeature>(true)
                    .Where(f => f != null && !string.IsNullOrEmpty(f.identifier))
                    .Select(f => f.identifier));

            foreach (StageDef stage in StageCatalog.Stages)
            {
                if (existing.Contains(stage.FeatureId))
                {
                    continue;
                }

                var go = new GameObject("SWDM_Feature_" + stage.FeatureId);
                go.transform.SetParent(__instance.transform, false);

                var feature = go.AddComponent<MapFeature>();
                feature.identifier = stage.FeatureId;
                feature.displayName = stage.Title;
                feature.description = stage.Description;
                feature.defaultEnableInSandbox = true;
                feature.prerequisites = Array.Empty<MapFeature>();
                feature.trackGroupsEnableOnUnlock = new[] { stage.TrackGroupId };
                feature.trackGroupsAvailableOnUnlock = new[] { stage.TrackGroupId };
                feature.gameObjectsEnableOnUnlock = Array.Empty<GameObject>();
                feature.mapObjectsEnableOnUnlock = Array.Empty<string>();
                feature.areaIdsEnableOnUnlock = Array.Empty<string>();
                feature.excludeIndustryIds = Array.Empty<string>();
                feature.includeIndustryIds = Array.Empty<string>();
                feature.includeIndustryComponentIds = Array.Empty<string>();

                existing.Add(stage.FeatureId);
                ModEntry.Log?.Info($"Registered MapFeature '{stage.FeatureId}' for track group '{stage.TrackGroupId}' (sandbox=true).");
            }

            foreach (SignalMilestoneDef sig in StageCatalog.SignalMilestones)
            {
                if (existing.Contains(sig.FeatureId))
                {
                    continue;
                }

                // Inactive gate GameObject toggled by MapFeatureManager when the signal milestone
                // is unlocked (or in Sandbox). CTCMapFeatureTarget fires Track2Signals.SyncAll() live.
                var gateGo = new GameObject(StageCatalog.SignalGateName(sig.FeatureId));
                gateGo.SetActive(false);
                gateGo.transform.SetParent(__instance.transform, false);
                gateGo.AddComponent<CTCMapFeatureTarget>();

                var go = new GameObject("SWDM_Feature_" + sig.FeatureId);
                go.transform.SetParent(__instance.transform, false);

                var feature = go.AddComponent<MapFeature>();
                feature.identifier = sig.FeatureId;
                feature.displayName = sig.Title;
                feature.description = sig.Description;
                feature.defaultEnableInSandbox = true;
                feature.prerequisites = Array.Empty<MapFeature>();
                feature.trackGroupsEnableOnUnlock = Array.Empty<string>();
                feature.trackGroupsAvailableOnUnlock = Array.Empty<string>();
                feature.gameObjectsEnableOnUnlock = new[] { gateGo };
                feature.mapObjectsEnableOnUnlock = Array.Empty<string>();
                feature.areaIdsEnableOnUnlock = Array.Empty<string>();
                feature.excludeIndustryIds = Array.Empty<string>();
                feature.includeIndustryIds = Array.Empty<string>();
                feature.includeIndustryComponentIds = Array.Empty<string>();

                existing.Add(sig.FeatureId);
                ModEntry.Log?.Info($"Registered signal MapFeature '{sig.FeatureId}' (sandbox=true).");
            }
        }
    }

    [HarmonyPatch(typeof(Progression), nameof(Progression.Configure))]
    internal static class ProgressionConfigurePatch
    {
        private static readonly FieldInfo FieldIdentifier = AccessTools.Field(typeof(Milestone), "identifier");
        private static readonly FieldInfo FieldTitle = AccessTools.Field(typeof(Milestone), "title");
        private static readonly FieldInfo FieldDescription = AccessTools.Field(typeof(Milestone), "description");
        private static readonly FieldInfo FieldCost = AccessTools.Field(typeof(Milestone), "cost");
        private static readonly FieldInfo FieldPrerequisites = AccessTools.Field(typeof(Milestone), "prerequisites");
        private static readonly FieldInfo FieldDeliveries = AccessTools.Field(typeof(DeliveryMilestone), "deliveries");
        private static readonly FieldInfo FieldIndustryComponentId = AccessTools.Field(typeof(DeliveryMilestone), "industryComponentId");

        private static void Prefix(Progression __instance)
        {
            if (__instance == null)
            {
                return;
            }

            var manager = __instance.mapFeatureManager ?? MapFeatureManager.Shared;
            if (manager == null)
            {
                ModEntry.Log?.Warning("MapFeatureManager not found when configuring Progression; skipping dual-mainline milestones.");
                return;
            }

            var featuresById = manager.GetComponentsInChildren<MapFeature>(true)
                .Where(f => f != null && !string.IsNullOrEmpty(f.identifier))
                .GroupBy(f => f.identifier)
                .ToDictionary(g => g.Key, g => g.First());

            var milestonesById = __instance.GetComponentsInChildren<Milestone>(true)
                .Where(m => m != null && !string.IsNullOrEmpty(m.Identifier))
                .GroupBy(m => m.Identifier)
                .ToDictionary(g => g.Key, g => g.First());

            foreach (StageDef stage in StageCatalog.Stages)
            {
                if (milestonesById.ContainsKey(stage.MilestoneId))
                {
                    continue;
                }

                if (!featuresById.TryGetValue(stage.FeatureId, out var feature))
                {
                    ModEntry.Log?.Warning($"MapFeature '{stage.FeatureId}' missing; skipping milestone '{stage.MilestoneId}'.");
                    continue;
                }

                var prereqs = new List<Milestone>();
                if (!string.IsNullOrEmpty(stage.PrerequisiteId))
                {
                    if (milestonesById.TryGetValue(stage.PrerequisiteId, out var prereq))
                    {
                        prereqs.Add(prereq);
                    }
                    else
                    {
                        ModEntry.Log?.Warning($"Prerequisite milestone '{stage.PrerequisiteId}' not found for '{stage.MilestoneId}'.");
                    }
                }

                var go = new GameObject("SWDM_Milestone_" + stage.MilestoneId);
                go.transform.SetParent(__instance.transform, false);

                var ms = go.AddComponent<TrackConstructionMilestone>();
                FieldIdentifier.SetValue(ms, stage.MilestoneId);
                FieldTitle.SetValue(ms, stage.Title);
                FieldDescription.SetValue(ms, stage.Description);
                FieldCost.SetValue(ms, stage.Cost);
                FieldPrerequisites.SetValue(ms, prereqs);

                ms.constructTrackGroups = new List<string> { stage.TrackGroupId };
                ms.enableFeaturesOnStart = new List<MapFeature> { feature };
                ms.enableFeaturesOnComplete = new List<MapFeature>();
                ms.disableFeaturesOnComplete = new List<MapFeature>();

                milestonesById[stage.MilestoneId] = ms;
                ModEntry.Log?.Info($"Registered TrackConstructionMilestone '{stage.MilestoneId}' (cost=${stage.Cost}, prereq='{stage.PrerequisiteId}').");
            }

            foreach (SignalMilestoneDef sig in StageCatalog.SignalMilestones)
            {
                if (milestonesById.ContainsKey(sig.MilestoneId))
                {
                    continue;
                }

                if (!featuresById.TryGetValue(sig.FeatureId, out var feature))
                {
                    ModEntry.Log?.Warning($"MapFeature '{sig.FeatureId}' missing; skipping signal milestone '{sig.MilestoneId}'.");
                    continue;
                }

                var prereqs = new List<Milestone>();
                foreach (string pid in sig.PrerequisiteIds)
                {
                    if (milestonesById.TryGetValue(pid, out var prereq))
                    {
                        prereqs.Add(prereq);
                    }
                    else
                    {
                        ModEntry.Log?.Warning($"Prerequisite milestone '{pid}' not found for signal milestone '{sig.MilestoneId}'.");
                    }
                }

                var go = new GameObject("SWDM_Milestone_" + sig.MilestoneId);
                go.transform.SetParent(__instance.transform, false);

                var ms = go.AddComponent<DeliveryMilestone>();
                FieldIdentifier.SetValue(ms, sig.MilestoneId);
                FieldTitle.SetValue(ms, sig.Title);
                FieldDescription.SetValue(ms, sig.Description);
                FieldCost.SetValue(ms, sig.Cost);
                FieldPrerequisites.SetValue(ms, prereqs);

                var deliveries = new[]
                {
                    new DeliveryMilestone.Delivery
                    {
                        carTypeFilter = new CarTypeFilter("XM*"),
                        count = sig.SignalPartsCarCount,
                        loadId = "rr/signal-parts",
                        direction = DeliveryMilestone.Delivery.Direction.LoadToIndustry,
                    }
                };
                FieldDeliveries.SetValue(ms, deliveries);
                FieldIndustryComponentId.SetValue(ms, sig.IndustryComponentId);

                ms.enableFeaturesOnStart = new List<MapFeature>();
                ms.enableFeaturesOnComplete = new List<MapFeature> { feature };
                ms.disableFeaturesOnComplete = new List<MapFeature>();

                milestonesById[sig.MilestoneId] = ms;
                ModEntry.Log?.Info($"Registered signal DeliveryMilestone '{sig.MilestoneId}' (cost=${sig.Cost}, {sig.SignalPartsCarCount}x rr/signal-parts -> '{sig.IndustryComponentId}', prereqs=[{string.Join(", ", sig.PrerequisiteIds)}]).");
            }
        }
    }
}
