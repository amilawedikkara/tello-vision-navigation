"""Generate a plot from original visual-event logs; requires matplotlib."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tello_portfolio.replay import ROOT,RUNS,replay_run

def main():
    fig,axes=plt.subplots(2,3,figsize=(11.4,6.6),sharey=True)
    fig.patch.set_facecolor("#f8fafc")
    for ax,run in zip(axes.flat,RUNS):
        summary,rows=replay_run(run)
        valid=[r for r in rows if r["pixel_error"] is not None]
        times=[r["relative_time_s"] for r in valid]
        error=[r["pixel_error"] for r in valid]
        color="#0f766e" if run.endswith("142820") else "#b45309" if run.endswith("151748") else "#334155"
        ax.set_facecolor("white")
        ax.plot(times,error,"o-",color=color,markersize=4,linewidth=2)
        ax.set_title(run[-6:]+f"  |  {len(valid)} direct samples\nFirst {error[0]:.1f}  •  Min {min(error):.1f}  •  Last {error[-1]:.1f} px",loc="left",fontsize=9,color=color,fontweight="bold",pad=9)
        ax.grid(axis="y",alpha=.22)
        ax.set_ylim(0,100)
        ax.set_xlabel("Home-hover log time (s)")
        ax.spines[['top','right']].set_visible(False)
    axes[0,0].set_ylabel("Error (px)")
    axes[1,0].set_ylabel("Error (px)")
    fig.suptitle("Recorded home-hover position error | 9 December 2026",x=.06,ha="left",fontsize=15,fontweight="bold",color="#0f172a")
    fig.text(.06,.018,"Euclidean image error relative to (117.5, 137) px; not independently measured drift in centimeters. No verified stable hover.",fontsize=8.5,color="#475569")
    fig.tight_layout(rect=(0.035,.055,.99,.93),h_pad=1.6,w_pad=1.5)
    output=ROOT/"docs/figures/hover_error.png"
    output.parent.mkdir(exist_ok=True,parents=True)
    fig.savefig(output,dpi=180,bbox_inches="tight")
    plt.close(fig)
    print(output)

if __name__=="__main__":
    main()
