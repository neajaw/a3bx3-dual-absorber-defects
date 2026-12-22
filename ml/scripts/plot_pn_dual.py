"""
Fig. 2: WS2/Ca3AsI3/Sr3SbI3/CuI dual with a p-type or an n-type Ca3AsI3 front layer.
(a) J-V curves, (b) where the generated current goes at short circuit.
Input: SCAPS .iv files of screen devices 01 (n-type) and 02 (p-type), 0.04 V step.
Run from the repository root:  python ml/scripts/plot_pn_dual.py
"""
import re
import matplotlib.pyplot as plt
import numpy as np

FILES = [('n-type Ca$_3$AsI$_3$ (device 01)', 'data/iv_01_WS2_Ca3AsI3n_Sr3SbI3_CuI.iv', '01_WS2', '#1f77b4'),
         ('p-type Ca$_3$AsI$_3$ (device 02)', 'data/iv_02_WS2_Ca3AsI3p_Sr3SbI3_CuI.iv', '02_WS2', '#d62728')]


def read_iv(path, stem):
    """Return the I-V table and parameters of the run whose problem file contains `stem`."""
    text = open(path, encoding='latin-1').read().replace('\r', '')
    blocks = text.split('problem definition file')
    block = next(b for b in blocks[1:] if stem in b.splitlines()[0])
    lines = block.splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith('v(V)'))
    head = [h.strip() for h in lines[i].split('\t') if h.strip()]
    rows = []
    for l in lines[i + 1:]:
        if not l.strip():
            if rows:
                break
            continue
        rows.append([float(v) for v in l.split()])
    t = {h: np.array([r[k] for r in rows]) for k, h in enumerate(head)}
    par = {k: float(re.search(rf'{k} =\s*([-\d.eE+]+)', block).group(1)) for k in ('Voc', 'Jsc', 'FF', 'eta')}
    return t, par


fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={'width_ratios': [1.3, 1]})
bars = []
for label, path, stem, c in FILES:
    t, p = read_iv(path, stem)
    print(f'{path}: Voc {p["Voc"]:.3f} V, Jsc {p["Jsc"]:.2f}, FF {p["FF"]:.1f}, PCE {p["eta"]:.2f}%')
    v, j = t['v(V)'], -t['jtot(mA/cm2)']
    keep = j > -2
    ax0.plot(v[keep], j[keep], 'o-', ms=3, color=c,
             label=f'{label}\nPCE {p["eta"]:.1f}%, Voc {p["Voc"]:.2f} V, Jsc {p["Jsc"]:.1f} mA/cm$^2$')
    s = t['v(V)'] == 0
    gen = t['j_total_gen(mA/cm2)'][s][0]
    bars.append((label.split(' (')[0], gen, -t['jtot(mA/cm2)'][s][0], t['jbulk(mA/cm2)'][s][0],
                 t['jifr(mA/cm2)'][s][0], t['jminor_left(mA/cm2)'][s][0] + t['jminor_right(mA/cm2)'][s][0]))
ax0.axhline(0, color='0.6', lw=0.6)
ax0.set_xlim(0, 1.15); ax0.set_ylim(0, 38)
ax0.set_xlabel('Voltage (V)'); ax0.set_ylabel('Current density (mA/cm$^2$)')
ax0.legend(fontsize=8, loc='lower left', frameon=False)
ax0.set_title('(a) J–V under AM1.5G', fontsize=11, loc='left')

parts = [('collected (J$_{sc}$)', 2, '#4c9a2a'), ('bulk recombination', 3, '#e08a2c'),
         ('interface recombination', 4, '#8c564b'), ('lost at contacts', 5, '#9e9e9e')]
for k, b in enumerate(bars):
    left = 0
    for name, idx, c in parts:
        w = b[idx]
        ax1.barh(k, w, left=left, color=c, edgecolor='white', lw=0.5, label=name if k == 0 else None)
        if w > 1.5:
            ax1.text(left + w / 2, k, f'{w:.1f}', ha='center', va='center', fontsize=8, color='white')
        left += w
    ax1.text(left + 0.4, k, f'{b[1]:.1f} generated', va='center', fontsize=8)
ax1.set_yticks(range(len(bars))); ax1.set_yticklabels([b[0] for b in bars], fontsize=9)
ax1.set_xlim(0, 44); ax1.set_xlabel('Current at short circuit (mA/cm$^2$)')
ax1.legend(fontsize=8, loc='upper center', bbox_to_anchor=(0.45, -0.22), ncol=2, frameon=False)
ax1.set_title('(b) Fate of the generated current', fontsize=11, loc='left')
for a in (ax0, ax1):
    for s in ('top', 'right'):
        a.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig('ml/figures/fig0b_p_vs_n_dual.png', dpi=300)
print('saved ml/figures/fig0b_p_vs_n_dual.png')
