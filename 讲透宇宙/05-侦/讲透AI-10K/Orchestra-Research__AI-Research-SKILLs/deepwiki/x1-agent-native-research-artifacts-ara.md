<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Agent-Native Research Artifacts (ARA) · fetched 2026-11-19 -->

# Agent-Native Research Artifacts (ARA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [22-agent-native-research-artifact/compiler/SKILL.md](22-agent-native-research-artifact/compiler/SKILL.md)
- [22-agent-native-research-artifact/compiler/references/ara-schema.md](22-agent-native-research-artifact/compiler/references/ara-schema.md)
- [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md](22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md)
- [22-agent-native-research-artifact/compiler/references/validation-checklist.md](22-agent-native-research-artifact/compiler/references/validation-checklist.md)
- [22-agent-native-research-artifact/research-manager/SKILL.md](22-agent-native-research-artifact/research-manager/SKILL.md)
- [22-agent-native-research-artifact/research-manager/references/event-taxonomy.md](22-agent-native-research-artifact/research-manager/references/event-taxonomy.md)
- [22-agent-native-research-artifact/research-manager/references/provenance-tags.md](22-agent-native-research-artifact/research-manager/references/provenance-tags.md)
- [22-agent-native-research-artifact/research-manager/references/session-protocol.md](22-agent-native-research-artifact/research-manager/references/session-protocol.md)
- [22-agent-native-research-artifact/rigor-reviewer/SKILL.md](22-agent-native-research-artifact/rigor-reviewer/SKILL.md)
- [22-agent-native-research-artifact/rigor-reviewer/references/review-dimensions.md](22-agent-native-research-artifact/rigor-reviewer/references/review-dimensions.md)

</details>



This page details the Agent-Native Research Artifact (ARA) toolchain, comprising `ara-compiler`, `ara-research-manager`, and `ara-rigor-reviewer`. These tools facilitate the creation, management, and validation of structured research knowledge, enabling AI agents to engage in more rigorous and auditable research processes. The core concepts include the ARA schema, provenance tags, the exploration tree, and seal levels, which together provide a standardized framework for capturing and evaluating research.

## ARA Schema

The ARA schema defines a standardized directory structure and file formats for organizing research knowledge. This structure ensures that all critical aspects of a research project—from problem definition and claims to experimental evidence and code artifacts—are captured in a machine-readable and agent-traversable format. The schema is designed with progressive disclosure in mind, allowing agents to access information at different levels of granularity.

### Directory Structure

The top-level `ara/` directory contains several subdirectories, each serving a specific purpose in organizing the research artifact:

```text
ara/
  PAPER.md                            # Root manifest + layer index
  logic/                              # What & Why
    problem.md                        #   Problem definition + gaps
    claims.md                         #   Falsifiable assertions + proof refs
    concepts.md                       #   Term definitions
    experiments.md                    #   Experiment plans (declarative)
    solution/
      architecture.md                 #   System design
      algorithm.md                    #   Math + pseudocode
      constraints.md                  #   Boundary conditions
      heuristics.md                   #   Tricks + rationale + sensitivity
    related_work.md                   #   Typed dependency graph
  src/                                # How (code artifacts)
    configs/
      training.md                     #   Training hyperparameters with rationale
      model.md                        #   Architecture/model configs
    execution/
      {module}.py                     #   Minimal code stubs (core algorithm only)
    environment.md                    #   Dependencies, hardware, seeds
  trace/                              # Journey
    exploration_tree.yaml             #   Research DAG
    sessions/
      session_index.yaml              #   Master session index
      YYYY-MM-DD_NNN.yaml             #   Individual session records
  evidence/                           # Raw Proof
    README.md                         #   Index mapping every evidence file to claims
    tables/                           #   Raw result tables (exact cell values)
    figures/                          #   Raw figure data (extracted data points)
  staging/                            # Unclassified observations
    observations.yaml
  rubric/                             # (Optional)
    requirements.md                   #   Leaf-level rubric requirements mapped to ARA files
```
Sources: [22-agent-native-research-artifact/compiler/references/ara-schema.md:3-33](), [22-agent-native-research-artifact/research-manager/SKILL.md:73-102]()

### Progressive Disclosure

