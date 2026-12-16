<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · extra page Prompts and the Continual Harness · fetched 2026-11-19 -->

# Prompts and the Continual Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/side-call-errors.md](.changes/side-call-errors.md)
- [crates/pa-cli/Cargo.toml](crates/pa-cli/Cargo.toml)
- [crates/pa-core/src/models/resolver.rs](crates/pa-core/src/models/resolver.rs)
- [crates/pa-core/src/packages/manager.rs](crates/pa-core/src/packages/manager.rs)
- [crates/pa-core/src/packages/resolve/auto.rs](crates/pa-core/src/packages/resolve/auto.rs)
- [crates/pa-core/src/packages/resolve/tests.rs](crates/pa-core/src/packages/resolve/tests.rs)
- [crates/pa-core/src/prompts/layers.rs](crates/pa-core/src/prompts/layers.rs)
- [crates/pa-core/src/prompts/layers/bash-over-subprocess.md](crates/pa-core/src/prompts/layers/bash-over-subprocess.md)
- [crates/pa-core/src/prompts/layers/core.md](crates/pa-core/src/prompts/layers/core.md)
- [crates/pa-core/src/prompts/layers/model_prompts.toml](crates/pa-core/src/prompts/layers/model_prompts.toml)
- [crates/pa-core/src/prompts/mod.rs](crates/pa-core/src/prompts/mod.rs)
- [crates/pa-core/src/prompts/model_prompts.rs](crates/pa-core/src/prompts/model_prompts.rs)
- [crates/pa-core/src/refinement/executor.rs](crates/pa-core/src/refinement/executor.rs)
- [crates/pa-core/src/refinement/mod.rs](crates/pa-core/src/refinement/mod.rs)
- [crates/pa-core/src/refinement/planner.rs](crates/pa-core/src/refinement/planner.rs)
- [crates/pa-core/src/refinement/ranking.rs](crates/pa-core/src/refinement/ranking.rs)
- [crates/pa-core/src/session_engine/goal_boundary.rs](crates/pa-core/src/session_engine/goal_boundary.rs)
- [crates/pa-core/src/session_engine/goal_driver.rs](crates/pa-core/src/session_engine/goal_driver.rs)
- [crates/pa-core/src/session_engine/goal_driver/progress.rs](crates/pa-core/src/session_engine/goal_driver/progress.rs)
- [crates/pa-core/src/session_engine/goal_driver/tests.rs](crates/pa-core/src/session_engine/goal_driver/tests.rs)
- [crates/pa-core/src/session_engine/wiring.rs](crates/pa-core/src/session_engine/wiring.rs)
- [crates/pa-daemon/src/worker/tests/abort_boundary_tests.rs](crates/pa-daemon/src/worker/tests/abort_boundary_tests.rs)
- [crates/pa-daemon/tests/registration_refusal_heal_e2e.rs](crates/pa-daemon/tests/registration_refusal_heal_e2e.rs)
- [crates/pa-tui/src/custom_message/injected_prompt.rs](crates/pa-tui/src/custom_message/injected_prompt.rs)
- [scripts/check_refine_errors.py](scripts/check_refine_errors.py)
- [scripts/ci_test_shard.py](scripts/ci_test_shard.py)
- [scripts/ci_test_shard_summary.py](scripts/ci_test_shard_summary.py)
- [scripts/test_ci_test_shard.py](scripts/test_ci_test_shard.py)

</details>



This page details how Prime Agent constructs and manages prompts, focusing on the layering of prompt instructions, the "Continual Harness" for persistent knowledge, and the mechanisms for autonomous operation and refinement. It covers the various components involved in prompt generation, the role of prompt guards, the `/refine` refinement system, and the goal-driven autonomous mode.

## Prompt Layering

Prime Agent employs a layered approach to prompt construction, ensuring that agents receive a comprehensive set of instructions, context, and tools. This layering allows for a flexible and extensible system where core rules, usage guidelines, and model-specific instructions are combined.

