<!-- source: DeepWiki mcp.deepwiki.com · repo xlang-ai/CUA-Gym · page 8 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/orchestrator.md](.claude/agents/orchestrator.md)
- [.claude/agents/reward-gen.md](.claude/agents/reward-gen.md)
- [.claude/agents/setup-gen.md](.claude/agents/setup-gen.md)
- [.claude/agents/task-gen.md](.claude/agents/task-gen.md)
- [.claude/commands/create-skill.md](.claude/commands/create-skill.md)
- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/mock_websites/REWARD_SKILL.md](.claude/skills/mock_websites/REWARD_SKILL.md)
- [.claude/skills/mock_websites/SKILL.md](.claude/skills/mock_websites/SKILL.md)
- [README.md](README.md)
- [filter/benchmark_tasks.json](filter/benchmark_tasks.json)

</details>



This page provides a comprehensive reference for terms, concepts, and architectural entities specific to the **CUA-Gym** codebase. It bridges the gap between high-level domain concepts and the specific Python classes and files that implement them.

## 1. Core Concepts & Terminology

### Adversarial Co-generation
The central mechanism of CUA-Gym where a **Generator** (`setup-gen`) and a **Discriminator** (`reward-gen`) are pitted against each other to produce verified task environments. The goal is to reach a state where the reward script accurately distinguishes between the "before" and "after" states of a task without having seen the code that produced them.
*   **Implementation**: Controlled by the `orchestrator` agent [`.claude/agents/orchestrator.md:11-13`]().
*   **Loop Condition**: Agreement is reached when `reward(golden_env) == 1.0` and `reward(initial_env) == 0.0` [`.claude/agents/reward-gen.md:75-77`]().

### Dual-Environment Mode
A mandatory execution pattern where every task is processed using two isolated Virtual Machines (VMs) simultaneously. This prevents state leakage and ensures that the reward script is verifying the environment state rather than local file side-effects.
*   **initial_env**: Hosts the `initial_setup.py` and represents the starting state for an agent [`.claude/agents/orchestrator.md:19-20`]().
*   **golden_env**: Hosts the `golden_patch.py` and represents the ground-truth successful state [`.claude/agents/orchestrator.md:21-21`]().

### Information Barrier
A security constraint that prevents the `reward-gen` agent from reading the source code of `initial_setup.py` or `golden_patch.py`. This ensures the reward function is derived purely from the `task_config.json` and environmental exploration, preventing "circular verification" where the reward simply looks for what the setup script did.
*   **Implementation**: The orchestrator enforces this by placing `reward-gen` in an isolated `reward_sandbox` directory [`.claude/agents/orchestrator.md:96-108`]().

### Verified Triple
The final output of a successful pipeline run, consisting of:
1.  **Task Instruction**: Natural language query for the agent.
2.  **Executable Environment**: The `initial_setup.py` script.
3.  **Verifiable Reward**: The `reward.py` script.
*   **Storage**: Final artifacts are moved to `output/final/<task_id>/` [`.claude/agents/orchestrator.md:77-77`]().

**Sources**: [`.claude/agents/orchestrator.md:11-108`](), [`.claude/agents/reward-gen.md:38-49`](), [`.claude/agents/reward-gen.md:75-77`]()

---

## 2. Pipeline Agents

The pipeline is driven by four specialized agents defined in [`.claude/settings.json:12-29`]().

| Agent Name | Role | Primary Responsibility | Code Pointer |
| :--- | :--- | :--- | :--- |
| `task-gen` | Planner | Brainstorms task IDs, instructions, and context. | [`.claude/agents/task-gen.md:6-10`]() |
| `orchestrator` | Manager | Manages VM lifecycles and the adversarial loop. | [`.claude/agents/orchestrator.md:6-13`]() |
| `setup-gen` | Generator | Writes `initial_setup.py` and `golden_patch.py`. | [`.claude/agents/setup-gen.md:9-16`]() |
| `reward-gen` | Discriminator | Writes `reward.py` and the `REVIEW.md` verdict. | [`.claude/agents/reward-gen.md:9-17`]() |

**Sources**: [`.claude/settings.json:12-29`](), [`.claude/agents/task-gen.md:6-10`](), [`.claude/agents/orchestrator.md:6-13`](), [`.claude/agents/setup-gen.md:9-16`](), [`.claude/agents/reward-gen.md:9-17`]()

---

## 3. Data Flow and Entity Mapping

The following diagram illustrates how natural language task descriptions are transformed into code entities across isolated environments.

### Task Synthesis to Environment Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g. 'Generate Calc tasks')"]
        TaskSpec["task_config.json (Instruction + Context)"]
    end

    subgraph "Code Entity Space (Local)"
        TaskGenAgent[".claude/agents/task-gen.md"]
        OrchestratorAgent[".claude/agents/orchestrator.md"]
        SetupGenAgent[".claude/agents/setup-gen.md"]
        RewardGenAgent[".claude/agents/reward-gen.md"]
    end

    subgraph "Remote VM Space (Aliyun ECS)"
        subgraph "initial_env"
            InitialSetup["initial_setup.py"]
            InitialArtifact["/home/user/task.xlsx"]
        end
        subgraph "golden_env"
            GoldenPatch["golden_patch.py"]
            GoldenArtifact["/home/user/task.xlsx"]
        end
    end

    UserPrompt --> TaskGenAgent
    TaskGenAgent --> TaskSpec
    TaskSpec --> OrchestratorAgent
    OrchestratorAgent --> SetupGenAgent
    OrchestratorAgent --> RewardGenAgent
    SetupGenAgent --> InitialSetup
    SetupGenAgent --> GoldenPatch
    InitialSetup -- "executes on" --> InitialArtifact
    GoldenPatch -- "executes on" --> GoldenArtifact
