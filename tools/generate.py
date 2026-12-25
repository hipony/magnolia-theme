#!/usr/bin/env python3
"""Magnolia theme generator.

- Lints the VS Code theme against palette/palette.json (no stray colors) and against the color ids of the installed VS Code
- Generates the light VS Code theme from the dark one (palette.json["vscodeLight"]) and lints it:
  light palette colors only, the light ANSI mapping, 4.5:1 contrast of every token color
- Emits Konsole .colorscheme, KDE .colors, Kvantum, Plasma, GTK, and Ghostty themes, the opencode theme, a Mailspring theme, and a T3 Code theme into exports/
- Regenerates the palette table in README.md

Zero dependencies, Python 3.8+. Run: python3 tools/generate.py
"""
import gzip
import json
import re
import shutil
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT / "palette" / "palette.json"
THEME_PATH = ROOT / "themes" / "Magnolia Theme-color-theme.json"
LIGHT_THEME_PATH = ROOT / "themes" / "Magnolia Light-color-theme.json"
README_PATH = ROOT / "README.md"
T3CODE_CSS_PATH = ROOT / "tools" / "t3code.css"
EXPORTS = ROOT / "exports"

README_START = "<!-- generated:palette:start -->"
README_END = "<!-- generated:palette:end -->"


def load_palette():
    p = json.loads(PALETTE_PATH.read_text())
    p["_by_name"] = {name: entry["hex"] for name, entry in p["colors"].items()}
    p["_light_by_name"] = {name: entry["hex"] for name, entry in p["light"].items()}
    return p


def hex_base(hexcolor):
    """Return (6-digit base, alpha) of any #RGB/#RGBA/#RRGGBB/#RRGGBBAA string."""
    h = hexcolor.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    elif len(h) == 4:
        h = "".join(c * 2 for c in h)
    return h[:6].lower(), (h[6:].lower() if len(h) == 8 else None)


# ---------- lint ----------

def collect_hexes(node, out):
    if isinstance(node, dict):
        for v in node.values():
            collect_hexes(v, out)
    elif isinstance(node, list):
        for v in node:
            collect_hexes(v, out)
    elif isinstance(node, str) and re.fullmatch(r"#[0-9a-fA-F]{3,8}", node):
        out.append(node.lower())


ANSI_SLOTS = ["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White"]


def lint_ansi(palette, theme):
    """Cross-check the 16 terminal.ansi* keys against palette ansi mapping."""
    ref, ansi = palette["_by_name"], palette["ansi"]
    problems = []
    for i, slot in enumerate(ANSI_SLOTS):
        for prefix, expected_name in ((f"terminal.ansi{slot}", ansi["normal"][i]),
                                      (f"terminal.ansiBright{slot}", ansi["bright"][i])):
            actual = theme["colors"].get(prefix, "").lower()
            expected = ref[expected_name].lower()
            if actual != expected:
                problems.append(f"  {prefix}: theme={actual or '<missing>'}  palette[{expected_name}]={expected}")
    if problems:
        print("LINT: terminal ANSI keys deviate from palette 'ansi' mapping:")
        print("\n".join(problems))
        return False
    print("LINT: terminal ANSI 16 matches the palette mapping")
    return True


def lint(palette):
    theme = json.loads(THEME_PATH.read_text())
    allowed = {hex_base(h)[0] for h in palette["_by_name"].values()}
    allowlist = {h.lower() for h in palette["lint"]["allowlist"]}
    strays = {}

    for section in ("colors", "semanticTokenColors", "tokenColors"):
        hexes = []
        collect_hexes(theme.get(section), hexes)
        for hx in hexes:
            if hx in allowlist:
                continue
            base, alpha = hex_base(hx)
            if base not in allowed:
                strays.setdefault(hx, {"sections": set(), "count": 0})
                strays[hx]["count"] += 1
                strays[hx]["sections"].add(section)

    if strays:
        print("LINT: colors outside palette/palette.json:")
        for hx, info in sorted(strays.items()):
            print(f"  {hx}  x{info['count']}  in: {', '.join(sorted(info['sections']))}")
        return False
    print(f"LINT: OK ({len(theme['colors'])} UI keys, all colors trace to the palette)")
    return lint_ansi(palette, theme)


# ---------- VS Code light theme ----------

def emit_vscode_light(palette):
    """Write the light VS Code theme: the dark theme with every palette color swapped."""
    p = palette
    rules = p["vscodeLight"]
    dark_names = {}
    for name, entry in p["colors"].items():
        dark_names.setdefault(hex_base(entry["hex"])[0], name)
    light = p["_light_by_name"]
    allowlist = {h.lower() for h in p["lint"]["allowlist"]}
    fill_re, not_fill_re = re.compile(rules["fillPattern"]), re.compile(rules["notFillPattern"])

    def swap(hexcolor, table, where):
        if hexcolor.lower() in allowlist:
            return hexcolor
        base, alpha = hex_base(hexcolor)
        name = dark_names.get(base)
        if name is None:
            raise SystemExit(f"vscodeLight: {where}: {hexcolor} is not a palette color")
        if table == "fill" and alpha and name in rules["fillAlpha"]:
            target = rules["fillAlpha"][name]
        else:
            chain = {"fill": ("fill", "ink"), "token": ("token", "ink"), "ink": ("ink",)}[table]
            target = next((rules[t][name] for t in chain if name in rules[t]), None)
        if target is None:
            raise SystemExit(f"vscodeLight: {where}: no light color for '{name}' in {table}")
        return light[target] + (alpha or "")

    def swap_tokens(node, where):
        if isinstance(node, dict):
            return {k: swap_tokens(v, where) for k, v in node.items()}
        if isinstance(node, list):
            return [swap_tokens(v, where) for v in node]
        if isinstance(node, str) and re.fullmatch(r"#[0-9a-fA-F]{3,8}", node):
            return swap(node, "token", where)
        return node

    dark = json.loads(THEME_PATH.read_text())
    ansi_keys = {}
    for i, slot in enumerate(ANSI_SLOTS):
        ansi_keys[f"terminal.ansi{slot}"] = p["ansiLight"]["normal"][i]
        ansi_keys[f"terminal.ansiBright{slot}"] = p["ansiLight"]["bright"][i]

    colors = {}
    for key, value in dark["colors"].items():
        if key in rules["overrides"]:
            colors[key] = t3_color(light, rules["overrides"][key])
        elif key in ansi_keys:
            colors[key] = light[ansi_keys[key]]
        else:
            prop = key.rsplit(".", 1)[-1]
            kind = "fill" if fill_re.search(prop) and not not_fill_re.search(prop) else "ink"
            colors[key] = swap(value, kind, key)

    doc = {"name": rules["name"], "type": "light"}
    for key, value in dark.items():
        if key == "name":
            continue
        if key == "colors":
            doc[key] = colors
        elif key in ("tokenColors", "semanticTokenColors"):
            doc[key] = swap_tokens(value, key)
        else:
            doc[key] = value
    LIGHT_THEME_PATH.write_text(json.dumps(doc, indent="\t") + "\n")
    return LIGHT_THEME_PATH


