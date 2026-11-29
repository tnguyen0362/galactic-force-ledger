# Helldivers 2 biome catalog

This document catalogs the terrain/biome taxonomy used as the main reference for the terrain-rework case study.

## Evidence and naming caveats

Helldivers 2 is a live-service game. Planet availability, conditions, and even biome assignments can change over time.

Most biome names are **community-standard labels**, not official player-facing names. The wiki explicitly notes that internal names exist but are not descriptive enough, so community nicknames are used. Examples of internal-style identifiers include `sandy_base`, `primordial_blue`, and `deciduous_fall`.

By contrast, the names of **Environmental Conditions** such as Intense Heat, Ion Storms, and Thick Fog are official in-game/UI terminology.

The count below is therefore a defensible taxonomy, not an official count.

## Count summary

A useful current interpretation is:

- **20 ordinary recurring planetary biomes**
- **2 Void-event biome variants**
- **6 special/unique biome entries**
- **28 total community-cataloged entries**

Older sources disagree because they may:

- count Tien Kwan's “Frozen Moon” separately rather than as a Boneyard variant;
- omit newer forest/oasis/city/cave content;
- count Cyberstan as fully independent even though it is technically a heavily modified Boneyard implementation;
- treat event-only content as normal rotation content;
- use older community names.

## Core archetype families

The main natural archetypes are:

- Sandy
- Primordial
- Arctic
- Moor
- Swamp
- Forest
- Oasis

Special biomes and megastructures sit outside or on top of that normal structure.

---

# 1. Sandy archetype

Sandy biomes are rocky or sandy worlds with little vegetation. Their identity comes from exposure, long sightlines, sudden rock cover, heat/cold swings, and monumental rock formations.

## Desert Dunes

- Internal/community technical label: `sandy_base`
- Older community labels: Sandy Mesa, desert dunes
- Official flavor: “A blazing-hot desert planet, its rocky mesas are the sole interruptions to the endless sea of dunes.”
- Terrain: broad tan dune seas, occasional hills, scattered rocks, dead shrubs, rare misty springs/ponds, distant mesas.
- Typical conditions: Intense Heat during day, Extreme Cold at night, Sandstorms.
- Gameplay identity: long sightlines and exposure interrupted by sudden cover. Dunes and mesas control visibility rather than vegetation.

## Desert Cliffs

- Internal/community technical label: `sandy_spiky`
- Older community label: Quake Desert
- Official flavor: “A desert planet prone to unpredictable and dangerous sand twisters.”
- Terrain: orange/tan rocky desert, hills, cliffs, massive rock partitions, occasional basins.
- Typical conditions: Intense Heat and Tremors.
- Gameplay identity: strong vertical occlusion, broken routes, chokepoints, and seismic disruption.

## Acidic Badlands

- Internal/community technical label: `sandy_acid`
- Older community label: Acidic Desert
- Official flavor: “Dense, toxic fumes from deep within the planet's crust seep out of cracks in the earth and coat the ground in a sickly haze.”
- Terrain: cracked rocky/sandy ground, yellow-green haze, huge rock formations, acid flowers, patches of grass.
- Typical conditions: Acid Storms.
- Gameplay identity: hostile atmosphere, reduced visibility, armor-pressure windows, chemically contaminated mood.

## Rocky Canyons

- Internal/community technical label: `sandy_mineral`
- Older community label: Copper Desert
- Official flavor: “This arid, rocky biome covering this world has driven the evolution of exceptionally efficient water usage in its various organisms.”
- Terrain: copper/red rocky hills, sandy basins, mega rock formations taller than buildings.
- Typical conditions: Tremors.
- Gameplay identity: natural maze of hard cover, occluded lanes, difficult navigation, very dark nights on some planets.

## Moon

- Internal/community technical label: `sandy_moon`
- Older community label: Barren Moon
- Official flavor: “A rocky, lonely moon with extremely valuable mineral deposits underneath the surface.”
- Terrain: gray regolith-like dunes, craters, scattered rocks, sparse vegetation, little/no cloud cover, visible space even during day.
- Typical conditions: Extreme Cold and Meteor Storms.
- Gameplay identity: stark readability, sparse cover, precision sightlines, random lethal overhead hazards.

---

# 2. Primordial archetype

Primordial biomes are alien jungle worlds. They use dense vegetation, water, alien color logic, hazardous plants, and oppressive atmosphere.

## Volcanic Jungle

