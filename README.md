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
- The frontend expects the API at `http://127.0.0.1:8100`.

## Setup and run

From the project directory, create and activate a virtual environment, then install dependencies:

```bash
python -m venv venv
```

On Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start the backend and frontend in separate terminals:

```bash
python run_backend.py
```

```bash
python run_frontend.py
```

Open http://127.0.0.1:8502 after the backend starts. To change ports, set NCO_API_PORT and NCO_UI_PORT before launching both services. On Windows, `start_app.bat` is also provided as a convenience launcher.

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

## Conversational occupation search

Press Enter in the occupation field or click Search Jobs. Hybrid retrieval combines
MiniLM and TF-IDF scores. The local [MS MARCO cross-encoder](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2)
scores the 20 best candidates jointly with the query. The final ranking uses 55%
rescaled cross-encoder score and 45% retrieval score. Scores are for ordering
candidates and are not calibrated probabilities.

The app uses models/conversation_minilm and models/ms-marco-reranker. Fetch
Git LFS weights when cloning. For optional retraining, cache
sentence-transformers/all-MiniLM-L6-v2 locally, then run
**python train_conversation.py** from the repository root. This regenerates
data/conversation_train.csv from catalog duties and replaces the conversational
checkpoint. Restart the backend to load it and rebuild the index.

Run **python evaluate_search.py** to compare the saved previous predictions
in data/realistic_results.csv with the new retriever and reranker. In
data/conversation_results.csv a rank of zero means the expected code was
outside the first five results. These 56 hand-written English examples have
been used in development. They measure regression performance on familiar
occupations and do not establish field accuracy.
