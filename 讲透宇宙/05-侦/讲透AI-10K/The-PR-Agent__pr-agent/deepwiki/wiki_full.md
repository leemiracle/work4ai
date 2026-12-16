# Page: PR-Agent Overview

# PR-Agent Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs/core-abilities/index.md](docs/docs/core-abilities/index.md)
- [docs/docs/faq/index.md](docs/docs/faq/index.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/usage-guide/index.md](docs/docs/usage-guide/index.md)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [pr_agent/settings/configuration.toml](pr_agent/settings/configuration.toml)
- [pr_agent/tools/pr_code_suggestions.py](pr_agent/tools/pr_code_suggestions.py)

</details>



PR-Agent is an open-source, AI-powered code review agent designed to help development teams efficiently handle pull requests [README.md:31-32](). It provides automated feedback, code suggestions, and PR management tools directly within the developer's existing workflow, supporting major platforms like GitHub, GitLab, Bitbucket, Azure DevOps, and Gitea [README.md:144-145](), [docs/docs/index.md:23-25]().

The system is designed to be platform-agnostic and highly customizable, allowing teams to use various AI models (OpenAI GPT, Claude, Deepseek, etc.) and deploy via CLI, GitHub Actions, or self-hosted webhook servers [README.md:143-146]().

## Core Value Proposition

