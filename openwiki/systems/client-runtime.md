---
type: "Reference"
title: "Client runtime: input, camera, HUD"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-e156d78efef7233894c92a43
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/AimAssist.luau
  - id: openwiki-source-9df1d71452650fa65d4d5a17
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/CameraController.luau
  - id: openwiki-source-0dba96607463927b409c8b2c
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/Controller.luau
  - id: openwiki-source-c128af74d82686c1036c4bd6
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/GFClient.luau
  - id: openwiki-source-0d075503a0f71b2e34105150
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/GFUIGate.luau
  - id: openwiki-source-7bc697e47ab6df903d364c0c
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/HUD.luau
  - id: openwiki-source-de5501e710d3783b195788dd
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/Input.luau
  - id: openwiki-source-9e2de23b7f2d65eaa5531a8a
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/PlayerController.luau
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# Client runtime: input, camera, HUD

The client is a set of independent `LocalScript`s and shared `ModuleScript`s under `StarterPlayer.StarterPlayerScripts`. There is no Roblox default player module in the game, so movement, camera, and touch input are all project-owned. The contract is simple: **the client requests, the server decides.**

## Boot

`GFClient` is the entry `LocalScript`. It requires and initialises four modules in order:

```lua
Input.init()
HUD.init()
Weapon.init()
Camera.init()   -- CameraCtl shim
```

`CameraCtl.init()` then boots `PlayerController` and `CameraController` once each, wiring the cross-module providers first (camera yaw feeds movement; movement state feeds camera). After boot, `GFClient` mirrors `UserInputService.LastInputTypeChanged` into both `HUD.setDevice` and `Input.setDevice`, so glyphs and the touch layer switch with the active device.

Many other client scripts run independently (`StationUI`, `SquadBrowser`, `MissionHUD`, `Minimap`, `VFX`, audio, nameplates, etc.). They coordinate through remotes, workspace attributes, and `MenuController`, not through a central client app object.

## Input: semantic actions, not buttons

`Input` defines a binding table keyed by **action** (`Fire`, `Aim`, `Jump`, `Sprint`, `Dodge`, `Reload`, `Interact`, `SwapWeapon`, `Grenade`, `SupportAbility`, `QuickResponse`, `SquadBrowser`, `TacticalMap`, `Ping`, `ShoulderSwap`, `MenuBack`). Each entry carries a keyboard/mouse binding, a gamepad binding, and the glyph labels used in prompts.

Consequences:

- Game logic never reads a physical key; it asks `Input.isHeld("Sprint")` or registers `Input.onPress(...)`.
- Prompts cannot drift from behavior, because both read the same table.
- `Input.setDevice` normalises `Gamepad1..4` to `gamepad`, `Touch` to `touch`, everything else to `kbm`, and `Input.glyph(action)` renders the right label per device.

Two bindings are context-dependent by design and documented in the table: `QuickResponse` (gamepad Y) is lobby-only and must never fire in-mission, where Y stays `SwapWeapon`; `SquadBrowser` uses DPad-left because up/right/down are taken by map, ping and grenade.

## Movement: one sampler, one state machine, one writer

`PlayerController` is the single authoritative movement runtime. Its header states the design contract, and the code follows it:

- One per-frame writer of `humanoid:Move`; native humanoid physics does the moving — the module never teleports or owns velocity.
- Input response is immediate; acceleration adds weight, never delay.
- Frame-rate-independent smoothing everywhere: `alpha = 1 - exp(-dt/tau)`.
- An explicit state machine: `Grounded | Airborne | Rolling | Vaulting | Climbing | Downed`.

It accumulates gamepad and touch vectors plus mouse look deltas, then consumes them once per frame. Sprint is automatic with hysteresis (`SprintEnterMagnitude/Dot`, `SprintExitMagnitude/Dot`) and publishes `SprintChanged`; dodge requests go to the server (`RequestDodge`) rather than being applied locally; vault/climb is detected with multiple probes, validated against a ceiling check, and notifies the server via `VaultNotify` so the server-side animator can stamp state.

Because the default Roblox `PlayerModule` is absent, the touch stick is custom (fixed, not inverted, dynamic) and is fed from `Controller` through `PlayerController.setTouchMove`.

## Controller: the glue, not the movement

`Controller` explicitly keeps only non-movement glue:

