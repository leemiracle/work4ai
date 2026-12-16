<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Bench · page 6 Dependencies and Environment · fetched 2026-11-18 -->

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/ms_swift_backend.py](backends/ms_swift_backend.py)
- [requirements.txt](requirements.txt)

</details>



The Qwen-Image-Bench evaluation toolkit relies on a modern multimodal AI stack to perform high-fidelity image assessment. The environment is centered around the **Q-Judger** (Qwen2.5-VL-72B-Instruct) model, which requires specific versions of inference engines and data processing libraries to ensure reproducibility and performance.

The project utilizes `ms-swift` as the primary inference backend, leveraging its `TransformersEngine` for efficient batch processing. Data handling is managed through standard scientific Python libraries, while image preprocessing is optimized for the Qwen-VL architecture.

### Dependency Stack Overview

The following diagram illustrates the relationship between the core dependencies and the codebase components they support.

**System Dependency Mapping**
```mermaid
graph TD
    subgraph "Inference Layer"
        MS["ms-swift (4.2.1)"] --> MSB["backends/ms_swift_backend.py"]
        TR["transformers (5.8.1)"] --> MS
        QV["qwen-vl-utils"] --> MS
    end

    subgraph "Data & IO Layer"
        PD["pandas"] --> CS["compute_scores.py"]
        PD --> JP["judge.py"]
        OX["openpyxl"] --> CS
        OX --> JP
        PL["Pillow"] --> JP
    end

    subgraph "Hardware & Base"
        TH["PyTorch (CUDA)"] --> MS
        HF["huggingface_hub"] --> CS
    end

    MSB -- "uses" --> TR
    JP -- "orchestrates" --> MSB
    CS -- "utility" --> PD
```
**Sources:** [requirements.txt:1-14](), [backends/ms_swift_backend.py:14-14]()

---

### Python Dependencies

The core logic of the benchmark is built upon a specific set of Python packages declared in `requirements.txt`. These dependencies cover the entire pipeline from model loading to final report generation.

| Package | Version | Primary Role in Codebase |
| :--- | :--- | :--- |
| `ms-swift` | 4.2.1 | Provides the `TransformersEngine` used in `MsSwiftJudge` for high-performance inference [backends/ms_swift_backend.py:14-19](). |
| `transformers` | 5.8.1 | Core library for model loading and weight management. |
| `qwen-vl-utils` | 0.0.14 | Handles specialized preprocessing and utility functions for Qwen-VL series models. |
| `huggingface_hub` | 1.15.0 | Facilitates downloading the benchmark datasets and model weights. |
| `Pillow` | 11.3.0 | Used in `judge.py` for image loading and resizing before passing to the model [backends/ms_swift_backend.py:41-41](). |
| `pandas` & `openpyxl` | 2.3.3 / 3.1.5 | Manages the generation of multi-sheet Excel reports (`.xlsx`) for L1/L2 score summaries. |
| `tqdm` | 4.67.3 | Provides progress bars for batch inference and score computation loops. |

For a detailed breakdown of how each package is utilized within specific modules, see [Python Dependencies](#6.1).

**Sources:** [requirements.txt:1-13](), [backends/ms_swift_backend.py:1-14]()

---

### Hardware and Reproducibility

Running the evaluation requires significant GPU resources, particularly for the Q-Judger model. The environment must be configured to support CUDA-accelerated inference via PyTorch.

*   **GPU Requirements:** The Q-Judger is a large-scale model (typically based on the 27B or 72B Qwen-VL parameters). High VRAM is required to maintain the default `max_batch_size` of 24 [backends/ms_swift_backend.py:18-19]().
*   **PyTorch:** Must be installed separately to match the host's CUDA version [requirements.txt:9-11]().
*   **Deterministic Inference:** To ensure scores are reproducible across different environments, the `MsSwiftJudge` class enforces strict `RequestConfig` parameters:
    *   `seed=42`
    *   `temperature=0`
    *   `top_k=1`
    *   `repetition_penalty=1.05`
    *   `enable_thinking=True` (for Qwen3/Qwen2.5-VL thinking modes) [backends/ms_swift_backend.py:20-34]().

For guidance on tuning `max_batch_size` for your hardware and maintaining score consistency, see [Hardware and Reproducibility](#6.2).

**Sources:** [backends/ms_swift_backend.py:6-9](), [backends/ms_swift_backend.py:20-34](), [requirements.txt:9-11]()

---

