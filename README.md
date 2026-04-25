# Chroma - Color Palette Generator

Chroma is a lightweight, clean, and modern color palette generator built with Python, Flask, HTML, CSS, and Vanilla JavaScript. It allows users to intelligently generate harmonious color palettes without relying on any external APIs or heavy frontend frameworks.

## Features

- **Harmony Modes**: Generate color palettes using different color theories:
  - Random
  - Analogous
  - Complementary
  - Triadic
- **Lock Colors**: Found a color you like? Lock it in place, and regenerate the rest of the palette around it.
- **Color Manipulation**: Built-in Python color math for HEX <-> RGB <-> HSL conversions to generate aesthetically pleasing combinations.
- **Copy to Clipboard**: One-click copying of HEX values.
- **Export as JSON**: Save your palette data directly as a JSON file.
- **Download as Image**: Export your beautiful palette as a high-quality PNG image.
- **URL Sharing**: The palette is encoded in the URL hash, so you can easily share your exact colors with others.
- **Light & Dark Mode**: Beautiful and responsive UI supporting both light and dark themes.

## Technology Stack

- **Backend**: Python, Flask
- **Frontend**: HTML5, Vanilla CSS, Vanilla JavaScript
- **Icons**: Font Awesome (via CDN)
- **Fonts**: Google Fonts (Inter)

## Getting Started

### Prerequisites
Make sure you have Python installed on your system.

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Soutikkk/Color_Pallete_Generator.git
   cd Color_Pallete_Generator
   ```

2. Install dependencies (Flask is required):
   ```bash
   pip install Flask
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Open your browser and navigate to:
   ```
   http://127.0.0.1:5000/
   ```

## Folder Structure
```
Color_Pallete_Generator/
├── app.py                # Main Flask application and color math logic
├── README.md             # Project documentation
├── static/
│   ├── script.js         # Frontend logic for API calls, UI interactions
│   └── style.css         # Styling, dark mode, responsive design
└── templates/
    └── index.html        # Main user interface template
```

## How It Works
Chroma uses pure mathematical conversions between RGB and HSL color spaces on the backend to generate harmonious colors based on a selected base color. The frontend smoothly transitions these colors using CSS flexbox properties and updates the URL dynamically so the current state is never lost.

## License
This project is open-source and available under the MIT License.
