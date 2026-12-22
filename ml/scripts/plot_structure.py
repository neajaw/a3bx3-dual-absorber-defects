"""
Fig. 1: (a) device structure, (b) flat-band alignment of every layer, from data/layer_parameters.csv.
Energies are relative to vacuum: Ec = -chi, Ev = -(chi + Eg). Sr3SbI3 is drawn with the literature gap (1.31 eV)
and with the HSE06 gap (2.08 eV, chi 3.43 eV) used in the band-gap check.
Run from the repository root:  python ml/scripts/plot_structure.py
"""
import csv
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

rows = {r['layer']: r for r in csv.DictReader(open('data/layer_parameters.csv'))}
HSE = dict(Eg=2.08, chi=3.43)

fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(11, 4.8), gridspec_kw={'width_ratios': [1, 2.6]})

# (a) device stack, light from the top through the glass
stack = [('FTO (front contact)', '#d9d9d9', 0.55), ('ETL: WS$_2$, TiO$_2$, ZnSe or SnS$_2$ (50 nm)', '#f3d9a4', 0.6),
         ('n-Ca$_3$AsI$_3$ (front absorber)', '#f7b26b', 0.9), ('p-Sr$_3$SbI$_3$ (rear absorber)', '#8fb8de', 1.6),
         ('HTL: CBTS, CuI or CuSCN', '#a7d6a0', 0.6), ('Au (back contact)', '#f2d16b', 0.45)]
y = 0
for name, c, h in reversed(stack):
    ax0.add_patch(Rectangle((0, y), 1, h, facecolor=c, edgecolor='0.25', lw=0.8))
    ax0.text(0.5, y + h / 2, name, ha='center', va='center', fontsize=8.5)
    y += h
ax0.annotate('', xy=(0.5, y), xytext=(0.5, y + 0.55), arrowprops=dict(arrowstyle='->', lw=1.4, color='#c9a100'))
ax0.text(0.56, y + 0.3, 'AM1.5G', fontsize=8.5, va='center')
ax0.set_xlim(-0.05, 1.05); ax0.set_ylim(0, y + 0.65); ax0.axis('off')
ax0.set_title('(a) Device structure', fontsize=11, loc='left')

# (b) band alignment
groups = [('ETL', ['WS2', 'TiO2', 'ZnSe', 'SnS2']), ('Absorbers', ['Ca3AsI3', 'Sr3SbI3', 'Sr3SbI3_HSE']),
          ('HTL', ['CBTS', 'CuI', 'CuSCN'])]
pretty = {'WS2': 'WS$_2$', 'TiO2': 'TiO$_2$', 'ZnSe': 'ZnSe', 'SnS2': 'SnS$_2$', 'Ca3AsI3': 'Ca$_3$AsI$_3$',
          'Sr3SbI3': 'Sr$_3$SbI$_3$\n1.31 eV', 'Sr3SbI3_HSE': 'Sr$_3$SbI$_3$\n2.08 eV\n(HSE06)', 'CBTS': 'CBTS',
          'CuI': 'CuI', 'CuSCN': 'CuSCN'}
colour = {'ETL': '#f3d9a4', 'Absorbers': None, 'HTL': '#a7d6a0'}
x, xt, xl = 0, [], []
for g, names in groups:
    x0 = x
    for n in names:
        if n == 'Sr3SbI3_HSE':
            chi, eg, c, ls = HSE['chi'], HSE['Eg'], '#8fb8de', '--'
        else:
            r = rows[n]; chi, eg, ls = float(r['chi_eV']), float(r['Eg_eV']), '-'
            c = colour[g] or ('#f7b26b' if n == 'Ca3AsI3' else '#8fb8de')
        ec, ev = -chi, -(chi + eg)
        ax1.add_patch(Rectangle((x, ev), 0.8, eg, facecolor=c, edgecolor='0.25', lw=0.8, ls=ls, alpha=0.9))
        ax1.text(x + 0.4, ec + 0.05, f'{ec:.2f}', ha='center', va='bottom', fontsize=7.5)
        ax1.text(x + 0.4, ev - 0.05, f'{ev:.2f}', ha='center', va='top', fontsize=7.5)
        xt.append(x + 0.4); xl.append(pretty[n]); x += 1
    ax1.text((x0 + x - 0.2) / 2, -1.25, g, ha='center', fontsize=9.5, weight='bold')
    x += 0.5
# conduction-band offsets at the internal interface
ca = -float(rows['Ca3AsI3']['chi_eV'])
ax1.annotate('', xy=(5.0 + 0.4, -float(rows['Sr3SbI3']['chi_eV'])), xytext=(5.0 + 0.4, ca),
             arrowprops=dict(arrowstyle='<->', lw=0.8))
ax1.hlines(ca, 4.5, 7.3, color='0.5', lw=0.6, ls=':')
ax1.text(5.45, -2.6, 'CB offset to Ca$_3$AsI$_3$:\n−0.11 eV (1.31 eV)\n+0.46 eV (2.08 eV)', fontsize=7.5, va='center')
ax1.set_xticks(xt); ax1.set_xticklabels(xl, fontsize=8)
ax1.set_xlim(-0.3, x - 0.2); ax1.set_ylim(-7.6, -1.1)
ax1.set_ylabel('Energy relative to vacuum (eV)')
ax1.set_title('(b) Band alignment (flat band, before contact)', fontsize=11, loc='left')
for s in ('top', 'right'):
    ax1.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig('ml/figures/fig0_structure_band_alignment.png', dpi=300)
print('saved ml/figures/fig0_structure_band_alignment.png')
