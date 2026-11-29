# ARC Raiders terrain/environment case study

This document extends the Helldivers 2 terrain research with a second reference: **ARC Raiders**. The two games solve different problems, so this is not a recommendation to turn Galactic Force into a PvPvE extraction shooter. The useful lessons are spatial and systemic: stable geography, decision density, sound as information, rotating mission state, and extraction as a route-choice problem.

## Research snapshot

- Reference game: **ARC Raiders**
- Live-service snapshot: approximately late 2026
- Launch date: October 30, 2025
- Relevant launch maps: Dam Battlegrounds, Buried City, Spaceport, Blue Gate
- Later maps/updates include Stella Montis, Riven Tides, and Pendola Pass
- Important caveat: many search results are low-quality SEO guides. Load-bearing claims should be checked against official Embark material, patch notes, firsthand developer interviews, or reproducible community testing.

---

# 1. Core thesis

ARC Raiders feels tense because it combines:

```text
stable, learnable geography
+ unstable tactical information
+ noise-driven environmental/social consequences
+ shrinking extraction options
```

The environment is not merely scenery. It is a system for controlling:

- what players can see;
- what players can hear;
- who knows a player is present;
- how committed a player is to a route;
- how expensive retreat becomes;
- which exits remain viable.

The best short formulation is:

> ARC Raiders treats terrain as an information, exposure, and commitment economy.

---

# 2. Production model: procedural-assisted authorship, not procedural raid maps

The most important correction is:

> ARC Raiders does **not** appear to generate new terrain, cities, or major POI topology per raid.

Its production model is closer to:

```text
real-world terrain/scans
→ hand-directed gameplay reshaping
→ heavy offline automation
→ fixed authored map
→ rotating systemic states inside that map
```

## Confirmed production patterns

- real-world LiDAR/topographic data;
- satellite or aerial color and material masks;
- photogrammetry scan libraries;
- Houdini automation for terrain conversion, scan cleanup, mesh reduction, UVs, baking, texture packing, LODs, scattering, building shells, cables, damage, and overgrowth;
- USD/Houdini/Perforce-style pipeline concepts for non-destructive layered production;
- artist-authored blockouts, landmarks, major buildings, interiors, and final composition;
- fixed baked output shipped as persistent named maps.

## Correct distinction

| Claim | Verdict |
|---|---|
| Procedural generation as an authoring accelerator | Supported |
| Runtime procedural generation of raid topology | Not supported by public evidence |
| Persistent handcrafted/procedural-assisted extraction arenas | Supported |
| Fully handmade with no automation | False |
| THE FINALS-style large-scale environmental destruction | False for ARC Raiders |

The key production lesson is:

> Automate repetitive conversion and set dressing, not creative judgment.

Embark could assemble plausible scenery quickly, but Dam Battlegrounds still reportedly required roughly six months of playtesting and iteration to play well. The expensive part was not visual assembly; it was layout, spawn logic, traversal, sightlines, enemy placement, looting flow, extraction geometry, and behavioral testing.

---

# 3. Map catalog and spatial identities

ARC Raiders uses a small set of persistent maps that occupy different points on a spectrum of density, verticality, exposure, indoor/outdoor ratio, and extraction risk.

| Map | Approximate spatial identity | Gameplay consequence |
|---|---|---|
| Dam Battlegrounds | vertical swamp/industrial/nature hybrid; approachable first map | mixed interiors/exteriors, strong height separation, readable beginner structure |
| Buried City | dense sand-buried urban rooftop/interior maze | short/mid sightlines, ambushes, roof/street/interior/underground ambiguity |
| Spaceport | wide-open industrial plain with towers and tunnels | long sightlines, exposure, ring movement, deliberate ingress decisions |
| Blue Gate | open mountain valley over buried megastructure | alternation between exposed observation and claustrophobic interior uncertainty |
| Stella Montis | compact multi-level interior; little or no sky | high encounter density, vertical sound/camera ambiguity, corridor PvP |
| Riven Tides | exposed shoreline joining resort ruins and industrial dockyard | strong thematic contrast, open coastal exposure, PvE/flying-enemy emphasis |
| Pendola Pass | frozen mountain frontier and fallen colossal machine | weather as raid timer, alpine exposure, interior dungeon contrast |