*   **Fast & Affordable**: Each tool (like `/review`, `/improve`, `/ask`) typically uses a single LLM call to provide feedback within approximately 30 seconds [README.md:137]().
*   **Handles Any PR Size**: Implements an adaptive and token-aware [PR Compression strategy](https://docs.pr-agent.ai/core-abilities/#pr-compression-strategy) to effectively process both small and large PRs within LLM token limits [README.md:139-140]().
*   **Highly Customizable**: Uses JSON-based prompting and a hierarchical configuration system (via `configuration.toml`) to allow teams to tailor review categories and agent behavior [README.md:141-142]().
*   **Open Source Benefits**: Provides full control over data and infrastructure with no vendor lock-in, supported by a community-driven development model [README.md:148-152]().

## System Entrypoints and Orchestration

The `PRAgent` class serves as the central dispatcher for all user requests [pr_agent/agent/pr_agent.py:50](). It maps incoming commands to specific tool classes using the `command2class` registry [pr_agent/agent/pr_agent.py:24-44]().

### Request Flow: From Trigger to Code Entity
The following diagram bridges the natural language commands received from various interfaces to the underlying Python classes that execute them.

**Diagram: Command Dispatcher Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Command (e.g., 'pr-agent /review')"]
        GHA["GitHub Action Event (opened/synchronize)"]
        Web["Webhook Event (Comment/PR)"]
    end

    subgraph "Code Entity Space: Orchestration"
        CLI_Run["pr_agent.cli:run()"]
        GHA_Run["pr_agent.servers.github_action_runner:run_action()"]
        Agent["pr_agent.agent.pr_agent:PRAgent"]
        CmdMap["command2class (Dict)"]
    end

    subgraph "Code Entity Space: Tools"
        PRR["pr_agent.tools.pr_reviewer:PRReviewer"]
        PRD["pr_agent.tools.pr_description:PRDescription"]
        PRCS["pr_agent.tools.pr_code_suggestions:PRCodeSuggestions"]
        PRQ["pr_agent.tools.pr_questions:PRQuestions"]
    end

    CLI --> CLI_Run
    GHA --> GHA_Run
    Web --> Agent
    CLI_Run --> Agent
    GHA_Run --> PRR
    GHA_Run --> PRD
    GHA_Run --> PRCS
    
    Agent -->|handle_request| CmdMap
    CmdMap -->|"/review"| PRR
    CmdMap -->|"/describe"| PRD
    CmdMap -->|"/improve"| PRCS
    CmdMap -->|"/ask"| PRQ
```
**Sources:** [pr_agent/agent/pr_agent.py:24-44](), [pr_agent/agent/pr_agent.py:50-54](), [README.md:65-81](), [README.md:84-91]()

## Key Tools and Capabilities

PR-Agent exposes several specialized tools that can be triggered via commands:

| Command | Tool Class | Purpose |
| :--- | :--- | :--- |
| `/describe` | `PRDescription` | Generates PR titles, descriptions, and walkthrough tables [pr_agent/agent/pr_agent.py:29-30](), [pr_agent/settings/configuration.toml:102-124]() |
| `/review` | `PRReviewer` | Provides summaries, security checks, ticket compliance, and effort estimates [pr_agent/agent/pr_agent.py:25-28](), [pr_agent/settings/configuration.toml:76-85]() |
| `/improve` | `PRCodeSuggestions` | Suggests specific code changes, supports committable suggestions and self-reflection [pr_agent/agent/pr_agent.py:31-32](), [pr_agent/tools/pr_code_suggestions.py:34-140]() |
| `/ask` | `PRQuestions` | Answers free-text questions about the PR content [pr_agent/agent/pr_agent.py:33-34](), [pr_agent/settings/configuration.toml:128-130]() |
| `/update_changelog` | `PRUpdateChangelog` | Automatically updates the CHANGELOG.md file [pr_agent/agent/pr_agent.py:36]() |

For a deep dive into these tools, see [PR-Agent Tools](#3).

## Subsystem Relationships

The system operates by coordinating between Git Providers (to fetch diffs and post comments), AI Handlers (to interface with LLMs), and the Tool logic.

**Diagram: Subsystem Interaction Map**
```mermaid
graph LR
    subgraph "External Services"
        LLM["LLM Provider (OpenAI/Anthropic/LiteLLM)"]
        GitHost["Git Provider (GitHub/GitLab/etc)"]
    end

    subgraph "PR-Agent Core"
        direction TB
        Handler["pr_agent.algo.ai_handlers.litellm_ai_handler:LiteLLMAIHandler"]
        Provider["pr_agent.git_providers.git_provider:GitProvider"]
        Settings["pr_agent.config_loader:get_settings()"]
    end

    subgraph "Tool Logic"
        Tool["PRCodeSuggestions (example)"]
    end

    Tool -->|1. get_git_provider_with_context| Provider
    Provider -->|API Calls: get_files/get_pr_diff| GitHost
    Tool -->|2. get_settings| Settings
    Tool -->|3. prepare_prediction| Handler
    Handler -->|4. Inference| LLM
    Tool -->|5. publish_comment| Provider
```
**Sources:** [pr_agent/tools/pr_code_suggestions.py:34-45](), [pr_agent/tools/pr_code_suggestions.py:93-120](), [pr_agent/settings/configuration.toml:5-65]()

## Deployment and Configuration

PR-Agent supports multiple deployment modes to fit different team needs:
*   **Local CLI**: Run via `pip install pr-agent` for manual runs [README.md:84-91]().
*   **GitHub Action**: Integrated via a simple workflow file for automated triggers on `pull_request` events [README.md:64-81]().
*   **Webhook Servers**: FastAPI-based servers for real-time response to platform events [README.md:94-96]().

The system uses a hierarchical configuration approach managed via `dynaconf`, allowing overrides through `configuration.toml`, environment variables, and repo-specific `.pr_agent.toml` files [pr_agent/settings/configuration.toml:1-5]().

For details, see:
*   [Getting Started & Installation](#1.1) — Step-by-step guide for installation and first-run verification.
*   [Configuration System](#1.2) — Deep dive into settings precedence and the Dynaconf-based loader.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [docs/docs/installation/azure.md](docs/docs/installation/azure.md)
- [docs/docs/installation/bitbucket.md](docs/docs/installation/bitbucket.md)
- [docs/docs/installation/gitea.md](docs/docs/installation/gitea.md)
- [docs/docs/installation/github.md](docs/docs/installation/github.md)
- [docs/docs/installation/gitlab.md](docs/docs/installation/gitlab.md)
- [docs/docs/installation/index.md](docs/docs/installation/index.md)
- [docs/docs/installation/locally.md](docs/docs/installation/locally.md)
- [docs/docs/installation/pr_agent.md](docs/docs/installation/pr_agent.md)
- [docs/docs/usage-guide/introduction.md](docs/docs/usage-guide/introduction.md)
- [pr_agent/__init__.py](pr_agent/__init__.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides a technical guide for installing and running PR-Agent across different environments. It covers local execution via CLI, integration as a CI/CD Action (GitHub, GitLab, Bitbucket, Azure DevOps), and deployment as a self-hosted webhook server.

## Prerequisites

Before installation, you must acquire the following credentials:
1.  **AI Provider Key**: An API key from a supported LLM provider. While OpenAI (`gpt-4o` or `gpt-4o-mini`) is the default, PR-Agent supports Anthropic (Claude), Google (Gemini), and others via LiteLLM [docs/docs/installation/locally.md:1-3](), [docs/docs/installation/github.md:119-148]().
2.  **Git Provider Token**: A Personal Access Token (PAT) with repository scope for your platform (GitHub, GitLab, Bitbucket, Azure DevOps, or Gitea) [docs/docs/installation/locally.md:4-5]().

Sources: [docs/docs/installation/locally.md:1-5](), [docs/docs/installation/github.md:119-148]()

---

## Local Installation & CLI Usage

Local execution is ideal for debugging or running PR-Agent on demand without server infrastructure.

### 1. Run via Docker (Recommended)
The official Docker image is available at `pragent/pr-agent:latest` [docs/docs/installation/index.md:13]().

```bash
docker run --rm -it \
  -e OPENAI.KEY=<your_openai_key> \
  -e GITHUB.USER_TOKEN=<your_github_token> \
  pragent/pr-agent:latest --pr_url <pr_url> review
```
*   **Implementation**: The `project.scripts` configuration in `pyproject.toml` defines the `pr-agent` command, which maps to `pr_agent.cli:run` [pyproject.toml:49-50]().
*   **Configuration**: Environment variables follow the pattern `SECTION__KEY=VALUE` or `SECTION.KEY=VALUE` to override defaults in `configuration.toml` [docs/docs/installation/locally.md:61-62]().

### 2. Run from Source
1.  Clone the repository and install in editable mode:
    ```bash
    git clone https://github.com/the-pr-agent/pr-agent.git
    cd pr-agent
    pip install -e .
    ```
2.  Configure secrets by creating `pr_agent/settings/.secrets.toml` from the provided template [docs/docs/installation/locally.md:146-152]().
3.  Execute tools using the module syntax:
    ```bash
    python3 -m pr_agent.cli --pr_url <pr_url> review
    ```

### CLI Data Flow
The diagram below illustrates how a CLI command moves from the terminal into the core logic.

**CLI Execution Flow**
```mermaid
graph TD
    subgraph "Terminal / Shell"
        A["python -m pr_agent.cli"] -- "Parse CLI Args" --> B["pr_agent/cli.py"]
    end

    subgraph "Code Entity Space"
        B -- "Calls" --> C["cli.run_command()"]
        C -- "Initializes" --> D["PRAgent Orchestrator"]
        D -- "Dispatches to" --> E["PRReviewer / PRDescription / etc."]
    end

    subgraph "Configuration Space"
        F["get_settings()"] -- "Dynaconf Loader" --> G["pr_agent/settings/.secrets.toml"]
        F -- "Default Config" --> H["pr_agent/settings/configuration.toml"]
        G -.-> C
        H -.-> C
    end
```
Sources: [docs/docs/installation/locally.md:130-165](), [pyproject.toml:49-50](), [docs/docs/installation/locally.md:61-62]()

---

## CI/CD Integration

PR-Agent can be integrated directly into CI pipelines to run automatically on Pull Request events.

### 1. GitHub Action
Add `.github/workflows/pr_agent.yml` to your repository:
```yaml
on:
  pull_request:
    types: [opened, reopened, ready_for_review]
  issue_comment:
jobs:
  pr_agent_job:
    if: ${{ github.event.sender.type != 'Bot' }}
    runs-on: ubuntu-latest
    permissions:
      issues: write
      pull-requests: write
      contents: write
    steps:
      - name: PR Agent action step
        uses: the-pr-agent/pr-agent@main
        env:
          OPENAI_KEY: ${{ secrets.OPENAI_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```
Sources: [docs/docs/installation/github.md:7-30]()

### 2. GitLab Pipeline
Add the following to `.gitlab-ci.yml`:
```yaml
pr_agent_job:
  stage: pr_agent
  image:
    name: pragent/pr-agent:latest
    entrypoint: [""]
  script:
    - export MR_URL="$CI_MERGE_REQUEST_PROJECT_URL/merge_requests/$CI_MERGE_REQUEST_IID"
    - python -m pr_agent.cli --pr_url="$MR_URL" review
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
```
Sources: [docs/docs/installation/gitlab.md:5-30]()

---

## Webhook Server Deployment

For real-time interaction (responding to comments like `/ask`), you can host a webhook server.

### Supported Server Entrypoints
The codebase provides specialized webhook handlers for different platforms:
*   **GitHub App**: Uses `pr_agent/servers/github_app.py`.
*   **GitLab**: Uses `pr_agent/servers/gitlab_webhook.py` [docs/docs/installation/gitlab.md:78]().
*   **Azure DevOps**: Uses `pr_agent/servers/azuredevops_server_webhook.py` [docs/docs/installation/azure.md:105-116]().
*   **Bitbucket Server**: Uses `bitbucket_server_webhook` target in Docker [docs/docs/installation/bitbucket.md:67-72]().

### Deployment Architecture
The following diagram bridges the webhook HTTP entrypoints to the internal GitProvider classes.

**Webhook Server Architecture**
```mermaid
graph LR
    subgraph "Git Platform Events"
        GH["GitHub Webhook"] -- "POST /webhook" --> S_GH["github_app:app"]
        GL["GitLab Webhook"] -- "POST /webhook" --> S_GL["gitlab_webhook:app"]
        AZ["Azure Webhook"] -- "POST /webhook" --> S_AZ["azuredevops_server_webhook:app"]
    end

    subgraph "Server Layer (FastAPI)"
        S_GH -- "Validate Signature" --> P["PRAgent Orchestrator"]
        S_GL -- "Check Shared Secret" --> P
        S_AZ -- "Basic Auth" --> P
    end

    subgraph "Provider Logic (Code Entity Space)"
        P -- "Instantiates" --> GP["GitProvider Interface"]
        GP -- "Implementation" --> G_PROV["GithubProvider"]
        GP -- "Implementation" --> L_PROV["GitLabProvider"]
        GP -- "Implementation" --> A_PROV["AzureDevopsProvider"]
    end
```
Sources: [docs/docs/installation/gitlab.md:48-94](), [docs/docs/installation/azure.md:105-116](), [docs/docs/installation/bitbucket.md:67-72]()

---

## Verification and First Run

To verify your installation, trigger a manual review on an open PR/MR.

### Verification via CLI
```bash
# Verify environment variables are loaded correctly
python3 -m pr_agent.cli --pr_url <pr_url> review
```

### Troubleshooting
*   **Token Scopes**: Ensure your Git PAT has sufficient permissions (e.g., `repo` for GitHub, `api` for GitLab) [docs/docs/installation/locally.md:4-5](), [docs/docs/installation/gitlab.md:52]().
*   **Model Access**: If you receive a `Connection error` or `APIError`, verify your LLM key has access to the model specified in `config.model` [docs/docs/installation/locally.md:82-92]().
*   **SSL Verification**: For on-premise GitLab or Gitea, you may need to set `gitlab__SSL_VERIFY=false` or provide a path to a CA bundle via `gitlab__SSL_VERIFY` [docs/docs/installation/gitlab.md:44-47]().

Sources: [docs/docs/installation/locally.md:82-92](), [docs/docs/installation/gitlab.md:44-47]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pr_agent.toml](.pr_agent.toml)
- [docs/docs/usage-guide/automations_and_usage.md](docs/docs/usage-guide/automations_and_usage.md)
- [docs/docs/usage-guide/configuration_options.md](docs/docs/usage-guide/configuration_options.md)
- [pr_agent/algo/file_filter.py](pr_agent/algo/file_filter.py)
- [pr_agent/config_loader.py](pr_agent/config_loader.py)
- [pr_agent/secret_providers/aws_secrets_manager_provider.py](pr_agent/secret_providers/aws_secrets_manager_provider.py)
- [pr_agent/secret_providers/google_cloud_storage_secret_provider.py](pr_agent/secret_providers/google_cloud_storage_secret_provider.py)
- [pr_agent/secret_providers/secret_provider.py](pr_agent/secret_providers/secret_provider.py)
- [pr_agent/settings/configuration.toml](pr_agent/settings/configuration.toml)
- [pr_agent/settings/generated_code_ignore.toml](pr_agent/settings/generated_code_ignore.toml)
- [pr_agent/settings/ignore.toml](pr_agent/settings/ignore.toml)
- [pr_agent/tools/pr_code_suggestions.py](pr_agent/tools/pr_code_suggestions.py)
- [tests/unittest/test_aws_secrets_manager_provider.py](tests/unittest/test_aws_secrets_manager_provider.py)
- [tests/unittest/test_config_loader_secrets.py](tests/unittest/test_config_loader_secrets.py)
- [tests/unittest/test_file_filter.py](tests/unittest/test_file_filter.py)
- [tests/unittest/test_secret_provider_factory.py](tests/unittest/test_secret_provider_factory.py)

</details>



The PR-Agent configuration system is a hierarchical, multi-layered architecture powered by [Dynaconf](https://www.dynaconf.com/). It allows for fine-grained control over AI behavior, git provider settings, and tool-specific parameters. The system supports merging configurations from local files, environment variables, and remote secret managers while maintaining a strict precedence chain.

## Configuration Hierarchy & Precedence

PR-Agent evaluates settings from multiple sources. When a key exists in multiple layers, the higher-precedence source overrides the lower ones.

### Precedence Chain (Lowest to Highest)
1.  **Base Defaults**: `pr_agent/settings/configuration.toml` and associated tool-specific TOML files like `pr_reviewer_prompts.toml` and `ignore.toml` [pr_agent/config_loader.py:20-42]().
2.  **Global Org Settings**: A `.pr_agent.toml` file located in a dedicated `pr-agent-settings` repository within the organization [docs/docs/usage-guide/configuration_options.md:59-64]().
3.  **Local Repo Settings**: A `.pr_agent.toml` file in the root of the target repository [docs/docs/usage-guide/configuration_options.md:41-45]().
4.  **Wiki Settings**: A `.pr_agent.toml` page in the GitHub/GitLab/Bitbucket project wiki [docs/docs/usage-guide/configuration_options.md:21-26]().
5.  **Environment Variables**: Overrides handled by the `dynaconf.loaders.env_loader`. Dynaconf automatically maps environment variables to settings [pr_agent/config_loader.py:13-13]().
6.  **CLI/Comment Overrides**: Arguments passed via `--config_path=value` in comments (e.g., `/review --pr_reviewer.extra_instructions="..."`) or via CLI arguments [docs/docs/usage-guide/automations_and_usage.md:16-20](), [docs/docs/usage-guide/automations_and_usage.md:69-76]().

### Configuration Flow Diagram
This diagram illustrates how the `get_settings()` function resolves the final configuration state from various inputs.

**Configuration Resolution Pipeline**
```mermaid
graph TD
    subgraph "Base_Layer_(Static)"
        A["configuration.toml"] --> D["global_settings_Object"]
        B["pr_reviewer_prompts.toml"] --> D
        C["...other_settings/*.toml"] --> D
    end

    subgraph "Dynamic_Overrides"
        E["Environment_Variables"] -- "env_loader" --> D
        F["pyproject.toml"] -- "load_file(env='tool.pr-agent')" --> D
        G[".pr_agent.toml_(Repo/Wiki/Global)"] -- "Remote_Provider_Fetch" --> D
    end

    subgraph "Secret_Management"
        H["AWS_Secrets_Manager"] -- "apply_secrets_to_config" --> D
        I["Google_Cloud_Storage"] -- "SecretProvider" --> D
    end

    D --> J["get_settings()"]
    J --> K["PR-Agent_Tools"]

    style D stroke-width:4px
```
Sources: [pr_agent/config_loader.py:12-44](), [pr_agent/config_loader.py:89-91](), [docs/docs/usage-guide/configuration_options.md:8-9]()

## Core Components

### Dynaconf Loader
The system is initialized in `pr_agent/config_loader.py`. It uses a custom loader `pr_agent.custom_merge_loader` to ensure that when sections (like `[pr_reviewer]`) are merged, only overlapping fields are overwritten rather than replacing the entire section [pr_agent/config_loader.py:12-16]().

Key function: `get_settings()` [pr_agent/config_loader.py:47-60]() returns the current configuration. In a web server context, it attempts to retrieve settings from `starlette_context` to ensure thread-safety for request-specific overrides.

### Secret Management
PR-Agent supports secure retrieval of sensitive keys (like `OPENAI_KEY`) via `SecretProvider` implementations:
- **AWS Secrets Manager**: `AWSSecretsManagerProvider` fetches secrets using `boto3`. It can retrieve individual secrets or all secrets in a JSON-encoded string [pr_agent/secret_providers/aws_secrets_manager_provider.py:10-47]().
- **Google Cloud Storage**: `GoogleCloudStorageSecretProvider` retrieves JSON-encoded secrets from a bucket using a service account [pr_agent/secret_providers/google_cloud_storage_secret_provider.py:9-18]().

The function `apply_secrets_to_config` maps these secrets into the Dynaconf object using dot-notation. For example, a secret named `openai.key` is converted to uppercase and set as `OPENAI.KEY` in the configuration object [pr_agent/config_loader.py:125-150]().

### Configuration vs. Code Entities
The following diagram maps configuration keys found in `configuration.toml` to the Python classes and logic that consume them.

**Config-to-Code Mapping**
```mermaid
graph LR
    subgraph "configuration.toml"
        C1["[config]_model"]
        C2["[config]_ignore_language_framework"]
        C3["[pr_code_suggestions]_num_code_suggestions_per_chunk"]
        C4["[config]_secret_provider"]
    end

    subgraph "Code_Entity_Space"
        E1["LiteLLMAIHandler"]
        E2["filter_ignored()"]
        E3["PRCodeSuggestions"]
        E4["get_secret_provider()"]
    end

    C1 -.-> E1
    C2 -.-> E2
    C3 -.-> E3
    C4 -.-> E4

    E1 -- "Uses" --> H1["pr_agent/algo/ai_handlers/litellm_ai_handler.py"]
    E2 -- "Uses" --> H2["pr_agent/algo/file_filter.py"]
    E3 -- "Uses" --> H3["pr_agent/tools/pr_code_suggestions.py"]
    E4 -- "Uses" --> H4["pr_agent/secret_providers/__init__.py"]
```
Sources: [pr_agent/settings/configuration.toml:7-55](), [pr_agent/tools/pr_code_suggestions.py:43-43](), [pr_agent/algo/file_filter.py:23-28](), [pr_agent/config_loader.py:100-103]()

## Key Configuration Sections

### 1. Global Config (`[config]`)
Controls the core execution environment.
- `model`: Primary LLM used for AI tasks [pr_agent/settings/configuration.toml:7]().
- `git_provider`: Target platform (`github`, `gitlab`, `bitbucket`, `azure`, etc.) [pr_agent/settings/configuration.toml:12]().
- `ignore_language_framework`: List of frameworks (e.g., `protobuf`, `go_gen`) whose generated files should be excluded [pr_agent/settings/configuration.toml:57]().

### 2. Ignore Logic
PR-Agent uses `pr_agent/algo/file_filter.py` to prune files from the AI context. It combines:
- Regex patterns from `settings/ignore.toml` [pr_agent/algo/file_filter.py:15-17]().
- Glob patterns translated to regex [pr_agent/algo/file_filter.py:18-21]().
- Language-specific patterns for generated code defined in `settings/generated_code_ignore.toml` [pr_agent/algo/file_filter.py:23-31]().

### 3. Tool-Specific Settings
Each tool has a dedicated section (e.g., `[pr_reviewer]`, `[pr_description]`, `[pr_code_suggestions]`).
- **Example**: `PRCodeSuggestions` reads `pr_code_suggestions.num_code_suggestions_per_chunk` and `pr_code_suggestions.extra_instructions` during initialization [pr_agent/tools/pr_code_suggestions.py:43-69]().

## Implementation Details

### Dynamic Loading of Repository Root
For local CLI usage, the system detects the repository root by searching parent directories for a `.git` folder [pr_agent/config_loader.py:64-75](). It then attempts to load configuration from a `pyproject.toml` file if it exists at that root, specifically under the `tool.pr-agent` key [pr_agent/config_loader.py:78-91]().

### Token Management
Configuration defines limits to manage LLM context:
- `max_model_tokens`: Global limit for tokens used by any model [pr_agent/settings/configuration.toml:33]().
- `patch_extra_lines_before/after`: Controls the number of context lines included around diff hunks [pr_agent/settings/configuration.toml:40-41]().
- `allow_dynamic_context`: Enables searching for function/class boundaries to provide better context [pr_agent/settings/configuration.toml:38]().

Sources:
- Hierarchy & Precedence: [pr_agent/config_loader.py:12-44](), [docs/docs/usage-guide/configuration_options.md:1-9](), [docs/docs/usage-guide/automations_and_usage.md:16-20]()
- Secret Management: [pr_agent/config_loader.py:94-150](), [pr_agent/secret_providers/aws_secrets_manager_provider.py:10-47]()
- File Filtering: [pr_agent/algo/file_filter.py:8-40]()
- Tool Configuration: [pr_agent/tools/pr_code_suggestions.py:34-88](), [pr_agent/settings/configuration.toml:76-155]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/usage-guide/changing_a_model.md](docs/docs/usage-guide/changing_a_model.md)
- [pr_agent/agent/pr_agent.py](pr_agent/agent/pr_agent.py)
- [pr_agent/algo/__init__.py](pr_agent/algo/__init__.py)
- [pr_agent/algo/ai_handlers/litellm_ai_handler.py](pr_agent/algo/ai_handlers/litellm_ai_handler.py)
- [pr_agent/algo/git_patch_processing.py](pr_agent/algo/git_patch_processing.py)
- [pr_agent/algo/pr_processing.py](pr_agent/algo/pr_processing.py)
- [pr_agent/cli.py](pr_agent/cli.py)
- [pr_agent/servers/github_action_runner.py](pr_agent/servers/github_action_runner.py)
- [pr_agent/servers/github_polling.py](pr_agent/servers/github_polling.py)
- [pr_agent/servers/help.py](pr_agent/servers/help.py)
- [pr_agent/settings/.secrets_template.toml](pr_agent/settings/.secrets_template.toml)
- [tests/unittest/test_extend_patch.py](tests/unittest/test_extend_patch.py)
- [tests/unittest/test_get_max_tokens.py](tests/unittest/test_get_max_tokens.py)
- [tests/unittest/test_litellm_api_key_guard.py](tests/unittest/test_litellm_api_key_guard.py)
- [tests/unittest/test_litellm_reasoning_effort.py](tests/unittest/test_litellm_reasoning_effort.py)

</details>



PR-Agent is designed as a modular, command-driven system that bridges the gap between raw Git data and Large Language Models (LLMs). The architecture follows a pipeline where a request is received, dispatched to a specific tool, processed through a diff-compression engine, and finally handled by an AI abstraction layer.

## System Overview

The following diagram illustrates the high-level flow from a user request to the AI response, mapping system components to their respective code entities.

### Request Flow & Entity Mapping
```mermaid
graph TD
    subgraph "Entrypoints [Natural Language Space]"
        CLI["cli.py"]
        GA["github_action_runner.py"]
        Poll["github_polling.py"]
    end

    subgraph "Orchestration [Code Entity Space]"
        Agent["PRAgent class<br/>(pr_agent/agent/pr_agent.py)"]
        Dispatcher["command2class mapping"]
    end

    subgraph "Logic Layers"
        Tools["PR Tools<br/>(pr_agent/tools/*)"]
        DiffPipe["get_pr_diff<br/>(pr_agent/algo/pr_processing.py)"]
        AIHandler["LiteLLMAIHandler<br/>(pr_agent/algo/ai_handlers/litellm_ai_handler.py)"]
    end

    CLI --> Agent
    GA --> Agent
    Poll --> Agent
    Agent --> Dispatcher
    Dispatcher --> Tools
    Tools --> DiffPipe
    Tools --> AIHandler
    AIHandler --> LLM["External LLM (OpenAI, Anthropic, etc.)"]
```
**Sources:** [pr_agent/agent/pr_agent.py:24-50](), [pr_agent/cli.py:69-105](), [pr_agent/servers/github_action_runner.py:33-140](), [pr_agent/algo/pr_processing.py:38-43]()

---

## Major Subsystems

### 1. Agent Orchestrator & Entrypoints
The `PRAgent` class serves as the central dispatcher. It receives a PR URL and a command string, validates the arguments using `CliArgs`, and maps the command to the appropriate tool class using the `command2class` dictionary [pr_agent/agent/pr_agent.py:24-44]().

*   **Entrypoints:** PR-Agent can be invoked via CLI [pr_agent/cli.py](), as a GitHub Action [pr_agent/servers/github_action_runner.py](), or through a polling daemon [pr_agent/servers/github_polling.py]().
*   **Localization:** The orchestrator automatically injects language-specific instructions into the prompts based on the `response_language` setting [pr_agent/agent/pr_agent.py:79-99]().

For details, see [PRAgent Orchestrator & Entrypoints](#2.1).

### 2. Diff Processing Pipeline
Before sending code to an LLM, PR-Agent must transform raw Git diffs into a structured, token-efficient format. This layer, primarily located in `pr_agent/algo/pr_processing.py` and `pr_agent/algo/git_patch_processing.py`, handles:
*   **PR Compression:** `pr_generate_compressed_diff` implements strategies to fit large PRs into LLM context windows [pr_agent/algo/pr_processing.py:81-82]().
*   **Hunk Formatting:** `extend_patch` and `decouple_and_convert_to_hunks_with_lines_numbers` convert standard diffs into the custom format used by the tools [pr_agent/algo/git_patch_processing.py:16-17]().
*   **Token Budgeting:** `get_max_tokens` and `clip_tokens` are used to manage the `MAX_TOKENS` registry for various models [pr_agent/algo/pr_processing.py:15](), [pr_agent/algo/__init__.py:1-130]().

For details, see [Diff Processing Pipeline](#2.2).

### 3. AI Handler Layer
The system interacts with AI providers through an abstraction layer defined by `BaseAiHandler` [pr_agent/agent/pr_agent.py:4](). The primary implementation is `LiteLLMAIHandler`, which leverages the LiteLLM library to support dozens of providers (OpenAI, Anthropic, Cohere, etc.) with a unified interface [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30](). It manages model-specific quirks like `STREAMING_REQUIRED_MODELS` and `SUPPORT_REASONING_EFFORT_MODELS` [pr_agent/algo/ai_handlers/litellm_ai_handler.py:13-17]().

For details, see [AI Handler Layer](#2.3).

### 4. Utility & Parsing Layer
A collection of algorithmic utilities in `pr_agent/algo/utils.py` handles the "messy" parts of AI interaction:
*   **Parsing:** Fallback strategies for handling LLM output errors in YAML or JSON.
*   **Markdown:** Formatting tool outputs for Git provider comments.
*   **Token Management:** `get_max_tokens` resolves the context window for the active model [pr_agent/algo/utils.py:15]().

For details, see [Utility & Parsing Layer](#2.4).

---

## Core Component Interaction

The diagram below shows how a specific tool (e.g., `PRReviewer`) coordinates between the Git Provider and the AI Handler.

### Tool Execution Sequence
```mermaid
sequenceDiagram
    participant E as Entrypoint (CLI/Action)
    participant A as PRAgent
    participant T as Tool (e.g., PRReviewer)
    participant G as GitProvider
    participant AI as LiteLLMAIHandler

    E->>A: handle_request(url, "review")
    A->>T: run()
    T->>G: get_diff_files()
    G-->>T: List[FilePatchInfo]
    T->>T: get_pr_diff() (Compression & Formatting)
    T->>AI: chat_completion(prompt)
    AI-->>T: AI Response (YAML/JSON)
    T->>T: parse_and_format()
    T->>G: publish_comment()
```
**Sources:** [pr_agent/agent/pr_agent.py:106-119](), [pr_agent/algo/pr_processing.py:54](), [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30]()

### File-Level Architecture Map

| Layer | Key Files / Classes | Responsibility |
| :--- | :--- | :--- |
| **Orchestration** | `PRAgent` [pr_agent/agent/pr_agent.py:50]() | Dispatching, settings overrides, localization. |
| **Entrypoints** | `cli.py`, `github_action_runner.py` | Environment setup, input parsing. |
| **Tools** | `PRReviewer`, `PRDescription`, `PRCodeSuggestions` | Tool-specific logic and prompt construction. |
| **AI Abstraction** | `LiteLLMAIHandler` [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30]() | Provider communication, retries, token limits. |
| **Diff Logic** | `pr_processing.py` [pr_agent/algo/pr_processing.py]() | Diff retrieval, compression, and hunk extension. |
| **Git Interface** | `GitProvider` [pr_agent/algo/pr_processing.py:17]() | Abstracting GitHub, GitLab, Bitbucket, etc. |

**Sources:** [pr_agent/agent/pr_agent.py:11-22](), [pr_agent/cli.py:5-8](), [pr_agent/servers/github_action_runner.py:6-14]()

---

# Page: PRAgent Orchestrator & Entrypoints

# PRAgent Orchestrator & Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/agent/pr_agent.py](pr_agent/agent/pr_agent.py)
- [pr_agent/algo/cli_args.py](pr_agent/algo/cli_args.py)
- [pr_agent/cli.py](pr_agent/cli.py)
- [pr_agent/cli_pip.py](pr_agent/cli_pip.py)
- [pr_agent/servers/github_action_runner.py](pr_agent/servers/github_action_runner.py)
- [pr_agent/servers/github_polling.py](pr_agent/servers/github_polling.py)
- [pr_agent/servers/help.py](pr_agent/servers/help.py)

</details>



The **PRAgent** orchestrator is the central command dispatcher for the PR-Agent system. It bridges the gap between external entrypoints (CLI, GitHub Actions, Webhooks, and Polling) and the specific tool implementations. This page covers the lifecycle of a request from the moment it is received at an entrypoint to the execution of a specific tool.

## PRAgent Orchestrator

The `PRAgent` class is responsible for parsing user requests, validating arguments, applying repository-specific configurations, and dispatching the command to the appropriate tool class [pr_agent/agent/pr_agent.py:50-51]().

### Command Dispatching
The system uses a `command2class` mapping to associate natural language commands (e.g., `/review`, `/improve`) with their corresponding implementation classes [pr_agent/agent/pr_agent.py:24-44]().

| Command | Tool Class | Purpose |
| :--- | :--- | :--- |
| `review`, `review_pr`, `answer` | `PRReviewer` | Generates PR summaries and suggestions [pr_agent/agent/pr_agent.py:25-28]() |
| `describe`, `describe_pr` | `PRDescription` | Updates PR title and description [pr_agent/agent/pr_agent.py:29-30]() |
| `improve`, `improve_code` | `PRCodeSuggestions` | Provides committable code suggestions [pr_agent/agent/pr_agent.py:31-32]() |
| `ask`, `ask_question` | `PRQuestions` | Answers free-text questions about the PR [pr_agent/agent/pr_agent.py:33-34]() |
| `ask_line` | `PR_LineQuestions` | Handles questions on specific lines of code [pr_agent/agent/pr_agent.py:35]() |
| `update_changelog` | `PRUpdateChangelog` | Updates the changelog based on PR contents [pr_agent/agent/pr_agent.py:36]() |
| `generate_labels` | `PRGenerateLabels` | Automatically labels PRs based on content [pr_agent/agent/pr_agent.py:42]() |
| `config`, `settings` | `PRConfig` | Displays or modifies tool configurations [pr_agent/agent/pr_agent.py:37-38]() |

### Request Lifecycle
When `handle_request` is called, the following sequence occurs:
1.  **Repo Settings Application**: The orchestrator calls `apply_repo_settings(pr_url)` to load any `.pr_agent.toml` files found in the target repository [pr_agent/agent/pr_agent.py:56]().
2.  **Command Parsing**: If the request is a string, it is tokenized using `shlex` to handle quoted arguments correctly (e.g., `/ask "how does this work?"`) [pr_agent/agent/pr_agent.py:61-63]().
3.  **Argument Validation**: The `CliArgs.validate_user_args` method checks for forbidden arguments (like secrets or internal tokens) passed via CLI to prevent security bypasses [pr_agent/agent/pr_agent.py:68-73]().
4.  **Settings Override**: CLI arguments are merged into the global settings object via `update_settings_from_args` [pr_agent/agent/pr_agent.py:76]().
5.  **Localization**: If `response_language` is set (e.g., to 'fr' or 'zh'), the orchestrator injects strict locale instructions into the `extra_instructions` field of the relevant tool configuration [pr_agent/agent/pr_agent.py:79-98]().
6.  **Tool Execution**: The orchestrator instantiates the mapped class and calls its `run()` method [pr_agent/agent/pr_agent.py:109-116]().

### Orchestration Data Flow
The following diagram illustrates how the `PRAgent` class maps incoming requests to internal code entities.

**Diagram: Request to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User Command: /improve --extended"]
    end

    subgraph "Code Entity Space: PRAgent Orchestrator"
        PRA["PRAgent Class [pr_agent/agent/pr_agent.py]"]
        C2C["command2class Mapping [pr_agent/agent/pr_agent.py:24]"]
        VAL["CliArgs.validate_user_args [pr_agent/algo/cli_args.py]"]
        SET["update_settings_from_args [pr_agent/algo/utils.py]"]
    end

    subgraph "Tool Entities"
        PRCS["PRCodeSuggestions Class [pr_agent/tools/pr_code_suggestions.py]"]
        PRR["PRReviewer Class [pr_agent/tools/pr_reviewer.py]"]
    end

    UserCmd --> PRA
    PRA --> VAL
    VAL --> SET
    SET --> C2C
    C2C -- "lookup 'improve'" --> PRCS
    PRA -- "await .run()" --> PRCS
```
**Sources:** [pr_agent/agent/pr_agent.py:50-127](), [pr_agent/algo/cli_args.py:4-32](), [pr_agent/algo/utils.py:7-7]()

---

## CLI Entrypoint

The `pr_agent/cli.py` file provides the command-line interface for running the agent locally. It uses `argparse` to handle parameters like `--pr_url` and positional commands [pr_agent/cli.py:14-57]().

- **Initialization**: Sets the `CONFIG.CLI_MODE` flag to `True` [pr_agent/cli.py:78]().
- **Execution**: Wraps the `PRAgent().handle_request` call in an `asyncio` loop [pr_agent/cli.py:80-99]().
- **Callback Handling**: If LiteLLM callbacks are enabled, it waits for pending background tasks (like analytics or logging) to complete before exiting [pr_agent/cli.py:86-96]().

**Sources:** [pr_agent/cli.py:1-106]()

---

## GitHub Action Runner

The `github_action_runner.py` is the entrypoint for the GitHub Action deployment. It handles the specific environment variables and event payloads provided by GitHub's runner.

### Automatic Actions
When a PR is opened or updated, the runner can automatically trigger multiple tools based on configuration [pr_agent/servers/github_action_runner.py:108-142]():
- `PRDescription` (triggered by `auto_describe`) [pr_agent/servers/github_action_runner.py:137]()
- `PRReviewer` (triggered by `auto_review`) [pr_agent/servers/github_action_runner.py:139]()
- `PRCodeSuggestions` (triggered by `auto_improve`) [pr_agent/servers/github_action_runner.py:141]()

### Comment Handling
The runner also listens for `issue_comment` and `pull_request_review_comment` events. If a comment contains a command (e.g., `@CodiumAI-Agent /review`), it extracts the command and passes it to `PRAgent` [pr_agent/servers/github_action_runner.py:144-160]().

**Sources:** [pr_agent/servers/github_action_runner.py:33-160]()

---

## GitHub Polling Daemon

For environments where webhooks cannot be received (e.g., behind a firewall), the `github_polling.py` daemon provides an alternative.

### Polling Logic
- **Notification Fetching**: It continuously polls the GitHub Notifications API [pr_agent/servers/github_polling.py:17-145]().
- **Mention Detection**: It filters for notifications where the bot is mentioned (`reason == 'mention'`) on a `PullRequest` [pr_agent/servers/github_polling.py:78-79]().
- **Deduplication**: It maintains a `handled_ids` set to ensure the same comment isn't processed multiple times [pr_agent/servers/github_polling.py:91-95]().
- **State Management**: It uses the `since` parameter in the API call to only fetch notifications since the last check [pr_agent/servers/github_polling.py:150-151]().

**Diagram: Polling Daemon Data Flow**
```mermaid
graph TD
    subgraph "GitHub API"
        NOTIF["/notifications"]
        COMM["/comments"]
    end

    subgraph "Polling Entity: github_polling.py"
        LOOP["polling_loop() [pr_agent/servers/github_polling.py:145]"]
        VALID["is_valid_notification() [pr_agent/servers/github_polling.py:76]"]
        PROC["process_comment() [pr_agent/servers/github_polling.py:62]"]
    end

    subgraph "Core Orchestrator"
        PRA["PRAgent.handle_request() [pr_agent/agent/pr_agent.py:121]"]
    end

    LOOP -- "GET" --> NOTIF
    NOTIF -- "Payload" --> VALID
    VALID -- "Verify @mention" --> COMM
    COMM -- "Comment Body" --> PROC
    PROC -- "Dispatch" --> PRA
```
**Sources:** [pr_agent/servers/github_polling.py:62-155]()

---

## Argument Validation & Localization

### CliArgs Validation
To prevent users from overriding sensitive system settings via CLI commands in public PR comments, `CliArgs` contains a base64-encoded list of forbidden keys (e.g., `openai.key`, `webhook_secret`, `bearer_token`) [pr_agent/algo/cli_args.py:13-17](). The validator checks if any incoming argument starts with `--` and matches a forbidden key [pr_agent/algo/cli_args.py:25-32]().

### Localization Logic
The orchestrator ensures that the AI responds in the requested `response_language`. It iterates through the settings for core tools and appends a mandatory locale instruction to the `extra_instructions` field [pr_agent/agent/pr_agent.py:82-97](). This logic is also replicated in the `github_action_runner` to ensure consistent behavior across entrypoints [pr_agent/servers/github_action_runner.py:86-108]().

**Sources:** [pr_agent/algo/cli_args.py:4-36](), [pr_agent/agent/pr_agent.py:79-99](), [pr_agent/servers/github_action_runner.py:86-108]()

---

# Page: Diff Processing Pipeline

# Diff Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/algo/git_patch_processing.py](pr_agent/algo/git_patch_processing.py)
- [pr_agent/algo/language_handler.py](pr_agent/algo/language_handler.py)
- [pr_agent/algo/pr_processing.py](pr_agent/algo/pr_processing.py)
- [pr_agent/algo/token_handler.py](pr_agent/algo/token_handler.py)
- [pr_agent/settings/language_extensions.toml](pr_agent/settings/language_extensions.toml)
- [tests/unittest/test_extend_patch.py](tests/unittest/test_extend_patch.py)

</details>



The Diff Processing Pipeline is a critical subsystem responsible for transforming raw Git diffs into structured, token-optimized, and context-rich prompts suitable for Large Language Models (LLMs). It handles the complexities of Git patch formats, line number resolution, token budgeting, and content compression.

## Pipeline Overview

The pipeline operates in a series of stages, moving from raw data retrieval to a final "LLM-ready" string.

1.  **Diff Retrieval**: Fetching raw file patches from the `GitProvider` via `get_diff_files()` [pr_agent/algo/pr_processing.py:54-54]().
2.  **Language Prioritization**: Sorting files based on the repository's primary languages using `sort_files_by_main_languages()` to ensure the most relevant code is processed first [pr_agent/algo/pr_processing.py:60-60]().
3.  **Patch Extension**: Adding surrounding context lines to hunks to provide the LLM with better structural awareness via `extend_patch()` [pr_agent/algo/git_patch_processing.py:16-17]().
4.  **Token Budgeting**: Calculating the total tokens and determining if the PR fits within the model's `MAX_TOKENS` using the `TokenHandler` [pr_agent/algo/pr_processing.py:73-73]().
5.  **Compression & Pruning**: If over budget, the pipeline prunes deletion-only hunks and converts overflow files into simple lists via `pr_generate_compressed_diff()` [pr_agent/algo/pr_processing.py:81-82]().
6.  **Formatting**: Converting patches into a custom format including `__old hunk__` and `__new hunk__` markers for clarity [pr_agent/algo/git_patch_processing.py:465-465]().

### Data Flow and Entity Mapping

The following diagram bridges the **Natural Language Space** (LLM Prompts) to the **Code Entity Space** (Internal Classes/Functions).

**Entity Mapping: Raw Diff to LLM Prompt**
```mermaid
graph TD
    subgraph "Code Entity Space"
        GP["GitProvider.get_diff_files()"]
        FPI["FilePatchInfo (dataclass)"]
        LH["sort_files_by_main_languages()"]
        EP["extend_patch()"]
        TH["TokenHandler.count_tokens()"]
        CD["pr_generate_compressed_diff()"]
    end

    subgraph "Natural Language Space"
        PH["Hunk Headers (@@ -L,l +L,l @@)"]
        NH["__new hunk__ / __old hunk__"]
        AL["Additional modified files list"]
        DF["Deleted files list"]
    end

    GP -->|"returns List[FilePatchInfo]"| FPI
    FPI --> LH
    LH --> EP
    EP --> TH
    TH -->|"If Over Budget"| CD
    CD --> NH
    CD --> AL
    CD --> DF
```
Sources: [pr_agent/algo/pr_processing.py:38-82](), [pr_agent/algo/git_patch_processing.py:6-6](), [pr_agent/algo/language_handler.py:37-37]()

---

## Patch Extension & Context

To help the LLM understand the context of a change, PR-Agent extends the standard Git diff by pulling additional lines from the source files.

### Extension Logic
The function `extend_patch` [pr_agent/algo/git_patch_processing.py:16-17]() takes the `original_file_str` and the `patch_str`. It attempts to add a configurable number of lines before and after each hunk [pr_agent/algo/pr_processing.py:48-49]().

*   **Static Context**: Uses `patch_extra_lines_before` and `patch_extra_lines_after` (capped at 10 via `MAX_EXTRA_LINES`) [pr_agent/algo/pr_processing.py:28-35]().
*   **Dynamic Context**: If `allow_dynamic_context` is enabled, `process_patch_lines` attempts to expand the context specifically to include class or function headers that might be outside the standard hunk range [pr_agent/algo/git_patch_processing.py:61-63](). It uses `max_extra_lines_before_dynamic_context` to search for these structural headers [pr_agent/algo/git_patch_processing.py:63-63]().

### Extension Flow
```mermaid
flowchart TD
    Start["extend_patch()"] --> CheckSkip{"should_skip_patch(filename)?"}
    CheckSkip -- "Yes" --> ReturnOriginal["Return original patch"]
    CheckSkip -- "No" --> Process["process_patch_lines()"]
    Process --> Header{"Find '@@' header via RE_HUNK_HEADER"}
    Header --> Calc["Calculate new start/size"]
    Calc --> Dynamic{"allow_dynamic_context?"}
    Dynamic -- "Yes" --> SearchHeader["Search for section header in file_original_lines"]
    SearchHeader --> Merge["Merge extra lines into hunk"]
    Dynamic -- "No" --> Merge
    Merge --> Return["Return Extended Patch String"]
```
Sources: [pr_agent/algo/git_patch_processing.py:12-130](), [pr_agent/algo/pr_processing.py:31-35]()

---

## Token Management & Compression

PR-Agent uses a "soft" and "hard" threshold strategy to manage LLM context limits.

| Threshold | Value | Purpose |
| :--- | :--- | :--- |
| `OUTPUT_BUFFER_TOKENS_SOFT_THRESHOLD` | 1500 | Trigger compression if (Diff + Prompts) > (Max - 1500) [pr_agent/algo/pr_processing.py:26-26](). |
| `OUTPUT_BUFFER_TOKENS_HARD_THRESHOLD` | 1000 | Absolute buffer for LLM response generation [pr_agent/algo/pr_processing.py:27-27](). |

### Compression Strategies
When a PR is too large, `pr_generate_compressed_diff` is invoked [pr_agent/algo/pr_processing.py:81-82](). It applies the following logic:
1.  **Prune Deletions**: Deletion-only hunks can be handled or removed to save space via `handle_patch_deletions` [pr_agent/algo/pr_processing.py:10-10]().
2.  **File Ranking**: Files are processed in order of language priority determined by `sort_files_by_main_languages` [pr_agent/algo/pr_processing.py:60-60]().
3.  **Overflow Conversion**: Files that cannot fit as full patches are converted into simple filename lists:
    *   `Additional modified files` (`MORE_MODIFIED_FILES_`) [pr_agent/algo/pr_processing.py:22-22]()
    *   `Additional added files` (`ADDED_FILES_`) [pr_agent/algo/pr_processing.py:24-24]()
    *   `Deleted files` (`DELETED_FILES_`) [pr_agent/algo/pr_processing.py:20-20]()

### Multi-Patch Splitting
For extremely large PRs, if `large_pr_handling` is enabled, `get_pr_diff` returns an empty string if multiple patches are detected, signaling the orchestrator to use `get_pr_diff_multiple_patchs` to process the PR in batches [pr_agent/algo/pr_processing.py:84-86](), [pr_agent/algo/pr_processing.py:145-146]().

---

## Custom Hunk Formatting

To maximize LLM reasoning accuracy, PR-Agent transforms standard Git diffs into a custom format.

### The `__new hunk__` / `__old hunk__` Format
Instead of standard `+` and `-` prefixes, the pipeline can decouple hunks into separate blocks. This is handled by `decouple_and_convert_to_hunks_with_lines_numbers` [pr_agent/algo/git_patch_processing.py:465-465]().

**Standard Diff:**
```diff
@@ -10,3 +10,3 @@
 line 1
-old_code()
+new_code()
 line 3
```

**PR-Agent Format:**
```text
__old hunk__
10: line 1
11: old_code()
12: line 3

__new hunk__
10: line 1
11: new_code()
12: line 3
```
This format helps the LLM avoid "hallucinating" line numbers by explicitly providing them for every line in the context [pr_agent/algo/git_patch_processing.py:516-523]().

Sources: [pr_agent/algo/git_patch_processing.py:465-530](), [pr_agent/algo/pr_processing.py:40-40]()

---

## Key Implementation Details

### Token Counting
The `TokenHandler` [pr_agent/algo/token_handler.py:42-42]() uses `tiktoken` (via `TokenEncoder`) for OpenAI models [pr_agent/algo/token_handler.py:146-147]() and a specialized `_calc_claude_tokens` for Anthropic models [pr_agent/algo/token_handler.py:99-125](). It uses a `TokenEncoder` singleton with a thread lock to cache the encoder instance [pr_agent/algo/token_handler.py:22-39]().

### Language Handling
The pipeline uses `sort_files_by_main_languages` to prioritize code over documentation or configuration [pr_agent/algo/language_handler.py:37-37](). It filters out "bad extensions" (binaries, images, etc.) using `filter_bad_extensions` [pr_agent/algo/language_handler.py:7-12]() and detects auto-generated files like `package-lock.json` or `.min.js` in `is_valid_file` [pr_agent/algo/language_handler.py:23-32]().

Sources: [pr_agent/algo/token_handler.py:22-171](), [pr_agent/algo/language_handler.py:7-83](), [pr_agent/settings/language_extensions.toml:1-63]()

---

# Page: AI Handler Layer

# AI Handler Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/usage-guide/changing_a_model.md](docs/docs/usage-guide/changing_a_model.md)
- [pr_agent/algo/__init__.py](pr_agent/algo/__init__.py)
- [pr_agent/algo/ai_handlers/base_ai_handler.py](pr_agent/algo/ai_handlers/base_ai_handler.py)
- [pr_agent/algo/ai_handlers/langchain_ai_handler.py](pr_agent/algo/ai_handlers/langchain_ai_handler.py)
- [pr_agent/algo/ai_handlers/litellm_ai_handler.py](pr_agent/algo/ai_handlers/litellm_ai_handler.py)
- [pr_agent/algo/ai_handlers/litellm_helpers.py](pr_agent/algo/ai_handlers/litellm_helpers.py)
- [pr_agent/algo/ai_handlers/openai_ai_handler.py](pr_agent/algo/ai_handlers/openai_ai_handler.py)
- [pr_agent/settings/.secrets_template.toml](pr_agent/settings/.secrets_template.toml)
- [tests/unittest/test_get_max_tokens.py](tests/unittest/test_get_max_tokens.py)
- [tests/unittest/test_litellm_api_key_guard.py](tests/unittest/test_litellm_api_key_guard.py)
- [tests/unittest/test_litellm_reasoning_effort.py](tests/unittest/test_litellm_reasoning_effort.py)

</details>



The AI Handler Layer provides a unified interface for interacting with various Large Language Models (LLMs). It abstracts the complexities of different provider APIs (OpenAI, Anthropic, Vertex AI, etc.) behind a common asynchronous completion interface, enabling the rest of the PR-Agent tools to remain model-agnostic.

## Base AI Handler Interface

All AI interactions are governed by the `BaseAiHandler` abstract base class. This ensures that any implementation provides a consistent set of properties and methods required by the orchestrator and tools.

- **Class**: `BaseAiHandler` [pr_agent/algo/ai_handlers/base_ai_handler.py:4-29]()
- **Key Method**: `chat_completion(model, system, user, temperature, img_path)` [pr_agent/algo/ai_handlers/base_ai_handler.py:18-28]()
- **Key Property**: `deployment_id` [pr_agent/algo/ai_handlers/base_ai_handler.py:13-16]()

## LiteLLM AI Handler

The primary implementation is `LiteLLMAIHandler`, which leverages the [LiteLLM](https://github.com/BerriAI/litellm) library. This handler supports over 100+ model providers by translating the OpenAI-style completion format to the specific requirements of other providers.

### Multi-Provider Support
The handler initializes credentials and API bases for numerous providers during instantiation [pr_agent/algo/ai_handlers/litellm_ai_handler.py:37-140]():
- **Direct Providers**: OpenAI, Anthropic, Cohere, Groq, Replicate, xAI, HuggingFace, DeepSeek.
- **Cloud/Enterprise**: Azure OpenAI (including Azure AD/Entra ID support [pr_agent/algo/ai_handlers/litellm_helpers.py:62-80]()), Google Vertex AI, Amazon Bedrock.
- **AWS Integration**: Supports ambient credentials via IMDS/Task-role/IRSA [pr_agent/algo/ai_handlers/litellm_ai_handler.py:58-96]().
- **Local/Open Source**: Ollama, VLLM.
- **Aggregators**: OpenRouter, DeepInfra.

### Model Registry and Token Management
PR-Agent maintains a comprehensive registry of model context windows in `MAX_TOKENS`. This registry is used by the `get_max_tokens` utility to calculate prompt budgets and compression ratios [pr_agent/algo/__init__.py:1-131]().

| Model Category | Max Tokens (Default) | Source |
| :--- | :--- | :--- |
| GPT-4o / GPT-4 Turbo | 128,000 | [pr_agent/algo/__init__.py:14-18]() |
| GPT-5 (o1/o3 family) | 200,000 - 204,800 | [pr_agent/algo/__init__.py:33-61]() |
| Gemini 1.5 Pro | 1,048,576 | [pr_agent/algo/__init__.py:93]() |
| Claude 3.5 Sonnet | 100,000 - 200,000 | [pr_agent/algo/__init__.py:87-88]() |
| DeepSeek Chat | 128,000 | [pr_agent/algo/__init__.py:69]() |

Users can override these values using `config.custom_model_max_tokens` or cap them globally via `config.max_model_tokens` [tests/unittest/test_get_max_tokens.py:78-91]().

Sources: `pr_agent/algo/ai_handlers/litellm_ai_handler.py`, `pr_agent/algo/__init__.py`, `tests/unittest/test_get_max_tokens.py`, `pr_agent/algo/ai_handlers/litellm_helpers.py`

## Reasoning and Extended Thinking

PR-Agent supports advanced configuration for reasoning models (like OpenAI o1/o3 and DeepSeek Reasoner).

### Reasoning Effort
For models supporting the `reasoning_effort` parameter (e.g., GPT-5/o1/o3), the handler maps configuration settings to API parameters [pr_agent/algo/ai_handlers/litellm_ai_handler.py:341-365]().
- **Supported Values**: `low`, `medium`, `high` [pr_agent/algo/utils.py:22]().
- **Logic**: If `config.reasoning_effort` is set, the handler injects it into the `acompletion` call and adds it to `allowed_openai_params` to ensure LiteLLM passes it to the provider [tests/unittest/test_litellm_reasoning_effort.py:81-84]().

### Extended Thinking
For Anthropic Claude models, PR-Agent supports "Extended Thinking" by configuring a `thinking` budget in the extra body of the request [pr_agent/algo/ai_handlers/litellm_ai_handler.py:367-384](). This is triggered when the model is in `CLAUDE_EXTENDED_THINKING_MODELS` and `config.enable_extended_thinking` is enabled.

Sources: `pr_agent/algo/ai_handlers/litellm_ai_handler.py`, `pr_agent/algo/utils.py`, `tests/unittest/test_litellm_reasoning_effort.py`

## Execution Flow: Chat Completion

The following diagram illustrates the data flow from a Tool request through the `LiteLLMAIHandler` to the LLM provider.

### AI Request Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tool (e.g. PRReviewer)"] -- "system & user prompts" --> B["LiteLLMAIHandler.chat_completion"]
    end

    subgraph "Code Entity Space"
        B -- "1. _process_litellm_extra_body()" --> C["kwargs"]
        B -- "2. reasoning_effort check" --> C
        B -- "3. API Key Guard (DUMMY_LITELLM_API_KEY)" --> C
        C -- "4. acompletion()" --> D["LiteLLM Library"]
        D -- "5. Provider API Call" --> E["LLM Provider"]
        E -- "Streaming/JSON Chunk" --> D
        D -- "response object" --> F["_handle_streaming_response()"]
        F -- "full text" --> G["Tool Parser"]
    end
    
    style B stroke-width:2px
    style D stroke-width:2px
```
Sources: `pr_agent/algo/ai_handlers/litellm_ai_handler.py`, `pr_agent/algo/ai_handlers/litellm_helpers.py`, `tests/unittest/test_litellm_api_key_guard.py`

## Reliability Features

### Retry Logic
The handler implements robust retry mechanisms using the `tenacity` library to handle transient API failures.
- **Model Retries**: By default, it attempts 2 retries (`MODEL_RETRIES = 2`) [pr_agent/algo/ai_handlers/litellm_ai_handler.py:26]().
- **Exception Handling**: It retries on `openai.APIError` but specifically avoids retrying on `openai.RateLimitError` to prevent further throttling [pr_agent/algo/ai_handlers/litellm_ai_handler.py:284-287]().

### Streaming Response Handling
For models requiring streaming (defined in `STREAMING_REQUIRED_MODELS`) or when enabled by configuration, `_handle_streaming_response` asynchronously iterates over response chunks to reconstruct the final message and capture the `finish_reason` [pr_agent/algo/ai_handlers/litellm_helpers.py:9-42]().

### API Key Guard
To prevent configuration errors where a placeholder key might be sent to non-OpenAI providers, the handler includes a guard that ensures `DUMMY_LITELLM_API_KEY` is never forwarded in the `api_key` kwarg during `acompletion` [pr_agent/algo/ai_handlers/litellm_ai_handler.py:317-320](). This allows LiteLLM to use provider-specific keys (like `anthropic_key`) correctly [tests/unittest/test_litellm_api_key_guard.py:134-173]().

### Extra Body and Parameters
The handler allows passing custom parameters to the underlying provider via `LITELLM.EXTRA_BODY` (e.g., for OpenAI Flex Processing) [docs/docs/usage-guide/changing_a_model.md:38-45](). These are validated against allowed keys like `processing_mode` and `service_tier` before being merged into the request [pr_agent/algo/ai_handlers/litellm_helpers.py:83-112]().

## System Components Mapping

The following diagram maps high-level AI concepts to their specific code implementations.

### AI Layer Component Map
```mermaid
graph LR
    subgraph "Configuration Entities"
        S1["configuration.toml"]
        S2[".secrets.toml"]
    end

    subgraph "Logic Entities"
        H1["LiteLLMAIHandler"]
        H2["LangChainOpenAIHandler"]
        H3["OpenAIHandler"]
        U1["get_max_tokens()"]
    end

    subgraph "External Entities"
        L1["LiteLLM Library"]
        A1["LLM Providers (OpenAI, Anthropic, Bedrock, etc.)"]
    end

    S1 -- "config.model" --> H1
    S2 -- "openai.key / anthropic.key" --> H1
    H1 -- "MAX_TOKENS registry" --> U1
    H1 -- "acompletion" --> L1
    L1 --> A1
```
Sources: `pr_agent/algo/ai_handlers/litellm_ai_handler.py`, `pr_agent/algo/ai_handlers/langchain_ai_handler.py`, `pr_agent/algo/ai_handlers/openai_ai_handler.py`, `pr_agent/algo/__init__.py`

---

# Page: Utility & Parsing Layer

# Utility & Parsing Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/algo/types.py](pr_agent/algo/types.py)
- [pr_agent/algo/utils.py](pr_agent/algo/utils.py)
- [pr_agent/git_providers/utils.py](pr_agent/git_providers/utils.py)
- [pr_agent/log/__init__.py](pr_agent/log/__init__.py)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml)
- [pr_agent/settings/pr_reviewer_prompts.toml](pr_agent/settings/pr_reviewer_prompts.toml)
- [pr_agent/tools/pr_config.py](pr_agent/tools/pr_config.py)
- [pr_agent/tools/pr_reviewer.py](pr_agent/tools/pr_reviewer.py)
- [tests/unittest/test_convert_to_markdown.py](tests/unittest/test_convert_to_markdown.py)
- [tests/unittest/test_load_yaml.py](tests/unittest/test_load_yaml.py)
- [tests/unittest/test_try_fix_yaml.py](tests/unittest/test_try_fix_yaml.py)

</details>



The Utility & Parsing Layer provides the foundational algorithmic support for PR-Agent. It handles the transformation of structured data into human-readable Markdown, manages robust parsing of LLM outputs (YAML/JSON) with automated fix strategies, performs token-aware text clipping, and manages configuration resolution for repository-specific settings.

## Structured Data to Markdown

The primary mechanism for generating user-facing reports is `convert_to_markdown_v2`. This function transforms dictionary-based AI responses into formatted Markdown tables or headers, specifically tailored for Git provider interfaces.

### Key Logic and Features
- **Emoji Mapping**: Maps internal keys (e.g., `security_concerns`, `estimated_effort_to_review_[1-5]`) to visual indicators (e.g., 🔒, ⏱️) [pr_agent/algo/utils.py:141-156]().
- **Effort Estimation**: Converts numeric review effort [1-5] into a visual progress bar using "🔵" and "⚪" symbols [pr_agent/algo/utils.py:189-191]().
- **GitHub Flavored Markdown (GFM)**: Supports a `gfm_supported` flag to toggle between HTML `<table>` layouts and standard Markdown headers [pr_agent/algo/utils.py:169-170]().
- **Header Emphasis**: The `emphasize_header` function wraps specific segments of text in `<strong>` tags or Markdown bolding, often used for "Key Issues" [pr_agent/algo/utils.py:88-110]().
- **Link Resolution**: Integrates with `git_provider` to generate deep links to specific file lines for "Key Issues" or "Code Suggestions" [pr_agent/algo/utils.py:131-132]().

**Markdown Generation Data Flow**
Title: Markdown Generation Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM YAML Response"] --> B["Dict Object"]
    end

    subgraph "Code Entity Space"
        B --> C["convert_to_markdown_v2"]
        D["GitProvider.get_line_link()"] --> C
        E["PRReviewHeader (Enum)"] --> C
        C --> F["Final Markdown String"]
    end
```
Sources: [pr_agent/algo/utils.py:128-164](), [pr_agent/algo/utils.py:61-64](), [pr_agent/algo/utils.py:88-110]()

## Robust YAML & JSON Parsing

LLMs occasionally produce malformed YAML or wrap it in conversational text. The parsing utilities provide a multi-stage fallback strategy to ensure data extraction.

### Fallback Strategies
1. **`load_yaml`**: Attempts standard `yaml.safe_load`. If it fails, it calls `try_fix_yaml` [pr_agent/algo/utils.py:534-540]().
2. **`try_fix_yaml`**:
   - **Snippet Extraction**: Uses regex to find content between triple backticks (e.g., ` ```yaml ... ``` `) [pr_agent/algo/utils.py:465-470]().
   - **Block Scalar Fixes**: Automatically adds `|-` to keys like `relevant_line:` or `relevant_file:` if they contain multi-line code without proper YAML scalar markers [pr_agent/algo/utils.py:475-485]().
   - **Indentation Repair**: Handles inconsistent indentation in block scalars often generated by LLMs by adjusting space counts to satisfy the YAML parser [tests/unittest/test_try_fix_yaml.py:160-198]().
   - **Key-based Extraction**: If the YAML is buried in text, it attempts to slice the string between a known `first_key` (e.g., `code_suggestions`) and `last_key` [pr_agent/algo/utils.py:455-460]().

Sources: [pr_agent/algo/utils.py:452-544](), [tests/unittest/test_try_fix_yaml.py:160-198]()

## Repository Settings Application

The utility layer manages the dynamic application of repository-specific configurations found in `.pr_agent.toml` files within the target repo.

### `apply_repo_settings`
This function allows a repository to override global PR-Agent settings for a specific PR context.
- **Dynamic Loading**: Uses `Dynaconf` with a `custom_merge_loader` to merge repository-level settings into the global `get_settings()` object [pr_agent/git_providers/utils.py:41-47]().
- **Security**: Disables `load_dotenv` and environment variable overrides within the repository-provided file to prevent injection attacks [pr_agent/git_providers/utils.py:48-52]().
- **Error Handling**: If the repository configuration is invalid, `handle_configurations_errors` publishes a persistent comment to the PR notifying the user of the syntax error [pr_agent/git_providers/utils.py:93-118]().

Sources: [pr_agent/git_providers/utils.py:14-80](), [pr_agent/git_providers/utils.py:93-121]()

## Token Management & Clipping

To stay within LLM context windows, the layer provides utilities for precise token-based text truncation.

### `clip_tokens`
This function truncates text based on a specific token limit rather than character count.
- **Implementation**: It uses the `TokenEncoder` to calculate the current token count [pr_agent/algo/utils.py:560-565]().
- **Truncation Logic**: If text exceeds `max_tokens`, it calculates a ratio, truncates the string, and appends `\n...(truncated)` [pr_agent/algo/utils.py:575-585]().
- **Cleanup**: The `delete_last_line` parameter ensures the clipped output doesn't end with a partial line of code [pr_agent/algo/utils.py:557]().

Sources: [pr_agent/algo/utils.py:554-588](), [pr_agent/algo/token_handler.py:5-28]()

## Line Number & Hunk Resolution

The utility layer includes logic for interpreting and extending Git patches to provide context to the LLM.

- **`extract_hunk_lines_from_patch`**: Parses standard unified diff format to resolve which specific lines in a file were modified [pr_agent/algo/git_patch_processing.py:12-13]().
- **`Range` Class**: A Pydantic model used to represent code spans with `line_start`, `line_end`, and optional column offsets [pr_agent/algo/utils.py:42-46]().
- **Model Type Selection**: `get_model` resolves whether to use the regular, `model_weak`, or `model_reasoning` based on the requested `ModelType` and current configuration [pr_agent/algo/utils.py:34-40]().

**Configuration and Model Resolution**
Title: Configuration and Model Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["ModelType (Enum)"] --> C
        B["get_settings()"] --> C
    end

    subgraph "Code Entity Space"
        C["get_model()"] --> D["LLM Endpoint"]
        E["apply_repo_settings()"] --> B
        F["PRConfig._prepare_pr_configs()"] --> G["Markdown Config Summary"]
    end
```
Sources: [pr_agent/algo/utils.py:34-40](), [pr_agent/algo/utils.py:49-53](), [pr_agent/git_providers/utils.py:14-16](), [pr_agent/tools/pr_config.py:32-46]()

---

# Page: PR-Agent Tools

# PR-Agent Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/overview/data_privacy.md](docs/docs/overview/data_privacy.md)
- [docs/docs/tools/describe.md](docs/docs/tools/describe.md)
- [docs/docs/tools/help.md](docs/docs/tools/help.md)
- [docs/docs/tools/improve.md](docs/docs/tools/improve.md)
- [docs/docs/tools/index.md](docs/docs/tools/index.md)
- [docs/docs/tools/review.md](docs/docs/tools/review.md)
- [docs/docs/usage-guide/mail_notifications.md](docs/docs/usage-guide/mail_notifications.md)
- [pr_agent/agent/pr_agent.py](pr_agent/agent/pr_agent.py)
- [pr_agent/cli.py](pr_agent/cli.py)
- [pr_agent/servers/github_action_runner.py](pr_agent/servers/github_action_runner.py)
- [pr_agent/servers/github_polling.py](pr_agent/servers/github_polling.py)
- [pr_agent/servers/help.py](pr_agent/servers/help.py)

</details>



This page provides a high-level overview of the suite of tools available in PR-Agent. Each tool is designed to automate a specific part of the Pull Request lifecycle, from initial description and labeling to deep code review and interactive questioning.

PR-Agent tools follow common architectural patterns, including the use of `TokenHandler` for context management, `retry_with_fallback_models` for LLM resilience, and Jinja2-based prompt templates for flexible communication with AI models.

### Tool Orchestration and Commands

The `PRAgent` class acts as the central dispatcher, mapping user commands to specific tool classes via the `command2class` dictionary.

| Command | Tool Class | Primary Function |
| :--- | :--- | :--- |
| `/describe` | `PRDescription` | Generates PR title, summary, walkthrough, and labels. |
| `/review` | `PRReviewer` | Provides feedback on issues, security, and effort. |
| `/improve` | `PRCodeSuggestions` | Proposes specific code changes and refactors. |
| `/ask` | `PRQuestions` | Answers free-text questions about the PR content. |
| `/ask_line` | `PR_LineQuestions` | Answers questions about specific code lines. |
| `/add_docs` | `PRAddDocs` | Generates docstrings for new components. |
| `/generate_labels` | `PRGenerateLabels` | Assigns custom or generic labels based on diff analysis. |
| `/update_changelog` | `PRUpdateChangelog` | Updates `CHANGELOG.md` with PR changes. |
| `/similar_issue` | `PRSimilarIssue` | Finds related issues in the repository. |

**Sources:**
- [pr_agent/agent/pr_agent.py:24-44]()
- [pr_agent/servers/help.py:3-14]()
- [docs/docs/tools/index.md:5-16]()

---

### Command Dispatch Mapping

The following diagram bridges the Natural Language commands (invoked by users in PR comments or CLI) to the internal Python classes and the prompt configuration files that govern their behavior.

**Command to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Commands)"
        C1["/describe"]
        C2["/review"]
        C3["/improve"]
        C4["/ask"]
        C5["/add_docs"]
    end

    subgraph "Code Entity Space (pr_agent/tools/)"
        T1["PRDescription"]
        T2["PRReviewer"]
        T3["PRCodeSuggestions"]
        T4["PRQuestions"]
        T5["PRAddDocs"]
    end

    subgraph "Prompt Configuration (pr_agent/settings/)"
        P1["pr_description_prompts.toml"]
        P2["pr_reviewer_prompts.toml"]
        P3["code_suggestions_prompts.toml"]
        P4["pr_questions_prompts.toml"]
        P5["pr_add_docs.toml"]
    end

    C1 --> T1
    C2 --> T2
    C3 --> T3
    C4 --> T4
    C5 --> T5

    T1 -.-> P1
    T2 -.-> P2
    T3 -.-> P3
    T4 -.-> P4
    T5 -.-> P5
```
**Sources:**
- [pr_agent/agent/pr_agent.py:24-44]()
- [pr_agent/servers/help.py:4-11]()

---

### Core Tool Groups

#### [Review Tool (/review)](#3.1)
The `PRReviewer` tool performs a multi-faceted analysis of the PR. It identifies potential bugs, security vulnerabilities, and provides an estimate of the "Review Effort" (e.g., `review effort [x/5]`). It supports incremental reviews and can be configured to require specific sub-sections like `require_tests_review` or `require_security_review`.
*For details, see [Review Tool (/review)](#3.1).*

#### [Code Suggestions Tool (/improve)](#3.2)
`PRCodeSuggestions` focuses on actionable improvements. It supports two main presentation modes: a **Table** (default, reduced noise) and **Inline Committable** comments. It can be extended with `extra_instructions` or repository-specific `best_practices.md` files to tailor suggestions to project standards.
*For details, see [Code Suggestions Tool (/improve)](#3.2).*

#### [Describe Tool (/describe) & Label Generation](#3.3)
`PRDescription` automates PR documentation. It generates structured content including a summary, walkthrough table, and optional Mermaid sequence diagrams. It uses a marker-based system (e.g., `pr_agent:walkthrough`) to allow users to define exactly where AI content should be injected while preserving manual descriptions.
*For details, see [Describe Tool (/describe) & Label Generation](#3.3).*

#### [Ask, Add Docs, Update Changelog & Other Tools](#3.4)
This group includes interactive and utility tools. `/ask` allows developers to query the AI about specific logic. `/add_docs` identifies components missing documentation and generates docstrings. `/update_changelog` automates the maintenance of the project's `CHANGELOG.md` file based on the PR diff.
*For details, see [Ask, Add Docs, Update Changelog & Other Tools](#3.4).*

#### [Ticket Context & Compliance](#3.5)
PR-Agent integrates with ticketing systems like Jira and GitHub Issues. When `require_ticket_analysis_review` is enabled, the agent fetches ticket details to verify if the PR changes actually fulfill the stated requirements, providing a compliance classification.
*For details, see [Ticket Context & Compliance](#3.5).*

---

### Common Patterns and Infrastructure

Tools are built upon a shared foundation to ensure consistency and efficiency:

1.  **Token Management**: Tools use token thresholds and compression strategies to ensure large diffs fit within LLM limits.
2.  **Configuration Overrides**: Every tool supports runtime configuration via CLI flags or comment arguments (e.g., `/improve --pr_code_suggestions.commitable_code_suggestions=true`).
3.  **Language Localization**: The `PRAgent` dispatcher automatically appends language instructions to `extra_instructions` if a `response_language` other than English is configured.
4.  **Persistent Comments**: Tools like `PRReviewer` and `PRDescription` support `persistent_comment` mode, where they update a single existing comment to minimize notification fatigue.

**Common Tool Logic Flow**
```mermaid
graph LR
    subgraph "Entrypoints"
        CLI["pr_agent/cli.py"]
        GA["github_action_runner.py"]
        Poll["github_polling.py"]
    end

    CLI & GA & Poll --> Dispatch["PRAgent._handle_request()"]
    Dispatch --> Settings["apply_repo_settings()"]
    Settings --> Tool["ToolClass.run()"]
    
    subgraph "Execution Foundation"
        Tool --> AI["LiteLLMAIHandler"]
        Tool --> Git["GitProvider (GitHub/GitLab/etc)"]
    end
```

**Sources:**
- [pr_agent/agent/pr_agent.py:54-100]()
- [pr_agent/agent/pr_agent.py:106-119]()
- [docs/docs/tools/improve.md:59-83]()
- [docs/docs/tools/describe.md:153-174]()
- [docs/docs/tools/review.md:58-68]()
- [pr_agent/servers/github_action_runner.py:130-141]()

---

# Page: Review Tool (/review)

# Review Tool (/review)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tools/describe.md](docs/docs/tools/describe.md)
- [docs/docs/tools/improve.md](docs/docs/tools/improve.md)
- [docs/docs/tools/review.md](docs/docs/tools/review.md)
- [pr_agent/algo/utils.py](pr_agent/algo/utils.py)
- [pr_agent/settings/pr_reviewer_prompts.toml](pr_agent/settings/pr_reviewer_prompts.toml)
- [pr_agent/tools/pr_reviewer.py](pr_agent/tools/pr_reviewer.py)
- [tests/unittest/test_convert_to_markdown.py](tests/unittest/test_convert_to_markdown.py)

</details>



The `review` tool is a core component of PR-Agent designed to provide high-level feedback and insights to PR reviewers. It scans code changes to generate a structured report covering effort estimation, security concerns, ticket compliance, and key issues.

## Overview and Purpose

The `PRReviewer` class in `pr_agent/tools/pr_reviewer.py` [pr_agent/tools/pr_reviewer.py:30-33]() implements the `/review` command. Unlike the `/improve` tool which targets authors with actionable code suggestions, the `/review` tool is optimized for the **reviewer persona**, providing a "Reviewer Guide" that summarizes the impact and risks of the PR [docs/docs/tools/review.md:11-13]().

### Key Capabilities
- **Effort Estimation**: Calculates the time and complexity required to review the PR [pr_agent/tools/pr_reviewer.py:87-88]().
- **Security Scanning**: Identifies potential vulnerabilities introduced in the new code [pr_agent/tools/pr_reviewer.py:90]().
- **Ticket Compliance**: Verifies if the PR fulfills requirements from linked GitHub/Jira tickets [pr_agent/tools/pr_reviewer.py:139-140]().
- **Incremental Review**: Supports reviewing only the commits made since the last PR-Agent review [pr_agent/tools/pr_reviewer.py:49-51]().
- **Automated Labeling**: Applies labels based on security findings and effort scores [docs/docs/tools/review.md:158-165]().

---

## Technical Implementation

### Class Initialization and Data Flow
The `PRReviewer` is initialized with a PR URL and optional arguments. It uses a `GitProvider` to fetch PR metadata, languages, and diffs.

**Initialization Flow Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Command["/review -i --pr_reviewer.num_max_findings=5"]
    end

    subgraph "CodeEntitySpace"
        PRReviewer_Init["PRReviewer.__init__"]
        GitProv["get_git_provider_with_context"]
        TokenH["TokenHandler"]
        TicketExtract["extract_and_cache_pr_tickets"]
        LiteLLM["LiteLLMAIHandler"]
    end

    Command --> PRReviewer_Init
    PRReviewer_Init --> GitProv
    PRReviewer_Init --> TicketExtract
    PRReviewer_Init --> TokenH
    PRReviewer_Init --> LiteLLM
    
    subgraph "ConfigurationSources"
        Settings["get_settings().pr_reviewer"]
        Prompts["pr_reviewer_prompts.toml"]
    end

    Settings --> PRReviewer_Init
    Prompts --> TokenH
```
**Sources:** [pr_agent/tools/pr_reviewer.py:35-109](), [pr_agent/tools/pr_reviewer.py:139-140]()

### Execution Pipeline
The `run()` method orchestrates the review process:
1.  **Ticket Extraction**: Fetches related tickets from the PR description or branch name using `extract_and_cache_pr_tickets` [pr_agent/tools/pr_reviewer.py:140]().
2.  **Diff Processing**: Retrieves the PR diff via `get_pr_diff`. If `enable_ai_metadata` is true, it calls `add_ai_metadata_to_diff_files` to inject summaries into the diff headers [pr_agent/tools/pr_reviewer.py:69-71]().
3.  **AI Call**: Invokes the LLM using `retry_with_fallback_models` with the rendered `pr_review_prompt` [pr_agent/tools/pr_reviewer.py:157-161]().
4.  **Parsing**: Processes the YAML response from the LLM using `load_yaml` [pr_agent/tools/pr_reviewer.py:165]().
5.  **Publishing**: Converts the data to Markdown via `convert_to_markdown_v2` and publishes it to the Git provider [pr_agent/tools/pr_reviewer.py:186-200]().

---

## Incremental Review Mode
When triggered with the `-i` flag, the tool enters incremental mode [pr_agent/tools/pr_reviewer.py:49-51]().
- It identifies the last commit hash reviewed by PR-Agent using `get_incremental_commits` [pr_agent/tools/pr_reviewer.py:51]().
- It fetches only the diff of commits added since that point [pr_agent/git_providers/git_provider.py:22-23]().
- The UI header changes to `## Incremental PR Reviewer Guide` via the `PRReviewHeader.INCREMENTAL` enum [pr_agent/algo/utils.py:63-64]().

**Sources:** [pr_agent/tools/pr_reviewer.py:111-118](), [pr_agent/algo/utils.py:160-162]()

---

## Ticket Compliance Checking
If `require_ticket_analysis_review` is enabled, the tool performs a compliance check against linked tickets [docs/docs/tools/review.md:112-114]().

| Compliance Category | Description |
| :--- | :--- |
| **Fully Compliant** | Requirements identified in the ticket that are clearly met by the code [pr_agent/settings/pr_reviewer_prompts.toml:100](). |
| **Not Compliant** | Requirements mentioned in the ticket but missing from the PR [pr_agent/settings/pr_reviewer_prompts.toml:101](). |
| **Human Verification** | Items that cannot be verified by code analysis alone (e.g., UI testing) [pr_agent/settings/pr_reviewer_prompts.toml:102](). |

**Sources:** [pr_agent/settings/pr_reviewer_prompts.toml:95-103]()

---

## Prompt Schema and Output
The tool relies on `pr_reviewer_prompts.toml` which defines a strict YAML output format modeled by Pydantic-like definitions in the prompt [pr_agent/settings/pr_reviewer_prompts.toml:73-74]().

### Prompt Components Mapping
```mermaid
classDiagram
    class PRReview {
        +Review review
    }
    class Review {
        +ContributionTimeCostEstimate effort
        +SecurityConcerns security
        +List~KeyIssuesComponentLink~ key_issues
        +List~TicketCompliance~ compliance
        +List~TodoSection~ todo_sections
    }
    class KeyIssuesComponentLink {
        +String relevant_file
        +String issue_header
        +String issue_content
        +Int start_line
        +Int end_line
    }
    PRReview --* Review
    Review --* KeyIssuesComponentLink
```
**Sources:** [pr_agent/settings/pr_reviewer_prompts.toml:75-120]()

### Effort Estimation Logic
The LLM provides a score from 1-5. The `convert_to_markdown_v2` function in `pr_agent/algo/utils.py` transforms this numeric value into a visual progress bar using emojis:
- `🔵` for the score value.
- `⚪` for the remaining points up to 5.
- Example: A score of 3 becomes `3 🔵🔵🔵⚪⚪` [pr_agent/algo/utils.py:189-191]().

---

## Labeling Logic
The tool can automatically label PRs based on the AI's findings:
- **Security**: If `enable_review_labels_security` is true and a finding is present, it adds a "possible security issue" label [docs/docs/tools/review.md:162]().
- **Effort**: Adds a "review effort [x/5]" label based on the estimated effort score [docs/docs/tools/review.md:163]().
- **Custom Labels**: If `enable_custom_labels` is set, the tool uses custom label logic to categorize the PR [pr_agent/tools/pr_reviewer.py:97]().

**Sources:** [pr_agent/tools/pr_reviewer.py:96-97](), [docs/docs/tools/review.md:158-165]()

---

## Configuration Summary
Key settings in `configuration.toml` under the `[pr_reviewer]` section:

| Setting | Default | Description |
| :--- | :--- | :--- |
| `num_max_findings` | 3 | Limits the number of issues reported in the "Key Issues" section [pr_agent/tools/pr_reviewer.py:84](). |
| `extra_instructions` | "" | Appended to the system prompt to guide the AI's focus [pr_agent/settings/pr_reviewer_prompts.toml:63-70](). |
| `persistent_comment` | true | Edits the existing review comment instead of posting new ones [docs/docs/tools/review.md:58-60](). |
| `require_score_review` | false | Whether to ask the AI to give an overall score to the PR [pr_agent/tools/pr_reviewer.py:85](). |

**Sources:** [pr_agent/tools/pr_reviewer.py:77-102](), [docs/docs/tools/review.md:54-115]()

---

# Page: Code Suggestions Tool (/improve)

# Code Suggestions Tool (/improve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tools/describe.md](docs/docs/tools/describe.md)
- [docs/docs/tools/improve.md](docs/docs/tools/improve.md)
- [docs/docs/tools/review.md](docs/docs/tools/review.md)
- [docs/docs/usage-guide/EXAMPLE_BEST_PRACTICE.md](docs/docs/usage-guide/EXAMPLE_BEST_PRACTICE.md)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml)
- [pr_agent/settings/configuration.toml](pr_agent/settings/configuration.toml)
- [pr_agent/tools/pr_code_suggestions.py](pr_agent/tools/pr_code_suggestions.py)
- [tests/unittest/test_load_yaml.py](tests/unittest/test_load_yaml.py)
- [tests/unittest/test_try_fix_yaml.py](tests/unittest/test_try_fix_yaml.py)

</details>



The `improve` tool (triggered by the `/improve` command) is a core component of PR-Agent designed to scan PR code changes and automatically generate actionable, high-quality suggestions for improvement. It focuses on fixing bugs, enhancing performance, and ensuring adherence to best practices by analyzing the new code introduced in a Pull Request [docs/docs/tools/improve.md:1-8]().

## Overview and Purpose

The primary goal of the `improve` tool is to assist the PR author by providing specific code snippets that can be directly applied to the codebase [docs/docs/tools/improve.md:1-11](). Unlike the `review` tool, which provides high-level feedback for reviewers, the `improve` tool is developer-centric, focusing on "committable" or "actionable" changes [docs/docs/tools/review.md:11-13]().

### Key Features
- **Chunking and Parallelism**: Processes large PRs by splitting them into manageable chunks and calling the LLM in parallel [pr_agent/settings/configuration.toml:149-151]().
- **Self-Reflection**: Uses a second LLM pass to score, validate, and refine the generated suggestions [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:1-4]().
- **Multi-Mode Publishing**: Supports both a summarized Markdown table and inline committable comments [docs/docs/tools/improve.md:59-66]().
- **Best Practices Integration**: Incorporates repository-specific guidelines from a `best_practices.md` file into the prompting logic [docs/docs/tools/improve.md:108-113]().

---

## The Suggestion Pipeline

The `PRCodeSuggestions` class in `pr_agent/tools/pr_code_suggestions.py` orchestrates the pipeline.

### 1. Initialization and Context Gathering
The tool identifies the PR's main language and gathers metadata, including titles, branch names, and existing commit messages [pr_agent/tools/pr_code_suggestions.py:38-76](). It then loads the appropriate prompt templates based on whether "hunk decoupling" is enabled [pr_agent/tools/pr_code_suggestions.py:78-83]().

### 2. Chunking and Parallel Calls
For large PRs, the tool utilizes an "extended mode" where the diff is split into chunks. It can make multiple parallel AI calls to generate suggestions for different parts of the PR simultaneously, governed by `num_code_suggestions_per_chunk` and `parallel_calls` settings [pr_agent/settings/configuration.toml:149-151]().

### 3. Self-Reflection and Scoring
After the initial suggestions are generated, the tool performs a "self-reflection" step. A specialized prompt (`pr_code_suggestions_reflect_prompt`) is used to:
- Verify that the `existing_code` snippet actually exists in the `__new hunk__` [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:21-24]().
- Assign a `suggestion_score` (0-10) based on impact and correctness [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:89-91]().
- Filter out low-quality suggestions (e.g., suggestions only asking to "verify" something or those that provide no actual change) [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:31-42]().

### 4. Deduplication and Filtering
The tool applies a `suggestions_score_threshold` (defaulting to 0) to prune suggestions that do not meet the quality bar [pr_agent/settings/configuration.toml:145](). It also uses a "new score mechanism" to categorize suggestions into high and medium priority thresholds [pr_agent/settings/configuration.toml:146-148]().

### Data Flow Diagram: Suggestion Pipeline

The following diagram bridges the Natural Language requirements (prompts) with the Code Entities that process them.

**Suggestion Generation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Prompts)"
        P1["pr_code_suggestions_prompt"]
        P2["pr_code_suggestions_reflect_prompt"]
        BP["best_practices.md"]
    end

    subgraph "Code Entity Space (Implementation)"
        Orch["PRCodeSuggestions.run()"]
        Prep["PRCodeSuggestions.prepare_prediction_main()"]
        Reflect["PRCodeSuggestions._prepare_prediction_reflect()"]
        TokenH["TokenHandler"]
        AI["LiteLLMAIHandler"]
    end

    Orch --> TokenH
    TokenH -- "Budgets" --> Prep
    P1 -.-> Prep
    BP -.-> Prep
    Prep -- "Parallel Calls" --> AI
    AI -- "Raw YAML" --> Reflect
    P2 -.-> Reflect
    Reflect -- "Scores & Line Numbers" --> Orch
```
**Sources:** [pr_agent/tools/pr_code_suggestions.py:93-120](), [pr_agent/settings/configuration.toml:149-151](), [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml:1-5]()

---

## Publishing Modes

PR-Agent supports flexible ways to present these suggestions back to the user.

### Table Mode (Default)
This mode summarizes suggestions in a single Markdown table. It is designed to reduce noise and provide a quick overview of impact levels [docs/docs/tools/improve.md:67-76]().
- **Key Function**: `generate_summarized_suggestions()` [pr_agent/tools/pr_code_suggestions.py:136]()
- **Features**: Includes "one-sentence summaries," labels (e.g., `security`, `performance`), and implementation status [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml:95-99]().

### Inline Committable Mode
Suggestions are published as actual GitHub/GitLab/Bitbucket code comments with "Suggested Change" blocks that can be applied with a single click [docs/docs/tools/improve.md:65-66]().
- **Key Setting**: `pr_code_suggestions.commitable_code_suggestions = true` [pr_agent/settings/configuration.toml:134]()

### Dual Publishing
A hybrid mode where suggestions above a certain score threshold are published both in the summary table AND as inline committable comments [pr_agent/settings/configuration.toml:135]().
- **Key Setting**: `dual_publishing_score_threshold` [pr_agent/settings/configuration.toml:135]()

---

## Technical Implementation Details

### Diff Processing: Decoupled Hunks
The tool uses a "decoupled" hunk format for the LLM. Instead of a standard unified diff, it presents the `__new hunk__` (after changes) and `__old hunk__` (before changes) separately [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml:40-47](). This helps the model better understand the final state of the code.

**Entity Mapping: Diff to Suggestion**
```mermaid
graph LR
    subgraph "Code Entity Space"
        GPP["git_patch_processing.py"]
        Hunk["decouple_and_convert_to_hunks_with_lines_numbers"]
        YAML["load_yaml / try_fix_yaml"]
    end

    subgraph "Logic Flow"
        RawDiff["Raw Git Diff"] --> Hunk
        Hunk --> |"__new hunk__ / __old hunk__"| LLM["LLM Processing"]
        LLM --> |"YAML String"| YAML
        YAML --> |"CodeSuggestion Object"| Final["Published Suggestion"]
    end
```
**Sources:** [pr_agent/algo/git_patch_processing.py:16](), [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml:18-29](), [pr_agent/algo/utils.py:21-22]()

### YAML Parsing and Robustness
Because LLMs sometimes produce malformed YAML, the tool utilizes `try_fix_yaml` and `load_yaml` utilities. These functions handle common issues like missing block scalar indicators (`|`), inconsistent indentation, or leading `+` signs in code snippets [tests/unittest/test_try_fix_yaml.py:121-140](), [tests/unittest/test_load_yaml.py:18-38]().

### Best Practices Integration
The tool looks for a `best_practices.md` file. If found, it is injected into the prompt via the `relevant_best_practices` variable [pr_agent/tools/pr_code_suggestions.py:71](). This allows the AI to flag violations and label them as `Organization best practice` [docs/docs/tools/improve.md:170-175]().

---

## Configuration Summary

| Key | Default | Description |
| :--- | :--- | :--- |
| `num_code_suggestions_per_chunk` | 3 | Number of suggestions to generate per diff chunk [pr_agent/settings/configuration.toml:149](). |
| `commitable_code_suggestions` | `false` | Whether to publish suggestions as committable comments [pr_agent/settings/configuration.toml:134](). |
| `suggestions_score_threshold` | 0 | Minimum score required to publish a suggestion [pr_agent/settings/configuration.toml:145](). |
| `focus_only_on_problems` | `true` | If true, the AI will ignore minor style improvements [pr_agent/settings/configuration.toml:136](). |
| `parallel_calls` | `true` | Enables parallel LLM requests for different chunks [pr_agent/settings/configuration.toml:151](). |
| `persistent_comment` | `true` | Updates the same comment instead of posting new ones [pr_agent/settings/configuration.toml:141](). |

**Sources:** [pr_agent/settings/configuration.toml:133-154](), [pr_agent/tools/pr_code_suggestions.py:43-45]()

---

# Page: Describe Tool (/describe) & Label Generation

# Describe Tool (/describe) & Label Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tools/generate_labels.md](docs/docs/tools/generate_labels.md)
- [pr_agent/settings/custom_labels.toml](pr_agent/settings/custom_labels.toml)
- [pr_agent/settings/pr_custom_labels.toml](pr_agent/settings/pr_custom_labels.toml)
- [pr_agent/settings/pr_description_prompts.toml](pr_agent/settings/pr_description_prompts.toml)
- [pr_agent/settings/pr_information_from_user_prompts.toml](pr_agent/settings/pr_information_from_user_prompts.toml)
- [pr_agent/settings/pr_questions_prompts.toml](pr_agent/settings/pr_questions_prompts.toml)
- [pr_agent/settings/pr_update_changelog_prompts.toml](pr_agent/settings/pr_update_changelog_prompts.toml)
- [pr_agent/tools/pr_description.py](pr_agent/tools/pr_description.py)
- [pr_agent/tools/pr_generate_labels.py](pr_agent/tools/pr_generate_labels.py)

</details>



The `describe` tool (`PRDescription`) and the dedicated label generation tool (`PRGenerateLabels`) are responsible for analyzing Pull Request (PR) diffs to generate human-readable summaries, structured walkthroughs, and classification labels. These tools bridge the gap between raw code changes and high-level documentation.

## PRDescription Tool

The `PRDescription` class is the primary engine for generating PR titles, descriptions, and file walkthroughs. It utilizes AI to synthesize information from the PR diff, commit messages, and related tickets.

### Implementation Logic
The tool follows a multi-step pipeline to transform a PR URL into a published description:

1.  **Initialization**: Sets up the `GitProvider`, identifies the primary programming language, and initializes the `TokenHandler` with prompt templates [pr_agent/tools/pr_description.py:33-94]().
2.  **Ticket Extraction**: Fetches and caches related tickets (e.g., Jira, GitHub Issues) using `extract_and_cache_pr_tickets` to provide context for the AI [pr_agent/tools/pr_description.py:105]().
3.  **Prediction Generation**: Calls the AI model using `retry_with_fallback_models`. It uses `ModelType.WEAK` by default for cost efficiency in description tasks [pr_agent/tools/pr_description.py:107-109]().
4.  **Data Formatting**: Parses the AI's YAML response using `load_yaml` and prepares the final Markdown content, including optional components like Mermaid diagrams or semantic file labels [pr_agent/tools/pr_description.py:110-132]().
5.  **Publishing**: Updates the PR description directly via `self.git_provider.publish_description` or posts it as a comment, depending on the `publish_description_as_comment` configuration [pr_agent/tools/pr_description.py:144-160]().

### Data Flow: From Diff to Description
This diagram illustrates how the `PRDescription` class orchestrates the flow from "Code Entity Space" (diffs, files) to "Natural Language Space" (YAML, Markdown).

**PRDescription Workflow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["GitProvider.get_diff_files()"] --> B["TokenHandler"]
        C["GitProvider.get_commit_messages()"] --> B
        K["extract_and_cache_pr_tickets()"] --> B
    end

    subgraph "Processing Layer"
        B -- "System/User Prompts" --> D["AI Handler (chat_completion)"]
        D -- "YAML Response" --> E["load_yaml()"]
    end

    subgraph "Natural Language Space"
        E --> F["PRDescription._prepare_pr_answer()"]
        F --> G["Markdown Output (Title/Summary)"]
        F --> H["Changes Walkthrough Table"]
        F --> I["Mermaid Diagram"]
    end

    G & H & I --> J["GitProvider.publish_description()"]
```
Sources: [pr_agent/tools/pr_description.py:33-160](), [pr_agent/algo/token_handler.py:1-20](), [pr_agent/algo/utils.py:18-21](), [pr_agent/tools/ticket_pr_compliance_check.py:28-30]()

---

## File Walkthrough & Semantic Labeling

One of the core features of `/describe` is the **Changes Walkthrough**. If `enable_semantic_files_types` is active, the tool generates a structured list where every file is analyzed [pr_agent/settings/pr_description_prompts.toml:35-44]().

### Features:
*   **Collapsible Tables**: If the number of files exceeds the `collapsible_file_list_threshold` (default: 8), the walkthrough is wrapped in a `<details>` tag to keep the PR UI clean [pr_agent/tools/pr_description.py:61]().
*   **Semantic Labels**: Each file is assigned a label (e.g., `bug fix`, `tests`, `enhancement`, `documentation`) to provide a quick visual cue of the change type [pr_agent/settings/pr_description_prompts.toml:43]().
*   **Inline Comments**: If `inline_file_summary` is enabled and supported by the provider, the tool can publish these summaries as individual file comments [pr_agent/tools/pr_description.py:129-131]().

Sources: [pr_agent/tools/pr_description.py:61-78](), [pr_agent/settings/pr_description_prompts.toml:35-55]()

---

## Marker-Based Injection

For users who want to maintain a specific PR template, PR-Agent supports **Markers**. When `use_description_markers` is enabled, the tool does not overwrite the entire description. Instead, it searches for specific strings and replaces them with AI-generated content [pr_agent/tools/pr_description.py:125-126]().

| Marker | Replaced With |
| :--- | :--- |
| `pr_agent:type` | The PR classification (e.g., Bug Fix, Enhancement) |
| `pr_agent:summary` | The high-level bulleted summary |
| `pr_agent:walkthrough` | The file changes table/list |
| `pr_agent:diagram` | The Mermaid flowchart diagram |

Sources: [pr_agent/tools/pr_description.py:125-128](), [pr_agent/settings/pr_description_prompts.toml:46-55]()

---

## Mermaid Diagram Generation

If `enable_pr_diagram` is true and the provider supports GFM Markdown, the AI is prompted to generate a Mermaid LR flowchart representing the main changes [pr_agent/tools/pr_description.py:62]().

**Diagram Logic**:
1.  **Prompting**: The system prompt instructs the AI to use a two-step process: declare nodes with IDs and descriptions, then define links [pr_agent/settings/pr_description_prompts.toml:50-51]().
2.  **Syntax Safety**: Node descriptions must be surrounded by double quotes to prevent Mermaid syntax errors from special characters [pr_agent/settings/pr_description_prompts.toml:51]().
3.  **Fallback**: If the diagram is not relevant or cannot be generated cleanly, the field is left empty [pr_agent/settings/pr_description_prompts.toml:51]().

Sources: [pr_agent/tools/pr_description.py:62-78](), [pr_agent/settings/pr_description_prompts.toml:50-51]()

---

## Label Generation Tool (/generate_labels)

The `PRGenerateLabels` tool is a specialized version of the description logic focused solely on tagging the PR with appropriate labels in the Git provider's UI [pr_agent/tools/pr_generate_labels.py:19-35]().

### Custom Label Mapping
The tool can utilize a repository's existing label set. If `enable_custom_labels` is set, the tool uses `set_custom_labels` to fetch labels defined in the configuration and injects them into the AI prompt so the AI can map changes to the specific organizational tags [pr_agent/tools/pr_generate_labels.py:49-51](), [pr_agent/algo/utils.py:20]().

**Labeling Process Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PR_DIFF["get_pr_diff()"]
        PR_TITLE["git_provider.pr.title"]
        CONF_LABELS["get_settings().custom_labels"]
    end

    subgraph "Logic: PRGenerateLabels"
        VARS["self.vars"]
        SET_LABELS["set_custom_labels()"]
        PREDICT["_get_prediction()"]
        EXTRACT["_prepare_labels()"]
    end

    subgraph "Git Provider Space"
        PUB["publish_labels()"]
        COM["publish_comment() (Fallback)"]
    end

    PR_DIFF --> VARS
    PR_TITLE --> VARS
    CONF_LABELS --> SET_LABELS
    VARS --> SET_LABELS
    SET_LABELS -- "Injects Custom Labels into Prompt" --> PREDICT
    PREDICT -- "YAML with labels" --> EXTRACT
    EXTRACT -- "If Provider Supports Labels" --> PUB
    EXTRACT -- "Else" --> COM
```
Sources: [pr_agent/tools/pr_generate_labels.py:65-98](), [pr_agent/algo/utils.py:12-20](), [pr_agent/settings/pr_custom_labels.toml:1-46]()

---

## Large PR Handling

Both tools handle large PRs using a "multi-patch" strategy to avoid exceeding the context window of the AI model.

1.  **Chunking**: If a PR is too large for a single call, `get_pr_diff_multiple_patchs` is utilized to retrieve the diff in segments [pr_agent/tools/pr_description.py:15]().
2.  **Iterative Processing**: The `TokenHandler` manages the budget, and the tool can perform multiple calls if necessary to cover all file changes [pr_agent/algo/token_handler.py:1-20]().
3.  **Synthesis**: The results are aggregated. In `PRDescription`, the AI is tasked with analyzing all files regardless of change size to ensure the walkthrough is complete [pr_agent/settings/pr_description_prompts.toml:54]().

Sources: [pr_agent/tools/pr_description.py:13-17](), [pr_agent/algo/pr_processing.py:10-16](), [pr_agent/algo/token_handler.py:1-20]()

---

# Page: Ask, Add Docs, Update Changelog & Other Tools

# Ask, Add Docs, Update Changelog & Other Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/summary.md](docs/docs/summary.md)
- [docs/docs/tools/add_docs.md](docs/docs/tools/add_docs.md)
- [docs/docs/tools/ask.md](docs/docs/tools/ask.md)
- [docs/docs/tools/help_docs.md](docs/docs/tools/help_docs.md)
- [docs/docs/tools/similar_issues.md](docs/docs/tools/similar_issues.md)
- [docs/docs/tools/update_changelog.md](docs/docs/tools/update_changelog.md)
- [pr_agent/custom_merge_loader.py](pr_agent/custom_merge_loader.py)
- [pr_agent/settings/pr_add_docs.toml](pr_agent/settings/pr_add_docs.toml)
- [pr_agent/settings/pr_help_docs_headings_prompts.toml](pr_agent/settings/pr_help_docs_headings_prompts.toml)
- [pr_agent/settings/pr_help_docs_prompts.toml](pr_agent/settings/pr_help_docs_prompts.toml)
- [pr_agent/settings/pr_help_prompts.toml](pr_agent/settings/pr_help_prompts.toml)
- [pr_agent/settings/pr_line_questions_prompts.toml](pr_agent/settings/pr_line_questions_prompts.toml)
- [pr_agent/tools/pr_add_docs.py](pr_agent/tools/pr_add_docs.py)
- [pr_agent/tools/pr_help_docs.py](pr_agent/tools/pr_help_docs.py)
- [pr_agent/tools/pr_help_message.py](pr_agent/tools/pr_help_message.py)
- [pr_agent/tools/pr_line_questions.py](pr_agent/tools/pr_line_questions.py)
- [pr_agent/tools/pr_questions.py](pr_agent/tools/pr_questions.py)
- [pr_agent/tools/pr_similar_issue.py](pr_agent/tools/pr_similar_issue.py)
- [pr_agent/tools/pr_update_changelog.py](pr_agent/tools/pr_update_changelog.py)
- [requirements.txt](requirements.txt)
- [tests/unittest/test_similar_issue_non_github.py](tests/unittest/test_similar_issue_non_github.py)

</details>



This section covers the auxiliary tools within the PR-Agent suite that provide interactive questioning, documentation generation, changelog management, and help utilities. These tools leverage the core `AIHandler` and `GitProvider` abstractions to interact with PR content, repository history, and external documentation.

## PRQuestions (/ask)

The `PRQuestions` tool allows users to ask free-text questions about a Pull Request. It supports both general PR-level questions and multi-modal interactions involving images.

### Implementation and Data Flow
`PRQuestions` initializes by gathering PR metadata (title, branch, description, commit messages) and the PR diff [pr_agent/tools/pr_questions.py:19-45](). It uses a `TokenHandler` to manage the prompt budget before sending the request to the AI [pr_agent/tools/pr_questions.py:39-42]().

**Multi-modal Support:** The tool can identify image URLs or Markdown image syntax within the user's question [pr_agent/tools/pr_questions.py:81-92](). If an image is detected, it is passed to the AI handler's `chat_completion` method as the `img_path` parameter [pr_agent/tools/pr_questions.py:109-117]().

**Sanitization:** To prevent the AI from accidentally triggering other bot commands (especially on GitLab), the response is sanitized to ensure no line starts with a forward slash (`/`) [pr_agent/tools/pr_questions.py:119-140]().

### Ask Tool Data Flow
The following diagram illustrates how a user's natural language question is combined with code entities to produce an answer.

```mermaid
graph TD
    User["User Question (/ask)"] --> PQ["PRQuestions.run()"]
    subgraph "CodeEntitySpace"
        GP["get_git_provider()"]
        DIFF["get_pr_diff()"]
        META["PR Metadata (Title, Description, Commits)"]
    end
    GP --> META
    GP --> DIFF
    META --> TH["TokenHandler"]
    DIFF --> TH
    User --> TH
    TH --> AI["LiteLLMAIHandler.chat_completion()"]
    AI --> Sanitizer["_prepare_pr_answer()"]
    Sanitizer --> Out["Markdown Comment"]
```
**Sources:** [pr_agent/tools/pr_questions.py:18-79](), [pr_agent/tools/pr_questions.py:94-117](), [pr_agent/tools/pr_questions.py:128-144]().

---

## PR_LineQuestions (/ask_line)

`PR_LineQuestions` handles questions targeted at specific lines of code, typically triggered by a comment on a specific hunk in the PR UI.

- **Conversation History:** If enabled via `pr_questions.use_conversation_history`, it retrieves previous comments in the thread to provide context for follow-up questions, currently supporting `GithubProvider` [pr_agent/tools/pr_line_questions.py:62-64](), [pr_agent/tools/pr_line_questions.py:103-143]().
- **Hunk Extraction:** It uses `extract_hunk_lines_from_patch` to isolate the specific lines the user is questioning from the provided `ask_diff_hunk` [pr_agent/tools/pr_line_questions.py:73-87]().
- **Contextual Awareness:** The prompt includes the `full_hunk` and `selected_lines` to ensure the AI understands the immediate code surrounding the question [pr_agent/tools/pr_line_questions.py:31-39]().

**Sources:** [pr_agent/tools/pr_line_questions.py:21-52](), [pr_agent/tools/pr_line_questions.py:55-101](), [pr_agent/tools/pr_line_questions.py:103-143]().

---

## PRAddDocs (/add_docs)

The `PRAddDocs` tool identifies undocumented code components (functions, classes, methods) in the PR diff and generates appropriate documentation (e.g., Docstrings for Python, Javadoc for Java).

### Technical Logic
1. **Language Detection:** Identifies the main language of the PR to determine the documentation style [pr_agent/tools/pr_add_docs.py:24-26]().
2. **Diff Analysis:** Fetches the diff with line numbers enabled via `get_pr_diff(..., add_line_numbers_to_hunks=True)` [pr_agent/tools/pr_add_docs.py:74-78]().
3. **AI Generation:** The AI returns a YAML object containing the file path, line number, and the documentation content [pr_agent/settings/pr_add_docs.toml:51-76]().
4. **Placement Logic:** Uses the `doc placement` field (`before` or `after`) and `dedent_code` to insert the documentation correctly based on language conventions [pr_agent/tools/pr_add_docs.py:117-120](), [pr_agent/tools/pr_add_docs.py:136-150]().
5. **Publishing:** Documentation is published as "committable" code suggestions using `publish_code_suggestions` [pr_agent/tools/pr_add_docs.py:104-130]().

**Sources:** [pr_agent/tools/pr_add_docs.py:19-49](), [pr_agent/tools/pr_add_docs.py:50-67](), [pr_agent/tools/pr_add_docs.py:104-135]().

---

## PRUpdateChangelog (/update_changelog)

This tool automates the maintenance of `CHANGELOG.md`. It can either suggest changes in a comment or directly commit them to the repository.

- **Configuration:** Controlled by `pr_update_changelog.push_changelog_changes` [pr_agent/tools/pr_update_changelog.py:29]().
- **Data Gathering:** It collects the PR title, description, and commit messages to summarize the changes [pr_agent/tools/pr_update_changelog.py:38-49]().
- **File Update:** If pushing is enabled, it uses `create_or_update_pr_file` to modify the `CHANGELOG.md` in the PR branch [pr_agent/tools/pr_update_changelog.py:143-154]().
- **CI Control:** Can automatically add `[skip ci]` to the commit message via `skip_ci_on_push` setting to prevent redundant pipeline triggers [pr_agent/tools/pr_update_changelog.py:144-147]().

**Sources:** [pr_agent/tools/pr_update_changelog.py:22-53](), [pr_agent/tools/pr_update_changelog.py:55-92](), [pr_agent/tools/pr_update_changelog.py:143-154]().

---

## PRSimilarIssue

`PRSimilarIssue` searches for historically similar issues in the repository to provide context for new PRs or issues. It relies on vector embeddings and external Vector Databases.

| Component | Description |
| :--- | :--- |
| **Vector DBs** | Supports `pinecone`, `lancedb`, and `qdrant` [pr_agent/tools/pr_similar_issue.py:36,113,222](). |
| **Indexing** | Iterates through existing repository issues, processes their content, and upserts embeddings into the index [pr_agent/tools/pr_similar_issue.py:77-83](). |
| **Retrieval** | Uses `text-embedding-ada-002` (by default) to embed the current issue and performs a similarity search [pr_agent/tools/pr_similar_issue.py:15](). |

**Sources:** [pr_agent/tools/pr_similar_issue.py:18-35](), [docs/docs/tools/similar_issues.md:20-61]().

---

## Help Utilities (/help & /help_docs)

### PRHelpMessage (/help)
This tool provides guidance on using PR-Agent itself. It reads the local documentation files (Markdown) from the project's `/docs/docs` folder, prioritizing key files like `index.md` and `usage-guide` [pr_agent/tools/pr_help_message.py:109-123](). It clips the content to fit the model's `MAX_TOKENS` [pr_agent/tools/pr_help_message.py:137-145]().

### PRHelpDocs (/help_docs)
Similar to `/help`, but specifically designed to answer questions based on the *user's* repository documentation folder (configurable via `docs_path`, defaulting to `/docs`) [docs/docs/tools/help_docs.md:1-20]().

### Help System Architecture
This diagram bridges the documentation files (Natural Language) to the help classes (Code Entities).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        MD1["docs/docs/tools/*.md"]
        MD2["docs/docs/usage-guide/*.md"]
    end

    subgraph "CodeEntitySpace"
        PHM["PRHelpMessage Class"]
        PHD["PRHelpDocs Class"]
        TH["TokenHandler"]
        AI["LiteLLMAIHandler"]
        CML["custom_merge_loader"]
    end

    MD1 --> PHM
    MD2 --> PHM
    PHM --> TH
    PHD --> TH
    TH --> AI
    AI --> Res["YAML (DocHelper schema)"]
    CML -.-> PHM
```
**Sources:** [pr_agent/tools/pr_help_message.py:32-46](), [pr_agent/tools/pr_help_message.py:110-130](), [pr_agent/settings/pr_help_prompts.toml:12-22](), [pr_agent/custom_merge_loader.py:8-24]().

---

# Page: Ticket Context & Compliance

# Ticket Context & Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/docs/core-abilities/fetching_ticket_context.md](docs/docs/core-abilities/fetching_ticket_context.md)
- [pr_agent/tools/ticket_pr_compliance_check.py](pr_agent/tools/ticket_pr_compliance_check.py)
- [tests/unittest/test_extract_issue_from_branch.py](tests/unittest/test_extract_issue_from_branch.py)
- [tests/unittest/test_fetching_sub_issues.py](tests/unittest/test_fetching_sub_issues.py)
- [tests/unittest/test_fresh_vars_functionality.py](tests/unittest/test_fresh_vars_functionality.py)

</details>



The Ticket Context & Compliance subsystem is responsible for bridging the gap between external project management tools (Jira, GitHub Issues, GitLab Issues) and the Pull Request review process. It automatically extracts ticket identifiers from PR metadata, fetches the full context of those tickets (including sub-tasks and descriptions), and enables the AI to evaluate whether the code changes align with the stated requirements.

## Overview and Purpose

PR-Agent uses ticket context to enrich tools like `/describe` and `/review`. By understanding the "intent" behind a PR, the LLM can provide more accurate summaries and check for compliance against acceptance criteria [docs/docs/core-abilities/fetching_ticket_context.md:34-43]().

The subsystem performs three primary roles:
1.  **Extraction**: Identifying ticket IDs or URLs in PR descriptions and branch names [pr_agent/tools/ticket_pr_compliance_check.py:38-105]().
2.  **Context Fetching**: Using Git providers or dedicated Jira clients to retrieve ticket titles, bodies, and sub-issues [pr_agent/tools/ticket_pr_compliance_check.py:133-167]().
3.  **Compliance Classification**: Classifying the PR as `Fully Compliant`, `Partially Compliant`, or `Not Compliant` based on the fetched ticket requirements [docs/docs/core-abilities/fetching_ticket_context.md:44-53]().

## Ticket Extraction Logic

The system utilizes regex-based extraction to find references in two main locations: the PR description and the branch name.

### Extraction from PR Description
The `GITHUB_TICKET_PATTERN` identifies three formats of GitHub issues [pr_agent/tools/ticket_pr_compliance_check.py:10-12]():
-   Full URLs: `https://github.com/owner/repo/issues/123`
-   Shorthand notation: `owner/repo#123`
-   Local references: `#123`

For Jira, the `find_jira_tickets` function searches for standard patterns like `[A-Z]{2,10}-\d{1,7}` (e.g., `PROJ-123`) or Jira browse URLs [pr_agent/tools/ticket_pr_compliance_check.py:16-35]().

### Extraction from Branch Name
Currently supported primarily for GitHub, the system looks for issue numbers at the start of the branch name or following a forward slash (e.g., `feature/123-fix`) [pr_agent/tools/ticket_pr_compliance_check.py:14](). This behavior can be customized via the `branch_issue_regex` configuration [pr_agent/tools/ticket_pr_compliance_check.py:82-95]().

### Ticket Extraction Data Flow
The following diagram illustrates how the extraction process is triggered via `ticket_pr_compliance_check.py`.

**Ticket Extraction Sequence**
```mermaid
sequenceDiagram
    participant R as "PRReviewer"
    participant T as "ticket_pr_compliance_check.py"
    participant G as "GitProvider (Github/Gitlab)"

    R->>T: "extract_and_cache_pr_tickets(git_provider, vars)"
    T->>T: "extract_tickets(git_provider)"
    T->>G: "get_user_description()"
    T->>G: "get_pr_branch()"
    T->>T: "extract_ticket_links_from_pr_description()"
    T->>T: "extract_ticket_links_from_branch_name()"
    T->>G: "fetch_sub_issues(ticket_url)"
    T-->>R: "Populates vars['related_tickets']"
```
Sources: [pr_agent/tools/ticket_pr_compliance_check.py:108-167](), [pr_agent/tools/ticket_pr_compliance_check.py:38-105]()

## Fetching and Caching Context

Once ticket identifiers are found, the system fetches the full content to provide as context to the LLM.

### Sub-issue Retrieval
For GitHub, the `extract_tickets` function calls `git_provider.fetch_sub_issues(ticket)` [pr_agent/tools/ticket_pr_compliance_check.py:152](). This allows the agent to understand complex tasks that are broken down into multiple linked issues. The content is truncated to `MAX_TICKET_CHARACTERS` (10,000) to remain within token limits [pr_agent/tools/ticket_pr_compliance_check.py:109-147]().

### Data Structure
The fetched tickets are stored in the `vars` dictionary under the key `related_tickets`, which is then passed to the `TokenHandler` for prompt construction.

| Field | Description |
| :--- | :--- |
| `ticket_id` | The unique identifier (e.g., "PROJ-123" or "#123") |
| `ticket_url` | The direct link to the ticket |
| `title` | The summary/title of the issue |
| `body` | The full description (truncated if necessary) |
| `sub_issues` | A list of titles and bodies from linked sub-tasks |

Sources: [pr_agent/tools/ticket_pr_compliance_check.py:162-167](), [pr_agent/tools/ticket_pr_compliance_check.py:109-110]()

## Compliance Classification

The compliance check is a feature of the `/review` tool. It compares the PR diff against the `related_tickets` context.

### Compliance Levels
The AI assigns one of the following labels based on its analysis [docs/docs/core-abilities/fetching_ticket_context.md:46-53]():
-   **Fully Compliant**: The PR implements all requirements defined in the ticket.
-   **Partially Compliant**: Some requirements are met, but others are missing or deviated from.
-   **Not Compliant**: The PR does not address the ticket's core requirements.
-   **PR Code Verified**: The code meets requirements but needs manual environmental testing (e.g., UI verification).

### Configuration
Users can toggle this feature or enable strict checking using the following settings:
-   `pr_reviewer.require_ticket_analysis_review`: Enables/disables the compliance check [docs/docs/core-abilities/fetching_ticket_context.md:63-66]().
-   `pr_reviewer.check_pr_additional_content`: If true, labels the PR as `PR Code Verified` at best if unrelated changes are found [docs/docs/core-abilities/fetching_ticket_context.md:70-77]().
-   `extract_issue_from_branch`: Enables extraction from branch names (default: true) [pr_agent/tools/ticket_pr_compliance_check.py:79]().

## System Implementation Map

The following diagram maps the high-level compliance concepts to specific code entities and functions within the `pr_agent` logic.

**Implementation Mapping**
```mermaid
graph DT
    subgraph "Natural Language & Logic"
        direction TB
        L1["Ticket Identification"]
        L2["Context Retrieval"]
        L3["Compliance Evaluation"]
    end

    subgraph "Code Entity Space"
        direction TB
        E1["extract_ticket_links_from_pr_description()"]
        E2["extract_ticket_links_from_branch_name()"]
        E3["fetch_sub_issues()"]
        E4["extract_and_cache_pr_tickets()"]
        E5["find_jira_tickets()"]
    end

    L1 --> E1
    L1 --> E2
    L1 --> E5
    L2 --> E3
    L2 --> E4
    
    E4 -- "Updates" --> V["vars['related_tickets']"]
```
Sources: [pr_agent/tools/ticket_pr_compliance_check.py:16, 38, 68, 108](), [docs/docs/core-abilities/fetching_ticket_context.md:44-53]()

---

# Page: Git Provider Integrations

# Git Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/git_providers/__init__.py](pr_agent/git_providers/__init__.py)
- [pr_agent/git_providers/bitbucket_provider.py](pr_agent/git_providers/bitbucket_provider.py)
- [pr_agent/git_providers/git_provider.py](pr_agent/git_providers/git_provider.py)
- [pr_agent/git_providers/gitea_provider.py](pr_agent/git_providers/gitea_provider.py)
- [pr_agent/git_providers/github_provider.py](pr_agent/git_providers/github_provider.py)
- [pr_agent/git_providers/gitlab_provider.py](pr_agent/git_providers/gitlab_provider.py)
- [pr_agent/servers/gitea_app.py](pr_agent/servers/gitea_app.py)
- [tests/e2e_tests/test_gitea_app.py](tests/e2e_tests/test_gitea_app.py)
- [tests/unittest/test_gitea_provider.py](tests/unittest/test_gitea_provider.py)

</details>



The PR-Agent is designed with a provider-agnostic core, allowing it to interface with various version control platforms through a standardized abstraction layer. This page provides an overview of the `GitProvider` interface and the supported implementations that bridge the gap between platform-specific APIs and the agent's internal logic.

## The GitProvider Abstraction

The `GitProvider` abstract base class, defined in [pr_agent/git_providers/git_provider.py:74-74](), serves as the common interface for all supported platforms. It ensures that tools like `/review` or `/improve` can operate on Pull Requests (PRs) or Merge Requests (MRs) without needing to know the underlying implementation details of GitHub, GitLab, Bitbucket, or others.

### Common Interface Components

All providers implement a set of core methods and utilize shared data structures:

*   **`FilePatchInfo`**: A standard dataclass used across the codebase to represent a file's diff, including the `base_file_path`, `head_file_path`, and the raw `patch` [pr_agent/algo/types.py:46-52]().
*   **`EDIT_TYPE`**: An enumeration (ADDED, DELETED, MODIFIED, RENAMED) used to categorize the changes in a file patch [pr_agent/algo/types.py:10-14]().
*   **`publish_code_suggestions`**: A standard method for rendering AI-generated code improvements as platform-specific comments [pr_agent/git_providers/github_provider.py:541-541](), [pr_agent/git_providers/bitbucket_provider.py:123-123]().
*   **`get_diff`**: Retrieves the changes associated with the PR, often handling complex logic like incremental reviews or large diff compression [pr_agent/git_providers/github_provider.py:344-344]().
*   **`get_git_provider`**: A factory function that instantiates the correct provider class based on the `git_provider` attribute in the configuration [pr_agent/git_providers/__init__.py:30-37]().

### System-to-Code Mapping: Provider Architecture

The following diagram illustrates how the abstract `GitProvider` relates to specific platform implementations and the core data entities they exchange.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCommand["User Command (e.g., /review)"]
    end

    subgraph "Code Entity Space: Provider Layer"
        Orchestrator["PRAgent Orchestrator"]
        BaseProvider["GitProvider (ABC)"]
        Github["GithubProvider"]
        Gitlab["GitLabProvider"]
        Bitbucket["BitbucketProvider"]
        Gitea["GiteaProvider"]
        
        FilePatch["FilePatchInfo (Dataclass)"]
        EditEnum["EDIT_TYPE (Enum)"]
    end

    UserCommand --> Orchestrator
    Orchestrator --> BaseProvider
    BaseProvider <|-- Github
    BaseProvider <|-- Gitlab
    BaseProvider <|-- Bitbucket
    BaseProvider <|-- Gitea

    Github -- "returns" --> FilePatch
    Gitlab -- "uses" --> EditEnum
    Bitbucket -- "returns" --> FilePatch
    Gitea -- "uses" --> FilePatch
```
**Sources:** [pr_agent/git_providers/git_provider.py:74-160](), [pr_agent/algo/types.py:10-52](), [pr_agent/git_providers/gitea_provider.py:20-20]()

---

## Supported Platforms

PR-Agent supports a wide array of Git providers, categorized by their underlying API complexity and feature parity. The global mapping of provider strings to classes is maintained in the `_GIT_PROVIDERS` registry [pr_agent/git_providers/__init__.py:17-27]().

### GitHub, GitLab & Bitbucket Cloud
These are the most mature implementations, supporting advanced features like:
*   **Incremental Reviews**: Only reviewing changes since the last agent interaction [pr_agent/git_providers/github_provider.py:79-83]().
*   **Committable Suggestions**: Allowing users to apply code changes directly from the PR interface [pr_agent/git_providers/github_provider.py:566-571]().
*   **Submodule Expansion**: Recursively fetching diffs for submodules (specifically in GitLab) [pr_agent/git_providers/gitlab_provider.py:81-151]().

For details, see [GitHub, GitLab & Bitbucket Cloud Providers](#4.1).

### Azure DevOps, Bitbucket Server & Others
Support for enterprise and self-hosted environments is handled via specialized providers:
*   **AzureDevopsProvider**: Integrates with Azure's `CommentThread` and Work Item systems.
*   **BitbucketServerProvider**: Handles the specific diffing logic required for on-premise Bitbucket instances.
*   **GiteaProvider**: Supports Gitea via the `giteapy` client, including specialized diff parsing and issue support [pr_agent/git_providers/gitea_provider.py:20-150]().
*   **Gerrit & CodeCommit**: Provides bridges for Gerrit's SSH/CLI-based workflow and AWS CodeCommit via `boto3`.
*   **LocalGitProvider**: Allows running PR-Agent on local repositories for testing and CLI usage.

For details, see [Azure DevOps, Bitbucket Server & Other Providers](#4.2).

---

## Git Operations & Security

### SSL Management
PR-Agent includes a utility `get_git_ssl_env` to manage SSL certificates, ensuring compatibility when cloning repositories from servers using self-signed certificates or custom CA bundles by checking `SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`, and `GIT_SSL_CAINFO` [pr_agent/git_providers/git_provider.py:15-71]().

### Repository Cloning
The `GitProvider` provides a `ScopedClonedRepo` utility [pr_agent/git_providers/git_provider.py:99-105]() which uses a context-manager-like pattern to ensure that temporary clones used for deep analysis (via `_clone_inner`) are automatically deleted from the local filesystem after use [pr_agent/git_providers/git_provider.py:114-135]().

```mermaid
graph LR
    subgraph "Cloning Logic"
        CloneCall["_clone_inner()"]
        SSLEnv["get_git_ssl_env()"]
        ScopedRepo["ScopedClonedRepo"]
    end

    subgraph "External Git"
        GitCLI["git clone --depth 1"]
    end

    CloneCall --> SSLEnv
    CloneCall --> GitCLI
    GitCLI --> ScopedRepo
    ScopedRepo -- "on __del__" --> Cleanup["shutil.rmtree()"]
```
**Sources:** [pr_agent/git_providers/git_provider.py:15-135]()

---

## Configuration
Providers are configured primarily through the `configuration.toml` file under platform-specific headers (e.g., `[github]`, `[gitlab]`, `[gitea]`). This includes setting base URLs for enterprise instances and defining authentication types like `oauth_token`, `private_token`, or `bearer` [pr_agent/git_providers/gitlab_provider.py:33-62](), [pr_agent/git_providers/bitbucket_provider.py:34-56]().

**Sources:**
- [pr_agent/git_providers/git_provider.py:1-160]()
- [pr_agent/git_providers/github_provider.py:32-150]()
- [pr_agent/git_providers/gitlab_provider.py:30-151]()
- [pr_agent/git_providers/bitbucket_provider.py:27-120]()
- [pr_agent/git_providers/gitea_provider.py:21-67]()
- [pr_agent/git_providers/__init__.py:17-68]()
- [pr_agent/algo/types.py:10-52]()

---

# Page: GitHub, GitLab & Bitbucket Cloud Providers

# GitHub, GitLab & Bitbucket Cloud Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/git_providers/bitbucket_provider.py](pr_agent/git_providers/bitbucket_provider.py)
- [pr_agent/git_providers/git_provider.py](pr_agent/git_providers/git_provider.py)
- [pr_agent/git_providers/github_provider.py](pr_agent/git_providers/github_provider.py)
- [pr_agent/git_providers/gitlab_provider.py](pr_agent/git_providers/gitlab_provider.py)
- [pr_agent/git_providers/utils.py](pr_agent/git_providers/utils.py)
- [pr_agent/log/__init__.py](pr_agent/log/__init__.py)
- [pr_agent/tools/pr_config.py](pr_agent/tools/pr_config.py)

</details>



The PR-Agent framework abstracts platform-specific logic through a provider hierarchy, allowing tools to interact with Pull Requests (PRs) or Merge Requests (MRs) regardless of the hosting service. This page details the implementation of the three primary cloud providers: `GithubProvider`, `GitLabProvider`, and `BitbucketProvider`.

## Git Provider Abstraction

All cloud providers inherit from the `GitProvider` abstract base class [pr_agent/git_providers/git_provider.py:74-74](). This base class defines the interface for common operations such as retrieving diffs, publishing comments, and managing PR metadata.

### SSL and Environment Management
For self-hosted instances or environments using custom Certificate Authorities (CAs), the system provides `get_git_ssl_env()` [pr_agent/git_providers/git_provider.py:15-15](). This utility resolves conflicts between `SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`, and `GIT_SSL_CAINFO` to ensure `git clone` operations succeed during diff retrieval or submodule expansion [pr_agent/git_providers/git_provider.py:21-71]().

### Repository Settings Application
The `apply_repo_settings` function [pr_agent/git_providers/utils.py:14-14]() allows for per-repository configuration by fetching a `.pr_agent.toml` file from the repository root [pr_agent/git_providers/utils.py:26-26](). It uses a `Dynaconf` loader with a custom merge strategy defined in `pr_agent.custom_merge_loader` to override global settings with repository-specific values while ensuring security by disabling environment variable overrides [pr_agent/git_providers/utils.py:41-72]().

**Sources:** [pr_agent/git_providers/git_provider.py:15-74](), [pr_agent/git_providers/utils.py:14-72]()

---

## GitHub Provider Implementation

`GithubProvider` leverages the `PyGithub` library to interface with the GitHub REST API. It supports both standard GitHub.com and GitHub Enterprise via the `GITHUB.BASE_URL` configuration [pr_agent/git_providers/github_provider.py:40-41]().

### Authentication Flow
The provider supports multiple authentication methods:
- **GitHub App:** Uses `installation_id` from the request context and `AppAuthentication` [pr_agent/git_providers/github_provider.py:36-42]().
- **Personal Access Token (PAT):** Configured via global settings and used to initialize the `Github` client.

### Key Capabilities
- **Diff Retrieval:** Implements logic to fetch PR diffs, handling large diffs via `load_large_diff` [pr_agent/git_providers/github_provider.py:24-24]().
- **Incremental Review:** Tracks unreviewed files using `get_incremental_commits()` and `IncrementalPR` state to support the `/review .` command [pr_agent/git_providers/github_provider.py:79-84]().
- **Canonical URLs:** Generates platform-specific URLs for files using `get_canonical_url_parts()`, accounting for branches and repository paths [pr_agent/git_providers/github_provider.py:116-143]().

**Sources:** [pr_agent/git_providers/github_provider.py:32-143](), [pr_agent/git_providers/git_provider.py:15-71]()

---

## GitLab Provider Implementation

`GitLabProvider` manages interactions with GitLab Merge Requests using the `python-gitlab` library [pr_agent/git_providers/gitlab_provider.py:8-11]().

### Authentication and SSL
It supports two primary authentication types defined by `GITLAB.AUTH_TYPE`: `oauth_token` or `private_token` [pr_agent/git_providers/gitlab_provider.py:42-62](). SSL verification can be toggled via `GITLAB.SSL_VERIFY` [pr_agent/git_providers/gitlab_provider.py:37-37]().

### Submodule Expansion
A unique feature of the GitLab provider is its ability to expand submodules during diff processing. It reads the `.gitmodules` file from the target or source branch [pr_agent/git_providers/gitlab_provider.py:81-125]() and parses it using `configparser` to map submodule paths to repository URLs [pr_agent/git_providers/gitlab_provider.py:130-151](). It includes logic to resolve project paths from SSH or HTTPS URLs [pr_agent/git_providers/gitlab_provider.py:153-166]().

### Persistent Comments
GitLab supports updating existing comments to reduce noise. The provider manages `temp_comments` and uses `id_mr` and `id_project` to track the Merge Request context [pr_agent/git_providers/gitlab_provider.py:67-72]().

**Sources:** [pr_agent/git_providers/gitlab_provider.py:30-166]()

---

## Bitbucket Cloud Provider Implementation

`BitbucketProvider` interfaces with Bitbucket Cloud using the `atlassian-python-api` and standard `requests` sessions [pr_agent/git_providers/bitbucket_provider.py:7-8]().

### Authentication Flow
Bitbucket supports `basic` (App Passwords) and `bearer` (OAuth2/JWT) authentication [pr_agent/git_providers/bitbucket_provider.py:34-56](). When running in a webhook context, it attempts to retrieve the bearer token from the `starlette_context` [pr_agent/git_providers/bitbucket_provider.py:48-50]().

### Suggestions Pipeline
Bitbucket does not natively support "suggested changes" in the same format as GitHub. The provider implements `publish_code_suggestions()` by generating a unified diff between the `existing_code` and `improved_code` using `difflib.unified_diff` [pr_agent/git_providers/bitbucket_provider.py:123-138](). It then wraps this diff in a markdown block within the comment body [pr_agent/git_providers/bitbucket_provider.py:139-141]().

### Diff and Hunk Validation
The provider retrieves diffs and validates line numbers using `find_line_number_of_relevant_line_in_file` [pr_agent/git_providers/bitbucket_provider.py:15-15]() to ensure suggestions are placed correctly despite potential PR drift [pr_agent/git_providers/bitbucket_provider.py:147-154]().

**Sources:** [pr_agent/git_providers/bitbucket_provider.py:27-159]()

---

## Data Flow: From URL to Provider Instance

The following diagram illustrates how the system transitions from a raw PR URL to a concrete, authenticated provider instance ready for tool execution.

### Provider Initialization Pipeline
```mermaid
graph TD
    A["PR URL / Command"] --> B["get_git_provider_with_context(pr_url)"]
    B --> C{"In Context?"}
    C -- "Yes" --> D["Return Cached Provider"]
    C -- "No" --> E["Lookup _GIT_PROVIDERS Registry"]
    E --> F["Instantiate Provider (e.g., GithubProvider)"]
    F --> G["_get_github_client() / auth_method"]
    G --> H["set_pr(pr_url)"]
    H --> I["apply_repo_settings(pr_url)"]
    I --> J["Fetch .pr_agent.toml from Repo"]
    J --> K["Update get_settings() via Dynaconf"]
    K --> L["Ready for Tool Execution"]
```
**Sources:** [pr_agent/git_providers/utils.py:14-30](), [pr_agent/git_providers/github_provider.py:33-55](), [pr_agent/git_providers/git_provider.py:74-74]()

---

## Implementation Comparison

| Feature | GitHub | GitLab | Bitbucket Cloud |
| :--- | :--- | :--- | :--- |
| **Library** | `PyGithub` [github_provider.py:14]() | `python-gitlab` [gitlab_provider.py:8]() | `atlassian-python-api` [bitbucket_provider.py:8]() |
| **Auth Types** | App, PAT [github_provider.py:36]() | OAuth, Private Token [gitlab_provider.py:42]() | Basic, Bearer [bitbucket_provider.py:34]() |
| **Max Comment Size** | 65,000 chars [github_provider.py:39]() | 65,000 chars [gitlab_provider.py:66]() | 31,000 chars [bitbucket_provider.py:64]() |
| **Persistent Comments** | Supported | Supported [gitlab_provider.py:72]() | Supported [bitbucket_provider.py:71]() |
| **Submodule Logic** | Standard | Custom Expansion [gitlab_provider.py:81]() | Standard |
| **SSL Management** | `get_git_ssl_env` | `GITLAB.SSL_VERIFY` [gitlab_provider.py:37]() | `get_git_ssl_env` |

**Sources:** [pr_agent/git_providers/github_provider.py:39-42](), [pr_agent/git_providers/gitlab_provider.py:37-66](), [pr_agent/git_providers/bitbucket_provider.py:34-64](), [pr_agent/git_providers/git_provider.py:15-15]()

---

## Code Entity Mapping: Diff Retrieval

This diagram bridges the natural language concept of "Diff Retrieval" to the specific classes and functions used across providers.

### Diff Processing Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        R["Retrieve Diff"]
        V["Validate Lines"]
        F["Filter Files"]
    end

    subgraph "Code Entity Space"
        GP["GitProvider (ABC)"]
        GHP["GithubProvider.get_diff_files()"]
        GLP["GitLabProvider._set_merge_request()"]
        BP["BitbucketProvider.set_pr()"]
        UTIL["find_line_number_of_relevant_line_in_file()"]
        FILT["filter_ignored()"]
    end

    R --> GP
    GP --> GHP
    GP --> GLP
    GP --> BP
    V --> UTIL
    F --> FILT
```
**Sources:** [pr_agent/git_providers/git_provider.py:74-74](), [pr_agent/git_providers/github_provider.py:48-52](), [pr_agent/git_providers/gitlab_provider.py:75-75](), [pr_agent/git_providers/bitbucket_provider.py:76-76](), [pr_agent/algo/utils.py:23-23](), [pr_agent/algo/file_filter.py:18-18]()

---

# Page: Azure DevOps, Bitbucket Server & Other Providers

# Azure DevOps, Bitbucket Server & Other Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/git_providers/__init__.py](pr_agent/git_providers/__init__.py)
- [pr_agent/git_providers/azuredevops_provider.py](pr_agent/git_providers/azuredevops_provider.py)
- [pr_agent/git_providers/bitbucket_server_provider.py](pr_agent/git_providers/bitbucket_server_provider.py)
- [pr_agent/git_providers/codecommit_client.py](pr_agent/git_providers/codecommit_client.py)
- [pr_agent/git_providers/codecommit_provider.py](pr_agent/git_providers/codecommit_provider.py)
- [pr_agent/git_providers/gerrit_provider.py](pr_agent/git_providers/gerrit_provider.py)
- [pr_agent/git_providers/gitea_provider.py](pr_agent/git_providers/gitea_provider.py)
- [pr_agent/git_providers/local_git_provider.py](pr_agent/git_providers/local_git_provider.py)
- [pr_agent/servers/azuredevops_server_webhook.py](pr_agent/servers/azuredevops_server_webhook.py)
- [pr_agent/servers/bitbucket_server_webhook.py](pr_agent/servers/bitbucket_server_webhook.py)
- [pr_agent/servers/gerrit_server.py](pr_agent/servers/gerrit_server.py)
- [pr_agent/servers/gitea_app.py](pr_agent/servers/gitea_app.py)
- [tests/e2e_tests/test_gitea_app.py](tests/e2e_tests/test_gitea_app.py)
- [tests/unittest/test_bitbucket_provider.py](tests/unittest/test_bitbucket_provider.py)
- [tests/unittest/test_codecommit_client.py](tests/unittest/test_codecommit_client.py)
- [tests/unittest/test_codecommit_provider.py](tests/unittest/test_codecommit_provider.py)
- [tests/unittest/test_find_line_number_of_relevant_line_in_file.py](tests/unittest/test_find_line_number_of_relevant_line_in_file.py)
- [tests/unittest/test_gitea_provider.py](tests/unittest/test_gitea_provider.py)

</details>



This page provides a detailed technical overview of the specialized Git provider implementations in PR-Agent. While the core logic remains consistent across platforms, these providers handle unique authentication mechanisms, specific API structures (such as Azure DevOps' thread-based commenting), and environment-specific constraints (such as Local Git or Gerrit's SSH bridge).

## Azure DevOps Provider

The `AzureDevopsProvider` [pr_agent/git_providers/azuredevops_provider.py:35]() integrates PR-Agent with Azure Repos. It leverages the `azure-devops` Python SDK to manage Pull Requests and integrates with Azure Boards for work item tracking.

### Commenting and Thread Management
Unlike GitHub's flat comment structure, Azure DevOps uses a hierarchical `CommentThread` model [pr_agent/git_providers/azuredevops_provider.py:26](). 
- **Code Suggestions**: Published by creating a `CommentThread` [pr_agent/git_providers/azuredevops_provider.py:85]() with a specific `CommentThreadContext` [pr_agent/git_providers/azuredevops_provider.py:80]() that defines the `file_path` and line ranges (`right_file_start`, `right_file_end`) [pr_agent/git_providers/azuredevops_provider.py:81-83]().
- **Thread Status**: The provider can set the status of a thread (e.g., "closed", "active") based on the `default_comment_status` configuration [pr_agent/git_providers/azuredevops_provider.py:62]().

### Authentication
The provider supports multiple authentication flows:
1. **Personal Access Token (PAT)**: Using `BasicAuthentication` [pr_agent/git_providers/azuredevops_provider.py:30]().
2. **Managed Identity / CLI**: Using `DefaultAzureCredential` [pr_agent/git_providers/azuredevops_provider.py:29]() from the `azure-identity` package, which is particularly useful for deployments within Azure infrastructure.

### Work Item Integration
The provider utilizes `WorkItemTrackingClient` [pr_agent/git_providers/azuredevops_provider.py:27]() to interact with Azure Boards, allowing the agent to correlate Pull Requests with specific tasks or bugs.

### Data Flow: Azure DevOps Webhook to Provider
The following diagram illustrates how an incoming webhook is processed and mapped to the provider's internal methods.

**Diagram: Azure DevOps Request Flow**
```mermaid
sequenceDiagram
    participant ADO as "Azure DevOps Server"
    participant WH as "azuredevops_server_webhook.py"
    participant AG as "PRAgent"
    participant PROV as "AzureDevopsProvider"

    ADO->>WH: POST /webhook (git.pullrequest.created)
    WH->>AG: handle_request(pr_url, command)
    AG->>PROV: set_pr(pr_url)
    PROV->>PROV: _parse_pr_url()
    PROV->>PROV: _get_pr()
    AG->>PROV: publish_comment(body)
    PROV->>ADO: create_thread(comment_thread)
```
Sources: [pr_agent/servers/azuredevops_server_webhook.py:118-128](), [pr_agent/git_providers/azuredevops_provider.py:35-55]()

---

## Bitbucket Server Provider

The `BitbucketServerProvider` [pr_agent/git_providers/bitbucket_server_provider.py:24]() is designed for on-premise Bitbucket instances (formerly Stash). It differs significantly from the Bitbucket Cloud provider in its API structure and diff handling.

### Version-Aware Diffing
Bitbucket Server's API capabilities vary by version. The provider detects the version via `rest/api/1.0/application-properties` [pr_agent/git_providers/bitbucket_server_provider.py:64]().
- **Merge-Base Diffing**: For versions >= 8.16, the provider can use specific logic to find the merge-base to ensure the diff accurately reflects changes against the target branch's base [tests/unittest/test_bitbucket_provider.py:68-72]().
- **Manual Diffing**: The provider calculates unified diffs using `difflib.unified_diff` [pr_agent/git_providers/bitbucket_server_provider.py:134]() to ensure compatibility for the LLM when publishing code suggestions [pr_agent/git_providers/bitbucket_server_provider.py:122-143]().

### Suggestion Formatting
Bitbucket Server does not natively support GitHub-style "committable suggestions." The provider converts these into standard Markdown diff blocks within the comment body using regex substitution [pr_agent/git_providers/bitbucket_server_provider.py:138-140]().

Sources: [pr_agent/git_providers/bitbucket_server_provider.py:24-66](), [tests/unittest/test_bitbucket_provider.py:19-32](), [pr_agent/git_providers/bitbucket_server_provider.py:122-143]()

---

## Gerrit Provider

The `GerritProvider` [pr_agent/git_providers/gerrit_provider.py:175]() operates as a bridge between the Gerrit Code Review system and PR-Agent. Because Gerrit does not follow standard PR patterns, this provider uses a "mimic" approach.

### Implementation Details
- **SSH/CLI Bridge**: It communicates with Gerrit primarily via `ssh` commands [pr_agent/git_providers/gerrit_provider.py:76-84](). Key operations include `gerrit review` for adding messages and `gerrit query` for listing comments [pr_agent/git_providers/gerrit_provider.py:87-99]().
- **Local Workspace**: It clones the repository to a temporary directory and fetches the specific `refspec` to generate diffs locally using the standard Git CLI [pr_agent/git_providers/gerrit_provider.py:102-109]().
- **Markdown Adaptation**: Since Gerrit's web UI often lacks full Markdown support, `adopt_to_gerrit_message` [pr_agent/git_providers/gerrit_provider.py:112]() strips certain formatting (like `<details>` or `<summary>` tags) to ensure readability [pr_agent/git_providers/gerrit_provider.py:117-122]().

Sources: [pr_agent/git_providers/gerrit_provider.py:175-198](), [pr_agent/servers/gerrit_server.py:35-49](), [pr_agent/git_providers/gerrit_provider.py:73-100]()

---

## AWS CodeCommit Provider

The `CodeCommitProvider` [pr_agent/git_providers/codecommit_provider.py:53]() provides integration with AWS CodeCommit using the `boto3` library via a specialized `CodeCommitClient` [pr_agent/git_providers/codecommit_provider.py:59]().

### Key Components
- **CodeCommitClient**: Wraps `boto3` calls for retrieving differences between commits [pr_agent/git_providers/codecommit_provider.py:94]() and publishing comments [pr_agent/git_providers/codecommit_provider.py:178]().
- **File Handling**: Uses `CodeCommitFile` [pr_agent/git_providers/codecommit_provider.py:32]() to track blob IDs for both "before" and "after" states of a file to retrieve content for diff generation [pr_agent/git_providers/codecommit_provider.py:123-132]().
- **Formatting**: Includes helpers to strip HTML from Markdown [pr_agent/git_providers/codecommit_provider.py:174]() and add additional newlines [pr_agent/git_providers/codecommit_provider.py:175]() to satisfy CodeCommit's specific rendering engine.

Sources: [pr_agent/git_providers/codecommit_provider.py:53-86](), [pr_agent/git_providers/codecommit_provider.py:88-157]()

---

## Local Git Provider

The `LocalGitProvider` [pr_agent/git_providers/local_git_provider.py:23]() allows PR-Agent to run on local uncommitted changes or between two local branches without requiring a remote host.

### Mechanics
- **PullRequestMimic**: Creates a mock PR object containing the title and diff files [pr_agent/git_providers/local_git_provider.py:13-20]().
- **GitPython**: Uses the `git.Repo` [pr_agent/git_providers/local_git_provider.py:5]() class to interact with the local `.git` directory [pr_agent/git_providers/local_git_provider.py:36]().
- **Diff Logic**: Calculates the diff between the current `HEAD` and the `merge_base` of the target branch [pr_agent/git_providers/local_git_provider.py:66-70]().
- **Output**: Instead of publishing to a web UI, it writes the `/describe` and `/review` outputs to local Markdown files defined in settings [pr_agent/git_providers/local_git_provider.py:112-121]().

**Diagram: Local Git Entity Mapping**
```mermaid
classDiagram
    class LocalGitProvider {
        +repo: Repo
        +target_branch_name: str
        +get_diff_files()
        +publish_description()
    }
    class PullRequestMimic {
        +title: str
        +diff_files: List
    }
    class FilePatchInfo {
        +patch: str
        +filename: str
        +edit_type: EDIT_TYPE
    }

    LocalGitProvider --> PullRequestMimic : creates
    PullRequestMimic --> FilePatchInfo : contains
    LocalGitProvider ..> Repo : uses GitPython
```
Sources: [pr_agent/git_providers/local_git_provider.py:23-45](), [pr_agent/algo/types.py:7](), [pr_agent/git_providers/local_git_provider.py:65-98]()

---

## Comparison of Provider Capabilities

| Feature | Azure DevOps | Bitbucket Server | Gerrit | CodeCommit | Local Git |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Inline Comments** | Supported (Threads) [35] | Supported [24] | Supported (Patchset) [175] | Not Supported [73] | Not Supported [59] |
| **Labels** | Supported [129] | Supported [274] | Not Supported [211] | Not Supported [73] | Not Supported [59] |
| **Authentication** | PAT / Managed ID [30] | PAT / User+Pass [40] | SSH / User [183] | AWS IAM (boto3) [59] | N/A |
| **Diff Retrieval** | API-based [185] | API (Version aware) [182] | Local Git CLI [59] | API-based [103] | Local Git CLI [65] |

Sources: [pr_agent/git_providers/azuredevops_provider.py:153](), [pr_agent/git_providers/bitbucket_server_provider.py:302](), [pr_agent/git_providers/gerrit_provider.py:211](), [pr_agent/git_providers/codecommit_provider.py:73](), [pr_agent/git_providers/local_git_provider.py:59]()

---

# Page: Webhook Servers & Deployment

# Webhook Servers & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.github_action](Dockerfile.github_action)
- [action.yaml](action.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/docs/usage-guide/additional_configurations.md](docs/docs/usage-guide/additional_configurations.md)
- [github_action/entrypoint.sh](github_action/entrypoint.sh)
- [pr_agent/secret_providers/__init__.py](pr_agent/secret_providers/__init__.py)
- [pr_agent/servers/bitbucket_app.py](pr_agent/servers/bitbucket_app.py)
- [pr_agent/servers/github_app.py](pr_agent/servers/github_app.py)
- [pr_agent/servers/gitlab_webhook.py](pr_agent/servers/gitlab_webhook.py)
- [pr_agent/servers/gunicorn_config.py](pr_agent/servers/gunicorn_config.py)

</details>



This page provides a high-level overview of how PR-Agent operates as a persistent service. PR-Agent can be deployed in several server-side modes, primarily as a **FastAPI-based webhook server** that listens for events from Git providers (GitHub, GitLab, Bitbucket, etc.), or as a **polling daemon** for environments where webhooks are not feasible.

## Deployment Architecture

PR-Agent is designed to be cloud-native and containerized. The core logic is decoupled from the entrypoint, allowing the same codebase to run as a long-lived server, a serverless function, or a CI/CD action.

### Server-to-Code Mapping
The following diagram illustrates how external webhook events are routed through specific server implementations to the core `PRAgent` logic.

**Webhook Routing & Logic Flow**
```mermaid
graph TD
    subgraph "External_Events"
        GH["GitHub Webhook"]
        GL["GitLab Webhook"]
        BB["Bitbucket Webhook"]
    end

    subgraph "Server_Layer_FastAPI"
        GHS["github_app.py"]
        GLS["gitlab_webhook.py"]
        BBS["bitbucket_app.py"]
    end

    subgraph "Core_Logic"
        Agent["PRAgent.handle_request()"]
        Config["get_settings()"]
    end

    GH -->|"/api/v1/github_webhooks"| GHS
    GL -->|"POST /"| GLS
    BB -->|"POST /"| BBS

    GHS -->|"async_tasks.add_task"| Agent
    GLS -->|"BackgroundTasks"| Agent
    BBS -->|"BackgroundTasks"| Agent
    
    Agent -.->|"reads"| Config
```
**Sources:**
- [pr_agent/servers/github_app.py:38-54]() — GitHub webhook route definition and background task dispatch.
- [pr_agent/servers/gitlab_webhook.py:30-38]() — GitLab request handling and `PRAgent` invocation.
- [pr_agent/servers/bitbucket_app.py:139-166]() — Bitbucket command processing and settings application.
- [pr_agent/agent/pr_agent.py:1-20]() — Core request dispatcher.

## Supported Deployment Modes

PR-Agent supports multiple infrastructure targets via specialized entrypoints and Docker stages defined in the project's [docker/Dockerfile:1-50]().

### 1. Webhook Servers (FastAPI)
The most common deployment is a self-hosted FastAPI server. These servers handle:
- **Authentication:** Verifying signatures using `verify_signature` (HMAC for GitHub [pr_agent/servers/github_app.py:69-74]()) or JWT for Bitbucket Cloud [pr_agent/servers/bitbucket_app.py:33-56]().
- **Event Routing:** Distinguishing between PR creation, comments, and code pushes.
- **Concurrency:** Managing push-trigger logic via `DefaultDictWithTimeout` to avoid redundant processing [pr_agent/servers/github_app.py:77-78]().

For details on platform-specific server logic, see **[GitHub, GitLab & Bitbucket Webhook Servers](#5.1)** and **[Azure DevOps, Bitbucket Server & Gerrit Servers](#5.2)**.

### 2. GitHub Action
PR-Agent can run as a standard GitHub Action. It is defined in [action.yaml:1-9]() and uses a dedicated Dockerfile [Dockerfile.github_action:1-15]().
- **Entrypoint:** The action executes [github_action/entrypoint.sh:1-3](), which runs the `github_action_runner.py`.

### 3. Serverless (AWS Lambda)
While not explicitly detailed in the top-level Dockerfile, the architecture supports serverless execution by wrapping the FastAPI `app` or using the CLI entrypoint [docker/Dockerfile:47-49]() within a Lambda-compatible container.

### 4. Polling Daemon
For users who cannot expose a public endpoint for webhooks, PR-Agent provides a polling mode for GitHub. It periodically checks for new events using the GitHub API.
- **Source:** [docker/Dockerfile:24-26]() defines the `github_polling` stage running `pr_agent/servers/github_polling.py`.

## Containerization & Execution

PR-Agent uses a multi-stage [docker/Dockerfile:1-50]() to produce optimized images for different environments. Production deployments typically use **Gunicorn** with **Uvicorn workers** to handle concurrent asynchronous requests.

**Process Execution Hierarchy**
```mermaid
graph TD
    subgraph "Container_Runtime"
        Guni["gunicorn_config.py"]
        Worker["uvicorn.workers.UvicornWorker"]
        App["github_app.py:app"]
    end

    Guni -->|"configures"| Worker
    Worker -->|"serves"| App
    App -->|"calls"| AgentClass["PRAgent()"]
```

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Gunicorn Config** | [pr_agent/servers/gunicorn_config.py:1-192]() | Defines worker counts, timeouts (240s), and binding [pr_agent/servers/gunicorn_config.py:74-81](). |
| **FastAPI App** | [pr_agent/servers/github_app.py:35-39]() | Defines the `app` and `router` for GitHub App deployments. |
| **CLI Entrypoint** | [docker/Dockerfile:47-49]() | Used for local execution and GitHub Actions via `pr_agent/cli.py`. |

**Sources:**
- [docker/Dockerfile:12-14]() — GitHub App image stage using Gunicorn.
- [pr_agent/servers/gunicorn_config.py:74-81]() — Worker and timeout configuration.

## Infrastructure Integration

### Secret Management
Servers can integrate with cloud secret managers to retrieve sensitive tokens at runtime. The `get_secret_provider` function [pr_agent/secret_providers/__init__.py:4-24]() supports:
- **Google Cloud Storage**
- **AWS Secrets Manager**

### Identity Verification
Webhook servers use identity providers to verify if a user is eligible to trigger PR-Agent commands [pr_agent/servers/github_app.py:117-122](). This ensures that only authorized contributors can consume AI tokens based on `Eligibility` status [pr_agent/identity_providers/identity_provider.py:1-25]().

---

## Child Pages

- **[GitHub, GitLab & Bitbucket Webhook Servers](#5.1)**: Deep dive into the FastAPI implementations for major SaaS Git platforms.
- **[Azure DevOps, Bitbucket Server & Gerrit Servers](#5.2)**: Details on self-hosted Git providers and the polling daemon.
- **[Docker, Lambda & GitHub Action Deployment](#5.3)**: Technical guide for CI/CD workflows, Docker targets, and serverless configuration.

---

# Page: GitHub, GitLab & Bitbucket Webhook Servers

# GitHub, GitLab & Bitbucket Webhook Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/usage-guide/additional_configurations.md](docs/docs/usage-guide/additional_configurations.md)
- [pr_agent/identity_providers/__init__.py](pr_agent/identity_providers/__init__.py)
- [pr_agent/identity_providers/default_identity_provider.py](pr_agent/identity_providers/default_identity_provider.py)
- [pr_agent/identity_providers/identity_provider.py](pr_agent/identity_providers/identity_provider.py)
- [pr_agent/secret_providers/__init__.py](pr_agent/secret_providers/__init__.py)
- [pr_agent/servers/atlassian-connect-qodo-merge.json](pr_agent/servers/atlassian-connect-qodo-merge.json)
- [pr_agent/servers/atlassian-connect.json](pr_agent/servers/atlassian-connect.json)
- [pr_agent/servers/bitbucket_app.py](pr_agent/servers/bitbucket_app.py)
- [pr_agent/servers/github_app.py](pr_agent/servers/github_app.py)
- [pr_agent/servers/gitlab_webhook.py](pr_agent/servers/gitlab_webhook.py)

</details>



The PR-Agent webhook servers are built using **FastAPI** and serve as the entry points for platform-specific events. These servers handle the reception of webhooks, request authentication, event validation, and the orchestration of automated commands. They transform platform-specific payloads into a unified format for the `PRAgent` orchestrator.

## Shared Infrastructure and Authentication

All webhook servers utilize common utilities for security and configuration management. Authentication mechanisms vary by platform to match their respective security models.

### Authentication Mechanisms
*   **GitHub**: Uses HMAC hex digests verified against a `webhook_secret` via the `verify_signature` utility [pr_agent/servers/github_app.py:69-73]().
*   **GitLab**: Utilizes a `secret_provider` to manage tokens and validates incoming requests against configured secrets [pr_agent/servers/gitlab_webhook.py:27-30]().
*   **Bitbucket Cloud**: Implements the **Atlassian Connect** lifecycle, utilizing **JWT** (JSON Web Tokens) for request signing and OAuth2 for bearer token acquisition [pr_agent/servers/bitbucket_app.py:33-56]().

### Request Flow and Identity
When a request is received, the servers use `starlette_context` to store request-scoped data such as the `installation_id` [pr_agent/servers/github_app.py:50-52](). They also consult an `IdentityProvider` to verify if the sender is eligible to trigger AI actions based on the provider and PR URL [pr_agent/identity_providers/identity_provider.py:12-14]().

### Diagram: Webhook Authentication and Routing
This diagram shows how a raw HTTP request is authenticated and routed to the `PRAgent` orchestrator.

```mermaid
graph TD
    subgraph "Request Entry"
        A["HTTP POST Request"] --> B["FastAPI APIRouter"]
    end

    subgraph "Authentication Layer"
        B -- "GitHub" --> C["verify_signature (HMAC)"]
        B -- "Bitbucket" --> D["get_bearer_token (JWT)"]
        B -- "GitLab" --> E["get_secret_provider"]
    end

    subgraph "Logic & Dispatch"
        C & D & E --> F["apply_repo_settings"]
        F --> G["get_identity_provider"]
        G --> H["verify_eligibility"]
        H -- "Eligible" --> I["PRAgent.handle_request"]
    end

    style I stroke-width:4px
```
**Sources:** [pr_agent/servers/github_app.py:38-74](), [pr_agent/servers/bitbucket_app.py:33-56](), [pr_agent/servers/gitlab_webhook.py:30-38](), [pr_agent/identity_providers/identity_provider.py:12-14](), [pr_agent/servers/utils.py:25-25]().

---

## GitHub App Server

The GitHub App server [pr_agent/servers/github_app.py:1-35]() is a robust implementation supporting fine-grained event handling for PR lifecycle changes and comments.

### Key Event Handlers
*   **`handle_github_webhooks`**: The main endpoint `/api/v1/github_webhooks` that receives payloads and offloads them to `BackgroundTasks` to ensure quick response times to GitHub [pr_agent/servers/github_app.py:38-54]().
*   **`handle_new_pr_opened`**: Triggers when a PR is `opened`, `reopened`, or `ready_for_review`. It executes the commands defined in `github_app.pr_commands` [pr_agent/servers/github_app.py:124-143]().
*   **`handle_comments_on_pr`**: Parses PR comments. If a comment starts with `/`, it is treated as a command. It includes specialized logic for `/ask` on specific code lines (line comments) [pr_agent/servers/github_app.py:80-123]().

### Push Trigger Concurrency Logic
To prevent redundant AI processing when multiple commits are pushed in rapid succession, the server uses a `DefaultDictWithTimeout` and `asyncio.locks.Condition` to track pending tasks [pr_agent/servers/github_app.py:77-78](). This logic ensures the agent waits for a quiet period (TTL) before running commands on the latest state of the PR.

**Sources:** [pr_agent/servers/github_app.py:38-143](), [pr_agent/servers/utils.py:25-25]().

---

## GitLab Webhook Server

The GitLab server handles Merge Request (MR) events and Note (comment) events with extensive filtering.

### MR Filtering Logic
GitLab logic includes several helper functions to filter out noise and automated actions:
*   **`is_bot_user`**: Filters events triggered by common bot name indicators like `codium` or `_bot` [pr_agent/servers/gitlab_webhook.py:63-73]().
*   **`is_draft`**: Checks if the MR is marked as a draft/WIP to avoid premature reviews [pr_agent/servers/gitlab_webhook.py:75-85]().
*   **`should_process_pr_logic`**: A comprehensive filter checking against `IGNORE_REPOSITORIES`, `IGNORE_PR_AUTHORS`, `IGNORE_PR_LABELS`, and specific branch patterns [pr_agent/servers/gitlab_webhook.py:111-158]().

### Command Execution
Automated commands are managed by `_perform_commands_gitlab`, which iterates through the `gitlab.pr_commands` list in the configuration, updating settings dynamically for each command using `update_settings_from_args` [pr_agent/servers/gitlab_webhook.py:39-61]().

**Sources:** [pr_agent/servers/gitlab_webhook.py:39-158](), [pr_agent/algo/utils.py:16-16]().

---

## Bitbucket Cloud App

The Bitbucket implementation is designed as an **Atlassian Connect** app, requiring specific lifecycle management.

### App Lifecycle and Manifest
The server serves a dynamic `atlassian-connect.json` manifest at the root `/` path [pr_agent/servers/bitbucket_app.py:61-71](). This manifest defines the app's metadata, authentication type (JWT), and webhook subscriptions [pr_agent/servers/atlassian-connect.json:1-38]().

### Push Validation Logic
Bitbucket often triggers `pullrequest:updated` for various metadata changes. The server uses `_validate_time_from_last_commit_to_pr_update` to ensure that a push trigger only executes if the PR update timestamp is within 15 seconds of the last commit timestamp [pr_agent/servers/bitbucket_app.py:86-137](). This avoids redundant runs on metadata-only updates.

**Sources:** [pr_agent/servers/bitbucket_app.py:61-137](), [pr_agent/servers/atlassian-connect.json:1-38]().

---

## Entity Mapping: Natural Language to Code

This diagram maps system concepts described in documentation to their specific implementation classes and functions.

### Diagram: System Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Webhook Signature Verification"]
        N2["Automated Commands"]
        N3["User Eligibility"]
        N4["App Lifecycle"]
        N5["Line Comment Handling"]
    end

    subgraph "Code Entity Space"
        C1["verify_signature() in utils.py"]
        C2["_perform_auto_commands_github()"]
        C3["_perform_commands_gitlab()"]
        C4["IdentityProvider.verify_eligibility()"]
        C5["handle_manifest() in bitbucket_app.py"]
        C6["handle_line_comments() in github_app.py"]
    end

    N1 --> C1
    N2 --> C2
    N2 --> C3
    N3 --> C4
    N4 --> C5
    N5 --> C6
```
**Sources:** [pr_agent/servers/utils.py:25-25](), [pr_agent/servers/github_app.py:141-141](), [pr_agent/servers/gitlab_webhook.py:39-39](), [pr_agent/identity_providers/identity_provider.py:12-14](), [pr_agent/servers/bitbucket_app.py:61-62](), [pr_agent/servers/github_app.py:107-107]().

---

## Summary of Webhook Routes

| Platform | Primary Webhook Endpoint | Authentication | Auto-Command Logic |
| :--- | :--- | :--- | :--- |
| **GitHub** | `/api/v1/github_webhooks` | HMAC SHA256 [github_app.py:73]() | `_perform_auto_commands_github` [github_app.py:141]() |
| **GitLab** | Route via `APIRouter` | Secret Provider [gitlab_webhook.py:27]() | `_perform_commands_gitlab` [gitlab_webhook.py:39]() |
| **Bitbucket** | `/webhook` (from manifest) | JWT [bitbucket_app.py:48]() | `_perform_commands_bitbucket` [bitbucket_app.py:139]() |

**Sources:** [pr_agent/servers/github_app.py:38-74](), [pr_agent/servers/gitlab_webhook.py:25-40](), [pr_agent/servers/bitbucket_app.py:29-140](), [pr_agent/servers/atlassian-connect.json:30-30]().

---

# Page: Azure DevOps, Bitbucket Server & Gerrit Servers

# Azure DevOps, Bitbucket Server & Gerrit Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/git_providers/azuredevops_provider.py](pr_agent/git_providers/azuredevops_provider.py)
- [pr_agent/git_providers/bitbucket_server_provider.py](pr_agent/git_providers/bitbucket_server_provider.py)
- [pr_agent/git_providers/codecommit_provider.py](pr_agent/git_providers/codecommit_provider.py)
- [pr_agent/git_providers/gerrit_provider.py](pr_agent/git_providers/gerrit_provider.py)
- [pr_agent/git_providers/local_git_provider.py](pr_agent/git_providers/local_git_provider.py)
- [pr_agent/servers/azuredevops_server_webhook.py](pr_agent/servers/azuredevops_server_webhook.py)
- [pr_agent/servers/bitbucket_server_webhook.py](pr_agent/servers/bitbucket_server_webhook.py)
- [pr_agent/servers/gerrit_server.py](pr_agent/servers/gerrit_server.py)
- [pr_agent/servers/utils.py](pr_agent/servers/utils.py)
- [tests/unittest/test_bitbucket_provider.py](tests/unittest/test_bitbucket_provider.py)

</details>



This page documents the implementation and data flow for the specialized webhook servers and provider integrations supporting Azure DevOps (ADO), Bitbucket Server (on-premises), and Gerrit. These integrations often involve distinct authentication mechanisms (Basic Auth, Bearer tokens), specific API versions, or bridge-based architectures (SSH/CLI for Gerrit).

## Azure DevOps Server Webhook

The Azure DevOps webhook server is implemented using FastAPI and handles events such as Pull Request creation and comments.

### Implementation Details
- **Entrypoint**: `pr_agent/servers/azuredevops_server_webhook.py` [pr_agent/servers/azuredevops_server_webhook.py:32]()
- **Authentication**: Supports HTTP Basic Authentication via `HTTPBasicCredentials`. Credentials are verified using `secrets.compare_digest` against configured `webhook_username` and `webhook_password` [pr_agent/servers/azuredevops_server_webhook.py:80-91]().
- **Event Handling**: 
    - `git.pullrequest.created`: Triggers automatic commands (e.g., `/describe`, `/review`) as defined in the `azure_devops_server.pr_commands` configuration [pr_agent/servers/azuredevops_server_webhook.py:119-128]().
    - `ms.vss-code.git-pullrequest-comment-event`: Detects commands in PR comments using the `available_commands_rgx` [pr_agent/servers/azuredevops_server_webhook.py:129-138]().
- **Line Comments**: The `handle_line_comment` function transforms `/ask` comments on specific code lines into `/ask_line` requests by extracting `CommentThreadContext` (file path and line ranges) from the `AzureDevopsProvider` [pr_agent/servers/azuredevops_server_webhook.py:54-76]().

### Data Flow: ADO Webhook to Agent
The diagram below illustrates how an incoming webhook from Azure DevOps is processed and converted into an agent request.

| Title: Azure DevOps Webhook Data Flow |
| :--- |
| ```mermaid
graph TD
    A["ADO Webhook Event"] --> B["handle_webhook()"]
    B --> C{"authorize()"}
    C -- "Fail" --> D["401 Unauthorized"]
    C -- "Success" --> E{"Event Type?"}
    E -- "git.pullrequest.created" --> F["_perform_commands_azure()"]
    E -- "git-pullrequest-comment-event" --> G["handle_request_comment()"]
    G --> H["handle_line_comment()"]
    H --> I["PRAgent.handle_request()"]
    F --> I
``` |
Sources: [pr_agent/servers/azuredevops_server_webhook.py:38-53](), [pr_agent/servers/azuredevops_server_webhook.py:118-150]()

---

## Bitbucket Server Webhook

The Bitbucket Server webhook handles on-premises Bitbucket instances. It includes robust filtering logic to prevent processing unwanted PRs.

### Implementation Details
- **Entrypoint**: `pr_agent/servers/bitbucket_server_webhook.py` [pr_agent/servers/bitbucket_server_webhook.py:26]()
- **Signature Verification**: Uses `verify_signature` to validate the `x-hub-signature` header against the `BITBUCKET_SERVER.WEBHOOK_SECRET` [pr_agent/servers/bitbucket_server_webhook.py:136-144]().
- **PR Filtering**: The `should_process_pr_logic` function implements several layers of filtering [pr_agent/servers/bitbucket_server_webhook.py:44-124]():
    - **Repository/Author Ignore**: Checks against `CONFIG.IGNORE_REPOSITORIES` and `CONFIG.IGNORE_PR_AUTHORS` regex lists [pr_agent/servers/bitbucket_server_webhook.py:68-79]().
    - **Branch Filtering**: Ignores specific source or target branches using `IGNORE_PR_SOURCE_BRANCHES` and `IGNORE_PR_TARGET_BRANCHES` [pr_agent/servers/bitbucket_server_webhook.py:90-100]().
    - **Folder-based Filtering**: If `allow_only_specific_folders` is set, it initializes a `BitbucketServerProvider` to fetch changed files via `provider.get_files()` and ignores the PR if no changes intersect with the allowed folders [pr_agent/servers/bitbucket_server_webhook.py:103-120]().

### Bitbucket Server Provider
The `BitbucketServerProvider` handles the communication with the Bitbucket API. A key feature is its version-aware diffing logic. For Bitbucket Server versions >= 8.16, it can use a specific `merge-base` API to calculate diffs accurately [pr_agent/git_providers/bitbucket_server_provider.py:63-66]().

Sources: [pr_agent/servers/bitbucket_server_webhook.py:44-124](), [pr_agent/git_providers/bitbucket_server_provider.py:24-66]()

---

## Gerrit Server & Provider

Gerrit integration is unique because it relies on a bridge between the PR-Agent and the Gerrit server using SSH commands and local Git operations.

### Implementation Details
- **GerritProvider**: Located in `pr_agent/git_providers/gerrit_provider.py` [pr_agent/git_providers/gerrit_provider.py:175]().
- **SSH/CLI Bridge**: Instead of a pure REST API, it uses `subprocess` via the `_call` utility [pr_agent/git_providers/gerrit_provider.py:22-30]() to call `git` and `ssh` commands:
    - `add_comment`: Calls `ssh -p port auth@host gerrit review --message ...` [pr_agent/git_providers/gerrit_provider.py:73-84]().
    - `list_comments`: Calls `ssh -p port auth@host gerrit query --comments ...` [pr_agent/git_providers/gerrit_provider.py:87-99]().
- **Local Workspace**: The provider creates a temporary directory and clones the repository locally using `prepare_repo` to generate diffs and process files [pr_agent/git_providers/gerrit_provider.py:102-109]().
- **Markdown Adaptation**: Since Gerrit's web UI has limited markdown support, `adopt_to_gerrit_message` strips certain markdown tags (like `<details>`, `<summary>`) and converts headers to plain text [pr_agent/git_providers/gerrit_provider.py:112-135]().

### Gerrit Architecture Diagram
The diagram below shows the interaction between the `GerritProvider` and the external Gerrit server via CLI tools.

| Title: Gerrit Provider SSH/CLI Bridge |
| :--- |
| ```mermaid
graph LR
    subgraph "pr_agent/git_providers/gerrit_provider.py"
        GP["GerritProvider"]
        RPM["prepare_repo()"]
        AC["add_comment()"]
        LC["list_comments()"]
    end
    
    subgraph "Local Environment"
        GIT["git CLI"]
        SSH["ssh CLI"]
        TEMP["mkdtemp() Workspace"]
    end
    
    subgraph "Remote Gerrit Server"
        GS["Gerrit SSH Daemon"]
        GR["Git Repository"]
    end

    GP --> RPM
    RPM --> GIT
    GIT -- "clone/fetch" --> GR
    GP --> AC
    GP --> LC
    AC --> SSH
    LC --> SSH
    SSH -- "gerrit review/query" --> GS
    GP --> TEMP
``` |
Sources: [pr_agent/git_providers/gerrit_provider.py:22-32](), [pr_agent/git_providers/gerrit_provider.py:73-84](), [pr_agent/git_providers/gerrit_provider.py:87-99](), [pr_agent/git_providers/gerrit_provider.py:102-109]()

---

## GitHub Polling Daemon

For environments where webhooks cannot be received (e.g., behind a firewall), PR-Agent provides a polling mechanism. While the primary logic for GitHub is handled by the `GithubProvider`, the entrypoint for polling is managed within the agent's orchestrator layer.

- **Implementation**: The `PRAgent` class handles the request lifecycle regardless of whether the trigger was a webhook or a poll result [pr_agent/agent/pr_agent.py:18]().
- **Data Flow**: The polling daemon periodically queries the Git provider for new events, filters them, and passes valid PR URLs and commands to `PRAgent.handle_request()`.

---

## Provider Configuration Summary

| Provider | Authentication | Key Classes | Unique Logic |
| :--- | :--- | :--- | :--- |
| **Azure DevOps** | Basic / PAT / Azure Identity | `AzureDevopsProvider` [pr_agent/git_providers/azuredevops_provider.py:35]() | `CommentThreadContext` for line-level positioning [pr_agent/git_providers/azuredevops_provider.py:80-83](). |
| **Bitbucket Server** | Bearer Token / Basic | `BitbucketServerProvider` [pr_agent/git_providers/bitbucket_server_provider.py:24]() | Version-specific diffing logic for 2-way vs 3-way diffs [pr_agent/git_providers/bitbucket_server_provider.py:63-66](). |
| **Gerrit** | SSH Keys | `GerritProvider` [pr_agent/git_providers/gerrit_provider.py:175]() | Local repository cloning and SSH-based command execution [pr_agent/git_providers/gerrit_provider.py:191-193](). |
| **AWS CodeCommit** | Boto3 / AWS CLI | `CodeCommitProvider` [pr_agent/git_providers/codecommit_provider.py:53]() | Uses `CodeCommitClient` to fetch differences between commit SHAs [pr_agent/git_providers/codecommit_provider.py:94-100](). |
| **Local Git** | N/A (Filesystem) | `LocalGitProvider` [pr_agent/git_providers/local_git_provider.py:23]() | Mimics PR behavior using local `git.Repo` diffs between branches [pr_agent/git_providers/local_git_provider.py:65-98](). |

Sources: [pr_agent/git_providers/azuredevops_provider.py:35](), [pr_agent/git_providers/bitbucket_server_provider.py:24](), [pr_agent/git_providers/gerrit_provider.py:175](), [pr_agent/git_providers/codecommit_provider.py:53](), [pr_agent/git_providers/local_git_provider.py:23]()

---

# Page: Docker, Lambda & GitHub Action Deployment

# Docker, Lambda & GitHub Action Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-drafter.yml](.github/release-drafter.yml)
- [.github/workflows/build-and-test.yaml](.github/workflows/build-and-test.yaml)
- [.github/workflows/code_coverage.yaml](.github/workflows/code_coverage.yaml)
- [.github/workflows/e2e_tests.yaml](.github/workflows/e2e_tests.yaml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release-drafter.yml](.github/workflows/release-drafter.yml)
- [Dockerfile.github_action](Dockerfile.github_action)
- [Dockerfile.github_action_dockerhub](Dockerfile.github_action_dockerhub)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [action.yaml](action.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.lambda](docker/Dockerfile.lambda)
- [github_action/entrypoint.sh](github_action/entrypoint.sh)
- [pr_agent/servers/github_lambda_webhook.py](pr_agent/servers/github_lambda_webhook.py)
- [pr_agent/servers/gitlab_lambda_webhook.py](pr_agent/servers/gitlab_lambda_webhook.py)
- [pr_agent/servers/gunicorn_config.py](pr_agent/servers/gunicorn_config.py)
- [scripts/set_pyproject_version.py](scripts/set_pyproject_version.py)

</details>



This section covers the containerization and deployment infrastructure of PR-Agent. The codebase supports multiple deployment targets including standard Docker containers for various webhook servers, AWS Lambda for serverless execution, and a dedicated GitHub Action runner.

## Multi-Stage Docker Architecture

The primary `Dockerfile` utilizes a multi-stage build process to optimize image size and provide specific entrypoints for different Git provider integrations.

### Base Layer and Dependencies
The build starts from `python:3.12.13-slim` [docker/Dockerfile:1](). It installs essential system packages like `git` and `curl` [docker/Dockerfile:3]() and resolves Python dependencies using `requirements.txt` and `pyproject.toml` [docker/Dockerfile:6-9](). The `PYTHONPATH` is set to `/app` to ensure internal modules are discoverable [docker/Dockerfile:10]().

### Service-Specific Stages
PR-Agent defines several stages, each corresponding to a specific deployment mode:

| Stage Name | Entrypoint / Command | Purpose |
| :--- | :--- | :--- |
| `github_app` | `gunicorn` with `UvicornWorker` [docker/Dockerfile:14]() | FastAPI server for GitHub App webhooks. |
| `bitbucket_app` | `pr_agent/servers/bitbucket_app.py` [docker/Dockerfile:18]() | Webhook server for Bitbucket Cloud. |
| `bitbucket_server_webhook` | `pr_agent/servers/bitbucket_server_webhook.py` [docker/Dockerfile:22]() | Webhook server for Bitbucket Server. |
| `gitlab_webhook` | `pr_agent/servers/gitlab_webhook.py` [docker/Dockerfile:30]() | Webhook server for GitLab. |
| `github_polling` | `pr_agent/servers/github_polling.py` [docker/Dockerfile:26]() | Daemon for polling GitHub instead of webhooks. |
| `azure_devops_webhook` | `pr_agent/servers/azuredevops_server_webhook.py` [docker/Dockerfile:34]() | Webhook server for Azure DevOps. |
| `gitea_app` | `gunicorn` [docker/Dockerfile:38]() | Webhook server for Gitea integrations. |
| `cli` | `pr_agent/cli.py` [docker/Dockerfile:49]() | Command-line interface entrypoint. |
| `test` | `pytest` [docker/Dockerfile:41-45]() | Development image including `requirements-dev.txt`. |

### Gunicorn Configuration
For production-grade webhook servers (e.g., `github_app` and `gitea_app`), PR-Agent uses `gunicorn` [docker/Dockerfile:14,38](). The configuration is managed via `pr_agent/servers/gunicorn_config.py`, which is explicitly passed using the `-c` flag [docker/Dockerfile:14]().

**Sources:** [docker/Dockerfile:1-50](), [pr_agent/servers/gunicorn_config.py:1-10]()

---

## AWS Lambda Deployment

PR-Agent provides a specialized `Dockerfile.lambda` for serverless deployment on AWS Lambda, using the Amazon Linux 2023-based Python 3.12 image.

### Lambda Container Structure
The Lambda image is based on `public.ecr.aws/lambda/python:3.12` [docker/Dockerfile.lambda:1](). It installs `gcc` and `git` via `dnf` [docker/Dockerfile.lambda:3-5]() and includes `mangum` [docker/Dockerfile.lambda:9](), an adapter that allows FastAPI applications to run in AWS Lambda by wrapping ASGI applications.

### Lambda Handlers
The deployment targets specific handlers for different providers:
*   **GitHub:** `pr_agent.servers.github_lambda_webhook.lambda_handler` [docker/Dockerfile.lambda:13]()
*   **GitLab:** `pr_agent.servers.gitlab_lambda_webhook.lambda_handler` [docker/Dockerfile.lambda:16]()

### Data Flow: Lambda Webhook Execution
The following diagram illustrates how an external webhook event is processed within the Lambda environment.

**Diagram: Lambda Request Lifecycle**
```mermaid
graph TD
    "APIGateway" -- "EventJSON" --> "LambdaRuntime"
    subgraph "AWS_Lambda_Container"
        "LambdaRuntime" -- "Invoke" --> "mangum_adapter"
        subgraph "PR_Agent_Logic"
            "mangum_adapter" -- "ASGI_Scope" --> "FastAPI_App[pr_agent.servers.github_lambda_webhook:app]"
            "FastAPI_App" --> "PRAgent_Dispatcher[pr_agent.agent.handler:PRAgent]"
        end
    end
    "PRAgent_Dispatcher" -- "Response" --> "APIGateway"
```

**Sources:** [docker/Dockerfile.lambda:1-19](), [pr_agent/servers/github_lambda_webhook.py:1-10](), [pr_agent/servers/gitlab_lambda_webhook.py:1-10]()

---

## GitHub Action Deployment

The GitHub Action implementation allows PR-Agent to run directly within a repository's CI/CD pipeline without maintaining a persistent server.

### action.yaml Configuration
The `action.yaml` file defines the action as a Docker-based action [action.yaml:7](). It references `Dockerfile.github_action_dockerhub` [action.yaml:8](), which is a lightweight wrapper around the published `github_action` image [Dockerfile.github_action_dockerhub:1]().

### Entrypoint Script
The `Dockerfile.github_action` copies a shell script `github_action/entrypoint.sh` to the root [Dockerfile.github_action:12]() and sets it as the container `ENTRYPOINT` [Dockerfile.github_action:14](). This script is responsible for:
1.  Extracting the GitHub event payload.
2.  Setting environment variables.
3.  Invoking `pr_agent/cli.py` with the appropriate commands.

### Image Tagging
The release process generates a specific tag for the action, such as `codiumai/pr-agent:0.11-github_action` [RELEASE_NOTES.md:8]().

**Sources:** [action.yaml:1-9](), [Dockerfile.github_action:1-15](), [Dockerfile.github_action_dockerhub:1](), [RELEASE_NOTES.md:1-10](), [github_action/entrypoint.sh:1-10]()

---

## CI/CD and Image Management

The repository uses GitHub Workflows to automate the building, testing, and distribution of these deployment artifacts.

### Build and Test Pipeline
The `build-and-test.yaml` workflow triggers on every push or pull request to the `main` branch [.github/workflows/build-and-test.yaml:3-9](). It performs the following steps:
1.  **Setup Docker Buildx:** Initializes the build engine [.github/workflows/build-and-test.yaml:21]().
2.  **Build Dev Docker:** Builds the `test` stage of the main `Dockerfile` [.github/workflows/build-and-test.yaml:34]().
3.  **Run Unit Tests:** Executes `pytest` inside the built container to verify code integrity [.github/workflows/build-and-test.yaml:39]().

### Code Coverage
The `code_coverage.yaml` workflow runs tests and generates a coverage report using `pytest-cov` [.github/workflows/code_coverage.yaml:40](). It extracts `coverage.xml` from the container using `docker cp` and uploads it to Codecov [.github/workflows/code_coverage.yaml:41-51]().

### End-to-End (E2E) Testing
The `e2e_tests.yaml` workflow validates the full integration between the Docker images and live Git providers. It runs provider-specific test suites:
*   `test_github_app.py` [.github/workflows/e2e_tests.yaml:35]()
*   `test_gitlab_webhook.py` [.github/workflows/e2e_tests.yaml:40]()
*   `test_bitbucket_app.py` [.github/workflows/e2e_tests.yaml:45]()

### Automated Publishing
The `publish.yml` workflow manages the release of Docker images to Docker Hub. It uses a matrix strategy to build and push images for all supported targets (CLI, GitHub App, Lambda, etc.) [.github/workflows/publish.yml:96-141]().

**Diagram: Image Build and Validation Pipeline**
```mermaid
graph LR
    "SourceCode" -- "Trigger" --> "GHA_Workflow[.github/workflows/build-and-test.yaml]"
    subgraph "Docker_Build_Process"
        "GHA_Workflow" -- "Target:test" --> "Docker_Build[docker build --target test]"
        "Docker_Build" -- "Artifact" --> "Test_Image[pragent/pr-agent:test]"
    end
    subgraph "Validation_Steps"
        "Test_Image" -- "Run" --> "Unit_Tests[pytest tests/unittest]"
        "Test_Image" -- "Run" --> "E2E_Tests[pytest tests/e2e_tests]"
    end
    "Unit_Tests" -- "Success" --> "Publish_Workflow[.github/workflows/publish.yml]"
    "Publish_Workflow" -- "Push" --> "DockerHub[pragent/pr-agent:latest]"
```

**Sources:** [.github/workflows/build-and-test.yaml:1-40](), [.github/workflows/code_coverage.yaml:1-54](), [.github/workflows/e2e_tests.yaml:1-46](), [.github/workflows/publish.yml:90-192]()

---

# Page: Core Abilities & Advanced Features

# Core Abilities & Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/core-abilities/compression_strategy.md](docs/docs/core-abilities/compression_strategy.md)
- [docs/docs/core-abilities/dynamic_context.md](docs/docs/core-abilities/dynamic_context.md)
- [docs/docs/core-abilities/interactivity.md](docs/docs/core-abilities/interactivity.md)
- [docs/docs/core-abilities/metadata.md](docs/docs/core-abilities/metadata.md)
- [docs/docs/core-abilities/self_reflection.md](docs/docs/core-abilities/self_reflection.md)
- [pr_agent/algo/git_patch_processing.py](pr_agent/algo/git_patch_processing.py)
- [pr_agent/algo/pr_processing.py](pr_agent/algo/pr_processing.py)
- [tests/unittest/test_extend_patch.py](tests/unittest/test_extend_patch.py)

</details>



The PR-Agent codebase implements several cross-cutting capabilities designed to optimize the interaction between raw Git data and Large Language Models (LLMs). These features ensure that the agent remains efficient, accurate, and interactive, even when dealing with massive pull requests or complex codebases.

This page provides a high-level overview of the mechanisms that enhance all tools in the PR-Agent suite.

## PR Compression & Token Management

Managing the "token budget" is critical for maintaining model performance and controlling costs. PR-Agent employs an adaptive compression strategy to ensure that large PRs can be processed without exceeding the `MAX_TOKENS` limits defined in the model registry.

Key components include:
*   **Token Budgeting**: Using `TokenHandler` to calculate the footprint of diffs and prompts against model limits [pr_agent/algo/token_handler.py:1]().
*   **Adaptive Compression**: When a PR is too large, `pr_generate_compressed_diff` prunes less relevant data, such as deletion-only hunks, to prioritize functional code changes [pr_agent/algo/pr_processing.py:81-82]().
*   **Threshold Management**: The system uses soft and hard thresholds (e.g., `OUTPUT_BUFFER_TOKENS_SOFT_THRESHOLD`) to determine when to start pruning vs. returning a full diff [pr_agent/algo/pr_processing.py:26-27]().

For details, see [PR Compression & Token Management](#6.1).

### Token Management Flow
The following diagram illustrates how `TokenHandler` interacts with the `Diff` processing layer to stay within model limits.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["GitProvider.get_diff_files()"] --> B["pr_generate_extended_diff"]
        B --> C["TokenHandler.count_tokens()"]
        C --> D["get_max_tokens()"]
        D --> E["Model MAX_TOKENS Registry"]
    end

    subgraph "Natural Language Space"
        F["Raw Git Diff"] --> G["Compressed Prompt"]
        G --> H["LLM Request"]
    end

    B -- "counts tokens" --> C
    C -- "references" --> E
    B -- "trims via clip_tokens()" --> G
```
Sources: [pr_agent/algo/pr_processing.py:54-75](), [pr_agent/algo/token_handler.py:1](), [pr_agent/algo/utils.py:15-15]()

## Self-Reflection & Dynamic Context

To move beyond basic pattern matching, PR-Agent utilizes advanced reasoning techniques that provide the LLM with a deeper understanding of the code's structure and its own output quality.

*   **Dynamic Context Expansion**: Instead of a fixed 3-line window, PR-Agent identifies enclosing function or class boundaries via `allow_dynamic_context` to provide the LLM with structural context [pr_agent/algo/git_patch_processing.py:62-64](), [docs/docs/core-abilities/dynamic_context.md:59-61]().
*   **Self-Reflection**: For tools like `/improve`, the agent performs a second "reflection" pass. It scores its own suggestions on a scale of 0-10 and filters out results below `suggestions_score_threshold` [docs/docs/core-abilities/self_reflection.md:26-33](), [docs/docs/core-abilities/self_reflection.md:46-49]().
*   **Metadata Enrichment**: PR-Agent injects AI-generated summaries (from the `/describe` tool) into the diff headers of subsequent calls, enabling a multi-stage "chain-of-thought" [docs/docs/core-abilities/metadata.md:24-25]().

For details, see [Self-Reflection, Dynamic Context & Metadata](#6.2).

### Context Enhancement Architecture
This diagram shows how `extend_patch` logic bridges the gap between raw diff lines and logical code entities like function headers.

```mermaid
graph LR
    subgraph "Code Entity Space"
        File["original_file_str"]
        Hunk["RE_HUNK_HEADER"]
        Ext["patch_extension_skip_types"]
        
        Hunk -- "matches in" --> File
        File -- "finds" --> Class["Enclosing Class/Function Header"]
    end

    subgraph "Natural Language Space"
        Diff["Unified Diff (+/-)"]
        Context["Extended Patch String"]
        
        Diff -- "processed by process_patch_lines()" --> Context
    end

    Class -- "appended to" --> Context
    Ext -- "triggers should_skip_patch()" --> File
```
Sources: [pr_agent/algo/git_patch_processing.py:12-36](), [pr_agent/algo/git_patch_processing.py:61-85](), [docs/docs/core-abilities/metadata.md:29-35]()

## File Filtering & Ignore Logic

To ensure the agent focuses on meaningful changes, it employs a multi-layered filtering pipeline. This prevents the LLM from wasting tokens on auto-generated code or binary files.

*   **Pattern Matching**: Support for glob and regex patterns via `filter_ignored` to skip specific directories [pr_agent/algo/pr_processing.py:8-8]().
*   **Language Prioritization**: Files are sorted by the repository's main languages using `sort_files_by_main_languages` to ensure critical code is processed first [pr_agent/algo/pr_processing.py:60-60]().
*   **Extension Filtering**: Specific file types can be excluded from context extension using `patch_extension_skip_types` [pr_agent/algo/git_patch_processing.py:54-58]().

For details, see [File Filtering & Ignore Logic](#6.3).

Sources: [pr_agent/algo/pr_processing.py:8-12](), [pr_agent/algo/git_patch_processing.py:54-58]()

## Interactivity

PR-Agent supports an interactive workflow where developers can trigger actions directly from the Git provider's UI. This is primarily facilitated through:
*   **Checkbox Triggers**: Users can click checkboxes in the `/improve` or `/help` outputs to instantly apply a suggestion as a commit or trigger a new tool [docs/docs/core-abilities/interactivity.md:15-32]().
*   **Author Self-Review**: Developers can acknowledge suggestions via interactive elements to track review progress [docs/docs/core-abilities/interactivity.md:25-26]().

Sources: [docs/docs/core-abilities/interactivity.md:1-32]()

---

# Page: PR Compression & Token Management

# PR Compression & Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/algo/__init__.py](pr_agent/algo/__init__.py)
- [pr_agent/algo/git_patch_processing.py](pr_agent/algo/git_patch_processing.py)
- [pr_agent/algo/pr_processing.py](pr_agent/algo/pr_processing.py)
- [pr_agent/algo/token_handler.py](pr_agent/algo/token_handler.py)
- [tests/unittest/test_clip_tokens.py](tests/unittest/test_clip_tokens.py)
- [tests/unittest/test_extend_patch.py](tests/unittest/test_extend_patch.py)
- [tests/unittest/test_get_max_tokens.py](tests/unittest/test_get_max_tokens.py)
- [tests/unittest/test_litellm_reasoning_effort.py](tests/unittest/test_litellm_reasoning_effort.py)

</details>



The PR-Agent employs an adaptive, token-aware compression strategy to ensure that Pull Request data fits within the finite context windows of Large Language Models (LLMs). This system balances the need for comprehensive code context with the technical constraints of token limits by prioritizing relevant code changes, pruning less informative hunks, and dynamically managing the token budget.

## Token Management Infrastructure

Token management is centralized in the `TokenHandler` and `TokenEncoder` classes, which provide unified utilities for counting tokens across different LLM providers and models.

### TokenEncoder and TokenHandler
The `TokenEncoder` is a thread-safe singleton that manages the underlying tokenizer instance. It defaults to the `o200k_base` encoding for non-GPT models but utilizes model-specific encodings for OpenAI models via `tiktoken` [pr_agent/algo/token_handler.py:22-39]().

The `TokenHandler` uses this encoder to:
1.  **Calculate Prompt Tokens**: It renders Jinja2 templates for system and user prompts to determine the "baseline" token cost before adding the PR diff [pr_agent/algo/token_handler.py:74-97]().
2.  **Model-Specific Counting**: For Anthropic models, it can utilize the Anthropic API's `count_tokens` method for high precision [pr_agent/algo/token_handler.py:99-126]().
3.  **Estimation Factors**: For models where accurate local tokenization is unavailable, it applies a configurable `model_token_count_estimate_factor` to prevent context overflow [pr_agent/algo/token_handler.py:127-131]().

### Model MAX_TOKENS Registry
The system maintains a comprehensive registry of maximum context windows for dozens of models across OpenAI, Anthropic, Google (Vertex AI/Gemini), and others [pr_agent/algo/__init__.py:1-131](). This registry is accessed via `get_max_tokens(model)`, which also respects user overrides like `config.max_model_tokens` and `config.custom_model_max_tokens` [pr_agent/algo/utils.py:15-16](), [tests/unittest/test_get_max_tokens.py:7-128]().

Sources: [pr_agent/algo/token_handler.py:22-171](), [pr_agent/algo/__init__.py:1-131](), [tests/unittest/test_get_max_tokens.py:7-128]()

## Compression & Pruning Strategy

When a PR's raw diff exceeds the model's token limit, the agent applies a multi-stage compression pipeline in `pr_generate_compressed_diff` [pr_agent/algo/pr_processing.py:81-82]().

### 1. Language Prioritization
Files are sorted by the repository's primary languages. This ensures that core logic changes (e.g., `.py`, `.ts` files) are prioritized over documentation or configuration files [pr_agent/algo/pr_processing.py:59-60]().

### 2. Hunk Pruning
The system prioritizes additions over deletions to maximize the information available for code review and improvement.
*   **Deletion-only Hunks**: Hunks containing only removals are pruned from the detailed diff via `handle_patch_deletions` [pr_agent/algo/git_patch_processing.py:10-11]().
*   **Deleted Files**: Entirely deleted files are moved to a simple list of filenames rather than showing their full content [pr_agent/algo/pr_processing.py:20]().

### 3. Adaptive Fitting (Soft vs. Hard Thresholds)
The `get_pr_diff` function manages the transition from full diff to compressed diff using two thresholds:
*   **Soft Threshold (`OUTPUT_BUFFER_TOKENS_SOFT_THRESHOLD`)**: 1500 tokens. If the diff + buffer fits, the full diff is sent [pr_agent/algo/pr_processing.py:26](), [pr_agent/algo/pr_processing.py:73-76]().
*   **Hard Threshold (`OUTPUT_BUFFER_TOKENS_HARD_THRESHOLD`)**: 1000 tokens. Used when pruning to ensure the model has enough room to generate a response [pr_agent/algo/pr_processing.py:27](), [pr_agent/algo/pr_processing.py:94]().

### 4. Overflow Handling
If patches still exceed the limit after pruning:
1.  **Detailed Patches**: Added to the prompt until the soft threshold is hit.
2.  **Summary Lists**: Remaining modified files are listed under "Additional modified files" without diffs [pr_agent/algo/pr_processing.py:22](), [pr_agent/algo/pr_processing.py:114]().
3.  **Final Clipping**: If the summary lists themselves are too long, they are truncated using `clip_tokens` [pr_agent/algo/pr_processing.py:125-135]().

Sources: [pr_agent/algo/pr_processing.py:20-142](), [pr_agent/algo/git_patch_processing.py:10-11](), [tests/unittest/test_clip_tokens.py:9-63]()

## Patch Extension & Dynamic Context

To provide the LLM with enough context to understand the changes, the agent "extends" patches by pulling lines from the original and new file content.

### Static Extension
By default, the system attempts to add `patch_extra_lines_before` and `patch_extra_lines_after` (capped at 10) to every hunk [pr_agent/algo/pr_processing.py:28-35](), [pr_agent/algo/pr_processing.py:48-51](). This is handled by `extend_patch` [pr_agent/algo/git_patch_processing.py:16-36]().

### Dynamic Context Expansion
If `config.allow_dynamic_context` is enabled, the agent attempts to expand the context window specifically to include functional boundaries, such as class or function definitions [pr_agent/algo/git_patch_processing.py:62-63]().
*   It searches backwards from the hunk start for a `section_header` (like a function name) [pr_agent/algo/git_patch_processing.py:108-118]().
*   If found within the `max_extra_lines_before_dynamic_context` limit, it expands the hunk to start at that definition [pr_agent/algo/git_patch_processing.py:111-115]().

Sources: [pr_agent/algo/pr_processing.py:28-51](), [pr_agent/algo/git_patch_processing.py:16-135](), [tests/unittest/test_extend_patch.py:15-107]()

## Implementation Flow

### Data Flow: Raw Diff to Token-Aware Prompt
The following diagram illustrates how a raw PR diff is processed and compressed before being sent to the AI.

**PR Diff Processing Pipeline**
```mermaid
graph TD
    A["git_provider.get_diff_files()"] --> B["sort_files_by_main_languages()"]
    B --> C{"Fits in Context?"}
    C -- "Yes" --> D["extend_patch() (Standard Context)"]
    C -- "No" --> E["pr_generate_compressed_diff()"]
    
    subgraph "Compression Logic"
    E --> E1["handle_patch_deletions() (Prune -hunks)"]
    E1 --> E2["Sort files by Token Count (DESC)"]
    E2 --> E3["Iterate and Add Patches"]
    E3 --> E4{"Soft Threshold Hit?"}
    E4 -- "No" --> E3
    E4 -- "Yes" --> E5["Move remaining to 'Additional modified files'"]
    end
    
    D --> F["Final Prompt Construction"]
    E5 --> F
    F --> G["ai_handler.chat_completion()"]
```
Sources: [pr_agent/algo/pr_processing.py:38-142]()

### System Components: Token & Patch Management
This diagram maps the logical operations to the specific code entities responsible for token management.

**Token and Patch Management Entities**
```mermaid
graph LR
    subgraph "Token Management (Natural Language Space)"
        TH["TokenHandler (Class)"]
        TE["TokenEncoder (Class)"]
        MR["MAX_TOKENS (Registry)"]
    end

    subgraph "Diff Processing (Code Entity Space)"
        PP["pr_processing.py"]
        GPP["git_patch_processing.py"]
        EP["extend_patch() (Function)"]
        GCD["pr_generate_compressed_diff() (Function)"]
    end

    TH -->|uses| TE
    TH -->|checks| MR
    PP -->|instantiates| TH
    PP -->|calls| GCD
    GCD -->|calls| EP
    EP -->|logic in| GPP
```
Sources: [pr_agent/algo/token_handler.py:22-69](), [pr_agent/algo/pr_processing.py:1-15](), [pr_agent/algo/git_patch_processing.py:1-17]()

---

# Page: Self-Reflection, Dynamic Context & Metadata

# Self-Reflection, Dynamic Context & Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/core-abilities/compression_strategy.md](docs/docs/core-abilities/compression_strategy.md)
- [docs/docs/core-abilities/dynamic_context.md](docs/docs/core-abilities/dynamic_context.md)
- [docs/docs/core-abilities/interactivity.md](docs/docs/core-abilities/interactivity.md)
- [docs/docs/core-abilities/metadata.md](docs/docs/core-abilities/metadata.md)
- [docs/docs/core-abilities/self_reflection.md](docs/docs/core-abilities/self_reflection.md)
- [pr_agent/settings/configuration.toml](pr_agent/settings/configuration.toml)
- [pr_agent/tools/pr_code_suggestions.py](pr_agent/tools/pr_code_suggestions.py)

</details>



This page details the advanced mechanisms used by PR-Agent to improve the quality and relevance of AI-generated code reviews and suggestions. These include a two-stage self-reflection process, a structural awareness system for expanding diff context, and the injection of multi-stage metadata into LLM prompts.

## Self-Reflection Mechanism

PR-Agent implements a self-reflection process primarily within the `/improve` tool (`PRCodeSuggestions`). Instead of publishing the first set of suggestions generated by the LLM, the agent performs a second "reflection" call to validate and rank its own output [docs/docs/core-abilities/self_reflection.md:3-5]().

### The Reflection Pipeline
1.  **Initial Generation**: The model is initially tasked with generating suggestions in order of importance [docs/docs/core-abilities/self_reflection.md:22-25]().
2.  **Follow-up Call**: The generated suggestions are presented back to the model in a follow-up call [docs/docs/core-abilities/self_reflection.md:29-30]().
3.  **Scoring & Rationale**: The model is instructed to score each suggestion on a scale of 0-10 and provide a rationale [docs/docs/core-abilities/self_reflection.md:30-31]().
4.  **Filtering & Re-ranking**: Suggestions with a score of 0 (incorrect) are eliminated. The agent then utilizes these scores to re-rank suggestions and optionally filters out those falling below the `suggestions_score_threshold` [docs/docs/core-abilities/self_reflection.md:31-33]().

### Configuration
Users can configure the scoring thresholds and dedicated reasoning models in `configuration.toml`:
- `suggestions_score_threshold`: Minimum score required to publish a suggestion (default 0) [pr_agent/settings/configuration.toml:145-145]().
- `model_reasoning`: (Optional) A dedicated model (e.g., `gpt-4-o1`) for the reflection stage [pr_agent/settings/configuration.toml:9-9]().
- `new_score_mechanism`: Enables the latest scoring logic for improved precision [pr_agent/settings/configuration.toml:146-146]().

**Sources:** [docs/docs/core-abilities/self_reflection.md:21-38](), [pr_agent/settings/configuration.toml:143-148](), [pr_agent/tools/pr_code_suggestions.py:113-119]()

---

## Dynamic Context Expansion

Standard git diffs provide only 3 lines of context. PR-Agent uses an **Asymmetric and Dynamic** strategy to provide the LLM with enough structural information to understand the change without hitting token limits [docs/docs/core-abilities/dynamic_context.md:4-6]().

### Asymmetric Context
The system recognizes that context preceding a change is typically more crucial. PR-Agent decouples the context window, allowing for more lines before the hunk than after [docs/docs/core-abilities/dynamic_context.md:50-55]().

### Dynamic Structural Search
Instead of adding a fixed number of lines, the system attempts to find the boundary of the enclosing function or class to ensure the model receives the most pertinent information [docs/docs/core-abilities/dynamic_context.md:59-62]().

1.  **Look-back**: The system searches up to `max_extra_lines_before_dynamic_context` (default 10) extra lines before the hunk [pr_agent/settings/configuration.toml:39-39]().
2.  **Boundary Detection**: It searches until it reaches an enclosing function or class [pr_agent/settings/configuration.toml:39-39]().
3.  **Skip Logic**: Certain file types like `.md` or `.txt` are excluded from this expansion logic [pr_agent/settings/configuration.toml:37-37]().

### Data Flow: Patch Extension
The following diagram illustrates how the `PRCodeSuggestions` tool interacts with the processing pipeline to invoke structural expansion.

**Title: Structural Context Expansion Flow**
```mermaid
sequenceDiagram
    participant S as "PRCodeSuggestions"
    participant P as "pr_processing.py"
    participant G as "git_patch_processing.py"
    participant V as "GitProvider"

    S->>P: "get_pr_diff()"
    P->>V: "get_diff_files()"
    Note over P: "Calls pr_generate_extended_diff()"
    loop "For each file"
        P->>G: "extend_patch(original_file, patch)"
        Note over G: "Search for 'def/class' boundaries"
        G-->>P: "extended_patch_str"
    end
    P-->>S: "final_diff (with dynamic context)"
```
**Sources:** [pr_agent/algo/pr_processing.py:17-19](), [pr_agent/algo/git_patch_processing.py:16-17](), [pr_agent/settings/configuration.toml:38-41](), [docs/docs/core-abilities/dynamic_context.md:57-65]()

---

## AI Metadata Injection

PR-Agent performs multi-stage analysis by injecting the results of previous AI calls (like `/describe`) into the diff headers of subsequent calls [docs/docs/core-abilities/metadata.md:24-28]().

### Implementation
In `PRCodeSuggestions`, if `enable_ai_metadata` is active, the tool calls `add_ai_metadata_to_diff_files` [pr_agent/tools/pr_code_suggestions.py:53-56](). This function takes the AI-generated "Changes walkthrough" (one-line summaries per file) and prepends them to the hunk headers in the prompt [docs/docs/core-abilities/metadata.md:27-28]().

### Multi-Stage Prompt Format
The injected metadata follows this format in the LLM prompt, providing a "chain-of-thought" summary before the actual code [docs/docs/core-abilities/metadata.md:29-53]():
```diff
## File: 'src/file1.py'
### AI-generated file summary:
- edited function `func1` that does X
- Removed function `func2` that was not used

@@ ... @@ def func1():
__new hunk__
13 +new code line2 added
__old hunk__
-old code line2 removed
```

**Sources:** [pr_agent/tools/pr_code_suggestions.py:51-60](), [docs/docs/core-abilities/metadata.md:27-53](), [pr_agent/settings/configuration.toml:60-60]()

---

## RAG & Context Enrichment

PR-Agent utilizes Retrieval-Augmented Generation (RAG) principles to enrich the prompt with information beyond the immediate diff, ranging from hunk level to organization level [docs/docs/core-abilities/metadata.md:57-59]().

### Context Sources
| Context Type | Code Entity / Source | Purpose |
| :--- | :--- | :--- |
| **Commit History** | `self.git_provider.get_commit_messages()` | Provides the "why" behind changes [pr_agent/tools/pr_code_suggestions.py:70-70](). |
| **Best Practices** | `relevant_best_practices` | Injects organization-specific preferences or `extra_instructions` [pr_agent/tools/pr_code_suggestions.py:71-71](). |
| **Full File Content** | `self.git_provider.get_files()` | Used to expand context and understand file structure [docs/docs/core-abilities/metadata.md:12-12](). |
| **PR Description** | `self.git_provider.get_pr_description()` | Incorporates original author intent and AI-generated summaries [pr_agent/tools/pr_code_suggestions.py:51-52](). |

### Context Assembly Mapping
This diagram bridges the Natural Language intent to the specific Code Entities used to build the enriched context.

**Title: Natural Language to Code Entity Context Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["User Command: /improve"]
        ContextReq["Context Requirements"]
    end

    subgraph "Code Entity Space (pr_agent/tools/pr_code_suggestions.py)"
        PRCS["class PRCodeSuggestions"]
        Vars["self.vars (Dict)"]
        
        GP["GitProvider"]
        Desc["GP.get_pr_description()"]
        Commits["GP.get_commit_messages()"]
        Langs["GP.get_languages()"]
    end

    subgraph "Processing Logic (pr_agent/algo/)"
        DiffProc["get_pr_diff()"]
        MetaProc["add_ai_metadata_to_diff_files()"]
        TokenH["class TokenHandler"]
    end

    Intent --> PRCS
    PRCS --> Vars
    
    Vars -- "description" --> Desc
    Vars -- "commit_messages_str" --> Commits
    Vars -- "language" --> Langs
    
    PRCS -- "diff" --> DiffProc
    PRCS -- "is_ai_metadata" --> MetaProc
    PRCS -- "tokens" --> TokenH
```
**Sources:** [pr_agent/tools/pr_code_suggestions.py:34-88](), [pr_agent/algo/pr_processing.py:17-19](), [docs/docs/core-abilities/metadata.md:6-15]()

---

# Page: File Filtering & Ignore Logic

# File Filtering & Ignore Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/algo/file_filter.py](pr_agent/algo/file_filter.py)
- [pr_agent/algo/language_handler.py](pr_agent/algo/language_handler.py)
- [pr_agent/config_loader.py](pr_agent/config_loader.py)
- [pr_agent/settings/generated_code_ignore.toml](pr_agent/settings/generated_code_ignore.toml)
- [pr_agent/settings/ignore.toml](pr_agent/settings/ignore.toml)
- [tests/unittest/test_file_filter.py](tests/unittest/test_file_filter.py)

</details>



The file filtering pipeline in PR-Agent is a critical subsystem designed to optimize LLM context windows and reduce noise. It ensures that only relevant, human-authored code is processed by filtering out generated code, lock files, binary assets, and user-defined ignore patterns. This logic is applied early in the request lifecycle, before diffs are sent to the AI handler.

## Core Filtering Pipeline

The filtering logic is primarily managed by two modules: `pr_agent/algo/file_filter.py` and `pr_agent/algo/language_handler.py`. The pipeline operates by combining multiple sources of ignore patterns and applying them to the list of files retrieved from a Git provider.

### The `filter_ignored` Function
The entry point for most filtering operations is the `filter_ignored` function in [pr_agent/algo/file_filter.py:8-81](). It aggregates patterns from global settings and language-specific registries.

1.  **Regex Patterns**: Loads explicit regex strings from `get_settings().ignore.regex` [pr_agent/algo/file_filter.py:15-17]().
2.  **Glob Patterns**: Loads glob strings from `get_settings().ignore.glob`, cleans them, and translates them into regexes using `fnmatch.translate` [pr_agent/algo/file_filter.py:18-21]().
3.  **Language Framework Filtering**: If `ignore_language_framework` is configured, it looks up associated patterns in the `generated_code` registry [pr_agent/algo/file_filter.py:23-31]().
4.  **Compilation**: All collected patterns are compiled into a list of `re.Pattern` objects. Invalid regexes are silently caught and ignored [pr_agent/algo/file_filter.py:34-39]().

### Data Flow: Filtering Logic
The following diagram illustrates how raw file lists from Git Providers are processed through the filtering layers.

**File Filtering Sequence**
```mermaid
sequenceDiagram
    participant GP as "GitProvider"
    participant FF as "pr_agent.algo.file_filter.filter_ignored"
    participant SL as "pr_agent.config_loader.get_settings"
    participant LH as "pr_agent.algo.language_handler.filter_bad_extensions"

    GP->>FF: "filter_ignored(files, platform)"
    FF->>SL: "get_settings().ignore.glob / .regex"
    SL-->>FF: "Patterns"
    FF->>FF: "translate_globs_to_regexes()"
    
    opt "Language Framework Filtering"
        FF->>SL: "get_settings().config.ignore_language_framework"
        SL-->>FF: "['protobuf', 'go_gen']"
        FF->>SL: "get_settings().generated_code.protobuf"
        SL-->>FF: "['**/*.pb.go', ...]"
    end

    FF->>FF: "Apply regex match per platform path"
    FF-->>GP: "Filtered File List"
    
    GP->>LH: "filter_bad_extensions(files)"
    LH->>SL: "get_settings().bad_extensions"
    LH->>LH: "is_valid_file(filename)"
    LH-->>GP: "Clean File List"
```
**Sources:** [pr_agent/algo/file_filter.py:8-81](), [pr_agent/algo/language_handler.py:7-12](), [pr_agent/config_loader.py:17-42]().

---

## Generated Code Detection

PR-Agent maintains a registry of common generated code patterns in `pr_agent/settings/generated_code_ignore.toml`. This allows users to ignore high-volume, low-value files like Protobuf stubs or OpenAPI clients by simply adding the framework name to their configuration.

### Registry Structure
The registry is organized by framework or tool:
*   **Protobuf**: Matches `.pb.go`, `_pb2.py`, etc. [pr_agent/settings/generated_code_ignore.toml:4-12]().
*   **OpenAPI/Swagger**: Matches `**/__generated__/**` and `swagger.yaml` [pr_agent/settings/generated_code_ignore.toml:15-23]().
*   **GraphQL**: Matches `*.graphql.ts` and `*.generated.ts` [pr_agent/settings/generated_code_ignore.toml:26-30]().
*   **gRPC**: Specific stubs for Python, Java, C#, and TypeScript [pr_agent/settings/generated_code_ignore.toml:33-36]().
*   **Go Gen**: Matches `*_gen.go` and `*generated.go` [pr_agent/settings/generated_code_ignore.toml:39-42]().

### Implementation
The `filter_ignored` function iterates through the `ignore_language_framework` list provided in the settings. For each entry, it retrieves the corresponding list of globs from the `generated_code` section of the configuration [pr_agent/algo/file_filter.py:23-31]().

**Sources:** [pr_agent/settings/generated_code_ignore.toml:1-43](), [pr_agent/algo/file_filter.py:23-31]().

---

## Platform-Specific Path Normalization

Because different Git providers (GitHub, GitLab, Bitbucket, Azure) return file information in different data structures, `filter_ignored` implements platform-specific path extraction logic.

| Platform | Path Extraction Logic | Source |
| :--- | :--- | :--- |
| **GitHub** | Uses `f.filename` | [pr_agent/algo/file_filter.py:44-45]() |
| **Bitbucket** | Checks `f.new.path` and `f.old.path` | [pr_agent/algo/file_filter.py:46-58]() |
| **Bitbucket Server**| Uses `f['path']['toString']` | [pr_agent/algo/file_filter.py:59-60]() |
| **GitLab** | Checks `f['new_path']` and `f['old_path']` | [pr_agent/algo/file_filter.py:61-71]() |
| **Azure** | Matches against the string `f` directly | [pr_agent/algo/file_filter.py:72-73]() |
| **Gitea** | Uses `f.get("filename", "")` | [pr_agent/algo/file_filter.py:74-75]() |

**Sources:** [pr_agent/algo/file_filter.py:43-76]().

---

## Language & Extension Filtering

Beyond pattern-based ignoring, the `language_handler.py` module provides logic to filter out binary files and common lock files that should never be reviewed.

### Hardcoded Ignore Lists
The `is_valid_file` function [pr_agent/algo/language_handler.py:15-34]() contains a set of `auto_generated_files_exact` which includes:
*   **Lock Files**: `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `poetry.lock`, `Cargo.lock`, `go.sum`, `uv.lock`, etc. [pr_agent/algo/language_handler.py:23-27]().
*   **Minified/Map Files**: `.min.js`, `.min.css`, `.js.map`, `.ts.map`, `.css.map` [pr_agent/algo/language_handler.py:28]().

### Dynamic Extension Filtering
The system uses a `bad_extensions` list (configured in `settings/language_extensions.toml`).
*   **Default**: Basic binary/asset extensions [pr_agent/algo/language_handler.py:9]().
*   **Extra**: If `use_extra_bad_extensions` is true, an additional list of non-code extensions is appended [pr_agent/algo/language_handler.py:10-11]().

### File Sorting by Language
The `sort_files_by_main_languages` function reorganizes the file list so that files in the repository's primary languages are processed first. It uses the `language_extension_map_org` to map detected languages to their file extensions [pr_agent/algo/language_handler.py:37-52]().

**Sources:** [pr_agent/algo/language_handler.py:15-34](), [pr_agent/algo/language_handler.py:37-83]().

---

## Configuration Integration

The filtering logic is deeply integrated with the `Dynaconf` configuration system.

### Mapping Settings to Code
The following diagram maps configuration keys to the code entities that consume them.

**Configuration to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Settings (TOML/ENV)"
        IGN_GLOB["ignore.glob"]
        IGN_REGEX["ignore.regex"]
        GEN_CODE["generated_code.*"]
        LANG_FRAME["config.ignore_language_framework"]
        BAD_EXT["bad_extensions.default"]
    end

    subgraph "Code Entity Space"
        direction LR
        FF_FUNC["pr_agent.algo.file_filter.filter_ignored"]
        IVF_FUNC["pr_agent.algo.language_handler.is_valid_file"]
        TGR_FUNC["pr_agent.algo.file_filter.translate_globs_to_regexes"]
        
        FF_FUNC --> TGR_FUNC
    end

    IGN_GLOB --> FF_FUNC
    IGN_REGEX --> FF_FUNC
    GEN_CODE --> FF_FUNC
    LANG_FRAME --> FF_FUNC
    BAD_EXT --> IVF_FUNC
```

### Registry Initialization
The `config_loader.py` ensures that all ignore-related settings are loaded into the global settings object during startup, including `ignore.toml` and `generated_code_ignore.toml` [pr_agent/config_loader.py:20-23]().

**Sources:** [pr_agent/config_loader.py:17-42](), [pr_agent/algo/file_filter.py:15-31](), [pr_agent/settings/ignore.toml:1-13]().

---

# Page: Testing & CI/CD

# Testing & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yaml](.github/workflows/build-and-test.yaml)
- [.github/workflows/code_coverage.yaml](.github/workflows/code_coverage.yaml)
- [.github/workflows/docs-ci.yaml](.github/workflows/docs-ci.yaml)
- [.github/workflows/e2e_tests.yaml](.github/workflows/e2e_tests.yaml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [codecov.yml](codecov.yml)

</details>



The PR-Agent testing strategy is designed to ensure reliability across multiple Git providers and LLM backends. It utilizes a layered approach combining fast-running unit tests, comprehensive end-to-end (E2E) integration tests, and automated CI/CD workflows to maintain code quality and coverage.

## Testing Strategy Overview

The codebase employs three primary levels of verification:
1.  **Unit Tests**: Focused on individual components such as YAML parsing, token counting, and diff processing logic.
2.  **End-to-End (E2E) Tests**: Verify the full request lifecycle by interacting with real Git provider APIs (GitHub, GitLab, Bitbucket).
3.  **Health Tests**: Specialized integration checks used to verify connectivity and basic functionality of LLM providers.

For detailed information on specific test suites, see:
*   **[Unit Tests](#7.1)**: Key test files, patterns, and local execution.
*   **[End-to-End & Integration Tests](#7.2)**: Provider-specific E2E suites and health checks.

### Testing Infrastructure

Tests are primarily executed within a Dockerized environment to ensure consistency between local development and CI. The `test` target in the `docker/Dockerfile` is used to run `pytest` suites [.github/workflows/build-and-test.yaml:28-40]().

**Code Entity to Test Space Mapping**

The following diagram illustrates how core system components are validated by specific test suites:

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        A["YAML/JSON_Parsers"]
        B["TokenHandler"]
        C["Diff_Processing_Pipeline"]
        D["GitProvider_Implementations"]
    end

    subgraph "Test_Suites"
        UT["pytest_tests/unittest"]
        E2E["pytest_tests/e2e_tests"]
    end

    A --> UT
    B --> UT
    C --> UT
    D --> E2E
```
**Sources:** [.github/workflows/build-and-test.yaml:39](), [.github/workflows/e2e_tests.yaml:35-45]()

---

## CI/CD Workflows

PR-Agent uses GitHub Actions to automate building, testing, and deployment.

### Build and Test
The primary CI workflow triggers on every push or pull request to the `main` branch [.github/workflows/build-and-test.yaml:3-9](). It builds a development Docker image tagged as `pragent/pr-agent:test` and executes the unit test suite [.github/workflows/build-and-test.yaml:31-39]().

### Code Coverage
Coverage is tracked using `pytest-cov` and reported via Codecov. The workflow runs unit tests, generates a `coverage.xml` report, and uploads it to the Codecov platform [.github/workflows/code_coverage.yaml:40-51](). Coverage status is configured in `codecov.yml` [.codecov.yml:1-6]().

### E2E Test Automation
E2E tests are typically triggered manually via `workflow_dispatch` due to their reliance on external provider tokens and secrets [.github/workflows/e2e_tests.yaml:4](). These tests verify the GitHub App, GitLab Webhook, and Bitbucket App integrations using secrets like `TOKEN_GITHUB`, `TOKEN_GITLAB`, `BITBUCKET_USERNAME`, and `BITBUCKET_PASSWORD` [.github/workflows/e2e_tests.yaml:35-45]().

### Documentation CI
Changes to the `docs/` directory trigger a specialized workflow that builds and deploys the documentation portal using `mkdocs-material` to GitHub Pages [.github/workflows/docs-ci.yaml:1-33]().

**CI/CD Pipeline Flow**

```mermaid
graph LR
    subgraph "Triggers"
        PR["Pull_Request"]
        Push["Push_to_Main"]
        Manual["workflow_dispatch"]
    end

    subgraph "GitHub_Actions"
        Build["docker_build_target_test"]
        Unit["pytest_unittest"]
        Cov["codecov_action"]
        E2E_Run["pytest_e2e_tests"]
    end

    PR --> Build
    Push --> Build
    Build --> Unit
    Unit --> Cov
    Manual --> E2E_Run
```
**Sources:** [.github/workflows/build-and-test.yaml:3-12](), [.github/workflows/code_coverage.yaml:1-13](), [.github/workflows/e2e_tests.yaml:1-9]()

---

## Pre-commit Hooks

To maintain code standards before commits are pushed, the project includes a pre-commit configuration. While the specific `.pre-commit-config.yaml` content is handled locally, the CI includes a `pre-commit.yml` workflow available for manual dispatch to ensure environment-agnostic linting [.github/workflows/pre-commit.yml:5-17]().

**Sources:** [.github/workflows/pre-commit.yml:1-18]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/secret_providers/aws_secrets_manager_provider.py](pr_agent/secret_providers/aws_secrets_manager_provider.py)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml)
- [tests/unittest/test_aws_secrets_manager_provider.py](tests/unittest/test_aws_secrets_manager_provider.py)
- [tests/unittest/test_azure_devops_comment.py](tests/unittest/test_azure_devops_comment.py)
- [tests/unittest/test_clip_tokens.py](tests/unittest/test_clip_tokens.py)
- [tests/unittest/test_config_loader_secrets.py](tests/unittest/test_config_loader_secrets.py)
- [tests/unittest/test_delete_hunks.py](tests/unittest/test_delete_hunks.py)
- [tests/unittest/test_fix_output.py](tests/unittest/test_fix_output.py)
- [tests/unittest/test_git_provider_utils.py](tests/unittest/test_git_provider_utils.py)
- [tests/unittest/test_github_action_runner_core.py](tests/unittest/test_github_action_runner_core.py)
- [tests/unittest/test_gitlab_provider.py](tests/unittest/test_gitlab_provider.py)
- [tests/unittest/test_handle_patch_deletions.py](tests/unittest/test_handle_patch_deletions.py)
- [tests/unittest/test_language_handler.py](tests/unittest/test_language_handler.py)
- [tests/unittest/test_load_yaml.py](tests/unittest/test_load_yaml.py)
- [tests/unittest/test_parse_code_suggestion.py](tests/unittest/test_parse_code_suggestion.py)
- [tests/unittest/test_pr_description.py](tests/unittest/test_pr_description.py)
- [tests/unittest/test_pr_processing_core.py](tests/unittest/test_pr_processing_core.py)
- [tests/unittest/test_pr_reviewer_core.py](tests/unittest/test_pr_reviewer_core.py)
- [tests/unittest/test_secret_provider_factory.py](tests/unittest/test_secret_provider_factory.py)
- [tests/unittest/test_try_fix_yaml.py](tests/unittest/test_try_fix_yaml.py)
- [tests/unittest/test_webhook_logic_core.py](tests/unittest/test_webhook_logic_core.py)

</details>



The PR-Agent unit test suite is designed to validate the core algorithmic logic, data transformation pipelines, and provider-specific integrations without requiring active LLM connections or real Git platform credentials. The suite focuses on ensuring that the transformation of raw Git data into LLM prompts—and the subsequent parsing of LLM responses—remains robust and accurate.

## Core Test Areas

The unit tests are categorized by the subsystem they verify, primarily focusing on the utility layer, secret management, and the diff processing logic.

### 1. YAML & JSON Parsing
Since PR-Agent relies heavily on structured LLM outputs (defined in `pr_code_suggestions_prompts_not_decoupled.toml` [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml:75-93]() and `pr_code_suggestions_reflect_prompts.toml` [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:84-96]()), the parsing logic must handle common LLM "hallucinations" or formatting errors.

*   **`load_yaml`**: Validates the loading of YAML strings, including cases where the LLM might include conversational text before or after the YAML block [tests/unittest/test_load_yaml.py:13-50]().
*   **`try_fix_yaml`**: Specifically tests the recovery logic for malformed YAML, such as missing block scalar indicators (`|`), inconsistent indentation in code blocks, or leading `+`/`-` symbols in code snippets [tests/unittest/test_try_fix_yaml.py:15-218]().

### 2. Token Management & Clipping
To stay within LLM context windows, the agent must aggressively but safely clip content.
*   **`clip_tokens`**: Tests ensure that text is truncated correctly when exceeding `max_tokens`, handles Unicode characters, and optionally appends truncation markers like `...(truncated)` [tests/unittest/test_clip_tokens.py:12-165](). It interacts with the `TokenEncoder` to calculate token counts [pr_agent/algo/utils.py:28-28]().

### 3. PR Description & Diagram Sanitization
The `PRDescription` tool includes logic to transform LLM-generated summaries and diagrams into Markdown.
*   **Mermaid Diagrams**: `sanitize_diagram` ensures that AI-generated Mermaid code is properly fenced and handles edge cases like backticks inside labels or missing closing fences [tests/unittest/test_pr_description.py:40-82]().
*   **File Walkthroughs**: `_prepare_file_labels` is tested to ensure files are grouped correctly by label and that incomplete entries are skipped [tests/unittest/test_pr_description.py:85-116]().

### 4. Language Handling
*   **`sort_files_by_main_languages`**: Verified to ensure PR files are prioritized based on the dominant programming languages in the repository, with a fallback "Other" category for unrecognized extensions [tests/unittest/test_language_handler.py:40-124]().

### 5. Secret Provider Configuration
The suite validates how secrets are loaded and applied to the global configuration.
*   **AWS Secrets Manager**: `TestAWSSecretsManagerProvider` verifies successful retrieval of individual and bulk secrets, as well as failure handling when the AWS client returns errors [tests/unittest/test_aws_secrets_manager_provider.py:35-64]().
*   **Config Loading**: `TestConfigLoaderSecrets` ensures that secrets fetched from managers (like AWS) are correctly injected into the `dynaconf` settings object using dot-notation [tests/unittest/test_config_loader_secrets.py:54-112]().

## Implementation Flow: From Diff to Suggestion

The following diagram illustrates how unit tests bridge the gap between raw Git data (Code Entity Space) and the structured prompts sent to the LLM (Natural Language Space).

**Diff Processing and Token Budgeting Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["FilePatchInfo"] -- "patch" --> B["extract_hunk_lines_from_patch"]
        B --> C["TokenHandler"]
    end

    subgraph "Natural Language Space"
        C -- "encoded tokens" --> D["clip_tokens()"]
        D -- "truncated text" --> E["Jinja2 Templates"]
        E -- "Final Prompt" --> F["LLM Request"]
    end

    subgraph "Unit Test Coverage"
        T1["test_clip_tokens.py"] -.-> D
        T2["test_language_handler.py"] -.-> A
        T3["test_try_fix_yaml.py"] -.-> F
    end
```
**Sources:** [pr_agent/algo/utils.py:27-29](), [tests/unittest/test_clip_tokens.py:6-7](), [tests/unittest/test_language_handler.py:4-4](), [tests/unittest/test_try_fix_yaml.py:3-3]()

## Provider-Specific Logic Tests

Certain integration behaviors are unit-tested via mocking to ensure the logic for specific platforms is sound.

| Provider | Key Test File | Coverage |
| :--- | :--- | :--- |
| **GitLab** | `test_gitlab_provider.py` | Validates file content retrieval (handling bytes vs strings), PR file creation/updates, and `.gitmodules` parsing [tests/unittest/test_gitlab_provider.py:40-173](). |
| **Azure DevOps** | `test_azure_devops_comment.py` | Validates `CommentThread` status logic (e.g., setting status to "closed" or "active") based on configuration [tests/unittest/test_azure_devops_comment.py:10-56](). |

**Provider Implementation Mapping**
```mermaid
graph LR
    subgraph "GitProvider Interface"
        GP["GitProvider Base"]
    end

    subgraph "Specific Implementations"
        AZ["AzureDevopsProvider"]
        GL["GitLabProvider"]
    end

    subgraph "Test Verification"
        T_AZ["TestAzureDevopsProviderPublishComment"]
        T_GL["TestGitLabProvider"]
    end

    GP <|-- AZ
    GP <|-- GL
    T_AZ -- "mocks" --> AZ
    T_GL -- "verifies" --> GL
```
**Sources:** [pr_agent/git_providers/gitlab_provider.py:8-8](), [tests/unittest/test_azure_devops_comment.py:5-5](), [tests/unittest/test_gitlab_provider.py:11-11]()

## Running Tests Locally

Unit tests use `pytest`. They are located in the `tests/unittest/` directory.

### Commands
To run the full suite:
```bash
pytest tests/unittest/
```

To run a specific test file:
```bash
pytest tests/unittest/test_try_fix_yaml.py
```

### Test Patterns
*   **Mocking**: Extensive use of `unittest.mock` to simulate `get_settings()` and API client responses (e.g., `boto3`, `python-gitlab`) [tests/unittest/test_aws_secrets_manager_provider.py:14-32](), [tests/unittest/test_gitlab_provider.py:26-38]().
*   **Table-Driven Tests**: Many tests (like YAML fixing) use multiple input/output scenarios within a single class to cover edge cases [tests/unittest/test_try_fix_yaml.py:8-243]().
*   **Pydantic Validation**: Tests often verify that LLM outputs can be coerced into the Pydantic models defined in the prompt files [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml:75-93]().

**Sources:**
- `pr_agent/algo/utils.py`
- `pr_agent/secret_providers/aws_secrets_manager_provider.py`
- `tests/unittest/test_try_fix_yaml.py`
- `tests/unittest/test_clip_tokens.py`
- `tests/unittest/test_gitlab_provider.py`
- `tests/unittest/test_aws_secrets_manager_provider.py`
- `tests/unittest/test_pr_description.py`
- `tests/unittest/test_config_loader_secrets.py`

---

# Page: End-to-End & Integration Tests

# End-to-End & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/git_providers/__init__.py](pr_agent/git_providers/__init__.py)
- [pr_agent/git_providers/gitea_provider.py](pr_agent/git_providers/gitea_provider.py)
- [pr_agent/servers/gitea_app.py](pr_agent/servers/gitea_app.py)
- [requirements-dev.txt](requirements-dev.txt)
- [tests/e2e_tests/e2e_utils.py](tests/e2e_tests/e2e_utils.py)
- [tests/e2e_tests/langchain_ai_handler.py](tests/e2e_tests/langchain_ai_handler.py)
- [tests/e2e_tests/test_bitbucket_app.py](tests/e2e_tests/test_bitbucket_app.py)
- [tests/e2e_tests/test_gitea_app.py](tests/e2e_tests/test_gitea_app.py)
- [tests/e2e_tests/test_github_app.py](tests/e2e_tests/test_github_app.py)
- [tests/e2e_tests/test_gitlab_webhook.py](tests/e2e_tests/test_gitlab_webhook.py)
- [tests/health_test/main.py](tests/health_test/main.py)
- [tests/unittest/test_add_docs_trigger.py](tests/unittest/test_add_docs_trigger.py)
- [tests/unittest/test_gitea_provider.py](tests/unittest/test_gitea_provider.py)

</details>



The PR-Agent test suite includes comprehensive End-to-End (E2E) and integration tests designed to verify the entire request lifecycle—from Git provider events to LLM processing and final comment publication. These tests ensure that the orchestrator, providers, and AI handlers function correctly in real-world environments across GitHub, GitLab, Bitbucket, and Gitea.

## E2E Test Suite Structure

The E2E tests are located in `tests/e2e_tests/` and follow a consistent pattern: they programmatically create a branch, modify a file, open a Pull/Merge Request, and poll the provider's API to verify that PR-Agent has published the expected feedback (e.g., `/describe`, `/review`, and `/improve` outputs).

### Core E2E Logic Flow

The following diagram illustrates the data flow during an E2E test execution, bridging the gap between natural language test steps and the code entities responsible for them.

**E2E Test Execution Flow**
```mermaid
graph TD
    subgraph "Local_CI_Environment"
        A["E2E_Test_Script (test_github_app.py)"] --> B["Git_Provider_API (REST/SDK)"]
        B --> C["Create_Branch_&_PR"]
    end

    subgraph "PR-Agent_Server (Webhook_Mode)"
        C -- "Webhook_Event" --> D["Webhook_Server (github_app.py)"]
        D --> E["PRAgent_Orchestrator (handle_request)"]
        E --> F["AI_Handler (LiteLLMAIHandler)"]
        F -- "LLM_Response" --> E
        E --> G["GitProvider (publish_comment)"]
    end

    subgraph "Verification_Logic"
        G --> H["Provider_PR_Comments"]
        A -- "Poll_every_60s" --> I["Verify_Comments_via_API"]
        I -- "Check_Regex/Headers" --> J["Test_Pass_Fail"]
    end
```
**Sources:** [tests/e2e_tests/test_github_app.py:23-102](), [tests/e2e_tests/test_gitlab_webhook.py:24-97](), [tests/e2e_tests/test_gitea_app.py:22-188](), [pr_agent/agent/pr_agent.py:9-12]()

### Test Utilities (`e2e_utils.py`)
Common constants and regex patterns used across all E2E tests are defined in `e2e_utils.py`. These include:
- `PR_HEADER_START_WITH`: Validates the `/describe` tool output [tests/e2e_tests/e2e_utils.py:16-16]().
- `REVIEW_START_WITH`: Validates the `/review` tool output [tests/e2e_tests/e2e_utils.py:17-17]().
- `IMPROVE_START_WITH_REGEX_PATTERN`: A regex to verify the structure of code suggestions [tests/e2e_tests/e2e_utils.py:13-13]().
- `NUM_MINUTES`: Default timeout (usually 5 minutes) for polling results [tests/e2e_tests/test_github_app.py:69-85]().

## Provider-Specific E2E Implementation

### GitHub App E2E
The GitHub E2E test uses the `PyGithub` library (accessed via `GithubProvider.github_client`) to simulate user actions.
- **Setup:** Creates a branch named `github_app_e2e_test-YYYY-MM-DD...` [tests/e2e_tests/test_github_app.py:31-42]().
- **Action:** Updates `FILE_PATH` with `NEW_FILE_CONTENT` and opens a PR [tests/e2e_tests/test_github_app.py:49-66]().
- **Verification:** Checks for exactly 2 comments (Review and Improve) and a modified PR body (Describe) [tests/e2e_tests/test_github_app.py:75-81]().

### GitLab Webhook E2E
Uses the `python-gitlab` library to interact with GitLab.
- **Flow:** Creates a Merge Request and waits for PR-Agent to update the description and add notes [tests/e2e_tests/test_gitlab_webhook.py:52-58]().
- **System Note Filtering:** Explicitly filters out GitLab system notes using `comment.system is False` to count only PR-Agent generated comments [tests/e2e_tests/test_gitlab_webhook.py:68-70]().

### Bitbucket App E2E
Interacts with Bitbucket Cloud using the `atlassian-python-api` library.
- **Authentication:** Uses `HTTPBasicAuth` with `BITBUCKET.USERNAME` and `BITBUCKET.PASSWORD` [tests/e2e_tests/test_bitbucket_app.py:36-40]().
- **Validation:** Polls for at least 5 comments (header, suggestions, and review) and verifies the `## PR Reviewer Guide 🔍` header [tests/e2e_tests/test_bitbucket_app.py:71-83]().

### Gitea App E2E
Interacts with the Gitea API using the `requests` library and the `GiteaProvider` implementation.
- **Logic:** It verifies that the Gitea webhook server in `pr_agent/servers/gitea_app.py` correctly routes events to the `PRAgent` orchestrator [pr_agent/servers/gitea_app.py:74-84]().
- **Provider Implementation:** Uses `GiteaProvider` which wraps `giteapy` to fetch file contents and diffs [pr_agent/git_providers/gitea_provider.py:20-88]().
- **Validation:** Polls the `/issues/{number}/comments` endpoint to find the "PR Reviewer Guide" header [tests/e2e_tests/test_gitea_app.py:127-144]().

## Health & Connectivity Tests

The `tests/health_test/main.py` script serves as a lightweight integration test to verify LLM and Provider connectivity without requiring a full webhook round-trip.

### Health Test Execution
The health test executes the following sequence:
1.  **Context Initialization:** Uses `request_cycle_context` to simulate a server request environment [tests/health_test/main.py:63-65]().
2.  **Tool Sanity Checks:** Directly calls `agent.handle_request` for `describe`, `review`, and `improve` [tests/health_test/main.py:31-53]().
3.  **Artifact Verification:** Instead of checking a Git provider, it checks the `artifact` field in the `settings` object where tool outputs are temporarily stored when `config.publish_output` is `False` [tests/health_test/main.py:32-33]().

**Health Test Internal Structure**
```mermaid
classDiagram
    class HealthTest {
        +run_async()
        +check_describe()
        +check_review()
        +check_improve()
    }
    class PRAgent {
        +handle_request(url, command)
    }
    class DynaconfSettings {
        +data["artifact"]
    }

    HealthTest --> PRAgent : "Invokes agent.handle_request('describe')"
    PRAgent --> DynaconfSettings : "Stores Markdown in get_settings().data['artifact']"
    HealthTest --> DynaconfSettings : "Asserts artifact.startswith('###')"
```
**Sources:** [tests/health_test/main.py:19-59](), [pr_agent/config_loader.py:11-14]()

## Configuration for Tests

To run E2E tests, specific credentials must be exported in the environment or set in a `.env` file.

| Provider | Required Environment Variables / Settings | File Reference |
| :--- | :--- | :--- |
| **GitHub** | `GITHUB.PERSONAL_ACCESS_TOKEN` | [tests/e2e_tests/test_github_app.py:6-7]() |
| **GitLab** | `GITLAB.PERSONAL_ACCESS_TOKEN` | [tests/e2e_tests/test_gitlab_webhook.py:27-27]() |
| **Bitbucket** | `BITBUCKET.USERNAME`, `BITBUCKET.PASSWORD` | [tests/e2e_tests/test_bitbucket_app.py:36-37]() |
| **Gitea** | `GITEA.URL`, `GITEA.PERSONAL_ACCESS_TOKEN` | [pr_agent/git_providers/gitea_provider.py:29-33]() |
| **LLM** | `OPENAI_API_KEY` (or relevant provider key) | [tests/e2e_tests/langchain_ai_handler.py:18-20]() |

## Performance & AI Handler Testing

The `tests/e2e_tests/langchain_ai_handler.py` script provides a specialized E2E test for the `LangChainOpenAIHandler`. It includes:
- **Concurrency Test:** Uses `asyncio.gather` to send multiple simultaneous requests to the LLM via `handler.chat_completion` to verify thread safety [tests/e2e_tests/langchain_ai_handler.py:30-40]().
- **Performance Metrics:** Calculates "Average time per request" and "Requests per second" [tests/e2e_tests/langchain_ai_handler.py:44-49]().
- **Multi-modal Verification:** Tests image path handling in chat completions by passing `img_path` [tests/e2e_tests/langchain_ai_handler.py:67-73]().

**Sources:** [tests/e2e_tests/langchain_ai_handler.py:1-90]()

---

# Page: Prompt Engineering & Settings Files

# Prompt Engineering & Settings Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/custom_merge_loader.py](pr_agent/custom_merge_loader.py)
- [pr_agent/settings/custom_labels.toml](pr_agent/settings/custom_labels.toml)
- [pr_agent/settings/pr_custom_labels.toml](pr_agent/settings/pr_custom_labels.toml)
- [pr_agent/settings/pr_help_docs_headings_prompts.toml](pr_agent/settings/pr_help_docs_headings_prompts.toml)
- [pr_agent/settings/pr_help_docs_prompts.toml](pr_agent/settings/pr_help_docs_prompts.toml)
- [pr_agent/settings/pr_help_prompts.toml](pr_agent/settings/pr_help_prompts.toml)
- [pr_agent/settings/pr_information_from_user_prompts.toml](pr_agent/settings/pr_information_from_user_prompts.toml)
- [pr_agent/settings/pr_questions_prompts.toml](pr_agent/settings/pr_questions_prompts.toml)
- [pr_agent/settings/pr_update_changelog_prompts.toml](pr_agent/settings/pr_update_changelog_prompts.toml)
- [pr_agent/tools/pr_help_message.py](pr_agent/tools/pr_help_message.py)

</details>



This section provides a high-level overview of how PR-Agent manages its logic through structured prompts and configuration files. PR-Agent relies on a combination of TOML-based settings, Jinja2 templating, and YAML response schemas to guide LLM behavior across different tools.

## Prompt Infrastructure Overview

PR-Agent's "intelligence" is defined primarily in `.toml` files located in the `pr_agent/settings/` directory. These files contain the system and user personas that define how the agent interacts with code diffs and user queries.

### Components of a Prompt
1.  **System Persona**: Defines the role (e.g., "Doc-helper" or "PR-Reviewer"), tone, and general constraints [pr_agent/settings/pr_help_prompts.toml:2-9]().
2.  **Jinja2 Templating**: Used to inject dynamic context such as PR descriptions, diffs, and user questions into the prompt at runtime using `Environment` and `StrictUndefined` for safety [pr_agent/tools/pr_help_message.py:51-53]().
3.  **YAML Response Schema**: Most prompts include a Pydantic-style definition of a YAML object that the LLM must return. This ensures that the agent's output can be programmatically parsed by `load_yaml` utilities [pr_agent/settings/pr_help_prompts.toml:12-22]().

### Prompt to Code Mapping
The following diagram illustrates how natural language prompts in TOML files are bridged to the Python execution environment.

**Prompt Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (TOML)"
        A["pr_reviewer_prompts.toml"]
        B["pr_custom_labels.toml"]
        C["pr_help_prompts.toml"]
    end

    subgraph "Code Entity Space (Python)"
        D["TokenHandler"]
        E["jinja2.Environment"]
        F["BaseAiHandler / LiteLLMAIHandler"]
        G["load_yaml() Utility"]
    end

    A --> E
    B --> E
    C --> E
    E --> D["TokenHandler (count_tokens)"]
    D --> F["ai_handler.chat_completion()"]
    F --> G["load_yaml (Parse Response)"]
```
Sources: [pr_agent/tools/pr_help_message.py:33-56](), [pr_agent/settings/pr_help_prompts.toml:1-22](), [pr_agent/settings/pr_custom_labels.toml:1-46]()

---

## Security Model: Custom Merge Loader

To prevent malicious configuration injections, PR-Agent uses a `custom_merge_loader.py`. This loader wraps the Dynaconf settings management to enforce strict security boundaries when merging user-provided configurations (like `.pr_agent.toml` in a repo) with global settings.

### Key Security Constraints
*   **Forbidden Directives**: The loader explicitly blocks keys that allow dynamic file inclusion or code execution, such as `includes`, `preload`, and `settings_module` [pr_agent/custom_merge_loader.py:116-146]().
*   **File Validation**: Only `.toml` files are permitted [pr_agent/custom_merge_loader.py:58-60](), and they are subject to size limits (100MB) to prevent memory exhaustion attacks [pr_agent/custom_merge_loader.py:26-68]().
*   **Nesting Limit**: To prevent stack overflow during parsing, a `MAX_DEPTH` of 50 is enforced during validation [pr_agent/custom_merge_loader.py:112]().

**Security Validation Flow**
```mermaid
graph TD
    subgraph "Configuration Input"
        File[".pr_agent.toml"]
    end

    subgraph "custom_merge_loader.py"
        Load["load() function"]
        SizeCheck["Path.stat().st_size Check"]
        SecVal["validate_file_security()"]
        Forbidden["forbidden_keys_to_reasons Check"]
    end

    File --> Load
    Load --> SizeCheck
    SizeCheck --> SecVal
    SecVal --> Forbidden
    Forbidden -- "Pass" --> Merge["obj.set(k, v)"]
    Forbidden -- "Fail" --> Error["SecurityError / get_logger().error"]
```
Sources: [pr_agent/custom_merge_loader.py:8-101](), [pr_agent/custom_merge_loader.py:116-146]()

---

## Configuration Hierarchy

PR-Agent uses a hierarchical configuration system. The default values are stored in `configuration.toml`, but these can be overridden at multiple levels.

| Level | File / Source | Description |
| :--- | :--- | :--- |
| **Default** | `configuration.toml` | Base settings for all tools, models, and thresholds. |
| **Global** | Global Config | Managed via `use_global_settings_file`. |
| **Repository** | `.pr_agent.toml` | Per-repo overrides (e.g., `extra_instructions` or `enable_custom_labels`) [pr_agent/settings/custom_labels.toml:1-2](). |
| **Environment** | ENV Vars | Highest precedence for secrets and core overrides. |

Sources: [pr_agent/config_loader.py:8-25](), [pr_agent/settings/custom_labels.toml:1-2]()

---

## Child Pages

### [Reviewer & Improve Prompts](#8.1)
Details the prompts used for the `/review` and `/improve` commands. This includes the logic for `PRReview` and `PRCodeSuggestions` schemas, how hunks are formatted for the LLM, and the multi-stage self-reflection process.
*   **Files**: `pr_reviewer_prompts.toml`, `pr_code_suggestions_prompts.toml`, `pr_custom_labels.toml`.

### [Describe, Ask & Other Prompt Files](#8.2)
Covers the utility prompts for describing PRs, answering questions, and generating documentation. It explains how variables like `snippets` and `question` are populated for the `PRHelpMessage` and `PRQuestions` tools.
*   **Files**: `pr_description_prompts.toml`, `pr_help_prompts.toml`, `pr_questions_prompts.toml`, `pr_update_changelog_prompts.toml`, `pr_information_from_user_prompts.toml`.

Sources: [pr_agent/tools/pr_help_message.py:32-46](), [pr_agent/settings/pr_help_prompts.toml:1-10](), [pr_agent/settings/pr_questions_prompts.toml:1-7]()

---

# Page: Reviewer & Improve Prompts

# Reviewer & Improve Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/algo/utils.py](pr_agent/algo/utils.py)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml)
- [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml](pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml)
- [pr_agent/settings/pr_evaluate_prompt_response.toml](pr_agent/settings/pr_evaluate_prompt_response.toml)
- [pr_agent/settings/pr_reviewer_prompts.toml](pr_agent/settings/pr_reviewer_prompts.toml)
- [pr_agent/tools/pr_reviewer.py](pr_agent/tools/pr_reviewer.py)
- [tests/unittest/test_convert_to_markdown.py](tests/unittest/test_convert_to_markdown.py)
- [tests/unittest/test_load_yaml.py](tests/unittest/test_load_yaml.py)
- [tests/unittest/test_try_fix_yaml.py](tests/unittest/test_try_fix_yaml.py)

</details>



This page documents the prompt engineering layer for the core PR-Agent tools: `/review` and `/improve`. These prompts define the AI's persona, the structural format of the code diffs it receives, and the strict YAML schemas required for its responses.

## System & User Personas

PR-Agent uses a split prompt architecture (System and User) to guide the LLM. The system prompt defines the "PR-Reviewer" persona, setting the tone and high-level logic for analysis.

### PR-Reviewer Persona
The `PR-Reviewer` is designed to be a concise, constructive language model focused on new code changes (lines prefixed with `+`) [pr_agent/settings/pr_reviewer_prompts.toml:2-4](). It is instructed to avoid speculative flagging and to maintain a matter-of-fact, helpful tone without filler phrases like "Great job" or "Thanks for" [pr_agent/settings/pr_reviewer_prompts.toml:50-61]().

### Data Flow: Prompt Rendering
The prompts are stored as TOML files containing Jinja2 templates. At runtime, the `PRReviewer` or `PRCodeSuggestions` classes populate these templates with PR metadata and formatted diffs.

```mermaid
graph TD
    subgraph "Natural Language Space (Prompts)"
        A["pr_reviewer_prompts.toml"]
        B["pr_code_suggestions_prompts.toml"]
        F["pr_code_suggestions_reflect_prompts.toml"]
    end

    subgraph "Code Entity Space (Implementation)"
        C["PRReviewer class"]
        D["PRCodeSuggestions class"]
        E["LiteLLMAIHandler"]
    end

    C -->|"renders"| A
    D -->|"renders"| B
    D -->|"renders"| F
    A -->|"sent to"| E
    B -->|"sent to"| E
    F -->|"sent to"| E
```
**Sources:** [pr_agent/settings/pr_reviewer_prompts.toml:1-5](), [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml:1-7](), [pr_agent/tools/pr_reviewer.py:104-109]().

---

## Hunk Format Instructions

A critical component of the prompts is the instruction on how to interpret the custom diff format provided by PR-Agent's diff processing pipeline.

### The `__new hunk__` / `__old hunk__` Format
To help the LLM distinguish between additions and deletions without relying solely on standard unified diff syntax, PR-Agent uses explicit markers:
- **`__new hunk__`**: Contains the updated code with line numbers for reference [pr_agent/settings/pr_reviewer_prompts.toml:18-22]().
- **`__old hunk__`**: Shows the removed code for context [pr_agent/settings/pr_reviewer_prompts.toml:23-27]().

The LLM is specifically instructed that line numbers in the `__new hunk__` are for reference only and are not part of the actual code [pr_agent/settings/pr_reviewer_prompts.toml:40]().

**Sources:** [pr_agent/settings/pr_reviewer_prompts.toml:7-47](), [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:45-78](), [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts.toml:40-47]().

---

## Response Schemas (YAML)

The LLM must return a valid YAML object that adheres to Pydantic-like definitions provided within the prompt. This ensures that the `Utility & Parsing Layer` can reliably convert the AI's response into structured Python objects.

### PRReview Schema
The `/review` tool expects a `$PRReview` object containing several components:
| Component | Description | Source |
| :--- | :--- | :--- |
| `KeyIssuesComponentLink` | Identifies bugs or issues with file paths and line ranges. | [pr_agent/settings/pr_reviewer_prompts.toml:81-86]() |
| `TicketCompliance` | (Optional) Checks if the PR fulfills requirements from linked tickets. | [pr_agent/settings/pr_reviewer_prompts.toml:97-103]() |
| `ContributionTimeCost` | Estimates the time required to review based on complexity. | [pr_agent/settings/pr_reviewer_prompts.toml:107-111]() |
| `TodoSection` | Scans for literal `TODO` comments in the new code. | [pr_agent/settings/pr_reviewer_prompts.toml:89-93]() |

### PRCodeSuggestions Schema
The `/improve` tool uses the `$PRCodeSuggestions` schema:
- **`existing_code`**: A snippet from the PR diff to be modified. It must preserve indentation and original formatting [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml:80]().
- **`improved_code`**: The suggested replacement snippet [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml:82]().
- **`label`**: Categorization such as `security`, `performance`, or `best practice` [pr_agent/settings/code_suggestions/pr_code_suggestions_prompts_not_decoupled.toml:85]().

---

## Self-Reflection Prompt

The `/improve` tool employs a "Self-Reflection" step to improve suggestion quality. After an initial set of suggestions is generated, a second LLM call (the reflection call) is made to evaluate them.

### Evaluation Logic
The `pr_code_suggestions_reflect_prompt` tasks the model with:
1. **Scoring**: Assigning a score from 0 to 10 based on impact and correctness [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:91]().
2. **Filtering**: Assigning a score of 0 to suggestions that are wrong, contradictory, or focus on trivialities like docstrings and imports [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:36-41]().
3. **Line Mapping**: Detecting the exact line numbers in the `__new hunk__` that correspond to the `existing_code` snippet [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:89-90]().

```mermaid
sequenceDiagram
    participant P as PRCodeSuggestions
    participant L as LLM (Generation)
    participant R as LLM (Reflection)
    
    P->>L: Sends pr_code_suggestions_prompt
    L-->>P: Returns initial suggestions (YAML)
    P->>R: Sends pr_code_suggestions_reflect_prompt + initial suggestions
    R-->>P: Returns scores and line numbers (YAML)
    Note over P: Deduplicates and filters suggestions based on score
```
**Sources:** [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:1-42](), [pr_agent/settings/code_suggestions/pr_code_suggestions_reflect_prompts.toml:84-96]().

---

## Parsing & Markdown Conversion

Once the LLM returns YAML, the `pr_agent/algo/utils.py` module handles the transformation into user-facing Markdown.

- **`load_yaml` / `try_fix_yaml`**: These functions attempt to parse the LLM output. `try_fix_yaml` includes heuristics to handle common LLM formatting errors, such as missing block scalar indicators (`|`), inconsistent indentation, or leading `+` marks in code snippets [pr_agent/algo/utils.py:22-30](), [tests/unittest/test_try_fix_yaml.py:122-157]().
- **`convert_to_markdown_v2`**: This function takes the parsed dictionary and generates the final PR comment. It maps internal keys to emojis (e.g., `Security concerns` -> `🔒`) and formats the "Estimated effort" as a visual bar (🔵🔵⚪⚪⚪) [pr_agent/algo/utils.py:141-191]().

```mermaid
graph LR
    subgraph "Parsing Pipeline"
        I["Raw LLM String"] --> J["try_fix_yaml()"]
        J --> K["load_yaml()"]
        K --> L["Python Dict"]
    end
    
    subgraph "UI Generation"
        L --> M["convert_to_markdown_v2()"]
        M --> N["Markdown Output"]
    end
```
**Sources:** [pr_agent/algo/utils.py:128-191](), [tests/unittest/test_convert_to_markdown.py:48-69](), [tests/unittest/test_load_yaml.py:8-16](), [tests/unittest/test_try_fix_yaml.py:3-157]().

---

# Page: Describe, Ask & Other Prompt Files

# Describe, Ask & Other Prompt Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/settings/custom_labels.toml](pr_agent/settings/custom_labels.toml)
- [pr_agent/settings/pr_add_docs.toml](pr_agent/settings/pr_add_docs.toml)
- [pr_agent/settings/pr_custom_labels.toml](pr_agent/settings/pr_custom_labels.toml)
- [pr_agent/settings/pr_description_prompts.toml](pr_agent/settings/pr_description_prompts.toml)
- [pr_agent/settings/pr_information_from_user_prompts.toml](pr_agent/settings/pr_information_from_user_prompts.toml)
- [pr_agent/settings/pr_line_questions_prompts.toml](pr_agent/settings/pr_line_questions_prompts.toml)
- [pr_agent/settings/pr_questions_prompts.toml](pr_agent/settings/pr_questions_prompts.toml)
- [pr_agent/settings/pr_update_changelog_prompts.toml](pr_agent/settings/pr_update_changelog_prompts.toml)
- [pr_agent/tools/pr_add_docs.py](pr_agent/tools/pr_add_docs.py)
- [pr_agent/tools/pr_description.py](pr_agent/tools/pr_description.py)
- [pr_agent/tools/pr_generate_labels.py](pr_agent/tools/pr_generate_labels.py)
- [pr_agent/tools/pr_line_questions.py](pr_agent/tools/pr_line_questions.py)
- [pr_agent/tools/pr_questions.py](pr_agent/tools/pr_questions.py)
- [pr_agent/tools/pr_update_changelog.py](pr_agent/tools/pr_update_changelog.py)

</details>



This page documents the secondary set of prompt configuration files and the tools that utilize them: `/describe`, `/ask`, `/add_docs`, `/update_changelog`, and `/ask_line`. These tools focus on PR metadata, documentation, and interactive querying, complementing the core review and improvement tools.

## Overview of Prompt Files

The prompt system uses TOML files to define `system` and `user` personas. These prompts are rendered using **Jinja2**, allowing for dynamic injection of PR metadata, diffs, and configuration-specific logic (e.g., custom labels or semantic file types).

### Supported Prompt Files and Schemas

| Prompt File | Tool | Primary Output Format | Key Jinja2 Variables |
| :--- | :--- | :--- | :--- |
| `pr_description_prompts.toml` | `/describe` | YAML (Pydantic-like) | `diff`, `extra_instructions`, `commit_messages_str`, `enable_pr_diagram` |
| `pr_questions_prompts.toml` | `/ask` | Markdown | `diff`, `questions`, `description`, `title` |
| `pr_add_docs.toml` | `/add_docs` | YAML | `diff`, `docs_for_language`, `docs_style` |
| `pr_update_changelog_prompts.toml` | `/update_changelog` | Markdown | `diff`, `changelog_file_str`, `today`, `pr_link` |
| `pr_line_questions_prompts.toml` | `/ask_line` | Markdown | `full_hunk`, `selected_lines`, `conversation_history` |
| `pr_custom_labels.toml` | Labeling | YAML | `custom_labels_class`, `enable_custom_labels` |

**Sources:** [pr_agent/settings/pr_description_prompts.toml:1-94](), [pr_agent/settings/pr_questions_prompts.toml:1-43](), [pr_agent/settings/pr_add_docs.toml:1-126](), [pr_agent/settings/pr_update_changelog_prompts.toml:1-70](), [pr_agent/settings/pr_custom_labels.toml:1-86]().

---

## Tool Implementation & Data Flow

Each tool follows a standard lifecycle:
1. **Initialization**: Fetching PR metadata and initializing the `TokenHandler`.
2. **Context Preparation**: Fetching the diff and populating the `self.vars` dictionary.
3. **Prompt Rendering**: Using Jinja2 to combine the TOML templates with `self.vars`.
4. **AI Interaction**: Calling the `BaseAiHandler` (typically `LiteLLMAIHandler`).
5. **Post-processing**: Parsing YAML/Markdown and publishing to the Git provider.

### PR Description (/describe)

The `PRDescription` tool generates a comprehensive summary of the PR, including a title, bulleted description, and a file-by-file walkthrough.

**Key Logic:**
- **Semantic File Types**: If `enable_semantic_files_types` is true, the prompt includes a `FileDescription` Pydantic-like schema to categorize changes per file [pr_agent/settings/pr_description_prompts.toml:35-44]().
- **Mermaid Diagrams**: It can generate a `changes_diagram` using Mermaid LR flowchart syntax [pr_agent/settings/pr_description_prompts.toml:50-52]().
- **Ticket Integration**: It calls `extract_and_cache_pr_tickets` to provide related ticket context to the LLM [pr_agent/tools/pr_description.py:105-105]().

### Ask & Line Questions (/ask, /ask_line)

These tools allow interactive querying of the PR.

- **PRQuestions**: Handles general questions about the entire PR diff. It supports multi-modal input by identifying image links or attachments in the user's comment via `identify_image_in_comment` [pr_agent/tools/pr_questions.py:81-92]().
- **PR_LineQuestions**: Specifically designed for queries on a specific line or hunk. It can load `conversation_history` from GitHub review threads via `_load_conversation_history` to provide context for follow-up questions [pr_agent/tools/pr_line_questions.py:103-146]().

### Documentation & Changelog

- **PRAddDocs**: Identifies undocumented components (functions, classes) in the `__new hunk__` and generates language-specific documentation via the `docs_for_language` variable [pr_agent/settings/pr_add_docs.toml:34-39]().
- **PRUpdateChangelog**: Reads the existing `CHANGELOG.md` and generates a minimal entry for the new changes, adhering to the file's existing style [pr_agent/settings/pr_update_changelog_prompts.toml:2-7]().

---

## Technical Architecture Diagrams

### Data Flow: From Command to Git Provider

The following diagram bridges the **Natural Language Space** (prompts) to the **Code Entity Space** (Classes and Providers).

```mermaid
graph TD
    subgraph "Natural Language Space (Prompts)"
        A1["pr_description_prompts.toml"]
        A2["pr_questions_prompts.toml"]
        A3["pr_add_docs.toml"]
    end

    subgraph "Logic Layer (Code Entities)"
        B1["PRDescription.run()"]
        B2["PRQuestions.run()"]
        B3["PRAddDocs.run()"]
        C["TokenHandler"]
        D["LiteLLMAIHandler"]
    end

    subgraph "Git Provider Space"
        E["GithubProvider"]
        F["GitLabProvider"]
        G["BitbucketProvider"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3

    B1 & B2 & B3 --> C
    B1 & B2 & B3 --> D
    
    D -- "chat_completion response" --> B1 & B2 & B3
    
    B1 -- "publish_comment / publish_labels" --> E & F & G
    B2 -- "publish_comment" --> E & F & G
    B3 -- "publish_code_suggestions" --> E & F & G
```
**Sources:** [pr_agent/tools/pr_description.py:95-150](), [pr_agent/tools/pr_questions.py:53-79](), [pr_agent/tools/pr_add_docs.py:50-70]().

### Rendering Pipeline: Jinja2 and Token Management

This diagram illustrates how `TokenHandler` and Jinja2 interact to ensure prompts fit within model constraints.

```mermaid
sequenceDiagram
    participant T as "Tool Class (e.g. PRDescription)"
    participant TH as "TokenHandler"
    participant J as "Jinja2 Environment"
    participant AI as "LiteLLMAIHandler"

    T->>TH: "Initialize with system/user prompt templates"
    T->>T: "Fetch Diff via get_pr_diff()"
    T->>J: "Render(system_template, self.vars)"
    T->>J: "Render(user_template, self.vars)"
    J-->>T: "system_prompt, user_prompt strings"
    T->>AI: "chat_completion(model, system, user)"
    AI-->>T: "response (YAML/Markdown)"
```
**Sources:** [pr_agent/tools/pr_description.py:83-89](), [pr_agent/tools/pr_update_changelog.py:104-112](), [pr_agent/tools/pr_questions.py:104-117]().

---

## Key Functions and Variables

### Jinja2 Variable Injection
The `self.vars` dictionary is the central data structure for prompt rendering. Common keys include:
- `diff`: The processed Git diff string [pr_agent/tools/pr_description.py:68-68]().
- `extra_instructions`: User-provided overrides from configuration [pr_agent/tools/pr_description.py:69-69]().
- `commit_messages_str`: A concatenated string of PR commit messages [pr_agent/tools/pr_description.py:70-70]().
- `custom_labels_class`: Dynamically generated Pydantic class string for custom labeling logic [pr_agent/tools/pr_description.py:72-72]().

### YAML Parsing and Sanitization
Tools like `/describe` and `/add_docs` expect YAML responses.
- `load_yaml`: A utility in `pr_agent/algo/utils.py` used to convert LLM output into Python dictionaries [pr_agent/tools/pr_description.py:19-19]().
- **Sanitization**: `PRQuestions` includes `gitlab_protections` to prevent the LLM from generating GitHub-specific quick actions (e.g., `/approve`) when interacting with GitLab [pr_agent/tools/pr_questions.py:119-127]().

### Changelog Pushing
The `PRUpdateChangelog` tool has a specialized method `_push_changelog_update` which uses the `create_or_update_pr_file` method of the `GitProvider` to physically commit the updated `CHANGELOG.md` back to the PR branch [pr_agent/tools/pr_update_changelog.py:143-153]().

**Sources:** [pr_agent/tools/pr_description.py:63-78](), [pr_agent/tools/pr_questions.py:128-144](), [pr_agent/tools/pr_update_changelog.py:125-141]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/usage-guide/additional_configurations.md](docs/docs/usage-guide/additional_configurations.md)
- [docs/docs/usage-guide/changing_a_model.md](docs/docs/usage-guide/changing_a_model.md)
- [pr_agent/algo/__init__.py](pr_agent/algo/__init__.py)
- [pr_agent/algo/ai_handlers/litellm_ai_handler.py](pr_agent/algo/ai_handlers/litellm_ai_handler.py)
- [pr_agent/algo/git_patch_processing.py](pr_agent/algo/git_patch_processing.py)
- [pr_agent/algo/pr_processing.py](pr_agent/algo/pr_processing.py)
- [pr_agent/algo/utils.py](pr_agent/algo/utils.py)
- [pr_agent/git_providers/bitbucket_provider.py](pr_agent/git_providers/bitbucket_provider.py)
- [pr_agent/git_providers/git_provider.py](pr_agent/git_providers/git_provider.py)
- [pr_agent/git_providers/github_provider.py](pr_agent/git_providers/github_provider.py)
- [pr_agent/git_providers/gitlab_provider.py](pr_agent/git_providers/gitlab_provider.py)
- [pr_agent/secret_providers/__init__.py](pr_agent/secret_providers/__init__.py)
- [pr_agent/servers/bitbucket_app.py](pr_agent/servers/bitbucket_app.py)
- [pr_agent/servers/github_app.py](pr_agent/servers/github_app.py)
- [pr_agent/servers/gitlab_webhook.py](pr_agent/servers/gitlab_webhook.py)
- [pr_agent/settings/.secrets_template.toml](pr_agent/settings/.secrets_template.toml)
- [pr_agent/settings/configuration.toml](pr_agent/settings/configuration.toml)
- [pr_agent/settings/pr_description_prompts.toml](pr_agent/settings/pr_description_prompts.toml)
- [pr_agent/settings/pr_reviewer_prompts.toml](pr_agent/settings/pr_reviewer_prompts.toml)
- [pr_agent/tools/pr_code_suggestions.py](pr_agent/tools/pr_code_suggestions.py)
- [pr_agent/tools/pr_description.py](pr_agent/tools/pr_description.py)
- [pr_agent/tools/pr_generate_labels.py](pr_agent/tools/pr_generate_labels.py)
- [pr_agent/tools/pr_reviewer.py](pr_agent/tools/pr_reviewer.py)
- [tests/unittest/test_convert_to_markdown.py](tests/unittest/test_convert_to_markdown.py)
- [tests/unittest/test_extend_patch.py](tests/unittest/test_extend_patch.py)
- [tests/unittest/test_get_max_tokens.py](tests/unittest/test_get_max_tokens.py)
- [tests/unittest/test_litellm_api_key_guard.py](tests/unittest/test_litellm_api_key_guard.py)
- [tests/unittest/test_litellm_reasoning_effort.py](tests/unittest/test_litellm_reasoning_effort.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the PR-Agent project. It serves as a reference for onboarding engineers to understand the internal language and implementation details of the system.

## Core Concepts & Terms

### PR Compression Strategy
The algorithmic process of reducing a large Git diff into a format that fits within an LLM's token limit without losing critical context. This involves pruning deleted hunks, skipping certain file types, and using adaptive token-aware fitting.
*   **Implementation:** `pr_agent/algo/pr_processing.py` handles the high-level logic of choosing between full diffs or compressed versions [pr_agent/algo/pr_processing.py:38-82]().
*   **Key Parameters:** `max_model_tokens`, `patch_extra_lines_before`, and `patch_extra_lines_after` [pr_agent/settings/configuration.toml:33-41]().

### Token Budgeting
The management of available context window space. PR-Agent reserves a portion of the model's `MAX_TOKENS` for the system prompt and the expected AI response (output buffer), allocating the remainder to the PR diff and description.
*   **Implementation:** `TokenHandler` class in `pr_agent/algo/token_handler.py` [pr_agent/algo/token_handler.py:1-20]().
*   **Thresholds:** `OUTPUT_BUFFER_TOKENS_SOFT_THRESHOLD` (1500) and `OUTPUT_BUFFER_TOKENS_HARD_THRESHOLD` (1000) are used to trigger pruning [pr_agent/algo/pr_processing.py:26-27]().

### Hunk
A specific block of changes within a Git diff. In PR-Agent, hunks are often processed with line numbers and "extended" to include surrounding code for better AI understanding. The system uses a custom `__new hunk__` and `__old hunk__` format to present these to the LLM.
*   **Implementation:** `FilePatchInfo` stores hunk data [pr_agent/algo/types.py:1-15]().
*   **Formatting:** Defined in prompt templates like `pr_reviewer_prompts.toml` [pr_agent/settings/pr_reviewer_prompts.toml:17-27]().
*   **Processing:** `decouple_and_convert_to_hunks_with_lines_numbers` in `pr_agent/algo/git_patch_processing.py` [pr_agent/algo/git_patch_processing.py:9-11]().

### Dynamic Context
A feature that allows the agent to expand the code snippet provided to the LLM beyond the immediate diff hunk, attempting to reach the boundaries of the enclosing function or class using AST or regex.
*   **Configuration:** `allow_dynamic_context` and `max_extra_lines_before_dynamic_context` [pr_agent/settings/configuration.toml:38-39]().

### AI Metadata
Information added to diff headers or PR descriptions to assist the AI in identifying specific code regions or providing persistence across multiple tool runs.
*   **Implementation:** `add_ai_metadata_to_diff_files` [pr_agent/algo/pr_processing.py:12-13]().
*   **Trigger:** Enabled via `config.enable_ai_metadata` [pr_agent/settings/configuration.toml:60]().

---

## Technical Architecture Mapping

The following diagram bridges the gap between high-level concepts and the specific code entities that implement them.

### Data Flow: From Diff to Prompt
This diagram shows how raw Git data is transformed by internal classes before being sent to the AI.

```mermaid
graph TD
    subgraph "Git Provider Space"
        GP["GitProvider (Abstract)"]
        GHP["GithubProvider"]
        GLP["GitLabProvider"]
    end

    subgraph "Processing Space"
        PP["pr_processing.py"]
        TH["TokenHandler"]
        GPP["git_patch_processing.py"]
    end

    subgraph "AI Space"
        BAH["BaseAiHandler"]
        LAI["LiteLLMAIHandler"]
    end

    GHP -- "get_diff_files()" --> PP
    GLP -- "get_diff_files()" --> PP
    PP -- "count_tokens()" --> TH
    PP -- "extend_patch()" --> GPP
    GPP -- "Formatted Hunks" --> TH
    TH -- "Final Prompt" --> LAI
    LAI -- "acompletion()" --> LiteLLM["LiteLLM Library"]
```
**Sources:** [pr_agent/git_providers/github_provider.py:32-50](), [pr_agent/algo/pr_processing.py:38-43](), [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30-40]().

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Incremental Review** | A mode (`-i`) that reviews only the changes since the last time the agent reviewed the PR. | [pr_agent/tools/pr_reviewer.py:49-52]() |
| **Self-Reflection** | A second AI pass where the agent reviews its own suggestions to ensure high quality and relevance. | [pr_agent/tools/pr_code_suggestions.py:112-116]() |
| **Committable Suggestion** | A code suggestion formatted as a platform-native suggestion block that the user can apply with one click. | [pr_agent/settings/configuration.toml:134-135]() |
| **Dual Publishing** | Publishing a suggestion both in a summary table and as an inline committable comment based on a score threshold. | [pr_agent/tools/pr_code_suggestions.py:133-135]() |
| **Reasoning Effort** | A parameter for specific models (like OpenAI o1/o3) to control internal "thought" time. | [pr_agent/algo/ai_handlers/litellm_ai_handler.py:16-22]() |
| **Ticket Compliance** | Checking if the PR changes match the requirements of linked Jira/GitHub/GitLab tickets. | [pr_agent/tools/ticket_pr_compliance_check.py:26-30]() |
| **Model Registry** | A hardcoded mapping of model names to their maximum context window sizes. | [pr_agent/algo/__init__.py:1-131]() |

---

## AI Handler & Provider Mapping

This diagram maps the abstraction layers used to support multiple AI models and Git platforms.

```mermaid
classDiagram
    class GitProvider {
        <<abstract>>
        +get_diff_files()
        +publish_comment()
        +get_pr_description()
    }
    class GithubProvider {
        +set_pr(pr_url)
        +publish_code_suggestions()
    }
    class GitLabProvider {
        +publish_inline_comment()
    }
    
    class BaseAiHandler {
        <<abstract>>
        +chat_completion()
    }
    class LiteLLMAIHandler {
        +api_base
        +azure
        +acompletion()
    }

    GitProvider <|-- GithubProvider
    GitProvider <|-- GitLabProvider
    BaseAiHandler <|-- LiteLLMAIHandler
```
**Sources:** [pr_agent/git_providers/git_provider.py:28-30](), [pr_agent/git_providers/github_provider.py:32-33](), [pr_agent/algo/ai_handlers/base_ai_handler.py:18-20](), [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30-37]().

---

## Abbreviations & Jargon

*   **LLM:** Large Language Model (e.g., GPT-4o, Claude 3.7).
*   **GFM:** GitHub Flavored Markdown. Used to check if a provider supports specific formatting like tables or Mermaid diagrams [pr_agent/git_providers/github_provider.py:85-86]().
*   **PR/MR:** Pull Request (GitHub/Bitbucket/Azure) or Merge Request (GitLab). Codebase uses these interchangeably but often defaults to "PR" in tool names [pr_agent/tools/pr_description.py:33-35]().
*   **CLI Mode:** When the agent is run from a terminal rather than as a webhook service [pr_agent/settings/configuration.toml:43]().
*   **Extended Thinking:** A specific feature for Claude reasoning models that allows for larger internal reasoning budgets [pr_agent/settings/configuration.toml:62-65]().
*   **Persistent Comment:** A single comment that the agent updates repeatedly instead of posting new comments for every run [pr_agent/settings/configuration.toml:88]().
*   **Model Weak/Reasoning:** Configuration aliases for specific tasks; `model_weak` is used for simpler tasks like description generation, while `model_reasoning` is for complex self-reflection [pr_agent/algo/utils.py:34-40]().

**Sources:** [pr_agent/settings/configuration.toml:1-155](), [pr_agent/algo/__init__.py:1-131](), [pr_agent/tools/pr_code_suggestions.py:34-152](), [pr_agent/algo/utils.py:34-79]().