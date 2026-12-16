<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 1 CaMeL System Overview · fetched 2026-11-24 -->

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

