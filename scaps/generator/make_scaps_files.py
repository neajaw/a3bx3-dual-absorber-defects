"""
Generate SCAPS-1D (v3.3.10) .def device files and .material layer files for the
Ca3AsI3 / Sr3SbI3 dual-absorber study.

Format follows a .def saved by SCAPS 3.3.10 (template.def, from the
scaps_scripts repo). Layers are written left -> right; light enters from the
left, through the ETL. SCAPS stores values in SI units, so this script converts
from the usual cm-based units.

Edit LAYERS / BASELINE below and re-run:  python make_scaps_files.py
"""
import math, os, re, csv, itertools

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'output')
NL = '\r\n'  # SCAPS files use Windows line endings

# ---------------------------------------------------------------- layer data
# Units: d [nm], Eg/chi [eV], Nc/Nv/ND/NA [cm^-3], mu [cm^2/Vs]
# Values = the most-used values in the group's literature workbook (paper IDs).
LAYERS = {
    # absorbers (p-type)
    'Ca3AsI3': dict(role='absorber', d=400, Eg=1.577, chi=3.89, eps=5.65, Nc=8.23e18, Nv=1.6e19,
                    mun=50, mup=25, ND=0, NA=1e17, src='Next Mater. 2026 (10.1016/j.nxmate.2026.102676) all values; Energy Adv. 2025 d5ya00137d all but Nc'),
    'Sr3SbI3': dict(role='absorber', d=800, Eg=1.31, chi=4.00, eps=5.40, Nc=1.2e19, Nv=2.4e19,
                    mun=100, mup=50, ND=0, NA=1e17, src='RSC Adv. 2023 d3ra06137j; RSC Adv. 2024 d4ra05079g (mu_n 50 there)'),
    # electron transport layers (n-type)
    'WS2':  dict(role='ETL', d=50, Eg=1.80, chi=3.95, eps=13.6, Nc=1.0e18, Nv=2.4e19, mun=100, mup=100, ND=1e18, NA=0, src='arXiv 2211.02968; PMC11755110; arXiv 2503.02845'),
    'TiO2': dict(role='ETL', d=50, Eg=3.20, chi=4.00, eps=9.0,  Nc=2.0e18, Nv=1.8e19, mun=20,  mup=10,  ND=9e16, NA=0, src='arXiv 2211.02968; PMC11755110'),
    'ZnSe': dict(role='ETL', d=50, Eg=2.70, chi=4.09, eps=10.0, Nc=1.5e18, Nv=1.8e18, mun=50,  mup=20,  ND=1e17, NA=0, src='majority of d4ra05079g, arXiv 2503.02845, PMC11615275 (papers disagree)'),
    'SnS2': dict(role='ETL', d=50, Eg=2.24, chi=4.24, eps=10.0, Nc=2.2e18, Nv=1.8e19, mun=50,  mup=50,  ND=1e17, NA=0, src='RSC Adv. 2023 d3ra06137j; RSC Adv. 2025 d5ra07289a; arXiv 2503.02845'),
    # hole transport layers (p-type)
    'CuI':   dict(role='HTL', d=50,  Eg=3.10, chi=2.10, eps=6.5,  Nc=2.8e19, Nv=1.0e19, mun=100, mup=43.9, ND=0, NA=1e18, src='arXiv 2211.02968; d5ra07289a; d5ra00607d; d5ya00233h'),
    'CuSCN': dict(role='HTL', d=50,  Eg=3.60, chi=1.70, eps=10.0, Nc=2.2e19, Nv=1.8e18, mun=100, mup=25,   ND=0, NA=1e18, src='arXiv 2211.02968; RSC Adv. 2025 d5ra07289a (Eg 2.96 there)'),
    'CBTS':  dict(role='HTL', d=100, Eg=1.90, chi=3.60, eps=5.4,  Nc=2.2e18, Nv=1.8e19, mun=30,  mup=10,   ND=0, NA=1e18, src='arXiv 2211.02968; PMC11755110; d5ra07289a; d5ra00607d'),
}

