<!-- source: DeepWiki mcp.deepwiki.com · repo 666ghj/MiroFish · page 3 Backend Services · fetched 2026-11-19 -->

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/__init__.py](backend/app/__init__.py)
- [backend/app/api/__init__.py](backend/app/api/__init__.py)
- [backend/app/models/task.py](backend/app/models/task.py)
- [backend/app/utils/file_parser.py](backend/app/utils/file_parser.py)
- [backend/app/utils/logger.py](backend/app/utils/logger.py)
- [backend/run.py](backend/run.py)

</details>



The MiroFish backend is a Python Flask application that serves as the orchestration layer between the Vue.js frontend, the Zep Cloud GraphRAG memory, and the OASIS social simulation engine [backend/app/__init__.py:21-70](). It manages the complete lifecycle of a simulation—from document parsing and knowledge graph construction to parallel agent execution and automated report generation [backend/app/api/__init__.py:7-13]().

## System Architecture

The backend is structured into three primary API domains (Blueprints) supported by a service-oriented architecture [backend/app/api/__init__.py:7-13](). It uses a task-based approach for long-running processes (like graph building and simulation) to ensure the UI remains responsive [backend/app/models/task.py:56-73]().

### Backend Component Map
```mermaid
graph TD
    subgraph "API_Blueprints [backend/app/api/]"
        graph_bp["graph_bp"]
        simulation_bp["simulation_bp"]
        report_bp["report_bp"]
    end

    subgraph "Service_Layer [backend/app/services/]"
        GraphBuilderService["GraphBuilderService"]
        SimulationManager["SimulationManager"]
        SimulationRunner["SimulationRunner"]
        ReportAgent["ReportAgent"]
    end

    subgraph "Infrastructure_&_Utils [backend/app/utils/]"
        LLMClient["LLMClient"]
        FileParser["FileParser"]
        logger["get_logger"]
        TaskManager["TaskManager"]
        ProjectManager["ProjectManager"]
    end

    graph_bp --> GraphBuilderService
    simulation_bp --> SimulationManager
    simulation_bp --> SimulationRunner
    report_bp --> ReportAgent
    
    GraphBuilderService --> LLMClient
    GraphBuilderService --> FileParser
    graph_bp --> ProjectManager
    simulation_bp --> TaskManager
```
**Sources:** [backend/app/api/__init__.py:7-13](), [backend/app/utils/logger.py:27-27](), [backend/app/utils/file_parser.py:61-62](), [backend/app/models/task.py:56-73]()

## Core Subsystems & Child Pages

