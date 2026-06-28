# HOWTO: Reproduce the Global Fertility Decline Analysis

## 1) Prerequisites

- Python **3.8+**
- Recommended: create and activate a virtual environment

Install dependencies:

```bash
pip install pandas numpy matplotlib scipy statsmodels requests wbdata wbgapi
```

> Use either `wbdata` or `wbgapi` for World Bank access (installing both is fine).

---

## 2) Data

### Source
The core dataset is built from the **World Bank API** and stored as:

- `data/wb_panel.csv` (261 countries, 1990–2022)

### Refresh data (optional)
If you want to rebuild the panel from the API:

```bash
python analysis/01_download_data.py
```

This step is optional because `data/wb_panel.csv` is already included.

---

## 3) Running the analysis

The `analysis/` directory contains numbered scripts in sequence:

- `01_download_data.py`
- `02_*.py` through `80_*.py`

These scripts represent successive analysis and hypothesis-testing stages.

### Run one script
```bash
python analysis/17_round16_psychology.py
```

### Run all numbered scripts sequentially
```bash
for f in analysis/[0-9][0-9]_*.py; do python "$f"; done
```

By default, scripts write figures/outputs to `report/` (or to the path defined by each script's internal `FIGS` variable).

---

## 4) Regenerating report figures

For final publication-quality figures, run the latest figure script:

```bash
python analysis/report_figures_v3.py
```

(Older variants exist: `report_figures.py`, `report_figures_v2.py`.)

---

## 5) Reading the outputs

Primary outputs to read:

- `README.md` — main narrative report
- `FINDINGS.md` — detailed findings
- `HYPOTHESES.md` — hypothesis testing log

Figures are in `figures/`, e.g.:
`fig1_global_decline.png` … `fig17_model_evidence.png`.

---

## 6) Project structure (key paths)

```text
analysis/                 # numbered Python pipeline scripts + report_figures*.py
data/
  wb_panel.csv            # main World Bank panel (261 countries, 1990–2022)
figures/                  # generated figures (fig1_*.png … fig17_*.png)
README.md                 # main narrative report
FINDINGS.md               # detailed findings
HYPOTHESES.md             # hypothesis log
HOWTO.md                  # this file
```

---

## 7) Reproducing from scratch

1. Install Python 3.8+ and dependencies.
2. (Optional) Refresh data from World Bank:
   ```bash
   python analysis/01_download_data.py
   ```
3. Run the numbered analysis pipeline:
   ```bash
   for f in analysis/[0-9][0-9]_*.py; do python "$f"; done
   ```
4. Regenerate final publication figures:
   ```bash
   python analysis/report_figures_v3.py
   ```
5. Read results in:
   - `README.md`
   - `FINDINGS.md`
   - `HYPOTHESES.md`

---

## 8) Notes

- Scripts are designed to run **independently**.
- Early scripts (`01`–`10`) may require **internet access** for data/API retrieval.
- Scripts `11+` run from the local `data/wb_panel.csv` and do not require API access.
- The `FIGS` variable at the top of each script controls where figures are written; by default it points to the `report/` directory relative to the project root. When running from this export directory, you may need to adjust that path or run from inside the original project tree.