```
**Sources**: [`.claude/agents/orchestrator.md:19-21`](), [`.claude/agents/orchestrator.md:83-90`](), [`.claude/agents/setup-gen.md:11-14`]()

---

## 4. Domain Concepts (Skills)

### SKILL.md
A knowledge base file located in `.claude/skills/<domain>/` that provides domain-specific Python patterns for creating and verifying files.
*   **Audience**: Consumed by `setup-gen` (for creation) and `reward-gen` (for verification) [`.claude/commands/create-skill.md:17-19`]().
*   **Sections**: Contains "Creating & Writing Files", "Reading & Verifying Files", and "Bitter Lessons" [`.claude/commands/create-skill.md:114-135`]().

### Bitter Lessons
A specific section in a `SKILL.md` documenting non-obvious API behaviors, silent failures, or format quirks (e.g., how LibreOffice handles hidden sheets or how VLC requires specific environment variables) [`.claude/commands/create-skill.md:21-21`]().

### Mock Website State API
A unified HTTP interface used by the 94 mock web applications in CUA-Gym-Hub.
*   **sid (Session ID)**: A UUID that isolates environment state for parallel workers [`.claude/skills/mock_websites/SKILL.md:125-145`]().
*   **State Injection**: The `/post` endpoint allows `setup-gen` to inject JSON state into the mock [`.claude/skills/mock_websites/SKILL.md:45-51`]().
*   **State Inspection**: The `/go` endpoint allows `reward-gen` to retrieve `initial_state`, `current_state`, and `state_diff` [`.claude/skills/mock_websites/SKILL.md:55-68`]().

**Sources**: [`.claude/commands/create-skill.md:17-135`](), [`.claude/skills/mock_websites/SKILL.md:45-145`]()

---

## 5. Verification & Filtering Entities

### REVIEW.md
A structured feedback file written by `reward-gen` that signals the outcome of a verification round.
*   **Verdicts**: Can be `PASS` or `FAIL` [`.claude/agents/reward-gen.md:15-17`]().
*   **Feedback**: If `FAIL`, contains actionable instructions for `setup-gen` to fix the scripts [`.claude/agents/setup-gen.md:16-16`]().

### LLM-as-Judge
A mechanism for verifying subjective or semantic task components (e.g., "is this email professional?").
*   **Constraint**: Programmatic checks must constitute ≥ 60% of the score [`.claude/agents/reward-gen.md:128-128`]().
*   **Helper**: Invoked via `call_llm_judge` from the pre-deployed `reward_judge.py` on the VM [`.claude/agents/reward-gen.md:140-144`]().

### Majority-Vote Filter
A post-processing step where multiple LLM "critics" vote on the quality of a generated task.
*   **Verdicts**: `keep`, `modify_query`, or `reject` [`filter/benchmark_tasks.json:2-25`]().
*   **Severity**: Tasks are tagged with severity levels `P0` (fatal) to `P3` (minor) [`filter/benchmark_tasks.json:2-25`]().

### Verification Flow Diagram
```mermaid
graph LR
    subgraph "Adversarial Verification"
        RewardScript["reward.py"]
        InitialEnv["initial_env"]
        GoldenEnv["golden_env"]
        Verdict["REVIEW.md"]
    end

    subgraph "Quality Filtering"
        FinalArtifacts["output/final/"]
        MVFilter["majority_vote_filter.py"]
        Critic["Critic LLM (GPT-4o)"]
        Dataset["Final Dataset"]
    end

    RewardScript -- "runs on" --> InitialEnv
    RewardScript -- "runs on" --> GoldenEnv
    InitialEnv & GoldenEnv -- "outputs REWARD: X.X" --> Verdict
    Verdict -- "if PASS" --> FinalArtifacts
    FinalArtifacts --> MVFilter
    MVFilter -- "calls" --> Critic
    Critic -- "Vote (Keep/Reject)" --> Dataset
```
**Sources**: [`.claude/agents/reward-gen.md:75-77`](), [`.claude/agents/reward-gen.md:90-90`](), [`filter/benchmark_tasks.json:2-25`](), [`README.md:43-43`]()

---

## 6. Infrastructure Terms

### env_cli.py
The command-line interface for managing VM environments. It supports `create`, `delete`, and `execute` commands [`.claude/agents/orchestrator.md:181-190`]().

### batch_orchestrator.py
The script used to run the orchestrator agent across a full JSON file of tasks in parallel [`.claude/agents/orchestrator.md:57-59`]().

### GUI-Ready State
A requirement for `initial_setup.py` to not only create files but also launch the target application with the file open, ensuring the VM is ready for a human or agent to use immediately [`.claude/agents/setup-gen.md:121-131`]().

**Sources**: [`.claude/agents/orchestrator.md:57-190`](), [`.claude/agents/setup-gen.md:121-131`]()