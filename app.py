import os
from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

def clamp(v):
    return max(0, min(255, int(round(v))))

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    if len(hex_color) != 6:
        hex_color = 'cccccc' # Fallback
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb):
    return '#{:02x}{:02x}{:02x}'.format(clamp(rgb[0]), clamp(rgb[1]), clamp(rgb[2]))

def rgb_to_hsl(rgb):
    r, g, b = [clamp(x) / 255.0 for x in rgb]
    cmax = max(r, g, b)
    cmin = min(r, g, b)
    diff = cmax - cmin
    
    if diff == 0:
        h = 0
    elif cmax == r:
        h = (60 * ((g - b) / diff) + 360) % 360
    elif cmax == g:
        h = (60 * ((b - r) / diff) + 120) % 360
    elif cmax == b:
        h = (60 * ((r - g) / diff) + 240) % 360
    else:
        h = 0
        
    l = (cmax + cmin) / 2
    
    if diff == 0:
        s = 0
    else:
        s = diff / (1 - abs(2 * l - 1))
        
    return h, s, l

def hsl_to_rgb(hsl):
    h, s, l = hsl
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2
    
    if 0 <= h < 60:
        r, g, b = c, x, 0
    elif 60 <= h < 120:
        r, g, b = x, c, 0
    elif 120 <= h < 180:
        r, g, b = 0, c, x
    elif 180 <= h < 240:
        r, g, b = 0, x, c
    elif 240 <= h < 300:
        r, g, b = x, 0, c
    elif 300 <= h < 360:
        r, g, b = c, 0, x
    else:
        r, g, b = 0, 0, 0
        
    return ((r + m) * 255, (g + m) * 255, (b + m) * 255)

def get_text_color(rgb):
    # Calculate relative luminance to determine text color
    brightness = (rgb[0] * 299 + rgb[1] * 587 + rgb[2] * 114) / 1000
    return '#000000' if brightness > 128 else '#ffffff'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate():
    data = request.json or {}
    mode = data.get('mode', 'random')
    base_hex = data.get('base_color')
    locked_indices = data.get('locked_indices', [])
    current_colors = data.get('current_colors', [])

    if not base_hex:
        base_hex = '#{:06x}'.format(random.randint(0, 0xFFFFFF))
        
    base_rgb = hex_to_rgb(base_hex)
    base_hsl = rgb_to_hsl(base_rgb)
    h, s, l = base_hsl
    
    palette_hsl = []
    if mode == 'analogous':
        palette_hsl = [
            ((h - 60) % 360, s, l),
            ((h - 30) % 360, s, l),
            (h, s, l),
            ((h + 30) % 360, s, l),
            ((h + 60) % 360, s, l)
        ]
    elif mode == 'complementary':
        palette_hsl = [
            (h, s, min(0.9, l + 0.2)),
            (h, s, l),
            (h, s, max(0.1, l - 0.2)),
            ((h + 180) % 360, s, l),
            ((h + 180) % 360, s, max(0.1, l - 0.2))
        ]
    elif mode == 'triadic':
        palette_hsl = [
            (h, s, l),
            (h, s, min(0.9, l + 0.2)),
            ((h + 120) % 360, s, l),
            ((h + 240) % 360, s, l),
            ((h + 240) % 360, s, max(0.1, l - 0.2))
        ]
    else: # random
        palette_hsl = [(random.randint(0, 359), random.uniform(0.3, 0.9), random.uniform(0.3, 0.9)) for _ in range(5)]
        
    palette = []
    for i, (ph, ps, pl) in enumerate(palette_hsl):
        if i in locked_indices and i < len(current_colors):
            # Preserve locked color
            color_hex = current_colors[i]
            prgb = hex_to_rgb(color_hex)
        else:
            # Generate new color
            prgb = hsl_to_rgb((ph, ps, pl))
            color_hex = rgb_to_hex(prgb)
            
        palette.append({
            'hex': color_hex,
            'rgb': f"rgb({clamp(prgb[0])}, {clamp(prgb[1])}, {clamp(prgb[2])})",
            'text_color': get_text_color(prgb),
            'locked': i in locked_indices
        })
        
    return jsonify(palette)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
