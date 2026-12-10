"""Centralized visual identity for RougeClasses."""

# Brand colors (preserved)
COLORS = {
    "graphite": "#252B32",
    "deep_teal": "#23645D",
    "warm_white": "#F7F7F2",
    "sage_green": "#548568",
    "ochre": "#BD8B36",
    "muted_red": "#B54C4C",
    "surface": "#FFFFFF",
    "border": "#DFE3DE",
    "text_secondary": "#626B73",
    # Supporting neutral and semantic tints
    "surface_subtle": "#F2F5F3",
    "gridline": "#ECEFEA",
    "primary_tint": "#EBF3F1",
    "success_tint": "#EEF5F0",
    "warning_tint": "#FDF6EA",
    "error_tint": "#FAEDED",
}

# Typography (preserved)
FONTS = {
    "primary": "IBM Plex Sans",
    "numeric": "IBM Plex Mono",
    "fallback": "Arial, sans-serif",
}

# Spacing system (4px / 8px scale)
SPACING = {
    "xs": 4,
    "sm": 8,
    "md": 16,
    "lg": 24,
    "xl": 32,
}

# Border radius (pixels)
RADIUS = {
    "small": 4,
    "medium": 8,
    "large": 12,
}

# Semantic status colors
STATUS_COLORS = {
    "improving": COLORS["sage_green"],
    "attention": COLORS["ochre"],
    "learning_gap": COLORS["muted_red"],
    "neutral": COLORS["graphite"],
    "primary": COLORS["deep_teal"],
}

# Time-confidence quadrant colors
QUADRANT_COLORS = {
    "fast_correct": COLORS["sage_green"],
    "slow_correct": COLORS["deep_teal"],
    "fast_incorrect": COLORS["ochre"],
    "slow_incorrect": COLORS["muted_red"],
    "skipped": "#8B949E",
}

# Consistent Plotly chart palette
CHART_PALETTE = [
    COLORS["deep_teal"],
    COLORS["sage_green"],
    COLORS["ochre"],
    COLORS["muted_red"],
    COLORS["graphite"],
]