# Realistic-defect baseline (the sweep varies these later)
BASELINE = dict(
    Nt_absorber=1e15,      # bulk defects in absorbers [cm^-3]
    Nt_transport=1e15,     # bulk defects in ETL/HTL [cm^-3]
    sigma=1e-15,           # capture cross-section, bulk and interface [cm^2]
    Nit=1e10,              # interface defect density, every interface [cm^-2]
    vth=1e7,               # thermal velocity [cm/s]
)

FRONT, REAR = 'Ca3AsI3', 'Sr3SbI3'
N_TYPE_FRONT = dict(ND=1e16, NA=0)   # n-type Ca3AsI3: removes the electron trap of the p/p stack


def krad(p, d_nm):
    """Radiative recombination coefficient [cm^3/s] chosen so that SCAPS's radiative loss equals the
    detailed-balance value: emission from the front surface only (perfect back mirror, absorptance
    1 - exp(-2 alpha d)), absorption from the same SCAPS sqrt model used in the files (alpha0 = 1e5 /cm).
    B = J0_rad / (q n_i^2 d). SCAPS has no photon recycling, so the internal (van Roosbroeck-Shockley)
    coefficient would overstate the loss."""
    import numpy as np
    q, h, c, k, T = 1.602176634e-19, 6.62607015e-34, 2.99792458e8, 1.380649e-23, 300.0
    Eg = p['Eg']; E = np.linspace(Eg, Eg + 1.5, 30000)
    alpha = 1e5 * np.sqrt((E - Eg) / Eg)
    phi = 2 * np.pi * (E * q) ** 2 / (h ** 3 * c ** 2) * np.exp(-E * q / (k * T)) * q   # /(m2 s eV)
    d = d_nm * 1e-7
    J0 = np.trapezoid((1 - np.exp(-2 * alpha * d)) * phi, E) * 1e-4                  # /(cm2 s)
    ni2 = p['Nc'] * p['Nv'] * np.exp(-Eg * q / (k * T))
    return float(J0 / (ni2 * d))
ETLS = ['WS2', 'TiO2', 'ZnSe', 'SnS2']
HTLS = ['CuI', 'CuSCN', 'CBTS', None]   # None = HTL-free (Au on Sr3SbI3)

# ---------------------------------------------------------------- template
TPL = open(os.path.join(HERE, 'template.def'), encoding='latin-1').read().replace('\r\n', '\n')
LAYER_TPL = re.search(r'(layer\n\nname : TiO2\n.*?Et :   0\.600\t\[eV\]\n)', TPL, re.S).group(1)
IFACE_TPL = re.search(r'(interface properties\n\ninterfacename : MAPbI3 / TiO2\n.*?N : 1\.000e\+14 \[/m\^2\]\n)', TPL, re.S).group(1)
HEAD = TPL[:TPL.index('layer\n\nname : TiO2')]
TAIL = TPL[TPL.index('front contact\n'):]


def fmt_like(token, v):
    """Format v the way SCAPS formatted the original token (width, decimals, e/f)."""
    raw = token.strip()
    dec = len(raw.split('.')[1].split('e')[0]) if '.' in raw else 0
    s = f'{v:.{dec}e}' if 'e' in raw else f'{v:.{dec}f}'
    return s.rjust(len(token))


def set_row(text, key, value, cols=(1, 6, 7), extra=()):
    pat = re.compile(rf'^({re.escape(key)} :\t.*)$', re.M)
    line = pat.search(text).group(1)
    tok = line.split('\t')
    for i in tuple(cols) + tuple(extra):
        tok[i] = fmt_like(tok[i], value)
    return text.replace(line, '\t'.join(tok), 1)


