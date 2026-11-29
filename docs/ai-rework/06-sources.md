# Source index

This document collects the principal sources used for the special-forces, tactical game-AI, optimization, and local-audit synthesis.

## Reliability categories

- **Primary official doctrine** — current or stable military publications used only for high-level design abstraction.
- **Primary game-AI source** — official paper, talk, documentation, postmortem, or developer commentary.
- **Authoritative technical reference** — official engine/API documentation.
- **Secondary expert analysis** — expert synthesis of primary material or reverse engineering.
- **Community/reverse engineering** — useful but should not be copied numerically without verification.
- **Internal evidence** — Galactic Force code and local documentation.

Use primary sources for architectural principles. Treat community reverse engineering as directional rather than authoritative.

---

# 1. Special-forces and small-unit doctrine

## Primary official doctrine

- ATP 3-21.8, *Infantry Rifle Platoon and Squad*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN44065-ATP_3-21.8-001-WEB-3.pdf
  **Primary official doctrine.** Core reference for squad organization, formations, movement techniques, security, patrols, contact, consolidation, and battle drills.

- MCRP 3-10A.4, *Marine Rifle Squad*
  https://www.marines.mil/Portals/1/Publications/MCRP%203-10A.4.pdf
  **Primary official doctrine.** Cross-service corroboration for flexible formations, base-team control, fire discipline, communications, and movement.

- ADP 6-0, *Mission Command*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN47032-ADP_6-0-000-WEB-1.pdf
  **Primary official doctrine.** Commander intent, mission orders, disciplined initiative, shared understanding, and risk acceptance.

- TC 3-21.76, *Ranger Handbook*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN45113-TC_3-21.76-000-WEB-2.pdf
  **Primary official publication.** Elite light-infantry patrolling, leadership, casualty accountability, and assumption of command.

- FM 3-05, *Army Special Operations*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN44116-FM_3-05-000-WEB-1.pdf
  **Primary official doctrine.** SOF characteristics, small decentralized teams, lower signatures, regional expertise, adaptability, and Ranger Regiment context.

- FM 3-18, *Special Forces*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN47259-FM_3-18-000-WEB-1.pdf
  **Primary official doctrine.** Green Beret/SF small-team autonomy, judgment, cultural intelligence, and adaptability.

- JP 3-05, *Special Operations*
  https://www.govinfo.gov/content/pkg/GOVPUB-D5-PURL-gpo30133/pdf/GOVPUB-D5-PURL-gpo30133.pdf
  **Primary official doctrine, older edition.** Stable joint-level concepts for small units, specialized skills, detailed intelligence, and distributed operations.

- USSOCOM — SOF Truths
  https://www.socom.mil/socpac/Pages/SOF-Truths.aspx
  **Primary institutional reference.** Humans over hardware, quality over quantity, SOF cannot be mass produced, non-SOF support matters.

- ATP 3-21.90/MCTP 3-01D, *Tactical Employment of Mortars*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN19389-ATP_3-21.90-000-WEB-1.pdf
  **Primary official doctrine, indirect-fire context.** Useful for suppression concepts and temporary effect duration.

- TC 3-20.31-040, *Direct Fire Kill Chain*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN44092-TC_3-20.31-040-000-WEB-1.pdf
  **Primary official training circular.** Observation process, rapid scan, slow scan, detailed search, and collective scanning.

- ATP 3-06/MCTP 12-10B, *Urban Operations*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN44053-ATP_3-06-001-WEB-3.pdf
  **Primary official doctrine.** Urban complexity, precision, noncombatant considerations, and three-dimensional terrain.

- ATP 3-06.11, *Brigade Combat Team Urban Operations*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN42031-ATP_3-06.11-000-WEB-2.pdf
  **Primary official doctrine.** Urban operations detail; use only at high abstraction.

- ATP 3-90.15, *Site Exploitation*
  https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN43798-ATP_3-90.15-001-WEB-3.pdf
  **Primary official doctrine.** Search/exploitation as information collection rather than random looting.

## Casualty-response references

- CALL 17-13, *Tactical Combat Casualty Care Handbook, Version 5*
  https://api.army.mil/e2/c/downloads/2023/01/19/31e03488/17-13-tactical-casualty-combat-care-handbook-v5-may-17-distro-a.pdf
  **High-confidence broad framework, not necessarily current medical protocol.** Used only for phased casualty-response abstraction.

- Military Review — *Lessons Learned by the 75th Ranger Regiment during Twenty Years of Tactical Combat Casualty Care*
  https://www.armyupress.army.mil/Journals/Military-Review/English-Edition-Archives/March-April-2024/Lessons-Learned/
  **Official professional journal, context-specific.** Command ownership, training integration, casualty-response discipline.

## Research and professional interpretation

