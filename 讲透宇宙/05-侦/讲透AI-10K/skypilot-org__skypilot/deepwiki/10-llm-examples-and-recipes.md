<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 10 LLM Examples and Recipes · fetched 2026-11-19 -->

# LLM Examples and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/codellama/endpoint.yaml](llm/codellama/endpoint.yaml)
- [llm/mixtral/README.md](llm/mixtral/README.md)
- [llm/mixtral/serve.yaml](llm/mixtral/serve.yaml)
- [llm/vllm/README.md](llm/vllm/README.md)
- [llm/vllm/serve-openai-api-docker.yaml](llm/vllm/serve-openai-api-docker.yaml)
- [llm/vllm/serve-openai-api.yaml](llm/vllm/serve-openai-api.yaml)
- [llm/vllm/serve.yaml](llm/vllm/serve.yaml)
- [llm/vllm/service.yaml](llm/vllm/service.yaml)
- [sky/dashboard/src/components/recipe-hub.jsx](sky/dashboard/src/components/recipe-hub.jsx)
- [sky/dashboard/src/components/shared/FilterSystem.jsx](sky/dashboard/src/components/shared/FilterSystem.jsx)
- [sky/dashboard/src/data/constants/recipeTypes.js](sky/dashboard/src/data/constants/recipeTypes.js)
- [sky/recipes/core.py](sky/recipes/core.py)
- [sky/recipes/db.py](sky/recipes/db.py)
- [sky/recipes/examples/basic_managed_job.yaml](sky/recipes/examples/basic_managed_job.yaml)
- [sky/recipes/examples/basic_volume.yaml](sky/recipes/examples/basic_volume.yaml)
- [sky/recipes/utils.py](sky/recipes/utils.py)
- [sky/utils/plugin_extensions/__init__.py](sky/utils/plugin_extensions/__init__.py)
- [sky/utils/plugin_extensions/node_info_source.py](sky/utils/plugin_extensions/node_info_source.py)
- [sky/utils/plugin_extensions/pod_info_source.py](sky/utils/plugin_extensions/pod_info_source.py)
- [sky/utils/plugin_extensions/recipe_validator.py](sky/utils/plugin_extensions/recipe_validator.py)

</details>



SkyPilot provides a comprehensive library of ready-to-use configurations for Large Language Model (LLM) workloads, located in the `llm/` directory of the repository. These examples cover the full lifecycle of LLMs, from distributed training and fine-tuning to high-performance serving using modern inference frameworks. Additionally, the **Recipe Hub** provides a structured system for discovering, validating, and deploying these configurations as reusable templates.

### Architecture Overview

The LLM ecosystem in SkyPilot bridges high-level model requirements with low-level cloud infrastructure.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["'I want to serve Llama-3 with vLLM'"]
        RH_UI["'Browse Recipe Hub for Mixtral'"]
    end

    subgraph "Code Entity Space (SkyPilot LLM & Recipes)"
        YAML["llm/vllm/serve-openai-api.yaml"]
        CORE["sky/recipes/core.py"]
        DB["Recipe (sky/recipes/db.py)"]
        VAL["RecipeValidator (sky/utils/plugin_extensions/recipe_validator.py)"]
        DASH["recipe-hub.jsx (sky/dashboard/src/components/recipe-hub.jsx)"]
    end

    subgraph "Execution Space (Cloud Infrastructure)"
        SKY_LAUNCH["sky launch"]
        SKY_SERVE["sky serve up"]
        RESOURCES["Resources (accelerators, ports, etc.)"]
    end

    UI --> YAML
    RH_UI --> DASH
    DASH --> DB
    YAML --> SKY_LAUNCH
    YAML --> SKY_SERVE
    DB --> CORE
    CORE --> VAL
    SKY_LAUNCH --> RESOURCES
