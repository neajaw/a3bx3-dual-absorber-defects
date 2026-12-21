"""
Collect Voc, Jsc, FF and PCE from the .iv files that run_all_64_devices.script saves,
and write them into one table: scaps_results.csv

Usage (on your PC, after the SCAPS script has finished):
    python collect_results.py "C:\\Scaps3312\\results" device_list.csv
    python collect_results.py "C:\\Scaps3312\\results" sweep_list.csv

The first argument is the SCAPS results folder; the second is device_list.csv from the zip.
"""
import csv, os, re, sys

NUM = r'([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)'
PATTERNS = {
    'Voc_V': rf'Voc\s*=\s*{NUM}',
    'Jsc_mA_cm2': rf'Jsc\s*=\s*{NUM}',
    'FF_pct': rf'FF\s*=\s*{NUM}',
    'PCE_pct': rf'eta\s*=\s*{NUM}',
}
# Physical (Shockley-Queisser) limits by device type
LIMITS = {'Ca3AsI3': 31.0, 'default': 33.3}


def read_iv(path, def_name):
    with open(path, encoding='latin-1') as fh:
        text = fh.read()
    # SCAPS appends every earlier run to the file, so keep only the block for this device
    blocks = text.split('problem definition file')
    text = next((b for b in reversed(blocks) if def_name in b.split('\n', 1)[0]), '')
    out = {}
    for key, pat in PATTERNS.items():
        m = re.search(pat, text)
        out[key] = float(m.group(1)) if m else None
    return out


def main(results_dir, device_list):
    devices = list(csv.DictReader(open(device_list, newline='')))
    rows, missing = [], []
    for d in devices:
        stem = d['file'][:-4]
        path = os.path.join(results_dir, stem + '.iv')
        if not os.path.exists(path):
            missing.append(stem)
            res = dict.fromkeys(PATTERNS)
        else:
            res = read_iv(path, d['file'])
        if d.get('PCE_limit_pct'):          # a device list may give its own limit (e.g. other band gaps)
            limit = float(d['PCE_limit_pct'])
        else:
            limit = LIMITS['Ca3AsI3'] if d['absorber'] == 'Ca3AsI3' else LIMITS['default']
        valid = '' if res['PCE_pct'] is None else ('Yes' if res['PCE_pct'] <= limit else 'No')
        rows.append({**d, **res, 'PCE_limit_pct': limit, 'physically_valid': valid})
    base = os.path.basename(device_list)
    out = 'scaps_results.csv' if base == 'device_list.csv' else base.replace('_list', '_results')
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    done = len(rows) - len(missing)
    print(f'{done} of {len(rows)} devices collected -> {out}')
    if missing:
        print('No result file for:', ', '.join(missing))
    bad = [r['file'] for r in rows if r['PCE_pct'] is not None and r['Voc_V'] is None]
    if bad:
        print('Could not read Voc in:', ', '.join(bad), '- open one of these .iv files and check its last lines')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