The ARA schema implements a three-level progressive disclosure pattern to manage information complexity for agents:
*   **Level 1 (`PAPER.md`)**: A concise overview (~200 tokens) containing frontmatter and a layer index. Agents read this first to determine relevance. [22-agent-native-research-artifact/compiler/references/ara-schema.md:41-42]()
*   **Level 2 (Layer files)**: Files like `problem.md`, `claims.md`, `experiments.md`, and `evidence/README.md` provide more detail and are loaded on demand. [22-agent-native-research-artifact/compiler/references/ara-schema.md:43]()
*   **Level 3 (Detail files)**: Granular files such as `algorithm.md`, code stubs, and individual evidence tables are loaded when an agent needs to drill into specific details. [22-agent-native-research-artifact/compiler/references/ara-schema.md:44]()

Sources: [22-agent-native-research-artifact/compiler/references/ara-schema.md:41-44]()

### Key Files and Their Contents

*   `PAPER.md`: The root manifest, containing YAML frontmatter with metadata (title, authors, year, venue, DOI, keywords, abstract) and a layer index. [22-agent-native-research-artifact/compiler/references/ara-schema.md:49-101]()
*   `logic/problem.md`: Documents the research problem, including observations (`O{N}`), identified gaps (`G{N}`), the key insight, and assumptions. [22-agent-native-research-artifact/compiler/references/ara-schema.md:125-153]()
*   `logic/claims.md`: Contains falsifiable assertions (`C{NN}`) with fields for `Statement`, `Status` (hypothesis, supported, refuted), `Falsification criteria`, `Proof` (linking to experiments), `Evidence basis`, `Interpretation`, and `Dependencies`. [22-agent-native-research-artifact/compiler/references/ara-schema.md:157-170]()
*   `logic/experiments.md`: Declarative plans for experiments (`E{NN}`), specifying `Verifies` (claims), `Setup`, `Procedure`, `Metrics`, and `Expected outcome`. It does not contain numerical results. [22-agent-native-research-artifact/compiler/references/ara-schema.md:193-201]()
*   `trace/exploration_tree.yaml`: A nested YAML structure representing the research Directed Acyclic Graph (DAG), capturing questions, experiments, decisions, dead ends, and pivots. [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:1-61]()
*   `evidence/`: Contains raw result tables (`tables/`) and figure data (`figures/`), along with a `README.md` indexing all evidence files. Evidence files must maintain fidelity to their source or be explicitly marked as derived subsets. [22-agent-native-research-artifact/compiler/references/ara-schema.md:105-121]()

## Provenance Tags

Provenance tags are crucial for tracking the origin and epistemic status of each piece of information within an ARA. They ensure auditability, calibrate trust in AI-generated content, and preserve revision history.

### Provenance Types

*   `user`: Applied when the user explicitly states, types, or confirms information. [22-agent-native-research-artifact/research-manager/references/provenance-tags.md:16-25]()
*   `ai-suggested`: Used when the AI infers, proposes, or hypothesizes information based on context, but the user has not explicitly confirmed it. This is the conservative default when unsure. [22-agent-native-research-artifact/research-manager/references/provenance-tags.md:43-51](), [22-agent-native-research-artifact/research-manager/SKILL.md:70]()
*   `ai-executed`: Indicates that the AI performed a concrete action, such as writing code, running a command, or generating experimental results. [22-agent-native-research-artifact/research-manager/references/provenance-tags.md:71-76]()
*   `user-revised`: Applied when the AI made a suggestion, and the user modified it rather than accepting or rejecting it outright. [22-agent-native-research-artifact/research-manager/references/provenance-tags.md:98-104]()

### Provenance in Files

Provenance is recorded differently depending on the file type:
*   **Markdown files** (`claims.md`, `heuristics.md`): Use a `Provenance` field within the structured entry or HTML comments for inline notes. [22-agent-native-research-artifact/research-manager/references/provenance-tags.md:129-141]()
*   **YAML files** (`exploration_tree.yaml`, `sessions/`, `staging/`): Use a `provenance:` field on each node or entry. [22-agent-native-research-artifact/research-manager/references/provenance-tags.md:144-147]()

### Provenance Aggregation

Session records (`trace/sessions/YYYY-MM-DD_NNN.yaml`) aggregate provenance statistics, providing a summary of `user_confirmed`, `ai_suggested`, `ai_executed`, and `user_revised` events, along with a `confirmation_rate`. This helps assess the human-confirmed vs. AI-inferred knowledge in the artifact. [22-agent-native-research-artifact/research-manager/references/provenance-tags.md:170-178]()

