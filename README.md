# AI Resume Analyzer

Analyze a PDF or DOCX resume against a job description using local text extraction, a configurable skills taxonomy, TF-IDF, and Sentence Transformer embeddings. The score is an application-defined relevance measure; it is not a hiring probability.

## Features

- PDF and DOCX text extraction with empty, corrupt, and image-only PDF errors.
- Taxonomy-based technical skill and alias detection with required/preferred job classification.
- Skill overlap, missing and additional skills, TF-IDF similarity, semantic similarity, and a weighted 0–100 score.
- Evidence-based recommendations, section detection, and JSON report download.
- FastAPI backend and Streamlit dashboard. Resume text is held in process memory for 30 minutes by default.
- No paid API key is required. Sentence Transformer weights are downloaded on first semantic use.
- Optional Ollama suggestions run locally and fall back to rule-based guidance when unavailable.

## Architecture

```text
Streamlit dashboard -> FastAPI upload/analyze routes -> ResumeAnalyzer
                                                |-> PDF/DOCX extraction
                                                |-> spaCy taxonomy matching
                                                |-> TF-IDF + Sentence Transformers
                                                |-> skill gaps + recommendations
```

## Install (Windows CMD)

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Run

In the first CMD window:

```cmd
.venv\Scripts\activate
python -m uvicorn app.main:app --reload
```

In a second CMD window:

```cmd
.venv\Scripts\activate
python -m streamlit run frontend\streamlit_app.py
```

Open `http://localhost:8501`. API documentation is at `http://127.0.0.1:8000/docs`.

## API

- `GET /api/health` — service health.
- `POST /api/resume/upload` — multipart PDF or DOCX upload, max 5 MB; returns a temporary resume ID.
- `POST /api/resume/analyze` — JSON body: `{"resume_id":"...", "job_description":"..."}`.

Set `MAX_UPLOAD_MB`, `UPLOAD_TTL_SECONDS`, `SENTENCE_MODEL_NAME`, `SENTENCE_MODEL_DEVICE`, or `RESUME_ANALYZER_API_URL` to configure runtime behavior.

## Example workflow

Upload a text-based resume, paste a job posting, and select **Analyze resume**. Review the score components and formula, then compare detected, matching, and missing skills. Download the JSON report for the complete structured result.

## Screenshots

<img width="1908" height="1006" alt="image" src="https://github.com/user-attachments/assets/fa8eb8ff-d6e6-4ec6-aa87-38f7bcbac652" />
<img width="578" height="39" alt="image" src="https://github.com/user-attachments/assets/fd6c1368-7b6c-4268-a021-0e7f3910be31" />
<img width="1908" height="1003" alt="image" src="https://github.com/user-attachments/assets/e7001461-b9d4-4460-8b79-6472b7870d46" />
<img width="1908" height="1005" alt="image" src="https://github.com/user-attachments/assets/bb0929c7-3ca1-4c00-af2b-0c608b4f3268" />
<img width="1908" height="904" alt="image" src="https://github.com/user-attachments/assets/7c68605a-e947-499e-af95-aa921f4e4503" />
<img width="1908" height="1009" alt="image" src="https://github.com/user-attachments/assets/c88b6929-f3fc-422b-9fe3-b0f10128f4ea" />
<img width="1736" height="252" alt="image" src="https://github.com/user-attachments/assets/2a98eb53-b3af-439b-9c30-0624972501e9" />
<img width="1820" height="244" alt="image" src="https://github.com/user-attachments/assets/efddc85a-a5a5-4c0e-a2b0-ddc11843c6c9" />





## Tests

```cmd
.venv\Scripts\python -m pytest -q -p no:cacheprovider tests
```

## Limitations

- Image-only PDFs need OCR, which is not included.
- Taxonomy matching only detects configured skills and can miss paraphrases.
- Resume section detection depends on recognizable heading text.
- Similarity scores are not hiring predictions and should be reviewed by a person.
- The local embedding model may need a one-time download and disk space.

## Future improvements

- OCR for scanned resumes, richer section parsing, more taxonomy coverage, and additional report formats.
- UI accessibility review and browser-based visual regression checks.