- Internal/community technical label: `primordial_base`
- Older community label: Sparse Jungle
- Official flavor: “Abundant with life, this wet planet is covered in deep oceans, thick forests, and tall grasses.”
- Terrain: lush green jungle, oceans/lakes/beaches, tall grasses, rock formations, distant volcanoes.
- Typical conditions: Rainstorms and Volcanic Activity.
- Hazards: spike plants, lava pits, slowing ferns, deep water.
- Gameplay identity: dense close-range combat mixed with environmental area denial.

Important distinction: Volcanic Jungle is wet jungle with volcanic hazards; **Magma Desert** is the true lava world.

## Deadlands

- Internal/community technical label: `primordial_dead`
- Older community label: Ashland
- Official flavor: “The lifeless grey of this planet is interrupted only by the violet flowers that grow from strange, parasitic outcroppings.”
- Terrain: ash-gray jungle, drooping gray trees, purple flowers, clearings, water, fog.
- Typical conditions: Thick Fog.
- Hazards: spike plants, lava pits, slowing vegetation, hidden damaged hellbombs reported by community documentation.
- Gameplay identity: low-information scavenging, mournful/dead atmosphere, visibility ambiguity.

## Ethereal Jungle

- Internal/community technical label: `primordial_purple`
- Official flavor: “This world teems with ethereal, boundless, and peculiar plant life that spreads silent and uninterrupted across its entire surface.”
- Terrain: pink/crimson alien foliage, odd grasses, teal water, floating motes, surreal skies.
- Typical conditions: none.
- Hazards: broad primordial hazard set.
- Gameplay identity: alien beauty and contrast; physically dangerous but atmospherically calmer.

## Ionic Jungle

- Internal/community technical label: `primordial_blue`
- Older community label: Shadowed Jungle
- Official flavor: “The strange subversion of photosynthesis that sustains the oddly-hued flora that flourishes on this planet remains an intriguing mystery to Super Earth's greatest exo-biologists.”
- Terrain: blue vegetation, dim/twilit atmosphere, firefly-like motes, water and dense jungle.
- Typical conditions: Ion Storms.
- Gameplay identity: compressed visibility, support interruption, paranoia. Malevelon Creek is the iconic example.

## Supercolony — special/historical

- Internal/community technical label: `primordial_bug`
- Planet: Meridia only
- Status: historical; Meridia was destroyed/collapsed into the Meridian Black Hole.
- Terrain: Volcanic Jungle overwritten by Terminid biomass, organic hills/spires, yellow pools/rivers.
- Gameplay identity: environmental storytelling where the faction has effectively become the planet.

---

# 3. Arctic archetype

## Icy Glaciers

- Internal/community technical label: `arctic_glacier_base`
- Older labels: Glacial Fjords, Arctic
- Official flavor: “Submerged in eternal winter, this world's frosty peaks glimmer in the light of its too-distant star.”
- Terrain: snowfields, glacial mountains, frozen seas, icicles, slippery ice, ravines, some liquid water.
- Typical conditions: Blizzards and Extreme Cold.
- Gameplay identity: movement friction, slippery traversal, deep snow, compressed visibility during storms.

## Boneyard

- Internal/community technical label: `arctic_glacier_coldrocky`
- Older label: Frozen Boneyard
- Official flavor: “Ice and moss-covered rock can be found across most of the surface of this planet.”
- Terrain: jagged frozen rock, thin snow, lakes/seas, giant bones/ribcages, sparse shrubs.
- Typical conditions: Extreme Cold.
- Gameplay identity: frozen rocky traversal with monumental fossil landmarks.

Important variants:

- **Tien Kwan** is often called Frozen Moon because it adds Meteor Storms and distinct fog, but is best treated as a planet-specific Boneyard variant.
- **Cyberstan** is technically a heavily modified Boneyard implementation despite feeling like a distinct industrial biome.

---

# 4. Moor archetype

Moor biomes are open fields, grasslands, rolling plains, and rocky highlands. They often use smoke mushrooms, mud, cliffs, and water as recurring local features.

## Plains

- Internal/community technical label: `moor_baseplanet`
- Older label: Grassland
- Official flavor: “Rocky outcroppings punctuate fields of tall grass in a planet dominated by misty highland terrain.”
- Terrain: tall grass, rocky outcrops, highlands, coastal cliffs, beaches/lakes.
- Typical conditions: Rainstorms.
- Gameplay identity: readable medium/long-range combat with intermittent rock cover and weather compression.

## Tundra

