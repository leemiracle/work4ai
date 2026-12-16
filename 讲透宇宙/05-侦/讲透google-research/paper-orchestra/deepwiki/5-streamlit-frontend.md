<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/paper-orchestra · page 5 Streamlit Frontend · fetched 2026-11-24 -->

# Streamlit Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/README.md](frontend/README.md)
- [frontend/app.py](frontend/app.py)

</details>



The Streamlit frontend provides an interactive, web-based interface for the PaperOrchestra pipeline. It allows users to input research ideas and experimental logs, configure pipeline settings (such as model selection and LaTeX templates), and monitor the multi-agent paper generation process in real-time. The frontend abstracts the complexity of the underlying CLI and provides visual feedback, figure galleries, and automated notifications.

### Architecture Overview

The frontend is built primarily using Streamlit and interacts with the core pipeline through a combination of direct function calls and background threading. It manages complex session states to track progress across the various stages of paper writing.

Title: **Frontend to Pipeline Interaction**
```mermaid
graph TD
    subgraph "Streamlit Frontend Space"
        App["app.py"]
        SS["st.session_state"]
        CSS["apply_custom_css()"]
    end

    subgraph "Code Entity Space"
        PW["write_single_paper()"]
        CLI["paper_writing_cli.py"]
        Utils["frontend_utils.py"]
    end

    App -- "initializes" --> SS
    App -- "invokes via Thread" --> PW
    App -- "monitors output of" --> CLI
    App -- "sends email via" --> Utils
    PW -- "updates" --> SS
```
Sources: [frontend/app.py:15-50](), [frontend/app.py:81-107](), [frontend/app.py:42-42]()

### Key Features

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Input Management** | Fields for Research Idea and Experimental Logs. | `st.text_area` in `app.py` |
| **Example Loading** | Pre-fills inputs with sample CVPR data. | `render_sidebar()` in `app.py` |
| **Progress Tracking** | A visual timeline showing the status of each agent. | `render_timeline()` in `app.py` |
| **Real-time Logs** | Streaming logs from the background writing process. | `st.session_state.logs` |
| **Figure Gallery** | Display area for generated and uploaded figures. | `render_figure_gallery()` in `app.py` |
| **Result Delivery** | PDF preview and ZIP download of the project. | `pdf_to_grid_images()` and `zipfile` |

Sources: [frontend/app.py:81-107](), [frontend/app.py:110-184](), [frontend/app.py:43-43]()

### Execution and Lifecycle

The frontend initiates the writing process by calling `write_single_paper` within a background thread. This allows the UI to remain responsive while the long-running LLM agents execute. The application includes mechanisms for both automatic and manual cleanup of these background processes to prevent resource leakage.

Title: **Process Lifecycle Management**
```mermaid
sequenceDiagram
    participant User
    participant App as "app.py"
    participant Thread as "Background Thread"
    participant Script as "paper_writing_cli.py"

    User->>App: Click "Start Orchestrating"
    App->>Thread: Start write_single_paper()
    Thread->>Script: Execute Pipeline
    loop Monitoring
        App->>Script: Read logs/progress
        App->>User: Update Timeline UI
    end
    User->>App: Ctrl+C (Stop Server)
    App->>Script: pkill -f (Cleanup)
```
Sources: [frontend/README.md:19-40](), [frontend/app.py:20-20](), [frontend/app.py:42-42]()

### Components and Child Pages

The frontend functionality is divided into the main application logic and the supporting assets used for demonstration.

#### [Frontend Application (app.py)](#5.1)
This page details the implementation of `frontend/app.py`, focusing on how `st.session_state` is used to manage the state of the `Outline Generation`, `Literature Review`, `Figure Plotting`, `Section Writing`, and `Content Refinement` steps. It also covers the SMTP integration for email notifications and the rendering of LaTeX-generated PDFs into image grids for browser viewing.
*For details, see [Frontend Application (app.py)](#5.1).*

#### [Frontend Examples & Assets](#5.2)
This page covers the `frontend/examples/` directory, specifically how `cvpr_example.json` and `cvpr_example_figure.png` serve as a "one-click" demonstration for users to see the system's capabilities without manual data entry.
*For details, see [Frontend Examples & Assets](#5.2).*

Sources: [frontend/app.py:81-107](), [frontend/app.py:113-144](), [frontend/README.md:1-17]()

---

