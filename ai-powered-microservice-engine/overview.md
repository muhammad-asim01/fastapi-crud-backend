# 📑 Project Requirements Document: AI-Powered Microservice Engine



## 🎯 Architecture Overview



Before diving into the phases, it’s crucial to understand how a background-task system works. In a traditional app, the user waits while the server does the work. In this asynchronous engine, the architecture shifts to a "decoupled" workflow:



---



## 🛠️ Phase 1: Foundation & Project Structure



**Goal:** Set up a clean, scalable folder structure, configure environment variables safely, and implement a robust logging system.



### 📋 Requirements & Features



* **Advanced Folder Layout:** Use a structured design separating routing, business logic, and external services.

* **Environment Configuration:** Manage sensitive keys (LLM API keys, DB credentials) using `pydantic-settings`.

* **Centralized Logger:** Implement a structured logger that tracks the lifecycle of every request with unique request IDs.



### 📁 Recommended Directory Structure



```text

ai_engine/

├── app/

│   ├── __init__.py

│   ├── main.py                 # App initialization and middleware

│   ├── core/

│   │   ├── config.py           # Environment variables & settings

│   │   └── security.py         # Authentication & API key verification

│   ├── api/

│   │   └── v1/

│   │       ├── task_endpoints.py    # API Routes (POST /tasks, GET /tasks/{id}) 

│   │       ├── health_endpoints.py  

|     |        └── router.py       # Main API router routing 

│   ├── services/

│   │   ├── __init__.py

│   │   └── llm_service.py      # Independent wrapper for OpenAI/Anthropic APIs

│   ├── db/ 

│   │   └── modals.py  

|     |    └── session.py          # Pydantic data models for validation 

│   └── utils/

│       └── logger.py           # Custom logging setup

├── .env                        # Local secrets (Git ignored)

└── requirements.txt



```



### 🎯 Success Criteria



1. The server boots up cleanly with no errors.

2. Visiting `http://127.0.0.1:8000/docs` displays the placeholder endpoints.

3. Every time an endpoint is hit, a beautifully formatted log line appears in the terminal showing the exact timestamp and endpoint accessed.



---



## 🗄️ Phase 2: Database and State Management



**Goal:** Set up your database tracking mechanism. Because background tasks happen after the HTTP request is finished, you need a way to store the *status* of a task so the user can check on it later.



### 📋 Requirements & Features



* **Task Schema Design:** Create a database model to track the state of a processing job.

* **Task Statuses:** Implement explicit tracking states: `PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`.

* **Endpoints:**

* `POST /api/v1/tasks`: Validates the text payload, creates a database entry with a `PENDING` status, and returns a unique `task_id`.

* `GET /api/v1/tasks/{task_id}`: Allows the user to fetch the current status and the eventual AI result.







### 📊 Task State Lifecycle



### 🎯 Success Criteria



1. Submitting a text document to the POST endpoint instantly returns a `202 Accepted` status code along with a generated UUID (e.g., `task_id: "abc-123"`).

2. Fetching that specific ID immediately via the GET endpoint returns `status: "PENDING"` and an empty result field.



---



## 🧠 Phase 3: The Service Layer & External LLM Integration



**Goal:** Build the isolated service wrapper that communicates with an external LLM provider (OpenAI, Anthropic, or an open-source alternative like Ollama running locally).



### 📋 Requirements & Features



* **Isolated Service Layer (`llm_service.py`):** This file should contain *zero* web code (no FastAPI dependencies). It should purely accept raw text strings, format the prompt instructions (e.g., "Summarize the following text:"), make the HTTP call to the AI provider, and handle network timeouts cleanly.

* **Error Resilience:** Wrap the external API calls inside robust `try/except` blocks. If the external provider is down, rate-limited, or throws an error, the service must catch it, log it thoroughly, and return a clean failure indicator.



### 🎯 Success Criteria



1. You can run `llm_service.py` independently or invoke it via a small test script to get an AI-generated summary successfully.

2. Invalid or missing API keys are caught gracefully by your error handling code rather than crashing the execution thread.



---



## ⏳ Phase 4: Connecting the Gears via Background Tasks



**Goal:** Tie Phase 2 (Database/Endpoints) and Phase 3 (LLM Service) together using FastAPI's native `BackgroundTasks`.



### 📋 Requirements & Features



* **Asynchronous Handoff:** When a user hits `POST /api/v1/tasks`, your endpoint handler will create the database row, add a function call (e.g., `process_ai_job(task_id, text)`) to FastAPI's `BackgroundTasks` queue, and immediately return the `202` response to the user.

* **The Background Worker Function:** This function executes right after the response is sent:

1. It updates the database row status to `PROCESSING`.

2. It calls your `llm_service` to get the summary/analysis.

3. If **successful**: It saves the AI text response into the database row and marks the status as `COMPLETED`.

4. If it **fails**: It logs the exact exception stack trace, updates the row status to `FAILED`, and stores an error message so the user knows *why* it failed.







### 🎯 Success Criteria



1. You submit a large paragraph of text. You get an immediate response back while your console log shows the background worker spinning up.

2. Polishing the `GET /api/v1/tasks/{task_id}` endpoint every few seconds shows the status change seamlessly from `PENDING` ➡️ `PROCESSING` ➡️ `COMPLETED`.

3. Once `COMPLETED`, the response schema reveals the final AI payload safely stored in your system.



---



## 🚀 Optional Phase 5: Production Polish & Caching (Bonus)



If you want to maximize your learning from your current foundational skills, add these two features once the core logic works:



* **Result Caching:** If a user submits a piece of text that has *already been processed recently*, bypass the expensive AI API call entirely. Look up the hash of the text in your cache layer and return the saved answer instantly.

* **API Key Auth Middleware:** Protect your endpoints so only authorized clients with a valid header token can submit processing jobs to your engine.