def contrast(a, b):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(hex_base(a)[0]), lum(hex_base(b)[0])), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def blend(color, background):
    """Return the opaque #rrggbb of a color with optional alpha on an opaque background."""
    top, alpha = hex_base(color)
    under, _ = hex_base(background)
    a = int(alpha or "ff", 16) / 255
    return "#" + "".join(
        f"{round(int(top[i:i + 2], 16) * a + int(under[i:i + 2], 16) * (1 - a)):02x}" for i in (0, 2, 4))


def lint_vscode_light(palette):
    theme = json.loads(LIGHT_THEME_PATH.read_text())
    allowed = {hex_base(h)[0] for h in palette["_light_by_name"].values()}
    allowlist = {h.lower() for h in palette["lint"]["allowlist"]}
    problems = []

    hexes = []
    collect_hexes([theme["colors"], theme.get("tokenColors"), theme.get("semanticTokenColors")], hexes)
    for hx in sorted(set(hexes)):
        if hx not in allowlist and hex_base(hx)[0] not in allowed:
            problems.append(f"  {hx} is not a light palette color")

    ref = palette["_light_by_name"]
    for i, slot in enumerate(ANSI_SLOTS):
        for key, name in ((f"terminal.ansi{slot}", palette["ansiLight"]["normal"][i]),
                          (f"terminal.ansiBright{slot}", palette["ansiLight"]["bright"][i])):
            if theme["colors"].get(key, "").lower() != ref[name].lower():
                problems.append(f"  {key}: {theme['colors'].get(key)} != ansiLight[{name}] {ref[name]}")

    background = theme["colors"]["editor.background"]
    tokens = []
    collect_hexes([theme.get("tokenColors"), theme.get("semanticTokenColors")], tokens)
    for hx in sorted(set(tokens)):
        if hex_base(hx)[1] is None and contrast(hx, background) < 4.5:
            problems.append(f"  token color {hx}: {contrast(hx, background):.2f}:1 on {background}, below 4.5:1")

    if problems:
        print("LINT: light VS Code theme:")
        print("\n".join(problems))
        return False
    print(f"LINT: light VS Code theme OK ({len(theme['colors'])} UI keys, light palette only, tokens at 4.5:1 or more)")
    return True


# ---------- VS Code key check ----------

VSCODE_APP_DIRS = [
    Path("/usr/share/code/resources/app"),
    Path("/opt/visual-studio-code/resources/app"),
    Path("/usr/lib/code/resources/app"),
    Path("/Applications/Visual Studio Code.app/Contents/Resources/app"),
]


def vscode_color_ids():
    """Color ids that the installed VS Code registers, or None when no VS Code is found.

    MAGNOLIA_VSCODE_APP overrides the search (the resources/app directory)."""
    import os
    dirs = [Path(os.environ["MAGNOLIA_VSCODE_APP"])] if "MAGNOLIA_VSCODE_APP" in os.environ else VSCODE_APP_DIRS
    app = next((d for d in dirs if (d / "out/vs/workbench/workbench.desktop.main.js").exists()), None)
    if app is None:
        return None, None
    src = (app / "out/vs/workbench/workbench.desktop.main.js").read_text(errors="replace")
    # registerColor is minified; find its name from a color every release registers.
    alias = re.search(r'([A-Za-z_$][\w$]{0,3})\("editor\.background",\{', src).group(1)
    ids = set(re.findall(r'(?<![\w$.])' + re.escape(alias) + r'\("([a-zA-Z][\w.-]*)",', src))
    ids |= set(re.findall(r'"(terminal\.ansi[A-Za-z]+)"', src))
    for pj in list((app / "extensions").glob("*/package.json")) + list((Path.home() / ".vscode/extensions").glob("*/package.json")):
        try:
            contributes = json.loads(pj.read_text()).get("contributes", {})
        except (ValueError, OSError):
            continue
        ids |= {c["id"] for c in contributes.get("colors", []) or [] if isinstance(c, dict) and "id" in c}
    version = json.loads((app / "package.json").read_text()).get("version", "?")
    return ids, version


def lint_vscode_keys(palette):
    """Every UI key of the dark theme must be a color that VS Code (or an allowed extension) registers."""
    ids, version = vscode_color_ids()
    if ids is None:
        print("LINT: VS Code keys skipped (no VS Code found; set MAGNOLIA_VSCODE_APP)")
        return True
    prefixes = tuple(palette["lint"].get("extensionKeyPrefixes", []))
    theme = json.loads(THEME_PATH.read_text())
    unknown = [k for k in theme["colors"] if k not in ids and not k.startswith(prefixes)]
    if unknown:
        print(f"LINT: keys that VS Code {version} does not register (obsolete or misspelled):")
        print("\n".join(f"  {k}" for k in unknown))
        return False
    print(f"LINT: VS Code keys OK (all registered by VS Code {version} or an allowed extension)")
    return True