```
**Sources:** [sky/recipes/core.py:1-20](), [sky/dashboard/src/components/recipe-hub.jsx:61-76](), [llm/vllm/serve-openai-api.yaml:1-10](), [sky/recipes/db.py:167-175]()

---

### LLM Serving and Training Examples

The `llm/` directory contains subdirectories for major frameworks and models. Each example is designed to be cloud-agnostic, using SkyPilot's resource optimizer to find the cheapest available GPUs (e.g., A100, H100, L4) across different providers [llm/mixtral/README.md:18-46]().

#### Supported Frameworks
*   **vLLM:** High-throughput serving using PagedAttention. Includes OpenAI-compatible API server configurations [llm/vllm/serve-openai-api.yaml:24-30]() and Docker-based deployment options [llm/vllm/README.md:36-36]().
*   **SGLang:** Structured Generation Language for fast LLM inference. (Note: Detailed SGLang configurations are found in the `llm/sglang/` directory).
*   **Mixtral (Mistral AI):** Configurations for serving the Mixtral 8x7B sparse mixture of experts model [llm/mixtral/README.md:6-10]().
*   **Llama Family:** Comprehensive support for Llama-2 and Code Llama, including multi-replica serving [llm/codellama/endpoint.yaml:1-15]().

#### Workload Types
1.  **Serving:** Real-time inference with single instances via `sky launch` [llm/vllm/README.md:28-31]() or managed replicas via `sky serve` [llm/vllm/service.yaml:3-7](). Examples include serving with OpenAI-compatible APIs [llm/vllm/serve-openai-api.yaml:27-29]().
2.  **Training/Fine-tuning:** Distributed training using SkyPilot's multi-node orchestration. Configurations typically include environment setup using `conda` [llm/mixtral/serve.yaml:24-29]() and resource requests for high-end accelerators [llm/mixtral/serve.yaml:19-21]().

For details, see [LLM Serving and Training Examples](#10.1).

**Sources:** [llm/vllm/README.md:10-15](), [llm/mixtral/README.md:6-8](), [llm/vllm/serve-openai-api.yaml:1-30](), [llm/codellama/endpoint.yaml:1-15]()

---

### Recipe Hub

The **Recipe Hub** is a centralized system for managing SkyPilot "recipes"—reusable task templates that encapsulate environment setup, resource requirements, and execution logic.

#### Key Components
*   **Recipe Database:** Managed via `sky/recipes/db.py`, it uses a SQLAlchemy-backed database (`RECIPES_TABLE`) to store metadata about available recipes, including content, ownership, and pinning status [sky/recipes/db.py:30-53](). It populates with `DEFAULT_TEMPLATES` for clusters, jobs, and volumes [sky/recipes/db.py:61-82]().
*   **Validation Framework:** The `RecipeValidator` class provides extension points for programmatic verification of YAML configurations before execution [sky/utils/plugin_extensions/recipe_validator.py:1-15]().
*   **Dashboard Integration:** A React-based interface (`recipe-hub.jsx`) provides a visual gallery for users to browse, pin, and launch recipes directly from the SkyPilot UI [sky/dashboard/src/components/recipe-hub.jsx:114-145](). It supports advanced filtering by property (Name, Type, Owner) using `RECIPE_PROPERTY_OPTIONS` [sky/dashboard/src/components/recipe-hub.jsx:79-84]().

```mermaid
sequenceDiagram
    participant User
    participant Dashboard as recipe-hub.jsx
    participant Plugin as PluginProvider.jsx
    participant DB as sky/recipes/db.py

    User->>Dashboard: Browse Recipes
    Dashboard->>Plugin: usePluginRecipeTypes()
    Plugin->>Dashboard: Return [cluster, job, pool, volume]
    Dashboard->>DB: getRecipes()
    DB-->>Dashboard: List of Recipe objects
    User->>Dashboard: Click "Launch"
    Dashboard->>User: Show sky launch/serve command
```
**Sources:** [sky/dashboard/src/components/recipe-hub.jsx:61-77](), [sky/recipes/db.py:121-155](), [sky/utils/plugin_extensions/__init__.py:11-19](), [sky/dashboard/src/data/constants/recipeTypes.js:68-73]()

For details, see [Recipe Hub](#10.2).

**Sources:** [sky/dashboard/src/components/recipe-hub.jsx:1-25](), [sky/recipes/db.py:1-20](), [sky/utils/plugin_extensions/recipe_validator.py:1-10]()

---

