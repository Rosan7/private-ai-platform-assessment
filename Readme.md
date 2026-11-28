# Private AI Platform — Technical Assessment

A privacy-focused AI prototype for NEET.info Counsellor Assist
and Hirrx Doctor–Job Matching, designed to demonstrate local
AI inference, grounded retrieval, explainable ranking and
fairness evaluation without external AI APIs.

## Setup and Execution

### Prerequisites
- Python 3.11
- Internet connection for the initial dependency and model download
- No GPU or paid API key required\

### 1. Clone the repository

```bash
git clone https://github.com/Rosan7/private-ai-platform-assessment.git
cd private-ai-platform-assessment
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
```

Activate on Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Activate on Linux/macOS:

```bash
source venv/bin/activate
```
### Windows PowerShell Troubleshooting

If virtual environment activation fails because script
execution is disabled, run:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\venv\Scripts\Activate.ps1
```

This setting applies only to the current terminal session.

Alternatively, run the project without activation:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe run_all.py
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the complete demonstration

```bash
python run_all.py
```

### 4. Run automated tests

```bash
python -m pytest -v
```

## Architecture

### E1 — Retrieval-Augmented Generation

Query Understanding → Hybrid Retrieval (BM25 + Multilingual
Dense Embeddings) → Reciprocal Rank Fusion → Metadata
Filtering → Extractive Answer → Numeric Guard → Cited Response

- 25 synthetic documents covering six medical colleges,
  two academic sessions, four bond policies and noise documents.
- Multilingual MiniLM embeddings.
- Academic-session filtering and document-ID citations.
- Refusal mechanisms for unsupported queries.
- Field-aware numeric validation against source documents.

### E2 — Evaluation

Evaluated on 40 questions, including Romanized multilingual
queries and unanswerable questions.

| Metric | Result |
|---|---:|
| Recall@5 | 100.00% |
| Mean Reciprocal Rank (MRR) | 100.00% |
| Citation Precision | 95.45% |
| Numeric Faithfulness | 91.67% |
| Refusal Accuracy | 97.50% |

### E3 — Explainable Resume Matching

Evaluates 30 synthetic doctor profiles against five job
descriptions using deterministic weighted scoring.

| Scoring Component | Weight |
|---|---:|
| Specialty alignment | 35% |
| Required skill coverage | 35% |
| Professional experience | 20% |
| Qualification | 10% |

All candidates receive a score and a two-line explanation.
Specialty filtering prevents unrelated candidates from
entering the eligible shortlist.

**Fairness results — Full-ranking top-10 diagnostic:**

- Female selection rate: 34.67% (26/75)
- Male selection rate: 32.00% (24/75)
- Selection-rate ratio: 0.923

Gender and employment-gap reasons are excluded from scoring.
Maternity-leave and gender score-invariance tests passed.

Each job has six specialty-eligible candidates. Therefore,
the top-10 fairness analysis uses full rankings as a separate
diagnostic and does not represent actual shortlist fairness.

### E4 — Testing and Reproducibility

Nine automated tests passed:

- Six numeric-guard tests.
- Two maternity-leave invariance tests.
- One gender invariance test.

Run tests independently using:

```bash
python -m pytest -v
```

## Real vs. Stubbed Components

**Functional:** Local multilingual embeddings, hybrid retrieval,
metadata filtering, extractive answers, numeric validation,
resume scoring, fairness analysis and automated evaluation.

**Synthetic or not implemented:** Source documents, resumes
and job descriptions are synthetic. Answer generation is
rule-based rather than LLM-generated. Production OCR,
GPU serving, authentication and data-erasure workflows
are outside the current prototype.

## Known Limitations

The Romanized Bengali query "Haryana bond er chhar ache naki?"
incorrectly returns general bond information instead of
refusing. Keyword-based intent detection fails to recognize
the exemption request.

Numeric validation is limited and does not guarantee complete
semantic grounding. Evaluation and interactive retrieval
paths are not fully unified. Synthetic fairness results
do not establish production fairness.

## With Two Additional Weeks

- Improve multilingual intent and answerability detection.
- Strengthen citation-level numeric and semantic validation.
- Unify retrieval and evaluation pipelines.
- Implement OCR, table extraction and document versioning.
- Expand evaluation and fairness datasets.
- Introduce API security, audit logs and privacy controls.

## Generated Reports

- `reports/evaluation_report.json`
- `reports/resume_rankings.json`
- `reports/fairness_report.json`

All data is fictional and intended for technical assessment.
This prototype is not intended for production medical
counselling or automated hiring decisions.
