"""Fig. 7: PCE vs internal-interface defect density with both Sr3SbI3 band gaps (run from the repository root)."""
import pandas as pd, matplotlib.pyplot as plt
pbe = pd.read_csv('data/final_check_results.csv')
pbe = pbe[pbe['check'] == 'internal-interface threshold']
hse = pd.read_csv('data/bandgap_results.csv')
hse_d = hse[(hse['type'] == 'dual') & (hse['gap_set'] == 'HSE')]
ref = {'1.31 eV': pd.read_csv('data/final_check_results.csv').query("check == 'single reference'")['PCE_pct'].iloc[0],
       '2.08 eV': hse.query("gap_set == 'HSE' and type == 'single' and ETL == 'WS2' and Nt_absorber_cm3 == 1e15")['PCE_pct'].iloc[0]}
fig, ax = plt.subplots(figsize=(5.6, 4.0), dpi=150)
style = {'TiO2': ('o', '-'), 'ZnSe': ('s', '--')}
for etl, (mk, ls) in style.items():
    g = pbe[pbe['ETL'] == etl].sort_values('Nit_internal_cm2')
    ax.plot(g['Nit_internal_cm2'], g['PCE_pct'], marker=mk, ls=ls, color='#1f77b4', label=f'{etl} dual, Sr3SbI3 1.31 eV')
    g = hse_d[hse_d['ETL'] == etl].sort_values('Nit_internal_cm2')
    ax.plot(g['Nit_internal_cm2'], g['PCE_pct'], marker=mk, ls=ls, color='#d62728', label=f'{etl} dual, Sr3SbI3 2.08 eV')
ax.axhline(ref['1.31 eV'], color='#1f77b4', lw=0.8, ls=':')
ax.axhline(ref['2.08 eV'], color='#d62728', lw=0.8, ls=':')
ax.text(1.1e9, ref['1.31 eV'] + 0.4, f"single WS2/Sr3SbI3/CBTS, 1.31 eV ({ref['1.31 eV']:.1f}%)", fontsize=7, color='#1f77b4')
ax.text(1.1e9, ref['2.08 eV'] - 1.1, f"single WS2/Sr3SbI3/CBTS, 2.08 eV ({ref['2.08 eV']:.1f}%)", fontsize=7, color='#d62728')
ax.set(xscale='log', xlabel='Defect density at Ca3AsI3/Sr3SbI3 interface (cm$^{-2}$)', ylabel='PCE (%)', ylim=(8, 30))
ax.legend(fontsize=7, loc='center left', bbox_to_anchor=(0.01, 0.52), frameon=False)
plt.tight_layout(); plt.savefig('ml/figures/fig5_bandgap_sensitivity.png', dpi=300); print('saved')
