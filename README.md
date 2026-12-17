# AI Insurance Claim Reviewer

A Streamlit prototype for reviewing insurance claims against policy documents. The application combines PDF text extraction, policy-context retrieval, structured field extraction, deterministic validation rules, and LLM-assisted reasoning with a reflection/debate step.

> **Project status:** Experimental portfolio project. It is not an automated underwriting system and must not be used to make real coverage, payment, or rejection decisions without qualified human review.

## Workflow

```text
Policy PDF + Claim PDF
        |
        v
PDF text extraction
        |
        +------------------------------+
        |                              |
        v                              v
Policy text -> Vector index       Claim text
        |                              |
        v                              v
Policy-context retrieval       Structured field extraction
        |                              |
        +---------------+--------------+
                        |
                        v
              Validation and rule checks
                        |
                        v
              LLM-assisted claim analysis
                        |
                        v
             Reflection / debate stage
                        |
                        v
              Human-reviewable output
```

## Capabilities

- Accepts policy and claim PDF files through a Streamlit interface.
- Extracts text from uploaded PDFs using `pypdf`.
- Stores policy text in a vector index for retrieval.
- Retrieves policy context relevant to the claim.
- Extracts structured claim and policy fields.
- Checks mandatory fields and policy validity using rule-based modules.
- Produces an LLM-assisted analysis and a separate reflection/debate output.
- Displays intermediate processing logs to make the workflow easier to inspect.

## Technology

| Area | Components |
|---|---|
| UI | Streamlit |
| Language | Python |
| PDF parsing | pypdf |
| LLM integration | OpenAI API |
| Configuration | python-dotenv |
| Data processing | NumPy |
| Testing | pytest |

## Repository layout

```text
.
├── app.py
├── db/
│   └── vectordb.py
├── services/
│   ├── debate.py
│   ├── critic.py
│   ├── extractor.py
│   ├── generator.py
│   ├── llm.py
│   ├── pdf_parser.py
│   ├── rag.py
│   ├── rules.py
│   ├── validation_rules.py
│   └── validator.py
├── tests/
│   └── test_vectordb.py
├── requirements.txt
└── runtime.txt
```

## Run locally

### 1. Clone

```bash
git clone https://github.com/nithish1923/insurance-ai-reflection.git
cd insurance-ai-reflection
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the API key

Create a local `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
```

Never commit `.env` or expose API keys in source code, screenshots, logs, or issue reports.

### 5. Start the app

```bash
streamlit run app.py
```

Upload a sample policy PDF and claim PDF. Review the validation indicators, then select **Analyze Claim** to run the LLM-assisted analysis and reflection stage.

## Engineering notes

- The current UI runs the workflow when both documents are uploaded; the final analysis is triggered by the **Analyze Claim** button.
- The vector-store implementation is responsible for managing policy embeddings. Review its persistence and session-isolation behavior before deploying a multi-user instance.
- PDF text extraction does not imply OCR support for scanned/image-only PDFs.
- LLM-generated outputs can be incomplete, inconsistent, or incorrect. The displayed confidence value is model output, not a calibrated probability of claim correctness.
- The reflection/debate step is an additional reasoning pass, not independent verification.

## Tests

Run the test suite from the repository root:

```bash
python -m pip install pytest
pytest -q
```

The repository includes focused tests for vector-store behavior. Expand coverage for PDF parsing, field extraction, rule evaluation, API failures, and end-to-end workflow behavior before production use.

## Security and responsible use

- Use synthetic or de-identified documents for demos and testing.
- Do not upload real policyholder data unless you have authorization and an approved data-processing environment.
- Add authentication, authorization, secure file handling, retention controls, audit logging, rate limits, and monitoring before any shared deployment.
- Keep all claim decisions subject to a documented human review process.

## License

No license file is currently included. Add a license before redistributing or reusing this project.