- Internal/community technical label: `moor_tundra`
- Official flavor: “A perennially chilly climate has allowed short, colorful shrubs to flourish across this planet's surface.”
- Terrain: orange grass, colorful shrubs, pine trees, rocky highlands, beaches/lakes, aurora nights.
- Typical conditions: none.
- Gameplay identity: colder open-world variant without constant environmental punishment.

## Scorched Moor

- Internal/community technical label: `moor_arid`
- Older label: Scorched Wasteland
- Official flavor: “Scorching temperatures, high winds, and low precipitation cause a near-constant cycle of fires to sweep this planet, punctuated by short bursts of lush rebirth between infernos.”
- Terrain: scorched grass, dead trees, harsh rocky hills, little water.
- Typical conditions: Fire Tornados; Intense Heat while fire tornado storms are active.
- Gameplay identity: apocalyptic moving hazards, heat pressure, spectacle. Hellmire is the iconic example.

## Ionic Crimson

- Internal/community technical label: `moor_red`
- Older label: Ionized Grassland
- Official flavor: “A crimson algae has propagated wildly across this entire planet, coating its rocky hills with a constant red that masks the spilt blood of the heroes who defend it from tyranny.”
- Terrain: red grassland/rocky hills, pale rocks, water, cliffs.
- Typical conditions: Ion Storms.
- Gameplay identity: strong color identity plus strategic support disruption.

---

# 5. Swamp archetype

Swamps are wet, dense, oppressive environments with large trees, saturated ground, deep water, and support-obstructing canopies.

## Basic Swamp

- Internal/community technical label: `swamp_base`
- Official flavor: “Tall, gnarled trees flourish across the surface of this forested world. Sunlight filters past dangling vines, to the saturated undergrowth below.”
- Terrain: giant gnarled trees/roots, saturated ground, tall grass, stagnant water, rivers/lakes.
- Typical conditions: Rainstorms.
- Hazards: volcano plants, deep water, slowing vegetation, huge tree/root barriers.
- Gameplay identity: constrained movement, close-range uncertainty, aerial-support interference.

## Haunted Swamp

- Internal/community technical label: `swamp_haunted`
- Older label: Foggy Swamp
- Official flavor: “Squelching mud, twisting roots; the odor of rot and anarchy. A teeming, endless morass.”
- Terrain: structurally swamp-like but blackened/desaturated, darker, fog-heavy.
- Typical conditions: Thick Fog.
- Gameplay identity: horror-coded low-visibility swamp. Atmosphere itself is a difficulty amplifier.

---

# 6. Forest archetype

Forest biomes are generally calmer, more Earth-like woodlands. They provide contrast against harsher worlds.

## Deciduous Forest

- Internal/community technical label: `deciduous_base`
- Terrain: green grass, broadleaf thickets, shallow rivers/ponds, rocky hills, Earth-like presentation.
- Typical conditions: none.
- Gameplay identity: readable baseline forest combat.

## Autumn Forest / Forest (Fall)

- Internal/community technical label: `deciduous_fall`
- Official patch term: Forest (Fall)
- Terrain: autumn-colored foliage, falling leaves, shallow water, rocky hills.
- Typical conditions: none.
- Gameplay identity: familiar topology with strong seasonal variation.

## Crimson Forest — Void-event variant

- Internal/community technical label: `deciduous_crimson`
- Documented on UVP Alpha inside the Void.
- Terrain: forest/lakes/mountains under altered Void lighting; full visual documentation is sparse.
- Status: event/limited content rather than ordinary recurring rotation.
- Note: its crimson appearance is plausible but partly inferred from community naming and metadata.

---

# 7. Oasis archetype

## Desert Oasis

- Internal/community technical label: `oasis_base`
- Terrain: warm dunes, palm-like trees, grass patches, ferns, shallow water, ponds/rivers/lakes.
- Typical conditions: Intense Heat.
- Hazards: slowing ferns; occasional hidden deep-water pits.
- Gameplay identity: hybrid contrast between open hot desert and vegetated water-rich pockets.

## Bleak Oasis — Void-event variant

- Internal/community technical label: `oasis_bleak`
- Terrain: grayscale/desaturated oasis, drooping palms, stale gray water, eclipsed-sun sky.
- Typical conditions: none.
- Status: Void-event content.
- Gameplay identity: hostile/desolate reinterpretation of oasis contrast.

---

# 8. Special and unique biomes

## Super Earth Metropolis

- Unique to Super Earth.
- Terrain: Earthlike urban sprawl, skyscrapers, roads, parks, playgrounds, oak-like vegetation, heavy light pollution.
- Typical conditions: Rainstorms.
- Gameplay identity: close-quarters urban fighting, blocked support lines, civilians/SEAF presence, defense-versus-occupation visual states.

