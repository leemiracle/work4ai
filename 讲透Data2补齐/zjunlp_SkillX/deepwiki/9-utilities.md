<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 9 Utilities · fetched 2026-11-22 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/async_utils.py](utils/async_utils.py)
- [utils/logging.py](utils/logging.py)

</details>



The `utils/` module provides shared infrastructure for the SkillX pipeline, focusing on performance through asynchronous execution and system visibility through structured logging [utils/__init__.py:1-11](). These utilities ensure that high-volume operations like skill extraction and filtering are both efficient and observable.

### Async Batch Processing

To handle the large-scale processing requirements of agent trajectories and skill libraries, SkillX utilizes a specialized `AsyncBatchProcessor` [utils/async_utils.py:13-18](). This utility allows the system to execute LLM calls and data transformations concurrently while maintaining control over system resources.

The processor implements a semaphore-based concurrency model [utils/async_utils.py:79](), ensuring that the pipeline does not overwhelm external API rate limits or local memory. It provides built-in progress tracking via `tqdm` and robust error isolation, where a failure in a single item does not terminate the entire batch [utils/async_utils.py:85-92]().

For details, see [Async Batch Processor](#9.1).

### Logging

SkillX maintains a centralized logging configuration to provide consistent debugging information across the extraction, refinement, and expansion stages. The logging utility supports both console output and file-based persistence [utils/logging.py:24-27]().

Standardized loggers are initialized throughout the codebase using `get_logger(__name__)` [utils/logging.py:36-47](), allowing for granular control over log levels and clear identification of which module (e.g., `clustering`, `filtering`) produced a specific message.

For details, see [Logging](#9.2).

### System Utility Architecture

The following diagram illustrates how these utilities bridge the gap between high-level pipeline operations and the underlying execution environment.

**Utility Integration Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Pipeline Tasks)"
        A["Trajectory Processing"]
        B["Skill Filtering"]
        C["Cluster Merging"]
    end

    subgraph "Code Entity Space (Utilities)"
        D["AsyncBatchProcessor"]
        E["asyncio.Semaphore"]
        F["setup_logging()"]
        G["get_logger()"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    
    A -.-> G
    B -.-> G
    C -.-> G
    G --> F
```
Sources: [utils/async_utils.py:13-116](), [utils/logging.py:8-47]()

### Implementation Overview

The utilities are designed to be generic and reusable across different benchmark implementations.

| Component | Code Entity | Primary Responsibility |
| :--- | :--- | :--- |
| **Concurrency** | `AsyncBatchProcessor` | Manages `batch_size` and `max_concurrent` tasks [utils/async_utils.py:20-39](). |
| **Progress** | `tqdm` | Provides visual feedback during long-running batch jobs [utils/async_utils.py:70-76](). |
| **Initialization** | `setup_logging` | Configures global `format_str` and `handlers` [utils/logging.py:8-34](). |
| **Isolation** | `asyncio.gather` | Handles exceptions per-item to prevent pipeline crashes [utils/async_utils.py:85-90](). |

**Data Flow: Async Item Processing**
```mermaid
sequenceDiagram
    participant P as Pipeline Module
    participant ABP as AsyncBatchProcessor
    participant S as asyncio.Semaphore
    participant L as Logger

    P->>ABP: process(items, process_func)
    ABP->>L: info("Processing X items in Y batches")
    loop For each Batch
        ABP->>S: acquire()
        Note over ABP: execute process_func() concurrently
        ABP->>S: release()
        alt Error Occurred
            ABP->>L: error("Error processing item")
        end
    end
    ABP->>P: return List[Results]
```
Sources: [utils/async_utils.py:41-116](), [utils/logging.py:36-47]()

---

**Child Pages:**
- [Async Batch Processor](#9.1)
- [Logging](#9.2)

---

