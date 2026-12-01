# WebQEPest

Web interface for **QEPest** (*Quantitative Estimation of Pesticide-likeness*), scoring molecules for herbicidal (**QEH**), fungicidal (**QEF**), and insecticidal (**QEI**) likeness.

- **Live GitHub Pages App:** [https://ponylianna.github.io/webQEPest/](https://ponylianna.github.io/webQEPest/)
- **Core Python Library:** [pythonQEPest](https://github.com/PonyLianna/pythonQEPest)
- **Original Paper:** [Avram et al., *J. Cheminform.* 2014, 6:42](https://jcheminf.biomedcentral.com/articles/10.1186/s13321-014-0042-6)

---

## Features

- **SMILES Tab:** Instant SMILES-to-descriptor conversion via **RDKit.js (WebAssembly)** with live 2D SVG previews, preset molecules, one-click **Copy result**, and browser history saving.
- **Manual Tab:** Enter the 6 QEPest descriptors (`MW`, `LogP`, `HBA`, `HBD`, `RB`, `arR`) directly.
- **Batch Tab:** Score JSON arrays, SMILES lists, or 7-column TSV/CSV files, with CSV and JSON export.
- **History Tab:** Persistent browser `localStorage` history with JSON export and per-entry deletion.

---

## Run Locally

### Static GitHub Pages Frontend (`docs/`)

```bash
python -m http.server 8080 -d docs
```

Open `http://localhost:8080`.

### Python NiceGUI Server (`webqepest/`)

```bash
poetry install --with dev
poetry run python -m webqepest.main
```

Open `http://127.0.0.1:8001`.

---

## Testing & Linting

```bash
poetry run ruff check .
poetry run pytest -v --cov=webqepest
```

The CI/CD workflow ([.github/workflows/pages.yml](.github/workflows/pages.yml)) runs Ruff, Python tests, and Node.js parity tests (`docs/qepest.js` vs `pythonQEPest 2.0.1`) before deploying `docs/` to GitHub Pages.
