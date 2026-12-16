# Page: NeMo Speech — Project Overview

# NeMo Speech — Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/asr/asr_checkpoints.rst](docs/source/asr/asr_checkpoints.rst)
- [docs/source/asr/featured_models.rst](docs/source/asr/featured_models.rst)
- [docs/source/asr/intro.rst](docs/source/asr/intro.rst)
- [docs/source/core/core.rst](docs/source/core/core.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/speechlm2/intro.rst](docs/source/speechlm2/intro.rst)
- [docs/source/speechlm2/nemotron_transcribe.rst](docs/source/speechlm2/nemotron_transcribe.rst)
- [docs/source/speechlm2/vllm_serving.rst](docs/source/speechlm2/vllm_serving.rst)
- [docs/source/starthere/choosing_a_model.rst](docs/source/starthere/choosing_a_model.rst)
- [docs/source/starthere/ten_minutes.rst](docs/source/starthere/ten_minutes.rst)
- [nemo/collections/tts/g2p/models/ctc.py](nemo/collections/tts/g2p/models/ctc.py)
- [nemo/core/classes/modelPT.py](nemo/core/classes/modelPT.py)
- [nemo/core/connectors/save_restore_connector.py](nemo/core/connectors/save_restore_connector.py)
- [tests/core/test_artifact_paths.py](tests/core/test_artifact_paths.py)
- [tests/core/test_g2p_artifact_compatibility.py](tests/core/test_g2p_artifact_compatibility.py)
- [tests/core/test_restored_artifacts.py](tests/core/test_restored_artifacts.py)
- [tests/core/test_save_restore.py](tests/core/test_save_restore.py)

</details>



NVIDIA NeMo Speech is an open-source toolkit for speech, audio, and multimodal language model research, bridging the gap between experimentation and production deployment [docs/source/index.rst:4-4](). It provides a modular framework for building state-of-the-art models across Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Audio Processing, and Speech Language Modeling (SpeechLM2) [docs/source/index.rst:22-53]().

The project leverages **PyTorch Lightning** for scalable multi-GPU/multi-node training, **Hydra** and **OmegaConf** for YAML-based configuration management, and **NeMo Core** abstractions like `ModelPT` and `NeuralModule` [docs/source/core/core.rst:17-66]().

Sources: [docs/source/index.rst:4-65](), [docs/source/core/core.rst:17-66]()

## System Architecture and Tech Stack

NeMo Speech is built around a model-centric design philosophy where a `ModelPT` instance encapsulates neural network weights, data loaders, preprocessing pipelines, optimizers, and tokenizers into a single self-contained unit [docs/source/core/core.rst:7-16]().

### Core Technologies
*   **PyTorch Lightning**: Decouples conversational AI models from training boilerplate via `LightningModule` and `Trainer` [docs/source/core/core.rst:52-66]().
*   **Hydra & OmegaConf**: Manages hierarchical configurations for both models and training parameters [docs/source/core/core.rst:17-17]().
*   **SaveRestoreConnector**: Serializes and deserializes `.nemo` model archives containing `model_config.yaml` and `model_weights.ckpt` [nemo/core/connectors/save_restore_connector.py:44-74]().

### Code-to-Concept Mapping

**Diagram: Speech Task Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["'Convert audio to text'"]
        B["'Generate speech from text'"]
        C["'Understand speech with LLM'"]
        D["'Clean noisy audio'"]
    end

    subgraph "Code_Entity_Space"
        ASR["nemo.collections.asr"]
        TTS["nemo.collections.tts"]
        SLM["nemo.collections.speechlm2"]
        AUD["nemo.collections.audio"]
    end

    subgraph "Primary_Model_Classes"
        CTC["EncDecCTCModel"]
        FP["FastPitchModel"]
        SALM["SALMAutomodel"]
        A2A["AudioToAudioModel"]
    end

    A --> ASR
    B --> TTS
    C --> SLM
    D --> AUD

    ASR --> CTC
    TTS --> FP
    SLM --> SALM
    AUD --> A2A
```
Sources: [docs/source/index.rst:22-47](), [docs/source/core/core.rst:34-42]()

## Active Collections

NeMo is organized into functional collections, each grouping specialized models and infrastructure for a specific domain [docs/source/index.rst:109-121]().

| Collection | Focus Area | Key Components |
| :--- | :--- | :--- |
| **ASR** | Speech-to-Text | CTC, RNN-T, TDT, Canary (AED), Conformer encoders, Speaker Recognition [docs/source/index.rst:23-36]() |
| **TTS** | Text-to-Speech | FastPitch, MagpieTTS, HifiGAN vocoder, AudioCodec, G2P tokenizers [docs/source/index.rst:28-32]() |
| **Audio** | Signal Processing | Mask-based enhancement, score-based models, STFT/SI-SNR losses [docs/source/index.rst:43-47]() |
| **SpeechLM2** | Multimodal LLM | SALM, SALMAutomodel, Duplex models, vLLM serving plugin [docs/source/index.rst:38-42]() |
| **Common** | Shared Infrastructure | Lhotse data integration, tokenizers, metrics, dataset scripts [docs/source/index.rst:135-151]() |

Sources: [docs/source/index.rst:22-53]()

## Framework Hierarchy

**Diagram: Framework Class Hierarchy**
```mermaid
graph BT
    subgraph "PyTorch_Lightning"
        PL["LightningModule"]
    end

    subgraph "NeMo_Core"
        NM["NeuralModule"]
        MPT["ModelPT"]
    end

    subgraph "Domain_Collections"
        ASRM["ASRModel"]
        TTSM["TTSModel"]
    end

    subgraph "Concrete_Implementations"
        CN["EncDecCTCModel"]
        FPM["FastPitchModel"]
        MAG["MagpieTTSModel"]
    end

    MPT -- "inherits" --> PL
    ASRM -- "inherits" --> MPT
    TTSM -- "inherits" --> MPT
    CN -- "inherits" --> ASRM
    FPM -- "inherits" --> TTSM
    MAG -- "inherits" --> TTSM
    NM -- "used by" --> MPT
```
Sources: [nemo/core/classes/modelPT.py:60-63](), [docs/source/core/core.rst:68-75]()

## Navigation and Child Sections

For detailed technical guides and reference documentation, explore the child sections below:

*   **[Installation and Environment Setup](#1.1)** — Covers all installation paths: `uv` (recommended), `pip`, Docker, dependency extras (`core`, `asr`, `tts`, `audio`, `speechlm2`, `compiled`, `compiled-a100`), GPU targets, and the `uv.lock` reproducibility guarantee.
*   **[Repository Layout and Contribution Guide](#1.2)** — Explains top-level directory structures (`nemo/`, `examples/`, `scripts/`, `tests/`, `tools/`, `tutorials/`, `docs/`), the Hydra entry-point pattern, code style rules, and CI conventions.
*   **[Tutorials and AI Agent Skills](#1.3)** — Covers the `tutorials/` notebook collection (ASR, TTS, audio, speaker tasks, SpeechLM2 fine-tuning) and `.claude/skills/` agent workflows.

Sources: [docs/source/index.rst:85-95]()

---

# Page: Installation and Environment Setup

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD-PARTY-NOTICES](THIRD-PARTY-NOTICES)
- [nemo/collections/speechlm2/parts/optim_setup.py](nemo/collections/speechlm2/parts/optim_setup.py)
- [nemo/lightning/callback_group.py](nemo/lightning/callback_group.py)
- [nemo/utils/callbacks/nemo_model_checkpoint.py](nemo/utils/callbacks/nemo_model_checkpoint.py)
- [nemo/utils/exp_manager.py](nemo/utils/exp_manager.py)
- [pyproject.toml](pyproject.toml)
- [tests/functional_tests/speechlm_automodel_compiled_deps_smoke.py](tests/functional_tests/speechlm_automodel_compiled_deps_smoke.py)
- [tests/lightning/test_one_logger_callback.py](tests/lightning/test_one_logger_callback.py)
- [uv.lock](uv.lock)

</details>



This page covers all installation paths for NVIDIA NeMo Speech: `uv` (recommended), `pip`, and Docker. It details dependency extras (`core`, `asr`, `tts`, `audio`, `speechlm2`, `compiled`, `compiled-a100`), GPU target selection, and the `uv.lock` reproducibility guarantee.

Sources: [pyproject.toml:1-265](), [uv.lock:1-42]()

## Prerequisites

NeMo Speech requires a modern Python and PyTorch environment. The project pins specific versions in `pyproject.toml` and `uv.lock` to ensure compatibility across collections:

*   **Python:** `>=3.10` [pyproject.toml:26]()
*   **PyTorch:** `>=2.7.0` (with official containers testing newer releases) [pyproject.toml:39]()
*   **CUDA:** Required for training and high-performance inference via compiled extras [pyproject.toml:240-255]()

Sources: [pyproject.toml:26-42]()

## Installation Paths

### 1. Source Installation with `uv` (Recommended)

Using [uv](https://docs.astral.sh/uv/) ensures a reproducible environment matching the development lockfile `uv.lock`.

```bash
git clone https://github.com/NVIDIA-NeMo/Speech.git
cd Speech

# Install for CUDA 13 (default)
uv sync --extra all --extra cu13

# Or for CUDA 12
uv sync --extra all --extra cu12
```

The `uv sync` command reads `pyproject.toml` and resolves dependencies against `uv.lock`, installing NeMo in editable mode under `.venv/`.

### 2. Fallback Installation with `pip`

For existing environments (e.g., custom Conda setups), `pip` can be used to install the package and its collection extras:

```bash
# Basic editable installation
pip install -e .

# Installation with specific collection extras
pip install -e ".[asr-only,tts]"
```

### 3. Docker Installation

For pre-configured environments including compiled CUDA kernels, use the provided Docker build configurations.

```bash
# Default build (CUDA 13, Hopper/Blackwell optimization)
docker buildx build -f docker/Dockerfile -t nemo-speech .

# A100 optimized build (CUDA 12)
docker buildx build -f docker/Dockerfile \
  --build-arg BASE_IMAGE=nvcr.io/nvidia/cuda-dl-base:25.06-cuda12.9-devel-ubuntu24.04 \
  --build-arg GPU_TARGET=a100 -t nemo-speech-a100 .
```

Sources: [pyproject.toml:1-265](), [uv.lock:1-20]()

## Dependency Extras and GPU Targets

NeMo Speech organizes collection dependencies via `project.optional-dependencies` in `pyproject.toml` [pyproject.toml:80-190]().

### Collection Extras Table

| Extra | Description | Key Dependencies / Modules | Sources |
| :--- | :--- | :--- | :--- |
| `core` | Shared framework (`hydra`, `lightning`, `omegaconf`, wandb) | `lightning>=2.6.6`, `hydra-core>=1.3.8` | [pyproject.toml:81-92]() |
| `common-only` | Shared dataset utilities and tokenizers | `datasets>=3.2.0`, `sentencepiece<1.0.0` | [pyproject.toml:107-112]() |
| `asr-only` | ASR collection requirements | `lhotse==2.0.0a6`, `librosa>=0.10.1`, `whisper_normalizer` | [pyproject.toml:114-125]() |
| `tts` | Text-to-Speech collection | `nemo_text_processing`, `pypinyin`, `pyopenjtalk` | [pyproject.toml:127-160]() |
| `audio` | Audio enhancement and separation | `pesq`, `pystoi`, `lhotse==2.0.0a6` | [pyproject.toml:162-184]() |
| `speechlm2-only` | Speech Language Model dependencies | `nemo_automodel`, `flashoptim`, `peft>=0.18.1` | [pyproject.toml:186-190]() |
| `vllm` | vLLM serving stack | `vllm==0.32.0`, `peft>=0.18.1` | [pyproject.toml:194-197]() |
| `all` | Combines all collections | All packages listed above | [pyproject.toml:199-238]() |

### GPU and Compiled Extras

To target specific hardware acceleration and compiler versions, use the following optional-dependencies:

*   **`cu12` / `cu13`:** Installs CUDA-flavored PyTorch distributions (`torch==2.11.0+cu129`, etc.) and CUDA bindings [pyproject.toml:240-255]().
*   **`compiled` / `compiled-a100`:** Installs performance-critical kernels such as `deep_ep`, `flash-attn`, `transformer-engine`, and `mamba-ssm` via `tests/functional_tests/speechlm_automodel_compiled_deps_smoke.py` checks [tests/functional_tests/speechlm_automodel_compiled_deps_smoke.py:109-135]().

### Diagram: GPU Target Selection to Code Entities

Title: GPU Target Propagation to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Hopper/Blackwell GPU Target"]
        B["Ampere A100 GPU Target"]
        C["CUDA 12 / 13 Flavor Selection"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["pyproject.toml:[project.optional-dependencies].cu12"]
        E["pyproject.toml:[project.optional-dependencies].cu13"]
        F["tests/functional_tests/speechlm_automodel_compiled_deps_smoke.py"]
        G["TORCH_CUDA_ARCH_LIST"]
    end

    A -->|"SM90+ Kernels"| F
    B -->|"SM80 Support"| F
    C -->|"Version Pining"| D
    C -->|"Version Pining"| E
    F --> G
```
Sources: [pyproject.toml:240-255](), [tests/functional_tests/speechlm_automodel_compiled_deps_smoke.py:109-135]()

## Reproducibility and the `uv.lock` Guarantee

The `uv.lock` file ensures bit-for-bit reproducible environments across local workstations and CI pipelines by locking transitive dependencies, python markers, and package hashes [uv.lock:1-20]().

### Diagram: Dependency Resolution Flow

Title: Environment Resolution Mapping to Code Entities

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H["User Environment Request"]
        I["Locked Build Guarantee"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        J["pyproject.toml"]
        K["uv.lock"]
        L["nemo.collections.speechlm2.models.SALMAutomodel"]
        M["nemo.lightning.callback_group.CallbackGroup"]
    end

    H --> J
    J --> K
    K -->|"Resolution"| L
    K -->|"Resolution"| M
    I --> K
```
Sources: [pyproject.toml:20-42](), [uv.lock:1-20](), [nemo/lightning/callback_group.py:27-50](), [tests/functional_tests/speechlm_automodel_compiled_deps_smoke.py:29]()

---

# Page: Repository Layout and Contribution Guide

# Repository Layout and Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/nemo-speech-pr-review/SKILL.md](.claude/skills/nemo-speech-pr-review/SKILL.md)
- [.claude/skills/verify/SKILL.md](.claude/skills/verify/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/autobot/review-config.yml](.github/autobot/review-config.yml)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/utils/test_review_redirect.py](tests/utils/test_review_redirect.py)

</details>



This page details the organizational structure of the NVIDIA NeMo Speech repository, the architectural patterns governing its scripts, code style rules, CI label conventions, and the rigorous standards required for contributing to the codebase.

## Top-Level Repository Structure and Collection Logic

The NeMo Speech repository is partitioned into several top-level directories, each containing specialized components for speech and audio model development, testing, and deployment [AGENTS.md:5-8]().

| Directory | Purpose and Contents |
| :--- | :--- |
| `nemo/` | Core library package containing models, collections (`asr`, `tts`, `audio`, `speechlm2`, `common`), and utilities [AGENTS.md:7](). |
| `examples/` | High-level training, fine-tuning, and inference scripts organized by collection (e.g., ASR, TTS, SpeechLLM) [AGENTS.md:7](). |
| `scripts/` | Standalone utility scripts for corpus downloads, tarred dataset conversion, manifest creation, and model conversion [CONTRIBUTING.md:70](). |
| `tests/` | Unit and functional tests partitioned into `core` and collection-specific suites (`tests/collections/asr`, `tests/collections/tts`, etc.) [AGENTS.md:43-46](). |
| `tools/` | Standalone application toolkits such as the Speech Data Explorer, NeMo Forced Aligner, and EasyMagpie vLLM-Omni serving tools. |
| `tutorials/` | Jupyter notebooks providing interactive end-to-end guides for common tasks, model fine-tuning, and decoding. |
| `docs/` | Sphinx-based documentation source files (`docs/source/`) [AGENTS.md:115](). |

### Collection Architecture
The `nemo/` library is subdivided into functional collections. A collection represents a domain-specific grouping of Neural Modules, PyTorch Lightning models (`ModelPT`), and data processing pipelines [CONTRIBUTING.md:101-104](). Shared foundational components reside in `nemo/core/` and `nemo/collections/common/`.

```mermaid
graph TD
    Root["nemo/"] --> Core["nemo/core/ (ModelPT, NeuralModule)"]
    Root --> Common["nemo/collections/common/"]
    Root --> ASR["nemo/collections/asr/ (EncDecCTCModel, Conformer)"]
    Root --> TTS["nemo/collections/tts/ (FastPitch, MagpieTTS)"]
    Root --> Audio["nemo/collections/audio/ (Enhancement, Codecs)"]
    Root --> SpeechLM["nemo/collections/speechlm2/ (SALM, Duplex)"]
    
    subgraph Code_Entities
        Core --> ModelPT["nemo.core.classes.ModelPT"]
        ASR --> EncDecCTC["nemo.collections.asr.models.EncDecCTCModel"]
        TTS --> FastPitch["nemo.collections.tts.models.FastPitchModel"]
    end
```

Sources:
- [AGENTS.md:5-8]()
- [CONTRIBUTING.md:101-104]()

## Hydra Entry-Point Pattern

NeMo training and evaluation scripts (housed in `examples/`) use [Hydra](https://hydra.cc/) for hierarchical configuration management, enabling composable YAML configurations and command-line overrides.

### Execution Flow and Data Binding
1. **Configuration Definition**: YAML configuration files under `examples/` specify hyperparameters, model architectures, data manifests, and optimizers.
2. **Decorator Initialization**: Entry points decorate their primary execution function with Hydra initialization decorators.
3. **Experiment Setup**: The experiment manager (`exp_manager`) configures logging, tensorboard/wandb loggers, and checkpointing directories [CONTRIBUTING.md:64-68]().
4. **Model Instantiation**: The `ModelPT` class is instantiated directly from the configuration dictionary (`DictConfig`).

### Data Flow Diagram: Training Entry Point
This diagram bridges user intent in Natural Language Space to concrete execution entities in Code Entity Space.

```mermaid
graph TD
    UserCLI["UserCLI('--config-name=conf.yaml')"] -- "Hydra Parse" --> MainFn["main(cfg: DictConfig)"]
    
    subgraph Code_Entity_Space
        MainFn --> ExpManager["nemo.utils.exp_manager.exp_manager(cfg.exp_manager)"]
        MainFn --> ModelInst["ModelPT.from_config_dict(cfg.model)"]
        ModelInst --> LightningTrainer["pytorch_lightning.Trainer(**cfg.trainer)"]
        LightningTrainer -- "fit()" --> Dataloader["get_lhotse_dataloader_from_config()"]
    end
    
    ExpManager -- "Telemetry/Checkpoints" --> FileSystem["Disk / Checkpoint Storage"]
```

Sources:
- [CONTRIBUTING.md:64-68]()
- [AGENTS.md:11-14]()

## Code Style Rules and Formatting Standards

NeMo enforces strict code style requirements to maintain readability, static type safety, and reliability across distributed training and inference environments [CONTRIBUTING.md:125-133]().

### Core Design Principles
- **User-Oriented**: Prioritize straightforward, robust APIs for end-users, even if it requires more internal abstraction [CONTRIBUTING.md:126]().
- **Zero Silent Data Failure**: Never drop, truncate, or swallow data silently. Raise explicit exceptions on invalid inputs [`.claude/skills/nemo-speech-pr-review/SKILL.md:78-79`]().
- **Dependency Isolation**: Optional packages must never break global imports. Import optional modules locally inside functions using `is_module_available` guards [`.claude/skills/nemo-speech-pr-review/SKILL.md:90-92`]().

### Formatting and Linting Standards
- **Line Length**: Adhere strictly to a maximum of **119 characters** (configured across black, isort, and flake8) [AGENTS.md:17]().
- **Black Configuration**: Formatted with `black` using `skip_string_normalization = true` [AGENTS.md:18]().
- **Import Ordering**: Managed via `isort` with `profile = black` [AGENTS.md:19]().
- **Helper Placement**: Place public APIs and top-level classes/functions near the top of a file. Keep private helper utilities at the bottom [AGENTS.md:21-22]().
- **Logging**: Use `nemo.utils.logging` rather than standard `print` statements [CONTRIBUTING.md:97]().
- **Pre-commit Hooks**: Enforced automatically via `pre-commit` [AGENTS.md:24-29]().

```mermaid
graph TD
    CodeCommit["Developer Commit"] --> PreCommit["pre-commit run"]
    PreCommit --> BlackCheck["Black Formatter (max-line-length=119)"]
    PreCommit --> IsortCheck["isort Import Sorting"]
    PreCommit --> Flake8Check["Flake8 / Pylint Linting"]
    
    BlackCheck -- "Pass" --> GitStage["Staged Code Validated"]
    IsortCheck -- "Pass" --> GitStage
    Flake8Check -- "Pass" --> GitStage
```

Sources:
- [AGENTS.md:15-32]()
- [CONTRIBUTING.md:125-133]()
- [`.claude/skills/nemo-speech-pr-review/SKILL.md:78-92`]()

## CI Label Conventions, Bot Integration, and PR Workflow

Contributions are managed through pull requests targeting the `main` branch [CONTRIBUTING.md:8](). 

### Developer Certificate of Origin (DCO)
Every commit must include a valid `Signed-off-by` trailer that exactly matches the commit author's name and email [AGENTS.md:62-63](). Commits are created with `git commit -s` [CONTRIBUTING.md:19](). A signature trailer alone is insufficient; author identity and sign-off must match:
```bash
git commit -s -m "fix(asr): resolve conformer attention indexing bug"
```

### GitHub CI and Bot Automation
- **`copy-pr-bot`**: Automatically mirrors pull requests to internal runners for secure testing [CONTRIBUTING.md:96]().
- **Manual Triggering**: If a PR is untrusted or lacks automated CI triggering, maintainers with write access can comment `/ok to test <sha>` to run workflows [CONTRIBUTING.md:103-107]().
- **Label Conventions**:
  - `Run e2e nightly`: Triggers long-running end-to-end validation tests (must be added *before* CI workflow starts) [CONTRIBUTING.md:116]().
  - `skip-linting`: Bypasses linter checks (strongly discouraged) [CONTRIBUTING.md:113-114]().
  - `skip-docs`: Bypasses Sphinx documentation build checks [AGENTS.md:58]().

```mermaid
graph LR
    PRSubmit["PR Created / Updated"] --> CopyBot["copy-pr-bot"]
    CopyBot --> TrustCheck{"Trusted Author & GPG Signed?"}
    
    TrustCheck -- "No" --> ManualTrigger["Maintainer Comment: /ok to test <sha>"]
    TrustCheck -- "Yes" --> PreFlight["Pre-flight Job (Reads Labels)"]
    
    ManualTrigger --> PreFlight
    PreFlight --> CheckLabels{Labels Present?}
    
    CheckLabels -- "Run e2e nightly" --> E2ETests["Run Nightly E2E Pipeline"]
    CheckLabels -- "Default" --> StandardCI["Run Unit Tests & Lint Suite"]
```

Sources:
- [CONTRIBUTING.md:8-117]()
- [AGENTS.md:53-70]()

## Contribution Verification and Review Rubric

Before requesting review or submitting a pull request, developers and AI agents must verify changes against the formal review rubric located in `.claude/skills/nemo-speech-pr-review/SKILL.md` [`.claude/skills/verify/SKILL.md:23`].

### Verification Checklist
1. **Scope and DCO**: Verify all commits carry matching `Signed-off-by` trailers and inspect `git diff --check` [AGENTS.md:62-75]().
2. **Testing**: Run focused unit tests matching the modified collection using `uv run pytest` [`.claude/skills/verify/SKILL.md:33-40]()`:
   ```bash
   uv run pytest tests/collections/asr -m "not pleasefixme"
   ```
3. **Review Modes**: PR reviews operate under two strictness levels defined in the review skill [`.claude/skills/nemo-speech-pr-review/SKILL.md:44-57]`]:
   - **`light` (default)**: Checks edge cases (empty audio, zero-length tensors, batch size of 1, CPU vs GPU parity) and demands justification for new abstractions or dependencies.
   - **`strict`**: Elevates all should-fix findings to blocking status, audits performance claims, and requires explicit regression tests for bug fixes.

Sources:
- [`.claude/skills/verify/SKILL.md:1-53`]()
- [`.claude/skills/nemo-speech-pr-review/SKILL.md:1-127`]()

---

# Page: Tutorials and AI Agent Skills

# Tutorials and AI Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/nemo-speech-pr-review/SKILL.md](.claude/skills/nemo-speech-pr-review/SKILL.md)
- [.claude/skills/rl-finetune-speech-llm/SKILL.md](.claude/skills/rl-finetune-speech-llm/SKILL.md)
- [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md](.claude/skills/rl-finetune-speech-llm/references/ascend-example.md)
- [.claude/skills/rl-finetune-speech-llm/references/data-and-signal.md](.claude/skills/rl-finetune-speech-llm/references/data-and-signal.md)
- [.claude/skills/rl-finetune-speech-llm/references/execution.md](.claude/skills/rl-finetune-speech-llm/references/execution.md)
- [.claude/skills/rl-finetune-speech-llm/references/tasks-and-presets.md](.claude/skills/rl-finetune-speech-llm/references/tasks-and-presets.md)
- [.claude/skills/rl-finetune-speech-llm/scripts/evaluate_asr.py](.claude/skills/rl-finetune-speech-llm/scripts/evaluate_asr.py)
- [.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py](.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py)
- [.claude/skills/train-speech-llm/SKILL.md](.claude/skills/train-speech-llm/SKILL.md)
- [.claude/skills/verify/SKILL.md](.claude/skills/verify/SKILL.md)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/speechlm2/configs.rst](docs/source/speechlm2/configs.rst)
- [examples/speechlm2/conf/salm_automodel.yaml](examples/speechlm2/conf/salm_automodel.yaml)
- [examples/speechlm2/conf/salm_automodel_pee.yaml](examples/speechlm2/conf/salm_automodel_pee.yaml)
- [examples/speechlm2/conf/salm_nemotron.yaml](examples/speechlm2/conf/salm_nemotron.yaml)
- [nemo/collections/common/data/lhotse/dataloader.py](nemo/collections/common/data/lhotse/dataloader.py)
- [nemo/collections/speechlm2/parts/metrics/mer.py](nemo/collections/speechlm2/parts/metrics/mer.py)
- [tests/collections/common/test_lhotse_packed_sequence_sampler.py](tests/collections/common/test_lhotse_packed_sequence_sampler.py)
- [tests/collections/speechlm2/test_ascend_rl_example.py](tests/collections/speechlm2/test_ascend_rl_example.py)
- [tests/collections/speechlm2/test_example_configs.py](tests/collections/speechlm2/test_example_configs.py)
- [tests/collections/speechlm2/test_mer_tokenizer.py](tests/collections/speechlm2/test_mer_tokenizer.py)
- [tests/utils/test_review_redirect.py](tests/utils/test_review_redirect.py)

</details>



## Purpose and Scope

This page covers section 1.3 of the NeMo Speech wiki, detailing the interactive `tutorials/` Jupyter notebook collection and the `.claude/skills/` AI agent skills package [`AGENTS.md:1-12`, `.claude/skills/verify/SKILL.md:1-4]`. These resources provide both user-facing educational examples across NeMo collections (ASR, TTS, audio, speaker tasks, and SpeechLM2 fine-tuning) and automated agentic command toolchains that drive development, verification, reinforcement learning (RL) adaptation, and model training.

---

## 1. Tutorials and Notebook Collection

The `tutorials/` directory contains Jupyter notebooks demonstrating end-to-end pipelines for each active NeMo Speech collection:
- **ASR Tutorials**: Demonstrate loading pretrained models (such as FastConformer and Canary), running batch transcription, and fine-tuning on custom manifests.
- **TTS Tutorials**: Walk through acoustic model inference using FastPitch and MagpieTTS, voice cloning, and vocoding with HifiGAN.
- **Audio Processing**: Showcase speech enhancement, background noise reduction (Maxine BNR), and mask-based source separation.
- **Speaker Tasks**: Cover speaker verification, clustering diarization, and SortFormer end-to-end diarization pipelines.
- **SpeechLM2 Fine-Tuning**: Illustrate multimodal speech-language model adaptation, prompt formatting, and multi-node training scripts.

Sources: [`AGENTS.md:5-8`]()

---

## 2. AI Agent Skills Package (`.claude/skills/`)

The `.claude/skills/` directory houses structured assistant capabilities that automate repository operations, testing, validation, RL training recipes, and code reviews. Each skill defines an isolated operational context and execution contract.

### Verification and PR Validation (`verify`)

The `verify` skill orchestrates pre-commit quality checks, test suite execution, documentation validation, and developer certificate of origin (DCO) sign-off audits [.claude/skills/verify/SKILL.md:1-53]. 

- **Scope Discovery**: Identifies modified files across committed, staged, unstaged, and untracked changes via `git status` and `git diff` [.claude/skills/verify/SKILL.md:8-15].
- **Test Execution**: Automatically maps collection paths (`nemo/collections/asr/`, `nemo/collections/tts/`, etc.) to target pytest invocations (`uv run pytest tests/... -m "not pleasefixme"`) [.claude/skills/verify/SKILL.md:33-41].
- **DCO Compliance**: Validates that every commit contains an exact `Signed-off-by` author match [.claude/skills/verify/SKILL.md:44-50].

```mermaid
graph TD
    A["Developer Request"] --> B["verify Skill .claude/skills/verify/SKILL.md"]
    B --> C["git status & diff checks"]
    C --> D["pre-commit run"]
    D --> E["Collection-Specific Pytest Execution"]
    E --> F["DCO Sign-Off Validation git log"]
    F --> G["Verification Report"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
*Figure 1: Verification Data Flow from Agent Skill to Code Execution*

Sources: [.claude/skills/verify/SKILL.md:1-52]()

### Reinforcement Learning Fine-Tuning (`rl-finetune-speech-llm`)

The `rl-finetune-speech-llm` skill provides references, execution environments, and data preparation scripts for Group Sequence Policy Optimization (GSPO) and related reinforcement learning algorithms on speech language models [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md:1-50].

- **Data Preparation Script**: `prepare_ascend.py` downloads datasets from Hugging Face Hub (e.g., `CAiRE/ASCEND`), subsamples records using deterministic SHA-256 hashing, formats conversation messages, and writes parquet manifests and `DATA_DONE.json` receipts [tests/collections/speechlm2/test_ascend_rl_example.py:23-79].
- **Evaluation Utilities**: `evaluate_asr.py` measures mixed error rate (MER) and character/word error rates during training pilots [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md:52-65].
- **Tokenization / Reward Metrics**: `mer_tokens` function in `nemo/collections/speechlm2/parts/metrics/mer.py` splits CJK characters and English words to compute uniform scoring units for RL rewards [nemo/collections/speechlm2/parts/metrics/mer.py:1-16].

```mermaid
graph TD
    A["HuggingFace Hub Dataset CAiRE/ASCEND"] --> B["prepare_ascend.py"]
    B --> C["Parquet Training File train.parquet"]
    C --> D["vlm_grpo.py Training Driver"]
    D --> E["evaluate_asr.py Pilot Evaluation"]
    E --> F["mer_tokens nemo/collections/speechlm2/parts/metrics/mer.py"]
    F --> G["Mixed Error Rate Reward Signal"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
*Figure 2: RL Fine-Tuning Dataflow and Reward Computation*

Sources: [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md:1-50](), [tests/collections/speechlm2/test_ascend_rl_example.py:1-89](), [nemo/collections/speechlm2/parts/metrics/mer.py:1-15]()

### PR Review and Quality Rubrics (`nemo-speech-pr-review`)

The `nemo-speech-pr-review` skill codifies the authoritative review rubric for NeMo Speech pull requests [.claude/skills/nemo-speech-pr-review/SKILL.md:1-12]. It defines two execution modes:
- **`light` (default)**: Evaluates public APIs, compatibility constraints, lazy manifest handling, batch-size edge cases, and dependency isolation [.claude/skills/pr-review/SKILL.md:44-52].
- **`strict`**: Elevates all should-fix findings to blocking status and audits edge cases under multi-gpu / multi-worker execution [.claude/skills/nemo-speech-pr-review/SKILL.md:53-57].

Workflow integration is handled via GitHub Action workflows (`.github/workflows/claude-review.yml`) and tested via automated assertions in `tests/utils/test_review_redirect.py` [.github/workflows/claude-review.yml:1-40], [tests/utils/test_review_redirect.py:1-108].

Sources: [.claude/skills/nemo-speech-pr-review/SKILL.md:1-128](), [.github/workflows/claude-review.yml:1-39](), [tests/utils/test_review_redirect.py:1-107]()

---

## Summary of Agent Skills and Core Code Mapping

| Skill Name | Primary Role | Key Code Entities / Scripts |
| :--- | :--- | :--- |
| `verify` | Pre-commit and PR validation | `.claude/skills/verify/SKILL.md`, `pre-commit`, `pytest` |
| `rl-finetune-speech-llm` | LLM reinforcement learning | `.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py`, `evaluate_asr.py`, `nemo/collections/speechlm2/parts/metrics/mer.py` |
| `nemo-speech-pr-review` | Formal PR review rubric | `.claude/skills/nemo-speech-pr-review/SKILL.md`, `.github/workflows/claude-review.yml` |
| `train-speech-llm` | Speech LLM pretraining / SFT | `examples/speechlm2/conf/salm_automodel.yaml`, `nemo/collections/speechlm2/` |
| `quantize-speech-llm` | Quantization & activation calibration | `scripts/speechlm2/quantization/` |
| `nemo-speech-asr-finetune` | ASR model adaptation | `nemo/collections/asr/`, `tutorials/` |

Sources: [.claude/skills/verify/SKILL.md:1-52](), [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md:1-50](), [nemo/collections/speechlm2/parts/metrics/mer.py:1-15]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/core.rst](docs/source/core/core.rst)
- [nemo/collections/asr/parts/submodules/spectr_augment.py](nemo/collections/asr/parts/submodules/spectr_augment.py)
- [nemo/collections/speechlm2/modules/perception.py](nemo/collections/speechlm2/modules/perception.py)
- [nemo/collections/speechlm2/parts/lr_only_resume.py](nemo/collections/speechlm2/parts/lr_only_resume.py)
- [nemo/collections/tts/g2p/models/ctc.py](nemo/collections/tts/g2p/models/ctc.py)
- [nemo/core/classes/common.py](nemo/core/classes/common.py)
- [nemo/core/classes/modelPT.py](nemo/core/classes/modelPT.py)
- [nemo/core/connectors/save_restore_connector.py](nemo/core/connectors/save_restore_connector.py)
- [tests/collections/asr/test_asr_modules.py](tests/collections/asr/test_asr_modules.py)
- [tests/collections/common/test_lhotse_dataloading.py](tests/collections/common/test_lhotse_dataloading.py)
- [tests/collections/common/test_lhotse_temperature_reweighting.py](tests/collections/common/test_lhotse_temperature_reweighting.py)
- [tests/collections/speechlm2/test_lr_only_resume.py](tests/collections/speechlm2/test_lr_only_resume.py)
- [tests/core/test_artifact_paths.py](tests/core/test_artifact_paths.py)
- [tests/core/test_g2p_artifact_compatibility.py](tests/core/test_g2p_artifact_compatibility.py)
- [tests/core/test_restored_artifacts.py](tests/core/test_restored_artifacts.py)
- [tests/core/test_save_restore.py](tests/core/test_save_restore.py)

</details>



The NeMo core framework provides a unified set of abstractions for building, training, and managing deep learning models across different speech and language domains. By leveraging **PyTorch Lightning** and **Hydra**, NeMo standardizes model lifecycle management, from semantic tensor validation to distributed checkpointing.

## Primary Abstractions

The framework is built upon three foundational pillars that bridge the gap between standard PyTorch modules and production-ready conversational AI models.

### ModelPT and NeuralModule
`ModelPT` is the base class for all NeMo models, inheriting from `lightning.pytorch.LightningModule` [nemo/core/classes/modelPT.py:60-63](). It serves as a wrapper that encapsulates the model architecture, data loaders, optimizers, and schedulers into a single, portable entity [nemo/core/classes/modelPT.py:65-79]().

`NeuralModule` extends `torch.nn.Module` to provide semantic typing and standardized input/output definitions. While `ModelPT` represents a full system (e.g., an ASR model like `EncDecCTCModel`), `NeuralModule` represents functional building blocks (e.g., an encoder or a decoder) [nemo/core/classes/modelPT.py:36]().

### Neural Types
The `NeuralType` system provides a mechanism for semantic tensor validation. Unlike standard PyTorch which only checks tensor shapes and dtypes, NeMo's typing system validates the **meaning** of the data (e.g., distinguishing between a Mel-spectrogram and a linear spectrogram) and its axis semantics (e.g., Batch, Time, Dimension) [nemo/core/classes/common.py:46-48]().

### SaveRestoreConnector
NeMo uses a specialized `.nemo` file format, which is a tar archive containing the model weights, configuration, and required artifacts (like tokenizers or lexicons). The `SaveRestoreConnector` manages the serialization and reconstruction of these models across different environments [nemo/core/connectors/save_restore_connector.py:44-51]().

---

## Code Entity Mapping

The following diagrams illustrate how the natural language concepts of the NeMo framework map to specific classes and files in the codebase.

### Core Class Hierarchy
```mermaid
graph TD
    subgraph "Lightning Integration"
        PL["LightningModule"]
    end

    subgraph "NeMo Core Classes"
        Model["Model"]
        MPT["ModelPT"]
        NM["NeuralModule"]
        Typing["Typing"]
    end

    PL --> MPT
    Model --> MPT
    NM --> Typing
    MPT --> NM
    
    subgraph "Functionality"
        SRC["SaveRestoreConnector"]
        TC["@typecheck"]
    end

    MPT -- "uses" --> SRC
    Typing -- "provides" --> TC
```
**Sources:** [nemo/core/classes/modelPT.py:52-57](), [nemo/core/classes/module.py:27-35](), [nemo/core/classes/common.py:16-52]()

### Training and Optimization Logic
```mermaid
graph LR
    subgraph "Optimization Space"
        EXPM["exp_manager"]
        OPT["Optimizer Registry"]
        SCHED["LR Schedulers"]
    end

    subgraph "Model Entities"
        MPT_INST["ModelPT Instance"]
        CFG["DictConfig"]
    end

    CFG --> MPT_INST
    EXPM -- "configures" --> MPT_INST
    MPT_INST -- "calls" --> OPT
    MPT_INST -- "calls" --> SCHED
```
**Sources:** [nemo/utils/exp_manager.py:37-55](), [nemo/core/classes/modelPT.py:130-137](), [nemo/core/optim/lr_scheduler.py:39-49]()

---

## Subsystem Overviews

### [ModelPT and NeuralModule Abstractions](#2.1)
`ModelPT` handles the lifecycle of a model, including configuration via Hydra `DictConfig` [nemo/core/classes/modelPT.py:109-124](), artifact registration, and setup of data loaders [nemo/core/classes/modelPT.py:152-171](). `NeuralModule` enforces the implementation of `input_types` and `output_types` to ensure modules can be safely composed.

For details, see [ModelPT and NeuralModule Abstractions](#2.1).

### [Neural Types System](#2.2)
This system utilizes `ElementType` to define what is inside a tensor (e.g., `LogitsType`, `MelSpectrogramType`) and `AxisType` to define the dimensions (e.g., `AxisKind.Batch`, `AxisKind.Time`). The `@typecheck` decorator validates these types at runtime during the `forward` pass [nemo/core/classes/common.py:53-57]().

For details, see [Neural Types System](#2.2).

### [Experiment Manager and Checkpointing](#2.3)
The `exp_manager` is a high-level utility that configures PyTorch Lightning Trainers with NeMo-specific defaults. It manages logging (TensorBoard, WandB, MLFlow), automated checkpointing with `NeMoModelCheckpoint`, and handles cluster-specific features like preemption signaling and auto-resumption.

For details, see [Experiment Manager and Checkpointing](#2.3).

### [Optimizers and Learning Rate Schedulers](#2.4)
NeMo provides a registry for common optimizers (Adam, Fused Adam, LAMB, Muon, Distributed Fused Adam) and complex LR schedulers. These are configured via the `optim` section of the model configuration and instantiated via `prepare_lr_scheduler` [nemo/core/classes/modelPT.py:34-39]().

For details, see [Optimizers and Learning Rate Schedulers](#2.4).

### [Adapter Framework](#2.5)
The Adapter framework allows for Parameter-Efficient Fine-Tuning (PEFT) by injecting small, trainable modules into frozen `NeuralModule` instances. This is managed via mixins such as `AdapterModuleMixin` and `ASRAdapterMixin`, which enable adding, enabling, and disabling adapters without modifying core architecture code.

For details, see [Adapter Framework](#2.5).

---

## Model Serialization Workflow

The following diagram demonstrates the lifecycle of a `.nemo` file, from training to restoration, involving the `SaveRestoreConnector` and `AppState`.

```mermaid
sequenceDiagram
    participant Script as Training Script
    participant MPT as ModelPT Instance
    participant SRC as SaveRestoreConnector
    participant Disk as .nemo File (Tar)

    Note over Script, Disk: Saving Process
    Script->>MPT: save_to("model.nemo")
    MPT->>SRC: save_to(model, path)
    SRC->>Disk: Pack weights, config.yaml, and artifacts
    
    Note over Script, Disk: Restoration Process
    Script->>MPT: restore_from("model.nemo")
    MPT->>SRC: restore_from(cls, path)
    SRC->>Disk: Extract to Temp
    SRC->>MPT: instantiate with config.yaml
    SRC->>MPT: load_state_dict(weights.ckpt)
    MPT->>Script: Ready for Inference/Fine-tuning
```
**Sources:** [nemo/core/classes/modelPT.py:60-145](), [nemo/core/connectors/save_restore_connector.py:44-110]()

### Key Serialization Methods
| Method | Description | Source |
| :--- | :--- | :--- |
| `save_to()` | Exports the entire model, config, and artifacts into a `.nemo` tarball. | [nemo/core/connectors/save_restore_connector.py:64-108]() |
| `load_config_and_state_dict()` | Restores configuration and model weights from a `.nemo` archive. | [nemo/core/connectors/save_restore_connector.py:109-141]() |
| `register_artifact()` | Links local files (like tokenizers) to the model config for inclusion in the tarball. | [tests/core/test_artifact_paths.py:46-55]() |

**Sources:**
- `ModelPT` implementation: [nemo/core/classes/modelPT.py:60-145]()
- `SaveRestoreConnector` implementation: [nemo/core/connectors/save_restore_connector.py:44-110]()
- Artifact paths test suite: [tests/core/test_artifact_paths.py:13-55]()

---

# Page: ModelPT and NeuralModule Abstractions

# ModelPT and NeuralModule Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/core.rst](docs/source/core/core.rst)
- [nemo/collections/tts/g2p/models/ctc.py](nemo/collections/tts/g2p/models/ctc.py)
- [nemo/core/classes/modelPT.py](nemo/core/classes/modelPT.py)
- [nemo/core/connectors/save_restore_connector.py](nemo/core/connectors/save_restore_connector.py)
- [tests/core/test_artifact_paths.py](tests/core/test_artifact_paths.py)
- [tests/core/test_g2p_artifact_compatibility.py](tests/core/test_g2p_artifact_compatibility.py)
- [tests/core/test_restored_artifacts.py](tests/core/test_restored_artifacts.py)
- [tests/core/test_safe_instantiate.py](tests/core/test_safe_instantiate.py)
- [tests/core/test_save_restore.py](tests/core/test_save_restore.py)

</details>



## Purpose and Scope
This page provides a deep technical dive into the foundational core abstractions of NVIDIA NeMo Speech: `NeuralModule` [nemo/core/classes/module.py:26](), `ModelPT` [nemo/core/classes/modelPT.py:60](), the semantic typing and `@typecheck` system [nemo/core/classes/common.py:466](), the `.nemo` archive format managed by `SaveRestoreConnector` [nemo/core/connectors/save_restore_connector.py:44](), and safe model instantiation [nemo/core/classes/common.py:27]().

---

## NeuralModule

The `NeuralModule` class is the primary building block for neural network architectures in NeMo, inheriting directly from `torch.nn.Module` [nemo/core/classes/module.py:26-28](). It extends standard PyTorch modules by implementing the `Typing` interface [nemo/core/classes/common.py:466-468](), enabling automated validation of tensor shapes and semantic meanings during execution.

### Functional Blocks and Data Flow
NeuralModules compose together to form complex architectures. Submodules define `input_types` and `output_types` attributes mapping port names to `NeuralType` instances. When execution reaches the `forward()` method decorated with `@typecheck()`, the framework intercepts inputs and outputs to validate them against these schemas [nemo/core/classes/common.py:914-1054]().

**Sources:** [nemo/core/classes/module.py:26-45](), [nemo/core/classes/common.py:466-512](), [nemo/core/classes/common.py:914-1054]()

---

## ModelPT: The PyTorch Lightning Wrapper

`ModelPT` is the abstract base class for all NeMo models [nemo/core/classes/modelPT.py:60-63](). It inherits from `lightning.pytorch.LightningModule` and the NeMo `Model` interface [nemo/core/classes/modelPT.py:60]().

### Key Responsibilities
- **Configuration Management**: Accepts a Hydra `DictConfig` [nemo/core/classes/modelPT.py:65](), normalizing it via `model_utils.convert_model_config_to_dict_config` and `maybe_update_config_version` [nemo/core/classes/modelPT.py:110-113](). It injects target paths and package versions (`nemo_version`) automatically [nemo/core/classes/modelPT.py:122-129]().
- **Data Loading Hooks**: Exposes lifecycle methods and config hooks (`train_ds`, `validation_ds`, `test_ds`) to set up dataloaders eagerly or defer setup [nemo/core/classes/modelPT.py:152-171]().
- **Serialization Lifecycle**: Manages model checkpointing, weight extraction, and artifact binding via `SaveRestoreConnector` [nemo/core/classes/modelPT.py:144]().

### Model Lifecycle Functions

| Function | Description |
| :--- | :--- |
| `register_artifact` | Binds a config key to a local file path, tracking it for inclusion in `.nemo` archives [tests/core/test_artifact_paths.py:52-54](). |
| `save_to` | Serializes the model configuration (`model_config.yaml`), weights (`model_weights.ckpt`), and registered artifacts into a `.nemo` tar archive using `SaveRestoreConnector.save_to()` [nemo/core/connectors/save_restore_connector.py:64-99](). |
| `restore_from` | Unpacks a `.nemo` archive, reconstructs the configuration, instantiates the model class, and loads state dict weights [nemo/core/connectors/save_restore_connector.py:109-141](). |
| `from_pretrained` | Downloads and restores a pretrained model checkpoint from NGC or HuggingFace Hub [docs/source/core/core.rst:24-28](). |

**Sources:** [nemo/core/classes/modelPT.py:60-171](), [nemo/core/connectors/save_restore_connector.py:64-141](), [docs/source/core/core.rst:24-28]()

---

## The .nemo File Format and SaveRestoreConnector

A `.nemo` file is a `tar.gz` archive bundling everything required to reproduce a conversational AI model [nemo/core/connectors/save_restore_connector.py:69]().

### Internal Archive Structure
1. `model_config.yaml`: OmegaConf-compatible configuration file containing model architecture parameters, dataset configs, and artifact references [nemo/core/connectors/save_restore_connector.py:56]().
2. `model_weights.ckpt`: PyTorch state dictionary representing model weights [nemo/core/connectors/save_restore_connector.py:57]().
3. **Artifact Files**: External dependencies such as BPE tokenizer models (`tokenizer.model`) or vocabulary files (`vocab.txt`) registered via `register_artifact` [nemo/collections/tts/g2p/models/ctc.py:147]().

### Security and Artifact Resolution
During restoration (`restore_from`), `SaveRestoreConnector` extracts the archive into a temporary folder and sets `AppState().nemo_file_folder` and `AppState().is_model_being_restored = True` [nemo/core/connectors/save_restore_connector.py:152-154](). 
- The `register_artifact` method verifies that any referenced file resolves safely *inside* the restored archive folder unless `allow_external_artifacts=True` is explicitly passed to the connector [tests/core/test_artifact_paths.py:27-43](), [tests/core/test_restored_artifacts.py:138-144](). This prevents path traversal vulnerabilities.

Title: Model Restoration Data Flow
```mermaid
graph TD
    A["restore_from(path.nemo)"] --> B["SaveRestoreConnector.load_config_and_state_dict"]
    B --> C["_unpack_nemo_file to temp_dir"]
    C --> D["Load model_config.yaml"]
    D --> E["Resolve Artifact Paths in Config"]
    E --> F["Instantiate Class via _target_"]
    F --> G["Load model_weights.ckpt into state_dict"]
    G --> H["Model Ready"]
```
**Sources:** [nemo/core/connectors/save_restore_connector.py:44-154](), [tests/core/test_artifact_paths.py:27-74](), [tests/core/test_restored_artifacts.py:69-145]()

---

## Semantic Typing and Typecheck System

NeMo uses a semantic typing system to validate tensor compatibility across `NeuralModule` boundaries.

### Components
- **NeuralType**: Combines semantic element descriptions (`ElementType`, e.g., `AudioSignal`, `LengthsType`) with dimensional axes (`AxisType`, e.g., `BatchTag`, `TimeTag`) [nemo/core/classes/common.py:46]().
- **@typecheck Decorator**: Intercepts `forward()` calls on `NeuralModule` instances to validate input and output ports against their declared type schemas [nemo/core/classes/common.py:914-1054]().

Title: Typing System Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        T1["InputPortDefinition"]
        T2["OutputPortDefinition"]
        T3["RuntimeValidation"]
    end

    subgraph "CodeEntitySpace"
        T1 --- E1["NeuralModule.input_types"]
        T2 --- E2["NeuralModule.output_types"]
        T3 --- E3["@typecheck decorator"]
        
        E1 --- NT["NeuralType class"]
        E2 --- NT
        E3 --- TC["nemo.core.classes.common.typecheck"]
    end
```
**Sources:** [nemo/core/classes/common.py:466-512](), [nemo/core/classes/common.py:914-1054]()

---

## Model Hierarchy and Safe Instantiation

NeMo utilizes Hydra configuration specifications (`_target_`) combined with a security hardening layer to instantiate modules and models dynamically.

### Safe Instantiation Mechanics
To prevent arbitrary code execution via malicious configuration files, `safe_instantiate` inspects the `_target_` class path against an approved allowlist (`ALLOWED_TARGET_PREFIXES` and exact safe targets like `torch.nn.*`, `lightning.pytorch.*`, and approved flash optimizations) before calling Hydra instantiation [tests/core/test_safe_instantiate.py:76-132]().

Title: Class Hierarchy and Instantiation Flow
```mermaid
classDiagram
    class Model {
        <<interface>>
        +from_config_dict()
        +to_config_dict()
    }
    class Typing {
        <<interface>>
        +input_types()
        +output_types()
    }
    class NeuralModule {
        +forward()
    }
    class LightningModule {
        +training_step()
        +validation_step()
    }
    class ModelPT {
        +save_to()
        +restore_from()
        +setup_optimization()
        +register_artifact()
    }

    Model <|-- ModelPT
    LightningModule <|-- ModelPT
    Typing <|-- NeuralModule
    NeuralModule <|-- ASRModel
    ASRModel <|-- EncDecCTCModel
    ModelPT <|-- ASRModel
```

Title: Safe Instantiation Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["ConfigurationTargetCheck"]
        S2["SafeObjectInstantiation"]
    end

    subgraph "CodeEntitySpace"
        S1 --- C1["_is_target_allowed"]
        S2 --- C2["safe_instantiate"]
        C1 --- C2
        C2 --- C3["hydra.utils.instantiate"]
    end
```
**Sources:** [nemo/core/classes/common.py:27-123](), [nemo/core/classes/modelPT.py:60-150](), [tests/core/test_safe_instantiate.py:65-173]()

---

# Page: Neural Types System

# Neural Types System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/parts/submodules/spectr_augment.py](nemo/collections/asr/parts/submodules/spectr_augment.py)
- [nemo/collections/speechlm2/modules/perception.py](nemo/collections/speechlm2/modules/perception.py)
- [nemo/collections/speechlm2/parts/lr_only_resume.py](nemo/collections/speechlm2/parts/lr_only_resume.py)
- [nemo/core/classes/common.py](nemo/core/classes/common.py)
- [tests/collections/asr/test_asr_modules.py](tests/collections/asr/test_asr_modules.py)
- [tests/collections/common/test_lhotse_dataloading.py](tests/collections/common/test_lhotse_dataloading.py)
- [tests/collections/common/test_lhotse_temperature_reweighting.py](tests/collections/common/test_lhotse_temperature_reweighting.py)
- [tests/collections/speechlm2/test_lr_only_resume.py](tests/collections/speechlm2/test_lr_only_resume.py)

</details>



## Purpose and Scope

The Neural Types System is NeMo's semantic validation layer for tensors. It extends standard shape-based checking by enforcing semantic consistency for both the **axes** (what each dimension represents) and the **elements** (what the data values represent) of a tensor [nemo/core/neural_types/neural_type.py:31-44](). This system prevents common modeling errors, such as passing log-probabilities into a function expecting raw logits or confusing batch and time dimensions.

Sources: [nemo/core/neural_types/neural_type.py:31-44]()

---

## Core Abstractions

The system is built on three primary components defined in `nemo.core.neural_types`:

### 1. AxisType
Defines the semantics of a tensor dimension. It uses `AxisKind` to identify common dimensions like Batch (`B`), Time (`T`), Channel (`C`), or Dimension (`D`) [nemo/core/neural_types/axes.py:24-42]().
*   **String representation**: Short forms like `('B', 'C', 'H', 'W')` are automatically converted to `AxisType` objects during initialization [nemo/core/neural_types/neural_type.py:81-87]().

### 2. ElementType
An abstract base class representing the semantics of the data stored inside the tensor [nemo/core/neural_types/elements.py:69-71]().
*   **Examples**: `LogitsType`, `LogprobsType`, `AudioSignal`, `SpectrogramType`, `LengthsType` [nemo/core/neural_types/elements.py:23-66]().
*   **Parametrization**: Types can have parameters (e.g., `sample_rate`) via the `type_parameters` property [nemo/core/neural_types/elements.py:84-90]().
*   **Comparison**: Elements use Python inheritance for checking. A subclass (e.g., `MelSpectrogramType`) is considered `LESS` than its parent (`SpectrogramType`), meaning it is more specific and thus compatible with ports expecting the parent type [nemo/core/neural_types/elements.py:105-113]().

### 3. NeuralType
The container class that pairs `axes` with an `elements_type` [nemo/core/neural_types/neural_type.py:31-44](). It is the primary entity used in `input_types` and `output_types` definitions.

Sources: [nemo/core/neural_types/neural_type.py:31-91](), [nemo/core/neural_types/axes.py:24-42](), [nemo/core/neural_types/elements.py:23-113]()

---

## Type Validation Workflow

NeMo performs type checking using the `@typecheck` decorator. When a method (typically `forward`) is decorated, NeMo intercepts the call to validate that the input tensors match the `NeuralType` specified in the module's `input_types` property [nemo/core/classes/common.py:465-485]().

### Semantic Comparison Logic
The comparison between two `NeuralType` objects (e.g., a produced output vs. a required input) results in a `NeuralTypeComparisonResult` [nemo/core/neural_types/comparison.py:23-32]():

| Result | Description |
| :--- | :--- |
| `SAME` | Perfect match of axes and element semantics [nemo/core/neural_types/comparison.py:24](). |
| `LESS` / `GREATER` | One type is a subtype/supertype of another [nemo/core/neural_types/comparison.py:25-26](). |
| `TRANSPOSE_SAME` | Elements match, but axes are swapped (e.g., `[B, T, D]` vs `[T, B, D]`) [nemo/core/neural_types/neural_type.py:122-122](). |
| `DIM_INCOMPATIBLE` | Number of dimensions does not match [nemo/core/neural_types/neural_type.py:128-128](). |
| `INCOMPATIBLE` | Fundamental semantic mismatch [nemo/core/neural_types/comparison.py:30-30](). |

### System Architecture Diagram
The following diagram bridges the Natural Language Space to the Code Entity Space by associating high-level semantic concepts with their corresponding code symbols in `nemo.core`.

**Neural Type Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Semantics)"
        S1[""Audio Signal Semantics""]
        S2[""Log-Probabilities Semantics""]
    end

    subgraph "Code Entity Space (nemo.core)"
        NM[""NeuralModule""]
        TC[""typecheck decorator""]
        NT[""NeuralType""]
        ET[""ElementType (e.g. LogprobsType)""]
        AT[""AxisType (e.g. AxisKind.Batch)""]
    end

    subgraph "Runtime Execution"
        F[""forward()""]
        V[""NeuralType.compare()""]
        CR[""NeuralTypeComparisonResult""]
    end

    S1 --> ET
    S2 --> ET
    NM -- "defines input_types" --> NT
    NT -- "contains" --> ET
    NT -- "contains" --> AT
    TC -- "wraps" --> F
    F -- "triggers" --> V
    V -- "returns" --> CR
    CR -- "raises error if incompatible" --> NT
```
Sources: [nemo/core/neural_types/neural_type.py:93-132](), [nemo/core/classes/common.py:465-500](), [nemo/core/neural_types/comparison.py:23-32]()

---

## Implementation in Custom Modules

To utilize the typing system, a class inheriting from `NeuralModule` or `ModelPT` must define `input_types` and `output_types` as properties returning a dictionary of `{port_name: NeuralType}` [nemo/collections/asr/models/ctc_models.py:43-49]().

### Port Semantic Mapping Diagram
The following diagram illustrates how runtime ports and their semantic types bridge abstract domain concepts to concrete module methods in the ASR collection.

**Port Semantic Mapping**
```mermaid
graph LR
    subgraph "Module: Preprocessor (nemo.collections.asr.modules)"
        I1[""input_signal: AudioSignal""]
        O1[""processed_signal: SpectrogramType""]
    end

    subgraph "Module: Encoder (nemo.collections.asr.modules)"
        I2[""audio_signal: SpectrogramType""]
        O2[""outputs: AcousticEncodedRepresentation""]
    end

    subgraph "Module: Decoder (nemo.collections.asr.modules)"
        I3[""encoder_output: AcousticEncodedRepresentation""]
        O3[""logprobs: LogprobsType""]
    end

    O1 -- "Compatible" --> I2
    O2 -- "Compatible" --> I3
```
Sources: [nemo/collections/asr/models/ctc_models.py:43-49](), [nemo/collections/asr/models/rnnt_models.py:49-53](), [nemo/core/neural_types/elements.py:23-66]()

---

## Global Configuration and Disabling

While neural types provide safety, they can be disabled globally for performance or debugging [nemo/core/classes/common.py:54-55]().

*   `_TYPECHECK_ENABLED`: If `False`, the `@typecheck` decorator becomes a no-op [nemo/core/classes/common.py:488-490]().
*   `_TYPECHECK_SEMANTIC_CHECK_ENABLED`: If `False`, only basic Python type hints are checked, skipping semantic `NeuralType` comparison.
*   **TorchScript Support**: Neural types are suppressed during `torch.jit.is_scripting()` to ensure compatibility with PyTorch's compiler [nemo/core/neural_types/neural_type.py:47-52](). Comparison results default to `SAME` under scripting to avoid runtime overhead [nemo/core/neural_types/neural_type.py:96-98]().

Sources: [nemo/core/classes/common.py:54-55](), [nemo/core/classes/common.py:485-510](), [nemo/core/neural_types/neural_type.py:96-98](), [nemo/core/neural_types/elements.py:100-103]()

---

# Page: Experiment Manager and Checkpointing

# Experiment Manager and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/exp_manager.rst](docs/source/core/exp_manager.rst)
- [nemo/collections/asr/parts/submodules/adapters/__init__.py](nemo/collections/asr/parts/submodules/adapters/__init__.py)
- [nemo/collections/common/callbacks/ema.py](nemo/collections/common/callbacks/ema.py)
- [nemo/collections/common/parts/adapter_modules.py](nemo/collections/common/parts/adapter_modules.py)
- [nemo/collections/speechlm2/parts/optim_setup.py](nemo/collections/speechlm2/parts/optim_setup.py)
- [nemo/core/classes/mixins/adapter_mixin_strategies.py](nemo/core/classes/mixins/adapter_mixin_strategies.py)
- [nemo/core/config/pytorch_lightning.py](nemo/core/config/pytorch_lightning.py)
- [nemo/lightning/callback_group.py](nemo/lightning/callback_group.py)
- [nemo/lightning/one_logger_callback.py](nemo/lightning/one_logger_callback.py)
- [nemo/lightning/speech_throughput.py](nemo/lightning/speech_throughput.py)
- [nemo/utils/callbacks/nemo_model_checkpoint.py](nemo/utils/callbacks/nemo_model_checkpoint.py)
- [nemo/utils/exp_manager.py](nemo/utils/exp_manager.py)
- [pyproject.toml](pyproject.toml)
- [tests/lightning/test_one_logger_callback.py](tests/lightning/test_one_logger_callback.py)
- [uv.lock](uv.lock)

</details>



This page covers the core experiment management, checkpoint persistence, preemption resilience, and telemetry infrastructure in NVIDIA NeMo Speech. It details `exp_manager`, `NeMoModelCheckpoint`, distributed checkpoints, asynchronous saving, EMA, preemption handlers, and the multi-logger setup incorporating OneLogger telemetry and modality-specific throughput policies.

---

## The `exp_manager` Function and Callback Infrastructure

The `exp_manager` function is the primary entry point for setting up experiment tracking, logging directories, and training callbacks in PyTorch Lightning (PTL) [nemo/utils/exp_manager.py:228](). It consumes a `DictConfig` (typically specified via Hydra) and configures the `lightning.pytorch.Trainer`.

### Implementation and Data Flow
When executed, `exp_manager` performs the following initialization sequence:
1.  **Directory Setup**: Resolves the experiment directory (`exp_dir`) based on project name, experiment name, and version identifiers [nemo/utils/exp_manager.py:228-305]().
2.  **Logger Initialization**: Instantiates configured loggers (TensorBoard, WandB, MLFlow, DLLogger, ClearML) and hooks them into the PTL Trainer [nemo/utils/exp_manager.py:387-573]().
3.  **Callback Injection**: Attaches system callbacks including `NeMoModelCheckpoint`, `EMA`, `PreemptionCallback`, and iterative pseudo-labeling stoppers [nemo/utils/exp_manager.py:596-728]().
4.  **Resume Resolution**: Detects existing checkpoints to populate `resume_from_checkpoint` parameters automatically [nemo/utils/exp_manager.py:730-804]().

### System Architecture Diagram

The following diagram bridges the high-level concepts of experiment management to their concrete implementations in the codebase.

**Experiment Management Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Experiment Configuration"]
        B["Training Lifecycle Hooks"]
        C["Model Persistence"]
        D["Telemetry & Logging"]
    end

    subgraph "Code Entity Space"
        A --> E["exp_manager()"]
        E --> F["CallbackParams"]
        B --> G["PreemptionCallback"]
        B --> H["EMA"]
        B --> IP["IPLEpochStopper"]
        C --> I["NeMoModelCheckpoint"]
        C --> J["AsyncFinalizableCheckpointIO"]
        D --> K["TensorBoardLogger"]
        D --> L["WandbLogger"]
        D --> OL["OneLoggerNeMoCallback"]
    end

    F -- "defined in" --> M["nemo/utils/exp_manager.py"]
    I -- "extends" --> N["lightning.pytorch.callbacks.ModelCheckpoint"]
    IP -- "defined in" --> O["nemo/collections/common/callbacks/ipl_epoch_stopper.py"]
    OL -- "managed by" --> CG["CallbackGroup"]
```
Sources: [nemo/utils/exp_manager.py:143-175](), [nemo/utils/callbacks/nemo_model_checkpoint.py:38-59](), [nemo/lightning/callback_group.py:27-53](), [nemo/lightning/one_logger_callback.py:98-142]()

---

## Checkpointing and Model Persistence

NeMo extends standard PTL checkpointing via `NeMoModelCheckpoint` to handle `.nemo` file packaging, distributed checkpoints, and safety guarantees [nemo/utils/callbacks/nemo_model_checkpoint.py:40-45]().

### `NeMoModelCheckpoint`
`NeMoModelCheckpoint` subclasses PTL's `ModelCheckpoint` to ensure that top-performing models (evaluated against a `monitor` metric) are archived as portable `.nemo` files alongside native checkpoints [nemo/utils/callbacks/nemo_model_checkpoint.py:40-45]().

*   **Automatic `.nemo` Packaging**: Saves final model states upon training completion [nemo/utils/callbacks/nemo_model_checkpoint.py:311-330]().
*   **Unfinished Checkpoint Markers**: Appends an `UNFINISHED_CHECKPOINT_SUFFIX` (`-unfinished`) during writes [nemo/utils/callbacks/nemo_model_checkpoint.py:47](). The suffix is stripped only after successful synchronization across ranks.
*   **EMA Integration**: Coordinates with the `EMA` callback to persist averaged weight states [nemo/utils/callbacks/nemo_model_checkpoint.py:441-455]().
*   **Top-K Previous Run Recovery**: Reconstructs `best_k_models` states when resuming from disk to maintain strict checkpoint rotation rules [nemo/utils/callbacks/nemo_model_checkpoint.py:95-160]().

### Distributed Checkpointing & Asynchronous I/O
For large-scale models utilizing Tensor or Pipeline Parallelism, NeMo integrates with `AsyncFinalizableCheckpointIO` to offload blocking serialization to background workers [nemo/utils/callbacks/nemo_model_checkpoint.py:34-34]().

**Distributed Checkpoint Data Flow**
```mermaid
sequenceDiagram
    participant T as "lightning.pytorch.Trainer"
    participant NMC as "NeMoModelCheckpoint"
    participant IO as "AsyncFinalizableCheckpointIO"
    participant MCORE as "megatron.core.dist_checkpointing"
    participant D as "StorageBackend"

    T->>NMC: "on_save_checkpoint()"
    NMC->>NMC: "Check EMA and Rank State"
    NMC->>IO: "save_checkpoint(path + '-unfinished')"
    IO->>MCORE: "schedule_async_request()"
    MCORE-->>IO: "AsyncRequest handle"
    Note over MCORE,D: Background asynchronous write
    T->>NMC: "on_train_batch_end()"
    NMC->>IO: "maybe_finalize_save_checkpoint()"
    IO->>D: "Finalize rename / remove suffix"
    NMC->>D: "Export portable .nemo artifact"
```
Sources: [nemo/utils/callbacks/nemo_model_checkpoint.py:270-300](), [nemo/utils/callbacks/dist_ckpt_io.py:88-112]()

---

## Resume and Preemption Handling

### `resume_if_exists` Logic
The `exp_manager` inspects the experiment directory (`exp_dir`) to automate resumption [nemo/utils/exp_manager.py:730-804]().
*   When `resume_if_exists=True`, it scans for `*-last.ckpt` or the latest numerical checkpoint [nemo/utils/exp_manager.py:743-760]().
*   It ignores corrupted or half-written checkpoints carrying the `-unfinished` marker [nemo/utils/callbacks/nemo_model_checkpoint.py:47]().

### Preemption Handling
The `PreemptionCallback` listens for cluster scheduler signals (e.g., `SIGTERM` or `SIGUSR1`) [nemo/utils/exp_manager.py:657-665](). Upon receipt, it triggers an immediate checkpoint save routine to prevent data loss before job termination [nemo/utils/callbacks/preemption.py:23-55]().

Sources: [nemo/utils/exp_manager.py:730-804](), [nemo/utils/callbacks/preemption.py:23-55]()

---

## Exponential Moving Average (EMA)

The `EMA` callback maintains a secondary shadow parameter set representing an exponential moving average of training weights [nemo/collections/common/callbacks/ema.py:30-58]().
*   **Decay Configuration**: Controlled via a decay parameter ($0 \le \text{decay} \le 1$) [nemo/collections/common/callbacks/ema.py:52]().
*   **Validation Swapping**: Automatically swaps model weights to EMA values during evaluation (`on_validation_start`) and restores training weights afterwards [nemo/collections/common/callbacks/ema.py:73-79]().
*   **Checkpoint Persistence**: Saves an associated `-EMA.ckpt` state dict [nemo/collections/common/callbacks/ema.py:135-142]().

Sources: [nemo/utils/exp_manager.py:188-194](), [nemo/collections/common/callbacks/ema.py:30-158]()

---

## Multi-Logger Setup and OneLogger Telemetry

NeMo supports concurrent logging to multiple backends managed via `exp_manager` [nemo/utils/exp_manager.py:387-573]().

| Logger Backends | Configuration Key | Implementation Class |
| :--- | :--- | :--- |
| **TensorBoard** | `create_tensorboard_logger` | `TensorBoardLogger` [nemo/utils/exp_manager.py:408]() |
| **WandB** | `create_wandb_logger` | `WandbLogger` [nemo/utils/exp_manager.py:431]() |
| **MLFlow** | `create_mlflow_logger` | `MLFlowLogger` [nemo/utils/exp_manager.py:479]() |
| **DLLogger** | `create_dllogger_logger` | `nemo.utils.loggers.DLLogger` [nemo/utils/exp_manager.py:537]() |
| **ClearML** | `create_clearml_logger` | `nemo.utils.loggers.ClearMLLogger` [nemo/utils/exp_manager.py:557]() |

### OneLogger Telemetry & Throughput Policies
For production telemetry, NeMo Speech integrates `OneLoggerNeMoCallback` through the `CallbackGroup` singleton dispatcher [nemo/lightning/callback_group.py:27-53](), [nemo/lightning/one_logger_callback.py:98-142](). 

Because NeMo training batches contain dynamic modalities (audio waveforms, token sequences, spectrogram frames), throughput cannot be safely computed using static batch sizes. Instead, collections register custom `SpeechThroughputPolicy` implementations via the `@register_throughput_policy` decorator [nemo/lightning/speech_throughput.py:103-146]().

**Throughput Measurement Flow**
```mermaid
graph TD
    subgraph "Execution Flow"
        A["Trainer Training Batch"] --> B["CallbackGroup.on_train_batch_end"]
        B --> C["OneLoggerNeMoCallback._report_throughput"]
        C --> D["select_throughput_policy(model)"]
        D --> E["SpeechThroughputPolicy.measure(model, batch)"]
        E --> F["ThroughputValue (Deferred CUDA Tensors)"]
        F --> G["TrainingTelemetryProvider.recorder.event()"]
    end
```
Sources: [nemo/lightning/callback_group.py:127-143](), [nemo/lightning/one_logger_callback.py:182-200](), [nemo/lightning/speech_throughput.py:103-158]()

---

# Page: Optimizers and Learning Rate Schedulers

# Optimizers and Learning Rate Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/core/config/__init__.py](nemo/core/config/__init__.py)
- [nemo/core/config/modelPT.py](nemo/core/config/modelPT.py)
- [nemo/core/config/optimizers.py](nemo/core/config/optimizers.py)
- [nemo/core/config/schedulers.py](nemo/core/config/schedulers.py)
- [nemo/core/optim/__init__.py](nemo/core/optim/__init__.py)
- [nemo/core/optim/lr_scheduler.py](nemo/core/optim/lr_scheduler.py)
- [nemo/core/optim/muon.py](nemo/core/optim/muon.py)
- [nemo/core/optim/optimizers.py](nemo/core/optim/optimizers.py)
- [nemo/core/optim/param_groups.py](nemo/core/optim/param_groups.py)
- [tests/core/test_muon.py](tests/core/test_muon.py)
- [tests/core/test_optim_param_group_rules.py](tests/core/test_optim_param_group_rules.py)
- [tests/core/test_optimizers_schedulers.py](tests/core/test_optimizers_schedulers.py)

</details>



## Purpose and Scope
This wiki page documents NeMo's optimization and learning rate scheduling infrastructure, which extends PyTorch and PyTorch Lightning to support large-scale speech and language model training. It covers the optimizer registry (including standard PyTorch optimizers, NVIDIA Apex fused optimizers, Megatron distributed variants, and the `Muon` optimizer), parameter group rule generation via `apply_param_group_rules()`, phase-based learning rate scheduler policies, distributed optimization wrappers, and batch size calibration utilities integrated with the experiment manager.

---

## 1. Optimizer Registry

NeMo maintains an internal registry of available optimizers, mapping string identifiers to their respective implementation classes and parameter configurations [nemo/core/optim/optimizers.py:33-48](). This registry enables flexible configuration via Hydra, allowing users to switch between standard PyTorch optimizers, custom architectures like `Muon`, and high-performance NVIDIA Apex variants.

### Supported Optimizers
The registry includes standard PyTorch optimizers, experimental optimization algorithms, and high-performance GPU implementations:

| Optimizer Key | Class / Source | Description |
|:---|:---|:---|
| `sgd` | `torch.optim.SGD` | Standard Stochastic Gradient Descent [nemo/core/optim/optimizers.py:36](). |
| `adam` | `torch.optim.Adam` | Standard Adam optimizer [nemo/core/optim/optimizers.py:37](). |
| `adamw` | `torch.optim.AdamW` | Adam with decoupled weight decay [nemo/core/optim/optimizers.py:38](). |
| `novograd` | `Novograd` | Layer-wise adaptive moments optimizer [nemo/core/optim/optimizers.py:44](). |
| `muon` | `Muon` | Momentum Orthogonalized by Newton-Schulz with AdamW fallback [nemo/core/optim/muon.py:16-29](). |
| `adafactor` | `Adafactor` | Memory-efficient factorization-based optimizer [nemo/core/optim/optimizers.py:45](). |
| `fused_adam` | `apex.optimizers.FusedAdam` | High-performance Adam for NVIDIA GPUs [nemo/core/optim/optimizers.py:56](). |
| `lamb` | `apex.optimizers.FusedLAMB` | Large Batch Optimization [nemo/core/optim/optimizers.py:55](). |
| `distributed_fused_adam` | `MegatronDistributedFusedAdam` | ZeRO-powered distributed optimizer wrapper [nemo/core/optim/optimizers.py:68](). |
| `megatron_fused_adam` | `MegatronFusedAdam` | Specialized FusedAdam for Megatron models [nemo/core/optim/optimizers.py:76](). |

### Custom Optimizer Registration
Users can register custom optimizers using `register_optimizer()`, which updates the internal `AVAILABLE_OPTIMIZERS` dictionary and binds the corresponding parameter dataclass [nemo/core/optim/optimizers.py:164-173](). The `parse_optimizer_args()` function handles the conversion of Hydra `DictConfig` objects into the keyword arguments required by these optimizers [nemo/core/optim/optimizers.py:83-161]().

**Sources:** [nemo/core/optim/optimizers.py:33-78](), [nemo/core/optim/optimizers.py:83-173](), [nemo/core/config/optimizers.py:15-214](), [nemo/core/optim/muon.py:16-29]().

---

## 2. Parameter Group Rules

NeMo provides utility functions to automatically split parameter groups based on module types or parameter name patterns [nemo/core/optim/param_groups.py:16-34](). The core function `apply_param_group_rules()` inspects a PyTorch `torch.nn.Module` and segments parameter collections into sub-groups carrying distinct hyperparameters (such as zero weight decay on normalization layers or custom flags for Muon) [nemo/core/optim/param_groups.py:30-110]().

### Rule Selection and Application
- **`module_types`**: Selects parameters owned by modules matching specified classes or import paths [nemo/core/optim/param_groups.py:37-38]().
- **`param_names`**: Selects parameters using `fnmatch` glob patterns against `named_parameters()` [nemo/core/optim/param_groups.py:39]().
- **Options Override**: Rule options override base group settings in the order defined by the rules dictionary [nemo/core/optim/param_groups.py:41-45]().

### Diagram: Parameter Group Rule Resolution (Code Entity Space)
```mermaid
graph TD
    Model["torch.nn.Module (Network)"] --> NamedParams["named_modules() / named_parameters()"]
    NamedParams --> RuleCompiler["_compile_rule()"]
    BaseGroups["Base Param Groups / torch.Tensor iterable"] --> Splitter["apply_param_group_rules()"]
    RuleCompiler --> Splitter
    Rules["Rules Mapping (module_types, param_names)"] --> RuleCompiler
    Splitter --> Buckets["Buckets by Matching Rules"]
    Buckets --> FinalGroups["Split Parameter Groups (List[Dict])"]
    FinalGroups --> OptimizerInit["Muon() / torch.optim.Optimizer"]
```
**Sources:** [nemo/core/optim/param_groups.py:30-132](), [tests/core/test_optim_param_group_rules.py:26-75]().

---

## 3. Learning Rate Scheduler Policies

NeMo's LR schedulers are structured around a phase-based architecture: **Warmup**, **Hold**, and **Anneal**. These schedulers inherit from PyTorch scheduler base classes and reside in `nemo/core/optim/lr_scheduler.py` [nemo/core/optim/lr_scheduler.py:41]().

### Base Policies
- **`WarmupPolicy`**: Calculates learning rate as a linear increase from 0 to base LR over `warmup_steps` or a `warmup_ratio` of total steps [nemo/core/optim/lr_scheduler.py:41-89]().
- **`WarmupHoldPolicy`**: Extends `WarmupPolicy` by maintaining the peak learning rate for a defined duration (`hold_steps` or `hold_ratio`) before decay [nemo/core/optim/lr_scheduler.py:155-187]().
- **`SquareRootConstantPolicy`**: Maintains a constant learning rate scaled by the inverse square root of constant steps [nemo/core/optim/lr_scheduler.py:95-133]().

### Annealing Strategies
- **`CosineAnnealing`**: Decays learning rate along a cosine curve down to `min_lr` [nemo/core/optim/lr_scheduler.py:22-37]().
- **`NoamAnnealing`**: Scales learning rate using the inverse square root of training steps, widely used in Transformer models [nemo/core/optim/lr_scheduler.py:21-37]().
- **`PiecewiseLinear`**: Supports custom linear interpolation segments across step boundaries [nemo/core/config/schedulers.py:169-184]().

### Diagram: Scheduler Resolution Flow
```mermaid
graph TD
    Config["DictConfig (Hydra)"] --> Update["maybe_update_config_version()"]
    Update --> GetCfg["get_scheduler_config()"]
    GetCfg --> Resolve{"Scheduler Name?"}
    Resolve -- "CosineAnnealing" --> CosParams["CosineAnnealingParams"]
    Resolve -- "NoamAnnealing" --> NoamParams["NoamAnnealingParams"]
    CosParams --> Instantiate["safe_instantiate()"]
    NoamParams --> Instantiate
    Instantiate --> SchedInst["LR Scheduler Instance"]
```
**Sources:** [nemo/core/optim/lr_scheduler.py:39-133](), [nemo/core/config/schedulers.py:21-184]().

---

## 4. Apex and Distributed Optimization

For large-scale and multi-node training, NeMo integrates with NVIDIA Apex and custom distributed wrappers to reduce memory overhead and support mixed-precision training [nemo/core/optim/distributed_adam.py:197-215]().

### Key Distributed Classes:
1. **`MegatronDistributedFusedAdam`**: Wraps Apex's `DistributedFusedAdam` to shard optimizer states across data-parallel ranks (ZeRO-1/ZeRO-2 style) [nemo/core/optim/distributed_adam.py:60-70]().
2. **`MainParamsOptimizerWrapper`**: Maintains master weights and gradients in FP32 during FP16/BF16 training for numerical stability [nemo/core/optim/optimizer_with_main_params.py:169-182]().
3. **Gradient Bucketing**: Manages contiguous parameter buckets to overlap gradient all-reduce communication with the backward pass [nemo/core/optim/optimizer_with_main_params.py:178-182]().

### Diagram: Distributed Optimizer Architecture (Code Entity Space)
```mermaid
classDiagram
    class Optimizer {
        <<Interface>>
    }
    class DistributedFusedAdam {
        <<Apex>>
    }
    class MegatronDistributedFusedAdam {
        +create_distributed_pgs()
        +sharded_state_dict()
    }
    class MainParamsOptimizerWrapper {
        +allreduce_main_grad()
        +copy_main_to_model_params()
    }
    class GradBucket {
        +data: torch.Tensor
        +allreduce_buffer()
        +get_allreduce_tensor()
    }

    Optimizer <|-- MainParamsOptimizerWrapper
    DistributedFusedAdam <|-- MegatronDistributedFusedAdam
    MainParamsOptimizerWrapper *-- GradBucket : manages
```
**Sources:** [nemo/core/optim/distributed_adam.py:40-215](), [nemo/core/optim/optimizer_with_main_params.py:83-182]().

---

## 5. Batch Size Calibration (OOMptimizer)

NeMo includes utilities for calibrating batch sizes to prevent Out-Of-Memory (OOM) errors during large model training. The experiment manager interfaces with these procedures to dynamically adjust training parameters [nemo/utils/exp_manager.py:58-60]().

The `OOMptimizer` mechanisms (utilized across Megatron and SpeechLM2 workflows) determine optimal `micro_batch_size` and gradient accumulation steps based on available GPU memory and parallel strategies, integrating directly with PyTorch Lightning's training loop configurations [nemo/utils/exp_manager.py:167-173]().

**Sources:** [nemo/utils/exp_manager.py:58-173]().

---

## 6. Experiment Manager Integration

The `exp_manager` function configures optimization, checkpointing, and logging during model initialization [nemo/utils/exp_manager.py:42-174]().

### Key Features:
- **Configuration Validation**: Verifies that trainer and experiment configurations do not have conflicting logging or checkpoint flags [nemo/utils/exp_manager.py:83-91]().
- **Checkpointing**: Configures `NeMoModelCheckpoint` to persist `.nemo` bundles and track top-performing checkpoints based on validation metrics like `val_loss` [nemo/utils/callbacks/nemo_model_checkpoint.py:39-58]().
- **EMA Support**: Initializes Exponential Moving Average callbacks when enabled in configuration schemata [nemo/utils/exp_manager.py:42]().
- **Early Stopping**: Supports monitoring performance metrics to terminate training when convergence plateaus [nemo/utils/exp_manager.py:99-117]().

**Sources:** [nemo/utils/exp_manager.py:42-174](), [nemo/utils/callbacks/nemo_model_checkpoint.py:39-90]().

---

# Page: Adapter Framework

# Adapter Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/exp_manager.rst](docs/source/core/exp_manager.rst)
- [nemo/collections/asr/parts/submodules/adapters/__init__.py](nemo/collections/asr/parts/submodules/adapters/__init__.py)
- [nemo/collections/common/callbacks/ema.py](nemo/collections/common/callbacks/ema.py)
- [nemo/collections/common/parts/adapter_modules.py](nemo/collections/common/parts/adapter_modules.py)
- [nemo/core/classes/mixins/adapter_mixin_strategies.py](nemo/core/classes/mixins/adapter_mixin_strategies.py)
- [nemo/core/config/pytorch_lightning.py](nemo/core/config/pytorch_lightning.py)
- [tests/collections/asr/decoding/test_batched_beam_hyps.py](tests/collections/asr/decoding/test_batched_beam_hyps.py)
- [tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py](tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py)
- [tests/collections/asr/test_asr_metrics.py](tests/collections/asr/test_asr_metrics.py)
- [tests/collections/common/test_lhotse_seqlen_filters.py](tests/collections/common/test_lhotse_seqlen_filters.py)
- [tests/collections/common/tokenizers/text_to_speech/test_tokenizer_utils.py](tests/collections/common/tokenizers/text_to_speech/test_tokenizer_utils.py)
- [tests/collections/speaker_tasks/utils/test_diar_utils.py](tests/collections/speaker_tasks/utils/test_diar_utils.py)

</details>



The NeMo Adapter Framework provides a parameter-efficient fine-tuning (PEFT) mechanism that allows large pre-trained models to be adapted to new domains or tasks by training only a small fraction (typically 0.5% - 1%) of total parameters. Adapters are lightweight modules added to an existing, frozen model, structured as residual bridges initialized to output zero initially, thereby preserving baseline model performance prior to training [nemo/collections/common/parts/adapter_modules.py:78-148]().

Sources: [nemo/collections/common/parts/adapter_modules.py:78-148](), [nemo/core/classes/mixins/adapter_mixin_strategies.py:122-141]().

## Core Abstractions

The framework relies on mixin classes that extend standard NeMo models and modules to support dynamic parameter injection and routing.

### AdapterModuleMixin
The `AdapterModuleMixin` is applied to individual `NeuralModule` components (such as encoder layers) to enable hosting and management of adapter modules [nemo/core/classes/mixins/adapter_mixins.py:236-239](). It utilizes an internal `adapter_layer` (`torch.nn.ModuleDict`) to store multiple named adapters, allowing simultaneous multi-task or multi-domain support [nemo/core/classes/mixins/adapter_mixins.py:261-264]().

Key methods include:
*   `add_adapter(name, cfg)`: Instantiates and registers a new adapter module using a provided configuration [nemo/core/classes/mixins/adapter_mixins.py:277-285]().
*   `forward_enabled_adapters(input)`: Iterates through active adapters and applies them via a designated composition strategy [nemo/core/classes/mixins/adapter_mixins.py:431-435]().
*   `set_enabled_adapters(name, enabled)`: Dynamically toggles specific adapters on or off at runtime [nemo/core/classes/mixins/adapter_mixins.py:383-388]().

### AdapterModelPTMixin and ASRAdapterModelMixin
`AdapterModelPTMixin` operates at the `ModelPT` level to coordinate adapter operations across hierarchical sub-modules. In the ASR collection, `ASRAdapterModelMixin` specializes these functions to handle ASR-specific modules like `EncDecCTCModel`, `EncDecRNNTModel`, and conformer/conv encoders [tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py:22-31]().

**Adapter Framework Entity Mapping**
```mermaid
graph TD
    AdapterModuleMixin["AdapterModuleMixin"] -->|"defined in"| File1["nemo/core/classes/mixins/adapter_mixins.py"]
    AdapterModelPTMixin["AdapterModelPTMixin"] -->|"defined in"| File1
    ASRAdapterModelMixin["ASRAdapterModelMixin"] -->|"specializes"| AdapterModelPTMixin
    ASRAdapterModelMixin -->|"defined in"| File4["nemo/collections/asr/parts/mixins/asr_adapter_mixins.py"]
    LinearAdapter["LinearAdapter"] -->|"implements"| File2["nemo/collections/common/parts/adapter_modules.py"]
    ResidualAddAdapterStrategy["ResidualAddAdapterStrategy"] -->|"implements"| File3["nemo/core/classes/mixins/adapter_mixin_strategies.py"]
    ConvASREncoderAdapter["ConvASREncoderAdapter"] -->|"uses"| AdapterModuleMixin
    EncDecCTCModel["EncDecCTCModel"] -->|"inherits"| ASRAdapterModelMixin
    AdapterModuleMixin -->|"manages"| LinearAdapter
    LinearAdapter -->|"uses"| ResidualAddAdapterStrategy
```
Sources: [nemo/core/classes/mixins/adapter_mixins.py:236-264](), [nemo/collections/common/parts/adapter_modules.py:78-102](), [nemo/core/classes/mixins/adapter_mixin_strategies.py:122-127](), [tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py:22-31]().

## Adapter Modules and Strategies

Adapters consist of the adapter module parameters and an execution **Strategy** governing how outputs are combined.

### LinearAdapter
The `LinearAdapter` implements a bottleneck architecture containing:
1.  **Normalization Layer**: Configured via `norm_position` (`pre` or `post`) [nemo/collections/common/parts/adapter_modules.py:110-127]().
2.  **Down-projection**: A linear layer projecting `in_features` to bottleneck dimension `dim`.
3.  **Activation**: Non-linear activation function (e.g., `swish`) [nemo/collections/common/parts/adapter_modules.py:98-105]().
4.  **Up-projection**: A linear layer restoring dimensions back to `in_features`.

Final layer weights and biases are initialized to zero to ensure identity mapping at training onset [nemo/collections/common/parts/adapter_modules.py:140-148]().

### Adapter Strategies
Strategies implement `AbstractAdapterStrategy` to define feature combination behavior [nemo/core/classes/mixins/adapter_mixin_strategies.py:29-56]().

| Strategy Class | Composition Logic | Purpose |
| :--- | :--- | :--- |
| `ResidualAddAdapterStrategy` | $output = input + adapter(input)$ | Standard residual bottleneck combination with optional stochastic depth [nemo/core/classes/mixins/adapter_mixin_strategies.py:122-144]() |
| `ReturnResultAdapterStrategy` | $output = adapter(input)$ | Complete replacement of the module output by the adapter [nemo/core/classes/mixins/adapter_mixin_strategies.py:62-84]() |

Sources: [nemo/collections/common/parts/adapter_modules.py:78-158](), [nemo/core/classes/mixins/adapter_mixin_strategies.py:29-144]().

## Configuration Schema

Adapters use Hydra and OmegaConf structured configurations, separating module definitions from strategy settings [nemo/collections/common/parts/adapter_modules.py:161-176]().

```yaml
linear:
  _target_: nemo.collections.common.parts.adapter_modules.LinearAdapter
  in_features: 128
  dim: 32
  activation: swish
  norm_position: pre
  adapter_strategy:
    _target_: nemo.core.classes.mixins.adapter_mixin_strategies.ResidualAddAdapterStrategy
    stochastic_depth: 0.1
    l2_lambda: 0.0
```

Sources: [nemo/collections/common/parts/adapter_modules.py:161-176](), [nemo/core/classes/mixins/adapter_mixin_strategies.py:115-121]().

## Data Flow and Implementation

The adapter execution lifecycle proceeds through module registration, class swapping, and runtime invocation:
1.  **Registration**: Base modules map to adapter-compatible variants in the adapter registry [nemo/core/classes/mixins/adapter_mixins.py:49-73]().
2.  **Class Swapping**: Submodule trees recursively replace standard classes with adapter-enabled classes [nemo/core/classes/mixins/adapter_mixins.py:125-179]().
3.  **Forward Execution**: `forward_enabled_adapters` invokes active adapter modules through their strategies [nemo/core/classes/mixins/adapter_mixins.py:431-450]().

**Adapter Execution Data Flow**
```mermaid
sequenceDiagram
    participant ModelPT as ModelPT
    participant AdapterModuleMixin as AdapterModuleMixin
    participant LinearAdapter as LinearAdapter
    participant ResidualAddAdapterStrategy as ResidualAddAdapterStrategy

    ModelPT->>AdapterModuleMixin: forward(x)
    AdapterModuleMixin->>AdapterModuleMixin: compute_original_output(x) -> original_out
    AdapterModuleMixin->>AdapterModuleMixin: get_enabled_adapters()
    
    loop For each enabled adapter
        AdapterModuleMixin->>ResidualAddAdapterStrategy: forward(original_out, LinearAdapter, module=AdapterModuleMixin)
        ResidualAddAdapterStrategy->>LinearAdapter: forward(original_out)
        LinearAdapter-->>ResidualAddAdapterStrategy: adapter_out
        ResidualAddAdapterStrategy->>ResidualAddAdapterStrategy: merge(original_out, adapter_out)
        ResidualAddAdapterStrategy-->>AdapterModuleMixin: result
    end
    
    AdapterModuleMixin-->>ModelPT: result
```
Sources: [nemo/core/classes/mixins/adapter_mixins.py:431-450](), [nemo/core/classes/mixins/adapter_mixin_strategies.py:122-144](), [nemo/collections/common/parts/adapter_modules.py:150-158]().

---

# Page: Automatic Speech Recognition (ASR)

# Automatic Speech Recognition (ASR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/asr/asr_ctc/speech_to_text_ctc_bpe.py](examples/asr/asr_ctc/speech_to_text_ctc_bpe.py)
- [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml](examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml)
- [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py)
- [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py](nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py)
- [nemo/collections/asr/models/ctc_models.py](nemo/collections/asr/models/ctc_models.py)
- [nemo/collections/asr/modules/__init__.py](nemo/collections/asr/modules/__init__.py)
- [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py](nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py)
- [tests/collections/asr/inference/test_cache_aware_rnnt_state.py](tests/collections/asr/inference/test_cache_aware_rnnt_state.py)
- [tests/collections/asr/test_asr_ctcencdec_model.py](tests/collections/asr/test_asr_ctcencdec_model.py)
- [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py](tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py)
- [tests/collections/asr/test_asr_rnnt_encdec_model.py](tests/collections/asr/test_asr_rnnt_encdec_model.py)
- [tests/collections/asr/test_ctc_timestamp_artifact.py](tests/collections/asr/test_ctc_timestamp_artifact.py)

</details>



This page provides an architectural overview of the NeMo Automatic Speech Recognition (ASR) collection. The ASR collection offers comprehensive modular tools for end-to-end speech transcription, model fine-tuning, streaming inference, language model integration, and speaker/speech tasks. Built around core PyTorch Lightning abstractions, the collection centers on `ASRModel` [nemo/collections/asr/models/asr_model.py:1()]() and specialized mixins that govern transcription [nemo/collections/asr/parts/mixins/transcription.py:1()], adapters, and CTC/RNN-T auxiliary behaviors.

---

## ASR Model Families and Code Entities

The ASR collection supports several prominent decoding paradigms and model classes. Non-autoregressive models rely on Connectionist Temporal Classification (`EncDecCTCModel`) [nemo/collections/asr/models/ctc_models.py:50](), while autoregressive models utilize Recurrent Neural Network Transducers (`EncDecRNNTModel`) [tests/collections/asr/test_asr_rnnt_encdec_model.py:27](). Hybrid models combine both loss functions (`EncDecHybridRNNTCTCModel`), and multi-task models handle sequence-to-sequence translation and transcription (`EncDecMultiTaskModel`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_CTC[""CTC Transcription Model""]
        NS_RNNT[""RNN Transducer Model""]
        NS_Hybrid[""Hybrid CTC/RNN-T Model""]
        NS_AED[""Multitask AED Canary Model""]
    end

    subgraph "CodeEntitySpace"
        CE_CTC[""nemo.collections.asr.models.EncDecCTCModel""]
        CE_RNNT[""nemo.collections.asr.models.EncDecRNNTModel""]
        CE_Hybrid[""nemo.collections.asr.models.EncDecHybridRNNTCTCModel""]
        CE_MultiTask[""nemo.collections.asr.models.EncDecMultiTaskModel""]
    end

    NS_CTC --> CE_CTC
    NS_RNNT --> CE_RNNT
    NS_Hybrid --> CE_Hybrid
    NS_AED --> CE_MultiTask
```
Sources: [nemo/collections/asr/models/ctc_models.py:50](), [tests/collections/asr/test_asr_rnnt_encdec_model.py:27](), [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py:25]()

For exhaustive details on all architectures, prompt-conditioned variants, and speaker label models, see [ASR Model Architectures](#3.1).

---

## Encoders and Subsampling Modules

Acoustic representations are extracted via highly optimized encoder backbones, including `ConformerEncoder`, `FastConformer`, and `StreamingTransformerEncoder` [nemo/collections/asr/modules/__init__.py:24](). These encoders feature dynamic chunked convolutions, sub-sampling layers, and multi-head attention mechanisms optimized for both offline and streaming environments.

For deeper technical specifications on Conformer/Transformer layers, FlexAttention, RoPE, and Triton-accelerated kernels, see [Conformer and Transformer Encoders](#3.2).

---

## Decoding Strategies and Loss Functions

NeMo implements robust decoding strategies and loss computations for both transducer and CTC models:
*   **RNN-T Decoding & Loss:** Managed by `BeamRNNTInfer` [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:117](), supporting greedy decoding alongside advanced alignment-length synchronous decoding (ALSD, mAES, TSD, MALSD) and CUDA-graph accelerated paths.
*   **CTC Decoding & Loss:** Managed via `CTCDecoding` [nemo/collections/asr/parts/submodules/ctc_decoding.py:29](), supporting greedy expansion, beam search, KenLM/Flashlight integration, WFST decoding, and context biasing trees.

For comprehensive coverage of joint networks, beam algorithms, CUDA graphs, and Triton loss kernels, see [RNN-T Decoding and Loss](#3.3) and [CTC Decoding, Loss and Metrics](#3.4).

---

## Canary Multitask Model (AED)

The Attention-based Encoder-Decoder (AED) family is anchored by `EncDecMultiTaskModel`, which powers the Canary and Canary2 models [docs/source/asr/intro.rst:16](). These models accept complex prompt formats via `CanaryTokenizer` and `PromptFormatter` to perform speech recognition, punctuation restoration, and multi-language translation simultaneously.

For details on prompt structures, transformer generators, long-form chunking, and timestamp extraction, see [Canary Multitask Model (AED)](#3.5).

---

## Data Pipeline and Preprocessing

The ASR data pipeline ingests JSONL manifest files, feeding datasets such as `AudioToBPEDataset` [nemo/collections/asr/data/audio_to_text.py:186]() and Lhotse cutsets [nemo/collections/asr/data/audio_to_text_lhotse.py:26](). Input audio waveforms pass through `AudioToMelSpectrogramPreprocessor` [nemo/collections/asr/modules/audio_preprocessing.py:17]() followed by `SpectrogramAugmentation` (SpecAugment) and audio perturbation routines.

For complete coverage of manifest structures, WebDataset integration, and DALI pipelines, see [ASR Data Pipeline and Preprocessing](#3.6).

---

## Streaming ASR Inference and Processing Pipelines

Production streaming is driven by cache-aware inference components such as `CacheAwareRNNTPipeline` [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64]() and `CacheAwareRNNTBeamStreamingState` [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:76](). These systems manage encoder and decoder memory states across streaming audio chunks, handle endpointing (EndOfUtterance detection), apply per-stream context biasing, and integrate downstream Inverse Text Normalization (ITN) and Neural Machine Translation (NMT).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Pipeline[""Cache-Aware Streaming Pipeline""]
        NS_State[""Beam Streaming State Management""]
        NS_Endpoint[""Endpointing and EOU Detection""]
    end

    subgraph "CodeEntitySpace"
        CE_Pipeline[""nemo.collections.asr.inference.pipelines.CacheAwareRNNTPipeline""]
        CE_State[""nemo.collections.asr.inference.streaming.state.CacheAwareRNNTBeamStreamingState""]
        CE_Endpoint[""nemo.collections.asr.inference.streaming.endpointing.RNNTGreedyEndpointing""]
    end

    NS_Pipeline --> CE_Pipeline
    NS_State --> CE_State
    NS_Endpoint --> CE_Endpoint
```
Sources: [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64](), [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:76](), [nemo/collections/asr/inference/streaming/endpointing/greedy/greedy_rnnt_endpointing.py:31]()

For architectural details on streaming state, model wrappers, and voice agent integrations, see [Streaming ASR Inference](#3.7).

---

## Speaker Recognition, Diarization, and VAD

Beyond pure transcription, the ASR collection includes specialized modules for speaker and speech tasks:
*   **Speaker Tasks:** Speaker verification and embedding extraction using `EncDecSpeakerLabelModel` [nemo/collections/asr/models/label_models.py:30]() and `SpeakerDecoder` [nemo/collections/asr/modules/conv_asr.py:37](), alongside clustering and end-to-end SortFormer diarization pipelines.
*   **Classification & VAD:** Voice Activity Detection using MarbleNet (`EncDecClassificationModel`) [nemo/collections/asr/models/classification_models.py:19]() and frame-level VAD post-processing.

For details, see [Speaker Recognition and Diarization](#3.8) and [Speech Classification and VAD](#3.9).

---

## Inference, Evaluation, and Language Modeling

Offline transcription, evaluation scripts, and model deployment utilities are centralized around CLI drivers like `transcribe_speech.py`, parallel transcription scripts, RTFx measurement tools, N-gram language model shallow fusion, neural rescoring, and model export handlers (ONNX, TorchScript, TensorRT).

For implementation specifics, see [ASR Inference, Evaluation, and Language Modeling](#3.10).

---

# Page: ASR Model Architectures

# ASR Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [docs/source/conf.py](docs/source/conf.py)
- [examples/asr/asr_ctc/speech_to_text_ctc_bpe.py](examples/asr/asr_ctc/speech_to_text_ctc_bpe.py)
- [nemo/collections/asr/models/ctc_models.py](nemo/collections/asr/models/ctc_models.py)
- [nemo/collections/asr/models/hybrid_rnnt_ctc_bpe_models_prompt.py](nemo/collections/asr/models/hybrid_rnnt_ctc_bpe_models_prompt.py)
- [nemo/collections/asr/models/rnnt_bpe_models_prompt.py](nemo/collections/asr/models/rnnt_bpe_models_prompt.py)
- [nemo/collections/asr/modules/__init__.py](nemo/collections/asr/modules/__init__.py)
- [nemo/collections/asr/parts/utils/prompt_language_utils.py](nemo/collections/asr/parts/utils/prompt_language_utils.py)
- [tests/collections/asr/test_asr_ctcencdec_model.py](tests/collections/asr/test_asr_ctcencdec_model.py)
- [tests/collections/asr/test_ctc_timestamp_artifact.py](tests/collections/asr/test_ctc_timestamp_artifact.py)

</details>



## Purpose and Scope
This page covers the core Automatic Speech Recognition (ASR) model classes in NVIDIA NeMo Speech, detailing their encoder-decoder layouts, decoding strategies, training losses, and support for specialized variants like BPE tokenization, hybrid RNNT-CTC, prompt-conditioned multilingual architectures, multi-task AED models, and self-supervised learning (SSL) pre-training.

---

## 1. The Encoder-Decoder Pattern & Model Hierarchy

NeMo ASR models wrap modular neural networks inside PyTorch Lightning modules, inheriting from `ASRModel` [nemo/collections/asr/models/asr_model.py:31]() and `ModelPT` [nemo/core/classes/modelPT.py:52](). A standard ASR pipeline processes audio through a preprocessor, an acoustic encoder, and a sequence decoder.

### Model Mixins
*   `ASRModuleMixin`: Provides standard sub-module inspection and accessor hooks [nemo/collections/asr/parts/mixins/mixins.py:32]().
*   `ASRBPEMixin`: Integrates subword tokenization (BPE/WPE) into models [nemo/collections/asr/parts/mixins/mixins.py:29]().
*   `InterCTCMixin`: Attaches auxiliary CTC losses at intermediate encoder layers [nemo/collections/asr/parts/mixins/mixins.py:32]().
*   `ASRTranscriptionMixin`: Implements the high-level inference method `transcribe()` [nemo/collections/asr/parts/mixins/transcription.py:32]().

### Data Flow Diagram: Natural Language to Code Entity
```mermaid
graph TD
    "AudioSignal" --> Pre["AudioToMelSpectrogramPreprocessor"]
    Pre --> Aug["SpectrogramAugmentation"]
    Aug --> Enc["ConformerEncoder / StreamingTransformerEncoder"]
    Enc --> Dec["ConvASRDecoder / RNNTDecoder / CTCDecoding"]
    Dec --> Loss["CTCLoss / RNNTLoss"]
    
    subgraph "Model Class (e.g., EncDecCTCModel)"
        Pre
        Aug
        Enc
        Dec
        Loss
    end
    
    subgraph "Evaluation Metrics"
        WER["WER"]
    end
    
    Dec -.-> WER
```
Sources: [nemo/collections/asr/models/ctc_models.py:49-118](), [nemo/collections/asr/models/rnnt_models.py:53-117]()

---

## 2. CTC Models

Connectionist Temporal Classification (CTC) models map acoustic representations directly to token sequences without explicit alignment modeling.

### EncDecCTCModel & EncDecCTCModelBPE
*   `EncDecCTCModel`: The character-level base class [nemo/collections/asr/models/ctc_models.py:49](). It computes loss using `CTCLoss` [nemo/collections/asr/models/ctc_models.py:81]() and decodes via `CTCDecoding` [nemo/collections/asr/models/ctc_models.py:101]().
*   `EncDecCTCModelBPE`: Inherits character-level logic and integrates `ASRBPEMixin` to support subword units [nemo/collections/asr/models/ctc_bpe_models.py:39]() with `CTCBPEDecoding`.

Sources: [nemo/collections/asr/models/ctc_models.py:49-118](), [nemo/collections/asr/models/ctc_bpe_models.py:39-95]()

---

## 3. RNN-T Models

Recurrent Neural Network Transducer (RNN-T) models decouple acoustic modeling (Transcription Network) from language modeling (Prediction Network), fusing them via a Joint Network.

### EncDecRNNTModel & EncDecRNNTBPEModel
*   `encoder`: Acoustic feature extractor [nemo/collections/asr/models/rnnt_models.py:67]().
*   `decoder`: Prediction network tracking label history [nemo/collections/asr/models/rnnt_models.py:79]().
*   `joint`: Transducer joint network [nemo/collections/asr/models/rnnt_models.py:80]().
*   `EncDecRNNTBPEModel`: Adds subword tokenization via `RNNTBPEDecoding` [nemo/collections/asr/models/rnnt_bpe_models.py:31-38]().

Sources: [nemo/collections/asr/models/rnnt_models.py:53-117](), [nemo/collections/asr/models/rnnt_bpe_models.py:38-40]()

---

## 4. Hybrid RNNT-CTC Models

Hybrid models combine CTC and RNN-T objectives to accelerate convergence and improve robustness.

### EncDecHybridRNNTCTCModel & EncDecHybridRNNTCTCBPEModel
*   Includes a primary RNN-T decoder/joint pair alongside an auxiliary CTC decoder (`aux_ctc`) [nemo/collections/asr/models/hybrid_rnnt_ctc_models.py:65]().
*   Minimizes a joint multi-task loss combining transducer loss and auxiliary CTC loss [nemo/collections/asr/models/hybrid_rnnt_ctc_models.py:66-72]().

Sources: [nemo/collections/asr/models/hybrid_rnnt_ctc_models.py:37-92](), [nemo/collections/asr/models/hybrid_rnnt_ctc_bpe_models.py:40-137]()

---

## 5. Prompt-Conditioned ASR Models

Prompt-conditioned models extend RNN-T and hybrid architectures to support multilingual or task-conditioned zero-shot inference by injecting language IDs or task prompts into the feature stream.

### EncDecRNNTBPEModelWithPrompt & EncDecHybridRNNTCTCBPEModelWithPrompt
*   `EncDecRNNTBPEModelWithPrompt`: Concatenates language ID embedding vectors or prompt features to encoder outputs [nemo/collections/asr/models/rnnt_bpe_models_prompt.py:67]().
*   `EncDecHybridRNNTCTCBPEModelWithPrompt`: Combines prompt conditioning with auxiliary CTC decoding [nemo/collections/asr/models/hybrid_rnnt_ctc_bpe_models_prompt.py:71]().
*   **Prompt Resolution**: Uses utility functions like `resolve_prompt_language` and `AUTO_PROMPT_LANGUAGE` to map string language codes to prompt dictionary indices [nemo/collections/asr/parts/utils/prompt_language_utils.py:31-88]().

Sources: [nemo/collections/asr/models/rnnt_bpe_models_prompt.py:67-125](), [nemo/collections/asr/models/hybrid_rnnt_ctc_bpe_models_prompt.py:71-143](), [nemo/collections/asr/parts/utils/prompt_language_utils.py:31-88]()

---

## 6. Self-Supervised Learning (SSL) Models

### SpeechEncDecSelfSupervisedModel
Base class for pre-training acoustic encoders on unlabelled audio corpora [nemo/collections/asr/models/ssl_models.py:49]().
*   Encapsulates a `preprocessor`, an `encoder`, and `decoder_losses` [nemo/collections/asr/models/ssl_models.py:86-93]().
*   Applies feature-space masking wrappers such as `ConvFeatureMaksingWrapper` [nemo/collections/asr/models/ssl_models.py:26]().

Sources: [nemo/collections/asr/models/ssl_models.py:49-147]()

---

## 7. The transcribe() API

The unified inference interface provided by `ASRTranscriptionMixin` handles disparate model architectures under a single method call [nemo/collections/asr/parts/mixins/transcription.py:32]().

### Inference Data Flow
```mermaid
sequenceDiagram
    participant User
    participant Mixin as ASRTranscriptionMixin
    participant Loader as DataLoader
    participant Model as ASRModel
    
    User->>Mixin: transcribe(audio, batch_size=4)
    Mixin->>Loader: _setup_transcribe_dataloader()
    loop Batch Iteration
        Loader->>Model: forward(audio_signal, audio_signal_len)
        Model->>Mixin: Logits or Hypothesis
    end
    Mixin->>User: TranscriptionReturnType (Text / Hypothesis objects)
```
Sources: [nemo/collections/asr/models/ctc_models.py:120-131](), [nemo/collections/asr/parts/mixins/transcription.py:32]()

---

# Page: Conformer and Transformer Encoders

# Conformer and Transformer Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/asr/configs.rst](docs/source/asr/configs.rst)
- [docs/source/asr/inference.rst](docs/source/asr/inference.rst)
- [examples/asr/export/README_torch_tensorrt.md](examples/asr/export/README_torch_tensorrt.md)
- [examples/asr/export/build_torch_trt_encoder.py](examples/asr/export/build_torch_trt_encoder.py)
- [nemo/collections/asr/modules/conformer_encoder.py](nemo/collections/asr/modules/conformer_encoder.py)
- [nemo/collections/asr/modules/parallel_expert_encoder.py](nemo/collections/asr/modules/parallel_expert_encoder.py)
- [nemo/collections/asr/modules/transformer/transformer.py](nemo/collections/asr/modules/transformer/transformer.py)
- [nemo/collections/asr/modules/transformer/transformer_decoders.py](nemo/collections/asr/modules/transformer/transformer_decoders.py)
- [nemo/collections/asr/modules/transformer/transformer_modules.py](nemo/collections/asr/modules/transformer/transformer_modules.py)
- [nemo/collections/asr/modules/transformer/transformer_utils.py](nemo/collections/asr/modules/transformer/transformer_utils.py)
- [nemo/collections/asr/modules/transformer_encoder.py](nemo/collections/asr/modules/transformer_encoder.py)
- [nemo/collections/asr/parts/mixins/mixins.py](nemo/collections/asr/parts/mixins/mixins.py)
- [nemo/collections/asr/parts/submodules/conformer_modules.py](nemo/collections/asr/parts/submodules/conformer_modules.py)
- [nemo/collections/asr/parts/submodules/subsampling.py](nemo/collections/asr/parts/submodules/subsampling.py)
- [nemo/collections/common/parts/utils.py](nemo/collections/common/parts/utils.py)
- [tests/collections/asr/test_asr_exportables.py](tests/collections/asr/test_asr_exportables.py)
- [tests/collections/asr/test_asr_rope.py](tests/collections/asr/test_asr_rope.py)
- [tests/collections/asr/test_asr_subsampling.py](tests/collections/asr/test_asr_subsampling.py)
- [tests/collections/asr/test_conformer_encoder.py](tests/collections/asr/test_conformer_encoder.py)
- [tests/collections/asr/test_parallel_expert_encoder.py](tests/collections/asr/test_parallel_expert_encoder.py)
- [tests/collections/asr/test_transformer_decoder.py](tests/collections/asr/test_transformer_decoder.py)
- [tests/collections/asr/test_transformer_encoder.py](tests/collections/asr/test_transformer_encoder.py)
- [tests/collections/asr/test_transformer_encoder_export.py](tests/collections/asr/test_transformer_encoder_export.py)
- [tests/collections/asr/test_transformer_torch_export.py](tests/collections/asr/test_transformer_torch_export.py)
- [tests/collections/common/test_utils.py](tests/collections/common/test_utils.py)

</details>



This page provides a deep dive into the encoder architectures used in NeMo ASR, covering `ConformerEncoder`, `FastConformer`, `TransformerEncoder` / `StreamingTransformerEncoder`, `ParallelExpertEncoder`, subsampling modules, and Triton-accelerated kernels. These modules transform raw acoustic features (Mel-spectrograms) into high-level latent representations.

---

## 1. ConformerEncoder and FastConformer

The `ConformerEncoder` [nemo/collections/asr/modules/conformer_encoder.py:64-64]() implements the Conformer architecture combining global self-attention with local convolutions. 

### ConformerLayer Structure
Each `ConformerLayer` [nemo/collections/asr/parts/submodules/conformer_modules.py:36-36]() consists of a sandwich structure:
1. **Feed-Forward Module 1**: Half-step residual connection [nemo/collections/asr/parts/submodules/conformer_modules.py:97-98]().
2. **Multi-Head Attention Module**: Supports absolute, relative, or rotary positional encodings [nemo/collections/asr/parts/submodules/conformer_modules.py:114-162]().
3. **Convolution Module**: Pointwise convolution followed by depthwise convolution [nemo/collections/asr/parts/submodules/conformer_modules.py:101-108]().
4. **Feed-Forward Module 2**: Half-step residual connection [nemo/collections/asr/parts/submodules/conformer_modules.py:177-178]().

```mermaid
graph TD
    Input["x (B, T, D)"] --> Norm1["norm_feed_forward1 (LayerNorm)"]
    Norm1 --> FF1["feed_forward1 (ConformerFeedForward)"]
    FF1 --> Add1["x + 0.5 * FF1"]
    
    Add1 --> NormAtt["norm_self_att (LayerNorm)"]
    NormAtt --> MHA["self_attn (RelPositionMultiHeadAttention)"]
    MHA --> Add2["Add1 + MHA"]
    
    Add2 --> NormConv["norm_conv (LayerNorm)"]
    NormConv --> Conv["conv (ConformerConvolution)"]
    Conv --> Add3["Add2 + Conv"]
    
    Add3 --> Norm2["norm_feed_forward2 (LayerNorm)"]
    Norm2 --> FF2["feed_forward2 (ConformerFeedForward)"]
    FF2 --> Add4["Add3 + 0.5 * FF2"]
    
    Add4 --> FinalNorm["norm_out (LayerNorm)"]
    FinalNorm --> Output["Encoded Output"]

    subgraph "nemo.collections.asr.parts.submodules.conformer_modules"
        Norm1
        FF1
        NormAtt
        NormConv
        Conv
        Norm2
        FF2
        FinalNorm
    end
```
Sources: [nemo/collections/asr/parts/submodules/conformer_modules.py:96-180](), [nemo/collections/asr/parts/submodules/conformer_modules.py:182-240]()

---

## 2. TransformerEncoder and StreamingTransformerEncoder

The `TransformerEncoder` [nemo/collections/asr/modules/transformer_encoder.py:158-158]() leverages PyTorch's `flex_attention` (`torch.nn.attention.flex_attention`) for optimized, mask-customized attention execution.

### Configuration (`TransformerEncoderConfig`)
Defined via `TransformerEncoderConfig` [nemo/collections/asr/modules/transformer_encoder.py:48-116](), supporting:
* `d_model`, `n_heads`, `n_layers`, `feat_in`, `ff_expansion`.
* `qk_norm`: Per-head `LayerNorm` on Q and K to stabilize training and prevent attention entropy collapse [nemo/collections/asr/modules/transformer_encoder.py:66-68]().
* `self_attention_model`: Supports `"rel_pos"` (Transformer-XL style relative encoding injected into FlexAttention via `score_mod`), `"abs_pos"`, `"rope"` (Rotary Positional Embedding), and `"no_pos"` [nemo/collections/asr/modules/transformer_encoder.py:79-97]().
* `attn_mode`: `"full"` (bidirectional) or `"causal"` [nemo/collections/asr/modules/transformer_encoder.py:112-112]().
* Causal Tail / Block-Causal Masks (`_make_block_causal_tail_mod`): Supports bidirectional prefixes combined with block-causal tails [nemo/collections/asr/modules/transformer_encoder.py:136-140]().

```mermaid
graph TD
    Input["audio_signal (B, C, T)"] --> Subsampling["FeatureStacking or StackingSubsampling"]
    Subsampling --> Embed["TransformerEmbedding / PosEnc"]
    Embed --> Block1["TransformerBlock_1"]
    Block1 --> BlockN["TransformerBlock_N"]
    BlockN --> FlexAttn["torch.nn.attention.flex_attention"]
    FlexAttn --> Output["Encoded Representations"]

    subgraph "nemo.collections.asr.modules.transformer_encoder"
        Subsampling
        Embed
        Block1
        BlockN
        FlexAttn
    end
```
Sources: [nemo/collections/asr/modules/transformer_encoder.py:48-140](), [nemo/collections/asr/modules/transformer_encoder.py:158-158]()

---

## 3. Subsampling Modules and Triton Kernels

Subsampling modules reduce temporal resolution prior to encoder blocks.

* `FeatureStacking`: Stacks consecutive frames and projects them using `nn.Linear`, supporting packed sequences via `PackedEncoderActivations` [nemo/collections/asr/parts/submodules/subsampling.py:33-127]().
* `StackingSubsampling`: Simple consecutive frame stacking and linear projection [nemo/collections/asr/parts/submodules/subsampling.py:129-141]().
* `ConvSubsampling`: Implements VGG-like or depthwise-strided 2D convolutions (`dw_striding`). Includes automatic 32-bit indexing chunking guards (`_MAX_CONV_NUMEL_32BIT`) to prevent integer overflow on large tensors [nemo/collections/asr/parts/submodules/subsampling.py:24-31](), [tests/collections/asr/test_asr_subsampling.py:102-169]().
* **Triton Kernels**: When Triton is available, subsampling and convolutions utilize optimized custom kernels such as `dw_conv2d` and `fused_conv_relu_dw` [nemo/collections/asr/parts/submodules/subsampling.py:28-31]().

```mermaid
graph LR
    RawMels["Raw Mel-Spectrogram (B, C, T)"] --> SubsamplingSelector["Subsampling Module"]
    SubsamplingSelector --> FS["FeatureStacking"]
    SubsamplingSelector --> CS["ConvSubsampling"]
    CS --> TritonKernel["Triton Kernel: fused_conv_relu_dw / dw_conv2d"]
    FS --> Proj["Linear Projection"]
    TritonKernel --> EncInput["Reduced Latents (B, T', D)"]
    Proj --> EncInput

    subgraph "nemo.collections.asr.parts.submodules.subsampling"
        FS
        CS
        TritonKernel
    end
```
Sources: [nemo/collections/asr/parts/submodules/subsampling.py:28-141](), [tests/collections/asr/test_asr_subsampling.py:102-169]()

---

## 4. ParallelExpertEncoder

The `ParallelExpertEncoder` [nemo/collections/asr/modules/parallel_expert_encoder.py:64-66]() runs a Sortformer speaker-diarization branch alongside an ASR branch (either a FastConformer or a native Transformer encoder) on the same mel-spectrogram input, fusing their outputs using a sinusoidal speaker kernel.

* **Speaker Feature Contracts**: Supports continuous or thresholded speaker feature modes (`_normalize_speaker_feature_contract`) [nemo/collections/asr/modules/parallel_expert_encoder.py:147-164]().
* **CTC Timestamp Integration**: Retains `CTCTimestampInputs` for post-generation alignment via `TransformerCTCDecoder` and `MultiSpeakerSOTWordTimestampAligner` [nemo/collections/asr/modules/parallel_expert_encoder.py:69-86](), [tests/collections/asr/test_parallel_expert_encoder.py:78-163]().

```mermaid
graph TD
    MelInput["Unnormalized Mel Input"] --> BranchSplit{"Parallel Execution"}
    BranchSplit --> Sortformer["Sortformer Diarization Branch"]
    BranchSplit --> ASR["ASR Expert Branch: ConformerEncoder / TransformerEncoder"]
    
    Sortformer --> SpkProbs["Speaker Probabilities / Sigmoids"]
    ASR --> AsrEncoded["ASR Encoded Representations"]
    
    SpkProbs --> KernelFusion["Sinusoidal Speaker Kernel Fusion"]
    AsrEncoded --> KernelFusion
    KernelFusion --> FinalOutput["Fused Encoder Output"]
    
    subgraph "nemo.collections.asr.modules.parallel_expert_encoder"
        Sortformer
        ASR
        KernelFusion
    end
```
Sources: [nemo/collections/asr/modules/parallel_expert_encoder.py:64-164](), [tests/collections/asr/test_parallel_expert_encoder.py:78-163]()

---

# Page: RNN-T Decoding and Loss

# RNN-T Decoding and Loss

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml](examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml)
- [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py)
- [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py](nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py)
- [nemo/collections/asr/modules/online_encoder_graphs.py](nemo/collections/asr/modules/online_encoder_graphs.py)
- [nemo/collections/asr/modules/sortformer_modules.py](nemo/collections/asr/modules/sortformer_modules.py)
- [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py](nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py)
- [nemo/collections/common/parts/optional_cuda_graphs.py](nemo/collections/common/parts/optional_cuda_graphs.py)
- [nemo/collections/speechlm2/vllm/salm/encoder_graphs.py](nemo/collections/speechlm2/vllm/salm/encoder_graphs.py)
- [tests/collections/asr/decoding/test_batched_beam_hyps.py](tests/collections/asr/decoding/test_batched_beam_hyps.py)
- [tests/collections/asr/inference/test_cache_aware_rnnt_state.py](tests/collections/asr/inference/test_cache_aware_rnnt_state.py)
- [tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py](tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py)
- [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py](tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py)
- [tests/collections/asr/test_asr_metrics.py](tests/collections/asr/test_asr_metrics.py)
- [tests/collections/asr/test_asr_rnnt_encdec_model.py](tests/collections/asr/test_asr_rnnt_encdec_model.py)
- [tests/collections/common/test_lhotse_seqlen_filters.py](tests/collections/common/test_lhotse_seqlen_filters.py)
- [tests/collections/common/tokenizers/text_to_speech/test_tokenizer_utils.py](tests/collections/common/tokenizers/text_to_speech/test_tokenizer_utils.py)
- [tests/collections/speaker_tasks/utils/test_diar_utils.py](tests/collections/speaker_tasks/utils/test_diar_utils.py)

</details>



This page covers the technical implementation of the Recurrent Neural Network Transducer (RNN-T) decoding strategies and loss functions within NeMo Speech. It details the joint network architecture, various greedy and beam search algorithms (including ALSD, mAES, and TSD), Token Duration Transducer (TDT) variants, CUDA-graph acceleration, batched beam hypotheses, and the Numba-based high-performance loss implementations.

## RNN-T Architecture Overview

The RNN-T model consists of three primary components: an Encoder (Acoustic Model), a Decoder (Prediction Network), and a Joint Network.

*   **Decoder (Prediction Network):** Processes previously emitted labels. NeMo supports several types, including `RNNTDecoder` (LSTM-based) [tests/collections/asr/test_asr_rnnt_encdec_model.py:28]() and `StatelessTransducerDecoder` [tests/collections/asr/test_asr_rnnt_encdec_model.py:28](). The stateless variant uses a concatenation of embeddings of history tokens rather than recurrent states.
*   **Joint Network:** Combines the encoder output and decoder output to produce a probability distribution over the vocabulary plus a `blank` token. NeMo provides `RNNTJoint` [tests/collections/asr/test_asr_rnnt_encdec_model.py:28](), `HATJoint` (Hybrid Autoregressive Transducer) [tests/collections/asr/test_asr_rnnt_encdec_model.py:28](), and `SampledRNNTJoint` [tests/collections/asr/test_asr_rnnt_encdec_model.py:28]().

### Data Flow: Decoding to Code Entities
The following diagram maps the logical flow of RNN-T decoding to the specific classes and utilities in the codebase.

**RNN-T Decoding Logic to Code Mapping**

```mermaid
graph TD
    subgraph "Input Processing"
        ENC_OUT["Encoder Output (T, D_enc)"]
        DEC_IN["Hypothesis History (U)"]
    end

    subgraph "Model Components"
        DEC["AbstractRNNTDecoder"]
        JOINT["AbstractRNNTJoint"]
    end

    subgraph "Decoding Strategies"
        GREEDY["GreedyRNNTInfer"]
        BEAM["BeamRNNTInfer"]
        CUDA_G["CudaGraphGreedyRNNT"]
    end

    subgraph "Results"
        HYP["Hypothesis"]
    end

    ENC_OUT --> JOINT
    DEC_IN --> DEC
    DEC --> JOINT
    JOINT --> GREEDY
    JOINT --> BEAM
    JOINT --> CUDA_G
    GREEDY --> HYP
    BEAM --> HYP
    CUDA_G --> HYP
```
**Sources:** [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:116-135](), [tests/collections/asr/test_asr_rnnt_encdec_model.py:44-46]()

---

## Decoding Strategies

NeMo implements a wide array of decoding strategies to balance accuracy and latency. These are managed via the abstract decoding interfaces and specific computer backends [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:54]().

### 1. Greedy Decoding
Greedy decoding selects the most probable token at each step.
*   **Sample-level:** `GreedyRNNTInfer` handles single-sample inference.
*   **Batched:** `GreedyBatchedRNNTInfer` optimizes performance by processing multiple sequences simultaneously.
*   **CUDA Graph Accelerated:** For maximum throughput, NeMo provides CUDA-graph-based greedy acceleration and streaming state wrappers (`CacheAwareRNNTStreamingState`, `CacheAwareRNNTBeamStreamingState`) that minimize CPU-GPU synchronization overhead [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:27-76]().

### 2. Beam Search Algorithms
Implemented in `BeamRNNTInfer` [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:116](), NeMo supports several advanced beam search variants:

| Strategy | Description | Key Reference |
| :--- | :--- | :--- |
| **Beam** | Standard beam search. | [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:139]() |
| **TSD** | Time Synchronous Decoding. Limits expansions per timestep. | [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:143]() |
| **ALSD** | Alignment-Length Synchronous Decoding. Faster than TSD, growth factor $T + U_{max}$. | [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:152]() |
| **mAES** | Modified Adaptive Expansion Search via `ModifiedAESBatchedRNNTComputer`. | [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:42]() |
| **MALSD** | Modified Alignment-Length Synchronous Decoding batched computer. | [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:54]() |

### 3. TDT (Token Duration Transducer)
TDT models predict both the token and its duration, allowing the decoder to skip acoustic frames.
*   **TDT Greedy:** Implements label looping logic specifically for token duration prediction.
*   **TDT Beam:** Supported via specialized batched computers like `ModifiedALSDBatchedTDTComputer`.

**Sources:** [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:54](), [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:27-76](), [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:116-160]()

---

## RNN-T Loss Implementation

NeMo provides multiple implementations of the RNN-T loss, resolved at runtime via loss registry mechanisms.

### Numba CUDA RNN-T Loss
The primary high-performance implementation leverages Numba to compile CUDA kernels for calculating the forward-backward variables on the GPU [tests/collections/asr/test_asr_rnnt_encdec_model.py:37-39]().

*   **Multiblank Support:** Handles models with multiple blank tokens for bigram/trigram emission.
*   **TDT Support:** Implements the loss for Token Duration Transducers.

### Loss Resolver Logic
The model selects the loss implementation based on availability and configuration parameters (such as `fastemit_lambda` and warp-RNNT Numba configurations) [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py:90]().

**Sources:** [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py:90](), [tests/collections/asr/test_asr_rnnt_encdec_model.py:37-40]()

---

## Technical Utilities

### Hypothesis Dataclass and Batched Beam Hypotheses
The `Hypothesis` dataclass is the central object for storing decoding results [tests/collections/asr/test_asr_rnnt_encdec_model.py:45](). For batched beam search, NeMo uses `BatchedBeamHyps` to manage hypotheses across batch and beam dimensions with support for CPU/GPU device execution [tests/collections/decoding/test_batched_beam_hyps.py:25-100]().

| Attribute / Class | Type | Description |
| :--- | :--- | :--- |
| `Hypothesis.score` | `float` | The log-probability score of the hypothesis. |
| `Hypothesis.y_sequence` | `Union[List[int], Tensor]` | The sequence of predicted token IDs. |
| `Hypothesis.dec_state` | `Optional[List[Tensor]]` | Hidden states of the decoder. |
| `BatchedBeamHyps` | Class | Batched container for managing scores, labels, lengths, and pointers across beams [tests/collections/decoding/test_batched_beam_hyps.py:25-100](). |

**Decoding Internal State Diagram**

```mermaid
classDiagram
    class Hypothesis {
        +float score
        +List~int~ y_sequence
        +Optional~List~Tensor~~ dec_state
        +Union~List~int~, Tensor~ timestamp
    }
    class BatchedBeamHyps {
        +int batch_size
        +int beam_size
        +Tensor transcript_wb
        +Tensor scores
        +Tensor current_lengths_nb
        +add_results_()
    }
    class CacheAwareRNNTBeamStreamingState {
        +MALSDStateItem hyp_decoding_state
        +list~int~ cumulative_tokens
        +append_chunk_beam_()
        +select_best_beam_idx_()
    }
    CacheAwareRNNTBeamStreamingState --|> CacheAwareRNNTStreamingState : inherits
    BatchedBeamHyps ..> Hypothesis : produces
```
**Sources:** [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:76-117](), [tests/collections/asr/test_asr_rnnt_encdec_model.py:45](), [tests/collections/decoding/test_batched_beam_hyps.py:22-101]()

---

# Page: CTC Decoding, Loss and Metrics

# CTC Decoding, Loss and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/losses/ctc.py](nemo/collections/asr/losses/ctc.py)
- [nemo/collections/asr/parts/context_biasing/biasing_multi_model.py](nemo/collections/asr/parts/context_biasing/biasing_multi_model.py)
- [nemo/collections/asr/parts/submodules/ctc_decoding.py](nemo/collections/asr/parts/submodules/ctc_decoding.py)
- [nemo/collections/asr/parts/submodules/ngram_lm/ngram_lm_batched.py](nemo/collections/asr/parts/submodules/ngram_lm/ngram_lm_batched.py)
- [nemo/collections/asr/parts/submodules/rnnt_decoding.py](nemo/collections/asr/parts/submodules/rnnt_decoding.py)
- [nemo/collections/asr/parts/triton/ctc_loss.py](nemo/collections/asr/parts/triton/ctc_loss.py)
- [nemo/collections/asr/parts/triton/depthwise_conv.py](nemo/collections/asr/parts/triton/depthwise_conv.py)
- [nemo/collections/asr/parts/triton/subsampling.py](nemo/collections/asr/parts/triton/subsampling.py)
- [nemo/collections/asr/parts/utils/asr_confidence_utils.py](nemo/collections/asr/parts/utils/asr_confidence_utils.py)
- [nemo/collections/asr/parts/utils/wfst_utils.py](nemo/collections/asr/parts/utils/wfst_utils.py)
- [tests/collections/asr/confidence/test_asr_confidence.py](tests/collections/asr/confidence/test_asr_confidence.py)
- [tests/collections/asr/confidence/test_word_confidence_aggregation.py](tests/collections/asr/confidence/test_word_confidence_aggregation.py)
- [tests/collections/asr/decoding/test_biasing_multi_model.py](tests/collections/asr/decoding/test_biasing_multi_model.py)
- [tests/collections/asr/inference/test_bpe_decoder.py](tests/collections/asr/inference/test_bpe_decoder.py)
- [tests/collections/asr/test_asr_context_biasing.py](tests/collections/asr/test_asr_context_biasing.py)
- [tests/collections/asr/test_boosting_tree.py](tests/collections/asr/test_boosting_tree.py)
- [tests/collections/asr/test_ctc_loss.py](tests/collections/asr/test_ctc_loss.py)
- [tests/collections/asr/test_fast_subsampling.py](tests/collections/asr/test_fast_subsampling.py)
- [tests/collections/asr/test_ngram_lm.py](tests/collections/asr/test_ngram_lm.py)

</details>



This page documents the Connectionist Temporal Classification (CTC) decoding subsystem, loss formulation (including Triton-accelerated packed sequence execution), external language model integration, context biasing, evaluation metrics, and confidence estimation within the NVIDIA NeMo Speech ASR collection.

---

## CTC Loss and Triton Acceleration

The `CTCLoss` class extends PyTorch's native `nn.CTCLoss` while integrating NeMo's typing system (`Typing`, `Serialization`) and optimized path routing [nemo/collections/asr/losses/ctc.py:31-40]().

### Loss Formulation & Reductions
`CTCLoss` supports custom reductions (`mean_batch`, `mean_volume`, `sum`, `mean`, `none`) [nemo/collections/asr/losses/ctc.py:50-64](). When `mean_batch` or `mean_volume` is selected, the base `nn.CTCLoss` operates with `reduction='none'`, and `CTCLoss.reduce()` performs global batch or length-weighted volume reduction [nemo/collections/asr/losses/ctc.py:57-71]().

### Packed Sequence Triton Kernel Integration
To optimize training throughput with variable-length sequences, `CTCLoss` provides `forward_packed()` [nemo/collections/asr/losses/ctc.py:73-124](). When running on CUDA with supported dtypes (`float32`, `bfloat16`, `float16`), `forward_packed()` invokes the custom Triton kernel `packed_ctc_loss` over token-flat log probabilities (`PackedEncoderActivations`) [nemo/collections/asr/losses/ctc.py:99-112](). This avoids materializing padded `(B, T, D)` tensors and their corresponding activation gradients [nemo/collections/asr/losses/ctc.py:76-79]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Variable-Length Utterances"] --> B["Packed Encoder Activations"]
    end

    subgraph "Code_Entity_Space"
        B --> C["CTCLoss.forward_packed() [nemo/collections/asr/losses/ctc.py:73]"]
        C --> D{"CUDA & Triton Available?"}
        D -- "Yes" --> E["packed_ctc_loss() [nemo/collections/asr/parts/triton/ctc_loss.py]"]
        D -- "No" --> F["unpack_encoder_output() [nemo/collections/asr/losses/ctc.py:126]"]
        F --> G["CTCLoss.forward() [nemo/collections/asr/losses/ctc.py:133]"]
        E --> H["Loss & Gradients Computation"]
        G --> H
    end

    Sources: [nemo/collections/asr/losses/ctc.py:73-146]()
```

Sources: [nemo/collections/asr/losses/ctc.py:31-146](), [tests/collections/asr/test_ctc_loss.py:27-144]()

---

## CTC Decoding Strategies

Decoding converts acoustic log-probabilities into text hypotheses. The subsystem is anchored by the abstract base class `AbstractCTCDecoding` [nemo/collections/asr/parts/submodules/ctc_decoding.py:42-42]().

### Strategies & Modules
*   **Greedy Decoding:** Selects the highest-probability token at each time step, collapsing consecutive identical tokens and stripping `<blank>` markers. High-performance inference leverages CUDA graphs via `CTCDecoderCudaGraphsState` [nemo/collections/asr/parts/submodules/ctc_greedy_decoding.py:48-81]().
*   **Beam Search & KenLM / Flashlight:** Integrates beam search hypotheses with external language models using KenLM (`kenlm.Model`) or the Flashlight decoder (`FlashlightDecoder`) for shallow fusion [nemo/collections/asr/modules/flashlight_decoder.py:38-38]().
*   **WFST Decoding:** Weighted Finite State Transducer decoding is supported via `WfstDecoder` for strict grammar, lexicon, and pronunciation graph constraints [nemo/collections/asr/parts/submodules/wfst_decoder.py:202-202]().
*   **N-gram LM Batched Fusion:** `NGramGPULanguageModel` and `KenLMBatchedWrapper` handle batched state advancement and score fusion across parallel beam hypotheses [nemo/collections/asr/parts/submodules/ngram_lm/ngram_lm_batched.py:57-190]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Acoustic Log-Probabilities"] --> B["Decoding Strategy Selection"]
    end

    subgraph "Code_Entity_Space"
        B --> C["AbstractCTCDecoding [nemo/collections/asr/parts/submodules/ctc_decoding.py:42]"]
        C --> D["GreedyCTCInfer [nemo/collections/asr/parts/submodules/ctc_greedy_decoding.py]"]
        C --> E["AbstractBeamCTCInfer [nemo/collections/asr/parts/submodules/ctc_beam_decoding.py]"]
        E --> F["NGramGPULanguageModel [nemo/collections/asr/parts/submodules/ngram_lm/ngram_lm_batched.py]"]
        E --> G["KenLMBatchedWrapper [nemo/collections/asr/parts/submodules/ngram_lm/ngram_lm_batched.py:57]"]
        E --> H["WfstDecoder [nemo/collections/asr/parts/submodules/wfst_decoder.py]"]
    end

    subgraph "Hypothesis_Space"
        D --> I["Hypothesis Object [nemo/collections/asr/parts/utils/rnnt_utils.py:32]"]
        E --> I
    end

    Sources: [nemo/collections/asr/parts/submodules/ctc_decoding.py:40-140](), [nemo/collections/asr/parts/submodules/ngram_lm/ngram_lm_batched.py:57-190]()
```

Sources: [nemo/collections/asr/parts/submodules/ctc_decoding.py:42-140](), [nemo/collections/asr/parts/submodules/ngram_lm/ngram_lm_batched.py:57-190]()

---

## Context Biasing and Multi-Model Biasing

Context biasing increases the recognition probability of domain-specific key phrases (e.g., proper nouns, technical terms) without model retraining.

### Architecture & Components
*   **`GPUBoostingTreeModel`:** Constructs a prefix tree (Trie) from key phrases defined in `BoostingTreeModelConfig` [nemo/collections/asr/parts/context_biasing/boosting_graph_batched.py:24-25](). During decoding, arc scores are boosted based on prefix matches.
*   **`GPUBiasingMultiModel`:** Manages multiple biasing models simultaneously across batch streams, allowing incremental addition (`add_model()`) and removal (`remove_model()`) of biasing graphs while maintaining shared memory arenas [nemo/collections/asr/parts/context_biasing/biasing_multi_model.py:20-165]().

Sources: [nemo/collections/asr/parts/context_biasing/boosting_graph_batched.py:24-50](), [nemo/collections/asr/parts/context_biasing/biasing_multi_model.py:20-165](), [tests/collections/asr/decoding/test_biasing_multi_model.py:40-100]()

---

## Metrics: WER and CER

NeMo evaluates transcription accuracy using the `WER` metric class, implemented as a `torchmetrics.Metric` for seamless distributed reduction across ranks [nemo/collections/asr/metrics/wer.py:187-187]().

| Metric Class / Function | Description | Code Reference |
| :--- | :--- | :--- |
| `word_error_rate` | Computes word-level Levenshtein distance (WER). | `[nemo/collections/asr/metrics/wer.py:35-35]()` |
| `word_error_rate(..., use_cer=True)` | Computes character-level error rate (CER). | `[nemo/collections/asr/metrics/wer.py:59-62]()` |
| `word_error_rate_detail` | Returns breakdown of insertions, deletions, and substitutions. | `[nemo/collections/asr/metrics/wer.py:74-74]()` |
| `word_error_rate_per_utt` | Computes sample-wise WER across a batch. | `[nemo/collections/asr/metrics/wer.py:134-134]()` |

Sources: [nemo/collections/asr/metrics/wer.py:27-187](), [tests/collections/asr/test_asr_metrics.py:34-34]()

---

## Confidence Estimation Subsystem

Confidence scoring estimates model certainty at the frame, token, or word level.

### Measures & Aggregation
*   **Confidence Measures:** Computed via `ConfidenceMixin` [nemo/collections/asr/parts/utils/asr_confidence_utils.py:33-33]() supporting maximum probability (`max_prob`) and entropy-based calculations (Gibbs, Tsallis, Rényi entropy) [nemo/collections/asr/parts/utils/asr_confidence_utils.py:120-135]().
*   **Subword Aggregation:** SentencePiece subword token confidences are aggregated into whitespace-delimited word confidence scores via `_aggregate_token_confidence_subwords_sentencepiece`, handling word-initial punctuation, `<unk>` tokens, and byte-fallback pieces [tests/collections/asr/confidence/test_word_confidence_aggregation.py:15-21]().

Sources: [nemo/collections/asr/parts/utils/asr_confidence_utils.py:21-140](), [tests/collections/asr/confidence/test_word_confidence_aggregation.py:15-178]()

---

# Page: Canary Multitask Model (AED)

# Canary Multitask Model (AED)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/modules/transformer/transformer_generators.py](nemo/collections/asr/modules/transformer/transformer_generators.py)
- [nemo/collections/asr/parts/submodules/multitask_beam_decoding.py](nemo/collections/asr/parts/submodules/multitask_beam_decoding.py)
- [nemo/collections/asr/parts/submodules/multitask_decoding.py](nemo/collections/asr/parts/submodules/multitask_decoding.py)
- [nemo/collections/common/tokenizers/canary_tokenizer.py](nemo/collections/common/tokenizers/canary_tokenizer.py)
- [tests/collections/asr/decoding/test_multi_task_decoding.py](tests/collections/asr/decoding/test_multi_task_decoding.py)
- [tests/collections/asr/test_word_alignment_parameters.py](tests/collections/asr/test_word_alignment_parameters.py)
- [tests/collections/common/test_canary_prompt_validation.py](tests/collections/common/test_canary_prompt_validation.py)

</details>



Canary is a family of multilingual, multitask speech-to-text models based on the **Attention Encoder-Decoder (AED)** architecture. These models utilize a **FastConformer** encoder and a **Transformer** decoder to perform various tasks such as Automatic Speech Recognition (ASR) and Automatic Speech Translation (AST) across multiple languages, controlled via a structured prompt system.

## Purpose and Scope

This page covers the implementation details of the Canary multitask speech recognition and translation model within the NeMo ASR collection. Topics include the `EncDecMultiTaskModel` architecture [nemo/collections/asr/models/aed_multitask_models.py:133-175](), prompt formats (Canary v1 and Canary2), `CanaryTokenizer` validation logic [nemo/collections/common/tokenizers/canary_tokenizer.py:41-162](), prompt formatting, transformer sequence generators (`GreedySequenceGenerator`, `BeamSearchSequenceGenerator`) [nemo/collections/asr/modules/transformer/transformer_generators.py:37-184](), multitask beam decoding (`TransformerAEDBeamInfer`) [nemo/collections/asr/parts/submodules/multitask_beam_decoding.py:109-184](), long-form audio chunking, and timestamp extraction.

Sources: [nemo/collections/asr/models/aed_multitask_models.py:133-175](), [nemo/collections/common/tokenizers/canary_tokenizer.py:41-162](), [nemo/collections/asr/parts/submodules/multitask_beam_decoding.py:109-184](), [nemo/collections/asr/modules/transformer/transformer_generators.py:37-184]()

## Model Architecture

The core implementation is provided by the `EncDecMultiTaskModel` class [nemo/collections/asr/models/aed_multitask_models.py:133-133](). It integrates an audio encoder (typically `ConformerEncoder`) with a transformer-based decoder.

### Key Components
*   **Encoder**: Processes 128-dim log-mel features. The encoder type is determined by the config [nemo/collections/asr/models/aed_multitask_models.py:157-157]().
*   **Decoder**: A transformer decoder that conditions on encoder outputs and a specific task prompt [nemo/collections/asr/models/aed_multitask_models.py:179-181]().
*   **Projection Layer**: An optional `encoder_decoder_proj` (Linear or Identity) that bridges differences between encoder and decoder hidden dimensions [nemo/collections/asr/models/aed_multitask_models.py:159-165]().
*   **Tokenizer**: Uses `CanaryTokenizer`, an aggregate tokenizer that manages multiple language-specific BPE/WPE models alongside a special token set [nemo/collections/common/tokenizers/canary_tokenizer.py:30-40]().

### Code Entity Space Mapping
The following diagram maps high-level concepts to the specific implementation classes in the codebase.

**Canary Architecture Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Task["ASR / AST / PnC Task"]
        Audio["Speech Signal"]
        Text["Transcribed/Translated Text"]
    end

    subgraph "CodeEntitySpace"
        Model["EncDecMultiTaskModel"]
        Enc["ConformerEncoder"]
        Dec["TransformerDecoderNM"]
        Prompt["PromptFormatter"]
        Tok["CanaryTokenizer"]
        Infer["TransformerAEDBeamInfer"]
    end

    Audio --> Enc
    Task --> Prompt
    Prompt --> Tok
    Enc --> Model
    Dec --> Model
    Tok --> Model
    Model --> Infer
    Infer --> Text
```
Sources: [nemo/collections/asr/models/aed_multitask_models.py:133-175](), [nemo/collections/common/tokenizers/canary_tokenizer.py:30-40](), [nemo/collections/asr/parts/submodules/multitask_beam_decoding.py:108-108]()

## Prompt Format and Formatting

Canary uses special tokens to switch between tasks and languages. The formatting logic is encapsulated in `PromptFormatter` subclasses.

### Canary vs Canary2 Formats
1.  **Canary (v1)**: Uses slots for `source_lang`, `target_lang`, `task` (e.g., `<|transcribe|>`, `<|translate|>`), and `pnc` (punctuation and capitalization) [nemo/collections/common/prompts/canary.py:46-46]().
2.  **Canary2**: Extends the format to include `itn` (Inverse Text Normalization), `timestamp`, `diarize`, and `emotion` slots [nemo/collections/common/prompts/canary2.py:45-73]().

**Canary2 Template Structure:**
[nemo/collections/common/prompts/canary2.py:52-52]()
```text
<|startofprev|>|decodercontext|<|startoftranscript|>|emotion||source_lang||target_lang||pnc||itn||timestamp||diarize|
```

### CanaryTokenizer and Prompt Validation
`CanaryTokenizer` handles special prompt tokenization via `_tokenize_special_prompt()`, which validates decoder contexts, missing transcript start tags, unsupported target languages, and malformed special token sequences [nemo/collections/common/tokenizers/canary_tokenizer.py:130-162](). Unit tests ensure that malformed prompt structures are correctly rejected with a `ValueError` [tests/collections/common/test_canary_prompt_validation.py:24-59]().

Sources: [nemo/collections/common/prompts/canary.py:46-46](), [nemo/collections/common/prompts/canary2.py:45-73](), [nemo/collections/common/tokenizers/canary_tokenizer.py:130-162](), [tests/collections/common/test_canary_prompt_validation.py:24-59]()

## Data Pipeline: Lhotse and Prompting

Canary relies on the `PromptedAudioToTextLhotseDataset` [nemo/collections/asr/data/audio_to_text_lhotse_prompted.py:50-50]() for efficient data loading.

*   **Collation**: It produces `PromptedAudioToTextMiniBatch` objects containing audio, transcripts, and the formatted prompts [nemo/collections/asr/data/audio_to_text_lhotse_prompted.py:30-39]().
*   **Decoder Inputs**: For training, the decoder input is the `prompted_transcript` minus the last token, and the target is the `prompted_transcript` minus the first token [nemo/collections/asr/data/audio_to_text_lhotse_prompted.py:41-47]().

Sources: [nemo/collections/asr/data/audio_to_text_lhotse_prompted.py:30-50]()

## Transformer Generators and Multitask Beam Decoding

Canary models support both greedy and beam search decoding through specialized inference modules and sequence generators.

### Decoding Modules and Generators
*   **Greedy**: `GreedySequenceGenerator` handles auto-regressive greedy decoding and temperature sampling [nemo/collections/asr/modules/transformer/transformer_generators.py:37-126](). `TransformerAEDGreedyInfer` wraps greedy sequence generation for AED models [nemo/collections/asr/parts/submodules/multitask_greedy_decoding.py:28-34]().
*   **Beam Search**: `BeamSearchSequenceGenerator` and `TransformerAEDBeamInfer` implement beam search [nemo/collections/asr/parts/submodules/multitask_beam_decoding.py:109-184](). They support integration with fusion models such as `NGramGPULanguageModel` and `GPUBoostingTreeModel` for vocabulary biasing [nemo/collections/asr/parts/submodules/multitask_beam_decoding.py:170-178]().

Sources: [nemo/collections/asr/modules/transformer/transformer_generators.py:37-126](), [nemo/collections/asr/parts/submodules/multitask_beam_decoding.py:109-184]()

## Long-Form Chunking and Timestamp Extraction

### Long-form Inference (Chunking)
For long audio files, the model employs a chunking strategy:
1.  **Chunking**: Audio is split into manageable segments [nemo/collections/asr/data/audio_to_text_lhotse_prompted.py:102-114]().
2.  **Parallel Inference**: Chunks are processed in parallel.
3.  **LCS Merge**: The `merge_all_hypotheses` function uses Longest Common Subsequence (LCS) logic to merge overlapping chunk transcriptions [nemo/collections/asr/parts/utils/chunking_utils.py:43-43]().

### Confidence and Timestamp Extraction
Canary models can extract token-level and word-level confidence and timestamps.
*   **Confidence**: Supported methods include `max_prob` and `entropy` (Gibbs, Tsallis, or Rényi) [nemo/collections/asr/parts/submodules/multitask_decoding.py:83-102](). These are configured via `ConfidenceConfig` and aggregated into per-word scores [nemo/collections/asr/parts/submodules/multitask_decoding.py:65-82]().
*   **Timestamps**: The model can predict special timestamp tokens (e.g., `<|0.00|>`). These are processed via `process_aed_timestamp_outputs` to convert token positions into absolute time offsets [nemo/collections/asr/parts/utils/timestamp_utils.py:47-47]().

### Data Flow Diagram
**Canary Inference Data Flow**
```mermaid
graph LR
    subgraph "InputProcessing"
        A["AudioFile"] --> B["MelPreprocessor"]
        C["MetadataTask"] --> D["PromptFormatter"]
    end

    subgraph "ModelForward"
        B --> E["FastConformerEncoder"]
        D --> F["PromptTokens"]
        E --> G["EncoderHiddenStates"]
        F --> H["TransformerDecoderInit"]
    end

    subgraph "DecodingLoop"
        G --> I["TransformerAEDBeamInfer"]
        H --> I
        I --> J["TokenPrediction"]
        J --> K["HypothesisTextAndTimestamps"]
    end
```
Sources: [nemo/collections/asr/models/aed_multitask_models.py:155-158](), [nemo/collections/asr/parts/submodules/multitask_decoding.py:38-41](), [nemo/collections/asr/parts/submodules/multitask_beam_decoding.py:133-157](), [nemo/collections/asr/parts/utils/chunking_utils.py:43-43](), [nemo/collections/asr/parts/utils/timestamp_utils.py:47-47]()

## MultiTask Metrics

Evaluation is handled by `MultiTaskMetric`, which allows applying specific metrics based on the task [nemo/collections/asr/metrics/multitask.py:32-32]().

**Example Configuration:**
[examples/asr/conf/speech_multitask/fast-conformer_aed.yaml:48-58]()
| Metric | Constraint | Purpose |
| :--- | :--- | :--- |
| `WER` | `.source_lang == .target_lang` | Evaluate ASR accuracy |
| `BLEU` | `.source_lang != .target_lang` | Evaluate AST quality |

Sources: [nemo/collections/asr/metrics/multitask.py:32-32](), [examples/asr/conf/speech_multitask/fast-conformer_aed.yaml:48-58]()

---

# Page: ASR Data Pipeline and Preprocessing

# ASR Data Pipeline and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/data/audio_to_text_dali.py](nemo/collections/asr/data/audio_to_text_dali.py)
- [nemo/collections/asr/modules/audio_preprocessing.py](nemo/collections/asr/modules/audio_preprocessing.py)
- [nemo/collections/asr/parts/preprocessing/features.py](nemo/collections/asr/parts/preprocessing/features.py)
- [nemo/collections/asr/parts/submodules/batchnorm.py](nemo/collections/asr/parts/submodules/batchnorm.py)
- [nemo/collections/asr/parts/submodules/spectr_augment.py](nemo/collections/asr/parts/submodules/spectr_augment.py)
- [nemo/collections/speechlm2/modules/perception.py](nemo/collections/speechlm2/modules/perception.py)
- [nemo/collections/speechlm2/parts/lr_only_resume.py](nemo/collections/speechlm2/parts/lr_only_resume.py)
- [nemo/core/classes/common.py](nemo/core/classes/common.py)
- [tests/collections/asr/test_asr_datasets.py](tests/collections/asr/test_asr_datasets.py)
- [tests/collections/asr/test_asr_filterbankfeatures_seq_len.py](tests/collections/asr/test_asr_filterbankfeatures_seq_len.py)
- [tests/collections/asr/test_asr_modules.py](tests/collections/asr/test_asr_modules.py)
- [tests/collections/asr/test_asr_parts_submodules_batchnorm.py](tests/collections/asr/test_asr_parts_submodules_batchnorm.py)
- [tests/collections/common/test_lhotse_dataloading.py](tests/collections/common/test_lhotse_dataloading.py)
- [tests/collections/common/test_lhotse_temperature_reweighting.py](tests/collections/common/test_lhotse_temperature_reweighting.py)
- [tests/collections/speechlm2/test_lr_only_resume.py](tests/collections/speechlm2/test_lr_only_resume.py)

</details>



## Purpose and Scope

The Automatic Speech Recognition (ASR) data pipeline in NVIDIA NeMo Speech bridges raw audio files and text transcripts to the numerical tensors required by neural network architectures. This page covers the JSONL manifest format, character and BPE map-style datasets, tarred/WebDataset and HuggingFace datasets, NVIDIA DALI integration, feature extraction (`AudioPreprocessor` and Mel-spectrogram featurizers), SpecAugment, masked and fused batch normalization submodules, and on-the-fly audio perturbation via `AudioAugmentor`.

---

## Data Manifest Format

NeMo ASR models primarily consume training and evaluation data via a JSONL (JSON Lines) manifest format. Each line represents a distinct audio-transcript sample.

*   **Key Fields**:
    *   `audio_filepath`: Absolute or relative path to the source audio file [nemo/collections/asr/data/audio_to_text.py:117]().
    *   `text`: Target transcription string (for character-based models) [nemo/collections/asr/data/audio_to_text.py:119]().
    *   `duration`: Duration of the audio segment in seconds [nemo/collections/asr/data/audio_to_text.py:117]().
    *   `offset`: (Optional) Starting time offset within the audio file [nemo/collections/asr/data/audio_to_text.py:119]().
    *   `utt`: (Optional) Utterance identifier [nemo/collections/asr/data/audio_to_text.py:119]().

Manifest processing is governed by `ASRManifestProcessor` [nemo/collections/asr/data/audio_to_text.py:113-144]() and helper classes like `ASRAudioText` [nemo/collections/asr/data/audio_to_text.py:147-155](), which handle filtering based on duration boundaries and sample validation.

Sources: [nemo/collections/asr/data/audio_to_text.py:113-180]()

---

## Dataset Abstractions

NeMo offers several dataset implementations catering to different scale and deployment requirements.

### Map-Style Datasets
Inheriting from PyTorch dataset utilities, map-style datasets load audio files dynamically from local storage:
*   `AudioToCharDataset`: Maps audio files directly to character sequences.
*   `AudioToBPEDataset`: Maps audio files to subword token IDs using SentencePiece or HuggingFace tokenizers.

### Tarred Datasets (WebDataset)
For distributed training across massive corpora, NeMo uses tar-archived datasets [nemo/utils/webdataset.py]() that eliminate random disk seek overhead on shared filesystems:
*   `TarredAudioToCharDataset`: Reads sequential shards of audio data from `.tar` archives paired with jsonl metadata.
*   `TarredAudioToBPEDataset`: Subword-tokenized variant of tarred audio loading.

### NVIDIA DALI Integration
For high-throughput, GPU-accelerated decoding and preprocessing, NeMo provides native DALI pipelines:
*   `AudioToCharDALIDataset`: Implements a DALI-backed data loader for character models [nemo/collections/asr/data/audio_to_text_dali.py:44]().
*   `AudioToBPEDALIDataset`: DALI-backed pipeline for BPE models [nemo/collections/asr/data/audio_to_text_dali.py:45]().
*   `_AudioTextDALIDataset`: Base iterator managing pipeline instantiation, sharding across ranks, and batch configuration [nemo/collections/asr/data/audio_to_text_dali.py:118-163]().

**ASR Data Loading Architecture**
```mermaid
graph TD
    subgraph "Configuration Space"
        cfg["DictConfig (train_ds)"]
    end

    subgraph "Code Entity Space"
        Model["EncDecCTCModel (ctc_models.py)"]
        Factory["audio_to_text_dataset.get_char_dataset"]
        Processor["ASRManifestProcessor"]
        Dataset["AudioToCharDataset"]
        Collate["_speech_collate_fn"]
    end

    cfg --> Model
    Model -- "setup_training_data()" --> Factory
    Factory -- "instantiate" --> Dataset
    Dataset -- "uses" --> Processor
    Processor -- "parses" --> Manifest[(".jsonl files")]
    
    Dataset -- "yields" --> Sample["(signal, tokens)"]
    Sample --> Collate
    Collate -- "Batch tensor" --> Model
```
Sources: [nemo/collections/asr/models/ctc_models.py:49-115](), [nemo/collections/asr/data/audio_to_text_dataset.py:132-163](), [nemo/collections/asr/data/audio_to_text.py:52-110](), [nemo/collections/asr/data/audio_to_text_dali.py:118-163]()

---

## Feature Extraction and Preprocessing

The preprocessing pipeline converts raw waveform tensors into time-frequency spectrogram representations.

### AudioPreprocessor Interface
`AudioPreprocessor` is an abstract `NeuralModule` enforcing safety checks (such as casting inputs to `torch.float32` for numerical stability) before computing feature transformations [nemo/collections/asr/modules/audio_preprocessing.py:52-129]().

```mermaid
classDiagram
    class NeuralModule {
        <<abstract>>
    }
    class AudioPreprocessor {
        +win_length
        +hop_length
        +forward(input_signal, length)
        +forward_packed(input_signal, length, cu_seqlens)
        +get_features(input_signal, length)*
    }
    class AudioToMelSpectrogramPreprocessor {
        +get_features(input_signal, length)
    }
    class AudioToMFCCPreprocessor {
        +get_features(input_signal, length)
    }
    NeuralModule <|-- AudioPreprocessor
    AudioPreprocessor <|-- AudioToMelSpectrogramPreprocessor
    AudioPreprocessor <|-- AudioToMFCCPreprocessor
```

*   `AudioToMelSpectrogramPreprocessor`: Featurizer module converting waveforms to Mel-scale filterbank spectrograms [nemo/collections/asr/modules/audio_preprocessing.py:130-148]().
*   `AudioToMFCCPreprocessor`: Converts waveforms to Mel-frequency cepstral coefficients.

### Batch Normalization of Features
Batch-level normalization is implemented via `normalize_batch`, supporting `per_feature`, `all_features`, or fixed mean/standard deviation scaling while correctly masking padded frames [nemo/collections/asr/parts/preprocessing/features.py:55-115](). For token-flat packed sequence representations (THD format), `normalize_packed_batch` performs independent normalization across variable-length sequence chunks [nemo/collections/asr/parts/preprocessing/features.py:117-137]().

Sources: [nemo/collections/asr/modules/audio_preprocessing.py:52-148](), [nemo/collections/asr/parts/preprocessing/features.py:55-137]()

---

## SpecAugment and SpecCutout

To regularize ASR encoder training and prevent overfitting, NeMo applies spectrogram-level augmentations:
*   `SpecAugment`: Applies time-masking, frequency-masking, and time-warp operations directly on spectrogram tensors.
*   `SpecCutout`: Randomly blanks out rectangular patches in the time-frequency domain.
*   *Numba Acceleration*: When available, Numba CUDA kernels (`SpecAugmentNumba`) accelerate augmentation operations on the GPU [nemo/collections/asr/modules/audio_preprocessing.py:40-42]().

Sources: [nemo/collections/asr/modules/audio_preprocessing.py:26-42](), [nemo/collections/asr/parts/submodules/spectr_augment.py]()

---

## Batch Normalization Submodules

Conformer and convolutional encoders in NeMo utilize specialized batch normalization layers that accommodate variable-length padded sequences or affine projections during fine-tuning:

*   `MaskedBatchNorm1d`: Computes batch statistics strictly over valid frames (excluding padding regions specified by sequence `lengths`), ensuring padding does not skew running mean and variance estimates [nemo/collections/asr/parts/submodules/batchnorm.py:67-160](). It supports both padded `(B, D, T)` tensors and packed `(N, D)` tensor layouts (`forward_packed`) [nemo/collections/asr/parts/submodules/batchnorm.py:139-148]().
*   `FusedBatchNorm1d`: A drop-in replacement for `nn.BatchNorm1d` that folds running statistics into a simple affine projection (`weight` and `bias`), improving training stability and accuracy during text-to-speech or ASR fine-tuning scenarios [nemo/collections/asr/parts/submodules/batchnorm.py:25-65]().

Sources: [nemo/collections/asr/parts/submodules/batchnorm.py:25-160]()

---

## Audio Perturbation and Augmentation

Before feature extraction, raw audio segments can be dynamically perturbed using `AudioAugmentor` to enhance acoustic invariance.

| Perturbation Class | Description |
| :--- | :--- |
| `SpeedPerturbation` | Resamples audio signals to modify speaking speed without pitch preservation. |
| `GainPerturbation` | Scaled amplitude adjustment to simulate varying microphone distances. |
| `ImpulseResponsePerturbation` | Convolves audio with Room Impulse Response (RIR) files to simulate reverberation. |
| `NoisePerturbation` | Mixes background noise from a dedicated noise manifest at specified SNR levels. |
| `ShiftPerturbation` | Time-shifts audio waveforms with zero-padding. |

Sources: [nemo/collections/asr/parts/preprocessing/perturb.py]()

---

## Tarred Dataset Creation

To convert large JSONL manifests and raw audio files into sharded WebDataset `.tar` archives, NeMo provides utility scripts.

**Data Sharding Process**
```mermaid
graph LR
    subgraph "Input Space"
        M["Original Manifest (.jsonl)"]
        A["Audio Files (.wav)"]
    end

    subgraph "Script Execution Space"
        Script["convert_to_tarred_audio_dataset.py"]
        WDS["nemo.utils.webdataset"]
    end

    subgraph "Output WebDataset Space"
        T1["audio_0.tar"]
        T2["audio_1.tar"]
        ML["tarred_audio_filepaths.jsonl"]
    end

    M --> Script
    A --> Script
    Script -- "uses" --> WDS
    WDS --> T1
    WDS --> T2
    Script --> ML
```
Sources: [scripts/speech_recognition/convert_to_tarred_audio_dataset.py](), [nemo/collections/asr/data/audio_to_text.py:183-200]()

---

# Page: Streaming ASR Inference

# Streaming ASR Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/asr/api.rst](docs/source/asr/api.rst)
- [docs/source/asr/results.rst](docs/source/asr/results.rst)
- [examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py](examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py)
- [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml](examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml)
- [examples/asr/transcribe_speech.py](examples/asr/transcribe_speech.py)
- [nemo/collections/asr/data/audio_to_text_lhotse_prompt_index.py](nemo/collections/asr/data/audio_to_text_lhotse_prompt_index.py)
- [nemo/collections/asr/inference/model_wrappers/rnnt_inference_wrapper.py](nemo/collections/asr/inference/model_wrappers/rnnt_inference_wrapper.py)
- [nemo/collections/asr/inference/nmt/llm_translator.py](nemo/collections/asr/inference/nmt/llm_translator.py)
- [nemo/collections/asr/inference/nmt/prompts.py](nemo/collections/asr/inference/nmt/prompts.py)
- [nemo/collections/asr/inference/pipelines/base_pipeline.py](nemo/collections/asr/inference/pipelines/base_pipeline.py)
- [nemo/collections/asr/inference/pipelines/buffered_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/buffered_rnnt_pipeline.py)
- [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py)
- [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py](nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py)
- [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py](nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py)
- [nemo/collections/asr/parts/utils/streaming_utils.py](nemo/collections/asr/parts/utils/streaming_utils.py)
- [tests/collections/asr/inference/nmt/test_riva_v2.py](tests/collections/asr/inference/nmt/test_riva_v2.py)
- [tests/collections/asr/inference/test_cache_aware_rnnt_state.py](tests/collections/asr/inference/test_cache_aware_rnnt_state.py)
- [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py](tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py)
- [tests/collections/asr/test_asr_rnnt_encdec_model.py](tests/collections/asr/test_asr_rnnt_encdec_model.py)

</details>



Streaming ASR inference in NVIDIA NeMo enables real-time speech-to-text processing by consuming audio in small increments (chunks) rather than waiting for a complete recording. The scope of this page covers cache-aware streaming, the inference pipelines package (`CacheAwareRNNTPipeline`, buffered pipelines, model wrappers), streaming state management (`CacheAwareRNNTStreamingState`, `CacheAwareRNNTBeamStreamingState`), endpointing (EOU), per-stream biasing, ITN/NMT post-processing, and voice agent integration.

---

## Cache-Aware Streaming Architecture and Model Wrappers

Cache-aware streaming avoids redundant feature and encoder computations by caching the intermediate hidden states across chunks, maintaining exact mathematical parity with offline inference while minimizing latency.

### Core Components
*   **Cache-Aware RNN-T Pipeline**: `CacheAwareRNNTPipeline` coordinates the streaming steps, stream pool management, decoders, endpointing, and optional post-processors [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-94]().
*   **Inference Wrapper**: `CacheAwareRNNTInferenceWrapper` wraps underlying ASR models to expose streaming interfaces like `cache_aware_stream_step()` [nemo/collections/asr/inference/model_wrappers/cache_aware_rnnt_inference_wrapper.py:121-129]().
*   **Configuration Schema**: Configured via YAML parameters governing attention context sizes (`att_context_size`), feature caches (`use_feat_cache`), encoder caches (`use_cache`), and decoding strategies (`greedy_batch` or `malsd_batch`) [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml:1-62]().

```mermaid
graph TD
    User["UserAudioStream"] -- "Request" --> CRS["ContinuousBatchedRequestStreamer"]
    CRS -- "Chunk" --> BCFB["BatchedCacheFeatureBufferer"]
    BCFB -- "Tensor" --> CARIP["CacheAwareRNNTPipeline"]
    CARIP -- "StreamStep" --> CARIW["CacheAwareRNNTInferenceWrapper"]
    CARIW -- "cache_aware_stream_step()" --> ENC["StreamingEncoder"]
    ENC -- "HiddenStates" --> STATE["CacheAwareRNNTStreamingState"]
    STATE -- "RecycleState" --> CARIW
```

**Sources:** [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:31-94](), [nemo/collections/asr/inference/model_wrappers/cache_aware_rnnt_inference_wrapper.py:121-129](), [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml:1-62]()

---

## Inference Pipelines Package

NeMo provides modular inference pipelines separating offline/buffered chunked transcription from low-latency streaming.

*   **Buffered / Chunked Pipelines**: `BufferedRNNTPipeline` and scripts like `speech_to_text_streaming_infer_rnnt.py` process long audio recordings in overlapping windows (e.g., 10s left context, 2s chunk, 2s right context) to bypass quadratic scaling issues in Conformer encoders [examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py:16-40]().
*   **Pipeline Base Class**: `BasePipeline` manages the global `_state_pool` dictionary mapping `stream_id` to individual `StreamingState` objects, alongside methods for initialization, slot allocation, and cleanup [nemo/collections/asr/inference/pipelines/base_pipeline.py:125-152]().

```mermaid
graph LR
    subgraph "Pipeline Package"
        BP["BasePipeline"] --> |"Inherits"| CARIP["CacheAwareRNNTPipeline"]
        BP --> |"Inherits"| BRP["BufferedRNNTPipeline"]
        CARIP --> WRAP["CacheAwareRNNTInferenceWrapper"]
        CARIP --> DEC["RNNTGreedyDecoder"]
        CARIP --> EOU["RNNTGreedyEndpointing"]
    end
```

**Sources:** [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-94](), [nemo/collections/asr/inference/pipelines/base_pipeline.py:125-152](), [examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py:16-40]()

---

## Streaming State Management and Beam Decoding States

State management tracks sequence carry, decoder hidden states, and partial/cumulative hypotheses per stream across chunks.

*   **Streaming State Hierarchy**: `CacheAwareStreamingState` stores base tracking metrics, while `CacheAwareRNNTStreamingState` adds `previous_hypothesis` management [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:27-74]().
*   **Beam State Management**: `CacheAwareRNNTBeamStreamingState` maintains `hyp_decoding_state` (K-beam carry across chunks), `cumulative_*` (tokens/timestamps sealed at each End-of-Utterance), and `partial_*` (in-flight suffix tokens) [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:76-108]().
*   **Length-Normalized Beam Ranking**: `select_best_beam_idx_()` ranks hypotheses at EOU boundaries using either plain average length normalization (`score / (length + 1)`) or GNMT-style length penalties (`score / ((5 + length) / 6) ** length_norm_power`) [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:138-158]().
*   **Carry Resetting**: `reset_beam_score_()` zeroes winning beam scores and lengths after EOU collapses, preventing long session drift from skewing subsequent utterance ranking [tests/collections/asr/inference/test_cache_aware_rnnt_state.py:72-128]().

```mermaid
graph TD
    State["CacheAwareRNNTBeamStreamingState"] -- "ChunkBeam" --> Append["append_chunk_beam_()"]
    Append -- "Ranking" --> Select["select_best_beam_idx_()"]
    Select -- "EOU Collapse" --> Reset["reset_beam_score_()"]
    Reset -- "ZeroCarry" --> State
```

**Sources:** [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:27-158](), [tests/collections/asr/inference/test_cache_aware_rnnt_state.py:23-128]()

---

## Endpointing (EOU) and Per-Stream Biasing

Dynamic endpointing and context-aware biasing enhance user experience and accuracy in interactive streaming sessions.

*   **Endpointing (EOU)**: Managed by modules like `RNNTGreedyEndpointing`, which analyzes the trailing pause duration, token stability, and history windows (e.g., `stop_history_eou`) to trigger End-of-Utterance events [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:90](), [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml:115-116]().
*   **Per-Stream Biasing**: `enable_per_stream_biasing` enables context boosting via phrase lists, boosting trees, or n-gram models per stream slot without resetting global weights, configurable via `boosting_model_alpha` and `var_bpe_scoring_temp` [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml:17-61]().

**Sources:** [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:90](), [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml:17-116]()

---

## Text Post-Processing: Inverse Text Normalization (ITN) and Neural Machine Translation (NMT)

Streaming outputs can be automatically normalized and translated in real-time.

*   **Inverse Text Normalization (ITN)**: Integrated via `AlignmentPreservingInverseNormalizer`, converting spoken-form transcripts (e.g., "twenty-five dollars") into written forms ("$25") while preserving time alignments [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:71](), [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml:66-74]().
*   **Neural Machine Translation (NMT)**: Powered by `LLMTranslator`, leveraging vLLM-backed models (such as EuroLLM and Riva-Translate v2) to translate transcripts using prefix continuation and longest common prefix (LCP) alignment [nemo/collections/asr/inference/nmt/llm_translator.py:78-137](), [nemo/collections/asr/inference/nmt/prompts.py:156-190](), [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml:79-97]().

**Sources:** [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:71](), [nemo/collections/asr/inference/nmt/llm_translator.py:78-137](), [nemo/collections/asr/inference/nmt/prompts.py:156-190](), [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml:66-97]()

---

# Page: Speaker Recognition and Diarization

# Speaker Recognition and Diarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/one_logger.rst](docs/source/core/one_logger.rst)
- [nemo/collections/asr/models/sortformer_diar_models.py](nemo/collections/asr/models/sortformer_diar_models.py)
- [nemo/collections/asr/one_logger.py](nemo/collections/asr/one_logger.py)
- [nemo/collections/asr/parts/mixins/diarization.py](nemo/collections/asr/parts/mixins/diarization.py)
- [nemo/collections/asr/parts/mixins/transcription.py](nemo/collections/asr/parts/mixins/transcription.py)
- [nemo/collections/audio/models/audio_to_audio.py](nemo/collections/audio/models/audio_to_audio.py)
- [nemo/collections/audio/one_logger.py](nemo/collections/audio/one_logger.py)
- [nemo/collections/speechlm2/data/datamodule.py](nemo/collections/speechlm2/data/datamodule.py)
- [nemo/collections/speechlm2/models/duplex_ear_tts.py](nemo/collections/speechlm2/models/duplex_ear_tts.py)
- [nemo/collections/speechlm2/models/duplex_s2s_model.py](nemo/collections/speechlm2/models/duplex_s2s_model.py)
- [nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py](nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py)
- [nemo/collections/speechlm2/vllm/salm/audio.py](nemo/collections/speechlm2/vllm/salm/audio.py)
- [tests/collections/asr/decoding/test_batched_beam_hyps.py](tests/collections/asr/decoding/test_batched_beam_hyps.py)
- [tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py](tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py)
- [tests/collections/asr/test_asr_metrics.py](tests/collections/asr/test_asr_metrics.py)
- [tests/collections/asr/test_packed_pee_grouped.py](tests/collections/asr/test_packed_pee_grouped.py)
- [tests/collections/common/test_lhotse_seqlen_filters.py](tests/collections/common/test_lhotse_seqlen_filters.py)
- [tests/collections/common/tokenizers/text_to_speech/test_tokenizer_utils.py](tests/collections/common/tokenizers/text_to_speech/test_tokenizer_utils.py)
- [tests/collections/speaker_tasks/utils/test_diar_utils.py](tests/collections/speaker_tasks/utils/test_diar_utils.py)
- [tests/collections/speechlm2/test_freezing_params.py](tests/collections/speechlm2/test_freezing_params.py)
- [tests/collections/speechlm2/test_pretrained.py](tests/collections/speechlm2/test_pretrained.py)
- [tests/collections/speechlm2/test_vllm_native_processor.py](tests/collections/speechlm2/test_vllm_native_processor.py)
- [tests/collections/speechlm2/test_vllm_vocab_padding.py](tests/collections/speechlm2/test_vllm_vocab_padding.py)

</details>



## Purpose and Scope
This page covers NVIDIA NeMo Speech speaker recognition and diarization infrastructure. It details speaker label models (`EncDecSpeakerLabelModel`), speaker verification metrics, clustering diarization (`ClusteringDiarizer`), end-to-end neural diarization via Sortformer (`SortformerEncLabelModel`), diarization mixins (`SpkDiarizationMixin`), ASR-diarization fusion, and evaluation metrics (DER, cpWER).

---

## Speaker Recognition

Speaker recognition extracts representative embeddings (d-vectors) from audio segments to perform speaker verification or identification.

### EncDecSpeakerLabelModel
The core class for speaker tasks is `EncDecSpeakerLabelModel` [nemo/collections/asr/models/label_models.py:56](). It inherits from `ModelPT` and `VerificationMixin` [nemo/collections/asr/models/label_models.py:56]() and supports architectures such as:
*   **TitaNet**: A 1D-separable convolutional model with Squeeze-and-Excitation blocks and attentive statistics pooling [nemo/collections/asr/models/label_models.py:94-98]().
*   **ECAPA-TDNN**: Emphasized Channel Attention, Propagation, and Aggregation in TDNN [nemo/collections/asr/models/label_models.py:87-91]().
*   **SpeakerNet**: A lightweight version of QuartzNet tailored for speaker recognition [nemo/collections/asr/models/label_models.py:79-83]().

Models are instantiated using `from_pretrained()` with identifiers like `titanet_large` or `ecapa_tdnn` [nemo/collections/asr/models/label_models.py:71-114]().

### Speaker Verification and Metrics
Verification computes the cosine similarity between embeddings of two audio segments. Performance is evaluated using the Equal Error Rate (EER) via verification logic in `VerificationMixin` [nemo/collections/asr/models/label_models.py:28]().

Sources: [nemo/collections/asr/models/label_models.py:56-172](), [examples/speaker_tasks/diarization/README.md:14-18]()

---

## Diarization Mixins and Configuration

Diarizable models incorporate the `SpkDiarizationMixin` [nemo/collections/asr/parts/mixins/diarization.py:134](), which provides an interface to execute inference over audio tensors or files via `diarize()` [nemo/collections/asr/parts/mixins/diarization.py:136-140]().

### Configuration and Preprocessing
*   `DiarizeConfig`: Dataclass governing session length, batch sizes, worker counts, and post-processing configs [nemo/collections/asr/parts/mixins/diarization.py:93-108]().
*   `InternalDiarizeConfig`: Internal runtime states including target sample rates and temp directories [nemo/collections/asr/parts/mixins/diarization.py:72-91]().
*   `resample_audio` and `NumpyAudioDataset`: Handle mono conversion, resampling to `target_sample_rate` (default 16kHz), and batched tensor collation [nemo/collections/asr/parts/mixins/diarization.py:39-70]().
*   `DiarizationThroughputPolicy`: Registers throughput metrics for training pipelines via `OneLogger` [nemo/collections/asr/one_logger.py:41-59]().

**Diarization Inference Architecture Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        AudioInput["Audio File or Tensor"]
        RTTMOutput["RTTM Speaker Intervals"]
    end

    subgraph "Code Entity Space"
        Mixin["SpkDiarizationMixin (nemo/collections/asr/parts/mixins/diarization.py)"]
        Config["DiarizeConfig (nemo/collections/asr/parts/mixins/diarization.py)"]
        Dataset["NumpyAudioDataset (nemo/collections/asr/parts/mixins/diarization.py)"]
        Resample["resample_audio (nemo/collections/asr/parts/mixins/diarization.py)"]
    end

    AudioInput --> Mixin
    Config --> Mixin
    Mixin --> Resample
    Resample --> Dataset
    Dataset --> RTTMOutput
```
Sources: [nemo/collections/asr/parts/mixins/diarization.py:39-140](), [nemo/collections/asr/one_logger.py:41-59]()

---

## Clustering Diarization Pipeline

The `ClusteringDiarizer` [nemo/collections/asr/models/clustering_diarizer.py:64]() implements a modular offline diarization pipeline coordinating VAD, embedding extraction, and clustering.

### Data Flow and Components
1.  **Voice Activity Detection (VAD)**: Identifies speech segments. If `oracle_vad` is false, it initializes an `EncDecClassificationModel` (e.g., MarbleNet) [nemo/collections/asr/models/clustering_diarizer.py:102-122]().
2.  **Segmentation**: Breaks speech segments into overlapping sub-segments across multiple scales using `segments_manifest_to_subsegments_manifest` [nemo/collections/asr/models/clustering_diarizer.py:37]().
3.  **Embedding Extraction**: Uses `EncDecSpeakerLabelModel` to generate multi-scale d-vectors [nemo/collections/asr/models/clustering_diarizer.py:124-157]().
4.  **Clustering**: Executes Spectral Clustering or Agglomerative Hierarchical Clustering (AHC) [nemo/collections/asr/models/clustering_diarizer.py:36]().
5.  **Multiscale Fusion**: Fuses cluster affinities across windows using `multiscale_weights` [nemo/collections/asr/parts/utils/speaker_utils.py:125-158]().

**Clustering Diarizer System Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Audio["Input Audio Signal"]
        Labels["Speaker Labels RTTM"]
    end

    subgraph "Code Entity Space"
        CD["ClusteringDiarizer (nemo/collections/asr/models/clustering_diarizer.py)"]
        VAD["EncDecClassificationModel (nemo/collections/asr/models/classification_models.py)"]
        SLM["EncDecSpeakerLabelModel (nemo/collections/asr/models/label_models.py)"]
        SC["perform_clustering (nemo/collections/asr/parts/utils/speaker_utils.py)"]
        Map["audio_rttm_map (nemo/collections/asr/parts/utils/speaker_utils.py)"]
    end

    Audio --> CD
    CD --> Map
    Map --> VAD
    VAD --> SLM
    SLM --> SC
    SC --> Labels
```
Sources: [nemo/collections/asr/models/clustering_diarizer.py:64-157](), [nemo/collections/asr/parts/utils/speaker_utils.py:75-184](), [nemo/collections/asr/models/classification_models.py:64]()

---

## Sortformer End-to-End Diarization

`SortformerEncLabelModel` [nemo/collections/asr/models/sortformer_diar_models.py:53]() treats diarization as a multi-label classification problem.

### Key Features
*   **Architecture**: Combines a **FastConformer (NEST)** encoder with a **Transformer Encoder** (Sortformer Modules) [nemo/collections/asr/models/sortformer_diar_models.py:58-63]().
*   **Permutation Problem**: Resolved using Arrival Time Sort (ATS) targets and Permutation Invariant Loss (PIL) calculated via Hungarian matching [nemo/collections/asr/models/sortformer_diar_models.py:37-40]().
*   **Streaming**: Supports streaming inference via an Arrival-Order Speaker Cache (AOSC) [examples/speaker_tasks/diarization/README.md:74-76]().
*   **Output Resolution**: Emits predictions at pre-subsampling frame rates or downsampled rates via `output_subsampling_factor` [nemo/collections/asr/models/sortformer_diar_models.py:107-125]().

**Sortformer Internal Logic**
```mermaid
graph LR
    Audio["AudioSignal"] --> Pre["WaveformFeaturizer"]
    Pre --> Enc["FastConformerEncoder (NEST)"]
    Enc --> TF["SortformerModules (Transformer)"]
    TF --> Head["Linear Layer"]
    Head --> Out["Multi-binary Probs (B, T, max_spks)"]
    
    subgraph "Training Objectives"
        Out --> PIL["get_pil_targets_hungarian"]
        Out --> ATS["get_ats_targets_hungarian"]
    end
```
Sources: [nemo/collections/asr/models/sortformer_diar_models.py:53-151](), [nemo/collections/asr/parts/utils/asr_multispeaker_utils.py:37-40]()

---

## ASR-Diarization Fusion

ASR-diarization fusion combines transcriptions with speaker labels to generate speaker-attributed transcripts.

### Process Flow
1.  **ASR Transcription**: Generates text and word-level timestamps using CTC or RNN-T models [tutorials/speaker_tasks/ASR_with_SpeakerDiarization.ipynb:62-64]().
2.  **Diarization**: `ClusteringDiarizer` or `Sortformer` assigns speaker labels to intervals.
3.  **Alignment**: Words and speaker labels are aligned based on temporal overlap via `OfflineDiarWithASR` [nemo/collections/asr/parts/utils/diarization_utils.py:47]().
4.  **Decoder Timestamps**: `ASRDecoderTimeStamps` [nemo/collections/asr/parts/utils/decoder_timestamps_utils.py:38]() and `WERBPE_TS` [nemo/collections/asr/parts/utils/decoder_timestamps_utils.py:45]() map logit indices to the time domain using `time_stride` [nemo/collections/asr/parts/utils/decoder_timestamps_utils.py:78-91]().

Sources: [nemo/collections/asr/parts/utils/diarization_utils.py:47-160](), [nemo/collections/asr/parts/utils/decoder_timestamps_utils.py:45-147]()

---

## Metrics and Evaluation

| Metric | Code Entity | Description |
| :--- | :--- | :--- |
| **DER** | `score_labels` [nemo/collections/asr/metrics/der.py]() | Diarization Error Rate: sum of missed speech, false alarm speech, and speaker confusion [nemo/collections/asr/parts/utils/diarization_utils.py:33](). |
| **cpWER** | `calculate_session_cpWER` [nemo/collections/asr/metrics/cpwer.py]() | Concatenated Minimum Permutation Word Error Rate: evaluates joint ASR and diarization performance [nemo/collections/asr/parts/utils/diarization_utils.py:32](). |
| **Multi-Binary Acc** | `MultiBinaryAccuracy` [nemo/collections/asr/metrics/multi_binary_acc.py]() | Accuracy metric for multi-label speaker prediction in end-to-end models [nemo/collections/asr/models/sortformer_diar_models.py:32](). |

### Post-Processing
Outputs are refined using `PostProcessingParams` [nemo/collections/asr/parts/utils/vad_utils.py:58]():
*   `onset`/`offset`: Thresholds for speech activity detection [nemo/collections/asr/parts/utils/vad_utils.py:66-67]().
*   `min_duration_on`/`off`: Filters for short segments or gaps [nemo/collections/asr/parts/utils/vad_utils.py:70-71]().
*   `pad_onset`/`offset`: Durations added to boundaries [nemo/collections/asr/parts/utils/vad_utils.py:68-69]().

Sources: [nemo/collections/asr/parts/utils/vad_utils.py:58-101](), [nemo/collections/asr/parts/utils/diarization_utils.py:27-46](), [nemo/collections/asr/models/sortformer_diar_models.py:30-48]()

---

# Page: Speech Classification and VAD

# Speech Classification and VAD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/asr/api.rst](docs/source/asr/api.rst)
- [docs/source/asr/results.rst](docs/source/asr/results.rst)
- [examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py](examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py)
- [examples/asr/transcribe_speech.py](examples/asr/transcribe_speech.py)
- [nemo/collections/asr/data/audio_to_text_dali.py](nemo/collections/asr/data/audio_to_text_dali.py)
- [nemo/collections/asr/data/audio_to_text_lhotse_prompt_index.py](nemo/collections/asr/data/audio_to_text_lhotse_prompt_index.py)
- [nemo/collections/asr/inference/model_wrappers/rnnt_inference_wrapper.py](nemo/collections/asr/inference/model_wrappers/rnnt_inference_wrapper.py)
- [nemo/collections/asr/inference/pipelines/base_pipeline.py](nemo/collections/asr/inference/pipelines/base_pipeline.py)
- [nemo/collections/asr/inference/pipelines/buffered_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/buffered_rnnt_pipeline.py)
- [nemo/collections/asr/modules/audio_preprocessing.py](nemo/collections/asr/modules/audio_preprocessing.py)
- [nemo/collections/asr/parts/preprocessing/features.py](nemo/collections/asr/parts/preprocessing/features.py)
- [nemo/collections/asr/parts/submodules/batchnorm.py](nemo/collections/asr/parts/submodules/batchnorm.py)
- [tests/collections/asr/test_asr_datasets.py](tests/collections/asr/test_asr_datasets.py)
- [tests/collections/asr/test_asr_filterbankfeatures_seq_len.py](tests/collections/asr/test_asr_filterbankfeatures_seq_len.py)
- [tests/collections/asr/test_asr_parts_submodules_batchnorm.py](tests/collections/asr/test_asr_parts_submodules_batchnorm.py)

</details>



The Speech Classification and Voice Activity Detection (VAD) subsystem in NeMo provides tools for categorizing audio segments (e.g., command recognition, language identification) and detecting speech presence at both segment and frame levels. It leverages the `EncDecClassificationModel` base class [nemo/collections/asr/models/classification_models.py:203-210]() and optimized architectures like **MarbleNet** and **MatchboxNet**.

---

## Core Architectures

### EncDecClassificationModel
The primary class for speech classification tasks is `EncDecClassificationModel` [nemo/collections/asr/models/classification_models.py:203-210](). It follows the standard NeMo Encoder-Decoder abstraction where the encoder extracts acoustic features and the decoder maps these features to global labels (segment-level) or frame-level labels [nemo/collections/asr/models/configs/classification_models_config.py:65-103](). It inherits from `_EncDecBaseModel` [nemo/collections/asr/models/classification_models.py:64](), which handles the setup of preprocessors, encoders, decoders, and losses.

### EncDecFrameClassificationModel
For tasks requiring temporal resolution, `EncDecFrameClassificationModel` [nemo/collections/asr/models/classification_models.py:345-350]() is used. Unlike the segment-level model, it produces a label for every frame generated by the encoder. This is the foundation for high-resolution VAD models like MarbleNet.

### MarbleNet and MatchboxNet
*   **MarbleNet**: A deep residual model designed for VAD. It can be configured for segment-level classification or high-resolution frame-level classification (e.g., 20ms frames) [examples/asr/speech_classification/README.md:5-17](). Training typically uses the `speech_to_frame_label.py` script [examples/asr/speech_classification/speech_to_frame_label.py:16-41]().
*   **MatchboxNet**: A lightweight model optimized for speech command recognition and classification tasks [nemo/collections/asr/models/configs/matchboxnet_config.py:1-25]().

### Model Configuration Space to Code Entity Space
The following diagram maps configuration components to their respective implementation classes.

**Classification Model Entity Mapping**
```mermaid
graph TD
    subgraph "Config Space (YAML/Hydra)"
        CFG["EncDecClassificationConfig"]
        PRE["preprocessor: AudioToMFCCPreprocessorConfig"]
        ENC["encoder: ConvASREncoderConfig"]
        DEC["decoder: ConvASRDecoderClassificationConfig"]
    end

    subgraph "Code Entity Space"
        M["EncDecClassificationModel"]
        F["EncDecFrameClassificationModel"]
        P_IMP["AudioToMelSpectrogramPreprocessor"]
        E_IMP["ConvASREncoder"]
        D_IMP["ConvASRDecoderClassification"]
    end

    CFG --> M
    CFG --> F
    PRE -.-> P_IMP
    ENC -.-> E_IMP
    DEC -.-> D_IMP

    M -- "uses" --> P_IMP
    M -- "uses" --> E_IMP
    M -- "uses" --> D_IMP
```
Sources: [nemo/collections/asr/models/configs/classification_models_config.py:65-103](), [tests/collections/asr/test_asr_classification_model.py:34-76](), [nemo/collections/asr/models/classification_models.py:203-210]().

---

## Voice Activity Detection (VAD)

NeMo supports two distinct VAD paradigms:

1.  **Segment-VAD**: Predicts a single label (speech vs. non-speech) for a fixed-length window (e.g., 0.63s) [examples/asr/speech_classification/README.md:53-55]().
2.  **Frame-VAD**: Predicts a probability for every frame (e.g., every 20ms), allowing for much finer temporal resolution [examples/asr/speech_classification/README.md:5-8]().

### VAD Post-Processing Pipeline
Raw VAD probabilities require post-processing to generate clean speech segments (RTTM format). The pipeline involves binarization using onset/offset thresholds, filtering by duration, and padding.

**VAD Post-Processing Flow**
```mermaid
graph LR
    A["Raw Probabilities"] --> B["Binarization (Onset/Offset)"]
    B --> C["Min Duration Filtering"]
    C --> D["Padding (Onset/Offset)"]
    D --> E["Final RTTM Segments"]

    subgraph "Parameters"
        B1["onset: 0.3"]
        B2["offset: 0.3"]
        C1["min_duration_on"]
        C2["min_duration_off"]
        D1["pad_onset"]
        D2["pad_offset"]
    end

    B1 & B2 -.-> B
    C1 & C2 -.-> C
    D1 & D2 -.-> D
```
Sources: [examples/asr/conf/vad/frame_vad_infer_postprocess.yaml:22-29](), [examples/asr/speech_classification/README.md:91-104]().

---

## ASR + VAD Pipeline

The `speech_to_text_with_vad.py` script provides an integrated pipeline where VAD is used to filter audio before it reaches the ASR model. This saves computation by removing non-speech segments [examples/asr/asr_vad/speech_to_text_with_vad.py:15-54]().

### Integration Modes
*   **Mask Mode**: Non-speech regions are zeroed out or masked with a specific value in the feature space to prevent the ASR model from generating tokens for silence [examples/asr/asr_vad/speech_to_text_with_vad.py:43-52]().
*   **Drop Mode**: Non-speech frames are physically removed from the tensor before ASR processing. This is recommended for audio with long silences to maximize efficiency [examples/asr/asr_vad/speech_to_text_with_vad.py:44-46]().

**ASR+VAD Data Flow**
```mermaid
sequenceDiagram
    participant A as Audio Input
    participant V as VAD Model (EncDecFrameClassificationModel)
    participant P as Post-Processor (vad_utils)
    participant M as Feature Mask/Drop
    participant R as ASR Model (EncDecCTCModel)

    A->>V: Raw Audio
    V->>P: Frame Probabilities
    P->>M: RTTM Segments
    A->>M: Acoustic Features
    M->>R: Processed Features
    R->>R: Transcription
```
Sources: [examples/asr/asr_vad/speech_to_text_with_vad.py:90-134](), [nemo/collections/asr/models/classification_models.py:345-350]().

---

## End-of-Utterance (EOU) Models and Scripts

End-of-Utterance (EOU) detection is critical for streaming speech recognition and conversational AI applications, determining when a user has finished speaking to trigger downstream processing (e.g., LLM inference). NeMo provides dedicated EOU modeling utilities and evaluation scripts within the streaming inference pipelines package [nemo/collections/asr/inference/pipelines/base_pipeline.py:58-110]().

---

## Data Loading and Manifests

### Feature-to-Label Datasets
Beyond raw audio, NeMo supports training classification models directly from pre-computed features or embeddings using `FeatureToLabelDataset` [nemo/collections/asr/data/feature_to_label_dataset.py:20-37]() and `FeatureToSeqSpeakerLabelDataset` [nemo/collections/asr/data/audio_to_label_dataset.py:47-69]().

### Manifest Formats
*   **Classification**: Requires `audio_filepath`, `offset`, `duration`, and `label` [examples/asr/speech_classification/README.md:70-74]().
*   **Frame-VAD**: The `label` field contains a space-separated string of frame labels (e.g., "0 1 0 0 1"). Shorter label strings are supported and repeated by the model to match frame counts [examples/asr/speech_classification/speech_to_frame_label.py:33-41]().

### Dataset Utilities
| Function | Purpose |
| :--- | :--- |
| `get_classification_label_dataset` | Instantiates `AudioToClassificationLabelDataset` for segment tasks [nemo/collections/asr/data/audio_to_label_dataset.py:24-44](). |
| `get_speech_label_dataset` | Instantiates `AudioToSpeechLabelDataset` for VAD/Speaker tasks with windowing [nemo/collections/asr/data/audio_to_label_dataset.py:47-69](). |
| `get_tarred_classification_label_dataset` | Support for WebDataset/Tarred format classification [nemo/collections/asr/data/audio_to_label_dataset.py:72-130](). |

Sources: [nemo/collections/asr/data/audio_to_label_dataset.py:18-69](), [nemo/collections/asr/data/feature_to_label_dataset.py:20-37](), [tests/collections/asr/test_label_datasets.py:113-137]().

---

# Page: ASR Inference, Evaluation, and Language Modeling

# ASR Inference, Evaluation, and Language Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/asr/api.rst](docs/source/asr/api.rst)
- [docs/source/asr/featured_community_checkpoints.rst](docs/source/asr/featured_community_checkpoints.rst)
- [docs/source/asr/inference.rst](docs/source/asr/inference.rst)
- [docs/source/asr/results.rst](docs/source/asr/results.rst)
- [examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py](examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py)
- [examples/asr/export/README_torch_tensorrt.md](examples/asr/export/README_torch_tensorrt.md)
- [examples/asr/export/build_torch_trt_encoder.py](examples/asr/export/build_torch_trt_encoder.py)
- [examples/asr/transcribe_speech.py](examples/asr/transcribe_speech.py)
- [nemo/collections/asr/data/audio_to_text_lhotse_prompt_index.py](nemo/collections/asr/data/audio_to_text_lhotse_prompt_index.py)
- [nemo/collections/asr/inference/model_wrappers/rnnt_inference_wrapper.py](nemo/collections/asr/inference/model_wrappers/rnnt_inference_wrapper.py)
- [nemo/collections/asr/inference/pipelines/base_pipeline.py](nemo/collections/asr/inference/pipelines/base_pipeline.py)
- [nemo/collections/asr/inference/pipelines/buffered_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/buffered_rnnt_pipeline.py)
- [nemo/collections/asr/modules/transformer_encoder.py](nemo/collections/asr/modules/transformer_encoder.py)
- [tests/collections/asr/test_transformer_encoder.py](tests/collections/asr/test_transformer_encoder.py)
- [tests/collections/asr/test_transformer_encoder_export.py](tests/collections/asr/test_transformer_encoder_export.py)
- [tests/collections/asr/test_transformer_torch_export.py](tests/collections/asr/test_transformer_torch_export.py)
- [tests/collections/common/test_nightly_model_support.py](tests/collections/common/test_nightly_model_support.py)
- [tests/e2e_nightly/L2_Model_Support_nvidia__magpie_tts_multilingual_357m.sh](tests/e2e_nightly/L2_Model_Support_nvidia__magpie_tts_multilingual_357m.sh)
- [tests/e2e_nightly/magpie_release_checkpoints.py](tests/e2e_nightly/magpie_release_checkpoints.py)
- [tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py](tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py)
- [tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py](tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py)

</details>



This section covers the tools and methodologies for performing inference, evaluating model performance, compiling models for deployment (ONNX, TorchScript, and TensorRT), integrating Language Models (LM) for Automatic Speech Recognition (ASR) in NeMo, and validating models through nightly end-to-end tests. It details batch and parallel transcription entry points, specialized buffered inference for streaming-ready models, and the infrastructure for multi-dimensional evaluation.

## Inference Entry Points and Execution

NeMo provides standard utilities and scripts for single-device and distributed transcription of audio data, alongside performance measurement via Real-Time Factor (RTFx).

### transcribe_speech.py
The script `examples/asr/transcribe_speech.py` serves as the standard entry point for transcribing audio directories or manifests [examples/asr/transcribe_speech.py:46-104](). It supports CTC, RNN-T, and Hybrid models [examples/asr/transcribe_speech.py:25-26](). Key features include:
*   **Automatic Device Selection**: Automatically detects CUDA, MPS (Apple Silicon), or CPU based on availability [nemo/collections/asr/parts/utils/transcribe_utils.py:73-100]().
*   **Manifest Presorting**: Sorts the manifest by audio duration (`presort_manifest=True`) to minimize padding within batches and improve throughput [examples/asr/transcribe_speech.py:132-132]().
*   **Timestamp Extraction**: Supports extracting word, character, or segment-level timestamps for compatible models [examples/asr/transcribe_speech.py:55-60]().
*   **RTFx Measurement**: Calculates the Real-Time Factor (RTFx) to measure processing efficiency via `SimpleTimer` [examples/asr/transcribe_speech.py:44-44](), [examples/asr/transcribe_speech.py:80-80]().

### Parallel Transcription
For large-scale datasets, distributed inference scripts shard datasets across multiple GPUs using PyTorch Lightning's distributed strategies while leveraging the underlying `TranscriptionConfig` [examples/asr/transcribe_speech.py:117-180]().

### Buffered RNN-T Inference
For streaming-ready models (such as those using `CacheAwareStreamingConfig` [nemo/collections/asr/modules/transformer_encoder.py:26-26]()), NeMo provides buffered inference utilities. The function `get_buffered_pred_feat_rnnt` [nemo/collections/asr/parts/utils/transcribe_utils.py:121-131]() processes audio in chunks while maintaining hidden states and encoder context via `FrameBatchASR` [nemo/collections/asr/parts/utils/transcribe_utils.py:30-30](), [nemo/collections/asr/parts/utils/transcribe_utils.py:171-180]().

**Transcription Pipeline Architecture**
```mermaid
graph TD
    "UserConfig[TranscriptionConfig]" --> "setupModel[nemo.collections.asr.parts.utils.transcribe_utils.setup_model]"
    "UserConfig[TranscriptionConfig]" --> "prepareAudio[nemo.collections.asr.parts.utils.transcribe_utils.prepare_audio_data]"
    "prepareAudio[nemo.collections.asr.parts.utils.transcribe_utils.prepare_audio_data]" --> "DataLoader[torch.utils.data.DataLoader]"
    "DataLoader[torch.utils.data.DataLoader]" --> "ModelTranscribe[ASRModel.transcribe]"
    
    subgraph "Execution Subsystem"
        "ModelTranscribe[ASRModel.transcribe]" --> "getDevice[nemo.collections.asr.parts.utils.transcribe_utils.get_inference_device]"
        "ModelTranscribe[ASRModel.transcribe]" --> "getDtype[nemo.collections.asr.parts.utils.transcribe_utils.get_inference_dtype]"
        "ModelTranscribe[ASRModel.transcribe]" --> "ForwardPass[ASRModel.forward]"
    end
    
    "ForwardPass[ASRModel.forward]" --> "writeTrans[nemo.collections.asr.parts.utils.transcribe_utils.write_transcription]"
    "writeTrans[nemo.collections.asr.parts.utils.transcribe_utils.write_transcription]" --> "OutputManifest[JSONL_File]"
```
*Title: Transcription Pipeline Code Entity Mapping*

Sources: [examples/asr/transcribe_speech.py:25-180](); [nemo/collections/asr/parts/utils/transcribe_utils.py:30-180](); [nemo/collections/asr/modules/transformer_encoder.py:26-26]().

---

## ASR Evaluator Tool

The ASR Evaluator tool performs detailed error analysis beyond global Word Error Rate (WER) by computing metrics sliced by manifest metadata keys (such as speaker gender, dialect, or audio duration).

### Core Functions and Data Flow
*   **cal_write_wer**: Computes WER/CER and writes predictions to a JSON output manifest [nemo/collections/asr/parts/utils/eval_utils.py:31-31]().
*   **cal_target_metadata_wer**: Aggregates metrics based on specified metadata tags [tools/asr_evaluator/asr_evaluator.py]().
*   **run_asr_inference**: Selects between `offline`, `chunked`, or `offline_by_chunked` modes based on architecture constraints [tools/asr_evaluator/utils.py:37-82]().

Sources: [nemo/collections/asr/parts/utils/eval_utils.py:31-31](); [tools/asr_evaluator/asr_evaluator.py](); [tools/asr_evaluator/utils.py:37-156]().

---

## Language Modeling and Decoding

NeMo supports multiple levels of Language Model (LM) integration to improve decoding accuracy.

### N-gram LM Shallow Fusion
Shallow fusion integrates an N-gram LM directly into beam search decoding for both CTC and RNN-T models:
*   **CTC Beam Search**: Utilizes Flashlight or OpenSeq2Seq decoders installed via `install_beamsearch_decoders.sh` [scripts/asr_language_modeling/ngram_lm/install_beamsearch_decoders.sh:1-17]().
*   **RNN-T Beam Search**: Incorporates LM scores via `RNNTDecodingConfig` [examples/asr/asr_chunked_inference/rnnt/speech_to_text_buffered_infer_rnnt.py:131-131]().

### WFST and Neural Rescoring
*   **WFST Decoding**: Supported primarily for CTC models via OpenGRM integration [scripts/installers/install_opengrm.sh:1-15]().
*   **Neural Rescorer**: A multi-pass approach where first-pass $N$-best hypotheses are reranked by a neural language model [examples/asr/speech_to_text_eval.py:86-110]().

Sources: [scripts/asr_language_modeling/ngram_lm/install_beamsearch_decoders.sh:1-69](); [examples/asr/asr_chunked_inference/rnnt/speech_to_text_buffered_infer_rnnt.py:70-85](); [scripts/installers/install_opengrm.sh:1-15]().

---

## Model Export (ONNX, TorchScript, and TensorRT)

Models implement the `Exportable` interface [nemo/core/classes/exportable.py:39-40]() to support deployment through NVIDIA Riva, ONNX Runtime, or TensorRT.

### ONNX and TorchScript Export
The `export()` method [nemo/core/classes/exportable.py:60-73]() handles conversion to `.onnx` or `.ts` formats. For encoder-decoder models like RNN-T, subnets are exported separately [nemo/core/classes/exportable.py:114-117](), [tests/collections/asr/test_asr_exportables.py:135-153](). Dynamic shapes are derived using `get_dynamic_axes` [nemo/core/classes/exportable.py:22-22](), [nemo/core/classes/exportable.py:92-96]().

For offline Transformer encoders, export uses scaled dot-product attention [docs/source/asr/inference.rst:27-51](), tested across positional encoding strategies in `test_transformer_onnx_parity` [tests/collections/asr/test_transformer_encoder_export.py:16-18]().

### Torch-TensorRT Compilation
Standalone TensorRT plans can be compiled directly from NeMo checkpoints using `examples/asr/export/build_torch_trt_encoder.py` [examples/asr/export/build_torch_trt_encoder.py:1-128]() without generating an intermediate ONNX file [examples/asr/export/README_torch_tensorrt.md:3-4](). The script wraps the encoder via `EncoderExport` [examples/asr/export/build_torch_trt_encoder.py:12-24](), captures the graph with `torch.export.export` in `capture_encoder` [examples/asr/export/build_torch_trt_encoder.py:25-51](), and converts it to a serialized engine using `torch_tensorrt.dynamo.convert_exported_program_to_serialized_trt_engine` with TF32 disabled [examples/asr/export/build_torch_trt_encoder.py:53-88]().

**ASR Model Export Hierarchy**
```mermaid
graph TD
    "Exportable[nemo.core.classes.exportable.Exportable]" --> "ASRModel[nemo.collections.asr.models.asr_model.ASRModel]"
    "ASRModel[nemo.collections.asr.models.asr_model.ASRModel]" --> "EncDecCTCModel[nemo.collections.asr.models.EncDecCTCModel]"
    "ASRModel[nemo.collections.asr.models.asr_model.ASRModel]" --> "EncDecRNNTModel[nemo.collections.asr.models.EncDecRNNTModel]"
    "ASRModel[nemo.collections.asr.models.asr_model.ASRModel]" --> "TransformerEncoder[nemo.collections.asr.modules.transformer_encoder.TransformerEncoder]"
    
    subgraph "Export Subsystem"
        "TransformerEncoder[nemo.collections.asr.modules.transformer_encoder.TransformerEncoder]" -- "forward_for_export()" --> "EncoderExport[examples.asr.export.build_torch_trt_encoder.EncoderExport]"
        "EncoderExport[examples.asr.export.build_torch_trt_encoder.EncoderExport]" -- "torch.export.export()" --> "ExportedProgram[torch.export.ExportedProgram]"
        "ExportedProgram[torch.export.ExportedProgram]" -- "convert_exported_program_to_serialized_trt_engine()" --> "TRTEngine[.plan]"
    end
```
*Title: ASR Model Export to TensorRT Plan Code Entity Mapping*

Sources: [nemo/core/classes/exportable.py:39-136](); [docs/source/asr/inference.rst:27-72](); [tests/collections/asr/test_transformer_encoder_export.py:16-95](); [examples/asr/export/build_torch_trt_encoder.py:1-128](); [examples/asr/export/README_torch_tensorrt.md:1-22]().

---

## Nightly Model-Support End-to-End Tests

NeMo maintains automated nightly functional tests to verify checkpoint compatibility, training steps, and inference behavior across released model families (such as Canary and Magpie TTS) [tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py:16-144](), [tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py:16-168](). These tests ensure that restored checkpoints maintain valid sizing, token embedding alignments, and valid forward/training step outputs.

Sources: [tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py:16-144](); [tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py:16-168](); [tests/collections/common/test_nightly_model_support.py:16-138]().

---

# Page: Text-to-Speech (TTS)

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tts/easy_magpietts.py](examples/tts/easy_magpietts.py)
- [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py](nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py)
- [nemo/collections/tts/models/easy_magpietts.py](nemo/collections/tts/models/easy_magpietts.py)
- [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py](nemo/collections/tts/models/easy_magpietts_cfg_distillation.py)
- [nemo/collections/tts/models/easy_magpietts_inference.py](nemo/collections/tts/models/easy_magpietts_inference.py)
- [nemo/collections/tts/models/easy_magpietts_preference_optimization.py](nemo/collections/tts/models/easy_magpietts_preference_optimization.py)
- [nemo/collections/tts/models/fastpitch.py](nemo/collections/tts/models/fastpitch.py)
- [nemo/collections/tts/modules/utmosv2.py](nemo/collections/tts/modules/utmosv2.py)
- [nemo/collections/tts/parts/utils/reward_asr.py](nemo/collections/tts/parts/utils/reward_asr.py)
- [scripts/tts/reward_asr_worker.py](scripts/tts/reward_asr_worker.py)
- [tests/collections/tts/data/test_magpietts_dataset_lhotse.py](tests/collections/tts/data/test_magpietts_dataset_lhotse.py)
- [tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh](tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh)

</details>



## Purpose and Scope

The NeMo Text-to-Speech (TTS) collection provides a modular, production-ready framework for synthesizing natural-sounding speech from text. The system is organized into cascaded pipelines—comprising text analysis, acoustic models (spectrogram generators), and vocoders—as well as modern decoder-only and encoder-decoder autoregressive architectures like **MagpieTTS** and **EasyMagpieTTS** [nemo/collections/tts/models/easy_magpietts.py:109-116](). 

This page serves as a high-level parent overview of the TTS collection. For deep technical details, implementation specifics, and configuration schemas, refer to the child pages:
- [FastPitch Acoustic Model](#4.1)
- [MagpieTTS and EasyMagpieTTS Models](#4.2)
- [HifiGAN Vocoder and Audio Codec](#4.3)
- [TTS Tokenization, G2P and Datasets](#4.4)

---

## System Architecture Overview

The NeMo TTS pipeline bridges natural language text inputs to high-fidelity audio waveforms via intermediate linguistic representations, acoustic generators, and neural vocoders or audio codecs.

### From Text to Audio: Pipeline Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Text["RawTextString"]
        Tokens["TokenizedSequence"]
    end

    subgraph "Acoustic Modeling Space"
        G2P["EnglishG2p / setup_tokenizers"]
        AM["FastPitchModel / EasyMagpieTTSModel"]
        Spec["MelSpectrogram / AudioCodes"]
    end

    subgraph "Vocoding Space"
        VC["HifiGanModel / AudioCodecModel"]
        Audio["PCMAudioWaveform"]
    end

    Text -->|[nemo/collections/tts/models/fastpitch.py:90-97]()| G2P
    G2P -->|[nemo/collections/tts/models/fastpitch.py:115-119]()| Tokens
    Tokens -->|[nemo/collections/tts/models/easy_magpietts.py:109-116]()| AM
    AM -->|[nemo/collections/tts/models/base.py:29-30]()| Spec
    Spec -->|[nemo/collections/tts/models/hifigan.py:58-60]()| VC
    VC --> Audio
```
**Sources:** [nemo/collections/tts/models/base.py:29-30](), [nemo/collections/tts/models/easy_magpietts.py:109-116](), [nemo/collections/tts/models/fastpitch.py:90-119](), [nemo/collections/tts/models/hifigan.py:58-60]()

---

## Acoustic Models and LLM Synthesizers

The collection supports both traditional feed-forward parallel spectrogram generators and state-of-the-art autoregressive token-based models.

### FastPitch
`FastPitchModel` is a non-autoregressive feed-forward transformer that predicts fundamental frequency (pitch), duration, and energy to generate mel-spectrograms in parallel [nemo/collections/tts/models/fastpitch.py:85-86](). It supports alignment learning via `AlignmentEncoder` and `ForwardSumLoss` [nemo/collections/tts/models/fastpitch.py:99-144]().
* **For details, see [FastPitch Acoustic Model](#4.1)**.

### MagpieTTS and EasyMagpieTTS
`EasyMagpieTTSModel` and its variants (`EasyMagpieCFGDistillation`, `EasyMagpieTTSModelOnlinePO`) operate directly on discrete audio codebooks produced by `AudioCodecModel` [nemo/collections/tts/models/easy_magpietts.py:109-116](), [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-123](). They support multi-mode streaming, classifier-free guidance (CFG) distillation, and online preference optimization using group-relative policy optimization (GRPO / DR-GRPO) with configurable ASR rewards (`RewardASRRouter`) and subjective quality estimators (`UTMOSv2Calculator`) [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-157](), [nemo/collections/tts/modules/utmosv2.py:41-81]().
* **For details, see [MagpieTTS and EasyMagpieTTS Models](#4.2)**.

### Code Entity Mapping: Training Modes and Optimization
```mermaid
graph LR
    subgraph "Execution Config"
        Mode["EasyMagpieTTSModel / OnlinePO / CFGDistillation"]
    end

    subgraph "Core Modules"
        Inference["EasyMagpieTTSInferenceModel"]
        RewardRouter["RewardASRRouter"]
        UTMOS["UTMOSv2Calculator"]
    end

    subgraph "Optimization Execution"
        TrainStep["training_step / process_batch"]
        LossFn["CrossEntropyLoss / KLDivergenceLoss"]
    end

    Mode -->|[nemo/collections/tts/models/easy_magpietts.py:109-116]()| Inference
    Mode -->|[nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-157]()| RewardRouter
    Mode -->|[nemo/collections/tts/models/easy_magpietts.py:58-63]()| UTMOS
    Inference -->|[nemo/collections/tts/models/easy_magpietts.py:70-106]()| TrainStep
    TrainStep -->|[nemo/collections/tts/models/easy_magpietts.py:131-132]()| LossFn
```
**Sources:** [nemo/collections/tts/models/easy_magpietts.py:58-132](), [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-157](), [nemo/collections/tts/modules/utmosv2.py:41-81]()

---

## Vocoders and Audio Codecs

Vocoders and audio codecs map intermediate spectral or discrete token representations back into high-fidelity temporal audio waveforms.

* **HiFi-GAN (`HifiGanModel`)**: GAN-based vocoder utilizing a generator combined with `MultiPeriodDiscriminator` (MPD) and `MultiScaleDiscriminator` (MSD) for robust adversarial training.
* **Audio Codec (`AudioCodecModel`)**: Encodes and decodes audio using residual vector quantization (RVQ), serving as the tokenization backbone for `MagpieTTS` models [nemo/collections/tts/models/easy_magpietts_inference.py:37-39]().
* **For details, see [HifiGAN Vocoder and Audio Codec](#4.3)**.

**Sources:** [nemo/collections/tts/models/easy_magpietts_inference.py:37-39]()

---

## Tokenization, G2P and Datasets

Text preprocessing, grapheme-to-phoneme conversion, and data loading pipelines are integrated across the collection to support multilingual corpora and multi-turn dialogues.

* **Tokenizers & G2P**: Supports character, IPA, and ARPABET tokenizers via `setup_tokenizers` and pluggable G2P models [nemo/collections/tts/data/text_to_speech_dataset_lhotse.py:36]().
* **Datasets**: Implements `TextToSpeechDataset` for acoustic models and Lhotse-backed dataset classes (`MagpieTTSLhotseDataset`, `MagpieTTSLhotseMultiturnDataset`) for single-turn and multi-turn conversational synthesis [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82-140]().
* **For details, see [TTS Tokenization, G2P and Datasets](#4.4)**.

**Sources:** [nemo/collections/tts/data/text_to_speech_dataset_lhotse.py:36](), [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82-140]()

---

## Child Pages
* [FastPitch Acoustic Model](#4.1) — Covers `FastPitchModel` architecture, `TemporalPredictor`, `AlignmentEncoder`, alignment learning losses, multi-speaker conditioning, and `AlignerModel`.
* [MagpieTTS and EasyMagpieTTS Models](#4.2) — Covers MagpieTTS models, encoder-decoder and decoder-only variants, training modes, streaming generation, CFG distillation, online preference optimization (GRPO/DR-GRPO) with ASR/UTMOSv2 rewards, and multi-turn Lhotse datasets.
  * [Magpie Inference, Evaluation and Comparison Reporting](#4.2.1) — Covers inference configuration, evaluation scripts, metrics (CER/WER, SSIM, UTMOSv2, FCD), and reporting pipelines.
  * [EasyMagpie vLLM-Omni Serving Tool](#4.2.2) — Covers the two-stage streaming TTS deployment stack and vLLM integration.
* [HifiGAN Vocoder and Audio Codec](#4.3) — Covers `HifiGanModel`, MPD/MSD discriminators, GAN training, `AudioCodecModel` with residual vector quantization, and codec losses.
* [TTS Tokenization, G2P and Datasets](#4.4) — Covers TTS tokenizers, G2P models, pronunciation dictionaries, `TextToSpeechDataset`, and language-specific dataset handling.

---

# Page: FastPitch Acoustic Model

# FastPitch Acoustic Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tts/conf/aligner.yaml](examples/tts/conf/aligner.yaml)
- [nemo/collections/tts/models/aligner.py](nemo/collections/tts/models/aligner.py)
- [nemo/collections/tts/models/fastpitch.py](nemo/collections/tts/models/fastpitch.py)
- [nemo/collections/tts/models/fastpitch_ssl.py](nemo/collections/tts/models/fastpitch_ssl.py)

</details>



FastPitch is a non-autoregressive text-to-speech model that generates mel-spectrograms from text. It utilizes a Transformer-based architecture to predict duration, pitch, and energy for each input token, enabling fast and high-quality speech synthesis with explicit control over prosody [nemo/collections/tts/models/fastpitch.py:85-86]().

## Architecture Overview

The core of the model is the `FastPitchModule`, which orchestrates the flow between the text encoder, the prosody predictors, and the spectrogram decoder [nemo/collections/tts/models/fastpitch.py:100-153]().

### Core Components
*   **Encoder/Decoder**: Implemented using feed-forward transformer layers. These modules consist of multi-head attention layers followed by position-wise convolutional feed-forward networks [nemo/collections/tts/models/fastpitch.py:146-147]().
*   **TemporalPredictor**: A module used to predict scalar values per temporal location, specifically used for duration, pitch, and energy prediction.
*   **AlignmentEncoder**: Responsible for learning the mapping between text tokens and audio frames during training [nemo/collections/tts/models/aligner.py:48-75]().
*   **Length Regulator**: Expands text-side representations to the frame-side based on predicted or ground-truth durations.

### Natural Language to Code Entity Space: Architecture
The following diagram maps high-level FastPitch components to their specific class implementations within the NeMo Speech collection.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Text Input"]
        B["Prosody Control"]
        C["Alignment Learning"]
        D["Spectrogram Output"]
    end

    subgraph "Code Entity Space"
        A --> E["FastPitchModel"]
        B --> F["TemporalPredictor"]
        C --> G["AlignmentEncoder"]
        E --> H["FastPitchModule"]
        F --> H
        G --> H
        H --> I["OutputFFT"]
        I --> D
    end
```
**Sources:** [nemo/collections/tts/models/fastpitch.py:85-153](), [nemo/collections/tts/models/aligner.py:48-75]().

## Data Flow and Alignment Learning

FastPitch in NeMo supports integrated alignment learning, removing the need for external aligners like MFA when `learn_alignment=True` [nemo/collections/tts/models/fastpitch.py:99-144]().

1.  **Text Encoding**: Text is tokenized and passed through the input transformer [nemo/collections/tts/models/fastpitch.py:146-146]().
2.  **Alignment**: The `AlignmentEncoder` computes a soft attention matrix between the encoded text and the target mel-spectrogram [nemo/collections/tts/models/aligner.py:113-120]().
3.  **Duration Extraction**: Hard durations are extracted from the soft attention using binarization helpers [nemo/collections/tts/models/aligner.py:130-132]().
4.  **Length Regulation**: The encoded text is repeated according to these durations to match the mel-spectrogram length.
5.  **Prosody Injection**: Predicted or ground-truth pitch and energy are added to the expanded representations.
6.  **Decoding**: The output transformer converts the final representations into the output mel-spectrogram [nemo/collections/tts/models/fastpitch.py:147-147]().

### Integrated Alignment Training
The model uses two primary losses for alignment within `AlignerModel` and `FastPitchModel`:
*   **ForwardSumLoss**: Maximizes the log-likelihood of all possible monotonic alignments [nemo/collections/tts/models/aligner.py:77-127]().
*   **BinLoss**: Encourages the soft attention to become sharp or binary [nemo/collections/tts/models/aligner.py:78-132]().

```mermaid
sequenceDiagram
    participant D as TTSDataset
    participant E as FastPitchModel
    participant A as AlignmentEncoder
    participant L as ForwardSumLoss
    
    D->>E: Tokens
    D->>A: Mel Spectrogram
    E->>A: Text Latents
    A->>L: attn_logprob
    Note over A,L: Computes Monotonic Alignment
```
**Sources:** [nemo/collections/tts/models/fastpitch.py:138-143](), [nemo/collections/tts/models/aligner.py:77-135]().

## Multi-Speaker Conditioning

FastPitch supports multi-speaker synthesis through a `speaker_encoder` module [nemo/collections/tts/models/fastpitch.py:150-150](). Speaker embeddings can be injected into multiple parts of the network by checking configuration flags:
*   **Encoder**: Added to text embeddings if `n_speakers > 1` [nemo/collections/tts/models/fastpitch.py:156-156]().
*   **Prosody Predictors**: Conditioned via speaker embedding configuration when `speaker_emb_condition_prosody` is enabled [nemo/collections/tts/models/fastpitch.py:157-157]().
*   **Decoder**: Injected before spectrogram generation if `speaker_emb_condition_decoder` is true [nemo/collections/tts/models/fastpitch.py:158-158]().

**Sources:** [nemo/collections/tts/models/fastpitch.py:150-158]().

## FastPitch-SSL

`FastPitchModel_SSL` extends the FastPitch architecture to generate mel-spectrograms from content and speaker embeddings obtained from an SSL disentangler [nemo/collections/tts/models/fastpitch_ssl.py:37-42](). This model can be used for voice conversion by swapping the speaker embedding of a source utterance with that of a target speaker [nemo/collections/tts/models/fastpitch_ssl.py:37-42]().

*   **Content and Speaker Projections**: Uses linear layers to project input content and speaker embeddings into matching dimensions [nemo/collections/tts/models/fastpitch_ssl.py:91-92]().
*   **FastPitchSSLModule**: Combines input/output FFT blocks, duration predictors, and pitch conditioning to yield the final spectrogram without requiring text tokens [nemo/collections/tts/models/fastpitch_ssl.py:100-108]().

**Sources:** [nemo/collections/tts/models/fastpitch_ssl.py:37-112]().

## AlignerModel

The `AlignerModel` class is a standalone version of the alignment logic used to learn alignments between mel-spectrograms and text [nemo/collections/tts/models/aligner.py:48-49]().

| Function / Component | Role | Source |
| :--- | :--- | :--- |
| `AlignmentEncoder` | Computes soft attention and log probabilities between queries and keys | [nemo/collections/tts/models/aligner.py:75-115]() |
| `ForwardSumLoss` | Computes the connectionist temporal classification style forward-sum alignment loss | [nemo/collections/tts/models/aligner.py:77-127]() |
| `BinLoss` | Encourages crisp binarization of soft attention weights | [nemo/collections/tts/models/aligner.py:78-132]() |

**Sources:** [nemo/collections/tts/models/aligner.py:48-136](), [examples/tts/conf/aligner.yaml:135-140]().

## Key Implementation Details

### FastPitchModel Class
The main entry point for training and inference, inheriting from `SpectrogramGenerator`, `Exportable`, and `FastPitchAdapterModelMixin` [nemo/collections/tts/models/fastpitch.py:85-85]().

*   **`__init__`**: Initializes loss functions (`MelLoss`, `PitchLoss`, `DurationLoss`, `EnergyLoss`) and sub-modules like the aligner, preprocessor, and input/output FFT blocks [nemo/collections/tts/models/fastpitch.py:133-153]().
*   **`forward`**: Orchestrates the prediction and regulation flow.

### Natural Language to Code Entity Space: Training & Inference
```mermaid
graph LR
    subgraph "Training Pipeline"
        T[Text] --> TOK[EnglishPhonemesTokenizer]
        TOK --> FP[FastPitchModel]
        FP --> AS[AlignmentEncoder]
        AS --> FSL[ForwardSumLoss]
    end

    subgraph "Inference Pipeline"
        FP_INF[FastPitchModel] --> RL[regulate_len]
        RL --> DEC[OutputFFT]
        DEC --> MEL[MelSpectrogram]
    end
```
**Sources:** [nemo/collections/tts/models/fastpitch.py:85-153](), [nemo/collections/tts/models/aligner.py:48-125]().

---

# Page: MagpieTTS and EasyMagpieTTS Models

# MagpieTTS and EasyMagpieTTS Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tts/easy_magpietts.py](examples/tts/easy_magpietts.py)
- [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py](nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py)
- [nemo/collections/tts/models/easy_magpietts.py](nemo/collections/tts/models/easy_magpietts.py)
- [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py](nemo/collections/tts/models/easy_magpietts_cfg_distillation.py)
- [nemo/collections/tts/models/easy_magpietts_inference.py](nemo/collections/tts/models/easy_magpietts_inference.py)
- [nemo/collections/tts/models/easy_magpietts_preference_optimization.py](nemo/collections/tts/models/easy_magpietts_preference_optimization.py)
- [nemo/collections/tts/models/magpietts.py](nemo/collections/tts/models/magpietts.py)
- [nemo/collections/tts/models/magpietts_cfg_distillation.py](nemo/collections/tts/models/magpietts_cfg_distillation.py)
- [nemo/collections/tts/modules/easy_magpietts_cfg_distillation/__init__.py](nemo/collections/tts/modules/easy_magpietts_cfg_distillation/__init__.py)
- [nemo/collections/tts/modules/easy_magpietts_cfg_distillation/distillation_types.py](nemo/collections/tts/modules/easy_magpietts_cfg_distillation/distillation_types.py)
- [nemo/collections/tts/modules/easy_magpietts_cfg_distillation/logging_keys.py](nemo/collections/tts/modules/easy_magpietts_cfg_distillation/logging_keys.py)
- [nemo/collections/tts/modules/easy_magpietts_cfg_distillation/rollout_rejection.py](nemo/collections/tts/modules/easy_magpietts_cfg_distillation/rollout_rejection.py)
- [nemo/collections/tts/modules/easy_magpietts_cfg_distillation/teacher_inference_engine.py](nemo/collections/tts/modules/easy_magpietts_cfg_distillation/teacher_inference_engine.py)
- [nemo/collections/tts/modules/easy_magpietts_cfg_distillation/teacher_streaming_state.py](nemo/collections/tts/modules/easy_magpietts_cfg_distillation/teacher_streaming_state.py)
- [nemo/collections/tts/modules/easy_magpietts_cfg_distillation/validation_inference_engine.py](nemo/collections/tts/modules/easy_magpietts_cfg_distillation/validation_inference_engine.py)
- [nemo/collections/tts/modules/easy_magpietts_cfg_distillation/validation_metrics.py](nemo/collections/tts/modules/easy_magpietts_cfg_distillation/validation_metrics.py)
- [nemo/collections/tts/modules/magpietts_modules.py](nemo/collections/tts/modules/magpietts_modules.py)
- [nemo/collections/tts/modules/utmosv2.py](nemo/collections/tts/modules/utmosv2.py)
- [nemo/collections/tts/parts/utils/reward_asr.py](nemo/collections/tts/parts/utils/reward_asr.py)
- [scripts/tts/reward_asr_worker.py](scripts/tts/reward_asr_worker.py)
- [tests/collections/tts/data/test_magpietts_dataset_lhotse.py](tests/collections/tts/data/test_magpietts_dataset_lhotse.py)
- [tests/collections/tts/models/test_easy_magpietts.py](tests/collections/tts/models/test_easy_magpietts.py)
- [tests/collections/tts/modules/test_magpietts_modules.py](tests/collections/tts/modules/test_magpietts_modules.py)
- [tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh](tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh)

</details>



This parent page covers the MagpieTTS encoder-decoder models and EasyMagpieTTS decoder-only models. It outlines core architectural features including Mixture-of-Experts (MoE), frame stacking, local transformers, training modes, streaming generation, classifier-free guidance (CFG) distillation, online preference optimization (GRPO / DR-GRPO) using ASR and UTMOSv2 rewards, and multi-turn Lhotse data pipelines. 

For detailed inference scripts, evaluation tools, metrics (CER/WER, SSIM, UTMOSv2, FCD), and reporting pipelines, see [Magpie Inference, Evaluation and Comparison Reporting](#4.2.1). For production deployment, see [EasyMagpie vLLM-Omni Serving Tool](#4.2.2).

---

## 1. MagpieTTS Architecture and Core Logic

`MagpieTTSModel` [nemo/collections/tts/models/magpietts.py:71]() implements an encoder-decoder neural codec text-to-speech system. The text encoder processes phonemes or subword tokens using `transformer_2501` blocks [nemo/collections/tts/models/magpietts.py:44](), while the causal decoder autoregressively predicts discrete audio codec tokens derived from an `AudioCodecModel` [nemo/collections/tts/models/audio_codec.py:63]().

Key architectural features include:
- **Mixture-of-Experts (MoE)**: Scales model capacity in decoder FFN layers with auxiliary load-balancing losses [nemo/collections/tts/losses/moe_loss.py:27]().
- **Frame Stacking**: Reduces effective sequence length by grouping multiple codec frames per decoder step via `frame_stacking_factor` [nemo/collections/tts/models/magpietts.py:69]().
- **Local Transformers**: Local attention mechanisms that refine fine-grained acoustic details over codebook hierarchies.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Text / Phonemes"] --> B["Tokenization & Prompt Formatting"]
    end

    subgraph "Code Entity Space"
        B --> C["MagpieTTSLhotseDataset"]
        C --> D["MagpieTTSModel.forward()"]
        D --> E["Encoder (transformer_2501)"]
        E --> F["Decoder (MoE / Dense)"]
        F --> G["LocalTransformerHelper"]
        G --> H["CodecHelper.indices_to_audio()"]
    end

    subgraph "Audio Generation"
        H --> I["AudioCodecModel"]
        I --> J["Final Waveform (.wav)"]
    end

    style D stroke-width:2px
    style F stroke-width:2px
```
Sources: [nemo/collections/tts/models/magpietts.py:44-75](), [nemo/collections/tts/models/audio_codec.py:63-90](), [nemo/collections/tts/data/text_to_speech_dataset_lhotse.py:121-140]()

---

## 2. EasyMagpieTTS Decoder-Only Models and Training Modes

`EasyMagpieTTSModel` [nemo/collections/tts/models/easy_magpietts.py:109]() subclasses `EasyMagpieTTSInferenceModel` [nemo/collections/tts/models/easy_magpietts_inference.py:39]() to support training loops, custom loss weights, phoneme corruption, and validation metrics. 

Multi-mode training is governed by `TrainingMode` [nemo/collections/tts/models/easy_magpietts_inference.py:58](), which configures distinct text input modes (`full` vs `streaming`) and independent stream delays for phonemes and speech. During training, a mode is sampled per batch; during inference, a specific mode is selected [nemo/collections/tts/models/easy_magpietts_inference.py:58-80]().

```mermaid
graph TD
    subgraph "Training Workflow Space"
        A["EasyMagpieTTSModel.training_step()"] --> B["process_batch()"]
        B --> C["TrainingMode Configuration"]
        C --> D["Text Stream Delay"]
        C --> E["Speech Stream Delay"]
        B --> F["Cross-Entropy Codebook Loss"]
        B --> G["Phoneme Loss"]
        B --> H["Local Transformer Loss"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
```
Sources: [nemo/collections/tts/models/easy_magpietts.py:109-130](), [nemo/collections/tts/models/easy_magpietts_inference.py:58-80]()

---

## 3. Streaming Generation and Inference

Streaming inference is managed via `StreamingConfig` [nemo/collections/tts/models/easy_magpietts_inference.py:84]() and `StreamingState` [nemo/collections/tts/models/easy_magpietts_inference.py:120](). Autoregressive token generation processes through four discrete phases per batch item:
1. **Context Phase**: Processing conditioning audio/text codes.
2. **Prompt Phase**: Advancing through text tokens up to the phoneme delay threshold.
3. **Phoneme-only Phase**: Generating intermediate phoneme tokens prior to audio prediction.
4. **Audio Phase**: Jointly predicting phoneme and multi-codebook audio tokens.

Sources: [nemo/collections/tts/models/easy_magpietts_inference.py:84-167]()

---

## 4. CFG Distillation

`EasyMagpieCFGDistillation` [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py:67]() implements classifier-free guidance (CFG) distillation to accelerate generation without runtime guidance overhead. It uses a `TeacherInferenceEngine` to generate rollouts with guidance scale `distillation_cfg_scale`, and minimizes distillation losses (`CodesCrossEntropyLoss`, `KLDivergenceLoss`, `NRMSELogitsLoss`) against a student model [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py:36-60]().

Sources: [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py:36-112]()

---

## 5. Online Preference Optimization (GRPO / DR-GRPO)

`EasyMagpieTTSModelOnlinePO` [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112]() implements online preference optimization (Group Relative Policy Optimization / Diversity-Reward GRPO). 

The training pipeline:
1. Samples multiple audio generations per prompt (`n_generations_per_item`) [tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh:46]().
2. Computes rewards using `RewardASRRouter` (supporting NeMo ASR and Whisper backends) [nemo/collections/tts/parts/utils/reward_asr.py:59]() combined with UTMOSv2 subjective quality scoring (`UTMOSv2Calculator`) [nemo/collections/tts/modules/utmosv2.py:41]() and Character Error Rate (CER) / SSIM metrics [tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh:61]().
3. Computes group-normalized policy advantages.
4. Optimizes policy trajectories via teacher-forced forward passes on generated audio and phoneme tokens [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-122]().

```mermaid
graph TD
    subgraph "Preference Optimization Space"
        A["EasyMagpieTTSModelOnlinePO"] --> B["Generate Multiple Rollouts"]
        B --> C["RewardASRRouter Transcribe"]
        B --> D["UTMOSv2Calculator MOS Score"]
        C --> E["CER / WER Advantage Calculation"]
        D --> F["MOS Quality Advantage Calculation"]
        E --> G["Compute Group-Normalized Advantages"]
        F --> G
        G --> H["Policy Gradient Optimization"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
```
Sources: [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-156](), [nemo/collections/tts/parts/utils/reward_asr.py:59-105](), [nemo/collections/tts/modules/utmosv2.py:41-82]()

---

## 6. Multi-Turn Lhotse Datasets

`MagpieTTSLhotseMultiturnDataset` [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82]() processes multi-turn dialogue Lhotse `CutSet` objects containing alternating user and assistant turns. It extracts precomputed audio codes or raw waveforms, tokenizes transcripts and phoneme spans, and handles dynamic context duration slicing, volume normalization, and text remapping [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82-140]().

Sources: [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82-140]()

---

## 7. Related Topics

For further details on running inference, evaluation suites, automated reporting, and model serving:
- For model loading, evaluation configs, metrics (CER/WER, SSIM, UTMOSv2, FCD), and reporting pipelines, see [Magpie Inference, Evaluation and Comparison Reporting](#4.2.1).
- For production-ready two-stage streaming deployment, see [EasyMagpie vLLM-Omni Serving Tool](#4.2.2).

---

# Page: Magpie Inference, Evaluation and Comparison Reporting

# Magpie Inference, Evaluation and Comparison Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tts/magpietts.rst](docs/source/tts/magpietts.rst)
- [examples/tts/evalset_config.json](examples/tts/evalset_config.json)
- [examples/tts/magpietts_inference.py](examples/tts/magpietts_inference.py)
- [nemo/collections/tts/data/text_to_speech_dataset.py](nemo/collections/tts/data/text_to_speech_dataset.py)
- [nemo/collections/tts/modules/magpietts_inference/__init__.py](nemo/collections/tts/modules/magpietts_inference/__init__.py)
- [nemo/collections/tts/modules/magpietts_inference/evaluate_generated_audio.py](nemo/collections/tts/modules/magpietts_inference/evaluate_generated_audio.py)
- [nemo/collections/tts/modules/magpietts_inference/evaluation.py](nemo/collections/tts/modules/magpietts_inference/evaluation.py)
- [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py](nemo/collections/tts/modules/magpietts_inference/evaluation_config.py)
- [nemo/collections/tts/modules/magpietts_inference/inference.py](nemo/collections/tts/modules/magpietts_inference/inference.py)
- [nemo/collections/tts/modules/magpietts_inference/utils.py](nemo/collections/tts/modules/magpietts_inference/utils.py)
- [scripts/tts_comparison_report/reporting/components/boxplots.py](scripts/tts_comparison_report/reporting/components/boxplots.py)
- [scripts/tts_comparison_report/reporting/components/stat_tests.py](scripts/tts_comparison_report/reporting/components/stat_tests.py)
- [scripts/tts_comparison_report/reporting/constants.py](scripts/tts_comparison_report/reporting/constants.py)
- [scripts/tts_comparison_report/reporting/metrics/registry.py](scripts/tts_comparison_report/reporting/metrics/registry.py)
- [scripts/tts_comparison_report/reporting/metrics/specs.py](scripts/tts_comparison_report/reporting/metrics/specs.py)
- [scripts/tts_comparison_report/reporting/models.py](scripts/tts_comparison_report/reporting/models.py)
- [scripts/tts_comparison_report/reporting/storage.py](scripts/tts_comparison_report/reporting/storage.py)
- [tests/collections/tts/models/test_easy_magpietts_do_tts.py](tests/collections/tts/models/test_easy_magpietts_do_tts.py)
- [tests/collections/tts/modules/magpietts_inference/test_magpietts_inference.py](tests/collections/tts/modules/magpietts_inference/test_magpietts_inference.py)
- [tests/collections/tts/modules/magpietts_inference/test_precomputed_context_config.py](tests/collections/tts/modules/magpietts_inference/test_precomputed_context_config.py)

</details>



This page covers the inference, evaluation, and comparison reporting infrastructure for Magpie-TTS and EasyMagpie-TTS models within the NVIDIA NeMo Speech codebase. This includes model loading configuration (`nemo/collections/tts/modules/magpietts_inference/utils.py`), inference execution scripts (`examples/tts/magpietts_inference.py`), evaluation configuration and metrics calculation (`nemo/collections/tts/modules/magpietts_inference/evaluation_config.py`), and the automated comparison reporting pipeline (`scripts/tts_comparison_report`).

---

## 1. Model Loading and Inference Pipeline

The inference pipeline handles loading model checkpoints or NeMo archives, configuring inference parameters, and executing batch text-to-speech generation. 

### Model Loading Configuration

The `ModelLoadConfig` dataclass defines all parameters required to instantiate and configure a MagpieTTS or EasyMagpieTTS model from disk [nemo/collections/tts/modules/magpietts_inference/utils.py:133-157](). It supports two distinct loading modes:
1. **Checkpoint Mode**: Requires both `hparams_file` and `checkpoint_file` paths.
2. **NeMo Archive Mode**: Requires a single `.nemo` archive file (`nemo_file`).

```python
@dataclass
class ModelLoadConfig:
    hparams_file: Optional[str] = None
    checkpoint_file: Optional[str] = None
    nemo_file: Optional[str] = None
    codecmodel_path: Optional[str] = None
    legacy_codebooks: bool = False
    legacy_text_conditioning: bool = False
    hparams_from_wandb: bool = False
    phoneme_tokenizer_path: Optional[str] = None
    disable_cas_for_context_text: bool = False
```
[nemo/collections/tts/modules/magpietts_inference/utils.py:133-157]()

The validation logic ensures that either the checkpoint pair or the `.nemo` archive is explicitly specified [nemo/collections/tts/modules/magpietts_inference/utils.py:158-164]().

### Inference CLI Script and Runners

The entry point script `examples/tts/magpietts_inference.py` provides a Command Line Interface (CLI) supporting both encoder-decoder `MagpieTTS` and decoder-only `EasyMagpieTTS` models [examples/tts/magpietts_inference.py:16-55](). Model-specific behaviors (such as dataset construction and inference loops) are decoupled into dedicated runner classes like `MagpieInferenceRunner` and `EasyMagpieInferenceRunner` [nemo/collections/tts/modules/magpietts_inference/utils.py:44-52]() to avoid conditional branching in the main loop.

The core execution function `run_inference_and_evaluation` manages dataset iteration, repeat loops for confidence interval estimation, and distributed rank synchronization [examples/tts/magpietts_inference.py:106-171]().

### Diagram: Magpie Inference Data Flow

```mermaid
graph TD
    CLI["examples/tts/magpietts_inference.py"] --> Config["ModelLoadConfig"]
    Config --> Loader["load_magpie_model / load_easy_magpie_model"]
    Loader --> Runner["MagpieInferenceRunner / EasyMagpieInferenceRunner"]
    Runner --> Inference["BaseInferenceRunner.run_inference"]
    Inference --> Eval["evaluate_generated_audio_dir"]
    Eval --> Metrics["CSV & JSON Metrics Output"]

    sub_utils["nemo/collections/tts/modules/magpietts_inference/utils.py"]
    sub_inf["nemo/collections/tts/modules/magpietts_inference/inference.py"]
```
**Sources:** `examples/tts/magpietts_inference.py:106-171`, `nemo/collections/tts/modules/magpietts_inference/utils.py:133-164`

---

## 2. Evaluation Configuration and Generated Audio Metrics

Evaluation of generated audio compares predicted outputs against reference ground-truth audio and transcripts.

### Evaluation Configuration Schema

The `EvaluationConfig` dataclass specifies configuration options for automated speech recognition (ASR) transcription, speaker verification (SV), end-of-utterance (EoU) detection, and perceptual quality scoring [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:45-92]().

```python
@dataclass
class EvaluationConfig:
    sv_model: str = "titanet"
    asr_model_name: str = "nvidia/parakeet-tdt-1.1b"
    asr_model_type: str = "nemo"
    eou_model_name: str = "facebook/wav2vec2-base-960h"
    language: str = "en"
    with_utmosv2: bool = True
    with_fcd: bool = True
    codec_model_path: str = None
    with_prosody_metrics: bool = False
    prosody_model_size: str = "small"
    strip_text_annotations_for_metrics: bool = False
    device: str = "cuda"
    asr_batch_size: int = 32
    eou_batch_size: int = 32
```
[nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:78-92]()

### Per-Dataset Evaluation Validation

To prevent silent misconfigurations during dataset-specific overrides, `validate_evalset_entry` enforces strict typing on keys such as `language`, `asr_model`, `strip_text_annotations_for_metrics`, and `precomputed_context_audio_embedding_key` [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:94-114](). Recognized entry keys are strictly bounded by `EVALSET_ENTRY_KEYS` [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:32-42]().

### Evaluated Metrics

The evaluation suite computes several categories of metrics:
- **Text Accuracy**: Character Error Rate (CER) and Word Error Rate (WER) computed via ASR transcription of generated audio.
- **Acoustic Similarity**: Structural Similarity Index Measure (SSIM) computed between predicted audio and ground truth or context audio.
- **Perceptual Quality**: UTMOSv2 for Mean Opinion Score (MOS) prediction.
- **Distribution Distance**: Fréchet Codec Distance (FCD) computed using codec embeddings when `with_fcd` is enabled [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:57-60]().

**Sources:** `nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:32-114`

---

## 3. Comparison Reporting Pipeline

The reporting package located under `scripts/tts_comparison_report` aggregates benchmark evaluation outputs across multiple models, runs statistical significance tests, and generates comparative tables and box plots.

### Storage Backends

Artifact retrieval is abstracted through the `BaseStorage` interface, allowing reports to read from local paths or remote SFTP servers [scripts/tts_comparison_report/reporting/storage.py:25-95]().
- `LocalStorage`: Wraps standard `pathlib.Path` operations for local filesystem access [scripts/tts_comparison_report/reporting/storage.py:96-128]().
- `SFTPStorage`: Implements remote file stat, directory iteration, and file streaming using Paramiko SFTP clients [scripts/tts_comparison_report/reporting/storage.py:129-196]().

### Benchmarks and Metric Registries

The constant registry `BENCHMARK_META` lists supported benchmark names along with their target language codes [scripts/tts_comparison_report/reporting/constants.py:21-66](). Metrics shown in evaluation summaries and statistical analysis are defined via `MetricsRegistry` and `DistributionMetricsRegistry` [scripts/tts_comparison_report/reporting/metrics/registry.py:18-38](). Each metric specification dictates rounding rules, scaling multipliers, winner directionality (`lower_is_better`), and axis ranges for plots [scripts/tts_comparison_report/reporting/metrics/specs.py:19-56]().

### Statistical Testing

Statistical comparison between a baseline model and a candidate model uses the Mann-Whitney U test (`scipy.stats.mannwhitneyu`) implemented in `_run_single_stat_test` [scripts/tts_comparison_report/reporting/components/stat_tests.py:35-74]().

```python
def _run_single_stat_test(
    baseline: list[float],
    candidate: list[float],
    lower_is_better: bool,
) -> tuple[Winner, _Alternative, float]:
    ...
    p_val_two_sided = mannwhitneyu(baseline, candidate, alternative="two-sided", method="auto").pvalue
    if p_val_two_sided >= _SIGNIFICANCE_LEVEL:
        return Winner.tie, _Alternative.two_sided, round(p_val_two_sided, P_VAL_ROUND_DIGITS)
    ...
```
[scripts/tts_comparison_report/reporting/components/stat_tests.py:35-74]()

The test determines whether distributions differ significantly ($p < 0.05$) and assigns a `Winner` (`baseline`, `candidate`, or `tie`) based on metric directionality [scripts/tts_comparison_report/reporting/components/stat_tests.py:53-74]().

### Box Plot Visualization

The `prepare_boxplots` function generates in-memory PNG figures comparing metric distributions between baseline and candidate models [scripts/tts_comparison_report/reporting/components/boxplots.py:163-200](). It incorporates styling via `BoxPlotsConfig` [scripts/tts_comparison_report/reporting/components/boxplots.py:28-56](), adds mean/confidence interval text labels [scripts/tts_comparison_report/reporting/components/boxplots.py:77-102](), and highlights winning models [scripts/tts_comparison_report/reporting/components/boxplots.py:57-75]().

### Diagram: Comparison Reporting Storage and Statistical Analysis Pipeline

```mermaid
graph TD
    StorageChoice["BaseStorage (LocalStorage / SFTPStorage)"] --> BenchmarkData["BenchmarkData.from_storage"]
    BenchmarkData --> MetricsLoad["Load JSON Metrics & Filewise Samples"]
    MetricsLoad --> StatTests["run_stat_tests (mannwhitneyu)"]
    StatTests --> StatResults["StatTestResult (Winner, p-value)"]
    StatResults --> Boxplots["prepare_boxplots (Matplotlib)"]
    StatResults --> Tables["prepare_stat_tests_table_rows"]
    Boxplots --> Output["In-Memory PNG Buffer"]
    Tables --> OutputHTML["Rendered Report"]

    sub_store["scripts/tts_comparison_report/reporting/storage.py"]
    sub_tests["scripts/tts_comparison_report/reporting/components/stat_tests.py"]
    sub_plots["scripts/tts_comparison_report/reporting/components/boxplots.py"]
```
**Sources:** `scripts/tts_comparison_report/reporting/storage.py:25-197`, `scripts/tts_comparison_report/reporting/components/stat_tests.py:35-131`, `scripts/tts_comparison_report/reporting/components/boxplots.py:163-200`

---

# Page: EasyMagpie vLLM-Omni Serving Tool

# EasyMagpie vLLM-Omni Serving Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tts/easy_magpietts.py](examples/tts/easy_magpietts.py)
- [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py](nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py)
- [nemo/collections/tts/models/easy_magpietts.py](nemo/collections/tts/models/easy_magpietts.py)
- [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py](nemo/collections/tts/models/easy_magpietts_cfg_distillation.py)
- [nemo/collections/tts/models/easy_magpietts_inference.py](nemo/collections/tts/models/easy_magpietts_inference.py)
- [nemo/collections/tts/models/easy_magpietts_preference_optimization.py](nemo/collections/tts/models/easy_magpietts_preference_optimization.py)
- [nemo/collections/tts/modules/utmosv2.py](nemo/collections/tts/modules/utmosv2.py)
- [nemo/collections/tts/parts/utils/reward_asr.py](nemo/collections/tts/parts/utils/reward_asr.py)
- [scripts/tts/reward_asr_worker.py](scripts/tts/reward_asr_worker.py)
- [tests/collections/tts/data/test_magpietts_dataset_lhotse.py](tests/collections/tts/data/test_magpietts_dataset_lhotse.py)
- [tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh](tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh)

</details>



## Purpose and Scope
This page covers the technical architecture and implementation details of `tools/easymagpie_vllm_omni`, the high-throughput streaming Text-to-Speech (TTS) deployment stack built around EasyMagpieTTS. It details the two-stage streaming deployment pipeline, the vLLM integration plugin package, inference state management classes such as `StreamingConfig` and `StreamingState`, and execution scripts designed for real-time speech generation [nemo/collections/tts/models/easy_magpietts_inference.py:84-167]().

---

## 1. Streaming Inference Architecture & State Management

The EasyMagpie vLLM-Omni deployment stack relies on decoupled static configurations and dynamic mutable states to drive autoregressive streaming generation across multiple parallel batch items [nemo/collections/tts/models/easy_magpietts_inference.py:84-167]().

`StreamingConfig` defines static parameters set during the initial streaming handshake, including batch dimensions, device placement, classifier-free guidance (CFG) scaling flags, local transformer usage, sampling temperatures, and top-k filtering bounds [nemo/collections/tts/models/easy_magpietts_inference.py:84-118](). 

Concurrently, `StreamingState` tracks autoregressive progression across four discrete generation phases per batch element: context ingestion, text prompt progression, phoneme-only token generation, and concurrent phoneme/audio code prediction [nemo/collections/tts/models/easy_magpietts_inference.py:119-167]().

```mermaid
title "Streaming State Machine to Code Entity Mapping"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Context Ingestion Phase"] --> B["Prompt Processing Phase"]
        B --> C["Phoneme-Only Generation Phase"]
        C --> D["Concurrent Audio Code Phase"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["StreamingState.context_position < full_context_lens"] --> F["StreamingState.text_tokens_seen < phoneme_delay"]
        F --> G["phoneme_delay <= text_tokens_seen < speech_delay"]
        G --> H["text_tokens_seen >= speech_delay"]
    end

    A === E
    B === F
    C === G
    D === H
```
*Sources: [nemo/collections/tts/models/easy_magpietts_inference.py:119-167]()*

Sources: [nemo/collections/tts/models/easy_magpietts_inference.py:84-167]()

---

## 2. Multi-Mode Training and Inference Configurations

EasyMagpie models support flexible delay configurations via `TrainingMode` instances, allowing independent specification of text input modes, streaming phoneme delays, and streaming speech delays [nemo/collections/tts/models/easy_magpietts_inference.py:57-81](). 

During serving operations, vLLM-Omni routes requests to the appropriate `TrainingMode` profile (e.g., `streaming_4_8`) to match the desired latency-quality trade-off. The model subclass `EasyMagpieTTSModel` extends the inference engine with training steps, validation metric hooks, and throughput policies registered via `register_throughput_policy` [nemo/collections/tts/models/easy_magpietts.py:108-116]().

```mermaid
title "vLLM-Omni Request Pipeline to EasyMagpie Execution"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ClientReq["Incoming vLLM-Omni Audio Request"] --> Router["Omni Serving Router"]
        Router --> ModeSelect["Training Mode Selection"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ClientReq -->|Payload| EasyMagpieTTSModel["EasyMagpieTTSModel"]
        Router -->|Config| StreamingConfig["StreamingConfig(batch_size, device, training_mode)"]
        ModeSelect --> TrainingMode["TrainingMode(text_input_mode, streaming_phonemes_delay, streaming_speech_delay)"]
        StreamingConfig --> StreamingState["StreamingState(...)"]
        TrainingMode --> StreamingState
        StreamingState --> EasyMagpieTTSInferenceModel["EasyMagpieTTSInferenceModel"]
    end
```
*Sources: [nemo/collections/tts/models/easy_magpietts.py:108-116](), [nemo/collections/tts/models/easy_magpietts_inference.py:57-118]()*

Sources: [nemo/collections/tts/models/easy_magpietts.py:108-116](), [nemo/collections/tts/models/easy_magpietts_inference.py:57-118]()

---

## 3. vLLM Plugin Package and Deployment Integration

The `tools/easymagpie_vllm_omni` package integrates NeMo's autoregressive TTS decoders into the vLLM execution runtime. By wrapping codebook generation inside custom vLLM model runners, the tool leverages vLLM's PagedAttention and continuous batching mechanisms for parallel audio token generation.

The core execution loop interacts with auxiliary reward routers and workers during hybrid reward tuning or offline validation inference pipelines, such as `RewardASRRouter` and persistent JSON-lines workers (`scripts/tts/reward_asr_worker.py`), ensuring process isolation for heavy ASR backends co-resident with the vLLM serving instance [nemo/collections/tts/parts/utils/reward_asr.py:59-93](), [scripts/tts/reward_asr_worker.py:16-28]().

```
+------------------------------------------------------------+
|                  vLLM-Omni Serving Router                  |
+------------------------------------------------------------+
                              |
                              v
+------------------------------------------------------------+
|                   StreamingConfig / State                  |
+------------------------------------------------------------+
                              |
                              v
+------------------------------------------------------------+
|             EasyMagpieTTSInferenceModel                    |
+------------------------------------------------------------+
             |                                  |
             v                                  v
+------------------------+      +----------------------------+
| Codebook Generation    |      | Local Transformer Head     |
+------------------------+      +----------------------------+
```
*Sources: [nemo/collections/tts/models/easy_magpietts_inference.py:84-167]()*

Sources: [nemo/collections/tts/models/easy_magpietts_inference.py:84-167](), [nemo/collections/tts/parts/utils/reward_asr.py:59-93](), [scripts/tts/reward_asr_worker.py:16-28]()

---

# Page: HifiGAN Vocoder and Audio Codec

# HifiGAN Vocoder and Audio Codec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/tts/models/audio_codec.py](nemo/collections/tts/models/audio_codec.py)
- [nemo/collections/tts/models/hifigan.py](nemo/collections/tts/models/hifigan.py)
- [tests/collections/tts/models/test_audio_codec.py](tests/collections/tts/models/test_audio_codec.py)

</details>



This page covers the high-fidelity neural vocoding and audio compression (codec) architectures in NeMo Speech. These models convert intermediate representations—such as mel-spectrograms or discrete latent embeddings—into high-quality time-domain audio waveforms.

---

## 1. HifiGanModel and Vocoding

`HifiGanModel` is a generative adversarial network (GAN) based vocoder designed for efficient, high-quality speech synthesis [nemo/collections/tts/models/hifigan.py:48-51](). It transforms mel-spectrograms into 1D audio signals [nemo/collections/tts/models/hifigan.py:167-172]().

### Architecture and Data Flow

The model consists of a single Generator and two types of Discriminators:
1. **Generator**: Typically based on a ResNet-style architecture with multi-receptive field fusion (MRF) [nemo/collections/tts/models/hifigan.py:64]() instantiated via Hydra configurations.
2. **Multi-Period Discriminator (MPD)**: Handles periodic patterns in audio by reshaping the 1D signal into 2D representations across multiple prime periods [nemo/collections/tts/models/hifigan.py:65](), [nemo/collections/tts/modules/hifigan_modules.py:28]().
3. **MultiScaleDiscriminator (MSD)**: Operates on raw audio at different scales (original, 2x downsampled, 4x downsampled) to capture both coarse and fine spectral structures [nemo/collections/tts/models/hifigan.py:66](), [nemo/collections/tts/modules/hifigan_modules.py:28]().

### GAN Training Loop

`HifiGanModel` disables automatic PyTorch Lightning optimization (`self.automatic_optimization = False`) to explicitly interleave generator and discriminator weight updates [nemo/collections/tts/models/hifigan.py:85]():
1. **Discriminator Update**: Discriminators are optimized to distinguish between ground-truth and synthesized audio using `DiscriminatorLoss` [nemo/collections/tts/models/hifigan.py:68]() and `mpd`/`msd` parameter chains [nemo/collections/tts/models/hifigan.py:126]().
2. **Generator Update**: Optimized using a combination of adversarial loss (`GeneratorLoss`), feature matching loss (`FeatureMatchingLoss`), and mel-spectrogram L1 loss [nemo/collections/tts/models/hifigan.py:67-69]().

### Code Entity Map: HifiGAN Training

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Waveform Generation"]
        B["Quality Discrimination"]
        C["Loss Calculation"]
    end

    subgraph "Code Entity Space"
        A --> G["HifiGanModel.generator"]
        G --> G_Forward["forward()"]
        
        B --> MPD["MultiPeriodDiscriminator"]
        B --> MSD["MultiScaleDiscriminator"]
        
        C --> FM_Loss["FeatureMatchingLoss"]
        C --> G_Loss["GeneratorLoss"]
        C --> D_Loss["DiscriminatorLoss"]
        
        HifiModel["HifiGanModel"]
        HifiModel --> |"Instantiates"| G
        HifiModel --> |"Uses"| FM_Loss
        HifiModel --> |"Manual Opt"| TrainStep["configure_optimizers()"]
    end
```
**Sources:** [nemo/collections/tts/models/hifigan.py:48-129](), [nemo/collections/tts/losses/hifigan_losses.py:26](), [nemo/collections/tts/modules/hifigan_modules.py:28]()

---

## 2. AudioCodecModel and Residual Vector Quantization

The `AudioCodecModel` is a neural audio compression model inspired by EnCodec and SoundStream [nemo/collections/tts/models/audio_codec.py:67](). It compresses audio into a discrete latent space using Residual Vector Quantization (RVQ) or Finite Scalar Quantization (FSQ) and reconstructs waveforms.

### Core Components

* **Audio Encoder**: Compresses the input waveform into a continuous latent representation (`audio_encoder`) [nemo/collections/tts/models/audio_codec.py:94](). Supports optional freezing (`freeze_encoder`) [nemo/collections/tts/models/audio_codec.py:95-97]() and Gaussian noise injection (`encoder_noise`) [nemo/collections/tts/models/audio_codec.py:99-104]().
* **Vector Quantizer**: Discretizes the latent representations using modules like `GroupFiniteScalarQuantizer` [nemo/collections/tts/models/audio_codec.py:106-110](), [tests/collections/tts/models/test_audio_codec.py:50]().
* **Audio Decoder**: Reconstructs audio from quantized codes (`audio_decoder`) [nemo/collections/tts/models/audio_codec.py:125]().
* **Semantic Distillation**: Optionally utilizes a pre-trained `semantic_codec` or `slm_encoder` to enforce linguistic preservation in latent space [nemo/collections/tts/models/audio_codec.py:135-155]().

### Code Entity Map: Audio Codec Compression Pipeline

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Raw Audio Waveform"]
        Latent["Continuous Latent Space"]
        Discrete["Discrete Quantized Codes"]
        Output["Reconstructed Waveform"]
    end

    subgraph "Code Entity Space"
        Input --> Enc["AudioCodecModel.audio_encoder"]
        Enc --> Latent
        Latent --> VQ["AudioCodecModel.vector_quantizer"]
        VQ --> Discrete
        Discrete --> Dec["AudioCodecModel.audio_decoder"]
        Dec --> Output
    end
```
**Sources:** [nemo/collections/tts/models/audio_codec.py:67-126](), [tests/collections/tts/models/test_audio_codec.py:27-55]()

---

## 3. Codec Losses and Vocoder Datasets

### Loss Functions
`AudioCodecModel` relies on a multi-objective loss formulation combining time-domain and frequency-domain criteria [nemo/collections/tts/models/audio_codec.py:36-43]():
* **TimeDomainLoss / GeneratorSquaredLoss**: Minimizes waveform reconstruction error [nemo/collections/tts/losses/audio_codec_loss.py:42](), [tests/collections/tts/models/test_audio_codec.py:57]()
* **MultiResolutionMelLoss / MultiResolutionSTFTLoss**: Penalizes spectral discrepancies across multiple STFT window sizes [nemo/collections/tts/losses/audio_codec_loss.py:38-39]()
* **SISDRLoss**: Scale-Invariant Signal-to-Distortion Ratio loss [nemo/collections/tts/losses/audio_codec_loss.py:41]()
* **FeatureMatchingLoss / RelativeFeatureMatchingLoss**: Compares discriminator intermediate feature maps [nemo/collections/tts/losses/audio_codec_loss.py:37,40]()

### Vocoder and Codec Datasets
* **VocoderDataset**: Loads audio and precomputed mel-spectrograms (.npy or .pt) with random segment cropping to standardize training batch sizes [nemo/collections/tts/data/vocoder_dataset.py:35]()
* **AudioCodecLhotseDataset**: Streams audio cuts via Lhotse for high-scale audio codec training with dynamic volume normalization and collation [nemo/collections/tts/data/audio_codec_dataset_lhotse.py:34]()

| Dataset Class | Purpose | Key Features |
| :--- | :--- | :--- |
| `VocoderDataset` | HifiGAN training & fine-tuning | Pre-computed Mel support, random segmenting [nemo/collections/tts/data/vocoder_dataset.py:35]() |
| `AudioCodecLhotseDataset` | Audio Codec training | Lhotse `CutSet` integration, chunking [nemo/collections/tts/data/audio_codec_dataset_lhotse.py:34]() |

**Sources:** [nemo/collections/tts/models/audio_codec.py:36-43](), [nemo/collections/tts/data/vocoder_dataset.py:35](), [nemo/collections/tts/data/audio_codec_dataset_lhotse.py:34]()

---

## 4. Inference, Bias Denoising, and Export

* **Bias Denoising**: HifiGAN models can estimate static baseline noise by passing zero-tensor inputs through the generator, allowing suppression of background hiss during silent frames [nemo/collections/tts/models/hifigan.py:73-76]().
* **Model Export**: Both `HifiGanModel` and `AudioCodecModel` implement the `Exportable` interface, supporting export to ONNX and TorchScript formats for low-latency production serving [nemo/collections/tts/models/hifigan.py:32,48]().

**Sources:** [nemo/collections/tts/models/hifigan.py:32,48-76](), [nemo/collections/tts/models/audio_codec.py:67]()

---

# Page: TTS Tokenization, G2P and Datasets

# TTS Tokenization, G2P and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/core.rst](docs/source/core/core.rst)
- [docs/source/tts/magpietts.rst](docs/source/tts/magpietts.rst)
- [examples/tts/magpietts_inference.py](examples/tts/magpietts_inference.py)
- [nemo/collections/tts/data/text_to_speech_dataset.py](nemo/collections/tts/data/text_to_speech_dataset.py)
- [nemo/collections/tts/g2p/models/ctc.py](nemo/collections/tts/g2p/models/ctc.py)
- [nemo/collections/tts/modules/magpietts_inference/utils.py](nemo/collections/tts/modules/magpietts_inference/utils.py)
- [nemo/core/classes/modelPT.py](nemo/core/classes/modelPT.py)
- [nemo/core/connectors/save_restore_connector.py](nemo/core/connectors/save_restore_connector.py)
- [scripts/tts_comparison_report/reporting/components/boxplots.py](scripts/tts_comparison_report/reporting/components/boxplots.py)
- [scripts/tts_comparison_report/reporting/components/stat_tests.py](scripts/tts_comparison_report/reporting/components/stat_tests.py)
- [scripts/tts_comparison_report/reporting/constants.py](scripts/tts_comparison_report/reporting/constants.py)
- [scripts/tts_comparison_report/reporting/metrics/registry.py](scripts/tts_comparison_report/reporting/metrics/registry.py)
- [scripts/tts_comparison_report/reporting/metrics/specs.py](scripts/tts_comparison_report/reporting/metrics/specs.py)
- [scripts/tts_comparison_report/reporting/models.py](scripts/tts_comparison_report/reporting/models.py)
- [scripts/tts_comparison_report/reporting/storage.py](scripts/tts_comparison_report/reporting/storage.py)
- [tests/collections/tts/data/test_text_to_speech_dataset_language.py](tests/collections/tts/data/test_text_to_speech_dataset_language.py)
- [tests/core/test_artifact_paths.py](tests/core/test_artifact_paths.py)
- [tests/core/test_g2p_artifact_compatibility.py](tests/core/test_g2p_artifact_compatibility.py)
- [tests/core/test_restored_artifacts.py](tests/core/test_restored_artifacts.py)
- [tests/core/test_save_restore.py](tests/core/test_save_restore.py)

</details>



The Text-to-Speech (TTS) collection in NeMo provides a specialized tokenization, Grapheme-to-Phoneme (G2P), and dataset handling infrastructure to convert raw text and audio manifests into structured training tensors for models like FastPitch and MagpieTTS. This system supports character-based tokenization, International Phonetic Alphabet (IPA) representations, ARPABET, neural G2P models (such as CTC and T5 variants), pronunciation dictionaries under `scripts/tts_dataset_files`, and multi-language dataset ingestion via `TextToSpeechDataset`.

---

## 1. Architecture Overview & Natural-to-Code Mapping

The TTS pipeline transforms raw text and metadata into model-ready tensors through locale-specific normalization, G2P phonemization, tokenization, and dataset parsing. 

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual "Natural Language Space" to the specific classes, functions, and datasets in the NeMo codebase.

**TTS Text and Dataset Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Raw Text Input"] --> B["Locale-Specific Normalization"]
    B --> C["G2P Conversion / Phonemization"]
    C --> D["Integer Tokenization"]
    D --> E["TextToSpeechDataset Batching"]
    end

    subgraph "Code Entity Space"
    A --> B_Code["tokenizer_utils.py"]
    B_Code --> C_Code["IpaG2p / ChineseG2p / CtcG2p"]
    C_Code --> D_Code["BaseTokenizer / IPATokenizer"]
    D_Code --> E_Code["TextToSpeechDataset"]
    
    B_Code -.->|"e.g., normalize_unicode_text"| B_Func["nemo.collections.common.tokenizers.text_to_speech.tokenizer_utils"]
    C_Code -.->|"e.g., IpaG2p.encode"| C_Class["nemo.collections.tts.g2p.models.i18n_ipa"]
    D_Code -.->|"e.g., IPATokenizer.encode"| D_Class["nemo.collections.common.tokenizers.text_to_speech.tts_tokenizers"]
    E_Code -.->|"e.g., TextToSpeechDataset.__init__"| E_Class["nemo.collections.tts.data.text_to_speech_dataset"]
    end
```
**Sources:** [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:37-110](), [nemo/collections/common/tokenizers/text_to_speech/tokenizer_utils.py:1-37](), [nemo/collections/tts/g2p/models/i18n_ipa.py:39-105](), [nemo/collections/tts/data/text_to_speech_dataset.py:72-125]()

---

## 2. TTS Tokenizers

NeMo provides tokenizer implementations under `nemo.collections.common.tokenizers.text_to_speech.tts_tokenizers` to map characters or phonemes to integer IDs.

### Base Abstractions
- `BaseTokenizer`: The abstract base class defining `encode()` and `decode()` methods [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:60-110](). It handles standard special tokens including `<pad>`, `<blank>`, and `<oov>` [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:69-72]().
- `BaseCharsTokenizer`: A base class for character-level tokenization supporting basic punctuation and optional space padding [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:112-182]().

### Specialized Tokenizers
| Tokenizer Class | Locale Support | Key Features |
| :--- | :--- | :--- |
| `EnglishCharsTokenizer` | `en-US` | Standard Latin alphabet, handles apostrophes and basic punctuation [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:185-210](). |
| `IPATokenizer` | Multilingual | Uses an `IpaG2p` object to convert text to IPA phonemes before tokenizing [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:461-550](). |
| `ArpabetTokenizer` | `en-US` | Converts English text into ARPABET phoneme representations using pronunciation dictionaries. |
| `HindiCharsTokenizer` | `hi-IN` | Supports Devanagari script and specific punctuation like Dandas [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:347-410](). |
| `JapanesePhonemeTokenizer` | `ja-JP` | Interfaces with `JapaneseG2p` for Katakana or IPA output [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:413-458](). |
| `ArabicCharsTokenizer` | `ar-MSA` | Supports Arabic alphabet and diacritics [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:553-596](). |

### Versioned Tokenizer Defaults
NeMo uses `VersionedTokenizerField` to preserve backward compatibility for tokenizers whose defaults changed after release (e.g., `charset_version`, `punct_version`). The `resolve_versioned_tokenizer_defaults` function pins these fields based on the `nemo_version` stamp in the configuration [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:60-170]().

**Sources:** [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:60-596]()

---

## 3. Grapheme-to-Phoneme (G2P) Models

G2P models convert graphemes to phonemes, mitigating OOV errors and handling heteronyms.

### IpaG2p (International Phonetic Alphabet)
The `IpaG2p` class converts words to IPA representations using a lookup dictionary (`phoneme_dict`) [nemo/collections/tts/g2p/models/i18n_ipa.py:47-105]().
- **Phoneme Probability**: Supports a probability parameter `ε` to randomly decide whether to transliterate a word to phonemes or keep it as graphemes during training, enhancing model resilience [nemo/collections/tts/g2p/models/i18n_ipa.py:88-95]().
- **Heteronym Handling**: Ingests heteronym lists for specialized disambiguation [nemo/collections/tts/g2p/models/i18n_ipa.py:54-55]().

### Neural G2P (CTC and T5)
NeMo includes neural G2P architectures under `nemo.collections.tts.g2p.models.ctc` and related modules to perform sequence-to-sequence or Connectionist Temporal Classification phonetization for out-of-vocabulary words. These models predict phoneme sequences directly from character inputs using neural weights trained on large pronunciation dictionaries.

### Chinese and Japanese G2P
- `ChineseG2p`: Converts Chinese characters into pinyin sequences (via `pypinyin` and `cc_cedict`) and then into phonemes [nemo/collections/tts/g2p/models/zh_cn_pinyin.py:25-65](). It utilizes `jieba` and `pkuseg` for word segmentation and polyphone disambiguation [nemo/collections/tts/g2p/models/zh_cn_pinyin.py:114-132]().
- `JapaneseG2p`: Segments text using `janome` and translates it to IPA sequences [nemo/collections/tts/g2p/models/ja_jp_ipa.py:33-158]().
- `JapaneseKatakanaAccentG2p`: Converts text to Katakana with pitch accent markers via `pyopenjtalk` [nemo/collections/tts/g2p/models/ja_jp_ipa.py:161-170]().

**Sources:** [nemo/collections/tts/g2p/models/i18n_ipa.py:39-105](), [nemo/collections/tts/g2p/models/zh_cn_pinyin.py:25-132](), [nemo/collections/tts/g2p/models/ja_jp_ipa.py:33-170](), [nemo/collections/tts/g2p/models/ctc.py:1-50]()

---

## 4. Pronunciation Dictionaries and Dataset Files

Pronunciation dictionaries and dataset files stored in `scripts/tts_dataset_files/` supply lexicons, punctuation maps, and language resource configurations for data preparation scripts and tokenizers.
- **Lexicon Files**: Plain text or JSON mapping files containing word-to-phoneme pairs used by `IpaG2p` and `ArpabetTokenizer`.
- **Dataset Configuration Files**: JSON and YAML files defining benchmark suites, evaluation splits, and language-specific text normalizers for supported corpora (e.g., CMLTTS, LJSpeech, LibriTTS).

**Sources:** [scripts/tts_comparison_report/reporting/constants.py:21-66]()

---

## 5. TextToSpeechDataset and Language-Specific Handling

`TextToSpeechDataset` (`nemo/collections/tts/data/text_to_speech_dataset.py`) coordinates manifest parsing, text tokenization, audio loading, and optional feature processing for training TTS models.

### Key Class and Attributes
- `TextToSpeechDataset`: Inherits from `Dataset` [nemo/collections/tts/data/text_to_speech_dataset.py:72-115](). It accepts `dataset_meta`, `sample_rate`, `text_tokenizer`, `weighted_sampling_steps_per_epoch`, and language overrides.
- `DatasetMeta` and `DatasetSample`: Dataclasses that hold manifest paths, audio directories, sample weights, and language metadata per dataset entry [nemo/collections/tts/data/text_to_speech_dataset.py:48-70]().

### Language-Specific Handling and Preprocessing
- **Manifest Processing**: Reads JSON manifests (`read_manifest`), extracts transcripts, and applies duration filters (`min_duration`, `max_duration`) [nemo/collections/tts/data/text_to_speech_dataset.py:148-159]().
- **Normalized Text Loading**: Supports stochastic loading of normalized transcript variants based on `load_normalized_text_percent` [nemo/collections/tts/data/text_to_speech_dataset.py:123-125]().
- **Language Routing**: Dynamically resolves language-specific tokenizers and G2P mapping via utility functions in `tts_dataset_utils.py` when multi-language manifests are processed [nemo/collections/tts/data/text_to_speech_dataset.py:38-38]().

**Sources:** [nemo/collections/tts/data/text_to_speech_dataset.py:48-165]()

---

## 6. Tokenizer Utilities and Initialization Flow

### `tokenizer_utils.py`
Provides core normalization and regex utilities [nemo/collections/common/tokenizers/text_to_speech/tokenizer_utils.py:1-37]().
- **Unicode Normalization**: `normalize_unicode_text` enforces NFC form to process accented characters consistently [nemo/collections/common/tokenizers/text_to_speech/tokenizer_utils.py:120-146]().
- **Word Tokenization**: `_word_tokenize` and `any_locale_word_tokenize` split text while preserving unchangeable spans marked by `|` [nemo/collections/common/tokenizers/text_to_speech/tokenizer_utils.py:148-210]().

### Initialization Flow
Tokenizers and datasets are initialized through Hydra configurations and factory functions.

**Tokenizer & Dataset Instantiation Flow**
```mermaid
graph TD
    subgraph "Hydra Configuration"
    Cfg["Model YAML Config"] --> TokenizerCfg["dataset.text_tokenizer"]
    Cfg --> MetaCfg["dataset.dataset_meta"]
    end

    subgraph "Instantiation Code Entities"
    TokenizerCfg --> GetTok["get_tokenizer() / safe_instantiate()"]
    MetaCfg --> DatasetInit["TextToSpeechDataset.__init__()"]
    GetTok --> TokClass["IPATokenizer / EnglishCharsTokenizer"]
    DatasetInit --> DSClass["TextToSpeechDataset"]
    TokClass --> DSClass
    end
```

**Sources:** [nemo/collections/common/tokenizers/tokenizer_utils.py:49-149](), [nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:140-170](), [nemo/collections/tts/data/text_to_speech_dataset.py:100-159]()

---

# Page: Audio Processing Collection

# Audio Processing Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/one_logger.rst](docs/source/core/one_logger.rst)
- [nemo/collections/asr/one_logger.py](nemo/collections/asr/one_logger.py)
- [nemo/collections/asr/parts/mixins/diarization.py](nemo/collections/asr/parts/mixins/diarization.py)
- [nemo/collections/asr/parts/mixins/transcription.py](nemo/collections/asr/parts/mixins/transcription.py)
- [nemo/collections/audio/models/audio_to_audio.py](nemo/collections/audio/models/audio_to_audio.py)
- [nemo/collections/audio/one_logger.py](nemo/collections/audio/one_logger.py)
- [nemo/collections/speechlm2/data/datamodule.py](nemo/collections/speechlm2/data/datamodule.py)
- [nemo/collections/speechlm2/models/duplex_ear_tts.py](nemo/collections/speechlm2/models/duplex_ear_tts.py)
- [nemo/collections/speechlm2/models/duplex_s2s_model.py](nemo/collections/speechlm2/models/duplex_s2s_model.py)
- [nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py](nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py)
- [tests/collections/audio/test_audio_modules_transforms.py](tests/collections/audio/test_audio_modules_transforms.py)

</details>



The NeMo Audio collection provides a modular framework for speech enhancement and restoration tasks. It is designed to handle both single-channel and multi-channel audio signals, supporting a variety of generative and predictive modeling paradigms. The collection leverages the `AudioToAudioModel` base class to unify different enhancement strategies, ranging from traditional mask-based beamforming to modern score-based diffusion, Schrödinger bridge, and flow-matching models.

For a comprehensive breakdown of specific model architectures, see **[Audio Enhancement Models](#5.1)**. For details on datasets, Lhotse integration, and loss functions, see **[Audio Data and Losses](#5.2)**.

Sources: [nemo/collections/audio/models/audio_to_audio.py:46-68]()

---

## Core Abstractions

The collection is built upon the `AudioToAudioModel` [nemo/collections/audio/models/audio_to_audio.py:46]() class, which extends NeMo's `ModelPT`. This base class standardizes how audio batches are parsed—handling both dict-style Lhotse batches and tuple-style standard audio datasets [nemo/collections/audio/models/audio_to_audio.py:139-162]()—and provides a common interface for training and evaluation metrics using `AudioMetricWrapper` [nemo/collections/audio/models/audio_to_audio.py:126]().

Sources: [nemo/collections/audio/models/audio_to_audio.py:46-162]()

---

## System Architecture

The following diagrams illustrate the relationship between the core `AudioToAudioModel` and the specific architectural implementations used for speech enhancement, bridging conceptual enhancement paradigms to code entities.

### Audio Enhancement Model Hierarchy
```mermaid
graph TD
    "ModelPT" --> "AudioToAudioModel"
    "AudioToAudioModel" --> "EncMaskDecAudioToAudioModel"
    "AudioToAudioModel" --> "PredictiveAudioToAudioModel"
    "AudioToAudioModel" --> "ScoreBasedGenerativeAudioToAudioModel"
    "AudioToAudioModel" --> "SchroedingerBridgeAudioToAudioModel"
    "AudioToAudioModel" --> "FlowMatchingAudioToAudioModel"
    "AudioToAudioModel" --> "BNR2"

    subgraph "Mask-Based Modules"
        "EncMaskDecAudioToAudioModel" --> "MaskEstimatorRNN"
        "EncMaskDecAudioToAudioModel" --> "MaskBasedBeamformer"
        "EncMaskDecAudioToAudioModel" --> "MaskBasedDereverbWPE"
    end

    subgraph "Generative Components"
        "ScoreBasedGenerativeAudioToAudioModel" --> "SpectrogramNoiseConditionalScoreNetworkPlusPlus"
        "SchroedingerBridgeAudioToAudioModel" --> "SBSampler"
        "FlowMatchingAudioToAudioModel" --> "ConditionalFlowMatchingSampler"
    end
```
Sources: [nemo/collections/audio/models/audio_to_audio.py:46-48]()

### Generative Signal Flow (Schrödinger Bridge Example)
This diagram maps the natural language pipeline of generative audio restoration to concrete transformation modules and classes.

```mermaid
graph LR
    "Input_Audio" --> "AudioToSpectrogram"
    "AudioToSpectrogram" --> "SBNoiseSchedule"
    "SBNoiseSchedule" --> "SpectrogramNoiseConditionalScoreNetworkPlusPlus"
    "SpectrogramNoiseConditionalScoreNetworkPlusPlus" --> "SBSampler"
    "SBSampler" --> "SpectrogramToAudio"
    "SpectrogramToAudio" --> "Output_Audio"

    subgraph "Model Class"
        "SchroedingerBridgeAudioToAudioModel"
    end
```
Sources: [tests/collections/audio/test_audio_modules_transforms.py:23-58]()

---

## Enhancement Strategies

The audio collection supports multiple distinct enhancement and restoration methodologies:

* **Mask-Based Enhancement:** Implemented via `EncMaskDecAudioToAudioModel`, handling classic spectral masking, beamforming (MVDR), and dereverberation (WPE).
* **Predictive & Generative Models:** Encompasses direct predictive ConformerUNets, score-based diffusion models (SGMSE+), Schrödinger bridge models, and flow-matching formulations.
* **Maxine BNR:** NVIDIA's Maxine Background Noise Removal models (`BNR2`) utilizing convolutional-recurrent network blocks (`_Seasr`) for real-time noise suppression.

For detailed code-level documentation of these architectures, see **[Audio Enhancement Models](#5.1)**.

Sources: [nemo/collections/audio/models/audio_to_audio.py:46-60]()

---

## Data and Training Infrastructure

Training audio-to-audio models requires specialized data pipelines and loss configurations:
* **Data Loaders:** Integrates with Lhotse cutsets and dynamic batching through `get_lhotse_dataloader_from_config` alongside traditional manifest formats.
* **Loss Functions:** Utilizes time-domain metrics (`MSELoss`, `MAELoss`, `SI-SNR`) combined with frequency-domain STFT losses wrapped via `AudioMetricWrapper`.

For configuration schemas, dataset parsing rules, and loss definitions, see **[Audio Data and Losses](#5.2)**.

Sources: [nemo/collections/audio/models/audio_to_audio.py:58-135]()

---

## Child Pages
- **[Audio Enhancement Models](#5.1)**: Detailed coverage of `AudioToAudioModel` variants, including mask-based enhancement, predictive ConformerUNets, score-based diffusion, Schrödinger bridge, flow matching, and Maxine BNR.
- **[Audio Data and Losses](#5.2)**: Documentation on Lhotse integration for audio-to-audio tasks, manifest formats, dataset configurations, STFT/SI-SNR losses, and streaming predictive setups.

---

# Page: Audio Enhancement Models

# Audio Enhancement Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/one_logger.rst](docs/source/core/one_logger.rst)
- [nemo/collections/asr/one_logger.py](nemo/collections/asr/one_logger.py)
- [nemo/collections/asr/parts/mixins/diarization.py](nemo/collections/asr/parts/mixins/diarization.py)
- [nemo/collections/asr/parts/mixins/transcription.py](nemo/collections/asr/parts/mixins/transcription.py)
- [nemo/collections/audio/models/audio_to_audio.py](nemo/collections/audio/models/audio_to_audio.py)
- [nemo/collections/audio/one_logger.py](nemo/collections/audio/one_logger.py)
- [nemo/collections/speechlm2/data/datamodule.py](nemo/collections/speechlm2/data/datamodule.py)
- [nemo/collections/speechlm2/models/duplex_ear_tts.py](nemo/collections/speechlm2/models/duplex_ear_tts.py)
- [nemo/collections/speechlm2/models/duplex_s2s_model.py](nemo/collections/speechlm2/models/duplex_s2s_model.py)
- [nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py](nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py)
- [tests/collections/audio/test_audio_modules_transforms.py](tests/collections/audio/test_audio_modules_transforms.py)

</details>



The Audio Enhancement collection in NeMo provides a comprehensive suite of models for speech restoration tasks, including denoising, dereverberation, and multi-channel signal separation. These models leverage the `AudioToAudioModel` base class, which standardizes data flow for time-domain and frequency-domain processing.

Sources: [nemo/collections/audio/models/audio_to_audio.py:42-53]()

---

## Base Abstractions and Data Flow

All enhancement models inherit from `AudioToAudioModel`, which provides a unified interface for handling audio signals, typically represented as tensors of shape `(B, C, T)` (Batch, Channels, Timesteps).

### AudioToAudioModel Lifecycle
The base class manages the standard PyTorch Lightning lifecycle for audio tasks:
1.  **Batch Parsing**: The `_parse_batch` method handles both standard NeMo manifests and Lhotse CutSets, ensuring input and target signals are normalized to 3D tensors `(B, C, T)`.
2.  **Loss Setup**: Losses are instantiated from the `model.loss` configuration using `from_config_dict`, supporting common metrics like `MSELoss`, `MAELoss`, and `SDRLoss`.
3.  **Metrics**: Modular metric instances (e.g., SI-SDR) are initialized per dataloader via `AudioMetricWrapper` to avoid common pitfalls in distributed evaluation.

### System Architecture: Audio Enhancement Pipeline

The following diagram maps the logical components of the enhancement pipeline to their respective code entities.

**Pipeline to Code Mapping**
```mermaid
graph TD
    subgraph "Data Space"
        A["LhotseAudioToTargetDataset"] -->|"batch (B, C, T)"| B["AudioToAudioModel"]
    end

    subgraph "Core Model Space"
        B --> C["_parse_batch()"]
        C --> D["forward()"]
        D --> E["_compute_train_loss()"]
    end

    subgraph "Implementation Space"
        D --> F["EncMaskDecAudioToAudioModel"]
        D --> G["PredictiveAudioToAudioModel"]
        D --> H["ScoreBasedGenerativeAudioToAudioModel"]
        D --> I["BNR2 (Maxine)"]
    end

    E --> J["loss (e.g. MSELoss)"]
    J --> K["AudioMetricWrapper"]
```
Sources: [nemo/collections/audio/models/audio_to_audio.py:42-174](), [nemo/collections/audio/models/enhancement.py:36-167]()

Sources: [nemo/collections/audio/models/audio_to_audio.py:42-174]()

---

## Mask-Based Enhancement

The `EncMaskDecAudioToAudioModel` implements the classic encoder-mask-decoder paradigm. It is designed for tasks where a mask (e.g., Ideal Ratio Mask) is estimated in a latent space and applied to the input representation.

### Key Components
*   **Encoder**: Typically `AudioToSpectrogram`, which performs STFT and handles magnitude power transformations.
*   **Mask Estimator**: A neural module configured in `cfg.mask_estimator` that predicts mask coefficients.
*   **Mask Processor**: Applies the mask to the encoded signal. It can include multi-channel logic like MVDR beamforming or WPE dereverberation.
*   **Decoder**: `SpectrogramToAudio` performs the inverse STFT (iSTFT) to return to the time domain.
*   **Mixture Consistency**: Optional module to ensure the sum of estimated sources matches the input mixture.

Sources: [nemo/collections/audio/models/enhancement.py:46-60](), [nemo/collections/audio/modules/transforms.py:25-187]()

---

## Predictive Models (ConformerUNet)

`PredictiveAudioToAudioModel` directly estimates clean signal coefficients in the encoded domain by applying a neural model to the input features.

### ConformerUNet Implementation
The architecture often uses `SpectrogramConformer` as the estimator, which can be configured for both offline and streaming inference.
*   **Estimator**: Configured via `cfg.estimator`.
*   **Streaming Support**: The `SpectrogramConformer` supports `conv_context_size` and `att_context_size` to enable low-latency causal processing.
*   **Data Flow**: `forward()` passes the encoded spectrogram through the estimator and then to the decoder.

Sources: [nemo/collections/audio/models/enhancement.py:167-218](), [tests/collections/audio/test_audio_models_predictive.py:144-190]()

---

## Generative Enhancement Models

NeMo includes advanced generative models for audio restoration, modeling the distribution of clean speech conditioned on noisy observations.

### Score-Based Generative Models (SGMSE+)
The `ScoreBasedGenerativeAudioToAudioModel` implements score-matching approaches. It estimates the score (gradient of the log-density) of the clean speech distribution.

### Schrödinger Bridge (SB)
`SchroedingerBridgeAudioToAudioModel` learns a non-linear diffusion bridge between noisy and clean audio distributions.
*   **Noise Schedule**: `SBNoiseScheduleVE` defines the forward diffusion path.
*   **Sampler**: `SBSampler` manages the reverse process to generate clean audio samples.

### Flow-Matching Models
`FlowMatchingAudioToAudioModel` utilizes `ConditionalFlow` and `OptimalTransportFlow` to learn a vector field that maps noisy audio to clean audio. It supports different targets such as `conditional_vector_field` or direct `data` prediction.

Sources: [nemo/collections/audio/models/enhancement.py:270-350](), [nemo/collections/audio/parts/submodules/flow.py:26-168](), [tests/collections/audio/test_audio_models_schroedinger_bridge.py:81-168]()

---

## Maxine BNR Model

The `BNR2` class provides an implementation of the NVIDIA Maxine Background Noise Removal 2.0 model, based on the **SEASR** architecture.

### Architecture Details
The internal `_Seasr` module uses a multi-branch GRU structure:
*   **Encoder**: A 1D Convolution layer with `kernel_size=320` and `stride=160`.
*   **Feature Extraction**: Three GRU branches (`feature_gru0`, `feature_gru1`, `feature_gru2`) process hierarchical features extracted via parallel 1D convolutions.
*   **Denoising Core**: A stack of GRUs (`denoise_gru` and `denoise_gru_1/2/3`) with residual connections predicts a frequency-domain mask.
*   **Synthesis**: A `ConvTranspose1d` layer (`inv_conv`) reconstructs the denoised time-domain signal.

**Maxine BNR Internal Logic**
```mermaid
graph LR
    subgraph "SEASR Architecture"
        Input["input_signal (B, 1, T)"] --> Conv["Conv1d (Encoder)"]
        Conv --> FG0["feature_gru0"]
        Conv --> FG1["feature_gru1"]
        Conv --> FG2["feature_gru2"]
        
        FG0 & FG1 & FG2 --> Cat["Concatenate + xc3"]
        Cat --> DGRU["denoise_gru stack"]
        DGRU --> Mask["denoise_mask (Sigmoid)"]
        
        Conv --> Mul["Element-wise Multiplication"]
        Mask --> Mul
        
        Mul --> iConv["inv_conv (ConvTranspose1d)"]
        iConv --> Output["output_signal (B, 1, T)"]
    end
```
Sources: [nemo/collections/audio/models/maxine/bnr.py:46-127](), [nemo/collections/audio/models/maxine/bnr.py:155-168]()

Sources: [nemo/collections/audio/models/maxine/bnr.py:46-168]()

---

## Training and Multi-Channel Utilities

Enhancement models support a variety of channel-specific processing and losses.

### Multi-Channel Modules
*   **ChannelAugment**: Randomly permutes and selects a subset of channels during training to improve model robustness.
*   **TransformAverageConcatenate**: Implements "Transform-Average-Concatenate" (TAC) to make models invariant to the number and order of microphones.

### Losses
| Loss Class | Target Domain | Key Parameters |
| :--- | :--- | :--- |
| `MSELoss` | Time or Frequency | `ndim` (3 for time, 4 for spec) |
| `MAELoss` | Time or Frequency | Used in Schrödinger Bridge |
| `SDRLoss` | Time | Supports scale-invariant (SI-SDR) variants |

Sources: [nemo/collections/audio/parts/submodules/multichannel.py:29-182](), [nemo/collections/audio/models/audio_to_audio.py:135-158](), [tests/collections/audio/test_audio_models_schroedinger_bridge.py:115-121]()

---

# Page: Audio Data and Losses

# Audio Data and Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/tts/models/audio_codec.py](nemo/collections/tts/models/audio_codec.py)
- [tests/collections/audio/test_audio_modules_transforms.py](tests/collections/audio/test_audio_modules_transforms.py)
- [tests/collections/tts/models/test_audio_codec.py](tests/collections/tts/models/test_audio_codec.py)

</details>



This section covers the data infrastructure and loss functions specialized for audio-to-audio tasks, including speech enhancement, restoration, and audio codec training. It details the integration with the Lhotse toolkit for dynamic data loading, audio codec dataset configurations, multi-resolution and time/frequency domain losses, and streaming predictive architectures.

---

## Audio-to-Audio Lhotse Datasets

NeMo leverages [Lhotse](https://github.com/lhotse-lite/lhotse) for flexible audio data manipulation. For Audio Codec training, `AudioCodecLhotseDataset` provides a specialized pipeline for loading `target_audio` fields from Lhotse cuts, performing resampling, and executing random truncations to ensure fixed-length segments during training [nemo/collections/tts/models/audio_codec.py:29-34]().

### Implementation Details
- **Resampling**: `AudioCodecLhotseDataset` resamples audio to a target rate using Lhotse's internal resampling mechanisms before truncation.
- **Random Truncation**: To maintain batch consistency, segments are randomly sliced from the source audio to match the configured `segment_duration` [nemo/collections/tts/models/audio_codec.py:82-84]().
- **Sanity Checks**: The pipeline includes checks for NaNs, Infs, and audio samples exceeding expected amplitude ranges.
- **Dataset Configuration**: The model configuration integrates structured loading parameters via `LhotseDataLoadingConfig` and OmegaConf schemas [nemo/collections/tts/models/audio_codec.py:26-33]().

### Data Flow: Audio Codec Training
The following diagram illustrates how Lhotse cuts are transformed into training batches for `AudioCodecModel`.

```mermaid
graph TD
    subgraph "Lhotse Data Space"
        CS["CutSet (Lhotse)"] --> C["MonoCut"]
        C --> TA["target_audio (Custom Field)"]
    end

    subgraph "NeMo Dataset Logic"
        DS["AudioCodecLhotseDataset"] --> LOAD["_load_and_truncate_target_audio"]
        LOAD --> RS["resample()"]
        RS --> TR["random_truncate()"]
    end

    TA -.-> LOAD
    TR --> BATCH["Batch {audio, audio_lens}"]
    BATCH --> MODEL["AudioCodecModel"]
```
Sources: [nemo/collections/tts/models/audio_codec.py:29-35](), [nemo/collections/tts/models/audio_codec.py:82-87]()

---

## Audio Loss Functions

NeMo provides a robust suite of loss functions for both predictive (MSE/MAE) and generative adversarial audio models (GAN/Codec). These losses operate across time, frequency, and perceptual domains.

### Time and Frequency Domain Losses
- **Multi-Resolution STFT Loss**: Implemented via `MultiResolutionSTFTLoss`, it computes the sum of spectral convergence and magnitude losses across multiple FFT window sizes and resolutions [nemo/collections/tts/losses/audio_codec_loss.py:37-39]().
- **Multi-Resolution Mel Loss**: Targets Mel-spectrogram reconstruction to align with human auditory perception, configured via `mel_loss_dims` and `loss_resolutions` [tests/collections/tts/models/test_audio_codec.py:67-68]().
- **SI-SNR (Scale-Invariant Signal-to-Noise Ratio)**: A standard scale-invariant metric for speech enhancement and restoration tasks, instantiated as `SISDRLoss` [nemo/collections/tts/losses/audio_codec_loss.py:41]().
- **Time Domain Loss**: Computed directly on raw waveforms using $L_1$ or $L_2$ objectives (`TimeDomainLoss`), supplemented by squared losses such as `GeneratorSquaredLoss` and `DiscriminatorSquaredLoss` [nemo/collections/tts/losses/audio_codec_loss.py:42](), [tests/collections/tts/models/test_audio_codec.py:57-60]().

### Audio Codec Specific Losses
The `AudioCodecModel` utilizes a combination of reconstruction and adversarial objectives:
1. **Feature Matching Loss**: `FeatureMatchingLoss` and `RelativeFeatureMatchingLoss` minimize the distance between intermediate features of real and synthetic audio extracted from the discriminators [nemo/collections/tts/losses/audio_codec_loss.py:37-40]().
2. **Commitment Loss**: Used in Vector Quantization modules (e.g., `GroupFiniteScalarQuantizer`) to anchor encoder outputs close to codebook vectors, controlled via `commit_loss_scale` [nemo/collections/tts/models/audio_codec.py:113-118](), [tests/collections/tts/models/test_audio_codec.py:50-54]().
3. **SLM Distillation Loss**: When `use_slm_loss` is enabled, an external Speech Language Model encoder is frozen and used to compute semantic distillation losses, ensuring the codec preserves high-level linguistic features [nemo/collections/tts/models/audio_codec.py:151-156]().

### Maxine Combined Losses
For Maxine-based audio enhancement models, objectives are aggregated using a combined loss structure:
- Multi-resolution STFT loss.
- Time-domain L1/L2 loss.
- SI-SNR loss.

```mermaid
graph LR
    subgraph "Loss Aggregation Space"
        CL["CombinedLoss (Maxine / AudioCodecModel)"]
    end

    subgraph "Code Entity Components"
        STFT["MultiResolutionSTFTLoss"]
        MEL["MultiResolutionMelLoss"]
        SISNR["SISDRLoss"]
        GEN["GeneratorSquaredLoss"]
        DISC["DiscriminatorSquaredLoss"]
    end

    STFT --> CL
    MEL --> CL
    SISNR --> CL
    GEN --> CL
    DISC --> CL
    CL --> TOTAL["Weighted Scalar Loss"]
```
Sources: [nemo/collections/tts/losses/audio_codec_loss.py:36-43](), [nemo/collections/tts/models/audio_codec.py:113-156](), [tests/collections/tts/models/test_audio_codec.py:56-61]()

---

## Streaming Predictive Conformer UNet Configuration

Predictive models and codecs for audio restoration often employ encoder-decoder structures (such as `MultiResolutionSTFTEncoder` paired with `ResNetDecoder` or similar downsample/upsample networks) [tests/collections/tts/models/test_audio_codec.py:29-48](). For streaming applications, these pipelines must enforce causal constraints to limit lookahead.

### Key Architectural Configurations
- **Encoders and Decoders**: Configured via factory instantiation (`safe_instantiate(cfg.audio_encoder)` and `safe_instantiate(cfg.audio_decoder)`), supporting parameter freezing (`freeze_encoder`) and dropout regularization [nemo/collections/tts/models/audio_codec.py:94-125](), [tests/collections/tts/models/test_audio_codec.py:135-158]().
- **Vector Quantization**: Supports group finite scalar quantization (`GroupFiniteScalarQuantizer`) or residual vector quantization with configurable codebook dropouts [nemo/collections/tts/models/audio_codec.py:106-122](), [tests/collections/tts/models/test_audio_codec.py:50-54]().
- **Discriminator Updates**: Manages adversarial training stability through periodic discriminator updates defined by `disc_updates_per_period` and `disc_update_period` [nemo/collections/tts/models/audio_codec.py:85-91]().

### Model Integration Mapping
The following table maps conceptual pipeline components to their implementations in the TTS and Audio collections.

| Component | Code Entity | File Path |
| :--- | :--- | :--- |
| **Model Base** | `AudioCodecModel` | [nemo/collections/tts/models/audio_codec.py:67]() |
| **Encoder** | `MultiResolutionSTFTEncoder` | [tests/collections/tts/models/test_audio_codec.py:29]() |
| **Decoder** | `ResNetDecoder` | [tests/collections/tts/models/test_audio_codec.py:37]() |
| **Quantizer** | `GroupFiniteScalarQuantizer` | [tests/collections/tts/models/test_audio_codec.py:50]() |
| **Losses** | `GeneratorSquaredLoss` / `DiscriminatorSquaredLoss` | [nemo/collections/tts/losses/audio_codec_loss.py:36]() |

Sources: [nemo/collections/tts/models/audio_codec.py:67-156](), [tests/collections/tts/models/test_audio_codec.py:27-77]()

---

## Training, Discriminator Scheduling, and Validation Flow

Training `AudioCodecModel` involves balancing generator losses against discriminator penalties over specified training epochs and steps.

### Discriminator Control Flow
The discriminator schedule checks update frequency requirements prior to performing backward and optimization steps:
- `disc_updates_per_period` dictates how many discriminator steps occur within each period `disc_update_period` [nemo/collections/tts/models/audio_codec.py:85-91]().
- Logging and throughput policies are registered via decorators such as `@register_throughput_policy(AudioCodecThroughputPolicy)` to track hardware efficiency and data throughput [nemo/collections/tts/models/audio_codec.py:66]().

Sources: [nemo/collections/tts/models/audio_codec.py:66-92](), [tests/collections/tts/models/test_audio_codec.py:160-171]()

---

# Page: Speech Language Models (SpeechLM2)

# Speech Language Models (SpeechLM2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/asr/asr_checkpoints.rst](docs/source/asr/asr_checkpoints.rst)
- [docs/source/asr/featured_models.rst](docs/source/asr/featured_models.rst)
- [docs/source/asr/intro.rst](docs/source/asr/intro.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/speechlm2/intro.rst](docs/source/speechlm2/intro.rst)
- [docs/source/speechlm2/nemotron_transcribe.rst](docs/source/speechlm2/nemotron_transcribe.rst)
- [docs/source/speechlm2/vllm_serving.rst](docs/source/speechlm2/vllm_serving.rst)
- [docs/source/starthere/choosing_a_model.rst](docs/source/starthere/choosing_a_model.rst)
- [docs/source/starthere/ten_minutes.rst](docs/source/starthere/ten_minutes.rst)
- [tests/collections/speechlm2/conftest.py](tests/collections/speechlm2/conftest.py)
- [tests/collections/speechlm2/test_default_device_isolation.py](tests/collections/speechlm2/test_default_device_isolation.py)
- [tests/collections/speechlm2/test_duplex_s2s.py](tests/collections/speechlm2/test_duplex_s2s.py)
- [tests/collections/speechlm2/test_duplex_s2s_speech_decoder.py](tests/collections/speechlm2/test_duplex_s2s_speech_decoder.py)
- [tests/collections/speechlm2/test_duplex_stt.py](tests/collections/speechlm2/test_duplex_stt.py)
- [tests/collections/speechlm2/test_force_align.py](tests/collections/speechlm2/test_force_align.py)
- [tests/collections/speechlm2/test_nemotron_voicechat.py](tests/collections/speechlm2/test_nemotron_voicechat.py)
- [tests/collections/speechlm2/test_salm_asr_decoder_multilayerproj.py](tests/collections/speechlm2/test_salm_asr_decoder_multilayerproj.py)

</details>



The SpeechLM2 collection focuses on augmenting pre-trained Large Language Models (LLMs) with speech understanding, transcription, translation, and full-duplex conversational capabilities [docs/source/speechlm2/intro.rst:19-20](). It provides a compact, modular framework that integrates audio perception with diverse LLM backbones, including HuggingFace `AutoModel` and `NeMo Automodel` [docs/source/speechlm2/intro.rst:21]().

This page serves as a high-level parent overview of the SpeechLM2 collection. For comprehensive technical details, implementation specifics, and advanced configurations, please refer to the child pages:
- **6.1** [SALM: Speech-Augmented Language Model](#6.1)
- **6.2** [Duplex Speech Models](#6.2)
- **6.3** [SpeechLM2 Parallelism, Training and Scaling](#6.3)
- **6.4** [vLLM Plugin and HuggingFace Export](#6.4)
- **6.5** [Quantization and Fine-tuning Workflows](#6.5)

---

### SpeechLM2 Architecture and Model Families

SpeechLM2 models generally follow a perception-augmentation pattern where an audio encoder processes speech signals into embeddings that are injected into the LLM's input space using a designated audio placeholder tag [nemo/collections/speechlm2/models/salm.py:169-183](). The collection supports six primary model architectures, spanning text-guided speech understanding, speech-to-speech translation, and real-time duplex voice agents [docs/source/speechlm2/intro.rst:24-34]().

The diagram below maps user-facing tasks and natural language prompts to their underlying SpeechLM2 code entities.

**SpeechLM2 System-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputAudio["Audio Input / Speech Prompt"]
        InputText["Text Instructions / Query"]
        OutputText["Generated Transcript / Response"]
    end

    subgraph "Code Entity Space"
        DataModule["DataModule (nemo/collections/speechlm2/data/datamodule.py)"]
        Dataset["SALMDataset / DuplexS2SDataset (nemo/collections/speechlm2/data/salm_dataset.py)"]
        
        subgraph "Model Implementations"
            SALM["SALM (nemo/collections/speechlm2/models/salm.py)"]
            SALMAuto["SALMAutomodel (nemo/collections/speechlm2/models/salm_automodel.py)"]
            DuplexS2S["DuplexS2SModel (nemo/collections/speechlm2/models/duplex_s2s.py)"]
            VoiceChat["NemotronVoiceChat (nemo/collections/speechlm2/models/nemotron_voicechat.py)"]
        end

        Perception["AudioPerceptionModule (nemo/collections/speechlm2/modules/perception.py)"]
        LLM["LLM Backbone (HF Transformers / NeMo Automodel)"]
    end

    InputAudio --> DataModule
    InputText --> DataModule
    DataModule --> Dataset
    Dataset --> SALM
    Dataset --> SALMAuto
    Dataset --> DuplexS2S
    SALM --> Perception
    SALMAuto --> Perception
    DuplexS2S --> Perception
    Perception --> LLM
    LLM --> OutputText
    VoiceChat --> DuplexS2S
```
Sources: [docs/source/speechlm2/intro.rst:24-35](), [nemo/collections/speechlm2/models/salm.py:56-88](), [nemo/collections/speechlm2/models/salm_automodel.py:46-110]()

For deep dives into SALM variants, perception modules, THD packing, and duplex architectures, see **[SALM: Speech-Augmented Language Model](#6.1)** and **[Duplex Speech Models](#6.2)**.

---

### Parallelism, Training and Scaling

To train massive multimodal models efficiently, SpeechLM2 integrates with Lhotse for dynamic batching and utilizes PyTorch's distributed tensor infrastructure [docs/source/speechlm2/intro.rst:22](). The training framework supports multi-dimensional device meshes combining Pipeline Parallelism (PP), Data Parallelism (DP), Context Parallelism (CP), and Tensor Parallelism (TP) via `AutomodelParallelStrategy` [nemo/collections/speechlm2/parts/parallel.py:161-180](). Furthermore, it enables advanced Mixture-of-Experts (MoE) optimizations like Grouped GEMM and DeepEP when scaling models such as NVIDIA Nemotron [docs/source/speechlm2/intro.rst:29]().

The following diagram associates parallelism concepts with their codebase implementation components.

**Parallelism Strategy to Code Mapping**
```mermaid
graph LR
    subgraph "Parallelism Dimensions"
        FSDP2["FSDP2 Sharding"]
        TP["Tensor Parallel"]
        EP["Expert Parallel (MoE)"]
        CP["Context Parallel"]
    end

    subgraph "Code Entity Space"
        APS["AutomodelParallelStrategy (nemo/collections/speechlm2/parts/parallel.py)"]
        DTensor["PyTorch DTensor API"]
        DeepEP["DeepEP Communication Primitives"]
        THD["THD Packed Sequences (nemo/collections/speechlm2/parts/packed_sequences.py)"]
    end

    APS --> FSDP2
    APS --> TP
    APS --> EP
    APS --> CP
    CP --> THD
    EP --> DeepEP
    FSDP2 --> DTensor
```
Sources: [nemo/collections/speechlm2/parts/parallel.py:161-220](), [docs/source/speechlm2/intro.rst:22](), [nemo/collections/speechlm2/parts/packed_sequences.py:38-88]()

For details on device mesh configuration, FSDP2 sharding, expert parallelism, and optim_setup, see **[SpeechLM2 Parallelism, Training and Scaling](#6.3)**.

---

### vLLM Serving and HuggingFace Export

SpeechLM2 provides robust production serving tools via a dedicated vLLM plugin and export utilities [docs/source/speechlm2/vllm_serving.rst:4-7](). The vLLM plugin registers SALM architectures, supporting high-throughput inference, Multi-Token Prediction (MTP) speculative decoding [docs/source/speechlm2/vllm_serving.rst:64-75](), and audio encoder CUDA graph capture for reduced kernel launch overhead [docs/source/speechlm2/vllm_serving.rst:111-135](). Additionally, checkpoints can be converted and exported to the HuggingFace Hub using `HFHubMixin` and transformation scripts [docs/source/speechlm2/vllm_serving.rst:4]().

Sources: [docs/source/speechlm2/vllm_serving.rst:4-135](), [nemo/collections/speechlm2/models/salm.py:56]()

For complete instructions on setting up the vLLM plugin, MTP decoding, encoder CUDA graphs, and HuggingFace export, see **[vLLM Plugin and HuggingFace Export](#6.4)**.

---

### Quantization and Fine-Tuning Workflows

To optimize footprint and inference latency, SpeechLM2 includes a quantization toolkit (`scripts/speechlm2/quantization`) supporting activation calibration, FP8 encoder/MTP quantization, and decoder quantization [docs/source/speechlm2/intro.rst:19-22](). Furthermore, fine-tuning toolkits (`examples/speechlm2/finetuning`) provide utilities for checkpoint averaging, contamination checking, vLLM task evaluation, and reinforcement learning fine-tuning [docs/source/speechlm2/intro.rst:19-22]().

Sources: [docs/source/speechlm2/intro.rst:19-35]()

For step-by-step quantization pipelines and fine-tuning instructions, see **[Quantization and Fine-tuning Workflows](#6.5)**.

---

### Data Infrastructure Overview

Data loading for SpeechLM2 models is built on top of Lhotse cutsets and multimodal conversation wrappers, allowing seamless handling of interleaved audio and text turns.

| Dataset Class | Purpose | Code Reference |
| :--- | :--- | :--- |
| `SALMDataset` | Standard speech-text augmentation and prompt formatting | [nemo/collections/speechlm2/data/salm_dataset.py]() |
| `DuplexS2SDataset` | Full-duplex speech-to-speech sequence preparation | [nemo/collections/speechlm2/data/s2s_dataset.py:28-81]() |
| `DuplexSTTDataset` | Real-time speech-to-text generation for conversational agents | [tests/collections/speechlm2/test_duplex_stt.py:24-25]() |

Sources: [nemo/collections/speechlm2/data/datamodule.py:25-71](), [nemo/collections/speechlm2/data/salm_dataset.py](), [nemo/collections/speechlm2/data/s2s_dataset.py:28-81]()

---

# Page: SALM: Speech-Augmented Language Model

# SALM: Speech-Augmented Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/parts/mixins/interctc_mixin.py](nemo/collections/asr/parts/mixins/interctc_mixin.py)
- [nemo/collections/speechlm2/models/salm.py](nemo/collections/speechlm2/models/salm.py)
- [nemo/collections/speechlm2/models/salm_asr_decoder.py](nemo/collections/speechlm2/models/salm_asr_decoder.py)
- [nemo/collections/speechlm2/models/salm_automodel.py](nemo/collections/speechlm2/models/salm_automodel.py)
- [nemo/collections/speechlm2/parts/ctc_timestamp_utils.py](nemo/collections/speechlm2/parts/ctc_timestamp_utils.py)
- [nemo/collections/speechlm2/vllm/salm/ctc_timestamps.py](nemo/collections/speechlm2/vllm/salm/ctc_timestamps.py)
- [nemo/collections/speechlm2/vllm/salm/model.py](nemo/collections/speechlm2/vllm/salm/model.py)
- [tests/collections/asr/test_asr_interctc_models.py](tests/collections/asr/test_asr_interctc_models.py)
- [tests/collections/asr/test_ctc_timestamp_alignment.py](tests/collections/asr/test_ctc_timestamp_alignment.py)
- [tests/collections/speechlm2/test_perception_packed_sequence.py](tests/collections/speechlm2/test_perception_packed_sequence.py)
- [tests/collections/speechlm2/test_salm.py](tests/collections/speechlm2/test_salm.py)
- [tests/collections/speechlm2/test_salm_asr_decoder.py](tests/collections/speechlm2/test_salm_asr_decoder.py)
- [tests/collections/speechlm2/test_salm_automodel.py](tests/collections/speechlm2/test_salm_automodel.py)
- [tests/collections/speechlm2/test_salm_automodel_lora.py](tests/collections/speechlm2/test_salm_automodel_lora.py)
- [tests/collections/speechlm2/test_salm_automodel_pee.py](tests/collections/speechlm2/test_salm_automodel_pee.py)
- [tests/collections/speechlm2/test_vllm_ctc_timestamps.py](tests/collections/speechlm2/test_vllm_ctc_timestamps.py)

</details>



## Purpose and Scope
This page covers the Speech-Augmented Language Model (SALM) framework within the NVIDIA NeMo Speech collection (`speechlm2`). It details the core model classes (`SALM`, `SALMAutomodel`, and `SALMASRDecoder`), the audio perception and feature extraction modules, the `audio_locator_tag` embedding splicing mechanism, THD (Total length, Head, Dimension) sequence packing, Multi-Token Prediction (MTP) heads, LoRA and parameter freezing workflows, and context parallelism utilities.

---

## Architecture Overview

SALM models follow a perception-then-generation paradigm where an acoustic speech encoder extracts representations from raw audio signals, which are then projected and spliced into the embedding space of a decoder-only Large Language Model (LLM).

### Core Model Classes
*   **`SALM`**: Standard implementation leveraging HuggingFace `AutoModelForCausalLM` [nemo/collections/speechlm2/models/salm.py:72-76](). It detaches and manages token embedding tables outside the LLM wrapper to prevent conflicts with distributed parallelism hooks [nemo/collections/speechlm2/models/salm.py:77-80]().
*   **`SALMAutomodel`**: Advanced Lightning module built on top of `NeMoAutoModelForCausalLM` [nemo/collections/speechlm2/models/salm_automodel.py:65](). It natively integrates with FSDP2, tensor parallelism, Liger kernels, and Multi-Token Prediction (MTP) heads [nemo/collections/speechlm2/models/salm_automodel.py:93-112]().
*   **`NeMoSpeechLMForConditionalGeneration`**: Backbone-agnostic vLLM registered model class that composes NeMo perception encoders with hybrid language backbones [nemo/collections/speechlm2/vllm/salm/model.py:117-124]().

### Diagram: Model Architecture Bridge (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Audio["Raw Audio Waveform"]
        NL_Prompt["Text Prompt with Audio Placeholder"]
        NL_LLM["Causal Language Model"]
    end

    subgraph "Code_Entity_Space"
        AudioPerceptionModule["AudioPerceptionModule"]
        SALMAutomodel["SALMAutomodel"]
        SALM["SALM"]
        NeMoSpeechLMForConditionalGeneration["NeMoSpeechLMForConditionalGeneration"]
        ConformerEncoder["ConformerEncoder"]
        IdentityConnector["IdentityConnector"]
    end

    NL_Audio --> AudioPerceptionModule
    NL_Prompt --> SALMAutomodel
    AudioPerceptionModule --> ConformerEncoder
    ConformerEncoder --> IdentityConnector
    SALMAutomodel --> SALM
    SALM --> NeMoSpeechLMForConditionalGeneration
    NeMoSpeechLMForConditionalGeneration --> NL_LLM
```
Sources: [nemo/collections/speechlm2/models/salm.py:72-80](), [nemo/collections/speechlm2/models/salm_automodel.py:65-115](), [nemo/collections/speechlm2/vllm/salm/model.py:117-124](), [nemo/collections/speechlm2/modules/perception.py:28-84]()

---

## AudioPerceptionModule

The `AudioPerceptionModule` serves as the feature extraction and projection pipeline between raw speech input and the language model [nemo/collections/speechlm2/modules/perception.py:28-30]().

### Key Components
1.  **Preprocessor**: Converts raw waveforms into Mel-spectrogram features (e.g., `AudioToMelSpectrogramPreprocessor`) [tests/collections/speechlm2/test_salm.py:96-110]().
2.  **Encoder**: Typically a `ConformerEncoder` or `ParallelExpertEncoder`, which can be wrapped to extract intermediate layer representations [tests/collections/speechlm2/test_salm.py:69-90]().
3.  **Modality Adapter**: Projects encoder hidden dimensions to match the LLM embedding size using components such as `IdentityConnector`, `MultiLayerProjectionConnector`, or `QformerConnector` [tests/collections/speechlm2/test_salm.py:92-95]().
4.  **Token Equivalent Duration**: Computes the duration (in seconds) corresponding to a single perception output token, which scales length calculations in multimodal conversations [tests/collections/speechlm2/test_salm.py:147]().

Sources: [nemo/collections/speechlm2/modules/perception.py:28-101](), [tests/collections/speechlm2/test_salm.py:59-111]()

---

## Audio Locator Tag Splicing and Sequence Packing

### Splicing Mechanism
Prompts containing audio inputs embed a special `audio_locator_tag` (e.g., `<|audioplaceholder|>`) [tests/collections/speechlm2/test_salm.py:55](). During preparation, the dataset pipeline and forward pass tokenize the text, locate the tag token IDs, and substitute them with the projected audio embedding sequence via `replace_placeholders_and_build_targets` [nemo/collections/speechlm2/models/salm.py:206-224]().

### THD Sequence Packing
To optimize GPU memory utilization and training throughput across variable-length audio-text sequences, `SALMAutomodel` supports **THD (Total length, Head, Dimension)** sequence packing [nemo/collections/speechlm2/parts/packed_sequences.py:38-49](). 
*   Packs multiple sequences into a single continuous tensor, eliminating zero-padding overhead [nemo/collections/speechlm2/parts/packed_sequences.py:168-171]().
*   Generates cumulative sequence length tensors (`cu_seqlens`) required by varlen FlashAttention kernels [nemo/collections/speechlm2/parts/packed_sequences.py:85-87]().

### Diagram: Splicing and Packing Pipeline (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Conversation["Multimodal Conversation Turn"]
    end

    subgraph "Code_Entity_Space"
        SALMDataset["SALMDataset"]
        replace_placeholders["replace_placeholders_and_build_targets"]
        encode_audio["encode_audio_with_optional_chunking"]
        pack_audio["pack_audio_into_text_embeds"]
        FlashAttention["FlashAttention (THD Format)"]
    end

    NL_Conversation --> SALMDataset
    SALMDataset --> replace_placeholders
    SALMDataset --> encode_audio
    encode_audio --> pack_audio
    replace_placeholders --> pack_audio
    pack_audio --> FlashAttention
```
Sources: [nemo/collections/speechlm2/models/salm.py:180-224](), [nemo/collections/speechlm2/parts/packed_sequences.py:38-88](), [tests/collections/speechlm2/test_salm.py:121-168]()

---

## Distributed Training, Scaling, LoRA, and Freezing

### Context Parallelism (CP) and Parallel Strategies
*   **CP Helpers**: Functions like `split_for_cp` and `gather_from_cp` shard and recombine multimodal embedding tensors across context parallel ranks [nemo/collections/speechlm2/parts/cp_helpers.py:26-38]().
*   **`AutomodelParallelStrategy`**: Configures device meshes for FSDP2, Tensor Parallelism (TP), Context Parallelism (CP), and Expert Parallelism (EP) [nemo/collections/speechlm2/parts/parallel.py:161-167]().

### LoRA and Parameter Freezing
`SALMAutomodel` supports parameter-efficient fine-tuning via PEFT/LoRA integration [nemo/collections/speechlm2/parts/automodel_lora.py:31-36]().
*   **`make_peft_config`**: Converts OmegaConf dictionaries into PEFT configurations while automatically normalizing leaf module names with wildcard prefixes (`*.q_proj`) [tests/collections/speechlm2/test_salm_automodel_lora.py:132-177]().
*   **`ensure_lora_trainable`**: Validates that injected LoRA adapters remain trainable while respecting global freezing rules specified by `freeze_params` and `prevent_freeze_params` [tests/collections/speechlm2/test_salm_automodel_lora.py:70-71]().

Sources: [nemo/collections/speechlm2/parts/cp_helpers.py:26-38](), [nemo/collections/speechlm2/parts/parallel.py:118-167](), [nemo/collections/speechlm2/parts/automodel_lora.py:31-36](), [tests/collections/speechlm2/test_salm_automodel_lora.py:58-177]()

---

## Specialized Variants and Utilities

### `SALMASRDecoder`
The `SALMASRDecoder` model variant couples the speech-augmented language model with an auxiliary ASR decoder architecture, supporting joint text generation and transcription tasks [tests/collections/speechlm2/test_salm_asr_decoder.py:28-114]().

### Encoder Chunking
To prevent out-of-memory errors on long-form audio recordings, `encode_audio_with_optional_chunking` splits inputs into configurable temporal segments (e.g., 30-second windows), processes them independently through the perception module, and concatenates the resulting embeddings [nemo/collections/speechlm2/parts/encoder_chunking.py:25-40]().

### Multi-Token Prediction (MTP)
`SALMAutomodel` integrates MTP head support to predict multiple future tokens simultaneously during training [nemo/collections/speechlm2/models/salm_automodel.py:132-145](). It computes auxiliary multi-depth cross-entropy losses and evaluates teacher-forced agreement metrics [nemo/collections/speechlm2/models/salm_automodel.py:40-47]().

Sources: [tests/collections/speechlm2/test_salm_asr_decoder.py:58-117](), [nemo/collections/speechlm2/parts/encoder_chunking.py:25-70](), [nemo/collections/speechlm2/models/salm_automodel.py:40-47,132-145]()

---

# Page: Duplex Speech Models

# Duplex Speech Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/speechlm2/models.rst](docs/source/speechlm2/models.rst)
- [nemo/collections/speechlm2/data/duplex_stt_dataset.py](nemo/collections/speechlm2/data/duplex_stt_dataset.py)
- [nemo/collections/speechlm2/models/duplex_stt_model.py](nemo/collections/speechlm2/models/duplex_stt_model.py)
- [nemo/collections/speechlm2/parts/hf_hub.py](nemo/collections/speechlm2/parts/hf_hub.py)
- [tests/collections/speechlm2/conftest.py](tests/collections/speechlm2/conftest.py)
- [tests/collections/speechlm2/test_default_device_isolation.py](tests/collections/speechlm2/test_default_device_isolation.py)
- [tests/collections/speechlm2/test_duplex_eartts.py](tests/collections/speechlm2/test_duplex_eartts.py)
- [tests/collections/speechlm2/test_duplex_s2s.py](tests/collections/speechlm2/test_duplex_s2s.py)
- [tests/collections/speechlm2/test_duplex_s2s_speech_decoder.py](tests/collections/speechlm2/test_duplex_s2s_speech_decoder.py)
- [tests/collections/speechlm2/test_duplex_stt.py](tests/collections/speechlm2/test_duplex_stt.py)
- [tests/collections/speechlm2/test_early_interruption.py](tests/collections/speechlm2/test_early_interruption.py)
- [tests/collections/speechlm2/test_force_align.py](tests/collections/speechlm2/test_force_align.py)
- [tests/collections/speechlm2/test_hf_hub.py](tests/collections/speechlm2/test_hf_hub.py)
- [tests/collections/speechlm2/test_init_from_checkpoint.py](tests/collections/speechlm2/test_init_from_checkpoint.py)
- [tests/collections/speechlm2/test_nemotron_voicechat.py](tests/collections/speechlm2/test_nemotron_voicechat.py)
- [tests/collections/speechlm2/test_salm_asr_decoder_multilayerproj.py](tests/collections/speechlm2/test_salm_asr_decoder_multilayerproj.py)

</details>



## Purpose and Scope
This page covers the architectures, data pipelines, and early interruption handling mechanisms for full-duplex conversational AI models in the NeMo SpeechLM2 collection (`[docs/source/speechlm2/models.rst:4-5]()`, `[tests/collections/speechlm2/test_duplex_stt.py:25-25]()`). It details `DuplexSTTModel`, `DuplexEarTTSModel`, `DuplexS2SModel`, the speech-decoder variant, `NemotronVoiceChat`, truncation-based early interruption augmentation, and specialized duplex data pipelines.

Sources: `[docs/source/speechlm2/models.rst:4-5]`, `[tests/collections/speechlm2/test_duplex_stt.py:25-25]`

---

## Duplex Model Architectures

The NeMo SpeechLM2 collection provides several specialized models designed for simultaneous listening and speaking (full-duplex conversation):

| Model Class | Role | Core Components | Source Pointer |
| :--- | :--- | :--- | :--- |
| `DuplexSTTModel` | Streaming ASR + LLM | Audio Perception Module, LLM Backbone, Optional ASR Head | `[tests/collections/speechlm2/test_duplex_stt.py:25-25]()` |
| `DuplexEARTTS` | Interruption-Aware TTS | `RVQEARTTSModel`, `RVQVAEModel`, Gated Fusion | `[tests/collections/speechlm2/test_duplex_eartts.py:34-34]()` |
| `DuplexS2SModel` | End-to-End Speech-to-Speech | Audio Perception, LLM Backbone, Codec Integration | `[tests/collections/speechlm2/test_duplex_s2s.py:24-24]()` |
| `NemotronVoiceChat` | Voice Chat Pipeline | Combined STT/TTS and Conversational Flow | `[tests/collections/speechlm2/test_nemotron_voicechat.py:25-25]()` |

### DuplexSTTModel Implementation
`DuplexSTTModel` processes user audio streams while generating agent text responses or auxiliary user transcriptions (`[tests/collections/speechlm2/test_duplex_stt.py:41-95]()`). When `predict_user_text` is enabled, it utilizes an auxiliary ASR head to predict user text transcripts alongside agent responses (`[tests/collections/speechlm2/test_duplex_stt.py:78-78]()`).

**Natural Language to Code Entity Space: DuplexSTTModel**
```mermaid
graph TD
    subgraph "DuplexSTTModel Architecture"
        UserAudio["User Audio Stream"] --> Preprocessor["AudioToMelSpectrogramPreprocessor"]
        Preprocessor --> Encoder["ConformerEncoder"]
        Encoder --> Adapter["IdentityConnector"]
        Adapter --> LLM["LLM Backbone [pretrained_llm]"]
        LLM --> AgentText["Agent Text Tokens"]
        LLM --> ASRHead["Optional ASR Head [predict_user_text]"]
    end
```

### DuplexEarTTSModel (DuplexEARTTS)
`DuplexEARTTS` handles real-time text-to-speech generation conditioned on live user audio via an audio codec "ear" channel (`[docs/source/speechlm2/models.rst:12-28]()`). 

Key architectural components include:
- **Gated Fusion (`GatedProjectedSumRMSNorm`)**: Combines text and user audio feature representations (`[docs/source/speechlm2/models.rst:19-19]()`).
- **Subword-Aware Embeddings (`SubwordFlagEmbedding`)**: Improves pronunciation for multi-token words (`[docs/source/speechlm2/models.rst:20-20]()`).
- **Custom BOS/EOS Embeddings (`BOSEOSEmbedding`)**: Manages conversational turn-taking and interruptions (`[docs/source/speechlm2/models.rst:21-21]()`).

**Natural Language to Code Entity Space: DuplexEARTTS**
```mermaid
graph LR
    subgraph "DuplexEARTTS [nemo.collections.speechlm2.models.DuplexEARTTS]"
        Text["Input Text Tokens"] --> TTS["RVQEARTTSModel [self.tts_model]"]
        UserAudio["User Audio Stream"] --> Codec["RVQVAEModel [self.audio_codec]"]
        Codec --> Fusion["GatedProjectedSumRMSNorm"]
        TTS --> Fusion
        Fusion --> MoG["Mixture-of-Gaussians Head [mog_head]"]
        MoG --> Vocoder["RVQVAEModel Decoder"]
        Vocoder --> AudioOut["Generated Agent Audio"]
    end
```

Sources: `[docs/source/speechlm2/models.rst:12-32]`, `[tests/collections/speechlm2/test_duplex_eartts.py:34-34]`, `[tests/collections/speechlm2/test_duplex_stt.py:25-95]`, `[tests/collections/speechlm2/test_nemotron_voicechat.py:25-25]`

---

## Early Interruption Handling

To train models to handle user barge-ins and interruptions naturally, `DuplexSTTDataset` and related duplex datasets incorporate an early interruption augmentation mechanism (`[tests/collections/speechlm2/test_early_interruption.py:38-52]()`, `[nemo/collections/speechlm2/data/duplex_stt_dataset.py:121-160]()`).

### Truncation and Overlap Logic
The method `_apply_early_interruption_augmentation` simulates a user interrupting the assistant mid-turn (`[nemo/collections/speechlm2/data/duplex_stt_dataset.py:121-129]()`). 

1. It identifies agent turn boundaries using `bos_id` and `eos_id` tokens (`[nemo/collections/speechlm2/data/duplex_stt_dataset.py:131-138]()`).
2. It locates non-padding content tokens within each turn (`[nemo/collections/speechlm2/data/duplex_stt_dataset.py:143-151]()`).
3. It selects a random cutoff point and shifts the `eos_id` forward, adding a configured number of overlap tokens (`early_interruption_overlap_tokens`) so the assistant continues briefly past the interruption point before stopping (`[tests/collections/speechlm2/test_early_interruption.py:96-103]()`, `[nemo/collections/speechlm2/data/duplex_stt_dataset.py:135-156]`).

Sources: `[tests/collections/speechlm2/test_early_interruption.py:38-108]`, `[nemo/collections/speechlm2/data/duplex_stt_dataset.py:121-160]`

---

## Duplex Data Pipeline

Duplex models rely on specialized dataset implementations that map conversation turns, roles, and temporal audio-text alignments using Lhotse `CutSet` structures (`[nemo/collections/speechlm2/data/duplex_stt_dataset.py:36-68]()`, `[tests/collections/speechlm2/test_duplex_s2s.py:112-121]()`).

### Key Dataset Classes

- **`DuplexSTTDataset`**: Processes standard ASR, AST, and conversational data without requiring target audio (`[nemo/collections/speechlm2/data/duplex_stt_dataset.py:36-41]()`). Supports role swapping (`aug_by_swap_role`), word alignment (`ForceAligner`), and noise/room impulse augmentations (`[nemo/collections/speechlm2/data/duplex_stt_dataset.py:59-112]()`).
- **`DuplexS2SDataset`**: Constructs bidirectional target and source token channels aligned with source and target audio recordings for end-to-end speech-to-speech training (`[tests/collections/speechlm2/test_duplex_s2s.py:112-184]()`).
- **`DuplexEARTTSDataset`**: Manages frame-level alignment between text tokens and codec frames for streaming speech synthesis (`[tests/collections/speechlm2/test_duplex_eartts.py:29-33]()`).

Sources: `[nemo/collections/speechlm2/data/duplex_stt_dataset.py:36-112]`, `[tests/collections/speechlm2/test_duplex_s2s.py:112-184]`

---

## Model Loading and HuggingFace Hub Integration

Duplex models leverage `HFHubMixin` for pretrained checkpoint loading and serialization on HuggingFace Hub (`[nemo/collections/speechlm2/parts/hf_hub.py:30-35]`, `[tests/collections/speechlm2/test_hf_hub.py:32-35]()`).

### Security and Configuration Rules
- **Remote Code Policy**: `trust_remote_code` is explicitly enforced from caller parameters, overriding checkpoint-stored configurations to prevent unauthorized code execution (`[nemo/collections/speechlm2/parts/hf_hub.py:62-65]()`, `[tests/collections/speechlm2/test_hf_hub.py:84-97]()`).
- **Local Artifact Injection**: `_inject_local_artifact_paths` resolves relative paths for constituent LLMs and audio backbones when loading from local directories (`[nemo/collections/speechlm2/parts/hf_hub.py:102-102]`, `[tests/collections/speechlm2/test_hf_hub.py:147-172]()`).

Sources: `[nemo/collections/speechlm2/parts/hf_hub.py:30-143]`, `[tests/collections/speechlm2/test_hf_hub.py:32-189]`

---

# Page: SpeechLM2 Parallelism, Training and Scaling

# SpeechLM2 Parallelism, Training and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/train-dflash/SKILL.md](.claude/skills/train-dflash/SKILL.md)
- [docs/source/speechlm2/dflash_training.rst](docs/source/speechlm2/dflash_training.rst)
- [docs/source/speechlm2/speculative_decoding.rst](docs/source/speechlm2/speculative_decoding.rst)
- [docs/source/speechlm2/training_and_scaling.rst](docs/source/speechlm2/training_and_scaling.rst)
- [examples/speechlm2/conf/dflash.yaml](examples/speechlm2/conf/dflash.yaml)
- [examples/speechlm2/dflash_train.py](examples/speechlm2/dflash_train.py)
- [examples/speechlm2/prepare_rl_export_config.py](examples/speechlm2/prepare_rl_export_config.py)
- [nemo/__init__.py](nemo/__init__.py)
- [nemo/collections/speechlm2/parts/ctc_timestamp_checkpoint.py](nemo/collections/speechlm2/parts/ctc_timestamp_checkpoint.py)
- [nemo/collections/speechlm2/parts/fused_adam_checkpoint.py](nemo/collections/speechlm2/parts/fused_adam_checkpoint.py)
- [nemo/collections/speechlm2/parts/parallel.py](nemo/collections/speechlm2/parts/parallel.py)
- [nemo/collections/speechlm2/parts/pretrained.py](nemo/collections/speechlm2/parts/pretrained.py)
- [nemo/collections/speechlm2/parts/refit_verification.py](nemo/collections/speechlm2/parts/refit_verification.py)
- [nemo/collections/speechlm2/parts/weight_loading.py](nemo/collections/speechlm2/parts/weight_loading.py)
- [tests/collections/speechlm2/test_ctc_timestamp_checkpoint.py](tests/collections/speechlm2/test_ctc_timestamp_checkpoint.py)
- [tests/collections/speechlm2/test_dflash_train.py](tests/collections/speechlm2/test_dflash_train.py)
- [tests/collections/speechlm2/test_fused_adam_checkpoint.py](tests/collections/speechlm2/test_fused_adam_checkpoint.py)

</details>



This page covers the advanced distributed training strategies, parallelism configurations, checkpoint management, and scaling techniques utilized in the SpeechLM2 collection. For large-scale Speech-Augmented Language Models (SALM), standard Data Parallelism (DDP) is insufficient due to the heavy memory requirements of LLM backbones and audio perception modules. SpeechLM2 leverages **NeMo Automodel** to provide a unified interface for multi-dimensional parallelism (DP, TP, CP, EP) and FSDP2 sharding, alongside specialized checkpoint adapters, continuation tools, and speculative draft training (`dFlash`).

---

## 1. AutomodelParallelStrategy and Device Mesh

The `AutomodelParallelStrategy` is a custom PyTorch Lightning strategy defined in `nemo.collections.speechlm2.parts.parallel.AutomodelParallelStrategy` [nemo/collections/speechlm2/parts/parallel.py:161](). It acts as a bridge between the Lightning `Trainer` and the NeMo Automodel orchestration layer, delegating topology resolution to Automodel's `DistributedSetup` builder [nemo/collections/speechlm2/parts/parallel.py:162-166]().

Unlike standard DDP, this strategy requires the model to implement a `configure_model()` method that defines how layers are sharded and parallelized across the configured device mesh.

### Parallelism Dimensions
SpeechLM2 supports multiple dimensions of parallelism that combine into a multi-dimensional device mesh:

| Dimension | Config Key | Description |
| :--- | :--- | :--- |
| **FSDP2** | `dp_size` | Shards parameters, gradients, and optimizer states across the DP group, dramatically reducing per-GPU memory overhead. |
| **Tensor (TP)** | `tp_size` | Splits individual weight matrices across GPUs (column-wise or row-wise). |
| **Context (CP)** | `cp_size` | Distributes sequence processing across GPUs. Used for packed-sequence training where each utterance spans segments. |
| **Expert (EP)** | `ep_size` | Routes MoE (Mixture of Experts) experts across GPUs, reusing the FSDP2 data-parallel axis. |
| **Hybrid (HSDP)** | `dp_replicate_size` | Adds replication groups around FSDP2 sharding for optimal scaling on large clusters. |

### Device Mesh and Model Configuration
The `SALMAutomodel` class implements `configure_model()` to initialize the LLM backbone and perception modules using the mesh defined by the strategy [nemo/collections/speechlm2/models/salm_automodel.py:75-76]().

**Diagram: Strategy to Model Initialization Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LightningTrainer"] --> B["AutomodelParallelStrategy"]
    end
    
    subgraph "CodeEntitySpace"
        B --> C["AutomodelParallelStrategy.create_device_mesh()"]
        C --> D["SALMAutomodel.configure_model()"]
        D --> E["load_pretrained_automodel_llm()"]
        E --> F["setup_speech_encoder()"]
    end

    style A fill:none,stroke-dasharray: 5 5
    style E fill:none,stroke-dasharray: 5 5
```
Sources: [nemo/collections/speechlm2/parts/parallel.py:161-220](), [nemo/collections/speechlm2/models/salm_automodel.py:46-76]()

---

## 2. Expert Parallelism, Sequence Packing and Constraints

For MoE backbones like NVIDIA Nemotron-3 Nano, SpeechLM2 utilizes Expert Parallelism (EP) combined with sequence packing to maximize GPU utilization.

### THD Sequence Packing and Validation
The functions in `nemo.collections.speechlm2.parts.packed_sequences` concatenate a multi-utterance minibatch into a single packed sequence of shape `[T_total, H]` [nemo/collections/speechlm2/parts/packed_sequences.py:14-21](). 

However, certain combinations of parallelism and sequence formats are incompatible. The function `validate_parallelism_compatibility` in `nemo/collections/speechlm2/parts/parallel.py` catches these invalid configurations [nemo/collections/speechlm2/parts/parallel.py:110-118]():
1. **BSHD + CP > 1**: Transformer Engine's fused-attention CP path rejects `padding_causal`, leading to NaN gradients [nemo/collections/speechlm2/parts/parallel.py:154-159]().
2. **THD + Non-TE Attention**: THD packing requires TE due to SDPA limitations with 2D layouts [nemo/collections/speechlm2/parts/parallel.py:34-42]().
3. **THD + Blackwell (sm_120)**: Requires `NVTE_FUSED_ATTN=0` to avoid a cuDNN bug amplifying gradients [nemo/collections/speechlm2/parts/parallel.py:135-142]().

**Diagram: Sequence Packing and Parallel Execution Flow**
```mermaid
graph LR
    subgraph "DataPipelineSpace"
        DS["LhotseCutSet"] --> BDL["BroadcastingDataLoader"]
    end

    subgraph "ParallelExecutionSpace"
        BDL -->|"Broadcast"| PS["pack_audio_into_text_embeds"]
        PS -->|"THD Format"| FWD["SALMAutomodel.forward"]
        FWD -->|"Check Compatibility"| VPC["validate_parallelism_compatibility"]
    end

    subgraph "CodeEntitySpace"
        BDL -.->|"ref"| BDL_CLASS["nemo.collections.common.data.lhotse.broadcasting.BroadcastingDataLoader"]
        PS -.->|"ref"| PS_FUNC["nemo.collections.speechlm2.parts.packed_sequences.pack_audio_into_text_embeds"]
        VPC -.->|"ref"| VPC_FUNC["nemo.collections.speechlm2.parts.parallel.validate_parallelism_compatibility"]
    end

    style BDL_CLASS fill:none,stroke-dasharray: 5 5
    style PS_FUNC fill:none,stroke-dasharray: 5 5
    style VPC_FUNC fill:none,stroke-dasharray: 5 5
```
Sources: [nemo/collections/speechlm2/parts/packed_sequences.py:1-88](), [nemo/collections/speechlm2/parts/parallel.py:34-159]()

---

## 3. Fused Adam Checkpointing and State Management

When training with Transformer Engine's `FusedAdam` optimizer using BF16 moments (`exp_avg`, `exp_avg_sq`) and master weights, distributed checkpointing (DCP) requires specialized handling so that checkpoint states load directly into live GPU buffers without allocating duplicate parameters [tests/collections/speechlm2/test_fused_adam_checkpoint.py:13-34]().

### FusedAdamRestoreOptimizer
Defined in `nemo/collections/speechlm2/parts/fused_adam_checkpoint.py`, the `FusedAdamRestoreOptimizer` exposes compact live buffers to DCP and applies loaded group metadata without triggering TE's bulk serializers [nemo/collections/speechlm2/parts/fused_adam_checkpoint.py:24-30]().

* **`get_fused_adam_restore_optimizer`**: Validates optimizer compatibility (checking unscaled state methods, BF16 moment types, and master weight settings) before wrapping the optimizer for DCP restore [nemo/collections/speechlm2/parts/fused_adam_checkpoint.py:56-92]().
* **Strict Coverage**: `checkpoint_load_state` in `nemo/collections/speechlm2/parts/weight_loading.py` enforces strict canonical parameter coverage, rejecting missing parameters or shape mismatches before DCP writes to storage [nemo/collections/speechlm2/parts/weight_loading.py:28-37]().

Sources: [nemo/collections/speechlm2/parts/fused_adam_checkpoint.py:1-92](), [tests/collections/speechlm2/test_fused_adam_checkpoint.py:1-157](), [nemo/collections/speechlm2/parts/weight_loading.py:15-82]()

---

## 4. Learning Rate-Only Resume (`ScaleRestoredLearningRate`)

When continuing a checkpoint with a reduced learning rate while preserving the original cosine schedule horizon, `ScaleRestoredLearningRate` applies a one-time reduction to restored `CosineAnnealing` schedules [docs/source/speechlm2/training_and_scaling.rst:107-117]().

### Callback Mechanics
* Preserves optimizer moments, scheduler position, model weights, and the global step [docs/source/speechlm2/training_and_scaling.rst:110-113]().
* Requires exactly one optimizer and one `CosineAnnealing` scheduler, matching base and minimum LR parameters [docs/source/speechlm2/training_and_scaling.rst:114-116]().
* Must be configured in training YAML alongside an absolute path ending in `step=<source_step>.ckpt` [docs/source/speechlm2/training_and_scaling.rst:118-148]().

Sources: [docs/source/speechlm2/training_and_scaling.rst:105-159]()

---

## 5. dFlash Speculative Draft Training

SpeechLM2 supports training compact speculative draft models (`dFlash` and `dFlash2`) against a frozen, audio-conditioned `SALMAutomodel` target using `examples/speechlm2/dflash_train.py` [docs/source/speechlm2/dflash_training.rst:1-10]().

### Architecture and Training Flow
* **`SALMDFlashModule`**: Encapsulates the draft model, captures target features at designated layer taps (e.g., layers `[1, 5, 19, 29, 41, 51]`), and performs in-block convolution and candidate selection for `dFlash2` [docs/source/speechlm2/dflash_training.rst:6-14]().
* **Label Sources**: Configured via `dflash.label_source`. `target_argmax` supervises the draft using the frozen target's greedy next-token predictions under teacher-forced context. `ground_truth` uses reference dataset tokens or offline model-generated transcripts [docs/source/speechlm2/dflash_training.rst:58-76]().
* **Projection-Only Adaptation**: Setting `dflash.projection_only=true` freezes the target, draft decoder, convolutions, and selectors, training only the input feature projection `fc.weight` [docs/source/speechlm2/dflash_training.rst:92-98]().

Sources: [docs/source/speechlm2/dflash_training.rst:1-134](), [examples/speechlm2/dflash_train.py:1-82](), [examples/speechlm2/conf/dflash.yaml:1-67]()

---

## 6. Experiment Launching, SLURM, and SpecAugment Capping

### SLURM Integration
Large-scale training on clusters utilizes SLURM scripts paired with `scripts/speechlm2/auto_launcher_with_seed.sh`, which assigns random seeds per job while leveraging Lhotse's `shard_seed="randomized"` to ensure distinct data parallel seeds across ranks [docs/source/speechlm2/training_and_scaling.rst:20-28]().

### Short-Recording SpecAugment Policy
SpeechLM perception modules automatically cap aggregate time masking at 10% of valid frames for audio recordings shorter than one second [docs/source/speechlm2/training_and_scaling.rst:75-78](). Enabling this policy overrides Numba-based SpecAugment with the vectorized PyTorch implementation to maintain robust masking behavior on short utterances [docs/source/speechlm2/training_and_scaling.rst:80-86]().

Sources: [docs/source/speechlm2/training_and_scaling.rst:8-94]()

---

# Page: vLLM Plugin and HuggingFace Export

# vLLM Plugin and HuggingFace Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/asr/asr_checkpoints.rst](docs/source/asr/asr_checkpoints.rst)
- [docs/source/asr/featured_models.rst](docs/source/asr/featured_models.rst)
- [docs/source/asr/intro.rst](docs/source/asr/intro.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/speechlm2/intro.rst](docs/source/speechlm2/intro.rst)
- [docs/source/speechlm2/nemotron_transcribe.rst](docs/source/speechlm2/nemotron_transcribe.rst)
- [docs/source/speechlm2/vllm_dflash.rst](docs/source/speechlm2/vllm_dflash.rst)
- [docs/source/speechlm2/vllm_serving.rst](docs/source/speechlm2/vllm_serving.rst)
- [docs/source/starthere/choosing_a_model.rst](docs/source/starthere/choosing_a_model.rst)
- [docs/source/starthere/ten_minutes.rst](docs/source/starthere/ten_minutes.rst)
- [examples/speechlm2/to_hf.py](examples/speechlm2/to_hf.py)
- [nemo/collections/asr/models/sortformer_diar_models.py](nemo/collections/asr/models/sortformer_diar_models.py)
- [nemo/collections/speechlm2/parts/dflash.py](nemo/collections/speechlm2/parts/dflash.py)
- [nemo/collections/speechlm2/vllm/salm/__init__.py](nemo/collections/speechlm2/vllm/salm/__init__.py)
- [nemo/collections/speechlm2/vllm/salm/audio.py](nemo/collections/speechlm2/vllm/salm/audio.py)
- [nemo/collections/speechlm2/vllm/salm/backends.py](nemo/collections/speechlm2/vllm/salm/backends.py)
- [nemo/collections/speechlm2/vllm/salm/config.py](nemo/collections/speechlm2/vllm/salm/config.py)
- [nemo/collections/speechlm2/vllm/salm/fp8_encoder.py](nemo/collections/speechlm2/vllm/salm/fp8_encoder.py)
- [nemo/collections/speechlm2/vllm/salm/mtp.py](nemo/collections/speechlm2/vllm/salm/mtp.py)
- [nemo/collections/speechlm2/vllm/salm/precision.py](nemo/collections/speechlm2/vllm/salm/precision.py)
- [nemo/collections/speechlm2/vllm/salm/runtime_compat.py](nemo/collections/speechlm2/vllm/salm/runtime_compat.py)
- [tests/collections/asr/test_packed_pee_grouped.py](tests/collections/asr/test_packed_pee_grouped.py)
- [tests/collections/asr/test_packed_transformer_encoder.py](tests/collections/asr/test_packed_transformer_encoder.py)
- [tests/collections/speechlm2/test_freezing_params.py](tests/collections/speechlm2/test_freezing_params.py)
- [tests/collections/speechlm2/test_pretrained.py](tests/collections/speechlm2/test_pretrained.py)
- [tests/collections/speechlm2/test_salm_dflash.py](tests/collections/speechlm2/test_salm_dflash.py)
- [tests/collections/speechlm2/test_to_hf.py](tests/collections/speechlm2/test_to_hf.py)
- [tests/collections/speechlm2/test_vllm_fp8_encoder.py](tests/collections/speechlm2/test_vllm_fp8_encoder.py)
- [tests/collections/speechlm2/test_vllm_native_processor.py](tests/collections/speechlm2/test_vllm_native_processor.py)
- [tests/collections/speechlm2/test_vllm_output_vocab_mask.py](tests/collections/speechlm2/test_vllm_output_vocab_mask.py)
- [tests/collections/speechlm2/test_vllm_plugin.py](tests/collections/speechlm2/test_vllm_plugin.py)
- [tests/collections/speechlm2/test_vllm_precision.py](tests/collections/speechlm2/test_vllm_precision.py)
- [tests/collections/speechlm2/test_vllm_runtime_compat.py](tests/collections/speechlm2/test_vllm_runtime_compat.py)
- [tests/collections/speechlm2/test_vllm_vocab_padding.py](tests/collections/speechlm2/test_vllm_vocab_padding.py)

</details>



This page covers the infrastructure for deploying Speech-Augmented Language Models (SALM) and Duplex models outside the NeMo ecosystem. It details the **vLLM SALM Plugin** (registration, model class, audio processing, MTP speculative decoding, precision/fp8 encoder, CUDA graphs, and runtime compatibility), the **CTC timestamp serving middleware**, the **`to_hf.py` export pipeline**, and **`HFHubMixin`** [docs/source/speechlm2/vllm_serving.rst:1-10](), [nemo/collections/speechlm2/vllm/salm/__init__.py:16-30]().

---

## 1. vLLM Plugin Registration and Architecture

The vLLM plugin registers NeMo SALM models with vLLM's continuous batching engine using general plugins [nemo/collections/speechlm2/vllm/salm/__init__.py:16-20](). A single model class (`NeMoSpeechLMForConditionalGeneration`) handles multiple backbone families (standard transformers like Qwen, and hybrid Mamba+MoE like NemotronH) by delegating backbone-specific logic dynamically [nemo/collections/speechlm2/vllm/salm/__init__.py:22-29]().

### Configuration and DFlash2 Normalization
The plugin defines `NeMoSpeechLMConfig`, which wraps the text backbone configuration and injects perception modules and audio tags [nemo/collections/speechlm2/vllm/salm/config.py:16-24](). During initialization, `_normalize_dflash2_architecture` maps Automodel DFlash2 training checkpoint architectures to vLLM's canonical `DFlash2DraftModel` runtime [nemo/collections/speechlm2/vllm/salm/__init__.py:54-79]().

```python
def _normalize_dflash2_architecture(hf_config, *, supported_archs=None):
    architectures = getattr(hf_config, "architectures", None) or []
    if len(architectures) != 1 or architectures[0] not in _AUTOMODEL_DFLASH2_ARCHITECTURES:
        return hf_config
    ...
    if "DFlash2DraftModel" in supported_archs and automodel_arch not in supported_archs:
        hf_config.architectures = ["DFlash2DraftModel"]
    return hf_config
```
*[nemo/collections/speechlm2/vllm/salm/__init__.py:54-79]()*

Sources: [docs/source/speechlm2/vllm_serving.rst:1-10](), [nemo/collections/speechlm2/vllm/salm/__init__.py:16-79](), [nemo/collections/speechlm2/vllm/salm/config.py:16-24]().

---

## 2. Audio Processing and MTP Speculative Decoding

### Audio Processing Pipeline
The multimodal processor integrates audio preprocessing directly into vLLM's prompt expansion pipeline [nemo/collections/speechlm2/vllm/salm/audio.py:16-35]().

| Component | Class / Function | Role |
| :--- | :--- | :--- |
| **Processor** | `NeMoSpeechLMMultiModalProcessor` | Replaces placeholder tags with audio feature dimensions [nemo/collections/speechlm2/vllm/salm/audio.py:53-62]() |
| **Special Tokens** | `_ensure_special_tokens` | Ensures O(1) dictionary checks for `<|audio|>` tokens [nemo/collections/speechlm2/vllm/salm/audio.py:96-105]() |
| **Perception Loader** | `_load_nemo_perception` | Restores `AudioPerceptionModule` instances from inline or local configurations [nemo/collections/speechlm2/vllm/salm/audio.py:107-121]() |

### MTP Speculative Decoding
`NeMoSpeechLMMTP` extends vLLM's `NemotronHMTP` to support NeMo-specific checkpoint weight structures, stripping `llm.` prefixes and mapping expert projection layouts [nemo/collections/speechlm2/vllm/salm/mtp.py:47-107]()]:

```python
def _remap_nemo_mtp_weights(
    items: Iterable[tuple[str, torch.Tensor]],
    target_vocab: int | None = None,
    expected_layer_modules: int | None = None,
) -> Iterable[tuple[str, torch.Tensor]]:
    for name, tensor in items:
        if "._extra_state" in name:
            continue
        if not name.startswith("llm."):
            continue
        name = name[len("llm.") :]
        ...
        yield name, tensor
```
*[nemo/collections/speechlm2/vllm/salm/mtp.py:47-107]()*

Sources: [nemo/collections/speechlm2/vllm/salm/audio.py:16-121](), [nemo/collections/speechlm2/vllm/salm/mtp.py:30-148]().

---

## 3. Encoder Precision, CUDA Graphs, and Runtime Compatibility

### Precision Management
The SpeechLM wrapper preserves FP32 parameters for Mamba components (`A`, `D`, and `dt_bias`) across target and MTP draft models [docs/source/speechlm2/vllm_serving.rst:96-108](). MoE routers retain FP32 weights, operands, and output logits to mirror Automodel training constraints [docs/source/speechlm2/vllm_serving.rst:96-108]().

### Audio Encoder CUDA Graphs
To eliminate kernel launch overhead for short audio clips, the plugin supports capturing CUDA graphs for the audio encoder via `encoder_cuda_graphs` and `encoder_compile` [docs/source/speechlm2/vllm_serving.rst:109-135]().

```bash
vllm serve /path/to/vllm-ready-speechlm-checkpoint \
  --trust-remote-code \
  --dtype bfloat16 \
  --hf-overrides '{"encoder_cuda_graphs": true, "encoder_compile": true}'
```
*[docs/source/speechlm2/vllm_serving.rst:121-125]()*

Sources: [docs/source/speechlm2/vllm_serving.rst:96-148]().

---

## 4. CTC Timestamp Serving Middleware

When CTC timestamps are requested during vLLM serving, a single-pass banded CTC word aligner executes alongside standard generation [docs/source/speechlm2/vllm_serving.rst:11-19](). 
* Speaker mapping leverages greedy token distributions retaining speaker-active frame support [docs/source/speechlm2/vllm_serving.rst:14-18]().
* The Sortformer log-probability prior defaults to weight `1.0`, overridable via `ctc_timestamps.speaker_logprob_weight` [docs/source/speechlm2/vllm_serving.rst:20-22]().
* Diarization-assisted word-boundary refinement enforces a default cap of 12 frames (0.96 seconds) [docs/source/speechlm2/vllm_serving.rst:22-24]().

Sources: [docs/source/speechlm2/vllm_serving.rst:11-30]().

---

## 5. HuggingFace Export (`to_hf.py`)

The `to_hf.py` script converts distributed PyTorch Lightning or NeMo-RL checkpoints into HuggingFace Hub compatible `safetensors` packages [examples/speechlm2/to_hf.py:41-94]().

### Key Functions
* `consolidate_state_dict`: Unshards distributed PyTorch `DTensor` parameters into a single CPU-resident state dictionary [examples/speechlm2/to_hf.py:139-150]().
* `prepare_native_export_model_config`: Preserves native MTP topology parameters and enables the canonical dtype serialization adapter [examples/speechlm2/to_hf.py:63-74]().
* `setup_distributed_from_config`: Initializes process groups and creates device meshes based on training Hydra configurations [examples/speechlm2/to_hf.py:117-136]().

Sources: [examples/speechlm2/to_hf.py:41-150]().

---

## 6. HFHubMixin and Interoperability

`HFHubMixin` extends HuggingFace model hub APIs to support NeMo-specific components such as distributed loading via `AutomodelParallelStrategy` and automated artifact injection [nemo/collections/speechlm2/parts/hf_hub.py:26-82]().

### Natural Language to Code Entity Space Mapping (Export & Serving)

**vLLM & HF Export Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["vLLM Model Registration"]
        B["MTP Speculative Decoding"]
        C["HF Checkpoint Export"]
        D["Distributed Mesh Loading"]
    end

    subgraph "Code Entity Space"
        A --> E["nemo.collections.speechlm2.vllm.salm"]
        E -.-> F["NeMoSpeechLMForConditionalGeneration"]
        
        B --> G["nemo.collections.speechlm2.vllm.salm.mtp"]
        G -.-> H["NeMoSpeechLMMTP"]
        
        C --> I["examples/speechlm2/to_hf.py"]
        I -.-> J["consolidate_state_dict()"]
        
        D --> K["nemo.collections.speechlm2.parts.hf_hub"]
        K -.-> L["HFHubMixin"]
    end
```
Sources: [nemo/collections/speechlm2/vllm/salm/__init__.py:16-30](), [nemo/collections/speechlm2/vllm/salm/mtp.py:108-148](), [examples/speechlm2/to_hf.py:139-150](), [nemo/collections/speechlm2/parts/hf_hub.py:26-82]().

---

# Page: Quantization and Fine-tuning Workflows

# Quantization and Fine-tuning Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/finetune-speech-llm/SKILL.md](.claude/skills/finetune-speech-llm/SKILL.md)
- [.claude/skills/quantize-speech-llm/SKILL.md](.claude/skills/quantize-speech-llm/SKILL.md)
- [.claude/skills/rl-finetune-speech-llm/SKILL.md](.claude/skills/rl-finetune-speech-llm/SKILL.md)
- [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md](.claude/skills/rl-finetune-speech-llm/references/ascend-example.md)
- [.claude/skills/rl-finetune-speech-llm/references/data-and-signal.md](.claude/skills/rl-finetune-speech-llm/references/data-and-signal.md)
- [.claude/skills/rl-finetune-speech-llm/references/execution.md](.claude/skills/rl-finetune-speech-llm/references/execution.md)
- [.claude/skills/rl-finetune-speech-llm/references/tasks-and-presets.md](.claude/skills/rl-finetune-speech-llm/references/tasks-and-presets.md)
- [.claude/skills/rl-finetune-speech-llm/scripts/evaluate_asr.py](.claude/skills/rl-finetune-speech-llm/scripts/evaluate_asr.py)
- [.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py](.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py)
- [docs/source/speechlm2/quantization.rst](docs/source/speechlm2/quantization.rst)
- [examples/speechlm2/finetuning/README.md](examples/speechlm2/finetuning/README.md)
- [examples/speechlm2/finetuning/average_checkpoints.py](examples/speechlm2/finetuning/average_checkpoints.py)
- [examples/speechlm2/finetuning/check_checkpoint_coverage.py](examples/speechlm2/finetuning/check_checkpoint_coverage.py)
- [examples/speechlm2/finetuning/check_contamination.py](examples/speechlm2/finetuning/check_contamination.py)
- [examples/speechlm2/finetuning/docs/README.md](examples/speechlm2/finetuning/docs/README.md)
- [examples/speechlm2/finetuning/docs/fine-tuning-guide.md](examples/speechlm2/finetuning/docs/fine-tuning-guide.md)
- [examples/speechlm2/finetuning/docs/medical-asr-synthetic-data.md](examples/speechlm2/finetuning/docs/medical-asr-synthetic-data.md)
- [examples/speechlm2/finetuning/docs/results.md](examples/speechlm2/finetuning/docs/results.md)
- [examples/speechlm2/finetuning/epoch_batches.py](examples/speechlm2/finetuning/epoch_batches.py)
- [examples/speechlm2/finetuning/export_checkpoint.py](examples/speechlm2/finetuning/export_checkpoint.py)
- [examples/speechlm2/finetuning/vllm_task_eval.py](examples/speechlm2/finetuning/vllm_task_eval.py)
- [nemo/collections/speechlm2/parts/metrics/mer.py](nemo/collections/speechlm2/parts/metrics/mer.py)
- [nemo/collections/speechlm2/vllm/salm/ctc_serving.py](nemo/collections/speechlm2/vllm/salm/ctc_serving.py)
- [scripts/speechlm2/quantization/README.md](scripts/speechlm2/quantization/README.md)
- [scripts/speechlm2/quantization/assemble_checkpoint.py](scripts/speechlm2/quantization/assemble_checkpoint.py)
- [scripts/speechlm2/quantization/calibrate_activations.py](scripts/speechlm2/quantization/calibrate_activations.py)
- [scripts/speechlm2/quantization/checkpoint_utils.py](scripts/speechlm2/quantization/checkpoint_utils.py)
- [scripts/speechlm2/quantization/export_llm_to_hf.py](scripts/speechlm2/quantization/export_llm_to_hf.py)
- [scripts/speechlm2/quantization/quantize_decoder.py](scripts/speechlm2/quantization/quantize_decoder.py)
- [scripts/speechlm2/quantization/quantize_encoder_mtp_fp8.py](scripts/speechlm2/quantization/quantize_encoder_mtp_fp8.py)
- [tests/collections/speechlm2/test_ascend_rl_example.py](tests/collections/speechlm2/test_ascend_rl_example.py)
- [tests/collections/speechlm2/test_finetuning_tools.py](tests/collections/speechlm2/test_finetuning_tools.py)
- [tests/collections/speechlm2/test_mer_tokenizer.py](tests/collections/speechlm2/test_mer_tokenizer.py)
- [tests/collections/speechlm2/test_quantization_scripts.py](tests/collections/speechlm2/test_quantization_scripts.py)

</details>



## Purpose and Scope
This page covers the technical implementation, data flows, and operational procedures for quantizing and fine-tuning NVIDIA NeMo Speech Language Models (SpeechLM2). It details the quantization pipeline under `scripts/speechlm2/quantization/` (activation calibration, FP8 and NVFP4 encoder/MTP/decoder quantization, checkpoint assembly, and LLM exports) and the fine-tuning toolkits under `examples/speechlm2/finetuning/` alongside the reinforcement learning (RL) GSPO skills for Nemotron-style speech models.

---

## 1. Quantization Pipeline Architecture (`scripts/speechlm2/quantization`)

The quantization workflow transforms a NeMo SpeechLM checkpoint whose language model is a NemotronH decoder (hybrid Mamba and MoE) into an optimized checkpoint carrying a ModelOpt `quantization_config` in its `config.json` [scripts/speechlm2/quantization/README.md:1-6](), [docs/source/speechlm2/quantization.rst:1-10](). The pipeline operates across five sequential stages utilizing specialized modules.

### Quantization Recipes and Target Layers

| Part | `fp8` | `nvfp4` |
|---|---|---|
| Decoder: routed and shared MoE experts, attention projections | FP8 | NVFP4 |
| Decoder: Mamba `in_proj` and `out_proj` | FP8 | FP8 |
| Decoder: `lm_head`, Mamba `conv1d`, MoE routers | BF16 | BF16 |
| KV cache | FP8 with calibrated scales | FP8 at serving time (`--kv-cache-dtype fp8`) |
| Audio encoder: `attn.w_qkv`, `attn.out_proj`, `ffn.net.0`, `ffn.net.3` of each layer | FP8 | FP8 |
| MTP draft head (router stays BF16) | FP8 | FP8 |
| CTC timestamp head | BF16 | BF16 |

FP8 layers apply per-tensor weight scales and static per-tensor input scales, while NVFP4 layers use 4-bit values in blocks of 16 with an FP8 scale per block [scripts/speechlm2/quantization/README.md:23-26](). Mamba parameters (`A_log`, `D`, `dt_bias`) maintain FP32 precision [scripts/speechlm2/quantization/README.md:23-26]().

### Diagram: Quantization Data Flow & Code Entity Mapping

```mermaid
graph TD
    sub5[SourceBF16Checkpoint] -->|python export_llm_to_hf.py| sub1[HuggingFaceNemotronHDocument]
    sub1 -->|python quantize_decoder.py| sub2[ModelOptQuantizedDecoder]
    sub5 -->|python assemble_checkpoint.py| sub3[AssembledBF16HeadsCheckpoint]
    sub2 --> sub3
    sub3 -->|python calibrate_activations.py| sub4[ActivationRangesJSON]
    sub4 -->|python quantize_encoder_mtp_fp8.py| sub6[FinalQuantizedCheckpoint]
    sub3 --> sub6

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Quantization pipeline stages mapping natural language processing stages to specific python scripts in `scripts/speechlm2/quantization/`.*

Sources: [scripts/speechlm2/quantization/README.md:50-84](), [docs/source/speechlm2/quantization.rst:113-169]()

---

## 2. Serving Quantized Models with vLLM and CTC Timestamps

Quantized checkpoints are served using vLLM equipped with the NeMo SpeechLM plugin [scripts/speechlm2/quantization/README.md:1-6](). 

### CTC Timestamp Middleware Implementation

Word-level timestamps are appended to chat completion responses via the FastAPI/Starlette middleware defined in `nemo.collections.speechlm2.vllm.salm.ctc_serving.py` [nemo/collections/speechlm2/vllm/salm/ctc_serving.py:15-39]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Req["Client Chat Request with mm_processor_kwargs"]
        Res["Chat Completion Response with ctc_timestamps"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Middleware["ctc_timestamp_middleware(request, call_next)"]
        StreamResp["_TimestampStreamingResponse"]
        Aligner["align_async(_capture_owner_rpc(engine), requests)"]
        Worker["start_search_worker()"]
    end

    Req -->|POST /v1/chat/completions| Middleware
    Middleware -->|Enabled and Opted-In| Aligner
    Aligner -->| CTC Alignment | StreamResp
    StreamResp --> Res

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Bridging natural language chat completion requests to `ctc_timestamp_middleware` and `align_async` inside the vLLM serving pipeline.*

Sources: [nemo/collections/speechlm2/vllm/salm/ctc_serving.py:79-136]()

---

## 3. SpeechLM Fine-Tuning and Evaluation Toolkit (`examples/speechlm2/finetuning`)

The fine-tuning toolkit provides model lifecycle management utilities including checkpoint averaging, contamination checking, and task evaluation.

* **`average_checkpoints.py`**: Averages weights across multiple saved training checkpoints to stabilize validation performance.
* **`check_contamination.py`**: Scans training and evaluation datasets to detect training/test set data overlap.
* **`vllm_task_eval.py`**: Executes greedy task evaluation via vLLM across evaluation manifests.
* **`epoch_batches.py`**: Manages batch iteration schemas across multi-node distributed training runs.
* **`check_checkpoint_coverage.py`**: Verifies tensor and parameter group coverage before fine-tuning or export.
* **`export_checkpoint.py`**: Handles canonical model checkpoint exports to Hugging Face format.

Sources: [.claude/skills/rl-finetune-speech-llm/SKILL.md:25-28]()

---

## 4. Reinforcement Learning (RL) Fine-Tuning Skills and GSPO Workflow

The `rl-finetune-speech-llm` skill adapts models like `nvidia/Nemotron-3.5-Transcribe-30B-A4B` using Group Sequence Policy Optimization (GSPO) via NeMo-RL [.claude/skills/rl-finetune-speech-llm/SKILL.md:1-15]().

### Reward Scoring and Metrics
* **ASR Reward**: Computed via `nemo_rl/environments/asr_reward.py:asr_reward`, returning `1 - fractional WER` [__claude/skills/rl-finetune-speech-llm/references/data-and-signal.md:39-43]().
* **Mixed Error Rate (MER)**: Tokenizes Chinese characters and English words separately using `nemo.collections.speechlm2.parts.metrics.mer.mer_tokens` for code-switching tasks [nemo/collections/speechlm2/parts/metrics/mer.py:11-15](), [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md:1-5]().

### Data Preparation and Evaluation Scripts
* **`prepare_ascend.py`**: Downloads and formats data partitions from Hugging Face (e.g., `CAiRE/ASCEND`), resampling audio to 16 kHz mono WAV and writing JSONL manifests and Parquet files [.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py:16-92]().
* **`evaluate_asr.py`**: Performs batched offline ASR inference using `vllm.LLM` with greedy or sampled configurations and calculates Levenshtein distance metrics [.claude/skills/rl-finetune-speech-llm/scripts/evaluate_asr.py:25-152]().

Sources: [.claude/skills/rl-finetune-speech-llm/SKILL.md:1-30](), [.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py:1-92](), [.claude/skills/rl-finetune-speech-llm/scripts/evaluate_asr.py:1-176](), [nemo/collections/speechlm2/parts/metrics/mer.py:1-15]()

---

# Page: Data Infrastructure

# Data Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/train-speech-llm/SKILL.md](.claude/skills/train-speech-llm/SKILL.md)
- [docs/source/dataloaders.rst](docs/source/dataloaders.rst)
- [docs/source/speechlm2/configs.rst](docs/source/speechlm2/configs.rst)
- [examples/speechlm2/conf/salm_automodel.yaml](examples/speechlm2/conf/salm_automodel.yaml)
- [examples/speechlm2/conf/salm_automodel_pee.yaml](examples/speechlm2/conf/salm_automodel_pee.yaml)
- [examples/speechlm2/conf/salm_nemotron.yaml](examples/speechlm2/conf/salm_nemotron.yaml)
- [nemo/collections/common/data/lhotse/broadcasting.py](nemo/collections/common/data/lhotse/broadcasting.py)
- [nemo/collections/common/data/lhotse/dataloader.py](nemo/collections/common/data/lhotse/dataloader.py)
- [tests/collections/common/data/lhotse/test_broadcasting.py](tests/collections/common/data/lhotse/test_broadcasting.py)
- [tests/collections/common/test_lhotse_packed_sequence_sampler.py](tests/collections/common/test_lhotse_packed_sequence_sampler.py)
- [tests/collections/speechlm2/test_example_configs.py](tests/collections/speechlm2/test_example_configs.py)

</details>



The NeMo Speech Data Infrastructure provides a unified, scalable, and modular framework for handling diverse data types across ASR, TTS, Audio, and SpeechLM2 collections. It leverages **Lhotse** for flexible data manipulation, supports multiple manifest formats (JSONL, Parquet, Tarred), and includes a robust tokenization system for multilingual and multimodal tasks alongside CP/TP-aware distributed broadcasting [nemo/collections/common/data/lhotse/broadcasting.py:15-48]().

### Infrastructure Overview

The data pipeline is designed to handle everything from small local datasets to massive, multi-terabyte web-scale data. It bridges the gap between raw audio/text files and the semantic objects used during training, while ensuring synchronization across tensor-parallel (TP) and context-parallel (CP) sub-meshes via `BroadcastingDataLoader` [nemo/collections/common/data/lhotse/broadcasting.py:111-131]().

Title: "Data Infrastructure Processing Pipeline"
```mermaid
graph TD
    subgraph "Data Sources [Manifests & Tars]"
        A["NeMo JSONL (.json)"] --> D["read_cutset_from_config"]
        B["Lhotse Shar (.tar)"] --> D
        C["Parquet (.parquet)"] --> D
        MC["Multimodal (.jsonl)"] --> D
    end

    subgraph "Processing Engine [nemo/collections/common/data/lhotse/]"
        D --> E["DynamicBucketingSampler"]
        E --> F["LhotseSpeechToTextBpeDataset"]
        F --> AGG["TokenizerWrapper"]
    end

    subgraph "Distributed Training"
        AGG --> G["BroadcastingDataLoader"]
        G --> H["ModelPT.training_step()"]
    end

    style D stroke-width:2px
    style G stroke-width:2px
```
Sources: [nemo/collections/common/data/lhotse/dataloader.py:31-63](), [nemo/collections/common/data/lhotse/cutset.py:128-150](), [nemo/collections/asr/data/audio_to_text_lhotse.py:28-51](), [nemo/collections/common/data/lhotse/broadcasting.py:111-131]()

---

### [Lhotse Data Loading](#7.1)

NeMo integrates **Lhotse** to manage "Cuts"—abstractions that combine audio metadata, transcriptions, and custom fields [docs/source/dataloaders.rst:7-19](). This integration allows for advanced features like dynamic bucketing, packed sequence sampling, and on-the-fly mixing.

*   **Dataloader Configuration & Creation**: Structured configuration is managed via `LhotseDataLoadingConfig` [nemo/collections/common/data/lhotse/dataloader.py:82-150](), while `get_lhotse_dataloader_from_config` initializes samplers.
*   **Data Parsers**: Supports various formats via the `data_type_parser` registry, including `nemo`, `nemo_tarred`, `lhotse_shar`, `parquet`, and `multimodal_conversation` [docs/source/dataloaders.rst:109-160]().
*   **Distributed Broadcasting**: `BroadcastingDataLoader` and `is_dp_source_rank()` guarantee that ranks within a ``(cp, tp)`` sub-mesh process identical global batches [nemo/collections/common/data/lhotse/broadcasting.py:31-81]().

For details, see [Lhotse Data Loading](#7.1).

Sources: [docs/source/dataloaders.rst:7-19](), [nemo/collections/common/data/lhotse/dataloader.py:82-150](), [nemo/collections/common/data/lhotse/broadcasting.py:31-131]()

---

### [Tokenizers](#7.2)

Tokenization in NeMo Speech converts text into discrete IDs. The infrastructure supports a wide array of tokenization schemes tailored for different languages and tasks.

*   **ASR & NLP**: Integration with `SentencePieceTokenizer` and HuggingFace `AutoTokenizer` [nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:28-52]().
*   **Multimodal**: The `CanaryTokenizer` (using `TokenizerWrapper`) handles multi-task prompts and language-specific tokens [nemo/collections/common/data/lhotse/dataloader.py:74-74]().
*   **TTS Specific**: Specialized tokenizers for phonemes (IPA, ARPABET) and character-level processing.

For details, see [Tokenizers](#7.2).

Sources: [nemo/collections/common/tokenizers/sentencepiece_tokenizer.py:124-146](), [nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:28-52](), [nemo/collections/common/data/lhotse/text_adapters.py:61-115]()

---

### [Dataset Processing Scripts](#7.3)

NeMo provides utilities to prepare raw data for high-performance training, located primarily in the `scripts/` directory.

*   **Standard Datasets**: Scripts for corpus downloading and text normalization.
*   **Tarred Datasets**: Conversion scripts for transforming JSONL manifests into sharded tarballs [docs/source/asr/datasets.rst:116-126]().
*   **Index Packing**: `convert_indexes_to_idxpack.py` bundles multiple `.idx` sidecars into a single `.idxpack` for streamlined deployment [scripts/dataloading/convert_indexes_to_idxpack.py:32-36]().
*   **TTS & Speaker Tasks**: Specialized preprocessing pipelines for computing acoustic features, pitch alignments, and speaker diarization manifests.

For details, see [Dataset Processing Scripts](#7.3).

Sources: [docs/source/asr/datasets.rst:116-158](), [scripts/dataloading/convert_indexes_to_idxpack.py:17-36]()

---

### [Common Metrics and Losses](#7.4)

Shared utilities for evaluating model performance and calculating optimization objectives.

*   **Metrics**: Word Error Rate (WER), Character Error Rate (CER), BLEU, and MER.
*   **Multimodal Metrics**: `MultiTaskMetric` with constraint patterns for Canary-style models.
*   **Losses**: Smoothed cross-entropy / label smoothing, CTC loss, RNN-T loss, and specialized latent speaker supervision.

For details, see [Common Metrics and Losses](#7.4).

Sources: [nemo/collections/common/losses/latent_speaker_supervision_loss.py:1-40]()

---

### Code Mapping: Natural Language Space to Code Entity Space

The diagrams below map conceptual data infrastructure abstractions directly to their corresponding code entities, classes, and modules within the repository.

Title: "Natural Language to Code Entity Space - Dataloading & Sampling"
```mermaid
classDiagram
    class LhotseDataLoadingConfig {
        +input_cfg
        +batch_duration
        +use_bucketing
        +reweight_temperature
    }
    class BroadcastingDataLoader {
        -_source
        -_mesh
        +__iter__()
        +state_dict()
    }
    class PackedSequenceDynamicCutSampler {
        +constraint
        +packing_buffer_size
    }
    class TokenizerWrapper {
        +tokenizer: TokenizerSpec
        +__call__()
    }

    LhotseDataLoadingConfig --|> get_lhotse_dataloader_from_config : "Configures"
    BroadcastingDataLoader --> broadcast_batch : "Invokes on iteration"
    PackedSequenceDynamicCutSampler --> MultimodalSamplingConstraint : "Uses constraint"
    TokenizerWrapper --> SentencePieceTokenizer : "Wraps underlying tokenizers"
```
Sources: [nemo/collections/common/data/lhotse/dataloader.py:71-150](), [nemo/collections/common/data/lhotse/broadcasting.py:111-131](), [nemo/collections/common/data/lhotse/packed_sequence_sampler.py:35-57]()

Title: "Natural Language to Code Entity Space - Parsers and Adapters"
```mermaid
classDiagram
    class LazyNeMoIterator {
        +path
        +text_field
        +indexed: bool
        +__iter__()
    }
    class NeMoMultimodalConversationJsonlAdapter {
        +path
        +__iter__()
    }
    class AudioTokenEstimator {
        +from_config()
    }

    read_cutset_from_config --> LazyNeMoIterator : "Parses 'nemo'"
    read_cutset_from_config --> NeMoMultimodalConversationJsonlAdapter : "Parses 'multimodal_conversation'"
    MultimodalSamplingConstraint --> AudioTokenEstimator : "Estimates sequence lengths"
```
Sources: [nemo/collections/common/data/lhotse/cutset.py:128-184](), [nemo/collections/common/data/lhotse/audio_token_estimator.py:48-60]()

---

# Page: Lhotse Data Loading

# Lhotse Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/train-speech-llm/SKILL.md](.claude/skills/train-speech-llm/SKILL.md)
- [docs/source/dataloaders.rst](docs/source/dataloaders.rst)
- [docs/source/speechlm2/configs.rst](docs/source/speechlm2/configs.rst)
- [examples/speechlm2/conf/salm_automodel.yaml](examples/speechlm2/conf/salm_automodel.yaml)
- [examples/speechlm2/conf/salm_automodel_pee.yaml](examples/speechlm2/conf/salm_automodel_pee.yaml)
- [examples/speechlm2/conf/salm_nemotron.yaml](examples/speechlm2/conf/salm_nemotron.yaml)
- [nemo/collections/common/data/lhotse/broadcasting.py](nemo/collections/common/data/lhotse/broadcasting.py)
- [nemo/collections/common/data/lhotse/cutset.py](nemo/collections/common/data/lhotse/cutset.py)
- [nemo/collections/common/data/lhotse/dataloader.py](nemo/collections/common/data/lhotse/dataloader.py)
- [nemo/collections/common/data/lhotse/indexed_adapters.py](nemo/collections/common/data/lhotse/indexed_adapters.py)
- [nemo/collections/common/data/lhotse/packed_sequence_sampler.py](nemo/collections/common/data/lhotse/packed_sequence_sampler.py)
- [nemo/collections/common/data/lhotse/sampling.py](nemo/collections/common/data/lhotse/sampling.py)
- [scripts/dataloading/build_indexes.py](scripts/dataloading/build_indexes.py)
- [scripts/dataloading/convert_indexes_to_idxpack.py](scripts/dataloading/convert_indexes_to_idxpack.py)
- [tests/collections/common/data/lhotse/test_broadcasting.py](tests/collections/common/data/lhotse/test_broadcasting.py)
- [tests/collections/common/test_build_indexes_progress.py](tests/collections/common/test_build_indexes_progress.py)
- [tests/collections/common/test_convert_indexes_progress.py](tests/collections/common/test_convert_indexes_progress.py)
- [tests/collections/common/test_lhotse_nemo_tar_index.py](tests/collections/common/test_lhotse_nemo_tar_index.py)
- [tests/collections/common/test_lhotse_packed_sequence_sampler.py](tests/collections/common/test_lhotse_packed_sequence_sampler.py)
- [tests/collections/speechlm2/test_example_configs.py](tests/collections/speechlm2/test_example_configs.py)

</details>



The Lhotse integration in NeMo provides a high-performance, flexible data loading pipeline designed for large-scale speech, audio, and multimodal training. It replaces traditional fixed-batch-size loading with dynamic bucketing, sophisticated sampler fusion, packed sequence sampling, tensor/context-parallel broadcasting, and support for diverse storage formats like tarred shards (Lhotse Shar) and Parquet.

## Architecture and Data Flow

The pipeline is centered around the `CutSet` abstraction from the Lhotse library, which NeMo extends via custom adapters and a centralized configuration entry point. The primary function responsible for instantiating the pipeline is `get_lhotse_dataloader_from_config` [nemo/collections/common/data/lhotse/dataloader.py:441-550]().

### System Entry Points and Component Mapping

The following diagram bridges the high-level configuration concepts to the specific code entities responsible for execution.

**Lhotse Data Loading Component Map**
```mermaid
graph TD
    subgraph "Configuration Space"
        "input_cfg"["input_cfg"]
        "LhotseDataLoadingConfig"["LhotseDataLoadingConfig"]
    end

    subgraph "Code Entity Space"
        "get_lhotse_dataloader_from_config"["get_lhotse_dataloader_from_config()"]
        "read_cutset_from_config"["read_cutset_from_config()"]
        "DynamicBucketingSampler"["DynamicBucketingSampler"]
        "data_type_parser"["data_type_parser"]
    end

    "input_cfg" --> "get_lhotse_dataloader_from_config"
    "LhotseDataLoadingConfig" --> "get_lhotse_dataloader_from_config"
    "get_lhotse_dataloader_from_config" --> "read_cutset_from_config"
    "read_cutset_from_config" --> "data_type_parser"
    "get_lhotse_dataloader_from_config" --> "DynamicBucketingSampler"
```
Sources: [nemo/collections/common/data/lhotse/dataloader.py:441-550](), [nemo/collections/common/data/lhotse/cutset.py:128-156]()

---

## Data Type Parsers and Registry

NeMo uses a registry-based system to handle different manifest formats. The `data_type_parser` decorator [nemo/collections/common/data/lhotse/cutset.py:184-196]() registers functions that convert specific formats into Lhotse `CutSet` objects.

| Parser Name | Implementation Class / Function | Description |
| :--- | :--- | :--- |
| `nemo` | `LazyNeMoIterator` | Standard NeMo JSON manifests [nemo/collections/common/data/lhotse/nemo_adapters.py:78-120](). |
| `nemo_tarred` | `LazyNeMoTarredIterator` | Tarred NeMo datasets (WebDataset style) [nemo/collections/common/data/lhotse/nemo_adapters.py:252-300](). |
| `lhotse_shar` | `CutSet.from_shar` | Lhotse's native sharded format for high-throughput I/O. |
| `parquet` | `LazyParquetIterator` | Support for Apache Parquet files [nemo/collections/common/data/lhotse/nemo_adapters.py:479-520](). |
| `multimodal_conversation` | `NeMoMultimodalConversationJsonlAdapter` | Specialized for SpeechLLM conversation data [nemo/collections/common/data/lhotse/text_adapters.py:143-180](). |

Sources: [nemo/collections/common/data/lhotse/cutset.py:159-196](), [nemo/collections/common/data/lhotse/nemo_adapters.py:78-520](), [nemo/collections/common/data/lhotse/text_adapters.py:143-205]()

---

## Dynamic Bucketing and 2D Bucketing

Lhotse in NeMo supports **Dynamic Bucketing**, which groups samples of similar lengths to minimize padding overhead.

### DynamicBucketingSampler
The `DynamicBucketingSampler` dynamically estimates bucket boundaries based on a subset of the data (controlled by `num_cuts_for_bins_estimate` [nemo/collections/common/data/lhotse/dataloader.py:115]()). 

### 2D Bucketing
For tasks involving two variable-length sequences (e.g., Speech-to-Text with long transcripts or TTS), NeMo uses 2D bucketing via `FixedBucketBatchSizeConstraint2D` or `MultimodalFixedBucketBatchSizeConstraint2D` [nemo/collections/common/data/lhotse/dataloader.py:63-64](). When `bucketing_2d_strict_mode` is enabled [nemo/collections/common/data/lhotse/dataloader.py:125](), significant outliers that would cause excessive padding are discarded.

Sources: [nemo/collections/common/data/lhotse/dataloader.py:112-125](), [nemo/collections/common/data/lhotse/sampling.py:56-68]()

---

## Packed Sequence Sampler

To maximize training efficiency on transformer-based architectures and speech LLMs, NeMo provides packed sequence samplers: `PackedSequenceDynamicCutSampler` and `PackedSequenceDynamicBucketingSampler` [nemo/collections/common/data/lhotse/dataloader.py:54-56]().

* **Functionality**: Concatenates multiple sequences into a single packed sequence up to `batch_tokens` limit, avoiding padding waste.
* **Buffers**: Uses `packing_buffer_size` to consider candidate sequences for best-fit bin packing [nemo/collections/common/data/lhotse/dataloader.py:123]().
* **Output Token Constraints**: Supports `batch_output_tokens` enforcement alongside input token limits via `MultimodalSamplingConstraint` [nemo/collections/common/data/lhotse/sampling.py:63-64]().

Sources: [nemo/collections/common/data/lhotse/dataloader.py:54-56](), [nemo/collections/common/data/lhotse/sampling.py:63-125]()

---

## Temperature Reweighting

To balance datasets of vastly different sizes or domains, NeMo implements `temperature_reweighting` [nemo/collections/common/data/lhotse/cutset.py:62-96]().

* **Formula**: $\text{normalized\_weight}_i = \frac{w_i^T}{\sum w_j^T}$
* **$T=1.0$**: Preserves original weight ratios.
* **$T=0.0$**: Equalizes positive weights.
* **Validation**: `validate_and_standardize_reweight_temperature` ensures that list-based temperature configurations match the nesting depth of `input_cfg` [nemo/collections/common/data/lhotse/cutset.py:99-132]().

Sources: [nemo/collections/common/data/lhotse/cutset.py:62-132]()

---

## Broadcasting DataLoader (CP/TP-Aware Loading)

Under context-parallel (CP) and tensor-parallel (TP) training, all ranks in the same sub-mesh must process the exact same global batch each step. `BroadcastingDataLoader` constructs the loader on a single DP-source rank per slot and broadcasts each batch over NCCL [nemo/collections/common/data/lhotse/broadcasting.py:31-48]().

### Broadcasting Component Map

**Broadcasting DataLoader Component Map**
```mermaid
graph TD
    subgraph "Distributed Topology"
        "DeviceMesh"["DeviceMesh (cp, tp)"]
        "is_dp_source_rank"["is_dp_source_rank()"]
    end

    subgraph "Code Execution Space"
        "BroadcastingDataLoader"["BroadcastingDataLoader"]
        "broadcast_batch"["broadcast_batch()"]
        "TorchDataLoader"["DataLoader (Source Rank)"]
    end

    "DeviceMesh" --> "is_dp_source_rank"
    "is_dp_source_rank" --> "BroadcastingDataLoader"
    "BroadcastingDataLoader" --> "TorchDataLoader"
    "BroadcastingDataLoader" --> "broadcast_batch"
```
Sources: [nemo/collections/common/data/lhotse/broadcasting.py:63-147]()

---

## Indexed Adapters and Index-Building Scripts

To enable $O(1)$ random access, resumable checkpointing, and fast prefetching without scanning entire manifests or tars, NeMo provides index-building utilities and indexed adapters.

* **`build_indexes.py`**: Scans an `input_cfg` file, discovers JSONL and tar files, and generates `.idx` sidecar indexes [scripts/dataloading/build_indexes.py:16-51]().
* **`convert_indexes_to_idxpack.py`**: Aggregates separate `.idx` files and dataset metadata into a unified `.idxpack` archive for high-throughput I/O [scripts/dataloading/convert_indexes_to_idxpack.py:17-39]().
* **Indexed Adapters**: Classes such as `LazyNeMoTarredIterator` and `IndexedTarSampleReader` leverage these sidecar files to perform zero-decoding header navigation and range requests.

Sources: [scripts/dataloading/build_indexes.py:16-51](), [scripts/dataloading/convert_indexes_to_idxpack.py:17-39](), [nemo/collections/common/data/lhotse/indexed_adapters.py:1-185]()

---

# Page: Tokenizers

# Tokenizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/common/tokenizers/canary_tokenizer.py](nemo/collections/common/tokenizers/canary_tokenizer.py)
- [tests/collections/asr/decoding/test_batched_beam_hyps.py](tests/collections/asr/decoding/test_batched_beam_hyps.py)
- [tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py](tests/collections/asr/mixins/adapters/test_asr_adapter_mixin.py)
- [tests/collections/asr/test_asr_metrics.py](tests/collections/asr/test_asr_metrics.py)
- [tests/collections/common/test_canary_prompt_validation.py](tests/collections/common/test_canary_prompt_validation.py)
- [tests/collections/common/test_lhotse_seqlen_filters.py](tests/collections/common/test_lhotse_seqlen_filters.py)
- [tests/collections/common/tokenizers/text_to_speech/test_tokenizer_utils.py](tests/collections/common/tokenizers/text_to_speech/test_tokenizer_utils.py)
- [tests/collections/speaker_tasks/utils/test_diar_utils.py](tests/collections/speaker_tasks/utils/test_diar_utils.py)

</details>



The NeMo Speech collection utilizes a diverse set of tokenizers to bridge the gap between raw text (Natural Language Space) and integer-based tensor representations (Code Entity Space). These tokenizers support a wide range of tasks, including Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and Multilingual Speech Language Modeling (`[nemo/collections/common/tokenizers/tokenizer_spec.py:1-27]()`).

---

## Core Abstractions

All tokenizers in NeMo inherit from `TokenizerSpec`, which defines the standard interface for encoding text to IDs and decoding IDs back to text (`[nemo/collections/common/tokenizers/tokenizer_spec.py:27-45]()`).

### Tokenizer Hierarchy
The following diagram maps the logical categories of tokenizers to their specific implementation classes in the codebase.

**Tokenizer Class Architecture**
```mermaid
graph TD
    subgraph "Base Abstractions"
        TS["TokenizerSpec (nemo/collections/common/tokenizers/tokenizer_spec.py)"]
        BT["BaseTokenizer (nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py)"]
    end

    subgraph "Subword & Byte-Level"
        SPT["SentencePieceTokenizer (nemo/collections/common/tokenizers/sentencepiece_tokenizer.py)"]
        HFAT["AutoTokenizer (nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py)"]
        BLT["ByteLevelTokenizer (nemo/collections/common/tokenizers/bytelevel_tokenizers.py)"]
    end

    subgraph "TTS Specific"
        BCT["BaseCharsTokenizer (nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py)"]
        ECT["EnglishCharsTokenizer"]
        IT["IPATokenizer"]
        IBT["IPABPETokenizer"]
    end

    subgraph "Aggregates"
        AT["AggregateTokenizer (nemo/collections/common/tokenizers/aggregate_tokenizer.py)"]
        CT["CanaryTokenizer (nemo/collections/common/tokenizers/canary_tokenizer.py)"]
    end

    TS --> SPT
    TS --> HFAT
    TS --> BLT
    TS --> AT
    BT --> BCT
    BCT --> ECT
    BT --> IT
    IT --> IBT
    AT --> CT
```
Sources: `[nemo/collections/common/tokenizers/tokenizer_spec.py:27-45]()`, `[nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:220-250]()`, `[nemo/collections/common/tokenizers/sentencepiece_tokenizer.py:124-150]()`, `[nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:28-40]()`, `[nemo/collections/common/tokenizers/aggregate_tokenizer.py:25-40]()`, `[nemo/collections/common/tokenizers/canary_tokenizer.py:23-45]()`.

---

## SentencePiece and HuggingFace Tokenizers

NeMo integrates heavily with standard subword tokenization libraries.

### SentencePieceTokenizer
The `SentencePieceTokenizer` wraps the Google SentencePiece library, supporting subword sampling (BPE/Unigram) and handling special tokens via a legacy mode for backward compatibility (`[nemo/collections/common/tokenizers/sentencepiece_tokenizer.py:124-150]()`).
* **Var-BPE Extension:** A specialized `VarBPEExtension` class handles variative token merges, mapping phrase IDs to all possible subword representations (`[nemo/collections/common/tokenizers/sentencepiece_tokenizer.py:34-122]()`).
* **Key Function:** `text_to_ids` handles both raw strings and list-based chat templates (`[nemo/collections/common/tokenizers/sentencepiece_tokenizer.py:164-180]()`).
* **Extra Whitespace:** The `ignore_extra_whitespaces` flag controls whether the tokenizer collapses multiple spaces, which is critical for maintaining consistency in ASR transcripts (`[nemo/collections/common/tokenizers/sentencepiece_tokenizer.py:132-138]()`).

### HuggingFace AutoTokenizer
The `AutoTokenizer` class provides a wrapper around the HuggingFace Transformers library (`[nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:28-34]()`).
* **Special Token Handling:** It automatically maps standard tokens like `bos_token`, `eos_token`, and `pad_token` to NeMo-compatible identifiers (`[nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:94-130]()`).
* **Fast Tokenizers:** It defaults to using Rust-based "Fast" tokenizers (`use_fast=True`) when available for improved performance (`[nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:48-48]()`).

Sources: `[nemo/collections/common/tokenizers/sentencepiece_tokenizer.py:1-180]()`, `[nemo/collections/common/tokenizers/huggingface/auto_tokenizer.py:1-130]()`.

---

## TTS Tokenizers (Phonetic & Character)

TTS models require fine-grained control over pronunciation, often moving beyond subwords to characters or International Phonetic Alphabet (IPA) symbols.

### Character-Level Tokenizers
Classes like `EnglishCharsTokenizer`, `GermanCharsTokenizer`, and `SpanishCharsTokenizer` process text character-by-character (`[nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:273-310]()`).
* **Preprocessing:** They utilize locale-specific preprocessing functions (e.g., `english_word_tokenize`, `any_locale_word_tokenize`) to normalize case and handle synoglyphs (`[nemo/collections/common/tokenizers/text_to_speech/tokenizer_utils.py:10-75]()`).
* **Versioned Defaults:** To ensure backward compatibility, NeMo uses versioned configuration fields to pin vocabulary settings based on the model configuration (`[nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:60-116]()`).

### IPA and Phoneme Tokenizers
The `IPATokenizer` converts text to phonetic representations using a G2P (Grapheme-to-Phoneme) module (`[nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:465-490]()`).

**Data Flow: Text to IPA Tokens**
```mermaid
sequenceDiagram
    participant U as "User Text"
    participant T as "IPATokenizer (tts_tokenizers.py)"
    participant G as "IpaG2p (i18n_ipa.py)"
    participant L as "IPALexicon (ipa_lexicon.py)"

    U->>T: "encode('Hello')"
    T->>G: "__call__('Hello')"
    G->>L: "validate_locale('en-US')"
    G->>G: "lookup 'Hello' in phoneme_dict"
    G-->>T: "['h', 'ə', 'ˈ', 'ɫ', 'oʊ']"
    T->>T: "map symbols to IDs"
    T-->>U: "[10, 45, 2, 48, 52]"
```
Sources: `[nemo/collections/common/tokenizers/text_to_speech/tts_tokenizers.py:465-500]()`, `[nemo/collections/common/tokenizers/text_to_speech/tokenizer_utils.py:10-78]()`.

---

## Multilingual and Specialized Tokenizers

### Canary and Aggregate Tokenizers
For multitask models like Canary, NeMo uses the `CanaryTokenizer` which inherits from `AggregateTokenizer` (`[nemo/collections/common/tokenizers/canary_tokenizer.py:41-48]()`).
* **Aggregate Logic:** The `AggregateTokenizer` maintains multiple underlying tokenizers and provides a unified interface to route text to the correct sub-tokenizer (`[nemo/collections/common/tokenizers/aggregate_tokenizer.py:25-40]()`).
* **Special Tokens and Prompt Validation:** `CanaryTokenizer` adds control tokens such as `<|startoftranscript|>`, `<|endoftext|>`, `<|nospeech|>`, and `<|startofcontext|>` (`[nemo/collections/common/tokenizers/canary_tokenizer.py:28-36]()`). It validates special prompts and language headers via `_tokenize_special_prompt`, raising a `ValueError` on malformed or unsupported language headers (`[nemo/collections/common/tokenizers/canary_tokenizer.py:130-162]()`, `[tests/collections/common/test_canary_prompt_validation.py:24-63]()`).

Sources: `[nemo/collections/common/tokenizers/aggregate_tokenizer.py:1-40]()`, `[nemo/collections/common/tokenizers/canary_tokenizer.py:23-162]()`, `[tests/collections/common/test_canary_prompt_validation.py:1-63]()`.

---

## Tokenizer Utilities

The `tokenizer_utils.py` helpers provide critical text normalization across locales:
* **`any_locale_word_tokenize` / `english_word_tokenize`**: Tokenize strings while preserving punctuation and structural groupings (`[nemo/collections/common/tokenizers/text_to_speech/tokenizer_utils.py:10-125]()`).
* **`get_tokenizer`**: A factory function that instantiates tokenizers based on a configuration string or file path.

Sources: `[nemo/collections/common/tokenizers/text_to_speech/tokenizer_utils.py:1-179]()`.

---

# Page: Dataset Processing Scripts

# Dataset Processing Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tts/magpietts.rst](docs/source/tts/magpietts.rst)
- [examples/tts/magpietts_inference.py](examples/tts/magpietts_inference.py)
- [nemo/collections/tts/data/text_to_speech_dataset.py](nemo/collections/tts/data/text_to_speech_dataset.py)
- [nemo/collections/tts/modules/magpietts_inference/utils.py](nemo/collections/tts/modules/magpietts_inference/utils.py)
- [scripts/dataloading/build_indexes.py](scripts/dataloading/build_indexes.py)
- [scripts/dataloading/convert_indexes_to_idxpack.py](scripts/dataloading/convert_indexes_to_idxpack.py)
- [scripts/tts_comparison_report/reporting/components/boxplots.py](scripts/tts_comparison_report/reporting/components/boxplots.py)
- [scripts/tts_comparison_report/reporting/components/stat_tests.py](scripts/tts_comparison_report/reporting/components/stat_tests.py)
- [scripts/tts_comparison_report/reporting/constants.py](scripts/tts_comparison_report/reporting/constants.py)
- [scripts/tts_comparison_report/reporting/metrics/registry.py](scripts/tts_comparison_report/reporting/metrics/registry.py)
- [scripts/tts_comparison_report/reporting/metrics/specs.py](scripts/tts_comparison_report/reporting/metrics/specs.py)
- [scripts/tts_comparison_report/reporting/models.py](scripts/tts_comparison_report/reporting/models.py)
- [scripts/tts_comparison_report/reporting/storage.py](scripts/tts_comparison_report/reporting/storage.py)
- [tests/collections/common/test_build_indexes_progress.py](tests/collections/common/test_build_indexes_progress.py)
- [tests/collections/common/test_convert_indexes_progress.py](tests/collections/common/test_convert_indexes_progress.py)

</details>



This page covers the shared and task-specific scripts located in the `scripts/` directory and associated tools for preparing, downloading, and simulating speech datasets. These scripts bridge the gap between raw data sources (LibriSpeech, CommonVoice, etc.) and the NeMo manifest-based data pipeline.

---

## Tarred Dataset Conversion

The `convert_to_tarred_audio_dataset.py` script is the primary utility for converting standard JSONL manifests into sharded tar files (WebDataset format). This is critical for scaling training to massive datasets that exceed local disk IO capabilities or filesystem inode limits.

### Implementation and Logic
The script uses `ASRTarredDatasetBuilder` to iterate through a manifest, group audio files into shards, and generate a new manifest where `audio_filepath` points to the internal tar member [scripts/speech_recognition/convert_to_tarred_audio_dataset.py:149-153]().

**Key Features:**
*   **Bucketing:** Supports static bucketing by audio duration to reduce padding in batches [scripts/speech_recognition/convert_to_tarred_audio_dataset.py:24-28]().
*   **DALI Integration:** If `create_dali_tarred_dataset_index` is available, the script can generate DALI index files for accelerated data loading [scripts/speech_recognition/convert_to_tarred_audio_dataset.py:30-32]().
*   **Concatenation:** Allows appending new data to existing tarred datasets while maintaining metadata versioning via `ASRTarredDatasetMetadata` [scripts/speech_recognition/convert_to_tarred_audio_dataset.py:49-61](), [scripts/speech_recognition/convert_to_tarred_audio_dataset.py:122-130]().

### Data Flow: Manifest to Shards
The following diagram illustrates how the `ASRTarredDatasetBuilder` processes raw manifests into sharded archives.

**Tarred Dataset Construction Flow**
```mermaid
graph TD
    subgraph "Input Space"
        M["OriginalManifest(.json)"]
        A["RawAudioFiles(.wav/.flac)"]
    end

    subgraph "Code Entities"
        Builder["ASRTarredDatasetBuilder"]
        Config["ASRTarredDatasetConfig"]
        Parallel["joblib.Parallel"]
    end

    subgraph "Output Space"
        T["audio__0.tar...audio__N.tar"]
        NM["TarredManifest(.json)"]
        Meta["metadata.yaml"]
    end

    M --> Builder
    A --> Builder
    Config --> Builder
    Builder --> Parallel
    Parallel --> T
    Builder --> NM
    Builder --> Meta
```
Sources: [scripts/speech_recognition/convert_to_tarred_audio_dataset.py:104-147](), [scripts/speech_recognition/convert_to_tarred_audio_dataset.py:149-189]()

---

## ASR Dataset Downloaders

NeMo provides standardized scripts to download and format popular ASR corpora into the NeMo manifest format.

### LibriSpeech
`get_librispeech_data.py` automates the download, extraction, and conversion of LibriSpeech.
*   **Conversion:** Uses `sox.Transformer` to convert `.flac` files to `.wav` [scripts/dataset_processing/get_librispeech_data.py:137-140]().
*   **Manifest Generation:** Extracts transcripts from `*.trans.txt` files and calculates duration via `soxi` [scripts/dataset_processing/get_librispeech_data.py:131-143]().
*   **Parallelism:** Uses `multiprocessing.Pool` to speed up audio conversion [scripts/dataset_processing/get_librispeech_data.py:173-177]().

### Common Voice
`get_commonvoice_data.py` handles the Mozilla Common Voice dataset.
*   **MP3 to WAV:** Common Voice provides data in MP3; the script uses `sox.Transformer` to resample to a target rate (default 16kHz) and convert to WAV [scripts/dataset_processing/get_commonvoice_data.py:148-152]().
*   **TSV Processing:** Parses the `*.tsv` files provided by Mozilla to map audio paths to text [scripts/dataset_processing/get_commonvoice_data.py:158-167]().

### AIShell (1 & 2)
*   **AIShell-1:** `get_aishell_data.py` downloads `data_aishell.tgz`, extracts sub-tars, and generates a `vocab.txt` based on character frequency [scripts/dataset_processing/get_aishell_data.py:154-159]().
*   **AIShell-2:** `process_aishell2_data.py` processes existing audio folders to create manifests for `dev`, `test`, and `train` splits [scripts/dataset_processing/process_speech_commands_data.py:39-40]().

Sources: [scripts/dataset_processing/get_librispeech_data.py:43-53](), [scripts/dataset_processing/get_commonvoice_data.py:79-85](), [scripts/dataset_processing/get_aishell_data.py:112-120](), [scripts/dataset_processing/process_aishell2_data.py:39-44]()

---

## TTS Dataset Preprocessing

TTS preprocessing is more involved than ASR, often requiring text normalization and phoneme extraction.

### Data Acquisition and Normalization
Scripts like `tts/ljspeech/get_data.py` and `tts/aishell3/get_data.py` download data and apply `nemo_text_processing` for normalization.
*   **LJSpeech:** Uses `nemo_text_processing.text_normalization.normalize.Normalizer` for English text [scripts/dataset_processing/tts/ljspeech/get_data.py:75-82]().
*   **AIShell3:** Includes Chinese Traditional-to-Simplified conversion via `OpenCC` and Mandarin normalization [scripts/dataset_processing/tts/aishell3/get_data.py:81-91]().
*   **LibriTTS:** `tts/libritts/get_data.py` processes the multi-speaker dataset, extracting speaker IDs from the directory structure [scripts/dataset_processing/tts/libritts/get_data.py:74-82]().

### Feature and Text Preprocessing
*   **extract_sup_data.py:** Extracts supplementary data (e.g., pitch, energy, alignments) required for training acoustic models like FastPitch [nemo/collections/tts/data/text_to_speech_dataset.py:85-88]().
*   **compute_feature_stats.py:** Calculates global mean and variance for features like pitch or energy, which are used for input scaling in models.

Sources: [scripts/dataset_processing/tts/ljspeech/get_data.py:96-117](), [scripts/dataset_processing/tts/aishell3/get_data.py:119-133](), [scripts/dataset_processing/tts/libritts/get_data.py:67-86](), [nemo/collections/tts/data/text_to_speech_dataset.py:85-88]()

---

## Speaker Task and Noise Data

NeMo includes scripts for specialized tasks such as speaker recognition, diarization, and speech enhancement.

### Speaker Recognition & Diarization
Scripts in `scripts/dataset_processing/speaker_tasks/` prepare manifests for speaker-centric tasks:
*   **AMI:** `get_ami_data.py` prepares the AMI Meeting Corpus for diarization.
*   **VoxConverse:** `get_voxconverse.py` handles the VoxConverse dataset for diarization evaluation.
*   **Hi-MIA:** `get_hi-mia_data.py` processes the Far-field speaker recognition dataset.

### Noise and RIR Data
*   **OpenSLR RIR:** `get_openslr_rir_data.py` downloads and processes the "Room Impulse Response and Noise Database" (SLR28). It splits multi-channel RIR files into single-channel files using `sox` [scripts/dataset_processing/get_openslr_rir_data.py:113-123]().
*   **DEMAND:** `get_demand_data.py` downloads the DEMAND noise dataset for speech enhancement tasks.

Sources: [scripts/dataset_processing/get_openslr_rir_data.py:36-38](), [scripts/dataset_processing/get_openslr_rir_data.py:103-107]()

---

## Multispeaker Data Simulator

The Multispeaker Simulator is a tool for generating synthetic conversational data, essential for training Diarization and Multispeaker ASR models.

### Simulation Logic
The simulator constructs sessions by sampling utterances from single-speaker manifests and applying overlaps and room acoustics.

**Simulation Code Architecture**
```mermaid
graph LR
    subgraph "Logic & State"
        MSS["MultiSpeakerSimulator"]
        Sampler["SpeechSampler"]
        Annotator["DataAnnotator"]
    end

    subgraph "External Toolkits"
        PRA["pyroomacoustics"]
        GPURIR["gpuRIR"]
    end

    subgraph "Utilities"
        DSU["data_simulation_utils.py"]
        Perturb["perturb.py"]
    end

    MSS --> Sampler
    MSS --> Annotator
    MSS --> DSU
    Sampler --> DSU
    DSU --> PRA
    DSU --> GPURIR
    MSS --> Perturb
```

### Language Model Merging
The `ngram_merge.py` script allows for interpolating two ARPA N-gram language models.
*   **Conversion:** Uses `ngramread` to convert ARPA files to binary `.mod` files [scripts/asr_language_modeling/ngram_lm/ngram_merge.py:120-129]().
*   **Merging:** Uses `ngrammerge` with weights `alpha` and `beta` to produce a combined model [scripts/asr_language_modeling/ngram_lm/ngram_merge.py:84-93]().

Sources: [scripts/asr_language_modeling/ngram_lm/ngram_merge.py:59-62](), [scripts/asr_language_modeling/ngram_lm/ngram_merge.py:138-164]()

---

## Index Packs and Dataloading Scripts

Modern NeMo pipelines support compiled index packing via scripts like `convert_indexes_to_idxpack.py` [scripts/dataloading/convert_indexes_to_idxpack.py:17-39]().

### Conversion and Validation Flow
*   **Index Packing:** Converts existing Lhotse/NeMo input configurations and `.idx` sidecars into a unified dataset-level `.idxpack` [scripts/dataloading/convert_indexes_to_idxpack.py:17-19]().
*   **Native Tar Ordinal Mapping:** Reads indexed manifest rows and tar headers to embed an exact row-to-member ordinal map without reading raw audio payloads [scripts/dataloading/convert_indexes_to_idxpack.py:20-25]().
*   **Validation:** Works alongside `validate_idxpack_records.py` to ensure record integrity across multimodal and text JSONL manifests [scripts/dataloading/convert_indexes_to_idxpack.py:83-86]().

Sources: [scripts/dataloading/convert_indexes_to_idxpack.py:17-86]()

---

# Page: Common Metrics and Losses

# Common Metrics and Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/rl-finetune-speech-llm/SKILL.md](.claude/skills/rl-finetune-speech-llm/SKILL.md)
- [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md](.claude/skills/rl-finetune-speech-llm/references/ascend-example.md)
- [.claude/skills/rl-finetune-speech-llm/references/data-and-signal.md](.claude/skills/rl-finetune-speech-llm/references/data-and-signal.md)
- [.claude/skills/rl-finetune-speech-llm/references/execution.md](.claude/skills/rl-finetune-speech-llm/references/execution.md)
- [.claude/skills/rl-finetune-speech-llm/references/tasks-and-presets.md](.claude/skills/rl-finetune-speech-llm/references/tasks-and-presets.md)
- [.claude/skills/rl-finetune-speech-llm/scripts/evaluate_asr.py](.claude/skills/rl-finetune-speech-llm/scripts/evaluate_asr.py)
- [.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py](.claude/skills/rl-finetune-speech-llm/scripts/prepare_ascend.py)
- [docs/source/core/exp_manager.rst](docs/source/core/exp_manager.rst)
- [nemo/collections/asr/parts/submodules/adapters/__init__.py](nemo/collections/asr/parts/submodules/adapters/__init__.py)
- [nemo/collections/common/callbacks/ema.py](nemo/collections/common/callbacks/ema.py)
- [nemo/collections/common/losses/__init__.py](nemo/collections/common/losses/__init__.py)
- [nemo/collections/common/losses/label_smoothing.py](nemo/collections/common/losses/label_smoothing.py)
- [nemo/collections/common/losses/smoothed_cross_entropy.py](nemo/collections/common/losses/smoothed_cross_entropy.py)
- [nemo/collections/common/parts/adapter_modules.py](nemo/collections/common/parts/adapter_modules.py)
- [nemo/collections/speechlm2/parts/metrics/mer.py](nemo/collections/speechlm2/parts/metrics/mer.py)
- [nemo/core/classes/mixins/adapter_mixin_strategies.py](nemo/core/classes/mixins/adapter_mixin_strategies.py)
- [nemo/core/config/pytorch_lightning.py](nemo/core/config/pytorch_lightning.py)
- [tests/collections/common/test_label_smoothing.py](tests/collections/common/test_label_smoothing.py)
- [tests/collections/common/test_smoothed_cross_entropy.py](tests/collections/common/test_smoothed_cross_entropy.py)
- [tests/collections/speechlm2/test_ascend_rl_example.py](tests/collections/speechlm2/test_ascend_rl_example.py)
- [tests/collections/speechlm2/test_mer_tokenizer.py](tests/collections/speechlm2/test_mer_tokenizer.py)

</details>



This page covers the standard metrics, loss tracking mechanisms, and regularization losses provided in the NeMo framework. These components are designed to work seamlessly with PyTorch Lightning's distributed execution, ensuring correct aggregation (e.g., via `all_reduce`) across multiple GPUs, and supporting tasks ranging from standard classification and language modeling to speech recognition and mixed-language code switching.

## Classification Metrics

NeMo provides utilities for computing accuracy in classification tasks, supporting top-K predictions and per-category matching.

### Top-K Classification Accuracy
The `TopKClassificationAccuracy` class computes the numerator (correct predictions) and denominator (total samples) for accuracy. In distributed settings, these values are summed across all workers before the final division [nemo/collections/common/metrics/classification_accuracy.py:27-32]().

*   **Implementation**: It inherits from `torchmetrics.Metric` and uses `add_state` to track `correct_counts_k` and `total_counts_k` with `dist_reduce_fx='sum'` [nemo/collections/common/metrics/classification_accuracy.py:76-79]().
*   **Data Flow**: The `update()` method identifies the top-K predicted labels using `torch.topk` and compares them to the ground truth labels to update internal counters [nemo/collections/common/metrics/classification_accuracy.py:87-104]().

### Exact String Match
For tasks like Intent Classification or Slot Filling, `ExactStringPerCategoryMatchMetric` tracks accuracy across specific categories defined during initialization [nemo/collections/common/metrics/classification_accuracy.py:163-172]().

| Metric Class | Key Function | Purpose |
| :--- | :--- | :--- |
| `TopKClassificationAccuracy` | `top_k_predicted_labels` | Computes accuracy for $K$ most likely predictions [nemo/collections/common/metrics/classification_accuracy.py:82-85](). |
| `MultiBinaryAccuracy` | `compute` | Calculates F1 score, Precision, and Recall for multi-label binary outputs [nemo/collections/asr/metrics/multi_binary_acc.py:122-138](). |

Sources: `nemo/collections/common/metrics/classification_accuracy.py:27-185](), [nemo/collections/asr/metrics/multi_binary_acc.py:23-138]()

---

## Global Average Loss and Perplexity

NeMo provides wrappers for tracking training progress through loss and distribution-based metrics.

### Global Average Loss
`GlobalAverageLossMetric` maintains a running average of the loss across the entire epoch, correctly handling varying batch sizes in distributed training. It can accept either a mean loss or a sum of losses depending on the `take_avg_loss` flag [nemo/collections/common/metrics/global_average_loss_metric.py:21-40]().

### Perplexity
The `Perplexity` metric computes the mean perplexity of distributions. It is a wrapper around `torch.distributions.Categorical.perplexity` [nemo/collections/common/metrics/perplexity.py:22-26]().

*   **Update Logic**: Accepts either `probs` or `logits`. It detaches the tensors to ensure no gradients are tracked during metric computation [nemo/collections/common/metrics/perplexity.py:54-68]().
*   **Aggregation**: Uses `SUM` reduction for both the perplexities sum and the number of distributions seen [nemo/collections/common/metrics/perplexity.py:50-52]().

Sources: `nemo/collections/common/metrics/global_average_loss_metric.py:21-72](), [nemo/collections/common/metrics/perplexity.py:22-76](), [tests/collections/common/pl_utils.py:43-43]()

---

## Language and Transcription Metrics

### Word Error Rate (WER)
The `WER` metric is the primary evaluation tool for ASR models. It computes the edit distance (Levenshtein distance) between predicted and reference texts [nemo/collections/asr/metrics/wer.py:187-192]().

*   **Core Functions**: `word_error_rate` provides a high-level API for lists of strings [nemo/collections/asr/metrics/wer.py:35-71](), while `word_error_rate_detail` breaks down errors into insertions, deletions, and substitutions [nemo/collections/asr/metrics/wer.py:74-131]().
*   **Tokenization Support**: The metric can use `CharTokenizer` or BPE-based tokenizers to process tensors before computing distances [tests/collections/asr/test_asr_metrics.py:49-60]().

### Mixed Error Rate (MER) and Code Switching
For code-switching tasks (such as Mandarin-English speech recognition in ASCEND), `mer_tokens` tokenizes text using CJK character boundaries and word spacing rules [nemo/collections/speechlm2/parts/metrics/mer.py:11-15](). It normalizes punctuation and treats Chinese characters and English words as individual scoring units [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md:5-5]().

### BLEU Metric
Primarily used in Speech Translation (AST) and SpeechLM2, the `BLEU` metric is implemented via `SacreBLEUScore` in the `MetricStringToTorchMetric` registry [nemo/collections/common/metrics/metric_string_to_torchmetric.py:26-38]().

### MultiTaskMetric and Constraints
For multitask models like Canary, the `MultiTaskMetric` allows applying specific metrics based on task-specific constraints. It uses a `ConstraintParser` to filter which samples in a batch should contribute to which metric [tests/collections/asr/test_asr_metrics.py:33-34]().

Sources: `nemo/collections/asr/metrics/wer.py:27-192](), [nemo/collections/common/metrics/metric_string_to_torchmetric.py:15-42](), [nemo/collections/speechlm2/parts/metrics/mer.py:11-15](), [tests/collections/asr/test_asr_metrics.py:33-34]()

---

## Smoothed Cross Entropy and Label Smoothing

NeMo provides robust cross-entropy implementations with built-in label smoothing regularization, sequence length masking, and evaluation controls.

### SmoothedCrossEntropyLoss
`SmoothedCrossEntropyLoss` calculates cross-entropy loss for sequence outputs while excluding padding tokens and supporting label smoothing [nemo/collections/common/losses/smoothed_cross_entropy.py:27-51]().
*   **Key Parameters**:
    *   `label_smoothing` (`float`): Regularization coefficient [nemo/collections/common/losses/smoothed_cross_entropy.py:38-38]().
    *   `predict_last_k` (`int`): Controls whether loss is computed on the entire sequence (`0`) or the last $k$ tokens (`1` for LM evaluation) [nemo/collections/common/losses/smoothed_cross_entropy.py:39-44]().
    *   `label_smoothing_gradient_only` (`bool`): When enabled, returns the plain negative log-likelihood loss while applying the gradient of the label-smoothed loss via `label_smoothed_log_prob_gradient` [nemo/collections/common/losses/smoothed_cross_entropy.py:47-51]().

### Label Smoothed Gradient Utility
`label_smoothed_log_prob_gradient` provides an autograd function `_LabelSmoothedLogProbGradient` that acts as an identity in the forward pass but injects label-smoothed gradients during backward propagation [nemo/collections/common/losses/label_smoothing.py:23-126](). It supports excluding specific tokens (such as CTC or RNN-T blank labels) from receiving smoothing mass [nemo/collections/common/losses/label_smoothing.py:58-61]().

Sources: `nemo/collections/common/losses/smoothed_cross_entropy.py:27-125](), [nemo/collections/common/losses/label_smoothing.py:23-126]()

---

## Metric Registry and Sets
NeMo maps metric string names to their corresponding `torchmetrics` or NeMo-specific classes to simplify configuration-driven metric instantiation.

| Registry Category | Metric Strings |
| :--- | :--- |
| `TextMetricsSet` | `rouge`, `wer`, `bleu` [nemo/collections/common/metrics/metric_string_to_torchmetric.py:40-40]() |
| `ClassificationMetricsSet` | `accuracy`, `average_precision`, `f1`, `exact_string_match` [nemo/collections/common/metrics/metric_string_to_torchmetric.py:42-42]() |

Sources: `nemo/collections/common/metrics/metric_string_to_torchmetric.py:26-42]()

---

## EMA Callback and Weight Averaging

The Exponential Moving Average (EMA) utility improves model generalization by maintaining a moving average of trained parameters.

Diagram: EMA Execution Flow
```mermaid
graph TD
    subgraph "Training Loop (ModelPT)"
        A["Trainer.fit()"] --> B["EMA.on_fit_start()"]
        B --> C["Initialize Shadow Weights"]
        C --> D["Optimizer.step()"]
        D --> E["ema_update()"]
    end

    subgraph "Validation/Inference Logic"
        F["EMA.on_validation_start()"] --> G["swap_model_weights()"]
        G --> H["Evaluate with EMA Weights"]
        H --> I["EMA.on_validation_end()"]
        I --> J["swap_model_weights() (Restore Original)"]
    end

    E -- "shadow = decay * shadow + (1-decay) * weights" --> E
```

Sources: `nemo/collections/common/callbacks/ema.py:1-120]() (implied)`, `nemo/core/classes/modelPT.py:1-100]()`

---

## Latent Speaker Supervision and Common Losses

Common losses in the audio, ASR, and SpeechLM collections often involve specialized alignments and supervision mechanisms:

Diagram: Natural Language Space to Code Entity Space
```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Mixed Error Rate / Code Switching"]
        L2["Top-K Classification Accuracy"]
        L3["Smoothed Sequence Cross-Entropy"]
    end

    subgraph "Code Entity Space"
        L1_C["mer_tokens"] -- "SpeechLM2 Metrics" --> MER["nemo/collections/speechlm2/parts/metrics/mer.py"]
        L2_C["TopKClassificationAccuracy"] -- "Common Metrics" --> TCA["nemo/collections/common/metrics/classification_accuracy.py"]
        L3_C["SmoothedCrossEntropyLoss"] -- "Common Losses" --> SCE["nemo/collections/common/losses/smoothed_cross_entropy.py"]
    end
    
    L1 -.-> L1_C
    L2 -.-> L2_C
    L3 -.-> L3_C
```

1.  **Mixed Error Rate (MER)**: Used in bilingual code-switching tasks (`nemo/collections/speechlm2/parts/metrics/mer.py`) to compute character/word edit distances [.claude/skills/rl-finetune-speech-llm/references/ascend-example.md:5-5]().
2.  **Smoothed Cross Entropy**: Used for transformer and sequence models requiring label smoothing regularization (`nemo/collections/common/losses/smoothed_cross_entropy.py`) [nemo/collections/common/losses/smoothed_cross_entropy.py:27-51]().
3.  **Multi-Binary Accuracy**: Used when a model returns multiple sigmoid outputs, calculating F1 scores and precision/recall [nemo/collections/asr/metrics/multi_binary_acc.py:24-28]().

Sources: `nemo/collections/speechlm2/parts/metrics/mer.py:11-15](), [nemo/collections/common/losses/smoothed_cross_entropy.py:27-125](), [nemo/collections/common/metrics/classification_accuracy.py:27-185]()

---

# Page: Voice Agent

# Voice Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml](examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml)
- [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py)
- [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py](nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py)
- [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py](nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py)
- [nemo/collections/asr/parts/utils/streaming_utils.py](nemo/collections/asr/parts/utils/streaming_utils.py)
- [tests/collections/asr/inference/test_cache_aware_rnnt_state.py](tests/collections/asr/inference/test_cache_aware_rnnt_state.py)
- [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py](tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py)
- [tests/collections/asr/test_asr_rnnt_encdec_model.py](tests/collections/asr/test_asr_rnnt_encdec_model.py)

</details>



The **NeMo Voice Agent** is a fully open-source, locally deployable conversational pipeline. It integrates NVIDIA NeMo’s Speech-to-Text (STT) and Text-to-Speech (TTS) services with Large Language Models (LLMs) from HuggingFace or vLLM to create a seamless, low-latency voice interaction experience [examples/voice_agent/README.md:1-3]().

The system is built upon the **Pipecat** framework, utilizing a modular architecture that handles streaming audio, turn-taking logic, and tool calling [examples/voice_agent/server/server.py:33-51]().

For a detailed walkthrough of pipeline implementation and deployment configuration, see the child pages:
- [Voice Agent Architecture and Services](#8.1)
- [Voice Agent Deployment and Configuration](#8.2)

---

## System Architecture

The Voice Agent operates as a WebSocket server that manages a real-time pipeline of speech and language services. The `PipelineRunner` orchestrates the flow of data between various `FrameProcessor` entities [examples/voice_agent/server/server.py:34-35](). The server is designed for indefinite operation, disabling standard session and idle timeouts for continuous availability [examples/voice_agent/server/server.py:131-140]().

### Voice Agent Pipeline Flow
The following diagram illustrates the relationship between the physical audio stream and the code entities managing the conversation, bridging natural language spaces to concrete code components.

"Voice Agent Data Flow"
```mermaid
graph LR
    subgraph "Client Space (Browser/App)"
        A["Microphone"] --> B["@pipecat-ai/client-js"]
        B --> C["WebSocket Transport"]
    end

    subgraph "Server Space (Python/NeMo)"
        C <--> D["WebsocketServerTransport"]
        D --> E["NemoSTTService"]
        E --> F["NeMoTurnTakingService"]
        F --> G["OpenAILLMService"]
        G --> H["BaseNemoTTSService"]
        H --> D
        
        F -.-> I["NemoDiarService"]
    end

    subgraph "Model Space"
        E --> E1["NemoStreamingASRService"]
        G --> G1["vLLM / HuggingFace"]
        H --> H1["FastPitch / Kokoro"]
    end
```
**Sources:** [examples/voice_agent/server/server.py:165-215](), [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:68-116](), [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:42-58]()

---

## Core Services

### Speech-to-Text (STT) & Diarization
The `NemoSTTService` handles streaming audio transcription using cache-aware models like `parakeet_realtime_eou_120m-v1` [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:41-75](). It supports End-of-Utterance (EOU) detection directly within the ASR model to reduce latency [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:89-92]().
*   **Diarization:** The `NemoDiarService` uses models like `SortFormer` to identify up to 4 distinct speakers in a conversation [examples/voice_agent/server/server_configs/default.yaml:28-31]().
*   **Audio Logging:** An `AudioLogger` can be enabled to record session audio and transcriptions for debugging and evaluation [nemo/agents/voice_agent/pipecat/services/nemo/audio_logger.py:42-43]().

### Turn-Taking and Backchanneling
The `NeMoTurnTakingService` manages the conversation flow. It distinguishes between actual user speech and "backchannel" phrases (e.g., "uh-huh", "yeah") defined in `backchannel_phrases.yaml` to prevent unnecessary LLM interruptions [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:42-68](). It buffers user speech and uses a `bot_stop_delay` to synchronize the transition between bot and user turns [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:69-79]().

### LLM Integration
The agent supports two primary backends for LLMs:
1.  **vLLM:** Recommended for performance and tool-calling support. It can be automatically started on initialization using `start_vllm_on_init` [examples/voice_agent/server/server_configs/llm_configs/nemotron_nano_v2.yaml:5-10, 42]().
2.  **HuggingFace:** `HuggingFaceLLMLocalService` provides a local fallback for models not yet optimized for vLLM [nemo/agents/voice_agent/pipecat/services/nemo/llm.py:101-121]().

### Text-to-Speech (TTS)
The `BaseNemoTTSService` manages audio generation. It supports NVIDIA models like `FastPitch` and `HifiGAN`, as well as third-party models like `Kokoro` [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:43-59](). To maintain low latency, TTS generation occurs in a dedicated background thread `_tts_processor` to avoid blocking the main asyncio loop [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:49-51, 142-180](). Text is segmented into sentences by the `SimpleSegmentedTextAggregator` to allow incremental synthesis [nemo/agents/voice_agent/pipecat/utils/text/simple_text_aggregator.py:141-152]().

For deep technical details, see [Voice Agent Architecture and Services](#8.1).

**Sources:** [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:41-92](), [examples/voice_agent/server/server_configs/default.yaml:28-31](), [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:42-79](), [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:43-180]()

---

## Configuration and Tool Calling

### Configuration Management
The `ConfigManager` handles the loading and merging of global server settings with model-specific YAML files [nemo/agents/voice_agent/utils/config_manager.py:26-39](). It utilizes a `model_registry.yaml` to resolve model identifiers to their specific configuration requirements [nemo/agents/voice_agent/utils/config_manager.py:52-65]().

### Tool Calling
The agent utilizes `ToolCallingMixin` to allow LLMs to interact with external environments [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:42-46](). Tool calling is typically enabled via the vLLM backend [examples/voice_agent/server/server_configs/llm_configs/nemotron_nano_v2.yaml:5-10](). Examples include:
*   Fetching weather data via `tool_get_city_weather` [examples/voice_agent/server/server.py:53]().
*   Adjusting agent behavior such as speaking speed or voice accents [examples/voice_agent/README.md:45]().

### Code Entity Mapping
This diagram maps high-level configuration concepts to the underlying Python classes and configuration files.

"Configuration to Code Mapping"
```mermaid
classDiagram
    class ConfigManager {
        +server_config: OmegaConf
        +model_registry: Dict
        +_configure_stt()
        +_configure_llm()
    }
    class NemoSTTService {
        +NemoStreamingASRService _model
        +run_stt(audio)
    }
    class BaseNemoTTSService {
        +_tts_queue: Queue
        +_generate_audio(text)
    }
    class NeMoTurnTakingService {
        +backchannel_phrases: List
        +is_backchannel(text)
    }

    ConfigManager ..> NemoSTTService : "Configures"
    ConfigManager ..> NeMoTurnTakingService : "Provides backchannel.yaml"
    NemoSTTService --|> STTService : "Inherits"
    BaseNemoTTSService --|> ToolCallingMixin : "Enables Tools"
```
**Sources:** [nemo/agents/voice_agent/utils/config_manager.py:26-120](), [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:68-102](), [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:42-68](), [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:46-74]()

---

## Detailed Child Pages

- **[Voice Agent Architecture and Services](#8.1)**: Deep dive into the Pipecat pipeline, including `NemoSTTService`, `NemoDiarService`, `NeMoTurnTakingService`, and `SimpleSegmentedTextAggregator`. Explains the WebSocket server implementation and the client-side package structure.
- **[Voice Agent Deployment and Configuration](#8.2)**: Covers `examples/voice_agent` (server, client, tests), YAML configuration of ASR/TTS/LLM backends, and running the agent end-to-end.

---

# Page: Voice Agent Architecture and Services

# Voice Agent Architecture and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/asr/api.rst](docs/source/asr/api.rst)
- [docs/source/asr/results.rst](docs/source/asr/results.rst)
- [examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py](examples/asr/asr_chunked_inference/rnnt/speech_to_text_streaming_infer_rnnt.py)
- [examples/asr/transcribe_speech.py](examples/asr/transcribe_speech.py)
- [nemo/collections/asr/data/audio_to_text_lhotse_prompt_index.py](nemo/collections/asr/data/audio_to_text_lhotse_prompt_index.py)
- [nemo/collections/asr/inference/model_wrappers/rnnt_inference_wrapper.py](nemo/collections/asr/inference/model_wrappers/rnnt_inference_wrapper.py)
- [nemo/collections/asr/inference/pipelines/base_pipeline.py](nemo/collections/asr/inference/pipelines/base_pipeline.py)
- [nemo/collections/asr/inference/pipelines/buffered_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/buffered_rnnt_pipeline.py)
- [nemo/collections/asr/parts/utils/streaming_utils.py](nemo/collections/asr/parts/utils/streaming_utils.py)

</details>



The NeMo Voice Agent is a modular, real-time conversational system built on top of the [Pipecat](https://github.com/pipecat-ai/pipecat) framework. It integrates NVIDIA NeMo's streaming Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and Speaker Diarization with Large Language Models (LLMs) to provide a low-latency, multi-modal interaction loop [examples/voice_agent/README.md:1-3]().

## System Architecture

The architecture follows a pipeline pattern where audio frames are processed through a sequence of services. The core of the system is the `NemoSTTService`, which manages the transition from raw audio to text, and the `NemoTTSService`, which converts LLM responses back into audio streams [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:68-70](), [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:46-47]().

### Component Relationship Diagram
The following diagram illustrates how the Python services and Pipecat frames bridge the gap between user audio and the generated agent response.

"Voice Agent Pipeline Architecture"
```mermaid
graph TD
    subgraph "ClientSpace"
        A["WebSocketClient"]
    end

    subgraph "ServerSpace"
        B["ServerPy"]
        C["NemoSTTService"]
        D["NemoDiarService"]
        E["NeMoTurnTakingService"]
        F["NemoLLMService"]
        G["BaseNemoTTSService"]
        H["SimpleSegmentedTextAggregator"]
    end

    A -- "AudioFrames" --> B
    B -- "VADAudioFrames" --> C
    C -- "TranscriptionFrame" --> E
    D -- "SpeakerTags" --> F
    E -- "LLMTextFrame" --> F
    F -- "TextTokens" --> H
    H -- "AggregatedSentences" --> G
    G -- "TTSAudioRawFrame" --> B
    B -- "WebSocketBinary" --> A

    C -.-> "NemoStreamingASRService"
    G -.-> "FastPitchModel"
```
Sources: [examples/voice_agent/server/server.py:129-180](), [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:68-80](), [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:46-55](), [nemo/agents/voice_agent/pipecat/utils/text/simple_text_aggregator.py:141-143]()

## Core Services

### NeMo STT Service
The `NemoSTTService` wraps `NemoStreamingASRService` to handle real-time transcription [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:107-114](). It supports models like `Parakeet-realtime-eou` which provide joint ASR and End-of-Utterance (EOU) detection [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:41-41]().

*   **Buffering**: Audio is collected in `audio_buffer` until it reaches `buffer_size` (default 5 frames of 16ms) before being passed to the model [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:65-65](), [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:179-182]().
*   **EOU Detection**: If the model detects the user has finished speaking, `asr_result.is_final` triggers the downstream turn-taking logic [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:189-195]().
*   **Audio Logging**: The service can optionally use an `AudioLogger` to record continuous user audio and turn-based segments [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:184-194]().

Sources: [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:41-195]()

### NeMo TTS Service
The `BaseNemoTTSService` manages the synthesis of speech from LLM text tokens [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:46-50]().
*   **Aggregation**: To avoid robotic speech from single-token synthesis, the `SimpleSegmentedTextAggregator` buffers tokens until a complete sentence or meaningful punctuation (`,`, `.`, `!`, `?`, `:`, `;`) is detected [nemo/agents/voice_agent/pipecat/utils/text/simple_text_aggregator.py:144-148]().
*   **Threading**: TTS generation runs in a background thread via `_tts_processor` to prevent blocking the main asyncio event loop during heavy tensor computations [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:142-145]().
*   **Tool Calling**: It inherits from `ToolCallingMixin`, allowing the TTS service to handle dynamic adjustments like voice switching or speed changes via LLM tools [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:46-46]().

Sources: [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:46-145](), [nemo/agents/voice_agent/pipecat/utils/text/simple_text_aggregator.py:141-148]()

### Turn-Taking and Diarization
The agent handles complex conversational dynamics through:
1.  **Diarization**: The `NeMoStreamingDiarService` (used within `NemoDiarService`) uses models like `Sortformer` to identify up to 4 speakers [nemo/agents/voice_agent/pipecat/services/nemo/streaming_diar.py:46-51](), [examples/voice_agent/server/server_configs/default.yaml:28-31](). Speaker tags (e.g., `<speaker_0>`) are injected into the LLM context to allow the model to distinguish between different users [examples/voice_agent/server/server_configs/default.yaml:54-54]().
2.  **Turn-Taking**: The `NeMoTurnTakingService` manages interruptions and backchanneling. It uses a configurable list of phrases to decide if the agent should stop speaking immediately or continue [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:27-30](), [examples/voice_agent/server/server_configs/default.yaml:33-36]().

Sources: [nemo/agents/voice_agent/pipecat/services/nemo/streaming_diar.py:46-51](), [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:27-30](), [examples/voice_agent/server/server_configs/default.yaml:28-54]()

## Data Flow and Interaction

"Natural Language to Code Entity Space Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageInput"
        Speech["UserSpeech"]
    end

    subgraph "CodeEntitySpaceASR"
        STT["NemoSTTService"]
        ASR_Core["NemoStreamingASRService"]
        Buff["CacheFeatureBufferer"]
    end

    subgraph "CodeEntitySpaceTTS"
        Agg["SimpleSegmentedTextAggregator"]
        TTS["BaseNemoTTSService"]
    end

    Speech --> STT
    STT --> ASR_Core
    ASR_Core --> Buff
    Buff -- "TranscriptionFrame" --> Agg
    Agg -- "AggregatedSentence" --> TTS
```
Sources: [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:187-190](), [nemo/agents/voice_agent/pipecat/utils/text/simple_text_aggregator.py:141-145](), [nemo/agents/voice_agent/pipecat/services/nemo/streaming_diar.py:79-85]()

### Streaming Diarization Pipeline
For streaming diarization, `NeMoStreamingDiarService` maintains a `StreamingSortformerState` across audio chunks [nemo/agents/voice_agent/pipecat/services/nemo/streaming_diar.py:86-86](). It uses a `CacheFeatureBufferer` to manage overlapping windows required by the encoder [nemo/agents/voice_agent/pipecat/services/nemo/streaming_diar.py:79-85](). The `diarize` function converts raw bytes to speaker probabilities per frame [nemo/agents/voice_agent/pipecat/services/nemo/streaming_diar.py:132-141]().

Sources: [nemo/agents/voice_agent/pipecat/services/nemo/streaming_diar.py:79-141]()

## Configuration and Management

The `ConfigManager` loads YAML files to define the agent's behavior [nemo/agents/voice_agent/utils/config_manager.py:28-30]().

| Category | Key Parameters | Purpose |
| :--- | :--- | :--- |
| **VAD** | `start_secs`, `stop_secs` | Sensitivity of speech onset/offset detection [examples/voice_agent/server/server_configs/default.yaml:14-15](). |
| **STT** | `model`, `device` | Selection of ASR model (e.g., Parakeet) and GPU [examples/voice_agent/server/server_configs/default.yaml:20-23](). |
| **LLM** | `system_prompt`, `type` | Defines agent personality and backend (vLLM vs HF) [examples/voice_agent/server/server_configs/default.yaml:39-54](). |
| **TTS** | `ignore_strings` | Characters (like `*`) that TTS should skip [examples/voice_agent/server/server_configs/default.yaml:61-63](). |

Sources: [examples/voice_agent/server/server_configs/default.yaml:11-63](), [nemo/agents/voice_agent/utils/config_manager.py:28-60]()

## Client and Transport

The system uses a FastAPI-based WebSocket server (`server.py`) to communicate with a React-based client [examples/voice_agent/server/server.py:27-27](), [examples/voice_agent/server/server.py:129-130]().
*   **Audio Format**: Raw audio is transmitted in 16-bit PCM format at 16kHz for STT and 22.05kHz for TTS [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:76-76](), [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:62-62]().
*   **Serialization**: Data is serialized using `ProtobufFrameSerializer` to ensure efficient binary transmission [examples/voice_agent/server/server.py:167-167]().
*   **Client Package**: The client uses `@pipecat-ai/websocket-transport` and `protobufjs` to manage the binary stream and UI state [examples/voice_agent/client/package-lock.json:12-14]().

Sources: [examples/voice_agent/server/server.py:129-180](), [examples/voice_agent/client/package-lock.json:7-17](), [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:71-80]()

---

# Page: Voice Agent Deployment and Configuration

# Voice Agent Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/parts/utils/streaming_utils.py](nemo/collections/asr/parts/utils/streaming_utils.py)

</details>



## Purpose and Scope
This page covers the deployment, configuration, and execution of real-time voice agents using the NeMo Speech framework. It details the structure of `examples/voice_agent` (encompassing server instances, client connections, and integration tests), the YAML configuration schemas for Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and Large Language Model (LLM) backends, and the end-to-end operational flow.

Sources: [`nemo/collections/asr/parts/utils/streaming_utils.py:1-42`]()

---

## 1. Directory Structure and Components of `examples/voice_agent`
The voice agent reference implementation resides in `examples/voice_agent/` and provides a modular architecture designed for real-time duplex interaction. The primary components include:
* **Server**: Manages WebSocket connections, state synchronization, audio stream ingest/egress, and orchestration of the Pipecat-based pipeline.
* **Client**: Handles local audio capture, playback, and WebSocket transmission to the agent server.
* **Tests**: Automated integration tests verifying pipeline latency, turn-taking, and failure recovery.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["StreamingEncoder"] -->|Feeds| B["longest_common_subsequence_merge"]
        B -->|Aligns Buffers| C["PromptedAudioToTextMiniBatch"]
    end
    subgraph "Natural Language Space"
        D["Audio Stream Ingest"] --> E["Streaming ASR Backend"]
        E --> F["Turn-Taking & LLM Processing"]
    end
    style A stroke:#000,stroke-width:2px
    style B stroke:#000,stroke-width:2px
    style C stroke:#000,stroke-width:2px
```

Sources: [`nemo/collections/asr/parts/utils/streaming_utils.py:34-42`]()

---

## 2. YAML Configuration of Backends (ASR, TTS, LLM)
Voice agent deployments rely on hierarchical YAML configurations managed via OmegaConf. These files define the operational parameters for each backend service:

| Backend | Key Configuration Parameters | Role in Pipeline |
| :--- | :--- | :--- |
| **ASR (STT)** | `model_path`, `sample_rate`, `chunk_size`, `lcs_delay` | Transcribes incoming audio streams into text tokens with low latency. |
| **LLM** | `engine`, `server_url`, `max_tokens`, `temperature` | Generates conversational text responses based on user utterances. |
| **TTS** | `model_name`, `voice`, `vocoder`, `sample_rate` | Synthesizes textual responses back into audible speech streams. |

Streaming ASR components utilize buffering strategies governed by chunk lengths and alignment parameters to ensure seamless turn-taking.

Sources: [`nemo/collections/asr/parts/utils/streaming_utils.py:82-116`]()

---

## 3. Streaming Mechanics and Alignment
Real-time voice agents require robust handling of overlapping audio buffers. The framework implements sequence-level alignment algorithms, such as the Longest Common Subsequence (LCS) merge, to reconcile consecutive audio chunks and eliminate duplication during streaming transcription.

```mermaid
graph TD
    subgraph "Code Entity Space"
        X["longest_common_subsequence_merge"] -->|Computes Matrix| Y["LCSuff"]
        Y -->|Backtracks Diagonal| Z["result_idx"]
    end
    subgraph "Natural Language Space"
        P["Previous Audio Buffer X"] --> X
        Q["Current Audio Buffer Y"] --> X
        X --> R["Cleaned Merged Transcript"]
    end
    style X stroke:#000,stroke-width:2px
    style Y stroke:#000,stroke-width:2px
    style Z stroke:#000,stroke-width:2px
```

The core alignment logic evaluates subsequence matches across buffers `X` and `Y` [nemo/collections/asr/parts/utils/streaming_utils.py:82-116](). When a complete merge is identified, the algorithm backtracks along the diagonal to determine the optimal slice length and start index [nemo/collections/asr/parts/utils/streaming_utils.py:152-167]().

Sources: [`nemo/collections/asr/parts/utils/streaming_utils.py:82-167`]()

---

## 4. Running the Agent End-to-End
To deploy and execute the voice agent pipeline end-to-end:

1. **Configure Backend Services**: Update the respective YAML configuration files to point to local or remote model checkpoints (e.g., NeMo Conformer-CTC for ASR, vLLM for LLM, and FastPitch/Magpie for TTS).
2. **Launch the WebSocket Server**: Initialize the server script to bind the pipeline components and open the communication port.
3. **Connect the Client**: Run the client application to establish a WebSocket session, stream microphone input, and play back synthesized audio responses.

Sources: [`nemo/collections/asr/parts/utils/streaming_utils.py:1-42`]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/parts/utils/wfst_utils.py](nemo/collections/asr/parts/utils/wfst_utils.py)

</details>



The NeMo Speech collection includes several standalone tools and utilities designed to facilitate data exploration, dataset preparation, and post-processing. These tools bridge the gap between raw audio data and the structured formats required for training and evaluating state-of-the-art speech models.

### System Overview: Tools to Code Mapping

The following diagram maps high-level tool functionalities to their primary entry points and core utility modules within the `tools/` directory, bridging natural language capability descriptions to explicit codebase entities.

**Tool Entry Points and Utilities**
```mermaid
graph TD
    subgraph "Data Exploration"
        SDE["SpeechDataExplorer"] --> SDE_APP["tools/speech_data_explorer/data_explorer.py"]
        SDE_APP --> SDE_REQ["tools/speech_data_explorer/requirements.txt"]
    end

    subgraph "Alignment and Segmentation"
        NFA["NeMoForcedAligner"] --> NFA_ALIGN["tools/nemo_forced_aligner/align.py"]
        NFA_ALIGN --> NFA_DP["tools/nemo_forced_aligner/utils/data_prep.py"]
        NFA_ALIGN --> NFA_CTM["tools/nemo_forced_aligner/utils/make_ctm_files.py"]
        NFA_ALIGN --> NFA_ASS["tools/nemo_forced_aligner/utils/make_ass_files.py"]
        
        SEG["CTCSegmentation"] --> SEG_RUN["tools/ctc_segmentation/run_ctc_segmentation.py"]
    end

    subgraph "Simulation and Evaluation"
        SIM["DataSimulator"] --> SIM_CORE["tools/multispeaker_simulator.py"]
        EVAL["ASREvaluator"] --> EVAL_CORE["tools/asr_evaluator.py"]
    end

    SDE_APP --> MANIFEST[".json Manifest"]
    NFA_ALIGN --> MANIFEST
    SEG_RUN --> MANIFEST
```
Sources: [tools/speech_data_explorer/data_explorer.py:1-44](), [tools/nemo_forced_aligner/align.py:1-54](), [tools/nemo_forced_aligner/utils/data_prep.py:1-19]()

---

### 9.1 Speech Data Explorer
The **Speech Data Explorer (SDE)** is a Dash-based web application for interactive exploration of ASR and TTS datasets. It allows users to visualize global statistics (alphabet distribution, vocabulary, duration histograms) and perform deep-dive error analysis on individual utterances. It supports reading manifests and audio directly from S3-compatible storage, including NVIDIA AIStore (AIS) using `AISClient` [tools/speech_data_explorer/data_explorer.py:173-194]().

Key features include:
*   **Audio Inspection**: Integrated player with waveform and spectrogram views [tools/speech_data_explorer/README.md:9-9]().
*   **Error Analysis**: Automatic calculation of WER, CER, and Word Match Rate [tools/speech_data_explorer/README.md:10-10]().
*   **Sharded Data Support**: Efficiently handles sharded paths using `_OP_/_CL_` syntax for large-scale datasets [tools/speech_data_explorer/README.md:46-58]().
*   **Model Comparison**: Side-by-side comparison of two ASR models using word-level accuracy plots via the `-nc` flag [docs/source/tools/comparison_tool.rst:4-13]().

For details, see [Speech Data Explorer](#9.1).

Sources: [tools/speech_data_explorer/data_explorer.py:173-194](), [tools/speech_data_explorer/README.md:9-58](), [docs/source/tools/comparison_tool.rst:4-13]()

---

### 9.2 NeMo Forced Aligner
The **NeMo Forced Aligner (NFA)** is a tool for generating token-, word-, and segment-level timestamps for speech audio using CTC-based models. It utilizes `viterbi_decoding` to align transcripts with audio log-probs [tools/nemo_forced_aligner/align.py:42-46](). It is designed to handle long audio files (1+ hours) and supports 14+ languages.

NFA generates several output formats:
*   **CTM Files**: Standard Time-Marked conversation files for tokens, words, and segments, generated via `make_ctm_files` [tools/nemo_forced_aligner/utils/make_ctm_files.py:23-66]().
*   **ASS Subtitles**: Advanced Substation Alpha files for visual subtitle generation with word-level highlighting, configured via `ASSFileConfig` [tools/nemo_forced_aligner/utils/make_ass_files.py:121-132]().
*   **Enhanced Manifests**: Updated JSON manifests containing paths to the generated alignment files [tools/nemo_forced_aligner/align.py:56-60]().

For details, see [NeMo Forced Aligner](#9.2).

Sources: [tools/nemo_forced_aligner/align.py:42-60](), [tools/nemo_forced_aligner/utils/make_ctm_files.py:23-66](), [tools/nemo_forced_aligner/utils/make_ass_files.py:121-132]()

---

### 9.3 CTC Segmentation Tool
The **CTC Segmentation Tool** provides a pipeline for aligning long unsegmented audio with corresponding text transcripts. This is particularly useful for creating training datasets from audiobooks or long-form recordings. The tool utilizes CTC-based models to find the most likely alignment between the audio signal and the text, subsequently cutting the audio into smaller, manageable segments.

The pipeline includes helper scripts for data preparation (`prepare_data.py`), execution (`run_ctc_segmentation.py`), and validation (`verify_segments.py`).

For details, see [CTC Segmentation Tool](#9.3).

Sources: [tools/nemo_forced_aligner/README.md:11-23]()

---

### 9.4 Speech Data Simulator and Other Tools
This section covers various utility scripts for data augmentation, simulation, and rigorous evaluation.

*   **Multispeaker Data Simulator**: Tools like `multispeaker_simulator.py` allow for the creation of synthetic multispeaker datasets by mixing single-speaker audio with various Room Impulse Responses (RIRs) and background noise.
*   **ASR Evaluator**: The `asr_evaluator.py` tool provides detailed performance metrics (WER/CER) broken down by metadata slices (e.g., speaker ID, gender, or audio quality tags).
*   **RIR Corpus Generator**: Utilities for generating or formatting Room Impulse Response datasets for training robust far-field ASR models.

For details, see [Speech Data Simulator and Other Tools](#9.4).

Sources: [tools/speech_data_explorer/README.md:6-13]()

---

### Tooling Workflow Diagram
The following diagram illustrates how these tools typically interact during a model development lifecycle, linking conceptual stages to specific source execution targets.

**Speech Tooling Lifecycle**
```mermaid
flowchart LR
    Raw["RawAudioAndText"] --> CTCSeg["tools/ctc_segmentation/run_ctc_segmentation.py"]
    CTCSeg --> InitManifest["ProcessedJSONManifest"]
    InitManifest --> SDE["tools/speech_data_explorer/data_explorer.py"]
    SDE --> Sim["tools/multispeaker_simulator.py"]
    Sim --> Train["ModelTrainingLoop"]
    Train --> NFA["tools/nemo_forced_aligner/align.py"]
    NFA --> Eval["tools/asr_evaluator.py"]
```
Sources: [tools/nemo_forced_aligner/README.md:11-23](), [tools/speech_data_explorer/README.md:6-13]()

---

# Page: Speech Data Explorer

# Speech Data Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/parts/submodules/ctc_decoding.py](nemo/collections/asr/parts/submodules/ctc_decoding.py)
- [nemo/collections/asr/parts/submodules/rnnt_decoding.py](nemo/collections/asr/parts/submodules/rnnt_decoding.py)
- [nemo/collections/asr/parts/utils/asr_confidence_utils.py](nemo/collections/asr/parts/utils/asr_confidence_utils.py)
- [tests/collections/asr/confidence/test_word_confidence_aggregation.py](tests/collections/asr/confidence/test_word_confidence_aggregation.py)

</details>



The **Speech Data Explorer (SDE)** is a web-based application built on the [Dash](https://plotly.com/dash/) framework designed for the interactive exploration, visualization, and error analysis of speech datasets. It serves as a critical tool in the NeMo ASR and TTS pipelines, allowing developers to inspect data quality, visualize model performance through Word Error Rate (WER) and Character Error Rate (CER) metrics, and perform comparative analysis between different model checkpoints.

## System Architecture and Data Flow

SDE operates as a standalone tool that consumes NeMo-standard JSON manifests. It integrates with various storage backends, including local filesystems and S3-compatible object storage (e.g., NVIDIA AIStore).

### Data Flow Diagram
The following diagram illustrates how data is ingested from manifests and audio sources, processed into metrics, and served via the Dash web interface.

**SDE Data Ingestion and Processing**
```mermaid
graph TD
    subgraph "Storage Layer"
        M["JSON Manifests"]
        A["Audio Files (.wav/.flac)"]
        T["Tarred Audio (WebDataset)"]
        D["DALI Index Files"]
    end

    subgraph "Processing Logic"
        P["argparse Parser"] --> Load["Manifest Loading"]
        Load --> S3["S3/AIS Client"]
        Load --> Local["Local FS"]
        
        Metrics["Metric Estimation Loop"]
        Metrics --> WER["kaldialign (WER/CER)"]
        Metrics --> Audio["librosa (Bandwidth/Signal Level)"]
        Metrics --> Diff["diff_match_patch (Visual Diff)"]
    end

    subgraph "Web UI"
        UI["Dash App Instance"]
        Stats["Statistics Tab"]
        Samples["Samples Tab"]
        CT["Comparison Tool Tab"]
        Player["Audio Player Component"]
    end

    M --> Load
    A --> Audio
    T --> Audio
    D --> Audio
    
    Metrics --> Stats
    Metrics --> Samples
    Metrics --> CT
    Samples --> Player
    UI --> Stats
    UI --> Samples
    UI --> CT
```
Sources: `[tools/speech_data_explorer/data_explorer.py:15-53]`, `[tools/speech_data_explorer/README.md:6-14]`, `[docs/source/tools/comparison_tool.rst:72-95]`

## Key Implementation Details

### 1. Manifest Handling and Comparison
The tool supports both single and dual manifest inputs. When two manifests are provided or when a single manifest contains multiple prediction fields, SDE activates its comparison mode.

*   **Required Fields:** `audio_filepath`, `duration`, and `text` `[tools/speech_data_explorer/README.md:120-124]()`.
*   **Error Analysis:** SDE uses `kaldialign` and `editdistance` to compute WER, CER, and Word Match Rate (WMR) `[tools/speech_data_explorer/data_explorer.py:39-48]()`.
*   **Model Comparison:** Users can compare two models by passing two manifests or using the `-nc` flag to specify two prediction fields (e.g., `pred_text_model1`) within one manifest `[tools/speech_data_explorer/README.md:96-116]()`.

### 2. S3 and AIStore Integration
SDE includes a specialized `AISClient` for S3-compatible storage that supports Bearer token authentication, specifically optimized for NVIDIA AIStore (AIS) `[tools/speech_data_explorer/data_explorer.py:173-195]()`. 

*   **Config Parsing:** The `parse_s3cfg` function handles `.s3cfg` files to extract access keys and host information `[tools/speech_data_explorer/data_explorer.py:134-171]()`.
*   **Sharded Paths:** It supports sharded paths using the `_OP_start..end_CL_` syntax, expanded via `braceexpand` (if available) into a Cartesian product of paths `[tools/speech_data_explorer/data_explorer.py:114-120]()`, `[tools/speech_data_explorer/README.md:46-69]()`.

### 3. Tarred Dataset Support
For large-scale datasets, SDE supports reading directly from tarred archives. It uses DALI index files (`.idx`) to perform efficient byte-range reads via the `tar-base-path` and `dali-index-base` flags, avoiding the need to extract full archives to disk for playback `[tools/speech_data_explorer/README.md:71-94]()`.

### Code Entity Association
The following diagram bridges natural language feature descriptions to specific Python classes and libraries implemented in the codebase.

**Feature to Code Entity Mapping**
```mermaid
classDiagram
    class DataExplorer {
        +parse_s3cfg()
        +get_s3_client()
        +AISClient
    }
    class AISClient {
        +get_object(Bucket, Key, Range)
    }
    class MetricsLogic {
        +edit_distance() : kaldialign
        +diff_match_patch() : diff_match_patch
        +load() : librosa
    }
    class UI_Framework {
        +dash_table : DataTable
        +dcc : Dash Core Components
        +dbc : dash_bootstrap_components
    }

    DataExplorer --> AISClient : initializes
    DataExplorer --> MetricsLogic : invokes for WER/CER
    DataExplorer --> UI_Framework : constructs Layout
```
Sources: `[tools/speech_data_explorer/data_explorer.py:36-50]`, `[tools/speech_data_explorer/data_explorer.py:173-220]`, `[tools/speech_data_explorer/requirements.txt:1-13]`

## Launching the Application

The application is launched via `data_explorer.py` with various configuration flags.

| Argument | Description |
| :--- | :--- |
| `manifest` | Positional: Path to the JSON manifest(s). |
| `--vocab` | Path to a vocabulary file to highlight Out-of-Vocabulary (OOV) words `[docs/source/tools/comparison_tool.rst:45]()`. |
| `--port` | The port for the Dash server (default: 8050) `[tools/speech_data_explorer/README.md:133]()`. |
| `-a` / `--estimate-audio-metrics` | Estimate frequency bandwidth and signal level of audio recordings `[docs/source/tools/comparison_tool.rst:49-50]()`. |
| `--s3cfg` | Path to S3 config file (e.g., `~/.s3cfg[default]`) or `AIS` `[tools/speech_data_explorer/README.md:139]()`. |
| `-nc` / `--names_compared` | Two field names for model comparison (e.g., `pred_text_A pred_text_B`) `[docs/source/tools/comparison_tool.rst:53]()`. |
| `--tar-base-path` | Path to tarred audio files `[tools/speech_data_explorer/README.md:137]()`. |

**Example Usage:**
```bash
# Basic launch with local manifest
python tools/speech_data_explorer/data_explorer.py my_dataset.json

# Comparing two models using AIStore
export AIS_ENDPOINT=http://ais-gateway:8080
export AIS_AUTHN_TOKEN=your_token
python tools/speech_data_explorer/data_explorer.py s3://bucket/manifest.json --s3cfg AIS -nc pred_text_m1 pred_text_m2
```
Sources: `[tools/speech_data_explorer/README.md:22-45]`, `[docs/source/tools/comparison_tool.rst:36-54]`

## Interface Tabs

### Statistics Page
Displays global dataset properties and aggregated error metrics:
*   **Alphabet & Vocabulary:** Distributions of characters and words `[tools/speech_data_explorer/README.md:7]()`.
*   **Histograms:** Distributions of audio duration and custom numeric metadata `[docs/source/tools/comparison_tool.rst:64-65]()`.
*   **Error Analysis:** Global WER/CER metrics if `pred_text` is present `[docs/source/tools/comparison_tool.rst:66-68]()`.

### Samples Page
Allows navigation across the entire dataset and exploration of individual utterances:
*   **Sorting & Filtering:** The DataTable supports complex filtering expressions `[docs/source/tools/comparison_tool.rst:107-108]()`.
*   **Utterance Inspection:** Displays waveform, spectrogram, and reference/predicted text diffs `[tools/speech_data_explorer/README.md:9-10]()`.

### Comparison Tool Page
Activated when `--names_compared` is used, this tab enables word-level accuracy exploration:
*   **Accuracy Plot:** An interactive visualization where the X and Y axes represent the accuracy of the two compared models `[docs/source/tools/comparison_tool.rst:130-153]()`.
*   **Word Spreading:** A "radius" parameter adds random jitter to overlapping points to facilitate inspection `[docs/source/tools/comparison_tool.rst:139-147]()`.

Sources: `[docs/source/tools/comparison_tool.rst:72-156]`, `[tools/speech_data_explorer/README.md:6-14]`

---

# Page: NeMo Forced Aligner

# NeMo Forced Aligner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/parts/submodules/ctc_decoding.py](nemo/collections/asr/parts/submodules/ctc_decoding.py)
- [nemo/collections/asr/parts/submodules/rnnt_decoding.py](nemo/collections/asr/parts/submodules/rnnt_decoding.py)
- [nemo/collections/asr/parts/utils/asr_confidence_utils.py](nemo/collections/asr/parts/utils/asr_confidence_utils.py)
- [tests/collections/asr/confidence/test_word_confidence_aggregation.py](tests/collections/asr/confidence/test_word_confidence_aggregation.py)
- [tests/collections/asr/test_word_alignment_parameters.py](tests/collections/asr/test_word_alignment_parameters.py)

</details>



NeMo Forced Aligner (NFA) is a specialized tool designed to generate high-precision token-, word-, and segment-level timestamps for speech audio using Connectionist Temporal Classification (CTC) based ASR models [tools/nemo_forced_aligner/README.md:11-11](). It supports processing long-form audio (1+ hours) and provides outputs in standard formats such as CTM (Time-Marked Conversation) and ASS (Advanced Substation Alpha) for subtitling [tools/nemo_forced_aligner/align.py:56-57,105-107]().

Sources: [tools/nemo_forced_aligner/README.md:11-11](), [tools/nemo_forced_aligner/align.py:56-107]()

## System Architecture and Data Flow

NFA operates by utilizing the log-probabilities generated by a CTC-based ASR model to perform Viterbi decoding against a target transcript [tools/nemo_forced_aligner/align.py:60-65]().

### High-Level Data Flow

The following diagram illustrates the transition from raw input data to aligned output artifacts, bridging natural language and code entity spaces.

**NFA Alignment Pipeline**
```mermaid
graph TD
    subgraph "InputSpace"
        A["ManifestJSONL"] --> B["data_prep.py"]
        C["AudioFilesWAV"] --> B
    end

    subgraph "NaturalLanguageSpace"
        B --> D["ReferenceText"]
        D --> E["Tokenizer"]
    end

    subgraph "CodeEntitySpace"
        E --> F["EncDecCTCModel"]
        F -- "LogProbs" --> G["viterbi_decoding"]
        G -- "AlignmentObject" --> H["make_ctm_files.py"]
        G -- "AlignmentObject" --> I["make_ass_files.py"]
        G -- "AlignmentObject" --> J["write_manifest_out_line"]
    end

    subgraph "OutputSpace"
        H --> K["CTMFiles"]
        I --> L["ASSSubtitles"]
        J --> M["OutputManifest"]
    end
```
Sources: [tools/nemo_forced_aligner/align.py:56-107](), [tools/nemo_forced_aligner/utils/data_prep.py:66-98](), [tools/nemo_forced_aligner/utils/make_ass_files.py:1-30]()

## Core Components

### 1. Data Preparation (`data_prep.py`)
The data preparation utility handles the ingestion of NeMo manifests. It ensures that audio paths are resolved correctly and that text is normalized for the aligner (e.g., removing Byte Order Marks (BOM), collapsing whitespace, and converting ellipses) [tools/nemo_forced_aligner/utils/data_prep.py:71-85]().

Key Functions:
* `get_manifest_lines_batch`: Reads a slice of the manifest and resolves relative `audio_filepath` entries [tools/nemo_forced_aligner/utils/data_prep.py:68-74]().
* `get_batch_starts_ends`: Calculates indices for chunking manifest processing based on the configured `batch_size` [tools/nemo_forced_aligner/utils/data_prep.py:21-34]().
* `is_entry_in_all_lines`: Validates manifest consistency by checking for required keys across all JSON entries [tools/nemo_forced_aligner/utils/data_prep.py:54-65]().

Sources: [tools/nemo_forced_aligner/utils/data_prep.py:19-100]()

### 2. Alignment Engine (`align.py`)
The primary entry point for the tool is `align.py`. It initializes the ASR model and orchestrates the inference and decoding process [tools/nemo_forced_aligner/align.py:37-38,111-135]().

**Model Compatibility:**
NFA requires CTC-based models. It supports:
* `EncDecCTCModel` and `EncDecCTCModelBPE` [tools/nemo_forced_aligner/align.py:34-34]().
* `EncDecHybridRNNTCTCModel` (operating in CTC mode) [tools/nemo_forced_aligner/align.py:35-35]().

**Inference Strategies:**
For large audio files, NFA supports `use_buffered_infer` which utilizes `FrameBatchASR` streaming to extract logits without exceeding GPU memory [tools/nemo_forced_aligner/align.py:36-36,93-97](). It also supports `simulate_cache_aware_streaming` for real-time simulation [tools/nemo_forced_aligner/align.py:103-103]().

Sources: [tools/nemo_forced_aligner/align.py:34-135]()

### 3. Viterbi Decoding and Utils
The alignment logic resides in `nemo.collections.asr.parts.utils.aligner_utils`.
* `viterbi_decoding`: Computes the most likely path through the log-probs given the sequence of tokens [tools/nemo_forced_aligner/align.py:45-45]().
* `add_t_start_end_to_utt_obj`: Post-processes the Viterbi path to assign absolute timestamps to words and segments [tools/nemo_forced_aligner/align.py:43-43]().
* `get_batch_variables`: Prepares tensors and metadata for batched decoding operations [tools/nemo_forced_aligner/align.py:44-44]().

Sources: [tools/nemo_forced_aligner/align.py:34-46]()

## Output Generation

NFA generates three primary types of output artifacts:

| Format | File Extension | Purpose |
| :--- | :--- | :--- |
| **CTM** | `.ctm` | Standard NIST format for time-marked conversation, used for ASR evaluation [tools/nemo_forced_aligner/align.py:31-31,112-118](). |
| **ASS** | `.ass` | Advanced Substation Alpha subtitles with support for word-level highlighting [tools/nemo_forced_aligner/align.py:30-30,122-132](). |
| **Manifest** | `.json` | A copy of the input manifest updated with paths to the generated alignment files [tools/nemo_forced_aligner/align.py:32-32](). |

Sources: [tools/nemo_forced_aligner/align.py:30-33,112-132]()

### Subtitle Generation (`make_ass_files.py`)
The ASS generator creates subtitles that can highlight text as it is spoken. It uses `ASSFileConfig` to control visual parameters like `fontsize`, `vertical_alignment`, and colors [tools/nemo_forced_aligner/align.py:122-132]().

**Alignment Data Structure Mapping**
The following class diagram maps the internal data structures used during the alignment and output generation phase, associating conceptual structures with code classes.

**DataStructuresMapping**
```mermaid
classDiagram
    class UttObj {
        +str audio_filepath
        +List segments_and_tokens
    }
    class Segment {
        +List words_and_tokens
        +float start_time
        +float end_time
    }
    class Word {
        +str text
        +List tokens
        +float start_time
    }
    class Token {
        +str text
        +float start_time
        +float end_time
    }

    UttObj *-- Segment
    Segment *-- Word
    Word *-- Token
```
Sources: [tools/nemo_forced_aligner/align.py:111-135](), [tools/nemo_forced_aligner/utils/make_ass_files.py:1-30]()

## Usage Examples

### Basic Alignment
To align a manifest using a pre-trained FastConformer model:
```bash
python tools/nemo_forced_aligner/align.py \
    pretrained_name="stt_en_fastconformer_hybrid_large_pc" \
    manifest_filepath="my_data.json" \
    output_dir="alignments/"
```
Sources: [tools/nemo_forced_aligner/README.md:19-23]()

### Alignment with Predicted Text
If reference text is unavailable, NFA can transcribe the audio first and then align against its own prediction by setting `align_using_pred_text=True` [tools/nemo_forced_aligner/align.py:70-71]().

Sources: [tools/nemo_forced_aligner/align.py:70-71]()

### Long Audio Handling
For files exceeding typical memory limits, enable buffered inference:
```bash
python tools/nemo_forced_aligner/align.py \
    ... \
    use_buffered_infer=True \
    chunk_len_in_secs=1.6 \
    total_buffer_in_secs=4.0 \
    chunk_batch_size=32
```
Sources: [tools/nemo_forced_aligner/align.py:93-101]()

## Related Tooling: CTC Segmentation

While NFA focuses on precise alignment of existing transcripts, NeMo also provides a CTC Segmentation tool (Section 9.3) for splitting massive audio files into smaller training fragments based on a rough transcript.

* **Data Preparation**: Normalizes text and converts audio to the required format (16kHz WAV).
* **Segmentation**: Executes the algorithm to find optimal split points.
* **Audio Cutting**: Slices the original audio into segments based on generated timestamps.

Sources: [tools/nemo_forced_aligner/align.py:1-135](), [tools/nemo_forced_aligner/utils/data_prep.py:1-100](), [tools/nemo_forced_aligner/README.md:1-30]()

---

# Page: CTC Segmentation Tool

# CTC Segmentation Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo/collections/asr/losses/ctc.py](nemo/collections/asr/losses/ctc.py)
- [nemo/collections/asr/parts/triton/ctc_loss.py](nemo/collections/asr/parts/triton/ctc_loss.py)
- [tests/collections/asr/test_ctc_loss.py](tests/collections/asr/test_ctc_loss.py)

</details>



The CTC Segmentation Tool is a specialized utility pipeline located in `tools/ctc_segmentation/` designed to split long audio files and their corresponding transcripts into shorter fragments suitable for training Automatic Speech Recognition (ASR) models [tutorials/tools/CTC_Segmentation_Tutorial.ipynb:95-100](). It leverages pre-trained CTC-based ASR models to align text with audio and extracts high-quality segments based on alignment confidence scores and multi-pass verification [tutorials/tools/CTC_Segmentation_Tutorial.ipynb:95-100](), [tools/ctc_segmentation/requirements.txt:1-1]().

## System Architecture and Data Flow

The pipeline executes in a multi-stage workflow comprising text/audio preprocessing, CTC alignment, cross-window verification, audio cutting, and secondary error filtering.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Preprocessing"
        A["OriginalAudio"] --> B["prepare_data.py"]
        C["RawTranscript"] --> B
        B --> D["ProcessedWAV"]
        B --> E["NormalizedText"]
    end

    subgraph "Alignment"
        D --> F["run_ctc_segmentation.py"]
        E --> F
        G["PretrainedCTCModel"] --> F
        F --> H["AlignmentSegments"]
    end

    subgraph "Post-processing"
        H --> I["verify_segments.py"]
        I --> J["VerifiedSegments"]
        J --> K["cut_audio.py"]
        K --> L["FinalManifest"]
        K --> M["AudioClips"]
    end

    subgraph "Filtering"
        L --> N["run_filter.sh"]
        N --> O["transcribe_speech.py"]
        O --> P["get_metrics_and_filter.py"]
        P --> Q["FilteredManifest"]
    end
```
**Sources:** [tools/ctc_segmentation/run_segmentation.sh:92-135](), [tools/ctc_segmentation/run_filter.sh:52-84]()

## Core Components

### 1. Data Preparation (`prepare_data.py`)
This script standardizes the raw inputs before alignment.
*   **Audio Processing:** Converts input files to `.wav` format using `sox.Transformer`, enforces a 16kHz sampling rate, and trims leading prefixes if specified [tools/ctc_segmentation/scripts/prepare_data.py:98-120]().
*   **Text Normalization:** Breaks transcripts into sentence fragments and converts numbers to spoken forms via `num2words` or `nemo_text_processing` [tools/ctc_segmentation/scripts/prepare_data.py:122-157](). Supports multiple languages including English, Russian, German, and Spanish [tools/ctc_segmentation/scripts/prepare_data.py:23-23](), [tools/ctc_segmentation/scripts/prepare_data.py:48-53]().
*   **Sentence Splitting:** Applies regex and auxiliary split symbols (e.g., `;`, `:`) to keep segments under a target word length limit (default 40 words) for numerical stability during alignment [tools/ctc_segmentation/scripts/prepare_data.py:63-75]().

Sources: [tools/ctc_segmentation/scripts/prepare_data.py:23-157]()

### 2. CTC Segmentation Logic (`run_ctc_segmentation.py` & `utils.py`)
This is the core alignment module.
*   **Model Loading:** Supports `EncDecCTCModel` and `EncDecHybridRNNTCTCModel` [tools/ctc_segmentation/scripts/run_ctc_segmentation.py:84-88](). Hybrid models explicitly reconfigure their decoding strategy to CTC via `change_decoding_strategy(decoder_type="ctc")` [tools/ctc_segmentation/scripts/run_ctc_segmentation.py:100-101]().
*   **Log Probability Extraction:** The ASR model generates frame-level log probabilities across the vocabulary [tools/ctc_segmentation/scripts/run_ctc_segmentation.py:155-165](). Both character-based and BPE-based tokenizers are supported [tools/ctc_segmentation/scripts/run_ctc_segmentation.py:104-112]().
*   **Alignment Execution:** The `get_segments` function in `utils.py` wraps the external `ctc_segmentation` library [tools/ctc_segmentation/scripts/utils.py:30-42](). It constructs a transition matrix representing the ground-truth text sequence, handling blank token indexing [tools/ctc_segmentation/scripts/utils.py:98-108](), [tools/ctc_segmentation/scripts/utils.py:135-151]().

Sources: [tools/ctc_segmentation/scripts/run_ctc_segmentation.py:84-165](), [tools/ctc_segmentation/scripts/utils.py:30-151]()

### 3. Verification and Cutting
*   **`verify_segments.py`:** Compares alignments generated across different decoding window sizes (e.g., 8000 and 12000 frames). Segments showing high divergence between window configurations are flagged as unreliable and discarded [tools/ctc_segmentation/scripts/verify_segments.py:55-90]().
*   **`cut_audio.py`:** Parses verified timestamp bounds and slices the original audio into discrete `.wav` clips [tools/ctc_segmentation/scripts/cut_audio.py:50-85](). It computes boundary absolute mean amplitudes (`start_abs`, `end_abs`) to aid in silence and noise detection [tools/ctc_segmentation/scripts/cut_audio.py:114-115]().

Sources: [tools/ctc_segmentation/scripts/verify_segments.py:55-90](), [tools/ctc_segmentation/scripts/cut_audio.py:50-115]()

### 4. Quality Filtering (`run_filter.sh`)
Executes secondary validation by transcribing generated audio chunks and comparing hypotheses against the ground-truth text.
*   **Metrics Calculation:** Computes Word Error Rate (WER), Character Error Rate (CER), and boundary-specific "Edge CER" [tools/ctc_segmentation/scripts/get_metrics_and_filter.py:64-100]().
*   **Thresholding:** Filters out samples exceeding `max_cer`, `max_wer`, or `max_len_diff_ratio` limits to preserve only high-fidelity training pairs [tools/ctc_segmentation/scripts/get_metrics_and_filter.py:117-147]().

Sources: [tools/ctc_segmentation/scripts/get_metrics_and_filter.py:64-147]()

## Technical Mapping: Logic to Code Entities

The following diagram bridges the high-level functional stages to the actual codebase classes and entry-point scripts.

```mermaid
classDiagram
    class PrepareDataScript {
        +process_audio()
        +split_text()
        +Normalizer
    }
    class CTCSegmentationScript {
        +run_ctc_segmentation.py
        +get_segments()
        +_prepare_tokenized_text_for_bpe_model()
        +ctc_segmentation.ctc_segmentation()
    }
    class AudioCutterScript {
        +process_alignment()
        +scipy.io.wavfile.write()
    }
    class MetricsFilterScript {
        +get_metrics_and_filter.py
        +_calculate()
        +_apply_filters()
    }

    PrepareDataScript ..> CTCSegmentationScript : "ProcessedWAV_and_TXT"
    CTCSegmentationScript ..> AudioCutterScript : "VerifiedTimestamps"
    AudioCutterScript ..> MetricsFilterScript : "ManifestWithClips"

    CTCSegmentationScript -- EncDecCTCModel : "uses transcribe(return_hypotheses=True)"
    MetricsFilterScript -- TranscribeSpeechScript : "uses asr/transcribe_speech.py"
```
**Sources:** [tools/ctc_segmentation/scripts/prepare_data.py:98-122](), [tools/ctc_segmentation/scripts/run_ctc_segmentation.py:155-155](), [tools/ctc_segmentation/scripts/utils.py:30-135](), [tools/ctc_segmentation/scripts/get_metrics_and_filter.py:64-117]()

## Key Configuration Parameters

| Parameter | Script | Description |
| :--- | :--- | :--- |
| `--model` | `prepare_data.py` | Pre-trained NeMo model name or path [tools/ctc_segmentation/scripts/prepare_data.py:61-62](). |
| `--window_len` | `run_ctc_segmentation.py` | Window size for the segmentation algorithm in frames [tools/ctc_segmentation/scripts/run_ctc_segmentation.py:43-43](). |
| `--threshold` | `cut_audio.py` | Minimum alignment score required to accept a segment [tools/ctc_segmentation/scripts/cut_audio.py:32-32](). |
| `--max_cer` | `get_metrics_and_filter.py` | Maximum permitted Character Error Rate for filtering [tools/ctc_segmentation/scripts/get_metrics_and_filter.py:37-37](). |
| `--use_nemo_normalization` | `prepare_data.py` | Flag to enable NeMo text normalization utilities [tools/ctc_segmentation/scripts/prepare_data.py:75-78](). |

Sources: [tools/ctc_segmentation/scripts/prepare_data.py:61-78](), [tools/ctc_segmentation/scripts/run_ctc_segmentation.py:43-43](), [tools/ctc_segmentation/scripts/cut_audio.py:32-32](), [tools/ctc_segmentation/scripts/get_metrics_and_filter.py:37-37]()

## Execution Scripts

### `run_segmentation.sh`
Shell driver that orchestrates the end-to-end alignment pipeline:
1. Runs `prepare_data.py` for text normalization and audio resampling [tools/ctc_segmentation/run_segmentation.sh:92-104]().
2. Executes `run_ctc_segmentation.py` across dual window sizes (e.g., 8000 and 12000) for cross-validation [tools/ctc_segmentation/run_segmentation.sh:106-117]().
3. Runs `verify_segments.py` to discard conflicting alignments [tools/ctc_segmentation/run_segmentation.sh:119-123]().
4. Invokes `cut_audio.py` to export audio slices and output manifests [tools/ctc_segmentation/run_segmentation.sh:125-135]().

Sources: [tools/ctc_segmentation/run_segmentation.sh:92-135]()

### `run_filter.sh`
Shell driver that manages post-segmentation quality assurance:
1. Transcribes generated clips using `examples/asr/transcribe_speech.py` [tools/ctc_segmentation/run_filter.sh:61-67]().
2. Computes evaluation metrics and prunes low-quality samples using `get_metrics_and_filter.py` [tools/ctc_segmentation/run_filter.sh:69-84]().

Sources: [tools/ctc_segmentation/run_filter.sh:52-84]()

---

# Page: Speech Data Simulator and Other Tools

# Speech Data Simulator and Other Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/one_logger.rst](docs/source/core/one_logger.rst)
- [nemo/collections/asr/one_logger.py](nemo/collections/asr/one_logger.py)
- [nemo/collections/asr/parts/mixins/diarization.py](nemo/collections/asr/parts/mixins/diarization.py)
- [nemo/collections/asr/parts/mixins/transcription.py](nemo/collections/asr/parts/mixins/transcription.py)
- [nemo/collections/asr/parts/submodules/ctc_decoding.py](nemo/collections/asr/parts/submodules/ctc_decoding.py)
- [nemo/collections/asr/parts/submodules/rnnt_decoding.py](nemo/collections/asr/parts/submodules/rnnt_decoding.py)
- [nemo/collections/asr/parts/utils/asr_confidence_utils.py](nemo/collections/asr/parts/utils/asr_confidence_utils.py)
- [nemo/collections/audio/models/audio_to_audio.py](nemo/collections/audio/models/audio_to_audio.py)
- [nemo/collections/audio/one_logger.py](nemo/collections/audio/one_logger.py)
- [nemo/collections/speechlm2/data/datamodule.py](nemo/collections/speechlm2/data/datamodule.py)
- [nemo/collections/speechlm2/models/duplex_ear_tts.py](nemo/collections/speechlm2/models/duplex_ear_tts.py)
- [nemo/collections/speechlm2/models/duplex_s2s_model.py](nemo/collections/speechlm2/models/duplex_s2s_model.py)
- [nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py](nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py)
- [tests/collections/asr/confidence/test_word_confidence_aggregation.py](tests/collections/asr/confidence/test_word_confidence_aggregation.py)

</details>



This section covers the specialized standalone tools bundled within the NeMo Speech collection for generating synthetic multispeaker datasets, preparing data for LLM customization, and performing advanced ASR evaluation.

## Multispeaker Data Simulator

The Multispeaker Data Simulator is a tool designed to address the scarcity of labeled multispeaker audio data. It generates synthetic audio sessions by combining single-speaker utterances based on word alignments, allowing for controlled overlap, background noise, and Room Impulse Response (RIR) simulation.

### Implementation and Data Flow

The simulator is primarily implemented in the `MultiSpeakerSimulator` class [nemo/collections/asr/data/data_simulation.py:65-150](). It orchestrates the session generation by utilizing a `SpeechSampler` to select utterances and a `DataAnnotator` to generate RTTM and JSON manifest labels [nemo/collections/asr/data/data_simulation.py:154-155]().

**Core Logic Flow:**
1. **Speaker Selection:** The simulator reads the input manifest via `read_manifest` [nemo/collections/asr/data/data_simulation.py:157]() and builds a speaker-sample map [nemo/collections/asr/data/data_simulation.py:158](). It then assigns "dominance" values (percentage of speaking time) to unique speaker IDs [tools/speech_data_simulator/conf/data_simulator.yaml:18-19]().
2. **Utterance Construction:** Sentences are sampled using a negative binomial distribution for length [tools/speech_data_simulator/conf/data_simulator.yaml:15-17](). Word-level alignments are used to truncate audio precisely to the desired length [nemo/collections/asr/data/data_simulation.py:87-103]().
3. **Session Assembly:** The engine iteratively places utterances in a timeline, applying either silence or overlap based on configured probabilities (`mean_silence`, `mean_overlap`) [tools/speech_data_simulator/conf/data_simulator.yaml:22-31]().
4. **Augmentation:** Applies segment-level perturbations (e.g., `gain`) or session-level augmentations (e.g., `white_noise`) using `process_augmentations` [nemo/collections/asr/data/data_simulation.py:28]().

### RIR and Far-Field Simulation
The simulator supports synthetic RIR generation to model multi-microphone environments using two backends:
* **PyRoomAcoustics**: CPU-based shoebox room simulation [nemo/collections/asr/data/data_simulation.py:51-56]().
* **gpuRIR**: GPU-accelerated RIR simulation for faster processing of large batches [nemo/collections/asr/data/data_simulation.py:58-62]().

### Simulation System Entity Map

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Simulator Engine** | `MultiSpeakerSimulator` | [nemo/collections/asr/data/data_simulation.py:65]() |
| **Annotation Logic** | `DataAnnotator` | [nemo/collections/asr/parts/utils/data_simulation_utils.py:30]() |
| **Sampling Logic** | `SpeechSampler` | [nemo/collections/asr/parts/utils/data_simulation_utils.py:31]() |
| **Entry Point Script** | `multispeaker_simulator.py` | [tools/speech_data_simulator/multispeaker_simulator.py]() |
| **Config Schema** | `data_simulator.yaml` | [tools/speech_data_simulator/conf/data_simulator.yaml]() |

Title: Simulation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Single Speaker Manifest"] --> B["Multispeaker Session"]
        B --> C["Overlapping Speech"]
        B --> D["Room Reverberation"]
    end

    subgraph "Code Entity Space"
        A1["read_manifest"] --> B1["MultiSpeakerSimulator"]
        B1 --> C1["SpeechSampler.sample_utterance"]
        B1 --> D1["simulateRIR (gpuRIR/PRA)"]
        C1 --> E1["DataAnnotator.annotate"]
        E1 --> F1["output.wav / output.rttm"]
    end

    B --> B1
    C --> C1
    D --> D1
```

Sources: [nemo/collections/asr/data/data_simulation.py:65-160](), [tools/speech_data_simulator/conf/data_simulator.yaml:1-110](), [tutorials/tools/Multispeaker_Simulator.ipynb:157-165]()

---

## ASR Evaluator

The `asr_evaluator.py` tool provides a framework for evaluating ASR models beyond simple global WER. It allows for "sliced" evaluation based on metadata fields.

### Key Functions and Logic
* **`run_asr_inference`**: Orchestrates the transcription process. It detects the model type (CTC, RNNT, or AED) via `model_name_contains` [tools/asr_evaluator/utils.py:24-34]() and selects the appropriate inference script (offline vs. chunked) [tools/asr_evaluator/utils.py:37-82]().
* **`cal_write_wer`**: Calculates Word Error Rate (WER) or Character Error Rate (CER) using `word_error_rate_detail` [nemo/collections/asr/parts/utils/eval_utils.py:22]() and writes a detailed manifest containing `pred_text`, `wer`, and error counts (insertions, deletions, substitutions) [nemo/collections/asr/parts/utils/eval_utils.py:157-220]().
* **`cal_target_metadata_wer`**: (Associated with `analyst.metadata` config) Aggregates WER statistics across metadata slots defined in the configuration [tools/asr_evaluator/conf/eval.yaml:58-81]().

### Evaluation Configuration
The tool uses `eval.yaml` to define metadata slots for analysis:
* **Duration Slots**: Groups results by audio length (e.g., `[0,2]`, `[2,5]` seconds) [tools/asr_evaluator/conf/eval.yaml:61]().
* **Categorical Slots**: Groups results by tags like `gender`, `speaker`, or `emotion` [tools/asr_evaluator/conf/eval.yaml:64-81]().

Sources: [tools/asr_evaluator/utils.py:37-180](), [nemo/collections/asr/parts/utils/eval_utils.py:157-220](), [tools/asr_evaluator/conf/eval.yaml:46-82]()

---

## Customization Dataset Preparation Tool

This utility (`customization_dataset_preparation.py`) assists in converting various raw data formats into the `.jsonl` format required by NeMo LLM Customization (PEFT/Adapter tuning).

### Features
1. **Format Conversion**: The `load_file_into_df` function supports `.json`, `.csv`, `.tsv`, and `.xlsx` to `.jsonl` conversion using pandas [tools/customization_dataset_preparation/customization_dataset_preparation.py:63-82]().
2. **Template Application**: Users can define `prompt_template` and `completion_template` to map arbitrary columns into the required `prompt` and `completion` fields [tools/customization_dataset_preparation/customization_dataset_preparation.py:33-38]().
3. **Hyperparameter Recommendation**: The `recommend_hyperparameters` function analyzes dataset size and sequence lengths to suggest optimal `batch_size`, `learning_rate`, and `max_seq_length` [tools/customization_dataset_preparation/customization_dataset_preparation.py:92-145]().

Title: Dataset Preparation Logic
```mermaid
graph LR
    subgraph "Input Formats"
        CSV["CSV / TSV"]
        XLSX["Excel"]
        JSON["JSON"]
    end

    subgraph "Processing Pipeline"
        LD["load_file_into_df"]
        TP["Apply Prompt Templates"]
        RH["recommend_hyperparameters"]
    end

    subgraph "Output"
        JL["prompt/completion JSONL"]
        MSG["Actionable Messages"]
    end

    CSV --> LD
    XLSX --> LD
    JSON --> LD
    LD --> TP
    TP --> JL
    LD --> RH
    RH --> MSG
```

Sources: [tools/customization_dataset_preparation/customization_dataset_preparation.py:17-52](), [tools/customization_dataset_preparation/customization_dataset_preparation.py:63-145]()

---

## Additional Utilities

### Transcribe Utilities
Shared helper functions in `nemo/collections/asr/parts/utils/transcribe_utils.py` support various inference scripts:
* **`get_inference_device`**: Automatically selects between CUDA, MPS (Apple Silicon), or CPU [nemo/collections/asr/parts/utils/transcribe_utils.py:73-100]().
* **`get_inference_dtype`**: Determines the precision (float32, bfloat16, float16) based on hardware support [nemo/collections/asr/parts/utils/transcribe_utils.py:111-118]().
* **`setup_model`**: Handles model restoration from `.nemo` files or NGC pretrained names [examples/asr/transcribe_speech.py:38]().
* **`write_transcription`**: Standardizes the output format for ASR predictions in JSON manifests [examples/asr/transcribe_speech.py:40]().

### Evaluation Helpers
* **`PunctuationCapitalization`**: A helper class for cleaning and normalizing text before WER calculation, supporting lowercasing and punctuation removal [examples/asr/speech_to_text_eval.py:157-167]().
* **`DatasetPunctuationErrorRate`**: Specifically calculates the error rate for punctuation marks [nemo/collections/common/metrics/punct_er.py:80]().

Sources: [nemo/collections/asr/parts/utils/transcribe_utils.py:41-131](), [examples/asr/transcribe_speech.py:15-43](), [examples/asr/speech_to_text_eval.py:157-184]()

---

# Page: CI/CD and Release Infrastructure

# CI/CD and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/_build_container.yml](.github/workflows/_build_container.yml)
- [.github/workflows/cicd-main-speech.yml](.github/workflows/cicd-main-speech.yml)
- [.github/workflows/cicd-main-unit-tests.yml](.github/workflows/cicd-main-unit-tests.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [.github/workflows/release-freeze.yml](.github/workflows/release-freeze.yml)
- [nemo/collections/asr/data/huggingface/hf_audio_to_text.py](nemo/collections/asr/data/huggingface/hf_audio_to_text.py)
- [tests/collections/asr/test_asr_hf_datasets.py](tests/collections/asr/test_asr_hf_datasets.py)
- [tests/collections/asr/test_asr_multitask_model_bpe.py](tests/collections/asr/test_asr_multitask_model_bpe.py)
- [tests/core/test_ci_notifications.py](tests/core/test_ci_notifications.py)

</details>



The NeMo Speech repository utilizes a robust GitHub Actions-based CI/CD system designed to ensure code quality, maintain high test coverage across diverse hardware (CPU and GPU), and automate the lifecycle of library releases and documentation. The infrastructure is built around containerized execution to ensure environment reproducibility across local development and remote runners.

### Pipeline Orchestration

The primary entry point for the CI system is `cicd-main.yml`, which coordinates pre-flight checks, linting, and the parallel execution of test suites. It manages concurrency to prevent redundant runs and handles different triggers such as pull requests, scheduled nightlies, and manual dispatches [.github/workflows/cicd-main.yml:14-35](). The pipeline is dynamic, using a `configure` job to determine which components (e.g., "speech") and test tiers to run based on PR labels like `no-fail-fast` or `Run e2e nightly` [.github/workflows/cicd-main.yml:51-141]().

#### System Orchestration Flow
The following diagram illustrates how the CI system orchestrates from a GitHub event to containerized test execution via code entities.

"CI Orchestration Logic"
```mermaid
graph TD
    Trigger["GitHub Event (Push/PR/Schedule)"] --> PreFlight["_cicd_preflight.yml"]
    PreFlight --> Config["configure job"]
    Config --> Lint["code-linting.yml"]
    Config --> Build["_build_container.yml"]
    
    Build --> ASR_Tests["cicd-main-speech.yml"]
    Build --> Unit_Tests["cicd-main-unit-tests.yml"]
    
    ASR_Tests --> Template["test-template/action.yml"]
    Unit_Tests --> Template
    
    Template --> DockerRun["docker run (NVIDIA Runtime)"]
    DockerRun --> PyTest["Execute .sh Test Scripts"]
```
**Sources:** [.github/workflows/cicd-main.yml:14-195](), [.github/workflows/cicd-main-speech.yml:21-53](), [.github/actions/test-template/action.yml:67-152]()

### Test Execution and Containerization

Tests are executed within a unified Docker environment. The `_build_container.yml` workflow handles building and pushing container images to a private registry with multi-stage caching [.github/workflows/_build_container.yml:31-119](). A specialized container, `nemo_container_easymagpie_vllm`, is built specifically for TTS serving tests when changes are detected in `tools/easymagpie_vllm_omni/` [.github/workflows/cicd-main-speech.yml:99-107]().

| Component | Responsibility | Code Entity |
|:---|:---|:---|
| **Build System** | Builds the NeMo container with multi-stage caching | `_build_container.yml` |
| **Test Wrapper** | Composite action for Docker volume mapping and GPU selection | `test-template/action.yml` |
| **Speech Matrix** | Defines L0/L2 test tiers for ASR, TTS, Audio, and SpeechLM2 | `cicd-main-speech.yml` |
| **Unit Tests** | Runs CPU and GPU unit test matrices | `cicd-main-unit-tests.yml` |

For details on the test tiers and Docker integration, see **[CI Pipeline and Test Framework](#10.1)**.

**Sources:** [.github/actions/test-template/action.yml:111-152](), [.github/workflows/cicd-main-speech.yml:140-182](), [.github/workflows/cicd-main-unit-tests.yml:43-134](), [.github/workflows/_build_container.yml:31-119]()

### Release and Documentation Lifecycle

The release infrastructure automates the process of publishing releases, cutting release branches, and freezing versions.

*   **Code Freeze:** The `release-freeze.yml` workflow automates the creation of release branches, triggers branch pinning in tutorials, and manages GitHub App tokens for pull requests [.github/workflows/release-freeze.yml:1-95]().
*   **Release Automation:** Additional workflows coordinate wheel building, testing, and deployment.

#### Release Entity Mapping
The following diagram illustrates the relationship between release orchestration workflows and code/artifact entities.

"Release Entity Mapping"
```mermaid
graph LR
    subgraph "Workflow Space"
        RF["release-freeze.yml"] -- "Cuts Branch" --> RB["release-branch (r**)"]
        RB -- "Triggers" --> CF["Code Freeze Job"]
    end

    subgraph "Code Entity Space"
        CF -- "Updates Notebooks" --> NB["tutorials/**/*.ipynb"]
        CF -- "Creates PR" --> PR["create-pull-request Action"]
        BT["_build_container.yml"] -- "Builds Image" --> IMG["nemo_container"]
    end
```
**Sources:** [.github/workflows/release-freeze.yml:31-95](), [.github/workflows/_build_container.yml:5-25]()

For details on branch management and PyPI publishing, see **[Release, Review Automation and Documentation Workflows](#10.2)**.

***

### Child Pages
*   **[CI Pipeline and Test Framework](#10.1)**: Deep dive into `cicd-main.yml`, the `test-template` composite action, speech test matrix tiers, functional tests, nightly e2e model-support tests, and the container build system.
*   **[Release, Review Automation and Documentation Workflows](#10.2)**: Details on `release.yml`, `release-freeze.yml`, docs deployment, CODEOWNERS, and review automation workflows.

---

# Page: CI Pipeline and Test Framework

# CI Pipeline and Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/_build_container.yml](.github/workflows/_build_container.yml)
- [.github/workflows/cicd-main-speech.yml](.github/workflows/cicd-main-speech.yml)
- [.github/workflows/cicd-main-unit-tests.yml](.github/workflows/cicd-main-unit-tests.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [nemo/collections/asr/data/huggingface/hf_audio_to_text.py](nemo/collections/asr/data/huggingface/hf_audio_to_text.py)
- [tests/collections/asr/test_asr_hf_datasets.py](tests/collections/asr/test_asr_hf_datasets.py)
- [tests/collections/asr/test_asr_multitask_model_bpe.py](tests/collections/asr/test_asr_multitask_model_bpe.py)
- [tests/collections/common/test_nightly_model_support.py](tests/collections/common/test_nightly_model_support.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_ci_notifications.py](tests/core/test_ci_notifications.py)
- [tests/e2e_nightly/L2_Model_Support_nvidia__magpie_tts_multilingual_357m.sh](tests/e2e_nightly/L2_Model_Support_nvidia__magpie_tts_multilingual_357m.sh)
- [tests/e2e_nightly/conftest.py](tests/e2e_nightly/conftest.py)
- [tests/e2e_nightly/magpie_release_checkpoints.py](tests/e2e_nightly/magpie_release_checkpoints.py)
- [tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py](tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py)
- [tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py](tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py)
- [tests/functional_tests/L0_Unit_Tests_CPU_Core.sh](tests/functional_tests/L0_Unit_Tests_CPU_Core.sh)

</details>



## Purpose and Scope
This page covers the NVIDIA NeMo Speech continuous integration (CI) and test framework. It details pipeline orchestration via `[ .github/workflows/cicd-main.yml ]()`, containerized test execution using the `[ .github/actions/test-template/action.yml ]()` composite action, speech test matrix tiers, functional and nightly E2E model-support tests (`[ tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py ]()` and `[ tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py ]()`), conftest fixtures, and the container build system (`[ .github/workflows/_build_container.yml ]()`).

---

## Pipeline Orchestration (`cicd-main.yml`)

The entry point for the CI infrastructure is `[ .github/workflows/cicd-main.yml ]()`, which manages validation across scheduled triggers, pushes to `main` or release branches, and pull requests `[ .github/workflows/cicd-main.yml:15-24]()`.

### Triggers and Concurrency
* **Triggers**: Scheduled nightly runs (`0 0 * * *`), pushes to `main`, `r**` release branches, `weekly-bump*`, and pull request references `[ .github/workflows/cicd-main.yml:17-24]()`.
* **Concurrency**: Automatically cancels in-progress runs on the same branch or PR using `group: ${{ github.workflow }}-${{ github.ref }}-${{ github.event_name }}` and `cancel-in-progress: true` `[ .github/workflows/cicd-main.yml:33-36]()`.

### Orchestration Workflow Stages
1. **`ephemeral-runner-routing`**: Selects runner lanes based on `NEMO_CI_EPHEMERAL_LANE` and legacy prefixes `[ .github/workflows/cicd-main.yml:39-46]()`.
2. **`pre-flight`**: Sets up test data paths and container registries `[ .github/workflows/cicd-main.yml:47-60]()`.
3. **`configure`**: Analyzes pull request labels via `gh pr view` to extract flags such as `Run e2e nightly`, `skip-docs`, `skip-linting`, and `no-fail-fast` `[ .github/workflows/cicd-main.yml:61-135]()`.
4. **`code-linting`**: Validates code quality `[ .github/workflows/cicd-main.yml:136-143]()`.
5. **`cicd-test-container-build`**: Invokes `[ .github/workflows/_build_container.yml ]()` to build the test container image `[ .github/workflows/cicd-main.yml:157-174]()`.

```mermaid
graph TD
    Trigger["Event Trigger (Push/PR/Schedule)"] --> Routing["ephemeral-runner-routing"]
    Routing --> Preflight["pre-flight"]
    Preflight --> Config["configure"]
    Config --> Lint["code-linting"]
    Lint --> Queue["cicd-wait-in-queue"]
    Queue --> Build["cicd-test-container-build (_build_container.yml)"]
    Build --> SpeechTests["Domain Workflows (cicd-main-speech.yml)"]

    subgraph "Code Entities"
        Config
        Build
    end
```
**Sources:** `[ .github/workflows/cicd-main.yml:15-182 ]()`

---

## The `test-template` Composite Action

The `[ .github/actions/test-template/action.yml ]()` composite action provides a standardized container environment for running test suites.

### Key Implementation Steps
* **Docker Cleanup**: Prunes unused Docker system resources older than 24 hours while preserving active PR containers `[ .github/actions/test-template/action.yml:77-81]()`.
* **Workspace Setup**: Generates a unique UUID and checks out the repository into an isolated directory structure `[ .github/actions/test-template/action.yml:91-103]()`.
* **Container Execution**: Starts the container via `docker run`, mounting the host test data path to `/home/TestData` and the workspace to `/workspace` with `--runtime=nvidia --gpus all` for GPU jobs `[ .github/actions/test-template/action.yml:112-156]()`.
* **Retry Mechanism**: Wraps the test execution using `nick-fields/retry` to handle transient infrastructure failures (`max_attempts: 1` for timeouts to avoid redundant retries) `[ .github/actions/test-template/action.yml:187-198]()`.

**Sources:** `[ .github/actions/test-template/action.yml:1-212 ]()`

---

## Speech Test Matrix Tiers

Domain validation is partitioned into distinct tiers:
* **L0 Unit Tests**: Validates individual module and function logic across collections (ASR, TTS, Audio, SpeechLM2) on CPU or GPU. For instance, `[ tests/functional_tests/L0_Unit_Tests_CPU_Core.sh ]()` runs core unit tests with coverage tracking:
  ```bash
  TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 CUDA_VISIBLE_DEVICES="" NEMO_NUMBA_MINVER=0.53 coverage run -a --data-file=/workspace/.coverage --source=/workspace/ -m pytest tests/core tests/core_ptl tests/lightning -m "not pleasefixme" --cpu --with_downloads --relax_numba_compat
  ```
  `[ tests/functional_tests/L0_Unit_Tests_CPU_Core.sh:15-16 ]()`
* **L2 E2E Tests**: Executes end-to-end model workflows, training steps, and inference pipelines on GPU nodes.

**Sources:** `[ tests/functional_tests/L0_Unit_Tests_CPU_Core.sh:1-16 ]()`

---

## Functional Tests and Nightly E2E Model-Support Tests

Model support tests validate specific pretrained checkpoints under offline or online conditions.

### Canary Qwen 2.5B Model Support
`[ tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py ]()` verifies initialization, training step data formatting, and forward inference passes for `nvidia/canary-qwen-2.5b` `[ tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py:16-145]()`:
* `_load_model()`: Loads the `SALM` model from `NEMO_MODEL_SUPPORT_DIR` `[ tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py:34-42]()`.
* `test_model_training_step()`: Constructs a synthetic batch with `audios`, `audio_lens`, `input_ids` (including the required `audio_locator_tag_id`), and `loss_mask`, verifying backward pass gradients `[ tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py:53-115]()`.
* `test_model_inference()`: Executes text-only forward passes on the LLM backbone `[ tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py:117-145]()`.

### Magpie TTS Model Support and Version Restoring
`[ tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py ]()` tests `MagpieTTSModel` `[ tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py:41-45]()`:
* `test_model_release_restore()`: Iterates through revisions (`v2512`, `v2602`, `v2607`) via `[ tests/e2e_nightly/magpie_release_checkpoints.py ]()` to ensure backward compatibility and correct tokenizer configuration restoration across releases `[ tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py:48-84]()`.
* `test_model_training_step()`: Calls `process_batch()` to verify loss computation `[ tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py:95-152]()`.
* `test_model_inference()`: Synthesizes audio using `do_tts()` `[ tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py:154-168]()`.

The wrapper `[ tests/e2e_nightly/L2_Model_Support_nvidia__magpie_tts_multilingual_357m.sh ]()` prefetches release checkpoints online before executing pytest offline `[ tests/e2e_nightly/L2_Model_Support_nvidia__magpie_tts_multilingual_357m.sh:15-26]()`. CPU regressions for these checks are validated in `[ tests/collections/common/test_nightly_model_support.py ]()` `[ tests/collections/common/test_nightly_model_support.py:16-139]()`.

```mermaid
graph TD
    CanaryScript["test_model_support_nvidia__canary_qwen_2_5b.py"] --> CanaryLoad["_load_model (SALM)"]
    CanaryLoad --> CanaryTrain["test_model_training_step"]
    CanaryLoad --> CanaryInf["test_model_inference"]

    MagpieScript["test_model_support_nvidia__magpie_tts_multilingual_357m.py"] --> Prefetch["magpie_release_checkpoints.py"]
    Prefetch --> MagpieRestore["test_model_release_restore"]
    MagpieRestore --> MagpieTrain["process_batch (MagpieTTSModel)"]
    MagpieRestore --> MagpieInf["do_tts"]

    subgraph "Code Entity Space"
        CanaryLoad
        CanaryTrain
        MagpieRestore
        MagpieTrain
    end
```
**Sources:** `[ tests/e2e_nightly/test_model_support_nvidia__canary_qwen_2_5b.py:16-145 ]()`, `[ tests/e2e_nightly/test_model_support_nvidia__magpie_tts_multilingual_357m.py:16-168 ]()`, `[ tests/e2e_nightly/magpie_release_checkpoints.py:16-38 ]()`, `[ tests/e2e_nightly/L2_Model_Support_nvidia__magpie_tts_multilingual_357m.sh:15-26 ]()`, `[ tests/collections/common/test_nightly_model_support.py:16-139 ]()`

---

## CI Conftest Fixtures and Notifications

Notification workflows are validated by unit tests such as `[ tests/core/test_ci_notifications.py ]()`. This test ensures that `notify-nightly-failure` correctly targets `ubuntu-latest`, integrates with Slack webhooks via `NVIDIA-NeMo/FW-CI-templates/.github/actions/notify-ci-failure`, and restricts execution to scheduled nightly runs on the default branch `[ tests/core/test_ci_notifications.py:14-41]()`.

**Sources:** `[ tests/core/test_ci_notifications.py:1-41 ]()`

---

## Container Build System (`_build_container.yml`)

The container build pipeline defined in `[ .github/workflows/_build_container.yml ]()` manages multi-stage image creation and caching:
* **Pre-flight & Cache Discovery**: Queries GitHub GraphQL API for recently merged pull requests to construct registry build-cache references (`cache-from`) `[ .github/workflows/_build_container.yml:32-63]()`.
* **Docker Buildx**: Sets up Docker Buildx and builds images using `[ docker/Dockerfile ]()` with build arguments (`IMAGE_LABEL`, `NEMO_TAG`, `NEMO_REPO`, `PR_NUMBER`) `[ .github/workflows/_build_container.yml:98-116]()`.
* **Tagging**: Tags images with both the GitHub run ID and commit SHA (`${{ inputs.registry }}/nemo-speech:${{ inputs.image-name }}-${{ github.run_id }}`) `[ .github/workflows/_build_container.yml:117-120]()`.

**Sources:** `[ .github/workflows/_build_container.yml:1-120 ]()`

---

# Page: Release, Review Automation and Documentation Workflows

# Release, Review Automation and Documentation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/nemo-speech-pr-review/SKILL.md](.claude/skills/nemo-speech-pr-review/SKILL.md)
- [.claude/skills/verify/SKILL.md](.claude/skills/verify/SKILL.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/autobot/review-config.yml](.github/autobot/review-config.yml)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [.github/workflows/release-freeze.yml](.github/workflows/release-freeze.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/utils/test_review_redirect.py](tests/utils/test_review_redirect.py)

</details>



## Purpose and Scope

This section covers the automated infrastructure for publishing NeMo Speech releases, managing version freezes for release branches, deploying Sphinx documentation, configuring repository ownership (`CODEOWNERS`) and autobot review settings, handling the migration redirect workflow for review commands (`claude-review.yml`), and enforcing the formal PR review rubric skills (`nemo-speech-pr-review`). These workflows are orchestrated via GitHub Actions and leverage standardized CI/CD templates.

---

## PyPI and Library Release Workflow

The primary entry point for library releases is `release.yml`. This workflow handles building wheels, validating package integrity, and publishing to PyPI. It supports both manual triggers (`workflow_dispatch`) for official releases and automatic validation on pushes to release branches.

### Release Process Flow
The workflow utilizes `_release_library.yml` from the NeMo CI templates to perform the following steps:
1.  **Pre-flight Checks**: Skips execution if the changes are documentation-only or related to deployment scripts `[.github/workflows/release.yml:73-82]()`.
2.  **Validation**: In non-dispatch modes (e.g., push to `main` or `r**`), it runs in `validate-only` mode to ensure the package can be built without publishing `[.github/workflows/release.yml:89-89]()`.
3.  **Versioning**: Supports version bumping on a specified branch and restricts production releases to version tags only when not on the `main` branch `[.github/workflows/release.yml:93-104]()`.
4.  **Artifact Generation**: Builds the `nemo` python package and generates a changelog if requested `[.github/workflows/release.yml:86-96]()`.

### Version Metadata
Version information is centrally managed in `nemo/package_info.py`. It defines the `MAJOR`, `MINOR`, and `PATCH` constants `[nemo/package_info.py:22-24]()`. If the package is installed from a source tree rather than a wheel, `_source_tree_version()` appends the short Git SHA to the version string `[nemo/package_info.py:34-48]()`.

### Workflow Configuration
| Input Parameter | Description | Default |
| :--- | :--- | :--- |
| `release-ref` | The Git SHA or branch name to release | `github.sha` |
| `dry-run` | Compute release artifacts but do not publish to PyPI/GitHub | `true` |
| `publish-docs` | Whether to trigger the documentation deployment | `true` |
| `version-bump-branch` | Target branch for version increment commits | `github.ref_name` |

Sources: `[.github/workflows/release.yml:14-107]()`, `[nemo/package_info.py:22-64]()`

---

## Release Freeze and Branching

The `release-freeze.yml` workflow automates the transition from active development to a stabilized release branch.

### Code Freeze Process
1.  **Branch Cutting**: Uses `_code_freeze.yml` to cut a new release branch (e.g., `r2.0.0`) from a specified commit and release type (`major` or `minor`) `[.github/workflows/release-freeze.yml:6-45]()`.
2.  **Notebook Pinning (`freeze-tags`)**: Once the branch is cut, the `freeze-tags` job checks out the repository, searches all `.ipynb` files in the `tutorials` directory, and updates the `BRANCH` variable from `'main'` to the new release branch name using `sed` `[.github/workflows/release-freeze.yml:46-74]()`.
3.  **Pull Request**: The changes are pushed via `peter-evans/create-pull-request` to open a PR against the release branch with sign-off enabled `[.github/workflows/release-freeze.yml:80-95]()`.

Sources: `[.github/workflows/release-freeze.yml:1-95]()`

---

## Documentation Deployment

Documentation for NeMo Speech is built using Sphinx and hosted via Akamai/S3. The system distinguishes between "Latest" (main branch) and versioned documentation.

### Release Docs Workflow (`release-docs.yml`)
This workflow is responsible for the production deployment of HTML documentation. It uses the `_build_docs.yml` template to compile the source in `docs/source` `[.github/workflows/release-docs.yml:80-87]()`.

Key features include:
*   **Version Picker**: Updates the UI dropdown to include new versions `[.github/workflows/release-docs.yml:33-37]()`.
*   **Targeting**: Publishes to the `nemo/speech` path on the target S3 bucket `[.github/workflows/release-docs.yml:123-123]()`.
*   **Extras Filtering**: Documentation is built without heavy compiled dependencies like `cu12` or `compiled-a100` to speed up the build process `[.github/workflows/release-docs.yml:86-86]()`.

### Sphinx Configuration
The `docs/source/conf.py` file manages the build environment. It includes a robust `autodoc_mock_imports` list to prevent build failures when domain-specific libraries (like `apex`, `megatron.core`, or `transformer_engine`) are missing from the documentation runner `[docs/source/conf.py:36-67]()`. It also dynamically adds requirements from the `requirements/` directory to the mock list `[docs/source/conf.py:71-93]()`.

Sources: `[.github/workflows/release-docs.yml:14-123]()`, `[docs/source/conf.py:1-177]()`

---

## CODEOWNERS and Autobot Review Configuration

Repository code ownership and automated review permissions are governed by explicit configuration files under `.github/`.

### Code Ownership (`.github/CODEOWNERS`)
Critical infrastructure, workflow, dependency, and packaging paths are protected by team/maintainer ownership. The file assigns ownership of `.github/`, `docker/`, `requirements/`, `pyproject.toml`, `setup.py`, and `uv.lock` to release and infrastructure maintainers (`@ko3n1g`, `@chtruong814`, `@kajalj22`, `@balasaajay`) `[.github/CODEOWNERS:2-7]()`.

### Autobot Review Config (`.github/autobot/review-config.yml`)
Automated review and approval capabilities are controlled by `review-config.yml`, which enables approvals and defines eligible teams (`automation` and `speech_maintainers`) allowed to request approving reviews `[.github/autobot/review-config.yml:1-6]()`.

Sources: `[.github/CODEOWNERS:1-8]`, `[.github/autobot/review-config.yml:1-6]()`

---

## Review Command Migration and Redirect Workflow

Review commands have transitioned to the formal `/review` workflow. Legacy commands such as `/claude review` and `/claude strict-review` are intercepted and redirected via `.github/workflows/claude-review.yml` and validated by unit tests in `tests/utils/test_review_redirect.py`.

### Implementation of `claude-review.yml`
The workflow triggers on `issue_comment` creations on pull requests when the author is a non-bot with write/admin association (`OWNER`, `MEMBER`, `COLLABORATOR`) and the comment body matches legacy commands `[.github/workflows/claude-review.yml:3-18]`. 

```yaml
jobs:
  redirect-to-review:
    name: Redirect to /review
    if: |
      github.event_name == 'issue_comment' &&
      github.event.issue.pull_request &&
      github.event.comment.user.type != 'Bot' &&
      contains(fromJSON('["OWNER", "MEMBER", "COLLABORATOR"]'), github.event.comment.author_association) &&
      (github.event.comment.body == '/claude review' ||
       github.event.comment.body == '/claude strict-review')
```

The job runs with least-privilege permissions (`pull-requests: write`), executing `gh pr comment` to post a notice instructing the user to use `/review` or `/review mode=strict` instead `[.github/workflows/claude-review.yml:20-39]()`.

### Verification Tests (`test_review_redirect.py`)
`tests/utils/test_review_redirect.py` verifies that:
*   The workflow condition checks the exact event structure, user association, and body strings `[tests/utils/test_review_redirect.py:26-38]()`.
*   Permissions are restricted solely to `pull-requests: write` with no external actions or secrets `[tests/utils/test_review_redirect.py:39-42]()`.
*   Notice arguments are passed safely as literal arguments to prevent shell injection vulnerabilities `[tests/utils/test_review_redirect.py:75-107]()`.

Sources: `[.github/workflows/claude-review.yml:1-39]()`, `[tests/utils/test_review_redirect.py:1-107]()`

---

## PR Review Rubric Skills (`nemo-speech-pr-review`)

The authoritative review rubric and principles for pull requests are defined in `.claude/skills/nemo-speech-pr-review/SKILL.md`. It is marked as non-user-invocable and disables automatic model invocation (`disable-model-invocation: true`, `user_invocable: false`) to ensure it acts as a structured specification [.claude/skills/nemo-speech-pr-review/SKILL.md:1-7].

### Review Modes
*   **`light` (default)**: Evaluates all principles against every file. Probes edge cases (empty/`None` inputs, zero-length audio, batch of 1, low precision, CPU vs GPU, rank with no data, mid-epoch resume, huge lazy manifests), demands justification for abstractions/deficiencies, and treats unsupported claims as findings `[.claude/skills/nemo-speech-pr-review/SKILL.md:46-52]()`.
*   **`strict`**: Enforces everything in `light` plus elevating all should-fix findings to blocking, reporting unconfirmed risks, and including optional nitpicks `[.claude/skills/nemo-speech-pr-review/SKILL.md:53-57]()`.

### Core Principles
*   **Compatibility**: Released checkpoints (`canary-1b`) must load and behave identically. Breaking changes require new classes/options. Removals happen in separate PRs `[.claude/skills/nemo-speech-pr-review/SKILL.md:60-65]()`.
*   **Design**: Generic code must not name specific models. Reuse existing code; do not duplicate implementations. Core model methods take tensors; audio I/O belongs in dataloaders or `transcribe()` `[.claude/skills/nemo-speech-pr-review/SKILL.md:66-76]()`.
*   **Data**: Never lose data silently; raise instead of dropping or swallowing. Audio modifications must update sample rates, durations, and supervisions. Keep cuts immutable and datasets lazy `[.claude/skills/nemo-speech-pr-review/SKILL.md:77-85]()`.
*   **Tests**: Bug fixes require a failing regression test. CUDA tests must be marked with `@pytest.mark.gpu` `[.claude/skills/nemo-speech-pr-review/SKILL.md:93-100]()`.

Sources: `[.claude/skills/nemo-speech-pr-review/SKILL.md:1-127]()`

---

## Release System Architecture

### Workflow Entity Mapping
The following diagram associates natural language release and review administration tasks with the specific GitHub Action YAML files, configuration files, and skill definitions that implement them.

**Workflow Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Release["Publish to PyPI"]
        Freeze["Branch Code Freeze"]
        Docs["Update Website Docs"]
        Redirect["Review Command Redirect"]
        Rubric["PR Review Rubric"]
    end

    subgraph "Code Entity Space"
        W1[".github/workflows/release.yml"]
        W2[".github/workflows/release-freeze.yml"]
        W3[".github/workflows/release-docs.yml"]
        W4[".github/workflows/claude-review.yml"]
        W5[".claude/skills/nemo-speech-pr-review/SKILL.md"]
    end

    Release --> W1
    Freeze --> W2
    Docs --> W3
    Redirect --> W4
    Rubric --> W5
```

Sources: `[.github/workflows/release.yml:1-107]()`, `[.github/workflows/release-freeze.yml:1-95]()`, `[.github/workflows/release-docs.yml:1-123]()`, `[.github/workflows/claude-review.yml:1-39]()`, `[.claude/skills/nemo-speech-pr-review/SKILL.md:1-7]()`

### Release and Freeze Data Flow
This diagram illustrates the progression from a manual release freeze trigger to branch tagging and notebook updating.

**Data Flow: Release Freeze & Tagging**
```mermaid
sequenceDiagram
    participant Admin as "Maintainer"
    participant Freeze as "_code_freeze.yml"
    participant Workflow as "release-freeze.yml"
    participant Bot as "GitHub App Token"
    participant PR as "Pull Request Creator"

    Admin->>Workflow: workflow_dispatch (type_of_release, freeze-commit)
    Workflow->>Freeze: Invoke _code_freeze.yml template
    Freeze-->>Workflow: Output release branch (e.g. r2.0.0)
    Workflow->>Bot: Generate GitHub App Token
    Workflow->>Workflow: Checkout release branch & pin tutorials/*.ipynb
    Workflow->>PR: peter-evans/create-pull-request (Freeze tags PR)
```

Sources: `[.github/workflows/release-freeze.yml:4-95]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/asr/asr_checkpoints.rst](docs/source/asr/asr_checkpoints.rst)
- [docs/source/asr/featured_models.rst](docs/source/asr/featured_models.rst)
- [docs/source/asr/intro.rst](docs/source/asr/intro.rst)
- [docs/source/core/core.rst](docs/source/core/core.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/speechlm2/intro.rst](docs/source/speechlm2/intro.rst)
- [docs/source/speechlm2/nemotron_transcribe.rst](docs/source/speechlm2/nemotron_transcribe.rst)
- [docs/source/speechlm2/vllm_serving.rst](docs/source/speechlm2/vllm_serving.rst)
- [docs/source/starthere/choosing_a_model.rst](docs/source/starthere/choosing_a_model.rst)
- [docs/source/starthere/ten_minutes.rst](docs/source/starthere/ten_minutes.rst)
- [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml](examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml)
- [examples/tts/easy_magpietts.py](examples/tts/easy_magpietts.py)
- [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py)
- [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py](nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py)
- [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py](nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py)
- [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py](nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py)
- [nemo/collections/tts/g2p/models/ctc.py](nemo/collections/tts/g2p/models/ctc.py)
- [nemo/collections/tts/models/easy_magpietts.py](nemo/collections/tts/models/easy_magpietts.py)
- [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py](nemo/collections/tts/models/easy_magpietts_cfg_distillation.py)
- [nemo/collections/tts/models/easy_magpietts_inference.py](nemo/collections/tts/models/easy_magpietts_inference.py)
- [nemo/collections/tts/models/easy_magpietts_preference_optimization.py](nemo/collections/tts/models/easy_magpietts_preference_optimization.py)
- [nemo/collections/tts/modules/utmosv2.py](nemo/collections/tts/modules/utmosv2.py)
- [nemo/collections/tts/parts/utils/reward_asr.py](nemo/collections/tts/parts/utils/reward_asr.py)
- [nemo/core/classes/modelPT.py](nemo/core/classes/modelPT.py)
- [nemo/core/connectors/save_restore_connector.py](nemo/core/connectors/save_restore_connector.py)
- [scripts/tts/reward_asr_worker.py](scripts/tts/reward_asr_worker.py)
- [tests/collections/asr/inference/test_cache_aware_rnnt_state.py](tests/collections/asr/inference/test_cache_aware_rnnt_state.py)
- [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py](tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py)
- [tests/collections/asr/test_asr_rnnt_encdec_model.py](tests/collections/asr/test_asr_rnnt_encdec_model.py)
- [tests/collections/tts/data/test_magpietts_dataset_lhotse.py](tests/collections/tts/data/test_magpietts_dataset_lhotse.py)
- [tests/core/test_artifact_paths.py](tests/core/test_artifact_paths.py)
- [tests/core/test_g2p_artifact_compatibility.py](tests/core/test_g2p_artifact_compatibility.py)
- [tests/core/test_restored_artifacts.py](tests/core/test_restored_artifacts.py)
- [tests/core/test_save_restore.py](tests/core/test_save_restore.py)
- [tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh](tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh)

</details>



This page provides definitions and technical implementation details for codebase-specific terms, abbreviations, and domain concepts within the NVIDIA NeMo Speech repository. It serves as a reference for onboarding engineers to understand how abstract concepts map to specific classes, data structures, and runtime workflows.

## Core Framework Concepts

### ModelPT
The fundamental base class for all NeMo models. It inherits from `lightning.pytorch.LightningModule` and provides a unified interface for model lifecycle management, including configuration handling via Hydra/OmegaConf, artifact registration, and save/restore functionality [nemo/core/classes/modelPT.py:60-140]().

*   **Implementation**: `ModelPT` wraps the PyTorch Lightning training logic and adds NeMo-specific methods for handling `.nemo` archives [nemo/core/classes/modelPT.py:60-140]().
*   **Key Functionality**: It manages `setup_training_data`, `setup_validation_data`, and `setup_test_data` which are automatically called during initialization unless deferred [nemo/core/classes/modelPT.py:165-172]().

### SaveRestoreConnector
The internal component responsible for serializing and deserializing NeMo models into `.nemo` archives (tarballs containing `model_config.yaml`, `model_weights.ckpt`, and supplementary artifacts) [nemo/core/connectors/save_restore_connector.py:44-82]().

*   **Implementation**: Defined in `nemo.core.connectors.save_restore_connector.SaveRestoreConnector` [nemo/core/connectors/save_restore_connector.py:44-51]().
*   **Key Functions**: `save_to` packs model states and configurations [nemo/core/connectors/save_restore_connector.py:64-108](); `load_config_and_state_dict` restores them [nemo/core/connectors/save_restore_connector.py:109-141]().

Sources: [nemo/core/classes/modelPT.py:60-172](), [nemo/core/connectors/save_restore_connector.py:44-141]()

---

## ASR Domain Terms

### CTC (Connectionist Temporal Classification)
A loss function and decoding strategy used for sequence mapping where the alignment between input and output is unknown.

*   **Code Entity**: `EncDecCTCModel` and `EncDecCTCModelBPE`.
*   **Decoding**: Managed by `CTCDecoding` or subword-aware decoders.

### CacheAwareRNNTPipeline
An inference pipeline designed for streaming RNN-T models that maintains acoustic and feature caches across chunked inputs.

*   **Implementation**: `CacheAwareRNNTPipeline` in `nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py` [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-95]().
*   **Key Attributes**: Coordinates wrapper objects like `CacheAwareRNNTInferenceWrapper`, greedy/beam decoders, and endpointing modules [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:67-94]().

Sources: [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-95]()

---

## TTS Domain Terms

### EasyMagpieTTSModel
An advanced decoder-only text-to-speech model supporting multi-mode training, phoneme prediction, and parallel audio codebooks [nemo/collections/tts/models/easy_magpietts.py:109-137]().

*   **Implementation**: Subclasses `EasyMagpieTTSInferenceModel` in `nemo/collections/tts/models/easy_magpietts.py` [nemo/collections/tts/models/easy_magpietts.py:109-116]().
*   **Key Parameters**: Manages phoneme corruption probabilities, loss weights, and feature masking [nemo/collections/tts/models/easy_magpietts.py:121-137]().

### EasyMagpieTTSModelOnlinePO
An online preference optimization model implementing GRPO (Group Relative Policy Optimization) and DR-GRPO for TTS trajectory alignment [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-132]().

*   **Implementation**: `EasyMagpieTTSModelOnlinePO` in `nemo/collections/tts/models/easy_magpietts_preference_optimization.py` [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-123]().
*   **Role**: Samples multiple generations per prompt, computes rewards via ASR/UTMOSv2 routers, calculates group-normalized advantages, and optimizes policy outputs [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:116-122]().

Sources: [nemo/collections/tts/models/easy_magpietts.py:109-137](), [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-132]()

---

## System Architecture Diagrams

### Diagram 1: Natural Language Space to Code Entity Space — Training Initialization
This diagram maps abstract training requirements to concrete NeMo classes and functions during model instantiation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Training YAML Config"]
        NL2["Audio Dataset Manifest"]
        NL3["PyTorch Lightning Trainer"]
    end

    subgraph "CodeEntitySpace"
        NL1 -->|"Loaded as"| CE1["OmegaConf DictConfig"]
        CE1 -->|"Passed to"| CE2["ModelPT.__init__"]
        NL3 -->|"Managed by"| CE2
        CE2 -->|"Invokes"| CE3["setup_training_data"]
        CE3 -->|"Instantiates"| CE4["DataLoader"]
        CE4 -->|"Wraps Cuts"| CE5["MagpieTTSLhotseMultiturnDataset"]
    end
```
Sources: [nemo/core/classes/modelPT.py:65-142](), [nemo/core/classes/modelPT.py:165-172](), [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82-140]()

### Diagram 2: Natural Language Space to Code Entity Space — Preference Optimization Pipeline
This diagram connects high-level reinforcement learning objectives for TTS to the online preference optimization codebase modules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RN1["Prompt Input"]
        RN2["Generated Audio Rollouts"]
        RN3["Reward Scoring (CER / UTMOSv2)"]
    end

    subgraph "CodeEntitySpace"
        RN1 -->|"Processed by"| RC1["EasyMagpieTTSModelOnlinePO"]
        RC1 -->|"Generates via"| RC2["_reference_model"]
        RN2 -->|"Evaluated via"| RC3["RewardASRRouter"]
        RN3 -->|"Computes Advantages"| RC4["training_step"]
    end
```
Sources: [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-157]()

---

## Key Terms Table

| Term | Definition | Relevant Code Pointers |
| :--- | :--- | :--- |
| **Manifest** | A JSONL file where each line represents a sample with audio paths, text, and metadata. | [nemo/collections/asr/inference/streaming/framing/request.py:1-40]() |
| **SaveRestoreConnector** | Utility class for packing and extracting `.nemo` model tarballs. | [nemo/core/connectors/save_restore_connector.py:44-82]() |
| **ModelPT** | Base PyTorch Lightning model class integrating Hydra configuration and NeMo hooks. | [nemo/core/classes/modelPT.py:60-140]() |
| **EasyMagpieTTSModel** | Decoder-only TTS model supporting multi-mode training and fast streaming inference. | [nemo/collections/tts/models/easy_magpietts.py:109-137]() |
| **CacheAwareRNNTPipeline** | Streaming inference pipeline handling feature caching and chunked RNN-T evaluation. | [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-95]() |

Sources: [nemo/core/classes/modelPT.py:60-140](), [nemo/core/connectors/save_restore_connector.py:44-82](), [nemo/collections/tts/models/easy_magpietts.py:109-137](), [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64-95]()