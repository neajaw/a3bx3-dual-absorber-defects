# Band alignment decides whether interface defects limit Ca3AsI3/Sr3SbI3 dual-absorber solar cells

SCAPS-1D device simulations and machine-learning surrogate models for lead-free A3BX3 perovskite solar cells under realistic defect conditions, tested with two sets of band gaps.

**Main result:** with the band gaps used in published SCAPS studies (Sr3SbI3 1.31 eV), the internal Ca3AsI3/Sr3SbI3 interface controls the dual absorber: it only matches Sr3SbI3 alone below about 3×10¹⁰ cm⁻² interface defects. With the HSE06 band gap of Sr3SbI3 (2.08 eV), that interface hardly matters and the dual becomes the better design. Peak efficiencies drop sharply (single absorber 27.7% → 11.7%, TiO2 dual with a clean internal interface 27.8% → 14.6%), but a dual with a very defective internal interface (10¹³ cm⁻²) improves, from 10.4% to 14.2%. Which defects limit a dual absorber therefore depends on band alignment, and so on band gaps that are still uncertain for these compounds.

![PCE vs defect density at the internal interface, both band gaps](ml/figures/fig5_bandgap_sensitivity.png)

## Key results

| Result | Sr3SbI3 at 1.31 eV (literature) | Sr3SbI3 at 2.08 eV (HSE06) |
|---|---|---|
| WS2/Sr3SbI3/CBTS at bulk defects of 10¹⁵ cm⁻³ | 27.7% (optimised: **27.80%**) | 11.7% (limit 21.1%) |
| TiO2 dual, internal interface 10⁹ → 10¹³ cm⁻² | 27.8% → 10.4% | 14.6% → 14.2% |
| Better design | Single absorber | Dual absorber |
| What limits efficiency | Bulk defects, then the internal interface | The conduction-band step at the ETL |

Further results, all with the literature band gaps:

| Result | Value |
|---|---|
| Front-layer doping | Ca3AsI3 must be n-type; a p-type front layer traps electrons (all p-type duals 10.6–15.8%) |
| What controls PCE | Bulk defects > internal interface > Ca3AsI3 thickness > ETL interface; the HTL interface barely matters |
| Best surrogate (random split) | XGBoost, R² = 0.91, mean error 1.08 points |
| Extrapolation to higher defects | Neural network R² = 0.72, SVR 0.71; tree models 0.15–0.35 |
| Validation against SCAPS | Mean error 0.80 points on 9 surrogate-optimised designs |

Every simulated device (1,628 in total) stays below the Shockley–Queisser limit, because the radiative recombination coefficient is calculated from detailed balance instead of being switched off.

## Repository layout

```
scaps/
  generator/        Python scripts that write every SCAPS .def file (deterministic, fixed random seeds)
    make_scaps_files.py      layer parameters, radiative coefficient, 64-device design screen
    make_sweep.py            1,200-device Latin-hypercube sweep (main ML dataset)
    make_followup.py         300-device sweep with a separate defect density at each interface
    make_threshold_check.py  19-device internal-interface threshold check
    make_bandgap_check.py    27-device check with the HSE06 band gap of Sr3SbI3
    template.def             SCAPS file used as the format template
  scripts/          SCAPS batch scripts that run each set of devices
  material/         .material files for all nine layers
  collect_results.py  reads SCAPS .iv files into one CSV
data/               all simulation results, device lists and parameter sources
ml/
  A3BX3_ML_surrogate.ipynb  model training, the three tests, feature importance, optimisation
  figures/          figures used in the paper
  scripts/          figure scripts (run from the repository root)
    plot_structure.py        device structure and band alignment
    plot_pn_dual.py          p-type against n-type Ca3AsI3 front layer
    plot_threshold.py        internal-interface defect threshold
    plot_bandgap.py          internal-interface defects with both band gaps
    plot_band_diagrams.py    band diagrams with both band gaps
  table_*.csv       model scores for each test
```

### Data files

| File | Devices | Contents |
|---|---|---|
| `screen_64_results.csv` | 64 | 4 ETLs × 4 HTL options × 4 absorber designs |
| `sweep_results.csv` | 1,200 | Main sweep: thickness, doping, bulk defects, one interface defect density for all interfaces |
| `followup_results.csv` | 300 | A separate defect density at each interface; Sr3SbI3 doping up to 5×10¹⁸ cm⁻³ |
| `validation1_results.csv` | 9 | First surrogate validation (model trained on the main sweep) |
| `final_check_results.csv` | 28 | Final surrogate validation and the internal-interface threshold check |
| `bandgap_results.csv` | 27 | Band-gap check: Sr3SbI3 at 2.08 eV (HSE06) against 1.31 eV |
| `iv_01_*.iv`, `iv_02_*.iv` | 2 | SCAPS J–V output for screen devices 01 (n-type Ca3AsI3) and 02 (p-type Ca3AsI3) |
| `bands_TiO2_dual_*.eb` | 2 | SCAPS band-diagram output for the TiO2 dual at 10¹² cm⁻² internal-interface defects, with both Sr3SbI3 band gaps |
| `layer_parameters.csv`, `parameter_verification.csv` | — | Layer parameters and their published sources |

## Reproducing the results

Requirements: SCAPS-1D 3.3.12 (Windows) and Python 3.10+.

```
pip install -r requirements.txt
```

1. **Generate the device files.** In `scaps/generator`, run `python make_scaps_files.py`, `python make_sweep.py`, `python make_followup.py`, `python make_threshold_check.py` and `python make_bandgap_check.py`. The output matches the files used in this study byte for byte.
2. **Run SCAPS.** Copy the `.def` files into `C:\Scaps3312\def` and a script from `scaps/scripts` into `C:\Scaps3312\script`. In SCAPS: Script set-up → Load → Execute script.
3. **Collect the results.** `python scaps/collect_results.py "C:\Scaps3312\results" <list>.csv`, where `<list>.csv` is the device list written in step 1.
4. **Train the models.** Open `ml/A3BX3_ML_surrogate.ipynb` from the `ml` folder and run all cells.

## Related repository

[neajaw/a3bx3-dual-absorber-ml](https://github.com/neajaw/a3bx3-dual-absorber-ml) is an earlier, broader screen: 5,760 defect-free dual-absorber devices from 14 A3BX3 compounds, with hybrid-functional band gaps. It found that band alignment between the two absorbers, not band-gap pairing, decides performance. This repository studies one pair from the same A3BX3 family, Ca3AsI3/Sr3SbI3, and adds realistic bulk and interface defects. Ca3AsI3 was not among those 14 compounds: it was left out because its calculated band gaps disagree (see Limitations).

## Limitations

The study is simulation only. The main sweeps use the band gaps of the published SCAPS literature (Sr3SbI3 1.31 eV, Ca3AsI3 1.577 eV), which are close to PBE values. Higher-level calculations give 2.08 eV (HSE06) and 2.51 eV (G0W0) for Sr3SbI3, and 1.40 eV (HSE06) and 2.88 eV (G0W0) for Ca3AsI3 ([arXiv 2510.19029](https://arxiv.org/abs/2510.19029)). Another study gives 2.14 eV (HSE) for Ca3AsI3 (Rahman et al., Mater. Sci. Eng. B, 2024). The band-gap check changes Sr3SbI3 only, because the Ca3AsI3 values disagree; the electron affinity used there for Sr3SbI3 (3.43 eV) is an estimate. The ML surrogates were trained on literature-gap data only. n-type Ca3AsI3 has not been demonstrated experimentally. Defects are modelled as single mid-gap levels.

## Author

Nea Jaw Rakhine. A paper based on this work is in preparation.
