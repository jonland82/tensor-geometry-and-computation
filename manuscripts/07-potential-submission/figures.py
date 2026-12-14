"""Generate both vector figures from the example and recorded counts."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

HERE = Path(__file__).resolve().parent
plt.rcParams.update({'pdf.fonttype': 42, 'font.size': 10, 'axes.spines.right': False,
                     'axes.spines.top': False, 'axes.axisbelow': True})
ink, blue, red, gray = '#142D42', '#006C74', '#B54B1D', '#526271'
fig, ax = plt.subplots(figsize=(9, 2.55))
ax.axis('off')
ax.set(xlim=(-4.4, 10.25), ylim=(-.6, 3.1))
for y, title, colors, label in [
        (2.15, 'Ordered, height 3', 'AAAABBBB', '(3, 3)'),
        (1.15, 'Unrestricted, height 3', 'BAAABBBA', '(1, 1)'),
        (.15, 'Ordered, height 4', 'ABBBCCCD', '(2, 2)')]:
    ax.text(-.25, y, title, ha='right', va='center', color=ink, weight='bold')
    for x, c in enumerate(colors):
        color = {'A':blue, 'B':red, 'C':ink, 'D':gray}[c]
        ax.add_patch(Rectangle((x+.025, y-.36), .95, .72, color=color, lw=0))
        ax.text(x+.5, y, str(x), color='white', va='center', ha='center', fontsize=12)
    ax.text(9.1, y, label, color=ink, ha='center', va='center', fontsize=12)
ax.text(9.1, 2.8, 'Read lengths', color=gray, ha='center')
for x, txt in [(1,'cut 1'), (7,'cut 7')]:
    ax.annotate(txt, xy=(x, 2.52), xytext=(x,2.82), ha='center', color=ink,
                arrowprops=dict(arrowstyle='-|>', color=ink, shrinkA=0, shrinkB=0))
for x, txt in [(.5,'00'),(2.5,'01'),(5.5,'10'),(7.5,'11')]:
    ax.text(x,-.5,txt,ha='center',fontsize=10,family='monospace',color=ink)
fig.savefig(HERE/'cuts.pdf', bbox_inches='tight', pad_inches=.04)
plt.close(fig)

runs = json.loads((HERE/'scores.json').read_text())
work = json.loads((HERE/'work.json').read_text())
fig, (ax, bx) = plt.subplots(1, 2, figsize=(9, 3.2), layout='constrained')
for a in ax, bx:
    a.grid(axis='y', color='#dce2e7', linewidth=.7)
    a.tick_params(colors=ink)
rows = [r for r in work if r['kind']=='dense']
for metric, label, c, marker in [('full', 'All feasible cuts', red, 's'),
                                  ('tested','Monotone search',blue,'o')]:
    ax.loglog([r['m'] for r in rows],[r[metric] for r in rows],marker+'-',ms=4,
              color=c,label=label)
ax.set_xticks([16,64,256,1024],labels=['16','64','256','1024'])
ax.minorticks_off()
ax.set(xlabel='Score alphabet size',ylabel='Candidate cuts',title='(a)  Exact optimization')
ax.legend(frameon=False,fontsize=9)
a = next(r for r in runs if r['dataset']=='mnist')
for method, label, c, marker in [('binary','Binary (6)',gray,'o-'),
                                  ('greedy7','Greedy (7)',red,'s--'),
                                  ('optimal7','Optimal on calibration (7)',blue,'^-')]:
    h = np.array(a[method]['hist'])
    bx.plot(range(8),np.cumsum(h)[:8]/100,marker,color=c,label=label,ms=4)
bx.set(xlabel='Bits read', ylabel='Decided by deadline (%)',xticks=range(8),
       title='(b)  MNIST, digit at least five')
bx.legend(loc='lower right',frameon=False,fontsize=9)
fig.savefig(HERE/'performance.pdf', bbox_inches='tight', pad_inches=.03)
