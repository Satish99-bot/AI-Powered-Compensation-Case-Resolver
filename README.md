\# AI-Powered Compensation Case Resolver



An AI-powered application that answers employee commission questions, validates commission calculations against business policies, identifies discrepancies, and generates explanations using a locally running Large Language Model (LLM).



\## Features



\- Python-based commission calculation and validation.

\- PostgreSQL database integration.

\- Configurable commission policy.

\- RAG using ChromaDB and Sentence Transformers.

\- Local LLM integration using Ollama and Qwen3:8b.

\- LangGraph workflow orchestration.

\- FastAPI REST API.

\- Automated testing using pytest.



\## Technology Stack



| Technology | Purpose |

|---|---|

| Python 3.10 | Backend |

| PostgreSQL | Database |

| FastAPI | REST API |

| Ollama / Qwen3:8b | Local LLM |

| LangGraph | Workflow orchestration |

| ChromaDB | Vector database |

| Sentence Transformers | Embeddings |

| Pydantic | Data validation |

| Pytest | Automated testing |

| Git and GitHub | Version control |



\## Architecture



```mermaid

flowchart TD

&#x20;   A\[Employee Question] --> B\[FastAPI]

&#x20;   B --> C\[Question Processing]

&#x20;   C --> D\[PostgreSQL]

&#x20;   D --> E\[LangGraph Workflow]

&#x20;   E --> F\[Commission Calculation]

&#x20;   E --> G\[Policy Retrieval]

&#x20;   G --> H\[ChromaDB]

&#x20;   F --> I\[Generate Explanation]

&#x20;   H --> I

&#x20;   I --> J\[Ollama Qwen3:8b]

&#x20;   J --> K\[API Response]

```



\## Workflow



1\. Employee submits a commission question.

2\. The API identifies the employee and commission period.

3\. PostgreSQL retrieves the commission record.

4\. Python calculates the expected commission.

5\. The system validates the recorded commission.

6\. RAG retrieves relevant policy information.

7\. LangGraph coordinates the workflow.

8\. Ollama generates an explanation.

9\. FastAPI returns the result as JSON.



\## Example Commission Policy



| Monthly Sales | Commission Rate |

|---|---:|

| Below Rs. 100,000 | 0% |

| Rs. 100,000 to Rs. 150,000 | 10% |

| Above Rs. 150,000 | 12% |



Python performs the financial calculations. The LLM explains the results.



\## Setup



\### 1. Clone the repository



```bash

git clone https://github.com/Satish99-bot/AI-Powered-Compensation-Case-Resolver.git

cd AI-Powered-Compensation-Case-Resolver

```



\### 2. Create a virtual environment



```powershell

python -m venv .venv

.venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```powershell

python -m pip install -r requirements.txt

```



\### 4. Configure PostgreSQL



Create the project database and configure the local `.env` file using the settings expected by `app/database.py`.



Never commit database passwords or `.env` files to GitHub.



\### 5. Start Ollama



```powershell

ollama pull qwen3:8b

```



Ensure Ollama is running.



\### 6. Ingest the policy



```powershell

python -m scripts.ingest\_policy

```



\### 7. Start the API



```powershell

python -m uvicorn app.api:app --reload

```



API documentation: http://127.0.0.1:8000/docs



\## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | `/` | Welcome endpoint |

| GET | `/health` | Health check |

| POST | `/resolve` | Resolve commission questions |



\### Example Request



```json

{

&#x20; "question": "Why did Kiran get 0 commission in December?"

}

```



\## Run Tests



```powershell

python -m pytest -v

```



\## Future Improvements



\- Authentication and role-based access.

\- Human approval workflow for discrepancies.

\- Support for multiple commission policy versions.

\- Production deployment and monitoring.



\## Author



Developed as a portfolio project demonstrating Python backend development, database integration, RAG, local LLM integration, workflow orchestration, and REST API development.

## Human-in-the-Loop Review

The application automatically creates a pending review case when a commission discrepancy is detected.

Review API endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/reviews` | List all review cases |
| GET | `/reviews?status=PENDING` | List pending cases |
| GET | `/reviews?status=APPROVED` | List approved cases |
| GET | `/reviews?status=REJECTED` | List rejected cases |
| POST | `/reviews/{review_id}/decision` | Approve or reject a case |

Example decision request:

{
  "decision": "APPROVED",
  "reviewer_name": "Test Reviewer",
  "reviewer_comment": "Commission discrepancy verified."
}

Approval records the review decision. It does not automatically change the original commission record.

## Reviewer Dashboard

The project includes a browser-based dashboard for managing commission review cases.

### Dashboard Features

- View total, pending, approved and rejected cases.
- Search for cases by employee or ID.
- Filter cases by review status.
- View expected, recorded and difference amounts.
- Approve or reject pending cases.
- Record reviewer names and comments.
- View the updated review history.

### Run the Dashboard

Start the FastAPI server:

```powershell
python -m uvicorn app.api:app --reload