# ---------- export lint ----------

# Colors that legitimately stay in Plasma SVGs outside the palette: shadow
# gradients (#000000), invisible margin/inset/shadow hint fills, and Inkscape
# editor metadata (pagecolor, bordercolor, grid color).
PLASMA_BENIGN = {
    "000000", "00ff00", "ff00ff", "9a06ff", "4e9a06", "00ffff", "0000ff", "800080",
    "ffcc00", "ff6600", "ff0000", "008000", "ff2a2a", "00626d", "023812", "007584",
    "ed333b", "8d8dff", "b0dba0", "cc0000", "a8a8a8",
}

# Kvantum window-decoration SVG: black shadow gradients only.
KVANTUM_BENIGN = {"000000"}

# GTK CSS: pure black is used for text shadows and asset outlines.
GTK_BENIGN = {"000000"}


def png_colors(data):
    """Set of '#rrggbb' colors in a non-interlaced 8-bit PNG (colortype 2/6), else None."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, idat = 8, b""
    width = height = ct = depth = interlace = 0
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        ctype = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            width, height = int.from_bytes(body[0:4], "big"), int.from_bytes(body[4:8], "big")
            depth, ct, interlace = body[8], body[9], body[12]
        elif ctype == b"IDAT":
            idat += body
        elif ctype == b"IEND":
            break
        pos += 12 + length
    if depth != 8 or ct not in (2, 6) or interlace != 0 or not idat:
        return None
    channels = 3 if ct == 2 else 4
    raw = zlib.decompress(idat)
    stride = width * channels
    colors = set()
    prev = bytearray(stride)
    for y in range(height):
        off = y * (stride + 1)
        ftype, cur = raw[off], bytearray(raw[off + 1:off + 1 + stride])
        for x in range(stride):
            a = cur[x - channels] if x >= channels else 0
            b = prev[x]
            c = prev[x - channels] if x >= channels else 0
            if ftype == 1:
                cur[x] = (cur[x] + a) & 0xFF
            elif ftype == 2:
                cur[x] = (cur[x] + b) & 0xFF
            elif ftype == 3:
                cur[x] = (cur[x] + (a + b) // 2) & 0xFF
            elif ftype == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                cur[x] = (cur[x] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 0xFF
        for x in range(0, stride, channels):
            colors.add(f"{cur[x]:02x}{cur[x+1]:02x}{cur[x+2]:02x}")
        prev = cur
    return colors


def lint_exports(palette):
    """All export colors must trace to the palette (icons exempt in Plasma)."""
    ref = palette["_by_name"]
    allowed_hex = {h.lstrip("#").lower() for h in ref.values()}
    allowed_rgb = {to_rgb_dec(h) for h in ref.values()}
    problems = []

    for rel in (f"kde/{palette['name']}.colors", f"konsole/{palette['name']}.colorscheme"):
        text = (EXPORTS / rel).read_text()
        for value in re.findall(r"^Color=([\d,]+)", text, re.M):
            if value not in allowed_rgb:
                problems.append(f"  {rel}: Color={value} is not a palette color")

    for name in (f"{palette['name']}.kvconfig", f"{palette['name']}.svg"):
        path = EXPORTS / "kvantum" / palette["name"] / name
        if not path.exists():
            continue
        for hx in {m.lower() for m in re.findall(r"#([0-9a-fA-F]{6})", path.read_text())}:
            if hx not in allowed_hex and hx not in KVANTUM_BENIGN:
                problems.append(f"  kvantum/{name}: #{hx} is not a palette color")

    ghostty = EXPORTS / "ghostty" / f"{palette['name']}.ghostty"
    for hx in {m.lower() for m in re.findall(r"= #?([0-9a-fA-F]{6})\b", ghostty.read_text())}:
        if hx not in allowed_hex:
            problems.append(f"  ghostty/{ghostty.name}: #{hx} is not a palette color")

    k = palette["plasmaTheme"]
    banned = {rgb.lower() for rgb in k["svgColorMap"]}
    for m in k.get("svgFileColorMap", {}).values():
        banned |= {rgb.lower() for rgb in m}
    plasma_dir = EXPORTS / "plasma" / palette["name"]
    for path in plasma_dir.rglob("*"):
        if path.suffix not in (".svg", ".svgz"):
            continue
        raw = gzip.decompress(path.read_bytes()) if path.suffix == ".svgz" else path.read_bytes()
        rel = path.relative_to(plasma_dir).as_posix()
        for hx in {m.lower() for m in re.findall(r"#([0-9a-fA-F]{6})", raw.decode("utf-8", "replace"))}:
            if hx in banned:
                problems.append(f"  plasma/{rel}: #{hx} should have been remapped (regenerate)")
            elif hx not in allowed_hex and hx not in PLASMA_BENIGN and not rel.startswith("icons/"):
                problems.append(f"  plasma/{rel}: stray #{hx}")

    g = palette["gtkTheme"]
    gtk_banned = {rgb.lower() for rgb in g["cssColorMap"]} | {rgb.lower() for rgb in g.get("pngColorMap", {})}
    gtk_dir = EXPORTS / "gtk" / palette["name"]
    for path in gtk_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(gtk_dir).as_posix()
        if path.suffix == ".png":
            pixels = png_colors(path.read_bytes())
            if pixels is None:
                continue
            for px in pixels:
                if f"#{px}" in gtk_banned:
                    problems.append(f"  gtk/{rel}: pixel #{px} should have been remapped (regenerate)")
            continue
        if path.suffix in (".jpg", ".jpeg") or path.name == "thumbnail.png":
            continue
        try:
            text = path.read_text(errors="replace")
        except Exception:
            continue
        for hx in {m.lower() for m in re.findall(r"#([0-9a-fA-F]{6})\b", text)}:
            if f"#{hx}" in gtk_banned:
                problems.append(f"  gtk/{rel}: #{hx} should have been remapped (regenerate)")
            elif hx not in allowed_hex and hx not in GTK_BENIGN:
                problems.append(f"  gtk/{rel}: stray #{hx}")

    t3_path = EXPORTS / "t3code" / f"{palette['t3code']['id']}.json"
    t3_doc = json.loads(t3_path.read_text())
    light_hex = {h.lstrip("#").lower() for h in palette["_light_by_name"].values()}
    css_root = re.search(r":root:not\(\.dark\) \{(.*?)\}", t3_doc["css"], re.S).group(1)
    css_dark = re.search(r"\.dark \{(.*?)\}", t3_doc["css"], re.S).group(1)
    css_rest = t3_doc["css"].split("}\n", 2)[2]
    checks = [
        ("dark colors", json.dumps([t3_doc["canvas"], t3_doc["accent"], t3_doc["colors"]]), allowed_hex),
        ("dark css", css_dark, allowed_hex),
        ("light variant", json.dumps(t3_doc["variants"]["light"]), light_hex),
        ("light css", css_root, light_hex),
        ("css template", css_rest, set()),
    ]
    for label, text, allowed in checks:
        for hx in {m.lower() for m in re.findall(r"#([0-9a-fA-F]{6})", text)}:
            if hx not in allowed:
                problems.append(f"  t3code/{t3_path.name} ({label}): #{hx} is not a palette color")

    # T3 Code draws <status>Foreground as text on the canvas and on the status tint, not on a solid fill.
    for label, colors in (("dark", t3_doc["colors"]), ("light", t3_doc["variants"]["light"])):
        for status in ("error", "warning", "update"):
            text = colors[f"{status}Foreground"]
            for role in ("canvas", "surfaceRaised", f"{status}Surface"):
                ratio = contrast(text, blend(colors[role], colors["canvas"]))
                if ratio < 4.5:
                    problems.append(f"  t3code/{t3_path.name} ({label}): {status}Foreground {text}: "
                                    f"{ratio:.2f}:1 on {role}, below 4.5:1")

    if problems:
        print("LINT: exports deviate from the palette:")
        print("\n".join(problems))
        return False
    print("LINT: exports trace to the palette")
    return True


# ---------- Konsole ----------

def to_rgb_dec(hexcolor):
    base, _ = hex_base(hexcolor)
    r, g, b = (int(base[i:i + 2], 16) for i in (0, 2, 4))
    return f"{r},{g},{b}"


def emit_konsole(palette):
    p = palette
    ref = p["_by_name"]
    ansi = p["ansi"]
    k = p["konsole"]

    def color(idx, variant=""):
        key = {"": "normal", "Intense": "bright", "Faint": "normal"}[variant]
        return ref[ansi[key][idx]]

    lines = [
        "[General]",
        f"Description={p['name']}",
        "Opacity=1",
        "Blur=false",
        "Wallpaper=",
        "ColorRandomization=false",
        "",
    ]
    for key, name in (("Background", k["background"]), ("BackgroundIntense", k["backgroundIntense"]),
                      ("BackgroundFaint", k["backgroundFaint"]), ("Foreground", k["foreground"]),
                      ("ForegroundIntense", k["foregroundIntense"]), ("ForegroundFaint", k["foregroundFaint"])):
        lines += [f"[{key}]", f"Color={to_rgb_dec(ref[name])}", ""]
    for variant in ("", "Intense", "Faint"):
        for i in range(8):
            name = color(i, variant)
            lines += [f"[Color{i}{variant}]", f"Color={to_rgb_dec(name)}", ""]
    text = "\n".join(lines).rstrip() + "\n"

    out = EXPORTS / "konsole" / f"{p['name']}.colorscheme"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


# ---------- Ghostty ----------

def emit_ghostty(palette):
    p = palette
    ref = p["_by_name"]
    ansi = p["ansi"]
    g = p["ghostty"]

    lines = [
        f"# {p['name']} theme. Generated by tools/generate.py; edit palette/palette.json instead.",
        f"background = {ref[g['background']]}",
        f"foreground = {ref[g['foreground']]}",
        f"cursor-color = {ref[g['cursor']]}",
        f"selection-background = {ref[g['selectionBackground']]}",
        f"selection-foreground = {ref[g['selectionForeground']]}",
    ]
    for i, slot in enumerate(("normal", "bright")):
        for j, name in enumerate(ansi[slot]):
            lines.append(f"palette = {i * 8 + j}={ref[name]}")
    text = "\n".join(lines) + "\n"

    out = EXPORTS / "ghostty" / f"{p['name']}.ghostty"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


# ---------- KDE ----------

COLOR_EFFECT_DISABLED = """\
[ColorEffects:Disabled]
ChangeSelectionColor=
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
Enabled=
IntensityAmount=0.35
IntensityEffect=2
"""

COLOR_EFFECT_INACTIVE = """\
[ColorEffects:Inactive]
ChangeSelectionColor=
ColorAmount=0.025
ColorEffect=0
ContrastAmount=0.1
ContrastEffect=0
Enabled=
IntensityAmount=0
IntensityEffect=0
"""


def emit_kde(palette):
    p = palette
    ref = p["_by_name"]
    k = p["kde"]

    def dec(name):
        return to_rgb_dec(ref[name])

    accent = k["accent"]
    accent_text = k.get("accentText", accent)
    hover = k["accentHover"]
    selection = k["selectionBackground"]
    selection_alt = k["selectionAlternateBackground"]
    selection_text = k["selectionText"]

    def group(background, alternate, text=None, inactive=None):
        text = text or k["text"]
        inactive = inactive or k["textInactive"]
        return "\n".join([
            f"BackgroundAlternate={dec(alternate)}",
            f"BackgroundNormal={dec(background)}",
            f"DecorationFocus={dec(accent)}",
            f"DecorationHover={dec(hover)}",
            f"ForegroundActive={dec(accent_text)}",
            f"ForegroundInactive={dec(inactive)}",
            f"ForegroundLink={dec(k['link'])}",
            f"ForegroundNegative={dec(k['negative'])}",
            f"ForegroundNeutral={dec(k['neutral'])}",
            f"ForegroundNormal={dec(text)}",
            f"ForegroundPositive={dec(k['positive'])}",
            f"ForegroundVisited={dec(k['visited'])}",
        ])

    def selection_group():
        return "\n".join([
            f"BackgroundAlternate={dec(selection_alt)}",
            f"BackgroundNormal={dec(selection)}",
            f"DecorationFocus={dec(accent)}",
            f"DecorationHover={dec(hover)}",
            f"ForegroundActive={dec(selection_text)}",
            f"ForegroundInactive={dec(selection_text)}",
            f"ForegroundLink={dec(selection_text)}",
            f"ForegroundNegative={dec(k['negative'])}",
            f"ForegroundNeutral={dec(k['neutral'])}",
            f"ForegroundNormal={dec(selection_text)}",
            f"ForegroundPositive={dec(k['positive'])}",
            f"ForegroundVisited={dec(selection_text)}",
        ])

    groups = [
        ("[Colors:Button]", group(k["chrome"], k["window"])),
        ("[Colors:Complementary]", group(k["chrome"], k["deep"])),
        ("[Colors:Header]", group(k["chrome"], k["window"])),
        ("[Colors:Header][Inactive]", group(k["headerInactiveBackground"], k["headerInactiveAlternate"],
                                            text=k["headerInactiveText"], inactive=k["headerInactiveTextInactive"])),
        ("[Colors:Selection]", selection_group()),
        ("[Colors:Tooltip]", group(k["deep"], k["chrome"])),
        ("[Colors:View]", group(k["window"], k["chrome"])),
        ("[Colors:Window]", group(k["window"], k["chrome"])),
    ]

    wm = "\n".join([
        f"activeBackground={dec(k['wmActiveBackground'])}",
        f"activeBlend={dec(k['wmActiveBlend'])}",
        f"activeForeground={dec(k['wmActiveForeground'])}",
        f"inactiveBackground={dec(k['wmInactiveBackground'])}",
        f"inactiveBlend={dec(k['wmInactiveBlend'])}",
        f"inactiveForeground={dec(k['wmInactiveForeground'])}",
    ])

    lines = [f"[General]\nName={p['name']}\nColorScheme={p['name']}\nshadeSortColumn=false", ""]
    lines += [f"[KDE]\ncontrast={k.get('contrast', 4)}", ""]
    for title, body in groups:
        lines += [title, body, ""]
    lines += ["[WM]", wm, ""]
    text = "\n".join(lines) + "\n" + COLOR_EFFECT_DISABLED + "\n" + COLOR_EFFECT_INACTIVE

    out = EXPORTS / "kde" / f"{p['name']}.colors"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


# ---------- Kvantum ----------

def emit_kvantum(palette):
    p = palette
    ref = p["_by_name"]
    k = p["kvantum"]
    src = Path(k["baseTheme"]).expanduser()
    color_map = {rgb.lstrip("#").lower(): target for rgb, target in k["colorMap"].items()}

    def recolor(match):
        rgb, alpha = match.group(1).lower(), match.group(2) or ""
        target = color_map.get(rgb)
        if target is None:
            return match.group(0)
        return "#" + ref[target].lstrip("#") + alpha

    text = re.sub(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?", recolor, src.read_text())

    named = {name.lower(): "#" + ref[target].lstrip("#")
             for name, target in k.get("namedColorMap", {}).items()}

    def recolor_named(match):
        return named.get(match.group(1).lower(), match.group(0))
    text = re.sub(r"(?<=color=)([a-zA-Z]+)\b", recolor_named, text)

    out_dir = EXPORTS / "kvantum" / p["name"]
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{p['name']}.kvconfig"
    out.write_text(text)

    svg = src.parent / (src.stem + ".svg")
    if svg.exists():
        svg_map = {rgb.lower(): "#" + ref[target].lstrip("#") for rgb, target in k.get("svgColorMap", {}).items()}

        def sub(match):
            return svg_map.get(match.group(0).lower(), match.group(0))
        svg_text = re.sub(r"#[0-9a-fA-F]{6}", sub, svg.read_text())
        (out_dir / f"{p['name']}.svg").write_text(svg_text)
    return out


# ---------- Plasma theme ----------

def emit_plasma_theme(palette):
    p = palette
    ref = p["_by_name"]
    k = p["plasmaTheme"]
    src = Path(k["baseTheme"]).expanduser()
    svg_map = {rgb.lower(): "#" + ref[target].lstrip("#") for rgb, target in k["svgColorMap"].items()}
    file_maps = {rel: {rgb.lower(): "#" + ref[target].lstrip("#") for rgb, target in m.items()}
                 for rel, m in k.get("svgFileColorMap", {}).items()}
    token_maps = {rel: {tok: "#" + ref[target].lstrip("#") for tok, target in m.items()}
                  for rel, m in k.get("svgFileRecolor", {}).items()}
    scrim = k.get("panelScrim") or {}
    scrim_files = set(scrim.get("files", []))
    scrim_from = scrim.get("from", "")
    scrim_to = f"fill:{ref[scrim['color']]};opacity:{scrim.get('opacity', 1)}" if scrim else ""

    def apply_scrim(text, rel):
        if rel in scrim_files and scrim_from and scrim_from in text:
            return text.replace(scrim_from, scrim_to)
        return text

    def recolor(text, extra=None):
        merged = svg_map | (extra or {})

        def sub(match):
            return merged.get(match.group(0).lower(), match.group(0))
        return re.sub(r"#[0-9a-fA-F]{6}", sub, text)

    out_dir = EXPORTS / "plasma" / p["name"]
    if out_dir.exists():
        shutil.rmtree(out_dir)
    for src_file in sorted(src.rglob("*")):
        if src_file.is_dir():
            continue
        rel = src_file.relative_to(src)
        if rel.name in k["dropFiles"]:
            continue
        dst = out_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src_file.suffix == ".svgz":
            text = gzip.decompress(src_file.read_bytes()).decode("utf-8")
            text = recolor(text, file_maps.get(rel.as_posix()))
            for tok, col in token_maps.get(rel.as_posix(), {}).items():
                text = text.replace(tok, col)
            text = apply_scrim(text, rel.as_posix())
            dst.write_bytes(gzip.compress(text.encode("utf-8")))
        elif src_file.suffix == ".svg":
            text = recolor(src_file.read_text(), file_maps.get(rel.as_posix()))
            text = apply_scrim(text, rel.as_posix())
            dst.write_text(text)
        elif src_file.name == "metadata.desktop":
            text = re.sub(r"^Name=.*$", f"Name={p['name']}", src_file.read_text(), flags=re.M)
            text = re.sub(r"^X-KDE-PluginInfo-Name=.*$", f"X-KDE-PluginInfo-Name={p['name']}", text, flags=re.M)
            text = re.sub(r"\[Wallpaper\]\n(?:default\w+=.*\n?)*", "", text)
            dst.write_text(text)
        else:
            shutil.copy(src_file, dst)

    meta = {
        "KPlugin": {
            "Authors": [{"Email": "vinceliuice@hotmail.com", "Name": "Vinceliuice"}],
            "EnabledByDefault": True,
            "Id": p["name"],
            "License": "LGPL",
            "Name": p["name"],
            "Version": json.loads((ROOT / "package.json").read_text())["version"],
        },
        "X-Plasma-API": "5.0",
    }
    (out_dir / "metadata.json").write_text(json.dumps(meta, indent=4) + "\n")
    return out_dir


# ---------- opencode ----------

def emit_opencode(palette):
    p = palette
    ref = p["_by_name"]
    oc = p["opencode"]

    defs = {name: ref[pal] for name, pal in oc["defs"].items()}
    theme = {}
    for key, value in oc["theme"].items():
        theme[key] = defs[value] if value in defs else (ref[value] if value in ref else value)

    doc = {
        "$schema": "https://opencode.ai/theme.json",
        "defs": defs,
        "theme": theme,
    }
    out = EXPORTS / "opencode" / "magnolia.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent="\t") + "\n")
    return out


# ---------- T3 Code ----------

def t3_color(ref, value):
    """Resolve 'name' or 'name/aa' (two-digit hex alpha) against a name->hex map."""
    name, _, alpha = value.partition("/")
    return ref[name] + alpha


def emit_t3code(palette):
    p = palette
    t3 = p["t3code"]
    dark, light = p["_by_name"], p["_light_by_name"]

    def var_block(selector, ref, mode):
        lines = [f"  --magnolia-{key}: {t3_color(ref, v[mode])};" for key, v in t3["cssVars"].items()]
        return selector + " {\n" + "\n".join(lines) + "\n}\n"

    css = (var_block(":root:not(.dark)", light, "light") + var_block(".dark", dark, "dark")
           + "\n" + T3CODE_CSS_PATH.read_text())
    colors = {role: t3_color(dark, v) for role, v in t3["dark"].items()}
    doc = {
        "name": t3["name"],
        "appearance": "dark",
        "canvas": colors["canvas"],
        "accent": colors["accent"],
        "colors": colors,
        "variants": {"light": {role: t3_color(light, v) for role, v in t3["light"].items()}},
        "css": css,
    }
    out = EXPORTS / "t3code" / f"{t3['id']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent="\t") + "\n")
    return out


# ---------- Mailspring ----------

def emit_mailspring(palette):
    p = palette
    ref = p["_by_name"]
    k = p["mailspring"]

    def c(name):
        return "#" + ref[name].lstrip("#")

    less = f"""@import 'base/ui-variables';

