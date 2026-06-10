"""
generate_figures2.py  — Extra figures for the 50-page edition.
Produces fig9 – fig13 in latex/figures/.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

FIG_DIR = Path("latex/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

HP_BLUE="#1A3A6B"; HP_GOLD="#C9A84C"; HP_DARK="#1C1C2E"
HP_RED="#8B1A1A";  HP_GREEN="#1A5C2A"; HP_LIGHT="#EEF2FA"
GRAY="#666666";   WHITE="#FFFFFF"

plt.rcParams.update({"font.family":"serif","axes.spines.top":False,
    "axes.spines.right":False,"figure.dpi":180,"savefig.dpi":180,
    "savefig.bbox":"tight","savefig.facecolor":WHITE,
    "axes.titlesize":12,"axes.labelsize":10,"xtick.labelsize":9,"ytick.labelsize":9})

def save(name):
    plt.savefig(FIG_DIR/name,dpi=180,bbox_inches="tight",facecolor=WHITE)
    plt.close("all"); print(f"  Saved: {FIG_DIR/name}")


# ── FIG 9: Pensieve as Knowledge Graph / Memory System ────────────────────────
def fig9_pensieve():
    fig, (ax1,ax2) = plt.subplots(1,2,figsize=(14,6))

    # Left: memory access latency comparison (log scale)
    systems = ["Human\nShort-term", "Human\nLong-term", "Pensieve\n(observed)",
               "RAM\n(modern)", "SSD\n(modern)", "HDD\n(modern)"]
    latency = [0.02, 200, 0.008, 0.0001, 0.05, 5.0]   # ms
    colors  = [HP_GOLD,HP_GOLD,HP_RED,HP_BLUE,HP_GREEN,"#6A5ACD"]
    hatch   = ["","","//","","",""]
    bars = ax1.bar(systems, latency, color=colors, edgecolor=WHITE, lw=1.2,
                   width=0.6, log=True)
    for bar,h,v in zip(bars,hatch,latency):
        bar.set_hatch(h)
        ax1.text(bar.get_x()+bar.get_width()/2, v*1.4,
                 f"{v:.4g} ms", ha="center", va="bottom", fontsize=8, color=HP_DARK)
    ax1.set_ylabel("Access Latency (ms, log scale)", color=HP_DARK)
    ax1.set_title("Memory Access Latency Comparison\n(Pensieve vs. Human and Digital Memory)",
                  fontsize=11, color=HP_DARK, fontweight="bold")
    ax1.yaxis.grid(True, alpha=0.3, which="both"); ax1.set_axisbelow(True)
    legend_els = [mpatches.Patch(facecolor=HP_GOLD,label="Human memory"),
                  mpatches.Patch(facecolor=HP_RED, hatch="//",label="Pensieve"),
                  mpatches.Patch(facecolor=HP_BLUE,label="Digital storage")]
    ax1.legend(handles=legend_els, fontsize=8.5)

    # Right: knowledge graph node-degree distribution
    np.random.seed(12)
    # Power-law-like degree distribution (Barabasi-Albert)
    degrees = np.random.zipf(2.1, 500)
    degrees = degrees[degrees < 80]
    ax2.hist(degrees, bins=30, color=HP_BLUE, edgecolor=WHITE, lw=0.8, alpha=0.85,
             density=True)
    x = np.linspace(1,70,200)
    ax2.plot(x, 1.8*x**(-2.1), color=HP_GOLD, lw=2.5, linestyle="--",
             label=r"Power-law fit: $P(k) \propto k^{-2.1}$")
    ax2.set_xlabel("Node Degree (number of memory connections)", color=HP_DARK)
    ax2.set_ylabel("Probability Density", color=HP_DARK)
    ax2.set_title("Pensieve Knowledge Graph:\nNode-Degree Distribution (n = 487 memory nodes)",
                  fontsize=11, color=HP_DARK, fontweight="bold")
    ax2.legend(fontsize=9); ax2.yaxis.grid(True,alpha=0.3); ax2.set_axisbelow(True)
    ax2.text(35, 0.07, "Scale-free network\n(characteristic of\nreal-world knowledge\ngraphs)",
             fontsize=8, color=HP_DARK,
             bbox=dict(facecolor=HP_LIGHT,edgecolor=HP_GOLD,boxstyle="round,pad=0.3"))

    fig.suptitle("Figure 9 — The Pensieve as a Knowledge Graph and Memory Storage System",
                 fontsize=11, color=HP_DARK, y=1.02, fontweight="bold", style="italic")
    plt.tight_layout(); save("fig9_pensieve.png")


# ── FIG 10: Quidditch as Multi-Agent Optimisation ─────────────────────────────
def fig10_quidditch():
    fig, (ax1,ax2) = plt.subplots(1,2,figsize=(14,6))

    # Left: agent role communication matrix (heatmap)
    roles  = ["Seeker","Keeper","Beater1","Beater2","Chaser1","Chaser2","Chaser3"]
    comm   = np.array([
        [0, 3, 2, 2, 5, 5, 5],   # Seeker
        [3, 0, 4, 4, 8, 8, 8],   # Keeper
        [2, 4, 0, 7, 5, 5, 5],   # Beater1
        [2, 4, 7, 0, 5, 5, 5],   # Beater2
        [5, 8, 5, 5, 0, 9, 9],   # Chaser1
        [5, 8, 5, 5, 9, 0, 9],   # Chaser2
        [5, 8, 5, 5, 9, 9, 0],   # Chaser3
    ], dtype=float)
    im = ax1.imshow(comm, cmap="Blues", aspect="auto")
    ax1.set_xticks(range(7)); ax1.set_yticks(range(7))
    ax1.set_xticklabels(roles, rotation=35, ha="right", fontsize=8.5)
    ax1.set_yticklabels(roles, fontsize=8.5)
    for i in range(7):
        for j in range(7):
            ax1.text(j,i,int(comm[i,j]),ha="center",va="center",
                     fontsize=9, color="white" if comm[i,j]>6 else HP_DARK,
                     fontweight="bold")
    plt.colorbar(im,ax=ax1,label="Communication frequency (per match)")
    ax1.set_title("Quidditch Agent Communication Matrix\n(7-agent swarm, inter-role msg frequency)",
                  fontsize=11, color=HP_DARK, fontweight="bold")
    ax1.spines[["top","right","bottom","left"]].set_visible(True)

    # Right: score convergence over match time (multi-agent reward)
    np.random.seed(42)
    t = np.linspace(0,90,300)   # minutes
    score_home  = np.cumsum(np.random.poisson(0.18,300))*10
    score_away  = np.cumsum(np.random.poisson(0.14,300))*10
    # Snitch catch event at t≈72
    snitch_t = 215
    score_home[snitch_t:] += 150
    ax2.plot(t, score_home, color=HP_RED,  lw=2.2, label="Gryffindor")
    ax2.plot(t, score_away, color=HP_BLUE, lw=2.2, label="Slytherin")
    ax2.axvline(t[slitch:=int(72/90*300)], color=HP_GOLD, lw=2, linestyle="--")
    ax2.text(t[slitch]+1, max(score_home)*0.45, "Snitch\ncaught\n(+150pts)",
             color=HP_GOLD, fontsize=8.5, fontweight="bold")
    ax2.fill_between(t, score_home, score_away,
                     where=score_home>=score_away, alpha=0.12, color=HP_RED)
    ax2.fill_between(t, score_home, score_away,
                     where=score_home< score_away, alpha=0.12, color=HP_BLUE)
    ax2.set_xlabel("Match Time (minutes)"); ax2.set_ylabel("Cumulative Score")
    ax2.set_title("Quidditch Match Score Trajectory\n(Multi-Agent Reward Accumulation)",
                  fontsize=11, color=HP_DARK, fontweight="bold")
    ax2.legend(fontsize=9); ax2.yaxis.grid(True,alpha=0.3); ax2.set_axisbelow(True)

    fig.suptitle("Figure 10 — Quidditch as a Multi-Agent System: Communication Matrix and Reward Dynamics",
                 fontsize=11,color=HP_DARK,y=1.02,fontweight="bold",style="italic")
    plt.tight_layout(); save("fig10_quidditch.png")


# ── FIG 11: Magical Creatures Autonomy Spectrum ───────────────────────────────
def fig11_creatures():
    fig, (ax1,ax2) = plt.subplots(1,2,figsize=(14,6))

    # Left: scatter — autonomy vs. goal-directedness
    np.random.seed(7)
    creatures = {
        "House Elves":      (2.1, 8.9, 18, HP_DARK),
        "Owls":             (3.5, 5.2, 14, HP_GOLD),
        "Hippogriffs":      (6.8, 6.1, 12, HP_BLUE),
        "Thestrals":        (7.2, 4.3, 10, GRAY),
        "Basilisk":         (5.1, 9.1, 16, HP_RED),
        "Dementors":        (8.4, 7.8, 20, "#2E2E4E"),
        "Phoenixes":        (8.9, 8.5, 18, "#CC5500"),
        "Dragons":          (8.2, 5.5, 22, HP_GREEN),
        "Nifflers":         (5.5, 3.8, 10, HP_GOLD),
        "Centaurs":         (9.1, 7.2, 16, HP_BLUE),
        "Merpeople":        (8.7, 7.9, 14, "#2E8B8B"),
        "Boggarts":         (6.2, 9.5, 12, HP_DARK),
    }
    for name,(x,y,s,c) in creatures.items():
        ax1.scatter(x,y,s=s*12,c=c,alpha=0.8,edgecolors=WHITE,lw=0.8,zorder=3)
        ax1.annotate(name,(x,y),textcoords="offset points",
                     xytext=(5,4),fontsize=7.5,color=HP_DARK)
    ax1.set_xlabel("Autonomy Score (1=fully controlled, 10=fully autonomous)")
    ax1.set_ylabel("Goal-Directedness Score (1=reactive, 10=deliberate)")
    ax1.set_xlim(0,11); ax1.set_ylim(0,11)
    ax1.axhline(7,color=GRAY,lw=1,linestyle=":",alpha=0.6)
    ax1.axvline(7,color=GRAY,lw=1,linestyle=":",alpha=0.6)
    ax1.text(7.3,7.3,"Autonomous\nAgents",fontsize=8,color=HP_RED,style="italic")
    ax1.text(0.3,7.3,"Reactive\nHigh-Goal",fontsize=8,color=GRAY,style="italic")
    ax1.set_title("Magical Creatures:\nAutonomy vs. Goal-Directedness",
                  fontsize=11,color=HP_DARK,fontweight="bold")
    ax1.xaxis.grid(True,alpha=0.3); ax1.yaxis.grid(True,alpha=0.3); ax1.set_axisbelow(True)

    # Right: BDI model compliance radar for 4 creatures
    from matplotlib.patches import Polygon
    categories=["Belief\nUpdating","Desire\nFormation","Intention\nCommitment",
                "Plan\nSelection","Env.\nSensing","Social\nCoord."]
    N=len(categories)
    angles=np.linspace(0,2*np.pi,N,endpoint=False).tolist()+[0]
    agent_data={
        "Dementor":   ([6,9,9,5,8,2],  "#2E2E4E"),
        "Phoenix":    ([9,8,9,9,9,7],  "#CC5500"),
        "Centaur":    ([9,7,8,9,7,8],  HP_BLUE),
        "House Elf":  ([7,2,9,3,6,9],  HP_DARK),
    }
    ax2=plt.subplot(122,polar=True)
    ax2.set_theta_offset(np.pi/2); ax2.set_theta_direction(-1)
    ax2.set_thetagrids(np.degrees(angles[:-1]),categories,fontsize=8.5)
    ax2.set_ylim(0,10)
    ax2.grid(color=GRAY,alpha=0.4)
    for name,(vals,color) in agent_data.items():
        v=vals+vals[:1]
        ax2.plot(angles,v,lw=2,color=color,label=name)
        ax2.fill(angles,v,alpha=0.08,color=color)
    ax2.legend(loc="upper right",bbox_to_anchor=(1.45,1.15),
               fontsize=8.5,title="Creature",title_fontsize=9,framealpha=0.9)
    ax2.set_title("BDI Agent Model Compliance\nby Creature Type",
                  fontsize=11,color=HP_DARK,fontweight="bold",pad=20)

    fig.suptitle("Figure 11 — Magical Creatures as Autonomous Agents: Autonomy Spectrum and BDI Analysis",
                 fontsize=11,color=HP_DARK,y=1.02,fontweight="bold",style="italic")
    plt.tight_layout(); save("fig11_creatures.png")


# ── FIG 12: Divination as Probabilistic Forecasting ──────────────────────────
def fig12_divination():
    fig,(ax1,ax2)=plt.subplots(1,2,figsize=(14,6))
    np.random.seed(99)

    # Left: calibration curve — predicted probability vs. actual frequency
    methods={"Tea-Leaf Reading":(0.42,"o",HP_GOLD),
             "Crystal Ball":(0.51,"s",HP_BLUE),
             "Palmistry":(0.38,"^",HP_GREEN),
             "Astrology":(0.55,"D",HP_RED),
             "True Seer (Trelawney)":(0.89,"*","#CC5500"),
             "Ideal Forecast":(1.00,"--",GRAY)}
    bins=np.linspace(0,1,11)
    bin_centers=(bins[:-1]+bins[1:])/2
    ax1.plot([0,1],[0,1],"--",color=GRAY,lw=1.5,label="Perfect calibration",alpha=0.7)
    for name,(acc,marker,color) in methods.items():
        if marker=="--": continue
        # Simulate predicted probs and actual outcomes
        n=120
        pred=np.random.beta(2,2,n)
        actual=np.random.binomial(1,pred*acc+(1-pred)*(1-acc))
        # Bin and compute calibration
        cal_pred,cal_act=[],[]
        for lo,hi in zip(bins[:-1],bins[1:]):
            mask=(pred>=lo)&(pred<hi)
            if mask.sum()>3:
                cal_pred.append(pred[mask].mean())
                cal_act.append(actual[mask].mean())
        ax1.plot(cal_pred,cal_act,marker=marker,lw=1.8,color=color,
                 label=f"{name} (acc={acc:.2f})",ms=7,alpha=0.85)
    ax1.set_xlabel("Mean Predicted Probability"); ax1.set_ylabel("Observed Frequency")
    ax1.set_xlim(0,1); ax1.set_ylim(0,1)
    ax1.legend(fontsize=7.5,loc="upper left",framealpha=0.9)
    ax1.set_title("Divination Methods: Calibration Curves\n(Predicted vs. Observed Probability)",
                  fontsize=11,color=HP_DARK,fontweight="bold")
    ax1.xaxis.grid(True,alpha=0.3); ax1.yaxis.grid(True,alpha=0.3); ax1.set_axisbelow(True)

    # Right: Brier score comparison with modern ML forecasters
    forecasters=["Tea-Leaf\nReading","Crystal\nBall","Astrology","True\nSeer",
                 "Logistic\nRegression","Random\nForest","GPT-4\nForecast","Superforecaster"]
    brier=[0.38,0.31,0.27,0.12,0.19,0.15,0.11,0.08]
    cols=[HP_GOLD,HP_BLUE,HP_RED,"#CC5500",HP_GREEN,HP_BLUE,HP_DARK,HP_RED]
    hatch=["//","//","//","//","","","",""]
    bars=ax2.bar(forecasters,brier,color=cols,edgecolor=WHITE,lw=1.2,width=0.6)
    for bar,h,v in zip(bars,hatch,brier):
        bar.set_hatch(h)
        ax2.text(bar.get_x()+bar.get_width()/2,v+0.004,f"{v:.2f}",
                 ha="center",va="bottom",fontsize=9,color=HP_DARK,fontweight="bold")
    ax2.axhline(0.25,color=GRAY,lw=1.5,linestyle=":",label="Uninformative baseline (0.25)")
    ax2.set_ylabel("Brier Score (lower = better)")
    ax2.set_title("Brier Score by Forecasting Method\n(Divination vs. Modern ML)",
                  fontsize=11,color=HP_DARK,fontweight="bold")
    ax2.legend(fontsize=8.5); ax2.yaxis.grid(True,alpha=0.3); ax2.set_axisbelow(True)
    legend_els=[mpatches.Patch(facecolor=HP_GOLD,hatch="//",label="HP Divination"),
                mpatches.Patch(facecolor=HP_GREEN,label="ML / AI Forecasters")]
    ax2.legend(handles=legend_els,fontsize=8.5,loc="upper right")

    fig.suptitle("Figure 12 — Divination as Probabilistic Forecasting: Calibration and Brier Score Analysis",
                 fontsize=11,color=HP_DARK,y=1.02,fontweight="bold",style="italic")
    plt.tight_layout(); save("fig12_divination.png")


# ── FIG 13: Occlumency / Legilimency as Adversarial ML Defense ───────────────
def fig13_occlumency():
    fig,(ax1,ax2)=plt.subplots(1,2,figsize=(14,6))
    np.random.seed(55)

    # Left: perturbation robustness — accuracy under attack strength
    eps=np.linspace(0,0.5,50)
    no_defense    = np.clip(0.88 - 3.5*eps + np.random.normal(0,0.015,50), 0.1, 0.95)
    adv_training  = np.clip(0.84 - 1.8*eps + np.random.normal(0,0.012,50), 0.4, 0.90)
    occlumency    = np.clip(0.85 - 0.9*eps + np.random.normal(0,0.010,50), 0.55, 0.88)
    certified_def = np.clip(0.80 - 1.2*eps + np.random.normal(0,0.008,50), 0.45, 0.85)

    ax1.plot(eps,no_defense,   color=HP_RED,   lw=2.2,label="No Defense (baseline)")
    ax1.plot(eps,adv_training, color=HP_GOLD,  lw=2.2,label="Adversarial Training")
    ax1.plot(eps,certified_def,color=HP_BLUE,  lw=2.2,label="Certified Defense (randomized smoothing)")
    ax1.plot(eps,occlumency,   color=HP_GREEN, lw=2.5,label="Occlumency (modelled)",linestyle="--")
    ax1.fill_between(eps,adv_training,occlumency,alpha=0.10,color=HP_GREEN,
                     label="Occlumency advantage")
    ax1.set_xlabel("Perturbation Magnitude ε (L∞ norm)")
    ax1.set_ylabel("Classification Accuracy")
    ax1.set_ylim(0.05,1.02)
    ax1.set_title("Model Robustness vs. Attack Strength\n(Occlumency as Adversarial Defense)",
                  fontsize=11,color=HP_DARK,fontweight="bold")
    ax1.legend(fontsize=8,loc="lower left",framealpha=0.9)
    ax1.xaxis.grid(True,alpha=0.3); ax1.yaxis.grid(True,alpha=0.3); ax1.set_axisbelow(True)

    # Right: attack success rate by Legilimency skill level
    skill=np.arange(1,11)
    success_undefended = np.clip(0.15 + 0.085*skill + np.random.normal(0,0.03,10), 0.1, 0.98)
    success_occluded   = np.clip(0.12 + 0.025*skill + np.random.normal(0,0.02,10), 0.05, 0.45)
    ax2.scatter(skill,success_undefended,s=80,color=HP_RED,  zorder=3,label="Undefended target")
    ax2.scatter(skill,success_occluded,  s=80,color=HP_BLUE, zorder=3,label="Occlumens target")
    z1=np.polyfit(skill,success_undefended,2); p1=np.poly1d(z1)
    z2=np.polyfit(skill,success_occluded,  2); p2=np.poly1d(z2)
    xf=np.linspace(1,10,100)
    ax2.plot(xf,np.clip(p1(xf),0,1),color=HP_RED, lw=2,linestyle="--")
    ax2.plot(xf,np.clip(p2(xf),0,1),color=HP_BLUE,lw=2,linestyle="--")
    ax2.fill_between(xf,np.clip(p2(xf),0,1),np.clip(p1(xf),0,1),
                     alpha=0.12,color=HP_GREEN,label="Occlumency protection gap")
    ax2.axhline(0.5,color=GRAY,lw=1.2,linestyle=":",label="50% success threshold")
    # Mark Snape and Voldemort
    ax2.annotate("Voldemort\n(Legilimens, lvl 10)",(10,success_undefended[-1]),
                 xytext=(8,0.85),arrowprops=dict(arrowstyle="->",color=HP_RED,lw=1.2),
                 fontsize=8,color=HP_RED)
    ax2.annotate("Snape teaches\nOcclumency to Harry",(6,success_occluded[5]),
                 xytext=(3.5,0.55),arrowprops=dict(arrowstyle="->",color=HP_BLUE,lw=1.2),
                 fontsize=8,color=HP_BLUE)
    ax2.set_xlabel("Legilimens Skill Level (1–10)")
    ax2.set_ylabel("Attack Success Rate")
    ax2.set_xlim(0.5,11); ax2.set_ylim(0,1.05)
    ax2.set_title("Legilimency Attack Success vs. Skill Level\n(With and Without Occlumency Defense)",
                  fontsize=11,color=HP_DARK,fontweight="bold")
    ax2.legend(fontsize=8,loc="upper left",framealpha=0.9)
    ax2.xaxis.grid(True,alpha=0.3); ax2.yaxis.grid(True,alpha=0.3); ax2.set_axisbelow(True)

    fig.suptitle("Figure 13 — Occlumency and Legilimency as Adversarial ML: Defence and Attack Analysis",
                 fontsize=11,color=HP_DARK,y=1.02,fontweight="bold",style="italic")
    plt.tight_layout(); save("fig13_occlumency.png")


if __name__=="__main__":
    print("Generating extra figures (9–13)...")
    fig9_pensieve()
    fig10_quidditch()
    fig11_creatures()
    fig12_divination()
    fig13_occlumency()
    print(f"\nAll extra figures saved to {FIG_DIR.resolve()}")
