<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 3 Core Systems · fetched 2026-11-24 -->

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

