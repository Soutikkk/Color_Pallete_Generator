document.addEventListener('DOMContentLoaded', () => {
    const paletteContainer = document.getElementById('palette');
    const generateBtn = document.getElementById('generate-btn');
    const baseColorInput = document.getElementById('base-color');
    const modeSelect = document.getElementById('mode');
    const themeToggle = document.getElementById('theme-toggle');
    const shareUrlBtn = document.getElementById('share-url');
    const exportJsonBtn = document.getElementById('export-json');
    const exportImgBtn = document.getElementById('export-img');
    const toast = document.getElementById('toast');

    let currentPalette = [];
    let lockedIndices = new Set();

    // Initialize Theme
    initTheme();
    
    // Check URL hash for initial colors
    if (window.location.hash) {
        const hashColors = window.location.hash.substring(1).split('-');
        if (hashColors.length === 5) {
            currentPalette = hashColors.map(hex => {
                const validHex = /^[0-9A-Fa-f]{6}$/.test(hex) ? hex : 'cccccc';
                return { hex: '#' + validHex, locked: false };
            });
            // Treat them as locked for the first render to preserve the URL exactly
            lockedIndices = new Set([0, 1, 2, 3, 4]);
            generatePalette().then(() => {
                lockedIndices.clear(); // Unlock after render
                renderPalette();
            });
        } else {
            generatePalette();
        }
    } else {
        generatePalette();
    }

    // Event Listeners
    generateBtn.addEventListener('click', generatePalette);
    baseColorInput.addEventListener('change', generatePalette);
    modeSelect.addEventListener('change', generatePalette);

    document.addEventListener('keydown', (e) => {
        if (e.code === 'Space' && e.target === document.body) {
            e.preventDefault();
            generatePalette();
        }
    });

    themeToggle.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem('theme', next);
        updateThemeIcon(next);
    });

    shareUrlBtn.addEventListener('click', () => {
        const url = window.location.href;
        copyToClipboard(url, 'Palette URL copied to clipboard!');
    });

    exportJsonBtn.addEventListener('click', () => {
        const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(currentPalette, null, 2));
        const downloadAnchorNode = document.createElement('a');
        downloadAnchorNode.setAttribute("href", dataStr);
        downloadAnchorNode.setAttribute("download", "chroma-palette.json");
        document.body.appendChild(downloadAnchorNode);
        downloadAnchorNode.click();
        downloadAnchorNode.remove();
    });

    exportImgBtn.addEventListener('click', exportAsImage);

    // Core Functions
    async function generatePalette() {
        // Show loading state implicitly by disabling button
        generateBtn.disabled = true;
        
        const requestData = {
            mode: modeSelect.value,
            base_color: baseColorInput.value,
            locked_indices: Array.from(lockedIndices),
            current_colors: currentPalette.map(c => c.hex)
        };

        try {
            const response = await fetch('/api/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestData)
            });
            
            if (!response.ok) throw new Error("Network response was not ok");
            
            const data = await response.json();
            currentPalette = data;
            
            // Sync base color input with the middle color if it's an organized harmony mode
            // and the middle color wasn't locked.
            if (!lockedIndices.has(2) && modeSelect.value !== 'random') {
                baseColorInput.value = data[2].hex;
            }
            
            updateURL();
            renderPalette();
        } catch (error) {
            console.error("Error generating palette:", error);
            showToast("Failed to generate palette.");
        } finally {
            generateBtn.disabled = false;
        }
    }

    function renderPalette() {
        paletteContainer.innerHTML = '';
        currentPalette.forEach((color, index) => {
            const col = document.createElement('div');
            col.className = `color-column ${lockedIndices.has(index) ? 'locked' : ''}`;
            col.style.backgroundColor = color.hex;
            
            // Determine transparent overlay based on text color for better readability
            const bgOverlay = color.text_color === '#000000' 
                ? 'rgba(0, 0, 0, 0.08)' 
                : 'rgba(255, 255, 255, 0.15)';

            col.innerHTML = `
                <div class="color-info" style="color: ${color.text_color}; background: ${bgOverlay}">
                    <div class="hex-value">${color.hex}</div>
                    <div class="rgb-value">${color.rgb}</div>
                    <div class="column-actions">
                        <button class="icon-btn copy-btn" title="Copy HEX" data-hex="${color.hex}">
                            <i class="fa-solid fa-copy"></i>
                        </button>
                        <button class="icon-btn lock-btn ${lockedIndices.has(index) ? 'locked' : ''}" title="${lockedIndices.has(index) ? 'Unlock' : 'Lock'}" data-index="${index}">
                            <i class="fa-solid fa-${lockedIndices.has(index) ? 'lock' : 'lock-open'}"></i>
                        </button>
                    </div>
                </div>
            `;

            // Click entire column to copy hex (excluding buttons)
            col.addEventListener('click', (e) => {
                if (!e.target.closest('.icon-btn')) {
                    copyToClipboard(color.hex, `Copied ${color.hex}!`);
                }
            });

            paletteContainer.appendChild(col);
        });

        // Attach specific event listeners
        document.querySelectorAll('.copy-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                copyToClipboard(btn.dataset.hex, `Copied ${btn.dataset.hex}!`);
            });
        });

        document.querySelectorAll('.lock-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                toggleLock(parseInt(btn.dataset.index));
            });
        });
    }

    function toggleLock(index) {
        if (lockedIndices.has(index)) {
            lockedIndices.delete(index);
        } else {
            lockedIndices.add(index);
        }
        renderPalette();
    }

    function copyToClipboard(text, msg) {
        navigator.clipboard.writeText(text).then(() => {
            showToast(msg);
        });
    }

    function showToast(msg) {
        toast.textContent = msg;
        toast.classList.add('show');
        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }

    function updateURL() {
        const hash = currentPalette.map(c => c.hex.replace('#', '')).join('-');
        window.history.replaceState(null, null, '#' + hash);
    }

    function initTheme() {
        const savedTheme = localStorage.getItem('theme');
        const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
        
        const theme = savedTheme || (prefersDark ? 'dark' : 'light');
        document.documentElement.setAttribute('data-theme', theme);
        updateThemeIcon(theme);
    }

    function updateThemeIcon(theme) {
        const icon = themeToggle.querySelector('i');
        if (theme === 'dark') {
            icon.className = 'fa-solid fa-sun';
        } else {
            icon.className = 'fa-solid fa-moon';
        }
    }

    function exportAsImage() {
        const canvas = document.createElement('canvas');
        canvas.width = 1200;
        canvas.height = 600;
        const ctx = canvas.getContext('2d');
        
        const colWidth = canvas.width / currentPalette.length;
        
        currentPalette.forEach((color, i) => {
            ctx.fillStyle = color.hex;
            ctx.fillRect(i * colWidth, 0, colWidth, canvas.height);
            
            // Draw hex text
            ctx.fillStyle = color.text_color;
            ctx.font = 'bold 32px Inter, sans-serif';
            ctx.textAlign = 'center';
            // Draw shadow for better visibility
            ctx.shadowColor = color.text_color === '#ffffff' ? 'rgba(0,0,0,0.5)' : 'rgba(255,255,255,0.5)';
            ctx.shadowBlur = 10;
            ctx.fillText(color.hex.toUpperCase(), i * colWidth + colWidth / 2, canvas.height - 60);
            
            // Reset shadow
            ctx.shadowBlur = 0;
            ctx.font = '20px Inter, sans-serif';
            ctx.fillText(color.rgb, i * colWidth + colWidth / 2, canvas.height - 30);
        });
        
        const link = document.createElement('a');
        link.download = 'chroma-palette.png';
        link.href = canvas.toDataURL();
        link.click();
    }
});
