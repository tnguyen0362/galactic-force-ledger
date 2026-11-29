# Source index

This document collects the principal sources used for the Helldivers 2 and ARC Raiders terrain/environment case studies. Sources are grouped by reliability.

## Reliability categories

- **Official** — Arrowhead, PlayStation, Xbox, Steam patch notes, official job posts.
- **Firsthand developer** — public portfolios or talks by developers describing their own work.
- **Community reference** — wiki.gg, community guides, player testing.
- **Technical/community analysis** — reverse engineering, Digital Foundry, data mining, speedrunning documentation.
- **Inference** — synthesis drawn from multiple sources but not directly confirmed.

Use official/firsthand sources for production decisions. Use community sources for leads and gameplay observations, but verify exact numeric values before copying them.

---

# 1. Helldivers biome and environmental references

## Community biome taxonomy

- Helldivers Wiki — Biomes  
  https://helldivers.wiki.gg/wiki/Biomes

- Helldivers Wiki — Environmental Conditions  
  https://helldivers.wiki.gg/wiki/Environmental_Conditions

- Helldivers Wiki — Environmental Hazards  
  https://helldivers.wiki.gg/wiki/Environmental_Hazards

- Helldivers Wiki — Flora  
  https://helldivers.wiki.gg/wiki/Flora

These are the most useful consolidated taxonomy references, but biome names are largely community-normalized labels rather than official display names.

## Individual biome pages referenced

- Desert Dunes — https://helldivers.wiki.gg/wiki/Desert_Dunes
- Desert Cliffs — https://helldivers.wiki.gg/wiki/Desert_Cliffs
- Acidic Badlands — https://helldivers.wiki.gg/wiki/Acidic_Badlands
- Rocky Canyons — https://helldivers.wiki.gg/wiki/Rocky_Canyons
- Moon — https://helldivers.wiki.gg/wiki/Moon
- Volcanic Jungle — https://helldivers.wiki.gg/wiki/Volcanic_Jungle
- Deadlands — https://helldivers.wiki.gg/wiki/Deadlands
- Ethereal Jungle — https://helldivers.wiki.gg/wiki/Ethereal_Jungle
- Ionic Jungle — https://helldivers.wiki.gg/wiki/Ionic_Jungle
- Icy Glaciers — https://helldivers.wiki.gg/wiki/Icy_Glaciers
- Boneyard — https://helldivers.wiki.gg/wiki/Boneyard
- Plains — https://helldivers.wiki.gg/wiki/Plains
- Tundra — https://helldivers.wiki.gg/wiki/Tundra
- Scorched Moor — https://helldivers.wiki.gg/wiki/Scorched_Moor
- Ionic Crimson — https://helldivers.wiki.gg/wiki/Ionic_Crimson
- Basic Swamp — https://helldivers.wiki.gg/wiki/Basic_Swamp
- Haunted Swamp — https://helldivers.wiki.gg/wiki/Haunted_Swamp
- Deciduous Forest — https://helldivers.wiki.gg/wiki/Deciduous_Forest
- Autumn Forest — https://helldivers.wiki.gg/wiki/Autumn_Forest
- Desert Oasis — https://helldivers.wiki.gg/wiki/Desert_Oasis
- Hive World — https://helldivers.wiki.gg/wiki/Hive_World
- Magma Desert — https://helldivers.wiki.gg/wiki/Magma_Desert
- Cyberstan Megafactory — https://helldivers.wiki.gg/wiki/Cyberstan_Megafactory
- Void Forest — https://helldivers.wiki.gg/wiki/Void_Forest

---

# 2. Official patch/update evidence

- Patch 01.000.100 — planetary hazards activation and early hazard tuning  
  https://arrowhead.zendesk.com/hc/en-us/articles/12957512274588-PATCH-01-000-100

- Patch 01.000.300 — objective distribution improvements  
  https://arrowhead.zendesk.com/hc/en-us/articles/13807959633564-PATCH-01-000-300

- Patch 01.000.400 — fog fatigue, vegetation concealment, fire tornado behavior, tremor behavior, lighting changes  
  https://arrowhead.zendesk.com/hc/en-us/articles/14444588747676-PATCH-01-000-400

- Escalation of Freedom — Acid Storms, Haunted Swamp, visibility/horror framing  
  https://blog.playstation.com/2024/07/23/helldivers-2s-biggest-update-yet-escalation-of-freedom-drops-august-6/

- Patch 1.001.100 / dynamic heat-cold behavior  
  https://store.steampowered.com/news/app/553850/view/7147864422081646859

- Omens of Tyranny / colonies  
  https://blog.playstation.com/2024/12/12/new-helldivers-2-update-omens-of-tyranny-live-now-features-the-return-of-the-illuminate-faction/

