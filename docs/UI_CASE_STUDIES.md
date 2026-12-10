# UI case studies: what we emulate (owner directive 2026-12-09)

Goal: clean, minimal AAA UI across desktop, mobile and console. We copy *patterns* (layout, hierarchy,
information density, interaction rules). We do not copy art, logos or fonts. The top compass is our in-house reference.

## References and what each one teaches

| Game | Take | Apply here |
|---|---|---|
| Helldivers 2 | Sparse in-world HUD; team + stratagem panel is a flat strip; heavy mono type; amber/cyan on graphite; diegetic call-ins | Priority Dispatch plate, support call-in rows, squad strip |
| Destiny 2 | Menus are a clean grid on a dimmed scene; one accent color for selection; tabs top-center with generous spacing; inventory = category columns | Armory (rail + list + detail), lobby sidebar, tab bar |
| Halo Infinite | Everything in screen corners; shield/health as thin segmented bars; contextual prompts; HUD can be turned off | Vitals bars, ammo block bottom-right, HUD-off setting |
| Apex / Warzone | Ammo bottom-right big numerals, grenade/ability chips beside it, minimal reticle, damage numbers small | Ammo block, ability chips |
| Ghost of Tsushima / Returnal | UI appears only when needed, fades when idle | Auto-fade vitals out of combat (idle fade) |
| CoD Mobile / PUBG Mobile | Left thumb = move stick; right thumb = fire/ADS/jump cluster; secondary buttons on the edges; scale + opacity sliders | Phone layout, customizable button scale/opacity |

## Rules we adopt (all platforms)

1. One accent (amber = selected/action, cyan = info). No gradients, no rounded pill buttons, no drop-shadow cartoon outlines.
2. Hairline stroke, chamfer ticks, flat fills 0.1 to 0.35 transparency over graphite. Type: Gotham for labels, Code for numerals.
3. Hierarchy by size and brightness, not by boxes: numerals large, captions small caps mono, dim until relevant.
4. HUD lives in corners; center stays clear. Info only when relevant (idle fade after ~4 s without damage/fire).
5. Every interactive element has hover (desktop), focus (gamepad) and pressed states that are visibly different.

## Mobile rules
- Left thumb zone: movement stick. Right thumb zone: fire, ADS, jump, reload cluster, 56 to 64 px touch targets minimum.
- Nothing important in the top-center notch area or the bottom 8 px home-indicator band.
- Secondary actions (grenade, ability, dispatch) on screen edges within thumb reach, never over the aim area.
- Respect GuiService safe insets (`GuiService:GetGuiInset()` and `ScreenGui.ScreenInsets`).
- Provide button scale and opacity settings (CoD Mobile pattern).

## Console rules (sources: Roblox console guidelines, Microsoft gamepad/Xbox guidance)
- TV-safe area: keep all HUD and menu content inside the inner ~90% (5% inset each side). Verify against current certification.
- UI scale about 1.5x legibility target for 10-foot viewing; minimum body text 18 px equivalent at 1080p.
- Every menu fully reachable with D-pad / left stick. A visible focus ring at all times; no focus traps; B always goes back.
- Button prompts match the active device (Xbox A/B/X/Y, PlayStation cross/circle/square/triangle) and re-detect on input switch.
- No hover-only information; no mouse-only controls.

## Implementation plan
1. `ReplicatedStorage/GF/Shared/UI/Platform.luau`: platform detection (touch / gamepad / desktop via `UserInputService.PreferredInput`), safe-inset constants, scale factor, change signal.
2. Safe-area wrapper: HUD and menu ScreenGuis parent their content to a `SafeArea` frame (5% console, notch insets on mobile).
3. Gamepad focus: `Selectable` on all menu buttons, shared amber focus ring (`SelectionImageObject`), default selection per screen, B=back.
4. Prompt glyph module keyed off the active device; used in tooltips and the armory footer.
5. Idle-fade for vitals; HUD-off toggle in settings; mobile button scale/opacity sliders.
6. Re-skin pass per surface against these rules: lobby sidebar, squad browser, war table, deploy, settings.

Sources: Roblox console guidelines (create.roblox.com/docs/production/publishing/console-guidelines), Microsoft gamepad and remote interactions docs,
Activision CoD Mobile controls blog (2019-10), Game Developer "What to steal from Destiny's UI".
