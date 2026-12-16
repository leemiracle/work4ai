<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/mlintern-plugin · page 4 Example ML Workloads · fetched 2026-11-24 -->

# Example ML Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [whisper_urdu_finetune.py](whisper_urdu_finetune.py)

</details>



The purpose of this page is to provide a high-level overview of the example machine learning workloads included and executed within the `ml-intern` ecosystem. Specifically, the repository features reference implementations such as `whisper_urdu_finetune.py`, which demonstrates end-to-end automatic speech recognition (ASR) fine-tuning, metric evaluation, and experiment tracking.

As a parent page, this section outlines the overarching architecture of the ML workflows and artifact management. For deep technical details, implementations, and granular configuration steps, please refer to the child pages:
- For pipeline internals, dataset ingestion, and training loops, see [Whisper Urdu Fine-Tuning Pipeline](#4.1).
- For experiment tracking, metric logging, and ignored output directories, see [Experiment Tracking & Artifacts](#4.2).

---

## Whisper Urdu Fine-Tuning Pipeline Overview

The reference workload implements fine-tuning for `openai/whisper-small` on the Urdu split of the Google FLEURS dataset (`google/fleurs`, config `ur_pk`) [whisper_urdu_finetune.py:1-40](). The script configures budget-conscious hyperparameters optimized for single-GPU environments [whisper_urdu_finetune.py:44-57](), initializes tracking via `trackio` [whisper_urdu_finetune.py:59-64](), and loads the processor and model with explicit language and task configurations [whisper_urdu_finetune.py:67-90]().

To bridge natural language workload concepts to the actual codebase implementation, the following diagram maps functional pipeline stages to their respective python entities:

```mermaid
graph TD
    A["Dataset Loading (FLEURS ur_pk)"] -->|"load_dataset()"| B["Dataset Preprocessing & Resampling"]
    B -->|"prepare_dataset()"| C["Sequence-to-Sequence Training"]
    C -->|"Seq2SeqTrainer"| D["Evaluation & Metrics (WER/CER)"]
    
    sub: "Code Entity Space"
    A_Code["DatasetDict load_dataset() [whisper_urdu_finetune.py:99-102]"]
    B_Code["prepare_dataset() & Audio [whisper_urdu_finetune.py:113-146]"]
    C_Code["Seq2SeqTrainer & DataCollatorSpeechSeq2SeqWithPadding [whisper_urdu_finetune.py:23-24,167-195]"]
    D_Code["evaluate.load('wer') [whisper_urdu_finetune.py:200-201]"]
    
    A --- A_Code
    B --- B_Code
    C --- C_Code
    D --- D_Code
```
*Figure 1: Mapping natural language ASR fine-tuning concepts to `whisper_urdu_finetune.py` code entities.*

Sources: `whisper_urdu_finetune.py:1-203`

For detailed information regarding data loaders, audio resampling, tokenization, custom data collators, and metrics computation, see [Whisper Urdu Fine-Tuning Pipeline](#4.1).

---

## Experiment Tracking & Artifact Management

Experiment runs utilizing `ml-intern` scripts integrate with `trackio` for telemetry and log persistence. The fine-tuning script initializes tracking immediately upon startup [whisper_urdu_finetune.py:59-64](), directing checkpoints and output files to designated local directories such as `./whisper-small-ur` [whisper_urdu_finetune.py:38](). 

The relationship between experiment state telemetry, runtime artifacts, and local filesystem targets is illustrated below:

```mermaid
graph LR
    A["Runtime Execution"] -->|"trackio.init()"| B["Trackio Logger"]
    A -->|"Seq2SeqTrainer"| C["Output Checkpoints Directory"]
    
    sub: "Code Entity Space"
    B_Code["trackio.init() [whisper_urdu_finetune.py:61-64]"]
    C_Code["OUTPUT_DIR = ./whisper-small-ur [whisper_urdu_finetune.py:38]"]
    
    B --- B_Code
    C --- C_Code
```
*Figure 2: Association between logging components and filesystem output directories.*

Sources: `whisper_urdu_finetune.py:38, 59-64`

For full details on experiment logging configuration, output directory structures, and gitignore patterns for session artifacts, see [Experiment Tracking & Artifacts](#4.2).

---

