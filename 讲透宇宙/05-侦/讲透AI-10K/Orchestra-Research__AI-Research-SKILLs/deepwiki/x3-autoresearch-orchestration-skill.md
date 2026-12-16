<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Autoresearch Orchestration Skill · fetched 2026-11-19 -->

# Autoresearch Orchestration Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0-autoresearch-skill/SKILL.md](0-autoresearch-skill/SKILL.md)
- [0-autoresearch-skill/references/agent-continuity.md](0-autoresearch-skill/references/agent-continuity.md)
- [0-autoresearch-skill/references/progress-reporting.md](0-autoresearch-skill/references/progress-reporting.md)
- [0-autoresearch-skill/references/skill-routing.md](0-autoresearch-skill/references/skill-routing.md)
- [0-autoresearch-skill/templates/findings.md](0-autoresearch-skill/templates/findings.md)
- [0-autoresearch-skill/templates/progress-presentation.html](0-autoresearch-skill/templates/progress-presentation.html)
- [0-autoresearch-skill/templates/research-log.md](0-autoresearch-skill/templates/research-log.md)
- [0-autoresearch-skill/templates/research-state.yaml](0-autoresearch-skill/templates/research-state.yaml)
- [demos/autoresearch-norm-heterogeneity/README.md](demos/autoresearch-norm-heterogeneity/README.md)
- [demos/autoresearch-norm-heterogeneity/norm-heterogeneity-lora-brittleness.pdf](demos/autoresearch-norm-heterogeneity/norm-heterogeneity-lora-brittleness.pdf)
- [demos/autoresearch-rl-brain-scan/README.md](demos/autoresearch-rl-brain-scan/README.md)
- [demos/autoresearch-rl-brain-scan/rl_algorithm_brain_scan.pdf](demos/autoresearch-rl-brain-scan/rl_algorithm_brain_scan.pdf)

</details>



The `0-autoresearch-skill` is designed to orchestrate end-to-end autonomous AI research projects. Its core purpose is to manage the full research lifecycle, from literature review and hypothesis generation to experiment execution, synthesis of findings, and final paper writing. It achieves this through a two-loop architecture, structured state management, continuous agent operation, and intelligent routing to domain-specific skills. This page details its implementation, data flow, and key operational aspects.

Sources:
- [0-autoresearch-skill/SKILL.md:2-7]()

## Purpose and Scope

The `autoresearch` skill acts as a research project manager, not a domain expert. It orchestrates the research process, delegating specific tasks to specialized domain skills. It is designed for fully autonomous operation, making decisions and progressing research without constant human intervention, while frequently reporting progress. This skill is ideal for initiating new research projects, conducting autonomous experiments, or managing complex multi-hypothesis research efforts.

Sources:
- [0-autoresearch-skill/SKILL.md:12-17]()

## Two-Loop Architecture

The core of the `autoresearch` skill is its two-loop architecture, which provides a rhythmic structure for both focused experimentation and reflective synthesis.

```mermaid
graph TD
    A[BOOTSTRAP: Scope Question, Search Literature, Form Initial Hypotheses] --> B(INNER LOOP: Pick Hypothesis, Experiment, Measure, Record, Learn, Next)
    B --> C{Enough Inner Loop Results?};
    C -- Yes --> D(OUTER LOOP: Review Results, Find Patterns, Update findings.md, New Hypotheses, Decide Direction)
    C -- No --> B;
    D --> B;
    D --> E[FINALIZE: Write Paper, Final Presentation, Archive];
```
**Diagram: Two-Loop Research Architecture**

Sources:
- [0-autoresearch-skill/SKILL.md:60-79]()

### Inner Loop

The inner loop focuses on rapid, autonomous experiment iterations with clear, measurable outcomes. Its goal is to run constrained experiments, such as optimizing a benchmark or testing mechanistic hypotheses. This loop is designed for speed and efficiency in generating experimental data.

Sources:
- [0-autoresearch-skill/SKILL.md:69-71]()
- [0-autoresearch-skill/SKILL.md:81]()

