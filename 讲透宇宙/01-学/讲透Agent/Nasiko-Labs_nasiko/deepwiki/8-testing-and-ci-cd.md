<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 8 Testing and CI/CD · fetched 2026-11-13 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-gateway/router/tests/maf_tests.py](agent-gateway/router/tests/maf_tests.py)
- [agent-gateway/router/tests/router_quality_tests.py](agent-gateway/router/tests/router_quality_tests.py)
- [agent-gateway/router/tests/semantic_search_exps.py](agent-gateway/router/tests/semantic_search_exps.py)
- [pyproject.toml](pyproject.toml)

</details>



This section provides an overview of the Nasiko platform's testing strategy and the automated CI/CD pipelines that ensure code quality, type safety, and routing accuracy. The testing framework spans from standard linting and static analysis to complex experiments evaluating the `RoutingEngine`'s ability to select the correct agent for a given natural language query.

### CI Pipeline and Static Analysis

The Nasiko codebase employs a strict CI pipeline to maintain a consistent code style and prevent type-related runtime errors. The pipeline is configured to use `black` for formatting and `mypy` for static type checking. Dependency management is handled via `uv`, with configurations defined in `pyproject.toml` [pyproject.toml:1-81]().

Key components of the CI check include:
*   **Formatting**: Enforced by `black` version 26.3.1 [pyproject.toml:74]().
*   **Type Checking**: Managed by `mypy` to validate type hints across the services [pyproject.toml:76]().
*   **Environment**: Dependencies are isolated using `uv.lock` to ensure reproducible builds across local and CI environments.

For details on running these checks locally and the specific GitHub Actions configuration, see [CI Pipeline](#8.1).

### Router Quality and Semantic Search

A significant portion of the testing effort is dedicated to the **Router Service**. Because the `RoutingEngine` [agent-gateway/router/src/core/routing_engine.py:17-17]() relies on a two-stage pipeline (semantic search via `FAISS` followed by LLM decisioning), the team uses specialized test suites to measure selection accuracy.

These tests utilize large datasets of "Agent Cards" and "Query-Response Pairs" to simulate real-world usage. The evaluation scripts, such as `router_quality_tests.py`, iterate through various registry sizes to determine how scaling the number of available agents affects routing precision [agent-gateway/router/tests/router_quality_tests.py:31-49]().

### Semantic Search and MAF Experiments

Beyond basic accuracy, the platform undergoes experiments to optimize the retrieval phase of routing:
*   **Semantic Search Experiments**: Contained in `semantic_search_exps.py`, these tests evaluate different embedding models and `FAISS` configurations [agent-gateway/router/tests/semantic_search_exps.py:12-14]().
*   **Multi-Agent Framework (MAF) Tests**: Located in `maf_tests.py`, these experiments focus on complex scenarios where multiple agents might need to collaborate or where the router must distinguish between highly similar specialized agents [agent-gateway/router/tests/maf_tests.py:21-23]().

For details on the evaluation metrics, dataset structures, and MiniMax provider integration tests, see [Router Tests and Quality Evaluation](#8.2).

### Testing Infrastructure Overview

The following diagram illustrates how the testing scripts bridge the gap between the high-level routing logic and the underlying data entities.

**Router Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Query (test_cases.json)"]
        B["Agent Descriptions (AgentCard.json)"]
    end

    subgraph "Code Entity Space"
        C["RoutingEngine"]
        D["FAISS Vector Store"]
        E["OpenAIEmbeddings"]
    end

    subgraph "Test Execution"
        F["router_quality_tests.py"]
        G["semantic_search_exps.py"]
    end

    A --> F
    B --> E
    E --> D
    D --> C
    F --> C
    G --> D
    C --> H["Results (results.txt)"]
```
**Sources:** [agent-gateway/router/tests/router_quality_tests.py:15-26](), [agent-gateway/router/tests/semantic_search_exps.py:12-18]()

### CI/CD Component Mapping

This diagram maps the CI tools to the project configuration and the resulting build artifacts.

**CI/CD Pipeline Mapping**
```mermaid
graph LR
    subgraph "Configuration"
        A["pyproject.toml"]
        B["uv.lock"]
    end

    subgraph "Quality Gates"
        C["black (v26.3.1)"]
        D["mypy"]
        E["ruff"]
    end

    subgraph "Artifacts"
        F["Docker Images"]
        G["nasiko CLI Binary"]
    end

    A -- "dev-dependencies" --> C
    A -- "dev-dependencies" --> D
    A -- "dev-dependencies" --> E
    B -- "Environment Lock" --> F
    F --> G
```
**Sources:** [pyproject.toml:71-77](), [pyproject.toml:79-81]()

**Sources:**
*   [pyproject.toml:1-81]()
*   [agent-gateway/router/tests/maf_tests.py:1-26]()
*   [agent-gateway/router/tests/router_quality_tests.py:1-49]()
*   [agent-gateway/router/tests/semantic_search_exps.py:1-36]()

---

