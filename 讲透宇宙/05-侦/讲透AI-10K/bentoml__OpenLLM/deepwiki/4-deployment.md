<!-- source: DeepWiki mcp.deepwiki.com · repo bentoml/OpenLLM · page 4 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version-default](.python-version-default)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [src/openllm/__main__.py](src/openllm/__main__.py)
- [src/openllm/accelerator_spec.py](src/openllm/accelerator_spec.py)
- [src/openllm/analytic.py](src/openllm/analytic.py)
- [src/openllm/clean.py](src/openllm/clean.py)
- [src/openllm/cloud.py](src/openllm/cloud.py)
- [src/openllm/common.py](src/openllm/common.py)
- [src/openllm/local.py](src/openllm/local.py)
- [src/openllm/model.py](src/openllm/model.py)
- [src/openllm/repo.py](src/openllm/repo.py)
- [src/openllm/venv.py](src/openllm/venv.py)
- [uv.lock](uv.lock)

</details>



This page provides a technical overview of the deployment options available in OpenLLM, covering both local deployment methods and cloud deployment to BentoCloud. For details about command-line options, see [Command Line Interface](#3), and for model management specifics, see [Model Management](#3.1).

## Deployment Options

OpenLLM offers two primary deployment paths:

1. **Local Deployment**: Run models on your local machine using `openllm serve` or `openllm run`
2. **Cloud Deployment**: Deploy models to BentoCloud using `openllm deploy`

```mermaid
flowchart TD
    User([User]) -->|1. Install| Install["pip install openllm"]
    User -->|2a. Local Deployment| ServeCmd["openllm serve model:version"]
    User -->|2b. Cloud Deployment| DeployCmd["openllm deploy model:version"]
    
    ServeCmd -->|3a. Start Local Server| LocalServer["Local LLM Server"]
    DeployCmd -->|3b. Deploy to Cloud| BentoCloud["BentoCloud"]
    
    subgraph "Local Deployment"
        LocalServer -->|4a. Expose| LocalAPI["OpenAI-compatible API"]
        LocalServer -->|4a. Provide| LocalUI["Chat UI"]
        LocalAPI -->|5a. Connect| ClientTools["Client Applications"]
    end
    
    subgraph "Cloud Deployment"
        BentoCloud -->|4b. Expose| CloudAPI["OpenAI-compatible API"]
        BentoCloud -->|4b. Provide| CloudUI["Chat UI"]
        CloudAPI -->|5b. Connect| CloudClients["Client Applications"]
        BentoCloud -->|4b. Enable| CloudFeatures["Autoscaling & Observability"]
    end
    
    subgraph "Model Management"
        ModelRepo["Model Repository"]
        ModelSelect["openllm model list/get"]
        ModelRepo -->|Provide models| ModelSelect
        ModelSelect -->|Select model| ServeCmd
        ModelSelect -->|Select model| DeployCmd
    end
```

Sources: [src/openllm/__main__.py:206-350](), [README.md:17-26](), [README.md:134-152](), [README.md:253-267]()

## Deployment Components and Architecture

The deployment system in OpenLLM relies on several key components working together to handle both local and cloud deployments.

```mermaid
classDiagram
    class BentoInfo {
        +RepoInfo repo
        +Path path
        +str alias
        +str tag
        +str bentoml_tag
        +dict labels
        +list envs
        +bento_yaml
    }
    
    class DeploymentTarget {
        +list accelerators
        +str source
        +str name
        +str price
        +str platform
        +accelerators_repr()
    }
    
    class VenvSpec {
        +str python_version
        +str requirements_txt
        +EnvVars envs
        +str name_prefix
        +normalized_requirements_txt
    }
    
    class Resource {
        +float memory
        +int cpu
        +int gpu
        +str gpu_type
    }
    
    class Accelerator {
        +str model
        +float memory_size
    }
    
    BentoInfo "1" -- "1" RepoInfo : has
    DeploymentTarget "1" -- "*" Accelerator : contains
    VenvSpec -- BentoInfo : configures for
    Resource -- BentoInfo : specifies for
    DeploymentTarget -- BentoInfo : runs
```

Sources: [src/openllm/common.py:156-225](), [src/openllm/common.py:258-290](), [src/openllm/common.py:293-328](), [src/openllm/accelerator_spec.py:21-32]()

## Local Deployment

### Using `openllm serve`

The `openllm serve` command starts a local server that exposes an OpenAI-compatible API and provides a chat UI at `http://localhost:3000/chat` (or a custom port if specified).

```
openllm serve <model>:<version> [options]
```

Common options:
- `--repo`: Specify a model repository (defaults to the default repository)
- `--port`: Specify the port (default is 3000)
- `--env`: Set environment variables (format: `NAME` or `NAME=value`)
- `--arg`: Pass arguments to the BentoML service (format: `key=value`)

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant ModelMgmt as "ensure_bento()"
    participant VenvMgmt as "ensure_venv()"
    participant LocalServe as "local_serve()"
    participant BentoML as "BentoML Service"
    
    User->>CLI: openllm serve model:version
    CLI->>ModelMgmt: ensure_bento(model, target=local_machine)
    Note over ModelMgmt: Find or download model
    ModelMgmt-->>CLI: BentoInfo object
    CLI->>LocalServe: local_serve(bento, port, envs, args)
    LocalServe->>VenvMgmt: ensure_venv(bento, runtime_envs)
    Note over VenvMgmt: Create and configure virtual environment
    VenvMgmt-->>LocalServe: venv path
    LocalServe->>BentoML: run_command("bentoml serve...")
    BentoML-->>User: Start server with OpenAI API and Chat UI
```

Sources: [src/openllm/__main__.py:246-268](), [src/openllm/local.py:46-66](), [src/openllm/venv.py:87-92]()

### Using `openllm run`

The `openllm run` command starts a chat session directly in the terminal with the specified model, allowing for quick interactions without a web UI.

```
openllm run <model>:<version> [options]
```

Common options:
- `--repo`: Specify a model repository (defaults to the default repository)
- `--port`: Specify the port (default is random between 30000-40000)
- `--timeout`: Specify timeout in seconds (default is 600)
- `--env`: Set environment variables (format: `NAME` or `NAME=value`)
- `--arg`: Pass arguments to the BentoML service (format: `key=value`)

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant ModelMgmt as "ensure_bento()"
    participant VenvMgmt as "ensure_venv()"
    participant LocalRun as "local_run()"
    participant BentoML as "BentoML Service"
    participant OpenAI as "OpenAI Client"
    
    User->>CLI: openllm run model:version
    CLI->>ModelMgmt: ensure_bento(model, target=local_machine)
    ModelMgmt-->>CLI: BentoInfo object
    CLI->>LocalRun: local_run(bento, port, timeout, envs, args)
    LocalRun->>VenvMgmt: ensure_venv(bento, runtime_envs)
    VenvMgmt-->>LocalRun: venv path
    LocalRun->>BentoML: async_run_command("bentoml serve...")
    Note over BentoML: Start server in background
    BentoML-->>LocalRun: Server started
    LocalRun->>OpenAI: Create client(base_url=http://localhost:{port}/v1)
    Note over LocalRun: Wait for server readiness
    LocalRun->>User: Interactive CLI chat session
    User->>LocalRun: Send message
    LocalRun->>OpenAI: Chat completion request
    OpenAI->>BentoML: API call
    BentoML-->>OpenAI: Streaming response
    OpenAI-->>LocalRun: Stream chunks
    LocalRun-->>User: Display response
```

Sources: [src/openllm/__main__.py:271-296](), [src/openllm/local.py:147-166](), [src/openllm/local.py:69-145]()

## Cloud Deployment

### Using `openllm deploy`

The `openllm deploy` command deploys a model to BentoCloud, providing a scalable, production-ready environment with autoscaling, monitoring, and observability.

```
openllm deploy <model>:<version> [options]
```

Common options:
- `--instance-type`: Specify the BentoCloud instance type
- `--repo`: Specify a model repository (defaults to the default repository)
- `--env`: Set environment variables (format: `NAME` or `NAME=value`)
- `--context`: Specify BentoCloud context
- `--arg`: Pass arguments to the BentoML service (format: `key=value`)

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant ModelMgmt as "ensure_bento()"
    participant CloudAuth as "ensure_cloud_context()"
    participant CloudSpec as "get_cloud_machine_spec()"
    participant CloudDeploy as "cloud_deploy()"
    participant BentoCloud as "BentoCloud Service"
    
    User->>CLI: openllm deploy model:version
    CLI->>ModelMgmt: ensure_bento(model)
    ModelMgmt-->>CLI: BentoInfo object
    CLI->>CloudSpec: get_cloud_machine_spec(context)
    CloudSpec->>CloudAuth: ensure_cloud_context()
    Note over CloudAuth: Check login or prompt for authentication
    CloudAuth-->>CloudSpec: Authentication confirmed
    CloudSpec-->>CLI: List of available DeploymentTargets
    CLI->>User: Recommended instance type (or prompt to select)
    User->>CLI: Confirm deployment
    CLI->>CloudDeploy: cloud_deploy(bento, target, envs, context, args)
    CloudDeploy->>BentoCloud: run_command("bentoml deploy...")
    Note over BentoCloud: Package and deploy model
    BentoCloud-->>User: Deployment URL and status
```

Sources: [src/openllm/__main__.py:300-349](), [src/openllm/cloud.py:213-224](), [src/openllm/cloud.py:134-176](), [src/openllm/cloud.py:179-210]()

### Resource Matching and Selection

OpenLLM automatically matches models with appropriate resources based on their requirements.

```mermaid
flowchart TD
    subgraph "Model Resource Requirements"
        ModelReq["BentoInfo resources:
        - GPU Count
        - GPU Type
        - Memory
        - Platform"]
    end
    
    subgraph "Local Resources"
        LocalRes["get_local_machine_spec():
        - Available GPUs
        - GPU Memory
        - Platform"]
    end
    
    subgraph "Cloud Resources"
        CloudRes["get_cloud_machine_spec():
        - Instance Types
        - GPU Types
        - Memory
        - Pricing"]
    end
    
    ModelReq -->|Feed to| CanRun["can_run(bento, target)"]
    LocalRes -->|Local targets| CanRun
    CloudRes -->|Cloud targets| CanRun
    
    CanRun -->|Score > 0| Compatible["Compatible Target"]
    CanRun -->|Score = 0| Incompatible["Incompatible Target"]
    
    Compatible -->|Local| LocalDeploy["Local Deployment"]
    Compatible -->|Cloud| CloudDeploy["Cloud Deployment"]
    Compatible -->|"Sort by score"| Recommendations["Instance Recommendations"]
```

Sources: [src/openllm/accelerator_spec.py:116-149](), [src/openllm/accelerator_spec.py:64-113](), [src/openllm/cloud.py:179-210]()

## Key Components

### BentoInfo

`BentoInfo` represents a packaged LLM model with its metadata:

| Property | Description |
|----------|-------------|
| `repo` | Repository information (RepoInfo object) |
| `path` | Path to the model files |
| `tag` | Identifier in the format `name:version` |
| `bentoml_tag` | BentoML-specific identifier |
| `name` | Model name |
| `version` | Model version |
| `labels` | Model metadata including platform support |
| `envs` | Required environment variables |
| `bento_yaml` | Full model configuration |
| `platforms` | Supported platforms (e.g., linux, windows) |

Sources: [src/openllm/common.py:156-225]()

### DeploymentTarget

`DeploymentTarget` represents a deployment destination with resource information:

| Property | Description |
|----------|-------------|
| `accelerators` | List of available accelerators (GPUs) |
| `source` | Source type (local or cloud) |
| `name` | Instance type name |
| `price` | Hourly price (for cloud targets) |
| `platform` | Operating system platform (linux, windows, macos) |

Sources: [src/openllm/common.py:309-328]()

### Virtual Environment Management

For local deployments, OpenLLM creates and manages virtual environments to ensure models have the correct dependencies:

```mermaid
flowchart TD
    BentoInfo -->|Analyze| VenvSpec["VenvSpec:
    - python_version
    - requirements_txt
    - envs"]
    
    VenvSpec -->|Hash| VenvHash["Unique hash based on 
    requirements and env vars"]
    
    VenvHash -->|Check if exists| VenvCheck{"Venv exists?"}
    
    VenvCheck -->|Yes| ExistingVenv["Use existing venv"]
    VenvCheck -->|No| CreateVenv["Create new venv"]
    
    CreateVenv -->|Install dependencies| InstallDeps["Install with uv:
    1. Create venv
    2. Install BentoML
    3. Install requirements"]
    
    InstallDeps -->|Mark as complete| MarkDone["Create DONE file"]
    
    MarkDone --> ReadyVenv["Ready virtual environment"]
    ExistingVenv --> ReadyVenv
```

Sources: [src/openllm/venv.py:17-85]()

## Deployment Process Flow

The following diagram shows the complete deployment flow from user command to running service:

```mermaid
flowchart TD
    UserCmd["User Command:
    - serve
    - run
    - deploy"]
    
    subgraph "Model Resolution"
        RepoUpdate["repo.cmd_update()
        Update model repositories"]
        EnsureBento["ensure_bento(model, target)
        Find or download the model"]
    end
    
    subgraph "Local Deployment"
        EnsureVenv["ensure_venv(bento, runtime_envs)
        Set up Python environment"]
        LocalServe["local_serve(bento, port, envs, args)
        Start server for web UI and API"]
        LocalRun["local_run(bento, port, timeout, envs, args)
        Run CLI chat interface"]
    end
    
    subgraph "Cloud Deployment"
        EnsureContext["ensure_cloud_context()
        Verify BentoCloud authentication"]
        GetMachineSpec["get_cloud_machine_spec(context)
        Get available instance types"]
        SelectTarget["_select_target(bento, targets)
        Select appropriate instance"]
        CloudDeploy["cloud_deploy(bento, target, envs, context, args)
        Deploy to BentoCloud"]
    end
    
    UserCmd -->|Command parsing| RepoUpdate
    RepoUpdate --> EnsureBento
    
    EnsureBento -->|serve/run| EnsureVenv
    EnsureBento -->|deploy| EnsureContext
    
    EnsureVenv -->|serve| LocalServe
    EnsureVenv -->|run| LocalRun
    
    EnsureContext --> GetMachineSpec
    GetMachineSpec --> SelectTarget
    SelectTarget --> CloudDeploy
```

Sources: [src/openllm/__main__.py:198-349](), [src/openllm/repo.py:45-79](), [src/openllm/model.py:80-108](), [src/openllm/venv.py:87-92](), [src/openllm/local.py:46-66](), [src/openllm/local.py:147-166](), [src/openllm/cloud.py:134-176](), [src/openllm/cloud.py:179-210](), [src/openllm/cloud.py:213-224]()

## Configuration and Environment Variables

OpenLLM manages several types of environment variables that affect deployment:

| Type | Description | Example |
|------|-------------|---------|
| Model-required | Variables required by the model | `HF_TOKEN` for gated models |
| CLI-provided | Variables passed via command line | `--env NAME=value` |
| Runtime-config | Variables from bento.yaml | Model-specific configurations |
| System | Variables for OpenLLM itself | `OPENLLM_HOME`, `BENTOML_HOME` |

For cloud deployments, environment variables are passed to BentoCloud during deployment through the `--env` option.

Sources: [src/openllm/cloud.py:20-122](), [src/openllm/common.py:111-128]()

## Requirements and Limitations

### Local Deployment Requirements

For local deployment, your machine should have:
- Sufficient GPU memory if the model requires GPUs
- Compatible platform (specified in model's `platforms` attribute)
- Access credentials for gated models (e.g., `HF_TOKEN`)

### Cloud Deployment Requirements

For cloud deployment, you need:
- A BentoCloud account and authentication token
- Appropriate instance type selection based on model requirements
- Access credentials for gated models

Sources: [src/openllm/accelerator_spec.py:116-149](), [src/openllm/cloud.py:134-176](), [README.md:253-267]()

---