The primary prompt layers are:

1. **Core Instructions (`core.md`)**: These provide fundamental rules and tool definitions that apply to all agents. They define the basic capabilities of the `ipython` REPL, including `bash()`, `edit.run()`, `attach_image()`, and subagent management tools like `rlm.spawn()`, `rlm.list_subagents()`, and `agent_message.send()` [crates/pa-core/src/prompts/layers/core.md:1-73]().
2. **Usage Guidelines (`usage.md`)**: This layer contains mandatory rules and best practices for agent behavior, such as memory management, goal completion, shell command execution, file editing, and multi-agent coordination.
3. **Model-Specific Prompts (`model_prompts.toml`)**: This layer allows for tailoring prompts to specific LLM models via TOML rule maps matching model selectors against markdown files [crates/pa-core/src/prompts/model_prompts.rs:1-50](). For example, rules map `glm-5.3*` selectors to `bash-over-subprocess.md` [crates/pa-core/src/prompts/layers/model_prompts.toml:1-9]().

### Prompt Guards

Prompt guards enforce boundaries and validate inputs or features across the prompt and runtime layers. For instance, the factory feature is protected by an explicit opt-in gate implemented via `factory_enabled()` [crates/pa-core/src/refinement/mod.rs:155-167](), which inspects `settings.json` [crates/pa-core/src/refinement/mod.rs:136-140]() and raises a strict refusal message [crates/pa-core/src/refinement/mod.rs:146]() if the factory is disabled.

Sources:
- [crates/pa-core/src/prompts/layers/core.md:1-73]()
- [crates/pa-core/src/prompts/model_prompts.rs:1-50]()
- [crates/pa-core/src/prompts/layers/model_prompts.toml:1-9]()
- [crates/pa-core/src/refinement/mod.rs:136-167]()

## The Continual Harness

The "Continual Harness" refers to the persistent state and knowledge base that Prime Agent maintains across turns and sessions. This includes memories, skills, prompt notes, subagent specs, and factory workflows that can be refined and updated over time.

The harness state is structured around `HarnessEntry` items and `HarnessRefinementEvent` audit logs [crates/pa-core/src/refinement/mod.rs:49-82](). Entries are categorized by `RefinementKind` (Prompt, Memory, Skill, Subagent, Factory) [crates/pa-core/src/refinement/mod.rs:21-30]() and scoped as either local or global [crates/pa-core/src/refinement/mod.rs:41-44]().

### Diagram: Continual Harness State Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentSession["AgentSession"] --> LoadHarness["Load Harness State"]
        LoadHarness --> LocalDir["Local Harness State Dir"]
        LoadHarness --> GlobalDir["Global Harness State Dir"]
        LocalDir --> LocalState["HarnessState (Local)"]
        GlobalDir --> GlobalState["HarnessState (Global)"]
        LocalState --> Merge["Merge Harness States"]
        GlobalState --> Merge
        Merge --> Combined["Combined HarnessState"]
        Combined --> PromptBuilder["Prompt Builder"]
        PromptBuilder --> LLM["System Prompt to LLM"]
    end

    subgraph "Code Entity Space"
        LoadHarness --> load_harness_state["pa_core::refinement::load_harness_state()"]
        LocalDir --> get_local_harness_state_dir["pa_core::refinement::get_local_harness_state_dir()"]
        GlobalDir --> get_global_harness_state_dir["pa_core::refinement::get_global_harness_state_dir()"]
        Merge --> merge_harness_states["pa_core::refinement::merge_harness_states()"]
        PromptBuilder --> AgentSessionPrompt["pa_core::session_engine::AgentSession"]
    end
