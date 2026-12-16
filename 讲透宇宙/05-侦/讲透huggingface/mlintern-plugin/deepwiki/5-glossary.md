<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/mlintern-plugin · page 5 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/mlintern/scripts/lib/state.mjs](plugins/mlintern/scripts/lib/state.mjs)
- [plugins/mlintern/scripts/mlintern-companion.mjs](plugins/mlintern/scripts/mlintern-companion.mjs)
- [whisper_urdu_finetune.py](whisper_urdu_finetune.py)

</details>



This page provides technical definitions and system terminology for core concepts, environment variables, internal identifiers, workflow primitives, and machine learning datasets/metrics referenced throughout the `mlintern-plugin` codebase and its associated `ml-intern` ecosystem.

---

## 1. Core Ecosystem Definitions

### ml-intern
An open-source machine learning engineer agent developed by Hugging Face (`https://github.com/huggingface/ml-intern`) capable of researching, writing, and executing end-to-end ML workflows including fine-tuning, evaluation, and model shipping [README.md:5](). The plugin wraps this agent by invoking the `ml-intern` command-line binary via child process execution [plugins/mlintern/scripts/mlintern-companion.mjs:117]().

### mlintern plugin (`mlintern-plugin`)
The Claude Code plugin package hosted in this repository (`https://github.com/huggingface/mlintern-plugin`) that bridges Claude Code slash commands (`/mlintern:run`, `/mlintern:setup`) with the local `ml-intern` agent runtime [README.md:11-19](). It consists of markdown command declarations, companion Node.js scripts, and state management utilities [plugins/mlintern/scripts/mlintern-companion.mjs:1]().

### marketplace
The Claude Code plugin registry and distribution mechanism used to add external plugin channels and install packages (e.g., `/plugin marketplace add huggingface/mlintern-plugin`) [README.md:53]().

Sources:
- README.md:5-19
- plugins/mlintern/scripts/mlintern-companion.mjs:117-121

---

## 2. Environment Variables & Storage

### CLAUDE_PLUGIN_ROOT
The root directory allocated by the Claude Code host environment where the plugin files are unpacked and executed.

### CLAUDE_PLUGIN_DATA
An optional environment variable pointing to the designated data directory for Claude plugins [plugins/mlintern/scripts/lib/state.mjs:7](). When defined, the state persistence library uses `${CLAUDE_PLUGIN_DATA}/state` as the base directory for repository workspaces [plugins/mlintern/scripts/lib/state.mjs:38-40](); otherwise, it falls back to the OS temporary directory (`os.tmpdir()`) [plugins/mlintern/scripts/lib/state.mjs:8]().

### Job ID (`mli-`)
A unique string identifier prefixed with `mli-` assigned to every asynchronous task execution [plugins/mlintern/scripts/lib/state.mjs:93-95](). Generated using a base-36 timestamp combined with random alphanumeric characters (e.g., `mli-k8xyz12-ab34cd`), it serves as the primary key for job records stored in `state.json` and individual `<job-id>.json` files [plugins/mlintern/scripts/lib/state.mjs:52-54]().

### Worker
A detached background Node.js process spawned by the companion script to execute ML tasks asynchronously without blocking the primary Claude Code interface [plugins/mlintern/scripts/mlintern-companion.mjs:202-213](). Spawned by invoking `spawnWorker` with the `worker` subcommand [plugins/mlintern/scripts/mlintern-companion.mjs:204](), it monitors process execution and logs output streams to disk [plugins/mlintern/scripts/lib/state.mjs:126-132]().

Sources:
- plugins/mlintern/scripts/lib/state.mjs:7-42
- plugins/mlintern/scripts/lib/state.mjs:52-54
- plugins/mlintern/scripts/lib/state.mjs:93-95
- plugins/mlintern/scripts/mlintern-companion.mjs:202-213

---

## 3. Machine Learning & Workload Definitions

### WER / CER (Word Error Rate / Character Error Rate)
Standard evaluation metrics for automatic speech recognition (ASR) systems loaded via the Hugging Face `evaluate` library (`evaluate.load("wer")`, `evaluate.load("cer")`) [whisper_urdu_finetune.py:200-201](). They measure transcription accuracy by computing insertion, deletion, and substitution errors at the word and character levels respectively.

### FLEURS
The Google FLEURS dataset (`google/fleurs`) (`whisper_urdu_finetune.py:33`), specifically the Urdu subset (`ur_pk`) containing roughly 10 hours of public speech audio data [whisper_urdu_finetune.py:7](). Used as the primary benchmark and training corpus in the Whisper Urdu fine-tuning pipeline example [whisper_urdu_finetune.py:100-102]().

### trackio
A lightweight experiment tracking library initialized via `trackio.init()` [whisper_urdu_finetune.py:59-64]() used in example ML scripts (`whisper_urdu_finetune.py`) to record training metrics, hyperparameters, and artifacts.

Sources:
- whisper_urdu_finetune.py:7-27
- whisper_urdu_finetune.py:59-64
- whisper_urdu_finetune.py:100-102
- whisper_urdu_finetune.py:200-201

---

## 4. Natural Language to Code Entity Space Mappings

The following diagrams bridge natural language concepts to their precise implementations in the codebase.

### Diagram 1: Conceptual Concepts to Companion Script Functions

```mermaid
graph TD
    A["NaturalLanguageTask"] -->|"/mlintern:run"| B["handleRun()"]
    C["VerificationRequest"] -->|"/mlintern:setup"| D["buildSetupPayload()"]
    E["BackgroundExecution"] -->|"spawnWorker"| F["spawnWorker()"]
    G["StatePersistence"] -->|"state.mjs"| H["upsertJob()"]
    
    sub5["CodeEntitySpace"]
    style sub5 fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
Sources:
- plugins/mlintern/scripts/mlintern-companion.mjs:172-186
- plugins/mlintern/scripts/mlintern-companion.mjs:202-213
- plugins/mlintern/scripts/lib/state.mjs:97-107

### Diagram 2: Job Lifecycle and Storage Architecture

```mermaid
graph TD
    A["JobIdentifier"] -->|format| B["generateJobId()"]
    C["JobRecordStorage"] -->|path| D["resolveJobFile()"]
    E["LogStreaming"] -->|path| F["resolveJobLogFile()"]
    G["WorkspaceDetection"] -->|command| H["resolveWorkspaceRoot()"]
    
    sub6["CodeEntitySpace"]
    style sub6 fill:none,stroke:none
    
    classDef default stroke:#000,fill:none;
```
Sources:
- plugins/mlintern/scripts/lib/state.mjs:23-32
- plugins/mlintern/scripts/lib/state.mjs:52-58
- plugins/mlintern/scripts/lib/state.mjs:93-95