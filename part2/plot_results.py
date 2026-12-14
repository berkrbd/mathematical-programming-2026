"""Generate convergence and fitted-model figures from saved experiment output."""
import argparse
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from problems import SPECS, MODELS, load_data


def read_csv(path):
    with path.open(newline='') as file:
        return list(csv.DictReader(file))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', default='data')
    p.add_argument('--results', default='results_full')
    args = p.parse_args()
    out = Path(args.results); figdir = out/'figures'; figdir.mkdir(exist_ok=True)
    summary = read_csv(out/'summary.csv'); history = read_csv(out/'history.csv')
    for name in SPECS:
        x, y = load_data(name, args.data)
        row = next(r for r in summary if r['problem']==name and r['start']=='Start1' and r['experiment']=='baseline' and r['setting']=='armijo_scaled')
        b = np.array([float(v) for v in row['beta'].split(';')]); grid = np.linspace(min(x),max(x),500)
        h = MODELS[name](b,x)[0]
        fig, axes = plt.subplots(2,1, figsize=(6.4,4.2), sharex=True, height_ratios=[2,1],layout='constrained')
        axes[0].scatter(x,y,s=12,label='Observations'); axes[0].plot(grid, MODELS[name](b,grid)[0],label='Armijo GN fit')
        axes[0].set(title=name, ylabel='Response'); axes[0].legend(); axes[1].scatter(x,h-y,s=12); axes[1].axhline(0,ls='--'); axes[1].set(xlabel='Predictor',ylabel='Residual')
        fig.savefig(figdir/f'{name}_fit.png',dpi=160); plt.close(fig)
        fig, ax = plt.subplots(figsize=(6.3,3.4),layout='constrained')
        for label in ('pure_raw','pure_scaled','armijo_scaled'):
            hs=[r for r in history if r['problem']==name and r['start']=='Start1' and r['experiment']=='baseline' and r['setting']==label]
            ax.semilogy([int(r['iteration']) for r in hs],[float(r['objective']) for r in hs],'.-',label=label)
        ax.axhline(SPECS[name][-1]/2,ls='--',label='Certified F'); ax.set(xlabel='Accepted iterations',ylabel='Objective F',title=f'{name}: Start 1'); ax.legend(fontsize=8); ax.grid(alpha=.2)
        fig.savefig(figdir/f'{name}_convergence.png',dpi=160); plt.close(fig)

if __name__ == '__main__': main()
