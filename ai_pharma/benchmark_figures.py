"""Render benchmark figures and three structure-annotated case panels."""
import argparse
import io
from pathlib import Path
import os
cache = Path(__file__).resolve().parents[1] / "tmp/matplotlib"
cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(cache))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from rdkit import Chem
from rdkit.Chem import Draw, rdDepictor
from .benchmark import ROOT, table, read_json, indexed, write_frozen, TEST_CSV, TEST_JSON, CASE_JSON

def png(fig):
    b=io.BytesIO()
    fig.savefig(b,format="png",dpi=150,facecolor="white",metadata={"Software":"ai-pharma"})
    plt.close(fig)
    return b.getvalue()

def figures(root):
    test=table(root,TEST_CSV)
    info=read_json(root,TEST_JSON)
    selected=info["selected_model"]
    actual=np.array([float(r["actual_logS"]) for r in test])
    pred=np.array([float(r[selected]) for r in test])
    sim=np.array([float(r["tanimoto"]) for r in test])
    fig,ax=plt.subplots(1,2,figsize=(11,4.7),layout="constrained")
    ax[0].scatter(actual,pred,s=12,alpha=.4,c="#176e83")
    bounds=[min(actual.min(),pred.min()),max(actual.max(),pred.max())]
    ax[0].plot(bounds,bounds,"--",color="#777777",lw=1)
    ax[0].set(xlabel="Reported logS (log10 mol/L)",ylabel="Predicted logS",title=f"Held-out random forest | n={len(test):,}")
    ax[0].text(.03,.96,f'MAE = {info["pooled"][selected]["mae"]:.3f}',transform=ax[0].transAxes,va="top")
    ax[1].scatter(sim,abs(pred-actual),s=12,alpha=.38,c="#176e83")
    ax[1].axvline(.5,color="#c77b30",ls="--",label="Frozen similarity screen")
    ax[1].set(xlabel="Nearest development Tanimoto",ylabel="Absolute error (log units)",title="Error versus structural similarity")
    ax[1].legend(loc="upper right",fontsize=8)
    fig.suptitle("CP3 | Empirical saturation benchmark (not intrinsic solubility)",fontsize=13,fontweight="bold")
    outputs={"reports/figures/CP3_test_diagnostics.png":png(fig)}
    data=read_json(root,CASE_JSON)
    regs=indexed(table(root,"data/curation/compound_registry.csv"),"compound_id")
    fig=plt.figure(figsize=(11,10),layout="constrained")
    gs=fig.add_gridspec(3,3,width_ratios=[1,1,1.35])
    for j,p in enumerate(data["comparisons"]):
        left=Chem.MolFromSmiles(regs[p["left"]]["reference_smiles"])
        right=Chem.MolFromSmiles(regs[p["right"]]["reference_smiles"])
        rdDepictor.Compute2DCoords(left)
        match=right.GetSubstructMatch(left)
        if not match: raise ValueError("Cannot align pair")
        rdDepictor.GenerateDepictionMatching2DStructure(right,left)
        extra=[i.GetIdx() for i in right.GetAtoms() if i.GetIdx() not in match]
        for col,mol,name,meas,highlight in [(0,left,p["left"],p["left_reported_uM"],[]),(1,right,p["right"],p["right_reported_uM"],extra)]:
            ax=fig.add_subplot(gs[j,col])
            ax.imshow(Draw.MolToImage(mol,size=(400,270),highlightAtoms=highlight,highlightColor=(.4,.8,.55)))
            ax.set_title(f"{name.capitalize()}\nReported {meas:.2f} uM",fontsize=10)
            ax.axis("off")
        ax=fig.add_subplot(gs[j,2])
        actual=p["reported_delta_logS"]
        predicted=p["predicted_delta_"+selected]
        ax.barh([1,0],[actual,predicted],color=["#176e83","#c77b30"],height=.48)
        ax.axvline(0,color="#666666",lw=.8)
        ax.set_yticks([1,0],["Reported","RF"])
        ax.set_xlim(-.8,1.65)
        ax.set_xlabel("Right minus left, logS")
        ax.set_title(p["position"]+" | ranking withheld",fontweight="bold",fontsize=10)
        for y,x in [(1,actual),(0,predicted)]:
            ax.text(x+(.04 if x>=0 else -.04),y,f"{x:+.2f}",ha="left" if x>=0 else "right",va="center",fontsize=9)
        ax.spines[["top","right"]].set_visible(False)
    fig.suptitle("CP4 | Three verified hydroxylation edits\nReported concentrations under one protocol; predictions are exploratory",fontweight="bold",fontsize=14)
    outputs["reports/figures/CP4_case_panels.png"]=png(fig)
    return outputs

def main():
    p=argparse.ArgumentParser()
    p.add_argument("command",choices=["build","check"])
    p.add_argument("--root",type=Path,default=ROOT)
    a=p.parse_args()
    write_frozen(a.root,figures(a.root),a.command=="check")
    print("CP3/CP4 figures verified" if a.command=="check" else "CP3/CP4 figures built")

if __name__=="__main__":
    main()
