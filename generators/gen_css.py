import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKENS = ROOT / "tokens" / "talune.tokens.json"
FONTS = ROOT / "assets" / "fonts"
OUT = ROOT / "generated"

PX_PER_REM = 16
TINT_ALPHA = 0.1
STROKE_ALPHA = 0.5
FONT_WEIGHT_RANGE = "100 900"
TINT_ONLY_COLORS = ("accent",)
TINT_STROKE_COLORS = ("qualityHiRes", "qualityLossless", "qualityLow", "qualityMaster")
FONT_STACKS = (
    ("bodyFont", "body", "sans-serif"),
    ("displayFont", "display", "sans-serif"),
    ("fallback", "fallback", "sans-serif"),
    ("monoFallback", "mono-fallback", "monospace"),
    ("monoFont", "mono", "monospace"),
)
FONT_FAMILY_ORDER = ("displayFont", "bodyFont", "monoFont", "monoFallback", "fallback")
TYPE_FLAT_KINDS = ("size", "weight", "lineHeight", "tracking")
LINEAR_FROM_SRGB = (
    (0.4122214708, 0.5363325363, 0.0514459929),
    (0.2119034982, 0.6806995451, 0.1073969566),
    (0.0883024619, 0.2817188376, 0.6299787005),
)
OKLAB_FROM_LMS = (
    (0.2104542553, 0.7936177850, -0.0040720468),
    (1.9779984951, -2.4285922050, 0.4505937099),
    (0.0259040371, 0.7827717662, -0.8086757660),
)


def load():
    return json.loads(TOKENS.read_text(encoding="utf-8"))


def kebab(name):
    return "".join(("-" + char.lower()) if char.isupper() else char for char in name)


def decimal(value, places):
    return f"{value:.{places}f}".rstrip("0").rstrip(".")


def rem(value):
    return f"{decimal(value / PX_PER_REM, 4)}rem"


def length(value):
    if value == 0:
        return "0"
    if value % 2 == 0:
        return rem(value)
    return f"{value}px"


def var_lines(entries, indent="  "):
    return [f"{indent}{name}: {value};" for name, value in entries]


def hex_parts(value):
    digits = value.lstrip("#")
    alpha = 1.0
    if len(digits) == 8:
        alpha = int(digits[6:8], 16) / 255.0
        digits = digits[:6]
    rgb = tuple(int(digits[index:index + 2], 16) for index in (0, 2, 4))
    return rgb, alpha


def rgba(value, alpha):
    (r, g, b), _ = hex_parts(value)
    return f"rgba({r}, {g}, {b}, {alpha})"


def linear_channel(channel):
    channel /= 255.0
    if channel <= 0.04045:
        return channel / 12.92
    return ((channel + 0.055) / 1.055) ** 2.4


def oklch(value, alpha_override=None):
    (r, g, b), alpha = hex_parts(value)
    if alpha_override is not None:
        alpha = alpha_override
    linear = (linear_channel(r), linear_channel(g), linear_channel(b))
    lms = [sum(row[column] * linear[column] for column in range(3)) for row in LINEAR_FROM_SRGB]
    roots = [entry ** (1.0 / 3.0) for entry in lms]
    lab = [sum(row[column] * roots[column] for column in range(3)) for row in OKLAB_FROM_LMS]
    chroma = math.hypot(lab[1], lab[2])
    hue = math.degrees(math.atan2(lab[2], lab[1])) % 360
    chroma_text = decimal(chroma, 4)
    hue_text = "0" if chroma_text == "0" else decimal(hue, 2)
    body = f"oklch({decimal(lab[0] * 100.0, 2)}% {chroma_text} {hue_text}"
    if alpha < 1.0:
        body += f" / {decimal(alpha, 2)}"
    return body + ")"