- Heart of Democracy / Super Earth metropolis  
  https://blog.playstation.com/2025/05/20/helldivers-2-heart-of-democracy-update-live-brings-the-fight-to-the-streets-of-super-earth/

- Into the Unjust / Hive Worlds and caves  
  https://blog.playstation.com/2025/08/26/helldivers-2-into-the-unjust-launches-september-2/  
  https://news.xbox.com/en-us/2025/09/02/helldivers-2-into-the-unjust-update/

- Machinery of Oppression / Cyberstan  
  https://blog.playstation.com/2026/02/10/new-helldivers-2-update-out-today/

- Exostorms  
  https://arrowhead.zendesk.com/hc/en-us/articles/26172285942812-Machinery-of-Oppression-6-1-0

- Void deep dive  
  https://blog.playstation.com/2026/08/18/helldivers-2-a-deep-dive-into-the-illuminate-void/

- Expanded Terminid caves and Noxious Terminids  
  https://blog.playstation.com/2026/11/03/helldivers-2-new-poisonous-terminid-types-more-bug-caves-spawn-across-the-galaxy-today/

---

# 3. Firsthand developer and production sources

## Level design

- Simon Sundström — Helldivers 2 level-design portfolio  
  https://www.simonsundstrom.com/helldivers-2

  Key evidence: confined authored levels inserted into procedural generation, blending constraints, maximum diameters, non-circular footprints, enemy navigation testing, night lighting tests, composition, landmarks, fortresses.

- Kevin Miles — Helldivers 2 procedural city/stamp portfolio  
  https://kevmiles.net/helldivers.php

  Key evidence: stamps, zoning rules, Voronoi-like 2D packing, procedural natural-landscape technology adapted to cities, sightline/object-count performance budgets.

- Michiel Werring — Helldivers 2 level/world design  
  https://www.michielwerring.com/helldivers-2.html

  Key evidence: modular kits, rapid graybox prototyping, faction-specific environment design problems, multi-directional attack design.

## Materials/environment art

- Romain Lemaire — Sandy biome materials  
  https://rlemaire.artstation.com/projects/V2VNBb

- Romain Lemaire — Moor biome materials  
  https://rlemaire.artstation.com/projects/8BnGG6

- Romain Lemaire — Primordial biome materials  
  https://rlemaire.artstation.com/projects/y4x5PO

- Romain Lemaire — Swamp biome materials  
  https://rlemaire.artstation.com/projects/GvKGnd

- Romain Lemaire — Arctic biome materials  
  https://rlemaire.artstation.com/projects/gRLVGK

- Romain Lemaire — Colony material modularity  
  https://rlemaire.artstation.com/projects/8BnGXm

- GDC/Adobe biome material talk  
  https://www.gdcvault.com/play/1035421/Adobe-Developer-Summit-Helldivers-2  
  https://video.tv.adobe.com/v/3481920

## Lighting/environment presentation

- Tomas Lidström — lighting/weather/sky work  
  https://drevlin.artstation.com/projects/vbzowD

---

# 4. Community technical analysis

## Operations and Tactics Laboratory

Useful for evidence-aware mechanics research, especially because it distinguishes extracted values from unresolved runtime behavior.

- Sight research  
  https://helldiversotl.com/research/sight

- Foliage research  
  https://helldiversotl.com/research/foliage

- Hearing research  
  https://helldiversotl.com/research/hearing

- Stealth research  
  https://helldiversotl.com/research/stealth

## Reverse-engineered generation pipeline

- Helldivers 2 map-generation pipeline analysis  
  https://zushinzackery2-ship-it.github.io/blog/posts/42-helldivers2-map-generation-pipeline/

- Network synchronization analysis  
  https://zushinzackery2-ship-it.github.io/blog/posts/43-helldivers2-network-synchronization/

Treat these as unconfirmed community reverse engineering. They are useful architectural evidence but should not be treated as official implementation documentation.

## Speedrunning/community map-seed analysis

- Blitz Divers — map seeds  
  https://wiki.blitzdivers.org/strategy/map-seeds

Useful for player-observed structure: handmade locations tiled into mission zones, orientation changes, natural terrain between locations, POIs filling leftover space.

## Digital Foundry technical analysis

- Helldivers 2 technical/visual analysis  
  https://www.digitalfoundry.net/articles/digitalfoundry-2024-helldivers-2-delivers-a-solid-smooth-experience-on-both-ps5-and-pc

Useful for volumetrics, lighting, atmosphere, vegetation density, and performance observations.

---

# 5. Player-response and mission-feel references

