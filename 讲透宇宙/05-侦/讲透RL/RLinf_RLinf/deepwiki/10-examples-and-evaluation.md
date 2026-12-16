<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 10 Examples and Evaluation · fetched 2026-11-13 -->

# Examples and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/embodied/robodojo.rst](docs/source-en/rst_source/examples/embodied/robodojo.rst)
- [docs/source-en/rst_source/examples/simulators_index.rst](docs/source-en/rst_source/examples/simulators_index.rst)
- [docs/source-zh/rst_source/examples/embodied/robodojo.rst](docs/source-zh/rst_source/examples/embodied/robodojo.rst)
- [docs/source-zh/rst_source/examples/simulators_index.rst](docs/source-zh/rst_source/examples/simulators_index.rst)
- [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml](evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml)
- [evaluations/run_eval.sh](evaluations/run_eval.sh)
- [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml](examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml)
- [requirements/embodied/envs/robodojo-override.txt](requirements/embodied/envs/robodojo-override.txt)
- [rlinf/envs/__init__.py](rlinf/envs/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of concrete experiments, multi-domain benchmark evaluations, and validation toolkits supported by RLinf. As a parent page, it outlines the execution pipelines for both embodied robotic control and agentic reasoning workloads, linking to dedicated child pages for deep technical specifications.

For detailed guides, see the child pages:
- **[Embodied AI Examples](#10.1)** — LIBERO, ManiSkill, MetaWorld/CALVIN, RoboTwin, RoboDojo, sim-real co-training, real-world robot control, and world model training.
- **[Agentic AI Examples](#10.2)** — Math reasoning with GRPO, online coding RL, multi-agent collaboration, and AgentLightning integration.
- **[Evaluation and Metrics](#10.3)** — Evaluation protocols, metric logging, video recording, benchmark reproduction, `evaluations/` scripts, and LeRobot toolkits.

---

## 1. Experiment Overview and Execution Flow

RLinf organizes workloads into unified distributed execution graphs parsed via Hydra configurations and launched through shell entrypoints like `evaluations/run_eval.sh` [evaluations/run_eval.sh:61-82](). Environment selection and simulator registration are managed centrally through `SupportedEnvType` in `rlinf/envs/__init__.py` [rlinf/envs/__init__.py:25-49]().

### From Natural Language Specification to Code Entities (Embodied)

The following diagram bridges high-level user prompts and Hydra configuration defaults to the concrete runner, worker, and environment classes instantiated during embodied evaluations and rollouts.

**Embodied Task-to-Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        Task[""Evaluate Pi_05 on RoboDojo""]
        Config[""evaluations/run_eval.sh / Hydra YAML""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        Runner[""EmbodiedEvalRunner / EmbodiedRunner""]
        EnvClass[""RoboDojoEnv / ManiskillEnv / LiberoEnv""]
        RolloutWorker[""MultiStepRolloutWorker""]
        ModelManager[""HuggingFace / ApxInf Rollout Backend""]
    end

    Task --> Config
    Config --> Runner
    Runner --> EnvClass
    Runner --> RolloutWorker
    RolloutWorker --> ModelManager
```
Sources: [evaluations/run_eval.sh:61-82](), [rlinf/envs/__init__.py:25-49](), [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml:1-25]()

---

## 2. Embodied AI Examples

Embodied AI workloads support a wide range of physics simulators and benchmark environments mapped in `SupportedEnvType` [rlinf/envs/__init__.py:25-49](), including ManiSkill, LIBERO, RoboTwin, RoboDojo, MetaWorld, CALVIN, and IsaacLab. Configurations such as `examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml` define task-specific horizons, action dimensions, and asset paths [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml:1-49]().

Execution is coordinated via evaluation scripts that set up EGL rendering contexts and dispatch jobs according to target benchmarks [evaluations/run_eval.sh:13-59](). For comprehensive walkthroughs of simulator setups, VLA policy integration (`OpenVLA`, `π₀ / π₀.₅`, `GR00T`), and real-world control scripts, see **[Embodied AI Examples](#10.1)**.

Sources: [evaluations/run_eval.sh:13-59](), [rlinf/envs/__init__.py:25-49](), [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml:1-49]()

---

## 3. Agentic AI Examples

Agentic workflows combine large language model reasoning runners with tool-use servers and reinforcement learning algorithms like GRPO. These experiments leverage specialized actor-critic coordination loops to optimize multi-step reasoning tasks and online coding benchmarks.

### From Natural Language Specification to Code Entities (Agentic)

The following diagram maps high-level agentic task specifications to the corresponding distributed reasoning runners and rollout worker classes.

**Agentic Task-to-Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        AgentTask[""Run GRPO Math Reasoning / AgentLightning""]
        AgentConfig[""Hydra Reasoning YAML / Prompt Config""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        ReasonRunner[""ReasoningRunner / AgentRunner""]
        SglWorker[""SGLang / vLLM Rollout Worker""]
        AgentWorker[""AgentLightning Calc-X Integration""]
        ModelManager[""FSDPModelManager / MegatronModelManager""]
    end

    AgentTask --> AgentConfig
    AgentConfig --> ReasonRunner
    ReasonRunner --> SglWorker
    ReasonRunner --> AgentWorker
    ReasonRunner --> ModelManager
```
Sources: [README.md:54]()

For details on math reasoning pipelines, multi-agent frameworks, and AgentLightning integration, see **[Agentic AI Examples](#10.2)**.

Sources: [README.md:54]()

---

## 4. Evaluation, Parity Testing, and Metrics

RLinf provides structured evaluation protocols via configuration files like `evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml` [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml:1-40](). The `evaluations/run_eval.sh` script infers benchmark requirements, initializes simulation backends using `setup_sim_env()`, and executes evaluations across test suites [evaluations/run_eval.sh:38-82]().

Metrics, success rates, and trajectory artifacts are logged systematically to support regression tracking and comparison against established baselines. For complete details on evaluation scripts, metric logging, and benchmark reproduction, see **[Evaluation and Metrics](#10.3)**.

Sources: [evaluations/run_eval.sh:38-82](), [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml:1-40]()

---

