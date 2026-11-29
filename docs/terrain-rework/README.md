# Terrain Rework Case Study

Research synthesis for the future Galactic Force terrain/biome rework.

This folder collects the Helldivers 2 terrain case study, the ARC Raiders extraction-environment case study, the audit of Galactic Force's existing terrain systems, and the recommended target architecture. It is intended as a design reference, not as a commitment to copy either reference game's content or implementation details.

## Research snapshot

- Primary systemic-biome reference: **Helldivers 2**
- Primary stable-geography/extraction-spatial reference: **ARC Raiders**
- Research snapshot: late 2026 live-service state
- Galactic Force audit target: `game-mirror/playtest1_current`

## Documents

1. [Helldivers biome catalog](01-helldivers-biome-catalog.md) — complete biome taxonomy, archetypes, variants, overlays, megastructures, and naming caveats.

2. [Environmental gameplay](02-environmental-gameplay.md) — weather, traversal, hazards, stealth/perception, support interaction, extraction pressure, readability, and player-fatigue lessons.

3. [Generation and production model](03-generation-and-production.md) — semi-procedural generation, tactical stamps, biome archetype/variation strategy, validation, composition, and production principles.

4. [Galactic Force terrain audit](04-galactic-force-terrain-audit.md) — current terrain-generation architecture, active/inactive systems, biome implementation, strengths, fragmentation, and gaps.

5. [Recommended terrain rework plan](05-rework-plan.md) — proposed architecture, schemas, implementation phases, validation gates, biome identities, extraction implications, and immediate milestones.

6. [Source index](06-sources.md) — official, firsthand-developer, community, and technical sources used for the case studies.

7. [ARC Raiders terrain/environment case study](07-arc-raiders-case-study.md) — stable-geography design, procedural-assisted authorship, information/exposure/commitment terrain, sound, dynamic mission state, and extraction topology.

8. [Geogen foundations](08-geogen-foundations.md) — causal geomorphology, climate-weighted biomes, gameplay suitability fields, Roblox generation constraints, first vertical-slice recommendation, and the implemented runtime-geography validation checkpoint.

## Executive conclusion

Helldivers 2 shows that terrain works best as a layered gameplay system:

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

ARC Raiders adds a complementary lesson: terrain variety does not have to come primarily from regeneration. Persistent or semi-persistent geography can remain fresh when its mission state changes:

```text
stable/semi-stable spatial skeleton
+ rotating weather and mission conditions
+ changing enemy/faction occupation
+ shifting objective/value intensity
+ changing extraction availability
+ terrain-coupled sound and visibility rules
```

The central lesson is **not** “make more biome skins” or “make bigger maps.” It is:

> Make terrain participate in movement, visibility, stealth, combat, support access, extraction risk, spatial mastery, and squad decision-making.

For Galactic Force, the right next step is not simply another biome. The right next step is a coherent terrain architecture in which:

- biome definitions drive terrain, vegetation, weather, lighting, hazards, and validation;
- mission sites become formal tactical stamps;
- battlefield validation is active in the canonical generation path;
- environmental conditions are independent of biome identity;
- weather is dynamic and mechanically meaningful;
- stable landmarks and route skeletons support spatial learning;
- mission/extraction state changes inside that geography;
- jungle becomes the first fully systemic biome proof.

## Highest-value design principles

1. **Procedural means rules, not randomness.** Generation should encode design intent as constraints.
2. **Use semi-procedural assembly where useful.** Generated terrain supplies variety; authored/parameterized tactical stamps supply reliable combat quality.
3. **Use procedural tools mainly as authoring accelerators.** Automate repetitive placement/conversion, not creative judgment.
4. **Separate biome from condition.** A biome is what the world is made of; a condition is what the world is doing during this mission.
5. **Make hazards bilateral or exploitable.** Pure penalties create resentment; systemic hazards create stories.
6. **Couple visual weather to mechanical weather.** If players cannot see through fog, enemies usually should not either unless the exception is explicit.
7. **Use vegetation as soft cover.** Dense foliage can slow movement while reducing visual detection.
8. **Separate hard cover, concealment, and cosmetic foliage.** Do not let visual density imply inconsistent mechanics.
9. **Keep support denial spatial and partial.** Roofs, canopy, terrain occlusion, and interference zones are more interesting than binary ability removal.
10. **Build decision density, not just prop density.** A space matters if it changes route, stealth, combat, extraction, or resource decisions.
11. **Treat sound as radar and cost.** Sound should inform players while also making meaningful actions audible to the world.
12. **Evaluate cover as information, not only protection.** In third person, cover determines who can observe before committing.
13. **Preserve vertical cost.** Height can provide information and overwatch, but descent, exposure, and predictable endpoints should keep it committal.
14. **Telegraph permanent-loss hazards strongly.** Deep water, lava, bottomless pits, and similar features can destroy progression or equipment.
15. **Budget fatigue.** Fog, darkness, movement penalties, and visual noise should create tension without exhausting players.
16. **Protect information parity.** Mechanically relevant visibility, foliage, darkness, and audio must not vary meaningfully across quality presets or hardware.
17. **Design terrain against enemy attack models.** Openness, cover, and visibility are not neutral across melee, ranged, flying, and indirect-fire enemies.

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
- authored tactical stamps and generated or semi-stable wilderness;
- extraction/route state that changes the meaning of the same terrain.

If that framework works once, expanding to Tundra, Arid, and Industrial becomes a scaling problem rather than a redesign problem.