def derived_colors(colors):
    derived = [(kebab(key) + "-tint", colors[key], TINT_ALPHA) for key in TINT_ONLY_COLORS]
    for key in TINT_STROKE_COLORS:
        derived.append((kebab(key) + "-tint", colors[key], TINT_ALPHA))
        derived.append((kebab(key) + "-stroke", colors[key], STROKE_ALPHA))
    return derived


def color_hex_vars(colors):
    base = sorted((kebab(key), value) for key, value in colors.items())
    entries = [(f"--tl-color-{name}", value) for name, value in base]
    entries += [(f"--tl-color-{name}", rgba(value, alpha)) for name, value, alpha in derived_colors(colors)]
    return entries


def color_oklch_vars(colors):
    base = sorted((kebab(key), value) for key, value in colors.items())
    entries = [(f"--tl-color-{name}", oklch(value)) for name, value in base]
    entries += [(f"--tl-color-{name}", oklch(value, alpha)) for name, value, alpha in derived_colors(colors)]
    return entries


def measure_vars(group, prefix):
    entries = sorted((kebab(key), value) for key, value in group.items())
    return [(f"--tl-{prefix}-{name}", length(value)) for name, value in entries]


def motion_vars(group):
    entries = sorted((kebab(key), value) for key, value in group.items())
    return [(f"--tl-motion-{name}", f"{value}ms" if isinstance(value, int) else str(value)) for name, value in entries]


def elevation_vars(group):
    return [(f"--tl-elevation-{key}", str(group[key])) for key in sorted(group)]


def z_vars(group):
    entries = sorted((kebab(key), value) for key, value in group.items())
    return [(f"--tl-z-{name}", str(value)) for name, value in entries]


def opacity_vars(group):
    entries = sorted((kebab(key), value) for key, value in group.items())
    return [(f"--tl-opacity-{name}", str(value)) for name, value in entries]


def fluid_size(style, breakpoints):
    min_px = style["mobileSize"]
    max_px = style["size"]
    lower = breakpoints["mediumMin"]
    upper = breakpoints["expandedMin"]
    span = upper - lower
    slope_vw = (max_px - min_px) * 100 / span
    intercept_rem = (min_px - (max_px - min_px) * lower / span) / PX_PER_REM
    return (
        f"clamp({rem(min_px)}, "
        f"calc({decimal(intercept_rem, 4)}rem + {decimal(slope_vw, 4)}vw), "
        f"{rem(max_px)})"
    )


def style_vars(styles, breakpoints):
    entries = []
    fluid_line_heights = []
    for name in sorted(styles, key=kebab):
        style = styles[name]
        prefix = f"--tl-type-{kebab(name)}"
        if style.get("case") == "upper":
            entries.append((f"{prefix}-transform", "uppercase"))
        if "family" in style:
            entries.append((f"{prefix}-font", f"var(--tl-font-{style['family']})"))
        line_height = decimal(style["lineHeight"] / style["size"], 4)
        entries.append((f"{prefix}-line-height", line_height))
        if "mobileSize" in style:
            mobile_ratio = decimal(style["mobileLineHeight"] / style["mobileSize"], 4)
            if mobile_ratio != line_height:
                entries.append((f"{prefix}-line-height-mobile", mobile_ratio))
                fluid_line_heights.append(name)
        if "mobileSize" in style and style["mobileSize"] != style["size"]:
            entries.append((f"{prefix}-size", fluid_size(style, breakpoints)))
        else:
            entries.append((f"{prefix}-size", rem(style["size"])))
        if style.get("tabular"):
            entries.append((f"{prefix}-variant", "tabular-nums"))
        entries.append((f"{prefix}-tracking", f"{decimal(style['tracking'], 4)}em"))
        entries.append((f"{prefix}-weight", str(style["weight"])))
    return entries, fluid_line_heights


def flat_type_vars(flat):
    entries = []
    for kind in TYPE_FLAT_KINDS:
        keys = sorted((key for key in flat if key.startswith(kind)), key=kebab)
        for key in keys:
            text = rem(flat[key]) if kind == "size" else str(flat[key])
            entries.append((f"--tl-type-{kebab(key)}", text))
    return entries