def layer_block(name, p, Nt):
    t = LAYER_TPL
    t = t.replace('name : TiO2', f'name : {name}', 1)
    t = re.sub(r'^d : .*$', f'd : {p["d"] * 1e-9:.3e} [m]', t, count=1, flags=re.M)
    vth = BASELINE['vth'] * 1e-2
    t = set_row(t, 'v_th_n', vth, extra=(2,)); t = set_row(t, 'v_th_p', vth, extra=(2,))
    t = set_row(t, 'eps', p['eps']); t = set_row(t, 'chi', p['chi'])
    t = set_row(t, 'Eg', p['Eg'], extra=(2,))
    t = set_row(t, 'Nc', p['Nc'] * 1e6); t = set_row(t, 'Nv', p['Nv'] * 1e6)
    t = set_row(t, 'mu_n', p['mun'] * 1e-4); t = set_row(t, 'mu_p', p['mup'] * 1e-4)
    t = set_row(t, 'Na(uniform)', p['NA'] * 1e6, extra=(2,))
    t = set_row(t, 'Nd(uniform)', p['ND'] * 1e6, extra=(2,))
    t = set_row(t, 'K_rad', p.get('Krad', 0.0) * 1e-6, extra=(2,))
    t = set_row(t, 'absorption grading', 1239.84 / p['Eg'], cols=(1, 2))
    A = 1e7 / math.sqrt(p['Eg'])  # legacy A line, as SCAPS writes it for alpha0 = 1e5 /cm
    t = re.sub(r'(A : )[\d.e+]+( \[/\(m\*sqrt)', rf'\g<1>{A:.3e}\g<2>', t)
    # SRH bulk defect: neutral, single level at mid-gap
    nt = Nt * 1e6
    t = set_row(t, 'Nt(uniform)', nt, extra=(2,))
    t = re.sub(r'^Nleft : .*$', f'Nleft : {nt:.3e} [/m^3]', t, flags=re.M)
    t = re.sub(r'^Nright : .*$', f'Nright : {nt:.3e} [/m^3]', t, flags=re.M)
    sig = BASELINE['sigma'] * 1e-4
    t = re.sub(r'^sigma_n : .*$', f'sigma_n : {sig:.3e}\t[m^2]', t, flags=re.M)
    t = re.sub(r'^sigma_p : .*$', f'sigma_p : {sig:.3e}\t[m^2]', t, flags=re.M)
    t = re.sub(r'^Et :   0\.600\t\[eV\]$', f'Et : {p["Eg"] / 2:7.3f}\t[eV]', t, flags=re.M)
    return t


def iface_block(left, right):
    t = IFACE_TPL.replace('interfacename : MAPbI3 / TiO2', f'interfacename : {right} / {left}')
    sig = BASELINE['sigma'] * 1e-4
    for k in ('sigma_nleft', 'sigma_nright', 'sigma_pleft', 'sigma_pright'):
        t = re.sub(rf'^{k} : .*$', f'{k} : {sig:.3e} [m^2]', t, flags=re.M)
    t = re.sub(r'^N : .*$', f'N : {BASELINE["Nit"] * 1e4:.3e} [/m^2]', t, flags=re.M)
    return t


def device(specs, title):
    """specs: list of (name, parameter dict) from the light side to the back."""
    head = HEAD.replace('> Comments (to be) included in the def file\n> Can be edited by the user',
                        f'> {title}\n> Generated by make_scaps_files.py; light enters from the left (ETL side)')
    # SCAPS saves a large iteration limit as '*0000', which it cannot read back -> convergence failure
    head = head.replace('maxiter : *0000', 'maxiter : 1000000')
    body = ''
    for i, (name, p) in enumerate(specs):
        Nt = BASELINE['Nt_absorber'] if p['role'] == 'absorber' else BASELINE['Nt_transport']
        body += layer_block(name, p, Nt) + '\n'
        if i < len(specs) - 1:
            body += iface_block(name, specs[i + 1][0]) + '\n\n'
        else:
            body += '\n'
    return (head + body + TAIL).replace('\n', NL)


def spec(name, **over):
    p = dict(LAYERS[name]); p.update(over)
    if p['role'] == 'absorber':
        p['Krad'] = krad(p, p['d'])
    return name, p


def material_file(name):
    p = spec(name)[1]
    Nt = BASELINE['Nt_absorber'] if p['role'] == 'absorber' else BASELINE['Nt_transport']
    blk = layer_block(name, p, Nt).replace('layer\n\nname :', 'material name :', 1)
    hdr = ('> SCAPS 3.3.10 ELIS-UGent: Version scaps3310.exe, dated 10-04-2021, 11:22:08 Material definition file\n'
           f'> {name} ({p["role"]}); source: {p["src"]}\n> \n\n')
    return (hdr + blk).replace('\n', NL)