The deeper pattern is not visual variety alone. Each map tests a radical spatial constraint:

- Stella Montis: **no sky**;
- Spaceport: **exposure and scale**;
- Buried City: **layered urban ambiguity**;
- Blue Gate: **peaceful surface over oppressive infrastructure**;
- Pendola Pass: **weather as a survival timer**.

A terrain type should therefore have a central experiential idea, not only a visual theme.

---

# 4. Environmental gameplay: information, exposure, commitment

## 4.1 Compression and release

Strong ARC Raiders spaces repeatedly alternate:

```text
open/exposed ↔ enclosed/occluded
long sightlines ↔ audio-driven close quarters
fast rotation ↔ committed chokepoint
vertical information ↔ limited escape
safety from one threat ↔ vulnerability to another
```

The transition itself is often the most important tactical space:

- doorway;
- tunnel exit;
- stairwell;
- roof access;
- window;
- ladder;
- zipline endpoint;
- extraction threshold.

For Galactic Force, this is more useful than simply copying map scale or visual density.

## 4.2 Hard cover versus concealment

ARC Raiders separates protection types functionally:

- architecture, rock, walls, industrial objects, and elevation are reliable hard cover;
- foliage and smoke are concealment, not equivalent protection;
- concealment depth matters: positions at the edge of foliage/smoke are easier to detect than positions deeper inside.

This directly supports the proposed Galactic Force vegetation model:

```text
cosmetic foliage ≠ projectile cover ≠ soft concealment
```

The rules should be explicit rather than implied by mesh density.

## 4.3 Third-person camera as terrain mechanics

ARC Raiders is designed around third person. Cover therefore provides both protection and information because a player can inspect angles without fully exposing the character.

Important consequences:

- cover grants information advantage;
- defenders often benefit first because attackers must move through space;
- sightlines, dead ends, and approach angles become more important;
- attackers need smoke, flanks, vertical routes, utility, or multiple entrances to break stalemates.

For Galactic Force, cover validation should therefore ask not only:

```text
Does this object block a shot?
```

but also:

```text
Who can observe whom from behind this object before committing?
```

## 4.4 Verticality

Height provides:

- scanning and route information;
- overwatch;
- stronger sightline control;
- protection from some ground threats.

But vertical power must carry costs:

- silhouette exposure;
- fall damage;
- stamina/time cost;
- predictable ladder/zipline endpoints;
- limited descent routes;
- difficulty disengaging under pressure.

The transferable rule is:

> Mobility should change route cost, not delete route cost.

---

# 5. Sound as radar and cost

ARC Raiders uses sound as a two-sided information economy.

## Sound gives players information

- machine type and behavioral state;
- distance and direction;
- distant fights;
- nearby movement;
- extraction activation;
- environmental alarms;
- surface and elevation cues.

## Sound also exposes players

- sprinting;
- vaulting;
- looting;
- breaching;
- firing;
- activating extraction;
- disturbing birds or alarms;
- moving across resonant surfaces.

The resulting loop is:

```text
listen to understand the world
act carefully to avoid revealing yourself
make noise to solve immediate problems
accept that noise may create the next problem
```

## Production warning

Naturalistic audio simulation is not automatically good tactical readability. Important combat cues need priority even in worst-case conditions:

- footsteps;
- ziplines/traversal;
- revival/interaction;
- extraction activation;
- nearby sprinting;
- vertical movement.

If rain, machinery, and spectacle mask these cues completely, immersion can undermine fairness.

---

# 6. Loot/hot-zone geography

ARC Raiders uses high-value regions as collision engines. The reward is visible, but the cost is layered:

- stronger enemy presence;
- exposed approaches;
- noisy interactions;
- player convergence;
- longer extraction routes;
- fewer exits as time passes.

Loot is also semantically placed:

- industrial areas imply mechanical parts;
- medical spaces imply medical supplies;
- offices imply electronics/documents;
- homes imply domestic materials;
- military/security areas imply weapons.

This creates **economic geography**: players do not merely memorize that a place has good loot; they learn what kind of need a place solves.

## Dynamic value inside stable geography

Fixed high-value zones eventually become solved routes. Embark's later response was not to regenerate terrain but to shift loot-value intensity inside stable thematic geography.

The model is:

```text
thematic type remains readable
exact value intensity rotates
routes remain informed but not fully solved
```