@gray-base: #ffffff;
@gray-darker: darken(@gray-base, 13.5%);
@gray-dark: darken(@gray-base, 20%);
@gray: darken(@gray-base, 33.5%);
@gray-light: darken(@gray-base, 46.7%);
@gray-lighter: darken(@gray-base, 92.5%);
@white: {c(k['deep'])};

@accent-primary: {c(k['accent'])};
@background-primary: {c(k['backgroundPrimary'])};
@background-off-primary: {c(k['backgroundPrimary'])};
@background-secondary: {c(k['backgroundSecondary'])};
@background-tertiary: {c(k['backgroundTertiary'])};

@border-color-primary: lighten(@background-primary, 10%);
@border-color-secondary: lighten(@background-secondary, 10%);
@border-color-tertiary: lighten(@background-tertiary, 10%);
@border-color-divider: @border-color-secondary;

@text-color: {c(k['text'])};
@text-color-subtle: fadeout(@text-color, 20%);
@text-color-very-subtle: fadeout(@text-color, 40%);
@text-color-inverse: {c(k['textInverse'])};
@text-color-inverse-subtle: fadeout(@text-color-inverse, 20%);
@text-color-inverse-very-subtle: fadeout(@text-color-inverse, 50%);
@text-color-heading: {c(k['text'])};
@component-active-bg: @text-color;

