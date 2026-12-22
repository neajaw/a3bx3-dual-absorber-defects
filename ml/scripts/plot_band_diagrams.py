"""
Fig. 8: band diagrams and carrier densities of the TiO2 dual at 1e12 cm^-2 internal-interface defects,
with Sr3SbI3 at 1.31 eV (literature) and 2.08 eV (HSE06). Short circuit, AM1.5G.

Input: SCAPS energy-band files saved with "save data" in the Energy Bands panel.
Run from the repository root:  python ml/scripts/plot_band_diagrams.py
"""
import re
import matplotlib.pyplot as plt
import numpy as np

FILES = [('Sr$_3$SbI$_3$ at 1.31 eV (literature)', 'data/bands_TiO2_dual_Nitint1e12_1.31eV.eb'),
         ('Sr$_3$SbI$_3$ at 2.08 eV (HSE06)', 'data/bands_TiO2_dual_Nitint1e12_2.08eV.eb')]
LAYERS = [('TiO$_2$', 0.00, 0.05, '#e8e8e8'), ('Ca$_3$AsI$_3$', 0.05, 0.15, '#fde8c8'),
          ('Sr$_3$SbI$_3$', 0.15, 1.15, '#dbe9f6'), ('CBTS', 1.15, 1.25, '#e3f1dc')]
INTERNAL_X = 0.15   # Ca3AsI3/Sr3SbI3 interface (um)


def read_eb(path):
    """Return (bulk table as dict of arrays, interface table as list of dicts, problem file name)."""
    with open(path, encoding='latin-1') as fh:
        lines = [l.rstrip('\r\n') for l in fh]
    problem = next((l.split(':', 1)[1].strip() for l in lines if l.startswith('problem definition file')), '?')
    i = next(k for k, l in enumerate(lines) if l.strip().startswith('i\t') or re.match(r'^\s*i\s+x\(um\)', l))
    head = [h.strip() for h in lines[i].split('\t') if h.strip()]
    rows = []
    for l in lines[i + 1:]:
        if not l.strip():
            if rows:
                break
            continue
        rows.append([float(v) for v in l.split()])
    bulk = {h: np.array([r[k] for r in rows]) for k, h in enumerate(head)}
    iface = []
    j = next((k for k, l in enumerate(lines) if re.match(r'^\s*IF\s', l)), None)
    if j is not None:
        ihead = [h.strip() for h in lines[j].split('\t') if h.strip()]
        for l in lines[j + 1:]:
            if not l.strip():
                if iface:
                    break
                continue
            vals = [float(v) for v in l.split()]
            iface.append(dict(zip(ihead, vals)))
    return bulk, iface, problem


fig, axes = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True, gridspec_kw={'height_ratios': [1, 1]})
for col, (title, path) in enumerate(FILES):
    b, iface, problem = read_eb(path)
    x = b['x(um)']
    js = next((r['js(mA/cm2)'] for r in iface if abs(r['x(um)'] - INTERNAL_X) < 1e-3), float('nan'))
    print(f'{path}: {problem}; recombination at the internal interface {js:.3g} mA/cm2')
    if 'Nitint1e12' not in problem:
        raise SystemExit(f'{path} was saved from {problem}, not from a Nitint1e12 device: save it again from the right file')
    for row in (0, 1):
        ax = axes[row, col]
        for name, x0, x1, c in LAYERS:
            ax.axvspan(x0, x1, color=c, lw=0, zorder=0)
        ax.axvline(INTERNAL_X, color='0.35', ls='--', lw=0.8, zorder=1)
    ax = axes[0, col]
    ax.plot(x, b['Ec(eV)'], 'k', lw=1.6, label='$E_c$, $E_v$')
    ax.plot(x, b['Ev(eV)'], 'k', lw=1.6)
    ax.plot(x, b['Fn(eV)'], color='#1f4fd1', lw=1.3, ls='--', label='$E_{Fn}$')
    ax.plot(x, b['Fp(eV)'], color='#d62728', lw=1.3, ls='--', label='$E_{Fp}$')
    ax.set_title(f'({"ab"[col]}) {title}', fontsize=11, loc='left')
    ax.set_ylim(-3.4, 2.4)
    for name, x0, x1, c in LAYERS:          # layer names placed where the bands leave room
        wide = x1 - x0 > 0.2
        top = x1 <= INTERNAL_X               # thin front layers: top of the panel; the rest: bottom
        ax.text((x0 + x1) / 2 if wide else x0 + 0.004, 2.3 if top else -3.3, name,
                ha='center' if wide else 'left', va='top' if top else 'bottom', fontsize=7.5,
                rotation=0 if wide else 90)
    ax = axes[1, col]
    ax.semilogy(x, b['n(/cm3)'], color='#1f4fd1', lw=1.5, label='electrons')
    ax.semilogy(x, b['p(/cm3)'], color='#d62728', lw=1.5, label='holes')
    ax.set_ylim(1e4, 1e20)
    ax.set_xlabel('Distance (µm)')
    ax.annotate(f'interface recombination\n{js:.3g} mA/cm$^2$', xy=(INTERNAL_X, 3e5), xytext=(0.35, 1e6),
                fontsize=8.5, arrowprops=dict(arrowstyle='->', lw=0.8))
axes[0, 0].set_ylabel('Energy (eV)')
axes[1, 0].set_ylabel('Carrier density (cm$^{-3}$)')
axes[0, 1].legend(fontsize=8, loc='lower right', bbox_to_anchor=(0.98, 0.12), frameon=True, framealpha=0.9)
axes[1, 1].legend(fontsize=8, loc='lower right', frameon=True, framealpha=0.9)
for ax in axes.flat:
    ax.set_xlim(0, 1.25)
fig.suptitle('TiO$_2$ / n-Ca$_3$AsI$_3$ / p-Sr$_3$SbI$_3$ / CBTS, internal-interface defects 10$^{12}$ cm$^{-2}$, '
             'short circuit', fontsize=10, y=0.995)
plt.tight_layout()
plt.savefig('ml/figures/fig6_band_diagrams.png', dpi=300)
print('saved ml/figures/fig6_band_diagrams.png')