def font_stack_vars(flat):
    ordered = sorted(FONT_STACKS, key=lambda stack: stack[0])
    return [(f"--tl-font-{suffix}", f'"{flat[key]}", {generic}') for key, suffix, generic in ordered]


def font_face_blocks(family):
    folder = FONTS / family.lower().replace(" ", "-")
    compact = family.replace(" ", "")
    faces = (
        ("normal", folder / f"{compact}-VariableFont_wght.ttf"),
        ("italic", folder / f"{compact}-Italic-VariableFont_wght.ttf"),
    )
    blocks = []
    for style, path in faces:
        if not path.exists():
            raise SystemExit(f"fonte ausente: {path}")
        blocks.append([
            "@font-face {",
            f'  font-family: "{family}";',
            f"  font-style: {style};",
            f"  font-weight: {FONT_WEIGHT_RANGE};",
            "  font-display: swap;",
            f'  src: url("/fonts/{folder.name}/{path.name}") format("truetype");',
            "}",
        ])
    return blocks


def write_tokens_css(data):
    version = data["meta"]["version"]
    lines = [
        f"/* Talune Design - tokens CSS v{version} - gerado por generators/gen_css.py */",
        "",
        ":root {",
        "  color-scheme: dark;",
        "  --tl-atmosphere: none;",
        "",
        *var_lines(color_hex_vars(data["color"])),
        "",
        *var_lines(measure_vars(data["space"], "space")),
        "",
        *var_lines(measure_vars(data["radius"], "radius")),
        "",
        *var_lines(motion_vars(data["motion"])),
        "",
        *var_lines(elevation_vars(data["elevation"])),
        "",
        *var_lines(measure_vars(data["size"], "size")),
        "",
        *var_lines(z_vars(data["z"])),
        "",
        *var_lines(opacity_vars(data["opacity"])),
        "}",
        "",
        "@supports (color: oklch(0% 0 0)) {",
        "  :root {",
        *var_lines(color_oklch_vars(data["color"]), "    "),
        "  }",
        "}",
        "",
        "@media (forced-colors: active), (prefers-reduced-transparency: reduce) {",
        "  :root {",
        "    --tl-atmosphere: none !important;",
        "  }",
        "}",
    ]
    (OUT / "tokens.css").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_fonts_css(data):
    version = data["meta"]["version"]
    flat = {key: value for key, value in data["type"].items() if key != "styles"}
    families = list(dict.fromkeys(flat[key] for key in FONT_FAMILY_ORDER))
    style_entries, fluid_line_heights = style_vars(data["type"]["styles"], data["breakpoints"])
    lines = [
        f"/* Talune Design - tipografia CSS v{version} - gerado por generators/gen_css.py */",
        "",
    ]
    for family in families:
        for block in font_face_blocks(family):
            lines.extend(block)
            lines.append("")
    lines.append(":root {")
    lines.extend(var_lines(font_stack_vars(flat)))
    lines.append("")
    lines.extend(var_lines(flat_type_vars(flat)))
    lines.append("")
    lines.extend(var_lines(style_entries))
    lines.append("}")
    lines.append("")
    lines.append(f"@media (max-width: {data['breakpoints']['compactMax']}px) {{")
    lines.append("  :root {")
    for name in sorted(fluid_line_heights, key=kebab):
        style_name = kebab(name)
        lines.append(
            f"    --tl-type-{style_name}-line-height: var(--tl-type-{style_name}-line-height-mobile);"
        )
    lines.append("  }")
    lines.append("}")
    (OUT / "fonts.css").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    data = load()
    write_tokens_css(data)
    write_fonts_css(data)
    print(f"artefatos em {OUT}: tokens.css fonts.css")


if __name__ == "__main__":
    main()
