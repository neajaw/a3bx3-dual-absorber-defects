"""
Internal-interface threshold check (19 devices): TiO2 and ZnSe duals with everything fixed except the
defect density at the Ca3AsI3/Sr3SbI3 interface (1e9-1e13 cm^-2), plus a WS2/Sr3SbI3 single-absorber reference.
Fixed: Nt 1e15 cm^-3, Ca3AsI3 100 nm (ND 1e16), Sr3SbI3 1000 nm (NA 1e18), ETL and HTL interfaces 1e10 cm^-2.
Run:  python make_threshold_check.py   ->  threshold/def/*.def, threshold/threshold.script, threshold/threshold_list.csv
"""
import csv, os
import make_scaps_files as m
from make_followup import device_nits, block   # importing make_followup also regenerates the follow-up files

OUT = os.path.join(m.HERE, 'threshold'); os.makedirs(os.path.join(OUT, 'def'), exist_ok=True)
LEVELS = [1e9, 3e9, 1e10, 3e10, 1e11, 3e11, 1e12, 3e12, 1e13]
base, rows, stems = dict(m.BASELINE), [], []
m.BASELINE.update(base, Nt_absorber=1e15)
for etl in ['TiO2', 'ZnSe']:
    for nit in LEVELS:
        specs = [m.spec(etl), m.spec('Ca3AsI3', d=100, ND=1e16, NA=0), m.spec('Sr3SbI3', d=1000, NA=1e18), m.spec('CBTS')]
        stem = f'T_{etl}_Nitint{nit:.0e}'.replace('+', '')
        with open(os.path.join(OUT, 'def', stem + '.def'), 'w', encoding='ascii', newline='') as fh:
            fh.write(device_nits(specs, f'Threshold check {etl}, internal Nit {nit:.0e}', [1e10, nit, 1e10]))
        stems.append(stem)
        rows.append(dict(file=stem + '.def', type='dual', ETL=etl, HTL='CBTS', absorber='Ca3AsI3/Sr3SbI3',
                         Nit_internal_cm2=nit))
specs = [m.spec('WS2'), m.spec('Sr3SbI3', d=1000, NA=1e18), m.spec('CBTS')]
stem = 'T_WS2_single_reference'
with open(os.path.join(OUT, 'def', stem + '.def'), 'w', encoding='ascii', newline='') as fh:
    fh.write(device_nits(specs, 'Threshold check reference: WS2/Sr3SbI3/CBTS', [1e10, 1e10]))
stems.append(stem); rows.append(dict(file=stem + '.def', type='single', ETL='WS2', HTL='CBTS', absorber='Sr3SbI3', Nit_internal_cm2=0))
m.BASELINE.update(base)
with open(os.path.join(OUT, 'threshold.script'), 'w', newline='') as fh:
    fh.write('\r\n'.join(sum((block(s) for s in stems), [])))
with open(os.path.join(OUT, 'threshold_list.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(stems), 'threshold-check devices written')