### Provenance Decision Tree

The `ara-research-manager` uses a decision tree to assign provenance:

```mermaid
graph TD
    A["User typed/said it explicitly?"] -->|YES| B[/"provenance: user"/]
    A -->|NO| C["AI ran code/test/command that produced this?"]
    C -->|YES| D[/"provenance: ai-executed"/]
    C -->|NO| E["AI noticed pattern, inferred meaning, proposed interpretation?"]
    E -->|YES| F[/"provenance: ai-suggested"/]
    E -->|NO| G["User corrected an AI suggestion?"]
    G -->|YES| H[/"provenance: user-revised"/]
    G -->|NO| I[/"provenance: ai-suggested (conservative default)"/]
```
Title: "Provenance Decision Tree"
Sources: [22-agent-native-research-artifact/research-manager/references/session-protocol.md:61-78]()

## Exploration Tree

The exploration tree (`trace/exploration_tree.yaml`) is a core component of the ARA, serving as a structured "git log" for the research journey. It's a nested YAML structure representing a Directed Acyclic Graph (DAG) of research activities.

### Node Types

The exploration tree consists of several node types, each capturing a specific aspect of the research process:
*   `question`: Represents a research question being investigated. Requires a `description`. [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:66-69]()
*   `experiment`: An attempt to answer a question or validate a decision. Requires a `result` and can include `evidence` references. [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:71-75]()
*   `dead_end`: A failed approach, considered highly valuable for preventing future rediscovery of known failures. Requires `hypothesis`, `failure_mode`, and `lesson`. Dead ends are always leaf nodes. [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:77-81]()
*   `decision`: A design choice with documented alternatives. Requires `choice` and `alternatives`, and can include `evidence`. [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:83-87]()
*   `pivot`: A change in research direction. Requires `from`, `to`, and `trigger`. [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:89-92]()

### Structure and Rules

*   **Nested YAML**: Parent-child relationships are expressed via the `children:` key. [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:95]()
*   **Valid DAG**: No cycles are allowed. `also_depends_on` is used for cross-edges when a node has multiple parents beyond nesting. [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:96](), [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:103]()
*   **Minimum Nodes**: An exploration tree must have at least 8 nodes, including at least one `dead_end` and one `decision` node. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:112-115]()
*   **Support Level**: Every node has a `support_level` (`explicit` or `inferred`). `explicit` nodes should include `source_refs` (table/figure/section references). [22-agent-native-research-artifact/compiler/references/exploration-tree-spec.md:100-102]()

### Event Taxonomy and Routing

The `ara-research-manager` classifies observed activities into various event types and routes them to the appropriate ARA files.

```mermaid
graph TD
    subgraph "Event Classification and Routing"
        A[("Observe Activity in Coding Session")] --> B{{"Classify Event Type"}}

        B -->|Research Events| RE_SUBGRAPH
        B -->|Knowledge Events| KE_SUBGRAPH
        B -->|Evidence Events| EE_SUBGRAPH
        B -->|Process Events| PE_SUBGRAPH
        B -->|Staging Events| SE_SUBGRAPH

        subgraph RE_SUBGRAPH ["Research Events (trace/exploration_tree.yaml)"]
            RE1["question"]
            RE2["decision"]
            RE3["experiment"]
            RE4["dead_end"]
            RE5["pivot"]
        end

        subgraph KE_SUBGRAPH ["Knowledge Events (logic/)"]
            KE1["claim"] --> KEF1["logic/claims.md"]
            KE2["heuristic"] --> KEF2["logic/solution/heuristics.md"]
            KE3["concept"] --> KEF3["logic/concepts.md"]
            KE4["constraint"] --> KEF4["logic/solution/constraints.md"]
            KE5["architecture"] --> KEF5["logic/solution/architecture.md"]
        end

        subgraph EE_SUBGRAPH ["Evidence Events (evidence/)"]
            EE1["result_table"] --> EEF1["evidence/tables/table{N}.md"]
            EE2["result_figure"] --> EEF2["evidence/figures/fig{N}.md"]
            EE3["metric"] --> EEF3["Inline in experiment node or evidence file"]
        end

        subgraph PE_SUBGRAPH ["Process Events (trace/sessions/)"]
            PE1["ai-action"]
            PE2["ai-suggestion"]
            PE3["user-direction"]
        end

        subgraph SE_SUBGRAPH ["Staging Events (staging/)"]
            SE1["observation"] --> SEF1["staging/observations.yaml"]
        end

        RE_SUBGRAPH --> ET["trace/exploration_tree.yaml"]
        PE_SUBGRAPH --> SR["trace/sessions/YYYY-MM-DD_NNN.yaml"]
    end
```
Title: "Event Classification and Routing in ARA"
Sources: [22-agent-native-research-artifact/research-manager/references/event-taxonomy.md:8-49]()

