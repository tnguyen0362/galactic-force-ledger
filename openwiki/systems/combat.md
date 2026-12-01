---
type: "Reference"
title: "Combat: hitscan, damage, downing"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-2ac1f2fd2c578495e3b22bab
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/AttackScheduler.luau
  - id: openwiki-source-866c5124ca8b54af577575ab
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/CombatService.luau
  - id: openwiki-source-b5abafeda09dd1ae1eab53e7
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/DownedService.luau
  - id: openwiki-source-15384e804b4af1f7c1062247
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/ProjectileService.luau
  - id: openwiki-source-12b72fbdced9f4e3967bce52
    resource: repo://game-mirror/playtest1_current/ServerScriptService/GF/Services/VitalsService.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Combat: hitscan, damage, downing

Combat is server-authoritative end to end. The client sends an intent (fire, throw, ability), and the server recomputes legality, hit geometry, and every number. The damage model is shield-first, with explicit rules about what does and does not apply to shields.

## The fire path

A shot is accepted only if all of the following hold in `CombatService`:

1. **Rate** — `(60 / rpm) * 0.9 / max(0.5, 1 + fireRateBonus)` since the last accepted shot, so latency slack exists but the weapon's RPM is a ceiling.
2. **State** — not swapping, not mid-reload (a reload that has finished is completed conservatively: transfer bounded by magazine room *and* reserve).
3. **Ammo** — at least one round; the server owns the magazine and reserve.
4. **Finite input** — `origin` and `direction` reject NaN components (a `Vector3` with NaN passes `typeof`).
5. **Origin plausibility** — within `MAX_ORIGIN_OFFSET` (10.5 studs) of the character root.
6. **Facing coherence** — the claimed direction must sit within a 100-degree cone of the character's flat facing.
7. **Muzzle obstruction** — a 2.5-stud ray from the true head position; if world geometry blocks it, the shot cannot be real.

Only then is ammo decremented, the shot id recorded, telemetry emitted, and hearing propagated to hostiles via `EnemyService.hearGunfire` with the weapon's noise range and loudness.

Spread is server-computed (unless `GF_ForceNoSpread` is set for TTK evidence), pellets each get their own ray, and range scaling adjusts falloff start/end. Falloff is linear from `falloffStart` to `falloffEnd`, reaching `falloffMin` at the end:

```
falloff = 1 - clamp((distance - start) / span, 0, 1) * (1 - falloffMin)
damage  = damagePerPellet * falloff * hitMultiplier
```

The hit multiplier is then divided back out inside the damage model, because the shot already includes it.

## Damage: shields absorb raw, health gets the multipliers

`CombatService.damageEnemy(model, amount, attacker, partName, mult, weapon)` is the single damage entry point for actors. Its ordering is deliberate and documented:

1. **Recover raw damage** — `raw = amount / hitMultiplier`, so shields can absorb unpremultiplied damage.
2. **Component damage** — a hit on a named destructible part burns that component's own HP pool *and* still applies to the core exactly once. Component-framework entities route through `ComponentService.resolveComponentDamage`; destruction visibly scorches, droops, and smokes the part and publishes `GF_ComponentDestroyed`.
3. **Weak-point augment** — an extra multiplier applies only to the health portion of weak-point hits, never to raw shield damage.
4. **Armor damage augment** — applies only when the target has an `Armor` attribute.
5. **Shield absorption** — `raw * weapon.shieldMultiplier * (1 + shieldDamage augment)`. If the shield covers it, only shield is lost and the function returns. If it overflows, only the overflow continues.
6. **Health damage** — `overflow * hitMultiplier * weakFactor * armorFactor * (1 + healthDamage augment)`.
7. **Armor penetration** — a weapon's `armorPenetration` (clamped 0–0.9) reduces mitigation: `armorFactor = 1 - (1 - armorFactor) * (1 - pen)`.

Because armor and the hit multiplier apply only to the health portion, a headshot cannot drain double shield, and armor never protects shields. `DamageChecks` asserts exactly these rules at boot (see [[openwiki/engineering/verification.md]]).

On a kill, the model is marked `Dead`, the killer's `kills`/`damageDealt` increment, and weapon mastery accrues for the **killing weapon only** by the enemy archetype's authored amount. A single assist (≥25% of total damage within 15 s) earns half mastery on their damaging weapon. Mastery is stored in `pendingMastery` and settled only if the primary objective completed, so a failed mission cannot bank progression.