- National Research Council — *Improving the Decision Making Abilities of Small Unit Leaders*
  https://www.nationalacademies.org/publications/13188
  **Research synthesis, medium-high confidence.** Small-unit decision-making under uncertainty, communications friction, distributed operations.

- Military Review — *Preventing the Collapse, Fighting Friction after First Contact*
  https://www.armyupress.army.mil/Journals/Military-Review/English-Edition-Archives/March-April-2020/Schoellhorn-Preventing-Collapse/
  **Professional observation, medium confidence.** Realistic friction in reporting, planning, and communications.

- Military Review — *Transforming Unit Training with the Science of Learning*
  https://www.armyupress.army.mil/Portals/7/military-review/Archives/English/MilitaryReview_20161231_art016.pdf
  **Professional observation, medium confidence.** Corrective against idealized perfect execution.

- Center for Junior Officers interview with COL Saslav
  https://juniorofficer.army.mil/dont-forget-the-tactical-and-technical-building-the-tools-to-succeed-as-a-junior-officer/
  **Firsthand interview, medium confidence.** Battle drills create time for leaders to decide/manage transitions.

- U.S. Army — *Alpha Soldiers train to shoot, communicate*
  https://www.army.mil/article/32608/alpha_soldiers_train_to_shoot_communicate
  **Official news interview, medium confidence.** Texture on implicit communication during live-fire training.

- PBS Frontline — ODA 595 interviews
  https://www.pbs.org/wgbh/frontline/wgbh/pages/frontline/shows/campaign/interviews/595.html
  **Firsthand historical account, medium confidence.** Cross-training and small-team autonomy texture.

---

# 2. Tactical game-AI case-study sources

## Halo

- Chris Butcher and Jaime Griesemer — *The Illusion of Intelligence: The Integration of AI and Level Design in Halo*, GDC 2002
  **Primary game-AI source.** Hidden-state principle, playtest evidence, AI/level-design integration.

- Damian Isla — *Handling Complexity in the Halo 2 AI*, GDC 2005
  https://www.gamedeveloper.com/programming/gdc-2005-proceeding-handling-complexity-in-the-i-halo-2-i-ai
  **Primary game-AI source.** Behavior trees, complexity management, transparency.

- Damian Isla — *Building a Better Battle: Halo 3 AI Objectives*, GDC 2008
  https://aarmstrong.org/files/gdc2008/Building%20a%20Better%20Battle%20HALO%203%20AI%20Objectives.pdf
  **Primary game-AI source.** Encounter tasks, priorities, squad allocation.

- Microsoft Halo 3 modding documentation — difficulty parameters
  **Official technical reference.** Behavioral difficulty tuning.

## F.E.A.R.

- Jeff Orkin — *Three States and a Plan: The AI of F.E.A.R.*, GDC 2006
  **Primary game-AI source.** GOAP, squad behaviors, simple behaviors producing complex-looking outcomes.

- Jeff Orkin — *Agent Architecture Considerations for Real-Time Planning in Games*
  https://cs.uky.edu/~sgware/reading/papers/orkin2005agent.pdf
  **Primary game-AI source.** Sensors, working memory, distributed processing, blackboards.

- Jeff Orkin — *Combat Dialogue in F.E.A.R.: The Illusion of Communication*
  http://www.gameaipro.com/GameAIPro2/GameAIPro2_Chapter02_Combat_Dialogue_in_FEAR_The_Illusion_of_Communication.pdf
  **Primary game-AI source.** Dialogue as perceived coordination and causal narrative.

## Killzone

- Michiel van der Leeuw — *The PS3's SPUs in the Real World — Killzone 2 Case Study*
  **Primary game-AI/engine source.** Waypoint/cover data and practical platform constraints.

- Straatman/Champandard — Killzone bots material
  **Primary/secondary game-AI material.** Threat prediction, tactical positioning, hierarchical AI.

- *Hierarchical AI for Multiplayer Bots in Killzone 3*, Game AI Pro
  **Primary game-AI source.** Strategy/squad/individual layering.

## The Last of Us

- Max Dyckhoff et al. — *Human Enemy AI in The Last of Us*, Game AI Pro 2
  **Primary game-AI source.** Combat Coordinator, investigator caps, posts, cover validation, search behavior.

## Alien: Isolation

- Andy Bray nucl.ai material and Tommy Thompson analyses
  **Secondary expert analysis of primary material.** Two-brain architecture, sensory fairness, difficulty tuning, director/alien split.

- Jaroslav Švelch — *Should the Monster Play Fair?*
  **Peer-reviewed reception analysis.** Experiential versus simulationist fairness.

## Half-Life 2

- Valve developer commentary for Half-Life 2 episodes
  **Primary developer commentary.** Unscripted AI depends on spaces that permit good choices; assault/slot systems.