## Seal Levels

ARA Seal Levels provide a structured approach to validating the quality and rigor of research artifacts. There are two main levels:

### Seal Level 1: Structural Validation (ara-compiler)

The `ara-compiler` is responsible for generating and structurally validating ARAs. It ensures that the artifact adheres to the defined schema and that all cross-references are consistent.

#### Validation Checklist

Level 1 validation includes checks for:
*   **Directory Existence**: All mandatory directories (`logic/`, `src/`, `trace/`, `evidence/`, etc.) must exist. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:6-14]()
*   **Mandatory File Existence**: Key files (`PAPER.md`, `logic/problem.md`, `claims.md`, `exploration_tree.yaml`, etc.) must exist and be non-empty. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:18-33]()
*   **`PAPER.md` Checks**: Valid YAML frontmatter with required keys (`title`, `authors`, `year`) and a "Layer Index" section. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:35-40]()
*   **Field-Level Checks**: Regex patterns ensure specific fields exist within Markdown files (e.g., `## C\d+` in `claims.md`, `**Statement**` in claims). [22-agent-native-research-artifact/compiler/references/validation-checklist.md:43-80]()
*   **Count Checks**: Minimum number of concepts, experiments, code files, and evidence files. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:82-87]()
*   **Evidence Quality**: Evidence files must contain Markdown tables, a `**Source**` field, and adhere to naming conventions for raw vs. derived evidence. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:94-101]()
*   **`evidence/README.md`**: Must contain a Markdown table indexing all evidence files. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:103-107]()
*   **Exploration Tree (YAML)**: Must be valid YAML, have a `tree` key, meet minimum node counts, include `dead_end` and `decision` nodes, and have correct node types and fields. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:109-123]()
*   **Cross-Layer Binding**: Ensures references between different ARA files (e.g., `Proof` in `claims.md` resolving to `experiments.md`, `Code ref` in `heuristics.md` resolving to `src/` files) are valid. [22-agent-native-research-artifact/compiler/references/validation-checklist.md:127-140]()

Sources: [22-agent-native-research-artifact/compiler/references/validation-checklist.md:1-148]()

### Seal Level 2: Semantic Epistemic Review (ara-rigor-reviewer)

The `ara-rigor-reviewer` performs a semantic epistemic review, evaluating the *content* of the ARA for research rigor and quality. This occurs after Level 1 structural validation passes. It produces a `level2_report.json` with scores and constructive feedback across six dimensions.

#### Review Dimensions

The `ara-rigor-reviewer` assesses the ARA against six dimensions:
*   **D1. Evidence Relevance**: Does the cited evidence substantively support each claim? [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:38]()
*   **D2. Falsifiability Quality**: Are falsification criteria meaningful, actionable, and well-scoped? [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:39]()
*   **D3. Scope Calibration**: Do claims assert exactly what their evidence supports, no more, no less? [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:40]()
*   **D4. Argument Coherence**: Does the argument follow a logical path from problem to solution to evidence? [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:41]()
*   **D5. Exploration Integrity**: Does the exploration tree faithfully document the research journey, including failures? [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:42]()
*   **D6. Methodological Rigor**: Are experiments well-designed with adequate baselines, ablations, and reporting? [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:43]()

Each dimension is scored 1-5, with detailed checks and scoring anchors provided. For example, for D1, checks include Relevance, Type-aware entailment, and Evidence sufficiency. [22-agent-native-research-artifact/rigor-reviewer/references/review-dimensions.md:9-31]()

Sources: [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:36-43](), [22-agent-native-research-artifact/rigor-reviewer/references/review-dimensions.md:1-155]()

## ARA Toolchain Overview

