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

### Optional Ollama recommendations

Install and start Ollama separately, then pull a local model, for example:

```cmd
ollama pull llama3.2:3b
```

Keep Ollama running at its local default address (`http://127.0.0.1:11434`), enable **Add local Ollama suggestions** in the dashboard, and run the analysis. Configure `OLLAMA_BASE_URL` and `OLLAMA_MODEL` if you use a different local address or model. Only detected skill names and gap names are sent to Ollama; resume text and the pasted job description are not included. Ollama is optional and the built-in recommendations remain available when it is off or unavailable.

## Example workflow

Upload a text-based resume, paste a job posting, and select **Analyze resume**. Review the score components and formula, then compare detected, matching, and missing skills. Download the JSON report for the complete structured result.

## Screenshots

Screenshots can be added here after running the dashboard locally.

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
