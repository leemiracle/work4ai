<!-- source: DeepWiki mcp.deepwiki.com · repo voicute/onnx-wakeword · page 5 Testing and Evaluation · fetched 2026-12-09 -->

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/bench_fa.py](python/bench_fa.py)
- [python/test_l2_fa.py](python/test_l2_fa.py)

</details>



This page provides an overview of the tools and methodologies used to validate model performance, measure false alarm rates, and debug real-time inference behavior. The testing suite focuses on quantifying the effectiveness of the multi-layer detection logic and ensuring cross-platform consistency.

## Overview of Evaluation Tools

The repository provides three primary tools for testing, each serving a specific stage of the development lifecycle:

1.  **`bench_fa.py`**: A high-level benchmarking tool for computing False Alarms per Hour (FA/h) across multiple models simultaneously using large datasets.
2.  **`test_l2_fa.py`**: A specialized script for isolating and testing the impact of specific detection layers (primarily L2) on false alarm reduction.
3.  **`mic_test.py`**: A real-time CLI utility for interactive debugging, allowing developers to visualize probability scores and toggle detection layers on-the-fly.

### Evaluation Workflow

The recommended workflow for improving a model involves starting with high sensitivity and gradually tightening constraints based on benchmark data.

```mermaid
graph TD
    "Start" --> "mic_test.py"
    "mic_test.py" -- "Check Sensitivity" --> "L1 (Consecutive Frames)"
    "L1 (Consecutive Frames)" -- "High FA Rate?" --> "bench_fa.py"
    "bench_fa.py" -- "Analyze Layers" --> "test_l2_fa.py"
    "test_l2_fa.py" -- "Optimize Params" --> "Final Model"

    subgraph "Code Entities"
    "mic_test.py"
    "bench_fa.py"
    "test_l2_fa.py"
    "L1 (Consecutive Frames)"["DetectionLogic.l1"]
    end
```

**Sources:** [python/README.md:43-53](), [python/bench_fa.py:73-81]()

---

## False Alarm Benchmarking

The primary metric for wake word quality in this project is **FA/h (False Alarms per Hour)**. This is measured using the **AISHELL-1** Chinese speech dataset, which serves as "negative" data (audio containing speech but no wake words).

### `bench_fa.py` Architecture
The benchmark script uses a "sweep and evaluate" architecture to maximize efficiency. It runs computationally expensive ONNX inference once to generate probability and RMS buffers, then applies multiple detection configurations against those buffers.

| Configuration | Layers Enabled | Purpose |
| :--- | :--- | :--- |
| **Raw** | None | Baseline model performance without filtering. |
| **L1 only** | L1 | Tests impact of consecutive frame requirements. |
| **L1+L2** | L1, L2 | Tests peak-to-background ratio filtering. |
| **All L1-L5** | L1, L2, L3, L4, L5 | Measures performance under maximum strictness. |

For details on interpreting the summary table and running large-scale sweeps, see **[False Alarm Benchmarking (bench_fa.py)](#5.1)**.

**Sources:** [python/bench_fa.py:32-68](), [python/bench_fa.py:71-103](), [python/README.md:59-75]()

---

## Layer-Specific and Real-Time Testing

While `bench_fa.py` provides a broad overview, granular testing is required to tune the state-machine parameters within `DetectionLogic`.

### Layer-Specific Testing (`test_l2_fa.py`)
This tool is used to replicate specific evaluation scenarios, such as measuring the effectiveness of the **L2 peak-to-background filter**. It helps prevent "model hallucinations" in extremely quiet environments by tracking the background probability floor (`dl.bg`).

### Real-Time Debugging (`mic_test.py`)
`mic_test.py` provides a terminal-based UI with probability bars. It is the primary tool for verifying that the Python implementation of the pipeline matches the behavior seen in the Android and Web runtimes.

```mermaid
sequenceDiagram
    participant Mic as "Microphone (sounddevice)"
    participant Eng as "WakeWordEngine"
    participant DL as "DetectionLogic"
    participant UI as "CLI Output"

    Mic->>Eng: Raw PCM Audio
    Eng->>Eng: mel_sess.run()
    Eng->>Eng: model_sess.run()
    Eng->>DL: record(prob, word, rms)
    DL->>DL: evaluate()
    DL-->>UI: Probability Bar + Layer Status
```

For details on per-frame probability visualization and layer toggle flags, see **[Layer-Specific Testing (test_l2_fa.py) and mic_test.py](#5.2)**.

**Sources:** [python/test_l2_fa.py:47-55](), [python/test_l2_fa.py:117-126](), [python/wakeword_engine.py:1-25](), [python/README.md:28-41]()

---

## Child Pages
- **[False Alarm Benchmarking (bench_fa.py)](#5.1)**: Deep dive into `bench_fa.py`, AISHELL-1 integration, and the seven standard detection configurations.
- **[Layer-Specific Testing (test_l2_fa.py) and mic_test.py](#5.2)**: Detailed usage of `test_l2_fa.py` for L2 isolation and `mic_test.py` for interactive development.

---

