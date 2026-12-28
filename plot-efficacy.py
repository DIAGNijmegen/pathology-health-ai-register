"""
plot_efficacy.py
────────────────
Reads consensus-phair-evidence.csv, cleans and standardizes the
PHAIR efficacy level codes, and produces a single grouped-bar figure
showing all code occurrences side-by-side, Reader 1 vs Reader 2.

PHAIR Efficacy Scale
  1t  Technical efficacy
  1c  Potential clinical efficacy
  2   Diagnostic accuracy efficacy
  3   Diagnostic thinking efficacy
  4   Therapeutic efficacy
  5   Patient outcome efficacy
  6   Societal efficacy

Usage:
    pip install pandas matplotlib numpy
    python plot_efficacy.py
"""

import re
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import numpy as np
from collections import Counter
from pathlib import Path

# ── CONFIG ────────────────────────────────────────────────────────────────────

CSV_PATH = r"evidence/consensus-phair-evidence.csv"
OUTPUT   = r"evidence/efficacy_plot.png"

CONSENSUS_COL = 'consensus level of efficacy'

# Full PHAIR scale — level 5 is defined but no study reaches it
ORDERED_CODES = ['1t', '1c', '2', '3', '4', '5', '6']

LABELS = {
    '1t': 'Level 1t – Technical efficacy',
    '1c': 'Level 1c – Potential clinical efficacy',
    '2':  'Level 2  – Diagnostic accuracy efficacy',
    '3':  'Level 3  – Diagnostic thinking efficacy',
    '4':  'Level 4  – Therapeutic efficacy',
    '5':  'Level 5  – Patient outcome efficacy',
    '6':  'Level 6  – Societal efficacy',
}

COLOURS = {
    '1t': "#ffb370",
    '1c': "#ffb370",
    '2':  "#ffb370",
    '3':  "#ffb370",
    '4':  "#ffb370",
    '5':  "#ffb370",   # light grey — empty level
    '6':  "#ffb370"
}

# ── CLEANING FUNCTIONS ────────────────────────────────────────────────────────

def parse_codes(raw) -> list:
    """
    Extract all valid PHAIR codes from a raw cell.
    Empty / NaN cells return [] — treated as not reported, not Level 5.
    Handles separators: comma, semicolon, slash, space.
    Strips qualifiers like 'maybe'.
    """
    if pd.isna(raw):
        return []
    s = re.sub(r'[;,/]+', ' ', str(raw))
    s = re.sub(r'\bmaybe\b', '', s, flags=re.I)
    tokens = s.lower().split()
    seen = []
    for t in tokens:
        if t in ORDERED_CODES and t not in seen:
            seen.append(t)
    return seen


def highest_code(raw):
    """
    Return the single highest-evidence code present.
    Level 5 is part of the scale but is skipped in priority
    (no study has it, so it will never be selected here).
    Returns None for empty / unrecognised cells.
    """
    codes = parse_codes(raw)
    priority = ['6', '4', '3', '2', '1c', '1t']
    for code in priority:
        if code in codes:
            return code
    return None


# ── LOAD ──────────────────────────────────────────────────────────────────────

path = Path(CSV_PATH)
if not path.exists():
    raise FileNotFoundError(f"CSV not found: {path}")

df = pd.read_csv(path, encoding='utf-8-sig')
print(f"Loaded  {len(df):,} rows × {len(df.columns)} columns")

# ── CLEAN & STANDARDIZE ───────────────────────────────────────────────────────

df['codes_consensus']   = df[CONSENSUS_COL].apply(parse_codes)
df['primary_consensus'] = df[CONSENSUS_COL].apply(highest_code)

print("\n── Standardized primary code counts (Consensus) ──")
for code in ORDERED_CODES:
    n = (df['primary_consensus'] == code).sum()
    print(f"  {code:3s}  →  {n:3d}   {LABELS[code]}")
print(f"  NR   →  {df['primary_consensus'].isna().sum():3d}   Not reported / missing")

occ_consensus = Counter(c for lst in df['codes_consensus'] for c in lst)

# ── PLOT ──────────────────────────────────────────────────────────────────────

fig, ax = plt.subplots(figsize=(16, 9), facecolor="#ffffff")


bar_colors = [COLOURS[c] for c in ORDERED_CODES]

consensus_vals = [occ_consensus.get(c, 0) for c in ORDERED_CODES]
y       = np.arange(len(ORDERED_CODES))
width   = 0.5

ax.set_facecolor("#f5f5f5")
ax.grid(axis='x', color='white', linewidth=1.5, zorder=2)
bars1 = ax.barh(y, consensus_vals, width, color=bar_colors,
                edgecolor='white', linewidth=1, alpha=0.9,
                label='Consensus', zorder=3)
for bar, val in zip(bars1, consensus_vals):
    ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
            str(val), ha='left', va='center',
            fontsize=16, fontweight='bold', color='#1a1a2e')

tick_labels = [
    f"Level 1t\nTechnical efficacy",
    f"Level 1c\nPotential clinical\nefficacy",
    f"Level 2\nDiagnostic accuracy\nefficacy",
    f"Level 3\nDiagnostic thinking\nefficacy",
    f"Level 4\nTherapeutic efficacy",
    f"Level 5\nPatient outcome\nefficacy",
    f"Level 6\nSocietal efficacy",
]
ax.set_yticks(y)
ax.set_yticklabels(tick_labels, fontsize=11.5)
ax.invert_yaxis()
ax.set_ylabel("Efficacy level", fontsize=14, labelpad=8)
ax.set_xlabel("Number of studies", fontsize=14)
ax.spines[['top', 'right']].set_visible(False)
ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
#legend_patches = [
#    mpatches.Patch(facecolor='#888', alpha=0.9, label='Consensus'),
#]
#ax.legend(handles=legend_patches, fontsize=11, framealpha=0.8)
#plt.tight_layout(rect=[0, 0, 1, 0.95])

# ── SAVE & SHOW ───────────────────────────────────────────────────────────────
plt.savefig(OUTPUT, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
print(f"\n✅  Plot saved → {OUTPUT}")
plt.show()
