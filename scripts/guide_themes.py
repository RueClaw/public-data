"""Share the library palette with sandboxed readers and offline guides."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT/'web/styles.css').read_text()
PALETTES = {'catppuccin': re.match(r':root\{([^}]+)\}', CSS)[1]}
PALETTES.update(re.findall(r'\[data-theme=([a-z]+)\]\{([^}]+)\}', CSS))
# Map the original standalone template onto the same semantic colors.
ALIASES = ('--bg-card:var(--panel);--bg-raised:var(--raised);--text-dim:var(--muted);'
           '--text-faint:var(--muted);--accent-soft:var(--soft);--deploy:var(--green);'
           '--study:var(--blue);--interesting:var(--gold);--pass:var(--red);--harvest:var(--accent)')


def reader_palette(theme):
    colors = PALETTES.get(theme, PALETTES['catppuccin'])
    return f'<style>html:root{{{colors};{ALIASES}}}</style>'


def offline_palette():
    return '\n'.join(f'html[data-theme="{name}"]{{{colors}}}' for name, colors in PALETTES.items())
