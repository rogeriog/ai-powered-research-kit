"""Overview figure of the ai-powered-research-kit, for talks/social media.

Renders docs/assets/kit_overview.png. No project dependencies beyond matplotlib.
"""
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"  # editable text in the SVG
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

PAPER_C, PAPER_BG     = "#1f5fa8", "#e8f0fa"
CLAIMS_C, CLAIMS_BG   = "#b0771a", "#fbf1dd"
AGENT_C, AGENT_BG     = "#3d3d5c", "#ececf4"
CLUSTER_C, CLUSTER_BG = "#3e6344", "#e9f0ea"
HUMAN_C, HUMAN_BG     = "#7a3b52", "#f7e9ee"
GREY, INK, BODY_C     = "#555555", "#1d2230", "#2c3240"

fig, ax = plt.subplots(figsize=(14.0, 8.6), dpi=180)
ax.set_xlim(0, 100); ax.set_ylim(0, 104)
ax.axis("off")
fig.patch.set_facecolor("white")

def box(x, y, w, h, face, edge, lw=2.6, r=1.8, zorder=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=face, ec=edge, lw=lw, zorder=zorder))

def text(x, y, s, size, color=BODY_C, weight="normal", ha="center", va="center",
         style="normal", zorder=4, bbox=None):
    ax.text(x, y, s, fontsize=size, color=color, weight=weight, ha=ha, va=va,
            style=style, zorder=zorder, linespacing=1.42, bbox=bbox)

def arrow(x1, y1, x2, y2, color=GREY, lw=2.8, style="-|>", zorder=3, connectionstyle="arc3,rad=0"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=26,
                                 color=color, lw=lw, shrinkA=0, shrinkB=0, zorder=zorder,
                                 connectionstyle=connectionstyle))

# ---------------- title ----------------
text(50, 96.3, "Computational research on two anchors and a budget", 25, weight="bold", color=INK)
text(50, 91.8, "how the ai-powered-research-kit keeps an AI agent honest over months of work", 17.5, color=GREY)

# ---------------- top row ----------------
# YOU: x3-27, y66-89 (h=23)
box(0.5, 66, 22, 23, HUMAN_BG, HUMAN_C)
text(11.5, 84.2, "YOU", 19, weight="bold", color=HUMAN_C)
text(11.5, 75, "approve the costs\nrule on the wording\ncheck the references", 14, color=BODY_C)

# AGENT: x34-72, y66-89
box(32.5, 66, 35, 23, AGENT_BG, AGENT_C)
text(50, 84.2, "AI coding agent", 19, weight="bold", color=AGENT_C)
text(50, 75, "plans, computes, writes —\nreads the state of the research\nbefore acting", 14, color=BODY_C)

# human -> agent
arrow(22.9, 77.5, 34.3, 77.5, color=HUMAN_C, lw=3.0)
text(27.5, 79.9, "directs", 15.5, color=HUMAN_C, style="italic")

# ---------------- middle row ----------------
# PAPER: x3-34, y31-58
box(3, 28, 31, 27, PAPER_BG, PAPER_C)
text(18.5, 50.6, "THE PAPER", 18.5, weight="bold", color=PAPER_C)
text(18.5, 39.5, "written as the research happens\nmain / supplementary division\nthe record for humans", 14, color=BODY_C)

# CLAIMS: x66-97, y31-58
box(66, 28, 31, 27, CLAIMS_BG, CLAIMS_C)
text(81.5, 50.6, "THE CLAIMS REGISTRY", 17.5, weight="bold", color=CLAIMS_C)
text(81.5, 39.5, "every printed number tied to\nits script, results file and job\nthe record for the agent", 14, color=BODY_C)

# ---------------- bottom row ----------------
box(13, 1.5, 74, 14.5, CLUSTER_BG, CLUSTER_C)
text(50, 13.0, "THE CLUSTER DIRECTIVE", 17.5, weight="bold", color=CLUSTER_C)
text(50, 6.3, "smoke tests before full runs  ·  measured walltimes\nresumable jobs  ·  resources spent once",
     16, color=BODY_C)

# ---------------- vertical shaft (behind the gate) ----------------
arrow(50, 16.4, 50, 65.8, color=AGENT_C, lw=3.0, zorder=1)
text(51.0, 58.5, "runs experiments", 15.5, color=AGENT_C, style="italic", ha="left",
     bbox=dict(fc="white", ec="none", pad=1.5))

# ---------------- reads arrows ----------------
arrow(26, 55.4, 45, 67.6, color=PAPER_C, lw=2.8, connectionstyle="arc3,rad=-0.16")
text(28.8, 61.6, "reads the record", 17, color=PAPER_C, style="italic", ha="right")
arrow(74, 55.4, 56, 67.6, color=CLAIMS_C, lw=2.8, connectionstyle="arc3,rad=0.16")
text(71.0, 61.6, "reads what is verified", 17, color=CLAIMS_C, style="italic", ha="left")

# ---------------- green arc cluster -> claims ----------------
arrow(64, 16.3, 73, 28.9, color=CLUSTER_C, lw=2.8, connectionstyle="arc3,rad=0.25")
text(61.5, 23.0, "scripts write\nresults files", 15.5, color=CLUSTER_C, style="italic", ha="center",
     bbox=dict(fc="white", ec="none", pad=1.5))

# ---------------- verification bridge: two segments ending AT the gate ----------------
# segment 1: claims -> gate (no head, enters the gate)
arrow(65.6, 43, 62.4, 43, color="#666666", lw=2.8, style="-", zorder=3)
# segment 2: gate -> paper (head into the paper)
arrow(37.6, 43, 34.4, 43, color="#666666", lw=2.8, style="-|>", zorder=3)
# the gate itself straddles the shaft: x38-62, y39.5-50.5
box(38, 37.5, 24, 11, "white", "#888888", lw=2.0, r=1.4, zorder=3)
text(50, 44.9, "check_claims.py", 14.5, weight="bold", color="#444444", zorder=4)
text(50, 40.9, "only verified numbers pass", 13.5, color="#666666", zorder=4, style="italic")

base = "/gpfs/scratch/acad/htforft/rgouvea/ai-powered-research-kit/docs/assets/kit_overview"
plt.savefig(base + ".png", bbox_inches="tight", pad_inches=0.25, facecolor="white")
plt.savefig(base + ".svg", bbox_inches="tight", pad_inches=0.25, facecolor="white")
print("saved png + svg")