## Hive World

- Internal/community technical label: `bug_hiveworld`
- Terrain: Terminid-transformed surface, yellow sand, bones, organic spires, sickly water, giant cave networks.
- Gameplay identity: support scarcity, close-range horror, darkness, underground navigation.
- Associated modifiers: Gloom Source can reduce reinforcements, slow Eagle rearm, and reduce ammo recovered from pickups.

## Magma Desert

- Internal/community technical label: `magma_base`
- Terrain: true volcanic world with basalt, lava rivers/lakes/seas, geysers, ash atmosphere, ravines.
- Typical conditions: Intense Heat.
- Gameplay identity: hard environmental area denial and severe traversal constraints.

## Cyberstan Megafactory

- Technically a heavily customized Boneyard implementation rather than a separate internal base biome.
- Terrain: frozen rocky world overwritten by brutalist Automaton factory cities, walls, pipes, statues, industrial interiors, pollution.
- Typical conditions: Extreme Cold.
- Gameplay identity: industrial siege, gated chokepoints, factory interiors, lava/acid/tar hazards.

## Void Forest / Void Source Forest

- Internal/community technical label: `rift_active`
- Terrain: former swamp/forest transformed by Void corruption, twisted parasitic growths, strange flora, abnormal lighting.
- Status: event/narrative content.
- Gameplay identity: orientation disruption, alienation, unique objective structures.

---

# 9. Important non-biome terrain layers

These systems are often mistaken for independent biomes. They are better understood as overlays or megastructures.

## Colonies

- Super Earth settlements occupying portions of otherwise normal biome maps.
- Grid streets, buildings, walls, alleys, supplies, vehicles.
- Inherit host-biome weather/conditions.
- Change combat scale from open wilderness to close/mid-range urban fighting.

## Metropolises / MegaCities

- Can cover most or all of a mission area.
- Skyscrapers, roads, parks, city blocks.
- Affect aerial/orbital support lines and navigation.
- Still inherit aspects of the host planet palette/weather when not Super Earth itself.

## Automaton Megafactories

- Industrial regions inserted into or dominating host terrain.
- Walls, gates, culverts, breaches, brutalist interiors.
- Change access, sightlines, support use, and faction fantasy.

## Terminid caves

- Initially a Hive World feature; later expanded across many non-Arctic biomes.
- Randomly generated tunnels, darkness, destructible walls, bottomless pits, water, organic bridges.
- Cave roofs block most support; holes in roofs become tactical support windows.
- Best understood as a cross-biome underground layer.

## The Gloom

- Terminid spore/narrative overlay rather than a base biome.
- Can alter visual atmosphere and impose logistics/extraction penalties.

## Exostorms

- Illuminate-created escalating storm anomaly.
- Modifies or replaces ordinary weather behavior.
- Can be reduced by destroying Exospires.

## The Void

- Narrative/spacetime anomaly consuming systems.
- Mutates existing biomes and creates event-specific variants.
- Not a homogeneous base terrain template.

---

# 10. Design lessons from the catalog

## Small archetype set, large perceived variety

HD2 does not create dozens of unrelated terrain generators. It uses archetypes plus controlled variation:

```text
Sandy
 ├─ dunes
 ├─ cliffs/spiky rock
 ├─ acidic
 ├─ mineral/copper
 └─ moon/craters

Primordial
 ├─ green jungle
 ├─ dead/ash jungle
 ├─ ethereal/purple jungle
 └─ ionic/blue jungle
```

Variation comes from materials, color grading, vegetation, weather, lighting, sky, hazards, and local feature generators.

## Every strong biome has a distinct combat question

Examples:

- Desert Dunes: where do I find cover?
- Moon: can I use sparse crater cover intelligently?
- Swamp: can air support reach us?
- Ionic Jungle: can we rely on support during ion storms?
- Icy Glaciers: can we move effectively through snow and ice?
- Acidic Badlands: can we exploit the armor-reduction window without dying to it?
- Hive World: how do we fight without reliable surface support?

## Overlays multiply variety

Colonies, megafactories, caves, infestation, Gloom, and narrative mutations can transform a familiar base biome without requiring a wholly new terrain generator.

## Special terrain should stay special

Hive Worlds, Super Earth Metropolis, Cyberstan, Void Forest, and Supercolony are memorable partly because they are not ordinary rotation content. Exotic terrain loses impact if everything is exotic.