## ARMA 3

- Bohemia Interactive Community Wiki — suppression, combat modes, morale, behavior
  **Official technical/design reference.** Suppression rules, combat posture, morale/fleeing.

## Other tactical references

- Michael Booth — *The AI Systems of Left 4 Dead* and *Replayable Cooperative Game Design*
  **Primary game-AI source.** Intensity model, pacing, build-up/peak/relax.

- Dmitriy Iassenev interview — *Inside the AI of S.T.A.L.K.E.R.*
  **Primary interview.** Online/offline A-Life, simulation LOD.

- Konami Metal Gear Solid manuals and reverse-engineering references
  **Mixed official/community evidence.** Alert/evasion/caution state communication.

---

# 3. Architecture and optimization sources

## Game AI Pro and architecture references

- *Building Utility Decisions into Your Existing Behavior Tree*
  https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter10_Building_Utility_Decisions_into_Your_Existing_Behavior_Tree.pdf
  **Primary architecture reference.** Utility selectors inside behavior trees.

- Anthony Francis — *Overcoming Pitfalls in Behavior Tree Design*
  https://www.gameaipro.com/GameAIPro3/GameAIPro3_Chapter09_Overcoming_Pitfalls_in_Behavior_Tree_Design.pdf
  **Primary architecture reference.** Behavior-tree design pitfalls and blackboard coupling.

- *Structural Architecture: Common Tricks of the Trade*
  http://www.gameaipro.com/GameAIPro/GameAIPro_Chapter05_Structural_Architecture_Common_Tricks_of_the_Trade.pdf
  **Primary architecture reference.** Blackboards, caching, coordination.

- Miyake et al. — *A Character Decision-Making System for FINAL FANTASY XV*
  http://www.gameaipro.com/GameAIPro3/GameAIPro3_Chapter11_A_Character_Decision-Making_System_for_FINAL_FANTASY_XV_by_Combining_Behavior_Trees_and_State_Machines.pdf
  **Primary architecture reference.** Hybrid behavior-tree/state-machine architecture.

- Tobias Karlsson — *Squad Coordination in Days Gone*
  https://www.gameaipro.com/GameAIProOnlineEdition2021/GameAIProOnlineEdition2021_Chapter12_Squad_Coordination_in_Days_Gone.pdf
  **Primary architecture reference.** Squad-as-entity, roles, confidence, individual overrides.

- Brie Chin-Deyerle — *Thinking Like Players: How Halo Infinite's Bots Make Decisions*
  https://media.gdcvault.com/GDC+2022/Speaker+Slides/ThinkingLikePlayersHowHaloInfinitesBotsMakeDecision_ChinDeyerle_Brie.pdf
  **Primary architecture/design source.** Humanlike constraints, bot decision-making, utility tuning challenges.

- Crytek target-tracks/perception material
  https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter31_Crytek%27s_Target_Tracks_Perception_System.pdf
  **Primary architecture reference.** Centralized perception and LOS reduction.

- CRYENGINE Tactical Point System documentation
  https://www.cryengine.com/docs/static/engines/cryengine-5/categories/23756813/pages/23306474
  **Authoritative technical reference.** Cheap-to-expensive tactical query ordering.

- Matthew Jack — *Tactical Position Selection*
  https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter26_Tactical_Position_Selection.pdf
  **Primary architecture reference.** Tactical position queries and raycast minimization.

- *Asking the Environment Smart Questions*
  https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter33_Asking_the_Environment_Smart_Questions.pdf
  **Primary architecture reference.** Time-sliced environmental queries.

- Holba/Huber — *Open-world Enemy AI in Mafia III*
  https://www.gamedeveloper.com/design/open-world-enemy-ai-in-mafia-iii
  **Primary/secondary production reference.** Cover representation and practical spatial scoring.

- Rabin/Sturtevant — *Pathfinding Architecture Optimizations*
  https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter17_Pathfinding_Architecture_Optimizations.pdf
  **Primary architecture reference.** Hierarchical routing and pathfinding scaling.

- Nathan Sturtevant — *Choosing a Search Space Representation*
  http://www.gameaipro.com/GameAIPro/GameAIPro_Chapter18_Choosing_a_Search_Space_Representation.pdf
  **Primary architecture reference.** Grid/waypoint/navmesh tradeoffs.

- Bob Nystrom — *Spatial Partition*
  https://www.gameprogrammingpatterns.com/spatial-partition.html
  **Authoritative general programming reference.** Spatial partitioning fundamentals.

- Ben Sunshine-Hill — *Phenomenal AI Level-of-Detail Control with the LOD Trader*
  http://www.gameaipro.com/GameAIPro/GameAIPro_Chapter14_Phenomenal_AI_Level-of-Detail_Control_with_the_LOD_Trader.pdf
  **Primary architecture reference.** Attention/significance-based AI LOD concepts.

