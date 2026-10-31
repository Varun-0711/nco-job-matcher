# NCO Job Matcher and Census Data Collection Tool

This project combines a census data collection interface with a semantic job matcher. Users can search for an occupation in everyday language, review matching NCO occupations, and select a result to fill its occupation title and NCO code in the form.

## Features

- Streamlit interface for collecting demographic, education, work, migration, household, housing, and related census information.
- FastAPI service that searches for occupations and returns ranked matches with descriptions and similarity scores.
- NCO occupation data and project datasets stored under `data/`.
- Training and evaluation scripts for preparing data and working with the semantic matching model.

## Requirements

- Python 3.10 or newer is recommended.
- Install the Python packages listed in `requirements.txt`.
- The frontend expects the API at `http://localhost:8000`.

## Setup and run

From the project directory, create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start the backend and frontend in separate terminals:

```bash
python run_backend.py
```

```bash
python run_frontend.py
```

Open the local Streamlit address printed by the frontend command. On Windows, `start_app.bat` is also provided as a convenience launcher.

## Project files

| Path | Purpose |
| --- | --- |
| `main.py` | Streamlit census form and occupation search interface |
| `backend.py` | FastAPI endpoints for occupation search and census data handling |
| `run_backend.py` | Backend launch script |
| `run_frontend.py` | Frontend launch script |
| `data/nco_codes.csv` | CSV occupation-code data used by the project |
| `data/nco_codes.txt` | Text-form NCO data used by the parser |
| `data/census_data.csv` | Census data file |
| `data/manual_test_set.csv` | Manually prepared evaluation/test examples |
| `data/manual_evaluation_results.csv` | Saved manual evaluation results |
| `training_data.json` | Training examples used by the project |
| `generate_training_data.py`, `train_hard_negatives.py`, `auto_train.py` | Training data generation and model training scripts |
| `scrape_training_data.py`, `convert_nco.py` | Data collection and conversion utilities |
| `models/` | Model code, checkpoints, and any locally available model artifacts |

## CSV dictionary/type documentation

The CSV dictionary/type documentation used with this project was created by our project team. It is our own reference describing the CSV fields and their data types; it should not be presented as an official document published by the NCO or another external authority.

## Notes

- Keep the backend running while using the occupation search in the frontend.
- Model weights and generated files may not be included in every checkout. Follow any setup instructions in the relevant subdirectory under `models/` if a required model artifact is missing.
- `walkthrough.md` contains a project walkthrough and evaluation notes.