### 3.1. Knowledge Graph Construction (GraphRAG)
This subsystem handles the ingestion of raw documents (PDF, MD, TXT) and transforms them into a structured Knowledge Graph in Zep Cloud. It uses an `OntologyGenerator` to dynamically define entity types based on the simulation requirements [backend/app/api/graph.py:16-18]().
*   **Key Components:** `FileParser`, `TextProcessor`, `OntologyGenerator`, `GraphBuilderService`.
*   **For details, see [Knowledge Graph Construction (GraphRAG)](#3.1)**.

**Sources:** [backend/app/api/graph.py:16-19]()

### 3.2. Simulation Preparation & Management
Before a simulation starts, the system extracts relevant entities from the Knowledge Graph using `ZepEntityReader`. The `OasisProfileGenerator` and `SimulationConfigGenerator` create platform-specific profiles (Twitter CSV or Reddit JSON) and simulation parameters using LLM-driven character synthesis [backend/app/api/simulation.py:13-19](), [backend/app/services/simulation_manager.py:17-19](). The `SimulationManager` orchestrates these steps, persisting the `SimulationState` to disk [backend/app/services/simulation_manager.py:128-137]().
*   **Key Components:** `SimulationManager`, `OasisProfileGenerator`, `SimulationConfigGenerator`, `ZepEntityReader`.
*   **For details, see [Simulation Preparation & Management](#3.2)**.

**Sources:** [backend/app/api/simulation.py:13-19](), [backend/app/services/simulation_manager.py:17-19](), [backend/app/services/simulation_manager.py:128-137]()

### 3.3. Simulation Execution Engine
The execution engine manages the lifecycle of parallel simulation processes. It uses a `SimulationRunner` to trigger platform-specific scripts, manages states such as `RUNNING`, `PAUSED`, and `STOPPED`, and handles process cleanup and recovery [backend/app/api/simulation.py:16-20](), [backend/app/services/simulation_manager.py:25-36]().
*   **Key Components:** `SimulationRunner`, `RunnerStatus`, `SimulationIPCClient`, `ParallelIPCHandler`.
*   **For details, see [Simulation Execution Engine](#3.3)**.

**Sources:** [backend/app/api/simulation.py:16-20](), [backend/app/services/simulation_manager.py:25-36]()

### 3.4. Zep Memory Integration
Zep Cloud acts as the long-term memory provider. The `ZepGraphMemoryUpdater` and `ZepGraphMemoryManager` ensure that agent actions are ingested back into the graph as "Episodes," allowing the simulation to evolve based on its own history [backend/app/api/simulation.py:21-24]().
*   **Key Components:** `ZepGraphMemoryUpdater`, `ZepGraphMemoryManager`, `ZepEntityReader`.
*   **For details, see [Zep Memory Integration](#3.4)**.

**Sources:** [backend/app/api/simulation.py:21-24]()

### 3.5. Report Agent & Analysis
Post-simulation, a ReACT-based `ReportAgent` analyzes the results. It uses specialized tools to query the Zep Knowledge Graph and generate a structured analytical report, coordinated via `/api/report` endpoints and `TaskManager` [backend/app/__init__.py:69-69](), [backend/app/models/task.py:56-73]().
*   **Key Components:** `ReportAgent`, `ReportManager`, `InsightForge`, `PanoramaSearch`.
*   **For details, see [Report Agent & Analysis](#3.5)**.

**Sources:** [backend/app/__init__.py:65-70](), [backend/app/models/task.py:56-73]()

### 3.6. Backend Utilities & Infrastructure
Provides core utility modules including `LLMClient`, `FileParser`, `logger`, retry utilities, locale helpers, and project/task managers (`ProjectManager`, `TaskManager`) [backend/app/api/graph.py:23-24](), [backend/app/models/task.py:56-73](). The `file_parser` module, for instance, handles text extraction from various document types and intelligent chunking [backend/app/utils/file_parser.py:61-62](), [backend/app/utils/file_parser.py:161-165](). The `logger` module provides structured logging to both console and file [backend/app/utils/logger.py:30-89]().
*   **Key Components:** `LLMClient`, `FileParser`, `TaskManager`, `ProjectManager`, `get_logger`.
*   **For details, see [Backend Utilities & Infrastructure](#3.6)**.

**Sources:** [backend/app/api/graph.py:23-24](), [backend/app/models/task.py:56-73](), [backend/app/utils/file_parser.py:61-62](), [backend/app/utils/file_parser.py:161-165](), [backend/app/utils/logger.py:30-89]()

### 3.7. Backend Testing & Validation
Encompasses the `backend/tests` suite and validation tools (e.g., `test_platform_profiles.py`), validating Zep contracts, pagination, ontology attributes, and profile normalization [backend/tests/test_platform_profiles.py:1-55]().
*   **Key Components:** pytest suites, `validate_zep_cloud_integration`.
*   **For details, see [Backend Testing & Validation](#3.7)**.

**Sources:** [backend/tests/test_platform_profiles.py:1-55]()

## Infrastructure & Configuration

### Application Entry Point
The backend is initialized via `create_app()` in `backend/app/__init__.py` and registered with Flask blueprints (`graph_bp`, `simulation_bp`, `report_bp`) [backend/app/__init__.py:19-70](). The `run.py` script serves as the main entry point, performing configuration validation and starting the Flask development server [backend/run.py:25-45]().

### Service-to-Code Mapping
```mermaid
classDiagram
    class FlaskApp {
        +create_app()
    }
    class graph_bp {
        +get_project()
        +list_projects()
    }
    class simulation_bp {
        +create_simulation()
        +get_graph_entities()
    }
    class report_bp {
        +generate_report()
    }
    class SimulationRunner {
        +run_simulation()
        +stop_simulation()
    }
    class TaskManager {
        +create_task()
        +update_task()
    }
    
    FlaskApp ..> graph_bp : "registers [backend/app/__init__.py:67]"
    FlaskApp ..> simulation_bp : "registers [backend/app/__init__.py:68]"
    FlaskApp ..> report_bp : "registers [backend/app/__init__.py:69]"
    simulation_bp ..> SimulationRunner : "triggers [backend/app/api/simulation.py:240-241]"
    graph_bp ..> TaskManager : "tracks tasks [backend/app/models/task.py]"
```
**Sources:** [backend/app/__init__.py:65-70](), [backend/app/models/task.py:56-73](), [backend/run.py:25-45](), [backend/app/api/simulation.py:240-241]()

---
**For details on specific subsystems, follow the links in the sections above.**

---

