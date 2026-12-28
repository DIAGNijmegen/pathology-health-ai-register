"""
plot_variables.py
─────────────────
Reads consensus-phair-evidence.csv and produces four figures.

Filtering logic:
  • paper = '0'  →  product exists but has no published paper.
    - Figures 1 & 2 (variable plots): these rows are EXCLUDED.
    - Figures 3 & 4 (papers per product): these products ARE included, shown in grey with count 0.

Figures produced:
  fig1_yesno_vars.png             – Yes/No study characteristic variables
  fig2_country_design_version.png – Country, study design, software version
  fig3_papers_per_product.png     – Papers per product (bar chart per product)
  fig4_product_count_dist.png     – Distribution of paper counts across products

Empty cells are labelled "Unknown" throughout.

Usage:
    pip install pandas matplotlib numpy
    python plot_variables.py
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.cm as cm
from collections import Counter
from pathlib import Path

# ── CONFIG ────────────────────────────────────────────────────────────────────

CSV_PATH = r"evidence/consensus-phair-evidence.csv"
OUT_DIR  = r"evidence"

YN_COLOURS = {'Yes': '#2ca02c', 'No': '#d62728', 'Unknown': '#bdbdbd'}

# ── CLEANING HELPERS ──────────────────────────────────────────────────────────

def clean_yesno(series):
    def _map(v):
        if pd.isna(v) or str(v).strip() == '': return 'Unknown'
        v2 = str(v).strip().lower()
        if v2 == 'yes': return 'Yes'
        if v2 == 'no':  return 'No'
        return 'Unknown'
    return series.map(_map)

def clean_generic(series):
    def _map(v):
        if pd.isna(v) or str(v).strip() in ('', '-'): return 'Unknown'
        return str(v).strip().title()
    return series.map(_map)

def norm_country(v):
    if pd.isna(v) or str(v).strip() == '': return 'Unknown'
    mapping = {
        'Republic of Korea': 'South Korea',
        'The Netherlands':   'Netherlands',
        'Austratia':         'Australia',    # typo in source data
    }
    return mapping.get(str(v).strip(), str(v).strip())

def has_version(v):
    if pd.isna(v) or str(v).strip() in ('', '-'): return 'Version unknown'
    return 'Version reported'

def count_countries(series):
    """Split multi-country cells (e.g. 'USA, Belgium') and count each separately."""
    counter = Counter()
    for cell in series:
        if pd.isna(cell) or str(cell).strip() == '':
            counter['Unknown'] += 1
            continue
        parts = [norm_country(p) for p in str(cell).split(',') if p.strip()]
        for p in parts:
            counter[p] += 1
    return counter

# ── PIE CHART HELPER ─────────────────────────────────────────────────────────

def distinct_colors(n):
    """Return n visually distinct colours by sampling tab20 + tab20b pools."""
    pool = [cm.get_cmap("tab20")(i) for i in range(20)] + \
           [cm.get_cmap("tab20b")(i) for i in range(20)]
    return [pool[int(i * len(pool) / n) % len(pool)] for i in range(n)]

def pie_ax(ax, counter, title, min_fraction=0.015, colors=None, color_map=None, radius=1.0, legend_x=1.02):
    """Draw a pie chart on ax; small slices are grouped into 'Other', labels go into a legend.

    `color_map` (label -> colour) takes precedence over the positional `colors`
    list, so slice colours stay tied to their label regardless of sort order.
    """
    counter = {k: v for k, v in counter.items()}
    total = sum(counter.values())
    sorted_items = sorted(counter.items(), key=lambda x: -x[1])

    kept, other_count = [], 0
    for lbl, sz in sorted_items:
        if sz / total >= min_fraction and sz > 0:
            kept.append((lbl, sz))
        else:
            other_count += sz
    if other_count:
        kept.append(('Other', other_count))

    labels = [k[0] for k in kept]
    sizes  = [k[1] for k in kept]
    if color_map:
        colors = [color_map.get(lbl, '#bdbdbd') for lbl in labels]
    else:
        colors = colors[:len(labels)] if colors else distinct_colors(len(labels))

    wedges, _, autotexts = ax.pie(
        sizes,
        colors=colors,
        autopct=lambda p: f"{p:.0f}%" if p >= 4 else "",
        startangle=90,
        wedgeprops={"linewidth": 0.8, "edgecolor": "white"},
        pctdistance=0.72,
        labels=None,
        radius=radius,
    )
    for t in autotexts:
        t.set_fontsize(8)
        t.set_fontweight('bold')
        t.set_color('#1a1a2e')

    if title=='Software Version' or title=='Study Design':
        legend_labels = [f"{lbl}  \n(n={sz})" for lbl, sz in zip(labels, sizes)]
        ax.legend(
            wedges, legend_labels,
            loc='center left',
            bbox_to_anchor=(legend_x, 0.5),
            fontsize=14,
            frameon=False,
        )
    else:
        legend_labels = [f"{lbl}  (n={sz})" for lbl, sz in zip(labels, sizes)]
        ax.legend(
            wedges, legend_labels,
            loc='center left',
            bbox_to_anchor=(legend_x, 0.5),
            fontsize=14,
            frameon=False,
        )
    ax.set_title(title, fontsize=10, fontweight='bold', pad=8)

# ── LOAD & SPLIT ──────────────────────────────────────────────────────────────

path = Path(CSV_PATH)
if not path.exists():
    raise FileNotFoundError(f"CSV not found: {path}")
out_dir = Path(OUT_DIR)

df = pd.read_csv(path, encoding='utf-8-sig')
print(f"Loaded {len(df):,} rows × {len(df.columns)} columns")

no_paper_mask = df['paper'].astype(str).str.strip() == '0'
df_papers = df[~no_paper_mask].copy()   # rows WITH a paper — used in Figs 1 & 2
df_full   = df.copy()                   # all rows — used in Fig 3

print(f"Rows with a paper   : {len(df_papers)}")
print(f"Rows without a paper: {no_paper_mask.sum()} (included only in Fig 3)")

# ── PREPARE DATA ──────────────────────────────────────────────────────────────

yn_cols = {
    'vendor affiliation by funding/stock/employees as author': 'Vendor Affiliation\nFunding/Stock/Authorship',
    'validated on data from center not used in training':      'Validated on Data\n from External Center',
    'multiple centers':                                        'Multiple Centers',
    'multiple countries':                                      'Multiple Countries',
    'multiple scanners':                                       'Multiple Scanners',
    'requires adjustment to new test center data':             'Requires Adjustment\nto New Centers',
}
yn_data = {
    label: clean_yesno(df_papers[col]).value_counts()
               .reindex(['Yes', 'No', 'Unknown']).fillna(0).astype(int)
    for col, label in yn_cols.items()
}

design  = clean_generic(df_papers['design (prospective/retrospective)']).value_counts()
country_counts = count_countries(df_papers['country affiliation corresponding author'])
version = df_papers['version'].map(has_version).value_counts()

# Papers per product — count non-zero paper entries per product across full dataset
papers_per_product = (
    df_full.groupby('product')['paper']
    .apply(lambda x: (x.astype(str).str.strip() != '0').sum())
    .sort_values(ascending=False)
)
dist_counts = papers_per_product.value_counts().sort_index()

print(f"Products with 0 papers : {(papers_per_product == 0).sum()}")
print(f"Products with ≥1 papers: {(papers_per_product >= 1).sum()}")

# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 — Yes/No variables  (paper rows only)  — sector (pie) diagrams
# ═══════════════════════════════════════════════════════════════════════════════
fig1, axes1 = plt.subplots(2, 3, figsize=(22, 10.5), facecolor='white')

for ax, (label, counts) in zip(axes1.flatten(), yn_data.items()):
    pie_ax(ax, counts.to_dict(), label, color_map=YN_COLOURS)

fig1.subplots_adjust(wspace=0.7, hspace=0.25)
out1 = out_dir / 'fig1_yesno_vars.png'
fig1.savefig(out1, dpi=300, bbox_inches='tight', facecolor='white')
print(f"✅  Fig 1 saved → {out1}")

# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — Country, Design, Version  (paper rows only)
# Country Affiliation spans a 2x2 block (twice the size of the other two,
# which stack in the remaining column) — i.e. a 2x3 grid where Country takes
# cells 1,2,4,5 and Study Design / Software Version take cells 3 and 6.
# ═══════════════════════════════════════════════════════════════════════════════
fig2, axd2 = plt.subplot_mosaic(
    [
        ['country', 'country', 'design'],
        ['country', 'country', 'version'],
    ],
    figsize=(16, 10), facecolor='white',
    gridspec_kw={'width_ratios': [1, 1, 1.4]},
)

pie_ax(axd2['country'], country_counts, 'Country Affiliation', radius=0.8, legend_x=0.85)
pie_ax(axd2['design'], design.to_dict(), 'Study Design',
       colors=['#1f77b4', '#ff7f0e', '#bdbdbd'])
pie_ax(axd2['version'], version.to_dict(), 'Software Version',
       colors=['#bdbdbd', '#2ca02c'])

fig2.tight_layout(pad=2)
out2 = out_dir / 'fig2_country_design_version.png'
fig2.savefig(out2, dpi=300, bbox_inches='tight', facecolor='white')
print(f"✅  Fig 2 saved → {out2}")

# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 3 — Papers per product  (products with ≥1 paper only)
# ═══════════════════════════════════════════════════════════════════════════════
products_with_papers = papers_per_product[papers_per_product > 0].sort_values(ascending=True)

fig3_height = max(6, len(products_with_papers) * 0.28)
fig3, ax3 = plt.subplots(figsize=(12, fig3_height), facecolor='white')
ax3.set_facecolor('white')

bars3 = ax3.barh(products_with_papers.index, products_with_papers.values,
                 color='#1f77b4', edgecolor='white', linewidth=0.6)
ax3.invert_yaxis()
max3 = products_with_papers.max() if len(products_with_papers) > 0 else 1
for bar, val in zip(bars3, products_with_papers.values):
    ax3.text(bar.get_width() + max3 * 0.01,
             bar.get_y() + bar.get_height() / 2,
             str(val), va='center', fontsize=7, fontweight='bold', color='#1a1a2e')

ax3.set_xlabel('Number of Papers', fontsize=10)
ax3.set_title('Papers per Product', fontsize=12, fontweight='bold', pad=10)
ax3.spines[['top', 'right']].set_visible(False)
ax3.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))

fig3.tight_layout(pad=2)
out3 = out_dir / 'fig3_papers_per_product.png'
fig3.savefig(out3, dpi=300, bbox_inches='tight', facecolor='white')
print(f"✅  Fig 3 saved → {out3}")

# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE 4 — Distribution of paper counts across products
# ═══════════════════════════════════════════════════════════════════════════════
fig4, ax4 = plt.subplots(figsize=(10, 6), facecolor='white')
ax4.set_facecolor('#f5f5f5')

dist_labels = [str(i) for i in dist_counts.index]
dist_vals   = list(dist_counts.values)

bars4 = ax4.bar(dist_labels, dist_vals, color='#1f77b4',
                edgecolor='white', linewidth=0.8, width=0.65, zorder=3)
ax4.grid(axis='y', color='white', linewidth=1.5, zorder=2)
max4 = max(dist_vals) if dist_vals else 1
for bar, val in zip(bars4, dist_vals):
    ax4.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + max4 * 0.01,
             str(val), ha='center', va='bottom', fontsize=9,
             fontweight='bold', color='#1a1a2e')

ax4.set_xlabel('Number of Papers', fontsize=10)
ax4.set_ylabel('Number of Products', fontsize=10)
ax4.spines[['top', 'right']].set_visible(False)
ax4.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))

fig4.tight_layout(pad=2)
out4 = out_dir / 'fig4_product_count_dist.png'
fig4.savefig(out4, dpi=300, bbox_inches='tight', facecolor='white')
print(f"✅  Fig 4 saved → {out4}")
