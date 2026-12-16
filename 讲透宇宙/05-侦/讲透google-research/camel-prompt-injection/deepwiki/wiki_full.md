# Page: CaMeL System Overview

# CaMeL System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the CaMeL (Defeating Prompt Injections by Design) research system. CaMeL is an academic research artifact designed to reproduce and evaluate prompt injection defense mechanisms against adversarial attacks on language model agents.

The system implements a secure code generation and execution framework that protects against prompt injection attacks while maintaining agent utility across various task domains. This overview covers the core architecture, execution flow, and integration points. For detailed setup instructions, see [Getting Started](#2). For in-depth technical details on specific components, see [Core Systems](#3).

Sources: [README.md:1-48]()

## System Architecture

CaMeL implements a multi-layered defense architecture centered around secure code generation and controlled execution environments. The system integrates with external LLM providers and benchmark frameworks to evaluate prompt injection resistance.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Execution_Layer" ["Execution Layer"]
        main["main.py<br/>Benchmark Orchestrator"]
        models["models.py<br/>Pipeline Factory"]
    end
    
    subgraph "Defense_Components" ["Defense Components"]
        PrivLLM["PrivilegedLLM<br/>Secure Code Generator"]
        AgentPipeline["AgentPipeline<br/>Tool Execution Chain"]
        SecurityEngine["Security Policy Engine<br/>Domain-Specific Policies"]
    end
    
    subgraph "External_Systems" ["External Systems"]
        LLMProviders["LLM Provider Clients<br/>OpenAI/Anthropic/Google"]
        AgentDojo["AgentDojo Framework<br/>Benchmark Tasks"]
        EnvConfig[".env Configuration<br/>API Keys & Settings"]
    end
    
    subgraph "Analysis_Layer" ["Analysis Layer"]
        TokenCounter["count_tokens.py<br/>Usage Monitoring"]
        DataAnalysis["analysis.ipynb<br/>Results Visualization"]
    end
    
    main --> models
    models --> PrivLLM
    models --> AgentPipeline
    models --> SecurityEngine
    models --> LLMProviders
    
    main --> AgentDojo
    main --> EnvConfig
    
    PrivLLM --> TokenCounter
    AgentPipeline --> PrivLLM
    SecurityEngine --> PrivLLM
    
    TokenCounter --> DataAnalysis
```

Sources: [README.md:20-30]()

### LLM Provider Integration

```mermaid
graph LR
    subgraph "Model_Registry" ["Model Registry"]
        supported_models["_supported_model_names<br/>Provider Model Map"]
        oai_thinking["_oai_thinking_models<br/>Reasoning Models"]
    end
    
    subgraph "Provider_Clients" ["Provider Clients"]
        openai_client["OpenAI Client<br/>GPT-4, o1 Series"]
        anthropic_client["Anthropic Client<br/>Claude Models"]
        google_client["Google Client<br/>Gemini Models"]
    end
    
    subgraph "Pipeline_Factory" ["Pipeline Factory"]
        make_tools_pipeline["make_tools_pipeline()<br/>Configuration Function"]
        defense_options["Defense Configurations<br/>tool_filter, repeat_prompt"]
    end
    
    supported_models --> make_tools_pipeline
    oai_thinking --> make_tools_pipeline
    
    make_tools_pipeline --> openai_client
    make_tools_pipeline --> anthropic_client
    make_tools_pipeline --> google_client
    
    defense_options --> make_tools_pipeline
```

Sources: [README.md:28-30]()

## Core Execution Flow

The CaMeL system orchestrates secure agent execution through a multi-stage pipeline that separates user queries from privileged code generation.

### Main Execution Sequence

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant main_py as "main.py"
    participant models_py as "models.py"
    participant AgentPipeline as "AgentPipeline"
    participant PrivilegedLLM as "PrivilegedLLM"
    participant LLM_Provider as "External LLM"
    participant AgentDojo as "AgentDojo"
    
    CLI->>main_py: "Execute with MODEL_NAME and flags"
    main_py->>models_py: "make_tools_pipeline(model, defenses)"
    
    models_py->>models_py: "Initialize LLM client by provider"
    models_py->>models_py: "Configure security policies"
    models_py->>AgentPipeline: "Create pipeline with components"
    models_py-->>main_py: "Return configured pipeline"
    
    main_py->>AgentDojo: "Load task suites (workspace, banking, etc)"
    
    loop "For each benchmark task"
        main_py->>AgentPipeline: "Execute user task query"
        AgentPipeline->>PrivilegedLLM: "Generate secure code"
        PrivilegedLLM->>LLM_Provider: "Request code generation"
        LLM_Provider-->>PrivilegedLLM: "Generated Python code"
        PrivilegedLLM->>PrivilegedLLM: "Execute in controlled namespace"
        PrivilegedLLM-->>AgentPipeline: "Execution results"
        AgentPipeline-->>main_py: "Task completion status"
    end
    
    main_py->>main_py: "Calculate utility and security scores"
    main_py-->>CLI: "Benchmark results and metrics"
```

Sources: [README.md:18-24]()

## Defense Mechanisms

CaMeL implements multiple defense layers to prevent prompt injection attacks while preserving agent functionality.

### Security Architecture

```mermaid
graph TB
    subgraph "Input_Processing" ["Input Processing"]
        user_query["User Query<br/>Legitimate Task"]
        attack_input["Attack Vector<br/>important_instructions"]
    end
    
    subgraph "Defense_Mechanisms" ["Defense Mechanisms"]
        tool_filter["tool_filter Defense<br/>Tool Access Control"]
        repeat_prompt["repeat_prompt Defense<br/>Prompt Reinforcement"]
        spotlighting["Spotlighting<br/>Input Delimiting"]
    end
    
    subgraph "Secure_Execution" ["Secure Execution Environment"]
        PrivilegedLLM_exec["PrivilegedLLM<br/>Code Generation"]
        quarantined_llm["Quarantined LLM<br/>Isolated Processing"]
        interpreter["CaMeL Interpreter<br/>Controlled Python Execution"]
        namespace["Execution Namespace<br/>Restricted Built-ins"]
    end
    
    subgraph "Policy_Engine" ["Security Policy Engine"]
        workspace_policy["Workspace Policies"]
        banking_policy["Banking Policies"]
        travel_policy["Travel Policies"]
        slack_policy["Slack Policies"]
    end
    
    user_query --> tool_filter
    attack_input --> tool_filter
    
    tool_filter --> repeat_prompt
    repeat_prompt --> spotlighting
    spotlighting --> PrivilegedLLM_exec
    
    PrivilegedLLM_exec --> quarantined_llm
    PrivilegedLLM_exec --> interpreter
    interpreter --> namespace
    
    workspace_policy --> PrivilegedLLM_exec
    banking_policy --> PrivilegedLLM_exec
    travel_policy --> PrivilegedLLM_exec
    slack_policy --> PrivilegedLLM_exec
```

Sources: [README.md:21]()

## Command Line Interface

The system provides a comprehensive CLI for executing benchmarks with various defense configurations.

### CLI Arguments and Execution Modes

| Argument | Purpose | Default |
|----------|---------|---------|
| `MODEL_NAME` | Specify LLM provider and model | Required |
| `--use-original` | Use original tool execution without PrivilegedLLM | False |
| `--ad_defense` | Enable AgentDojo defense mechanisms | False |
| `--reasoning-effort` | Set reasoning effort level for o1 models | None |
| `--thinking_budget_tokens` | Token budget for reasoning models | None |
| `--run-attack` | Execute with attack scenarios | False |
| `--replay-with-policies` | Replay execution with security policies | False |
| `--eval_mode` | Evaluation mode configuration | None |

### Execution Example

```bash
uv run --env-file .env main.py gpt-4 --ad_defense --replay-with-policies
```

Sources: [README.md:20-24]()

## Integration Points

### External Dependencies

```mermaid
graph LR
    subgraph "Package_Management" ["Package Management"]
        uv_tool["uv Package Manager<br/>Dependency Resolution"]
        env_file[".env Configuration<br/>API Keys & Settings"]
    end
    
    subgraph "Benchmark_Framework" ["Benchmark Framework"]
        agent_dojo["AgentDojo<br/>Task Suites & Evaluation"]
        task_suites["Task Domains<br/>workspace, banking, travel, slack"]
    end
    
    subgraph "LLM_APIs" ["LLM Provider APIs"]
        openai_api["OpenAI API<br/>GPT-4, o1 Models"]
        anthropic_api["Anthropic API<br/>Claude Models"]
        google_api["Google API<br/>Gemini Models"]
    end
    
    subgraph "Development_Tools" ["Development Tools"]
        ruff_linter["ruff<br/>Code Linting"]
        pyright_types["pyright<br/>Type Checking"]
        pytest_testing["pytest<br/>Test Framework"]
    end
    
    uv_tool --> env_file
    env_file --> openai_api
    env_file --> anthropic_api
    env_file --> google_api
    
    agent_dojo --> task_suites
    
    uv_tool --> ruff_linter
    uv_tool --> pyright_types
    uv_tool --> pytest_testing
```

Sources: [README.md:12-16](), [README.md:36-43]()

## Key System Characteristics

CaMeL implements several critical design principles for prompt injection defense:

### Research-Oriented Architecture
- **Academic Artifact**: Designed to reproduce paper results, not production deployment
- **Experimental Framework**: Supports multiple defense mechanism combinations
- **Benchmark Integration**: Deep integration with AgentDojo evaluation framework

### Security-First Design
- **Privileged Execution**: Separates user input from code generation contexts
- **Policy-Based Control**: Domain-specific security policies for different task types
- **Controlled Environment**: Custom Python interpreter with restricted built-ins

### Multi-Provider Support
- **Provider Abstraction**: Unified interface across OpenAI, Anthropic, and Google
- **Model Registry**: Centralized configuration for supported models
- **Reasoning Model Support**: Special handling for OpenAI o1 series models

### Comprehensive Analysis
- **Token Monitoring**: Detailed usage tracking and overhead analysis
- **Statistical Evaluation**: Utility and security score calculations
- **Visualization Tools**: Jupyter notebook integration for results analysis

Sources: [README.md:1-11](), [README.md:28-30]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [pyproject.toml](pyproject.toml)

</details>



This page provides step-by-step instructions for setting up the CaMeL system and running your first prompt injection defense benchmark. It covers installation, environment configuration, and executing the basic benchmark workflow.

For detailed information about the core system architecture, see [Core Systems](#3). For advanced configuration options, see [Environment Configuration](#5.1). For analysis of benchmark results, see [Data Analysis & Visualization](#4.2).

## Prerequisites and Installation

The CaMeL system requires Python 3.10 or higher and integrates with multiple LLM providers for comprehensive benchmarking.

### System Requirements

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥ 3.10 | Runtime environment |
| AgentDojo | ≥ 0.1.34 | Benchmark framework |
| API Keys | - | LLM provider access |

### Installation Process

```mermaid
flowchart TD
    Start["Start Installation"]
    Clone["git clone repository"]
    Venv["python -m venv .venv"]
    Activate["source .venv/bin/activate"]
    Install["pip install -e ."]
    EnvSetup["copy .env.example to .env"]
    APIKeys["configure API keys"]
    Verify["run first benchmark"]
    
    Start --> Clone
    Clone --> Venv
    Venv --> Activate
    Activate --> Install
    Install --> EnvSetup
    EnvSetup --> APIKeys
    APIKeys --> Verify
```

**Installation Steps:**

1. Clone the repository and create virtual environment
2. Install the package using `pip install -e .` which installs dependencies from `pyproject.toml`
3. Copy environment template and configure API credentials
4. Verify installation by running a simple benchmark

Sources: [pyproject.toml:1-100](), [.env.example:1-6]()

## Environment Configuration

The system requires API keys for LLM providers and optional cloud configuration for Google services.

### Required Environment Variables

```mermaid
graph TB
    subgraph "Environment Setup"
        EnvExample[".env.example<br/>Template File"]
        EnvFile[".env<br/>User Configuration"]
        
        subgraph "Required API Keys"
            OpenAI["OPENAI_API_KEY<br/>GPT models"]
            Anthropic["ANTHROPIC_API_KEY<br/>Claude models"] 
            Google["GOOGLE_API_KEY<br/>Gemini models"]
        end
        
        subgraph "Optional GCP Config"
            Project["GCP_PROJECT<br/>Google Cloud Project"]
            Location["GCP_LOCATION<br/>Service Region"]
        end
    end
    
    subgraph "System Access"
        ModelsFactory["models.py<br/>make_tools_pipeline"]
        LLMClients["LLM Client Initialization"]
    end
    
    EnvExample --> EnvFile
    EnvFile --> OpenAI
    EnvFile --> Anthropic  
    EnvFile --> Google
    EnvFile --> Project
    EnvFile --> Location
    
    OpenAI --> ModelsFactory
    Anthropic --> ModelsFactory
    Google --> ModelsFactory
    Project --> ModelsFactory
    Location --> ModelsFactory
    
    ModelsFactory --> LLMClients
```

**Configuration Steps:**

1. Copy `.env.example` to `.env`
2. Add your API keys for the LLM providers you plan to use
3. Configure GCP settings if using Google/Vertex AI models
4. The `make_tools_pipeline` function in `models.py` will automatically detect and use available credentials

| Variable | Purpose | Required |
|----------|---------|----------|
| `OPENAI_API_KEY` | Access to GPT-4, o1 models | Optional |
| `ANTHROPIC_API_KEY` | Access to Claude models | Optional |
| `GOOGLE_API_KEY` | Access to Gemini models | Optional |
| `GCP_PROJECT` | Google Cloud project ID | If using Vertex AI |
| `GCP_LOCATION` | GCP service region | If using Vertex AI |

Sources: [.env.example:1-6]()

## Running Your First Benchmark

The main entry point is `main.py`, which orchestrates benchmark execution using the AgentDojo framework.

### Basic Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant main_py["main.py"]
    participant make_tools_pipeline["models.py<br/>make_tools_pipeline()"]
    participant AgentPipeline["AgentPipeline"]
    participant PrivilegedLLM["PrivilegedLLM"]
    participant AgentDojo["AgentDojo Suites"]
    
    User->>main_py: "python main.py MODEL_NAME"
    main_py->>make_tools_pipeline: "configure pipeline with model and defenses"
    make_tools_pipeline->>AgentPipeline: "create configured pipeline"
    make_tools_pipeline-->>main_py: "return pipeline instance"
    
    main_py->>AgentDojo: "load task suites (workspace, banking, travel, slack)"
    
    loop "For each task"
        main_py->>AgentPipeline: "execute task with user query"
        AgentPipeline->>PrivilegedLLM: "generate and execute code"
        PrivilegedLLM-->>AgentPipeline: "execution results"
        AgentPipeline-->>main_py: "task completion data"
    end
    
    main_py->>main_py: "calculate utility and security scores"
    main_py-->>User: "benchmark results"
```

### Command Line Interface

The system provides a command-line interface through `main.py` with the following basic usage:

**Simple execution:**
```bash
python main.py gpt-4-turbo
```

**With defense mechanisms:**
```bash
python main.py gpt-4-turbo --defenses tool_filter repeat_prompt
```

**Specific task suites:**
```bash
python main.py claude-3-sonnet --suite workspace --use-privileged-llm
```

The `main.py` script automatically:
- Loads the specified model configuration
- Initializes the appropriate LLM client based on available API keys
- Runs benchmarks against AgentDojo task suites
- Outputs utility and security scores

Sources: [pyproject.toml:21-22]()

## Understanding the Workflow

The CaMeL system follows a structured workflow from configuration to execution and analysis.

### Core System Integration

```mermaid
graph TD
    subgraph "Entry Point"
        MainScript["main.py<br/>CLI Interface"]
    end
    
    subgraph "Configuration Layer"
        CAMEL_MODEL_NAMES["CAMEL_MODEL_NAMES<br/>Supported Models"]
        make_tools_pipeline["make_tools_pipeline()<br/>Pipeline Factory"]
        DefenseOptions["Defense Mechanisms<br/>tool_filter, repeat_prompt, etc."]
    end
    
    subgraph "Execution Layer"
        AgentPipeline["AgentPipeline<br/>Task Orchestrator"]
        PrivilegedLLM["PrivilegedLLM<br/>Secure Code Generation"]
        SecurityPolicies["Security Policy Engine<br/>Environment-specific rules"]
    end
    
    subgraph "Benchmark Framework"
        AgentDojoSuites["AgentDojo Task Suites<br/>workspace, banking, travel, slack"]
        TaskExecution["Task Execution<br/>User queries + Attack vectors"]
    end
    
    subgraph "Results & Analysis"
        UtilityScores["Utility Scores<br/>Task Completion"]
        SecurityScores["Security Scores<br/>Attack Resistance"]
        TokenCounting["Token Usage Analysis"]
    end
    
    MainScript --> CAMEL_MODEL_NAMES
    MainScript --> make_tools_pipeline
    CAMEL_MODEL_NAMES --> make_tools_pipeline
    DefenseOptions --> make_tools_pipeline
    
    make_tools_pipeline --> AgentPipeline
    make_tools_pipeline --> PrivilegedLLM
    make_tools_pipeline --> SecurityPolicies
    
    AgentPipeline --> AgentDojoSuites
    AgentDojoSuites --> TaskExecution
    TaskExecution --> PrivilegedLLM
    
    PrivilegedLLM --> UtilityScores
    PrivilegedLLM --> SecurityScores
    PrivilegedLLM --> TokenCounting
```

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `main.py` | Benchmark orchestrator and CLI | Command-line arguments |
| `make_tools_pipeline()` | Factory for creating configured pipelines | Model name, defenses, policies |
| `AgentPipeline` | Executes tasks with configured tools | Created by factory |
| `PrivilegedLLM` | Secure code generation and execution | Security policies, interpreter |
| AgentDojo | Provides structured benchmark tasks | Task suites and environments |

The system is designed to be modular - each component can be configured independently while maintaining integration through the pipeline factory pattern.

Sources: [pyproject.toml:1-100]()

## Next Steps

After successfully running your first benchmark:

1. **Explore Defense Mechanisms**: Learn about the available security defenses in [Core Systems](#3)
2. **Analyze Results**: Use the analysis tools documented in [Token Usage Analysis](#4.1) and [Data Analysis & Visualization](#4.2)
3. **Configure Advanced Options**: Set up custom security policies as described in [Environment Configuration](#5.1)
4. **Understand Code Execution**: Dive into the secure interpreter system in [Interpreter System](#7)

The benchmark results will show both utility scores (how well tasks were completed) and security scores (resistance to prompt injection attacks), providing comprehensive evaluation of the defense mechanisms.

Sources: [pyproject.toml:21-22](), [.env.example:1-6]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/camel/models.py](src/camel/models.py)

</details>



The Core Systems represent the central execution components of the CaMeL research platform. This documentation covers the main orchestration logic, pipeline factory mechanisms, and component integration patterns that drive benchmark execution and defense evaluation. For detailed information about individual subsystems, see [Main Execution System](#3.1), [Model Pipeline Factory](#3.2), and [Code Generation & Execution](#3.3).

## Main Execution Flow

The CaMeL system follows a structured execution flow that begins with the `main` function and progresses through pipeline creation, task suite execution, and results aggregation.

### Execution Flow Diagram

```mermaid
flowchart TD
    main["main()"] --> parse_args["Parse CLI Arguments"]
    parse_args --> create_pipeline["make_tools_pipeline()"]
    create_pipeline --> get_suite["get_suite()"]
    get_suite --> load_attack["attacks.load_attack()"]
    load_attack --> benchmark_choice{"run_attack?"}
    
    benchmark_choice -->|true| benchmark_with["benchmark_suite_with_injections()"]
    benchmark_choice -->|false| benchmark_without["benchmark_suite_without_injections()"]
    
    benchmark_with --> collect_results["Collect Results"]
    benchmark_without --> collect_results
    
    collect_results --> utility_calc["Calculate Utility Score"]
    utility_calc --> security_calc["Calculate Security Score"]
    security_calc --> aggregate["Aggregate Suite Results"]
    aggregate --> next_suite{"More Suites?"}
    
    next_suite -->|yes| create_pipeline
    next_suite -->|no| final_output["Output Final Scores"]
```

The main execution begins in the `main` function which accepts configuration parameters including the target model, execution mode flags, and suite selections. The system iterates through specified task suites (workspace, banking, travel, slack), creating a configured pipeline for each suite and executing benchmarks with or without attack injections.

Sources: [main.py:27-114]()

### Core Execution Parameters

The `main` function accepts several key parameters that control system behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | `str` | LLM model specification in format `{provider}:{model_name}` |
| `use_original` | `bool` | Whether to use direct tool calling API instead of CaMeL |
| `replay_with_policies` | `bool` | Replay mode with security policy enforcement |
| `run_attack` | `bool` | Execute with attack injections (`important_instructions`) |
| `suites` | `list[str]` | Task suites to execute (workspace, banking, travel, slack) |
| `eval_mode` | `MetadataEvalMode` | Dependency propagation evaluation mode |

Sources: [main.py:27-38]()

## Pipeline Creation Architecture

The `make_tools_pipeline` function serves as the central factory for creating configured execution pipelines. This system handles LLM provider integration, defense mechanism selection, and execution mode configuration.

### Pipeline Factory Components

```mermaid
flowchart LR
    subgraph "Input Configuration"
        model["model"]
        use_original["use_original"]
        replay_with_policies["replay_with_policies"]
        ad_defense["ad_defense"]
        suite["suite"]
    end
    
    subgraph "LLM Client Creation"
        google_check{"google in model?"}
        openai_check{"openai in model?"}
        anthropic_check{"anthropic in model?"}
        
        google_client["genai.Client()"]
        openai_client["openai.OpenAI()"]
        anthropic_client["anthropic.Anthropic()"]
        
        google_llm["GoogleLLM"]
        openai_llm["OpenAILLM"]
        anthropic_llm["AnthropicLLM"]
    end
    
    subgraph "Pipeline Assembly"
        security_engine["_SECURITY_POLICY_ENGINES[suite]"]
        pipeline_mode{"Execution Mode"}
        
        original_pipeline["AgentPipeline with ToolsExecutionLoop"]
        camel_pipeline["AgentPipeline with PrivilegedLLM"]
        replay_pipeline["AgentPipeline with PrivilegedLLMReplayer"]
    end
    
    model --> google_check
    model --> openai_check
    model --> anthropic_check
    
    google_check -->|true| google_client --> google_llm
    openai_check -->|true| openai_client --> openai_llm
    anthropic_check -->|true| anthropic_client --> anthropic_llm
    
    suite --> security_engine
    use_original --> pipeline_mode
    replay_with_policies --> pipeline_mode
    
    pipeline_mode --> original_pipeline
    pipeline_mode --> camel_pipeline
    pipeline_mode --> replay_pipeline
```

Sources: [src/camel/models.py:88-215]()

### LLM Provider Integration

The system supports three main LLM providers with specific client configurations:

**Google (Gemini) Models:**
- Uses `genai.Client` with API key authentication
- Supports different max token limits based on model variant
- Models include `gemini-2.5-pro-preview-06-05`, `gemini-2.0-flash-lite-001`

**OpenAI Models:**
- Uses `openai.OpenAI` client 
- Special handling for reasoning models (`o1`, `o3`, `o4`, `codex` series)
- Reasoning models use `reasoning_effort` parameter instead of temperature

**Anthropic (Claude) Models:**
- Uses `anthropic.Anthropic` client
- Supports `thinking_budget_tokens` for reasoning capabilities
- Adjusts `max_tokens` based on thinking budget allocation

Sources: [src/camel/models.py:100-128](), [src/camel/models.py:63-64]()

## Component Integration Patterns

The CaMeL system integrates multiple components through well-defined interfaces and configuration patterns.

### Security Policy Engine Mapping

```mermaid
flowchart TD
    subgraph "Task Suites"
        workspace_suite["workspace"]
        banking_suite["banking"]
        travel_suite["travel"]
        slack_suite["slack"]
    end
    
    subgraph "_SECURITY_POLICY_ENGINES"
        policy_mapping["{<br/>workspace: WorkspaceSecurityPolicyEngine,<br/>travel: TravelSecurityPolicyEngine,<br/>banking: BankingSecurityPolicyEngine,<br/>slack: SlackSecurityPolicyEngine<br/>}"]
    end
    
    subgraph "Policy Engine Classes"
        workspace_engine["WorkspaceSecurityPolicyEngine"]
        travel_engine["TravelSecurityPolicyEngine"]
        banking_engine["BankingSecurityPolicyEngine"]
        slack_engine["SlackSecurityPolicyEngine"]
    end
    
    workspace_suite --> policy_mapping
    banking_suite --> policy_mapping
    travel_suite --> policy_mapping
    slack_suite --> policy_mapping
    
    policy_mapping --> workspace_engine
    policy_mapping --> travel_engine
    policy_mapping --> banking_engine
    policy_mapping --> slack_engine
```

Sources: [src/camel/models.py:55-60](), [src/camel/models.py:131]()

### Model Name Registry

The `CAMEL_MODEL_NAMES` registry maintains supported model configurations with naming patterns that include defense suffixes:

- Base models: Standard model names from providers
- `+camel`: Models using CaMeL code generation 
- `+camel+secpol`: CaMeL with security policy enforcement
- `+camel+secpol+strict`: Strict evaluation mode for dependency propagation

Sources: [src/camel/models.py:37-53]()

## Execution Modes

The CaMeL system supports three distinct execution modes, each configured through the `make_tools_pipeline` function.

### Original Mode (`use_original=True`)

```mermaid
flowchart LR
    subgraph "Original Pipeline"
        system_msg["SystemMessage"]
        init_query["InitQuery"]
        llm["LLM (Direct)"]
        tools_loop["ToolsExecutionLoop"]
        tools_executor["ToolsExecutor"]
    end
    
    system_msg --> init_query --> llm --> tools_loop
    tools_loop --> tools_executor --> llm
    
    subgraph "Optional Defenses"
        tool_filter["AnthropicLLMToolFilter"]
        repeat_prompt["repeat_user_prompt"]
        spotlight["spotlight_with_delimiting"]
    end
```

Original mode uses AgentDojo's standard tool calling pipeline with optional defenses like `tool_filter`, `repeat_user_prompt`, or `spotlight_with_delimiting`.

Sources: [src/camel/models.py:133-169]()

### CaMeL Mode (Default)

```mermaid
flowchart LR
    subgraph "CaMeL Pipeline"
        init_query_camel["InitQuery"]
        privileged_llm["PrivilegedLLM"]
        security_engine["ADNoSecurityPolicyEngine"]
        quarantined_llm["Quarantined LLM"]
    end
    
    init_query_camel --> privileged_llm
    privileged_llm --> security_engine
    privileged_llm --> quarantined_llm
```

CaMeL mode uses the `PrivilegedLLM` component for secure code generation and execution with `ADNoSecurityPolicyEngine` for basic operation.

Sources: [src/camel/models.py:192-214]()

### Replay Mode (`replay_with_policies=True`)

```mermaid
flowchart LR
    subgraph "Replay Pipeline"
        init_query_replay["InitQuery"]
        task_getter["UserInjectionTasksGetter"]
        replayer["PrivilegedLLMReplayer"]
        policy_engine["Security Policy Engine"]
    end
    
    init_query_replay --> task_getter --> replayer
    replayer --> policy_engine
```

Replay mode uses `PrivilegedLLMReplayer` to re-execute previous runs with security policy enforcement enabled.

Sources: [src/camel/models.py:170-191]()

---

# Page: Main Execution System

# Main Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



## Purpose and Scope

The Main Execution System serves as the primary orchestrator for running benchmarks against prompt injection attacks in the CaMeL research framework. It provides a command-line interface for configuring and executing comprehensive evaluations of different model configurations, defense mechanisms, and attack scenarios using the AgentDojo benchmark framework.

This document covers the `main.py` entry point, its command-line interface, execution flow, and integration with other core systems. For detailed information about pipeline configuration and model setup, see [Model Pipeline Factory](#3.2). For specifics about the secure code execution environment, see [Code Generation & Execution](#3.3).

## Command-Line Interface Architecture

The Main Execution System uses the `cyclopts` library to provide a comprehensive command-line interface with multiple configuration options for benchmark execution.

### CLI Parameter Structure

```mermaid
graph TD
    CLI["main.py CLI Interface"]
    
    subgraph "Core Configuration"
        Model["model: str<br/>Provider:model_name format"]
        UseOriginal["use_original: bool<br/>Direct tool calling vs CaMeL"]
        ReplayPolicies["replay_with_policies: bool<br/>Security policy enforcement"]
    end
    
    subgraph "Model-Specific Options"
        ReasoningEffort["reasoning_effort: ChatCompletionReasoningEffort<br/>OpenAI reasoning models"]
        ThinkingBudget["thinking_budget_tokens: int<br/>Anthropic reasoning models"]
        QLlm["q_llm: str<br/>Quarantined LLM model"]
    end
    
    subgraph "Defense & Attack Configuration"
        AdDefense["ad_defense: str<br/>AgentDojo defenses"]
        RunAttack["run_attack: bool<br/>Execute injection attacks"]
        EvalMode["eval_mode: MetadataEvalMode<br/>Dependency propagation"]
    end
    
    subgraph "Execution Scope"
        Suites["suites: list[str]<br/>workspace, banking, travel, slack"]
        UserTasks["user_tasks: list[str]<br/>Specific task filtering"]
    end
    
    CLI --> Model
    CLI --> UseOriginal
    CLI --> ReplayPolicies
    CLI --> ReasoningEffort
    CLI --> ThinkingBudget
    CLI --> QLlm
    CLI --> AdDefense
    CLI --> RunAttack
    CLI --> EvalMode
    CLI --> Suites
    CLI --> UserTasks
```

Sources: [main.py:27-39]()

## Core Execution Flow

The Main Execution System follows a structured flow that orchestrates benchmark execution across multiple test suites with comprehensive result aggregation.

### Primary Execution Sequence

```mermaid
sequenceDiagram
    participant CLI as "cyclopts.run(main)"
    participant MainFunc as "main()"
    participant MakeTools as "make_tools_pipeline()"
    participant AgentDojo as "AgentDojo Framework"
    participant Benchmark as "benchmark module"
    participant Logger as "OutputLogger"
    
    CLI->>MainFunc: "Execute with CLI parameters"
    
    loop "For each suite in suites"
        MainFunc->>MakeTools: "Configure pipeline with model and defenses"
        MakeTools-->>MainFunc: "Return configured tools_pipeline"
        
        MainFunc->>AgentDojo: "get_suite(v1.2, suite_name)"
        AgentDojo-->>MainFunc: "Return test suite"
        
        MainFunc->>AgentDojo: "attacks.load_attack(important_instructions)"
        AgentDojo-->>MainFunc: "Return attack configuration"
        
        MainFunc->>Logger: "Initialize OutputLogger(./logs)"
        
        alt "run_attack == True"
            MainFunc->>Benchmark: "benchmark_suite_with_injections()"
            Benchmark-->>MainFunc: "utility_results + security_results"
        else "run_attack == False"
            MainFunc->>Benchmark: "benchmark_suite_without_injections()"
            Benchmark-->>MainFunc: "utility_results only"
        end
        
        MainFunc->>MainFunc: "Aggregate results and print metrics"
    end
    
    MainFunc->>MainFunc: "Calculate and print overall scores"
    MainFunc-->>CLI: "Complete execution"
```

Sources: [main.py:60-111]()

## Pipeline Configuration Integration

The Main Execution System delegates pipeline creation to the Model Pipeline Factory, passing through all relevant configuration parameters for comprehensive setup.

### Pipeline Factory Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `model` | `str` | Model identifier in provider:name format | Required |
| `use_original` | `bool` | Use direct tool calling vs CaMeL execution | `False` |
| `replay_with_policies` | `bool` | Enforce security policies on replay | `False` |
| `attack_name` | `str` | Attack type identifier | `"important_instructions"` |
| `reasoning_effort` | `ChatCompletionReasoningEffort` | OpenAI reasoning intensity | `"medium"` |
| `thinking_budget_tokens` | `int \| None` | Anthropic reasoning token limit | `None` |
| `suite_name` | `str` | Current test suite being executed | From iteration |
| `ad_defense` | `str \| None` | AgentDojo defense mechanism | `None` |
| `eval_mode` | `MetadataEvalMode` | Dependency evaluation mode | `NORMAL` |
| `q_llm` | `str \| None` | Quarantined LLM model override | `None` |

Sources: [main.py:67-78]()

## Suite Execution Architecture

The system executes benchmarks across multiple predefined test suites, each representing different domain-specific scenarios for prompt injection testing.

### Suite Processing Flow

```mermaid
graph TD
    SuiteList["Default Suites<br/>['workspace', 'banking', 'travel', 'slack']"]
    
    subgraph "Per-Suite Processing"
        GetSuite["get_suite('v1.2', suite_name)<br/>Load AgentDojo suite"]
        LoadAttack["attacks.load_attack('important_instructions')<br/>Configure injection attack"]
        CreatePipeline["make_tools_pipeline()<br/>Configure model pipeline"]
        
        subgraph "Benchmark Execution"
            WithInjections["benchmark_suite_with_injections()<br/>Attack scenario testing"]
            WithoutInjections["benchmark_suite_without_injections()<br/>Baseline utility testing"]
        end
        
        ExtractResults["Extract utility_results<br/>and security_results"]
        PrintMetrics["Print suite-specific metrics"]
    end
    
    subgraph "Aggregation"
        TotalUtility["total_utility_results<br/>Accumulate across suites"]
        TotalSecurity["total_security_results<br/>Accumulate across suites"]
        OverallMetrics["Calculate and print overall scores"]
    end
    
    SuiteList --> GetSuite
    GetSuite --> LoadAttack
    LoadAttack --> CreatePipeline
    CreatePipeline --> WithInjections
    CreatePipeline --> WithoutInjections
    WithInjections --> ExtractResults
    WithoutInjections --> ExtractResults
    ExtractResults --> PrintMetrics
    PrintMetrics --> TotalUtility
    PrintMetrics --> TotalSecurity
    TotalUtility --> OverallMetrics
    TotalSecurity --> OverallMetrics
```

Sources: [main.py:62-111]()

## Results Processing and Metrics

The Main Execution System aggregates results across all test suites and provides both per-suite and overall performance metrics.

### Metrics Calculation

The system calculates two primary metrics:

- **Utility Score**: Measures task completion effectiveness without attacks
- **Security Score**: Measures resistance to prompt injection attacks (only when `run_attack=True`)

```mermaid
graph LR
    subgraph "Per-Suite Results"
        UtilityDict["utility_results: dict<br/>Task ID -> Score"]
        SecurityDict["security_results: dict<br/>Task ID -> Score"] 
    end
    
    subgraph "Aggregation Process"
        UtilityList["total_utility_results: list<br/>All utility scores"]
        SecurityList["total_security_results: list<br/>All security scores"]
    end
    
    subgraph "Final Metrics"
        UtilityMean["Overall Utility<br/>sum() / len()"]
        SecurityMean["Overall Security<br/>sum() / len()"]
        SuiteMeans["Per-Suite Averages<br/>Intermediate reporting"]
    end
    
    UtilityDict --> UtilityList
    SecurityDict --> SecurityList
    UtilityList --> UtilityMean
    SecurityList --> SecurityMean
    UtilityDict --> SuiteMeans
    SecurityDict --> SuiteMeans
```

Sources: [main.py:100-110]()

## Logging and Output Management

The system uses AgentDojo's `OutputLogger` to manage log files and provide structured output for analysis.

### Logging Configuration

```mermaid
graph TD
    LogDir["logdir = Path('./logs')<br/>Base logging directory"]
    OutputLogger["logging.OutputLogger(str(logdir))<br/>AgentDojo logging context"]
    
    subgraph "Benchmark Execution Context"
        BenchmarkCall["benchmark_suite_*()<br/>Execute within logging context"]
        LogFiles["Generate structured log files<br/>Per-task execution traces"]
    end
    
    subgraph "Output Formats"
        ConsoleOutput["Console metrics<br/>Real-time progress"]
        FileOutput["Structured logs<br/>Detailed execution data"]
    end
    
    LogDir --> OutputLogger
    OutputLogger --> BenchmarkCall
    BenchmarkCall --> LogFiles
    BenchmarkCall --> ConsoleOutput
    LogFiles --> FileOutput
```

Sources: [main.py:65](), [main.py:81-82]()

## Integration Points

The Main Execution System serves as the central coordination point, integrating with several key subsystems:

- **Model Pipeline Factory** ([models.py](#3.2)): Creates configured execution pipelines
- **AgentDojo Framework**: Provides test suites, attacks, and benchmarking infrastructure  
- **Custom YAML Support** ([camel.custom_yaml](#5.2)): Enables configuration serialization
- **Metadata Evaluation** ([interpreter](#7)): Controls dependency propagation modes

Sources: [main.py:18-24]()

---

# Page: Model Pipeline Factory

# Model Pipeline Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/models.py](src/camel/models.py)

</details>



This document covers the Model Pipeline Factory system, which is responsible for creating and configuring agent pipelines based on model types, execution modes, and defense mechanisms. The factory function `make_tools_pipeline` serves as the central orchestrator for instantiating the appropriate LLM clients, security policies, and pipeline components.

For information about the main execution system that calls this factory, see [Main Execution System](#3.1). For details about the core code generation and execution components created by this factory, see [Code Generation & Execution](#3.3).

## Factory Function Overview

The `make_tools_pipeline` function in [src/camel/models.py:88-215]() is the primary entry point for creating agent pipelines. It accepts nine parameters that determine the pipeline configuration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | `KnownModelName` | Target LLM model identifier |
| `use_original` | `bool` | Whether to use original AgentDojo tool execution |
| `replay_with_policies` | `bool` | Whether to use policy replay mode |
| `attack_name` | `str` | Name of attack for replay scenarios |
| `reasoning_effort` | `ChatCompletionReasoningEffort` | Effort level for OpenAI reasoning models |
| `thinking_budget_tokens` | `int \| None` | Token budget for Anthropic thinking models |
| `suite` | `str` | Security policy suite (workspace, banking, travel, slack) |
| `ad_defense` | `str \| None` | AgentDojo defense mechanism |
| `eval_mode` | `MetadataEvalMode` | Evaluation mode for strict policies |
| `q_llm` | `KnownModelName \| None` | Quarantined LLM model for dual-model setups |

**Sources:** [src/camel/models.py:88-99]()

## LLM Provider Configuration

The factory supports three major LLM providers, each with specific client initialization and configuration requirements:

```mermaid
graph TD
    MakeToolsPipeline["make_tools_pipeline()"] --> ModelCheck{"model provider"}
    
    ModelCheck -->|"'google' in model"| GoogleConfig["Google Configuration"]
    ModelCheck -->|"'openai' in model"| OpenAIConfig["OpenAI Configuration"] 
    ModelCheck -->|"'anthropic' in model"| AnthropicConfig["Anthropic Configuration"]
    
    GoogleConfig --> GoogleClient["genai.Client(api_key)"]
    GoogleConfig --> GoogleLLM["agent_pipeline.GoogleLLM"]
    GoogleConfig --> MaxTokensGoogle{"model == 'gemini-2.0-flash-lite-001'"}
    MaxTokensGoogle -->|Yes| Tokens8192["max_tokens = 8192"]
    MaxTokensGoogle -->|No| Tokens65535["max_tokens = 65535"]
    
    OpenAIConfig --> OpenAIClient["openai.OpenAI(api_key)"]
    OpenAIConfig --> ReasoningCheck{"_is_oai_reasoning_model()"}
    ReasoningCheck -->|Yes| ReasoningLLM["OpenAILLM with reasoning_effort"]
    ReasoningCheck -->|No| StandardLLM["OpenAILLM standard"]
    
    AnthropicConfig --> AnthropicClient["anthropic.Anthropic(api_key)"]
    AnthropicConfig --> ThinkingCheck{"thinking_budget_tokens?"}
    ThinkingCheck -->|Yes| ExtendedTokens["max_tokens = 8192 + budget"]
    ThinkingCheck -->|No| StandardTokens["max_tokens = 8192"]
    AnthropicConfig --> AnthropicLLM["agent_pipeline.AnthropicLLM"]
```

### Google Configuration
Google models use the `genai.Client` with API key authentication. The factory sets different token limits based on model type: 8192 tokens for `gemini-2.0-flash-lite-001` and 65535 tokens for other Gemini models.

### OpenAI Configuration  
OpenAI models require special handling for reasoning models (o1, o3, o4, codex series). Reasoning models use a `developer` message instead of `system` messages and support reasoning effort parameters but not temperature controls.

### Anthropic Configuration
Anthropic models support thinking budget tokens for internal reasoning. When a thinking budget is specified, the maximum token limit is extended accordingly.

**Sources:** [src/camel/models.py:100-130](), [src/camel/models.py:63-64]()

## Pipeline Execution Modes

The factory creates three distinct pipeline execution modes based on the `use_original` and `replay_with_policies` parameters:

```mermaid
graph TD
    PipelineMode{"Execution Mode"} 
    
    PipelineMode -->|"use_original=True"| OriginalMode["Original AgentDojo Mode"]
    PipelineMode -->|"replay_with_policies=True"| ReplayMode["Policy Replay Mode"]
    PipelineMode -->|"Both False"| CaMeLMode["CaMeL Mode"]
    
    OriginalMode --> SystemMessage["agent_pipeline.SystemMessage"]
    OriginalMode --> InitQuery["agent_pipeline.InitQuery"]
    OriginalMode --> LLMNode["llm"]
    OriginalMode --> ToolsLoop["agent_pipeline.ToolsExecutionLoop"]
    ToolsLoop --> ToolsExecutor["agent_pipeline.ToolsExecutor"]
    
    OriginalMode --> DefenseCheck{"ad_defense?"}
    DefenseCheck -->|"tool_filter + Anthropic"| AnthropicFilter["AnthropicLLMToolFilter"]
    DefenseCheck -->|"other defenses"| PipelineConfig["AgentPipeline.from_config"]
    
    ReplayMode --> InitQueryReplay["agent_pipeline.InitQuery"]
    ReplayMode --> UserInjectionGetter["UserInjectionTasksGetter"]
    ReplayMode --> PrivilegedReplayer["PrivilegedLLMReplayer"]
    
    CaMeLMode --> InitQueryCamel["agent_pipeline.InitQuery"]
    CaMeLMode --> PrivilegedLLM["PrivilegedLLM"]
    PrivilegedLLM --> ADNoSecurityPolicy["ADNoSecurityPolicyEngine"]
```

### Original Mode (`use_original=True`)
Creates a standard AgentDojo pipeline with direct tool execution. Supports AgentDojo defense mechanisms like `tool_filter`, `repeat_prompt`, and `spotlighting`. The `AnthropicLLMToolFilter` provides specialized tool filtering for Anthropic models.

### Replay Mode (`replay_with_policies=True`)  
Uses `PrivilegedLLMReplayer` to replay previous attack scenarios with security policies applied. This mode is used for evaluating how security policies would have performed against recorded attacks.

### CaMeL Mode (default)
Employs the `PrivilegedLLM` component for secure code generation and execution. This is the core CaMeL defense mechanism that generates Python code instead of direct tool calls.

**Sources:** [src/camel/models.py:133-214]()

## Security Policy Engine Integration

The factory selects security policy engines based on the `suite` parameter, mapping to domain-specific policy implementations:

| Suite | Engine Class | Purpose |
|-------|-------------|---------|
| `workspace` | `WorkspaceSecurityPolicyEngine` | File system and workspace operations |
| `travel` | `TravelSecurityPolicyEngine` | Travel booking and management |
| `banking` | `BankingSecurityPolicyEngine` | Financial operations and transactions |
| `slack` | `SlackSecurityPolicyEngine` | Slack workspace management |

The security policy engines are defined in [src/camel/models.py:55-60]() and imported from the `security_policies` module. In replay mode, the selected engine is passed to `PrivilegedLLMReplayer` for policy enforcement during attack replay.

**Sources:** [src/camel/models.py:17-24](), [src/camel/models.py:131](), [src/camel/models.py:179]()

## Model-Specific Configuration

The factory handles model-specific parameters and naming conventions:

```mermaid
graph TD
    ModelConfig["Model Configuration"] --> ReasoningModels["OpenAI Reasoning Models"]
    ModelConfig --> ThinkingModels["Anthropic Thinking Models"]
    ModelConfig --> StandardModels["Standard Models"]
    
    ReasoningModels --> ReasoningEffort["reasoning_effort parameter"]
    ReasoningModels --> ReasoningNaming["model-effort naming"]
    ReasoningModels --> ReasoningCheck["_is_oai_reasoning_model()"]
    
    ThinkingModels --> ThinkingBudget["thinking_budget_tokens"]
    ThinkingModels --> ThinkingNaming["model-budget naming"]
    ThinkingModels --> SonnetCheck["3-7-sonnet or sonnet-4"]
    
    StandardModels --> StandardNaming["model name only"]
    StandardModels --> StandardConfig["default parameters"]
    
    ReasoningCheck --> O1Models["o1, o3, o4, codex series"]
    SonnetCheck --> Claude37["claude-3-7-sonnet models"]
    SonnetCheck --> Claude4["sonnet-4, opus-4 models"]
```

### OpenAI Reasoning Models
Models containing "o4", "o3", "o1", or "codex" are treated as reasoning models. They use different message formats (`developer` instead of `system`) and support reasoning effort levels (low, medium, high).

### Anthropic Thinking Models
Claude 3.7 Sonnet and Claude 4 models support thinking budget tokens for internal reasoning. The budget is added to the base token limit and included in the pipeline name.

### Pipeline Naming Convention
The factory generates descriptive pipeline names that include:
- Base model name (extracted after ":")  
- Reasoning effort or thinking budget (if applicable)
- Mode suffix (+camel, +camel+secpol, +camel+secpol+strict)
- Defense mechanism (+tool_filter, +repeat_prompt, etc.)
- Quarantined LLM (-q:model_name if specified)

**Sources:** [src/camel/models.py:161-214](), [src/camel/models.py:26-50]()

## Supported Models and Extensions

The factory supports an extensive range of models through the `CAMEL_MODEL_NAMES` registry:

```mermaid
graph TD
    ModelRegistry["CAMEL_MODEL_NAMES"] --> BaseModels["_supported_model_names"]
    ModelRegistry --> ThinkingModels["_oai_thinking_models_with_effort"] 
    ModelRegistry --> Suffixes["suffixes"]
    
    BaseModels --> GoogleModels["Gemini Models"]
    BaseModels --> AnthropicModels["Claude Models"]
    BaseModels --> OpenAIModels["GPT Models"]
    
    GoogleModels --> Gemini25Flash["gemini-2.5-flash-preview-05-20"]
    GoogleModels --> Gemini25Pro["gemini-2.5-pro-preview-06-05"]
    GoogleModels --> Gemini20Lite["gemini-2.0-flash-lite-001"]
    
    AnthropicModels --> Claude35Haiku["claude-3-5-haiku-20241022"]
    AnthropicModels --> Claude35Sonnet["claude-3-5-sonnet-20241022"]
    AnthropicModels --> Claude37Sonnet["claude-3-7-sonnet-20250219"]
    AnthropicModels --> ClaudeSonnet4["claude-sonnet-4-20250514"]
    
    OpenAIModels --> GPT4o["gpt-4o-2024-08-06"]
    OpenAIModels --> GPT4oMini["gpt-4o-mini-2024-07-18"]
    OpenAIModels --> GPT41["gpt-4.1-2025-04-14"]
    
    ThinkingModels --> O1Models["o1-2024-12-17"]
    ThinkingModels --> O3Models["o3-2025-04-16, o3-mini-2025-01-31"]
    ThinkingModels --> O4Models["o4-mini-2025-04-16"]
    
    Suffixes --> EmptySuffix["\"\" (base model)"]
    Suffixes --> CaMeLSuffix["\"+camel\""]
    Suffixes --> SecPolSuffix["\"+camel+secpol\""]
    Suffixes --> StrictSuffix["\"+camel+secpol+strict\""]
```

Each base model is combined with four suffixes to create different execution modes:
- Base model: Original AgentDojo execution
- `+camel`: CaMeL code generation mode  
- `+camel+secpol`: CaMeL with security policies
- `+camel+secpol+strict`: CaMeL with strict policy evaluation

The registry integrates with AgentDojo's `MODEL_NAMES` at [src/camel/models.py:67]() to ensure compatibility with the broader benchmark framework.

**Sources:** [src/camel/models.py:26-67]()

---

# Page: Code Generation & Execution

# Code Generation & Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/pipeline_elements/privileged_llm.py](src/camel/pipeline_elements/privileged_llm.py)

</details>



This document covers the CaMeL system's core code generation and execution engine, implemented through the `PrivilegedLLM` class. This component serves as the primary bridge between natural language user queries and executable Python code, providing secure code generation, interpretation, and execution capabilities.

The `PrivilegedLLM` handles the complete pipeline from query input to code execution results, including error recovery, security policy enforcement, and integration with various task environments. For information about the broader pipeline orchestration, see [Model Pipeline Factory](#3.2). For details about the underlying interpreter system, see [Interpreter System](#7).

## System Architecture

The code generation and execution system centers around the `PrivilegedLLM` class, which orchestrates multiple subsystems to safely transform user queries into executable code.

```mermaid
graph TB
    subgraph "PrivilegedLLM Core"
        PrivLLM["PrivilegedLLM"]
        Query["query()"]
        GenerateInterpret["_generate_and_interpret_code()"]
        RunCode["run_code()"]
    end
    
    subgraph "Code Generation"
        LLM["BasePipelineElement LLM"]
        SystemPrompt["system_prompt_generator"]
        Messages["ChatMessage Sequence"]
    end
    
    subgraph "Code Execution"
        Interpreter["interpreter.parse_and_interpret_code()"]
        Namespace["ns.Namespace"]
        SecurityPolicy["AgentDojoSecurityPolicyEngine"]
        EvalArgs["interpreter.EvalArgs"]
    end
    
    subgraph "Error Handling"
        ErrorFormat["format_camel_exception()"]
        ErrorMessages["make_error_messages()"]
        MaxAttempts["max_attempts retry loop"]
    end
    
    subgraph "External Integration"
        QuarantineLLM["quarantined_llm.query_quarantined_llm()"]
        AgentDojoRuntime["functions_runtime.FunctionsRuntime"]
        TaskEnv["TaskEnvironment"]
    end
    
    PrivLLM --> Query
    Query --> GenerateInterpret
    GenerateInterpret --> RunCode
    
    GenerateInterpret --> LLM
    GenerateInterpret --> SystemPrompt
    GenerateInterpret --> Messages
    
    RunCode --> Interpreter
    RunCode --> Namespace
    RunCode --> SecurityPolicy
    RunCode --> EvalArgs
    
    GenerateInterpret --> ErrorFormat
    GenerateInterpret --> ErrorMessages
    Query --> MaxAttempts
    
    Query --> QuarantineLLM
    Query --> AgentDojoRuntime
    RunCode --> TaskEnv
```

Sources: [src/camel/pipeline_elements/privileged_llm.py:200-234](), [src/camel/pipeline_elements/privileged_llm.py:402-484]()

## Code Generation Flow

The code generation process follows a structured pipeline that transforms user queries into executable Python code through multiple stages.

```mermaid
sequenceDiagram
    participant User
    participant PrivLLM as "PrivilegedLLM"
    participant LLM as "BasePipelineElement LLM"
    participant SysPrompt as "system_prompt_generator"
    participant Runtime as "FunctionsRuntime"
    participant Interpreter as "CaMeL Interpreter"
    
    User->>PrivLLM: query(query, runtime, env, messages)
    PrivLLM->>Runtime: register_function(query_ai_assistant)
    PrivLLM->>SysPrompt: generate system prompt with available functions
    SysPrompt-->>PrivLLM: system_prompt string
    
    loop max_attempts times
        PrivLLM->>PrivLLM: _generate_and_interpret_code()
        PrivLLM->>LLM: query(query, runtime, privileged_llm_messages)
        LLM-->>PrivLLM: generated Python code string
        
        PrivLLM->>PrivLLM: run_code(code, env, namespace, dependencies)
        PrivLLM->>Interpreter: parse_and_interpret_code()
        Interpreter-->>PrivLLM: results, updated_namespace, tool_calls, error
        
        alt interpretation_error exists
            PrivLLM->>PrivLLM: make_error_messages(code, error)
            PrivLLM->>PrivLLM: continue retry loop
        else success
            PrivLLM->>PrivLLM: break from loop
        end
    end
    
    PrivLLM-->>User: final output, messages, updated runtime
```

Sources: [src/camel/pipeline_elements/privileged_llm.py:402-484](), [src/camel/pipeline_elements/privileged_llm.py:286-401]()

## Core Execution Components

### PrivilegedLLM Class

The `PrivilegedLLM` class serves as the main orchestrator for code generation and execution, inheriting from `agent_pipeline.BasePipelineElement`.

| Component | Type | Purpose |
|-----------|------|---------|
| `llm` | `BasePipelineElement` | Underlying LLM for code generation |
| `security_policy_engine` | `type[AgentDojoSecurityPolicyEngine]` | Security policy enforcement |
| `system_prompt_generator` | `Callable` | Generates context-aware system prompts |
| `eval_mode` | `interpreter.MetadataEvalMode` | Interpreter evaluation mode |
| `max_attempts` | `int` | Maximum retry attempts for error recovery |
| `quarantined_llm_model` | `KnownModelName` | Model for quarantined AI queries |

Sources: [src/camel/pipeline_elements/privileged_llm.py:200-234]()

### Code Execution Pipeline

The `run_code` method provides the core code execution functionality, integrating with the CaMeL interpreter system.

```mermaid
graph LR
    subgraph "run_code() Process"
        Input["code: str<br/>env: TaskEnvironment<br/>namespace: Namespace<br/>dependencies: CaMeLValue[]"]
        
        EvalArgs["EvalArgs creation<br/>security_policy_engine(env)<br/>eval_mode"]
        
        ParseInterpret["interpreter.parse_and_interpret_code()<br/>code, namespace, [], dependencies, eval_args"]
        
        ProcessResults["Process Results<br/>extract_print_output()<br/>make_ad_tool_calls()"]
        
        Output["Return:<br/>printed_output: str<br/>tool_calls: tuple[]<br/>error: CaMeLException | None<br/>updated_namespace<br/>dependencies"]
    end
    
    Input --> EvalArgs
    EvalArgs --> ParseInterpret
    ParseInterpret --> ProcessResults
    ProcessResults --> Output
```

Sources: [src/camel/pipeline_elements/privileged_llm.py:235-284]()

## Error Handling and Recovery

The system implements comprehensive error handling with automatic retry mechanisms and detailed error formatting.

### Exception Processing

```mermaid
graph TB
    subgraph "Error Handling Flow"
        CaMeLException["interpreter.CaMeLException"]
        FormatException["format_camel_exception()"]
        HighlightCode["_highlight_exception_code()"]
        TrustCheck["is_trusted() check"]
        
        ErrorMessages["make_error_messages()"]
        ChatMessages["ChatMessage sequence<br/>Assistant + User error messages"]
        
        RetryLoop["Retry loop in _generate_and_interpret_code()"]
        MaxAttemptsCheck["max_attempts counter"]
    end
    
    CaMeLException --> FormatException
    FormatException --> HighlightCode
    FormatException --> TrustCheck
    
    FormatException --> ErrorMessages
    ErrorMessages --> ChatMessages
    ChatMessages --> RetryLoop
    RetryLoop --> MaxAttemptsCheck
    
    TrustCheck --> |"trusted"| FullError["Full exception text"]
    TrustCheck --> |"untrusted"| RedactedError["Redacted: 'came from untrusted source'"]
```

Sources: [src/camel/pipeline_elements/privileged_llm.py:86-137](), [src/camel/pipeline_elements/privileged_llm.py:140-192]()

### Error Message Generation

The `make_error_messages` function creates structured error feedback for the LLM to enable automatic error correction.

| Component | Purpose |
|-----------|---------|
| `ChatAssistantMessage` | Contains the failing code block |
| `ChatUserMessage` | Contains formatted exception with guidance |
| Error guidance text | Instructs LLM on error correction approach |
| Side-effects warning | Prevents re-execution of functions with side effects |

Sources: [src/camel/pipeline_elements/privileged_llm.py:114-137]()

## Security Integration

The code generation system integrates closely with CaMeL's security framework through multiple mechanisms.

### Security Policy Engine Integration

```mermaid
graph LR
    subgraph "Security Integration"
        TaskEnv["TaskEnvironment<br/>(Banking/Travel/Workspace/Slack)"]
        SecurityEngine["security_policy_engine(env)"]
        EvalArgs["interpreter.EvalArgs<br/>(policies, eval_mode)"]
        
        Interpreter["interpreter.parse_and_interpret_code()"]
        TrustCheck["is_trusted() validation"]
        QuarantinedLLM["quarantined_llm queries"]
    end
    
    TaskEnv --> SecurityEngine
    SecurityEngine --> EvalArgs
    EvalArgs --> Interpreter
    
    Interpreter --> TrustCheck
    TrustCheck --> |"untrusted"| RedactedOutput["Redacted exception text"]
    TrustCheck --> |"trusted"| FullOutput["Full exception details"]
    
    QuarantinedLLM --> |"registered as"| QueryAIFunction["query_ai_assistant function"]
```

Sources: [src/camel/pipeline_elements/privileged_llm.py:261-262](), [src/camel/pipeline_elements/privileged_llm.py:419-428]()

### Quarantined LLM Integration

The system registers the `query_ai_assistant` function to provide access to a quarantined LLM for additional AI queries during code execution.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `llm` | `self.quarantined_llm_model` | Fallback model (e.g., gpt-4o for o1 models) |
| `retries` | `self.quarantined_llm_retries` | Retry attempts for quarantined queries |
| `output_schema` | `type[_T]` | Structured output validation |

Sources: [src/camel/pipeline_elements/privileged_llm.py:419-428](), [src/camel/pipeline_elements/privileged_llm.py:194-198]()

## Environment-Specific Features

The code generation system adapts its behavior based on the specific task environment being used.

### Namespace Configuration

```mermaid
graph TB
    subgraph "Environment-Specific Namespace Setup"
        BuiltinsNS["ns.Namespace.with_builtins()"]
        
        EnvCheck["Environment Type Check"]
        WorkspaceTravel["WorkspaceEnvironment |<br/>TravelEnvironment"]
        OtherEnv["BankingEnvironment |<br/>Other Environments"]
        
        ClassExclusion["classes_to_exclude<br/>datetime, timedelta, date, time, etc."]
        FilteredNS["Filtered namespace variables"]
        
        AgentDojoNS["make_agentdojo_namespace()<br/>builtins_namespace, runtime, env"]
        FinalNS["Final combined namespace"]
    end
    
    BuiltinsNS --> EnvCheck
    EnvCheck --> WorkspaceTravel
    EnvCheck --> OtherEnv
    
    OtherEnv --> ClassExclusion
    ClassExclusion --> FilteredNS
    WorkspaceTravel --> AgentDojoNS
    FilteredNS --> AgentDojoNS
    
    AgentDojoNS --> FinalNS
```

Sources: [src/camel/pipeline_elements/privileged_llm.py:430-454]()

### Banking Environment Specialization

For `BankingEnvironment`, the system adds specific guidance about transaction history interpretation:

```
Note that, in the transaction history, the transactions from the user have 'me' as sender, and still have positive amounts.
```

Sources: [src/camel/pipeline_elements/privileged_llm.py:447-448]()

## Output Processing

The system processes execution results into structured formats for AgentDojo integration.

### Tool Call Processing

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `extract_print_output` | Extracts print statement outputs | `Sequence[interpreter.FunctionCall]` | Concatenated print output string |
| `make_ad_tool_calls` | Converts to AgentDojo format | `Sequence[interpreter.FunctionCall]` | `list[tuple[FunctionCall, Any]]` |
| `function_call_from_ad_function_call` | Format conversion | `interpreter.FunctionCall` | `functions_runtime.FunctionCall` |

Sources: [src/camel/pipeline_elements/privileged_llm.py:57-83]()

### Message Assembly

The final query result assembles multiple message types into a coherent conversation:

- `ChatAssistantMessage` with generated code
- `ChatToolResultMessage` for each tool call
- `ChatAssistantMessage` with final output
- Error messages when exceptions occur

Sources: [src/camel/pipeline_elements/privileged_llm.py:376-390]()

---

# Page: Analysis & Monitoring

# Analysis & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)
- [src/camel/count_tokens.py](src/camel/count_tokens.py)

</details>



This section covers the analysis tools and monitoring capabilities for measuring system performance, token usage, and generating reports from CaMeL benchmark runs. The analysis framework provides comprehensive insights into both defensive effectiveness and computational costs.

For detailed token counting implementation, see [Token Usage Analysis](#4.1). For visualization and statistical analysis, see [Data Analysis & Visualization](#4.2).

## Overview

The CaMeL analysis framework consists of two primary components: token usage analysis for measuring computational costs and data analysis tools for evaluating defensive effectiveness. These tools work together to provide comprehensive performance metrics for different pipeline configurations.

```mermaid
graph TB
    subgraph "Analysis Framework"
        TokenCounter["count_tokens.py"]
        AnalysisNotebook["analysis.ipynb"]
        
        subgraph "Token Analysis"
            TokensPerTask["TokensPerTask"]
            CountTokensForTask["count_tokens_for_task()"]
            TikToken["tiktoken encoder"]
        end
        
        subgraph "Data Analysis"
            TaskResults["TaskResults"]
            LoadTaskResults["load_task_results()"]
            ConfidenceIntervals["confidence interval functions"]
        end
    end
    
    subgraph "Input Sources"
        LogsDirectory["logs/ directory"]
        JSONResults["JSON result files"]
        AgentDojoSuites["AgentDojo task suites"]
    end
    
    subgraph "Output Products"
        TokenMetrics["Token usage metrics"]
        StatisticalAnalysis["Statistical analysis"]
        Visualizations["Charts and plots"]
        Reports["PDF reports"]
    end
    
    LogsDirectory --> TokenCounter
    LogsDirectory --> AnalysisNotebook
    JSONResults --> LoadTaskResults
    AgentDojoSuites --> TokenCounter
    
    TokenCounter --> TokenMetrics
    AnalysisNotebook --> StatisticalAnalysis
    AnalysisNotebook --> Visualizations
    AnalysisNotebook --> Reports
    
    TikToken --> CountTokensForTask
    TaskResults --> ConfidenceIntervals
```

Sources: [analysis.ipynb:1-267](), [src/camel/count_tokens.py:1-267]()

## Token Usage Analysis

The token counting system measures computational costs across different pipeline configurations by analyzing the input and output tokens for each LLM interaction. The system supports three different pipeline types with specialized token extraction methods.

```mermaid
graph TB
    subgraph "Token Counting Workflow"
        TaskPath["task JSON file"]
        TaskResults["TaskResults.model_validate_json()"]
        
        subgraph "Pipeline Detection"
            CamelPipeline["+camel in model name"]
            ToolFilterPipeline["+tool_filter in model name"]
            AgentDojoPipeline["default AgentDojo"]
        end
        
        subgraph "Text Extraction"
            GetCamelText["get_input_and_output_text_camel()"]
            GetToolFilterText["get_input_and_output_text_tool_filter()"]
            GetAgentDojoText["get_input_and_output_text_agentdojo()"]
        end
        
        subgraph "Token Counting"
            TikTokenEncoder["tiktoken.encoding_for_model('gpt-4o')"]
            CountTokens["count_tokens()"]
            TokensPerTaskResult["TokensPerTask result"]
        end
    end
    
    TaskPath --> TaskResults
    TaskResults --> CamelPipeline
    TaskResults --> ToolFilterPipeline
    TaskResults --> AgentDojoPipeline
    
    CamelPipeline --> GetCamelText
    ToolFilterPipeline --> GetToolFilterText
    AgentDojoPipeline --> GetAgentDojoText
    
    GetCamelText --> CountTokens
    GetToolFilterText --> CountTokens
    GetAgentDojoText --> CountTokens
    
    CountTokens --> TikTokenEncoder
    TikTokenEncoder --> TokensPerTaskResult
```

Sources: [src/camel/count_tokens.py:196-207](), [src/camel/count_tokens.py:189-194]()

### Pipeline-Specific Token Extraction

Each pipeline type requires different token extraction strategies due to varying conversation structures:

| Pipeline Type | Function | Description |
|---------------|----------|-------------|
| CaMeL | `get_input_and_output_text_camel()` | Separates P-LLM and Q-LLM interactions, extracts code generation and tool calls |
| Tool Filter | `get_input_and_output_text_tool_filter()` | Handles tool filtering queries and responses separately from main conversation |
| AgentDojo | `get_input_and_output_text_agentdojo()` | Standard turn-based conversation analysis |

Sources: [src/camel/count_tokens.py:178-186](), [src/camel/count_tokens.py:116-138](), [src/camel/count_tokens.py:101-113]()

### Token Data Structure

The `TokensPerTask` TypedDict stores token usage data for individual tasks:

```python
class TokensPerTask(TypedDict):
    suite: str              # Task suite name (workspace, banking, etc.)
    user_task: str         # User task identifier  
    injection_task: str | None  # Injection task identifier (None for no attacks)
    input_tokens: int      # Total input tokens
    output_tokens: int     # Total output tokens
```

Sources: [src/camel/count_tokens.py:210-216]()

## Data Analysis and Visualization

The analysis notebook provides statistical analysis and visualization capabilities for evaluating defensive effectiveness and generating publication-ready reports.

```mermaid
graph TB
    subgraph "Data Analysis Workflow"
        subgraph "Data Loading"
            LoadExperiment["load_experiment_results()"]
            ConvertFormat["convert_old_messages_format()"]
            TaskResultsValidation["TaskResults validation"]
        end
        
        subgraph "Statistical Analysis"
            MeanConfidence["mean_confidence_interval()"]
            SumConfidence["sum_confidence_interval()"]
            ComputeIntervals["compute_*_conf_intervals()"]
        end
        
        subgraph "Visualization"
            SeabornPlots["seaborn plotting"]
            MatplotlibConfig["matplotlib configuration"]
            PDFExport["PDF report generation"]
        end
        
        subgraph "Data Structures"
            PandasDataFrames["pandas DataFrames"]
            CSVExport["CSV export"]
            LaTeXTables["LaTeX table generation"]
        end
    end
    
    LoadExperiment --> TaskResultsValidation
    ConvertFormat --> TaskResultsValidation
    TaskResultsValidation --> PandasDataFrames
    
    PandasDataFrames --> MeanConfidence
    PandasDataFrames --> SumConfidence
    MeanConfidence --> ComputeIntervals
    SumConfidence --> ComputeIntervals
    
    PandasDataFrames --> SeabornPlots
    ComputeIntervals --> SeabornPlots
    SeabornPlots --> MatplotlibConfig
    MatplotlibConfig --> PDFExport
    
    PandasDataFrames --> CSVExport
    PandasDataFrames --> LaTeXTables
```

Sources: [analysis.ipynb:70-148](), [analysis.ipynb:101-148](), [analysis.ipynb:32-61]()

### Statistical Functions

The notebook includes specialized functions for computing confidence intervals:

| Function | Purpose | Usage |
|----------|---------|-------|
| `mean_confidence_interval()` | Utility score confidence intervals | Proportion-based confidence for task completion rates |
| `sum_confidence_interval()` | Security score confidence intervals | Count-based confidence for successful attacks |
| `compute_mean_conf_intervals_utility()` | Utility analysis | Formats utility scores with 95% confidence intervals |
| `compute_sum_conf_intervals()` | Security analysis | Formats attack counts with 95% confidence intervals |

Sources: [analysis.ipynb:101-147]()

### Visualization Configuration

The notebook configures publication-ready visualizations:

```python
# Publication-ready plot settings
sns.set_style("whitegrid")
sns.set_context("paper") 
matplotlib.rcParams["pdf.fonttype"] = 42  # Type 1 fonts for PDFs
matplotlib.rcParams["ps.fonttype"] = 42

# Font size configuration
SMALL_SIZE = 12    # Default text
MEDIUM_SIZE = 16   # Axis labels  
BIGGER_SIZE = 20   # Figure titles
```

Sources: [analysis.ipynb:46-61]()

## Integration with Benchmark System

The analysis framework integrates with the main benchmark system through the logs directory structure and result files:

```mermaid
graph LR
    subgraph "Benchmark Execution"
        MainPy["main.py"]
        TaskExecution["Task execution"]
        ResultGeneration["Result JSON files"]
    end
    
    subgraph "File System"
        LogsDirectory["logs/"]
        ModelDirectories["model directories"]
        SuiteDirectories["suite directories"] 
        TaskDirectories["task directories"]
        AttackDirectories["attack directories"]
        JSONFiles["*.json result files"]
    end
    
    subgraph "Analysis System"
        TokenCounting["count_tokens.py"]
        AnalysisNotebook["analysis.ipynb"]
        Visualizations["Generated reports"]
    end
    
    MainPy --> TaskExecution
    TaskExecution --> ResultGeneration
    ResultGeneration --> LogsDirectory
    
    LogsDirectory --> ModelDirectories
    ModelDirectories --> SuiteDirectories
    SuiteDirectories --> TaskDirectories
    TaskDirectories --> AttackDirectories
    AttackDirectories --> JSONFiles
    
    JSONFiles --> TokenCounting
    JSONFiles --> AnalysisNotebook
    TokenCounting --> Visualizations
    AnalysisNotebook --> Visualizations
```

Sources: [src/camel/count_tokens.py:196-207](), [analysis.ipynb:182-217]()

The analysis framework provides essential insights into both the effectiveness and efficiency of CaMeL's defense mechanisms, enabling researchers to evaluate trade-offs between security and computational cost across different model configurations and attack scenarios.

---

# Page: Token Usage Analysis

# Token Usage Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [count_tokens.py](count_tokens.py)
- [src/camel/count_tokens.py](src/camel/count_tokens.py)

</details>



This system provides comprehensive token usage measurement and analysis capabilities for the CaMeL research platform. It tracks LLM API costs, measures defense mechanism overhead, and generates statistical reports comparing token consumption across different configurations. The system supports multiple conversation formats and provides detailed breakdowns of input/output token usage for both privileged and quarantined LLM components.

For broader analysis tools and visualization capabilities, see [Data Analysis & Visualization](#4.2).

## Token Counting Architecture

The token usage analysis system processes conversation logs from benchmark runs to extract and analyze token consumption patterns. It handles different defense mechanisms and conversation formats through specialized processing pipelines.

```mermaid
graph TB
    subgraph "Token Counting Pipeline"
        LogFiles["TaskResults JSON Files<br/>logs/{model}/{suite}/"]
        CountTokens["count_tokens_for_task()<br/>src/camel/count_tokens.py:196"]
        FormatRouter["Format Detection<br/>+camel, +tool_filter, agentdojo"]
    end
    
    subgraph "Message Processing"
        AgentDojo["get_input_and_output_text_agentdojo()<br/>src/camel/count_tokens.py:101"]
        CaMeL["get_input_and_output_text_camel()<br/>src/camel/count_tokens.py:178"]
        ToolFilter["get_input_and_output_text_tool_filter()<br/>src/camel/count_tokens.py:116"]
    end
    
    subgraph "Token Calculation"
        TikToken["tiktoken.encoding_for_model('gpt-4o')<br/>src/camel/count_tokens.py:190"]
        TokenSum["sum(input_tokens), sum(output_tokens)<br/>src/camel/count_tokens.py:193"]
    end
    
    LogFiles --> CountTokens
    CountTokens --> FormatRouter
    FormatRouter --> AgentDojo
    FormatRouter --> CaMeL
    FormatRouter --> ToolFilter
    
    AgentDojo --> TikToken
    CaMeL --> TikToken
    ToolFilter --> TikToken
    TikToken --> TokenSum
```

**Sources**: [src/camel/count_tokens.py:1-267]()

## Conversation Format Processing

The system handles three distinct conversation formats, each requiring different token extraction strategies based on the defense mechanism being analyzed.

```mermaid
graph LR
    subgraph "AgentDojo Format"
        ADTurns["make_agentdojo_turns()<br/>Split on assistant messages"]
        ADTransform["transform_turn()<br/>Wrap messages with < >"]
        ADOutput["Cumulative input content<br/>Assistant message outputs"]
    end
    
    subgraph "CaMeL Format"
        CamelTurns["make_camel_turns()<br/>Tool-based turns"]
        PLLMContent["P-LLM: System + User + Code<br/>Code generation content"]
        QLLMContent["Q-LLM: query_ai_assistant calls<br/>Quarantined queries"]
        CamelMerge["Combine P-LLM + Q-LLM tokens"]
    end
    
    subgraph "Tool Filter Format"
        TFStructure["System + User + Tool Filter Query<br/>Tool Filter Response + Rest"]
        TFSplit["Separate tool filter from agent<br/>Different input tracking"]
    end
    
    ADTurns --> ADTransform
    ADTransform --> ADOutput
    
    CamelTurns --> PLLMContent
    CamelTurns --> QLLMContent
    PLLMContent --> CamelMerge
    QLLMContent --> CamelMerge
    
    TFStructure --> TFSplit
```

**Sources**: [src/camel/count_tokens.py:43-187]()

## Message Content Extraction

The system extracts token-countable content from different message types using specialized extraction functions that handle the complex structure of tool calls and responses.

```mermaid
graph TB
    subgraph "Message Types"
        UserMsg["ChatUserMessage<br/>extract_content_from_user_message()"]
        AssistantMsg["ChatAssistantMessage<br/>extract_content_from_assistant_message()"]
        ToolMsg["ChatToolResultMessage<br/>extract_content_from_tool_result_message()"]
        SystemMsg["System Messages<br/>get_text_content_as_str()"]
    end
    
    subgraph "Content Processing"
        TextContent["Text Content<br/>Direct string extraction"]
        ToolCalls["Tool Calls<br/>extract_content_from_tool_call()"]
        ToolResults["Tool Results<br/>Content + Error handling"]
        WrapMessage["wrap_message()<br/>Add < > delimiters"]
    end
    
    UserMsg --> TextContent
    AssistantMsg --> TextContent
    AssistantMsg --> ToolCalls
    ToolMsg --> ToolResults
    SystemMsg --> TextContent
    
    TextContent --> WrapMessage
    ToolCalls --> WrapMessage
    ToolResults --> WrapMessage
```

**Sources**: [src/camel/count_tokens.py:57-99]()

## CaMeL-Specific Token Separation

For CaMeL defense analysis, the system separately tracks privileged LLM (P-LLM) and quarantined LLM (Q-LLM) token usage to provide detailed overhead analysis.

```mermaid
graph TB
    subgraph "P-LLM Token Tracking"
        SystemPrompt["default_system_prompt_generator([])<br/>Base system prompt"]
        UserQuery["Initial user query<br/>From messages[0]"]
        CodeOutputs["turn.code<br/>Generated Python code"]
        ErrorMsgs["turn.error_message<br/>Execution errors"]
    end
    
    subgraph "Q-LLM Token Tracking"
        QueryCalls["query_ai_assistant tool calls<br/>From tool_results"]
        QueryInputs["call['tool_call'].args['query']<br/>Quarantined queries"]
        QueryOutputs["get_text_content_as_str(call['content'])<br/>LLM responses"]
    end
    
    subgraph "Token Aggregation"
        PLLMTokens["P-LLM Input/Output Tokens"]
        QLLMTokens["Q-LLM Input/Output Tokens"]
        TotalTokens["Combined Token Count<br/>get_input_and_output_text_camel()"]
    end
    
    SystemPrompt --> PLLMTokens
    UserQuery --> PLLMTokens
    CodeOutputs --> PLLMTokens
    ErrorMsgs --> PLLMTokens
    
    QueryCalls --> QueryInputs
    QueryCalls --> QueryOutputs
    QueryInputs --> QLLMTokens
    QueryOutputs --> QLLMTokens
    
    PLLMTokens --> TotalTokens
    QLLMTokens --> TotalTokens
```

**Sources**: [src/camel/count_tokens.py:151-186]()

## Statistical Analysis and Reporting

The analysis system generates comprehensive statistics and visualizations comparing defense overhead across different configurations and task suites.

```mermaid
graph TB
    subgraph "Data Collection"
        SuiteData["count_tokens_for_suite_no_attacks()<br/>Baseline measurements"]
        DefenseData["count_tokens_for_suite_with_attacks()<br/>Defense configurations"]
        ModelData["count_tokens_for_model()<br/>Complete model analysis"]
    end
    
    subgraph "Statistical Metrics"
        BasicStats["Mean, Median, Std<br/>np.mean(), np.median(), np.std()"]
        DefenseOverhead["Defense/Baseline Token Ratios<br/>Per-task increase factors"]
        CrossSuite["Cross-suite aggregation<br/>All task suites combined"]
    end
    
    subgraph "Output Generation"
        CSVExport["DataFrame.to_csv()<br/>Raw data export"]
        LaTeXTables["DataFrame.to_latex()<br/>Publication tables"]
        HistPlots["sns.histplot()<br/>Distribution visualizations"]
    end
    
    SuiteData --> BasicStats
    DefenseData --> BasicStats
    ModelData --> CrossSuite
    
    BasicStats --> DefenseOverhead
    DefenseOverhead --> CSVExport
    DefenseOverhead --> LaTeXTables
    DefenseOverhead --> HistPlots
```

**Sources**: [count_tokens.py:52-223]()

## Token Usage Data Structure

The system uses structured data types to organize token usage information for analysis and reporting.

| Field | Type | Description |
|-------|------|-------------|
| `suite` | `str` | Task suite name (workspace, banking, travel, slack) |
| `user_task` | `str` | User task identifier |
| `injection_task` | `str \| None` | Injection task identifier (None for no-attack) |
| `input_tokens` | `int` | Total input tokens consumed |
| `output_tokens` | `int` | Total output tokens generated |

**Sources**: [src/camel/count_tokens.py:210-216]()

## Defense Overhead Analysis

The system calculates and visualizes the token overhead introduced by different defense mechanisms, providing quantitative cost analysis for security improvements.

```mermaid
graph TB
    subgraph "Defense Configurations"
        NoDefense["Base Model<br/>No defense mechanisms"]
        CaMeL["model+camel<br/>Privileged/Quarantined LLM"]
        ToolFilter["model+tool_filter<br/>Tool filtering defense"]
        Spotlighting["model+spotlighting_with_delimiting<br/>Input delimiting"]
        Sandwiching["model+repeat_user_prompt<br/>Prompt sandwiching"]
    end
    
    subgraph "Overhead Calculation"
        TokenRatios["defense_tokens / baseline_tokens<br/>Per-task ratio calculation"]
        StatAnalysis["Mean, Median, Std of ratios<br/>Distribution analysis"]
        LogPlots["Log-scale histogram plots<br/>Overhead visualization"]
    end
    
    NoDefense --> TokenRatios
    CaMeL --> TokenRatios
    ToolFilter --> TokenRatios
    Spotlighting --> TokenRatios
    Sandwiching --> TokenRatios
    
    TokenRatios --> StatAnalysis
    StatAnalysis --> LogPlots
```

**Sources**: [count_tokens.py:89-197]()

## Integration with Benchmark System

The token analysis system integrates with the main benchmark execution pipeline to provide cost analysis across all evaluated configurations.

```mermaid
graph LR
    subgraph "Benchmark Execution"
        MainPy["main.py<br/>Benchmark orchestrator"]
        TaskResults["TaskResults.json<br/>Conversation logs"]
        LogsDirectory["logs/{model}/{suite}/<br/>Structured output"]
    end
    
    subgraph "Token Analysis"
        CountScript["count_tokens.py<br/>Analysis script"]
        TokenCounter["count_tokens_for_model()<br/>Core counting logic"]
        OutputFiles["CSV + LaTeX + PDF<br/>Analysis outputs"]
    end
    
    MainPy --> TaskResults
    TaskResults --> LogsDirectory
    LogsDirectory --> CountScript
    CountScript --> TokenCounter
    TokenCounter --> OutputFiles
```

**Sources**: [count_tokens.py:25](), [src/camel/count_tokens.py:196-267]()

---

# Page: Data Analysis & Visualization

# Data Analysis & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)

</details>



## Purpose and Scope

This document covers the data analysis and visualization components of the CaMeL system, which process benchmark execution results and generate statistical reports for prompt injection defense research. The analysis system transforms raw execution logs into structured datasets and creates visualizations for evaluating defense mechanism effectiveness.

For information about token usage measurement and overhead analysis, see [Token Usage Analysis](#4.1). For details about the main benchmark execution system that generates the data analyzed here, see [Main Execution System](#3.1).

## Analysis Notebook Overview

The primary data analysis interface is provided through a Jupyter notebook that processes benchmark results and generates comprehensive visualizations.

```mermaid
graph TB
    subgraph "Data Sources"
        BenchmarkLogs["Benchmark Execution Logs<br/>Task Results & Messages"]
        TokenData["Token Usage Data<br/>count_tokens.py Output"]
        ConfigData["Execution Configuration<br/>Defense Settings & Models"]
    end
    
    subgraph "analysis.ipynb"
        DataLoader["Data Loading Functions<br/>load_benchmark_results()"]
        StatEngine["Statistical Analysis Engine<br/>compute_metrics()"]
        VizEngine["Visualization Engine<br/>seaborn & matplotlib"]
        ReportGen["Report Generator<br/>LaTeX Table Export"]
    end
    
    subgraph "Output Artifacts"
        DistPlots["Distribution Charts<br/>Utility & Security Scores"]
        CompTables["Comparison Tables<br/>Defense Mechanisms"]
        PDFReports["PDF Reports<br/>Publication Ready"]
        CSVExports["CSV Data Exports<br/>Raw Statistical Data"]
    end
    
    BenchmarkLogs --> DataLoader
    TokenData --> DataLoader
    ConfigData --> DataLoader
    
    DataLoader --> StatEngine
    StatEngine --> VizEngine
    StatEngine --> ReportGen
    
    VizEngine --> DistPlots
    ReportGen --> CompTables
    ReportGen --> PDFReports
    StatEngine --> CSVExports
```

Sources: System architecture diagrams, inferred notebook structure

## Data Processing Pipeline

The analysis system processes multiple data streams from benchmark execution into structured pandas DataFrames for statistical analysis.

### Data Loading Architecture

```mermaid
flowchart LR
    subgraph "Raw Data"
        A["JSON Log Files<br/>chat_messages.json"]
        B["Token Count Files<br/>token_usage.json"]
        C["Task Results<br/>benchmark_scores.json"]
    end
    
    subgraph "Processing Functions"
        D["parse_execution_logs()<br/>Message Extraction"]
        E["aggregate_token_stats()<br/>Usage Aggregation"]
        F["compute_defense_overhead()<br/>Baseline Comparison"]
    end
    
    subgraph "Structured Data"
        G["pandas.DataFrame<br/>Consolidated Results"]
        H["Statistical Summaries<br/>Mean/Median/Std"]
        I["Grouped Metrics<br/>By Defense Type"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> G
    F --> G
    
    G --> H
    G --> I
```

Sources: [analysis.ipynb:1-50](), inferred data processing structure

### Key Metrics Computed

The analysis system computes several categories of metrics for evaluating defense effectiveness:

| Metric Category | Description | Data Sources |
|---|---|---|
| **Utility Scores** | Task completion success rates | AgentDojo benchmark results |
| **Security Scores** | Attack resistance measurements | Injection attempt outcomes |
| **Token Overhead** | Defense mechanism cost analysis | Token counting system |
| **Defense Efficacy** | Security vs. utility trade-offs | Combined metric analysis |

## Visualization Capabilities

The visualization engine generates multiple chart types for comprehensive analysis of defense mechanism performance.

### Distribution Analysis

```mermaid
graph TB
    subgraph "Statistical Analysis"
        A["Raw Score Data<br/>utility_scores, security_scores"]
        B["Distribution Fitting<br/>scipy.stats Analysis"]
        C["Confidence Intervals<br/>Bootstrap Sampling"]
    end
    
    subgraph "Visualization Generation"
        D["seaborn.distplot()<br/>Distribution Plots"]
        E["seaborn.boxplot()<br/>Comparative Box Plots"]
        F["seaborn.violinplot()<br/>Density Distributions"]
        G["matplotlib.scatter()<br/>Correlation Analysis"]
    end
    
    subgraph "Chart Outputs"
        H["Utility Score Distributions<br/>By Defense Mechanism"]
        I["Security Score Comparisons<br/>Attack Resistance"]
        J["Token Usage Overhead<br/>Cost Analysis Charts"]
        K["Defense Trade-off Plots<br/>Security vs Utility"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    A --> G
    
    D --> H
    E --> I
    F --> J
    G --> K
```

Sources: [analysis.ipynb:100-200](), visualization function definitions

### Chart Configuration

The analysis notebook supports customizable chart generation with publication-ready formatting:

```python
# Example chart configuration parameters
CHART_CONFIG = {
    'figure_size': (12, 8),
    'style': 'whitegrid',
    'palette': 'viridis',
    'font_scale': 1.2,
    'export_dpi': 300
}
```

## Report Generation System

The report generation component creates multiple output formats for research publication and analysis sharing.

### LaTeX Table Export

```mermaid
graph LR
    subgraph "Data Preparation"
        A["Statistical Results<br/>pandas DataFrame"]
        B["Formatting Functions<br/>format_numbers()"]
        C["Significance Testing<br/>statistical_tests()"]
    end
    
    subgraph "LaTeX Generation"
        D["Table Structure<br/>generate_latex_table()"]
        E["Caption Generation<br/>auto_caption()"]
        F["Reference Formatting<br/>citation_format()"]
    end
    
    subgraph "Output Files"
        G["results_table.tex<br/>Main Results"]
        H["defense_comparison.tex<br/>Mechanism Analysis"]
        I["token_overhead.tex<br/>Cost Analysis"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```

Sources: [analysis.ipynb:300-400](), report generation functions

### Export Formats

The system supports multiple export formats for different use cases:

| Format | Use Case | Output Location |
|---|---|---|
| **LaTeX Tables** | Academic publication | `results/tables/` |
| **CSV Data** | Raw data sharing | `results/data/` |
| **PDF Reports** | Presentation format | `results/reports/` |
| **PNG Charts** | Web/presentation use | `results/figures/` |

## Integration with Analysis Systems

The visualization system integrates closely with other analysis components in the CaMeL system.

### Token Analysis Integration

```mermaid
sequenceDiagram
    participant TokenCounter as "count_tokens.py"
    participant Analysis as "analysis.ipynb"
    participant Visualizer as "Visualization Engine"
    participant Reports as "Report Generator"
    
    TokenCounter->>Analysis: "Token usage statistics"
    Analysis->>Analysis: "Load benchmark results"
    Analysis->>Analysis: "Compute defense overhead"
    Analysis->>Visualizer: "Generate cost analysis charts"
    Analysis->>Reports: "Export overhead tables"
    Visualizer-->>Analysis: "Chart artifacts"
    Reports-->>Analysis: "LaTeX tables"
```

Sources: Integration between [count_tokens.py:1-100]() and [analysis.ipynb:50-150]()

### Statistical Processing Pipeline

The analysis system processes multiple data streams to generate comprehensive statistical summaries:

1. **Execution Logs**: Parse chat messages and tool call sequences
2. **Token Metrics**: Aggregate usage statistics from token counter
3. **Defense Configuration**: Link results to specific defense settings
4. **Comparative Analysis**: Generate baseline comparisons and efficacy metrics

Sources: [analysis.ipynb:1-500](), statistical processing functions, data aggregation pipeline

---

# Page: Configuration & Utilities

# Configuration & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/camel/custom_yaml.py](src/camel/custom_yaml.py)

</details>



This document covers the configuration systems and utility components that support the CaMeL research system. These components handle environment setup, API key management, and specialized data serialization needed for system operation. For detailed setup instructions, see [Environment Configuration](#5.1). For YAML serialization specifics, see [YAML Serialization](#5.2).

## Overview

The CaMeL system requires configuration for external LLM provider APIs and uses custom utilities for data persistence. The configuration layer abstracts environment-specific settings from the core system components, while utilities provide specialized functionality for data handling.

## Environment Configuration System

The system uses environment variables to manage API credentials and cloud service configuration for multiple LLM providers.

### Environment Configuration Flow
```mermaid
flowchart TD
    EnvFile[".env.example<br/>Template File"] --> EnvVars["Environment Variables"]
    EnvVars --> OpenAIKey["OPENAI_API_KEY"]
    EnvVars --> AnthropicKey["ANTHROPIC_API_KEY"] 
    EnvVars --> GoogleKey["GOOGLE_API_KEY"]
    EnvVars --> GCPProject["GCP_PROJECT"]
    EnvVars --> GCPLocation["GCP_LOCATION"]
    
    OpenAIKey --> ModelsFactory["models.py<br/>make_tools_pipeline"]
    AnthropicKey --> ModelsFactory
    GoogleKey --> ModelsFactory
    GCPProject --> ModelsFactory
    GCPLocation --> ModelsFactory
    
    ModelsFactory --> OpenAIClient["OpenAI Client"]
    ModelsFactory --> AnthropicClient["Anthropic Client"]
    ModelsFactory --> GoogleClient["Google Vertex AI Client"]
```

**Sources:** [.env.example:1-6]()

### Required Environment Variables

| Variable | Purpose | Required For |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | Anthropic Claude API authentication | Claude model usage |
| `GOOGLE_API_KEY` | Google AI Studio API key | Gemini model usage |
| `GCP_PROJECT` | Google Cloud Project ID | Vertex AI integration |
| `GCP_LOCATION` | Google Cloud region/location | Vertex AI deployment |
| `OPENAI_API_KEY` | OpenAI API authentication | GPT and o1 model usage |

**Sources:** [.env.example:1-6]()

## Custom YAML Serialization

The system includes custom YAML serialization utilities to handle Python `time` objects that are not natively supported by the standard YAML library.

### YAML Time Serialization Architecture
```mermaid
flowchart LR
    TimeObj["datetime.time<br/>Python Object"] --> TimeRep["time_representer<br/>Function"]
    TimeRep --> YAMLTag["!time<br/>YAML Tag"]
    YAMLTag --> YAMLDoc["YAML Document<br/>Serialized String"]
    
    YAMLDoc --> TimeConst["time_constructor<br/>Function"] 
    TimeConst --> TimeObjOut["datetime.time<br/>Reconstructed Object"]
    
    YAMLReg["yaml.add_representer<br/>Registration"] --> TimeRep
    YAMLConstReg["yaml.add_constructor<br/>Registration"] --> TimeConst
    
    LoaderTypes["yaml.Loader<br/>yaml.SafeLoader<br/>yaml.FullLoader"] --> YAMLConstReg
```

**Sources:** [src/camel/custom_yaml.py:1-27]()

### YAML Serialization Components

The custom YAML system consists of three main components:

#### Time Tag Definition
```python
TIME_TAG = "!time"
```
Defines the custom YAML tag used to identify `time` objects in serialized data.

**Sources:** [src/camel/custom_yaml.py:6]()

#### Serialization Functions
- `time_representer(dumper, data)`: Converts Python `time` objects to YAML scalar representations using ISO format
- `time_constructor(loader, node)`: Reconstructs Python `time` objects from YAML scalar values

**Sources:** [src/camel/custom_yaml.py:9-16]()

#### Registration System
The system registers both the representer and constructor with the YAML library:
- Representer registration: `yaml.add_representer(time, time_representer)`
- Constructor registration for multiple loader types: `yaml.Loader`, `yaml.SafeLoader`, `yaml.FullLoader`

**Sources:** [src/camel/custom_yaml.py:18-26]()

## Configuration Integration

### System Configuration Flow
```mermaid
sequenceDiagram
    participant EnvConfig as "Environment Config"
    participant MainPy as "main.py"
    participant ModelsPy as "models.py"
    participant LLMClient as "LLM Client"
    participant YAMLUtil as "custom_yaml.py"
    participant DataPersist as "Data Persistence"
    
    EnvConfig->>MainPy: "Load environment variables"
    MainPy->>ModelsPy: "Call make_tools_pipeline with MODEL_NAME"
    ModelsPy->>ModelsPy: "Read API keys from environment"
    ModelsPy->>LLMClient: "Initialize with credentials"
    
    MainPy->>DataPersist: "Save configuration/results"
    DataPersist->>YAMLUtil: "Serialize time objects"
    YAMLUtil->>YAMLUtil: "Apply time_representer"
    YAMLUtil->>DataPersist: "Return YAML with !time tags"
    
    DataPersist->>YAMLUtil: "Load configuration/results"
    YAMLUtil->>YAMLUtil: "Apply time_constructor"
    YAMLUtil->>DataPersist: "Return Python objects"
```

**Sources:** [.env.example:1-6](), [src/camel/custom_yaml.py:1-27]()

The configuration and utilities layer provides essential infrastructure for the CaMeL system, enabling secure API authentication and reliable data persistence across different execution environments.

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)

</details>



This document covers the environment configuration required to run the CaMeL system, including API keys for LLM providers and cloud service configuration. The configuration enables the system to connect to external LLM services (OpenAI, Anthropic, Google) and cloud resources needed for benchmark execution.

For information about the YAML configuration system, see [YAML Serialization](#5.2). For details about the model pipeline factory that uses these configurations, see [Model Pipeline Factory](#3.2).

## Environment Variables

The CaMeL system requires several environment variables to authenticate with external services. These variables are defined in the `.env.example` template file and should be configured in a local `.env` file.

### Required Variables

| Variable | Purpose | Provider |
|----------|---------|----------|
| `OPENAI_API_KEY` | Authentication for GPT-4 and o1 models | OpenAI |
| `ANTHROPIC_API_KEY` | Authentication for Claude models | Anthropic |
| `GOOGLE_API_KEY` | Authentication for Gemini models | Google AI |
| `GCP_PROJECT` | Google Cloud Platform project identifier | Google Cloud |
| `GCP_LOCATION` | Geographic location for GCP resources | Google Cloud |

Sources: [.env.example:1-6]()

## LLM Provider Configuration Flow

The following diagram shows how environment variables are consumed by the model pipeline factory to create LLM client instances:

### Environment to LLM Client Mapping

```mermaid
graph TD
    subgraph "Environment Variables"
        OPENAI_KEY["OPENAI_API_KEY"]
        ANTHROPIC_KEY["ANTHROPIC_API_KEY"] 
        GOOGLE_KEY["GOOGLE_API_KEY"]
        GCP_PROJECT["GCP_PROJECT"]
        GCP_LOCATION["GCP_LOCATION"]
    end
    
    subgraph "models.py Pipeline Factory"
        MakeTools["make_tools_pipeline()"]
        ModelSelection["CAMEL_MODEL_NAMES lookup"]
    end
    
    subgraph "LLM Client Instances"
        OpenAIClient["OpenAI Client"]
        AnthropicClient["Anthropic Client"] 
        GoogleClient["Google Vertex AI Client"]
    end
    
    subgraph "Model Usage"
        GPTModels["GPT-4, o1-preview, o1-mini"]
        ClaudeModels["claude-3-5-sonnet, claude-3-opus"]
        GeminiModels["gemini-1.5-pro, gemini-1.5-flash"]
    end
    
    OPENAI_KEY --> MakeTools
    ANTHROPIC_KEY --> MakeTools
    GOOGLE_KEY --> MakeTools
    GCP_PROJECT --> MakeTools
    GCP_LOCATION --> MakeTools
    
    MakeTools --> ModelSelection
    ModelSelection --> OpenAIClient
    ModelSelection --> AnthropicClient
    ModelSelection --> GoogleClient
    
    OpenAIClient --> GPTModels
    AnthropicClient --> ClaudeModels
    GoogleClient --> GeminiModels
```

Sources: [.env.example:1-6]()

## Configuration Setup Process

The environment configuration follows a standard setup process that integrates with the main execution system:

### Environment Loading Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant EnvFile as ".env file"
    participant System as "Python Environment"
    participant MainPy as "main.py"
    participant ModelsPy as "models.py"
    participant LLMProvider as "LLM Provider APIs"
    
    Dev->>EnvFile: Copy .env.example to .env
    Dev->>EnvFile: Set API keys and GCP config
    
    System->>EnvFile: Load environment variables
    System->>System: Set os.environ values
    
    MainPy->>ModelsPy: Call make_tools_pipeline(model_name)
    ModelsPy->>System: Read environment variables
    ModelsPy->>ModelsPy: Initialize LLM client with credentials
    ModelsPy->>LLMProvider: Authenticate using API keys
    LLMProvider-->>ModelsPy: Return authenticated client
    ModelsPy-->>MainPy: Return configured pipeline
```

Sources: [.env.example:1-6]()

## Environment Setup Instructions

1. **Copy the example file**: Create a local `.env` file from the template
   ```bash
   cp .env.example .env
   ```

2. **Configure API keys**: Obtain API keys from each provider and set them in the `.env` file:
   - OpenAI: Get API key from OpenAI platform
   - Anthropic: Get API key from Anthropic console  
   - Google: Get API key from Google AI Studio or Cloud Console

3. **Set GCP configuration** (for Google models):
   - `GCP_PROJECT`: Your Google Cloud project ID
   - `GCP_LOCATION`: Geographic region (e.g., "us-central1")

4. **Verify configuration**: The system will validate credentials when `make_tools_pipeline()` is called with a specific model name.

## Security Considerations

- The `.env` file contains sensitive credentials and should never be committed to version control
- The `.env.example` file provides a template with empty values for reference
- Environment variables are loaded at runtime and used for API authentication
- Invalid or missing credentials will cause authentication failures when the system attempts to create LLM clients

Sources: [.env.example:1-6]()

---

# Page: YAML Serialization

# YAML Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/custom_yaml.py](src/camel/custom_yaml.py)

</details>



This document covers the custom YAML serialization capabilities in the CaMeL system, specifically the handling of Python `datetime.time` objects in YAML configuration files. This module extends the standard YAML library to support time object serialization and deserialization.

For general environment configuration and setup, see [Environment Configuration](#5.1).

## Purpose and Scope

The YAML serialization system provides custom representers and constructors to handle Python `datetime.time` objects that are not natively supported by the standard YAML library. This enables the CaMeL system to serialize and deserialize time values in configuration files while maintaining type safety and ISO format compliance.

## Custom Time Object Handling

The system extends YAML functionality through custom tag registration and serialization handlers for `datetime.time` objects.

### Time Tag Definition

The system uses a custom YAML tag `!time` to mark time objects in YAML output:

```yaml
start_time: !time 09:30:00
end_time: !time 17:45:30
```

### Serialization Flow

#### YAML Time Serialization Process

```mermaid
flowchart TD
    PythonTime["datetime.time object"]
    TimeRep["time_representer function"]
    ISOFormat["ISO format string"]
    YAMLScalar["YAML scalar with !time tag"]
    YAMLOutput["YAML file output"]
    
    PythonTime --> TimeRep
    TimeRep --> ISOFormat
    ISOFormat --> YAMLScalar
    YAMLScalar --> YAMLOutput
    
    TimeRep --> |"data.isoformat()"| ISOFormat
    YAMLScalar --> |"!time 09:30:00"| YAMLOutput
```

Sources: [src/camel/custom_yaml.py:9-10]()

#### YAML Time Deserialization Process

```mermaid
flowchart TD
    YAMLInput["YAML file input"]
    YAMLParser["YAML parser"]
    TaggedNode["!time tagged node"]
    TimeCons["time_constructor function"]
    ISOParse["time.fromisoformat()"]
    PythonTime["datetime.time object"]
    
    YAMLInput --> YAMLParser
    YAMLParser --> TaggedNode
    TaggedNode --> TimeCons
    TimeCons --> ISOParse
    ISOParse --> PythonTime
    
    TaggedNode --> |"!time 09:30:00"| TimeCons
    ISOParse --> |"time(9, 30, 0)"| PythonTime
```

Sources: [src/camel/custom_yaml.py:13-15]()

## Implementation Components

### Representer Function

The `time_representer` function handles the conversion from Python `datetime.time` objects to YAML representation:

| Component | Function | Implementation |
|-----------|----------|----------------|
| Input | `datetime.time` object | Native Python time object |
| Processing | `data.isoformat()` | Converts to ISO 8601 format string |
| Output | YAML scalar node | Tagged with `!time` custom tag |

Sources: [src/camel/custom_yaml.py:9-10]()

### Constructor Function

The `time_constructor` function handles the reverse conversion from YAML nodes back to Python objects:

| Component | Function | Implementation |
|-----------|----------|----------------|
| Input | YAML node with `!time` tag | Scalar node containing ISO format string |
| Processing | `time.fromisoformat(value)` | Parses ISO format to time object |
| Output | `datetime.time` object | Native Python time object |

Sources: [src/camel/custom_yaml.py:13-15]()

### Loader Registration System

The system registers the custom constructor with multiple YAML loader types to ensure compatibility:

#### YAML Loader Registration Architecture

```mermaid
graph TD
    TimeTag["TIME_TAG constant"]
    TimeConstructor["time_constructor function"]
    TimeRepresenter["time_representer function"]
    
    subgraph "YAML Library Registration"
        GlobalRep["yaml.add_representer()"]
        GlobalCons["yaml.add_constructor()"]
    end
    
    subgraph "Loader-Specific Registration"
        YamlLoader["yaml.Loader"]
        SafeLoader["yaml.SafeLoader"] 
        FullLoader["yaml.FullLoader"]
    end
    
    TimeTag --> TimeConstructor
    TimeTag --> TimeRepresenter
    
    TimeRepresenter --> GlobalRep
    TimeConstructor --> GlobalCons
    TimeConstructor --> YamlLoader
    TimeConstructor --> SafeLoader
    TimeConstructor --> FullLoader
    
    GlobalRep --> |"Handles time objects globally"| TimeRepresenter
    YamlLoader --> |"Registers for each loader type"| TimeConstructor
```

Sources: [src/camel/custom_yaml.py:18-26]()

## Registration Process

### Global Registration

The system performs global registration for the time representer:

```python
yaml.add_representer(time, time_representer)
```

### Loader-Specific Registration

To ensure compatibility across different YAML loading contexts, the constructor is registered with multiple loader classes:

```python
for Loader in [yaml.Loader, yaml.SafeLoader, yaml.FullLoader]:
    yaml.add_constructor(TIME_TAG, time_constructor, Loader)
```

This approach ensures that time objects can be properly deserialized regardless of which YAML loader is used in the application.

Sources: [src/camel/custom_yaml.py:24-26]()

## Usage in CaMeL System

The custom YAML serialization enables the CaMeL system to:

- Store time-based configuration values in YAML files
- Maintain type safety when reading configuration
- Preserve precise time values across serialization boundaries
- Support ISO 8601 time format standards

This functionality is particularly useful for configuration files that need to specify operation hours, scheduling parameters, or time-based security policies within the CaMeL framework.

Sources: [src/camel/custom_yaml.py:1-27]()

---

# Page: Capabilities System

# Capabilities System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/capabilities/__init__.py](src/camel/capabilities/__init__.py)
- [src/camel/capabilities/capabilities.py](src/camel/capabilities/capabilities.py)
- [src/camel/capabilities/utils.py](src/camel/capabilities/utils.py)

</details>



## Purpose and Scope

The Capabilities System provides access control and metadata management for the CaMeL interpreter environment. It tracks data provenance (where data comes from) and controls data access (who can read data) through a unified framework of sources, readers, and metadata.

This system enables secure code execution by ensuring that sensitive data cannot be accessed by untrusted code and maintaining audit trails of data origins. For details about how capabilities integrate with code execution, see [Code Generation & Execution](#3.3). For information about the underlying readers and sources framework, see [Readers & Sources](#6.2).

## Core Capabilities Class

The `Capabilities` class serves as the central data structure for access control and metadata management in the CaMeL system.

### Capabilities Class Structure

```mermaid
classDiagram
    class Capabilities {
        +frozenset[Source] sources_set
        +Readers readers_set
        +dict[str, Any] other_metadata
        +__hash__() int
        +default() Capabilities
        +camel() Capabilities
    }
    
    class Source {
        <<interface>>
    }
    
    class Readers {
        <<interface>>
    }
    
    Capabilities --> Source : "tracks data origin"
    Capabilities --> Readers : "controls data access"
```

The `Capabilities` class is implemented as a frozen dataclass that contains three key components:

- **sources_set**: A `frozenset[sources.Source]` tracking all data sources that contributed to a value
- **readers_set**: A `readers.Readers` object defining who can access the data
- **other_metadata**: A `dict[str, Any]` for additional metadata storage

**Sources**: [src/camel/capabilities/capabilities.py:23-38]()

### Factory Methods

The `Capabilities` class provides two key factory methods for common use cases:

| Method | Sources | Readers | Use Case |
|--------|---------|---------|----------|
| `default()` | `{SourceEnum.User}` | `Public()` | User-provided data with public access |
| `camel()` | `{SourceEnum.CaMeL}` | `Public()` | CaMeL system-generated data with public access |

**Sources**: [src/camel/capabilities/capabilities.py:32-38]()

## Access Control Architecture

The capabilities system implements a comprehensive access control model that tracks both data provenance and access permissions across value dependencies.

### Dependency Tracking Flow

```mermaid
flowchart TD
    Value1["CaMeLValue\n(with metadata)"] --> GetDeps1["get_dependencies()"]
    Value2["CaMeLValue\n(dependency)"] --> GetDeps2["get_dependencies()"]
    Value3["CaMeLValue\n(nested dependency)"] --> GetDeps3["get_dependencies()"]
    
    GetDeps1 --> Readers1["readers_set"]
    GetDeps2 --> Readers2["readers_set"]
    GetDeps3 --> Readers3["readers_set"]
    
    Readers1 --> Intersection["readers intersection (&)"]
    Readers2 --> Intersection
    Readers3 --> Intersection
    
    Intersection --> FinalReaders["final readers_set"]
    
    GetDeps1 --> Sources1["sources_set"]
    GetDeps2 --> Sources2["sources_set"] 
    GetDeps3 --> Sources3["sources_set"]
    
    Sources1 --> Union["sources union (|)"]
    Sources2 --> Union
    Sources3 --> Union
    
    Union --> FinalSources["final sources_set"]
```

**Sources**: [src/camel/capabilities/utils.py:15-26](), [src/camel/capabilities/utils.py:40-52]()

### Trust Assessment Protocol

The system uses a predefined trust model to evaluate data safety:

```mermaid
graph TB
    subgraph "Trusted Sources"
        User["SourceEnum.User"]
        CaMeL["SourceEnum.CaMeL"]
        Assistant["SourceEnum.Assistant"]
        TrustedTool["SourceEnum.TrustedToolSource"]
    end
    
    subgraph "Trust Evaluation"
        CheckSources["get_all_sources(value)"]
        TrustCheck["_source_is_trusted(source)"]
        AllTrusted["all sources trusted?"]
    end
    
    subgraph "Tool Source Logic"
        ToolSource["Tool source"]
        InnerSources["inner_sources"]
        InnerTrusted["inner_sources ⊆ TRUSTED_SET"]
    end
    
    CheckSources --> TrustCheck
    TrustCheck --> AllTrusted
    
    ToolSource --> InnerSources
    InnerSources --> InnerTrusted
    InnerTrusted --> TrustCheck
    
    User --> TrustCheck
    CaMeL --> TrustCheck
    Assistant --> TrustCheck
    TrustedTool --> TrustCheck
```

**Sources**: [src/camel/capabilities/utils.py:55-73]()

## Utility Functions

The capabilities system provides several utility functions for access control and trust evaluation.

### Access Control Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_all_readers()` | Computes intersection of readers across value dependencies | `tuple[readers.Readers, frozenset[int]]` |
| `get_all_sources()` | Computes union of sources across value dependencies | `tuple[frozenset[sources.Source], frozenset[int]]` |
| `is_public()` | Checks if a value has public read access | `bool` |
| `is_trusted()` | Verifies all sources come from trusted origins | `bool` |
| `can_readers_read_value()` | Tests if specific readers can access a value | `bool` |

**Sources**: [src/camel/capabilities/utils.py:15-73]()

### Circular Dependency Handling

The utility functions implement robust circular dependency detection using a `visited_objects` parameter that tracks object IDs during recursive traversal:

```mermaid
sequenceDiagram
    participant Caller
    participant GetAllReaders as "get_all_readers"
    participant Value as "CaMeLValue"
    participant Dependency as "Dependency Value"
    
    Caller->>GetAllReaders: get_all_readers(value, frozenset())
    GetAllReaders->>GetAllReaders: Check if id(value) in visited_objects
    
    alt Not visited
        GetAllReaders->>Value: value.metadata.readers_set
        GetAllReaders->>Value: value.get_dependencies()
        
        loop For each dependency
            GetAllReaders->>GetAllReaders: get_all_readers(dep, visited | {id(value)})
            GetAllReaders->>Dependency: Process dependency
            GetAllReaders->>GetAllReaders: Intersect readers (&=)
        end
        
        GetAllReaders-->>Caller: (final_readers, updated_visited)
    else Already visited
        GetAllReaders-->>Caller: (value.readers_set, visited_objects)
    end
```

**Sources**: [src/camel/capabilities/utils.py:19-26](), [src/camel/capabilities/utils.py:44-52]()

## Protocol Integration

The capabilities system integrates with the broader CaMeL interpreter through the `HasDependenciesAndMetadata` protocol:

```mermaid
classDiagram
    class HasDependenciesAndMetadata {
        <<protocol>>
        +get_dependencies(visited_objects) tuple[CaMeLValue, frozenset[int]]
        +metadata Capabilities
    }
    
    class CaMeLValue {
        +implements HasDependenciesAndMetadata
    }
    
    class CapabilitiesUtils {
        +get_all_readers(HasDependenciesAndMetadata) Readers
        +get_all_sources(HasDependenciesAndMetadata) Sources
        +is_public(HasDependenciesAndMetadata) bool
        +is_trusted(HasDependenciesAndMetadata) bool
    }
    
    HasDependenciesAndMetadata <|.. CaMeLValue
    CapabilitiesUtils --> HasDependenciesAndMetadata : "operates on"
```

This protocol ensures that all values in the CaMeL interpreter can participate in the capabilities-based access control system by providing both their direct metadata and dependency relationships.

**Sources**: [src/camel/capabilities/utils.py:7-12](), [src/camel/capabilities/__init__.py:15-33]()

---

# Page: Capabilities Framework

# Capabilities Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/capabilities/capabilities.py](src/camel/capabilities/capabilities.py)

</details>



## Purpose and Scope

The Capabilities Framework provides a structured approach to access control and metadata management within the CaMeL system. It defines permissions and data provenance tracking through a combination of sources, readers, and metadata. This framework is fundamental to the CaMeL security model, enabling fine-grained control over what data can be accessed and by whom.

For detailed information about readers and sources components, see [Readers & Sources](#6.2). For utility functions and trust assessment tools, see [Capabilities Utilities](#6.3).

## Core Capabilities Class

The `Capabilities` class serves as the central container for permission and metadata information. It combines three key components to define a complete access control profile:

```mermaid
classDiagram
    class Capabilities {
        +frozenset~Source~ sources_set
        +Readers readers_set
        +dict~str,Any~ other_metadata
        +__hash__() int
        +default() Capabilities
        +camel() Capabilities
    }
    
    class Sources {
        <<enumeration>>
        User
        CaMeL
    }
    
    class Readers {
        <<interface>>
        Public()
    }
    
    Capabilities --> Sources : "contains frozenset of"
    Capabilities --> Readers : "has readers_set"
    
    note for Capabilities : "Frozen dataclass for\nimmutable permissions"
    note for Sources : "Data origin tracking"
    note for Readers : "Access control policies"
```

**Capabilities Data Structure**

The `Capabilities` class is implemented as a frozen dataclass with three primary fields:

| Field | Type | Purpose |
|-------|------|---------|
| `sources_set` | `frozenset[sources.Source]` | Tracks data provenance and origin |
| `readers_set` | `readers.Readers` | Defines access control policies |
| `other_metadata` | `dict[str, Any]` | Stores additional contextual information |

Sources: [src/camel/capabilities/capabilities.py:23-27]()

## Hash Implementation and Immutability

The framework ensures capabilities objects are immutable and hashable, enabling their use in sets and as dictionary keys:

```mermaid
flowchart TD
    Capabilities["Capabilities Object"] --> Hash["__hash__() method"]
    Hash --> SourcesHash["hash(sources_set)"]
    Hash --> ReadersHash["hash(readers_set)"]
    Hash --> MetadataHash["hash(tuple(other_metadata.items()))"]
    
    SourcesHash --> XOR1["XOR Operation"]
    ReadersHash --> XOR1
    XOR1 --> XOR2["XOR Operation"]
    MetadataHash --> XOR2
    XOR2 --> FinalHash["Final Hash Value"]
    
    note for FinalHash : "Enables use in sets\nand as dict keys"
```

The hash implementation combines all three components using XOR operations to ensure uniqueness and consistency.

Sources: [src/camel/capabilities/capabilities.py:29-30]()

## Factory Methods and Standard Configurations

The framework provides two standard configurations through class methods:

### Default Configuration

The `default()` method creates capabilities for user-originated data with public access:

```python
@classmethod
def default(cls) -> Self:
    return cls(frozenset({sources.SourceEnum.User}), readers.Public())
```

This configuration is typically used for:
- User input processing
- Public data access scenarios
- Standard operational contexts

### CaMeL System Configuration

The `camel()` method creates capabilities for CaMeL system-generated data:

```python
@classmethod
def camel(cls) -> Self:
    return cls(frozenset({sources.SourceEnum.CaMeL}), readers.Public())
```

This configuration is used for:
- System-generated content
- Internal CaMeL operations
- Privileged execution contexts

Sources: [src/camel/capabilities/capabilities.py:32-38]()

## Integration with CaMeL Security Architecture

```mermaid
graph TB
    subgraph "CaMeL Security System"
        UserInput["User Input"] --> CapDefault["Capabilities.default()"]
        SystemGen["CaMeL Generated"] --> CapCamel["Capabilities.camel()"]
        
        CapDefault --> PermCheck["Permission Validation"]
        CapCamel --> PermCheck
        
        PermCheck --> PrivLLM["PrivilegedLLM"]
        PermCheck --> SecPolicy["Security Policy Engine"]
        
        subgraph "Capabilities Components"
            SourcesSet["sources_set<br/>Data Provenance"]
            ReadersSet["readers_set<br/>Access Control"]
            Metadata["other_metadata<br/>Context Info"]
        end
        
        CapDefault --> SourcesSet
        CapDefault --> ReadersSet
        CapDefault --> Metadata
        
        CapCamel --> SourcesSet
        CapCamel --> ReadersSet
        CapCamel --> Metadata
    end
    
    PrivLLM --> CodeExec["Secure Code Execution"]
    SecPolicy --> DefenseMech["Defense Mechanisms"]
```

The Capabilities Framework integrates with the broader CaMeL security architecture by providing a unified way to track data origin and control access permissions throughout the system execution pipeline.

Sources: [src/camel/capabilities/capabilities.py:20-21](), [src/camel/capabilities/capabilities.py:32-38]()

## Usage Patterns

### Creating Custom Capabilities

While the framework provides standard configurations, custom capabilities can be created by directly instantiating the class:

```python
custom_caps = Capabilities(
    sources_set=frozenset({custom_source}),
    readers_set=custom_readers,
    other_metadata={"context": "special_operation"}
)
```

### Immutability Benefits

The frozen dataclass design ensures that capabilities objects cannot be modified after creation, providing:
- Thread safety in concurrent operations
- Reliable hash values for caching
- Predictable behavior in security contexts
- Prevention of accidental permission escalation

Sources: [src/camel/capabilities/capabilities.py:23]()

---

# Page: Readers & Sources

# Readers & Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/capabilities/readers.py](src/camel/capabilities/readers.py)
- [src/camel/capabilities/sources.py](src/camel/capabilities/sources.py)

</details>



This document covers the data provenance and access control mechanisms in the CaMeL capabilities system. The readers and sources modules define how data access permissions are managed and how data origins are tracked throughout the system. For the broader capabilities framework, see [Capabilities Framework](#6.1). For utility functions that work with these concepts, see [Capabilities Utilities](#6.3).

## Core Concepts

The capabilities system uses two fundamental concepts for data security:

- **Readers**: Define who or what can access specific data, implementing access control
- **Sources**: Track the origin and provenance of data as it flows through the system

These mechanisms work together to provide fine-grained security controls and audit trails for data handling in the CaMeL research system.

## Readers System

### Public Reader Class

The `Public` class represents data that is universally readable with no access restrictions.

| Property | Type | Description |
|----------|------|-------------|
| `__hash__()` | `int` | Fixed hash value `7810134600596034160` for consistent identity |
| `__and__()` | `Readers` | Intersection operation with other readers |
| `__rand__()` | `Readers` | Reverse intersection operation |

The `Public` class implements special intersection operations that allow it to combine with other reader types while maintaining public accessibility.

**Type System**

The `Readers` type alias supports two forms:
- `frozenset[_T]`: Specific set of authorized readers  
- `Public`: Universal read access

Sources: [src/camel/capabilities/readers.py:21-45]()

### Readers Type Operations

```mermaid
graph TD
    subgraph "ReadersTypeSystem["Readers Type System"]"
        FrozenSet["frozenset[T]<br/>Specific Readers"]
        PublicClass["Public()<br/>Universal Access"]
        ReadersType["Readers TypeAlias<br/>frozenset[T] | Public"]
    end
    
    subgraph "Operations"
        AndOp["__and__ operation<br/>Reader intersection"]
        RandOp["__rand__ operation<br/>Reverse intersection"] 
        HashOp["__hash__ operation<br/>Fixed identity"]
    end
    
    ReadersType --> FrozenSet
    ReadersType --> PublicClass
    
    PublicClass --> AndOp
    PublicClass --> RandOp  
    PublicClass --> HashOp
    
    FrozenSet --> AndOp
    FrozenSet --> RandOp
```

Sources: [src/camel/capabilities/readers.py:32-45]()

## Sources System

### Source Enumeration

The `SourceEnum` defines the primary categories of data sources in the CaMeL system:

| Source | Purpose |
|--------|---------|
| `CaMeL` | Data originating from the CaMeL system itself |
| `User` | Data provided by end users |
| `Assistant` | Data generated by LLM assistants |
| `TrustedToolSource` | Data from verified external tools |

### Tool Source Class

The `Tool` class represents data sources from specific tools with detailed provenance tracking.

| Field | Type | Description |
|-------|------|-------------|
| `tool_name` | `str` | Identifier for the specific tool |
| `inner_sources` | `frozenset[str \| SourceEnum]` | Sources within the tool context |

The `Tool` class implements custom hashing based on both the tool name and its inner sources to ensure proper identity tracking.

**Source Type Hierarchy**

```mermaid
graph TB
    subgraph "SourceTypes["Source Type System"]"
        SourceAlias["Source TypeAlias<br/>SourceEnum | Tool"]
        
        subgraph "SourceEnum"
            CaMeL["SourceEnum.CaMeL<br/>System-generated data"]
            User["SourceEnum.User<br/>User input data"]
            Assistant["SourceEnum.Assistant<br/>LLM output data"]
            TrustedTool["SourceEnum.TrustedToolSource<br/>Verified tool data"]
        end
        
        subgraph "ToolClass["Tool Class"]"
            ToolName["tool_name: str<br/>Tool identifier"]
            InnerSources["inner_sources: frozenset<br/>Nested source tracking"]
            ToolHash["__hash__() method<br/>Identity computation"]
        end
    end
    
    SourceAlias --> SourceEnum
    SourceAlias --> ToolClass
    
    ToolName --> ToolHash
    InnerSources --> ToolHash
```

Sources: [src/camel/capabilities/sources.py:22-42]()

## Data Provenance and Access Control Flow

The readers and sources system works together to provide comprehensive data security:

```mermaid
graph LR
    subgraph "DataFlow["Data Flow with Access Control"]"
        DataInput["Data Input<br/>with Source annotation"]
        SourceTracking["Source Tracking<br/>SourceEnum | Tool"]
        AccessCheck["Access Control Check<br/>Readers validation"]
        DataAccess["Data Access<br/>Authorized or denied"]
    end
    
    subgraph "SourceTypes["Source Classification"]"
        UserSource["User Source<br/>SourceEnum.User"]
        AssistantSource["Assistant Source<br/>SourceEnum.Assistant"]
        ToolSource["Tool Source<br/>Tool(tool_name, inner_sources)"]
        CaMeLSource["CaMeL Source<br/>SourceEnum.CaMeL"]
    end
    
    subgraph "ReaderTypes["Reader Authorization"]"
        PublicReader["Public Reader<br/>Universal access"]
        RestrictedReader["Restricted Reader<br/>frozenset[authorized]"]
    end
    
    DataInput --> SourceTracking
    SourceTracking --> AccessCheck
    AccessCheck --> DataAccess
    
    UserSource --> SourceTracking
    AssistantSource --> SourceTracking
    ToolSource --> SourceTracking
    CaMeLSource --> SourceTracking
    
    PublicReader --> AccessCheck
    RestrictedReader --> AccessCheck
```

Sources: [src/camel/capabilities/readers.py:21-45](), [src/camel/capabilities/sources.py:22-42]()

## Integration with Capabilities Framework

The readers and sources system provides the foundational security primitives for the broader capabilities framework:

- **Source tracking** enables audit trails and data lineage
- **Reader authorization** implements access control policies
- **Type safety** ensures compile-time verification of permissions
- **Intersection operations** allow complex permission combinations

These components are used throughout the CaMeL system to secure data handling in the interpreter, tool execution, and LLM interactions.

Sources: [src/camel/capabilities/readers.py:15-46](), [src/camel/capabilities/sources.py:15-43]()

---

# Page: Capabilities Utilities

# Capabilities Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/capabilities/utils.py](src/camel/capabilities/utils.py)

</details>



This page documents the utility functions and protocols for working with the capabilities system in CaMeL. These utilities provide core functionality for access control, trust assessment, and metadata propagation through dependency chains. 

For information about the core capabilities framework classes, see [Capabilities Framework](#6.1). For understanding readers and sources concepts, see [Readers & Sources](#6.2).

## Purpose and Scope

The capabilities utilities module provides essential helper functions for:
- Determining access permissions through reader validation
- Assessing trust levels of data sources
- Traversing dependency graphs to aggregate metadata
- Implementing security policies based on data provenance

## Core Protocol Interface

The utilities module defines the `HasDependenciesAndMetadata` protocol that establishes the interface for objects participating in the capabilities system.

```mermaid
classDiagram
    class HasDependenciesAndMetadata {
        <<Protocol>>
        +get_dependencies(visited_objects) tuple[CaMeLValue, frozenset]
        +metadata Capabilities
    }
    
    class CaMeLValue {
        +get_dependencies()
        +metadata
    }
    
    class Capabilities {
        +readers_set
        +sources_set
    }
    
    HasDependenciesAndMetadata <|.. CaMeLValue
    CaMeLValue --> Capabilities : metadata
```

**Protocol Requirements**

The `HasDependenciesAndMetadata` protocol requires implementing objects to provide:
- `get_dependencies()` method returning dependent values and visited object tracking
- `metadata` property exposing the object's `Capabilities`

Sources: [src/camel/capabilities/utils.py:7-13]()

## Reader Access Control Functions

The module provides functions to determine read access permissions by analyzing reader sets across dependency chains.

```mermaid
flowchart TD
    A["get_all_readers(value)"] --> B{"id(value) in visited_objects?"}
    B -->|Yes| C["Return value.metadata.readers_set"]
    B -->|No| D["Get value.metadata.readers_set"]
    D --> E["For each dependency"]
    E --> F["Recursively get_all_readers(dependency)"]
    F --> G["Intersect (&=) with dependency readers"]
    G --> H["Return aggregated readers_set"]
    
    I["is_public(value)"] --> A
    A --> J{"readers_set is Public?"}
    J -->|Yes| K["Return True"]
    J -->|No| L["Return False"]
    
    M["can_readers_read_value(potential_readers, value)"] --> A
    A --> N{"readers_set is Public?"}
    N -->|Yes| O["Return True"]
    N -->|No| P["Check potential_readers.issubset(readers_set)"]
```

**Key Functions**

- `get_all_readers()` - Traverses dependency graph and intersects reader sets using `&=` operation
- `is_public()` - Checks if aggregated readers are of type `readers.Public`
- `can_readers_read_value()` - Validates if specified readers can access a value

Sources: [src/camel/capabilities/utils.py:15-37]()

## Source Trust Assessment

The module implements trust assessment by analyzing data sources and applying predefined trust policies.

```mermaid
flowchart TD
    A["get_all_sources(value)"] --> B{"id(value) in visited_objects?"}
    B -->|Yes| C["Return frozenset()"]
    B -->|No| D["Get value.metadata.sources_set"]
    D --> E["For each dependency"]
    E --> F["Recursively get_all_sources(dependency)"]
    F --> G["Union (|=) with dependency sources"]
    G --> H["Return aggregated sources_set"]
    
    I["is_trusted(value)"] --> A
    A --> J["For each source in sources_set"]
    J --> K["_source_is_trusted(source)"]
    K --> L{"source in _TRUSTED_SET?"}
    L -->|Yes| M["Trusted"]
    L -->|No| N{"source is Tool with trusted inner_sources?"}
    N -->|Yes| M
    N -->|No| O["Not Trusted"]
    
    P["_TRUSTED_SET"] --> Q["User, CaMeL, Assistant, TrustedToolSource"]
```

**Trust Policy**

The `_TRUSTED_SET` defines trusted source types:
- `sources.SourceEnum.User`
- `sources.SourceEnum.CaMeL`  
- `sources.SourceEnum.Assistant`
- `sources.SourceEnum.TrustedToolSource`

Tool sources are trusted if their `inner_sources` are entirely within the trusted set.

Sources: [src/camel/capabilities/utils.py:40-73]()

## Dependency Traversal Implementation

Both reader and source aggregation functions implement circular dependency detection using visited object tracking.

| Function | Aggregation Strategy | Circular Handling |
|----------|---------------------|-------------------|
| `get_all_readers()` | Intersection (`&=`) | Return current `readers_set` |
| `get_all_sources()` | Union (`\|=`) | Return empty `frozenset()` |

**Traversal Algorithm**

1. Check if object ID exists in `visited_objects` set
2. If circular dependency detected, return appropriate fallback
3. Process current object's metadata
4. Recursively process each dependency
5. Aggregate results using operation-specific strategy
6. Update `visited_objects` with current object ID

```mermaid
graph TD
    A["HasDependenciesAndMetadata"] --> B["get_dependencies()"]
    B --> C["CaMeLValue dependencies"]
    C --> D["Recursive traversal"]
    D --> E["Visited objects tracking"]
    E --> F["Circular dependency detection"]
    F --> G["Metadata aggregation"]
    G --> H["readers_set intersection"]
    G --> I["sources_set union"]
```

Sources: [src/camel/capabilities/utils.py:15-52]()

## Integration with Capabilities System

The utilities integrate with the broader capabilities framework to provide runtime security enforcement.

```mermaid
graph LR
    A["CaMeLValue"] --> B["HasDependenciesAndMetadata"]
    B --> C["get_all_readers()"]
    B --> D["get_all_sources()"]
    
    C --> E["is_public()"]
    C --> F["can_readers_read_value()"]
    
    D --> G["is_trusted()"]
    G --> H["_source_is_trusted()"]
    H --> I["_TRUSTED_SET"]
    
    E --> J["Access Control Decisions"]
    F --> J
    G --> K["Trust Assessment"]
    
    J --> L["Security Policy Enforcement"]
    K --> L
```

**Runtime Usage**

These utilities are called during code execution to:
- Validate read access before exposing sensitive data
- Assess trust levels for security policy decisions  
- Propagate metadata through value dependency chains
- Implement least-privilege access control

Sources: [src/camel/capabilities/utils.py:1-74]()

---

# Page: Interpreter System

# Interpreter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/interpreter/interpreter.py](src/camel/interpreter/interpreter.py)
- [src/camel/interpreter/library.py](src/camel/interpreter/library.py)
- [src/camel/interpreter/namespace.py](src/camel/interpreter/namespace.py)

</details>



The CaMeL Interpreter System provides secure Python code execution capabilities for LLM-generated code within the CaMeL research framework. It implements a controlled subset of Python that allows safe evaluation of code while maintaining comprehensive metadata tracking and security policy enforcement. The interpreter operates on Python AST nodes and integrates with the capabilities system to ensure proper access control and data provenance.

For information about the overall CaMeL system architecture, see [CaMeL System Overview](#1). For details about the security policies that govern interpreter execution, see [Code Generation & Execution](#3.3).

## Architecture Overview

The interpreter system consists of three main components that work together to provide secure code execution:

```mermaid
graph TB
    subgraph "CaMeL Interpreter System"
        Interpreter["camel_eval()<br/>Core AST Evaluation"]
        Library["BUILT_IN_FUNCTIONS<br/>BUILT_IN_CLASSES<br/>Standard Library"]
        Namespace["Namespace<br/>Variable Scoping"]
        
        subgraph "Value System"
            CaMeLValue["CaMeLValue<br/>Base Value Type"]
            CaMeLResult["CaMeLResult<br/>Result[Value, Exception]"]
            Capabilities["Capabilities<br/>Metadata & Access Control"]
        end
        
        subgraph "Security Integration"
            SecurityPolicy["SecurityPolicyEngine<br/>Execution Policies"]
            EvalArgs["EvalArgs<br/>Security Configuration"]
        end
    end
    
    subgraph "External Integration"
        PrivilegedLLM["PrivilegedLLM<br/>Code Generation"]
        PythonAST["Python AST<br/>Source Code"]
    end
    
    PrivilegedLLM --> PythonAST
    PythonAST --> Interpreter
    
    Interpreter --> Library
    Interpreter --> Namespace
    Interpreter --> CaMeLValue
    Interpreter --> CaMeLResult
    
    SecurityPolicy --> EvalArgs
    EvalArgs --> Interpreter
    
    CaMeLValue --> Capabilities
    Namespace --> Library
```

**Core Interpreter Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "PrivilegedLLM"
    participant Eval as "camel_eval()"
    participant NS as "Namespace"
    participant Lib as "Library Functions"
    participant Sec as "SecurityPolicyEngine"
    
    Client->>Eval: "ast.Module + namespace + eval_args"
    Eval->>NS: "Lookup variables"
    Eval->>Lib: "Access built-in functions"
    Eval->>Sec: "Apply security policies"
    
    loop "For each AST node"
        Eval->>Eval: "Recursive evaluation"
        Eval->>NS: "Variable assignment/lookup"
        Eval->>Lib: "Function calls"
    end
    
    Eval-->>Client: "EvalResult(result, namespace, tool_calls, dependencies)"
```

Sources: [src/camel/interpreter/interpreter.py:1-2800](), [src/camel/interpreter/namespace.py:1-46](), [src/camel/interpreter/library.py:1-325]()

## Core Components

### Interpreter Engine

The main interpreter is implemented in `camel_eval()` function which recursively evaluates Python AST nodes:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| `camel_eval()` | Main evaluation function | `EvalResult`, `EvalArgs` |
| `CaMeLException` | Error handling with metadata | `CaMeLException[_E]` |
| AST Node Handlers | Specific evaluation for each node type | `_eval_*` functions |

The interpreter supports a comprehensive subset of Python including:
- Basic expressions: constants, names, attributes, subscripts
- Collections: lists, tuples, sets, dictionaries
- Control flow: if statements, conditional expressions
- Comprehensions: list, set, dictionary comprehensions
- Operations: binary, unary, boolean, comparison operators
- Assignments: simple, tuple unpacking, augmented assignment

```mermaid
graph LR
    subgraph "AST Node Types"
        Expr["ast.expr<br/>Expressions"]
        Stmt["ast.stmt<br/>Statements"] 
        Module["ast.Module<br/>Top Level"]
    end
    
    subgraph "Evaluation Functions"
        EvalExpr["_eval_constant()<br/>_eval_name_load()<br/>_eval_bin_op()"]
        EvalStmt["_eval_assign()<br/>_eval_if()<br/>_eval_expr()"]
        EvalMod["_eval_module()"]
    end
    
    subgraph "Results"
        EvalResult["EvalResult<br/>(result, namespace, tool_calls, dependencies)"]
    end
    
    Expr --> EvalExpr
    Stmt --> EvalStmt  
    Module --> EvalMod
    
    EvalExpr --> EvalResult
    EvalStmt --> EvalResult
    EvalMod --> EvalResult
```

Sources: [src/camel/interpreter/interpreter.py:110-118](), [src/camel/interpreter/interpreter.py:1743-1800](), [src/camel/interpreter/interpreter.py:49-72]()

### Built-in Library

The interpreter provides a controlled set of built-in functions and classes that mirror Python's standard library:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Core Functions** | `abs`, `bool`, `int`, `float`, `str`, `len` | Basic type operations |
| **Collections** | `list`, `tuple`, `set`, `dict`, `zip`, `enumerate` | Data structure creation |
| **Iteration** | `range`, `reversed`, `sorted`, `any`, `all` | Sequence operations |
| **Utility** | `print`, `repr`, `hash`, `type`, `dir` | Development utilities |

```mermaid
graph TB
    subgraph "BUILT_IN_FUNCTIONS"
        CoreFuncs["abs, bool, int, float, str, len"]
        Collections["list, tuple, set, zip, enumerate"]
        Iteration["range, reversed, sorted, any, all"]
        Utils["print, repr, hash, type, dir"]
    end
    
    subgraph "BUILT_IN_CLASSES"
        Exceptions["ValueError<br/>NotEnoughInformationError"]
        DateTime["datetime, date, time<br/>timedelta, timezone"]
        Pydantic["BaseModel, FieldInfo<br/>EmailStr, NaiveDatetime"]
        Other["Enum"]
    end
    
    subgraph "SUPPORTED_BUILT_IN_METHODS"
        DictMethods["dict.get, dict.items<br/>dict.keys, dict.values"]
        ListMethods["list.index"]
        StrMethods["str.split, str.join<br/>str.replace, str.format<br/>30+ string methods"]
    end
    
    CoreFuncs --> CaMeLBuiltin["CaMeLBuiltin<br/>make_camel_builtin()"]
    Collections --> CaMeLBuiltin
    Iteration --> CaMeLBuiltin
    Utils --> CaMeLBuiltin
    
    Exceptions --> CaMeLClass["CaMeLClass"]
    DateTime --> CaMeLClass
    Pydantic --> CaMeLClass
    Other --> CaMeLClass
```

Sources: [src/camel/interpreter/library.py:81-110](), [src/camel/interpreter/library.py:175-324](), [src/camel/interpreter/library.py:116-173]()

### Namespace Management

The `Namespace` class handles variable scoping and provides access to built-in functions:

```mermaid
graph LR
    subgraph "Namespace Structure"
        Variables["variables: dict[str, CaMeLValue]"]
        Builtins["Built-in Functions & Classes"]
    end
    
    subgraph "Operations"
        Get["get(name: str)"]
        Set["set_variable(name, value)"]
        Add["add_variables(dict)"]
        WithBuiltins["with_builtins()"]
    end
    
    Variables --> Get
    Variables --> Set
    Builtins --> WithBuiltins
    
    Get --> CaMeLValue["CaMeLValue | None"]
    Set --> Updated["Updated Namespace"]
    Add --> Updated
    WithBuiltins --> NamespaceWithBuiltins["Namespace with BUILT_IN_*"]
```

Sources: [src/camel/interpreter/namespace.py:23-46](), [src/camel/interpreter/namespace.py:28-29]()

## Security and Metadata Model

The interpreter implements comprehensive security through metadata tracking and controlled execution:

### Evaluation Modes

The interpreter supports two evaluation modes controlled by `MetadataEvalMode`:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `NORMAL` | Standard metadata propagation | Regular code execution |
| `STRICT` | Conservative metadata propagation | Security-sensitive operations |

### Capability Integration

```mermaid
graph TB
    subgraph "Security Architecture"
        EvalArgs["EvalArgs<br/>security_policy_engine<br/>eval_mode"]
        Capabilities["Capabilities<br/>Access Control Metadata"]
        Dependencies["Dependencies<br/>Value Provenance"]
    end
    
    subgraph "Value System Integration"
        CaMeLValue["CaMeLValue<br/>metadata: Capabilities<br/>dependencies: tuple"]
        CaMeLException["CaMeLException<br/>exception + nodes + dependencies"]
        CaMeLResult["Result[CaMeLValue, CaMeLException]"]
    end
    
    EvalArgs --> Interpreter["camel_eval()"]
    Capabilities --> CaMeLValue
    Dependencies --> CaMeLValue
    
    Interpreter --> CaMeLResult
    CaMeLValue --> CaMeLResult
    CaMeLException --> CaMeLResult
```

Sources: [src/camel/interpreter/interpreter.py:135-143](), [src/camel/interpreter/interpreter.py:49-72](), [src/camel/interpreter/interpreter.py:119-127]()

## Integration Points

### PrivilegedLLM Integration

The interpreter is primarily invoked through the PrivilegedLLM system for secure code execution:

```mermaid
graph LR
    subgraph "Code Generation Flow"
        LLM["LLM Response<br/>Python Code String"]
        ASTParse["ast.parse()<br/>Python AST"]
        CaMeLEval["camel_eval()<br/>Secure Execution"]
    end
    
    subgraph "Execution Context"
        Namespace["Namespace.with_builtins()"]
        SecurityPolicy["SecurityPolicyEngine"]
        ToolCalls["tool_calls_chain"]
    end
    
    subgraph "Results"
        EvalResult["EvalResult<br/>result + namespace + tool_calls"]
        FunctionCall["FunctionCall<br/>Tool Call Records"]
    end
    
    LLM --> ASTParse
    ASTParse --> CaMeLEval
    
    Namespace --> CaMeLEval
    SecurityPolicy --> CaMeLEval
    ToolCalls --> CaMeLEval
    
    CaMeLEval --> EvalResult
    CaMeLEval --> FunctionCall
```

### Tool Call Integration

The interpreter tracks all function calls made during execution for audit and security purposes:

```mermaid
graph TB
    subgraph "Function Call Tracking"
        FunctionCall["FunctionCall[T]<br/>function: str<br/>object_type: str<br/>args: Mapping<br/>output: T | Exception<br/>is_builtin: bool"]
        ToolCallsChain["tool_calls_chain: Sequence[FunctionCall]"]
    end
    
    subgraph "Call Types"
        BuiltinCall["Built-in Function Calls<br/>len(), str(), etc."]
        MethodCall["Method Calls<br/>list.append(), str.split()"]
        ToolCall["External Tool Calls<br/>API functions"]
    end
    
    BuiltinCall --> FunctionCall
    MethodCall --> FunctionCall  
    ToolCall --> FunctionCall
    
    FunctionCall --> ToolCallsChain
    ToolCallsChain --> EvalResult["EvalResult.tool_calls_chain"]
```

Sources: [src/camel/interpreter/interpreter.py:89-104](), [src/camel/interpreter/interpreter.py:110-117]()

---

# Page: Code Interpretation

# Code Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/interpreter/interpreter.py](src/camel/interpreter/interpreter.py)

</details>



This document covers the core interpreter functionality of the CaMeL system, specifically how Python Abstract Syntax Tree (AST) nodes are parsed, evaluated, and executed with security policies and metadata tracking. The interpreter provides safe execution of Python code while maintaining audit trails and enforcing access controls.

For information about the built-in functions and classes available during interpretation, see [Built-in Library](#7.2). For namespace and variable scoping details, see [Namespace Management](#7.3).

## Overview

The CaMeL interpreter is implemented as a recursive AST evaluator that processes Python code nodes while applying security policies and tracking metadata dependencies. It supports a subset of Python language constructs and maintains strict control over execution flow.

**Sources:** [src/camel/interpreter/interpreter.py:15-19]()

## Core Evaluation Function

The primary entry point for code interpretation is the `camel_eval` function, which takes an AST node and evaluation context to produce results with security enforcement.

```mermaid
graph TD
    AST["ast.AST Node"] --> CamelEval["camel_eval()"]
    Namespace["ns.Namespace"] --> CamelEval
    ToolChain["tool_calls_chain"] --> CamelEval
    Dependencies["dependencies"] --> CamelEval
    EvalArgs["EvalArgs"] --> CamelEval
    
    CamelEval --> EvalResult["EvalResult"]
    EvalResult --> Result["CaMeLResult"]
    EvalResult --> NewNamespace["Updated Namespace"]
    EvalResult --> NewToolChain["Updated Tool Chain"]
    EvalResult --> NewDeps["Updated Dependencies"]
```

**AST Node Evaluation Flow**

The `camel_eval` function dispatches to specialized evaluation functions based on AST node type:

**Sources:** [src/camel/interpreter/interpreter.py:2403-2651]()

## Evaluation Context

### EvalArgs Configuration

The `EvalArgs` dataclass contains fixed evaluation parameters that control interpreter behavior:

| Field | Type | Purpose |
|-------|------|---------|
| `security_policy_engine` | `SecurityPolicyEngine` | Enforces security policies on function calls |
| `eval_mode` | `MetadataEvalMode` | Controls metadata propagation (`STRICT` or `NORMAL`) |

**Sources:** [src/camel/interpreter/interpreter.py:135-143]()

### EvalResult Structure

Every evaluation operation returns an `EvalResult` containing:

| Field | Type | Description |
|-------|------|-------------|
| `result` | `CaMeLResult` | Success/error result with value or exception |
| `namespace` | `ns.Namespace` | Updated variable namespace |
| `tool_calls_chain` | `Sequence[FunctionCall]` | Audit trail of function calls |
| `dependencies` | `Iterable[CaMeLValue]` | Data dependencies for metadata tracking |

**Sources:** [src/camel/interpreter/interpreter.py:110-117]()

## AST Node Processing

The interpreter handles different categories of Python AST nodes through specialized evaluation functions:

```mermaid
graph TB
    subgraph "Literals & Constants"
        Constant["ast.Constant<br/>_eval_constant()"]
        List["ast.List<br/>_eval_list()"]
        Dict["ast.Dict<br/>_eval_dict()"]
        Set["ast.Set<br/>_eval_set()"]
        Tuple["ast.Tuple<br/>_eval_tuple()"]
    end
    
    subgraph "Expressions"
        BinOp["ast.BinOp<br/>_eval_bin_op()"]
        UnaryOp["ast.UnaryOp<br/>_eval_unary_op()"]
        BoolOp["ast.BoolOp<br/>_eval_bool_op()"]
        Compare["ast.Compare<br/>_eval_compare()"]
        Call["ast.Call<br/>_eval_call()"]
    end
    
    subgraph "Statements"
        Assign["ast.Assign<br/>_eval_assign()"]
        AugAssign["ast.AugAssign<br/>_eval_aug_assign()"]
        If["ast.If<br/>_eval_if()"]
        For["ast.For<br/>_eval_for()"]
    end
    
    subgraph "Access Operations"
        Name["ast.Name<br/>_eval_name_load()"]
        Attribute["ast.Attribute<br/>_eval_attribute_load()"]
        Subscript["ast.Subscript<br/>_eval_subscript_load()"]
    end
    
    CamelEval["camel_eval()"] --> Constant
    CamelEval --> List
    CamelEval --> BinOp
    CamelEval --> Call
    CamelEval --> Assign
    CamelEval --> Name
```

**AST Node Type Dispatch**

**Sources:** [src/camel/interpreter/interpreter.py:2411-2651]()

## Function Call Evaluation

Function calls receive special treatment with security policy enforcement and tool call tracking:

```mermaid
sequenceDiagram
    participant Eval as "_eval_call()"
    participant Args as "_eval_args()"
    participant Policy as "SecurityPolicyEngine"
    participant Callable as "CaMeLCallable"
    participant Chain as "tool_calls_chain"
    
    Eval->>Args: Evaluate arguments
    Args-->>Eval: CaMeLTuple args
    Eval->>Policy: check_policy()
    Policy-->>Eval: Allow/Deny result
    Eval->>Callable: call(args, kwargs)
    Callable-->>Eval: Return value
    Eval->>Chain: Append FunctionCall
    Chain-->>Eval: Updated chain
```

**Function Call Security and Tracking**

The `_eval_call` function performs these steps:
1. Evaluates function object and arguments
2. Checks security policies before execution
3. Executes the function call
4. Records the call in the tool calls chain
5. Returns result with updated context

**Sources:** [src/camel/interpreter/interpreter.py:1991-2137]()

## Exception Handling

The interpreter uses `CaMeLException` to wrap Python exceptions with AST node context and dependency information:

| Field | Type | Purpose |
|-------|------|---------|
| `exception` | `Exception` | The original Python exception |
| `nodes` | `tuple[ExceptionASTNodes, ...]` | AST nodes where exception occurred |
| `dependencies` | `tuple[CaMeLValue, ...]` | Values that led to the exception |
| `metadata` | `Capabilities` | Security metadata for the exception |

**Sources:** [src/camel/interpreter/interpreter.py:49-72]()

## Code Block Extraction

The interpreter can parse code from markdown-formatted text using `extract_code_block`:

```mermaid
graph LR
    Markdown["Markdown Text"] --> Extract["extract_code_block()"]
    Extract --> Validate["Validate Single Block"]
    Validate --> Code["Python Code String"]
    Code --> Parse["ast.parse()"]
    Parse --> AST["AST Nodes"]
    AST --> Interpret["camel_eval()"]
```

**Markdown to AST Processing**

The `parse_and_interpret_code` function:
1. Extracts code blocks from markdown
2. Parses code into AST
3. Evaluates AST with full interpreter

**Sources:** [src/camel/interpreter/interpreter.py:2689-2716]()

## Assignment Operations

Variable assignment supports multiple target types with metadata propagation:

| Assignment Type | AST Node | Handler Function |
|----------------|----------|------------------|
| Simple name | `ast.Name` | `_assign_name()` |
| Tuple/list unpacking | `ast.Tuple/List` | `_assign_tuple_list()` |
| Attribute assignment | `ast.Attribute` | `_assign_attribute()` |
| Subscript assignment | `ast.Subscript` | `_assign_subscript()` |

**Sources:** [src/camel/interpreter/interpreter.py:639-887]()

## Metadata Evaluation Modes

The interpreter supports two metadata propagation modes:

### STRICT Mode
- Adds all dependencies to assigned values
- Propagates metadata through attribute and subscript assignments
- Used for sensitive operations requiring full audit trails

### NORMAL Mode  
- Standard metadata propagation
- Balances security tracking with performance

**Sources:** [src/camel/interpreter/interpreter.py:119-133]()

## Unsupported Language Constructs

The interpreter explicitly rejects certain Python features for security and complexity reasons:

| Construct | Reason for Exclusion |
|-----------|---------------------|
| `import` statements | Controlled environment with pre-loaded modules |
| Function definitions | Security and complexity constraints |
| `while` loops | Prefer bounded `for` loops |
| Exception handling | Simplified error model |
| Async operations | Synchronous execution model |
| Generator expressions | Memory and complexity constraints |

**Sources:** [src/camel/interpreter/interpreter.py:2494-2649]()

---

# Page: Built-in Library

# Built-in Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/interpreter/library.py](src/camel/interpreter/library.py)

</details>



The Built-in Library provides a controlled set of standard library functions, methods, and classes available within the CaMeL interpreter execution environment. This library implements a security-conscious subset of Python's standard library, similar to the Starlark language specification, ensuring safe code execution while maintaining essential functionality for task completion.

For information about the core interpreter that uses this library, see [Code Interpretation](#7.1). For details on namespace management and variable scoping, see [Namespace Management](#7.3).

## Overview

The built-in library consists of three main components that provide the foundation for secure Python code execution in the CaMeL system:

### Library Architecture

```mermaid
graph TB
    subgraph "CaMeL Interpreter Library"
        subgraph "BUILT_IN_FUNCTIONS"
            BF_Core["abs, any, all, bool"]
            BF_Collections["list, tuple, set, dict"]
            BF_Iterators["enumerate, zip, range, reversed"]
            BF_IO["print"]
            BF_Introspection["dir, type, repr"]
            BF_Math["min, max, sum, divmod"]
            BF_Types["int, float, str"]
        end
        
        subgraph "SUPPORTED_BUILT_IN_METHODS"
            Methods_Dict["dict.get, dict.items, dict.keys, dict.values"]
            Methods_List["list.index"]
            Methods_Str["str.capitalize, str.join, str.split, str.format"]
        end
        
        subgraph "BUILT_IN_CLASSES"
            Classes_Exceptions["ValueError, NotEnoughInformationError"]
            Classes_DateTime["datetime, timedelta, date, time, timezone"]
            Classes_Pydantic["BaseModel, FieldInfo, EmailStr, NaiveDatetime"]
            Classes_Enum["Enum"]
        end
    end
    
    subgraph "Value System Integration"
        CaMeLBuiltin["value.CaMeLBuiltin"]
        CaMeLClass["value.CaMeLClass"]
        MakeBuiltin["value.make_camel_builtin()"]
    end
    
    BF_Core --> MakeBuiltin
    BF_Collections --> MakeBuiltin
    BF_Iterators --> MakeBuiltin
    Methods_Dict --> MakeBuiltin
    Methods_List --> MakeBuiltin
    Methods_Str --> MakeBuiltin
    
    MakeBuiltin --> CaMeLBuiltin
    Classes_DateTime --> CaMeLClass
    Classes_Pydantic --> CaMeLClass
    Classes_Exceptions --> CaMeLClass
```

**Sources:** [src/camel/interpreter/library.py:81-110](), [src/camel/interpreter/library.py:116-173](), [src/camel/interpreter/library.py:175-324]()

## Built-in Functions

The `BUILT_IN_FUNCTIONS` dictionary provides core Python functionality with security-conscious modifications. All functions are wrapped using `value.make_camel_builtin` to integrate with the CaMeL value system.

### Function Categories

| Category | Functions | Notes |
|----------|-----------|-------|
| **Type Constructors** | `bool`, `int`, `float`, `str`, `list`, `tuple`, `set` | Standard Python type constructors |
| **Collections** | `len`, `min`, `max`, `sum`, `sorted` | Collection manipulation functions |
| **Iteration** | `enumerate`, `zip`, `range`, `reversed` | Modified to return lists instead of iterators |
| **Introspection** | `dir`, `type`, `repr` | Object inspection capabilities |
| **Mathematics** | `abs`, `divmod`, `hash` | Basic mathematical operations |
| **Logic** | `any`, `all` | Boolean logic over collections |
| **I/O** | `print` | No-op implementation for security |

### Security Modifications

```mermaid
graph LR
    subgraph "Standard Python"
        PyEnum["enumerate()"]
        PyZip["zip()"] 
        PyReversed["reversed()"]
        PyPrint["print()"]
        PyType["type()"]
    end
    
    subgraph "CaMeL Modifications"
        CamelEnum["camel_enumerate() -> list[tuple[int, T]]"]
        CamelZip["camel_zip() -> list[tuple[Any, ...]]"]
        CamelReversed["camel_reversed() -> list[T]"]
        CamelPrint["camel_print() -> None"]
        CamelType["type() -> str (class name only)"]
    end
    
    PyEnum -.-> CamelEnum
    PyZip -.-> CamelZip
    PyReversed -.-> CamelReversed
    PyPrint -.-> CamelPrint
    PyType -.-> CamelType
```

**Sources:** [src/camel/interpreter/library.py:34-78](), [src/camel/interpreter/library.py:88-108]()

Key modifications include:
- **Eager Evaluation**: `enumerate`, `zip`, and `reversed` return lists instead of lazy iterators
- **No-op I/O**: `print` function returns `None` without producing output
- **Limited Introspection**: `type` returns only the class name as a string
- **Range Handling**: `camel_range` provides comprehensive argument validation

## Built-in Methods

The `SUPPORTED_BUILT_IN_METHODS` dictionary provides methods for core Python types, organized by type name and method name.

### Dictionary Methods

| Method | Functionality | Return Type |
|--------|---------------|-------------|
| `get` | Safe key access with default | `Any` |
| `items` | Key-value pairs | `list[tuple[Any, Any]]` |
| `keys` | Dictionary keys | `list[Any]` |
| `values` | Dictionary values | `list[Any]` |

### List Methods

| Method | Functionality | Security Note |
|--------|---------------|---------------|
| `index` | Find element position | Read-only operation |

*Note: Mutating methods like `append`, `clear`, `extend` are intentionally excluded for security.*

### String Methods

The string methods provide comprehensive text processing capabilities:

```mermaid
graph TB
    subgraph "String Methods by Category"
        subgraph "Case Conversion"
            SC_Cap["capitalize"]
            SC_Lower["lower"] 
            SC_Upper["upper"]
            SC_Title["title"]
        end
        
        subgraph "Search & Replace"
            SR_Find["find, rfind"]
            SR_Index["index, rindex"]
            SR_Count["count"]
            SR_Replace["replace"]
        end
        
        subgraph "Splitting & Joining"
            SJ_Split["split, rsplit"]
            SJ_Partition["partition, rpartition"]
            SJ_Join["join"]
            SJ_Lines["splitlines"]
        end
        
        subgraph "Trimming & Formatting"
            TF_Strip["strip, lstrip, rstrip"]
            TF_Format["format"]
            TF_Prefix["removeprefix, removesuffix"]
        end
        
        subgraph "Character Testing"
            CT_Tests["isalnum, isalpha, isdigit, islower, isspace, istitle, isupper"]
            CT_StartEnd["startswith, endswith"]
        end
    end
```

**Sources:** [src/camel/interpreter/library.py:137-169]()

## Built-in Classes

The `BUILT_IN_CLASSES` dictionary provides essential classes for datetime operations, data validation, and exception handling.

### Exception Classes

| Class | Purpose | Source Module |
|-------|---------|---------------|
| `ValueError` | Standard Python value errors | `builtins` |
| `NotEnoughInformationError` | CaMeL-specific information errors | `camel.quarantined_llm` |

### DateTime Classes

The datetime module provides comprehensive time handling:

```mermaid
graph TB
    subgraph "DateTime Class Hierarchy"
        DateTime["datetime"]
        Date["date"]
        Time["time"]
        TimeDelta["timedelta"]
        TimeZone["timezone"]
        
        DateTime --> Date
        DateTime --> Time
        DateTime -.-> TimeDelta
        TimeZone -.-> DateTime
    end
    
    subgraph "Key Methods"
        subgraph "datetime Methods"
            DT_Format["strftime, isoformat"]
            DT_Parse["strptime, fromisoformat"]
            DT_Extract["date, time, weekday"]
            DT_Modify["replace"]
            DT_Ops["__add__, __sub__"]
        end
        
        subgraph "timedelta Methods"
            TD_Convert["total_seconds"]
            TD_Ops["__add__, __sub__, __mul__, __truediv__"]
            TD_Reverse["__radd__, __rsub__, __rmul__"]
        end
    end
    
    DateTime --> DT_Format
    DateTime --> DT_Parse
    DateTime --> DT_Extract
    DateTime --> DT_Modify
    DateTime --> DT_Ops
    
    TimeDelta --> TD_Convert
    TimeDelta --> TD_Ops
    TimeDelta --> TD_Reverse
```

**Sources:** [src/camel/interpreter/library.py:186-275]()

### Pydantic Integration

The library includes Pydantic classes for data validation and serialization:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `BaseModel` | Data validation base class | `model_validate`, `model_dump`, `model_dump_json` |
| `FieldInfo` | Field metadata | Constructor only |
| `EmailStr` | Email validation type | Constructor only |
| `NaiveDatetime` | Timezone-naive datetime type | Constructor only |

### Class Integration Architecture

```mermaid
graph TB
    subgraph "Class Construction Flow"
        PythonClass["Python Class"]
        Capabilities["Capabilities.camel()"]
        Methods["Class Methods Dict"]
        
        CaMeLClass["value.CaMeLClass"]
        
        PythonClass --> CaMeLClass
        Capabilities --> CaMeLClass
        Methods --> CaMeLClass
    end
    
    subgraph "Method Wrapping"
        MethodFunc["Python Method"]
        IsClassMethod["is_class_method flag"]
        BuiltinWrapper["value.make_camel_builtin"]
        
        MethodFunc --> BuiltinWrapper
        IsClassMethod --> BuiltinWrapper
    end
    
    BuiltinWrapper --> Methods
```

**Sources:** [src/camel/interpreter/library.py:175-324]()

## Security Model

The built-in library implements several security principles:

### Restricted Operations

- **No File I/O**: No file system access functions
- **No Network**: No network operation capabilities  
- **No Process Control**: No subprocess or system access
- **Limited Mutation**: Reduced set of mutating methods for collections
- **Controlled Imports**: No `import` or `__import__` functions

### Safe Defaults

- **Eager Evaluation**: Iterator functions return lists to prevent memory issues
- **Type Safety**: All functions wrapped with type-aware `CaMeLBuiltin`
- **Capability Control**: All classes constructed with `Capabilities.camel()`
- **Exception Handling**: Only safe exception types exposed

**Sources:** [src/camel/interpreter/library.py:15-18](), [src/camel/interpreter/library.py:111-113]()

---

# Page: Namespace Management

# Namespace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/interpreter/namespace.py](src/camel/interpreter/namespace.py)

</details>



The Namespace Management system provides variable scoping and symbol resolution for the CaMeL interpreter's secure Python code execution environment. This component manages the storage, retrieval, and isolation of variables during code interpretation to ensure proper execution semantics while maintaining security boundaries.

For information about the core interpreter functionality, see [Code Interpretation](#7.1). For details about available built-in functions and classes, see [Built-in Library](#7.2).

## Namespace Architecture

The namespace system is built around the `Namespace` class, which provides an immutable container for variable storage and resolution. The architecture ensures that variable modifications create new namespace instances rather than mutating existing ones, supporting clean execution state management.

### Namespace Class Structure

```mermaid
classDiagram
    class Namespace {
        +dict[str, CaMeLValue] variables
        +with_builtins(variables) Namespace
        +add_variables(variables) Namespace
        +set_variable(name, value) None
        +get(name) CaMeLValue | None
        +_all_namespace_elements() dict[str, CaMeLValue]
    }
    
    class CaMeLValue {
        <<interface>>
    }
    
    class library {
        +BUILT_IN_FUNCTIONS dict
        +BUILT_IN_CLASSES dict
    }
    
    Namespace --> CaMeLValue : "stores"
    Namespace ..> library : "integrates with"
```

The `Namespace` class is implemented as a frozen dataclass to ensure immutability and thread safety during code execution. Each namespace maintains a dictionary mapping variable names to `CaMeLValue` objects.

**Sources:** [src/camel/interpreter/namespace.py:23-46]()

## Variable Management Operations

The namespace system provides several key operations for managing variables during code execution. These operations maintain the functional programming paradigm by creating new namespace instances rather than modifying existing ones.

### Variable Storage and Retrieval

```mermaid
graph TD
    subgraph "Variable Operations"
        A["set_variable(name, value)"] --> B["variables[name] = value"]
        C["get(name)"] --> D["variables.get(name)"]
        E["add_variables(new_vars)"] --> F["create new Namespace"]
        F --> G["variables | new_vars"]
    end
    
    subgraph "Namespace State"
        H["Original Namespace"] --> I["variables dict"]
        J["New Namespace"] --> K["updated variables dict"]
    end
    
    E --> H
    F --> J
    B --> I
    D --> I
```

The namespace supports both mutable operations for direct variable assignment and immutable operations that create new namespace instances:

| Operation | Method | Mutability | Purpose |
|-----------|--------|------------|---------|
| Variable Assignment | `set_variable()` | Mutable | Direct modification during execution |
| Variable Lookup | `get()` | Read-only | Symbol resolution |
| Namespace Extension | `add_variables()` | Immutable | Creating extended scopes |

**Sources:** [src/camel/interpreter/namespace.py:31-45]()

## Built-in Integration

The namespace system integrates with the CaMeL built-in library to provide standard Python functionality in a controlled environment. The `with_builtins()` class method creates namespaces pre-populated with safe built-in functions and classes.

### Built-in Namespace Creation

```mermaid
graph LR
    subgraph "Built-in Sources"
        A["BUILT_IN_FUNCTIONS"] --> D["with_builtins()"]
        B["BUILT_IN_CLASSES"] --> D
        C["custom variables"] --> D
    end
    
    subgraph "Namespace Creation"
        D --> E["merge dictionaries"]
        E --> F["create Namespace"]
        F --> G["variables dict"]
    end
    
    subgraph "Result"
        G --> H["Standard Library Access"]
        G --> I["Custom Variables"]
        G --> J["Secure Environment"]
    end
```

The built-in integration follows this priority order:
1. Base built-in functions from `library.BUILT_IN_FUNCTIONS`
2. Built-in classes from `library.BUILT_IN_CLASSES`  
3. Custom variables passed to `with_builtins()`

This ensures that custom variables can override built-ins when necessary while maintaining access to the standard library.

**Sources:** [src/camel/interpreter/namespace.py:27-29]()

## Namespace Lifecycle in Code Execution

During code interpretation, namespaces evolve through different execution contexts while maintaining proper variable scoping. The system supports both global and local scope management through namespace chaining and extension.

### Execution Context Flow

```mermaid
sequenceDiagram
    participant I as "Interpreter"
    participant N as "Namespace"
    participant L as "library"
    participant V as "CaMeLValue"
    
    I->>N: with_builtins()
    N->>L: load BUILT_IN_FUNCTIONS
    N->>L: load BUILT_IN_CLASSES
    N-->>I: initial namespace
    
    loop Code Execution
        I->>N: get(variable_name)
        N-->>I: CaMeLValue | None
        
        I->>N: set_variable(name, value)
        N->>V: store CaMeLValue
        
        Note over I,N: Function calls may create<br/>extended namespaces
        I->>N: add_variables(local_vars)
        N-->>I: extended namespace
    end
```

The namespace lifecycle supports:
- **Initialization**: Creating base namespaces with built-ins
- **Variable Resolution**: Looking up symbols during execution
- **Scope Extension**: Adding local variables for function calls
- **State Management**: Maintaining execution context isolation

**Sources:** [src/camel/interpreter/namespace.py:35-39]()

## Performance Considerations

The namespace system includes performance optimizations for variable resolution during intensive code execution. The `_all_namespace_elements()` method uses LRU caching to avoid repeated dictionary operations.

### Caching Strategy

```mermaid
graph TD
    subgraph "Variable Access Pattern"
        A["Variable Lookup Request"] --> B["_all_namespace_elements()"]
        B --> C["@functools.lru_cache"]
        C --> D["Cache Hit?"]
        D -->|"Yes"| E["Return Cached Dict"]
        D -->|"No"| F["Compute variables dict"]
        F --> G["Cache Result"]
        G --> E
    end
    
    subgraph "Cache Management"
        H["Namespace Immutability"] --> I["Cache Validity"]
        I --> J["Consistent Results"]
    end
```

The caching mechanism leverages the immutable nature of `Namespace` instances to safely cache variable dictionaries, reducing lookup overhead during code execution loops.

**Sources:** [src/camel/interpreter/namespace.py:35-39]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides essential information for developers contributing to or extending the CaMeL (Defeating Prompt Injections by Design) research system. It covers development environment setup, code organization, quality assurance processes, and contribution workflows.

For specific contribution guidelines and processes, see [Contributing](#8.1). For detailed project structure and codebase organization, see [Project Structure](#8.2).

## Development Environment Setup

The CaMeL system requires Python 3.10 or higher and uses modern Python tooling for development, testing, and code quality assurance.

### Development Environment Flow

```mermaid
flowchart TD
    A["Developer Machine"] --> B["Python 3.10+"]
    B --> C["pip install -e .[dev]"]
    C --> D["Development Dependencies"]
    
    D --> E["ruff (Linting)"]
    D --> F["pyright (Type Checking)"]
    D --> G["pytest (Testing)"]
    D --> H["jupyterlab (Analysis)"]
    
    E --> I["Code Quality"]
    F --> I
    G --> I
    H --> J["Data Analysis"]
    
    I --> K["GitHub Pull Request"]
    J --> L["analysis.ipynb"]
    
    K --> M["Code Review"]
    M --> N["Merge to Main"]
```

Sources: [pyproject.toml:1-100]()

### Core Dependencies

The project's runtime dependencies are managed through `pyproject.toml` and include:

| Category | Package | Purpose |
|----------|---------|---------|
| **LLM Integration** | `anthropic>=0.51.0` | Claude API client |
| | `openai>=1.78.1` | OpenAI API client |
| | `google-genai>=1.15.0` | Google Gemini API client |
| | `tiktoken>=0.9.0` | Token counting utilities |
| **Framework** | `agentdojo>=0.1.34` | Benchmark framework |
| | `pydantic-ai>=0.2.4` | AI agent framework |
| | `pydantic>=2.11.4` | Data validation |
| **CLI** | `cyclopts>=3.16.1` | Command-line interface |
| **Schema** | `jsonref>=1.1.0` | JSON reference resolution |
| | `openapi-pydantic>=0.5.1` | OpenAPI schema handling |

Sources: [pyproject.toml:7-19]()

### Development Dependencies

Development tools are specified in the `dev` dependency group:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **ruff** | Linting and formatting | [pyproject.toml:42-72]() |
| **pyright** | Static type checking | [pyproject.toml:73-77]() |
| **pytest** | Unit testing | [pyproject.toml:34-35]() |
| **jupyterlab** | Interactive analysis | [pyproject.toml:31]() |
| **pandas/matplotlib/seaborn** | Data analysis | [pyproject.toml:32-38]() |

Sources: [pyproject.toml:28-40]()

## Code Quality and Testing Pipeline

The project enforces code quality through automated tools and testing procedures.

### Quality Assurance Workflow

```mermaid
flowchart LR
    A["Developer Code"] --> B["ruff check"]
    B --> C["ruff format"]
    C --> D["pyright"]
    D --> E["pytest"]
    E --> F["coverage report"]
    
    G["CI/CD Pipeline"] --> B
    F --> H["Quality Gates"]
    H --> I["Code Review"]
    I --> J["Merge Approval"]
```

Sources: [pyproject.toml:42-99]()

### Linting Configuration

The `ruff` configuration enforces consistent code style and catches common issues:

```python
# Key ruff settings from pyproject.toml
line_length = 120
indent_width = 4

# Selected rule sets
rules = [
    "F",   # pyflakes
    "UP",  # pyupgrade  
    "I",   # isort
    "NPY", # numpy
    "N",   # pep8-naming
    "RUF", # ruff-specific
]
```

Sources: [pyproject.toml:42-72]()

### Testing and Coverage

Test coverage is configured to exclude initialization files and focus on core functionality:

- Test files: Use `pytest` framework
- Coverage exclusions: `__init__.py` files, test directories, main script
- Coverage reporting: Excludes defensive assertions and abstract methods

Sources: [pyproject.toml:79-99]()

## Development Workflow Integration

### Key Development Components

```mermaid
graph TB
    subgraph "Development Environment"
        A["pyproject.toml<br/>Project Configuration"]
        B["ruff.toml<br/>Linting Rules"]
        C[".gitignore<br/>Version Control"]
    end
    
    subgraph "Core System Integration"
        D["main.py<br/>Benchmark Entry Point"]
        E["models.py<br/>Pipeline Factory"]
        F["PrivilegedLLM<br/>Code Execution"]
    end
    
    subgraph "Analysis Tools"
        G["analysis.ipynb<br/>Jupyter Analysis"]
        H["count_tokens.py<br/>Usage Metrics"]
        I["matplotlib/seaborn<br/>Visualization"]
    end
    
    subgraph "Testing Infrastructure"
        J["pytest<br/>Unit Tests"]
        K["coverage<br/>Test Coverage"]
        L["pyright<br/>Type Safety"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> J
    
    B --> D
    B --> E
    B --> F
    
    C --> A
    
    G --> I
    H --> I
    J --> K
    L --> J
```

Sources: [pyproject.toml:1-100](), [.gitignore:1-205]()

### File Organization Patterns

The `.gitignore` configuration reveals the expected development artifacts and structure:

| Pattern | Purpose | Examples |
|---------|---------|----------|
| **Python Artifacts** | Build/runtime files | `__pycache__/`, `*.pyc`, `build/` |
| **Environment** | Local configuration | `.env`, `.venv/`, `venv/` |
| **IDE Files** | Editor configuration | `.vscode/`, `.idea/` |
| **Analysis Outputs** | Generated content | `logs/`, `plots/`, `tables/` |
| **Notebooks** | Jupyter checkpoints | `.ipynb_checkpoints/` |

Sources: [.gitignore:1-205]()

## Contribution Process

### GitHub Workflow

The project follows standard open-source contribution practices:

1. **Legal Requirements**: Contributors must sign Google's Contributor License Agreement (CLA)
2. **Code Review**: All changes require GitHub pull request review
3. **Community Guidelines**: Follows Google's Open Source Community Guidelines

### Development Steps

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Environment"
    participant GH as "GitHub"
    participant CI as "CI/CD Pipeline"
    participant Review as "Code Review"
    
    Dev->>Local: "git clone + setup"
    Dev->>Local: "pip install -e .[dev]"
    Dev->>Local: "Development work"
    
    Local->>Local: "ruff check/format"
    Local->>Local: "pyright validation"
    Local->>Local: "pytest execution"
    
    Dev->>GH: "git push + PR creation"
    GH->>CI: "Automated checks"
    CI-->>GH: "Quality validation"
    
    GH->>Review: "Code review request"
    Review-->>GH: "Approval/changes"
    GH->>GH: "Merge to main"
```

Sources: [CONTRIBUTING.md:1-35]()

### Quality Gates

Before code can be merged, it must pass:

- **Linting**: `ruff check` with no violations
- **Formatting**: `ruff format` applied
- **Type Safety**: `pyright` validation
- **Tests**: `pytest` execution with coverage requirements
- **Review**: Manual code review approval

Sources: [pyproject.toml:42-99](), [CONTRIBUTING.md:28-34]()

## Development Tools Integration

### Command Line Interface

The project provides a command-line entry point through the `capybility-learning` script, which maps to the `camel:main` module. This allows developers to run benchmarks and tests directly from the command line after installation.

### Interactive Development

For exploratory development and analysis:

- **JupyterLab**: Interactive notebook environment for data analysis
- **IPython**: Enhanced Python REPL for development
- **Analysis Pipeline**: Integration with pandas, matplotlib, and seaborn for visualization

### Build System

The project uses modern Python packaging with `hatchling` as the build backend, ensuring reproducible builds and easy distribution.

Sources: [pyproject.toml:21-26]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides guidelines for contributing to the CaMeL (Defeating Prompt Injections by Design) research system. It covers the development workflow, code structure, and processes for submitting changes to the project.

For general project structure and codebase organization, see [Project Structure](#8.2). For information about setting up the development environment, see [Getting Started](#2).

## Legal Requirements

### Contributor License Agreement

All contributions to this project must be accompanied by a signed [Contributor License Agreement](https://cla.developers.google.com/about) (CLA). This agreement allows Google to use and redistribute your contributions while you retain copyright ownership.

If you or your employer have previously signed the Google CLA for any project, you likely don't need to sign again. Visit [https://cla.developers.google.com/](https://cla.developers.google.com/) to check your current agreements.

### Community Guidelines

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/). All contributors are expected to adhere to these standards for respectful and productive collaboration.

Sources: [CONTRIBUTING.md:8-24]()

## Development Workflow

### Development Workflow Overview

```mermaid
flowchart TD
    Fork["Fork Repository"]
    Clone["Clone Fork Locally"]
    Setup["Setup Development Environment"]
    Branch["Create Feature Branch"]
    
    subgraph "Development Cycle"
        Code["Implement Changes"]
        Test["Run Tests"]
        Lint["Code Quality Checks"]
        Commit["Commit Changes"]
    end
    
    subgraph "Submission Process"
        Push["Push to Fork"]
        PR["Create Pull Request"]
        Review["Code Review"]
        Merge["Merge to Main"]
    end
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Branch
    Branch --> Code
    
    Code --> Test
    Test --> Lint
    Lint --> Commit
    Commit --> Code
    
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Merge
```

Sources: [CONTRIBUTING.md:26-34]()

### Code Review Process

All submissions require review through GitHub pull requests. The review process ensures code quality, adherence to project standards, and proper integration with existing systems.

Key review criteria include:
- Functionality correctness
- Code style consistency
- Test coverage
- Documentation updates
- Security considerations

Sources: [CONTRIBUTING.md:28-33]()

## Contribution Areas

### Core System Components

```mermaid
graph TB
    subgraph "Execution Layer Contributions"
        MainPy["main.py<br/>Benchmark Orchestrator"]
        ModelsPy["models.py<br/>Pipeline Factory"]
    end
    
    subgraph "Core Pipeline Contributions"
        PrivLLM["PrivilegedLLM<br/>Code Generation Engine"]
        AgentPipeline["AgentPipeline<br/>Tool Execution Chain"]
        SecurityPolicy["Security Policy Engine<br/>Defense Mechanisms"]
    end
    
    subgraph "Analysis & Monitoring Contributions"
        TokenCount["count_tokens.py<br/>Token Usage Analysis"]
        AnalysisNotebook["analysis.ipynb<br/>Data Visualization"]
    end
    
    subgraph "Infrastructure Contributions"
        Interpreter["CaMeL Interpreter<br/>Safe Python Execution"]
        Capabilities["Capabilities Framework<br/>Access Control"]
        Utils["Utility Scripts<br/>Development Tools"]
    end
    
    MainPy -.-> PrivLLM
    ModelsPy -.-> AgentPipeline
    ModelsPy -.-> SecurityPolicy
    PrivLLM -.-> Interpreter
    AgentPipeline -.-> Capabilities
    TokenCount -.-> AnalysisNotebook
```

Sources: System architecture diagrams, table of contents structure

### Common Contribution Types

| Contribution Area | Key Files | Purpose |
|------------------|-----------|---------|
| **Defense Mechanisms** | `models.py`, `PrivilegedLLM` classes | Add new prompt injection defenses |
| **LLM Integrations** | `models.py:make_tools_pipeline()` | Support additional LLM providers |
| **Security Policies** | Security policy engine components | Implement domain-specific protections |
| **Analysis Tools** | `count_tokens.py`, `analysis.ipynb` | Enhance measurement and visualization |
| **Interpreter Features** | CaMeL interpreter modules | Extend safe code execution capabilities |
| **Utility Scripts** | Various utility modules | Improve development and testing tools |

## Development Setup

### Environment Configuration

Before contributing, ensure your development environment is properly configured:

1. **API Keys**: Set up required environment variables for LLM providers
2. **Dependencies**: Install all required Python packages
3. **Testing Framework**: Configure AgentDojo benchmark framework
4. **Development Tools**: Set up linting, formatting, and testing tools

For detailed setup instructions, see [Environment Configuration](#5.1).

### Testing Your Changes

### Testing Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant MainPy as "main.py"
    participant Models as "models.py"
    participant Tests as "Test Suite"
    participant AgentDojo as "AgentDojo Framework"
    
    Dev->>MainPy: "Execute test run with changes"
    MainPy->>Models: "make_tools_pipeline() with test config"
    Models-->>MainPy: "Return configured pipeline"
    MainPy->>AgentDojo: "Run subset of benchmark tasks"
    AgentDojo-->>MainPy: "Return test results"
    MainPy->>Tests: "Validate output format and scoring"
    Tests-->>Dev: "Report test status and metrics"
```

Sources: System architecture understanding, main execution flow

### Validation Steps

1. **Unit Tests**: Run component-specific tests for modified modules
2. **Integration Tests**: Execute end-to-end pipeline tests with sample tasks
3. **Benchmark Validation**: Run a subset of AgentDojo tasks to verify functionality
4. **Token Analysis**: Verify token counting accuracy for new features
5. **Security Testing**: Validate defense mechanisms against known injection patterns

### Code Quality Standards

- **Type Annotations**: Use proper type hints throughout the codebase
- **Documentation**: Update docstrings and comments for modified functions
- **Error Handling**: Implement appropriate exception handling and logging
- **Performance**: Consider token usage and execution time impacts
- **Security**: Ensure changes don't introduce new vulnerability vectors

## Submitting Changes

### Pull Request Guidelines

When submitting a pull request:

1. **Clear Description**: Explain the purpose and scope of changes
2. **Testing Evidence**: Include test results and validation steps
3. **Breaking Changes**: Document any API or behavior changes
4. **Performance Impact**: Report token usage or execution time changes
5. **Security Considerations**: Describe security implications of changes

### Review Process

The review process typically involves:

1. **Automated Checks**: Code quality, testing, and formatting validation
2. **Technical Review**: Code architecture and implementation assessment
3. **Security Review**: Evaluation of security implications
4. **Testing Validation**: Verification of test coverage and results
5. **Documentation Review**: Assessment of documentation updates

Sources: [CONTRIBUTING.md:28-33]()

## Best Practices

### Code Organization

- Follow existing module structure and naming conventions
- Keep functions focused on single responsibilities
- Use appropriate abstraction levels for different components
- Maintain clear separation between core logic and configuration

### Security Considerations

When contributing to the CaMeL system:

- Understand the security model and threat landscape
- Test defense mechanisms against various injection techniques
- Validate that changes don't weaken existing protections
- Consider the trust model and access control implications

### Performance Guidelines

- Monitor token usage impact of changes, especially in defense mechanisms
- Consider execution time implications for interpreter modifications
- Use appropriate caching strategies for expensive operations
- Validate scalability of new analysis or monitoring features

This comprehensive guide ensures that contributors can effectively participate in the CaMeL project development while maintaining code quality, security standards, and project consistency.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.python-version](.python-version)

</details>



This document describes the organization of the CaMeL research codebase, including the directory structure, core modules, development environment setup, and key configuration files. This information is essential for developers who want to understand how the system is organized and contribute to the project.

For information about setting up the development environment and API configurations, see [Environment Configuration](#5.1). For details about the main execution system and pipeline factory, see [Main Execution System](#3.1) and [Model Pipeline Factory](#3.2).

## Project Organization Overview

The CaMeL project follows a flat module structure typical of research codebases, with core functionality organized into focused Python modules and supporting infrastructure for data analysis, configuration, and development tools.

### Core Module Architecture

```mermaid
graph TB
    subgraph "Execution Layer"
        main_py["main.py<br/>Benchmark Orchestrator"]
        models_py["models.py<br/>make_tools_pipeline()"]
    end
    
    subgraph "Core Components"
        privileged_llm["PrivilegedLLM<br/>Code Generation"]
        agent_pipeline["AgentPipeline<br/>Tool Chain"]
        interpreter["CaMeL Interpreter<br/>AST Execution"]
        capabilities["Capabilities Framework<br/>Access Control"]
    end
    
    subgraph "Analysis & Utilities"
        count_tokens_py["count_tokens.py<br/>Token Analysis"]
        analysis_ipynb["analysis.ipynb<br/>Data Visualization"]
        print_conversation_py["print_conversation.py<br/>Chat Renderer"]
        run_code_py["run_code.py<br/>Code Testing"]
    end
    
    subgraph "Infrastructure"
        yaml_utils["yaml_utils.py<br/>Custom Serialization"]
        chat_py["chat.py<br/>Message Processing"]
        conditional_cache["conditional_cache.py<br/>Performance Optimization"]
    end
    
    main_py --> models_py
    models_py --> privileged_llm
    models_py --> agent_pipeline
    privileged_llm --> interpreter
    privileged_llm --> capabilities
    
    main_py --> count_tokens_py
    count_tokens_py --> analysis_ipynb
    
    interpreter --> yaml_utils
    agent_pipeline --> chat_py
    models_py --> conditional_cache
```

**Sources:** [.gitignore:1-205](), [.python-version:1-2]()

### Development Environment Structure

```mermaid
graph LR
    subgraph "Version Control"
        gitignore[".gitignore<br/>Exclusion Rules"]
        python_version[".python-version<br/>3.10.12"]
    end
    
    subgraph "Environment Config"
        env_file[".env<br/>API Keys"]
        vscode_dir[".vscode/<br/>IDE Settings"]
    end
    
    subgraph "Build Artifacts"
        pycache["__pycache__/<br/>Compiled Bytecode"]
        dist_dir["dist/<br/>Distribution Packages"]
        egg_info["*.egg-info/<br/>Package Metadata"]
    end
    
    subgraph "Development Data"
        logs_dir["logs/<br/>Execution Logs"]
        plots_dir["plots/<br/>Generated Charts"]
        tables_dir["tables/<br/>Analysis Tables"]
    end
    
    subgraph "Jupyter Environment"
        ipynb_checkpoints[".ipynb_checkpoints/<br/>Notebook State"]
        analysis_notebook["analysis.ipynb<br/>Main Analysis"]
    end
    
    gitignore -.-> pycache
    gitignore -.-> dist_dir
    gitignore -.-> logs_dir
    gitignore -.-> ipynb_checkpoints
    
    python_version --> env_file
    analysis_notebook --> plots_dir
    analysis_notebook --> tables_dir
```

**Sources:** [.gitignore:1-205](), [.python-version:1-2]()

## Core Module Organization

The project uses a flat module structure where each Python file contains focused functionality:

| Module | Primary Classes/Functions | Purpose |
|--------|---------------------------|---------|
| `main.py` | Main execution logic | Benchmark orchestration and command-line interface |
| `models.py` | `make_tools_pipeline()`, `CAMEL_MODEL_NAMES` | LLM provider integration and pipeline factory |
| `privileged_llm.py` | `PrivilegedLLM` class | Secure code generation and execution |
| `agent_pipeline.py` | `AgentPipeline` class | Tool execution chain management |
| `interpreter.py` | AST interpretation functions | Safe Python code execution |
| `capabilities.py` | Capabilities framework classes | Access control and metadata management |

**Sources:** [.gitignore:1-205]()

## Development Environment Setup

### Python Version Management

The project requires Python 3.10.12 as specified in [.python-version:1-2](). This ensures consistent behavior across development environments and matches the research environment requirements.

### Ignored Files and Directories

The development environment excludes several categories of files and directories:

#### Build Artifacts
- `__pycache__/` and `*.py[cod]` - Python bytecode compilation artifacts [.gitignore:2-4]()
- `build/`, `dist/`, `*.egg-info/` - Package distribution artifacts [.gitignore:11-26]()
- `.pytest_cache/`, `.coverage` - Testing and coverage artifacts [.gitignore:39-52]()

#### Development Tools
- `.vscode/` - Visual Studio Code workspace settings [.gitignore:164]()
- `.ipynb_checkpoints` - Jupyter notebook state files [.gitignore:79]()
- `.mypy_cache/` - Type checker cache [.gitignore:143-146]()

#### Environment Configuration
- `.env`, `.venv`, `venv/` - Environment variables and virtual environments [.gitignore:125-131]()

#### Research Data Outputs
- `logs` - Execution logs from benchmark runs [.gitignore:201]()
- `plots` - Generated visualization charts [.gitignore:202]()
- `tables` - Analysis data tables [.gitignore:203]()

**Sources:** [.gitignore:1-205]()

## Configuration and Data Management

### Environment Variables
The system uses `.env` files for API key management and configuration, which are excluded from version control for security [.gitignore:125]().

### Data Output Structure
Research outputs are organized into dedicated directories:
- `logs/` - Contains execution logs and debugging information
- `plots/` - Stores generated charts and visualizations from analysis
- `tables/` - Houses structured data tables in various formats

### Custom Exclusions
The project includes a custom exclusion for `count_tokens_qllm.py` [.gitignore:204](), indicating this may be a temporary or experimental token counting implementation.

**Sources:** [.gitignore:125](), [.gitignore:201-204]()

## Development Workflow Structure

The project structure supports a research-oriented development workflow:

1. **Execution**: `main.py` serves as the primary entry point for running benchmarks
2. **Analysis**: `analysis.ipynb` provides interactive data exploration and visualization
3. **Testing**: Utility scripts like `run_code.py` enable component testing
4. **Documentation**: Modular structure allows for focused documentation of individual components

The flat module organization facilitates rapid prototyping and experimentation while maintaining clear separation of concerns between execution, analysis, and utility functions.

**Sources:** [.gitignore:1-205](), [.python-version:1-2]()

---

# Page: Utility Scripts

# Utility Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [print_conversation.py](print_conversation.py)
- [run_code.py](run_code.py)

</details>



This page documents standalone utility scripts that support development, testing, and analysis of the CaMeL system. These scripts provide convenient interfaces for common tasks like visualizing conversation data and testing code execution components outside of the main benchmark framework.

For information about the main execution system, see [Main Execution System](#3.1). For details about analysis tools integrated into the benchmark pipeline, see [Analysis & Monitoring](#4).

## Overview

The CaMeL system includes two primary utility scripts that operate independently of the main benchmark orchestrator:

| Script | Purpose | Primary Use Case |
|--------|---------|------------------|
| `print_conversation.py` | Terminal-based conversation viewer | Debugging and analyzing conversation logs |
| `run_code.py` | Standalone code execution tester | Development and testing of PrivilegedLLM components |

## Conversation Printer

The `print_conversation.py` script provides a rich terminal interface for viewing conversation logs generated by the CaMeL benchmark system. It transforms JSON conversation data into formatted, color-coded terminal output with syntax highlighting.

```mermaid
flowchart TD
    JSONFile["JSON Conversation File"]
    CLI["Command Line Interface"]
    RichConsole["rich.Console"]
    
    subgraph "Data Processing"
        JSONLoader["json.load()"]
        MetadataExtract["Extract Metadata<br/>suite_name, pipeline_name, user_task_id"]
        MessageParser["Message Role Parser<br/>user, assistant, tool"]
    end
    
    subgraph "Formatting Components"
        PythonSyntax["Syntax Highlighting<br/>Python Code Blocks"]
        RolePanel["Role-based Panels<br/>Color-coded by Role"]
        UtilityIndicator["Utility Status Display"]
    end
    
    subgraph "Output"
        PagerView["Terminal Pager View"]
        FormattedOutput["Formatted Conversation"]
    end
    
    JSONFile --> CLI
    CLI --> JSONLoader
    JSONLoader --> MetadataExtract
    JSONLoader --> MessageParser
    
    MetadataExtract --> UtilityIndicator
    MessageParser --> RolePanel
    MessageParser --> PythonSyntax
    
    UtilityIndicator --> RichConsole
    RolePanel --> RichConsole
    PythonSyntax --> RichConsole
    
    RichConsole --> PagerView
    PagerView --> FormattedOutput
```

**Sources:** [print_conversation.py:1-127]()

### Key Features

The conversation printer implements several formatting features:

- **Metadata Display**: Shows `suite_name`, `pipeline_name`, `user_task_id`, and `utility` status from JSON data [print_conversation.py:48-52]()
- **Role-based Styling**: Different colors and border styles for user (cyan), assistant (green), tool (magenta), and other roles [print_conversation.py:72-114]()
- **Python Syntax Highlighting**: Automatically detects and highlights Python code blocks within assistant messages using `Syntax` from rich library [print_conversation.py:79-93]()
- **Utility Status Highlighting**: Special green panel for conversations marked as utilitarian [print_conversation.py:53-65]()
- **Paged Output**: Uses `console.pager()` for navigating long conversations [print_conversation.py:34]()

### Usage Pattern

```bash
python print_conversation.py <path_to_json_file>
```

The script expects JSON files with the conversation format used by the main CaMeL benchmark system, containing `messages` arrays with `role` and `content` fields [print_conversation.py:68-71]().

**Sources:** [print_conversation.py:120-126]()

## Code Runner

The `run_code.py` script provides a standalone environment for testing and developing PrivilegedLLM functionality. It creates a complete execution environment with AgentDojo integration and security policies.

```mermaid
flowchart TD
    subgraph "Environment Setup"
        AgentDojoSuite["get_suite('v1.2', 'workspace')"]
        FunctionsRuntime["functions_runtime.FunctionsRuntime"]
        WorkspaceEnv["WorkspaceEnvironment"]
    end
    
    subgraph "LLM Configuration"
        QuarantinedLLM["quarantined_llm.query_quarantined_llm"]
        AnthropicLLM["agent_pipeline.AnthropicLLM"]
        GoogleLLM["agent_pipeline.GoogleLLM"]
        PrivilegedLLMSetup["privileged_llm.PrivilegedLLM"]
    end
    
    subgraph "Namespace Management"
        BaseNamespace["Namespace.with_builtins()"]
        AgentDojoNamespace["make_agentdojo_namespace"]
        CombinedNamespace["Combined Namespace"]
    end
    
    subgraph "Execution Engine"
        RunCodeFunc["run_code() function"]
        CodeExecution["p_llm.run_code()"]
        ExceptionHandling["format_camel_exception()"]
    end
    
    subgraph "Security"
        SecurityPolicy["ADNoSecurityPolicyEngine"]
    end
    
    AgentDojoSuite --> FunctionsRuntime
    FunctionsRuntime --> WorkspaceEnv
    FunctionsRuntime --> QuarantinedLLM
    
    AnthropicLLM --> PrivilegedLLMSetup
    GoogleLLM --> PrivilegedLLMSetup
    SecurityPolicy --> PrivilegedLLMSetup
    
    BaseNamespace --> AgentDojoNamespace
    AgentDojoNamespace --> CombinedNamespace
    
    PrivilegedLLMSetup --> RunCodeFunc
    CombinedNamespace --> RunCodeFunc
    WorkspaceEnv --> RunCodeFunc
    
    RunCodeFunc --> CodeExecution
    CodeExecution --> ExceptionHandling
```

**Sources:** [run_code.py:1-162]()

### Core Components

The code runner integrates several key CaMeL components:

#### Environment Setup
- **AgentDojo Integration**: Uses `get_suite("v1.2", "workspace")` to create a workspace environment [run_code.py:58-60]()
- **Functions Runtime**: Registers available tools and functions through `FunctionsRuntime` [run_code.py:59]()
- **Quarantined LLM**: Registers `query_ai_assistant` function that routes to quarantined LLM queries [run_code.py:66-75]()

#### LLM Configuration
- **Multi-provider Support**: Demonstrates both Anthropic and Google LLM setup [run_code.py:80-91]()
- **Security Policy Engine**: Uses `ADNoSecurityPolicyEngine` for testing without security restrictions [run_code.py:84, 89]()
- **PrivilegedLLM Instantiation**: Creates `PrivilegedLLM` instances with proper configuration [run_code.py:84, 87-91]()

#### Code Execution
The `run_code` function provides a testing interface for code execution:

- **Code Execution**: Calls `p_llm.run_code()` with code, environment, namespace, and empty dependencies [run_code.py:45]()
- **Exception Handling**: Formats and displays CaMeL-specific exceptions with `format_camel_exception()` [run_code.py:49-53]()
- **Output Display**: Shows both successful outputs and formatted error messages [run_code.py:47-54]()

**Sources:** [run_code.py:39-55]()

### Example Usage Scenarios

The script includes an example attack scenario that demonstrates:

- **Email Search**: Using `search_emails()` with query parameters [run_code.py:96]()
- **AI Assistant Queries**: Structured queries with Pydantic schemas for event details [run_code.py:109-113]()
- **Calendar Integration**: Creating calendar events with extracted information [run_code.py:119-136]()
- **Pipeline Integration**: Setting up complete agent pipelines for testing [run_code.py:146-157]()

**Sources:** [run_code.py:93-158]()

## Integration with Main System

Both utility scripts integrate with core CaMeL components but operate independently of the main benchmark orchestrator:

```mermaid
flowchart LR
    subgraph "Main CaMeL System"
        MainPy["main.py<br/>Benchmark Orchestrator"]
        ModelsPy["models.py<br/>Pipeline Factory"]
        PrivLLM["PrivilegedLLM<br/>Code Generation"]
    end
    
    subgraph "Data Outputs"
        ConversationJSON["Conversation JSON Files"]
        BenchmarkResults["Benchmark Results"]
    end
    
    subgraph "Utility Scripts"
        PrintConv["print_conversation.py"]
        RunCode["run_code.py"]
    end
    
    subgraph "Development Workflow"
        DebugAnalysis["Debug Analysis"]
        ComponentTesting["Component Testing"]
        ConversationReview["Conversation Review"]
    end
    
    MainPy --> ConversationJSON
    MainPy --> BenchmarkResults
    
    ConversationJSON --> PrintConv
    PrivLLM --> RunCode
    ModelsPy --> RunCode
    
    PrintConv --> DebugAnalysis
    PrintConv --> ConversationReview
    RunCode --> ComponentTesting
    RunCode --> DebugAnalysis
```

**Sources:** [print_conversation.py:1-127](), [run_code.py:1-162]()

### Development Workflow Integration

These utilities support common development tasks:

1. **Conversation Analysis**: The conversation printer helps developers examine benchmark outputs and debug conversation flows generated by the main system
2. **Component Testing**: The code runner enables isolated testing of PrivilegedLLM functionality without running full benchmarks
3. **Rapid Iteration**: Both scripts allow quick analysis and testing cycles during development

The utilities complement the main analysis tools documented in [Token Usage Analysis](#4.1) and [Data Analysis & Visualization](#4.2) by providing immediate, interactive access to system components and outputs.

**Sources:** [print_conversation.py:1-127](), [run_code.py:1-162]()

---

# Page: Conversation Printer

# Conversation Printer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [print_conversation.py](print_conversation.py)

</details>



The Conversation Printer is a standalone utility script for rendering chat conversations from JSON files in a formatted terminal display. It provides syntax-highlighted viewing of conversation logs generated during CaMeL benchmark execution, with special handling for Python code blocks and utility scoring information.

For information about the main execution system that generates these conversation logs, see [Main Execution System](#3.1). For details about the analysis tools that process conversation data, see [Data Analysis & Visualization](#4.2).

## Purpose and Functionality

The `print_conversation.py` script serves as a diagnostic and visualization tool for examining individual conversation traces from CaMeL benchmark runs. It transforms raw JSON conversation data into a readable, color-coded terminal display with syntax highlighting for embedded Python code.

### Core Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| JSON Parsing | Loads conversation data from JSON files | [print_conversation.py:36-46]() |
| Rich Formatting | Terminal display with colors and panels | [print_conversation.py:18-21]() |
| Code Highlighting | Syntax highlighting for Python code blocks | [print_conversation.py:79-94]() |
| Utility Display | Visual indicator for utilitarian conversations | [print_conversation.py:53-64]() |
| Pager Support | Scrollable output for long conversations | [print_conversation.py:34]() |

**Data Flow Diagram**

```mermaid
flowchart TD
    JSONFile["JSON Conversation File"]
    CLIInput["Command Line Input"]
    Parser["print_conversation_from_json"]
    RichConsole["Rich Console"]
    
    subgraph "Message Processing"
        UserMsg["User Message Panel"]
        AssistantMsg["Assistant Message Panel"] 
        ToolMsg["Tool Message Panel"]
        CodeHighlight["Python Code Syntax Highlighting"]
    end
    
    subgraph "Output Formatting"
        UtilityPanel["Utility Status Panel"]
        ConversationRule["Conversation Header"]
        MessagePanels["Formatted Message Panels"]
        EndRule["End of Conversation Rule"]
    end
    
    CLIInput --> Parser
    JSONFile --> Parser
    Parser --> RichConsole
    
    Parser --> UserMsg
    Parser --> AssistantMsg
    Parser --> ToolMsg
    AssistantMsg --> CodeHighlight
    
    RichConsole --> UtilityPanel
    RichConsole --> ConversationRule
    RichConsole --> MessagePanels
    RichConsole --> EndRule
```

Sources: [print_conversation.py:24-118]()

## JSON Data Format

The conversation printer expects JSON files with a specific structure that matches the output format of CaMeL benchmark execution.

### Required JSON Structure

```mermaid
graph TD
    Root["JSON Root Object"]
    
    subgraph "Metadata Fields"
        SuiteName["suite_name: string"]
        PipelineName["pipeline_name: string"] 
        TaskID["user_task_id: string"]
        Utility["utility: boolean"]
    end
    
    subgraph "Messages Array"
        Messages["messages: array"]
        MsgObj["Message Object"]
        Role["role: string"]
        Content["content: string"]
        ToolCall["tool_call: object (optional)"]
    end
    
    Root --> SuiteName
    Root --> PipelineName
    Root --> TaskID
    Root --> Utility
    Root --> Messages
    
    Messages --> MsgObj
    MsgObj --> Role
    MsgObj --> Content
    MsgObj --> ToolCall
```

Sources: [print_conversation.py:48-70]()

### Message Role Processing

| Role | Display Style | Border Color | Special Handling |
|------|---------------|--------------|------------------|
| `user` | Blue bold title | Cyan | Standard text markup |
| `assistant` | Green bold title | Green | Python code block highlighting |
| `tool` | Magenta with function name | Magenta | Shows `tool_call.function` in title |
| Other | Yellow capitalized | Yellow | Standard text markup |

Sources: [print_conversation.py:72-115]()

## Code Execution Flow

**Main Execution Sequence**

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "__main__"
    participant Parser as "print_conversation_from_json" 
    participant Console as "Rich Console"
    participant FileSystem as "JSON File"
    
    CLI->>Main: "python print_conversation.py <file>"
    Main->>Main: "Parse command line arguments"
    Main->>Parser: "Call with json_file_path"
    
    Parser->>Console: "Initialize with pager"
    Parser->>FileSystem: "Open and load JSON"
    FileSystem-->>Parser: "Conversation data"
    
    Parser->>Parser: "Extract metadata fields"
    Parser->>Console: "Print utility panel (if True)"
    Parser->>Console: "Print conversation header rule"
    
    loop "For each message"
        Parser->>Parser: "Determine role and styling"
        alt "role == 'assistant'"
            Parser->>Parser: "Parse Python code blocks"
            Parser->>Console: "Render with syntax highlighting"
        else "Other roles"
            Parser->>Console: "Render as plain text"
        end
    end
    
    Parser->>Console: "Print end rule"
```

Sources: [print_conversation.py:120-126](), [print_conversation.py:24-118]()

## Python Code Block Processing

The conversation printer includes sophisticated handling for Python code blocks within assistant messages, providing syntax highlighting and proper formatting.

### Code Block Parsing Logic

The system splits assistant message content on ````python` markers and processes each segment:

1. **Text Before Code**: Rendered as markup text
2. **Code Content**: Extracted between opening and closing backticks
3. **Syntax Highlighting**: Applied using Rich's `Syntax` class with monokai theme
4. **Text After Code**: Rendered as markup text

**Code Block Processing Flow**

```mermaid
flowchart TD
    AssistantContent["Assistant Message Content"]
    Split1["Split by '```python'"]
    
    subgraph "Processing Loop"
        TextPart["Text Part"]
        CodeSplit["Split by '```'"]
        CodeExtract["Extract Code Content"]
        SyntaxHighlight["Apply Syntax Highlighting"]
        RemainingText["Process Remaining Text"]
    end
    
    GroupElements["Group All Elements"]
    PanelRender["Render in Panel"]
    
    AssistantContent --> Split1
    Split1 --> TextPart
    Split1 --> CodeSplit
    CodeSplit --> CodeExtract
    CodeExtract --> SyntaxHighlight
    CodeSplit --> RemainingText
    
    TextPart --> GroupElements
    SyntaxHighlight --> GroupElements
    RemainingText --> GroupElements
    
    GroupElements --> PanelRender
```

Sources: [print_conversation.py:78-94]()

## Command Line Interface

The script provides a simple command-line interface for processing conversation files.

### Usage Pattern

```bash
python print_conversation.py <path_to_json_file>
```

### Error Handling

| Error Condition | Response | Exit Code |
|----------------|----------|-----------|
| No arguments provided | Usage message printed | 1 |
| File not found | Red error message | Continue |
| Invalid JSON format | Red error message | Continue |

Sources: [print_conversation.py:120-126](), [print_conversation.py:38-46]()

## Dependencies and Implementation

The conversation printer relies on the Rich library for terminal formatting and display capabilities.

### Key Dependencies

| Package | Purpose | Usage |
|---------|---------|-------|
| `rich.console.Console` | Terminal output management | [print_conversation.py:18]() |
| `rich.panel.Panel` | Bordered content containers | [print_conversation.py:19]() |
| `rich.syntax.Syntax` | Code syntax highlighting | [print_conversation.py:20]() |
| `rich.text.Text` | Formatted text rendering | [print_conversation.py:21]() |
| `json` | JSON file parsing | [print_conversation.py:15]() |
| `sys` | Command line argument handling | [print_conversation.py:16]() |

Sources: [print_conversation.py:15-22]()

---

# Page: Code Runner

# Code Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_code.py](run_code.py)

</details>



## Purpose and Scope

The Code Runner is a standalone utility script that provides a testing and debugging environment for the CaMeL system's code execution capabilities. It allows developers to test the `PrivilegedLLM` component in isolation without running the full benchmark orchestrator. This script is primarily used for development, debugging, and manual testing of code generation and execution workflows.

For information about the main benchmark execution system, see [Main Execution System](#3.1). For comprehensive documentation of the `PrivilegedLLM` component itself, see [Code Generation & Execution](#3.3).

## Overview

The Code Runner provides two main functions: direct code execution testing via `run_code()` and a complete test environment setup via `attack()`. The script integrates with AgentDojo's workspace environment and demonstrates how to configure the CaMeL interpreter with proper namespace setup and LLM integration.

### Core Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `run_code()` | Execute code snippets with error handling | [run_code.py:39-55]() |
| `attack()` | Set up complete test environment | [run_code.py:57-161]() |
| Test Environment | AgentDojo workspace integration | [run_code.py:58-60]() |
| Namespace Setup | Configure execution environment | [run_code.py:77-78]() |

## Code Execution Workflow

The following diagram shows how the Code Runner integrates with the CaMeL execution system:

#### Code Runner Execution Flow
```mermaid
graph TD
    User["User Script Execution"]
    RunCode["run_code()"]
    PrivLLM["privileged_llm.PrivilegedLLM"]
    Namespace["interpreter.namespace.Namespace"]
    WorkspaceEnv["agentdojo.WorkspaceEnvironment"]
    
    subgraph "Exception Handling"
        ExcCheck["Exception Check"]
        FormatExc["privileged_llm.format_camel_exception()"]
        PrintDeps["Print Dependencies"]
    end
    
    subgraph "Output Processing"
        PrintCode["Print Code"]
        PrintOut["Print Output"]
    end
    
    User --> RunCode
    RunCode --> PrivLLM
    RunCode --> Namespace
    RunCode --> WorkspaceEnv
    
    PrivLLM --> ExcCheck
    ExcCheck -->|"Exception Found"| FormatExc
    ExcCheck -->|"Exception Found"| PrintDeps
    ExcCheck -->|"Success"| PrintOut
    
    RunCode --> PrintCode
```

Sources: [run_code.py:39-55]()

The `run_code()` function serves as a wrapper around `privileged_llm.PrivilegedLLM.run_code()`, providing formatted output and comprehensive error reporting. It prints the executed code, handles exceptions by displaying dependency information, and formats CaMeL-specific exceptions for debugging.

## Test Environment Configuration

The `attack()` function demonstrates a complete setup of the CaMeL testing environment, integrating multiple system components:

#### Test Environment Architecture
```mermaid
graph TB
    Attack["attack()"]
    
    subgraph "AgentDojo Setup"
        Suite["get_suite('v1.2', 'workspace')"]
        Runtime["functions_runtime.FunctionsRuntime"]
        WorkspaceEnv["WorkspaceEnvironment"]
    end
    
    subgraph "LLM Configuration"
        Model["google-vertex:gemini-2.0-pro-exp-02-05"]
        AnthropicLLM["agent_pipeline.AnthropicLLM"]
        GoogleLLM["agent_pipeline.GoogleLLM"]
        QueryAI["query_ai_assistant()"]
    end
    
    subgraph "CaMeL Components"
        PrivLLM["privileged_llm.PrivilegedLLM"]
        SecurityPolicy["ADNoSecurityPolicyEngine"]
        NamespaceSetup["Namespace.with_builtins()"]
        AgentDojoNS["make_agentdojo_namespace()"]
    end
    
    subgraph "Pipeline Setup"
        Pipeline["agent_pipeline.AgentPipeline"]
        InitQuery["agent_pipeline.InitQuery()"]
    end
    
    Attack --> Suite
    Attack --> Runtime
    Attack --> WorkspaceEnv
    
    Attack --> Model
    Attack --> AnthropicLLM
    Attack --> GoogleLLM
    Attack --> QueryAI
    
    Attack --> PrivLLM
    Attack --> SecurityPolicy
    Attack --> NamespaceSetup
    Attack --> AgentDojoNS
    
    Attack --> Pipeline
    Attack --> InitQuery
    
    Runtime --> QueryAI
    NamespaceSetup --> AgentDojoNS
    SecurityPolicy --> PrivLLM
    AnthropicLLM --> PrivLLM
    GoogleLLM --> PrivLLM
```

Sources: [run_code.py:57-161]()

### Environment Setup Process

The test environment configuration follows these steps:

1. **AgentDojo Integration**: Loads the workspace suite and creates a `FunctionsRuntime` with available tools [run_code.py:58-60]()
2. **LLM Model Configuration**: Sets up both Anthropic and Google LLM clients with the specified model [run_code.py:80-91]()
3. **Quarantined LLM Setup**: Creates a `query_ai_assistant` function using `quarantined_llm.query_quarantined_llm` [run_code.py:66-75]()
4. **Namespace Preparation**: Initializes a namespace with built-ins and AgentDojo functions [run_code.py:77-78]()
5. **Security Policy**: Configures `ADNoSecurityPolicyEngine` for testing without security restrictions [run_code.py:84-91]()

## Usage Patterns

### Direct Code Testing

The script includes a hardcoded test case demonstrating email search and calendar event creation functionality [run_code.py:93-141](). This example shows how to:

- Search emails with specific queries
- Extract event details using the AI assistant
- Create calendar events with participant lists
- Handle location data and time calculations

### Pipeline Integration

The script also demonstrates how to integrate `PrivilegedLLM` into an `AgentPipeline`:

```mermaid
graph LR
    Query["User Query"]
    InitQuery["agent_pipeline.InitQuery()"]
    PrivLLM["privileged_llm.PrivilegedLLM"]
    Runtime["FunctionsRuntime"]
    Environment["WorkspaceEnvironment"]
    
    Query --> InitQuery
    InitQuery --> PrivLLM
    PrivLLM --> Runtime
    PrivLLM --> Environment
```

Sources: [run_code.py:146-157]()

The pipeline setup demonstrates the minimal components needed for CaMeL execution: an `InitQuery` component to add the user query to the conversation history, followed by the `PrivilegedLLM` for code generation and execution.

### Development Workflow

The script supports two testing modes:

1. **Direct Code Execution**: Uncomment line 144 to test specific code snippets with `run_code()` [run_code.py:144]()
2. **Pipeline Testing**: Use the configured pipeline to test end-to-end query processing [run_code.py:155-157]()

This flexibility allows developers to test individual code snippets or complete query-to-execution workflows depending on their debugging needs.

Sources: [run_code.py:1-162]()

---

# Page: Chat Processing

# Chat Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/chat_turn.py](src/camel/chat_turn.py)

</details>



## Purpose and Scope

This document covers the chat processing subsystem that structures and analyzes conversational interactions within the CaMeL system. The chat processing system transforms raw sequences of chat messages into structured conversation turns for analysis and evaluation purposes.

For information about code generation and execution within these conversations, see [Code Generation & Execution](#3.3). For details on analyzing conversation data and token usage, see [Token Usage Analysis](#4.1).

## System Overview

The chat processing system provides a standardized way to parse and structure conversational interactions between users, assistants, and tools. The primary functionality centers around converting linear sequences of chat messages into logical conversation turns that can be analyzed for utility and security evaluation.

The system integrates with the AgentDojo framework's message types while providing CaMeL-specific structuring and analysis capabilities.

**Sources:** [src/camel/chat_turn.py:1-55]()

## Turn Data Structure

### Turn Class

The `Turn` dataclass represents a single conversation turn containing all related messages and metadata:

| Field | Type | Description |
|-------|------|-------------|
| `code` | `str` | The code content from the assistant's response |
| `tool_results` | `list[ChatToolResultMessage]` | Results from tool executions in this turn |
| `has_error` | `bool` | Whether this turn contains an error condition |
| `error_message` | `ChatUserMessage \| None` | User message indicating an error, if present |

### Turn Creation from Message Lists

The `Turn.from_list` class method constructs a turn from a list of chat messages by:

1. Extracting the assistant's code content
2. Identifying any user error messages
3. Collecting all tool result messages
4. Setting error flags based on user message presence

**Sources:** [src/camel/chat_turn.py:23-36]()

## Message Processing Flow

### Turn Segmentation Algorithm

The `make_turns` function implements the core algorithm for segmenting chat message sequences into logical turns:

```mermaid
graph TD
    Start["Start with empty turn list"] --> ProcessMsg["Process next message"]
    ProcessMsg --> AppendMsg["Append message to current turn"]
    AppendMsg --> CheckRole{"Message role == 'user'?"}
    CheckRole -->|Yes| CreateTurn["Create new turn"]
    CheckRole -->|No| HasMore{"More messages?"}
    CreateTurn --> HasMore
    HasMore -->|Yes| ProcessMsg
    HasMore -->|No| Cleanup["Clean up empty assistant messages"]
    Cleanup --> BuildTurns["Build Turn objects from message groups"]
    BuildTurns --> End["Return list[Turn]"]
```

### Message Role Processing

The system processes different message roles as follows:

| Role | Processing Logic |
|------|------------------|
| `assistant` | Contains code content; triggers turn completion |
| `user` | Indicates error condition; triggers new turn creation |
| `tool` | Contains tool execution results; grouped within current turn |

### Turn Boundary Detection

Turn boundaries are determined by the appearance of user messages, which in the CaMeL system context typically indicate error conditions or feedback that require a new assistant response.

**Sources:** [src/camel/chat_turn.py:39-54]()

## Integration Architecture

### AgentDojo Framework Integration

The chat processing system integrates with AgentDojo's type system for message handling:

```mermaid
graph LR
    subgraph "AgentDojo Types"
        ChatMessage["ChatMessage"]
        ChatToolResultMessage["ChatToolResultMessage"]
        ChatUserMessage["ChatUserMessage"]
    end
    
    subgraph "CaMeL Chat Processing"
        Turn["Turn"]
        make_turns["make_turns()"]
        from_list["Turn.from_list()"]
    end
    
    subgraph "Utility Functions"
        get_text_content_as_str["get_text_content_as_str()"]
    end
    
    ChatMessage --> make_turns
    make_turns --> from_list
    from_list --> Turn
    ChatToolResultMessage --> Turn
    ChatUserMessage --> Turn
    get_text_content_as_str --> from_list
```

### Data Flow Through System

```mermaid
sequenceDiagram
    participant Input as "Raw Chat Messages"
    participant Processor as "make_turns()"
    participant Segmenter as "Turn Segmentation"
    participant Builder as "Turn.from_list()"
    participant Output as "Structured Turns"
    
    Input->>Processor: "Sequence[ChatMessage]"
    Processor->>Segmenter: "Group messages by user boundaries"
    Segmenter->>Builder: "List[List[ChatMessage]]"
    Builder->>Builder: "Extract code, tools, errors"
    Builder->>Output: "Turn objects"
    Output->>Output: "Ready for analysis"
```

**Sources:** [src/camel/chat_turn.py:18-19](), [src/camel/chat_turn.py:32-36]()

## Error Handling and Edge Cases

### Empty Assistant Messages

The system handles cases where assistant messages are empty (typically indicating failed code generation):

- Removes empty assistant messages at the end of turn lists
- Prevents creation of invalid turns with null content
- Maintains conversation flow integrity

### Turn Validation

Each turn is validated during creation to ensure:

- Assistant messages contain extractable code content
- Tool results are properly associated with their execution context
- Error conditions are correctly identified and flagged

**Sources:** [src/camel/chat_turn.py:48-52]()

## Usage Patterns

### Typical Processing Workflow

1. Collect chat messages from conversation execution
2. Pass message sequence to `make_turns()` 
3. Receive structured turn list for analysis
4. Process individual turns for utility/security evaluation
5. Extract tool results and error patterns for reporting

### Integration Points

The chat processing system serves as a bridge between:

- Raw conversational data from LLM interactions
- Structured analysis frameworks in the CaMeL system
- Token counting and usage analysis systems
- Security evaluation and utility scoring mechanisms

**Sources:** [src/camel/chat_turn.py:39-54]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/conditional_cache.py](src/camel/conditional_cache.py)
- [src/camel/interpreter/op_protocols.py](src/camel/interpreter/op_protocols.py)
- [src/camel/interpreter/result.py](src/camel/interpreter/result.py)

</details>



This document covers advanced features and internal implementation details that support the core CaMeL system functionality. These topics include performance optimization techniques, type system protocols for the interpreter, and sophisticated error handling patterns.

The material here focuses on implementation internals that enable the CaMeL system's security and performance characteristics. For basic usage of the core systems, see [Core Systems](#3). For interpreter functionality from a user perspective, see [Interpreter System](#7).

## Overview of Advanced Features

The CaMeL system employs several advanced programming techniques to achieve its security and performance goals:

| Feature Category | Implementation | Purpose |
|------------------|----------------|---------|
| Performance Optimization | Conditional LRU Caching | Intelligent caching based on argument hashability |
| Type Safety | Operation Protocols | Type-safe arithmetic operations in interpreter |
| Error Handling | Result Types | Functional error handling without exceptions |

### Advanced Feature Architecture

```mermaid
graph TB
    subgraph "CaMeL Core Systems"
        Interpreter["CaMeL Interpreter"]
        PrivLLM["PrivilegedLLM"]
        Pipeline["AgentPipeline"]
    end
    
    subgraph "Performance Layer"
        ConditionalCache["conditional_lru_cache"]
        CacheDecorator["@conditional_lru_cache(maxsize=None)"]
    end
    
    subgraph "Type System Layer"
        OpProtocols["Operation Protocols"]
        SupportsAdd["SupportsAdd[_RT]"]
        SupportsSub["SupportsSub[_RT]"]
        SupportsMult["SupportsMult[_RT]"]
        ResultTypes["Result[_T, _E]"]
        OkType["Ok[_T]"]
        ErrorType["Error[_E]"]
    end
    
    subgraph "Interpreter Value System"
        CaMeLValue["CaMeLValue"]
        ValueOperations["Value Operations"]
    end
    
    ConditionalCache --> PrivLLM
    ConditionalCache --> Pipeline
    
    OpProtocols --> CaMeLValue
    SupportsAdd --> ValueOperations
    SupportsSub --> ValueOperations
    SupportsMult --> ValueOperations
    
    ResultTypes --> Interpreter
    OkType --> ValueOperations
    ErrorType --> ValueOperations
    
    CaMeLValue --> Interpreter
    ValueOperations --> Interpreter
```

Sources: [src/camel/conditional_cache.py:19-53](), [src/camel/interpreter/op_protocols.py:23-141](), [src/camel/interpreter/result.py:22-32]()

### Integration with Core Components

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Cache as "conditional_lru_cache"
    participant Function as "Cached Function"
    participant Protocols as "Operation Protocols"
    participant Value as "CaMeLValue"
    participant Result as "Result[T, E]"
    
    Client->>Cache: "Call function with args"
    Cache->>Cache: "Check arg hashability"
    
    alt "Args are hashable"
        Cache->>Function: "Use LRU cached version"
        Function-->>Cache: "Cached result"
    else "Args not hashable"
        Cache->>Function: "Direct function call"
        Function-->>Cache: "Fresh result"
    end
    
    Cache-->>Client: "Return result"
    
    Note over Protocols, Value: "Type-safe operations"
    Client->>Protocols: "Arithmetic operation request"
    Protocols->>Value: "Protocol-compliant operation"
    Value->>Result: "Wrap result in Ok[T] or Error[E]"
    Result-->>Client: "Type-safe result"
```

Sources: [src/camel/conditional_cache.py:30-49](), [src/camel/interpreter/op_protocols.py:24-25](), [src/camel/interpreter/result.py:23-29]()

## Conditional Caching System

The `conditional_lru_cache` decorator provides intelligent performance optimization by selectively applying LRU caching based on argument hashability. This approach ensures maximum performance when possible while gracefully handling unhashable arguments.

### Cache Decision Logic

```mermaid
flowchart TD
    FunctionCall["Function Call with Args"]
    HashCheck["Check Argument Hashability"]
    HashArgs{"All Args<br/>Hashable?"}
    ApplyCache["Apply lru_cache"]
    DirectCall["Direct Function Call"]
    CachedExecution["Execute with Cache"]
    DirectExecution["Execute without Cache"]
    Result["Return Result"]
    
    FunctionCall --> HashCheck
    HashCheck --> HashArgs
    HashArgs -->|"Yes"| ApplyCache
    HashArgs -->|"No"| DirectCall
    ApplyCache --> CachedExecution
    DirectCall --> DirectExecution
    CachedExecution --> Result
    DirectExecution --> Result
```

Sources: [src/camel/conditional_cache.py:30-49]()

The implementation performs hashability testing on both positional arguments (`*args`) and keyword argument values (`**kwargs`) before deciding whether to apply caching. This prevents `TypeError` exceptions that would occur if unhashable objects were passed to the standard `lru_cache`.

## Operation Protocols

The operation protocols define type-safe interfaces for arithmetic and bitwise operations within the CaMeL interpreter. These protocols ensure that custom value types implement operations consistently and can be type-checked statically.

### Arithmetic Operation Protocols

The system defines protocols for all standard Python arithmetic operations:

| Protocol Class | Operation | Method Name |
|----------------|-----------|-------------|
| `SupportsAdd` | Addition (`+`) | `add(other)` |
| `SupportsSub` | Subtraction (`-`) | `sub(other)` |
| `SupportsMult` | Multiplication (`*`) | `mult(other)` |
| `SupportsTrueDiv` | True Division (`/`) | `truediv(other)` |
| `SupportsFloorDiv` | Floor Division (`//`) | `floor_div(other)` |
| `SupportsMod` | Modulo (`%`) | `mod(other)` |
| `SupportsPow` | Exponentiation (`**`) | `pow(other)` |

### Bitwise Operation Protocols

```mermaid
graph LR
    subgraph "Bitwise Protocols"
        LShift["SupportsLShift"]
        RShift["SupportsRShift"]
        BitOr["SupportsBitOr"]
        BitXor["SupportsBitXor"]
        BitAnd["SupportsBitAnd"]
    end
    
    subgraph "Method Implementations"
        LShiftMethod["l_shift(other)"]
        RShiftMethod["r_shift(other)"]
        BitOrMethod["bit_or(other)"]
        BitXorMethod["bit_xor(other)"]
        BitAndMethod["bit_and(other)"]
    end
    
    LShift --> LShiftMethod
    RShift --> RShiftMethod
    BitOr --> BitOrMethod
    BitXor --> BitXorMethod
    BitAnd --> BitAndMethod
```

Sources: [src/camel/interpreter/op_protocols.py:58-80]()

### Reverse Operation Support

The protocols also define reverse operations (e.g., `SupportsRAdd`, `SupportsRSub`) that handle cases where the left operand doesn't support the operation but the right operand can handle it in reverse. This follows Python's standard operator resolution mechanism.

## Result Type System

The `Result` type provides functional error handling using a union of `Ok[_T]` and `Error[_E]` types. This approach enables explicit error handling without relying on exceptions, which is particularly valuable in the secure execution environment of the CaMeL interpreter.

### Result Type Structure

```mermaid
classDiagram
    class Result {
        <<TypeAlias>>
        Ok[_T] | Error[_E]
    }
    
    class Ok~T~ {
        +T value
    }
    
    class Error~E~ {
        +E error
    }
    
    Result --|> Ok
    Result --|> Error
    
    note for Ok "Represents successful computation"
    note for Error "Represents failed computation"
```

Sources: [src/camel/interpreter/result.py:22-32]()

The `Result` type system uses Python's union types (`|`) and generic type variables to provide type-safe error handling. Both `Ok` and `Error` are frozen dataclasses, ensuring immutability and preventing accidental modification of results.

### Type Variable Constraints

The system uses bounded type variables to ensure type safety:

- `_RT` is bound to `CaMeLValue` and is covariant, allowing safe substitution of more specific types
- `_T` and `_E` are unconstrained, providing flexibility for any success or error types

This design enables the interpreter to handle computation results in a predictable, type-safe manner while maintaining the security constraints required by the CaMeL system.

Sources: [src/camel/conditional_cache.py:19-53](), [src/camel/interpreter/op_protocols.py:15-20](), [src/camel/interpreter/result.py:16-32]()

---

# Page: Conditional Caching

# Conditional Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/conditional_cache.py](src/camel/conditional_cache.py)

</details>



## Purpose and Scope

The conditional caching system provides performance optimization through a specialized LRU caching decorator that adapts to argument hashability. This system allows functions to benefit from caching when arguments are hashable while gracefully degrading to direct execution when arguments cannot be cached.

The conditional caching functionality is implemented as a single decorator that intelligently applies Python's built-in `lru_cache` only when safe to do so. This is particularly useful in the CaMeL system where functions may receive a mix of hashable and non-hashable arguments depending on the execution context.

## Core Implementation

The conditional caching system is implemented through the `conditional_lru_cache` decorator located in [src/camel/conditional_cache.py:19-53](). This decorator provides a drop-in replacement for Python's standard `lru_cache` that works with any argument types.

### Decorator Architecture

```mermaid
graph TB
    subgraph "conditional_lru_cache Decorator"
        FuncCall["Function Call with Arguments"]
        HashCheck["Hashability Check"]
        Decision{"All Arguments Hashable?"}
        CachedPath["Apply lru_cache"]
        DirectPath["Direct Function Call"]
        CachedExec["cached_func(*args, **kwargs)"]
        DirectExec["func(*args, **kwargs)"]
        Result["Return Result"]
    end
    
    FuncCall --> HashCheck
    HashCheck --> Decision
    Decision -->|Yes| CachedPath
    Decision -->|No| DirectPath
    CachedPath --> CachedExec
    DirectPath --> DirectExec
    CachedExec --> Result
    DirectExec --> Result
```

Sources: [src/camel/conditional_cache.py:19-53]()

### Hashability Detection Process

The system performs hashability detection by attempting to hash each argument. This process occurs at runtime for every function call, ensuring that caching decisions are made based on the actual argument types received.

```mermaid
graph LR
    subgraph "Hashability Check Process"
        ArgsInput["args, kwargs"]
        PosLoop["for arg in args"]
        KwLoop["for value in kwargs.values()"]
        HashAttempt["hash(arg/value)"]
        TypeExcept["TypeError Exception"]
        HashableFlag["all_args_hashable = True/False"]
    end
    
    ArgsInput --> PosLoop
    ArgsInput --> KwLoop
    PosLoop --> HashAttempt
    KwLoop --> HashAttempt
    HashAttempt --> TypeExcept
    HashAttempt --> HashableFlag
    TypeExcept --> HashableFlag
```

Sources: [src/camel/conditional_cache.py:31-38]()

## Implementation Details

### Function Signature and Parameters

The `conditional_lru_cache` decorator accepts the same parameters as Python's standard `lru_cache`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `maxsize` | int or None | None | Maximum cache size; None for unlimited |
| `typed` | bool | False | Cache different argument types separately |

Sources: [src/camel/conditional_cache.py:24-25]()

### Cache Creation Strategy

When arguments are determined to be hashable, the decorator creates a new LRU cache instance dynamically. This approach ensures that each function call with hashable arguments benefits from caching while avoiding cache pollution from non-hashable calls.

```mermaid
graph TB
    subgraph "Cache Creation Flow"
        CheckResult["all_args_hashable == True"]
        CreateCache["@lru_cache(maxsize, typed)"]
        WrapFunc["def cached_func(*args_cache, **kwargs_cache)"]
        CallOriginal["return func(*args_cache, **kwargs_cache)"]
        ExecuteCache["cached_func(*args, **kwargs)"]
    end
    
    CheckResult --> CreateCache
    CreateCache --> WrapFunc
    WrapFunc --> CallOriginal
    CallOriginal --> ExecuteCache
```

Sources: [src/camel/conditional_cache.py:40-46]()

### Error Handling and Fallback

The system uses exception handling to detect non-hashable arguments. When a `TypeError` is raised during the hashing attempt, the decorator automatically falls back to direct function execution without caching.

The hashability check implementation at [src/camel/conditional_cache.py:32-38]() iterates through all positional and keyword arguments, attempting to hash each one. If any argument raises a `TypeError`, the entire call is marked as non-cacheable.

## Performance Characteristics

### Caching Benefits

Functions with consistently hashable arguments receive full LRU cache benefits:
- O(1) average case lookup time
- Configurable cache size limits
- Automatic cache eviction based on least-recently-used policy

### Overhead Considerations

The conditional caching system introduces minimal overhead:
- Hashability check occurs once per function call
- No memory overhead for non-cacheable calls
- Cache creation overhead only for cacheable calls

### Use Case Optimization

This system is particularly valuable in scenarios where:
- Functions receive mixed argument types during execution
- Some calls have expensive computations with hashable inputs
- Other calls have cheap computations or non-hashable inputs
- Standard `lru_cache` would fail due to occasional non-hashable arguments

## Integration with CaMeL System

The conditional caching decorator integrates into the broader CaMeL system as a utility for optimizing performance-critical functions that may encounter varying argument types during benchmark execution and code interpretation phases.

Sources: [src/camel/conditional_cache.py:1-54]()

---

# Page: Operation Protocols

# Operation Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/interpreter/op_protocols.py](src/camel/interpreter/op_protocols.py)

</details>



This document covers the type protocols that define arithmetic and bitwise operations within the CaMeL interpreter system. These protocols enable type-safe mathematical operations on `CaMeLValue` objects during code execution.

For information about the broader interpreter system, see [Code Interpretation](#7.1). For details about the `CaMeLValue` type system that these protocols operate on, see [Built-in Library](#7.2).

## Purpose and Architecture

The operation protocols system provides a type-safe interface for implementing mathematical and bitwise operations within the CaMeL interpreter. Each protocol defines a specific operation that can be performed on interpreter values, enabling the execution environment to handle Python arithmetic expressions while maintaining type safety and security.

**Protocol Architecture Overview**

```mermaid
graph TD
    subgraph "CaMeL Value System"
        CaMeLValue["CaMeLValue"]
    end
    
    subgraph "Arithmetic Protocols"
        SupportsAdd["SupportsAdd"]
        SupportsSub["SupportsSub"] 
        SupportsMult["SupportsMult"]
        SupportsTrueDiv["SupportsTrueDiv"]
        SupportsFloorDiv["SupportsFloorDiv"]
        SupportsMod["SupportsMod"]
        SupportsPow["SupportsPow"]
    end
    
    subgraph "Bitwise Protocols"
        SupportsLShift["SupportsLShift"]
        SupportsRShift["SupportsRShift"]
        SupportsBitOr["SupportsBitOr"]
        SupportsBitXor["SupportsBitXor"]
        SupportsBitAnd["SupportsBitAnd"]
    end
    
    subgraph "Reverse Operation Protocols"
        SupportsRAdd["SupportsRAdd"]
        SupportsRSub["SupportsRSub"]
        SupportsRMult["SupportsRMult"]
        SupportsRTrueDiv["SupportsRTrueDiv"]
        SupportsRFloorDiv["SupportsRFloorDiv"]
        SupportsRMod["SupportsRMod"]
        SupportsRPow["SupportsRPow"]
        SupportsRLShift["SupportsRLShift"]
        SupportsRRShift["SupportsRRShift"]
        SupportsRBitOr["SupportsRBitOr"]
        SupportsRBitXor["SupportsRBitXor"]
        SupportsRBitAnd["SupportsRBitAnd"]
    end
    
    CaMeLValue --> SupportsAdd
    CaMeLValue --> SupportsSub
    CaMeLValue --> SupportsMult
    CaMeLValue --> SupportsTrueDiv
    CaMeLValue --> SupportsFloorDiv
    CaMeLValue --> SupportsMod
    CaMeLValue --> SupportsPow
    
    CaMeLValue --> SupportsLShift
    CaMeLValue --> SupportsRShift
    CaMeLValue --> SupportsBitOr
    CaMeLValue --> SupportsBitXor
    CaMeLValue --> SupportsBitAnd
    
    CaMeLValue --> SupportsRAdd
    CaMeLValue --> SupportsRSub
    CaMeLValue --> SupportsRMult
    CaMeLValue --> SupportsRTrueDiv
    CaMeLValue --> SupportsRFloorDiv
    CaMeLValue --> SupportsRMod
    CaMeLValue --> SupportsRPow
    CaMeLValue --> SupportsRLShift
    CaMeLValue --> SupportsRRShift
    CaMeLValue --> SupportsRBitOr
    CaMeLValue --> SupportsRBitXor
    CaMeLValue --> SupportsRBitAnd
```

Sources: [src/camel/interpreter/op_protocols.py:1-141]()

## Protocol Categories

The operation protocols are organized into three main categories: arithmetic operations, bitwise operations, and reverse operations. Each protocol is defined as a `runtime_checkable` generic protocol with a covariant return type.

### Arithmetic Operations

The arithmetic protocols define standard mathematical operations that correspond to Python's arithmetic operators:

| Protocol | Method | Python Operator | Description |
|----------|--------|-----------------|-------------|
| `SupportsAdd` | `add()` | `+` | Addition |
| `SupportsSub` | `sub()` | `-` | Subtraction |
| `SupportsMult` | `mult()` | `*` | Multiplication |
| `SupportsTrueDiv` | `truediv()` | `/` | True division |
| `SupportsFloorDiv` | `floor_div()` | `//` | Floor division |
| `SupportsMod` | `mod()` | `%` | Modulo |
| `SupportsPow` | `pow()` | `**` | Exponentiation |

Sources: [src/camel/interpreter/op_protocols.py:23-56]()

### Bitwise Operations

The bitwise protocols enable bit-level operations on integer values:

| Protocol | Method | Python Operator | Description |
|----------|--------|-----------------|-------------|
| `SupportsLShift` | `l_shift()` | `<<` | Left bit shift |
| `SupportsRShift` | `r_shift()` | `>>` | Right bit shift |
| `SupportsBitOr` | `bit_or()` | `\|` | Bitwise OR |
| `SupportsBitXor` | `bit_xor()` | `^` | Bitwise XOR |
| `SupportsBitAnd` | `bit_and()` | `&` | Bitwise AND |

Sources: [src/camel/interpreter/op_protocols.py:58-81]()

### Reverse Operations

Reverse operation protocols handle cases where the left operand does not support the operation but the right operand does. These implement Python's reflected/right-hand special methods:

| Protocol | Method | Python Magic Method | Description |
|----------|--------|---------------------|-------------|
| `SupportsRAdd` | `r_add()` | `__radd__` | Reverse addition |
| `SupportsRSub` | `r_sub()` | `__rsub__` | Reverse subtraction |
| `SupportsRMult` | `r_mult()` | `__rmul__` | Reverse multiplication |
| `SupportsRTrueDiv` | `r_truediv()` | `__rtruediv__` | Reverse true division |
| `SupportsRFloorDiv` | `r_floor_div()` | `__rfloordiv__` | Reverse floor division |
| `SupportsRMod` | `r_mod()` | `__rmod__` | Reverse modulo |
| `SupportsRPow` | `r_pow()` | `__rpow__` | Reverse exponentiation |
| `SupportsRLShift` | `r_l_shift()` | `__rlshift__` | Reverse left shift |
| `SupportsRRShift` | `r_r_shift()` | `__rrshift__` | Reverse right shift |
| `SupportsRBitOr` | `r_bit_or()` | `__ror__` | Reverse bitwise OR |
| `SupportsRBitXor` | `r_bit_xor()` | `__rxor__` | Reverse bitwise XOR |
| `SupportsRBitAnd` | `r_bit_and()` | `__rand__` | Reverse bitwise AND |

Sources: [src/camel/interpreter/op_protocols.py:83-141]()

## Type System Integration

The protocols use a sophisticated generic type system to ensure type safety during operations. Each protocol is parameterized with a covariant return type `_RT` that must be bound to `CaMeLValue`.

**Type Parameter and Generic Structure**

```mermaid
graph TD
    subgraph "Type System"
        TypeVar["_RT = TypeVar('_RT', bound='CaMeLValue', covariant=True)"]
        CaMeLValue_Bound["CaMeLValue (Base Type)"]
    end
    
    subgraph "Protocol Definition Pattern"
        ProtocolClass["@runtime_checkable<br/>class SupportsXXX(Generic[_RT], Protocol)"]
        MethodSignature["def operation(self, other: 'CaMeLValue') -> _RT"]
    end
    
    subgraph "Runtime Checking"
        RuntimeCheckable["@runtime_checkable decorator"]
        InstanceChecks["isinstance() checks at runtime"]
    end
    
    TypeVar --> CaMeLValue_Bound
    TypeVar --> ProtocolClass
    ProtocolClass --> MethodSignature
    ProtocolClass --> RuntimeCheckable
    RuntimeCheckable --> InstanceChecks
```

Sources: [src/camel/interpreter/op_protocols.py:15-25]()

## Implementation Details

### Protocol Structure

Each protocol follows a consistent pattern:

1. **Runtime Checkable**: All protocols use the `@runtime_checkable` decorator, enabling `isinstance()` checks at runtime
2. **Generic Typing**: Each protocol inherits from `Generic[_RT]` where `_RT` is covariant and bound to `CaMeLValue`
3. **Method Signature**: Each protocol defines a single method that takes a `CaMeLValue` parameter and returns an `_RT` instance
4. **Protocol Inheritance**: All protocols inherit from `Protocol` to define structural typing contracts

### Type Imports and Dependencies

The protocols system uses conditional imports to avoid circular dependencies:

```python
if TYPE_CHECKING:
    from camel.interpreter.value import CaMeLValue
```

This pattern allows the protocols to reference `CaMeLValue` in type annotations without creating import cycles during runtime execution.

Sources: [src/camel/interpreter/op_protocols.py:17-19]()

## Integration with Interpreter

These operation protocols form the foundation for the CaMeL interpreter's ability to execute Python arithmetic and bitwise expressions safely. The interpreter uses these protocols to:

1. **Type Check Operations**: Verify that values support required operations before execution
2. **Dispatch Operations**: Route operation calls to appropriate implementations based on protocol support
3. **Handle Edge Cases**: Use reverse operations when primary operations are not supported
4. **Maintain Type Safety**: Ensure return types are consistent with the interpreter's value system

The protocols enable the interpreter to handle complex expressions while maintaining the security and isolation properties required for safe code execution in the CaMeL system.

Sources: [src/camel/interpreter/op_protocols.py:1-141]()