That is one of the most important live-design lessons for Galactic Force.

---

# 7. Extraction topology

ARC Raiders does not primarily use a shrinking circular safe zone. It uses a **time-decaying extraction graph**.

```text
early raid: many exits and many route-home plans
mid raid: some exits close; rotations become longer
late raid: few exits remain; convergence and interception risk rises
```

## Public versus quiet extraction

Public extraction:

- free or low direct cost;
- loud;
- visible;
- slow enough to create commitment;
- likely to attract attention.

Quiet extraction:

- resource- or key-gated;
- quicker or less conspicuous;
- often in lower-traffic locations;
- converts economic resources into information control.

The important design trade is:

```text
public exit: pay with exposure
quiet exit: pay with resources
```

## Extraction as emotional equation

A useful approximation is:

```text
accumulated value
÷ remaining time
× exposure
× distance to shrinking exits
```

This makes extraction the system that gives meaning to noise, greed, route choice, time management, and restraint.

## Counterplay requirement

Extraction pressure should create a fight, not an execution. Good extraction zones need:

- multiple approach angles;
- some concealment without total line-of-sight blockage;
- lateral or vertical escape routes;
- protection against instant unavoidable deletion;
- enough space/time for the victim to make a decision.

Even if literal camping is rare, opportunistic convergence will feel like camping when the victim loses everything. Counterplay is therefore essential.

---

# 8. Stable geography plus dynamic mission state

ARC Raiders' strongest structural model is:

```text
persistent spatial skeleton
+ dynamic state inside it
```

The stable layer includes:

- major terrain;
- landmarks;
- districts/POIs;
- roads/tunnels;
- extraction infrastructure;
- core route logic.

The dynamic layer includes:

- time of day;
- weather;
- major/minor map conditions;
- loot-value intensity;
- enemy composition/placement;
- extraction availability;
- gated regions;
- special events.

This preserves spatial mastery while preventing total route calcification.

---

# 9. Environmental conditions as systems

The best ARC Raiders conditions alter decisions rather than merely changing lighting.

## Electromagnetic Storm

- lightning is telegraphed;
- it can damage/stun players;
- it can destroy or disable machines;
- players can potentially weaponize it.

This is strong because it is cross-ecology bilateral and exploitable.

## Hurricane

Reported/official effects include changes to:

- movement direction and stamina;
- throwables;
- smoke/gas behavior;
- shields;
- visibility;
- audio.

This is strong because it changes equipment value and route decisions, not only visibility.

## Cold Snap

- outdoor exposure creates a survival clock;
- interiors become temporary shelter resources;
- frozen water becomes a traversal route with risk;
- visibility and movement change.

This is strong because it re-values architecture and terrain.

The general rule, shared with the Helldivers research:

> Weather should be a rule system with counterplay, not merely a lighting preset.

---

# 10. What not to copy

Do not copy ARC Raiders' weaknesses blindly.

## Information parity problems

- darkness can depend on display/hardware/settings;
- foliage density can vary with graphics quality;
- flashlight visibility can feel more punishing to the user than helpful;
- vertical/occluded audio can be inconsistent;
- shadows plus third-person camera can produce unreadable ambushes.

The warning is:

> Visibility and audio are balance variables, not presentation polish.

If concealment matters mechanically, it must be consistent across clients and quality presets.

## Route calcification

Persistent geography creates mastery, but static patrols and fixed best loot routes eventually become predictable.

## Extraction funneling

Shrinking exits are powerful, but if the remaining exit is geometrically hopeless or lacks counterplay, pressure becomes frustration.

## PvPvE-specific assumptions

Galactic Force should not copy:

- player-versus-player extraction predation;
- permanent inventory loss as the central fear;
- the 30-minute raid economy;
- social uncertainty as the core threat model.

Galactic Force is a co-op PvE operation game. The transferable lessons are spatial, informational, and systemic — not the exact extraction-shooter economy.

---

# 11. Helldivers 2 versus ARC Raiders

