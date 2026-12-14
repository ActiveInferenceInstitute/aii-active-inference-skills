"""Neutral Institute publication colors with a single red accent."""

WHITE = "#FFFFFF"
BLACK = "#161616"
RED = "#A31522"
GRAY = "#555555"
RULE = "#D8D8D8"
PALE = "#EEEEEE"


HTML_PALETTE = f"""
:root {{
  color-scheme: only light;
  --ink: {BLACK}; --muted: {GRAY}; --paper: {WHITE};
  --surface: {PALE}; --line: {RULE}; --accent: {RED};
}}
a, a:visited {{ color: var(--accent); text-decoration: underline; text-underline-offset: .19em; }}
a:hover {{ text-decoration-thickness: .13em; }}
:focus-visible {{ outline: 3px solid var(--accent); outline-offset: 3px; }}
::selection {{ color: var(--paper); background: var(--accent); }}
"""