@text-color-link: @accent-primary;
@text-color-link-hover: @accent-primary-dark;
@text-color-link-active: @accent-primary-dark;

@btn-default-bg-color: lighten(@background-primary, 5%);
@btn-border-color: fadeout(@text-color, 65%);
@dropdown-default-bg-color: {c(k['backgroundSecondary'])};

@input-bg: {c(k['backgroundSecondary'])};
@input-border: @border-color-divider;

@list-bg: {c(k['backgroundSecondary'])};
@list-border: {c(k['backgroundTertiary'])};
@list-selected-color: @text-color-inverse;
@list-focused-color: @text-color;

@toolbar-background-color: {c(k['backgroundPrimary'])};
@panel-background-color: {c(k['backgroundPrimary'])};

.thread-icon:not(.thread-icon-unread):not(.thread-icon-star) {{
  filter: invert(100%);
}}
img.content-dark {{
  filter: invert(100%);
}}
img.content-light {{
  filter: invert(100%);
}}

.mail-label {{
  filter: contrast(110%) brightness(85%);
}}

.thread-list .list-item:not(.unread):not(.selected):not(.focused) {{
  color: {c(k['textMuted'])};
}}

.sheet-toolbar {{
  box-shadow: none;
  border-bottom: none;
}}
.sheet-toolbar-container {{
  background: @panel-background-color;
}}
body.is-blurred .sheet-toolbar-container {{
  background: {c(k['deep'])};
}}
"""
    pkg = {
        "name": "ui-magnolia",
        "displayName": "Magnolia",
        "theme": "ui",
        "version": json.loads((ROOT / "package.json").read_text())["version"],
        "description": "Magnolia dark theme for Mailspring",
        "license": "GPL-3.0",
        "engines": {"mailspring": "*"},
        "private": True,
    }
    out_dir = EXPORTS / "mailspring" / pkg["name"]
    (out_dir / "styles").mkdir(parents=True, exist_ok=True)
    (out_dir / "package.json").write_text(json.dumps(pkg, indent=2) + "\n")
    (out_dir / "styles" / "ui-variables.less").write_text(less)
    return out_dir


# ---------- GTK theme ----------

def recolor_png(data, png_map):
    """Remap exact RGB values in a non-interlaced 8-bit PNG (colortype 2/6).

    Returns None when the format is not supported; the caller keeps the file as-is.
    """
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, idat, width, height, ct, depth, interlace = 8, b"", 0, 0, 0, 0, 0
    chunks = []
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        ctype = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            width, height, depth, ct = int.from_bytes(body[0:4], "big"), int.from_bytes(body[4:8], "big"), body[8], body[9]
            interlace = body[12]
        elif ctype == b"IDAT":
            idat += body
        elif ctype == b"IEND":
            break
        chunks.append((ctype, body))
        pos += 12 + length
    if depth != 8 or ct not in (2, 6) or interlace != 0 or not idat:
        return None
    channels = 3 if ct == 2 else 4
    raw = bytearray(zlib.decompress(idat))
    stride = width * channels
    if len(raw) < height * (stride + 1):
        return None

    def paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

    prev = bytearray(stride)
    decoded = []
    for y in range(height):
        off = y * (stride + 1)
        ftype, cur = raw[off], bytearray(raw[off + 1:off + 1 + stride])
        for x in range(stride):
            a = cur[x - channels] if x >= channels else 0
            b = prev[x]
            c = prev[x - channels] if x >= channels else 0
            if ftype == 1:
                cur[x] = (cur[x] + a) & 0xFF
            elif ftype == 2:
                cur[x] = (cur[x] + b) & 0xFF
            elif ftype == 3:
                cur[x] = (cur[x] + (a + b) // 2) & 0xFF
            elif ftype == 4:
                cur[x] = (cur[x] + paeth(a, b, c)) & 0xFF
        decoded.append(cur)
        prev = cur
    rows = []
    for cur in decoded:
        for x in range(0, stride, channels):
            mapped = png_map.get(tuple(cur[x:x + 3]))
            if mapped:
                cur[x:x + 3] = bytes(mapped)
        rows.append(b"\x00" + bytes(cur))
    body = zlib.compress(b"".join(rows), 9)

    def chunk(ctype, payload):
        return len(payload).to_bytes(4, "big") + ctype + payload + zlib.crc32(ctype + payload).to_bytes(4, "big")

    out = [data[:8]]
    for ctype, payload in chunks:
        if ctype == b"IDAT":
            continue
        if ctype == b"IEND":
            continue
        out.append(chunk(ctype, payload))
    out.append(chunk(b"IDAT", body))
    out.append(chunk(b"IEND", b""))
    return b"".join(out)


def emit_gtk_theme(palette):
    p = palette
    ref = p["_by_name"]
    k = p["gtkTheme"]
    src = Path(k["baseTheme"]).expanduser()
    css_map = {rgb.lower(): "#" + ref[target].lstrip("#") for rgb, target in k["cssColorMap"].items()}
    def rgb_tuple(rgb):
        return tuple(int(rgb.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))

    png_map = {rgb_tuple(rgb): rgb_tuple(ref[target]) for rgb, target in k["cssColorMap"].items()}
    png_map.update({rgb_tuple(rgb): rgb_tuple(ref[target]) for rgb, target in k.get("pngColorMap", {}).items()})

    def recolor(text):
        def sub(match):
            return css_map.get(match.group(0).lower(), match.group(0))
        text = re.sub(r"#([0-9a-fA-F]{6})\b", sub, text)
        if k.get("accentColor"):
            text = re.sub(r"(@define-color accent_color )#[0-9a-fA-F]{6};",
                          lambda m: m.group(1) + "#" + ref[k["accentColor"]].lstrip("#") + ";", text)
        return text

    out_dir = EXPORTS / "gtk" / p["name"]
    if out_dir.exists():
        shutil.rmtree(out_dir)
    for src_file in sorted(src.rglob("*")):
        if src_file.is_dir():
            continue
        dst = out_dir / src_file.relative_to(src)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src_file.suffix == ".png":
            recolored = recolor_png(src_file.read_bytes(), png_map) if png_map else None
            if recolored is None:
                shutil.copy(src_file, dst)
            else:
                dst.write_bytes(recolored)
        elif src_file.name == "index.theme":
            text = src_file.read_text()
            text = re.sub(r"^Name=.*$", f"Name={p['name']}", text, flags=re.M)
            text = re.sub(r"^Comment=.*$", f"Comment={p['name']} GTK theme", text, flags=re.M)
            text = re.sub(r"^GtkTheme=.*$", f"GtkTheme={p['name']}", text, flags=re.M)
            text = re.sub(r"^MetacityTheme=.*$", f"MetacityTheme={p['name']}", text, flags=re.M)
            dst.write_text(text)
        elif src_file.suffix in (".css", ".svg", ".rc", ".xml", ".xpm") or src_file.name == "gtkrc":
            dst.write_text(recolor(src_file.read_text(errors="replace")))
        else:
            shutil.copy(src_file, dst)
    return out_dir


# ---------- README palette table ----------

GROUPS = [
    ("Backgrounds", ["background", "window", "paper-edge"]),
    ("Text & neutrals", ["fg", "text", "text-soft", "fg.bone", "text-second", "text-faint", "fg.rose", "window-border",
                         "spinner-trail"]),
    ("Accents", ["red", "mint", "green", "blush", "gold", "sand", "peach", "punch", "dusk", "lilac", "taupe",
                 "cream", "petal", "maroon", "sky", "azure", "periwinkle", "rosewater", "flamingo",
                 "comment", "rust", "ember"]),
    ("Chart series", ["series-1", "series-2", "series-3", "series-4", "series-5", "series-6"]),
]


LIGHT_GROUPS = [
    ("Backgrounds", ["background", "window", "paper", "paper-edge"]),
    ("Text & neutrals", ["text", "text-soft", "text-second", "text-faint", "window-border", "spinner-trail"]),
    ("Accents", ["accent-soft", "accent-mark", "link-mark", "rose", "red-light", "sand", "jade", "sky",
                 "lilac", "ember"]),
    ("Syntax", ["hl-comment", "hl-keyword", "hl-control", "hl-operator", "hl-string", "hl-escape",
                "hl-function", "hl-parameter", "hl-preprocessor", "hl-tag", "hl-punctuation"]),
    ("Chart series", ["series-1", "series-2", "series-3", "series-4", "series-5", "series-6"]),
    ("Terminal (ANSI only)", ["cyan-bright"]),
]


def terminal_group(palette):
    """ANSI-only colors: referenced by the ansi mapping but not shown in other groups."""
    listed = {name for _, names in GROUPS for name in names}
    seen = []
    for key in ("normal", "bright"):
        for name in palette["ansi"][key]:
            if name not in listed and name not in seen:
                seen.append(name)
    return ("Terminal (ANSI only)", seen)


def emit_readme(palette):
    p = palette
    ref = p["_by_name"]
    rows = ["| Color | Hex | Role |", "| --- | --- | --- |"]
    for title, names in list(GROUPS) + [terminal_group(p)]:
        rows.append(f"| **{title}** | | |")
        for name in names:
            entry = p["colors"][name]
            rows.append(f"| `{name}` | `{entry['hex']}` | {entry['role']} |")

    ansi_names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    rows += ["", "Terminal mapping (ANSI 16, shared by the VS Code terminal, Konsole and Ghostty exports):",
             "", "| Slot | Color | Hex |", "| --- | --- | --- |"]
    for i, slot in enumerate(ansi_names):
        for variant, key in ((str(i), "normal"), (f"{i + 8} (bright {slot})", "bright")):
            name = p["ansi"][key][i]
            rows.append(f"| {variant} | `{name}` | `{ref[name]}` |")

    rows += ["", "### Light palette", "",
             "The light appearance. Each light color names the dark color it stands for. "
             "The values first came from the light theme of the hipony blog.",
             "", "| Color | Hex | Role | Pairs with |", "| --- | --- | --- | --- |"]
    listed = [name for _, names in LIGHT_GROUPS for name in names]
    assert sorted(listed) == sorted(p["light"]), "LIGHT_GROUPS must list every light color once"
    for title, names in LIGHT_GROUPS:
        rows.append(f"| **{title}** | | | |")
        for name in names:
            entry = p["light"][name]
            pairs = f"`{entry['pairs']}`" if "pairs" in entry else ""
            rows.append(f"| `{name}` | `{entry['hex']}` | {entry['role']} | {pairs} |")

    rows += ["", "Light terminal mapping (ANSI 16, used by the light VS Code theme):",
             "", "| Slot | Color | Hex |", "| --- | --- | --- |"]
    for i, slot in enumerate(ansi_names):
        for variant, key in ((str(i), "normal"), (f"{i + 8} (bright {slot})", "bright")):
            name = p["ansiLight"][key][i]
            rows.append(f"| {variant} | `{name}` | `{p['_light_by_name'][name]}` |")

    table = "\n".join(rows)

    readme = README_PATH.read_text()
    pattern = re.compile(re.escape(README_START) + r".*?" + re.escape(README_END), re.S)
    replacement = f"{README_START}\n\n{table}\n\n{README_END}"
    if pattern.search(readme):
        readme = pattern.sub(lambda _: replacement, readme, count=1)
    else:
        print(f"README: markers not found, palette table NOT written (add {README_START}/{README_END})")
        return None
    README_PATH.write_text(readme)
    return README_PATH


def main():
    palette = load_palette()
    ok = lint(palette)
    ok = lint_vscode_keys(palette) and ok
    konsole = emit_konsole(palette)
    ghostty = emit_ghostty(palette)
    kde = emit_kde(palette)
    kvantum = emit_kvantum(palette)
    plasma = emit_plasma_theme(palette)
    gtk = emit_gtk_theme(palette)
    oc = emit_opencode(palette)
    ms = emit_mailspring(palette)
    t3 = emit_t3code(palette)
    light_theme = emit_vscode_light(palette)
    ok = lint_vscode_light(palette) and ok
    readme = emit_readme(palette)
    ok = lint_exports(palette) and ok
    print(f"WROTE: {konsole.relative_to(ROOT)}, {ghostty.relative_to(ROOT)}, {kde.relative_to(ROOT)}, {oc.relative_to(ROOT)}")
    print(f"WROTE: {ms.relative_to(ROOT)}, {t3.relative_to(ROOT)}, {light_theme.relative_to(ROOT)}")
    print(f"WROTE: {kvantum.relative_to(ROOT)}, {plasma.relative_to(ROOT)}, {gtk.relative_to(ROOT)}")
    if readme:
        print(f"WROTE: {readme.relative_to(ROOT)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
