# Source index

This document collects the principal sources used for the Helldivers 2 terrain case study. Sources are grouped by reliability.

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

# 6. Roblox implementation references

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

# 7. Use guidance

When implementing the rework:

1. Use official/firsthand sources for architectural lessons.
2. Use community sources to understand player experience and discover mechanics.
3. Do not copy exact community-reported numeric values without local verification.
4. Treat reverse engineering as hypothesis-generating evidence.
5. Prefer explicit, testable Galactic Force rules over approximate imitation of opaque HD2 behavior.
