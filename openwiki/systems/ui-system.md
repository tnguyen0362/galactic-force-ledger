---
type: "Reference"
title: "UI system: tokens, components, menu shell"
openwiki_generated: true
verified:
  - by: openwiki/0.9.0
    at: 2026-12-01T22:22:57.702Z
sources:
  - id: openwiki-source-d2a6c70f5d61f824d10f5617
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/UI/Components.luau
  - id: openwiki-source-78905e314f1270e5cf20bdbd
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/UI/MenuController.luau
  - id: openwiki-source-6deb8a5ffce87bde52c33bd6
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/UI/MenuShell.luau
  - id: openwiki-source-4f6abbdc8e3371ab28e8526a
    resource: repo://game-mirror/playtest1_current/ReplicatedStorage/GF/Shared/UI/Tokens.luau
  - id: openwiki-source-5601613da8396da889447db9
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/SquadBrowser.luau
  - id: openwiki-source-e5fbfcc71cfe616bd220f0cc
    resource: repo://game-mirror/playtest1_current/StarterPlayer/StarterPlayerScripts/StationArmoryUI.luau
  - id: openwiki-source-21655225a1e20bfd97f5fc1d
    resource: repo://tools/luau_qa.py
generated: { by: "pi", at: "2026-12-01T22:22:57.702Z" }
---


# UI system: tokens, components, menu shell

The interface layer lives in `ReplicatedStorage.GF.Shared.UI` and is shared by every client surface. It has three parts: **tokens** (values), **components** (primitives), and **MenuShell** (layout/navigation). A fourth, `MenuController`, is the cross-script registry that lets one script open a shell owned by another.

## Tokens: one source of values

`Tokens` is declared the single source of truth for every color, type size, spacing, and motion value. Per-file ad-hoc constants are prohibited for new UI, and legacy surfaces migrate one at a time.

- **Faction palettes** are the exact owner-approved art-spec colors: Galactic Force graphite `#252D35`, navy `#3B4D60`, steel `#83909B`, ceramic `#D8DCD9`, tech cyan `#58C8F0`; Ascendancy obsidian `#24212A`, slate `#51465E`, bronze `#967854`, ivory `#D6CBB4`, tech violet `#A963E9`.
- **Semantic roles** derive from those values but stay more restrained: panel, panel raised, panel inset, border, border strong, select amber, text primary/inverse/accent.
- **`StatusColor`** covers success/warning/danger/info states.
- **`Type`** carries font and size roles; **`Space`** and **`Size`** carry spacing and control dimensions (button height, nav item height).
- **`Frame`** and **`Transparency`** carry border thickness and surface opacity.
- **`Motion`** is deliberately restrained: `instant`, `fast` 0.12, `medium` 0.22, `slow` 0.34, `Quad` easing. The comment is explicit — "nothing bounces in a military interface."

The file also records an accessibility floor: interactive text must clear 4.5:1 against its panel ground, and the default pairings (ceramic-on-panel, cyan-on-panelInset, inverse-on-amber) are chosen to pass. No component may recolor text outside those roles.

## Components: angular chrome, no rounding

`Components` implements the design language as builders:

| Function | Purpose |
|---|---|
| `frameBrackets`, `cornerBracket`, `chamferAccent` | angular chrome at panel corners |
| `divider`, `scanline`, `scanlineField` | thin rules and CRT-style texture |
| `panel` | bordered surface with a quiet vertical material falloff (`UIGradient`) |
| `text` | role-based typography (header, body, caption) |
| `button` | `primary` / `danger` / `ghost` kinds with owned feedback states |
| `setSelected`, `setRowSelected` | selection visuals |
| `row`, `chip`, `list` | list and tag primitives |
| `sidebarItem`, `setNavActive` | rail navigation items |
| `letterspace` | spacing for military-style headers |

The visual rule is consistent: **no rounded corners, no image dependence**. Bevels are communicated with thin borders, cut-corner ticks, and diagonal accents. `Components.button` sets `AutoButtonColor = false` because it owns hover/press/selection feedback explicitly, and it stores kind/selected state as attributes (`GFKind`, `GFSelected`) so the state is inspectable.

`UICorner` is banned by the design language. `luau_qa.py` enforces it as a warning: `Instance.new("UICorner")` triggers `uicorner-banned` with the message to use strokes, brackets, or chamfers instead. The armory file states the same rule locally: "The Armory deliberately uses no UICorner."

## MenuShell: full-screen rail + content

`MenuShell.new(guiName, displayOrder)` creates a `ScreenGui` (`ResetOnSpawn = false`, `IgnoreGuiInset = true`, sibling `ZIndexBehavior`) containing:

```
[ sidebar rail | header + content area ]
```

The rail is always visible while open; content swaps by section. Sections are registered explicitly:

```lua
shell:registerSection("SQUADS", "◈", function(page)
    -- build controls into the page frame
end)
```

`registerSection(name, glyph, builder)` creates a sidebar button with the glyph, a hidden page frame, calls the builder once, stores the section, and wires `Activated` to `setActive(name)`. `setActive` toggles page visibility and nav highlighting, and updates the shared header title (`letterspace(upper(name))`) and meta line (`OPERATIONS COMMAND // <order>`), so consumers do not duplicate a title inside every page.

`open`/`close` toggle `gui.Enabled` and the `visible` flag companion scripts read. Gamepad and virtual-cursor focus move between rail and content, giving one navigation language across menus — the shell was introduced to replace the legacy cramped side-panel pattern surface by surface.

## MenuController: the cross-script seam

Client scripts each own their own environment, so one script cannot simply require another's shell instance. `MenuController` is a tiny shared registry:

- `register(shell)` — the owning script publishes its shell.
- `open(section?)` — another script opens it, optionally focusing a section.
- `close()`, `isOpen()` — state queries.
- `setRegionFilter(regions)` — terminal-arc preselection: the deploy section reads `_terminalRegions` on open.

This is how terminal proximity detection (`StationUI`) opens the deploy surface that lives in `SquadBrowser` without either owning the other. `SquadBrowser` creates `GF_SquadBrowser` with `MenuShell.new`, registers it, and declares sections `SQUADS`, `WAR TABLE`, and `FORM`.

## The station surfaces

| Surface | Construction |
|---|---|
| `SquadBrowser` | MenuShell with SQUADS / WAR TABLE / FORM sections and `MenuController.register` |
| `StationArmoryUI` | bespoke sharp UI, explicitly no `UICorner` |
| `StationUI` | legacy bespoke `GFStation` ScreenGui for war table + debrief |
| `SettingsUI`, `TacticalMapUI` | own screen surfaces gated by visibility |
| `HUD` | combat layer (`GF_HUD`) built with tokens and role-based text |

The migration is intentionally uneven: the shell is the target architecture, but the war table/debrief and armory still own their bespoke panels. What is shared across all of them is the token palette, the angular chrome vocabulary, and device-aware glyphs.

## Why tokens matter operationally

Because every surface reads the same tokens, a palette or type change is one edit rather than a hunt through 20 scripts. The static QA checker reinforces this by verifying that referenced token keys exist (`check_tokens_api`), that `Components` and `MenuShell` methods called by consumers are actually defined, and that `UICorner` is not used. Those checks exist because missing keys and missing shell methods have crashed boots before, and because visual drift is otherwise only visible in screenshots.

See [[openwiki/systems/client-runtime.md]] for input/device handling, and [[openwiki/systems/presentation.md]] for the in-world visuals the UI sits on top of.