- Malevelon Creek / community mythology  
  https://www.windowscentral.com/gaming/helldivers-2s-fan-favorite-malevelon-creek-planet-has-fallen-but-a-counter-offensive-is-already-underway

- Hellmire player hatred/fire tornadoes  
  https://kotaku.com/helldivers-2-hellmire-firestorms-community-hate-1851430119

- Fog/readability complaints  
  https://www.dexerto.com/helldivers/helldivers-2-fog-seeing-impossible-automatons-environments-2615301/

These are useful for emotional/pacing analysis, not exact mechanics.

---

# 6. ARC Raiders references

These sources support the ARC Raiders case study. As with Helldivers, official and firsthand-developer material should guide production decisions; community material is useful for player perception and implementation details but should be verified before copying exact values.

## Official Embark material

- Everything you need to know about ARC Raiders — https://arcraiders.com/news/everything-you-need-to-know

- Refining Risk and Reward — https://arcraiders.com/news/risk-and-reward-blog

- Soundscapes of ARC Raiders — https://arcraiders.com/news/soundscapes-blog

- Map-condition tracker — https://arcraiders.com/map-conditions

- New Map Conditions — https://arcraiders.com/news/new-map-conditions

- Surviving the Hurricane — https://arcraiders.com/news/surviving-the-hurricane-map-condition

- December/Cold Snap announcement — https://arcraiders.com/news/whats-coming-in-the-december-update

- Cold Snap developer tips — https://arcraiders.com/news/winter-condition-dev-top-tips

- Evolution of ARC Raiders documentary hub — https://arcraiders.com/news/evolution-of-arc-raiders-documentary

- EP1 — Finding ARC Raiders — https://www.youtube.com/watch?v=tdorU3sjt_0

- EP2 — The Life of a Raider — https://www.youtube.com/watch?v=ST_fD5NL_pg

- S2 EP3 — Building New Maps — https://www.youtube.com/watch?v=s9WvQf4y7Yk

- Building ARC Machines — https://www.youtube.com/watch?v=DRlhpzc7ImA

- Creating Frozen Trail / Pendola Pass reference — https://www.youtube.com/watch?v=ki6rkrTSGm4

## Official technology and production references

- Epic/Unreal developer interview — https://www.unrealengine.com/developer-interviews/embark-studios-build-the-award-winning-arc-raiders-with-unreal-engine

- NVIDIA launch technology article — https://www.nvidia.com/en-us/geforce/news/arc-raiders-dlss-4-multi-frame-generation-out-now/

- Early Embark UE4 exploration post — https://medium.com/embarkstudios/an-update-from-embark-5f7a58ff1551

- Photogrammetry at Embark, part 1 — https://medium.com/embarkstudios/photogrammetry-at-embark-part-1-88142f2e036e

- Working with photogrammetry in practice — https://medium.com/embarkstudios/working-with-photogrammetry-in-practice-1f9dada77606

- From photos to in-game assets — https://medium.com/embarkstudios/from-photos-to-in-game-assets-23c2f5e5d08

- One-click photogrammetry — https://medium.com/embarkstudios/one-click-photogrammetry-17e24f63f4f4

- GDC 2023 landscape talk — https://www.youtube.com/watch?v=CKN3ee2uNDE
  - https://www.gdcvault.com/play/1029010/Creating-Realistic-Landscapes-in-Unreal

- Embark Asset Processor — https://www.sidefx.com/learn/talks/embark-asset-processor/

- Building Creator technical breakdown — https://www.sidefx.com/community/making-the-procedural-buildings-of-the-finals-using-houdini/

- NDC 2026 art-content pipeline report — https://www.4gamer.net/games/609/G060942/20260617013/

## Developer interviews and postmortem-adjacent reporting

- Virgil Watkins Kotaku interview — https://kotaku.com/arc-raiders-embark-extraction-virgil-watkins-interview-2000639879

- Virgil Watkins/Bence Pajor PC Gamer interview — https://www.pcgamer.com/games/third-person-shooter/arc-raiders-full-interview-nobody-whatsoever-thought-wed-have-this-many-players/

- Patrick Söderlund/Owen Mahoney GamesBeat interview — https://gamesbeat.com/inside-arc-raiders-a-candid-interview-with-game-leaders-patrick-soderlund-and-owen-mahoney-while-playing-live/

- The Game Business production/pivot interview — https://www.thegamebusiness.com/p/arc-raiders-the-game-that-dares-to

- Real-world map topography reporting — https://www.pcgamer.com/games/action/huh-arc-raiders-maps-are-heavily-based-on-real-world-locations-spaceport-is-tenerife/

