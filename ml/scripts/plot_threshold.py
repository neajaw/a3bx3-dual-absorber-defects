"""Fig. 3: PCE vs defect density at the internal Ca3AsI3/Sr3SbI3 interface (run from the repository root)."""
import pandas as pd, matplotlib.pyplot as plt
d = pd.read_csv('data/final_check_results.csv')
t = d[d['check'] == 'internal-interface threshold']
ref = d.loc[d['check'] == 'single reference', 'PCE_pct'].iloc[0]
fig, ax = plt.subplots(figsize=(5.2, 3.8), dpi=150)
for etl, colour in [('TiO2', '#1f77b4'), ('ZnSe', '#2ca02c')]:
    g = t[t['ETL'] == etl].sort_values('Nit_internal_cm2')
    ax.plot(g['Nit_internal_cm2'], g['PCE_pct'], 'o-', color=colour, label=f'{etl}/Ca3AsI3/Sr3SbI3/CBTS (dual)')
ax.axhline(ref, color='k', ls='--', lw=1, label=f'WS2/Sr3SbI3/CBTS (single), {ref:.2f}%')
ax.axvspan(1e9, 3e10, color='0.92', zorder=0)
ax.text(1.3e9, 23.0, 'within 1 point\nof clean interface', fontsize=8, color='0.35')
ax.set(xscale='log', xlabel='Defect density at Ca3AsI3/Sr3SbI3 interface (cm$^{-2}$)', ylabel='PCE (%)',
       ylim=(8, 30), xlim=(8e8, 1.2e13))
ax.legend(fontsize=7.5, loc='lower left', frameon=False)
ax.text(0.98, 0.97, 'Nt = 10$^{15}$ cm$^{-3}$, other interfaces 10$^{10}$ cm$^{-2}$', transform=ax.transAxes,
        ha='right', va='top', fontsize=7.5, color='0.35')
plt.tight_layout(); plt.savefig('ml/figures/fig4_internal_interface_threshold.png', dpi=300)
print('saved')