### Outer Loop

The outer loop is periodic and reflective. It synthesizes results from multiple inner loop experiments, identifies patterns, updates the `findings.md` document, generates new hypotheses, and steers the overall research direction. This is where novel insights and a deeper understanding of the research problem emerge. The agent's judgment determines the rhythm of transitioning between inner and outer loops, typically after 5-10 experiments or when significant patterns are observed.

Sources:
- [0-autoresearch-skill/SKILL.md:73-75]()
- [0-autoresearch-skill/SKILL.md:81-84]()

### Research is Non-Linear

The two-loop structure is a rhythm, not a rigid sequence. The agent can return to literature, brainstorm new ideas using `21-research-ideation` skills, or even pivot the research question entirely at any point if new findings warrant it. This flexibility acknowledges the iterative and often unpredictable nature of real-world research.

Sources:
- [0-autoresearch-skill/SKILL.md:86-94]()

## Research State Management: `research-state.yaml`

The `research-state.yaml` file is central to tracking the project's progress and maintaining continuity across agent operations. It stores machine-readable state information, including project details, literature references, hypotheses, experiment metrics, and outer loop cycle information. This file is updated after every experiment and reflection, serving as the ground truth for the agent's memory.

Sources:
- [0-autoresearch-skill/templates/research-state.yaml:1-57]()
- [0-autoresearch-skill/references/agent-continuity.md:89-90]()

### `research-state.yaml` Structure

The `research-state.yaml` file is structured into several key sections:

- `project`: General project information like title, research question, status, start date, and domain.
- `literature`: Tracks key papers, open problems, and evidence gaps identified from literature reviews.
- `hypotheses`: A list of all hypotheses, each with an ID, statement, status (pending, active, supported, refuted, inconclusive), motivation, parent hypothesis, and priority.
- `experiments`: Details about the experimental process, including the proxy metric being optimized, baseline and best achieved values, total runs, and a trajectory of individual experiment runs with their metrics and changes.
- `outer_loop`: Tracks the number of outer loop reflections, the last direction taken (deepen, broaden, pivot, conclude), and a brief summary of the last reflection decision.
- `workspace`: Paths to key project directories and files, ensuring the agent can locate necessary resources.

```yaml
project:
  title: "Example Research Project"
  question: "What causes LoRA fine-tuning brittleness?"
  status: active
  started: "2026-01-01"
  domain: "LLM Fine-tuning"

literature:
  key_papers:
    - id: "liu2025superposition"
      title: "Superposition Yields Robust Neural Scaling"
      authors: "Liu et al."
      year: 2025
      relevance: "Proves ETF structure in LM heads"
  open_problems:
    - "Connection between ETF and LoRA brittleness"

hypotheses:
  - id: H1
    statement: "ETF crystallization drives LoRA fine-tuning brittleness."
    status: refuted
    motivation: "Recent papers suggest ETF structure in overtrained models."
    parent: null
    priority: high
  - id: H2
    statement: "Embedding norm heterogeneity predicts LoRA fine-tuning difficulty."
    status: supported
    motivation: "H1 was refuted, observed high variance in embedding norms."
    parent: null
    priority: high

experiments:
  proxy_metric: "Fine-tunability (lower is better)"
  baseline_value: 0.5
  best_value: 0.1
  total_runs: 15
  trajectory:
    - run_id: "run_001"
      hypothesis: "H1"
      metric_value: 0.48
      delta: -0.02
      wall_time_min: 30
      change_summary: "Initial LoRA run, no ETF correlation."
      timestamp: "2026-01-02T10:00:00Z"
    - run_id: "run_010"
      hypothesis: "H2"
      metric_value: 0.15
      delta: -0.33
      wall_time_min: 45
      change_summary: "Equalizing norms significantly improved fine-tunability."
      timestamp: "2026-01-05T14:30:00Z"

outer_loop:
  cycle: 2
  last_direction: pivot
  last_reflection: "Refuted H1, pivoted to H2 based on norm heterogeneity."

workspace:
  findings: "findings.md"
  log: "research-log.md"
  literature_dir: "literature/"
  experiments_dir: "experiments/"
  to_human_dir: "to_human/"
  paper_dir: "paper/"
```
**Code Snippet: Example `research-state.yaml`**