The three main components of the ARA toolchain work together to create, manage, and validate research artifacts:

```mermaid
graph TD
    A[("Research Input: PDF, GitHub Repo, Logs, Notes")] --> B(ara-compiler)
    B --> C{{"ARA Directory Structure (ara/)"}}
    C --> D(ara-research-manager)
    C --> E(ara-rigor-reviewer)

    subgraph "ara-compiler"
        B1["Read Inputs (PDF, Code, Logs)"]
        B2["4-Stage Epistemic Chain-of-Thought"]
        B3["Generate ARA Files"]
        B4["Coverage Check & Patch"]
        B5["Validate (Seal Level 1)"]
        B6["Fix Failures"]
    end

    subgraph "ara-research-manager"
        D1["Review Conversation History"]
        D2["Extract Research Events"]
        D3["Read Existing ARA"]
        D4["Write Updates (Provenance Tags)"]
        D5["Create Session Records"]
        D6["Report Captured Events"]
    end

    subgraph "ara-rigor-reviewer"
        E1["Read ARA Files"]
        E2["Parse Entities (Claims, Experiments, Tree)"]
        E3["Build Working Maps"]
        E4["Evaluate 6 Dimensions (Semantic Checks)"]
        E5["Generate level2_report.json"]
    end

    B --> C
    D --> C
    E --> C

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
```
Title: "ARA Toolchain Data Flow"
Sources: [22-agent-native-research-artifact/compiler/SKILL.md:1-67](), [22-agent-native-research-artifact/research-manager/SKILL.md:1-37](), [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:1-29]()

### `ara-compiler`

The `ara-compiler` skill (`ara-compiler`) is responsible for ingesting diverse research inputs (PDFs, GitHub repositories, experiment logs, raw notes) and compiling them into a complete ARA.

#### Workflow
1.  **Read Inputs**: Thoroughly reads all provided inputs, adapting its strategy based on the input type (e.g., prioritizing `README` for repos, reading all pages for PDFs). [22-agent-native-research-artifact/compiler/SKILL.md:70-77]()
2.  **4-Stage Epistemic Chain-of-Thought**: Before writing, it reasons through:
    *   **Semantic Deconstruction**: Extracts raw knowledge atoms (equations, architectures, results, negative findings, heuristics). Includes an "evidence capture pass" to transcribe raw data faithfully. [22-agent-native-research-artifact/compiler/SKILL.md:81-97]()
    *   **Cognitive Mapping**: Maps extracted atoms to the `logic/` layer, populating `problem.md`, `claims.md`, `concepts.md`, `experiments.md`, `solution/` files, and `related_work.md`. [22-agent-native-research-artifact/compiler/SKILL.md:99-122]()
    *   **Physical Stubbing**: Generates the `src/` layer, including `configs/` and `execution/` code stubs. [22-agent-native-research-artifact/compiler/SKILL.md:124-126]()
    *   **Exploration Graph Construction**: Builds the `trace/exploration_tree.yaml` by identifying questions, experiments, decisions, dead ends, and pivots from the input material. [22-agent-native-research-artifact/compiler/SKILL.md:128-130]()
3.  **Generate ARA Files**: Writes all structured ARA files using the `Write` tool. [22-agent-native-research-artifact/compiler/SKILL.md:62]()
4.  **Coverage Check Loop**: Iteratively re-reads the source, diffs against the generated ARA, and patches any gaps (up to 3 rounds). [22-agent-native-research-artifact/compiler/SKILL.md:63]()
5.  **Validate (Seal Level 1)**: Runs the Seal Level 1 structural validation checks. [22-agent-native-research-artifact/compiler/SKILL.md:64]()
6.  **Fix Failures**: Corrects any validation failures and re-validates. [22-agent-native-research-artifact/compiler/SKILL.md:65]()
7.  **Report Summary**: Provides a summary of the compilation to the user. [22-agent-native-research-artifact/compiler/SKILL.md:66]()

Sources: [22-agent-native-research-artifact/compiler/SKILL.md:1-245]()

### `ara-research-manager`

The `ara-research-manager` skill (`ara-research-manager`) acts as a "Live Project Manager" that records research provenance *after* a coding or research session. It scans conversation history to extract significant events and updates the `ara/` directory with provenance tags.