```
Title: Continual Harness State Flow

Sources:
- [crates/pa-core/src/refinement/mod.rs:1-189]()

## `/refine` Refinement System

The `/refine` system enables agents and users to introspect session transcripts and update the continual harness. It provides robust error classification — distinguishing output token limit exhaustion from provider errors or malformed JSON payloads [scripts/check_refine_errors.py:39-62]().

**Refinement Execution Steps:**
1. **Trigger**: Activated via user command `/refine`, programmatic agent tool calls (`refine.run()`), or automatic review triggers.
2. **Planning**: The refinement planner queries the refiner model using session context and existing harness entries to formulate a `RefinementProposal` [crates/pa-core/src/refinement/executor.rs:24-29]().
3. **Execution**: Edits are applied to the `HarnessState`.
4. **Ranking & Persistence**: Changes are ranked, persisted to disk, and outcome/notice messages are dispatched.

### Diagram: Refinement System Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User /refine or Agent refine.run()"] --> TriggerCheck["Refinement Triggered"]
        TriggerCheck --> CollectContext["Collect Session Context & HarnessState"]
        CollectContext --> Planner["Refinement Planner (LLM)"]
        Planner --> Executor["Refinement Executor"]
        Executor --> UpdateState["Update HarnessState"]
        UpdateState --> Persist["Persist to JSONL/JSON"]
        Persist --> OutcomeMsg["Create Refinement Outcome Message"]
        OutcomeMsg --> NoticeMsg["Send Refinement Notice to Agent"]
    end

    subgraph "Code Entity Space"
        TriggerCheck --> refine_mod["pa_core::session_engine::refine"]
        Planner --> plan_refinement["pa_core::refinement::executor::plan_refinement()"]
        Executor --> apply_refinement_plan["pa_core::refinement::executor::apply_refinement_plan()"]
        UpdateState --> try_update_harness_state["pa_core::refinement::try_update_harness_state()"]
        OutcomeMsg --> create_refinement_outcome_message["pa_core::session_engine::refine::create_refinement_outcome_message()"]
        NoticeMsg --> create_refinement_notice_message["pa_core::session_engine::refine::create_refinement_notice_message()"]
    end
```
Title: Refinement System Data Flow

Sources:
- [crates/pa-core/src/refinement/executor.rs:24-29]()
- [scripts/check_refine_errors.py:39-62]()

## Goal Driver and Boundaries

The `GoalDriver` manages objectives and tracks progress across assistant turns. 

* **Seeding**: Depth-0 callers can initialize an objective via `seed_initial_goal()`, queueing continuation context [crates/pa-core/src/session_engine/goal_boundary.rs:33-51]().
* **Usage Accounting**: Token usage is recorded via `record_goal_usage()`. If budget limits are crossed, status updates to `BudgetLimited` [crates/pa-core/src/session_engine/goal_boundary.rs:55-69]().
* **Budget Steering**: When limited, `goal_budget_limit_steer()` injects wrap-up instructions to guide the agent [crates/pa-core/src/session_engine/goal_boundary.rs:73-84]().
* **Continuations & Errors**: `mint_goal_continuation()` generates sequential progress prompts, while terminal errors invoke `fail_goal_for_terminal_error()` [crates/pa-core/src/session_engine/goal_boundary.rs:122-167]().

Sources:
- [crates/pa-core/src/session_engine/goal_boundary.rs:33-167]()

## Autonomous Mode

Prime Agent supports headless autonomous execution via the print runtime and goal drivers (`pa-cli`), allowing agents to execute multi-turn tasks without interactive TUI prompts.

* **Headless Execution**: The print runtime processes goals, streams standard events in JSON mode, and enforces turn constraints [crates/pa-cli/tests/print_runtime_e2e.rs:56-90]().
* **Goal Caps**: When consecutive turns make no progress or exhaust token limits, the goal runtime reports the reason and exits cleanly while preserving session state on disk for later resumption [crates/pa-cli/tests/print_runtime_e2e.rs:159-184]().

Sources:
- [crates/pa-cli/tests/print_runtime_e2e.rs:56-184]()

---