- Third-person camera rationale — https://www.pcgamer.com/games/third-person-shooter/dont-count-on-arc-raiders-ever-getting-a-first-person-mode-once-you-start-being-able-to-put-your-face-right-up-against-an-asset-it-kind-of-falls-apart/

- PvP as tension/spice — https://www.gamesradar.com/games/third-person-shooter/pvp-is-the-reason-arc-raiders-works-love-it-or-hate-it-even-embarks-design-lead-says-it-adds-the-spice/

- Proximity-chat/social design — https://www.pockettactics.com/arc-raiders/interview-proximity-chat

- Stella Montis/map design interview — https://www.pockettactics.com/arc-raiders/stella-montis

## Selected ARC Raiders patch references

- Patch 1.13.0 — https://arcraiders.com/news/patch-notes-1-13-0

- Patch 1.17.0 — https://arcraiders.com/news/shrouded-sky-patch-notes-1-17-0

- Patch 1.22.0 — https://arcraiders.com/news/patch-notes-1-22-0

- Patch 1.29.0 — https://arcraiders.com/news/patch-notes-1-29-0

- Live Update 1.39.0 — https://arcraiders.com/news/live-update-1-39-0

- Live Update 1.42.0 — https://arcraiders.com/news/live-update-1-42-0

- Frozen Trail 2.0 — https://arcraiders.com/news/frozen-trail-2-0-update

- Live Update 2.6.0 — https://arcraiders.com/news/live-update-2-6-0

## Community technical/player-analysis references

- Digital Foundry rendering/performance analysis — https://www.digitalfoundry.net/reviews/arc-raiders-pc-strips-back-ue5-features-for-performance

- PCGamesHardware technical analysis — https://www.pcgameshardware.de/Arc-Raiders-Spiel-73530/Specials/Release-Test-Gameplay-UE5-Raytracing-1484964/2/

- PC Gamer foliage-settings report — https://www.pcgamer.com/games/third-person-shooter/psa-look-out-sweaty-pvpers-arc-raiders-foliage-looks-a-little-different-depending-on-your-graphics-settings/

- Movement/ledge-grab testing — https://www.youtube.com/watch?v=JhL9U1JVsIs

- Cold Snap community timing test — https://screenrant.com/arc-raiders-cold-snap-frostbite-guide/

- ARC Raiders wiki — https://arcraiders.wiki/wiki/ARC_Raiders_Wiki

Use community material for hypotheses and player experience, not exact production constants.

---

# 7. Roblox implementation references

These are relevant if the terrain-rework plan is implemented in Galactic Force.

- Roblox terrain documentation  
  https://create.roblox.com/docs/parts/terrain

- Roblox Terrain API  
  https://create.roblox.com/docs/reference/engine/classes/Terrain

- Roblox PathfindingService  
  https://create.roblox.com/docs/characters/pathfinding

- Roblox environment/lighting documentation  
  https://create.roblox.com/docs/environment

- Roblox post-processing effects  
  https://create.roblox.com/docs/environment/post-processing-effects

- Roblox streaming documentation  
  https://create.roblox.com/docs/en-us/workspace/streaming.md

- Roblox performance optimization  
  https://create.roblox.com/docs/performance-optimization/improve

---

# 8. Use guidance

When implementing the rework:

1. Use official/firsthand sources for architectural lessons.
2. Use community sources to understand player experience and discover mechanics.
3. Do not copy exact community-reported numeric values without local verification.
4. Treat reverse engineering as hypothesis-generating evidence.
5. Prefer explicit, testable Galactic Force rules over approximate imitation of opaque HD2 behavior.

## Geogen foundation additions

- Procedural Generation of Landscapes with Water Bodies Using Artificial Drainage Basins — drainage-first landscape generation and heightmap pipeline: https://cgvr.cs.uni-bremen.de/papers/cgi22/TR.pdf
- Large-scale Terrain Authoring through Interactive Erosion Simulation — uplift/stream-power erosion and hydrologically consistent authoring: https://dl.acm.org/doi/full/10.1145/3592787
- Terrain generation using procedural models based on hydrology — river-first construction trees and watershed composition: https://dl.acm.org/doi/10.1145/2461912.2461996
- Realtime Procedural Terrain Generation — erosion performance and game-suitability connectivity/buildability metrics: https://web.mit.edu/cesium/Public/terrain.pdf
- Physically-based analytical erosion for fast terrain generation — analytical stream-power erosion and terrain aging: https://doi.org/10.1111/cgf.15033
- Red Blob Games, Terrain from noise — elevation/moisture biome construction: https://www.redblobgames.com/maps/terrain-from-noise/
- Roblox Creator Hub, Instance streaming and performance design: https://create.roblox.com/docs/en-us/workspace/streaming.md and https://create.roblox.com/docs/performance-optimization/design

