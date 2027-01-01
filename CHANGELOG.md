# Change Log

All notable changes to the "magnolia-theme" extension will be documented in this file.

## [0.8.0] - 2027-01-01

### Changed

- The six chart series colors `series-1` to `series-6` of both palettes take the hues of the tag colors: lilac, rose, jade, gold, sky, ember. They stay apart for color-blind readers

## [0.7.0] - 2026-12-26

### Removed

- T3 Code theme (`exports/t3code/magnolia.json`) with its CSS layer and the `t3code` section of `palette/palette.json`; [hipony-style](https://github.com/hipony/style) builds the theme since its version 1.1.0, as `dist/t3code/magnolia.json`

## [0.6.0] - 2026-12-25

### Added

- Six chart series colors, `series-1` to `series-6`, in the dark and the light palette; they are chosen for color-blind separation
- The dark `ember` `#ffb08a`, the pair of the light `ember`

## [0.5.0] - 2026-12-25

### Added

- Neutral colors that hipony-blog uses: the dark `text-soft` `#cbbfd0`, and `spinner-trail` in the dark `#7a7a7a` and the light `#a0a0a0`

### Changed

- Seven dark neutral colors of `palette/palette.json` take the names of the light palette, so one name means one role in both: `bg.base` is `background`, `bg.chrome` is `window`, `bg.deep` is `paper-edge`, `border` is `window-border`, `fg.bright` is `text`, `fg.muted` is `text-second`, `fg.faint` is `text-faint`

## [0.4.0] - 2026-12-20

### Added

- Magnolia Light Theme for VS Code (`themes/Magnolia Light-color-theme.json`), generated from the dark theme by the `vscodeLight` rules in `palette/palette.json`: text, fill and token tables map each dark palette color to a light one; every token color reaches 4.5:1 on the editor background (linted)
- Light terminal mapping (`ansiLight`) and the light bright cyan `cyan-bright` `#426861`
- Lint check: every UI key of the dark theme must be a color that the installed VS Code registers (`gitlens.*` allowed); skipped when no VS Code is found

### Fixed

- Keyboard focus is visible again: `focusBorder` was fully transparent, now `fg` at 50 %
- Colors for VS Code keys that fell back to stock colors: `strongForeground`, `inputOption.hoverBackground`, `editorOverviewRuler.selectionHighlightForeground`, debug inline values, the MCP warning and star, chat progress icons and badge gradient, the agents CI banner

### Removed

- The seven `gauge.*` keys, which VS Code 1.150 no longer registers
- Light palette (`light` in `palette/palette.json`): backgrounds, text, accents and syntax colors for a light appearance; each light color names the dark color it pairs with
- T3 Code theme (`exports/t3code/magnolia.json`) with a dark and a light variant, colors and a CSS layer generated from the palette and linted against it

## [0.3.2] - 2026-09-05

### Changed

- Terminal ANSI green, yellow and blue retuned to grey-tinted pastels: green `#D4DED9`, yellow `#E9D190`, blue `#A9B4D6` (grey lavender instead of vivid periwinkle)

## [0.3.1] - 2026-09-05

### Added

- Palette source of truth (`palette/palette.json`) with a generator (`tools/generate.py`, `npm run generate`) that lints the VS Code theme against the palette and exports:
  - Konsole color scheme (`exports/konsole/Magnolia.colorscheme`)
  - opencode theme (`exports/opencode/magnolia.json`)
  - Palette table in the README
- The linter also enforces the terminal ANSI 16 mapping (`terminal.ansi*` ↔ `palette.ansi`), and the README documents the slot-to-color table
- Palette section in the README

### Changed

- Terminal ANSI palette reworked to match the theme's identity: dusty sage green, champagne yellow, periwinkle blue and dusty-aqua cyan replace the generic pastels; terminal hues now have dedicated palette entries instead of sharing syntax colors
- `charts.lines` now uses the identity pink (was an off-palette grey)

## [0.2.0] - 2026-09-05

### Added

- Modern workbench surfaces: merge editor (`mergeEditor.*`, `multiDiffEditor.*`), notebooks, testing views and gauges, SCM graph, comments/PR review, quick pick (`quickInput.*`, `keybindingLabel.*`), editor action list, radio buttons, welcome page, Markdown alerts
- AI surfaces: `chat.*`, inline chat (`inlineChat*`, `inlineChatDiff`, `inlineChatInput`), inline edits (`inlineEdit.*`), inline-completion ghost text (`editorGhostText.*`), Copilot minimap/overview markers
- Sticky scroll for side bar, editor, panel, terminal, output and peek views
- Missing settings-UI colors, status bar hover/offline states, terminal find/hover highlights, debugger view colors, `gitDecoration.renamedResourceForeground`
- Overview ruler markers (errors, warnings, infos, git, find, comments, brackets) and gutter secondary change colors

### Changed

- Warnings are now muted yellow (`#ebd391`) instead of off-white
- Git conflicts are now peach (`#ffce9c`) to stand out from modified files
- Terminal ANSI palette rebuilt from the theme palette: opaque dark blue-violet black (was translucent pink), pastel normals, lightened brights
- Active indent guide is now brighter than regular guides
- Inlay hints slightly brighter; type hints use the dusty-rose type color
- Several off-palette strays normalized (`tab` backgrounds, find-match, button hovers, CodeLens, GitLens graph markers)

### Fixed

- Removed dead commented-out key, duplicate TextMate scopes, and invalid JSON trailing commas; colors are now sorted and the file is consistently formatted
- Fixed a misspelled scope (`constant.charactger.entity.js.jsx`)
