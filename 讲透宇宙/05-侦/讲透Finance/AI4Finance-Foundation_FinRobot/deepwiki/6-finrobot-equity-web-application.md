<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRobot · page 6 FinRobot Equity Web Application · fetched 2026-11-12 -->

# FinRobot Equity Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot_equity/web_app/database/connection.py](finrobot_equity/web_app/database/connection.py)
- [finrobot_equity/web_app/database/crud.py](finrobot_equity/web_app/database/crud.py)
- [finrobot_equity/web_app/main.py](finrobot_equity/web_app/main.py)
- [finrobot_equity/web_app/templates/index.html](finrobot_equity/web_app/templates/index.html)
- [requirements-equity.txt](requirements-equity.txt)

</details>



The FinRobot Equity Web Application is a professional-grade, FastAPI-based interface designed to provide a user-friendly frontend for the complex equity research report generation pipeline. It bridges the gap between the low-level agentic workflows and end-users by providing authentication, task management, real-time progress tracking, and report archival.

### System Overview

The application is structured as a full-stack solution integrating a FastAPI backend with a Vue.js-driven frontend. It manages the lifecycle of an equity research task from the initial ticker submission to the final PDF generation.

#### Core Application Architecture
The following diagram illustrates the relationship between the web application components and the underlying equity research scripts.

**Web Application to Pipeline Bridge**
```mermaid
graph TD
    subgraph "Web Application Space (FastAPI)"
        A["main.py (App Entry)"] --> B["auth.py (Authentication)"]
        A --> C["database/crud.py (Persistence)"]
        A --> D["admin_routes.py (Management)"]
        A --> E["Task Manager (In-Memory/File)"]
    end

    subgraph "Execution Space (Subprocess)"
        E -- "subprocess.Popen" --> F["generate_financial_analysis.py"]
        F --> G["create_equity_report.py"]
        G --> H["generate_pdf_report.py"]
    end

    subgraph "Storage Layer"
        C --> I[("finrobot.db / PostgreSQL")]
        E --> J["logs/task_ID.log"]
        H --> K["output/report_ID.pdf"]
    end
```
**Sources:** [finrobot_equity/web_app/main.py:1-70](), [finrobot_equity/web_app/database/crud.py:193-223]()

### Key Features

*   **Asynchronous Task Execution:** Research reports are generated in the background using Python's `subprocess` and `threading` modules to prevent blocking the web server [finrobot_equity/web_app/main.py:3-4]().
*   **Dual-Layer Logging:** Progress is tracked simultaneously in memory for rapid frontend polling and persisted to the filesystem in `finrobot_equity/logs/` for historical auditing [finrobot_equity/web_app/main.py:82-117]().
*   **Secure Authentication:** Supports local email/password registration and GitHub OAuth integration, managed via session cookies [finrobot_equity/web_app/main.py:19-22, 118-183]().
*   **Relational Persistence:** Uses SQLAlchemy to manage users, sessions, and report requests, supporting both SQLite for local development and PostgreSQL for production [finrobot_equity/web_app/database/connection.py:9-27]().

### Component Interaction

The web application acts as an orchestrator for the `finrobot_equity` core logic. When a user submits a ticker via the `index.html` interface, the backend creates a `ReportRequest` entry in the database and spawns a background thread to execute the three-stage report generation pipeline.

**Data Flow: Request to Report**
```mermaid
sequenceDiagram
    participant U as "User (Vue.js)"
    participant A as "FastAPI (main.py)"
    participant D as "DB (crud.py)"
    participant S as "Script (Subprocess)"

    U->>A: POST /api/reports (Ticker)
    A->>D: create_report_request()
    D-->>A: task_id
    A->>S: Run Stage 1: Analysis
    A-->>U: 202 Accepted (task_id)
    loop Polling
        U->>A: GET /api/tasks/{task_id}
        A->>D: get_report_request()
        A-->>U: Status + Logs
    end
    S->>A: Pipeline Complete
    A->>D: update_report_request(status='completed')
```
**Sources:** [finrobot_equity/web_app/main.py:110-117](), [finrobot_equity/web_app/database/crud.py:226-250](), [finrobot_equity/web_app/templates/index.html:80-117]()

---

### Detailed Documentation

The following child pages provide deep-dives into specific layers of the application:

#### [Web API and Frontend](#6.1)
Covers the FastAPI REST endpoints, the GitHub OAuth flow implementation, and the Vue.js frontend architecture. It details how the application handles the subprocess-based execution of the analysis pipeline and the dual-logging strategy for real-time updates.

#### [Database and Deployment](#6.2)
Covers the SQLAlchemy ORM models (`User`, `Session`, `ReportRequest`), the multi-environment database connection strategy, and the configuration required for deploying the application via Docker or Google Cloud SQL.

### Technical Requirements
The web application requires specific dependencies listed in `requirements-equity.txt`, including `fastapi`, `sqlalchemy`, and `pg8000` for production database connectivity [requirements-equity.txt:37-46]().

---