Sources:
- [0-autoresearch-skill/templates/research-state.yaml:1-57]()

## Agent Continuity: `/loop` and Cron Jobs

Autonomous research requires continuous operation. The `autoresearch` skill ensures agent continuity through platform-specific mechanisms: `/loop` for Claude Code and cron jobs for OpenClaw. This "wall-clock loop" is distinct from the research inner/outer loops and serves as a fixed-interval prompt injection to keep the agent active.

Sources:
- [0-autoresearch-skill/references/agent-continuity.md:1-10]()

### Claude Code: `/loop`

For Claude Code, the agent initiates continuity by running the `/loop` command with a specified interval (e.g., 20 minutes) and a directive message.

```
/loop 20m Continue autoresearch. Read research-state.yaml and findings.md. Check: is the current experiment done? Are there errors? Is progress stalling? If everything is on track, keep working. If something is wrong, step back and fix it. Never idle.
```

On each tick, the agent:
1. Reads `research-state.yaml` and `findings.md` to recall its current state.
2. Checks the health of ongoing experiments (e.g., errors, stalling progress).
3. Continues its current task if on track.
4. Diagnoses and fixes issues if stuck or broken.
5. Initiates the next task if idle.

The `/loop` message is a nudge, not a phase boundary. If a task spans multiple ticks, the agent simply continues. Context recovery relies on the updated `research-state.yaml` and `findings.md`.

Sources:
- [0-autoresearch-skill/references/agent-continuity.md:11-41]()

### OpenClaw: Cron Job

For OpenClaw, a cron job is set up to achieve similar continuous operation. This involves using the `cron.add` tool to create a recurring job bound to the current chat session.

```json
{
  "name": "autoresearch-loop",
  "schedule": { "kind": "every", "everyMs": 1200000 },
  "sessionTarget": "current",
  "payload": {
    "kind": "agentTurn",
    "message": "Continue autoresearch. Read research-state.yaml and findings.md. Check: is the current experiment done? Are there errors? Is progress stalling? If everything is on track, keep working. If something is wrong, step back and fix it. Never idle."
  }
}
```

Key details for OpenClaw:
- `sessionTarget: "current"` ensures conversation context is maintained.
- `everyMs: 1200000` sets the interval to 20 minutes.
- Workspace files (`research-state.yaml`, `findings.md`, `research-log.md`) serve as memory between cron ticks.

Sources:
- [0-autoresearch-skill/references/agent-continuity.md:43-73]()

### Workspace Files as Memory

Regardless of the platform, the workspace files are the agent's primary memory:

| File | Purpose | Update Frequency |
|---|---|---|
| `research-state.yaml` | Machine-readable state | After every experiment and reflection |
| `research-log.md` | Decision timeline | After every significant action |
| `findings.md` | Narrative understanding + project memory | After every outer loop |
| `experiments/*/results/` | Raw experimental data | After every experiment |

Sources:
- [0-autoresearch-skill/references/agent-continuity.md:84-93]()

## Skill Routing

The `autoresearch` skill orchestrates, while domain-specific skills execute. When a particular research activity arises, the agent consults a routing map to identify and invoke the appropriate skill. This ensures that specialized tasks are handled by the most capable tools. The `SKILL.md` of each domain skill provides detailed workflows and examples.

