"""
plot_prisma.py
──────────────
Horizontal PRISMA flow diagram — two separate paths (PubMed, manual search)
converging into a single included box.

  PubMed path (top row):    PubMed 396 → Screened 396 → Full-text 119 → \
  Manual path (bottom row): Vendor manual search 33 ──────────────────── → Included 152

Usage:
    pip install matplotlib
    python plot_prisma.py
"""

import textwrap
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path

# ── CONFIG ────────────────────────────────────────────────────────────────────

OUTPUT = r"evidence/prisma_chart.png"

PUBMED_IDENTIFIED  = 396
PUBMED_INCLUDED    = 119
PUBMED_EXCLUDED    = PUBMED_IDENTIFIED - PUBMED_INCLUDED   # 276
MANUAL_INCLUDED    = 24
TOTAL_INCLUDED     = PUBMED_INCLUDED + MANUAL_INCLUDED     # 153

EXCLUSION_REASONS = [
    "Irrelevant",
    "Review studies, study protocols, editorials, commentaries",
    "Not in English",
    "Animal studies",
    "Not about performance"
]

# ── COLOURS ───────────────────────────────────────────────────────────────────

C_MAIN   = "#dce8f5"
C_EXCL   = "#fde8d8"
C_INCL   = "#d5ead5"
C_MAN    = "#e8f0d8"   # soft green for manual path
C_BD     = "#2c5f8a"
C_BD_EX  = "#b35900"
C_BD_IN  = "#2d6a2d"
C_BD_MAN = "#4a6e28"
C_LBL    = "#e8e8e8"
C_ARR    = "#444444"
C_TXT    = "#1a1a1a"

# ── HELPERS ───────────────────────────────────────────────────────────────────

def box(ax, cx, cy, w, h, text,
        fc=C_MAIN, ec=C_BD, fs=10.0):
    ax.add_patch(mpatches.FancyBboxPatch(
        (cx - w/2, cy - h/2), w, h,
        boxstyle="round,pad=0.015",
        facecolor=fc, edgecolor=ec, linewidth=1.5, zorder=3))
    ax.text(cx, cy, text, ha="center", va="center",
            fontsize=fs, color=C_TXT, zorder=4, linespacing=1.5)


def arr(ax, x0, y0, x1, y1):
    # zorder=10 keeps arrows (and their heads) drawn on top of boxes
    # (boxes are zorder=3), so the head/tail are never hidden underneath
    # a box's fill. shrinkA/shrinkB are left at 0 (no inset): x0,y0 and
    # x1,y1 are expected to already be the box's true *visual* edge
    # (see BOX_PAD below), so the tail sits right outside the source
    # box touching it, and the head lands right outside the destination
    # box touching it.
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=C_ARR, lw=1.4,
                                shrinkA=0, shrinkB=0),
                zorder=10)


def seg(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=C_ARR, lw=1.4,
                                shrinkA=0, shrinkB=0),
                zorder=10)


def phase_lbl(ax, cx, cy, text):
    ax.text(cx, cy, text, ha="center", va="center",
            fontsize=10, fontweight="bold", color="#444444",
            bbox=dict(boxstyle="round,pad=0.35",
                      facecolor=C_LBL, edgecolor="#aaaaaa", lw=0.9),
            zorder=5)


# ── LAYOUT ────────────────────────────────────────────────────────────────────
# Horizontal flow: Identification | Screening | Eligibility | Included
# Two rows:
#   Y_TOP  — PubMed path
#   Y_BOT  — Manual search path (shorter: no screening/eligibility boxes)
# Exclusion box hangs below the Screened box.

X_ID     = 0.115
X_SCREEN = 0.370
X_ELIG   = 0.625
X_INCL   = 0.880

# All three column gaps are equal (matches the original 3rd→4th gap of 0.255).
COL_GAP = X_INCL - X_ELIG   # 0.255

DIV_X = [(X_ID + X_SCREEN) / 2,
         (X_SCREEN + X_ELIG) / 2,
         (X_ELIG + X_INCL) / 2]   # vertical phase dividers, at column midpoints

Y_LABEL = 0.93
Y_TOP   = 0.73   # PubMed path row
Y_EXCL  = 0.40   # exclusion box (below screened)
Y_BOT   = 0.10   # manual search row

# The included box must vertically cover both Y_TOP and Y_BOT arrow endpoints.
Y_MID_INCL = (Y_TOP + Y_BOT) / 2          # 0.465
BOX_H_INCL = (Y_TOP - Y_BOT) + 0.16       # 0.69 — arrows enter top and bottom thirds

BOX_W      = 0.185
BOX_H      = 0.14
BOX_W_EX   = BOX_W  # same width as the third (Eligibility) column's box
BOX_H_EX   = 0.37   # tall enough for wrapped bullet points
BOX_W_IN   = BOX_W  # same width as the third (Eligibility) column's box

