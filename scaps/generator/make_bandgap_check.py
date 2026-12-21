"""
Band-gap sensitivity check (27 devices). The main study uses the band gaps of the published SCAPS literature
(Sr3SbI3 1.31 eV, Ca3AsI3 1.577 eV), which are close to PBE values. Here Sr3SbI3 is given its HSE06 band gap
(2.08 eV, Chakravorty et al., arXiv 2510.19029), with electron affinity 3.43 eV and Nc/Nv from the HSE06-paper
effective masses (the values used in github.com/neajaw/a3bx3-dual-absorber-ml). Ca3AsI3 keeps 1.577 eV, because
its higher-level gaps disagree (HSE06 1.40 eV, G0W0 2.88 eV).

  1. Single WS2/Sr3SbI3/CBTS, both gap sets, Nt 1e14/1e15/1e16 cm^-3            (6 devices)
  2. Single Sr3SbI3 (HSE) with TiO2, ZnSe, SnS2 at Nt 1e15                       (3 devices)
  3. Internal-interface threshold with Sr3SbI3 (HSE): TiO2 and ZnSe duals, 1e9-1e13 cm^-2 (18 devices)
Fixed: Sr3SbI3 1000 nm (NA 1e18), Ca3AsI3 100 nm (ND 1e16), all other interfaces 1e10 cm^-2, Nt 1e15 unless stated.
Run:  python make_bandgap_check.py  ->  bandgap/def, bandgap/bandgap_check.script, bandgap/bandgap_list.csv
"""
import csv, os
import make_scaps_files as m
from make_followup import device_nits, block

OUT = os.path.join(m.HERE, 'bandgap'); os.makedirs(os.path.join(OUT, 'def'), exist_ok=True)
HSE = dict(Eg=2.08, chi=3.43, Nc=9.76e18, Nv=9.22e18)
SQ = {'PBE': 33.3, 'HSE': 21.1}          # Shockley-Queisser limit of Sr3SbI3 at 1.31 / 2.08 eV (ASTM G173, 300 K)
SQ_CA = 31.0                             # Ca3AsI3 at 1.577 eV: the lower gap sets a dual's limit when Sr3SbI3 is 2.08 eV
base, rows, stems = dict(m.BASELINE), [], []

def sr(gap, **kw):
    return m.spec('Sr3SbI3', d=1000, NA=1e18, **(HSE if gap == 'HSE' else {}), **kw)

def add(stem, specs, nits, **info):
    with open(os.path.join(OUT, 'def', stem + '.def'), 'w', encoding='ascii', newline='') as fh:
        fh.write(device_nits(specs, stem, nits))
    stems.append(stem); rows.append(dict(file=stem + '.def', **info))

for gap in ['PBE', 'HSE']:
    for nt in [1e14, 1e15, 1e16]:
        m.BASELINE.update(base, Nt_absorber=nt)
        add(f'G_{gap}_WS2_Sr3SbI3_Nt{nt:.0e}'.replace('+', ''), [m.spec('WS2'), sr(gap), m.spec('CBTS')], [1e10, 1e10],
            check='single, both gap sets', gap_set=gap, type='single', ETL='WS2', HTL='CBTS', absorber='Sr3SbI3',
            Nt_absorber_cm3=nt, Nit_internal_cm2=0, PCE_limit_pct=SQ[gap])
m.BASELINE.update(base, Nt_absorber=1e15)
for etl in ['TiO2', 'ZnSe', 'SnS2']:
    add(f'G_HSE_{etl}_Sr3SbI3_Nt1e15', [m.spec(etl), sr('HSE'), m.spec('CBTS')], [1e10, 1e10],
        check='single HSE, other ETLs', gap_set='HSE', type='single', ETL=etl, HTL='CBTS', absorber='Sr3SbI3',
        Nt_absorber_cm3=1e15, Nit_internal_cm2=0, PCE_limit_pct=SQ['HSE'])
for etl in ['TiO2', 'ZnSe']:
    for nit in [1e9, 3e9, 1e10, 3e10, 1e11, 3e11, 1e12, 3e12, 1e13]:
        specs = [m.spec(etl), m.spec('Ca3AsI3', d=100, ND=1e16, NA=0), sr('HSE'), m.spec('CBTS')]
        add(f'G_HSE_{etl}_dual_Nitint{nit:.0e}'.replace('+', ''), specs, [1e10, nit, 1e10],
            check='dual threshold, HSE Sr3SbI3', gap_set='HSE', type='dual', ETL=etl, HTL='CBTS',
            absorber='Ca3AsI3/Sr3SbI3', Nt_absorber_cm3=1e15, Nit_internal_cm2=nit, PCE_limit_pct=SQ_CA)
m.BASELINE.update(base)
with open(os.path.join(OUT, 'bandgap_check.script'), 'w', newline='') as fh:
    fh.write('\r\n'.join(sum((block(s) for s in stems), [])))
with open(os.path.join(OUT, 'bandgap_list.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(stems), 'band-gap check devices written')
