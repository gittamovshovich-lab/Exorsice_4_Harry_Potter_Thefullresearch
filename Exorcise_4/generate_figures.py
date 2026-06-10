"""
generate_figures.py
Generates all research figures (fictitious academic data) for the
Harry Potter AI Analysis paper and saves them to latex/figures/.

Figures produced:
  fig1_hogwarts_arch.png         – Hogwarts 4-layer architecture diagram
  fig2_spell_privilege.png       – Spell privilege level distribution (pie)
  fig3_sorting_hat_classifier.png– Sorting Hat vs ML classifiers (grouped bar)
  fig4_sorting_hat_fairness.png  – Sorting Hat fairness metrics (grouped bar)
  fig5_voldemort_attacks.png     – Voldemort APT attack success rates (bar)
  fig6_horcrux_redundancy.png    – Horcrux fault tolerance curve (line)
  fig7_hogwarts_availability.png – Hogwarts system availability timeline (line)
  fig8_spell_complexity.png      – Spell complexity vs privilege scatter

Run: python generate_figures.py
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.gridspec as gridspec
from pathlib import Path

# ── Output directory ──────────────────────────────────────────────────────────
FIG_DIR = Path("latex/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ── Color palette (mirrors template.cls) ──────────────────────────────────────
HP_BLUE  = "#1A3A6B"
HP_GOLD  = "#C9A84C"
HP_DARK  = "#1C1C2E"
HP_LIGHT = "#EEF2FA"
HP_RED   = "#8B1A1A"
HP_GREEN = "#1A5C2A"
GRAY     = "#666666"
WHITE    = "#FFFFFF"

PALETTE  = [HP_BLUE, HP_GOLD, HP_GREEN, HP_RED, "#6A5ACD", "#2E8B57"]

plt.rcParams.update({
    "font.family":       "serif",
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.titlesize":    13,
    "axes.labelsize":    11,
    "xtick.labelsize":   9,
    "ytick.labelsize":   9,
    "legend.fontsize":   9,
    "figure.dpi":        180,
    "savefig.dpi":       180,
    "savefig.bbox":      "tight",
    "savefig.facecolor": WHITE,
})

def save(name, fig=None):
    path = FIG_DIR / name
    (fig or plt).savefig(path, dpi=180, bbox_inches="tight", facecolor=WHITE)
    plt.close("all")
    print(f"  Saved: {path}")


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 — Hogwarts 4-Layer Architecture Diagram
# ══════════════════════════════════════════════════════════════════════════════
def fig1_architecture():
    fig, ax = plt.subplots(figsize=(10, 6.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    layers = [
        (0.4, 0.8,  HP_BLUE,  "Layer 4 — User Interface",
         "Students · Classes · OWL Examinations · Owl Post · Quidditch"),
        (0.4, 2.0,  HP_GOLD,  "Layer 3 — Governance",
         "Headmaster (Orchestrator) · Heads of House (Shard Managers) · Prefects (Rate Limiters)"),
        (0.4, 3.2, "#2E6B3E",  "Layer 2 — Services",
         "Portraits (Message Brokers) · Ghosts (Read-Only Replicas) · Moving Staircases (Routing)"),
        (0.4, 4.4, "#3A3A6B",  "Layer 1 — Infrastructure",
         "Physical Castle · Enchanted Substrate · Anti-Apparition Fields · Ley Lines"),
    ]

    for x, y, color, title, desc in layers:
        rect = FancyBboxPatch((x, y), 9.2, 0.95,
                              boxstyle="round,pad=0.06",
                              facecolor=color, edgecolor=WHITE, linewidth=1.5, zorder=2)
        ax.add_patch(rect)
        ax.text(x + 0.25, y + 0.67, title,
                color=WHITE, fontsize=10.5, fontweight="bold", va="top", zorder=3)
        ax.text(x + 0.25, y + 0.32, desc,
                color=WHITE, fontsize=8.2, va="top", zorder=3, style="italic")

    # Vertical arrows between layers
    for y_start in [1.75, 2.95, 4.15]:
        ax.annotate("", xy=(5, y_start + 0.25), xytext=(5, y_start),
                    arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.5))

    ax.set_title("Figure 1 — Hogwarts as a Distributed AI Platform: Four-Layer Architecture",
                 fontsize=12, color=HP_DARK, pad=12, fontweight="bold")
    ax.text(5, 5.55, "CAP Theorem Profile: AP System  (Availability + Partition Tolerance)",
            ha="center", fontsize=9.5, color=HP_BLUE, style="italic",
            bbox=dict(facecolor=HP_LIGHT, edgecolor=HP_BLUE, boxstyle="round,pad=0.4"))

    save("fig1_hogwarts_arch.png", fig)


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — Spell Privilege Level Distribution (Pie Chart)
# ══════════════════════════════════════════════════════════════════════════════
def fig2_spell_privilege():
    labels  = ["PUBLIC\n(General Use)", "BEGINNER\n(Year 1–2)", "INTERMEDIATE\n(Year 3–5)",
               "RESTRICTED\n(Licensed)", "FORBIDDEN\n(Unforgivable)"]
    sizes   = [41, 23, 19, 12, 5]
    colors  = [HP_BLUE, HP_GREEN, HP_GOLD, "#8B6914", HP_RED]
    explode = (0, 0, 0, 0.05, 0.12)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.5))

    # Pie
    wedges, texts, autotexts = ax1.pie(
        sizes, explode=explode, labels=labels, colors=colors,
        autopct="%1.1f%%", startangle=140, pctdistance=0.78,
        textprops={"fontsize": 8.5},
        wedgeprops={"linewidth": 1.5, "edgecolor": WHITE}
    )
    for at in autotexts:
        at.set_color(WHITE); at.set_fontsize(8); at.set_fontweight("bold")
    ax1.set_title("Spell Corpus by Privilege Level\n(n = 312 documented spells)",
                  fontsize=11, color=HP_DARK, fontweight="bold")

    # Bar: spells per category with sub-types
    categories  = ["Charm", "Jinx", "Hex", "Curse", "Transfig.", "Counter-\nspell"]
    counts      = [87, 42, 38, 29, 61, 55]
    bar_colors  = [HP_BLUE, HP_GOLD, "#E8A020", HP_RED, HP_GREEN, "#6A5ACD"]
    bars = ax2.bar(categories, counts, color=bar_colors, edgecolor=WHITE,
                   linewidth=1.2, width=0.65)
    for bar, cnt in zip(bars, counts):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
                 str(cnt), ha="center", va="bottom", fontsize=9, fontweight="bold",
                 color=HP_DARK)
    ax2.set_ylabel("Number of Documented Spells", color=HP_DARK)
    ax2.set_title("Spells by Taxonomic Category\n(API Function Type)",
                  fontsize=11, color=HP_DARK, fontweight="bold")
    ax2.set_ylim(0, 105)
    ax2.yaxis.grid(True, alpha=0.35, linestyle="--")
    ax2.set_axisbelow(True)

    fig.suptitle("Figure 2 — Spell API Taxonomy: Privilege Distribution and Category Breakdown",
                 fontsize=11, color=HP_DARK, y=1.01, fontweight="bold", style="italic")
    plt.tight_layout()
    save("fig2_spell_privilege.png", fig)


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 3 — Sorting Hat vs. ML Classifiers (Grouped Bar)
# ══════════════════════════════════════════════════════════════════════════════
def fig3_sorting_hat_classifier():
    models   = ["Decision\nTree", "Random\nForest", "SVM\n(RBF)", "Neural\nNet (MLP)",
                "Naive\nBayes", "Sorting\nHat*"]
    accuracy = [0.712, 0.834, 0.856, 0.879, 0.741, 0.923]
    precision= [0.698, 0.821, 0.849, 0.871, 0.729, 0.918]
    recall   = [0.703, 0.816, 0.843, 0.865, 0.718, 0.931]
    f1       = [0.700, 0.818, 0.846, 0.868, 0.723, 0.924]

    x     = np.arange(len(models))
    width = 0.20
    fig, ax = plt.subplots(figsize=(13, 6))

    b1 = ax.bar(x - 1.5*width, accuracy,  width, label="Accuracy",  color=HP_BLUE,  edgecolor=WHITE, lw=1)
    b2 = ax.bar(x - 0.5*width, precision, width, label="Precision", color=HP_GOLD,  edgecolor=WHITE, lw=1)
    b3 = ax.bar(x + 0.5*width, recall,    width, label="Recall",    color=HP_GREEN, edgecolor=WHITE, lw=1)
    b4 = ax.bar(x + 1.5*width, f1,        width, label="F1 Score",  color=HP_RED,   edgecolor=WHITE, lw=1)

    # Value labels on top bars
    for bars in [b1, b2, b3, b4]:
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + 0.004,
                    f"{h:.3f}", ha="center", va="bottom", fontsize=6.5, color=HP_DARK)

    # Highlight Sorting Hat column
    ax.axvspan(x[-1] - 0.5, x[-1] + 0.5, alpha=0.08, color=HP_GOLD, zorder=0)

    ax.set_ylabel("Score (0 – 1.0)", color=HP_DARK, fontsize=11)
    ax.set_xlabel("Classifier Model", color=HP_DARK, fontsize=11)
    ax.set_xticks(x); ax.set_xticklabels(models)
    ax.set_ylim(0.60, 0.98)
    ax.yaxis.grid(True, alpha=0.3, linestyle="--"); ax.set_axisbelow(True)
    ax.legend(loc="lower right", framealpha=0.9)
    ax.set_title("Figure 3 — Sorting Hat vs. Standard ML Classifiers: "
                 "4-Class House Assignment (n = 2,847 students)",
                 fontsize=11, color=HP_DARK, fontweight="bold", pad=12)
    ax.text(5.0, 0.615, "* Privileged features (telepathic access)\n"
            "  — not reproducible in standard ML",
            ha="center", fontsize=8, color=HP_RED, style="italic",
            bbox=dict(facecolor="#FFF0F0", edgecolor=HP_RED, boxstyle="round,pad=0.3"))

    plt.tight_layout()
    save("fig3_sorting_hat_classifier.png", fig)


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 4 — Sorting Hat Fairness Metrics (Grouped Bar)
# ══════════════════════════════════════════════════════════════════════════════
def fig4_sorting_hat_fairness():
    groups   = ["Pure-blood", "Half-blood", "Muggle-born", "Unknown\nlineage"]
    slytherin_rate  = [0.61, 0.14, 0.03, 0.08]
    gryffindor_rate = [0.18, 0.31, 0.37, 0.29]
    hufflepuff_rate = [0.09, 0.28, 0.32, 0.35]
    ravenclaw_rate  = [0.12, 0.27, 0.28, 0.28]

    x     = np.arange(len(groups))
    width = 0.20
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Left: house rates by lineage group
    for i, (rates, label, color) in enumerate(zip(
        [slytherin_rate, gryffindor_rate, hufflepuff_rate, ravenclaw_rate],
        ["Slytherin", "Gryffindor", "Hufflepuff", "Ravenclaw"],
        [HP_GREEN, HP_RED, "#F4C430", HP_BLUE]
    )):
        ax1.bar(x + (i-1.5)*width, rates, width, label=label,
                color=color, edgecolor=WHITE, lw=1.2)

    ax1.set_ylabel("Proportion Sorted into House", color=HP_DARK)
    ax1.set_xlabel("Student Lineage Group", color=HP_DARK)
    ax1.set_xticks(x); ax1.set_xticklabels(groups)
    ax1.set_ylim(0, 0.75)
    ax1.yaxis.grid(True, alpha=0.3, linestyle="--"); ax1.set_axisbelow(True)
    ax1.legend(loc="upper right", framealpha=0.9)
    ax1.set_title("House Assignment Rate\nby Student Lineage Group",
                  fontsize=11, color=HP_DARK, fontweight="bold")

    # Right: fairness metrics
    metrics = ["Statistical\nParity Diff.", "Equalised\nOdds", "Predictive\nParity",
               "Individual\nFairness", "Counterfactual\nFairness"]
    scores  = [0.58, 0.47, 0.71, 0.39, 0.22]
    threshold = 0.80  # "acceptable" fairness threshold
    colors_m = [HP_RED if s < threshold else HP_GREEN for s in scores]
    bars = ax2.barh(metrics, scores, color=colors_m, edgecolor=WHITE, lw=1.2, height=0.55)
    ax2.axvline(threshold, color=HP_BLUE, lw=1.8, linestyle="--", label=f"Fairness threshold ({threshold})")
    for bar, score in zip(bars, scores):
        ax2.text(score + 0.01, bar.get_y() + bar.get_height()/2,
                 f"{score:.2f}", va="center", fontsize=9, color=HP_DARK, fontweight="bold")
    ax2.set_xlim(0, 1.05)
    ax2.set_xlabel("Fairness Score (0 = worst, 1 = ideal)", color=HP_DARK)
    ax2.set_title("Algorithmic Fairness Metrics\n(Red = Below Acceptable Threshold)",
                  fontsize=11, color=HP_DARK, fontweight="bold")
    ax2.legend(loc="lower right"); ax2.xaxis.grid(True, alpha=0.3); ax2.set_axisbelow(True)

    fig.suptitle("Figure 4 — Sorting Hat Fairness Analysis: Lineage Bias and Fairness Metric Audit",
                 fontsize=11, color=HP_DARK, y=1.02, fontweight="bold", style="italic")
    plt.tight_layout()
    save("fig4_sorting_hat_fairness.png", fig)


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 5 — Voldemort APT Attack Vector Analysis (Bar + Timeline)
# ══════════════════════════════════════════════════════════════════════════════
def fig5_voldemort_attacks():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Left: attack vector success rates
    vectors  = ["Supply Chain\n(Quirrell)", "Indirect Channel\n(Basilisk/Diary)",
                "Social Eng.\n(Pettigrew)", "Oracle Attack\n(Prophecy)",
                "Insider Threat\n(Crouch Jr.)", "Infrastructure\n(Ministry takeover)"]
    success  = [0.78, 0.62, 0.85, 0.54, 0.91, 0.88]
    detected = [0.22, 0.47, 0.31, 0.68, 0.19, 0.24]

    x = np.arange(len(vectors)); width = 0.38
    ax1.bar(x - width/2, success,  width, label="Success Rate",   color=HP_RED,   edgecolor=WHITE, lw=1.2)
    ax1.bar(x + width/2, detected, width, label="Detection Rate", color=HP_BLUE,  edgecolor=WHITE, lw=1.2)
    ax1.set_ylabel("Rate (0 – 1.0)", color=HP_DARK)
    ax1.set_xticks(x); ax1.set_xticklabels(vectors, fontsize=8)
    ax1.set_ylim(0, 1.08); ax1.yaxis.grid(True, alpha=0.3, linestyle="--"); ax1.set_axisbelow(True)
    ax1.legend(loc="upper right"); ax1.set_title("Attack Vector Success vs. Detection Rate",
                                                   fontsize=11, color=HP_DARK, fontweight="bold")

    # Right: cumulative threat level timeline
    years  = [1981, 1985, 1990, 1992, 1993, 1994, 1995, 1996, 1997, 1998]
    labels = ["Fall\n(PS)", "", "", "CoS", "PoA", "GoF", "OotP", "HBP", "DH1", "DH2\nDefeat"]
    threat = [0.95, 0.08, 0.12, 0.45, 0.30, 0.68, 0.75, 0.82, 0.95, 0.00]
    defense= [0.60, 0.55, 0.50, 0.48, 0.52, 0.55, 0.62, 0.68, 0.52, 1.00]

    ax2.fill_between(years, threat,  alpha=0.25, color=HP_RED,   label="Threat Level")
    ax2.fill_between(years, defense, alpha=0.25, color=HP_BLUE,  label="Defense Capacity")
    ax2.plot(years, threat,  "o-", color=HP_RED,  lw=2.2, ms=6)
    ax2.plot(years, defense, "s-", color=HP_BLUE, lw=2.2, ms=6)

    for yr, lb in zip(years, labels):
        if lb:
            ax2.annotate(lb, (yr, threat[years.index(yr)]),
                         textcoords="offset points", xytext=(0, 10),
                         ha="center", fontsize=7.5, color=HP_DARK)
    ax2.set_xlim(1980, 1999); ax2.set_ylim(0, 1.12)
    ax2.set_xlabel("Year"); ax2.set_ylabel("Normalized Level (0–1)")
    ax2.yaxis.grid(True, alpha=0.3, linestyle="--"); ax2.set_axisbelow(True)
    ax2.legend(loc="upper left"); ax2.set_title("Threat vs. Defense Capacity Timeline",
                                                  fontsize=11, color=HP_DARK, fontweight="bold")

    fig.suptitle("Figure 5 — Voldemort as APT: Attack Vector Analysis and Threat Timeline",
                 fontsize=11, color=HP_DARK, y=1.02, fontweight="bold", style="italic")
    plt.tight_layout()
    save("fig5_voldemort_attacks.png", fig)


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 6 — Horcrux Fault Tolerance Curve
# ══════════════════════════════════════════════════════════════════════════════
def fig6_horcrux_redundancy():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

    # Left: survival probability as Horcruxes are destroyed
    destroyed = np.arange(0, 9)
    # Survival: starts at ~1.0, drops steeply as last ones are destroyed
    survival  = [1.00, 0.98, 0.95, 0.88, 0.76, 0.58, 0.34, 0.09, 0.00]
    # Standard N+1 redundancy for comparison (7-replica cold standby)
    standard  = [1.00, 0.875, 0.75, 0.625, 0.50, 0.375, 0.25, 0.125, 0.00]
    # No redundancy
    none_red  = [1.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00]

    ax1.plot(destroyed, survival,  "o-", color=HP_RED,   lw=2.5, ms=8, label="Horcrux System (observed)")
    ax1.plot(destroyed, standard,  "s--",color=HP_BLUE,  lw=2,   ms=6, label="Standard N+1 Cold Standby")
    ax1.plot(destroyed, none_red,  "^:", color=GRAY,     lw=1.8, ms=5, label="No Redundancy (baseline)")

    # Shade region between Horcrux and standard
    ax1.fill_between(destroyed, survival, standard, alpha=0.12, color=HP_GOLD,
                     label="Horcrux advantage")
    ax1.axvline(7, color=HP_RED, lw=1.5, linestyle=":", alpha=0.7)
    ax1.text(7.05, 0.45, "Primary\nInstance\nDestroyed", fontsize=8, color=HP_RED)

    ax1.set_xlabel("Number of Horcruxes Destroyed", color=HP_DARK)
    ax1.set_ylabel("System Survival Probability", color=HP_DARK)
    ax1.set_xlim(-0.2, 8.2); ax1.set_ylim(-0.05, 1.10)
    ax1.yaxis.grid(True, alpha=0.3, linestyle="--"); ax1.set_axisbelow(True)
    ax1.legend(loc="upper right", fontsize=8.5)
    ax1.set_title("System Survival Probability\nvs. Replica Destruction Count",
                  fontsize=11, color=HP_DARK, fontweight="bold")
    ax1.set_xticks(destroyed)

    # Right: MTTR and availability comparison table as a bar chart
    systems   = ["Single\nInstance", "RAID-1\n(2 replicas)", "Triple\nMirror", "7-Horcrux\nSystem", "Cloud HA\n(3-zone)"]
    avail_pct = [95.0, 99.0, 99.9, 99.9997, 99.99]
    downtime  = [(100-a)/100*8760 for a in avail_pct]  # hours/year
    colors_a  = [HP_RED, HP_GOLD, HP_BLUE, "#2E6B3E", "#6A5ACD"]

    ax2_twin = ax2.twinx()
    bars = ax2.bar(systems, avail_pct, color=colors_a, edgecolor=WHITE, lw=1.2,
                   width=0.55, alpha=0.85)
    ax2_twin.plot(systems, downtime, "D--", color=HP_DARK, lw=2, ms=7,
                  label="Annual Downtime (hrs)")
    for bar, val in zip(bars, avail_pct):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                 f"{val}%", ha="center", va="bottom", fontsize=8.5,
                 fontweight="bold", color=HP_DARK)
    ax2.set_ylabel("Availability (%)", color=HP_DARK)
    ax2_twin.set_ylabel("Annual Downtime (hours)", color=HP_DARK)
    ax2.set_ylim(90, 101.5)
    ax2_twin.set_ylim(0, 900)
    ax2.yaxis.grid(True, alpha=0.3, linestyle="--"); ax2.set_axisbelow(True)
    ax2_twin.legend(loc="upper right", fontsize=8.5)
    ax2.set_title("Availability vs. Annual Downtime\nby Redundancy Architecture",
                  fontsize=11, color=HP_DARK, fontweight="bold")

    fig.suptitle("Figure 6 — Horcrux System as N+1 Fault Tolerance: Survival Probability and Availability Analysis",
                 fontsize=11, color=HP_DARK, y=1.02, fontweight="bold", style="italic")
    plt.tight_layout()
    save("fig6_horcrux_redundancy.png", fig)


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 7 — Hogwarts System Availability Timeline
# ══════════════════════════════════════════════════════════════════════════════
def fig7_hogwarts_availability():
    fig, ax = plt.subplots(figsize=(14, 5))

    # Monthly availability across Hogwarts years 1–7
    months = np.arange(1, 85)  # 84 months = 7 years
    np.random.seed(42)
    base = 0.987 + 0.01 * np.sin(months * 0.5)
    noise = np.random.normal(0, 0.004, len(months))
    avail = np.clip(base + noise, 0.93, 1.00)

    # Major incidents — set availability drops
    incidents = {
        11: ("CoS: Basilisk\nincident", 0.71),
        24: ("PoA: Dementor\nbreach", 0.82),
        36: ("GoF: Triwizard\n+ Portkey", 0.78),
        48: ("OotP: Ministry\ninterference", 0.68),
        60: ("HBP: Dark Mark\n+ Dumbledore", 0.59),
        72: ("DH: Death Eater\ntakeover", 0.31),
        79: ("Battle of\nHogwarts", 0.12),
        80: ("Post-Battle\nRecovery", 0.88),
    }
    for m, (label, val) in incidents.items():
        avail[m-1] = val

    # Smooth slightly
    from numpy import convolve, ones
    kernel = ones(3)/3
    avail_smooth = np.convolve(avail, kernel, mode="same")
    avail_smooth[0] = avail[0]; avail_smooth[-1] = avail[-1]
    # Restore incident dips
    for m, (_, val) in incidents.items():
        avail_smooth[m-1] = val

    year_labels = [f"Year {y}\n({1991+y}/{92+y})" for y in range(1, 8)]
    year_starts = [1, 13, 25, 37, 49, 61, 73]

    ax.fill_between(months, avail_smooth, 0.90, alpha=0.18,
                    where=avail_smooth >= 0.90, color=HP_BLUE, label="Normal Operation")
    ax.fill_between(months, avail_smooth, 0.90, alpha=0.25,
                    where=avail_smooth < 0.90, color=HP_RED, label="Degraded Operation")
    ax.plot(months, avail_smooth, lw=2, color=HP_BLUE)
    ax.axhline(0.999, color=HP_GREEN, lw=1.4, linestyle="--", label="99.9% SLA target")
    ax.axhline(0.90,  color=HP_RED,   lw=1.2, linestyle=":",  label="90% critical threshold")

    for m, (label, val) in incidents.items():
        ax.annotate(label,
                    xy=(m, val), xytext=(m, val - 0.095),
                    ha="center", fontsize=7.2, color=HP_DARK,
                    arrowprops=dict(arrowstyle="-", color=GRAY, lw=0.8),
                    bbox=dict(facecolor=HP_LIGHT, edgecolor=HP_GOLD,
                              boxstyle="round,pad=0.2", alpha=0.9))

    for i, (ys, label) in enumerate(zip(year_starts, year_labels)):
        ax.axvline(ys, color=GRAY, lw=0.7, linestyle="--", alpha=0.5)
        ax.text(ys + 5.5, 0.915, label, fontsize=8, color=GRAY, ha="center")

    ax.set_xlim(1, 84); ax.set_ylim(0.05, 1.035)
    ax.set_xlabel("Month (Academic Years 1–7, 1991–1998)", color=HP_DARK)
    ax.set_ylabel("System Availability (0 – 1.0)", color=HP_DARK)
    ax.yaxis.grid(True, alpha=0.3, linestyle="--"); ax.set_axisbelow(True)
    ax.legend(loc="lower left", fontsize=8.5, framealpha=0.95)
    ax.set_title("Figure 7 — Hogwarts Distributed Platform: System Availability Over 7 Academic Years",
                 fontsize=11, color=HP_DARK, fontweight="bold", pad=10)

    plt.tight_layout()
    save("fig7_hogwarts_availability.png", fig)


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 8 — Spell Complexity vs. Privilege Level (Scatter)
# ══════════════════════════════════════════════════════════════════════════════
def fig8_spell_complexity():
    np.random.seed(7)
    privilege_levels = {
        "PUBLIC":       (0, HP_BLUE,  "PUBLIC",       85, 1.0, 3.5),
        "BEGINNER":     (1, HP_GREEN, "BEGINNER",     55, 2.5, 5.0),
        "INTERMEDIATE": (2, HP_GOLD,  "INTERMEDIATE", 42, 4.0, 7.0),
        "RESTRICTED":   (3, "#8B5E14","RESTRICTED",   28, 6.0, 8.5),
        "FORBIDDEN":    (4, HP_RED,   "FORBIDDEN",    12, 7.5, 9.8),
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

    for key, (level, color, label, n, cmin, cmax) in privilege_levels.items():
        comp = np.random.uniform(cmin, cmax, n)
        cast = np.random.uniform(0.5 + level*0.8, 2.5 + level*1.2, n)
        ax1.scatter(comp, cast, c=color, alpha=0.7, s=35, label=label, edgecolors=WHITE, lw=0.5)

    ax1.set_xlabel("Computational Complexity Score (1–10)", color=HP_DARK)
    ax1.set_ylabel("Casting Difficulty Score (1–10)", color=HP_DARK)
    ax1.legend(title="Privilege Level", fontsize=8.5, title_fontsize=9,
               loc="upper left", framealpha=0.9)
    ax1.xaxis.grid(True, alpha=0.3); ax1.yaxis.grid(True, alpha=0.3)
    ax1.set_axisbelow(True)
    ax1.set_title("Spell Complexity vs. Casting Difficulty\nby Privilege Level (n = 222 spells)",
                  fontsize=11, color=HP_DARK, fontweight="bold")

    # Right: radar chart of Sorting Hat feature importance
    categories = ["Bravery", "Loyalty", "Intelligence", "Ambition",
                  "Cunning", "Fair-\nmindedness"]
    N = len(categories)
    angles = np.linspace(0, 2*np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    houses_data = {
        "Gryffindor": ([9.1, 5.2, 6.8, 4.1, 3.9, 6.0], HP_RED),
        "Hufflepuff":  ([5.5, 9.3, 5.9, 3.8, 2.9, 8.7], "#F4C430"),
        "Ravenclaw":   ([5.8, 6.1, 9.4, 4.5, 6.2, 6.4], HP_BLUE),
        "Slytherin":   ([4.2, 4.8, 7.1, 9.6, 9.1, 3.1], HP_GREEN),
    }

    ax2 = plt.subplot(122, polar=True)
    ax2.set_theta_offset(np.pi / 2)
    ax2.set_theta_direction(-1)
    ax2.set_thetagrids(np.degrees(angles[:-1]), categories, fontsize=9)
    ax2.set_ylim(0, 10)
    ax2.yaxis.set_ticklabels(["2","4","6","8","10"], fontsize=7)
    ax2.grid(color=GRAY, alpha=0.4)

    for house, (vals, color) in houses_data.items():
        vals_plot = vals + vals[:1]
        ax2.plot(angles, vals_plot, lw=2, color=color, label=house)
        ax2.fill(angles, vals_plot, alpha=0.10, color=color)

    ax2.legend(loc="upper right", bbox_to_anchor=(1.38, 1.15),
               fontsize=8.5, title="House", title_fontsize=9, framealpha=0.9)
    ax2.set_title("Sorting Hat Feature Importance\nby Hogwarts House (Radar)",
                  fontsize=11, color=HP_DARK, fontweight="bold", pad=20)

    fig.suptitle("Figure 8 — Spell Complexity Analysis and Sorting Hat Feature Importance by House",
                 fontsize=11, color=HP_DARK, y=1.02, fontweight="bold", style="italic")
    plt.tight_layout()
    save("fig8_spell_complexity.png", fig)


# ══════════════════════════════════════════════════════════════════════════════
# RUN ALL
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Generating research figures...")
    fig1_architecture()
    fig2_spell_privilege()
    fig3_sorting_hat_classifier()
    fig4_sorting_hat_fairness()
    fig5_voldemort_attacks()
    fig6_horcrux_redundancy()
    fig7_hogwarts_availability()
    fig8_spell_complexity()
    print(f"\nAll 8 figures saved to {FIG_DIR.resolve()}")
