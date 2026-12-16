<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 7 Streamlit Control Panel (UI) · fetched 2026-11-19 -->

# Streamlit Control Panel (UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mkdocs.yml](mkdocs.yml)

</details>



The **Streamlit Control Panel** provides a unified graphical interface for managing the entire lifecycle of a Large Language Model, from initial data preparation and pretraining to advanced alignment techniques like PPO and GRPO. It abstracts complex CLI commands into interactive forms, real-time monitors, and visualization dashboards.

### UI Overview and Navigation

The interface is structured as a multi-page Streamlit application defined in `app.py`. It serves as the central orchestration hub, allowing users to switch between different stages of the pipeline using a sidebar navigation menu. Each stage (e.g., SFT, DPO, PPO) is treated as a distinct module with its own configuration requirements and execution logic.

#### UI to Code Mapping: Navigation and Structure

The following diagram illustrates how the visual navigation components in the Streamlit UI map to the underlying source files and registration logic.

**Diagram: UI Component Mapping**
```mermaid
graph TD
    subgraph "Streamlit Frontend"
        "Sidebar_Menu[Sidebar Navigation]" --> "Page_Home[Home / Docs]"
        "Sidebar_Menu[Sidebar Navigation]" --> "Page_Stages[Pipeline Stages]"
        "Sidebar_Menu[Sidebar Navigation]" --> "Page_Monitor[Job Monitor]"
    end

    subgraph "Code Entity Space"
        "app.py[app.py]" --> "ST_Registry[ST_PAGES Registry]"
        "ST_Registry[ST_PAGES Registry]" --> "UI_Data[ui/pages/data_page.py]"
        "ST_Registry[ST_PAGES Registry]" --> "UI_Train[ui/pages/pretrain_page.py]"
        "ST_Registry[ST_PAGES Registry]" --> "UI_Alignment[ui/pages/alignment_pages.py]"
        "app.py[app.py]" --> "Docs_Render[render_markdown]"
    end

    "Page_Stages[Pipeline Stages]" -.-> "UI_Alignment[ui/pages/alignment_pages.py]"
    "Page_Home[Home / Docs]" -.-> "Docs_Render[render_markdown]"
```
**Sources:** `app.py`, `ui/pages/` (implied structure)

---

### UI Architecture and Pages

The UI architecture follows a modular pattern where the main `app.py` script imports and renders specific page functions based on user selection. This includes specialized pages for:

*   **Data Management**: Configuring the PILE dataset download and HDF5 preprocessing parameters.
*   **Training Stages**: Dedicated interfaces for Pretraining, SFT, Reward Modeling, and RLHF variants (DPO, PPO, GRPO).
*   **Inference & Chat**: A "Playground" area for loading checkpoints and interacting with the model via a chat interface.
*   **Documentation**: An integrated Markdown renderer that displays the project's technical documentation directly within the UI.

For details on the page registry and configuration form system, see [UI Architecture and Pages](#7.1).

**Sources:** `app.py`, `README.md:23-27`()

---

### Job Management and Metrics

A critical feature of the Control Panel is its ability to manage asynchronous training jobs. Instead of blocking the UI during a training run, the system uses a background process management layer.

*   **Job Orchestration**: Users can launch training runs which are tracked in a "Job Monitor" tab. This allows for starting, stopping, and viewing logs of active training processes.
*   **Real-time Monitoring**: The UI integrates with system utilities to display live GPU utilization (memory and compute) and training metrics such as loss curves and KL divergence.
*   **Evaluation Integration**: The UI provides triggers for the `eval_post_training.py` script to run GSM8K benchmarks and visualize accuracy improvements across different alignment stages.

For details on the background job system and metric visualization, see [Job Management and Metrics](#7.2).

**Sources:** `README.md:16-21`(), `mkdocs.yml:90-92`()

---

### System Integration Flow

The UI bridges the gap between the high-level user intent and the low-level PyTorch execution scripts.

**Diagram: UI to Execution Pipeline**
```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit App (app.py)
    participant Jobs as Job Manager (jobs.py)
    participant Script as Training Script (train_ppo.py, etc.)
    participant GPU as Hardware Monitor

    User->>UI: Configure Hyperparameters
    User->>UI: Click "Start Training"
    UI->>Jobs: launch_job(config_dict)
    Jobs->>Script: subprocess.run(python train_...)
    loop Training
        Script->>Jobs: Update logs/metrics
        GPU->>UI: System Telemetry
        Jobs->>UI: Live Loss/Reward Curves
        UI->>User: Display Progress
    end
```
**Sources:** `README.md:16-21`(), `mkdocs.yml:90-93`()

---