- Ability input: resolves the equipped ability from a **player attribute** (`GF_Ability`) with a workspace fallback and an `Airstrike` default, then fires `UseAbility` with a target chosen by the ability's `targeting` (`Self` → caster root, `Ground` → camera raycast at 220 studs).
- UI gating: polls every 0.15 s whether any interactive surface is open (`GFStation`, `GFDebrief`, `GF_Armory`, `GF_Squad*` shells, `GF_Settings`, `TacticalMap`), publishes `GF_UIOpen`, and switches `MouseBehavior` between default and locked.
- Touch stick plumbing.

The comment records why ability slots moved to player attributes: workspace globals meant one player's armory visit overwrote everyone's bindings.

## Camera: one write point, additive feel layers

`CameraController` owns the gameplay camera. The design is stated at the top: one write point per frame, modes blend continuously, rotation input is applied raw (no input-side smoothing), and only position/offset/FOV parameters are damped.

- Camera distance is constrained (`CameraMinZoomDistance = 5`, `CameraMaxZoomDistance = 10`, `CameraMode.Classic`) so there is no free first-person zoom.
- Feel layers — shake, bob, recoil (`recoilPitch`/`recoilYaw`), landing dip — are additive post-passes that decay and never accumulate.
- Sensitivity scales with aim state (`AimSensitivityScale`), and the same scale applies to stick and touch look.
- Aim assist lives in the camera's **input layer** (friction plus gentle attraction, gamepad/touch only). `AimAssist.luau` is explicitly inert: it used to write `camera.CFrame` directly, which fought the single camera authority.

`CameraCtl` is a compatibility shim: `shake`, `shakeAt`, and `recoil` forward into `CameraController`, and `init()` starts both authorities exactly once. Existing callers (weapons, VFX, abilities) keep working unchanged.

## HUD: projection and accessibility

`HUD` builds the combat interface (`GF_HUD`) once and updates it from server remotes and replicated attributes:

| Signal | Source | HUD effect |
|---|---|---|
| `VitalsUpdated` | server | shield/health bars and numbers, low-health indicator |
| `DirectionalHit` | server | directional damage indicators |
| `ShieldBroken` | server | shield-break feedback |
| `DownedChanged` | server | downed state presentation |
| `DodgeUpdated` | server | dodge charge pips |
| `AbilityStateChanged` | server | per-ability cooldown readouts |
| `GF_RedeployPendingFor` / `GF_RedeployCountdown` | workspace attributes | redeploy countdown |
| `BossHealth` / `BossPhase` / `BossActive` | workspace attributes | boss bar |

Ammo and weapon state are pushed through `HUD.setAmmo`/`setWeapon` from the weapon layer rather than a remote. The HUD also reacts to settings: damage numbers are suppressed when `GF_Setting_DamageNumbers` is false, spread bloom reads a player attribute, and aim state reads `GF_PlayerAiming`.

Accessibility is treated as a constraint, not a polish item. The file opens with `COLOR_BLIND_SAFE = true` and the rule that status never relies on color alone: health uses bar length plus a number, shields use an icon plus a bar, damage direction uses positional indicators rather than only a screen tint. Layout targets console distance and 720p phones, and glyph text follows the active device (touch hides desktop-style prompts).

## UI gating is environment-driven

`GFUIGate` is a small, separate `LocalScript`: it enables `GFMissionHUD` only while `GF_EnvironmentPreset == "mission"`, re-applies on the attribute change, and re-applies 0.2 s after any new `PlayerGui` child appears (GUIs can be created after the gate runs). The base combat HUD stays visible on the station so ability loadout and dodge charges remain readable.

This is a repeated pattern across the client: **server or environment state is the switch**, and client scripts apply visibility from it rather than owning a parallel notion of where the player is.

## Device assumptions worth stating

- Gamepad, keyboard/mouse, and touch are first-class; there is no mouse-only control path.
- Touch uses a custom stick and a touch layer, not Roblox's default controls.
- The camera never enters free first-person; aim is a blended third-person shoulder state.
- All client code may only request actions — the server re-validates movement, fire, abilities, extraction, and purchases (see [[openwiki/architecture/remote-contract.md]]).

For the visual layer the HUD sits on top of, see [[openwiki/systems/presentation.md]]; for the shared palette and menu shell, see [[openwiki/systems/ui-system.md]].