# Must match the `pad` value used in box()'s FancyBboxPatch boxstyle.
# The rounded box is actually drawn `BOX_PAD` further out than its
# nominal (cx +/- w/2) edge, so arrow endpoints add this back in to
# land exactly on the box's true visible edge (touching, no gap/overlap).
BOX_PAD    = 0.015

# ── FIGURE ────────────────────────────────────────────────────────────────────

fig, ax = plt.subplots(figsize=(16, 9))
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")
fig.patch.set_facecolor("white")



# Phase dividers (vertical dashed lines)
for dx in DIV_X:
    ax.axvline(dx, ymin=0.04, ymax=0.88,
               color="#cccccc", lw=0.9, linestyle="--", zorder=1)

# Path-row backgrounds (faint horizontal bands to reinforce separation)
ax.axhspan(Y_TOP - 0.11, Y_TOP + 0.11, xmin=0.06, xmax=0.94,
           color="#f5f9ff", zorder=0, alpha=0.6)
ax.axhspan(Y_BOT - 0.09, Y_BOT + 0.09, xmin=0.06, xmax=0.94,
           color="#f5f9ff", zorder=0, alpha=0.6)

# Path label (left margin — PubMed only, manual starts at Eligibility)
ax.text(0.005, Y_TOP, "PubMed\npath", ha="left", va="center",
        fontsize=9, style="italic", color="#2c5f8a",
        fontweight="bold")

# ── PubMed PATH (top row) ─────────────────────────────────────────────────────

box(ax, X_ID, Y_TOP, BOX_W, BOX_H,
    f"Studies identified\nthrough PubMed\n(n = {PUBMED_IDENTIFIED})")

box(ax, X_SCREEN, Y_TOP, BOX_W, BOX_H,
    f"Studies screened\n(n = {PUBMED_IDENTIFIED})")

box(ax, X_ELIG, Y_TOP, BOX_W, BOX_H,
    f"Eligible studies\n(n = {PUBMED_INCLUDED})")

# PubMed horizontal arrows
arr(ax, X_ID     + BOX_W/2 + BOX_PAD, Y_TOP, X_SCREEN - BOX_W/2 - BOX_PAD, Y_TOP)
arr(ax, X_SCREEN + BOX_W/2 + BOX_PAD, Y_TOP, X_ELIG   - BOX_W/2 - BOX_PAD, Y_TOP)

# ── EXCLUSION BOX (hangs below Screened) ─────────────────────────────────────

excl_lines = []
for r in EXCLUSION_REASONS:
    parts = textwrap.wrap(r, width=26)
    excl_lines.append(f"  • {parts[0]}")
    for cont in parts[1:]:
        excl_lines.append(f"    {cont}")
excl_text = f"Studies excluded\n(n = {PUBMED_EXCLUDED})\n" + "\n".join(excl_lines)
box(ax, X_SCREEN, Y_EXCL, BOX_W_EX, BOX_H_EX,
    excl_text, fc=C_EXCL, ec=C_BD_EX, fs=10.0)

# Screened → Exclusion (down arrow)
arr(ax, X_SCREEN, Y_TOP - BOX_H/2 - BOX_PAD,
        X_SCREEN, Y_EXCL + BOX_H_EX/2 + BOX_PAD)

# ── MANUAL SEARCH PATH (bottom row) ──────────────────────────────────────────

box(ax, X_ELIG, Y_BOT, BOX_W, BOX_H,
    f"Eligible studies found \n via manual search of \n vendor resources(n = {MANUAL_INCLUDED})",
    fc=C_MAIN, ec=C_BD, fs=10)

# Short arrow: manual box → included box left-edge at Y_BOT
arr(ax, X_ELIG + BOX_W/2 + BOX_PAD, Y_BOT, X_INCL - BOX_W_IN/2 - BOX_PAD, Y_BOT)


# ── INCLUDED BOX (right column, tall — spans both paths) ─────────────────────

box(ax, X_INCL, Y_MID_INCL, BOX_W_IN, BOX_H_INCL,
    (f"Studies included\nin review\n\n"
     f"Total  (n = {TOTAL_INCLUDED})\n\n"
     f"PubMed:  {PUBMED_INCLUDED}\n"
     f"Manual:  {MANUAL_INCLUDED}"),
    fc=C_INCL, ec=C_BD_IN, fs=10)

# PubMed path → included box (left edge at Y_TOP)
arr(ax, X_ELIG + BOX_W/2 + BOX_PAD, Y_TOP,
        X_INCL - BOX_W_IN/2 - BOX_PAD, Y_TOP)

# ── SAVE ──────────────────────────────────────────────────────────────────────

Path(OUTPUT).parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUTPUT, dpi=300, bbox_inches="tight", facecolor="white")
print(f"Saved: {OUTPUT}")
plt.show()