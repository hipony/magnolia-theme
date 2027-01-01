<p align="center">
  <img src="assets/images/icon_crop.png"
  alt="Logo image"/>
  <h1 align="center">Magnolia Theme</h1>
</p>

[![GitHub](https://img.shields.io/badge/GitHub-Repository-blue?logo=github&colorA=17183B&colorB=FFD1DA&style=for-the-badge)](https://github.com/hipony/magnolia-theme)[![License](https://img.shields.io/badge/license-BSL-blue.svg?colorA=17183B&colorB=DCE5E0&style=for-the-badge)](https://opensource.org/licenses/BSL-1.0)

A dark and a light theme with gentle colors with focus on C++. The light theme is generated from the dark one with the light palette below.

## Preview

![Theme preview](assets/images/preview.png)

## Installation

1. Install from [VS Marketplace](https://marketplace.visualstudio.com/items?itemName=hipony.magnolia-theme) or run (Ctrl+P) `ext install hipony.magnolia-theme`
2. Run command: `Preferences: Color Theme` → Select "Magnolia Theme" (dark) or "Magnolia Light Theme"

## Palette

The palette in [`palette/palette.json`](palette/palette.json) is the source of truth for both appearances: `colors` holds the dark palette, `light` the light palette. `python3 tools/generate.py` lints the dark VS Code theme against it, generates the light VS Code theme from the dark one (`vscodeLight` rules), and regenerates the exports below. Edit only the dark theme file; the light file is generated.

<!-- generated:palette:start -->

| Color | Hex | Role |
| --- | --- | --- |
| **Backgrounds** | | |
| `background` | `#11122C` | Editor, panels, widgets, menus |
| `window` | `#17183B` | Activity bar, side bar, status bar, title bar, tab strip |
| `paper-edge` | `#0D0E22` | Darker than base: unfocused inactive tabs |
| **Text & neutrals** | | |
| `fg` | `#FFD1DA` | Magnolia pink: default foreground and UI accent; control keywords, types |
| `text` | `#FFEBEF` | Near-white pink: base text, variables |
| `text-soft` | `#cbbfd0` | Soft text: summaries |
| `fg.bone` | `#E8EEEA` | Off-white: decorators, language constants, heading 2 |
| `text-second` | `#9D8EA4` | Muted mauve: disabled text, secondary labels |
| `text-faint` | `#75647C` | Faint: inactive items, ignored files, resolved markers |
| `fg.rose` | `#9F868A` | Rose grey: punctuation, brackets, selections, line numbers |
| `window-border` | `#6E5D75` | Contrast borders, table borders |
| `spinner-trail` | `#7a7a7a` | Second color of the loading spinner |
| **Accents** | | |
| `red` | `#f38ba8` | Errors, deleted, breakpoints, self/this, emphasis |
| `mint` | `#DCE5E0` | Added/inserted, raw code, pale accents |
| `green` | `#bbe5ab` | Strings, numbers, success, ANSI green |
| `blush` | `#FFE6F2` | Modified files, enums, preprocessor directives |
| `gold` | `#ffd600` | Constants, enum members, concepts |
| `sand` | `#ebd391` | Warnings, ANSI yellow |
| `peach` | `#ffce9c` | Parameters, git conflicts, charts orange |
| `punch` | `#FF90BC` | Keywords, object properties |
| `dusk` | `#7A6570` | Greyed dark magnolia: highlight and selection backgrounds |
| `lilac` | `#BFAEED` | Function declarations |
| `taupe` | `#D0B3B5` | Info, links, function calls, property names |
| `cream` | `#F5EEE0` | Enum members, operators, list bullets |
| `petal` | `#f5c2e7` | Escapes, format placeholders, quotes, ANSI magenta |
| `maroon` | `#eba0ac` | Metavariables, JSDoc params, secondary deletions |
| `sky` | `#89dceb` | Type parameters, renamed files, info markers, ANSI cyan |
| `azure` | `#74c7ec` | Heading 5, brackets 5, ANSI blue |
| `periwinkle` | `#b4befe` | Heading 6, markdown link titles |
| `rosewater` | `#f5e0dc` | Cursors, regex ranges |
| `flamingo` | `#f2cdcd` | Packages, snippets, GraphQL aliases, math |
| `comment` | `#A17D9B` | Comments |
| `rust` | `#AA7477` | C++ preprocessor function names |
| `ember` | `#ffb08a` | Ember tag |
| **Chart series** | | |
| `series-1` | `#a490f2` | Chart series 1 |
| `series-2` | `#f982a7` | Chart series 2 |
| `series-3` | `#5c9a66` | Chart series 3 |
| `series-4` | `#d8b361` | Chart series 4 |
| `series-5` | `#93def4` | Chart series 5 |
| `series-6` | `#ac5521` | Chart series 6 |
| **Terminal (ANSI only)** | | |
| `ansi.black` | `#2b2c52` | ANSI black (velvet surface) |
| `ansi.green` | `#D4DED9` | ANSI green (grey-tinted mint) |
| `ansi.yellow` | `#E9D190` | ANSI yellow (soft gold) |
| `ansi.blue` | `#A9B4D6` | ANSI blue (grey lavender) |
| `ansi.cyan` | `#9fd8cd` | ANSI cyan (dusty aqua) |
| `ansi.black.bright` | `#454770` | ANSI bright black |
| `ansi.red.bright` | `#f7a3ba` | ANSI bright red |
| `ansi.green.bright` | `#E2EAE6` | ANSI bright green |
| `ansi.yellow.bright` | `#F1E0A8` | ANSI bright yellow |
| `ansi.blue.bright` | `#C0C9E6` | ANSI bright blue |
| `ansi.petal.bright` | `#f9d8ef` | ANSI bright magenta |
| `ansi.cyan.bright` | `#bfe9e0` | ANSI bright cyan |

Terminal mapping (ANSI 16, shared by the VS Code terminal, Konsole and Ghostty exports):

| Slot | Color | Hex |
| --- | --- | --- |
| 0 | `ansi.black` | `#2b2c52` |
| 8 (bright black) | `ansi.black.bright` | `#454770` |
| 1 | `red` | `#f38ba8` |
| 9 (bright red) | `ansi.red.bright` | `#f7a3ba` |
| 2 | `ansi.green` | `#D4DED9` |
| 10 (bright green) | `ansi.green.bright` | `#E2EAE6` |
| 3 | `ansi.yellow` | `#E9D190` |
| 11 (bright yellow) | `ansi.yellow.bright` | `#F1E0A8` |
| 4 | `ansi.blue` | `#A9B4D6` |
| 12 (bright blue) | `ansi.blue.bright` | `#C0C9E6` |
| 5 | `petal` | `#f5c2e7` |
| 13 (bright magenta) | `ansi.petal.bright` | `#f9d8ef` |
| 6 | `ansi.cyan` | `#9fd8cd` |
| 14 (bright cyan) | `ansi.cyan.bright` | `#bfe9e0` |
| 7 | `text-second` | `#9D8EA4` |
| 15 (bright white) | `text` | `#FFEBEF` |

### Light palette

The light appearance. Each light color names the dark color it stands for. The values first came from the light theme of the hipony blog.

| Color | Hex | Role | Pairs with |
| --- | --- | --- | --- |
| **Backgrounds** | | | |
| `background` | `#f6f6f6` | Base background: page, editor, terminal | `background` |
| `window` | `#f0f0f0` | Chrome: side bar, toolbar, panels, code blocks | `window` |
| `paper` | `#fdfdfd` | Lightest surface; text on the accent |  |
| `paper-edge` | `#e8e8e8` | Darker than window: chrome borders | `paper-edge` |
| **Text & neutrals** | | | |
| `text` | `#1a1a1a` | Base text | `text` |
| `text-soft` | `#4f4f4f` | Soft text: summaries, the terminal cursor | `text-soft` |
| `text-second` | `#666666` | Secondary labels, muted text | `text-second` |
| `text-faint` | `#808080` | Faint text, placeholders | `text-faint` |
| `window-border` | `#cccccc` | Contrast borders | `window-border` |
| `spinner-trail` | `#a0a0a0` | Second color of the loading spinner | `spinner-trail` |
| **Accents** | | | |
| `accent-soft` | `#ffd1da` | Pale magnolia pink: highlight band, hover and selection fills | `fg` |
| `accent-mark` | `#ff90bc` | Punch pink: small marks and diamonds | `punch` |
| `link-mark` | `#d6407a` | Link underline | `punch` |
| `rose` | `#b0306a` | UI accent: buttons, focus fills; rose tag | `punch` |
| `red-light` | `#a14260` | Errors: the hue of red, 5.3:1 on window | `red` |
| `sand` | `#7d5c0b` | Warnings; the gold tag of the blog | `sand` |
| `jade` | `#2f6e3a` | Success, updates; jade tag | `green` |
| `sky` | `#1d6a80` | Info; sky tag | `sky` |
| `lilac` | `#6a4fb3` | Lilac tag | `lilac` |
| `ember` | `#9e4316` | Ember tag | `ember` |
| **Syntax** | | | |
| `hl-comment` | `#84617e` | Comments | `comment` |
| `hl-keyword` | `#983461` | Keywords | `punch` |
| `hl-control` | `#6b464e` | Control keywords, types | `fg` |
| `hl-operator` | `#524c41` | Operators | `cream` |
| `hl-string` | `#3b602c` | Strings, numbers, constants | `green` |
| `hl-escape` | `#704565` | Escapes, format placeholders | `petal` |
| `hl-function` | `#63528b` | Functions | `lilac` |
| `hl-parameter` | `#734a17` | Parameters | `peach` |
| `hl-preprocessor` | `#5b4751` | Preprocessor directives, attributes | `blush` |
| `hl-tag` | `#6f5658` | Tags | `taupe` |
| `hl-punctuation` | `#7e666a` | Punctuation | `fg.rose` |
| **Chart series** | | | |
| `series-1` | `#7558ca` | Chart series 1 | `series-1` |
| `series-2` | `#ca5877` | Chart series 2 | `series-2` |
| `series-3` | `#015f4a` | Chart series 3 | `series-3` |
| `series-4` | `#987515` | Chart series 4 | `series-4` |
| `series-5` | `#388da4` | Chart series 5 | `series-5` |
| `series-6` | `#8b3603` | Chart series 6 | `series-6` |
| **Terminal (ANSI only)** | | | |
| `cyan-bright` | `#426861` | Terminal bright cyan: the hue of ansi.cyan.bright, 5.4:1 on window | `ansi.cyan.bright` |

Light terminal mapping (ANSI 16, used by the light VS Code theme):

| Slot | Color | Hex |
| --- | --- | --- |
| 0 | `text` | `#1a1a1a` |
| 8 (bright black) | `text-faint` | `#808080` |
| 1 | `red-light` | `#a14260` |
| 9 (bright red) | `hl-keyword` | `#983461` |
| 2 | `jade` | `#2f6e3a` |
| 10 (bright green) | `hl-string` | `#3b602c` |
| 3 | `sand` | `#7d5c0b` |
| 11 (bright yellow) | `hl-parameter` | `#734a17` |
| 4 | `hl-function` | `#63528b` |
| 12 (bright blue) | `lilac` | `#6a4fb3` |
| 5 | `hl-escape` | `#704565` |
| 13 (bright magenta) | `rose` | `#b0306a` |
| 6 | `sky` | `#1d6a80` |
| 14 (bright cyan) | `cyan-bright` | `#426861` |
| 7 | `paper-edge` | `#e8e8e8` |
| 15 (bright white) | `paper` | `#fdfdfd` |

<!-- generated:palette:end -->

### Light code colors

A light code color (`hl-*`) comes from the dark color in its "Pairs with" column by three rules:

- It keeps the OKLCH hue of the dark color, with a lower lightness.
- The lightness order inverts: the lightest dark color gives the darkest light color. So both appearances keep the same groups.
- Token classes that share one dark color also share one light color.

## Other apps

- **KDE Plasma**: copy [`exports/kde/Magnolia.colors`](exports/kde/Magnolia.colors) to `~/.local/share/color-schemes/`, then select "Magnolia" in *System Settings → Colors & Themes → Colors*
- **Kvantum**: copy [`exports/kvantum/Magnolia`](exports/kvantum/Magnolia) to `~/.config/Kvantum/`, then select "Magnolia" in Kvantum Manager (base: OrchisDark, tinted by `palette.json`)
- **Plasma theme**: copy [`exports/plasma/Magnolia`](exports/plasma/Magnolia) to `~/.local/share/plasma/desktoptheme/`, then select "Magnolia" in *System Settings → Colors & Themes → Global Theme → Plasma Style* (base: Orchis-dark, `colors` override removed so the KDE color scheme applies)
- **GTK (2/3/4)**: copy [`exports/gtk/Magnolia`](exports/gtk/Magnolia) to `~/.themes/`, then select "Magnolia" in *System Settings → Application Style → GNOME Application Style* (base: Orchis-Dark, retinted by `palette.json`)
- **Konsole**: copy [`exports/konsole/Magnolia.colorscheme`](exports/konsole/Magnolia.colorscheme) to `~/.local/share/konsole/`
- **Ghostty**: add `config-file = <repo>/exports/ghostty/Magnolia.ghostty` to `~/.config/ghostty/config` (or `config.ghostty` on Ghostty 1.2+)
- **opencode**: copy [`exports/opencode/magnolia.json`](exports/opencode/magnolia.json) to `~/.config/opencode/themes/`, restart opencode, then select via `/theme`
- **T3 Code**: the theme is in [hipony-style](https://github.com/hipony/style); ask a T3 Code agent to apply [`dist/t3code/magnolia.json`](https://github.com/hipony/style/blob/main/dist/t3code/magnolia.json) with `t3_theme_set` as theme id `magnolia` (light and dark variants; set the appearance to *system* to follow the OS)
- **Mailspring**: copy [`exports/mailspring/ui-magnolia`](exports/mailspring/ui-magnolia) to `~/.config/Mailspring/packages/`, restart Mailspring, then select "Magnolia" in *Preferences → Appearance → Theme* (accent: petal, independent of the system selection color)

## License

[BSL-1.0](./LICENSE)