## Player vitals

`VitalsService.applyDamage` is the player-side mirror of the above, with additional defensive layers that all run before health:

- **Aboard / not-in-mission** returns 0.
- **Deploy grace** — a short post-touchdown immunity window (`GF_DeployGraceUntil`) after a measured 100→0 shield collapse on arrival.
- **Roll i-frames** — `invulnerableUntil` is set server-side by movement, never claimed by the client.
- **Reflective Barrier** — intercepts the attack and returns half to the attacker, at a single choke point so no attack type bypasses it.
- **Console mitigation** — 50% while a player is actively holding at an objective console, so camping for the buff gains nothing.
- **Dome** — a deployed dome absorbs damage for anyone inside until its health is gone.

Shield absorbs first, then health. Regeneration is driven by one shared heartbeat (no per-player loops): shield returns after `ShieldRegenDelay` at `ShieldRegenRate` (25/s default, scaled by class regen factor), health after `HealthRegenDelay` at `HealthRegenRate` (8/s).

## Downed, revive, redeploy

A player at zero health does not die; they go **down**:

- Walk speed drops to crawl speed, jumping is disabled, collision is turned off, and both a `DownedChanged` remote and a persistent `Downed` character attribute are set (respawns can miss a one-shot event).
- Bleedout is `Constants.Combat.DownedTimeout` (45 s), centralised from `Constants` rather than service-local literals.
- **Revive** requires the reviver within `ReviveRange` (12 studs) and not downed themselves; it is a 3.5 s positional hold that breaks if the reviver moves more than 3 studs from their anchor or the target slides out of range. Success restores 50% health and 50% shield.
- If nobody revives, `reinforceOrFail` consumes one reinforcement ticket. With a ticket, the player redeploys after an 8 s countdown with full HP/shield, refilled ammo and grenades, ability cooldowns preserved, a reinforcement pod at a living squadmate (or the LZ when solo), and 4 s of ForceField protection. Solo players get a 10 s rescue window before that.
- With no tickets left, the player is out of the operation; if the squad empties, the mission fails.

Every transition is traced into `GF_LastDeathTrace` and counted in `GF_*` attributes (`GF_TicketsSpent`, `GF_RedeployExecCount`, `GF_DeathFailCount`) precisely because the death flow crosses half a dozen services and is otherwise invisible in a playtest.

## Launchers are kinematic shells

`ProjectileService` simulates GL and RL rounds as server-owned kinematic shells: position/velocity integrated each step with gravity (`GL22` 95 speed / 65 gravity, `RL09` 150/4), a raycast along each step against terrain, structures, and enemies, and detonation on collision or at lifetime. No physics ownership, which matches the kinematic enemy architecture. Clients receive the ballistic parameters and animate the visual shell along the same math.

## Boss attacks are scheduled, not ad hoc

`AttackScheduler` provides a shared lifecycle for boss and vehicle attacks:

```
Ready → Preparation → Telegraph → Active → Recovery → Cooldown → Ready
```

The rules that matter:

- **Telegraph time never shrinks with aggression.** Survival-critical tells stay honest; aggression compresses cooldowns and recovery only.
- Each attack declares range, telegraph/active/recovery times, cooldown, pressure cost, weight, optional line-of-sight requirement, and a `requiredCapability` gate (a destroyed component can remove an attack).
- Encounter-level pressure is budgeted (`maxPressure`), so special attacks cannot all fire at once.
- Repetition is penalized by an exponential recency term (`R = Σ γ^i` over a 30 s window, weighted by λ), which keeps the same attack from being selected back to back.

`BastionWalker` and `Veyr` build their attack tables on this scheduler; the boss's component destruction feeds `requiredCapability` and therefore removes attacks as the fight progresses.

## What the client can and cannot do

The client can request a shot, a reload, a dodge, an ability, a grenade throw, an interact, or an extraction vote. It cannot decide hit registration, ammo, damage, shields, death, tickets, or rewards — all of those are recomputed or owned server-side. See [[openwiki/architecture/remote-contract.md]] for the network gate and [[openwiki/systems/enemy-ai.md]] for how enemies shoot back.