- Sumeet Jakatdar — *A Reactive AI Architecture for Networked First-Person Shooter Games*
  http://www.gameaipro.com/GameAIPro3/GameAIPro3_Chapter10_A_Reactive_AI_Architecture_for_Networked_First-Person_Shooter_Games.pdf
  **Primary architecture reference.** Server authority, client interpolation, minimal replication.

---

# 4. Roblox and Luau technical references

- Roblox Creator Hub — Improve performance
  https://create.roblox.com/docs/performance-optimization/improve
  **Authoritative technical reference.** Synchronous Luau, high-frequency events, Humanoid cost, client-side animation, memory leaks.

- Roblox Creator Hub — Identify performance issues
  https://create.roblox.com/docs/performance-optimization/identify
  **Authoritative technical reference.** Server heartbeat cap, profiling workflow.

- Roblox Pathfinding documentation
  https://create.roblox.com/docs/characters/pathfinding
  **Authoritative technical reference.** Pathfinding constraints, modifiers, links, visualization.

- Roblox `Path` reference
  https://create.roblox.com/docs/reference/engine/classes/Path
  **Authoritative technical reference.** `ComputeAsync`, yielding behavior, path status/waypoints.

- Roblox raycasting documentation
  https://create.roblox.com/docs/workspace/raycasting
  **Authoritative technical reference.** Raycast API, filtering, synchronous behavior.

- Roblox `RaycastParams` reference
  https://create.roblox.com/docs/reference/engine/datatypes/RaycastParams
  **Authoritative technical reference.** Reusable mutable params.

- Roblox streaming documentation
  https://create.roblox.com/docs/en-us/workspace/streaming.md
  **Authoritative technical reference.** Streaming behavior, bandwidth/memory implications, atomic models.

- Roblox network ownership documentation
  https://create.roblox.com/docs/physics/network-ownership
  **Authoritative technical reference.** Ownership distribution and server-authority implications.

- Roblox remote events documentation
  https://create.roblox.com/docs/scripting/events/remote
  **Authoritative technical reference.** Reliable/unreliable event semantics.

- Roblox Parallel Luau documentation
  https://create.roblox.com/docs/en-us/scripting/multithreading.md
  **Authoritative technical reference.** Actor isolation, serial/parallel constraints.

- Luau performance documentation
  https://luau.org/performance/
  **Authoritative language reference.** Table representation, object shapes, vector values, allocation behavior.

- Roblox native code generation documentation
  https://create.roblox.com/docs/en-us/luau/native-code-gen.md
  **Authoritative technical reference.** NCG applicability and limitations.

- Roblox memory usage documentation
  https://create.roblox.com/docs/en-us/studio/optimization/memory-usage.md
  **Authoritative technical reference.** Memory investigation workflow.

- Roblox ScriptProfiler and network profiling documentation
  https://create.roblox.com/docs/en-us/studio/optimization/scriptprofiler.md
  https://create.roblox.com/docs/en-us/performance-optimization/microprofiler/network.md
  **Authoritative technical reference.** Measurement workflow.

---

# 5. Internal Galactic Force evidence

Primary code references:

- `game-mirror/playtest1_current/ServerScriptService/GF/Services/EnemyService.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCPerception.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCSquads.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCLocomotion.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCNavigation.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/NPCOperations.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/EncounterDirector.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Services/OperationService.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/BastionWalker.luau`
- `game-mirror/playtest1_current/ServerScriptService/GF/Veyr.luau`
- `game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/EnemyAnimClient.luau`
- `game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/VFX.luau`

Relevant internal documents:

- `docs/OPERATION_ARCHITECTURE.md`
- `docs/ENCOUNTER_PROGRAM_AUDIT.md`
- `docs/ENCOUNTER_PROGRAM_MILESTONE.md`
- `docs/MISSION_INTEGRATION_MILESTONE.md`
- `docs/BATTLEFIELD_GENERATION_PROGRAM.md`
- `evidence/v620-runtime-verification-20261124/HELLDIVERS_FEEL_DESIGN.md`
- `evidence/v445-relay-call/EVIDENCE.md`

These internal references are authoritative for current implementation state but must be revalidated after the uncommitted AI pass is committed.

---

# 6. Evidence caveats

1. Doctrine is prescriptive, not a perfect description of battlefield execution.
2. Public SOF material is intentionally broad; do not infer exact classified tactics.
3. Game reverse engineering is useful but not authoritative for exact numeric values.
4. GDC/Game AI Pro techniques are production-proven but project-specific.
5. Roblox constraints dominate implementation feasibility.
6. The local audit reflects the current working tree, including uncommitted AI changes.
