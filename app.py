import random
import colorsys
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

PALETTE_SIZE = 5
LIGHTNESS_SHIFT = 0.2
MIN_LIGHTNESS = 0.1
MAX_LIGHTNESS = 0.9


def clamp(v: float) -> int:
    return int(min(255, max(0, round(v))))


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    try:
        hex_color = hex_color.strip().lstrip("#")
        if len(hex_color) != 6:
            raise ValueError
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    except (ValueError, IndexError):
        return (204, 204, 204)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*(clamp(c) for c in rgb))


def rgb_to_hsl(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    r, g, b = [c / 255 for c in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s, l


def hsl_to_rgb(hsl: tuple[float, float, float]) -> tuple[int, int, int]:
    h, s, l = hsl
    r, g, b = colorsys.hls_to_rgb(h / 360, l, s)
    return (
        clamp(r * 255),
        clamp(g * 255),
        clamp(b * 255),
    )


def text_color(rgb: tuple[int, int, int]) -> str:
    brightness = (rgb[0] * 299 + rgb[1] * 587 + rgb[2] * 114) / 1000
    return "#000000" if brightness > 128 else "#ffffff"


def random_palette():
    return [
        (
            random.randrange(360),
            random.uniform(0.3, 0.9),
            random.uniform(0.3, 0.9),
        )
        for _ in range(PALETTE_SIZE)
    ]


def build_palette(mode: str, h: float, s: float, l: float):
    lighter = min(MAX_LIGHTNESS, l + LIGHTNESS_SHIFT)
    darker = max(MIN_LIGHTNESS, l - LIGHTNESS_SHIFT)

    generators = {
        "analogous": lambda: [
            ((h - 60) % 360, s, l),
            ((h - 30) % 360, s, l),
            (h, s, l),
            ((h + 30) % 360, s, l),
            ((h + 60) % 360, s, l),
        ],
        "complementary": lambda: [
            (h, s, lighter),
            (h, s, l),
            (h, s, darker),
            ((h + 180) % 360, s, l),
            ((h + 180) % 360, s, darker),
        ],
        "triadic": lambda: [
            (h, s, l),
            (h, s, lighter),
            ((h + 120) % 360, s, l),
            ((h + 240) % 360, s, l),
            ((h + 240) % 360, s, darker),
        ],
    }

    return generators.get(mode, random_palette)()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json(silent=True) or {}

    mode = data.get("mode", "random")
    base_hex = data.get("base_color") or f"#{random.randint(0, 0xFFFFFF):06x}"

    locked = set(data.get("locked_indices", []))
    current = data.get("current_colors", [])

    h, s, l = rgb_to_hsl(hex_to_rgb(base_hex))
    palette_hsl = build_palette(mode, h, s, l)

    palette = []

    for i, color_hsl in enumerate(palette_hsl):
        if i in locked and i < len(current):
            rgb = hex_to_rgb(current[i])
        else:
            rgb = hsl_to_rgb(color_hsl)

        palette.append({
            "hex": rgb_to_hex(rgb),
            "rgb": f"rgb({rgb[0]}, {rgb[1]}, {rgb[2]})",
            "text_color": text_color(rgb),
            "locked": i in locked,
        })

    return jsonify(palette)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
