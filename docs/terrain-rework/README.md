# Terrain Rework Case Study

Research synthesis for the future Galactic Force terrain/biome rework.

This folder collects the Helldivers 2 terrain case study, the audit of Galactic Force's existing terrain systems, and the recommended target architecture. It is intended as a design reference, not as a commitment to copy Helldivers 2 content or implementation details.

## Research snapshot

- Primary reference game: **Helldivers 2**
- Secondary reference under research: **ARC Raiders**
- Research snapshot for the Helldivers material: late 2026 live-service state
- Galactic Force audit target: `game-mirror/playtest1_current`

## Documents

1. [Helldivers biome catalog](01-helldivers-biome-catalog.md)  
   Complete biome taxonomy, archetypes, variants, overlays, megastructures, and naming caveats.

2. [Environmental gameplay](02-environmental-gameplay.md)  
   Weather, traversal, hazards, stealth/perception, support interaction, extraction pressure, readability, and player-fatigue lessons.

3. [Generation and production model](03-generation-and-production.md)  
   Semi-procedural generation, tactical stamps, biome archetype/variation strategy, validation, composition, and production principles.

4. [Galactic Force terrain audit](04-galactic-force-audit.md)  
   Current terrain-generation architecture, active/inactive systems, biome implementation, strengths, fragmentation, and gaps.

5. [Recommended terrain rework plan](05-rework-plan.md)  
   Proposed architecture, schemas, implementation phases, validation gates, biome identities, and immediate milestones.

6. [Source index](06-sources.md)  
   Official, firsthand-developer, community, and technical sources used for the case study.

## Executive conclusion

Helldivers 2 terrain works because it is a layered gameplay system:

```text
base biome
+ terrain topology
+ vegetation and cover
+ traversal surfaces
+ local hazards
+ environmental conditions
+ dynamic weather
+ faction occupation overlays
+ urban/industrial megastructures
+ caves/underground layers
+ authored tactical mission locations
```

The central lesson is **not** “make more biome skins.” It is:

> Make terrain participate in movement, visibility, stealth, combat, support access, extraction risk, and squad decision-making.

For Galactic Force, the right next step is not simply another biome. The right next step is a coherent terrain architecture in which:

- biome definitions drive terrain, vegetation, weather, lighting, hazards, and validation;
- mission sites become formal tactical stamps;
- battlefield validation is active in the canonical generation path;
- environmental conditions are independent of biome identity;
- weather is dynamic and mechanically meaningful;
- jungle becomes the first fully systemic biome proof.

## Highest-value design principles

1. **Procedural means rules, not randomness.** Generation should encode design intent as constraints.
2. **Use semi-procedural assembly.** Generated terrain supplies variety; authored/parameterized tactical stamps supply reliable combat quality.
3. **Separate biome from condition.** A biome is what the world is made of; a condition is what the world is doing during this mission.
4. **Make hazards bilateral or exploitable.** Pure penalties create resentment; systemic hazards create stories.
5. **Couple visual weather to mechanical weather.** If players cannot see through fog, enemies usually should not either unless the exception is explicit.
6. **Use vegetation as soft cover.** Dense foliage can slow movement while reducing visual detection.
7. **Keep support denial spatial and partial.** Roofs, canopy, terrain occlusion, and interference zones are more interesting than binary ability removal.
8. **Telegraph permanent-loss hazards strongly.** Deep water, lava, bottomless pits, and similar features can destroy progression or equipment.
9. **Budget fatigue.** Fog, darkness, movement penalties, and visual noise should create tension without exhausting players.
10. **Design terrain against enemy attack models.** Openness, cover, and visibility are not neutral across melee, ranged, flying, and indirect-fire enemies.

## Immediate recommended milestone

Before adding a new biome:

> Make Jungle the first fully systemic Galactic Force biome.

That means Jungle should demonstrate clear interactions among:

- dense foliage and concealment;
- undergrowth and movement;
- canopy and support abilities;
- rain/fog and enemy perception;
- local hazards and traversal;
- terrain topology and objective placement;
- authored tactical stamps and generated wilderness.

If that framework works once, expanding to Tundra, Arid, and Industrial becomes a scaling problem rather than a redesign problem.
