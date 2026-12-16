<!-- source: DeepWiki mcp.deepwiki.com · repo bentoml/OpenLLM · page 3 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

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



The OpenLLM Command Line Interface (CLI) provides the primary way for users to interact with OpenLLM, enabling them to manage models, handle repositories, deploy models locally or to the cloud, and clean up resources. This document covers the available commands, their options, and common usage patterns.

For information about the system architecture, see [System Architecture](#2), and for deployment-specific details, see [Deployment](#4).

## CLI Overview

The OpenLLM CLI is installed along with the OpenLLM package and provides a set of commands organized into logical groups. The command structure is designed to be intuitive and follows consistent patterns.

```mermaid
flowchart TD
    User([User]) --> CLI["openllm"]
    
    CLI --> Hello["hello - Interactive onboarding"]
    CLI --> Serve["serve - Start model server with web UI"]
    CLI --> Run["run - Chat with model in terminal"]
    CLI --> Deploy["deploy - Deploy to BentoCloud"]
    CLI --> ModelCommands["model - Model management"]
    CLI --> RepoCommands["repo - Repository management"]
    CLI --> CleanCommands["clean - Clean resources"]
    
    ModelCommands --> ModelList["model list - List available models"]
    ModelCommands --> ModelGet["model get - Get model information"]
    
    RepoCommands --> RepoList["repo list - List repositories"]
    RepoCommands --> RepoAdd["repo add - Add repository"]
    RepoCommands --> RepoRemove["repo remove - Remove repository"]
    RepoCommands --> RepoUpdate["repo update - Update repositories"]
    RepoCommands --> RepoDefault["repo default - Show default repo"]
    
    CleanCommands --> CleanModelCache["model_cache - Clean model cache"]
    CleanCommands --> CleanVenvs["venvs - Clean virtual environments"]
    CleanCommands --> CleanRepos["repos - Clean repositories"]
    CleanCommands --> CleanConfigs["configs - Reset configurations"]
    CleanCommands --> CleanAll["all - Clean everything"]
```

Sources: [src/openllm/__main__.py:18-372](), [src/openllm/repo.py:16-270](), [src/openllm/model.py:12-180](), [src/openllm/clean.py:9-83]()

## Installation and Basic Usage

OpenLLM CLI is installed with the OpenLLM package via pip:

```bash
pip install openllm
```

You can verify the installation and get started with:

```bash
openllm hello
```

This interactive command helps you explore available models and understand what actions you can perform with them.

Sources: [README.md:21-24]()

## Getting Help

All OpenLLM CLI commands support the `--help` option to display usage information:

```bash
openllm --help         # Overall help
openllm serve --help   # Help for the serve command
```

You can also check the OpenLLM version:

```bash
openllm --version      # or -v
```

Sources: [src/openllm/__main__.py:353-366]()

## Command Execution Flow

When you run a command, OpenLLM follows a systematic flow to resolve the model, set up the environment, and perform the requested action.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "OpenLLM CLI"
    participant ModelMgmt as "Model Management"
    participant RepoMgmt as "Repository Management"
    participant VenvMgmt as "Virtual Environment Management"
    participant Execution as "Execution Engine"

    User->>CLI: openllm [command] [model]
    CLI->>RepoMgmt: Check repositories are updated
    RepoMgmt-->>CLI: Repo status

    CLI->>ModelMgmt: ensure_bento(model)
    ModelMgmt->>RepoMgmt: List repositories
    RepoMgmt-->>ModelMgmt: Repository information
    ModelMgmt->>ModelMgmt: Resolve model
    ModelMgmt-->>CLI: BentoInfo object

    alt serve or run or deploy
        CLI->>VenvMgmt: ensure_venv(bento)
        VenvMgmt->>VenvMgmt: Create/check virtual environment
        VenvMgmt-->>CLI: Virtual environment path

        alt serve command
            CLI->>Execution: local_serve(bento, ...)
        else run command
            CLI->>Execution: local_run(bento, ...)
        else deploy command
            CLI->>Execution: cloud_deploy(bento, ...)
        end
    end

    Execution-->>User: Command output/result
```

Sources: [src/openllm/__main__.py:246-349](), [src/openllm/model.py:80-108](), [src/openllm/venv.py:87-92]()

## Primary Commands

### `openllm hello`

Interactive entry point for new users to get started with OpenLLM. Detects local hardware, displays available models, and guides users through options like running, serving, or deploying models.

```
openllm hello [--repo REPO] [--env ENV...] [--arg ARG...] [--context CONTEXT]
```

Options:
- `--repo`: Optional repository name to filter models
- `--env`: Environment variables to pass to deployment command (can be specified multiple times)
- `--arg`: Bento arguments in the form of key=value pairs (can be specified multiple times)
- `--context`: BentoCloud context name for deployment

Sources: [src/openllm/__main__.py:206-243]()

### `openllm serve`

Starts an OpenAI API-compatible server with a web UI for chatting with a model.

```
openllm serve MODEL [--repo REPO] [--port PORT] [--verbose] [--env ENV...] [--arg ARG...]
```

Options:
- `MODEL`: Required model identifier in format `name:version` or just `name`
- `--repo`: Optional repository name
- `--port`: Port to run the server on (default: 3000)
- `--verbose`: Enable verbose output
- `--env`: Environment variables (can be specified multiple times)
- `--arg`: Bento arguments (can be specified multiple times)

The server provides:
- OpenAI-compatible REST API at `http://localhost:PORT/v1`
- Web chat interface at `http://localhost:PORT/chat`

Sources: [src/openllm/__main__.py:246-268](), [src/openllm/local.py:46-66]()

### `openllm run`

Runs a model for interactive chat directly in the terminal.

```
openllm run [MODEL] [--repo REPO] [--port PORT] [--timeout TIMEOUT] [--verbose] [--env ENV...] [--arg ARG...]
```

Options:
- `MODEL`: Model identifier (optional when used interactively)
- `--repo`: Optional repository name
- `--port`: Port for the background server (default: random port between 30000-40000)
- `--timeout`: Timeout in seconds for model loading (default: 600)
- `--verbose`: Enable verbose output
- `--env`: Environment variables (can be specified multiple times)
- `--arg`: Bento arguments (can be specified multiple times)

Sources: [src/openllm/__main__.py:271-296](), [src/openllm/local.py:147-166]()

### `openllm deploy`

Deploys a model to BentoCloud for production use.

```
openllm deploy [MODEL] [--instance-type INSTANCE_TYPE] [--repo REPO] [--verbose] [--env ENV...] [--context CONTEXT] [--arg ARG...]
```

Options:
- `MODEL`: Model identifier (optional when used interactively)
- `--instance-type`: BentoCloud instance type (auto-selected if not specified)
- `--repo`: Optional repository name
- `--verbose`: Enable verbose output
- `--env`: Environment variables (can be specified multiple times)
- `--context`: BentoCloud context name
- `--arg`: Bento arguments (can be specified multiple times)

Sources: [src/openllm/__main__.py:299-349](), [src/openllm/cloud.py:213-224]()

## Model Management

The `model` command group provides functionality for listing and retrieving information about available models.

### `openllm model list`

Lists all available models from all repositories or a specific repository.

```
openllm model list [--tag TAG] [--repo REPO] [--verbose]
```

Options:
- `--tag`: Filter by tag/name
- `--repo`: Filter by repository
- `--verbose`: Show detailed model information

Example output:
```
model          version         repo     required GPU RAM  platforms
--------------  -------------  -------  ----------------  -----------
deepseek        r1-671b        default  80Gx16            linux
gemma2          2b             default  12G               linux
gemma3          3b             default  12G               linux
jamba1.5        mini-ff0a      default  80Gx2             linux
llama3.1        8b             default  24G               linux
...
```

Sources: [src/openllm/model.py:24-77]()

### `openllm model get`

Retrieves detailed information about a specific model.

```
openllm model get TAG [--repo REPO] [--verbose]
```

Options:
- `TAG`: Model identifier in format `name:version` or just `name`
- `--repo`: Repository name
- `--verbose`: Show detailed model information

Sources: [src/openllm/model.py:16-22]()

## Repository Management

The `repo` command group manages model repositories that contain available models to run with OpenLLM.

```mermaid
flowchart TD
    User([User]) -->|"openllm repo list"| ListRepos[List repositories]
    User -->|"openllm repo add name url"| AddRepo[Add repository]
    User -->|"openllm repo remove name"| RemoveRepo[Remove repository]
    User -->|"openllm repo update"| UpdateRepo[Update repositories]
    User -->|"openllm repo default"| DefaultRepo[Show default repo]

    ListRepos --> RepoConfig["~/.openllm/config.json"]
    AddRepo --> RepoConfig
    RemoveRepo --> RepoConfig
    UpdateRepo -->|Clone/pull repos| RepoStorage["~/.openllm/repos/"]
    DefaultRepo --> RepoConfig
    
    RepoStorage -->|Contains| DefaultRepo["bentoml/openllm-models (default)"]
    RepoStorage -->|Contains| CustomRepo["Custom repositories"]
    
    DefaultRepo -->|Structure| BentoDir["bentoml/bentos/"]
    CustomRepo -->|Structure| BentoDir
    
    BentoDir -->|Contains| Models["LLM Bento packages"]
```

Sources: [src/openllm/repo.py:24-118](), [src/openllm/common.py:16-31]()

### `openllm repo list`

Lists all configured repositories.

```
openllm repo list [--verbose]
```

Sources: [src/openllm/repo.py:24-28](), [src/openllm/repo.py:121-141]()

### `openllm repo add`

Adds a new model repository.

```
openllm repo add NAME REPO_URL
```

Arguments:
- `NAME`: Name to identify the repository
- `REPO_URL`: Git URL of the repository

Sources: [src/openllm/repo.py:82-110]()

### `openllm repo remove`

Removes a repository from the configuration.

```
openllm repo remove NAME
```

Arguments:
- `NAME`: Name of the repository to remove

Sources: [src/openllm/repo.py:31-42]()

### `openllm repo update`

Updates all repositories by pulling the latest changes.

```
openllm repo update
```

This command is automatically run periodically when using OpenLLM to ensure your local cache is up to date.

Sources: [src/openllm/repo.py:45-79](), [src/openllm/repo.py:177-208]()

### `openllm repo default`

Gets the path to the default repository.

```
openllm repo default
```

Sources: [src/openllm/repo.py:113-118]()

## Cleanup Commands

The `clean` command group helps manage disk space used by OpenLLM by cleaning up caches, virtual environments, and repositories.

### `openllm clean model_cache`

Cleans up all cached models from Hugging Face.

```
openllm clean model_cache [--verbose]
```

Sources: [src/openllm/clean.py:31-42]()

### `openllm clean venvs`

Cleans up all virtual environments created by OpenLLM.

```
openllm clean venvs [--verbose]
```

Sources: [src/openllm/clean.py:45-57]()

### `openllm clean repos`

Cleans up all repositories cloned by OpenLLM.

```
openllm clean repos [--verbose]
```

Sources: [src/openllm/clean.py:60-65]()

### `openllm clean configs`

Resets configurations to default.

```
openllm clean configs [--verbose]
```

Sources: [src/openllm/clean.py:68-73]()

### `openllm clean all`

Cleans up everything and brings OpenLLM to a fresh start.

```
openllm clean all [--verbose]
```

Sources: [src/openllm/clean.py:76-83]()

## Environment Variables and Configuration

OpenLLM respects several environment variables that can modify its behavior:

| Environment Variable | Description |
|---------------------|-------------|
| `OPENLLM_HOME` | Base directory for OpenLLM files (default: `~/.openllm`) |
| `HF_TOKEN` | Hugging Face token for accessing gated models |
| `BENTOML_HOME` | Directory for BentoML files |
| `BENTOML_DO_NOT_TRACK` | Disable usage tracking when set to `true` |

OpenLLM stores configuration in `~/.openllm/config.json` including:
- Repository configurations
- Default repository settings

Sources: [src/openllm/common.py:16-31](), [src/openllm/analytic.py:6-6](), [src/openllm/__main__.py:355-356]()

## Advanced Usage

### Command Flow and Implementation Details

The OpenLLM CLI follows a consistent pattern for command execution, especially for the primary commands (`serve`, `run`, `deploy`):

```mermaid
flowchart TD
    subgraph "Command Execution Flow"
        UserInput["User Input: openllm [command] [model]"]
        RepoUpdate["Update repositories if needed"]
        ModelResolve["Resolve model (ensure_bento)"]
        EnvSetup["Set up environment (ensure_venv)"]
        Action["Execute action"]
        Output["Return results to user"]
        
        UserInput --> RepoUpdate
        RepoUpdate --> ModelResolve
        ModelResolve --> EnvSetup
        EnvSetup --> Action
        Action --> Output
    end
    
    subgraph "Model Resolution"
        ModelInput["Model input: name:version"]
        ParseInput["Parse model name and version"]
        CheckRepo["Check repositories"]
        MatchModels["Find matching models"]
        SelectModel["Select best model"]
        
        ModelInput --> ParseInput
        ParseInput --> CheckRepo
        CheckRepo --> MatchModels
        MatchModels --> SelectModel
    end
    
    subgraph "Environment Setup"
        GetSpec["Get requirements from Bento"]
        CreateVenv["Create virtual environment"]
        InstallDeps["Install dependencies"]
        
        GetSpec --> CreateVenv
        CreateVenv --> InstallDeps
    end
    
    ModelResolve --- ModelResolution
    EnvSetup --- EnvironmentSetup
    
    classDef highlight fill:#f9f,stroke:#333,stroke-width:2px;
    class ModelResolve,EnvSetup highlight;
```

Sources: [src/openllm/__main__.py:246-349](), [src/openllm/model.py:80-108](), [src/openllm/venv.py:16-92]()

### Hardware Detection and Model Compatibility

OpenLLM automatically detects available hardware and matches it with model requirements:

```mermaid
flowchart LR
    subgraph "Hardware Detection"
        LocalMachine["get_local_machine_spec()"]
        DetectOS["Detect operating system"]
        DetectAccelerators["Detect GPU accelerators"]
        
        LocalMachine --> DetectOS
        LocalMachine --> DetectAccelerators
    end
    
    subgraph "Model Requirements"
        BentoInfo["BentoInfo"]
        ResourceSpec["Resource requirements"]
        AcceleratorSpec["Accelerator requirements"]
        
        BentoInfo --> ResourceSpec
        ResourceSpec --> AcceleratorSpec
    end
    
    subgraph "Compatibility Check"
        CanRun["can_run(bento, target)"]
        CheckPlatform["Check platform compatibility"]
        CheckAccelerators["Check accelerator compatibility"]
        ScoreCompat["Calculate compatibility score"]
        
        CanRun --> CheckPlatform
        CanRun --> CheckAccelerators
        CheckPlatform --> ScoreCompat
        CheckAccelerators --> ScoreCompat
    end
    
    LocalMachine --> CanRun
    BentoInfo --> CanRun
```

Sources: [src/openllm/accelerator_spec.py:64-113](), [src/openllm/accelerator_spec.py:116-149]()

## Interacting with Deployed Models

After starting a model with `openllm serve` or deploying it with `openllm deploy`, you can interact with it through the OpenAI-compatible API:

```python
from openai import OpenAI

# For local deployment
client = OpenAI(base_url='http://localhost:3000/v1', api_key='na')

# Get available models
models = client.models.list()
print(models)

# Generate a chat completion
response = client.chat.completions.create(
    model="model_name",  # Use the model name from models.list()
    messages=[
        {"role": "user", "content": "Hello, how are you?"}
    ]
)
print(response.choices[0].message.content)
```

You can also interact with the model through the built-in web UI at `http://localhost:3000/chat`.

Sources: [README.md:151-205]()

## Common Issues and Troubleshooting

### 1. Model Not Found

If you encounter "No model found" errors:
- Ensure repositories are updated with `openllm repo update`
- Check your model name and version with `openllm model list`
- Verify you have access to gated models (set `HF_TOKEN`)

### 2. Insufficient Resources

If you see "insufficient resources" messages:
- Check your GPU requirements with `openllm model list`
- Verify available hardware with `openllm hello`
- Consider using a different model version or deploying to BentoCloud

### 3. Environment Issues

If you encounter environment-related errors:
- Try cleaning virtual environments with `openllm clean venvs`
- Ensure all required environment variables are set
- Check for Python version compatibility

Sources: [src/openllm/__main__.py:94-99](), [src/openllm/model.py:97-102]()

---

