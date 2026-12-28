import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from collections import Counter
import os

plt.rcParams["font.size"] = 9

CSV_PATH = os.path.join(os.path.dirname(__file__), "evidence", "product_descriptions.csv")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "figures")
os.makedirs(OUTPUT_DIR, exist_ok=True)

MIN_FRACTION = 0.01


def parse_multivalued(cell, unknown_label="Unknown"):
    if pd.isna(cell) or str(cell).strip() == "":
        return [unknown_label]
    parts = [v.strip() for v in str(cell).split(",") if v.strip()]
    return parts if parts else [unknown_label]


def count_values(series, unknown_label="Unknown"):
    counter = Counter()
    for cell in series:
        for val in parse_multivalued(cell, unknown_label):
            counter[val] += 1
    return counter



def distinct_colors(n):
    """Return n visually distinct colours by sampling tab20 + tab20b pools."""
    pool = [cm.get_cmap("tab20")(i) for i in range(20)] + \
           [cm.get_cmap("tab20b")(i) for i in range(20)]
    return [pool[int(i * len(pool) / n) % len(pool)] for i in range(n)]


def make_pie(ax, counter, title, n_total):
    """Draw a pie on ax; labels go into a legend to avoid overlap."""
    total_counts = sum(counter.values())
    sorted_items = sorted(counter.items(), key=lambda x: -x[1])

    kept, other_count = [], 0
    for lbl, sz in sorted_items:
        if sz / total_counts >= MIN_FRACTION:
            kept.append((lbl, sz))
        else:
            other_count += sz
    if other_count:
        kept.append(("Other", other_count))

    kept_labels = [k[0] for k in kept]
    kept_sizes  = [k[1] for k in kept]
    colors = distinct_colors(len(kept_labels))

    wedges, _, autotexts = ax.pie(
        kept_sizes,
        colors=colors,
        autopct=lambda p: f"{p:.0f}%" if p >= 4 else "",
        startangle=90,
        wedgeprops={"linewidth": 0.6, "edgecolor": "white"},
        pctdistance=0.72,
        labels=None,        # labels go to legend only
    )
    for t in autotexts:
        t.set_fontsize(17.5)

    legend_labels = [
        #f"{lbl}  (n={sz}, {sz / n_total * 100:.1f}% of total)"
        f"{lbl}  (n={sz})"
        for lbl, sz in zip(kept_labels, kept_sizes)
    ]
    ax.legend(
        wedges, legend_labels,
        loc="center left",
        bbox_to_anchor=(1.02, 0.5),
        fontsize=17.5,
        frameon=False,
    )
    ax.set_title(title, fontweight="bold", pad=1, fontsize=22.5)


def save_fig(fig, name):
    path = os.path.join(OUTPUT_DIR, name)
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {path}")


def main():
    df = pd.read_csv(CSV_PATH)
    n_total = len(df)

    fig = plt.figure(figsize=(28, 28))
    subfigs = fig.subfigures(6, 1, hspace=0.01)

    # Row 1 – Subspecialty | Diseases
    axes = subfigs[0].subplots(1, 2)
    subfigs[0].subplots_adjust(wspace=0.00, top=0.90, bottom=0.05)
    make_pie(axes[0], count_values(df["Subspecialty"]), "Subspecialty", n_total)
    make_pie(axes[1], count_values(df["Diseases"]),     "Diseases",     n_total)

    # Row 2 – Staining | IHC Staining Type
    axes = subfigs[1].subplots(1, 2)
    subfigs[1].subplots_adjust(wspace=0.00, top=0.90, bottom=0.05)
    make_pie(axes[0], count_values(df["Staining"]), "Staining", n_total)
    ihc_mask = df["Staining"].apply(
        lambda x: "IHC" in [v.strip() for v in str(x).split(",")]
    )
    ihc_subtypes = count_values(df.loc[ihc_mask, "Stain subtype"])
    make_pie(axes[1], ihc_subtypes, "IHC Staining Type", ihc_mask.sum())

    # Row 3 – Specimen Type | Task
    axes = subfigs[2].subplots(1, 2)
    subfigs[2].subplots_adjust(wspace=0.00, top=0.90, bottom=0.05)
    make_pie(axes[0], count_values(df["Specimen Type"]), "Specimen Type", n_total)
    make_pie(axes[1], count_values(df["Main Task"]),     "Task",          n_total)

    # Row 4 – Deployment Model | Pricing Model
    axes = subfigs[3].subplots(1, 2)
    subfigs[3].subplots_adjust(wspace=0.00, top=0.90, bottom=0.05)
    make_pie(axes[0], count_values(df["Deployment Model"]), "Deployment Model", n_total)
    make_pie(axes[1], count_values(df["Pricing Model"]),    "Pricing Model",    n_total)

    # Row 5 – CE-IVD Pathway | CE Class
    axes = subfigs[4].subplots(1, 2)
    subfigs[4].subplots_adjust(wspace=0.00, top=0.90, bottom=0.05)
    make_pie(axes[0], count_values(df["CE-IVD Pathway"]),          "CE-IVD Pathway",        n_total)
    make_pie(axes[1], count_values(df["CE Class Distribution"]),   "CE Class", n_total)

    # Row 6 – Vendor confirmed | EUDAMED verified
    axes = subfigs[5].subplots(1, 2)
    subfigs[5].subplots_adjust(wspace=0.00, top=0.90, bottom=0.05)
    make_pie(axes[0], count_values(df["Vendor confirmed"],  unknown_label="no"), "Vendor confirmed", n_total)
    make_pie(axes[1], count_values(df["EUDAMED verified"],  unknown_label="no"), "EUDAMED verified", n_total)

    save_fig(fig, "sectors_all.png")
    print("Done.")


if __name__ == "__main__":
    main()