def offsets(etl, absorbers, htl):
    """Band offsets in eV. CBO_ETL = chi_abs - chi_ETL (negative = ETL conduction band lies
    below the absorber's, a 'cliff'). Front/rear: CB step = chi_rear - chi_front (positive = small
    barrier for electrons flowing to the front); VB step = IE_front - IE_rear (positive = rear valence
    band higher, helps holes). VBO_HTL = IE_abs - IE_HTL (positive = HTL valence band higher, good)."""
    L = LAYERS
    ie = lambda m: L[m]['chi'] + L[m]['Eg']
    first, last = absorbers[0], absorbers[-1]
    o = {'CBO_ETL_absorber_eV': round(L[first]['chi'] - L[etl]['chi'], 3),
         'CB_step_front_rear_eV': '', 'VB_step_front_rear_eV': '',
         'VBO_absorber_HTL_eV': round(ie(last) - ie(htl), 3) if htl else ''}
    if len(absorbers) == 2:
        o['CB_step_front_rear_eV'] = round(L[last]['chi'] - L[first]['chi'], 3)
        o['VB_step_front_rear_eV'] = round(ie(first) - ie(last), 3)
    return o


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'def'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'material'), exist_ok=True)
    for name in LAYERS:
        with open(os.path.join(OUT, 'material', f'{name}.material'), 'w', encoding='ascii', newline='') as fh:
            fh.write(material_file(name))
    rows = []
    n = 0
    total = LAYERS[FRONT]['d'] + LAYERS[REAR]['d']
    for etl, htl in itertools.product(ETLS, HTLS):
        h = htl or 'HTLfree'
        kinds = (
            ('dual, n-type Ca3AsI3 (main design)', 'Ca3AsI3n_Sr3SbI3', [spec(FRONT, **N_TYPE_FRONT), spec(REAR)]),
            ('dual, p-type Ca3AsI3 (literature design)', 'Ca3AsI3p_Sr3SbI3', [spec(FRONT), spec(REAR)]),
            ('single Ca3AsI3', 'Ca3AsI3', [spec(FRONT, d=total)]),
            ('single Sr3SbI3', 'Sr3SbI3', [spec(REAR, d=total)]),
        )
        for kind, tag, absorbers in kinds:
            specs = [spec(etl)] + absorbers + ([spec(htl)] if htl else [])
            names = [x[0] for x in specs]
            n += 1
            fname = f'{n:02d}_{etl}_{tag}_{h}.def'
            title = f'FTO/{"/".join(names)}/Au  ({kind})'
            with open(os.path.join(OUT, 'def', fname), 'w', encoding='ascii', newline='') as fh:
                fh.write(device(specs, title))
            ab = [x for x in absorbers]
            rows.append(dict(file=fname, type=kind, ETL=etl, absorber='/'.join(x[0] for x in ab), HTL=h,
                             stack=f'FTO/{"/".join(names)}/Au',
                             front_doping='ND 1e16 (n-type)' if 'n-type' in kind else 'NA 1e17 (p-type)',
                             thickness_nm='/'.join(str(x[1]['d']) for x in ab),
                             Krad_cm3_s='/'.join(f"{x[1]['Krad']:.2e}" for x in ab),
                             **offsets(etl, [x[0] for x in ab], htl)))
    with open(os.path.join(OUT, 'device_list.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(os.path.join(OUT, 'layer_parameters.csv'), 'w', newline='') as fh:
        keys = ['layer', 'role', 'd_nm', 'Eg_eV', 'chi_eV', 'eps_r', 'Nc_cm3', 'Nv_cm3', 'mu_n_cm2Vs', 'mu_p_cm2Vs',
                'ND_cm3', 'NA_cm3', 'Nt_cm3', 'Krad_cm3_s_at_default_d', 'source']
        w = csv.writer(fh); w.writerow(keys)
        for k, p in LAYERS.items():
            Nt = BASELINE['Nt_absorber'] if p['role'] == 'absorber' else BASELINE['Nt_transport']
            w.writerow([k, p['role'], p['d'], p['Eg'], p['chi'], p['eps'], p['Nc'], p['Nv'], p['mun'], p['mup'],
                        p['ND'], p['NA'], f'{Nt:.0e}', f"{spec(k)[1].get('Krad', 0):.2e}", p['src']])
    print(f'{n} device files, {len(LAYERS)} material files written to {OUT}')
