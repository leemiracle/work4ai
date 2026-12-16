<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 9 User Guides · fetched 2026-11-13 -->

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/datasets.md](docs/guides/datasets.md)
- [docs/guides/quickstart.md](docs/guides/quickstart.md)
- [docs/other_languages/README_CN.md](docs/other_languages/README_CN.md)
- [docs/other_languages/README_JP.md](docs/other_languages/README_JP.md)
- [docs/other_languages/README_TW.md](docs/other_languages/README_TW.md)
- [docs/reference/versioning.md](docs/reference/versioning.md)

</details>



This document provides practical guidance for users who want to install, configure, and use SWE-bench to evaluate models on real-world software engineering tasks. It covers installation, running evaluations, and working with datasets.

For detailed information about the internal evaluation architecture, see [Evaluation System](#3). For dataset creation and collection procedures, see [Data Collection System](#5) and [Dataset Preparation](#6).

---

## Installation and Setup

### Prerequisites

SWE-bench requires Docker for reproducible evaluations. Docker creates isolated containers that ensure consistent test execution across different platforms.

**Installation Workflow:**

```mermaid
graph LR
    subgraph "Prerequisites"
        DOCKER["Install Docker<br/>(docker.com)"]
        PYTHON["Python 3.8+"]
    end
    
    subgraph "SWE-bench Installation"
        CLONE["git clone<br/>SWE-bench"]
        INSTALL["pip install -e ."]
        VERIFY["run_evaluation<br/>--predictions_path gold"]
    end
    
    subgraph "Platform Check"
        X86["x86_64<br/>Pull from DockerHub"]
        ARM["ARM (M-series Mac)<br/>Build locally with<br/>--namespace ''"]
    end
    
    DOCKER --> CLONE
    PYTHON --> CLONE
    CLONE --> INSTALL
    INSTALL --> VERIFY
    
    VERIFY --> X86
    VERIFY --> ARM
```

**Sources:** [README.md:53-77]()

### Installation Steps

1. **Install Docker:** Follow the [Docker installation guide](https://docs.docker.com/engine/install/). For Linux systems, also complete the [post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/) to run Docker without `sudo`.

2. **Clone SWE-bench:**
   ```bash
   git clone git@github.com:princeton-nlp/SWE-bench.git
   cd SWE-bench
   pip install -e .
   ```

3. **Verify Installation:**
   ```bash
   python -m swebench.harness.run_evaluation \
       --predictions_path gold \
       --max_workers 1 \
       --instance_ids sympy__sympy-20590 \
       --run_id validate-gold
   ```

This verification command evaluates a single instance (`sympy__sympy-20590`) using the gold (ground truth) patch. If successful, you should see evaluation results in `evaluation_results/validate-gold/`. For a detailed setup guide, see [Installation and Setup](#9.1).

**Sources:** [README.md:53-77](), [docs/guides/quickstart.md:7-13](), [docs/guides/quickstart.md:48-56]()

### System Requirements

SWE-bench evaluation is resource-intensive. The requirements vary based on the dataset size and cache level:

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| Storage | 120GB free | 150GB+ free |
| RAM | 16GB | 32GB |
| CPU Cores | 8 | 12+ |
| Architecture | x86_64 | x86_64 |

**Storage Notes:**
- **Cache level `none` or `base`:** ~120GB during evaluation.
- **Cache level `env` (default):** ~100GB persistent storage.
- **Cache level `instance`:** Significant persistent storage (up to 2,000GB for full datasets).

The `--max_workers` parameter controls parallel execution. It is recommended to use fewer than `min(0.75 * os.cpu_count(), 24)` workers to avoid system instability. For Docker Desktop, ensure virtual disk space is increased to at least 120GB.

**Sources:** [README.md:96-102](), [docs/faq.md:44-59]()

### Platform-Specific Notes

**x86_64 (Linux, Intel/AMD):**
- Default configuration pulls pre-built images from DockerHub (`swebench` namespace).
- Fastest evaluation performance.

**ARM64 (Apple M-series, ARM servers):**
- Support is experimental.
- Add `--namespace ''` flag to build images locally instead of pulling from DockerHub.
- Example:
  ```bash
  python -m swebench.harness.run_evaluation \
      --predictions_path gold \
      --namespace '' \
      --instance_ids sympy__sympy-20590
  ```

**Sources:** [README.md:73-77](), [README.md:100-102]()

---

## Running Evaluations

### Basic Evaluation Workflow

The evaluation harness (`swebench.harness.run_evaluation`) orchestrates the complete evaluation process:

```mermaid
graph TB
    START["User Invokes<br/>run_evaluation"]
    
    subgraph "Input Processing"
        LOAD_DS["load_swebench_dataset()<br/>[swebench/harness/utils.py:113-134]"]
        LOAD_PRED["get_predictions_from_file()<br/>[swebench/harness/utils.py:137-160]"]
    end
    
    subgraph "Docker Setup"
        BUILD_BASE["build_base_images()<br/>[swebench/harness/docker_build.py]"]
        BUILD_ENV["build_env_images()<br/>[swebench/harness/docker_build.py]"]
    end
    
    subgraph "Parallel Execution"
        RUN_INST["run_instances()<br/>[swebench/harness/run_evaluation.py]"]
        
        subgraph "Per Instance"
            BUILD_INST["build_instance_image()"]
            APPLY["Apply model_patch<br/>GIT_APPLY_CMDS"]
            EXEC["exec_run_with_timeout()<br/>[swebench/harness/docker_utils.py:107-138]"]
            PARSE["MAP_REPO_TO_PARSER<br/>Log Extraction"]
        end
    end
    
    subgraph "Results"
        GRADE["get_eval_report()<br/>[swebench/harness/grading.py:186-224]"]
        REPORT["make_run_report()<br/>[swebench/harness/reporting.py:133-167]"]
        OUTPUT["evaluation_results/<br/>run_id/"]
    end
    
    START --> LOAD_DS
    START --> LOAD_PRED
    LOAD_DS --> BUILD_BASE
    BUILD_BASE --> BUILD_ENV
    BUILD_ENV --> RUN_INST
    LOAD_PRED --> RUN_INST
    
    RUN_INST --> BUILD_INST
    BUILD_INST --> APPLY
    APPLY --> EXEC
    EXEC --> PARSE
    PARSE --> GRADE
    
    GRADE --> REPORT
    REPORT --> OUTPUT
```

**Sources:** [README.md:81-89](), [docs/faq.md:21-27](), [docs/guides/quickstart.md:40-44]()

### Command-Line Interface

The `run_evaluation` module accepts predictions and executes them against task instances. For a complete list of arguments, see [Running Evaluations](#9.2).

**Basic Usage:**
```bash
python -m swebench.harness.run_evaluation \
    --dataset_name princeton-nlp/SWE-bench_Lite \
    --predictions_path <path_to_predictions.jsonl> \
    --max_workers 8 \
    --run_id my_evaluation_run
```

**Key Parameters:**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--dataset_name` | HuggingFace dataset identifier | `princeton-nlp/SWE-bench` |
| `--predictions_path` | Path to predictions JSONL (or `gold` for ground truth) | Required |
| `--max_workers` | Number of parallel workers | 4 |
| `--run_id` | Identifier for this evaluation run | `validate-gold` |
| `--modal` | Run on Modal cloud infrastructure | `false` |

**Sources:** [README.md:81-89](), [docs/faq.md:83-85](), [docs/guides/quickstart.md:40-44]()

### Cloud Execution Options

SWE-bench supports cloud-based evaluation to avoid local resource constraints. For setup details, see [Running Evaluations](#9.2).

**Modal Cloud:**
Modal provides serverless execution, handling resource provisioning automatically.
```bash
python -m swebench.harness.run_evaluation \
    --dataset_name princeton-nlp/SWE-bench_Lite \
    --predictions_path predictions.jsonl \
    --modal true
```

**sb-cli (AWS):**
[sb-cli](https://github.com/swe-bench/sb-cli) is used for cloud-based evaluation on AWS and is required for private test splits like `SWE-bench_Multimodal`.

**Sources:** [README.md:34-35](), [README.md:88](), [README.md:110-112](), [docs/faq.md:120-131]()

---

## Working with Datasets

### Loading Datasets

SWE-bench datasets are hosted on HuggingFace Hub. For a guide on data structures, see [Working with Datasets](#9.3).

```python
from datasets import load_dataset

# Load SWE-bench Lite
dataset = load_dataset('princeton-nlp/SWE-bench_Lite', split='test')
```

**Dataset Structure:**
Each instance includes critical fields such as `instance_id`, `problem_statement`, `base_commit`, `patch` (gold solution), and `test_patch`.

**Sources:** [README.md:47-51](), [docs/guides/datasets.md:41-61](), [docs/guides/quickstart.md:21-33]()

### Dataset Variants

| Dataset | Instances | Use Case |
|---------|-----------|----------|
| **SWE-bench** | 2,294 | Full benchmark for comprehensive evaluation |
| **SWE-bench Lite** | 534 | Smaller subset for faster iteration |
| **SWE-bench Verified** | 500 | Engineer-verified solvable problems |
| **SWE-bench Multimodal** | 100 dev | UI/Visual software domain tasks |
| **SWE-bench Multilingual**| 300 | Evaluation across 9 programming languages |

**Sources:** [README.md:34-36](), [docs/faq.md:9-17](), [docs/guides/datasets.md:5-15]()

---

## Creating New Task Instances

Users can create their own task instances from GitHub repositories using the collection pipeline. For a step-by-step guide, see [Creating New Task Instances](#9.4).

**Creation Workflow:**
1. **GitHub Setup:** Configure GitHub tokens to handle rate limiting.
2. **Task Collection:** Run `get_tasks_pipeline.py` to extract pull requests and issues.
3. **Repository Preparation:** Use `make_repo.sh` to clone and prepare the environment.
4. **Validation:** Use the evaluation harness with `--predictions_path gold` to ensure the instance is valid and reproducible.

**Sources:** [README.md:117-118](), [docs/reference/versioning.md:23-46]()

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| **Stuck/Slow Eval** | Reduce `--max_workers` or check Docker resource limits. |
| **Disk Space** | Use `docker system prune` or set `--cache_level=env` and `--clean=True`. |
| **Build Failures** | Check internet access and Docker network configuration (`docker network ls`). |
| **ARM Failures** | Ensure `--namespace ''` is used for local builds. |

**Sources:** [README.md:73-77](), [docs/faq.md:44-59](), [docs/faq.md:103-115]()

---