| Dimension | Helldivers 2 | ARC Raiders |
|---|---|---|
| Terrain model | semi-procedural mission arenas | persistent handcrafted extraction arenas |
| Replay variability | mission layout, objectives, faction pressure | weather, loot/enemy state, player behavior, extraction availability |
| Player mastery | systems and mission types | long-term spatial mastery of named places |
| Extraction | terminal objective/holdout | continuous economic routing problem |
| Environmental role | biome/hazard combat modifier | information/exposure/commitment system |
| Production lesson | rules-driven semi-procedural assembly | procedural-assisted handcrafted authorship |
| Core question | What battlefield was assembled this time? | I know this place — what happened here during this raid? |

The games are complementary rather than interchangeable.

---

# 12. Implications for Galactic Force

## 12.1 Create semi-stable geography

Purely regenerated terrain prevents deep spatial mastery. Galactic Force should consider persistent or semi-persistent macro-regions whose state changes across operations.

Possible structure:

```text
stable/semi-stable macro-region
+ changing enemy occupation
+ changing objective sites
+ changing extraction availability
+ changing weather/conditions
+ changing support interference
+ changing faction overlays
```

## 12.2 Rotate mission state, not only terrain

Terrain variety should not depend entirely on regeneration. A strong Veyra-7 model can reuse stable terrain while changing:

- occupation strength;
- patrol composition;
- objective value;
- extraction routes;
- weather lifecycle;
- access to subregions;
- support interference zones.

## 12.3 Build decision density, not prop density

A room or jungle patch is dense only if it changes a decision:

- enter or bypass?
- concealed slow route or exposed fast route?
- loud breach or quiet detour?
- roof/high ground or covered low route?
- wait, fight, sneak, or withdraw?

Visual richness without route/information/threat implications is decorative filler.

## 12.4 Make extraction a branching route problem

Instead of one generic extraction pad, consider:

- multiple possible extraction sites;
- loud/free versus quiet/costly extraction;
- exits becoming compromised or unavailable;
- biome-specific extraction infrastructure;
- extraction zones with multiple entrances and escape routes.

For co-op PvE, loss does not need to mimic extraction-shooter inventory loss. The pressure can come from mission rewards, casualties, time, objectives, reinforcement scarcity, or narrative consequences.

## 12.5 Use stable landmarks and dynamic local states

Players should orient by silhouettes and named spaces. Dynamic mission state should alter what those spaces mean without making the world unlearnable.

## 12.6 Treat sound as gameplay information

Distinct state-based audio should exist for:

- enemy types;
- support weapons;
- extraction activation;
- weather events;
- heavy movement;
- wildlife/ambient alarms;
- machinery and structures.

Player noise should also matter where stealth or enemy reaction is relevant.

## 12.7 Preserve vertical cost

High ground should remain powerful but committal. Descent, exposure, traversal time, and predictable endpoints are valid costs.

## 12.8 Test worst-case readability

Environmental mechanics must be tested under the least favorable realistic conditions:

- night;
- storm;
- fog;
- dense vegetation;
- low graphics quality;
- mobile/small display;
- heavy combat noise.

If a mechanic only works in ideal readability, it is not finished.

---

# 13. Combined Helldivers/ARC Raiders target model

The strongest synthesis for Galactic Force is:

```text
GeoGen / semi-stable macro terrain
+ authoritative BiomeDefinition
+ Battlefield-style tactical validation
+ formal mission-site TacticalStamps
+ stable landmarks and route skeletons
+ dynamic mission conditions
+ dynamic weather events
+ faction occupation overlays
+ rotating objective/value/enemy states
+ branching extraction topology
+ mechanically meaningful concealment/traversal/audio
```

## What Helldivers contributes most

- biome/environment as systemic combat participant;
- tactical stamps inside generated terrain;
- validation-driven generation;
- bilateral/exploitable hazards;
- support denial as spatial geometry.

## What ARC Raiders contributes most

- persistent or semi-persistent geography creates mastery;
- dynamic state keeps fixed spaces fresh;
- extraction can be a route graph rather than a single pad;
- sound is both information and cost;
- decision density matters more than prop density;
- cover and verticality must be evaluated as information systems.

---

# 14. Final principle

The central ARC Raiders lesson is:

> Do not treat terrain variety as something that must come from regeneration. Treat terrain as a persistent strategic object whose mission state changes.

For Galactic Force, this does not replace the Helldivers-derived stamp/biome plan. It extends it. The goal is neither pure procedural novelty nor purely static maps. The goal is a coherent battlefield that is stable enough to learn, dynamic enough to revisit, and systemic enough to shape decisions.