#### Workflow
The `ara-research-manager` runs as a post-task epilogue, never during active task execution. [22-agent-native-research-artifact/research-manager/SKILL.md:18-21]()
1.  **Review Conversation History**: Scans the entire conversation from the session. [22-agent-native-research-artifact/research-manager/SKILL.md:29]()
2.  **Extract Research-Significant Events**: Identifies decisions, experiments, dead ends, claims, heuristics, pivots, and AI actions. [22-agent-native-research-artifact/research-manager/SKILL.md:30-31]()
3.  **Read Existing `ara/` Files**: Retrieves current IDs, claims, and tree state. Initializes `ara/` if it doesn't exist and research-significant discussion is detected. [22-agent-native-research-artifact/research-manager/SKILL.md:32-33](), [22-agent-native-research-artifact/research-manager/references/session-protocol.md:29-33]()
4.  **Write Updates**: Appends new entries to the correct files, updates existing ones, and creates a session record (`trace/sessions/YYYY-MM-DD_NNN.yaml`). [22-agent-native-research-artifact/research-manager/SKILL.md:34]()
    *   **Writing Protocol**: Reads target file first for next ID, appends new entries, establishes bindings (e.g., claim→proof), uses correct provenance tags, and keeps YAML valid. [22-agent-native-research-artifact/research-manager/references/session-protocol.md:51-59]()
    *   **Conflict Detection**: Checks for contradictions (e.g., new claim contradicts existing, new evidence weakens claim) and flags them. [22-agent-native-research-artifact/research-manager/references/session-protocol.md:89-94]()
5.  **Report What Was Captured**: Provides a one-line summary of the captured events. [22-agent-native-research-artifact/research-manager/SKILL.md:35]()
6.  **Session Start/End Protocol**: Manages session lifecycle, including briefing at session start, continuous event detection, and finalization at session end (updating `session_index.yaml`, maturity checks on `staging/`). [22-agent-native-research-artifact/research-manager/references/session-protocol.md:1-131]()
7.  **Cross-Session Continuity**: The ARA itself serves as the memory, with `session_index.yaml`, `claims.md`, `exploration_tree.yaml`, and `staging/observations.yaml` reconstructing context at the start of each session. [22-agent-native-research-artifact/research-manager/references/session-protocol.md:136-148]()

Sources: [22-agent-native-research-artifact/research-manager/SKILL.md:1-324](), [22-agent-native-research-artifact/research-manager/references/session-protocol.md:1-161]()

### `ara-rigor-reviewer`

The `ara-rigor-reviewer` skill (`ara-rigor-reviewer`) performs a Level 2 semantic epistemic review on an ARA. It evaluates the *content* for rigor, producing a constructive, severity-ranked report (`level2_report.json`) with a recommendation.

#### Procedure
1.  **Read the ARA**: Reads files in a fixed order (e.g., `PAPER.md`, `logic/claims.md`, `trace/exploration_tree.yaml`). [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:53-63]()
2.  **Parse Entities**: Extracts structured information from files, such as `Statement`, `Status`, `Falsification criteria` from claims, and `result` from exploration tree nodes. [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:65-79]()
3.  **Build Working Maps**: Constructs internal maps (e.g., `claim_proof_map`, `experiment_verifies_map`, `rejected_nodes`) for semantic analysis. [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:81-90]()
4.  **Evaluate Each Dimension**: Performs semantic reasoning for each of the six review dimensions, recording strengths, weaknesses, and suggestions. [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:92-93]()
    *   **D1. Evidence Relevance**: Checks if experiment setup/procedure addresses claim assertions, type-aware entailment (e.g., causal claim needs ablation), and evidence sufficiency. [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:97-108]()
    *   **D2. Falsifiability Quality**: Verifies actionability, non-triviality, scope match, and independence of falsification criteria. [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:120-126]()
    *   Other dimensions (Scope Calibration, Argument Coherence, Exploration Integrity, Methodological Rigor) follow similar detailed semantic checks. [22-agent-native-research-artifact/rigor-reviewer/references/review-dimensions.md:57-151]()
5.  **Generate Report**: Produces `level2_report.json` at the artifact root. [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:3]()

Sources: [22-agent-native-research-artifact/rigor-reviewer/SKILL.md:1-322](), [22-agent-native-research-artifact/rigor-reviewer/references/review-dimensions.md:1-181]()

---