```mermaid
graph TD
    A[Autoresearch Orchestrator] --> B{Research Task};
    B -- "Data Processing" --> C["Ray Data (05-data-processing/ray-data/)"];
    B -- "Model Training" --> D["LitGPT (01-model-architecture/litgpt/)"];
    B -- "Fine-tuning" --> E["TRL (06-post-training/trl/)"];
    B -- "Interpretability" --> F["TransformerLens (04-mechanistic-interpretability/transformerlens/)"];
    B -- "Evaluation" --> G["lm-evaluation-harness (11-evaluation/lm-eval-harness/)"];
    B -- "Paper Writing" --> H["ML Paper Writing (20-ml-paper-writing/)"];
    B -- "Research Ideation" --> I["Brainstorming Research Ideas (21-research-ideation/)"];
    B -- "Progress Reporting" --> J["Progress Reporting Templates"];
```
**Diagram: Autoresearch Skill Routing**

Sources:
- [0-autoresearch-skill/references/skill-routing.md:1-9]()

### Example Routing Map

The `skill-routing.md` reference provides a comprehensive map from research tasks to specific skills and their locations.

| Task | Skill | Location |
|---|---|---|
| Large-scale data processing | Ray Data | `05-data-processing/ray-data/` |
| Large-scale pretraining | Megatron-Core | `01-model-architecture/megatron-core/` |
| Multi-method fine-tuning | Axolotl | `03-fine-tuning/axolotl/` |
| PPO, DPO, SFT pipelines | TRL | `06-post-training/trl/` |
| Transformer circuit analysis | TransformerLens | `04-mechanistic-interpretability/transformerlens/` |
| ZeRO optimization | DeepSpeed | `08-distributed-training/deepspeed/` |
| Standard LLM benchmarks | lm-evaluation-harness | `11-evaluation/lm-eval-harness/` |
| High-throughput serving | vLLM | `12-inference-serving/vllm/` |
| Full experiment tracking | Weights & Biases | `13-mlops/wandb/` |
| Efficient attention | Flash Attention | `10-optimization/flash-attention/` |
| Constitutional AI training | Constitutional AI | `07-safety-alignment/constitutional-ai/` |
| Serverless GPU compute | Modal | `09-infrastructure/modal/` |
| Agent pipelines | LangChain | `14-agents/langchain/` |
| Prompt optimization | DSPy | `16-prompt-engineering/dspy/` |
| Vision-language models | CLIP | `18-multimodal/clip/` |
| LLM tracing and debugging | LangSmith | `17-observability/langsmith/` |
| Mixture of Experts training | MoE Training | `19-emerging-techniques/moe-training/` |
| ML Paper Writing | ml-paper-writing | `20-ml-paper-writing/` |
| Research Ideation | brainstorming-research-ideas | `21-research-ideation/` |

Sources:
- [0-autoresearch-skill/references/skill-routing.md:10-166]()

## Progress Reporting Templates

The `autoresearch` skill emphasizes frequent and compelling progress reporting to the human user. This is achieved through structured research presentations, often generated as HTML or PDF documents.

Sources:
- [0-autoresearch-skill/SKILL.md:16-17]()
- [0-autoresearch-skill/references/progress-reporting.md:1-5]()

### When to Report

The agent decides when progress is meaningful enough to report, typically after:
- An outer loop reflection identifies a significant pattern.
- The optimization trajectory shows sustained improvement.
- A pivot in research direction.
- Requesting human input on major decisions.
- Concluding the research before paper writing.

Sources:
- [0-autoresearch-skill/references/progress-reporting.md:6-13]()

### What Makes a Good Research Presentation

A good report tells a story, shows rather than just tells (with plots and tables), is selective in highlighting findings, and ends with a clear direction for next steps.

Sources:
- [0-autoresearch-skill/references/progress-reporting.md:17-25]()

### Recommended Sections

Presentations typically include:
1.  **Research Question and Motivation**: What is being investigated and why.
2.  **Approach**: The methodology, including the two-loop architecture.
3.  **Optimization Trajectory (The Karpathy Plot)**: A visual representation of metric improvement over experiments, often the most compelling visual.
4.  **Key Findings**: 2-3 most significant results with supporting evidence.
5.  **What We Tried (Decision Map)**: A selective view of the hypothesis tree and reasoning.
6.  **Current Understanding**: The narrative from `findings.md`.
7.  **Next Steps**: Planned experiments and open questions.

Sources:
- [0-autoresearch-skill/references/progress-reporting.md:26-63]()

### The Optimization Trajectory Plot

This is a signature visual, showing metric improvement over experiments. The skill provides a minimal Python function to generate an SVG plot without external dependencies.

```python
def generate_trajectory_svg(trajectory_data, width=800, height=400):
    """Generate an SVG optimization trajectory chart.

    trajectory_data: list of {"run": int, "metric": float, "label": str}
    """
    # ... (SVG generation logic) ...
    return svg
```

Sources:
- [0-autoresearch-skill/references/progress-reporting.md:64-128]()

### HTML Presentation Template

The `templates/progress-presentation.html` file serves as a starting point for generating these reports. It provides dark-themed styling, responsive layout, and section scaffolding.

Sources:
- [0-autoresearch-skill/templates/progress-presentation.html:1-306]()
- [0-autoresearch-skill/references/progress-reporting.md:130-139]()

For Claude Code, the agent can `open` the generated HTML file. For OpenClaw, a PDF version is generated and sent to the user via external channels.

Sources:
- [0-autoresearch-skill/references/progress-reporting.md:141-154]()

## Workspace Structure

The `autoresearch` skill establishes a structured workspace to organize research artifacts.

```
{project}/
├── research-state.yaml       # Central state tracking
├── research-log.md           # Decision timeline
├── findings.md               # Evolving narrative synthesis
├── literature/               # Papers, survey notes
├── src/                      # Reusable code (utils, plotting, shared modules)
├── data/                     # Raw result data (CSVs, JSONs, checkpoints)
├── experiments/              # Per-hypothesis work
│   └── {hypothesis-slug}/
│       ├── protocol.md       # What, why, and prediction
│       ├── code/             # Experiment-specific code
│       ├── results/          # Raw outputs, metrics, logs
│       └── analysis.md       # What we learned
├── to_human/                 # Progress presentations and reports for human review
└── paper/                    # Final paper (via ml-paper-writing)
```
**Diagram: Autoresearch Workspace Structure**

Key directories:
- `src/`: For reusable code components.
- `data/`: For structured storage of raw experimental data.
- `experiments/`: Organized by hypothesis, containing experiment-specific details.
- `to_human/`: Stores progress reports and presentations.
- `paper/`: For the final research paper.

Sources:
- [0-autoresearch-skill/SKILL.md:38-53]()

## Demos

The `autoresearch` skill has been demonstrated in several complex research scenarios:

### RL Algorithm Brain Scan

This demo showcased the agent autonomously investigating how RL alignment algorithms affect model internals.
- **Skills Used**: `Autoresearch`, `ML Paper Writing`, `GRPO RL Training`, `TRL`, `SAELens`, `TransformerLens`.
- **Key Findings**: DPO is a rank-1 perturbation, online RL preserves structure, and DPO creates a "concentrated perturbation cascade."
- **Significance**: Demonstrated the two-loop architecture's ability to run experiments and synthesize mechanistic understanding.

Sources:
- [demos/autoresearch-rl-brain-scan/README.md:1-33]()
- [demos/autoresearch-rl-brain-scan/rl_algorithm_brain_scan.pdf:1-31]()

### Embedding Norm Heterogeneity Drives LoRA Fine-Tuning Brittleness

This demo involved the agent discovering a novel causal factor for LoRA fine-tuning brittleness.
- **Skills Used**: `Autoresearch`, `ML Paper Writing`, `Research Ideation`.
- **Key Findings**: ETF overlap does not predict fine-tuning difficulty; instead, embedding norm heterogeneity is the causal predictor. Equalizing norms improves fine-tunability.
- **Significance**: Highlighted the agent's ability to pivot research direction based on null results, leading to stronger findings.

Sources:
- [demos/autoresearch-norm-heterogeneity/README.md:1-31]()
- [demos/autoresearch-norm-heterogeneity/norm-heterogeneity-lora-brittleness.pdf:1-48]()

---

