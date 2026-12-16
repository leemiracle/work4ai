# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PERFORMANCE.md](PERFORMANCE.md)
- [README.md](README.md)
- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/dataio/__init__.py](speechbrain/dataio/__init__.py)
- [speechbrain/decoders/__init__.py](speechbrain/decoders/__init__.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/lm/__init__.py](speechbrain/lm/__init__.py)
- [speechbrain/lobes/__init__.py](speechbrain/lobes/__init__.py)
- [speechbrain/nnet/__init__.py](speechbrain/nnet/__init__.py)
- [speechbrain/nnet/complex_networks/__init__.py](speechbrain/nnet/complex_networks/__init__.py)
- [speechbrain/nnet/quaternion_networks/__init__.py](speechbrain/nnet/quaternion_networks/__init__.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/nnet/transducer/__init__.py](speechbrain/nnet/transducer/__init__.py)
- [speechbrain/tokenizers/__init__.py](speechbrain/tokenizers/__init__.py)
- [speechbrain/utils/__init__.py](speechbrain/utils/__init__.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)

</details>



This document provides a high-level introduction to SpeechBrain, an open-source conversational AI toolkit [README.md:14-16](). It covers the core vision, supported tasks, high-level architecture, and links to detailed child pages for installation, getting started, and documentation.

For detailed installation instructions, dependencies, and running initial project templates, see [Getting Started and Installation](#1.1). For details on the documentation structure, Sphinx configuration, and tutorial notebooks, see [Documentation and Tutorials](#1.2).

Sources: [README.md:14-30]()

---

## What is SpeechBrain

SpeechBrain is an open-source PyTorch-based toolkit designed to accelerate Conversational AI development [README.md:14-16](). It provides a unified framework for speech and text processing tasks including speech recognition, speaker recognition, speech enhancement, speech separation, language modeling, spoken language understanding, text-to-speech, and dialogue systems [README.md:21-28]().

The framework's core philosophy is that deep learning enables a holistic toolkit where diverse audio, speech, and text modalities can be jointly supported through well-designed neural networks and large datasets [README.md:21-28](). All tasks leverage a consistent training workflow orchestrated by the `speechbrain.core.Brain` class [speechbrain/core.py:148-158]().

Sources: [README.md:14-30](), [speechbrain/core.py:148-158]()

---

## Installation and Getting Started (Parent Summary)

SpeechBrain can be installed via PyPI for standard usage or from the GitHub repository for active development and experimentation [README.md:79-114](). 

For full details on dependency management, virtual environments, running a first recipe, verification tests, and using project templates, see [Getting Started and Installation](#1.1).

Sources: [README.md:79-123]()

---

## Documentation and Tutorials (Parent Summary)

SpeechBrain maintains a comprehensive set of tutorials and API documentation [README.md:60-64]() to support education and research [README.md:67-73](). The documentation infrastructure is built using Sphinx and hosted via ReadTheDocs [README.md:8]().

For a detailed map of the `docs/` folder, Sphinx configuration, API documentation generation, and available tutorial notebooks covering basics, neural networks, preprocessing, and advanced tasks, see [Documentation and Tutorials](#1.2).

Sources: [README.md:60-64](), [README.md:8]()

---

## Architecture Overview

SpeechBrain is organized into modular architectural layers separating task-specific recipes from the core training infrastructure and reusable neural network components.

```mermaid
graph TB
    subgraph RecipeLayer["Recipe Layer"]
        TrainScript["train.py<br/>speechbrain.core.Brain"]
        YAML["hparams/*.yaml<br/>hyperpyyaml configuration"]
    end
    
    subgraph CoreFramework["Core Framework"]
        Brain["speechbrain.core.Brain<br/>fit() / evaluate()"]
        Checkpointer["speechbrain.utils.checkpoints.Checkpointer<br/>save_and_keep_only()"]
        Pretrainer["speechbrain.utils.parameter_transfer.Pretrainer<br/>collect_files()"]
    end
    
    subgraph DataPipeline["Data Pipeline"]
        Dataset["speechbrain.dataio.dataset.DynamicItemDataset<br/>DynamicItemDataset"]
        BatchSampler["speechbrain.dataio.sampler.DynamicBatchSampler<br/>DynamicBatchSampler"]
    end
    
    subgraph NeuralNetworks["Neural Networks & Lobes"]
        Nnet["speechbrain.nnet<br/>CNN, RNN, Linear"]
        Lobes["speechbrain.lobes<br/>TransformerASR, Conformer"]
    end
    
    TrainScript --> Brain
    YAML --> TrainScript
    Brain --> Checkpointer
    Brain --> Pretrainer
    Brain --> Dataset
    Dataset --> BatchSampler
    BatchSampler --> Nnet
    Nnet --> Lobes
```
*Figure: High-level architectural layers connecting user-defined recipes to core training frameworks, data pipelines, and neural network modules.*

Sources: [speechbrain/core.py:148-184](), [speechbrain/utils/checkpoints.py:1-51](), [speechbrain/utils/parameter_transfer.py:33-68]()

---

## Recipe-Based Architecture and Model Hub

Every task in SpeechBrain is implemented as a reproducible recipe organized under `recipes/` [README.md:32-34](). Recipes combine a Python training script (`train.py`) with a declarative hyperparameter configuration file (`hparams/*.yaml`) parsed via `hyperpyyaml` [README.md:39-42]().

In addition, over 100 pretrained models are hosted on the HuggingFace Hub under the `speechbrain/*` namespace, allowing seamless zero-shot inference and fine-tuning with minimal code [README.md:48-58]().

Sources: [README.md:32-58]()

---

## Supported Tasks

SpeechBrain supports over 20 speech and text processing tasks across multiple domains:
- **Speech Recognition (ASR)**: CTC, Seq2Seq, Transducer, and Transformer-based models [README.md:32-36]()
- **Speaker Recognition & Diarization**: ECAPA-TDNN, X-vectors, and clustering backends [PERFORMANCE.md:54-78]()
- **Speech Separation & Enhancement**: SepFormer, ConvTasNet, and MetricGAN+ [PERFORMANCE.md:20-37]()
- **Spoken Language Understanding & Translation**: SLURP and sequence-to-sequence translation models [README.md:14-28]()
- **Text Processing & Language Modeling**: SentencePiece tokenization, RNNLM, and TransformerLM [README.md:35-36]()

Sources: [README.md:14-36](), [PERFORMANCE.md:20-78]()

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/newtag.yml](.github/workflows/newtag.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/verify-docs-gen.yml](.github/workflows/verify-docs-gen.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yamllint.yaml](.yamllint.yaml)
- [docs/codereview.md](docs/codereview.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/devtools.md](docs/devtools.md)
- [docs/guidance.md](docs/guidance.md)
- [docs/installation.md](docs/installation.md)
- [docs/newversion.md](docs/newversion.md)
- [lint-requirements.txt](lint-requirements.txt)
- [recipes/AISHELL-1/Tokenizer/README.md](recipes/AISHELL-1/Tokenizer/README.md)
- [requirements.txt](requirements.txt)
- [speechbrain/augment/codec.py](speechbrain/augment/codec.py)
- [speechbrain/utils/hpopt.py](speechbrain/utils/hpopt.py)
- [templates/enhancement/README.md](templates/enhancement/README.md)
- [templates/hyperparameter_optimization_speaker_id/README.md](templates/hyperparameter_optimization_speaker_id/README.md)
- [templates/hyperparameter_optimization_speaker_id/train.py](templates/hyperparameter_optimization_speaker_id/train.py)
- [templates/speech_recognition/README.md](templates/speech_recognition/README.md)
- [tests/utils/README.md](tests/utils/README.md)
- [tests/utils/overrides.yaml](tests/utils/overrides.yaml)
- [tests/utils/refactoring_checks.py](tests/utils/refactoring_checks.py)

</details>



## Purpose and Scope
This document covers the complete setup, dependency management, execution of foundational templates, configuration options, and validation procedures for SpeechBrain. It serves as the definitive guide for setting up a development or execution environment for the SpeechBrain Conversational AI toolkit, bridging high-level architectural concepts with concrete code and configuration entry points.

---

## 1. Installation Methods and Dependencies

SpeechBrain supports installation via Python Package Index (PyPI) for standard usage, or via local editable installation for custom experimentation, recipe modifications, and source-level development [docs/installation.md:4](). Core dependencies are defined centrally to ensure compatibility across Linux and macOS environments [requirements.txt:1-16]().

### Core Dependencies
The toolkit relies on a minimal set of foundational packages, centered around PyTorch and audio processing libraries:

| Dependency | Minimum Version | Role in Codebase |
| :--- | :--- | :--- |
| `torch` | `2.1.0` | Underlying tensor computations, autograd, and distributed training primitives [requirements.txt:13]() |
| `torchaudio` | `2.1.0` | Audio loading, transformations, and signal processing primitives [requirements.txt:14]() |
| `hyperpyyaml` | `0.0.1` | YAML-based hyperparameter configuration parser supporting Python objects [requirements.txt:3]() |
| `huggingface_hub` | `0.8.0` | Fetching and caching pretrained models and checkpoints [requirements.txt:2]() |
| `sentencepiece` | `0.1.91` | Subword tokenization (BPE/Unigram) [requirements.txt:11]() |

### Installation Modes

```mermaid
graph TD
    User["User Environment"] -->|PyPI Install| PyPI["pip install speechbrain"]
    User -->|Local Install| Git["git clone speechbrain/speechbrain"]
    Git --> Req["pip install -r requirements.txt"]
    Req --> Editable["pip install --editable ."]
    PyPI --> ImportSB["import speechbrain as sb"]
    Editable --> ImportSB
    
    subgraph "Core Package"
        ImportSB --> SBModule["speechbrain package"]
    end
    
    subgraph "Dependency Specifications"
        Req --> Torch["torch>=2.1.0"]
        Req --> Torchaudio["torchaudio>=2.1.0"]
        Req --> HP["hyperpyyaml>=0.0.1"]
    end
<span class="katex">```

Sources: [docs/installation.md:11-45](), [requirements.txt:1-16]()

---

## 2. Environment Setup (Conda and venv)

Isolating Python environments prevents dependency conflicts with system packages or other machine learning frameworks [docs/installation.md:77-82]().

### Anaconda Environment Setup
Create and activate an isolated Conda environment targeting a compatible Python version [docs/installation.md:87-97]():
```bash
conda create --name speechbrain python=3.11
conda activate speechbrain
```

### Python `venv` Setup
Alternatively, use Python's built-in virtual environment manager [docs/installation.md:103-115]():
```bash
python3 -m venv /path/to/new/virtual/speechbrain
source /path/to/new/virtual/speechbrain/bin/activate
```

Sources: [docs/installation.md:77-118]()

---

## 3. Running Your First Recipe and Project Templates

SpeechBrain provides standalone project templates in the `templates/` directory to help users understand how to construct end-to-end pipelines (e.g., Tokenizer training, Language Modeling, and Acoustic Modeling) [templates/speech_recognition/README.md:1-34]().

### Speech Recognition Template Workflow

```mermaid
graph TD
    Start["Mini-LibriSpeech Template"] --> Step1["1. Tokenizer Training\ncd Tokenizer\npython train.py tokenizer.yaml"]
    Step1 --> Step2["2. Language Model Training\ncd ../LM\npython train.py RNNLM.yaml"]
    Step2 --> Step3["3. Speech Recognizer Training\ncd ../ASR\npython train.py train.yaml"]
    
    subgraph "Code Components"
        Step1 --> SentencePiece["speechbrain.dataio.tokenizer"]
        Step2 --> RNNLM["speechbrain.lobes.models.RNNLM"]
        Step3 --> CRDNN["speechbrain.lobes.models.CRDNN"]
    end
<span class="katex">```

Executing the pipeline follows three sequential stages:
1. **Tokenizer Training**: Trains a SentencePiece subword tokenizer on text transcripts [templates/speech_recognition/README.md:9-14]().
2. **Language Model Training**: Trains an `RNNLM` or Transformer LM on target tokens [templates/speech_recognition/README.md:16-22]().
3. **ASR Training**: Trains a CRDNN or end-to-end acoustic model using beam search decoding coupled with the trained language model [templates/speech_recognition/README.md:26-32]().

Sources: [templates/speech_recognition/README.md:1-34]()

---

## 4. Basic Configuration and Run Options

SpeechBrain utilizes `HyperPyYAML` to parse configuration files (`hyperparams.yaml`), allowing YAML files to instantiate arbitrary Python classes, reference variables, and link objects [requirements.txt:3]().

### Hyperparameter Optimization and Reporting
Hyperparameter tuning and reporting are managed through `speechbrain.utils.hpopt`, which provides reporters for tracking trial metrics and objective functions [speechbrain/utils/hpopt.py:1-11]().

```mermaid
classDiagram
    class HyperparameterOptimizationReporter {
        +str objective_key
        +report_objective(result)
        +is_available boolean
        +trial_id str
    }
    class GenericHyperparameterOptimizationReporter {
        +stream output
        +reference_date datetime
        +report_objective(result)
        +trial_id str
    }
    class OrionHyperparameterOptimizationReporter {
        +orion_client module
        +_check_client()
        +report_objective(result)
    }
    HyperparameterOptimizationReporter <|-- GenericHyperparameterOptimizationReporter
    HyperparameterOptimizationReporter <|-- OrionHyperparameterOptimizationReporter
<span class="katex">```

- `GenericHyperparameterOptimizationReporter`: Outputs trial results as JSON records to standard output or a designated file stream [speechbrain/utils/hpopt.py:124-189]().
- `OrionHyperparameterOptimizationReporter`: Integrates with the Oríon hyperparameter optimization client library [speechbrain/utils/hpopt.py:191-240]().

Sources: [speechbrain/utils/hpopt.py:1-240]()

---

## 5. Testing and Validation

To verify that SpeechBrain and its GPU/CPU bindings are functioning correctly, execute the test suites using `pytest` [.github/workflows/pythonapp.yml:47-58](), [docs/installation.md:46-58]().

### Running Test Suites
```bash
# Run all unit tests
pytest tests

# Run tests on a specific device (e.g., CUDA)
pytest tests --device='cuda'

# Run docstring examples as tests
pytest --doctest-modules speechbrain
```

Sources: [.github/workflows/pythonapp.yml:47-58](), [docs/installation.md:46-58]()

---

# Page: Documentation and Tutorials

# Documentation and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/conf.py](docs/conf.py)
- [docs/docs-requirements.txt](docs/docs-requirements.txt)
- [docs/index.rst](docs/index.rst)
- [docs/tutorials/advanced.rst](docs/tutorials/advanced.rst)
- [docs/tutorials/advanced/data-loading-for-big-datasets-and-shared-filesystems.ipynb](docs/tutorials/advanced/data-loading-for-big-datasets-and-shared-filesystems.ipynb)
- [docs/tutorials/advanced/dynamic-batching.ipynb](docs/tutorials/advanced/dynamic-batching.ipynb)
- [docs/tutorials/advanced/federated-speech-model-training-via-speechbrain-and-flower.ipynb](docs/tutorials/advanced/federated-speech-model-training-via-speechbrain-and-flower.ipynb)
- [docs/tutorials/advanced/hyperparameter-optimization.ipynb](docs/tutorials/advanced/hyperparameter-optimization.ipynb)
- [docs/tutorials/advanced/inferring-on-your-own-speechbrain-models.ipynb](docs/tutorials/advanced/inferring-on-your-own-speechbrain-models.ipynb)
- [docs/tutorials/advanced/model-quantization.ipynb](docs/tutorials/advanced/model-quantization.ipynb)
- [docs/tutorials/advanced/pre-trained-models-and-fine-tuning-with-huggingface.ipynb](docs/tutorials/advanced/pre-trained-models-and-fine-tuning-with-huggingface.ipynb)
- [docs/tutorials/advanced/profiling-and-benchmark.ipynb](docs/tutorials/advanced/profiling-and-benchmark.ipynb)
- [docs/tutorials/advanced/text-tokenizer.ipynb](docs/tutorials/advanced/text-tokenizer.ipynb)
- [docs/tutorials/assets/attention-chunking-dep.png](docs/tutorials/assets/attention-chunking-dep.png)
- [docs/tutorials/assets/attention-chunking-no-lc.png](docs/tutorials/assets/attention-chunking-no-lc.png)
- [docs/tutorials/assets/attention-chunking.png](docs/tutorials/assets/attention-chunking.png)
- [docs/tutorials/assets/attn-restrict.png](docs/tutorials/assets/attn-restrict.png)
- [docs/tutorials/assets/conformer-simple.png](docs/tutorials/assets/conformer-simple.png)
- [docs/tutorials/assets/dcc-causal.png](docs/tutorials/assets/dcc-causal.png)
- [docs/tutorials/assets/dcc-dcc.png](docs/tutorials/assets/dcc-dcc.png)
- [docs/tutorials/assets/dcc-regular.png](docs/tutorials/assets/dcc-regular.png)
- [docs/tutorials/basics.rst](docs/tutorials/basics.rst)
- [docs/tutorials/basics/brain-class.ipynb](docs/tutorials/basics/brain-class.ipynb)
- [docs/tutorials/basics/introduction-to-speechbrain.ipynb](docs/tutorials/basics/introduction-to-speechbrain.ipynb)
- [docs/tutorials/basics/what-can-i-do-with-speechbrain.ipynb](docs/tutorials/basics/what-can-i-do-with-speechbrain.ipynb)
- [docs/tutorials/nn.rst](docs/tutorials/nn.rst)
- [docs/tutorials/nn/complex-and-quaternion-neural-networks.ipynb](docs/tutorials/nn/complex-and-quaternion-neural-networks.ipynb)
- [docs/tutorials/nn/conformer-streaming-asr.ipynb](docs/tutorials/nn/conformer-streaming-asr.ipynb)
- [docs/tutorials/nn/neural-network-adapters.ipynb](docs/tutorials/nn/neural-network-adapters.ipynb)
- [docs/tutorials/nn/recurrent-neural-networks-and-speechbrain.ipynb](docs/tutorials/nn/recurrent-neural-networks-and-speechbrain.ipynb)
- [docs/tutorials/notebook-header.md](docs/tutorials/notebook-header.md)
- [docs/tutorials/preprocessing.rst](docs/tutorials/preprocessing.rst)
- [docs/tutorials/tasks.rst](docs/tutorials/tasks.rst)
- [docs/tutorials/tasks/asr-metrics.ipynb](docs/tutorials/tasks/asr-metrics.ipynb)
- [docs/tutorials/tasks/forced-alignment.ipynb](docs/tutorials/tasks/forced-alignment.ipynb)
- [docs/tutorials/tasks/source-separation.ipynb](docs/tutorials/tasks/source-separation.ipynb)
- [docs/tutorials/tasks/speech-classification-from-scratch.ipynb](docs/tutorials/tasks/speech-classification-from-scratch.ipynb)
- [docs/tutorials/tasks/speech-recognition-from-scratch.ipynb](docs/tutorials/tasks/speech-recognition-from-scratch.ipynb)
- [docs/tutorials/tasks/voice-activity-detection.ipynb](docs/tutorials/tasks/voice-activity-detection.ipynb)
- [speechbrain/integrations/README.md](speechbrain/integrations/README.md)
- [speechbrain/integrations/__init__.py](speechbrain/integrations/__init__.py)
- [speechbrain/integrations/alignment/__init__.py](speechbrain/integrations/alignment/__init__.py)
- [speechbrain/integrations/alignment/ctc_seg.py](speechbrain/integrations/alignment/ctc_seg.py)
- [speechbrain/integrations/audio_tokenizers/__init__.py](speechbrain/integrations/audio_tokenizers/__init__.py)
- [speechbrain/integrations/decoders/__init__.py](speechbrain/integrations/decoders/__init__.py)
- [speechbrain/integrations/huggingface/__init__.py](speechbrain/integrations/huggingface/__init__.py)
- [speechbrain/integrations/k2_fsa/align.py](speechbrain/integrations/k2_fsa/align.py)
- [speechbrain/integrations/models/__init__.py](speechbrain/integrations/models/__init__.py)
- [tools/tutorial-cell-updater.py](tools/tutorial-cell-updater.py)

</details>



This page documents the structure, configuration, and build pipelines for the SpeechBrain documentation framework located in the `docs/` directory. It covers Sphinx configuration (`docs/conf.py`), automated API documentation generation via `better-apidoc`, the organization of interactive Jupyter notebook tutorials across categories (basics, neural architectures, preprocessing, tasks, and advanced features), and contributor guidelines.

---

## 1. Documentation Structure and Sphinx Configuration (`docs/conf.py`)

The SpeechBrain documentation is built using Sphinx (`Sphinx>=7.4.1,<9.0`) [docs/docs-requirements.txt:13] with the ReadTheDocs theme (`sphinx_rtd_theme`) [docs/conf.py:174]. The project configuration is centralized in `docs/conf.py`, which sets up Python path resolution (`sys.path.insert`) [docs/conf.py:20], Sphinx extensions, Napoleon docstring parsing, and intersphinx mappings.

Key Sphinx extensions enabled in `docs/conf.py` include:
- `sphinx.ext.autodoc`: Automatically extracts documentation from Python source code docstrings [docs/conf.py:39].
- `sphinx.ext.napoleon`: Parses NumPy-style and Google-style docstrings (configured for NumPy style with `napoleon_numpy_docstring = True`) [docs/conf.py:44,57].
- `myst_nb`: Enables Jupyter Notebook execution and Markdown rendering (`.md`, `.ipynb`) without requiring external `pandoc` installations via LaTeX/HTML converters [docs/conf.py:51].
- `sphinx.ext.intersphinx`: Links documentation to external libraries (`python`, `numpy`, `torch`, `torchaudio`) [docs/conf.py:69-74].

To prevent documentation build failures on CI/CD pipelines when heavy or platform-specific libraries are missing, `autodoc_mock_imports` mocks optional dependencies such as `k2`, `flair`, `fairseq`, `spacy`, `ctc_segmentation`, and `torchaudio` [docs/conf.py:99-106].

```mermaid
graph TD
    A["docs/index.rst"] --> B["docs/conf.py"]
    C["docs/docs-requirements.txt"] --> D["SphinxEngine"]
    B --> D
    D --> E["build/html Output"]
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
```
*Figure 1: Sphinx Documentation Build Pipeline linking configuration and requirements to HTML output.*

Sources: `docs/conf.py:1-203`, `docs/docs-requirements.txt:1-14`, `docs/index.rst:1-110`

---

## 2. Automated API Documentation Generation (`better-apidoc`)

Standard Sphinx `sphinx-apidoc` does not integrate seamlessly with dynamic source trees or clean up stale files reliably. SpeechBrain uses `better-apidoc` (`better-apidoc>=0.3.1`) [docs/docs-requirements.txt:1] to automatically generate `.rst` stub files for all modules inside `speechbrain/` and `hyperpyyaml/`.

API generation is hooked into the Sphinx initialization lifecycle via the `run_apidoc` function, which connects to the `builder-inited` event [docs/conf.py:129-167,201-202]:

```python
def run_apidoc(app):
    with mock(autodoc_mock_imports):
        better_apidoc.main([
            "better-apidoc", "-t", "_apidoc_templates",
            "--force", "--no-toc", "--separate",
            "-o", "API", os.path.join("../", "speechbrain")
        ])
        better_apidoc.main([
            "better-apidoc", "-t", "_apidoc_templates",
            "--force", "--no-toc", "--separate",
            "-o", "API", os.path.dirname(hyperpyyaml.__file__)
        ])
```
*Code reference: `docs/conf.py:129-160`*

```mermaid
graph TD
    A["builder-inited Event"] --> B["run_apidoc"]
    B --> C["better_apidoc.main for speechbrain"]
    B --> D["better_apidoc.main for hyperpyyaml"]
    C --> E["API/ Directory .rst Files"]
    D --> E
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
```
*Figure 2: API Documentation Generation Flow mapping source packages to generated API stubs.*

Sources: `docs/conf.py:129-167`, `docs/docs-requirements.txt:1`

---

## 3. Tutorial Notebook System and Organization (`docs/tutorials/`)

SpeechBrain integrates self-contained Jupyter notebooks (`.ipynb`) as tutorials across five primary categories. These are structured under `docs/tutorials/` and referenced via reStructuredText indices (`.rst`).

| Category | Description | Primary Path |
| :--- | :--- | :--- |
| **Basics** | Introduction, Brain class, HyperPyYAML, Data Pipeline, Checkpointing | `docs/tutorials/basics.rst` [docs/tutorials/basics.rst:1-17] |
| **Neural Architectures** | RNNs, Complex/Quaternion NNs, Neural Adapters (LoRA), HuggingFace models, Streaming Conformers | `docs/tutorials/nn.rst` [docs/tutorials/nn.rst:1-16] |
| **Preprocessing** | Fourier Transforms, Spectrograms, Speech Features, Augmentation, Multi-mic Beamforming, Voice Analysis | `docs/tutorials/preprocessing.rst` [docs/tutorials/preprocessing.rst:1-16] |
| **Speech Processing Tasks** | ASR from scratch, ASR metrics, Source Separation, Enhancement, Speech Classification, VAD, Forced Alignment | `docs/tutorials/tasks.rst` [docs/tutorials/tasks.rst:1-18] |
| **Advanced** | Tokenizers, Dynamic Batching, Profiling, Big Datasets, Quantization, Fine-tuning, Federated Learning | `docs/tutorials/advanced.rst` |

### Automated Notebook Header and Footer Updates

To ensure consistency across all tutorials (such as Google Colab badges and GitHub repository links), SpeechBrain provides an update script, `tools/tutorial-cell-updater.py`. This script scans `./tutorials/**/*.ipynb`, searches for cells tagged with `sb_auto_header` or `sb_auto_footer`, and synchronizes them with template files `tutorials/notebook-header.md` and `tutorials/notebook-footer.md` [tools/tutorial-cell-updater.py:92-139].

```mermaid
graph TD
    A["tools/tutorial-cell-updater.py"] --> B["Find Notebooks in docs/tutorials/"]
    B --> C["Read tutorials/notebook-header.md"]
    B --> D["Read tutorials/notebook-footer.md"]
    C --> E["Update cell with sb_auto_header tag"]
    D --> F["Update cell with sb_auto_footer tag"]
    E --> G["Save modified .ipynb"]
    F --> G
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
```
*Figure 3: Automated Tutorial Cell Update Workflow using `tools/tutorial-cell-updater.py`.*

Sources: `tools/tutorial-cell-updater.py:1-139`, `docs/tutorials/basics.rst:1-17`, `docs/tutorials/nn.rst:1-16`, `docs/tutorials/preprocessing.rst:1-16`, `docs/tutorials/tasks.rst:1-18`

---

## 4. Building and Contributing to Documentation (`docs/README.md`)

To compile the documentation locally, developers must install the required documentation dependencies and run Sphinx through GNU Make [docs/README.md:1-14]:

```bash
pip install -r docs-requirements.txt
make html
```

Compiled HTML files are written to `build/html/index.html` [docs/README.md:13].

### Contributor Guidelines for Tutorials
Contributors adding or editing Jupyter notebooks must adhere to strict quality rules [docs/README.md:23-52]:
- **File Size**: Keep file sizes low (under a few hundred KiB) by avoiding large embedded outputs or base64 images [docs/README.md:33-35].
- **Assets**: Store static images in `docs/tutorials/assets/` rather than embedding them directly [docs/README.md:39].
- **Headings**: Use a single top-level markdown heading (`#`) matching the title in the category `.rst` index, and use level-2 (`##`) or deeper for internal sections [docs/README.md:48-51].

Sources: `docs/README.md:1-52`, `docs/docs-requirements.txt:1-14`

---

# Page: Core Training Framework

# Core Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)

</details>



The Core Training Framework in SpeechBrain provides the foundational infrastructure required to run machine learning experiments, from single-GPU training scripts to massive distributed training jobs. At its center is the `Brain` class [speechbrain/core.py:155-1491](), which orchestrates training, validation, and testing workflows, supported by robust utilities for state persistence, parameter transfer, and hardware acceleration.

This is a **PARENT page**. For deep technical details on specific sub-components, refer to the child pages:
- **[Brain Training Loop](#2.1)** — Detailed lifecycle of `fit()`, `evaluate()`, stage management, and hook methods.
- **[Checkpointing and Recovery](#2.2)** — The `Checkpointer` system, hook registration, recoverables, and checkpoint selection.
- **[Pretrainer and Model Loading](#2.3)** — The `Pretrainer` class and fetching utilities for local, HuggingFace, and URI parameter transfer.
- **[Distributed Training and Optimization](#2.4)** — DDP, multi-GPU setup, gradient accumulation, mixed precision, and schedulers.

---

## Brain Class and Core Components

The `Brain` class [speechbrain/core.py:155-1491]() serves as the central orchestrator that abstracts data loops and training semantics. Subclasses implement task-specific logic by defining how inputs pass through neural modules and how loss objectives are evaluated.

**Diagram: Natural Language to Code Entity Mapping: Training Infrastructure**

```mermaid
classDiagram
    class Brain {
        +modules: torch.nn.ModuleDict
        +opt_class: callable
        +hparams: SimpleNamespace
        +checkpointer: Checkpointer
        +fit(epoch_counter, train_set, valid_set)
        +evaluate(test_set, min_key, max_key)
        +compute_forward(batch, stage)*
        +compute_objectives(predictions, batch, stage)*
    }
    
    class Checkpointer {
        +checkpoints_dir: Path
        +recoverables: dict
        +save_checkpoint(meta, end_of_epoch)
        +recover_if_possible(max_key, min_key)
    }
    
    class Pretrainer {
        +collect_in: Path
        +loadables: dict
        +paths: dict
        +collect_files(default_source)
        +load_collected()
    }
    
    class EpochCounter {
        +current: int
        +limit: int
        +__iter__()
        +__next__()
    }
    
    Brain --> Checkpointer: "manages state via"
    Brain ..> Pretrainer: "initializes weights via"
    Brain --> EpochCounter: "iterates epochs via"
```

Sources: [speechbrain/core.py:155-184](), [speechbrain/utils/checkpoints.py:520-822](), [speechbrain/utils/parameter_transfer.py:33-94](), [speechbrain/utils/epoch_loop.py:23-48]()

---

## 2.1 Brain Training Loop

The `Brain` class orchestrates the execution of epochs across training, validation, and testing stages. By encapsulating batch iteration, gradient computation, and optimizer stepping, it minimizes boilerplate training code. Users subclass `Brain` [speechbrain/core.py:155-184]() and override core methods such as `compute_forward()` and `compute_objectives()`. Hook methods (`on_fit_start`, `on_stage_start`, `on_stage_end`) allow custom logging, metric calculation, and learning rate scheduling at precise lifecycle milestones.

For details, see [Brain Training Loop](#2.1).

Sources: [speechbrain/core.py:155-184](), [speechbrain/core.py:504-542]()

---

## 2.2 Checkpointing and Recovery

Experiment state persistence is handled by the `Checkpointer` system [speechbrain/utils/checkpoints.py:1-51](), which manages saving and recovering models, optimizers, learning rate schedulers, and epoch counters [speechbrain/utils/checkpoints.py:520-822](). Recoverable components are registered via dictionary mappings, enabling seamless fault tolerance and resumption of interrupted training runs. Checkpoint selection strategies support evaluation against validation metrics (such as word error rate or loss) to automatically retain the best performing models.

For details, see [Checkpointing and Recovery](#2.2).

Sources: [speechbrain/utils/checkpoints.py:1-51](), [speechbrain/utils/checkpoints.py:520-822]()

---

## 2.3 Pretrainer and Model Loading

The `Pretrainer` class [speechbrain/utils/parameter_transfer.py:33-68]() coordinates parameter transfer from external repositories or local paths before training or inference begins. It integrates with `speechbrain.utils.fetching` [speechbrain/utils/fetching.py:1-41]() to transparently fetch assets from local folders, Uniform Resource Identifiers (URIs), or the Hugging Face Hub. Standardized symlinking ensures consistent file structures across single-node and distributed training environments.

For details, see [Pretrainer and Model Loading](#2.3).

Sources: [speechbrain/utils/parameter_transfer.py:33-94](), [speechbrain/utils/fetching.py:1-41]()

---

## 2.4 Distributed Training and Optimization

SpeechBrain natively supports multi-GPU and distributed data parallel (DDP) training through PyTorch's distributed primitives [speechbrain/core.py:272-300](). The framework manages process groups, rank initialization, and gradient synchronization. Additionally, it integrates automatic mixed-precision (AMP) via PyTorch autocast contexts [speechbrain/core.py:45-45](), gradient clipping [speechbrain/utils/run_opts.py:39-40](), gradient accumulation [speechbrain/utils/run_opts.py:47-48](), and learning rate schedulers [speechbrain/nnet/schedulers.py:1-23]() to ensure stable and efficient model optimization.

For details, see [Distributed Training and Optimization](#2.4).

Sources: [speechbrain/core.py:272-300](), [speechbrain/utils/autocast.py:45-45](), [speechbrain/utils/run_opts.py:39-48](), [speechbrain/nnet/schedulers.py:1-23]()

---

# Page: Brain Training Loop

# Brain Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/experiment.md](docs/experiment.md)
- [recipes/Loquacious/loquacious_set_prepare.py](recipes/Loquacious/loquacious_set_prepare.py)
- [recipes/PeoplesSpeech/ASR/transformer/README.md](recipes/PeoplesSpeech/ASR/transformer/README.md)
- [recipes/PeoplesSpeech/ASR/transformer/extra_requirements.txt](recipes/PeoplesSpeech/ASR/transformer/extra_requirements.txt)
- [recipes/PeoplesSpeech/ASR/transformer/hparams/conformer_large.yaml](recipes/PeoplesSpeech/ASR/transformer/hparams/conformer_large.yaml)
- [recipes/PeoplesSpeech/ASR/transformer/peoples_speech_prepare.py](recipes/PeoplesSpeech/ASR/transformer/peoples_speech_prepare.py)
- [recipes/PeoplesSpeech/ASR/transformer/train.py](recipes/PeoplesSpeech/ASR/transformer/train.py)
- [recipes/PeoplesSpeech/peoples_speech_prepare.py](recipes/PeoplesSpeech/peoples_speech_prepare.py)
- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/parallel.py](speechbrain/utils/parallel.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/unittests/test_parallel.py](tests/unittests/test_parallel.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)

</details>



## Purpose and Scope

This document describes the **Brain class training loop lifecycle**, which is the core orchestration mechanism for all training, validation, and testing workflows in SpeechBrain. The `Brain` class (defined in [speechbrain/core.py]()) provides the fundamental structure for iterating over epochs and datasets, managing model states, and coordinating the training process.

For information about state persistence and checkpoint recovery, see [Checkpointing and Recovery](#2.2). For loading pretrained models, see [Pretrainer and Model Loading](#2.3). For distributed training specifics, see [Distributed Training and Optimization](#2.4).

Sources: [speechbrain/core.py:156-180]()

---

## Brain Class Architecture

The `Brain` class abstracts the details of training loops into a structured, extensible framework. At minimum, users must subclass `Brain` and override two core methods: `compute_forward()` and `compute_objectives()`.

Title: "Brain Class Architecture and Code Mapping"
```mermaid
graph TB
    UserSubclass["UserSubclass<br/>(e.g., ASRBrain)"] -->|"inherits from"| BrainClass["sb.core.Brain"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        CF["compute_forward(batch, stage)"]
        CO["compute_objectives(predictions, batch, stage)"]
        FB["fit_batch(batch)"]
        EB["evaluate_batch(batch, stage)"]
        OSS["on_stage_start(stage, epoch)"]
        OSE["on_stage_end(stage, stage_loss, epoch)"]
        OFS["on_fit_start()"]
        IO["init_optimizers()"]
    end
    
    BrainClass -->|"provides default implementation"| FB
    BrainClass -->|"provides default implementation"| EB
    BrainClass -->|"provides default implementation"| OSS
    BrainClass -->|"provides default implementation"| OSE
    BrainClass -->|"provides default implementation"| OFS
    BrainClass -->|"provides default implementation"| IO
    
    UserSubclass -->|"must implement"| CF
    UserSubclass -->|"must implement"| CO
    UserSubclass -->|"may override"| FB
    UserSubclass -->|"may override"| EB
    UserSubclass -->|"may override"| OSS
    UserSubclass -->|"may override"| OSE
    UserSubclass -->|"may override"| OFS
    UserSubclass -->|"may override"| IO
```

Sources: [speechbrain/core.py:156-220](), [speechbrain/core.py:504-573]()

---

## Initialization and Configuration

### Brain.__init__() Method

The `Brain` constructor accepts several key parameters and performs extensive initialization of runtime options, devices, modules, and mixed precision settings.

Title: "Initialization Flow in Brain.__init__"
```mermaid
graph TB
    Init["sb.core.Brain.__init__()"] --> ParseOpts["Parse run_opts<br/>Priority: run_opts > hparams > defaults"]
    ParseOpts --> CheckPython["Check Python version<br/>Require >= 3.8"]
    CheckPython --> CheckDDP["Check distributed launch<br/>RANK and LOCAL_RANK env vars"]
    CheckDDP --> InferDevice["Infer device<br/>CPU or CUDA via sb.utils.distributed.infer_device()"]
    
    InferDevice --> MoveModules["Move modules to device<br/>self.modules = torch.nn.ModuleDict(modules).to(device)"]
    MoveModules --> SetupHparams["Setup hyperparameters<br/>self.hparams = SimpleNamespace(**hparams)"]
    
    SetupHparams --> CheckDebug["Check debug mode<br/>Use temp directory if debug=True"]
    CheckDebug --> SetupPrecision["Setup mixed precision<br/>torch.GradScaler, TorchAutocast contexts"]
    SetupPrecision --> PrintParams["Print trainable parameters<br/>print_trainable_parameters()"]
    PrintParams --> AddRecoverables["Add to checkpointer<br/>Add 'brain' and 'scaler' as recoverables"]
    
    AddRecoverables --> InitVars["Initialize iteration variables<br/>step=0, optimizer_step=0, avg_train_loss=0"]
    InitVars --> SetupProfiler["Setup profiler (optional)<br/>if profile_training=True"]
```

**Key initialization steps:**

1. **Option resolution**: Run options override hparams, which override defaults [speechbrain/core.py:236-254]()
2. **Device setup**: Automatically infers device from environment or user specification [speechbrain/core.py:294-309]()
3. **Module placement**: Moves all modules to the correct device [speechbrain/core.py:316-322]()
4. **Precision configuration**: Sets up `GradScaler` for mixed precision and autocast contexts [speechbrain/core.py:375-408]()
5. **Checkpointer integration**: Registers the Brain instance and scaler as recoverables [speechbrain/core.py:439-440]()

Sources: [speechbrain/core.py:222-456]()

---

## The fit() Method: Main Training Loop

The `fit()` method orchestrates the entire training process across epochs and stages (TRAIN/VALID).

Title: "Training Loop Execution via fit()"
```mermaid
graph TB
    Start["fit(epoch_counter, train_set, valid_set)"] --> OnFitStart["on_fit_start()<br/>• Compile modules<br/>• Wrap DDP<br/>• Init optimizers<br/>• Recover checkpoint"]
    
    OnFitStart --> MakeTrain["make_dataloader(train_set)<br/>Create training DataLoader"]
    MakeTrain --> MakeValid["make_dataloader(valid_set)<br/>Create validation DataLoader"]
    
    MakeValid --> EpochLoop["for epoch in epoch_counter"]
    
    EpochLoop --> TrainStage["_fit_train(train_set, epoch)<br/>Stage.TRAIN"]
    TrainStage --> ValidStage["_fit_valid(valid_set, epoch)<br/>Stage.VALID"]
    
    ValidStage --> EpochLoop
    
    EpochLoop --> End["End of fit()"]
```

### fit() Implementation Details

The `fit()` method [speechbrain/core.py:1218-1297]() converts datasets to DataLoaders using `make_dataloader()`, calls `on_fit_start()`, iterates over epochs using `epoch_counter`, runs training and validation stages, and manages intra-epoch checkpoints.

Sources: [speechbrain/core.py:1218-1297]()

---

## Stage Management

SpeechBrain uses a `Stage` enum to distinguish between training, validation, and testing phases.

### Stage Enum Definition

```python
class Stage(Enum):
    TRAIN = auto()
    VALID = auto()
    TEST = auto()
```
[speechbrain/core.py:146-151]()

### Stage-Specific Behavior

| Stage | Module Mode | Gradient Computation | Optimizer Updates | Typical Use |
|-------|-------------|---------------------|-------------------|-------------|
| `Stage.TRAIN` | `train()` | Enabled | Yes (via `fit_batch()`) | Training loop |
| `Stage.VALID` | `eval()` | Disabled (`no_grad()`) | No | Validation during training |
| `Stage.TEST` | `eval()` | Disabled (`no_grad()`) | No | Final evaluation |

Title: "Stage Execution Flow"
```mermaid
graph TB
    subgraph TrainStageFlow ["Stage.TRAIN Flow"]
        T1["modules.train()"] --> T2["for batch in train_loader"]
        T2 --> T3["fit_batch(batch)"]
        T3 --> T4["compute_forward(batch, Stage.TRAIN)"]
        T4 --> T5["compute_objectives(predictions, batch, Stage.TRAIN)"]
        T5 --> T6["loss.backward()"]
        T6 --> T7["optimizers_step()"]
        T7 --> T2
    end
    
    subgraph EvalStageFlow ["Stage.VALID / Stage.TEST Flow"]
        V1["modules.eval()"] --> V2["with torch.no_grad()"]
        V2 --> V3["for batch in loader"]
        V3 --> V4["evaluate_batch(batch, stage)"]
        V4 --> V5["compute_forward(batch, stage)"]
        V5 --> V6["compute_objectives(predictions, batch, stage)"]
        V6 --> V3
    end
```

Sources: [speechbrain/core.py:146-151](), [speechbrain/core.py:1312-1372](), [speechbrain/core.py:1374-1418]()

---

## Batch Processing: fit_batch() and evaluate_batch()

### fit_batch() - Training Batch Processing

The `fit_batch()` method handles a single training batch with gradient accumulation and mixed precision support.

Title: "fit_batch Data Flow and Execution"
```mermaid
graph TB
    Start["fit_batch(batch)"] --> CheckStep["should_step = (step % grad_accumulation_factor == 0)"]
    CheckStep --> OnStart["on_fit_batch_start(batch, should_step)"]
    
    OnStart --> NoSync["with no_sync(not should_step):<br/>Disable gradient sync if not stepping"]
    NoSync --> Autocast["with training_ctx:<br/>Mixed precision autocast"]
    
    Autocast --> Forward["outputs = compute_forward(batch, Stage.TRAIN)"]
    Forward --> Loss["loss = compute_objectives(outputs, batch, Stage.TRAIN)"]
    Loss --> Scale["scaled_loss = scaler.scale(loss / grad_accumulation_factor)"]
    Scale --> Check["check_loss_isfinite(scaled_loss)"]
    Check --> Backward["scaled_loss.backward()"]
    
    Backward --> CheckStep2{"should_step?"}
    CheckStep2 -->|"Yes"| OptStep["optimizers_step()<br/>• Unscale gradients<br/>• Clip gradients<br/>• Optimizer step<br/>• Zero gradients"]
    CheckStep2 -->|"No"| OnEnd
    
    OptStep --> OnEnd["on_fit_batch_end(batch, outputs, loss, should_step)"]
    OnEnd --> Return["return loss.detach().cpu()"]
```

**Key features:**
- Gradient accumulation [speechbrain/core.py:827]()
- Mixed precision autocast context [speechbrain/core.py:831]()
- GradScaler scaling [speechbrain/core.py:834-836]()
- Gradient synchronization control via `no_sync()` [speechbrain/core.py:830]()
- Loss finiteness validation [speechbrain/core.py:837]()

Sources: [speechbrain/core.py:805-844]()

### evaluate_batch() - Evaluation Batch Processing

The `evaluate_batch()` method handles validation/test batches without gradient computation.

```python
def evaluate_batch(self, batch, stage):
    """Default implementation for evaluation"""
    with torch.no_grad():
        with self.evaluation_ctx:
            out = self.compute_forward(batch, stage)
            loss = self.compute_objectives(out, batch, stage)
    return loss.detach().cpu()
```
[speechbrain/core.py:1491]()

Sources: [speechbrain/core.py:1491]()

---

## optimizers_step(): Gradient Processing

The `optimizers_step()` method performs a complete optimizer step with gradient processing including unscaling, clipping, non-finite check, stepping, and zeroing gradients.

Title: "optimizers_step Execution"
```mermaid
graph TB
    Start["optimizers_step()"] --> GetOpts["Get valid optimizers<br/>valid_optimizers = freeze_optimizers(optimizers_dict)"]
    
    GetOpts --> Unscale["Unscale gradients<br/>for opt in valid_optimizers:<br/>  scaler.unscale_(opt)"]
    
    Unscale --> Clip["Clip gradients<br/>for opt in valid_optimizers:<br/>  clip_grad_norm_(opt.param_groups[0]['params'], max_grad_norm)"]
    
    Clip --> CheckNonfinite{"skip_nonfinite_grads?"}
    CheckNonfinite -->|"Yes"| CheckGrads["check_gradients()<br/>Set non-finite gradients to None"]
    CheckNonfinite -->|"No"| Step
    
    CheckGrads --> Step["Optimizer step<br/>for opt in valid_optimizers:<br/>  scaler.step(opt)"]
    
    Step --> Update["Update scaler<br/>scaler.update()"]
    Update --> Zero["Zero gradients<br/>zero_grad()"]
    Zero --> IncStep["Increment optimizer_step counter"]
```

Sources: [speechbrain/core.py:894-952]()

---

## Hook Methods for Customization

The `Brain` class provides several hook methods that users can override to customize behavior at different points in the training lifecycle.

Title: "Lifecycle Hook Execution Order"
```mermaid
graph TB
    Fit["fit() called"] --> OFS["on_fit_start()<br/>Once per fit() call"]
    
    OFS --> Epoch["For each epoch"]
    
    Epoch --> TrainStart["on_stage_start(Stage.TRAIN, epoch)"]
    TrainStart --> TrainBatch["For each training batch:<br/>• on_fit_batch_start(batch, should_step)<br/>• fit_batch(batch)<br/>• on_fit_batch_end(batch, outputs, loss, should_step)"]
    TrainBatch --> TrainEnd["on_stage_end(Stage.TRAIN, avg_loss, epoch)"]
    
    TrainEnd --> ValidStart["on_stage_start(Stage.VALID, epoch)"]
    ValidStart --> ValidBatch["For each validation batch:<br/>evaluate_batch(batch, Stage.VALID)"]
    ValidBatch --> ValidEnd["on_stage_end(Stage.VALID, avg_loss, epoch)"]
    
    ValidEnd --> Epoch
```

### Hook Method Descriptions

| Hook Method | Call Location | Typical Use Cases |
|-------------|---------------|-------------------|
| `on_fit_start()` | Before training begins | JIT compilation, DDP wrapping, optimizer init, checkpoint recovery |
| `on_stage_start(stage, epoch)` | Start of each stage | Initialize metrics, set module modes, prepare decoders |
| `on_fit_batch_start(batch, should_step)` | Before `fit_batch()` processing | Batch preprocessing, dynamic augmentation |
| `on_fit_batch_end(batch, outputs, loss, should_step)` | After `fit_batch()` processing | Logging, metric updates, dynamic learning rate |
| `on_stage_end(stage, stage_loss, epoch)` | End of each stage | Save checkpoints, log metrics, update LR scheduler |
| `on_evaluate_start(max_key, min_key)` | Start of evaluation | Load best checkpoint for testing |

Sources: [speechbrain/core.py:719-803](), [speechbrain/core.py:544-572]()

---

## on_fit_start(): Initialization Before Training

The `on_fit_start()` method is called once at the beginning of `fit()` and performs critical setup such as JIT compilation, DDP wrapping, optimizer initialization, and checkpoint recovery.

Sources: [speechbrain/core.py:719-738](), [speechbrain/core.py:740-768](), [speechbrain/core.py:954-1029]()

---

## DataLoader Creation: make_dataloader()

The `make_dataloader()` method converts datasets into PyTorch DataLoaders with special handling for training data samplers (e.g., `ReproducibleRandomSampler`, `DistributedSampler`) and checkpointer registration.

Sources: [speechbrain/core.py:574-717]()

---

## The evaluate() Method

The `evaluate()` method provides testing/evaluation functionality with automatic checkpoint loading based on `max_key` or `min_key`.

Sources: [speechbrain/core.py:1163-1216]()

---

## Device and Precision Management

Device inference is handled via `sb.utils.distributed.infer_device()` [speechbrain/core.py:294-309](), and mixed precision configurations support `fp32`, `fp16` (with `torch.GradScaler`), and `bf16` modes [speechbrain/core.py:375-409]().

Sources: [speechbrain/core.py:294-409]()

---

## Optimizer Initialization

The `init_optimizers()` method initializes optimizers after parameters are fully configured and optionally removes vector weight decay [speechbrain/core.py:740-768]().

Sources: [speechbrain/core.py:740-768]()

---

## Integration with Checkpointer

The `Brain` class integrates tightly with the `Checkpointer` system, registering itself and its scaler as recoverables [speechbrain/core.py:439-440](), [speechbrain/core.py:405-408](), and saving/loading iteration state via `_save()` and `_recover()` methods [speechbrain/core.py:1491]().

Sources: [speechbrain/core.py:439-440](), [speechbrain/core.py:737-738](), [speechbrain/core.py:1491](), [speechbrain/utils/checkpoints.py:1-576]()

---

## Minimal Example: Subclassing Brain

```python
from torch.optim import SGD
import speechbrain as sb

class SimpleBrain(sb.Brain):
    def compute_forward(self, batch, stage):
        inputs, targets = batch
        return self.modules.model(inputs)
    
    def compute_objectives(self, predictions, batch, stage):
        inputs, targets = batch
        return torch.nn.functional.mse_loss(predictions, targets)
    
    def on_stage_end(self, stage, stage_loss, epoch):
        if stage == sb.Stage.VALID:
            self.checkpointer.save_and_keep_only(
                meta={'loss': stage_loss}, 
                min_keys=['loss']
            )
```

Sources: [speechbrain/core.py:204-219](), [tests/unittests/test_core.py:55-84]()

---

# Page: Checkpointing and Recovery

# Checkpointing and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/ESC50/interpret/eval.py](recipes/ESC50/interpret/eval.py)
- [recipes/ESC50/interpret/hparams/l2i_conv2d.yaml](recipes/ESC50/interpret/hparams/l2i_conv2d.yaml)
- [recipes/ESC50/interpret/hparams/lmac_cnn14.yaml](recipes/ESC50/interpret/hparams/lmac_cnn14.yaml)
- [recipes/ESC50/interpret/interpreter_brain.py](recipes/ESC50/interpret/interpreter_brain.py)
- [recipes/ESC50/interpret/train_lmac.py](recipes/ESC50/interpret/train_lmac.py)
- [recipes/ESC50/wham_prepare.py](recipes/ESC50/wham_prepare.py)
- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [tests/unittests/test_checkpoints.py](tests/unittests/test_checkpoints.py)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)

</details>



## Purpose and Scope

This document covers SpeechBrain's checkpointing system, which enables saving and loading experiment state for training resumption and model evaluation. The system is implemented primarily in the `Checkpointer` class (`[speechbrain/utils/checkpoints.py:540-1036]()`) and provides a flexible, hook-based architecture for persisting arbitrary Python objects.

For loading pretrained parameters from external sources, see [Pretrainer and Model Loading](#2.3). For the overall training loop that uses checkpointing, see [Brain Training Loop](#2.1).

Sources: `[speechbrain/utils/checkpoints.py:540-1036]()`

## Overview

The checkpointing system in SpeechBrain is designed around several key principles:

- **Directory-based format**: Each checkpoint is a directory containing separate parameter files for each recoverable object (`[speechbrain/utils/checkpoints.py:80-82]()`).
- **Hook-based extensibility**: Default save/load behavior for common types (`torch.nn.Module`, optimizers, schedulers) with support for custom hooks (`[speechbrain/utils/checkpoints.py:269-291]()`).
- **Metadata tracking**: Each checkpoint includes a YAML metadata file for filtering and selection (`[speechbrain/utils/checkpoints.py:514-527]()`).
- **Recovery strategies**: Multiple strategies for selecting which checkpoint to load based on metrics or recency (`[speechbrain/utils/checkpoints.py:845-911]`).

Sources: `[speechbrain/utils/checkpoints.py:80-82]()`, `[speechbrain/utils/checkpoints.py:269-291]`, `[speechbrain/utils/checkpoints.py:514-527]`, `[speechbrain/utils/checkpoints.py:540-1036]`

## Checkpoint Directory Structure

Each checkpoint is saved as a directory with a standardized structure:

```
save_folder/
├── CKPT+2024-01-15+14-30-45+00/          # Checkpoint directory
│   ├── CKPT.yaml                          # Metadata file
│   ├── model.ckpt                         # Model parameters
│   ├── optimizer.ckpt                     # Optimizer state
│   ├── scheduler.ckpt                     # Scheduler state
│   └── counter.ckpt                       # Epoch counter state
├── CKPT+2024-01-15+15-45-20+01/          # Another checkpoint
│   └── ...
└── CKPT+latest/                           # Named checkpoint
    └── ...
```

**Diagram: Checkpoint Directory Structure & Code Entities**

```mermaid
graph TB
    subgraph "Filesystem Space"
        CKPT["CKPT+timestamp+id/"]
        META["CKPT.yaml<br/>(metadata)"]
        MODEL["model.ckpt"]
        OPT["optimizer.ckpt"]
        SCHED["scheduler.ckpt"]
        EPOCH["counter.ckpt"]
        
        CKPT --> META
        CKPT --> MODEL
        CKPT --> OPT
        CKPT --> SCHED
        CKPT --> EPOCH
    end
    
    subgraph "Code Entity Space"
        CP["Checkpointer"]
        MOD["torch.nn.Module"]
        OPTIM["torch.optim.Optimizer"]
        SCH["lr_scheduler"]
        EC["EpochCounter"]
        
        CP -.->|manages| CKPT
        MOD -.->|saves to| MODEL
        OPTIM -.->|saves to| OPT
        SCH -.->|saves to| SCHED
        EC -.->|saves to| EPOCH
    end
```

Sources: `[speechbrain/utils/checkpoints.py:80-82]()`, `[speechbrain/utils/checkpoints.py:514-527]()`

The checkpoint directory name follows the pattern `CKPT_PREFIX + timestamp + unique_id` or `CKPT_PREFIX + custom_name` for named checkpoints. The metadata file (`CKPT.yaml`) stores checkpoint information including creation time and custom metrics for selection.

Sources: `[speechbrain/utils/checkpoints.py:80-82]()`, `[speechbrain/utils/checkpoints.py:514-527]()`

## The Checkpointer Class

### Initialization and Configuration

The `Checkpointer` class (`[speechbrain/utils/checkpoints.py:540-1036]()`) is initialized with a checkpoint directory and optionally a set of recoverable objects:

```python
checkpointer = Checkpointer(
    checkpoints_dir="/path/to/save",
    recoverables={"model": model, "optimizer": optimizer},
    custom_load_hooks={"special_obj": custom_load_fn},
    custom_save_hooks={"special_obj": custom_save_fn},
    allow_partial_load=False
)
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `checkpoints_dir` | str, Path | Directory where checkpoints are saved |
| `recoverables` | dict | Mapping from name to object instance |
| `custom_load_hooks` | dict | Custom loading functions per recoverable |
| `custom_save_hooks` | dict | Custom saving functions per recoverable |
| `allow_partial_load` | bool | Allow loading when some savefiles are missing |

Sources: `[speechbrain/utils/checkpoints.py:598-619]()`

### Core Methods

**Diagram: Checkpointer API and Methods**

```mermaid
graph TB
    subgraph "Checkpointer Class API"
        CKPTR["Checkpointer"]
        ADDREC["add_recoverable(name, obj)"]
        ADDRECS["add_recoverables(mapping)"]
        SAVE["save_checkpoint(meta, end_of_epoch, name)"]
        SAVEKEEP["save_and_keep_only(num_to_keep, ...)"]
        RECOVER["recover_if_possible(max_key, min_key)"]
        LOADCKPT["load_checkpoint(ckpt)"]
        FINDCKPT["find_checkpoint(importance_key, ...)"]
        LIST["list_checkpoints()"]
        DELETE["delete_checkpoints(num_to_keep, ...)"]
    end
    
    CKPTR --> ADDREC
    CKPTR --> ADDRECS
    CKPTR --> SAVE
    CKPTR --> SAVEKEEP
    CKPTR --> RECOVER
    CKPTR --> LOADCKPT
    CKPTR --> FINDCKPT
    CKPTR --> LIST
    CKPTR --> DELETE
```

Sources: `[speechbrain/utils/checkpoints.py:540-1036]()`

## Recoverable Objects and Hook System

### Default Hooks

SpeechBrain provides default save/load hooks for common PyTorch types (`[speechbrain/utils/checkpoints.py:269-291]()`):

| Type | Save Hook | Load Hook |
|------|-----------|-----------|
| `torch.nn.Module` | `torch_save` | `torch_recovery` |
| `torch.optim.Optimizer` | `torch_save` | `torch_recovery` |
| `torch.optim.lr_scheduler.*` | `torch_save` | `torch_recovery` |
| `torch.GradScaler` | `torch_save` | `torch_recovery` |

Sources: `[speechbrain/utils/checkpoints.py:269-291]()`

### Custom Hooks via Decorators

You can register custom save/load hooks for your own classes using decorators (`[speechbrain/utils/checkpoints.py:324-422]()`):

```python
@register_checkpoint_hooks
class CustomRecoverable:
    @mark_as_saver
    def save(self, path):
        # Save logic
        pass
    
    @mark_as_loader
    def load(self, path, end_of_epoch):
        # Load logic
        pass
    
    @mark_as_transfer
    def transfer(self, path):
        # Transfer logic (for Pretrainer)
        pass
```

**Diagram: Hook Resolution Flow**

```mermaid
graph TD
    START["Object State Operation"]
    CUSTOM{"Custom hook registered?"}
    DEFAULT{"Default hook for type?"}
    PARENT{"Default hook for parent?"}
    ERROR["Raise RuntimeError"]
    
    USECUSTOM["Execute custom hook"]
    USEDEFAULT["Execute default hook"]
    USEPARENT["Execute parent hook"]
    
    START --> CUSTOM
    CUSTOM -->|Yes| USECUSTOM
    CUSTOM -->|No| DEFAULT
    DEFAULT -->|Yes| USEDEFAULT
    DEFAULT -->|No| PARENT
    PARENT -->|Yes| USEPARENT
    PARENT -->|No| ERROR
```

Sources: `[speechbrain/utils/checkpoints.py:324-422]()`, `[speechbrain/utils/checkpoints.py:482-511]()`

### Hook Method Signatures

- **Save Hook (`@mark_as_saver`)**: `def save(obj: Any, path: Path) -> None` (`[speechbrain/utils/checkpoints.py:324-370]()`)
- **Load Hook (`@mark_as_loader`)**: `def load(obj: Any, path: Path, end_of_epoch: bool) -> None` (`[speechbrain/utils/checkpoints.py:371-421]()`)
- **Transfer Hook (`@mark_as_transfer`)**: `def transfer(obj: Any, path: Path) -> None` (`[speechbrain/utils/checkpoints.py:482-511]()`)

Sources: `[speechbrain/utils/checkpoints.py:324-421]`, `[speechbrain/utils/checkpoints.py:482-511]`

### Optional Loading

Objects can be marked as optional, allowing checkpoints to be loaded even when that object's savefile is missing (`[speechbrain/utils/checkpoints.py:620-661]()`):

```python
checkpointer.add_recoverable(
    "scaler", 
    scaler, 
    optional_load=True
)
```

Sources: `[speechbrain/utils/checkpoints.py:620-661]()`

## Saving Checkpoints

### Basic Saving

The `save_checkpoint()` method creates a new checkpoint directory and saves all registered recoverables (`[speechbrain/utils/checkpoints.py:683-770]()`):

```python
ckpt = checkpointer.save_checkpoint(
    meta={"loss": 2.5, "wer": 10.2},
    end_of_epoch=True,
    name="epoch_5"
)
```

Sources: `[speechbrain/utils/checkpoints.py:683-770]()`

### Save and Keep Only

The `save_and_keep_only()` method combines saving with automatic deletion of old checkpoints (`[speechbrain/utils/checkpoints.py:772-843]()`):

```python
checkpointer.save_and_keep_only(
    meta={"valid_loss": 2.5},
    min_keys=["valid_loss"],
    num_to_keep=1,
    keep_recent=True
)
```

Sources: `[speechbrain/utils/checkpoints.py:772-843]()`

### Distributed Saving

In distributed (DDP) training, checkpointing follows a synchronized protocol managed across ranks (`[speechbrain/utils/checkpoints.py:726-738]()`).

**Diagram: Distributed Checkpointing Protocol**

```mermaid
sequenceDiagram
    participant M as Main Process
    participant W as Worker Process
    participant FS as FileSystem
    
    M->>M: Create checkpoint directory
    M->>FS: Save CKPT.yaml
    M->>W: ddp_broadcast() path
    
    par Parallel Saving
        M->>FS: Save model / optimizer via Checkpointer
        W->>FS: Save model / optimizer via Checkpointer
    end
    
    M->>M: Return Checkpoint namedtuple
    W->>W: Return None
```

Sources: `[speechbrain/utils/checkpoints.py:726-738]()`

## Loading and Recovery

### Automatic Recovery

The `recover_if_possible()` method is the primary interface for loading checkpoints during training (`[speechbrain/utils/checkpoints.py:1037-1100]()`):

```python
ckpt = checkpointer.recover_if_possible()
ckpt = checkpointer.recover_if_possible(min_key="valid_loss")
```

Sources: `[speechbrain/utils/checkpoints.py:1037-1100]()`

### State Dict Key Patching

SpeechBrain applies automatic compatibility patches when loading old checkpoints with renamed keys via `map_old_state_dict_weights()` and `hook_on_loading_state_dict_checkpoint()` (`[speechbrain/utils/checkpoints.py:84-154]()`).

Sources: `[speechbrain/utils/checkpoints.py:84-154]()`

## Checkpoint Selection Strategies

Checkpoints can be selected using recency, maximum/minimum metrics, or custom predicates (`[speechbrain/utils/checkpoints.py:845-911]()`):

```python
ckpt = checkpointer.find_checkpoint(max_key="accuracy")
checkpoints = checkpointer.find_checkpoints(max_key="accuracy", max_num_checkpoints=5)
```

Sources: `[speechbrain/utils/checkpoints.py:845-911]`, `[speechbrain/utils/checkpoints.py:913-983]`

## Integration with Brain Class

The `Brain` class integrates with `Checkpointer` during initialization (`[speechbrain/core.py:408-443]()`), training start (`[speechbrain/core.py:728-747]()`), evaluation start (`[speechbrain/core.py:792-812]()`), and intra-epoch saving (`[speechbrain/core.py:1247-1330]()`).

Sources: `[speechbrain/core.py:408-443]`, `[speechbrain/core.py:728-747]`, `[speechbrain/core.py:792-812]`, `[speechbrain/core.py:1247-1330]`

## Checkpoint Management

Checkpoints are managed via `list_checkpoints()` (`[speechbrain/utils/checkpoints.py:1145-1198]()`), `delete_checkpoints()` (`[speechbrain/utils/checkpoints.py:1200-1306]()`), and `average_checkpoints()` (`[speechbrain/utils/checkpoints.py:1308-1359]()`).

Sources: `[speechbrain/utils/checkpoints.py:1145-1198]`, `[speechbrain/utils/checkpoints.py:1200-1306]`, `[speechbrain/utils/checkpoints.py:1308-1359]`

## EpochCounter Integration

`EpochCounter` integrates checkpoint hooks (`[speechbrain/utils/epoch_loop.py:22-81]()`) to persist `current` iteration state across restarts, respecting `end_of_epoch` flags.

Sources: `[speechbrain/utils/epoch_loop.py:22-81]()`

## Debug Mode Handling

When `debug=True` and `debug_persistently=False`, `Brain` redirects checkpointer output to a temporary directory (`[speechbrain/core.py:332-346]()`).

Sources: `[speechbrain/core.py:332-346]()`

---

# Page: Pretrainer and Model Loading

# Pretrainer and Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dict-speechbrain.txt](.dict-speechbrain.txt)
- [recipes/LibriSpeech/ASR/transformer/hparams/train_whisper_lora.yaml](recipes/LibriSpeech/ASR/transformer/hparams/train_whisper_lora.yaml)
- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/alignment/ctc_segmentation.py](speechbrain/alignment/ctc_segmentation.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/README.md](tests/templates/fetching_ddp_dynbatch_finetuning/README.md)
- [tests/templates/fetching_ddp_dynbatch_finetuning/finetune.py](tests/templates/fetching_ddp_dynbatch_finetuning/finetune.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/finetune.yaml](tests/templates/fetching_ddp_dynbatch_finetuning/finetune.yaml)
- [tests/templates/fetching_ddp_dynbatch_finetuning/finetune_fetch_once.py](tests/templates/fetching_ddp_dynbatch_finetuning/finetune_fetch_once.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/finetune_fetch_once.yaml](tests/templates/fetching_ddp_dynbatch_finetuning/finetune_fetch_once.yaml)
- [tests/templates/fetching_ddp_dynbatch_finetuning/multisource_mini_recipe.py](tests/templates/fetching_ddp_dynbatch_finetuning/multisource_mini_recipe.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/multisource_mini_recipe.yaml](tests/templates/fetching_ddp_dynbatch_finetuning/multisource_mini_recipe.yaml)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)

</details>



## Purpose and Scope

This document describes SpeechBrain's **Pretrainer** system (`speechbrain.utils.parameter_transfer.Pretrainer`), which manages the fetching and loading of pretrained model components from various sources including local directories (`FetchFrom.LOCAL`), HuggingFace repositories (`FetchFrom.HUGGING_FACE`), and URIs (`FetchFrom.URI`) [speechbrain/utils/parameter_transfer.py:33-350](), [speechbrain/utils/fetching.py:31-40](). The Pretrainer orchestrates parameter transfer into model instances, supporting both strict (`torch_recovery`) and non-strict (`torch_parameter_transfer`) loading strategies [speechbrain/utils/checkpoints.py:157-255]().

For information about saving and recovering checkpoints during training, see [Checkpointing and Recovery](#2.2). For pretrained model integration patterns specific to external models like Wav2Vec2 and Whisper, see [Tokenization and Language Modeling](#7).

---

## Core Architecture

The Pretrainer system consists of three main components: the `Pretrainer` orchestrator, the fetching subsystem (`speechbrain.utils.fetching.fetch`), and the loading hooks registry (`speechbrain.utils.checkpoints`) [speechbrain/utils/parameter_transfer.py:33](), [speechbrain/utils/fetching.py](), [speechbrain/utils/checkpoints.py](). Together, these enable flexible parameter transfer from diverse sources into arbitrary Python objects.

### Pretrainer Workflow

Title: Pretrainer Workflow and Code Entities

```mermaid
graph TB
    subgraph "Configuration Phase"
        LoadablesDef["Define loadables dict<br/>{name: object}"]
        PathsDef["Define paths dict<br/>{name: source/file}"]
        HooksDef["Optional: custom_hooks<br/>{name: function}"]
    end
    
    subgraph "Pretrainer Instance"
        Init["Pretrainer.__init__()"]
        LoadablesDef --> Init
        PathsDef --> Init
        HooksDef --> Init
    end
    
    subgraph "Collection Phase"
        CollectFiles["collect_files()"]
        SplitPath["split_path()"]
        Fetch["fetch()"]
        
        Init --> CollectFiles
        CollectFiles --> SplitPath
        SplitPath --> Fetch
    end
    
    subgraph "Loading Phase"
        LoadCollected["load_collected()"]
        CallHooks["_call_load_hooks()"]
        ResolveHook["Resolve hook priority"]
        Execute["Execute hook(obj, path)"]
        
        Fetch --> LoadCollected
        LoadCollected --> CallHooks
        CallHooks --> ResolveHook
        ResolveHook --> Execute
    end
    
    subgraph "Hook Types"
        TransferHook["torch_parameter_transfer()"]
        LoadHook["torch_recovery()"]
        CustomHook["User-defined hook"]
    end
    
    ResolveHook -.priority 1.-> CustomHook
    ResolveHook -.priority 2.-> TransferHook
    ResolveHook -.priority 3.-> LoadHook
```

**Sources:** [speechbrain/utils/parameter_transfer.py:33-350](), [speechbrain/utils/checkpoints.py:157-255]()

---

## The Pretrainer Class

The `Pretrainer` class [speechbrain/utils/parameter_transfer.py:33-350]() orchestrates the entire pretraining workflow. It maintains mappings between loadable objects and their parameter sources, then coordinates fetching and loading operations.

### Initialization

```python
class Pretrainer:
    def __init__(
        self,
        collect_in=None,        # Directory to collect files
        loadables=None,         # {name: object} mapping
        paths=None,             # {name: path/source} mapping
        custom_hooks=None,      # {name: function} mapping
        conditions=None,        # {name: bool/callable} mapping
    ):
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `collect_in` | `Path` or `None` | Target directory for collected files. If `None`, files are referenced from cache or directly. |
| `loadables` | `dict` | Maps loadable keys to object instances (e.g., `{"model": model_instance}`). |
| `paths` | `dict` | Maps loadable keys to file paths or sources (e.g., `{"model": "repo/checkpoint.ckpt"}`). |
| `custom_hooks` | `dict` | Maps loadable keys to custom loading functions that override defaults. |
| `conditions` | `dict` | Maps loadable keys to boolean values or callables that determine if loading should occur. |

**Sources:** [speechbrain/utils/parameter_transfer.py:70-93]()

### Key Methods

#### collect_files()

Title: File Collection and Fetching Logic

```mermaid
graph LR
    Input["default_source<br/>local_strategy<br/>fetch_config"]
    
    Input --> CheckCollectIn{"collect_in<br/>specified?"}
    
    CheckCollectIn -->|Yes| CreateDir["mkdir(collect_in)"]
    CheckCollectIn -->|No| UseCache["Use cache directly"]
    
    CreateDir --> IterateLoadables["For each loadable"]
    UseCache --> IterateLoadables
    
    IterateLoadables --> CheckPath{"Path in<br/>self.paths?"}
    
    CheckPath -->|Yes| SplitCustomPath["split_path(self.paths[name])"]
    CheckPath -->|No| UseDefault["Use default_source + name.ckpt"]
    
    SplitCustomPath --> FetchFile["fetch(filename, source,<br/>savedir=collect_in)"]
    UseDefault --> FetchFile
    
    FetchFile --> UpdatePaths["self.paths[name] = local_path"]
    UpdatePaths --> ReturnDict["Return loadable_paths dict"]
```

The `collect_files()` method [speechbrain/utils/parameter_transfer.py:188-275]() fetches parameter files from remote or local sources into a centralized location via `fetch()` [speechbrain/utils/fetching.py](). It supports default source fallback, multi-source fetching, symlink strategies, and DDP coordination.

**Sources:** [speechbrain/utils/parameter_transfer.py:188-275](), [speechbrain/utils/fetching.py]()

#### load_collected()

The `load_collected()` method [speechbrain/utils/parameter_transfer.py:299-321]() loads parameters from collected files into the registered loadable objects by invoking internal hook resolution logic and checking conditions via `is_loadable()` [speechbrain/utils/parameter_transfer.py:277-297]().

**Sources:** [speechbrain/utils/parameter_transfer.py:277-297](), [speechbrain/utils/parameter_transfer.py:299-321]()

---

## Loading Hooks System

The hook system provides a flexible mechanism for customizing how parameters are loaded into different object types. SpeechBrain uses a three-tier priority system for hook resolution.

### Hook Resolution Priority

Title: Hook Resolution and Loading Strategy

```mermaid
graph TB
    Start["_call_load_hooks(paramfiles)"]
    
    Start --> CheckCustom{"Custom hook in<br/>self.custom_hooks?"}
    
    CheckCustom -->|Yes| UseCustom["Execute custom_hooks[name]<br/>(obj, loadpath)"]
    CheckCustom -->|No| CheckTransfer{"Default transfer hook in<br/>DEFAULT_TRANSFER_HOOKS?"}
    
    CheckTransfer -->|Yes| UseTransfer["Execute transfer hook<br/>torch_parameter_transfer<br/>(non-strict load)"]
    CheckTransfer -->|No| CheckLoad{"Default load hook in<br/>DEFAULT_LOAD_HOOKS?"}
    
    CheckLoad -->|Yes| UseLoad["Execute load hook<br/>torch_recovery<br/>(strict load)"]
    CheckLoad -->|No| RaiseError["Raise RuntimeError:<br/>No hook found"]
    
    UseCustom --> Done["Continue to next loadable"]
    UseTransfer --> Done
    UseLoad --> Done
    RaiseError --> End["Abort"]
    Done --> End
```

**Sources:** [speechbrain/utils/parameter_transfer.py:323-350](), [speechbrain/utils/checkpoints.py:157-284]()

### Default Hook Registries

SpeechBrain provides global registries for loading hooks [speechbrain/utils/checkpoints.py:258-284]():
- `DEFAULT_TRANSFER_HOOKS`: Maps classes to non-strict parameter transfer functions (`torch_parameter_transfer`) [speechbrain/utils/checkpoints.py:225-255]().
- `DEFAULT_LOAD_HOOKS`: Maps classes to strict parameter loading functions (`torch_recovery`) [speechbrain/utils/checkpoints.py:157-178]().

### Parameter Loading Behavior Comparison

| Aspect | `torch_parameter_transfer` (Transfer Hook) | `torch_recovery` (Load Hook) |
|--------|-------------------------------------------|------------------------------|
| **Strictness** | Non-strict (`strict=False`) | Strict (`strict=True`) |
| **Missing Keys** | Logs warning, continues | Raises error |
| **Unexpected Keys** | Logs warning, continues | Raises error |
| **Use Case** | Pretrained model adaptation, partial loading | Exact checkpoint recovery |
| **Typical Usage** | Transfer learning, fine-tuning | Training resumption |

**Sources:** [speechbrain/utils/checkpoints.py:157-178](), [speechbrain/utils/checkpoints.py:225-255]()

### State Dict Preprocessing

Before loading, state dictionaries pass through `hook_on_loading_state_dict_checkpoint()` [speechbrain/utils/checkpoints.py:133-155](), which applies compatibility transformations via `map_old_state_dict_weights()` [speechbrain/utils/checkpoints.py:90-130]() using `KEYS_MAPPING` [speechbrain/utils/checkpoints.py:84-87]().

**Sources:** [speechbrain/utils/checkpoints.py:84-155]()

---

## Multi-Source Fetching

The Pretrainer supports fetching from multiple heterogeneous sources simultaneously using `FetchSource` tuples [speechbrain/utils/fetching.py:43-50]() and `guess_source()` [speechbrain/utils/fetching.py:179-201]().

### Mixed Source Example

```python
from speechbrain.utils.fetching import FetchSource, FetchFrom
from speechbrain.utils.parameter_transfer import Pretrainer

pretrained_path_ASR = FetchSource(
    FetchFrom.LOCAL,
    "speechbrain/asr-crdnn-rnnlm-librispeech/model.ckpt"
)
pretrained_path_LM = FetchSource(
    FetchFrom.HUGGING_FACE,
    "speechbrain/asr-crdnn-rnnlm-librispeech/lm.ckpt"
)

pretrainer = Pretrainer(
    collect_in=save_folder,
    loadables={"model": model, "lm": lm_model},
    paths={"model": pretrained_path_ASR, "lm": pretrained_path_LM}
)
pretrainer.collect_files()
pretrainer.load_collected()
```

**Sources:** [speechbrain/utils/parameter_transfer.py:70-93](), [speechbrain/utils/fetching.py:31-50](), [tests/templates/fetching_ddp_dynbatch_finetuning/finetune.yaml:228-261]()

---

## Advanced Features

### Conditional Loading

The `conditions` parameter evaluates flags via `is_loadable()` to conditionally load modules [speechbrain/utils/parameter_transfer.py:142-152](), [speechbrain/utils/parameter_transfer.py:277-297]().

### Custom Loading Hooks

Classes can register custom saving, loading, and transfer methods using decorators (`@mark_as_saver`, `@mark_as_loader`, `@mark_as_transfer`, `@register_checkpoint_hooks`) [speechbrain/utils/checkpoints.py:304-459](), or they can be supplied directly via `custom_hooks` at initialization [speechbrain/utils/parameter_transfer.py:128-140]().

**Sources:** [speechbrain/utils/parameter_transfer.py:128-152](), [speechbrain/utils/checkpoints.py:304-459]()

---

## API Reference Summary

### Pretrainer Class

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `__init__` | `collect_in`, `loadables`, `paths`, `custom_hooks`, `conditions` | `Pretrainer` | Initialize pretrainer with loadables and sources |
| `collect_files` | `default_source`, `local_strategy`, `fetch_config` | `dict` | Fetch files from sources to `collect_in` |
| `load_collected` | None | None | Load fetched files into loadable objects |
| `add_loadables` | `loadables: dict` | None | Add loadables to existing mapping |
| `add_paths` | `paths: dict` | None | Add paths to existing mapping |
| `add_custom_hooks` | `custom_hooks: dict` | None | Add custom hooks to existing mapping |
| `add_conditions` | `conditions: dict` | None | Add conditions to existing mapping |
| `is_loadable` | `name: str` | `bool` | Check if loadable should be loaded based on condition |
| `split_path` | `path: str` | `(source, filename)` | Split path into source and filename components |
| `set_collect_in` | `path: Path` | None | Change the collection directory |

**Sources:** [speechbrain/utils/parameter_transfer.py:33-350]()

---

# Page: Distributed Training and Optimization

# Distributed Training and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/_apidoc_templates/module.rst](docs/_apidoc_templates/module.rst)
- [docs/_apidoc_templates/package.rst](docs/_apidoc_templates/package.rst)
- [docs/multigpu.md](docs/multigpu.md)
- [pyproject.toml](pyproject.toml)
- [recipes/LibriSpeech/ASR/CTC/hparams/train_sb_BEST-RQ.yaml](recipes/LibriSpeech/ASR/CTC/hparams/train_sb_BEST-RQ.yaml)
- [recipes/LibriSpeech/ASR/CTC/train_with_bestrq.py](recipes/LibriSpeech/ASR/CTC/train_with_bestrq.py)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/README.md](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/README.md)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/hparams/BEST-RQ.yaml](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/hparams/BEST-RQ.yaml)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/librispeech_prepare.py](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/librispeech_prepare.py)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/train.py](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/train.py)
- [recipes/VoxCeleb/SpeakerRec/extract_speaker_embeddings.py](recipes/VoxCeleb/SpeakerRec/extract_speaker_embeddings.py)
- [speechbrain/decoders/scorer.py](speechbrain/decoders/scorer.py)
- [speechbrain/lobes/models/BESTRQ.py](speechbrain/lobes/models/BESTRQ.py)
- [speechbrain/lobes/models/transformer/Branchformer.py](speechbrain/lobes/models/transformer/Branchformer.py)
- [speechbrain/lobes/models/wav2vec.py](speechbrain/lobes/models/wav2vec.py)
- [speechbrain/nnet/hypermixing.py](speechbrain/nnet/hypermixing.py)
- [speechbrain/nnet/quantisers.py](speechbrain/nnet/quantisers.py)
- [speechbrain/utils/autocast.py](speechbrain/utils/autocast.py)
- [speechbrain/utils/distributed.py](speechbrain/utils/distributed.py)
- [speechbrain/utils/seed.py](speechbrain/utils/seed.py)
- [speechbrain/utils/torch_audio_backend.py](speechbrain/utils/torch_audio_backend.py)
- [tests/unittests/test_autocast.py](tests/unittests/test_autocast.py)
- [tests/unittests/test_distributed.py](tests/unittests/test_distributed.py)
- [tests/unittests/test_seed.py](tests/unittests/test_seed.py)

</details>



## Purpose and Scope

This page covers SpeechBrain's support for distributed training and optimization techniques that enable efficient multi-GPU training, reproducibility, and memory optimization. Topics include:

- **Distributed Data Parallel (DDP)** training for multi-GPU and multi-node setups using `speechbrain.utils.distributed`
- **Global seeding and reproducibility** via `speechbrain.utils.seed.seed_everything`
- **Gradient accumulation** for simulating larger batch sizes
- **Mixed-precision training** and autocast abstractions via `speechbrain.utils.autocast`
- **Optimizer configuration** including multiple optimizers and gradient management
- **Distributed data loading** with samplers and synchronization

For information about the Brain training loop itself, see [Brain Training Loop](#2.1). For checkpointing strategies, see [Checkpointing and Recovery](#2.2).

Sources: `[speechbrain/core.py:275-434](), [speechbrain/utils/distributed.py:1-211](), [speechbrain/utils/seed.py:20-71]()`

---

## DDP Initialization and Launch Detection

SpeechBrain automatically detects whether training is launched in distributed mode by checking for the presence of `RANK` and `LOCAL_RANK` environment variables [speechbrain/core.py:275-288](). When using `torchrun` (PyTorch's distributed launcher), these are set automatically.

### Launch Methods

| Backend | Launch Command | Use Case |
|---------|----------------|----------|
| **DDP** (Recommended) | `torchrun --nproc_per_node=N script.py` | Multi-GPU, multi-node training |
| **DataParallel** | `python script.py --data_parallel_backend=True` | Single-node only (deprecated) |

[speechbrain/core.py:275-288]() detects the launch mode:

```python
# Assume `torchrun` was used if `RANK` and `LOCAL_RANK` are set
self.distributed_launch = (
    os.environ.get("RANK") is not None
    and os.environ.get("LOCAL_RANK") is not None
)

if self.data_parallel_backend and self.distributed_launch:
    raise ValueError(
        "To use data_parallel backend, start your script with:\n\t"
        "python experiment.py hyperparams.yaml "
        "--data_parallel_backend=True\n"
        "To use DDP backend, start your script with:\n\t"
        "torchrun [args] experiment.py hyperparams.yaml"
    )
```

### DDP Process Group Initialization

Before training begins, the DDP process group must be initialized by calling `sb.utils.distributed.ddp_init_group()`:

```python
# In your training script
import speechbrain as sb

if __name__ == "__main__":
    hparams_file, run_opts, overrides = sb.parse_arguments(sys.argv[1:])
    sb.utils.distributed.ddp_init_group(run_opts)  # Initialize DDP
    # ... rest of training
```

The `Brain` class verifies this initialization at [speechbrain/core.py:416-434]().

Sources: `[speechbrain/core.py:275-434](), [speechbrain/utils/distributed.py:40-60]()`

---

## Distributed Training Architecture

```mermaid
graph TB
    subgraph "Main Process (Rank 0)"
        Main["main script"] --> DDPInit["speechbrain.utils.distributed.ddp_init_group()"]
        DDPInit --> Brain0["sb.core.Brain.__init__()"]
        Brain0 --> WrapDDP0["_wrap_distributed()"]
        WrapDDP0 --> Modules0["torch.nn.parallel.DistributedDataParallel"]
        Brain0 --> InitOpt0["init_optimizers()"]
        Brain0 --> Ckpt0["Checkpointer.save_checkpoint()"]
        Ckpt0 --> SaveMain["main_process_only decorator<br/>torch.save()"]
    end
    
    subgraph "Worker Process (Rank 1...N)"
        Worker["worker script"] --> DDPInit2["speechbrain.utils.distributed.ddp_init_group()"]
        DDPInit2 --> Brain1["sb.core.Brain.__init__()"]
        Brain1 --> WrapDDP1["_wrap_distributed()"]
        WrapDDP1 --> Modules1["torch.nn.parallel.DistributedDataParallel"]
        Brain1 --> InitOpt1["init_optimizers()"]
        Brain1 --> Ckpt1["Checkpointer.save_checkpoint()"]
        Ckpt1 --> NoSave["Returns None"]
    end
    
    subgraph "Synchronization Points"
        SaveMain --> Barrier1["speechbrain.utils.distributed.ddp_barrier()"]
        NoSave --> Barrier1
        Barrier1 --> Resume["All processes continue"]
    end
    
    DDPInit -.->|"torch.distributed<br/>init_process_group()"| ProcGroup["Process Group"]
    DDPInit2 -.->|"joins"| ProcGroup
    
    Modules0 -.->|"synchronized<br/>gradients"| ProcGroup
    Modules1 -.->|"synchronized<br/>gradients"| ProcGroup
```

**Diagram: DDP Training Architecture**

The diagram shows how the main process (rank 0) and worker processes coordinate. Key points:
- All processes initialize their own `Brain` instance with wrapped DDP modules
- Only the main process saves checkpoints (via `@main_process_only` decorator)
- Synchronization occurs at barriers to ensure consistent state

Sources: `[speechbrain/core.py:416-434, 740](), [speechbrain/utils/distributed.py:40-60](), [speechbrain/utils/checkpoints.py:207-234, 726-770]()`

---

## Seeding and Reproducibility

To ensure deterministic runs and proper multi-process gradient synchronization across nodes and ranks, SpeechBrain provides `seed_everything` in `speechbrain/utils/seed.py`.

### Implementation and Behavior

`seed_everything` sets seeds across `random`, `numpy` (if installed), and `torch` (including CUDA via `torch.cuda.manual_seed_all`), and records the global seed in `os.environ["SB_GLOBAL_SEED"]` [speechbrain/utils/seed.py:20-71]():

```python
def seed_everything(
    seed: int = 0, verbose: bool = True, deterministic: bool = False
) -> int:
    if not (min_seed_value <= seed <= max_seed_value):
        seed = min_seed_value

    if verbose:
        logger.info(f"Setting seed to {seed}")

    os.environ["SB_GLOBAL_SEED"] = str(seed)
    random.seed(seed)

    try:
        import numpy as np
        np.random.seed(seed)
    except ImportError:
        pass

    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)

    if deterministic:
        torch.use_deterministic_algorithms(True)
    return seed
```

> **NOTE on DDP Seeding:** All DDP processes receive the same seed. This ensures that parameter initialization and parameter states without `require_grad=True` remain identical across processes. Data samplers take care of offsetting indices or slicing data appropriately per rank.

Sources: `[speechbrain/utils/seed.py:20-71]()`

---

## Module Wrapping and Device Placement

### Device Selection

The `Brain` class automatically infers the device via `speechbrain.utils.distributed.infer_device()` [speechbrain/core.py:298-312]():

```python
# If device was not specified, then make best guess
if self.device is None:
    self.device = sb.utils.distributed.infer_device()

# Set device type based on device string
if self.device == "cpu":
    self.device_type = "cpu"
elif "cuda" in self.device:
    self.device_type = "cuda"
    torch.cuda.set_device(int(device_index))
```

### Module Wrapping Process

All modules are wrapped during `on_fit_start()` [speechbrain/core.py:728-747]():

```mermaid
graph LR
    OnFitStart["on_fit_start()"] --> Compile["_compile()<br/>JIT modules"]
    Compile --> WrapDist["_wrap_distributed()"]
    WrapDist --> CheckDDP{distributed_launch?}
    CheckDDP -->|Yes| DDPWrap["torch.nn.parallel<br/>.DistributedDataParallel"]
    CheckDDP -->|No| CheckDP{data_parallel_backend?}
    CheckDP -->|Yes| DPWrap["torch.nn.DataParallel"]
    CheckDP -->|No| NoWrap["modules unchanged"]
    DDPWrap --> InitOpt["init_optimizers()"]
    DPWrap --> InitOpt
    NoWrap --> InitOpt
```

**Diagram: Module Wrapping Pipeline**

The `_wrap_distributed()` method [speechbrain/core.py:1359-1426]() wraps modules with the appropriate parallel backend. The wrapping happens **after** JIT compilation but **before** optimizer initialization.

Sources: `[speechbrain/core.py:728-747, 1359-1426](), [speechbrain/utils/distributed.py:79-89]()`

---

## Distributed Data Loading

### Sampler Configuration

When training in DDP mode, the `Brain` class automatically configures distributed samplers to ensure each process sees different data [speechbrain/core.py:657-726]():

```mermaid
graph TD
    MakeDataloader["make_dataloader()"] --> CheckStage{Stage?}
    CheckStage -->|TRAIN| TrainLoader["_train_loader_specifics()"]
    CheckStage -->|VALID/TEST| DirectLoader["make_dataloader()"]
    
    TrainLoader --> CheckDDP{distributed_launch?}
    CheckDDP -->|No| CheckShuffle{shuffle=True?}
    CheckShuffle -->|Yes| ReprodSampler["ReproducibleRandomSampler"]
    CheckShuffle -->|No| NoSampler["No sampler"]
    
    CheckDDP -->|Yes| CheckIterable{IterableDataset?}
    CheckIterable -->|Yes| Warning["Log warning"]
    CheckIterable -->|No| CheckExisting{Has sampler?}
    
    CheckExisting -->|Yes| WrapperSampler["DistributedSamplerWrapper"]
    CheckExisting -->|No| CheckBatchSampler{Has batch_sampler?}
    
    CheckBatchSampler -->|Yes| WrapBatch["DistributedSamplerWrapper<br/>on batch_sampler"]
    CheckBatchSampler -->|No| DistSampler["DistributedSampler"]
    
    WrapperSampler --> SetEpoch["train_sampler.set_epoch()<br/>called each epoch"]
    WrapBatch --> SetEpoch
    DistSampler --> SetEpoch
```

**Diagram: Distributed Data Loading Setup**

| Component | Purpose | When Used |
|-----------|---------|-----------|
| `DistributedSampler` | Standard PyTorch distributed sampler | No custom sampler provided |
| `DistributedSamplerWrapper` | Wraps existing samplers for DDP | Custom sampler (e.g., `DynamicBatchSampler`) |
| `ReproducibleRandomSampler` | Reproducible shuffling for single-GPU | Not using DDP, shuffle=True |

### Epoch Synchronization

The `train_sampler` is stored and has `set_epoch()` called at the start of each epoch [speechbrain/core.py:671, 1105]() to ensure proper shuffling across distributed workers.

Sources: `[speechbrain/core.py:583-726]()`

---

## Optimizer Configuration and Initialization

### Initialization Process

Optimizers are initialized **after** module wrapping during `on_fit_start()` [speechbrain/core.py:749-778]():

```python
def init_optimizers(self):
    """Called during on_fit_start(), initialize optimizers
    after parameters are fully configured (e.g. DDP, jit).
    """
    all_params = self.modules.parameters()
    
    if self.opt_class is not None:
        if self.remove_vector_weight_decay:
            all_params = rm_vector_weight_decay(self.modules)
        
        self.optimizer = self.opt_class(all_params)
        self.optimizers_dict = {"opt_class": self.optimizer}
        
        if self.checkpointer is not None:
            self.checkpointer.add_recoverable("optimizer", self.optimizer)
```

### Multiple Optimizers

For advanced use cases requiring multiple optimizers (e.g., GAN training, different learning rates for different modules), override `init_optimizers()`:

```python
class CustomBrain(Brain):
    def init_optimizers(self):
        self.enc_optimizer = torch.optim.Adam(
            self.modules.encoder.parameters(), lr=0.001
        )
        self.dec_optimizer = torch.optim.SGD(
            self.modules.decoder.parameters(), lr=0.01
        )
        self.optimizers_dict = {
            "encoder_opt": self.enc_optimizer,
            "decoder_opt": self.dec_optimizer,
        }
        
        if self.checkpointer is not None:
            self.checkpointer.add_recoverable("encoder_opt", self.enc_optimizer)
            self.checkpointer.add_recoverable("decoder_opt", self.dec_optimizer)
```

### Weight Decay Handling

The `remove_vector_weight_decay` option [speechbrain/core.py:764-765]() applies weight decay only to matrix parameters (not biases or 1D parameters like layer norm weights):

```python
from speechbrain.utils.optimizers import rm_vector_weight_decay
all_params = rm_vector_weight_decay(self.modules)
```

Sources: `[speechbrain/core.py:749-778]()`

---

## Gradient Accumulation

Gradient accumulation simulates larger batch sizes by accumulating gradients over multiple forward/backward passes before updating parameters.

### Configuration

Set the `grad_accumulation_factor` in hyperparameters:

```yaml
grad_accumulation_factor: 4  # Accumulate over 4 batches
```

### Implementation Flow

```mermaid
graph TD
    FitBatch["fit_batch(batch)"] --> CalcStep["should_step = <br/>(step % grad_accumulation_factor) == 0"]
    CalcStep --> OnStart["on_fit_batch_start(batch, should_step)"]
    OnStart --> NoSync["no_sync(not should_step)"]
    
    NoSync --> Forward["compute_forward()"]
    Forward --> Loss["compute_objectives()"]
    Loss --> Scale["scaled_loss = scaler.scale(<br/>loss / grad_accumulation_factor)"]
    Scale --> Backward["scaled_loss.backward()"]
    
    Backward --> CheckStep{should_step?}
    CheckStep -->|Yes| OptStep["optimizers_step()"]
    CheckStep -->|No| SkipStep["Skip optimizer step"]
    
    OptStep --> Unscale["scaler.unscale_(opt)"]
    Unscale --> ClipGrad["torch.nn.utils.clip_grad_norm_()"]
    ClipGrad --> StepOpt["optimizer.step()"]
    StepOpt --> UpdateScaler["scaler.update()"]
    UpdateScaler --> ZeroGrad["optimizer.zero_grad()"]
    
    SkipStep --> OnEnd["on_fit_batch_end()"]
    ZeroGrad --> OnEnd
```

**Diagram: Gradient Accumulation and Optimizer Step Flow**

1. **Calculate step condition**: `should_step = (self.step % self.grad_accumulation_factor) == 0`
2. **Context manager `no_sync()`**: When `should_step=False`, prevents DDP from synchronizing gradients across processes.
3. **Loss scaling**: Divides loss by `grad_accumulation_factor` to maintain correct gradient magnitudes.
4. **Conditional step**: Only calls `optimizers_step()` every N batches.

Sources: `[speechbrain/core.py:814-853, 1328-1346]()`

---

## Mixed-Precision Training and Autocast

SpeechBrain implements Automatic Mixed Precision (AMP) using `speechbrain.utils.autocast.AMPConfig` and `speechbrain.utils.autocast.TorchAutocast`.

### Configuration Options

| Option | Values | Description |
|--------|--------|-------------|
| `precision` | `fp32`, `fp16`, `bf16` | Training precision |
| `eval_precision` | `fp32`, `fp16`, `bf16` | Evaluation precision |

```yaml
precision: fp16          # Use FP16 for training
eval_precision: fp32     # Use FP32 for evaluation
```

### Components

```mermaid
graph TB
    subgraph "AMPConfig & Autocast Initialization"
        AMPConf["AMPConfig.from_name(precision)"] --> CreateTorchAutocast["TorchAutocast(device_type, dtype)"]
        CreateTorchAutocast --> TrainCtx["self.training_ctx"]
        CreateTorchAutocast --> EvalCtx["self.evaluation_ctx"]
    end
    
    subgraph "Execution Flow"
        FitBatch["fit_batch()"] --> WithTrain["with self.training_ctx:"]
        WithTrain --> Fwd["compute_forward()"]
        Fwd --> Loss["compute_objectives()"]
        Loss --> Scaler["torch.GradScaler.scale(loss)"]
    end
```

**Diagram: Mixed Precision Autocast Architecture**

### AMPConfig and TorchAutocast Implementation

`AMPConfig` parses string specifications (`fp32`, `fp16`, `bf16`) into PyTorch dtypes [speechbrain/utils/autocast.py:17-54]():

```python
@dataclass
class AMPConfig:
    dtype: torch.dtype

    @classmethod
    def from_name(self, name):
        if name is None or name == "fp32":
            return AMPConfig(torch.float32)
        elif name == "fp16":
            return AMPConfig(torch.float16)
        elif name == "bf16":
            return AMPConfig(torch.bfloat16)
        else:
            raise ValueError(f"Specified autocast mode ({name}) incorrect.")
```

`TorchAutocast` wraps `torch.autocast` conditionally when non-float32 dtypes are requested [speechbrain/utils/autocast.py:56-82]():

```python
class TorchAutocast:
    def __init__(self, *args, **kwargs):
        enabled = kwargs.get("dtype", torch.float32) != torch.float32
        if enabled:
            self.context = torch.autocast(*args, **kwargs)
        else:
            self.context = nullcontext()
```

Sources: `[speechbrain/core.py:354-411](), [speechbrain/utils/autocast.py:17-132]()`

---

## Gradient Management and Step Execution

Gradient clipping, NaN/Inf checking, and losses validation occur sequentially during `optimizers_step()` [speechbrain/core.py:855-956]():

```mermaid
graph TD
    OptStep["optimizers_step()"] --> CheckLoss["check_loss_isfinite()"]
    CheckLoss --> UnscaleLoop["for opt in valid_optimizers:<br/>  scaler.unscale_(opt)"]
    UnscaleLoop --> ClipLoop["for opt in valid_optimizers:<br/>  clip_grad_norm_(...)"]
    ClipLoop --> CheckFinite{skip_nonfinite_grads?}
    CheckFinite -->|Yes| CheckGrads["check_gradients()<br/>set NaN/Inf grads to None"]
    CheckFinite -->|No| StepLoop
    CheckGrads --> StepLoop["for opt in valid_optimizers:<br/>  scaler.step(opt)"]
    StepLoop --> Update["scaler.update()"]
    Update --> ZeroGrad["zero_grad()"]
```

**Diagram: Optimizer Step and Gradient Validation Sequence**

Sources: `[speechbrain/core.py:855-956]()`

---

## Checkpointing in Distributed Training

In DDP mode, only the main process (rank 0) writes checkpoint meta-files and parameters to disk, while worker processes synchronize via barriers and broadcasting [speechbrain/utils/checkpoints.py:726-770]().

### Multi-Node Separate Filesystems

When running across nodes with separate filesystems, `run_once_per_node` [speechbrain/utils/distributed.py:157-211]() and `convert_torch_save_hooks_to_once_per_node()` [docs/multigpu.md:123-132]() ensure that files are saved locally on each node primary process (`LOCAL_RANK == 0`):

```python
def run_once_per_node(
    func,
    args=None,
    kwargs=None,
    post_func=None,
    post_args=None,
    post_kwargs=None,
    run_post_on_all=False,
):
    ...
```

Sources: `[speechbrain/utils/distributed.py:157-211](), [speechbrain/utils/checkpoints.py:726-770](), [docs/multigpu.md:123-132]()`

---

## Complete Training Configuration Example

```yaml
seed: 2602
__set_seed: !apply:speechbrain.utils.seed_everything [!ref <seed>]

number_of_epochs: 100
batch_size: 16
grad_accumulation_factor: 4
precision: fp16
eval_precision: fp32
max_grad_norm: 5.0
skip_nonfinite_grads: True

opt_class: !name:torch.optim.AdamW
    lr: 0.001
    weight_decay: 0.01

remove_vector_weight_decay: True

checkpointer: !new:speechbrain.utils.checkpoints.Checkpointer
    checkpoints_dir: !ref <save_folder>
    recoverables:
        model: !ref <model>
        counter: !ref <epoch_counter>
```

Launch with DDP:
```bash
torchrun --nproc_per_node=4 train.py config.yaml
```

Sources: `[tests/templates/fetching_ddp_dynbatch_finetuning/finetune.yaml](), [speechbrain/utils/seed.py:20-71]()`

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/basics/data-loading-pipeline.ipynb](docs/tutorials/basics/data-loading-pipeline.ipynb)
- [recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml](recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml)
- [speechbrain/dataio/dataio.py](speechbrain/dataio/dataio.py)
- [speechbrain/dataio/dataset.py](speechbrain/dataio/dataset.py)
- [speechbrain/dataio/legacy.py](speechbrain/dataio/legacy.py)
- [speechbrain/integrations/hdf5/README.md](speechbrain/integrations/hdf5/README.md)
- [speechbrain/integrations/hdf5/__init__.py](speechbrain/integrations/hdf5/__init__.py)
- [speechbrain/integrations/hdf5/cached_item.py](speechbrain/integrations/hdf5/cached_item.py)
- [speechbrain/integrations/tests/test_cached_item.py](speechbrain/integrations/tests/test_cached_item.py)
- [speechbrain/lobes/models/fairseq_wav2vec.py](speechbrain/lobes/models/fairseq_wav2vec.py)
- [speechbrain/tokenizers/SentencePiece.py](speechbrain/tokenizers/SentencePiece.py)
- [speechbrain/utils/bleu.py](speechbrain/utils/bleu.py)
- [speechbrain/utils/data_pipeline.py](speechbrain/utils/data_pipeline.py)
- [speechbrain/utils/depgraph.py](speechbrain/utils/depgraph.py)
- [speechbrain/utils/edit_distance.py](speechbrain/utils/edit_distance.py)
- [speechbrain/utils/metric_stats.py](speechbrain/utils/metric_stats.py)
- [speechbrain/utils/train_logger.py](speechbrain/utils/train_logger.py)
- [templates/hyperparameter_optimization_speaker_id/train.yaml](templates/hyperparameter_optimization_speaker_id/train.yaml)
- [templates/speaker_id/train.py](templates/speaker_id/train.py)
- [templates/speaker_id/train.yaml](templates/speaker_id/train.yaml)
- [tests/unittests/test_data_pipeline.py](tests/unittests/test_data_pipeline.py)
- [tests/unittests/test_dependency_graph.py](tests/unittests/test_dependency_graph.py)
- [tests/unittests/test_g2p.py](tests/unittests/test_g2p.py)
- [tests/unittests/test_metrics.py](tests/unittests/test_metrics.py)
- [tests/unittests/test_tokenizer.py](tests/unittests/test_tokenizer.py)
- [tools/compute_wer.py](tools/compute_wer.py)

</details>



## Purpose and Scope

This document describes the complete data processing pipeline in SpeechBrain, covering the flow of data from raw annotations to model-ready tensors. The pipeline encompasses five major domains: dynamic data loading and sampling, audio feature extraction, loss functions and evaluation metrics, data augmentation techniques, and signal processing utilities.

As a parent page, this document provides a high-level overview. For detailed technical specifications, refer to the child pages:
- Dynamic data loading, `DynamicItemDataset`, and sampling strategies: see [Dynamic Data Loading and Sampling](#3.1)
- Audio feature extraction, spectral transforms, and normalization: see [Feature Extraction](#3.2)
- Loss functions and statistical metric evaluators: see [Loss Functions and Metrics](#3.3)
- Waveform and spectral data augmentation: see [Data Augmentation](#3.4)
- Multi-microphone signal processing, beamforming, and diarization: see [Signal Processing and Multi-Microphone](#3.5)

For information about how the data pipeline integrates with the training infrastructure, see [Brain Training Loop](#2.1).

Sources: [speechbrain/dataio/dataset.py:24-184](), [speechbrain/utils/data_pipeline.py:1-25]()

## Pipeline Architecture

```mermaid
graph TB
    subgraph "CodeEntitySpace [speechbrain.dataio]"
        CSV["load_data_csv<br/>speechbrain/dataio/dataio.py"]
        DynamicDS["DynamicItemDataset<br/>speechbrain/dataio/dataset.py"]
        Pipeline["DataPipeline<br/>speechbrain/utils/data_pipeline.py"]
        DynBatch["DynamicBatchSampler<br/>speechbrain/dataio/sampler.py"]
        DataLoader["SaveableDataLoader<br/>speechbrain/dataio/dataloader.py"]
        
        CSV --> DynamicDS
        DynamicDS --> Pipeline
        Pipeline --> DynBatch
        DynBatch --> DataLoader
    end
    
    subgraph "CodeEntitySpace [speechbrain.processing & augment]"
        Augmenter["Augmentation.Compose"]
        STFT["STFT<br/>speechbrain/processing/features.py"]
        Filterbank["Filterbank<br/>speechbrain/processing/features.py"]
        InputNorm["InputNormalization<br/>speechbrain/processing/features.py"]
        
        DataLoader --> Augmenter
        Augmenter --> STFT
        STFT --> Filterbank
        Filterbank --> InputNorm
    end
    
    subgraph "CodeEntitySpace [speechbrain.nnet]"
        Model["Neural Network Model"]
        CTCLoss["ctc_loss<br/>speechbrain/nnet/losses.py"]
        PITWrapper["PitWrapper<br/>speechbrain/nnet/losses.py"]
        
        InputNorm --> Model
        Model --> CTCLoss
        Model --> PITWrapper
    end
```

**Diagram: End-to-End Data Pipeline Flow Bridging Natural Language and Code Entities**

Sources: [speechbrain/dataio/dataset.py:24-184](), [speechbrain/utils/data_pipeline.py:1-25](), [speechbrain/processing/features.py:58-760](), [speechbrain/nnet/losses.py:30-654]()

---

## 3.1. Dynamic Data Loading and Sampling

SpeechBrain uses a lazy-loading dataset architecture centered around `DynamicItemDataset` [speechbrain/dataio/dataset.py:24-184]() and `DataPipeline` [speechbrain/utils/data_pipeline.py:1-25](). Rather than loading entire audio files and performing static preprocessing upfront, data points are parsed dynamically using dependency graphs (`DependencyGraph`) managed via `@takes` and `@provides` decorators [speechbrain/utils/data_pipeline.py:47-154](). 

Batching is optimized via `DynamicBatchSampler` [speechbrain/dataio/sampler.py:321-820](), which groups variable-length sequences into discrete length buckets to minimize padding overhead during collation with `PaddedBatch` [speechbrain/dataio/batch.py]().

For detailed documentation, see [Dynamic Data Loading and Sampling](#3.1).

Sources: [speechbrain/dataio/dataset.py:24-184](), [speechbrain/utils/data_pipeline.py:1-25](), [speechbrain/dataio/sampler.py:321-820]()

---

## 3.2. Feature Extraction

The feature extraction subsystem transforms raw audio waveforms into model-ready time-frequency representations. Implemented in `speechbrain/processing/features.py` [speechbrain/processing/features.py:1-1300](), this module provides modular PyTorch layers for:
- Short-Time Fourier Transform (`STFT`) [speechbrain/processing/features.py:58-200]()
- Mel-scale filterbanks (`Filterbank`) [speechbrain/processing/features.py:381-760]()
- Discrete Cosine Transform (`DCT`) [speechbrain/processing/features.py:762-850]() for MFCC extraction
- First and second temporal derivatives (`Deltas`) [speechbrain/processing/features.py:1153-1250]()
- Context window stacking (`ContextWindow`)
- Adaptive feature normalization (`InputNormalization`) [speechbrain/processing/features.py:880-1150]() operating at sentence, batch, or global scope.

For detailed documentation, see [Feature Extraction](#3.2).

Sources: [speechbrain/processing/features.py:58-1250]()

---

## 3.3. Loss Functions and Metrics

SpeechBrain provides a comprehensive collection of task-specific loss functions and evaluation utilities:
- **Loss Functions**: Includes connectionist temporal classification (`ctc_loss`) [speechbrain/nnet/losses.py:254-308](), RNN-Transducer loss (`transducer_loss`) [speechbrain/nnet/losses.py:30-104](), Permutation Invariant Training (`PitWrapper`) [speechbrain/nnet/losses.py:106-252](), negative log-likelihood (`nll_loss`) [speechbrain/nnet/losses.py:430-490](), and signal enhancement metrics like SI-SNR and STOI.
- **Metrics and Statistics**: The `MetricStats` class [speechbrain/utils/metric_stats.py:31-70]() tracks running averages, minimums, and maximums across evaluation utterances. Specialized error rate utilities compute Word/Character Error Rate (WER/CER) [speechbrain/utils/edit_distance.py:27-77](), Diarization Error Rate (DER), and BLEU scores, accompanied by training loggers (`FileTrainLogger`, `TensorboardLogger`, `WandBLogger`) [speechbrain/utils/train_logger.py]().

For detailed documentation, see [Loss Functions and Metrics](#3.3).

Sources: [speechbrain/nnet/losses.py:30-490](), [speechbrain/utils/metric_stats.py:31-171](), [speechbrain/utils/train_logger.py:18-184]()

---

## 3.4. Data Augmentation

To improve model generalization and robustness against noise and acoustic variability, SpeechBrain offers the `Augmenter` framework and time/frequency-domain augmentation modules located in `speechbrain/augment/time_domain.py`:
- **Time-Domain Augmentation**: `SpeedPerturb` (time-stretching via torchaudio) [speechbrain/augment/time_domain.py:313-420](), `AddNoise` (background noise mixing at specified SNR) [speechbrain/augment/time_domain.py:32-180](), `AddReverb` (room impulse response convolution) [speechbrain/augment/time_domain.py:183-310](), and `DropChunk` (zeroing out temporal segments) [speechbrain/augment/time_domain.py:533-680]().
- **Frequency-Domain Augmentation**: `DropFreq` (notch filtering across frequency bands) [speechbrain/augment/time_domain.py:423-530]().

For detailed documentation, see [Data Augmentation](#3.4).

Sources: [speechbrain/augment/time_domain.py:32-680]()

---

## 3.5. Signal Processing and Multi-Microphone

The `speechbrain/processing` package houses foundational Digital Signal Processing (DSP) and multi-microphone utilities designed for complex acoustic environments:
- Multi-microphone beamforming algorithms (e.g., MVDR, Delay-and-Sum)
- Speech decomposition, Non-Negative Matrix Factorization (NMF)
- Statistical feature projections including Linear Discriminant Analysis (LDA) and Probabilistic Linear Discriminant Analysis (PLDA)
- Speaker diarization utilities and RTTM segmentation helpers.

For detailed documentation, see [Signal Processing and Multi-Microphone](#3.5).

Sources: [speechbrain/processing/](), [speechbrain/utils/metric_stats.py:31-171]()

---

# Page: Dynamic Data Loading and Sampling

# Dynamic Data Loading and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/basics/data-loading-pipeline.ipynb](docs/tutorials/basics/data-loading-pipeline.ipynb)
- [recipes/UrbanSound8k/SoundClassification/train.py](recipes/UrbanSound8k/SoundClassification/train.py)
- [recipes/UrbanSound8k/urbansound8k_prepare.py](recipes/UrbanSound8k/urbansound8k_prepare.py)
- [speechbrain/dataio/batch.py](speechbrain/dataio/batch.py)
- [speechbrain/dataio/dataloader.py](speechbrain/dataio/dataloader.py)
- [speechbrain/dataio/encoder.py](speechbrain/dataio/encoder.py)
- [speechbrain/dataio/iterators.py](speechbrain/dataio/iterators.py)
- [speechbrain/dataio/sampler.py](speechbrain/dataio/sampler.py)
- [speechbrain/dataio/wer.py](speechbrain/dataio/wer.py)
- [speechbrain/decoders/ctc.py](speechbrain/decoders/ctc.py)
- [speechbrain/decoders/seq2seq.py](speechbrain/decoders/seq2seq.py)
- [speechbrain/integrations/hdf5/README.md](speechbrain/integrations/hdf5/README.md)
- [speechbrain/integrations/hdf5/__init__.py](speechbrain/integrations/hdf5/__init__.py)
- [speechbrain/integrations/hdf5/cached_item.py](speechbrain/integrations/hdf5/cached_item.py)
- [speechbrain/integrations/tests/test_cached_item.py](speechbrain/integrations/tests/test_cached_item.py)
- [speechbrain/utils/data_pipeline.py](speechbrain/utils/data_pipeline.py)
- [speechbrain/utils/depgraph.py](speechbrain/utils/depgraph.py)
- [speechbrain/utils/logger.py](speechbrain/utils/logger.py)
- [speechbrain/utils/profiling.py](speechbrain/utils/profiling.py)
- [speechbrain/utils/superpowers.py](speechbrain/utils/superpowers.py)
- [templates/hyperparameter_optimization_speaker_id/train.yaml](templates/hyperparameter_optimization_speaker_id/train.yaml)
- [templates/speaker_id/train.py](templates/speaker_id/train.py)
- [templates/speaker_id/train.yaml](templates/speaker_id/train.yaml)
- [tests/unittests/test_batching.py](tests/unittests/test_batching.py)
- [tests/unittests/test_categorical_encoder.py](tests/unittests/test_categorical_encoder.py)
- [tests/unittests/test_data_io.py](tests/unittests/test_data_io.py)
- [tests/unittests/test_data_pipeline.py](tests/unittests/test_data_pipeline.py)
- [tests/unittests/test_dataloader.py](tests/unittests/test_dataloader.py)
- [tests/unittests/test_dataset.py](tests/unittests/test_dataset.py)
- [tests/unittests/test_dependency_graph.py](tests/unittests/test_dependency_graph.py)
- [tests/unittests/test_samplers.py](tests/unittests/test_samplers.py)

</details>



## Purpose and Scope

This page documents SpeechBrain's data loading, pipeline execution, encoding, batching, and sampling infrastructure. This framework handles lazy loading via `DynamicItemDataset`, dependency-resolved transformations through `DataPipeline` and `DependencyGraph`, categorical mapping via `CategoricalEncoder`, reproducible and distributed sampling strategies, and stateful data loading via `SaveableDataLoader`.

---

## 1. DynamicItemDataset and ExtendedCSVDataset

The dataset layer in SpeechBrain centers around `DynamicItemDataset`, which wraps raw data items (such as entries from an `ExtendedCSVDataset` or Python dictionaries) and applies a collection of dynamic data transformation items on-the-fly during indexing.

- **Lazy Evaluation**: Items are computed only when accessed, avoiding memory bloat from pre-processing entire large corpora.
- **Dynamic Items**: Functions configured via `DataPipeline` evaluate requested keys dynamically (e.g., loading audio waveforms from disk, tokenizing text, applying augmentations).

**Sources:** [speechbrain/dataio/dataloader.py:42-46](), [speechbrain/dataio/sampler.py:28-28]()

---

## 2. DataPipeline and Dependency Graph (`depgraph`)

The `DataPipeline` class manages data transformations and resolves execution order using an underlying `DependencyGraph` (`speechbrain.utils.depgraph.DependencyGraph`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        DP["DataPipeline"]
        DI["DynamicItem"]
        GDI["GeneratorDynamicItem"]
        DG["DependencyGraph"]
    end
    
    subgraph "Execution Flow"
        Keys["Input Keys / Static Data"] --> DP
        DP --> DG
        DG --> DI
        DG --> GDI
        DI --> Output["Computed Dynamic Items"]
        GDI --> Output
    end

    style DP fill:#f0f0f0
    style DG fill:#f0f0f0
```

### Key Classes

- **`DataPipeline`**: Coordinates static keys, dynamic items, and output keys [speechbrain/utils/data_pipeline.py:7-25]().
- **`DynamicItem`**: Represents a functional data transformation wrapped with `.takes` and `.provides` metadata [speechbrain/utils/data_pipeline.py:47-104]().
- **`GeneratorDynamicItem`**: Supports multi-step stateful transformations (e.g., generating token lists first, then encoding them after vocabulary initialization) [speechbrain/utils/data_pipeline.py:106-154]().

**Sources:** [speechbrain/utils/data_pipeline.py:1-154](), [speechbrain/utils/data_depgraph:1-33]()

---

## 3. CategoricalEncoder

The `CategoricalEncoder` class maps discrete labels (e.g., speaker IDs, characters, tokens) to unique integers and vice-versa [speechbrain/dataio/encoder.py:33-140()].

```mermaid
graph LR
    subgraph "Code Entity Space"
        CE["CategoricalEncoder"]
        Lab2Ind["lab2ind (dict)"]
        Ind2Lab["ind2lab (dict)"]
        Unk["add_unk()"]
    end
    
    RawLabels["Iterable / Dataset Annotation"] --> CE
    CE --> Lab2Ind
    CE --> Ind2Lab
    Lab2Ind --> Encoded["Integer Tensors / Lists"]
    Ind2Lab --> Decoded["Original Labels"]
    Unk --> Lab2Ind
```

### Key Methods

- `update_from_iterable()`: Populates mappings from a standard Python iterable [speechbrain/dataio/encoder.py:169-187]().
- `update_from_didataset()`: Automatically extracts unique categorical labels from a `DynamicItemDataset` column [speechbrain/dataio/encoder.py:33-57]().
- `encode_sequence_torch()` / `decode_torch()`: Handles PyTorch tensor-based conversions efficiently [speechbrain/dataio/encoder.py:88-118]().

**Sources:** [speechbrain/dataio/encoder.py:33-187](), [tests/unittests/test_categorical_encoder.py:4-81]()

---

## 4. Reproducible Random and Weighted Sampling

PyTorch samplers are extended in SpeechBrain to guarantee reproducibility across training epochs and recovery checkpoints.

- **`ReproducibleRandomSampler`**: Extends PyTorch's `RandomSampler` using a controlled `torch.Generator` initialized via a base seed and the current epoch index [speechbrain/dataio/sampler.py:34-116]().
- **`ReproducibleWeightedRandomSampler`**: Provides reproducible weighted draws (useful for class balancing) [speechbrain/dataio/sampler.py:118-198]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        RRS["ReproducibleRandomSampler"]
        RWRS["ReproducibleWeightedRandomSampler"]
        Gen["torch.Generator"]
    end
    
    Seed["SB_GLOBAL_SEED + epoch"] --> Gen
    Gen --> RRS
    Gen --> RWRS
    RRS --> Indices["Deterministic Indices"]
    RWRS --> Indices
```

**Sources:** [speechbrain/dataio/sampler.py:34-198]()

---

## 5. Dynamic Batch Sampling

To optimize GPU utilization when handling variable-length speech sequences, `DynamicBatchSampler` groups examples into length-based buckets and batches them by cumulative sequence length (`max_batch_length`) rather than a fixed number of samples [speechbrain/dataio/sampler.py:200-205()].

- **Bucket Allocation**: Automatically or manually partitions dataset examples into quantile-based duration buckets.
- **Memory Control**: Enforces `max_batch_ex` as a hard upper limit on batch size to prevent OOM errors on extremely short samples [speechbrain/dataio/sampler.py:401-422()].

**Sources:** [speechbrain/dataio/sampler.py:200-205()]

---

## 6. Distributed Sampling

For multi-GPU training, SpeechBrain provides wrapper utilities to partition custom samplers across distributed nodes.

- **`DistributedSamplerWrapper`**: Wraps any sampler (such as `ReproducibleRandomSampler` or `DynamicBatchSampler`) to assign rank-specific data shards without breaking custom sampling order [speechbrain/dataio/dataloader.py:76-139()].

**Sources:** [speechbrain/dataio/dataloader.py:76-139()]

---

## 7. SaveableDataLoader and Batching

`SaveableDataLoader` extends PyTorch's `DataLoader` to support saving and restoring data loading states mid-epoch [speechbrain/dataio/dataloader.py:1-36()].

```mermaid
graph TB
    subgraph "Code Entity Space"
        SDL["SaveableDataLoader"]
        MakeDL["make_dataloader"]
        PB["PaddedBatch"]
    end
    
    Dataset["DynamicItemDataset"] --> MakeDL
    MakeDL --> SDL
    SDL --> PB
    SDL --> Checkpointer["Checkpointer Integration"]
```

### Key Functions

- `make_dataloader()`: Automatically configures default collation (`PaddedBatch` for dictionaries yielded by `DynamicItemDataset`) and sets up reproducible samplers when `shuffle=True` [speechbrain/dataio/dataloader.py:142-196()].

**Sources:** [speechbrain/dataio/dataloader.py:1-196()], [tests/unittests/test_dataloader.py:5-25]()

---

## 8. ConcatDatasetBatchSampler

When training on multi-source data (e.g., combining clean speech with noisy augmented datasets), `ConcatDatasetBatchSampler` draws exact proportions of batches from multiple concatenated sub-datasets simultaneously [speechbrain/dataio/sampler.py:200-205()].

**Sources:** [speechbrain/dataio/sampler.py:200-205()]

---

## 9. Complete Data Loading Flow and Performance Considerations

The data loading pipeline ties datasets, pipelines, encoders, samplers, and dataloaders together into an integrated flow managed by the `Brain` training loop.

```mermaid
graph TB
    subgraph "Data Loading Stack"
        CSV["ExtendedCSVDataset / Raw Data"] --> DID["DynamicItemDataset"]
        DID --> DP["DataPipeline & DependencyGraph"]
        DP --> CE["CategoricalEncoder"]
        CE --> DBS["DynamicBatchSampler / ReproducibleRandomSampler"]
        DBS --> DSW["DistributedSamplerWrapper (if DDP)"]
        DSW --> SDL["SaveableDataLoader"]
        SDL --> PB["PaddedBatch Collator"]
        PB --> Brain["Brain Training Loop"]
    end
```

### Performance Best Practices
- **Bucket Count**: Use 10 to 20 buckets for `DynamicBatchSampler` to balance length-based padding efficiency against stochastic shuffling [speechbrain/dataio/sampler.py:401-422()].
- **Worker Processes**: Set `num_workers > 0` in `SaveableDataLoader` to parallelize disk I/O and dynamic pipeline transformations [speechbrain/dataio/dataloader.py:1-36()].

**Sources:** [speechbrain/dataio/dataloader.py:1-196()], [speechbrain/dataio/sampler.py:34-205()], [speechbrain/utils/data_pipeline.py:1-104]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/nn/using-wav2vec-2.0-hubert-wavlm-and-whisper-from-huggingface-with-speechbrain.ipynb](docs/tutorials/nn/using-wav2vec-2.0-hubert-wavlm-and-whisper-from-huggingface-with-speechbrain.ipynb)
- [docs/tutorials/preprocessing/environmental-corruption.ipynb](docs/tutorials/preprocessing/environmental-corruption.ipynb)
- [docs/tutorials/preprocessing/fourier-transform-and-spectrograms.ipynb](docs/tutorials/preprocessing/fourier-transform-and-spectrograms.ipynb)
- [docs/tutorials/preprocessing/multi-microphone-beamforming.ipynb](docs/tutorials/preprocessing/multi-microphone-beamforming.ipynb)
- [docs/tutorials/preprocessing/speech-features.ipynb](docs/tutorials/preprocessing/speech-features.ipynb)
- [docs/tutorials/preprocessing/voice-analysis.ipynb](docs/tutorials/preprocessing/voice-analysis.ipynb)
- [docs/tutorials/tasks/speech-enhancement-from-scratch.ipynb](docs/tutorials/tasks/speech-enhancement-from-scratch.ipynb)
- [speechbrain/lobes/features.py](speechbrain/lobes/features.py)
- [speechbrain/nnet/activations.py](speechbrain/nnet/activations.py)
- [speechbrain/nnet/autoencoders.py](speechbrain/nnet/autoencoders.py)
- [speechbrain/nnet/loss/guidedattn_loss.py](speechbrain/nnet/loss/guidedattn_loss.py)
- [speechbrain/nnet/losses.py](speechbrain/nnet/losses.py)
- [speechbrain/nnet/utils.py](speechbrain/nnet/utils.py)
- [speechbrain/processing/features.py](speechbrain/processing/features.py)
- [speechbrain/processing/vocal_features.py](speechbrain/processing/vocal_features.py)
- [tests/unittests/test_features.py](tests/unittests/test_features.py)
- [tests/unittests/test_input_norm.py](tests/unittests/test_input_norm.py)
- [tests/unittests/test_losses.py](tests/unittests/test_losses.py)
- [tests/unittests/test_voice_analysis.py](tests/unittests/test_voice_analysis.py)

</details>



## Purpose and Scope

This page covers audio feature extraction modules in SpeechBrain - the components that transform raw waveforms into acoustic feature representations suitable for neural network input. For information about data loading and augmentation, see [Data Augmentation](#3.4). For loss functions and metrics used during training, see [Loss Functions and Metrics](#3.3).

Sources: [speechbrain/processing/features.py:1-37](), [speechbrain/lobes/features.py:1-8](), [speechbrain/processing/vocal_features.py:1-10]()

## Architecture Overview

Feature extraction in SpeechBrain is organized into modular components in `speechbrain.processing.features` (low-level) and `speechbrain.lobes.features` (high-level pipelines):

**Layered Architecture: Low-Level to High-Level Components**

```mermaid
graph TB
    subgraph "Raw Audio Input"
        Waveform["torch.Tensor<br/>(batch, time)"]
    end
    
    subgraph "speechbrain.processing.features"
        STFT["STFT<br/>torch.nn.Module"]
        SpectralMag["spectral_magnitude()<br/>function"]
        Filterbank["Filterbank<br/>torch.nn.Module"]
        DCT["DCT<br/>torch.nn.Module"]
        Deltas["Deltas<br/>torch.nn.Module"]
        ContextWindow["ContextWindow<br/>torch.nn.Module"]
        InputNorm["InputNormalization<br/>torch.nn.Module"]
    end
    
    subgraph "speechbrain.lobes.features"
        Fbank["Fbank<br/>torch.nn.Module"]
        MFCC["MFCC<br/>torch.nn.Module"]
        Leaf["Leaf<br/>torch.nn.Module"]
        StreamWrapper["StreamingFeatureWrapper<br/>torch.nn.Module"]
    end
    
    subgraph "speechbrain.processing.vocal_features"
        AutocorrFeats["compute_autocorr_features()"]
        PeriodicFeats["compute_periodic_features()"]
        SpectralFeats["compute_spectral_features()"]
        GNE["compute_gne()"]
    end
    
    Waveform --> STFT
    STFT --> SpectralMag
    SpectralMag --> Filterbank
    Filterbank --> DCT
    Filterbank --> Deltas
    Deltas --> ContextWindow
    ContextWindow --> InputNorm
    
    Waveform --> Fbank
    Waveform --> MFCC
    Waveform --> Leaf
    Waveform --> AutocorrFeats
    
    Fbank --> InputNorm
    MFCC --> InputNorm
    Leaf --> InputNorm
    
    Fbank -.internally uses.-> STFT
    Fbank -.internally uses.-> Filterbank
    MFCC -.internally uses.-> STFT
    MFCC -.internally uses.-> Filterbank
    MFCC -.internally uses.-> DCT
```

Sources: [speechbrain/processing/features.py:1-1232](), [speechbrain/lobes/features.py:1-680]()

## Core Low-Level Components

### STFT (Short-Term Fourier Transform)

The `STFT` class converts time-domain waveforms to frequency-domain representations via the Short-Term Fourier Transform.

**Key Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `sample_rate` | Required | Sample rate in Hz (e.g., 16000) |
| `win_length` | 25 | Window length in milliseconds |
| `hop_length` | 10 | Hop length in milliseconds |
| `n_fft` | 400 | Number of FFT points |
| `window_fn` | `torch.hamming_window` | Window function |
| `center` | True | Center frames for t-th frame at t×hop_length |
| `onesided` | True | Return only positive frequencies |

**Forward Pass Architecture:**

```mermaid
graph LR
    Input["x: torch.Tensor<br/>(batch, time)<br/>or (batch, time, channels)"]
    ConvertMS["self.win_length = int(round(<br/>(sample_rate/1000)*win_length))"]
    Reshape["if 3D: reshape to<br/>(batch*channels, time)"]
    TorchSTFT["torch.stft(<br/>x, n_fft, hop_length,<br/>win_length, window,<br/>center, pad_mode)"]
    ViewReal["torch.view_as_real(<br/>complex → real/imag)"]
    ReshapeBack["Permute dimensions<br/>back to original"]
    Output["torch.Tensor<br/>(batch, time_frames, freq, 2)"]
    
    Input --> ConvertMS
    ConvertMS --> Reshape
    Reshape --> TorchSTFT
    TorchSTFT --> ViewReal
    ViewReal --> ReshapeBack
    ReshapeBack --> Output
```

**Implementation Details:**
- Constructor converts milliseconds to samples: `self.win_length = int(round((self.sample_rate / 1000.0) * self.win_length))` [speechbrain/processing/features.py:132-137]()
- Window created via `self.window = window_fn(self.win_length)` [speechbrain/processing/features.py:139]()
- Multi-channel reshaping logic: [speechbrain/processing/features.py:154-157]()
- Core STFT call: `torch.stft(x, self.n_fft, self.hop_length, self.win_length, self.window.to(x.device), ...)` [speechbrain/processing/features.py:159-170]()
- Output shape: `[batch, time_frames, n_fft//2+1, 2]` where last dimension is `[real, imaginary]`

Sources: [speechbrain/processing/features.py:58-200]()

---

### ISTFT (Inverse STFT)

The `ISTFT` class reconstructs time-domain waveforms from STFT spectrograms.

**Parameters:**
- `sample_rate`: Sample rate in Hz
- `win_length`, `hop_length`: Must match forward STFT
- `n_fft`: Can be inferred from input shape
- `epsilon`: Small value for numerical stability (default: 1e-12)

**Usage:**
```python
compute_stft = STFT(sample_rate=16000)
compute_istft = ISTFT(sample_rate=16000)
reconstructed = compute_istft(compute_stft(waveform), sig_length=16000)
```

Sources: [speechbrain/processing/features.py:202-341]()

---

### spectral_magnitude

The `spectral_magnitude` function converts complex STFT outputs to real-valued magnitudes.

**Parameters:**
- `stft`: Complex spectrogram tensor with shape `[..., 2]`
- `power`: Exponent for magnitude (0.5 for magnitude, 1.0 for power, 2.0 for energy)
- `log`: Apply logarithm to output
- `eps`: Small constant for numerical stability (default: 1e-14)

**Computation:**
```
magnitude = (real² + imag²)^power
if log:
    magnitude = log(magnitude + eps)
```

Sources: [speechbrain/processing/features.py:343-381]()

---

### Filterbank

The `Filterbank` class applies mel-scale or other filter banks to spectrograms, averaging frequency bins into perceptually-motivated bands.

**Key Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_mels` | 40 | Number of mel filters |
| `log_mel` | True | Apply logarithm to output |
| `filter_shape` | "triangular" | "triangular", "rectangular", or "gaussian" |
| `f_min` | 0 | Minimum frequency in Hz |
| `f_max` | 8000 | Maximum frequency in Hz |
| `sample_rate` | 16000 | Sample rate in Hz |
| `n_fft` | 400 | Number of FFT points |
| `freeze` | True | Whether filter parameters are trainable |

**Forward Pass and Filter Construction:**

```mermaid
graph TB
    subgraph "init_Filter_Design"
        MelLinspace["mel = torch.linspace(<br/>_to_mel(f_min),<br/>_to_mel(f_max),<br/>n_mels+2)"]
        ToHz["hz = _to_hz(mel)"]
        ComputeBands["self.band = hz[1:] - hz[:-1]<br/>self.f_central = hz[1:-1]"]
        FreqMatrix["self.all_freqs_mat = <br/>torch.linspace(0, sample_rate//2,<br/>n_stft).repeat(n_mels, 1)"]
    end
    
    subgraph "forward_Filter_Shape"
        SelectShape{"self.filter_shape"}
        Triangular["_triangular_filters(<br/>all_freqs, f_central, band)"]
        Rectangular["_rectangular_filters(<br/>all_freqs, f_central, band)"]
        Gaussian["_gaussian_filters(<br/>all_freqs, f_central, band)"]
    end
    
    subgraph "forward_Application"
        Matmul["fbanks = torch.matmul(<br/>spectrogram, fbank_matrix)"]
        CheckLog{"self.log_mel?"}
        AmplitudeToDB["fbanks = _amplitude_to_DB(<br/>fbanks)"]
    end
    
    MelLinspace --> ToHz
    ToHz --> ComputeBands
    ComputeBands --> FreqMatrix
    
    FreqMatrix --> SelectShape
    SelectShape -->|"triangular"| Triangular
    SelectShape -->|"rectangular"| Rectangular
    SelectShape -->|"gaussian"| Gaussian
    
    Triangular --> Matmul
    Rectangular --> Matmul
    Gaussian --> Matmul
    Matmul --> CheckLog
    CheckLog -->|True| AmplitudeToDB
    CheckLog -->|False| Output["Output fbanks"]
    AmplitudeToDB --> Output
```

**Key Methods:**
- `_to_mel(hz)`: Returns `2595 * math.log10(1 + hz / 700)` [speechbrain/processing/features.py:602]()
- `_to_hz(mel)`: Returns `700 * (10 ** (mel / 2595) - 1)` [speechbrain/processing/features.py:618]()
- `_triangular_filters()`: Creates triangular filter matrix [speechbrain/processing/features.py:620-647]()
- `_amplitude_to_DB()`: Converts to decibel scale with `top_db` clipping [speechbrain/processing/features.py:736-759]()

**Trainable Parameters (when `freeze=False`):**
- `self.f_central`: `torch.nn.Parameter` initialized from mel scale [speechbrain/processing/features.py:499-500]()
- `self.band`: `torch.nn.Parameter` for filter bandwidths [speechbrain/processing/features.py:502-504]()

Sources: [speechbrain/processing/features.py:381-760]()

---

### DCT (Discrete Cosine Transform)

The `DCT` class computes the discrete cosine transform, primarily used to produce MFCC coefficients from filterbank features.

**Parameters:**
- `input_size`: Number of input features (e.g., number of mel bins)
- `n_out`: Number of output coefficients (default: 20)
- `ortho_norm`: Use orthogonal normalization (default: True)

**DCT Matrix Construction:**
```
DCT[k, n] = cos(π / input_size * (n + 0.5) * k)
```

For orthogonal normalization:
- First coefficient scaled by `1/√2`
- All coefficients scaled by `√(2/input_size)`

Sources: [speechbrain/processing/features.py:764-838]()

---

### Deltas

The `Deltas` class computes time derivatives (velocity and acceleration) using a windowed regression approach.

**Parameters:**
- `input_size`: Expected feature dimension
- `window_length`: Number of frames for derivative estimation (default: 5)

**Forward Pass Implementation:**

```mermaid
graph LR
    Input["x: torch.Tensor<br/>(batch, time, features)"]
    Transpose1["x.transpose(1,2)<br/>.transpose(2,-1)"]
    Pad["F.pad(x, (self.n, self.n),<br/>mode='replicate')"]
    Conv1D["F.conv1d(x, self.kernel,<br/>groups=x.shape[1])"]
    Normalize["output / self.denom"]
    Transpose2["transpose(1,-1)<br/>.transpose(2,-1)"]
    Output["delta_coeff<br/>(batch, time, features)"]
    
    Input --> Transpose1
    Transpose1 --> Pad
    Pad --> Conv1D
    Conv1D --> Normalize
    Normalize --> Transpose2
    Transpose2 --> Output
```

**Initialization Details:**
- `self.n = (window_length - 1) // 2` [speechbrain/processing/features.py:859]()
- `self.denom = self.n * (self.n + 1) * (2 * self.n + 1) / 3` [speechbrain/processing/features.py:860]()
- Kernel: `torch.arange(-self.n, self.n + 1, dtype=torch.float32).repeat(input_size, 1, 1)` [speechbrain/processing/features.py:862-869]()

**Typical Usage Pattern:**
```python
compute_deltas = Deltas(input_size=20)
delta1 = compute_deltas(features)      # First derivative
delta2 = compute_deltas(delta1)        # Second derivative
combined = torch.cat([features, delta1, delta2], dim=-1)
```

Sources: [speechbrain/processing/features.py:838-908]()

---

### ContextWindow

The `ContextWindow` class concatenates neighboring time frames to provide temporal context.

**Parameters:**
- `left_frames`: Number of past frames to include (default: 5)
- `right_frames`: Number of future frames to include (default: 5)

**Operation:**

```mermaid
graph TB
    Input["Input Features<br/>(batch, time, features)"]
    Transpose["Transpose dimensions"]
    BuildKernel["Build Identity Kernel<br/>context_len × kernel_len"]
    Conv1D["1D Convolution<br/>Groups = features"]
    TransposeBack["Transpose back"]
    Output["Output Features<br/>(batch, time, features×context_len)"]
    
    Input --> Transpose
    Transpose --> Conv1D
    BuildKernel --> Conv1D
    Conv1D --> TransposeBack
    TransposeBack --> Output
```

**Implementation:**
- Uses efficient 1D convolution with identity kernel: [speechbrain/processing/features.py:981-986]()
- Output dimension: `input_features × (left_frames + right_frames + 1)`
- Proper edge handling with padding

Sources: [speechbrain/processing/features.py:912-997]()

## Input Normalization

### InputNormalization Class

The `InputNormalization` class provides flexible normalization strategies for stabilizing training.

**Normalization Types:**

| Type | Description | Statistics Scope | Use Case |
|------|-------------|------------------|----------|
| `"global"` | Running statistics across dataset | All training data | Default for most tasks |
| `"sentence"` | Per-utterance normalization | Single utterance | Variable recording conditions |
| `"batch"` | Per-batch normalization | Current batch | Similar to batch normalization |

**Key Parameters:**
- `norm_type`: Strategy selection ("global", "sentence", or "batch")
- `std_norm`: Normalize standard deviation (default: True)
- `update_until_epoch`: Epoch to freeze global statistics (default: 2)
- `avoid_padding_norm`: Exclude padding from statistics (default: False)
- `epsilon`: Numerical stability constant (default: 1e-10)
- `length_dim`: Dimension index for lengths (default: 1)

**Forward Pass with Epoch-Based Updates:**

```mermaid
graph TB
    Input["x: torch.Tensor<br/>lengths: torch.Tensor<br/>epoch: int"]
    CheckType{"self.norm_type"}
    
    subgraph "Global_Norm"
        CheckEpoch{"epoch <<br/>update_until_epoch?"}
        ComputeStats["count, mean, var =<br/>gaussian_statistics(x, dim, mask)"]
        UpdateStats["self.count, self.glob_mean,<br/>self.glob_std =<br/>mean_std_update(...)"]
        ApplyGlobal["x = (x - self.glob_mean)<br/>/ self.glob_std"]
    end
    
    subgraph "Sentence_Norm"
        ComputeSentence["mean = (x*mask).sum(dim)<br/>/ n_valid"]
        ApplySentence["x = (x - mean) / std"]
    end
    
    subgraph "Batch_Norm"
        ComputeBatch["gaussian_statistics(x,<br/>dim=(0,1), mask)"]
        ApplyBatch["x = (x - batch_mean)<br/>/ batch_std"]
    end
    
    Output["Normalized x"]
    
    Input --> CheckType
    CheckType -->|"global"| CheckEpoch
    CheckEpoch -->|Yes| ComputeStats
    ComputeStats --> UpdateStats
    UpdateStats --> ApplyGlobal
    CheckEpoch -->|No| ApplyGlobal
    ApplyGlobal --> Output
    
    CheckType -->|"sentence"| ComputeSentence
    ComputeSentence --> ApplySentence
    ApplySentence --> Output
    
    CheckType -->|"batch"| ComputeBatch
    ComputeBatch --> ApplyBatch
    ApplyBatch --> Output
```

**Key Functions:**

- `gaussian_statistics(x, dim, mask)`: Computes count, mean, variance over specified dimensions with masking [speechbrain/processing/features.py:1001-1052]()
- `mean_std_update(x, mask, dim, run_count, run_mean, run_std)`: Updates running statistics [speechbrain/processing/features.py:1055-1099]()
- `combine_gaussian_statistics_distributed(statistics)`: Synchronizes statistics across DDP processes using `ddp_all_reduce` [speechbrain/processing/features.py:1142-1187]()

**Checkpoint Hooks:**

Registered via `@register_checkpoint_hooks`:
- `@mark_as_saver`: `_save(path)` saves `glob_mean`, `glob_std`, `count` to file [speechbrain/processing/features.py:1204-1210]()
- `@mark_as_loader`: `_load(path, end_of_epoch, device)` restores saved state [speechbrain/processing/features.py:1212-1225]()
- `@mark_as_transfer`: `_transfer(...)` for model parameter transfer [speechbrain/processing/features.py:1227-1232]()

Sources: [speechbrain/processing/features.py:999-1232](), [tests/unittests/test_input_norm.py:19-237]()

## High-Level Feature Pipelines

### Fbank Pipeline

The `Fbank` class in `speechbrain.lobes.features` provides a complete filterbank feature extraction pipeline combining multiple low-level components.

**Forward Pass Pipeline:**

```mermaid
graph TB
    Input["wav: torch.Tensor<br/>(batch, time)"]
    ComputeSTFT["feats = self.compute_STFT(wav)"]
    Magnitude["feats = spectral_magnitude(<br/>feats, power=2)"]
    Filterbank["feats = self.compute_fbanks(feats)"]
    
    CheckDeltas{"self.deltas?"}
    Delta1["delta1 = self.compute_deltas(feats)"]
    Delta2["delta2 = self.compute_deltas(delta1)"]
    CatDeltas["feats = torch.cat(<br/>[feats, delta1, delta2], dim=2)"]
    
    CheckContext{"self.context?"}
    Context["feats = self.context_window(feats)"]
    
    Output["return feats"]
    
    Input --> ComputeSTFT
    ComputeSTFT --> Magnitude
    Magnitude --> Filterbank
    Filterbank --> CheckDeltas
    
    CheckDeltas -->|True| Delta1
    Delta1 --> Delta2
    Delta2 --> CatDeltas
    CatDeltas --> CheckContext
    
    CheckDeltas -->|False| CheckContext
    
    CheckContext -->|True| Context
    Context --> Output
    
    CheckContext -->|False| Output
```

**Module Initialization:**

```python
self.compute_STFT = STFT(sample_rate=sample_rate, win_length=win_length, 
                         hop_length=hop_length, n_fft=n_fft)
self.compute_fbanks = Filterbank(n_mels=n_mels, f_min=f_min, f_max=f_max, 
                                  freeze=not requires_grad, ...)
self.compute_deltas = Deltas(input_size=n_mels)
self.context_window = ContextWindow(left_frames=left_frames, 
                                     right_frames=right_frames)
```

**Key Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `deltas` | False | Include first and second derivatives |
| `context` | False | Include temporal context window |
| `requires_grad` | False | Enable learnable filter parameters |
| `sample_rate` | 16000 | Audio sample rate |
| `f_min` | 0 | Minimum frequency for filters |
| `f_max` | None | Maximum frequency (defaults to Nyquist) |
| `n_fft` | 400 | Number of FFT points |
| `n_mels` | 40 | Number of mel filterbank channels |
| `win_length` | 25 | STFT window length in ms |
| `hop_length` | 10 | STFT hop length in ms |
| `left_frames` | 5 | Context frames to the left |
| `right_frames` | 5 | Context frames to the right |

**Output Dimensions:**
- Base: `(batch, frames, n_mels)`
- With deltas: `(batch, frames, n_mels × 3)` - includes original + Δ + ΔΔ
- With context: `(batch, frames, n_mels × context_len)` where context_len = left + 1 + right
- With both: `(batch, frames, n_mels × 3 × context_len)`

Sources: [speechbrain/lobes/features.py:38-174](), forward method at [speechbrain/lobes/features.py:135-173]()

---

### MFCC Pipeline

The `MFCC` class provides complete Mel-Frequency Cepstral Coefficient extraction.

**Forward Pass Pipeline:**

```mermaid
graph TB
    Input["wav: torch.Tensor"]
    STFT["feats = self.compute_STFT(wav)"]
    Magnitude["feats = spectral_magnitude(<br/>feats, power=2)"]
    FilterBank["feats = self.compute_fbanks(feats)"]
    DCT["feats = self.compute_dct(feats)"]
    
    CheckDeltas{"self.deltas?"}
    D1["delta1 = self.compute_deltas(feats)"]
    D2["delta2 = self.compute_deltas(delta1)"]
    CatD["feats = torch.cat(<br/>[feats, delta1, delta2], dim=2)"]
    
    CheckContext{"self.context?"}
    Context["feats = self.context_window(feats)"]
    
    Output["return feats"]
    
    Input --> STFT
    STFT --> Magnitude
    Magnitude --> FilterBank
    FilterBank --> DCT
    DCT --> CheckDeltas
    
    CheckDeltas -->|True| D1
    D1 --> D2
    D2 --> CatD
    CatD --> CheckContext
    
    CheckDeltas -->|False| CheckContext
    
    CheckContext -->|True| Context
    Context --> Output
    
    CheckContext -->|False| Output
```

**Module Initialization:**

```python
self.compute_STFT = STFT(sample_rate=sample_rate, ...)
self.compute_fbanks = Filterbank(n_mels=n_mels, ...)
self.compute_dct = DCT(input_size=n_mels, n_out=n_mfcc)
self.compute_deltas = Deltas(input_size=n_mfcc)
self.context_window = ContextWindow(left_frames=left_frames, 
                                     right_frames=right_frames)
```

**Key Differences from Fbank:**
- Applies DCT after filterbank for decorrelation
- Typically uses more mel bins (23) but fewer output coefficients (20)
- More compact representation than raw filterbank features
- Delta and context enabled by default

Sources: [speechbrain/lobes/features.py:176-314](), forward method at [speechbrain/lobes/features.py:273-313]()

---

### Leaf (Learnable Audio Frontend)

The `Leaf` class implements a fully learnable audio frontend based on [Zeghidour et al., ICLR 2021](https://arxiv.org/abs/2101.08596).

**Forward Pass Components:**

```mermaid
graph TB
    Input["x: torch.Tensor<br/>(batch, time)"]
    Unsqueeze["if x.ndim == 2:<br/>x = x.unsqueeze(1)"]
    GaborConv["x = self.complex_conv(x)"]
    Modulus["x = self.pooling(<br/>self.modulus_activation(x))"]
    
    CheckPCEN{"self.use_pcen?"}
    PCEN["x = self.compression(x)"]
    
    Transpose["if self.out_channels > 1:<br/>x = x.transpose(1,2)"]
    Output["return x"]
    
    Input --> Unsqueeze
    Unsqueeze --> GaborConv
    GaborConv --> Modulus
    Modulus --> CheckPCEN
    
    CheckPCEN -->|True| PCEN
    PCEN --> Transpose
    
    CheckPCEN -->|False| Transpose
    Transpose --> Output
```

**Key Components:**

1. `self.complex_conv = GaborConv1d(...)`: Learnable Gabor filters initialized to cover `[min_freq, max_freq]` [speechbrain/lobes/features.py:401-409]()
2. `self.modulus_activation = SquaredModulus(...)`: Computes `2 * avg_pool1d(x**2, kernel_size=2, stride=2)` [speechbrain/lobes/features.py:411-413]()
3. `self.pooling = GaussianLowpassPooling(...)`: Gaussian smoothing with stride [speechbrain/lobes/features.py:415-419]()
4. `self.compression = PCEN(...)`: Trainable dynamic range compression with learnable `alpha`, `smooth_coef`, `delta`, `floor` [speechbrain/lobes/features.py:422-428]()

Sources: [speechbrain/lobes/features.py:316-482](), forward method at [speechbrain/lobes/features.py:454-481]()

## Streaming Feature Extraction

### StreamingFeatureWrapper

The `StreamingFeatureWrapper` enables chunk-by-chunk processing for real-time applications by managing context and padding across chunks.

**Streaming Architecture:**

```mermaid
graph TB
    subgraph "Context_Management"
        PrevContext["Previous Context<br/>left_context tensor"]
    end
    
    subgraph "Chunk_Processing"
        CurrentChunk["Current Chunk<br/>(batch, chunk_size, features)"]
        InsertLeft["Insert Left Context<br/>from previous chunk"]
        AddRightPad["Add Right Padding<br/>for lookahead"]
        Padded["Padded Chunk<br/>left + current + right"]
        Module["Feature Module<br/>(e.g., Fbank, STFT)"]
        FullOutput["Full Output"]
        TruncateRight["Remove Right Padding<br/>from output"]
        Output["Output Chunk"]
        CacheRight["Cache Right Frames<br/>for next iteration"]
    end
    
    PrevContext --> InsertLeft
    CurrentChunk --> InsertLeft
    InsertLeft --> AddRightPad
    AddRightPad --> Padded
    Padded --> Module
    Module --> FullOutput
    FullOutput --> TruncateRight
    TruncateRight --> Output
    FullOutput --> CacheRight
```

Sources: [speechbrain/lobes/features.py:484-680]()

## Vocal Feature Analysis

The `speechbrain.processing.vocal_features` module provides specialized features for voice pathology analysis, inspired by PRAAT software.

### Autocorrelation-Based Features

**Harmonicity and Period Detection:**

```mermaid
graph TB
    Frames["Audio Frames<br/>(batch, n_frames, window_size)"]
    Window["Apply Hann Window<br/>Reduce edge effects"]
    CrossCorr["compute_cross_correlation<br/>FFT-based circular convolution"]
    Normalize["Normalize by<br/>window autocorrelation"]
    Autocorr["Autocorrelation<br/>(batch, n_frames, lags)"]
    FindPeak["Find Peak in<br/>[min_lag, max_lag]"]
    MedianFilter["Median Filter (5 frames)<br/>Avoid octave errors"]
    Harmonicity["Harmonicity Score<br/>Peak / max_possible"]
    BestLag["Best Lag<br/>Period length estimate"]
    
    Frames --> Window
    Window --> CrossCorr
    CrossCorr --> Normalize
    Normalize --> Autocorr
    Autocorr --> FindPeak
    FindPeak --> MedianFilter
    MedianFilter --> Harmonicity
    MedianFilter --> BestLag
```

**Function: `compute_autocorr_features`** [speechbrain/processing/vocal_features.py:17-63]()

Sources: [speechbrain/processing/vocal_features.py:17-101](), [tests/unittests/test_voice_analysis.py:30-51]()

---

### Periodic Features (Jitter and Shimmer)

**Jitter** measures period length variation (frequency instability), while **Shimmer** measures amplitude variation (amplitude instability).

**Function: `compute_periodic_features`** [speechbrain/processing/vocal_features.py:104-183]()

Sources: [speechbrain/processing/vocal_features.py:103-196](), [tests/unittests/test_voice_analysis.py:30-51]()

---

### Spectral Features

The `compute_spectral_features` function extracts statistical spectral shape descriptors such as centroid, spread, skewness, kurtosis, entropy, flatness, crest, and flux [speechbrain/processing/vocal_features.py:187-324]().

Sources: [speechbrain/processing/vocal_features.py:187-324](), [tests/unittests/test_voice_analysis.py:53-76]()

---

### GNE (Glottal-to-Noise Excitation)

The `compute_gne` function measures voice quality via cross-band correlation of filtered signals [speechbrain/processing/vocal_features.py:327-509]().

Sources: [speechbrain/processing/vocal_features.py:327-509](), [tests/unittests/test_voice_analysis.py:78-83]()

## Integration with Training Pipeline

Features are typically computed on-the-fly using dataset pipelines or inside model forward passes [speechbrain/lobes/features.py:148-169]().

Sources: [speechbrain/lobes/features.py:135-173]()

## Common Usage Patterns

### Pattern 1: Standard ASR Features
```python
from speechbrain.lobes.features import Fbank
from speechbrain.processing.features import InputNormalization

self.compute_fbank = Fbank(n_mels=80, deltas=True)
self.normalizer = InputNormalization(norm_type="global")
```

### Pattern 2: Learnable Frontend
```python
from speechbrain.lobes.features import Leaf

self.leaf = Leaf(out_channels=40, use_pcen=True)
```

Sources: [speechbrain/lobes/features.py:38-174](), [speechbrain/processing/features.py:999-1232]()

## Testing and Validation

Comprehensive test suites validate feature modules:
- `test_features.py`: Basic functionality, shape preservation, JIT tracing [tests/unittests/test_features.py:1-130]()
- `test_input_norm.py`: Normalization strategies and statistics [tests/unittests/test_input_norm.py:1-237]()
- `test_voice_analysis.py`: Vocal features on synthetic pure tones [tests/unittests/test_voice_analysis.py:1-83]()

Sources: [tests/unittests/test_features.py:1-130](), [tests/unittests/test_input_norm.py:1-237](), [tests/unittests/test_voice_analysis.py:1-83]()

## Summary

SpeechBrain's feature extraction system provides low-level primitives (`STFT`, `Filterbank`, `DCT`, `Deltas`, `ContextWindow`), high-level pipelines (`Fbank`, `MFCC`, `Leaf`), normalization strategies (`InputNormalization`), streaming wrappers (`StreamingFeatureWrapper`), and voice analysis utilities (`vocal_features.py`), all fully differentiable and integrated with PyTorch.

Sources: [speechbrain/processing/features.py:1-37](), [speechbrain/lobes/features.py:1-8]()

---

# Page: Loss Functions and Metrics

# Loss Functions and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/ESC50/classification/confusion_matrix_fig.py](recipes/ESC50/classification/confusion_matrix_fig.py)
- [recipes/ESC50/classification/esc50_prepare.py](recipes/ESC50/classification/esc50_prepare.py)
- [recipes/ESC50/classification/extra_requirements.txt](recipes/ESC50/classification/extra_requirements.txt)
- [recipes/ESC50/esc50_prepare.py](recipes/ESC50/esc50_prepare.py)
- [recipes/ESC50/interpret/esc50_prepare.py](recipes/ESC50/interpret/esc50_prepare.py)
- [recipes/ESC50/interpret/extra_requirements.txt](recipes/ESC50/interpret/extra_requirements.txt)
- [recipes/ESC50/interpret/interpret_amt.py](recipes/ESC50/interpret/interpret_amt.py)
- [recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml](recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml)
- [speechbrain/dataio/dataio.py](speechbrain/dataio/dataio.py)
- [speechbrain/dataio/dataset.py](speechbrain/dataio/dataset.py)
- [speechbrain/dataio/legacy.py](speechbrain/dataio/legacy.py)
- [speechbrain/lobes/models/L2I.py](speechbrain/lobes/models/L2I.py)
- [speechbrain/lobes/models/PIQ.py](speechbrain/lobes/models/PIQ.py)
- [speechbrain/lobes/models/fairseq_wav2vec.py](speechbrain/lobes/models/fairseq_wav2vec.py)
- [speechbrain/lobes/models/segan_model.py](speechbrain/lobes/models/segan_model.py)
- [speechbrain/nnet/activations.py](speechbrain/nnet/activations.py)
- [speechbrain/nnet/autoencoders.py](speechbrain/nnet/autoencoders.py)
- [speechbrain/nnet/loss/guidedattn_loss.py](speechbrain/nnet/loss/guidedattn_loss.py)
- [speechbrain/nnet/loss/stoi_loss.py](speechbrain/nnet/loss/stoi_loss.py)
- [speechbrain/nnet/losses.py](speechbrain/nnet/losses.py)
- [speechbrain/nnet/utils.py](speechbrain/nnet/utils.py)
- [speechbrain/processing/features.py](speechbrain/processing/features.py)
- [speechbrain/tokenizers/SentencePiece.py](speechbrain/tokenizers/SentencePiece.py)
- [speechbrain/utils/bleu.py](speechbrain/utils/bleu.py)
- [speechbrain/utils/edit_distance.py](speechbrain/utils/edit_distance.py)
- [speechbrain/utils/metric_stats.py](speechbrain/utils/metric_stats.py)
- [speechbrain/utils/train_logger.py](speechbrain/utils/train_logger.py)
- [tests/unittests/test_features.py](tests/unittests/test_features.py)
- [tests/unittests/test_g2p.py](tests/unittests/test_g2p.py)
- [tests/unittests/test_input_norm.py](tests/unittests/test_input_norm.py)
- [tests/unittests/test_losses.py](tests/unittests/test_losses.py)
- [tests/unittests/test_metrics.py](tests/unittests/test_metrics.py)
- [tests/unittests/test_tokenizer.py](tests/unittests/test_tokenizer.py)
- [tools/compute_wer.py](tools/compute_wer.py)

</details>



This document details the loss functions and metric/statistics utilities provided by SpeechBrain for training and evaluating conversational AI and speech processing models [speechbrain/nnet/losses.py:1-10](#), [speechbrain/utils/metric_stats.py:1-10](#). The page covers core loss implementations (CTC, Transducer, PIT, MSE, L1, NLL, BCE, and specialized losses), metric tracking classes (`MetricStats`), error rate calculations (WER/CER, DER), and experiment logging utilities (`TrainLogger`, `FileTrainLogger`, `TensorboardLogger`, `WandBLogger`).

For integration with training loops, see page 2.1 (Brain Training Loop). For feature extraction preceding loss computation, see page 3.2 (Feature Extraction).

## Overview of Loss Functions and Metrics

SpeechBrain organizes loss functions within `speechbrain.nnet.losses` and evaluation metrics within `speechbrain.utils.metric_stats` and `speechbrain.utils.edit_distance`. These utilities handle variable-length sequences, masking, reduction modes, and multi-source separation.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LossComputation[""Loss Computation & Optimization""]
        MetricEvaluation[""Evaluation & Performance Tracking""]
        ExperimentLogging[""Experiment Monitoring & Logging""]
    end

    subgraph "CodeEntitySpace"
        subgraph "speechbrain.nnet.losses"
            ctc_loss["ctc_loss()"]
            transducer_loss["transducer_loss()"]
            PitWrapper["PitWrapper"]
            nll_loss["nll_loss()"]
            mse_loss["mse_loss()"]
            bce_loss["bce_loss()"]
        end
        subgraph "speechbrain.utils.metric_stats"
            MetricStats["MetricStats"]
            sequence_evaluation["sequence_evaluation()"]
            multiprocess_evaluation["multiprocess_evaluation()"]
        end
        subgraph "speechbrain.utils.train_logger"
            FileTrainLogger["FileTrainLogger"]
            TensorboardLogger["TensorboardLogger"]
            WandBLogger["WandBLogger"]
        end
    end

    LossComputation --> ctc_loss
    LossComputation --> transducer_loss
    LossComputation --> PitWrapper
    LossComputation --> nll_loss
    
    MetricEvaluation --> MetricStats
    MetricEvaluation --> sequence_evaluation
    
    ExperimentLogging --> FileTrainLogger
    ExperimentLogging --> TensorboardLogger
    ExperimentLogging --> WandBLogger
```

Sources:
- [speechbrain/nnet/losses.py:1-106](#)
- [speechbrain/utils/metric_stats.py:1-35](#)
- [speechbrain/utils/train_logger.py:1-125](#)

## Sequence and Specialized Losses

### CTC Loss
Connectionist Temporal Classification (CTC) enables end-to-end training of sequence models without explicit frame-level alignments [speechbrain/nnet/losses.py:254-307](#).

* **Function Signature**: `ctc_loss(log_probs, targets, input_lens, target_lens, blank_index, reduction="mean")` [speechbrain/nnet/losses.py:254-261](#)
* **Arguments**:
  - `log_probs`: Tensor of shape `[batch, time, chars]` containing log probabilities [speechbrain/nnet/losses.py:254-257](#).
  - `targets`: Target tensor without blanks of shape `[batch, target_len]` [speechbrain/nnet/losses.py:254-259](#).
  - `input_lens`: Relative lengths of input sequences (`[batch]`) [speechbrain/nnet/losses.py:254-261](#).
  - `target_lens`: Relative lengths of target sequences (`[batch]`) [speechbrain/nnet/losses.py:254-263](#).
  - `blank_index`: Integer index representing the blank token [speechbrain/nnet/losses.py:254-265](#).
  - `reduction`: Reduction mode (`'mean'`, `'sum'`, `'batch'`, `'batchmean'`, `'none'`) [speechbrain/nnet/losses.py:254-267](#).

Sources:
- [speechbrain/nnet/losses.py:254-307](#)
- [tests/unittests/test_losses.py:5-13](#)

### Transducer Loss
The RNN-Transducer loss supports joint network optimization for streaming ASR [speechbrain/nnet/losses.py:30-76](#). It wraps the Numba-based or Torchaudio-backed Transducer implementation [speechbrain/nnet/losses.py:38-76](#).

* **Function Signature**: `transducer_loss(logits, targets, input_lens, target_lens, blank_index, reduction="mean")` [speechbrain/nnet/losses.py:30-37](#)
* **Implementation Details**: Automatically scales relative lengths to absolute indices and invokes `Transducer.apply` from `speechbrain.integrations.numba.transducer_loss` when requested [speechbrain/nnet/losses.py:59-76](#). Requires the `numba` package and a CUDA-enabled device [speechbrain/nnet/losses.py:62-70](#).

Sources:
- [speechbrain/nnet/losses.py:30-76](#)
- [tests/unittests/test_losses.py:123-167](#)

### Permutation Invariant Training (PIT)
`PitWrapper` allows Permutation Invariant Training (PIT) for multi-source speech separation tasks [speechbrain/nnet/losses.py:79-106](#).

* **Class Definition**: `PitWrapper(base_loss)` [speechbrain/nnet/losses.py:79-107](#)
* **Mechanics**: Assumes predictions and targets have shape `[batch, ..., channels, sources]` [speechbrain/nnet/losses.py:84-86](#). It computes base losses across all possible source permutations using `itertools.permutations` and selects the assignment minimizing the loss [speechbrain/nnet/losses.py:15-16, 130-135, 156-172](#).
* **Methods**:
  - `forward(preds, targets)`: Returns the optimal PIT loss tensor of shape `[batch]` [speechbrain/nnet/losses.py:196-210](#).
  - `reorder_tensor(tensor, p)`: Reorders tensor sources according to optimal permutation indices `p` [speechbrain/nnet/losses.py:174-194](#).

Sources:
- [speechbrain/nnet/losses.py:79-210](#)
- [tests/unittests/test_losses.py:91-121](#)

## Regression and Classification Losses

SpeechBrain provides standard loss functions equipped with sequence length masking and padding handling via `compute_masked_loss` [speechbrain/nnet/losses.py:310-573](#).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LossDispatch[""Loss Dispatcher & Masking""]
    end

    subgraph "CodeEntitySpace"
        subgraph "speechbrain.nnet.losses"
            mse_loss["mse_loss()"]
            l1_loss["l1_loss()"]
            nll_loss["nll_loss()"]
            bce_loss["bce_loss()"]
            classification_error["classification_error()"]
            compute_masked_loss["compute_masked_loss()"]
        end
    end

    LossDispatch --> mse_loss
    LossDispatch --> l1_loss
    LossDispatch --> nll_loss
    LossDispatch --> bce_loss
    LossDispatch --> classification_error
    mse_loss --> compute_masked_loss
    l1_loss --> compute_masked_loss
    nll_loss --> compute_masked_loss
    bce_loss --> compute_masked_loss
```

Sources:
- [speechbrain/nnet/losses.py:310-573](#)
- [speechbrain/nnet/losses.py:755-850](#)

* **`mse_loss(predictions, targets, length=None, allowed_len_diff=3, reduction="mean")`**: Computes Mean Squared Error with optional length masking [speechbrain/nnet/losses.py:347-381](#).
* **`l1_loss(predictions, targets, length=None, allowed_len_diff=3, reduction="mean")`**: Computes Mean Absolute Error [speechbrain/nnet/losses.py:310-344](#).
* **`nll_loss(log_probabilities, targets, length=None, label_smoothing=0.0, allowed_len_diff=3, weight=None, reduction="mean")`**: Negative log-likelihood loss supporting label smoothing and class weighting [speechbrain/nnet/losses.py:430-489](#).
* **`bce_loss(inputs, targets, length=None, weight=None, pos_weight=None, reduction="mean", allowed_len_diff=3, label_smoothing=0.0)`**: Binary cross-entropy loss with internal sigmoid application for numerical stability [speechbrain/nnet/losses.py:492-573](#).
* **`classification_error(probabilities, targets, length=None, allowed_len_diff=3, reduction="mean")`**: Computes discrete classification error rate [speechbrain/nnet/losses.py:384-427](#).

Sources:
- [speechbrain/nnet/losses.py:310-573](#)
- [tests/unittests/test_losses.py:5-89](#)

## Metric Tracking and Statistics Utilities

The `speechbrain.utils.metric_stats` module provides the `MetricStats` base class for accumulating, summarizing, and writing evaluation metrics over experimental stages [speechbrain/utils/metric_stats.py:1-35](#).

### MetricStats Class
* **Class Definition**: `MetricStats(metric, n_jobs=1, batch_eval=True)` [speechbrain/utils/metric_stats.py:31-72](#)
* **Key Attributes**:
  - `metric`: Callable function taking predictions and targets [speechbrain/utils/metric_stats.py:38-42](#).
  - `n_jobs`: Number of parallel jobs for evaluation via `joblib` [speechbrain/utils/metric_stats.py:43-51, 111-114](#).
  - `batch_eval`: Boolean indicating whether to evaluate on batched tensors directly or per-sample [speechbrain/utils/metric_stats.py:47-51, 99-115](#).
* **Methods**:
  - `clear()`: Resets scores, IDs, and summary containers [speechbrain/utils/metric_stats.py:78-83](#).
  - `append(ids, *args, **kwargs)`: Stores metric calculations for a batch [speechbrain/utils/metric_stats.py:84-116](#).
  - `summarize(field=None)`: Computes average, min score (with min ID), and max score (with max ID) [speechbrain/utils/metric_stats.py:118-147](#).
  - `write_stats(filestream, verbose=False)`: Writes summary statistics to a file stream [speechbrain/utils/metric_stats.py:148-170](#).

### Evaluation Helpers
* **`sequence_evaluation(metric, predict, target, lengths=None)`**: Evaluates metrics sequentially sample-by-sample [speechbrain/utils/metric_stats.py:192-200](#).
* **`multiprocess_evaluation(metric, predict, target, lengths=None, n_jobs=8)`**: Evaluates metrics in parallel across multiple CPU cores using `joblib.Parallel` [speechbrain/utils/metric_stats.py:172-189](#).
* **Edit Distance & WER/CER (`speechbrain.utils.edit_distance`)**: Functions like `accumulatable_wer_stats` and `op_table` compute Word Error Rate, insertions, deletions, substitutions, and reference token counts [speechbrain/utils/edit_distance.py:27-143](#).
* **BLEU**: Legacy references redirect to `speechbrain.integrations.nlp.bleu` [speechbrain/utils/bleu.py:1-11](#).

Sources:
- [speechbrain/utils/metric_stats.py:1-200](#)
- [speechbrain/utils/edit_distance.py:27-143](#)
- [speechbrain/utils/bleu.py:1-11](#)

## Experiment Loggers

The `speechbrain.utils.train_logger` module defines logging interfaces for tracking training progress across text files, TensorBoard, and Weights & Biases (`WandB`) [speechbrain/utils/train_logger.py:1-200](#).

* **`TrainLogger`**: Abstract base class defining `log_stats(stats_meta, train_stats, valid_stats, test_stats, verbose)` [speechbrain/utils/train_logger.py:18-48](#).
* **`FileTrainLogger(save_file, precision=2)`**: Logs formatted epoch and batch statistics to a text file and standard logger [speechbrain/utils/train_logger.py:50-104](#).
* **`TensorboardLogger(save_dir)`**: Integrates with `torch.utils.tensorboard.SummaryWriter` to log scalar metrics, audio signals, and figures on the main process [speechbrain/utils/train_logger.py:106-183](#).
* **`WandBLogger`**: Integrates with Weights & Biases for experiment tracking and metric visualization [speechbrain/utils/train_logger.py:184-202](#).

Sources:
- [speechbrain/utils/train_logger.py:1-202](#)

---

# Page: Data Augmentation

# Data Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [.github/workflows/verify-docs-gen.yml](.github/workflows/verify-docs-gen.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yamllint.yaml](.yamllint.yaml)
- [lint-requirements.txt](lint-requirements.txt)
- [recipes/LibriSpeech/ASR/CTC/hparams/branchformer_large.yaml](recipes/LibriSpeech/ASR/CTC/hparams/branchformer_large.yaml)
- [recipes/LibriSpeech/ASR/CTC/hparams/conformer_large.yaml](recipes/LibriSpeech/ASR/CTC/hparams/conformer_large.yaml)
- [recipes/LibriSpeech/ASR/CTC/train.py](recipes/LibriSpeech/ASR/CTC/train.py)
- [requirements.txt](requirements.txt)
- [speechbrain/augment/codec.py](speechbrain/augment/codec.py)
- [speechbrain/augment/time_domain.py](speechbrain/augment/time_domain.py)
- [speechbrain/utils/Accuracy.py](speechbrain/utils/Accuracy.py)
- [speechbrain/utils/DER.py](speechbrain/utils/DER.py)
- [tests/integration/augmentation/hyperparams.yaml](tests/integration/augmentation/hyperparams.yaml)
- [tests/unittests/test_augment.py](tests/unittests/test_augment.py)
- [tools/der_eval/md-eval.pl](tools/der_eval/md-eval.pl)

</details>



## Purpose and Scope

This page documents SpeechBrain's data augmentation system, which provides on-the-fly audio and feature augmentation during training. Augmentation techniques increase model robustness by introducing controlled variations in the training data, including noise addition, reverberation, speed perturbation, frequency masking, temporal masking, and codec simulation.

For information about feature extraction (STFT, filterbanks, etc.), see [Feature Extraction](#3.2). For information about loss functions and training procedures, see [Core Training Framework](#2).

## Augmentation Architecture

SpeechBrain implements augmentation as differentiable `torch.nn.Module` components that can be applied at two stages: (1) **time-domain augmentation** on raw waveforms before feature extraction, and (2) **frequency-domain augmentation** on spectrograms/features after extraction. The `Augmenter` class provides flexible composition of multiple augmentation techniques.

```mermaid
graph TB
    subgraph "Training Pipeline with Augmentation"
        Batch["Batch<br/>(wavs, wav_lens)"]
        
        subgraph "Time-Domain Stage"
            TimeAug["Time-Domain Augmenter<br/>wav_augment"]
            SpeedPerturb["SpeedPerturb"]
            AddNoise["AddNoise"]
            DropFreq["DropFreq"]
            DropChunk["DropChunk"]
            AddReverb["AddReverb"]
            Codec["CodecAugment"]
        end
        
        Features["Feature Extraction<br/>STFT, Filterbank"]
        
        subgraph "Frequency-Domain Stage"
            FreqAug["Frequency-Domain Augmenter<br/>fea_augment"]
            TimeDrop["SpectrogramDrop<br/>(time_drop)"]
            FreqDrop["SpectrogramDrop<br/>(freq_drop)"]
            TimeWarp["Warping<br/>(time_warp)"]
        end
        
        Model["Neural Network<br/>Encoder/Decoder"]
        
        LabelReplicate["Label Replication<br/>replicate_labels()"]
    end
    
    Batch --> TimeAug
    TimeAug --> SpeedPerturb
    TimeAug --> AddNoise
    TimeAug --> DropFreq
    TimeAug --> DropChunk
    TimeAug --> AddReverb
    TimeAug --> Codec
    TimeAug --> Features
    Features --> FreqAug
    FreqAug --> TimeDrop
    FreqAug --> FreqDrop
    FreqAug --> TimeWarp
    FreqAug --> Model
    
    TimeAug -.replicate labels.-> LabelReplicate
    FreqAug -.replicate labels.-> LabelReplicate
```

**Sources:** [speechbrain/augment/time_domain.py:1-12](), [recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py:50-52]()

## Time-Domain Augmentation Classes

Time-domain augmentations operate directly on audio waveforms before feature extraction. All classes in this category are defined in `speechbrain.augment.time_domain` and inherit from `torch.nn.Module`.

### Core Time-Domain Augmentations

| Class | Purpose | Key Parameters | Example Usage |
|-------|---------|----------------|---------------|
| `AddNoise` | Adds background noise at specified SNR | `csv_file`, `snr_low`, `snr_high`, `noise_funct` | Adding environmental noise from datasets or white noise |
| `AddReverb` | Convolves with room impulse responses | `csv_file`, `reverb_prob`, `sorting` | Simulating acoustic environments using RIRs |
| `SpeedPerturb` | Resamples audio at different speeds | `orig_freq`, `speeds`, `perturb_prob` | Speed perturbation at [95, 100, 105]% |
| `DropFreq` | Removes frequency bands via notch filters | `drop_freq_low/high`, `drop_count_low/high` | Simulating frequency-selective fading |
| `DropChunk` | Zeros out temporal segments | `drop_length_low/high`, `drop_count_low/high`, `noise_factor` | Simulating packet loss or dropouts |

```mermaid
graph LR
    subgraph "AddNoise Pipeline"
        Input1["Input Waveform<br/>(batch, time)"]
        NoiseCSV["Noise CSV<br/>noise files + metadata"]
        NoiseLoader["DataLoader<br/>ExtendedCSVDataset"]
        NoiseSelect["Random Selection<br/>+ SNR Scaling"]
        Mixed1["Mixed Output<br/>signal + noise"]
    end
    
    subgraph "SpeedPerturb Pipeline"
        Input2["Input Waveform"]
        SpeedSelect["Random Speed<br/>[95, 100, 105]"]
        Resample["torchaudio.resample"]
        Output2["Time-Stretched Output"]
    end
    
    subgraph "DropChunk Pipeline"
        Input3["Input Waveform"]
        ChunkSelect["Random Chunk<br/>Selection"]
        Mask["Zero/Noise Mask"]
        Output3["Dropped Output"]
    end
    
    Input1 --> NoiseSelect
    NoiseCSV --> NoiseLoader
    NoiseLoader --> NoiseSelect
    NoiseSelect --> Mixed1
    
    Input2 --> SpeedSelect
    SpeedSelect --> Resample
    Resample --> Output2
    
    Input3 --> ChunkSelect
    ChunkSelect --> Mask
    Mask --> Output3
```

**Sources:** [speechbrain/augment/time_domain.py:33-181](), [tests/unittests/test_augment.py:9-178]()

### AddNoise Implementation Details

The `AddNoise` class loads noise samples from a CSV manifest or generates them dynamically via `noise_funct` (e.g. white noise using `torch.randn_like`), then combines them with input audio at randomly selected signal-to-noise ratios (SNR). It handles variable-length sequences by concatenating batches and supports both additive and probabilistic mixing [speechbrain/augment/time_domain.py:33-124].

**Key Methods:**
- `__init__(csv_file, snr_low, snr_high, noise_funct, ...)`: Initializes noise source parameters [speechbrain/augment/time_domain.py:93-124]
- `forward(waveforms, lengths)`: Applies noise addition with automatic SNR scaling and RMS amplitude matching [speechbrain/augment/time_domain.py:125-181]
- `_concat_batch(...)`: Static method for concatenating batches with different lengths [tests/unittests/test_augment.py:13-28]

**CSV Format:** The noise CSV must contain columns: `ID`, `duration`, `wav`, `wav_format`, `wav_opts` [tests/unittests/test_augment.py:39-40].

**Sources:** [speechbrain/augment/time_domain.py:33-181](), [tests/unittests/test_augment.py:9-53]()

### SpeedPerturb Implementation Details

The `SpeedPerturb` class uses resamplers to change playback speed, affecting both duration and pitch [tests/unittests/test_augment.py:96-124]. This is commonly used with speeds like `[95, 100, 105]` representing percentages of original speed.

**Key Parameters:**
- `orig_freq`: Original sampling rate (e.g., 16000) [tests/unittests/test_augment.py:102-122]
- `speeds`: List of speed perturbation factors as percentages [tests/unittests/test_augment.py:102-117]

**Impact:** Speed perturbation changes the time dimension, requiring label replication when `concat_original=True` in the `Augmenter`.

**Sources:** [speechbrain/augment/time_domain.py:1-30](), [tests/unittests/test_augment.py:96-125]()

### DropFreq and DropChunk

**DropFreq** applies notch filtering to remove specific frequency bands, simulating channel interference or frequency-selective fading [tests/unittests/test_augment.py:126-144]. It leverages `speechbrain.processing.signal_processing.notch_filter` [speechbrain/augment/time_domain.py:24-30].

**DropChunk** zeros out or replaces with noise contiguous temporal segments [tests/unittests/test_augment.py:146-178]. The `noise_factor` parameter controls whether segments are replaced with zeros (0.0) or filled with noise maintaining average amplitude (1.0) [tests/unittests/test_augment.py:168-178].

**Sources:** [speechbrain/augment/time_domain.py:1-30](), [tests/unittests/test_augment.py:126-178]()

## Codec Augmentation

SpeechBrain also includes support for codec-based time-domain augmentations (located in `speechbrain.augment.codec`). These modules simulate audio compression artifacts (such as G.711, AMR, or MP3 compression via external backends or torchaudio/sox) to harden models against telephony or lossy transmission channels.

```mermaid
graph LR
    Input["Input Waveform<br/>(batch, time)"] --> CodecAug["CodecAugment<br/>(e.g., MP3/GSM/G.711)"]
    CodecAug --> Encode["Compression Pipeline<br/>(Bitrate / Format degradation)"]
    Encode --> Decode["Reconstruction"]
    Decode --> Output["Compressed/Degraded Waveform"]
```

**Sources:** [speechbrain/augment/codec.py:1-50]()

## Frequency-Domain Augmentation

Frequency-domain augmentations operate on spectrograms or other time-frequency representations after feature extraction. The primary technique is **SpecAugment**, which consists of time masking, frequency masking, and time warping.

### SpecAugment Components

```mermaid
graph TB
    subgraph "SpecAugment Pipeline"
        Spectrogram["Input Spectrogram<br/>(batch, time, freq)"]
        
        subgraph "SpectrogramDrop (Time)"
            TimeParams["drop_length_low/high<br/>drop_count_low/high<br/>dim=1 (time)"]
            TimeMask["Random Time Masking"]
        end
        
        subgraph "SpectrogramDrop (Freq)"
            FreqParams["drop_length_low/high<br/>drop_count_low/high<br/>dim=2 (freq)"]
            FreqMask["Random Freq Masking"]
        end
        
        subgraph "Warping"
            WarpParams["W parameter<br/>warp_window"]
            TimeWarp["Time Warping<br/>torch.nn.functional<br/>grid_sample"]
        end
        
        Output["Augmented Spectrogram"]
    end
    
    Spectrogram --> TimeParams
    TimeParams --> TimeMask
    TimeMask --> FreqParams
    FreqParams --> FreqMask
    FreqMask --> WarpParams
    WarpParams --> TimeWarp
    TimeWarp --> Output
```

| Component | Class | Purpose | Key Parameters |
|-----------|-------|---------|----------------|
| Time Drop | `SpectrogramDrop` with `dim=1` | Masks contiguous time frames | `drop_length_low/high`, `drop_count_low/high` |
| Freq Drop | `SpectrogramDrop` with `dim=2` | Masks contiguous frequency bands | Same as above, `dim=2` |
| Time Warp | `Warping` | Warps time axis using grid sampling | `warp_window`, `W` parameter |

**Sources:** [recipes/LibriSpeech/ASR/transducer/hparams/conformer_transducer.yaml:185-216]()

## The Augmenter Framework

The `Augmenter` class provides flexible composition of multiple augmentation techniques. It can apply augmentations sequentially or in parallel, concatenate original data with augmented versions, and control augmentation probabilities.

### Augmenter Configuration Flow

```mermaid
graph TB
    Input["Input Tensor<br/>(batch, time, ...)"]
    
    subgraph "Augmenter Control Flow"
        Prob["Check augment_prob<br/>Random decision"]
        SelectCount["Select N augmentations<br/>min_augmentations to<br/>max_augmentations"]
        
        subgraph "Augmentation Modes"
            Sequential["Sequential Mode<br/>parallel_augment=False<br/>Apply one after another"]
            Parallel["Parallel Mode<br/>parallel_augment=True<br/>Apply to copies"]
        end
        
        Concat["concat_original=True<br/>Concatenate along batch<br/>Increase batch size"]
        NConcat["concat_original=False<br/>Replace original"]
        
        Replicate["replicate_labels()<br/>Duplicate labels for<br/>augmented samples"]
    end
    
    Output["Output Tensor<br/>(possibly larger batch)"]
    
    Input --> Prob
    Prob -->|Pass| SelectCount
    Prob -->|Fail| Output
    SelectCount --> Sequential
    SelectCount --> Parallel
    Sequential --> Concat
    Parallel --> Concat
    Concat --> Replicate
    Concat --> Output
    Sequential --> NConcat
    Parallel --> NConcat
    NConcat --> Output
```

### Label Replication

When `concat_original=True` or parallel augmentations change the batch size, labels must be replicated to match. The `Augmenter` provides utility methods:
- `replicate_labels(labels)`: Replicates labels for a single tensor
- `replicate_multiple_labels(*labels)`: Replicates multiple label tensors simultaneously

**Sources:** [recipes/LibriSpeech/ASR/transducer/train.py:58-73]()

## Integration with Training Pipeline

Augmentation is integrated into the `Brain` class training loop through `compute_forward()`.

```mermaid
graph TB
    subgraph "Brain.compute_forward()"
        BatchLoad["Load Batch<br/>wavs, wav_lens, tokens"]
        
        StageCheck{"stage ==<br/>sb.Stage.TRAIN?"}
        
        HasWavAug{"hasattr(hparams,<br/>'wav_augment')?"}
        
        ApplyWavAug["wavs, wav_lens =<br/>wav_augment(wavs, wav_lens)"]
        
        ReplicateLabels1["tokens =<br/>wav_augment.replicate_labels(tokens)"]
        
        Features["Feature Extraction<br/>compute_features()"]
        
        HasFeaAug{"hasattr(hparams,<br/>'fea_augment')?"}
        
        ApplyFeaAug["feats, fea_lens =<br/>fea_augment(feats, wav_lens)"]
        
        ReplicateLabels2["tokens =<br/>fea_augment.replicate_labels(tokens)"]
        
        Model["Forward through Model"]
    end
    
    BatchLoad --> StageCheck
    StageCheck -->|Yes| HasWavAug
    StageCheck -->|No| Features
    HasWavAug -->|Yes| ApplyWavAug
    HasWavAug -->|No| Features
    ApplyWavAug --> ReplicateLabels1
    ReplicateLabels1 --> Features
    Features --> HasFeaAug
    HasFeaAug -->|Yes| ApplyFeaAug
    HasFeaAug -->|No| Model
    ApplyFeaAug --> ReplicateLabels2
    ReplicateLabels2 --> Model
```

**Sources:** [recipes/LibriSpeech/ASR/transducer/train.py:58-95]()

## Configuration Examples

### Example: Time-Domain Augmentation with Wav2Vec2

```yaml
speed_perturb: !new:speechbrain.augment.time_domain.SpeedPerturb
   orig_freq: 16000
   speeds: [95, 100, 105]

drop_freq: !new:speechbrain.augment.time_domain.DropFreq
   drop_freq_low: 0
   drop_freq_high: 1
   drop_freq_count_low: 1
   drop_freq_count_high: 3
   drop_freq_width: 0.05

drop_chunk: !new:speechbrain.augment.time_domain.DropChunk
   drop_length_low: 1000
   drop_length_high: 2000
   drop_count_low: 1
   drop_count_high: 5

wav_augment: !new:speechbrain.augment.augmenter.Augmenter
   concat_original: True
   min_augmentations: 3
   max_augmentations: 3
   augment_prob: 1.0
   augmentations: [
      !ref <speed_perturb>,
      !ref <drop_freq>,
      !ref <drop_chunk>]
```

**Sources:** [recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py:50-52]()

---

# Page: Signal Processing and Multi-Microphone

# Signal Processing and Multi-Microphone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/readthedocs-requirements.txt](docs/readthedocs-requirements.txt)
- [recipes/LibriSpeech/ASR/CTC/extra_requirements.txt](recipes/LibriSpeech/ASR/CTC/extra_requirements.txt)
- [recipes/LibriSpeech/ASR/transformer/extract_ssl_feats.py](recipes/LibriSpeech/ASR/transformer/extract_ssl_feats.py)
- [recipes/LibriSpeech/ASR/transformer/hparams/speechllm_e2e.yaml](recipes/LibriSpeech/ASR/transformer/hparams/speechllm_e2e.yaml)
- [recipes/LibriSpeech/ASR/transformer/hparams/speechllm_ssl_feats.yaml](recipes/LibriSpeech/ASR/transformer/hparams/speechllm_ssl_feats.yaml)
- [speechbrain/processing/NMF.py](speechbrain/processing/NMF.py)
- [speechbrain/processing/PLDA_LDA.py](speechbrain/processing/PLDA_LDA.py)
- [speechbrain/processing/decomposition.py](speechbrain/processing/decomposition.py)
- [speechbrain/processing/diarization.py](speechbrain/processing/diarization.py)
- [speechbrain/processing/multi_mic.py](speechbrain/processing/multi_mic.py)
- [speechbrain/processing/signal_processing.py](speechbrain/processing/signal_processing.py)
- [speechbrain/version.txt](speechbrain/version.txt)
- [tests/unittests/test_multi_mic.py](tests/unittests/test_multi_mic.py)
- [tests/unittests/test_signal_processing.py](tests/unittests/test_signal_processing.py)

</details>



## Purpose and Scope
This page documents the signal processing, multi-microphone beamforming, spatial decomposition, Non-Negative Matrix Factorization (NMF), PLDA/LDA statistics, and diarization redirection utilities located in `speechbrain/processing`. These modules provide the foundational tensor and mathematical operations required for spatial audio filtering, channel combination, waveform normalization, and speaker verification/diarization metadata packing.

---

## 3.5.1 Low-Level Signal Processing Utilities (`speechbrain/processing/signal_processing.py`)

The `speechbrain/processing/signal_processing.py` module exposes low-level operations for waveform amplitude computation, level normalization, rescaling, mean-variance normalization, and 1D convolutions (`convolve1d`).

- **`compute_amplitude`**: Computes average, root-mean-square (`rms`), or `peak` amplitude of waveforms across time dimensions, returning either linear or decibel (`dB`) scales [speechbrain/processing/signal_processing.py:17-83]().
- **`normalize`**: Normalizes waveforms to unitary average or peak amplitude with an optional epsilon stability factor [speechbrain/processing/signal_processing.py:85-119]().
- **`mean_std_norm`**: Standardizes waveforms along specified dimensions by zero-meaning and unit-scaling standard deviation [speechbrain/processing/signal_processing.py:121-143]().
- **`rescale`**: Scales input waveforms to a target level in linear or decibel scale [speechbrain/processing/signal_processing.py:146-192]().
- **`convolve1d`**: Performs 1D padding and convolution over waveforms utilizing `torch.nn.functional` with support for custom padding types, grouping, and optional FFT acceleration [speechbrain/processing/signal_processing.py:195-218]().

```mermaid
graph TD
    InputWav["Waveform Tensor [batch, time, channels]"] --> ComputeAmp["compute_amplitude()"]
    InputWav --> Normalize["normalize()"]
    InputWav --> MeanStd["mean_std_norm()"]
    InputWav --> Rescale["rescale()"]
    InputWav --> Conv1D["convolve1d()"]
    ComputeAmp --> OutputAmp["Amplitude / dB Tensor"]
    Normalize --> OutputNorm["Normalized Waveform"]
    MeanStd --> OutputMS["Mean-Std Normalized"]
    Rescale --> OutputRes["Rescaled Waveform"]
    Conv1D --> OutputConv["Convolved Tensor"]
```
Sources: `speechbrain/processing/signal_processing.py` [speechbrain/processing/signal_processing.py:1-218]()

---

## 3.5.2 Multi-Microphone Beamforming and Localization (`speechbrain/processing/multi_mic.py`)

The `speechbrain/processing/multi_mic.py` module provides PyTorch `torch.nn.Module` implementations for multi-channel covariance matrix estimation, direction of arrival (DOA) / Time Difference of Arrival (TDOA) localization, and spatial beamformers.

- **`Covariance`**: Computes spatial covariance matrices (SCMs) from multi-channel frequency-domain STFT tensors `Xs`. The static method `_cov` computes real/imaginary parts, extracts upper triangular channel pairs via `torch.triu_indices`, and optionally averages over time frames [speechbrain/processing/multi_mic.py:87-194]().
- **Localization Modules**:
  - `GccPhat`: Computes Generalized Cross-Correlation with Phase Transform for TDOA estimation.
  - `SrpPhat`: Steered Response Power with Phase Transform for spatial DOA estimation given microphone geometry coordinates.
  - `Music`: MUltiple SIgnal Classification algorithm for high-resolution DOA estimation.
- **Beamforming Modules**:
  - `DelaySum`: Delay-and-sum beamforming using reference channels and estimated TDOAs.
  - `Mvdr`: Minimum Variance Distortionless Response beamformer.
  - `Gev`: Generalized Eigenvalue beamformer.

```mermaid
graph TD
    STFTOut["STFT Tensor Xs [batch, time, freq, 2, mics]"] --> CovModule["Covariance() / _cov()"]
    CovModule --> SCM["Spatial Covariance Matrix XXs"]
    SCM --> LocAlgos["Localization: GccPhat, SrpPhat, Music"]
    SCM --> Beamformers["Beamformers: DelaySum, Mvdr, Gev"]
    LocAlgos --> TDOAs["TDOA / DOA Estimates"]
    TDOAs --> Beamformers
    Beamformers --> EnhancedSTFT["Enhanced Frequency Spectrum Ys"]
```
Sources: `speechbrain/processing/multi_mic.py` [speechbrain/processing/multi_mic.py:1-194]()

---

## 3.5.3 Matrix Decomposition (`speechbrain/processing/decomposition.py`)

The `speechbrain/processing/decomposition.py` library implements generalized eigenvalue decomposition and singular value decomposition utilities tailored for complex Hermitian matrices used in multi-microphone processing.

- **`gevd`**: Solves the generalized eigenvalue problem $AV = BVD$ for complex Hermitian matrices by transforming upper-triangular representations into real block matrices via `f()`, applying Cholesky decomposition on $B$, and invoking `torch.linalg.eigh` [speechbrain/processing/decomposition.py:16-118]().
- **`svdl`**: Computes left singular values and vectors by analyzing $AA^H$ [speechbrain/processing/decomposition.py:121-184]().
- **`f` & `ginv`**: Internal helper functions converting between packed upper-triangular complex representations and full real block matrices (`f`) and vice-versa (`ginv`) [speechbrain/processing/decomposition.py:187-225]().

```mermaid
graph TD
    InputMatrix["Complex Hermitian Matrix a (*, 2, C+P)"] --> TransformF["f() Block Matrix Conversion"]
    TransformF --> CheckB{"Is Matrix b Provided?"}
    CheckB -- No --> IdentityB["Construct Identity Matrix"]
    CheckB -- Yes --> TransformB["f(b) Block Matrix"]
    IdentityB --> Cholesky["torch.linalg.eigh / Cholesky Decomposition"]
    TransformB --> Cholesky
    Cholesky --> Eigh["torch.linalg.eigh(csh)"]
    Eigh --> Ginv["ginv() Inverse Block Conversion"]
    Ginv --> OutputGEVD["Eigenvectors vs, Eigenvalues ds"]
```
Sources: `speechbrain/processing/decomposition.py` [speechbrain/processing/decomposition.py:1-225]()

---

## 3.5.4 Non-Negative Matrix Factorization (`speechbrain/processing/NMF.py`)

The `speechbrain/processing/NMF.py` module provides spectral phase calculation, multi-source NMF separation, and waveform reconstruction routines.

- **`spectral_phase`**: Computes phase angle tensors from complex STFT representations using `torch.atan2` [speechbrain/processing/NMF.py:13-33]().
- **`NMF_separate_spectra`**: Iteratively updates activation matrices given source template matrices (`Whats = [W1, W2]`) and mixture magnitude spectra (`Xmix`) to separate overlapping sources [speechbrain/processing/NMF.py:36-103]().
- **`reconstruct_results`**: Reconstructs separated magnitude spectra back into time-domain waveforms via `speechbrain.processing.features.ISTFT` [speechbrain/processing/NMF.py:106-198]().

```mermaid
graph TD
    MixSTFT["Mixture STFT Tensor X_stft"] --> Phase["spectral_phase()"]
    MixSTFT --> Mag["spectral_magnitude()"]
    Mag --> NMF["NMF_separate_spectra(Whats, Xmix)"]
    NMF --> Recon["reconstruct_results()"]
    Phase --> Recon
    Recon --> Waveforms["Separated Waveform Lists x1hats, x2hats"]
```
Sources: `speechbrain/processing/NMF.py` [speechbrain/processing/NMF.py:1-198]()

---

## 3.5.5 PLDA, LDA and Statistics Utilities (`speechbrain/processing/PLDA_LDA.py`)

The `speechbrain/processing/PLDA_LDA.py` module implements speaker recognition and diarization models based on Linear Discriminant Analysis (LDA) and Probabilistic Linear Discriminant Analysis (PLDA).

- **`StatObject_SB`**: A utility container class that stores zero-order statistics (`stat0`), first-order statistics (`stat1`), model IDs (`modelset`), session/segment IDs (`segset`), and segment boundaries [speechbrain/processing/PLDA_LDA.py:32-210]().
- Supports statistical operations such as computing model-level sums (`sum_stat_per_model`), total covariance (`get_total_covariance_stat1`), and saving/loading stat servers via `pickle` [speechbrain/processing/PLDA_LDA.py:90-184]().

```mermaid
graph TD
    Embeddings["Deep Embeddings & Metadata"] --> StatObj["StatObject_SB() container"]
    StatObj --> StatMethods["Stat Analysis Methods"]
    StatMethods --> ModelSum["sum_stat_per_model()"]
    StatMethods --> CovarianceStats["get_total_covariance_stat1()"]
    StatMethods --> PickleSave["save_stat_object(filename)"]
```
Sources: `speechbrain/processing/PLDA_LDA.py` [speechbrain/processing/PLDA_LDA.py:1-210]()

---

## 3.5.6 Diarization Utilities (`speechbrain/processing/diarization.py`)

The legacy module `speechbrain/processing/diarization.py` issues a `DeprecationWarning` and forwards all imports to the updated integration path `speechbrain.integrations.alignment.diarization` [speechbrain/processing/diarization.py:1-11]().

Sources: `speechbrain/processing/diarization.py` [speechbrain/processing/diarization.py:1-11]()

---

# Page: Neural Network Building Blocks

# Neural Network Building Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/CRDNN.py](speechbrain/lobes/models/CRDNN.py)
- [speechbrain/nnet/CNN.py](speechbrain/nnet/CNN.py)
- [speechbrain/nnet/RNN.py](speechbrain/nnet/RNN.py)
- [speechbrain/nnet/containers.py](speechbrain/nnet/containers.py)
- [speechbrain/nnet/linear.py](speechbrain/nnet/linear.py)
- [speechbrain/nnet/normalization.py](speechbrain/nnet/normalization.py)
- [speechbrain/nnet/pooling.py](speechbrain/nnet/pooling.py)
- [speechbrain/utils/callchains.py](speechbrain/utils/callchains.py)
- [tests/unittests/test_callchains.py](tests/unittests/test_callchains.py)
- [tests/unittests/test_containers.py](tests/unittests/test_containers.py)

</details>



## Purpose and Scope

This page provides a high-level overview of fundamental neural network modules and containers in SpeechBrain that form the foundation for speech processing models. These components reside in `speechbrain.nnet` and are engineered to process tensors formatted as `(batch, time, features)` with support for automatic shape inference, flexible padding, and variable-length sequence handling.

Because this is a parent page, it introduces each major module category at a high level. For comprehensive technical details, parameter reference, and deep-dive usage examples, refer to the respective child pages linked below.

Sources: [speechbrain/nnet/CNN.py:1-120](), [speechbrain/nnet/RNN.py:1-110](), [speechbrain/nnet/containers.py:1-55]()

---

## Architecture Overview

SpeechBrain's neural network building blocks are modular, composable, and designed to minimize boilerplate code through shape inference during initialization. 

```mermaid
graph TB
    subgraph "speechbrain.nnet"
        CNN["CNN.py<br/>Convolutional Layers"]
        RNN["RNN.py<br/>Recurrent & Cell Layers"]
        Norm["normalization.py<br/>Norm Layers & PCEN"]
        Pool["pooling.py<br/>Spatial & Statistical Pooling"]
        Containers["containers.py<br/>Sequential & Composition"]
    end
    
    subgraph "Child Pages"
        CP1["4.1 Convolutional Layers"]
        CP2["4.2 Recurrent Layers"]
        CP3["4.3 Normalization and Pooling"]
        CP4["4.4 Sequential Containers and Composition"]
        CP5["4.5 Complex and Quaternion Networks"]
    end
    
    CNN --> CP1
    RNN --> CP2
    Norm --> CP3
    Pool --> CP3
    Containers --> CP4
```

Sources: [speechbrain/nnet/CNN.py:30-100](), [speechbrain/nnet/RNN.py:65-120](), [speechbrain/nnet/containers.py:20-75]()

---

## 4.1. Convolutional Layers

The convolutional layer library provides 1D and 2D temporal/spatial convolutions, transposed convolutions, depthwise separable variants, and specialized raw audio filters. These modules manage automatic padding modes (`"same"`, `"valid"`, `"causal"`) and integrate seamlessly with variable-length speech sequences.

For detailed documentation on `SincConv`, `GaborConv1d`, `Conv1d`, `Conv2d`, `ConvTranspose1d`, depthwise separable variants, and downsampling helpers, see [Convolutional Layers](#4.1).

Sources: [speechbrain/nnet/CNN.py:31-524]()

---

## 4.2. Recurrent Layers

Recurrent neural networks in SpeechBrain provide full-sequence and cell-based implementations designed for acoustic modeling and autoregressive sequence decoding. They support bidirectional processing, packed sequences, custom initial states, and integrated dropout.

For complete explanations of `RNN`, `LSTM`, `GRU`, `LiGRU`, `QuasiRNN`, cell wrappers, `AttentionalRNNDecoder`, and embedding dropouts, see [Recurrent Layers](#4.2).

Sources: [speechbrain/nnet/RNN.py:65-303]()

---

## 4.3. Normalization and Pooling

Normalization layers stabilize deep network training across varying batch sizes and sequence lengths, while pooling layers compress temporal or spatial dimensions to form compact representations.

For coverage of `BatchNorm1d`, `BatchNorm2d`, `LayerNorm`, `InstanceNorm`, `GroupNorm`, `PCEN`, spatial pooling (`Pooling1d`, `Pooling2d`), and statistical/attention-based pooling strategies, see [Normalization and Pooling](#4.3).

Sources: [speechbrain/nnet/normalization.py:13-109](), [speechbrain/nnet/pooling.py:21-367]()

---

## 4.4. Sequential Containers and Composition

Sequential containers automate layer composition, shape inference, and argument propagation. They allow dynamic chaining of arbitrary PyTorch modules while correctly forwarding relative sequence lengths to recurrent or normalization layers.

For documentation on `Sequential`, `LengthsCapableSequential`, `ModuleList`, `ConnectBlocks`, call chains (`LengthsCapableChain`), and adapters for parameter-efficient tuning, see [Sequential Containers and Composition](#4.4).

Sources: [speechbrain/nnet/containers.py:20-213](), [speechbrain/utils/callchains.py:50-111]()

---

## 4.5. Complex and Quaternion Networks

Phase-aware speech enhancement, acoustic separation, and multi-channel processing often require operating in the complex or quaternion domains. SpeechBrain provides dedicated layers that extend standard neural network operations to complex and hypercomplex number spaces.

For details on complex-valued and quaternion-valued layers (`c_CNN`, `c_RNN`, `q_CNN`, `q_RNN`, `q_ops`) and their speech processing use cases, see [Complex and Quaternion Networks](#4.5).

Sources: [speechbrain/nnet/CNN.py:1-25]()

---

# Page: Convolutional Layers

# Convolutional Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/CRDNN.py](speechbrain/lobes/models/CRDNN.py)
- [speechbrain/nnet/CNN.py](speechbrain/nnet/CNN.py)
- [speechbrain/nnet/RNN.py](speechbrain/nnet/RNN.py)
- [speechbrain/nnet/containers.py](speechbrain/nnet/containers.py)
- [speechbrain/nnet/linear.py](speechbrain/nnet/linear.py)
- [speechbrain/nnet/normalization.py](speechbrain/nnet/normalization.py)
- [speechbrain/nnet/pooling.py](speechbrain/nnet/pooling.py)
- [speechbrain/utils/callchains.py](speechbrain/utils/callchains.py)
- [tests/unittests/test_callchains.py](tests/unittests/test_callchains.py)
- [tests/unittests/test_containers.py](tests/unittests/test_containers.py)

</details>



## Purpose and Scope

This page documents the convolutional layer implementations in SpeechBrain's neural network module. These layers provide building blocks for spatial feature extraction in speech and audio processing tasks. The implementations include standard 1D and 2D convolutions, specialized learnable filter banks (`SincConv`, `GaborConv1d`), transposed convolutions for upsampling, and efficient variants like depthwise separable convolutions.

For recurrent layers (LSTM, GRU, etc.), see [Recurrent Layers](#4.2). For normalization and pooling operations typically used alongside convolutions, see [Normalization and Pooling](#4.3). For composite architectures like CRDNN that combine convolutional and recurrent components, see [CRDNN and Composite Architectures](#5.4).

Sources: [speechbrain/nnet/CNN.py:1-29]()

## Convolutional Layer Classes

All convolutional layers are implemented in `speechbrain/nnet/CNN.py`. The module provides main classes that serve different purposes in speech processing architectures:

```mermaid
graph TB
    subgraph "Standard Convolutions"
        Conv1d["Conv1d<br/>1D temporal convolution"]
        Conv2d["Conv2d<br/>2D time-frequency convolution"]
    end
    
    subgraph "Learnable Filter Banks"
        SincConv["SincConv<br/>Learnable sinc filters<br/>Raw waveform processing"]
        GaborConv["GaborConv1d<br/>Learnable Gabor filters<br/>Time-frequency analysis"]
    end
    
    subgraph "Transposed Convolutions"
        ConvTranspose["ConvTranspose1d<br/>Upsampling via deconvolution"]
    end
    
    subgraph "Efficient Variants"
        DepthwiseSep1d["DepthwiseSeparableConv1d<br/>Factorized convolution"]
        DepthwiseSep2d["DepthwiseSeparableConv2d<br/>2D factorized convolution"]
    end
    
    Conv1d -.->|"used in"| DepthwiseSep1d
    Conv2d -.->|"used in"| DepthwiseSep2d
    DepthwiseSep1d -.->|"pointwise"| Conv1d
    DepthwiseSep2d -.->|"pointwise"| Conv2d
```

Sources: [speechbrain/nnet/CNN.py:1-1193]()

## Standard Convolution Layers

### Conv1d

The `Conv1d` class implements 1-dimensional convolution for temporal feature extraction. It wraps `torch.nn.Conv1d` but provides additional SpeechBrain-specific functionality.

**Key Features:**
- **Input convention**: Expects `(batch, time, channels)` by default
- **Padding modes**: `"same"`, `"valid"`, `"causal"`
- **Weight normalization**: Optional via `weight_norm=True`
- **Initialization options**: `"kaiming"`, `"zero"`, `"normal"`, or default PyTorch initialization
- **Shape inference**: Automatically determines input channels from `input_shape`

**Configuration Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `out_channels` | int | Number of output channels |
| `kernel_size` | int | Size of convolutional kernel |
| `stride` | int | Stride factor (decimation when > 1) |
| `dilation` | int | Dilation factor for dilated convolution |
| `padding` | str | `"same"`, `"valid"`, or `"causal"` |
| `groups` | int | Number of grouped connections |
| `bias` | bool | Whether to include bias term |
| `skip_transpose` | bool | If True, expects batch x channel x time |
| `weight_norm` | bool | Apply weight normalization |
| `conv_init` | str | Weight initialization method |

**Example Usage:**
```python
inp_tensor = torch.rand([10, 40, 16])  # batch, time, channels
conv = Conv1d(input_shape=inp_tensor.shape, out_channels=8, kernel_size=5)
out_tensor = conv(inp_tensor)  # shape: [10, 40, 8]
```

Sources: [speechbrain/nnet/CNN.py:314-526]()

### Conv2d

The `Conv2d` class implements 2-dimensional convolution for time-frequency feature extraction (e.g., from spectrograms). It wraps `torch.nn.Conv2d` with SpeechBrain conventions.

**Key Features:**
- **Input convention**: Expects `(batch, time, freq, channels)` by default
- **Swap option**: Can swap time/freq dimensions via `swap=True`
- **Max norm constraint**: Optional weight constraint via `max_norm`
- **Causal padding**: Supports causal convolution on the first spatial dimension

**Configuration Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `out_channels` | int | Number of output channels |
| `kernel_size` | tuple | Kernel size `(time_kernel, freq_kernel)` |
| `stride` | tuple | Stride for each dimension |
| `dilation` | tuple | Dilation for each dimension |
| `padding` | str | `"same"`, `"valid"`, or `"causal"` |
| `max_norm` | float | Maximum norm constraint for weights |
| `swap` | bool | Swap time/frequency axes |

Sources: [speechbrain/nnet/CNN.py:528-780]()

## Specialized Learnable Filter Banks

### SincConv

The `SincConv` layer implements learnable sinc filters for processing raw audio waveforms. This approach, introduced in the SincNet paper, learns filter bank parameters (low frequency and bandwidth) rather than arbitrary filter coefficients, providing strong inductive bias for audio processing.

**Architecture:**

```mermaid
graph LR
    Input["Raw Waveform<br/>(batch, time)"]
    Params["Learnable Parameters<br/>low_hz_, band_hz_"]
    Sinc["Sinc Filter Bank<br/>Generation"]
    Window["Hamming Window<br/>Application"]
    Conv["Grouped Convolution<br/>groups=in_channels"]
    Output["Filtered Features<br/>(batch, time, out_channels)"]
    
    Input --> Conv
    Params --> Sinc
    Sinc --> Window
    Window --> Conv
    Conv --> Output
```

**Mathematical Formulation:**

The layer creates bandpass filters where:
- Low cutoff frequency: `low_hz = min_low_hz + |low_hz_|`
- High cutoff frequency: `high_hz = low_hz + min_band_hz + |band_hz_|`
- Filters are initialized uniformly in Mel scale

**Key Implementation Details:**
1. **Initialization**: Filterbanks spaced equally in Mel scale [speechbrain/nnet/CNN.py:238-273]()
2. **Filter generation**: Dynamic sinc filter computation each forward pass [speechbrain/nnet/CNN.py:194-236]()
3. **Windowing**: Hamming window applied to reduce spectral leakage
4. **Symmetry**: Only half the filter computed (exploiting symmetry)

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `out_channels` | int | Number of filters (must be divisible by `in_channels`) |
| `kernel_size` | int | Filter length (must be odd) |
| `sample_rate` | int | Audio sampling rate (default: 16000 Hz) |
| `min_low_hz` | float | Minimum low frequency (default: 50 Hz) |
| `min_band_hz` | float | Minimum bandwidth (default: 50 Hz) |

Sources: [speechbrain/nnet/CNN.py:30-312]()

### GaborConv1d

The `GaborConv1d` layer implements learnable Gabor filters, which are Gaussian-windowed sinusoids effective for time-frequency analysis. This is used in learnable frontend architectures like LEAF. Impulse response generation utilizes signal processing routines from `speechbrain.processing.signal_processing`.

Sources: [speechbrain/nnet/CNN.py:1-25](), [speechbrain/processing/signal_processing.py:21-25]()

## Transposed Convolution

### ConvTranspose1d

The `ConvTranspose1d` layer implements 1D transposed convolution (also called deconvolution) for upsampling operations. This is commonly used in encoder-decoder architectures for speech enhancement or generation tasks.

**Padding Modes:**

The layer provides intelligent padding computation to achieve desired output dimensions:

| Padding Mode | Description | Use Case |
|--------------|-------------|----------|
| `"same"` | Output size ≈ input size | Autoencoder with matching dimensions |
| `"factor"` | Output size ≈ input size × stride | Upsampling by stride factor |
| `"valid"` | No padding | Custom output size control |
| integer | Manual padding value | Fine-grained control |

**Example: Conv1d + ConvTranspose1d Round-trip:**

```python
# Downsample with Conv1d
signal = torch.rand([1, 100])  # batch, time
conv1d = Conv1d(input_shape=signal.shape, out_channels=1, 
                kernel_size=3, stride=2)
conv_out = conv1d(signal)  # shape: [1, 50, 1]

# Upsample with ConvTranspose1d
conv_t = ConvTranspose1d(input_shape=conv_out.shape, out_channels=1,
                         kernel_size=3, stride=2, padding=1)
signal_rec = conv_t(conv_out, output_size=[100])  # shape: [1, 100, 1]
```

Sources: [speechbrain/nnet/CNN.py:782-1035]()

## Efficient Convolution Variants

### Depthwise Separable Convolutions

Depthwise separable convolutions factorize a standard convolution into two operations: a depthwise convolution (spatial filtering per channel) followed by a pointwise convolution (1×1 conv for channel mixing). This reduces parameters and computation significantly.

```mermaid
graph LR
    Input["Input<br/>(B, T, C_in)"]
    Depthwise["Depthwise Conv<br/>groups=C_in<br/>Spatial filtering"]
    Pointwise["Pointwise Conv<br/>kernel=1<br/>Channel mixing"]
    Output["Output<br/>(B, T, C_out)"]
    
    Input --> Depthwise
    Depthwise --> Pointwise
    Pointwise --> Output
```

**Parameter Reduction:**

For input channels `C_in`, output channels `C_out`, and kernel size `K`:
- **Standard convolution**: `K × C_in × C_out` parameters
- **Depthwise separable**: `K × C_in + C_in × C_out` parameters
- **Reduction factor**: Approximately `C_out / (C_out + K)` when `C_in = C_out`

**Implementations:**

Both 1D and 2D variants are provided:

| Class | Use Case | Implementation |
|-------|----------|----------------|
| `DepthwiseSeparableConv1d` | Temporal convolutions | Uses `Conv1d` with `groups=in_channels` |
| `DepthwiseSeparableConv2d` | Spectro-temporal convolutions | Uses `Conv2d` with `groups=in_channels` |

Sources: [speechbrain/nnet/CNN.py:1037-1193]()

## Common Features and Design Patterns

### Padding Management

All convolutional layers implement consistent padding logic through internal padding management methods:

```mermaid
graph TD
    Start["Input: x, kernel_size,<br/>dilation, stride"]
    PadCheck{"padding mode?"}
    Same["'same'<br/>Preserve dimension"]
    Causal["'causal'<br/>Left padding only"]
    Valid["'valid'<br/>No padding"]
    CalcPad["Calculate padding<br/>via get_padding_elem()"]
    ApplyPad["Apply F.pad()<br/>with padding_mode"]
    Return["Return padded tensor"]
    
    Start --> PadCheck
    PadCheck -->|"same"| Same
    PadCheck -->|"causal"| Causal
    PadCheck -->|"valid"| Valid
    Same --> CalcPad
    CalcPad --> ApplyPad
    Causal --> ApplyPad
    Valid --> Return
    ApplyPad --> Return
```

**Key Implementation:**
- `"same"` padding: Computed via `get_padding_elem()` utility [speechbrain/nnet/CNN.py:1572]()
- `"causal"` padding: `num_pad = (kernel_size - 1) * dilation` applied to left only
- `padding_mode` options: `"reflect"`, `"constant"`, `"replicate"`, `"circular"`

Sources: [speechbrain/nnet/CNN.py:282-311](), [speechbrain/nnet/CNN.py:467-497](), [speechbrain/nnet/CNN.py:709-751]()

### Transpose Convention Handling

SpeechBrain uses `(batch, time, channel)` convention while PyTorch uses `(batch, channel, time)`. All layers handle this via the `skip_transpose` flag:

| `skip_transpose` | Input Expected | Output Produced | Use Case |
|------------------|----------------|-----------------|----------|
| `False` (default) | `(B, T, C)` | `(B, T, C')` | SpeechBrain pipelines |
| `True` | `(B, C, T)` | `(B, C', T)` | Direct PyTorch integration |

**Implementation Pattern:**
```python
def forward(self, x):
    if not self.skip_transpose:
        x = x.transpose(1, -1)  # (B,T,C) -> (B,C,T)
    
    # ... convolution operation ...
    
    if not self.skip_transpose:
        wx = wx.transpose(1, -1)  # (B,C',T) -> (B,T,C')
    return wx
```

Sources: [speechbrain/nnet/CNN.py:420-465](), [speechbrain/nnet/CNN.py:654-707]()

### Shape Inference

All convolutional layers support automatic input shape inference via `input_shape` parameter. The check methods determine the number of input channels and validate kernel sizes.

Sources: [speechbrain/nnet/CNN.py:174-192](), [speechbrain/nnet/CNN.py:499-521](), [speechbrain/nnet/CNN.py:753-775]()

### Weight Normalization

Layers support optional weight normalization via the `weight_norm` flag. When enabled, `torch.nn.utils.weight_norm()` is applied to the underlying convolution layer.

Sources: [speechbrain/nnet/CNN.py:417-418](), [speechbrain/nnet/CNN.py:523-525](), [speechbrain/nnet/CNN.py:777-779]()

## Integration with SpeechBrain Architectures

### Usage in CRDNN

Convolutional layers form the first stage of the CRDNN architecture, where they extract local features before RNN processing:

```mermaid
graph LR
    Input["Input Features<br/>(batch, time, freq)"]
    CNN["CNN Blocks<br/>Conv2d + Norm + Pooling"]
    Flatten["Flatten/Project<br/>Combine freq×channel"]
    RNN["RNN Layers<br/>Temporal modeling"]
    DNN["DNN Blocks<br/>Classification"]
    Output["Output<br/>(batch, time, neurons)"]
    
    Input --> CNN
    CNN --> Flatten
    Flatten --> RNN
    RNN --> DNN
    DNN --> Output
```

**CNN Block Structure in CRDNN:**

`CRDNN` utilizes convolutional blocks (`CNN_Block`) combining convolution, normalization, activation, pooling, and dropout [speechbrain/lobes/models/CRDNN.py:16-187]().

Sources: [speechbrain/lobes/models/CRDNN.py:16-187]()

### Usage with Pooling Layers

Convolutional layers are typically followed by pooling operations for dimension reduction and translation invariance:

```mermaid
graph TB
    Conv["Convolutional Layer<br/>Feature extraction"]
    Norm["Normalization<br/>BatchNorm/LayerNorm"]
    Activation["Activation<br/>ReLU/LeakyReLU/Swish"]
    Pool["Pooling Layer<br/>Max/Avg/Statistics"]
    
    Conv --> Norm
    Norm --> Activation
    Activation --> Pool
    
    subgraph "Common Pooling Types"
        Pooling1d["Pooling1d<br/>Time dimension"]
        Pooling2d["Pooling2d<br/>Time + Freq"]
    end
```

Sources: [speechbrain/nnet/pooling.py:21-229]()

### Sequential Composition

Convolutional layers integrate seamlessly with SpeechBrain's `Sequential` and `LengthsCapableSequential` containers for automatic shape inference [speechbrain/nnet/containers.py:20-163]().

Sources: [speechbrain/nnet/containers.py:20-163]()

## Utility Functions

### get_padding_elem

The `get_padding_elem()` function computes padding values for `"same"` padding mode to preserve input dimensions [speechbrain/nnet/CNN.py:1572]().

Sources: [speechbrain/nnet/CNN.py:1572]()

### get_padding_elem_transposed

The `get_padding_elem_transposed()` function computes padding for transposed convolutions to achieve target output dimensions [speechbrain/nnet/CNN.py:1572]().

Sources: [speechbrain/nnet/CNN.py:1572]()

## Performance Considerations

### Memory and Computational Efficiency

- **Standard Convolutions**: High representational power, higher parameter count (`K × C_in × C_out`).
- **Depthwise Separable Convolutions**: Factorized filtering significantly reduces parameter requirements and compute costs.
- **Grouped Convolutions**: Setting `groups > 1` reduces parameter scale proportionally.
- **Dilation**: Expands receptive field without adding parameters.

Sources: [speechbrain/nnet/CNN.py:314-1193]()

---

# Page: Recurrent Layers

# Recurrent Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/CRDNN.py](speechbrain/lobes/models/CRDNN.py)
- [speechbrain/lobes/models/RNNLM.py](speechbrain/lobes/models/RNNLM.py)
- [speechbrain/lobes/models/VanillaNN.py](speechbrain/lobes/models/VanillaNN.py)
- [speechbrain/lobes/models/Xvector.py](speechbrain/lobes/models/Xvector.py)
- [speechbrain/nnet/CNN.py](speechbrain/nnet/CNN.py)
- [speechbrain/nnet/RNN.py](speechbrain/nnet/RNN.py)
- [speechbrain/nnet/containers.py](speechbrain/nnet/containers.py)
- [speechbrain/nnet/dropout.py](speechbrain/nnet/dropout.py)
- [speechbrain/nnet/embedding.py](speechbrain/nnet/embedding.py)
- [speechbrain/nnet/linear.py](speechbrain/nnet/linear.py)
- [speechbrain/nnet/normalization.py](speechbrain/nnet/normalization.py)
- [speechbrain/nnet/pooling.py](speechbrain/nnet/pooling.py)
- [speechbrain/utils/callchains.py](speechbrain/utils/callchains.py)
- [tests/unittests/test_CNN.py](tests/unittests/test_CNN.py)
- [tests/unittests/test_RNN.py](tests/unittests/test_RNN.py)
- [tests/unittests/test_activations.py](tests/unittests/test_activations.py)
- [tests/unittests/test_callchains.py](tests/unittests/test_callchains.py)
- [tests/unittests/test_containers.py](tests/unittests/test_containers.py)
- [tests/unittests/test_dropout.py](tests/unittests/test_dropout.py)
- [tests/unittests/test_embedding.py](tests/unittests/test_embedding.py)
- [tests/unittests/test_linear.py](tests/unittests/test_linear.py)
- [tests/unittests/test_normalization.py](tests/unittests/test_normalization.py)
- [tests/unittests/test_pooling.py](tests/unittests/test_pooling.py)

</details>



## Purpose and Scope

This document covers the recurrent neural network (RNN) layer implementations in SpeechBrain's neural network building blocks located in `speechbrain/nnet/RNN.py` [speechbrain/nnet/RNN.py:1-20](). These layers process sequential data by maintaining hidden states across time steps, making them essential for temporal modeling in speech processing tasks such as automatic speech recognition, speaker recognition, and language modeling.

For convolutional layers, see [Convolutional Layers](#4.1). For attention mechanisms that can be used with RNNs, see [TransformerASR Framework](#5.1). For composite architectures that combine recurrent layers with other components, see [CRDNN and Composite Architectures](#5.4).

Sources: [speechbrain/nnet/RNN.py:1-20]()

---

## Overview

SpeechBrain provides two main categories of recurrent implementations alongside decoders and embedding modules:

1. **Sequence-level layers**: Process entire sequences in one forward pass (`RNN`, `LSTM`, `GRU`, `LiGRU`, `QuasiRNN`) [speechbrain/nnet/RNN.py:65-303]()
2. **Cell-level layers**: Process one timestep at a time for autoregressive decoding (`RNNCell`, `LSTMCell`, `GRUCell`) [speechbrain/nnet/RNN.py:423-765]()

All implementations follow SpeechBrain's convention of using `(batch, time, features)` tensor format and support variable-length sequences through packing/unpacking operations [speechbrain/nnet/RNN.py:26-63]().

**Recurrent Layer System Architecture**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        VanillaRNN["VanillaRNN"]
        LongShortTermMemory["LongShortTermMemory"]
        GatedRecurrentUnit["GatedRecurrentUnit"]
        LightGRU["LightGRU"]
        QuasiRecurrent["QuasiRecurrent"]
        SingleStepCells["SingleStepCells"]
        AttentionDecoder["AttentionDecoder"]
    end
    
    subgraph "CodeEntitySpace"
        RNN["speechbrain.nnet.RNN.RNN"]
        LSTM["speechbrain.nnet.RNN.LSTM"]
        GRU["speechbrain.nnet.RNN.GRU"]
        LiGRU["speechbrain.nnet.RNN.LiGRU"]
        QuasiRNN["speechbrain.nnet.RNN.QuasiRNN"]
        RNNCell["speechbrain.nnet.RNN.RNNCell"]
        LSTMCell["speechbrain.nnet.RNN.LSTMCell"]
        GRUCell["speechbrain.nnet.RNN.GRUCell"]
        AttentionalRNNDecoder["speechbrain.nnet.RNN.AttentionalRNNDecoder"]
        PackPadded["speechbrain.nnet.RNN.pack_padded_sequence"]
        PadPacked["speechbrain.nnet.RNN.pad_packed_sequence"]
    end
    
    VanillaRNN --> RNN
    LongShortTermMemory --> LSTM
    GatedRecurrentUnit --> GRU
    LightGRU --> LiGRU
    QuasiRecurrent --> QuasiRNN
    SingleStepCells --> RNNCell
    SingleStepCells --> LSTMCell
    SingleStepCells --> GRUCell
    AttentionDecoder --> AttentionalRNNDecoder
    
    RNN -.-> PackPadded
    LSTM -.-> PackPadded
    GRU -.-> PackPadded
    RNN -.-> PadPacked
    LSTM -.-> PadPacked
    GRU -.-> PadPacked
```

Sources: [speechbrain/nnet/RNN.py:1-968]()

---

## Sequence-Level Recurrent Layers

### RNN

The `RNN` class implements a vanilla recurrent neural network with `tanh` or `relu` activation [speechbrain/nnet/RNN.py:65-185](). It wraps PyTorch's `torch.nn.RNN` with SpeechBrain conventions and supports input shape inference and orthogonal initialization (`re_init=True`) [speechbrain/nnet/RNN.py:114-141]().

**Key Parameters:**
- `hidden_size`: Dimensionality of the output hidden state [speechbrain/nnet/RNN.py:74-75]()
- `num_layers`: Number of stacked RNN layers [speechbrain/nnet/RNN.py:83-84]()
- `nonlinearity`: Activation function (`"tanh"` or `"relu"`) [speechbrain/nnet/RNN.py:81-82]()
- `bidirectional`: If `True`, processes sequences in both directions [speechbrain/nnet/RNN.py:92-94]()
- `re_init`: If `True`, applies orthogonal initialization to recurrent weights [speechbrain/nnet/RNN.py:89-91]()

Sources: [speechbrain/nnet/RNN.py:65-185]()

### LSTM

The `LSTM` class implements Long Short-Term Memory networks, which maintain both hidden states and cell states to capture long-term dependencies [speechbrain/nnet/RNN.py:187-303](). It accepts input tensors formatted as `(batch, time, features)` or 4D tensors flattened as `(batch, time, features * channels)` [speechbrain/nnet/RNN.py:188-192]().

Sources: [speechbrain/nnet/RNN.py:187-303]()

### GRU

The `GRU` class implements Gated Recurrent Units, which use update and reset gates to control information flow without separate cell states [speechbrain/nnet/RNN.py:305-421](). It shares a configuration interface comparable to `LSTM` and `RNN` [speechbrain/nnet/RNN.py:305-341]().

Sources: [speechbrain/nnet/RNN.py:305-421]()

### Variable-Length Sequence Handling

All sequence-level layers support efficient processing of variable-length sequences through packing functions `pack_padded_sequence` and `pad_packed_sequence` [speechbrain/nnet/RNN.py:26-63, 171-183]().

**Sequence Packing Data Flow**

```mermaid
graph LR
    InputTensor["InputTensor"]
    LengthsTensor["LengthsTensor"]
    PackFunc["speechbrain.nnet.RNN.pack_padded_sequence"]
    PackedSeq["PackedSequence"]
    CoreRNN["speechbrain.nnet.RNN.RNN"]
    UnpackFunc["speechbrain.nnet.RNN.pad_packed_sequence"]
    OutputTensor["OutputTensor"]
    
    InputTensor --> PackFunc
    LengthsTensor --> PackFunc
    PackFunc --> PackedSeq
    PackedSeq --> CoreRNN
    CoreRNN --> UnpackFunc
    UnpackFunc --> OutputTensor
```

Sources: [speechbrain/nnet/RNN.py:26-63, 171-183]()

---

## Cell-Based Implementations

Cell-based layers process one timestep at a time, making them suitable for autoregressive decoders where inputs depend on previous outputs.

### RNNCell, LSTMCell, and GRUCell

- `RNNCell` implements a single-step vanilla RNN cell [speechbrain/nnet/RNN.py:423-537]().
- `GRUCell` implements a single-step Gated Recurrent Unit cell [speechbrain/nnet/RNN.py:539-649]().
- `LSTMCell` implements a single-step Long Short-Term Memory cell returning both hidden and cell states [speechbrain/nnet/RNN.py:651-765]().

Unit tests validate these cell implementations against full sequence equivalents [tests/unittests/test_RNN.py:136-168]().

Sources: [speechbrain/nnet/RNN.py:423-765](), [tests/unittests/test_RNN.py:136-168]()

---

## AttentionalRNNDecoder

The `AttentionalRNNDecoder` combines recurrent cells with attention mechanisms for sequence-to-sequence modeling [speechbrain/nnet/RNN.py:767-968]().

### Configuration and Attention Mechanisms

It integrates attention modules from `speechbrain.nnet.attention` such as `ContentBasedAttention`, `LocationAwareAttention`, and `KeyValueAttention` [speechbrain/nnet/RNN.py:16-20, 832-903](). The `forward_step()` method computes autoregressive steps combining decoder states, attention context vectors, and linear projections [speechbrain/nnet/RNN.py:932-968]().

Sources: [speechbrain/nnet/RNN.py:16-20, 767-968]()

---

## Helper Utilities

### Sequence Packing and Initialization

- `pack_padded_sequence(inputs, lengths)` converts SpeechBrain-formatted tensors to PyTorch's `PackedSequence` format [speechbrain/nnet/RNN.py:26-44]().
- `pad_packed_sequence(inputs)` converts `PackedSequence` back to padded tensor format [speechbrain/nnet/RNN.py:46-63]().
- `rnn_init(module)` applies orthogonal initialization to recurrent weights (`weight_hh_*`) and Xavier initialization to input connection weights (`weight_ih_*`) [speechbrain/nnet/RNN.py:141, 259, 377]().

Sources: [speechbrain/nnet/RNN.py:26-63, 141, 259, 377]()

---

## Integration with Composite Models

### CRDNN and RNNLM Integration

- `CRDNN` integrates recurrent classes like `LiGRU`, `LSTM`, `GRU`, or `RNN` between convolutional blocks and fully connected layers [speechbrain/lobes/models/CRDNN.py:48-59, 95, 158-185]().
- `RNNLM` builds language models using an `Embedding` layer, dropout, an RNN backbone (`rnn_class`), and a `Sequential` DNN container [speechbrain/lobes/models/RNNLM.py:17-101]().
- `LengthsCapableSequential` forwards length parameters through sequential layers containing RNNs [speechbrain/nnet/containers.py:165-189]().

Sources: [speechbrain/lobes/models/CRDNN.py:48-185](), [speechbrain/lobes/models/RNNLM.py:17-101](), [speechbrain/nnet/containers.py:165-189]()

---

# Page: Normalization and Pooling

# Normalization and Pooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/CRDNN.py](speechbrain/lobes/models/CRDNN.py)
- [speechbrain/nnet/CNN.py](speechbrain/nnet/CNN.py)
- [speechbrain/nnet/RNN.py](speechbrain/nnet/RNN.py)
- [speechbrain/nnet/containers.py](speechbrain/nnet/containers.py)
- [speechbrain/nnet/linear.py](speechbrain/nnet/linear.py)
- [speechbrain/nnet/normalization.py](speechbrain/nnet/normalization.py)
- [speechbrain/nnet/pooling.py](speechbrain/nnet/pooling.py)
- [speechbrain/utils/callchains.py](speechbrain/utils/callchains.py)
- [tests/unittests/test_callchains.py](tests/unittests/test_callchains.py)
- [tests/unittests/test_containers.py](tests/unittests/test_containers.py)

</details>



## Purpose and Scope

This page documents the normalization and pooling layers available in SpeechBrain, which are fundamental building blocks for neural network architectures. Normalization layers stabilize training by controlling activation distributions, while pooling layers reduce dimensionality and aggregate information across spatial or temporal dimensions.

For information about the convolutional layers that often precede these operations, see [Convolutional Layers](#4.1). For recurrent layers that may follow, see [Recurrent Layers](#4.2). For complete architectures that combine these components, see [CRDNN and Composite Architectures](#5.4).

## Architecture Overview

```mermaid
graph TB
    subgraph "Normalization Layers"
        BatchNorm["BatchNorm1d/2d<br/>speechbrain.nnet.normalization"]
        LayerNorm["LayerNorm<br/>speechbrain.nnet.normalization"]
        InstanceNorm["InstanceNorm1d/2d<br/>speechbrain.nnet.normalization"]
        GroupNorm["GroupNorm<br/>speechbrain.nnet.normalization"]
        PCEN["PCEN / ExponentialMovingAverage<br/>speechbrain.nnet.normalization"]
    end
    
    subgraph "Pooling Layers"
        Pooling1d["Pooling1d<br/>Max/Avg Pooling"]
        Pooling2d["Pooling2d<br/>2D Max/Avg Pooling"]
        StatisticsPooling["StatisticsPooling<br/>Mean/Std Aggregation"]
        AdaptivePool["AdaptivePool<br/>Adaptive Avg Pooling"]
        GaussianPool["GaussianLowpassPooling<br/>Learnable Smoothing"]
        AttentionPool["AttentionPooling<br/>Self-Attention Aggregation"]
    end
    
    subgraph "Common Usage Patterns"
        CNNBlock["CNN Block<br/>Conv → Norm → Activation → Pool"]
        RNNInput["RNN Input Processing<br/>Features → Norm → RNN"]
        EmbeddingHead["Embedding Extraction<br/>Features → StatisticsPooling → Linear"]
    end
    
    BatchNorm --> CNNBlock
    LayerNorm --> CNNBlock
    Pooling1d --> CNNBlock
    Pooling2d --> CNNBlock
    
    LayerNorm --> RNNInput
    BatchNorm --> RNNInput
    
    StatisticsPooling --> EmbeddingHead
    AttentionPool --> EmbeddingHead
```

**Sources:** `[speechbrain/nnet/normalization.py:1-668]()`, `[speechbrain/nnet/pooling.py:1-610]`, `[speechbrain/lobes/models/CRDNN.py:1-315]()`

## Normalization Techniques

### Batch Normalization

SpeechBrain provides `BatchNorm1d` and `BatchNorm2d` wrappers around PyTorch's batch normalization that handle SpeechBrain's default tensor convention (`batch`, `time`, `channels`).

| Class | Input Shape | Purpose |
|-------|-------------|---------|
| `BatchNorm1d` | (batch, time, channels) | Normalizes across batch and time for each channel |
| `BatchNorm2d` | (batch, time, freq, channels) | Normalizes across batch for 2D features |

**Key Features:**
- **Transpose Handling:** Automatically transposes from SpeechBrain's `(batch, time, channels)` to PyTorch's `(batch, channels, time)` convention.
- **Combine Batch-Time Mode:** Optional `combine_batch_time=True` reshapes `(batch, time, channels)` to `(batch*time, channels)` for per-frame normalization.
- **Skip Transpose:** Set `skip_transpose=True` to use PyTorch's native convention directly.

```mermaid
graph LR
    Input["Input<br/>(B, T, C)"]
    Transpose["Transpose<br/>(B, C, T)"]
    BN["torch.nn.BatchNorm1d"]
    TransposeBack["Transpose<br/>(B, T, C)"]
    Output["Output<br/>(B, T, C)"]
    
    Input --> Transpose
    Transpose --> BN
    BN --> TransposeBack
    TransposeBack --> Output
```

**Implementation Details:**
- `[speechbrain/nnet/normalization.py:13-110]()` - `BatchNorm1d` with configurable transpose behavior.
- `[speechbrain/nnet/normalization.py:111-184]()` - `BatchNorm2d` for 4D inputs.
- Parameters: `eps=1e-05`, `momentum=0.1`, `affine=True`, `track_running_stats=True`.

**Sources:** `[speechbrain/nnet/normalization.py:13-184]()`, `[speechbrain/lobes/models/CRDNN.py:1-315]()`

### Layer Normalization

`LayerNorm` normalizes features across the channel dimension, making it particularly suitable for sequential models like Transformers and RNNs where batch statistics are unreliable.

**Advantages Over Batch Normalization:**
- No dependence on batch size (works with `batch_size=1`).
- No running statistics to track (simpler inference).
- Better for variable-length sequences.
- Preferred in Transformer architectures.

```mermaid
graph TB
    Input["Input: (B, T, C)<br/>Multiple samples, timesteps, channels"]
    
    subgraph "BatchNorm"
        BN_Compute["Compute μ, σ across<br/>batch and time dimensions"]
        BN_Normalize["Normalize each channel<br/>using batch/time statistics"]
    end
    
    subgraph "LayerNorm"
        LN_Compute["Compute μ, σ across<br/>channel dimension only"]
        LN_Normalize["Normalize using<br/>per-sample statistics"]
    end
    
    Input --> BN_Compute
    Input --> LN_Compute
    BN_Compute --> BN_Normalize
    LN_Compute --> LN_Normalize
```

**Implementation:**
- `[speechbrain/nnet/normalization.py:185-230]()` - Wrapper around `torch.nn.LayerNorm`.
- Accepts `input_size` or infers from `input_shape[2:]`.
- Used extensively in: `[speechbrain/lobes/models/CRDNN.py:114-187]()`.

**Sources:** `[speechbrain/nnet/normalization.py:185-230]()`, `[speechbrain/lobes/models/CRDNN.py:1-315]()`

### Instance and Group Normalization

**Instance Normalization** normalizes each sample and channel independently, useful for style transfer and GANs.
**Group Normalization** divides channels into groups and normalizes within each group, balancing between LayerNorm and InstanceNorm:
- Requires `num_groups` parameter.
- When `num_groups=1`: equivalent to LayerNorm.
- When `num_groups=num_channels`: equivalent to InstanceNorm.

| Normalization | Statistics Computed Over | Use Case |
|---------------|-------------------------|----------|
| BatchNorm | (Batch, Time) per channel | CNNs with large batches |
| LayerNorm | (Channels) per sample/time | Transformers, RNNs |
| InstanceNorm | (Time) per sample/channel | Style-sensitive tasks |
| GroupNorm | (Channels in group) per sample | Small batch sizes |

**Sources:** `[speechbrain/nnet/normalization.py:1-668]()`

### Per-Channel Energy Normalization (PCEN)

PCEN is a learnable frontend normalization designed for robust audio feature extraction, particularly for keyword spotting and far-field scenarios.

**Architecture:**

```mermaid
graph LR
    Input["Audio Features<br/>(B, T, C)"]
    EMA["ExponentialMovingAverage<br/>Smooth over time"]
    Normalize["Per-channel division<br/>x / (ε + EMA)^α"]
    Root["Root compression<br/>(x + δ)^(1/r) - δ^(1/r)"]
    Output["Normalized Output<br/>(B, T, C)"]
    
    Input --> EMA
    Input --> Normalize
    EMA --> Normalize
    Normalize --> Root
    Root --> Output
```

**Learnable Parameters:**
- `alpha`: Controls normalization strength (default: 0.96).
- `delta`: Bias term for stability (default: 2.0).
- `root`: Root compression factor (default: 2.0).
- `smooth_coef`: EMA smoothing coefficient (default: 0.04).

**Two Variants:**
1. **Original PCEN**: Shared smoothing coefficient across channels.
2. **sPCEN**: Per-channel smoothing coefficients (`per_channel_smooth_coef=True`).

**Implementation:**
- `[speechbrain/nnet/normalization.py:1-668]()` - `PCEN` class with learnable parameters and `ExponentialMovingAverage` for temporal smoothing.

**Sources:** `[speechbrain/nnet/normalization.py:1-668]()`

## Pooling Techniques

### Standard Pooling Operations

#### Pooling1d

Reduces temporal dimension using max or average pooling. Supports both 3D tensors `(batch, time, channels)` and 4D tensors `(batch, time, freq, channels)`.

**Parameters:**

| Parameter | Description |
|-----------|-------------|
| `pool_type` | "max" or "avg" |
| `kernel_size` | Size of pooling window |
| `stride` | Defaults to `kernel_size` (non-overlapping) |
| `pool_axis` | Dimension to pool (default: 1 for time) |
| `input_dims` | 3 or 4 to select underlying implementation |

**Implementation Strategy:**
```mermaid
graph LR
    Input["Input<br/>(B, T, C)"]
    Transpose1["Move pool_axis to end<br/>(B, C, T)"]
    Pool["torch.nn.MaxPool1d or<br/>torch.nn.AvgPool1d"]
    Transpose2["Restore original axis<br/>(B, T', C)"]
    Output["Output<br/>(B, T', C)"]
    
    Input --> Transpose1
    Transpose1 --> Pool
    Pool --> Transpose2
    Transpose2 --> Output
```

**Code Reference:** `[speechbrain/nnet/pooling.py:21-134]()`

#### Pooling2d

Reduces dimensions along two spatial axes simultaneously, commonly used after 2D convolutions on spectrograms.

```mermaid
graph TB
    Input["Input Spectrogram<br/>(B, T, F, C)"]
    Reshape["Reshape for pooling<br/>Move T, F to last dims"]
    Pool2D["torch.nn.MaxPool2d or<br/>torch.nn.AvgPool2d<br/>kernel_size=(kt, kf)"]
    ReshapeBack["Restore to<br/>(B, T', F', C)"]
    Output["Downsampled Output<br/>(B, T', F', C)"]
    
    Input --> Reshape
    Reshape --> Pool2D
    Pool2D --> ReshapeBack
    ReshapeBack --> Output
```

**Code Reference:** `[speechbrain/nnet/pooling.py:136-230]()`

**Usage Example in CRDNN:**
- `[speechbrain/lobes/models/CRDNN.py:128-137]()` - CNN blocks or time pooling use `Pooling1d`.

**Sources:** `[speechbrain/nnet/pooling.py:1-230]()`, `[speechbrain/lobes/models/CRDNN.py:1-315]()`

### Statistics Pooling

`StatisticsPooling` computes mean and/or standard deviation across the temporal dimension, producing fixed-size embeddings from variable-length sequences. Essential for speaker recognition and language identification tasks.

**Output Combinations:**

| `return_mean` | `return_std` | Output Shape | Use Case |
|---------------|--------------|--------------|----------|
| True | True | (B, 1, 2*C) | Full statistics (default) |
| True | False | (B, 1, C) | Mean pooling only |
| False | True | (B, 1, C) | Std pooling only |

**Length-Aware Processing:**
- When `lengths` is provided: Excludes padding from statistics computation.
- When `lengths` is None: Computes statistics over entire time dimension.
- Adds small Gaussian noise to mean for regularization.

```mermaid
graph TB
    Input["Variable Length Input<br/>(B, T, C)<br/>with lengths tensor"]
    
    subgraph "Per Sample Processing"
        Truncate["Truncate to actual length<br/>x[b, :lengths[b], :]"]
        ComputeMean["Compute Mean<br/>μ = mean(x, dim=1)"]
        ComputeStd["Compute Std<br/>σ = std(x, dim=1)"]
        AddNoise["Add ε-Gaussian noise to μ"]
    end
    
    Concat["Concatenate<br/>[μ, σ] → (B, 1, 2*C)"]
    Output["Fixed-Size Embedding<br/>(B, 1, 2*C)"]
    
    Input --> Truncate
    Truncate --> ComputeMean
    Truncate --> ComputeStd
    ComputeMean --> AddNoise
    AddNoise --> Concat
    ComputeStd --> Concat
    Concat --> Output
```

**Implementation:** `[speechbrain/nnet/pooling.py:1-609]()`

**Sources:** `[speechbrain/nnet/pooling.py:1-609]()`

### Adaptive, Gaussian, and Attention Pooling

- **Adaptive Pooling (`AdaptivePool`)**: Performs adaptive average pooling to produce a specific output size regardless of input dimensions (`[speechbrain/nnet/pooling.py:1-609]()`).
- **Gaussian Lowpass Pooling (`GaussianLowpassPooling`)**: Implements learnable Gaussian filtering for smooth downsampling with trainable filter parameters (`[speechbrain/nnet/pooling.py:1-609]()`).
- **Attention Pooling (`AttentionPooling`)**: Uses self-attention to aggregate information across the time dimension, assigning learned importance weights to different time steps (`[speechbrain/nnet/pooling.py:1-609]()`).

**Sources:** `[speechbrain/nnet/pooling.py:1-609]()`

## Integration Patterns

### CRDNN Architecture Integration

The CRDNN model demonstrates typical usage patterns for normalization and pooling:

```mermaid
graph TB
    Input["Input<br/>(B, T, C)"]
    
    subgraph "CNN Block Pattern"
        Conv1["Conv2d"]
        Norm1["LayerNorm"]
        Act1["LeakyReLU"]
        Conv2["Conv2d"]
        Norm2["LayerNorm"]
        Act2["LeakyReLU"]
        Pool["Pooling1d or Pooling2d"]
        Drop["Dropout2d"]
    end
    
    subgraph "Optional Time Pooling"
        TimePool["Pooling1d<br/>pool_axis=1<br/>reduces time dimension"]
    end
    
    subgraph "DNN Block Pattern"
        Linear["Linear"]
        BNorm["BatchNorm1d"]
        ActDNN["LeakyReLU"]
        DropDNN["Dropout"]
    end
    
    Input --> Conv1
    Conv1 --> Norm1
    Norm1 --> Act1
    Act1 --> Conv2
    Conv2 --> Norm2
    Norm2 --> Act2
    Act2 --> Pool
    Pool --> Drop
    Drop --> TimePool
    TimePool --> Linear
    Linear --> BNorm
    BNorm --> ActDNN
    ActDNN --> DropDNN
```

**CNN Block Details:**
- `[speechbrain/lobes/models/CRDNN.py:114-127]()` - `CNN_Block` composition.

**Sources:** `[speechbrain/lobes/models/CRDNN.py:1-315]()`

## Performance Considerations

**BatchNorm Behavior:**
- Training: Uses batch statistics, updates running mean/std.
- Inference: Uses running statistics (requires `track_running_stats=True`).
- Call `model.eval()` to switch to inference mode.

**Layer/Group/InstanceNorm:**
- No running statistics (same computation in train/eval).
- Simpler inference deployment.

**Sources:** `[speechbrain/nnet/normalization.py:1-669]`, `[speechbrain/nnet/pooling.py:1-609]()`

---

# Page: Sequential Containers and Composition

# Sequential Containers and Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/CRDNN.py](speechbrain/lobes/models/CRDNN.py)
- [speechbrain/nnet/CNN.py](speechbrain/nnet/CNN.py)
- [speechbrain/nnet/RNN.py](speechbrain/nnet/RNN.py)
- [speechbrain/nnet/adapters.py](speechbrain/nnet/adapters.py)
- [speechbrain/nnet/containers.py](speechbrain/nnet/containers.py)
- [speechbrain/nnet/linear.py](speechbrain/nnet/linear.py)
- [speechbrain/nnet/normalization.py](speechbrain/nnet/normalization.py)
- [speechbrain/nnet/pooling.py](speechbrain/nnet/pooling.py)
- [speechbrain/utils/callchains.py](speechbrain/utils/callchains.py)
- [tests/unittests/test_adapters.py](tests/unittests/test_adapters.py)
- [tests/unittests/test_callchains.py](tests/unittests/test_callchains.py)
- [tests/unittests/test_containers.py](tests/unittests/test_containers.py)

</details>



## Purpose and Scope

This document describes SpeechBrain's container modules, call chain utilities, and parameter-efficient tuning adapters for composing neural network architectures from basic building blocks. These components enable automatic shape inference, flexible module chaining, variable-length sequence handling (`lengths`), shortcut connection patterns, and parameter-efficient adaptation (e.g., LoRA). 

For information about the basic building blocks themselves (convolutional layers, RNNs, normalization), see [Convolutional Layers](#4.1), [Recurrent Layers](#4.2), and [Normalization and Pooling](#4.3). For complete architectures built using these containers, see [CRDNN and Composite Architectures](#5.4).

---

## Overview of Container Classes and Composition Utilities

SpeechBrain provides several core classes and utilities for composing and adapting neural networks:

| Class / Utility | Module Path | Purpose | Key Features |
|-----------------|-------------|---------|--------------|
| `Sequential` | `speechbrain.nnet.containers` | Chain modules with shape inference | Named layer access, `input_shape` propagation |
| `LengthsCapableSequential` | `speechbrain.nnet.containers` | Sequential passing `lengths` to RNNs | Automatic detection of length-aware layers |
| `LengthsCapableChain` | `speechbrain.utils.callchains` | Lightweight function/callable chain | Handles `lengths` or `wav_lens` arguments |
| `ConnectBlocks` | `speechbrain.nnet.containers` | Add shortcut connections between blocks | Residual, dense, and skip connection patterns |
| `ModuleList` | `speechbrain.nnet.containers` | Wrapper around `torch.nn.ModuleList` | Backward compatibility with older models |
| `AdaptedModel` | `speechbrain.nnet.adapters` | Parameter-efficient tuning wrapper | Replaces layers with adapters, freezes base model |

```mermaid
graph TB
    subgraph "Container and Composition Hierarchy"
        TorchModuleDict["torch.nn.ModuleDict"]
        Sequential["Sequential<br/>speechbrain.nnet.containers"]
        LengthsCapable["LengthsCapableSequential<br/>speechbrain.nnet.containers"]
        ConnectBlocks["ConnectBlocks<br/>speechbrain.nnet.containers"]
        ModuleList["ModuleList<br/>speechbrain.nnet.containers"]
        TorchModule["torch.nn.Module"]
        AdaptedModel["AdaptedModel<br/>speechbrain.nnet.adapters"]
        LengthsCapableChain["LengthsCapableChain<br/>speechbrain.utils.callchains"]
    end
    
    subgraph "Application: CRDNN & Adapters"
        CRDNN["CRDNN<br/>speechbrain.lobes.models.CRDNN"]
        LoRA["LoRA<br/>speechbrain.nnet.adapters"]
    end
    
    TorchModuleDict --> Sequential
    Sequential --> LengthsCapable
    TorchModule --> ConnectBlocks
    TorchModule --> ModuleList
    Sequential --> CRDNN
    TorchModule --> AdaptedModel
    AdaptedModel --> LoRA
```

**Sources:** [speechbrain/nnet/containers.py:20-409](), [speechbrain/utils/callchains.py:50-117](), [speechbrain/nnet/adapters.py:25-173]()

---

## The Sequential Container

### Basic Functionality

The `Sequential` class extends `torch.nn.ModuleDict` to provide automatic shape inference during construction. Unlike PyTorch's `torch.nn.Sequential`, SpeechBrain's `Sequential` can infer the input shape for each layer based on the output shape of the previous layer.

```mermaid
graph LR
    Input["Input Tensor<br/>[batch, time, features]"] --> Layer1["Layer 1<br/>inferred input_shape"]
    Layer1 --> Layer2["Layer 2<br/>inferred input_shape"]
    Layer2 --> Layer3["Layer 3<br/>inferred input_shape"]
    Layer3 --> Output["Output Tensor"]
    
    InputShape["input_shape<br/>provided at init"] -.propagates.-> Layer1
    Layer1 -.get_output_shape.-> Layer2
    Layer2 -.get_output_shape.-> Layer3
```

**Example Usage:**

[speechbrain/nnet/containers.py:40-51]()

```python
>>> inputs = torch.rand(10, 40, 50)
>>> model = Sequential(input_shape=inputs.shape)
>>> model.append(Linear, n_neurons=100, layer_name="layer1")
>>> model.append(Linear, n_neurons=200, layer_name="layer2")
>>> outputs = model(inputs)
>>> outputs.shape
torch.Size([10, 40, 200])
```

**Sources:** [speechbrain/nnet/containers.py:20-163]()

### Shape Inference Mechanism

The shape inference process occurs in the `append()` method:

1. **Check if layer constructor accepts `input_shape`** - Uses `inspect.getfullargspec()` to check if the layer class has an `input_shape` parameter [speechbrain/nnet/containers.py:114-117]()

2. **Compute current output shape** - Calls `get_output_shape()` which runs a dummy forward pass with the current `self.input_shape` [speechbrain/nnet/containers.py:129-142]()

3. **Pass inferred shape to new layer** - The new layer is constructed with the computed `input_shape`

4. **Handle variable dimensions** - `None` dimensions are replaced with arbitrary values (1 for batch, 256 for other dimensions) during shape computation [speechbrain/nnet/containers.py:66-75]()

```mermaid
graph TD
    Append["append(layer, **kwargs)"]
    CheckArg["Check if layer accepts<br/>'input_shape' argument"]
    GetShape["get_output_shape()<br/>Run dummy forward pass"]
    Construct["Construct layer with<br/>input_shape=computed_shape"]
    AddModule["add_module(layer_name, layer)"]
    
    Append --> CheckArg
    CheckArg -->|Yes| GetShape
    CheckArg -->|No| Construct
    GetShape --> Construct
    Construct --> AddModule
```

**Sources:** [speechbrain/nnet/containers.py:85-127]()

### Named Layer Access

Layers can be accessed by their assigned names using dot notation, since `Sequential` extends `torch.nn.ModuleDict`:

```python
>>> model.layer1(inputs)  # Access first layer
>>> model.layer2(model.layer1(inputs))  # Manual composition
```

Layer names are automatically managed: if a name already exists, `_{count}` is appended [speechbrain/nnet/containers.py:104-110]().

**Sources:** [speechbrain/nnet/containers.py:20-52]()

### Forward Pass Behavior

The `forward()` method chains all layers sequentially, with special handling for layers that return tuples (e.g., RNNs that return `(output, hidden_state)`):

[speechbrain/nnet/containers.py:144-162]()

```python
def forward(self, x):
    for layer in self.values():
        x = layer(x)
        if isinstance(x, tuple):
            x = x[0]  # Use only first element
    return x
```

This ensures that hidden states from RNNs are discarded automatically, and only the output tensor propagates forward.

**Sources:** [speechbrain/nnet/containers.py:144-162]()

---

## LengthsCapableSequential

### Purpose and Motivation

Many SpeechBrain modules (RNNs, some normalization layers) require a `lengths` tensor to properly handle variable-length sequences with padding. `LengthsCapableSequential` automatically detects which layers need the `lengths` argument and passes it through the forward pass.

```mermaid
graph LR
    subgraph "Without LengthsCapableSequential"
        Input1["Input + lengths"] --> Conv1["Conv1d<br/>no lengths needed"]
        Conv1 --> RNN1["LSTM<br/>NEEDS lengths"]
        RNN1 -.manual passing.-> Linear1["Linear<br/>no lengths needed"]
    end
    
    subgraph "With LengthsCapableSequential"
        Input2["Input + lengths"] --> Conv2["Conv1d"]
        Conv2 --> RNN2["LSTM"]
        RNN2 --> Linear2["Linear"]
        Lengths["lengths"] -.auto-detected.-> RNN2
    end
```

**Sources:** [speechbrain/nnet/containers.py:165-213]()

### Automatic Length Detection

During `append()`, the class inspects each layer's `forward()` method signature to determine if it accepts a `lengths` parameter:

[speechbrain/nnet/containers.py:180-185]()

```python
def append(self, *args, **kwargs):
    super().append(*args, **kwargs)
    latest_forward_method = list(self.values())[-1].forward
    self.takes_lengths.append(lengths_arg_exists(latest_forward_method))
```

The `lengths_arg_exists()` utility function checks the method signature using `inspect` [referenced from speechbrain/utils/callchains.py:6-19].

**Sources:** [speechbrain/nnet/containers.py:180-186](), [speechbrain/utils/callchains.py:6-19]()

### Forward Pass with Lengths

The forward method iterates through layers, passing `lengths` only to those that need it:

[speechbrain/nnet/containers.py:187-212]()

```python
def forward(self, x, lengths=None):
    for layer, give_lengths in zip(self.values(), self.takes_lengths):
        if give_lengths:
            x = layer(x, lengths=lengths)
        else:
            x = x[0] if isinstance(layer, tuple) else layer(x)
        if isinstance(x, tuple):
            x = x[0]
    return x
```

**Note:** This module is **not JIT-compilable** because the compiler cannot determine ahead of time which layers receive the `lengths` argument [speechbrain/nnet/containers.py:170-173]().

**Sources:** [speechbrain/nnet/containers.py:187-212]()

---

## Call Chains: LengthsCapableChain

### Overview

`LengthsCapableChain` (`speechbrain.utils.callchains.LengthsCapableChain`) provides a lightweight, non-nn.Module alternative to `LengthsCapableSequential` for chaining arbitrary callables (functions or methods) that may conditionally require relative lengths or `wav_lens` [speechbrain/utils/callchains.py:50-61]().

```mermaid
graph LR
    Input["Input (x, lengths)"] --> Func1["callable 1<br/>(no lengths)"]
    Func1 --> Func2["callable 2<br/>(takes lengths)"]
    Func2 --> Func3["callable 3<br/>(takes wav_lens)"]
    Func3 --> Output["Processed Output"]
    
    Lengths["lengths / wav_lens"] -.inspected & dispatched.-> Func2
    Lengths -.inspected & dispatched.-> Func3
```

### Key Functions and Inspection

- `lengths_arg_exists(func)`: Inspects argument spec to check if `lengths` is accepted [speechbrain/utils/callchains.py:6-19]().
- `lengths_arg_name(func)`: Recognizes both general SpeechBrain convention (`lengths`) and HuggingFace integration lobes convention (`wav_lens`) [speechbrain/utils/callchains.py:25-47]().

**Sources:** [speechbrain/utils/callchains.py:1-117]()

---

## Shortcut Connections with ConnectBlocks

### Connection Types

`ConnectBlocks` implements three types of shortcut connection patterns:

| Type | Description | Formula |
|------|-------------|---------|
| **residual** | First block output added to final output | `out = x + block_n(...block_2(block_1(x)))` |
| **dense** | Each block receives all previous outputs | `out = concat(x, block_1(x), block_2(...))` |
| **skip** | All block outputs combined at end | `out = combine(x, block_1_out, ..., block_n_out)` |

```mermaid
graph TB
    subgraph "Residual Connection"
        X1["Input x"] --> Block1_R["Block 1"]
        Block1_R --> Block2_R["Block 2"]
        Block2_R --> Block3_R["Block 3"]
        X1 -.shortcut.-> Add_R["add"]
        Block3_R --> Add_R
        Add_R --> Out_R["Output"]
    end
    
    subgraph "Dense Connection"
        X2["Input x"] --> Block1_D["Block 1"]
        X2 -.concat.-> Block2_D["Block 2"]
        Block1_D --> Block2_D
        X2 -.concat.-> Block3_D["Block 3"]
        Block1_D -.concat.-> Block3_D
        Block2_D --> Block3_D
        Block3_D --> Out_D["Output"]
    end
    
    subgraph "Skip Connection"
        X3["Input x"] --> Block1_S["Block 1"]
        Block1_S --> Block2_S["Block 2"]
        Block2_S --> Block3_S["Block 3"]
        X3 -.collect.-> Combine["combine"]
        Block1_S -.collect.-> Combine
        Block2_S -.collect.-> Combine
        Block3_S -.collect.-> Combine
        Combine --> Out_S["Output"]
    end
```

**Sources:** [speechbrain/nnet/containers.py:252-409]()

### Construction Pattern

Blocks are defined by setting `end_of_block=True` when appending the last layer of each block:

[speechbrain/nnet/containers.py:277-289]()

```python
>>> model = ConnectBlocks(
...     input_shape=inputs.shape, shortcut_projection=True
... )
>>> model.append(Linear, n_neurons=10)
>>> model.append(Linear, n_neurons=10, end_of_block=True)  # End of block 1
>>> model.append(Linear, n_neurons=10)
>>> model.append(Linear, n_neurons=10, end_of_block=True)  # End of block 2
```

**Sources:** [speechbrain/nnet/containers.py:277-289]()

### Shortcut Projection

When `shortcut_projection=True`, a linear projection layer is added to match dimensions before combining:

[speechbrain/nnet/containers.py:346-364]()

```python
if self.shortcut_projection:
    projection_size = functools.reduce(
        operator.mul, dummy_output.shape[2:], 1
    )
    self.projections.append(
        Linear(
            n_neurons=projection_size,
            input_shape=shape,
            bias=False,
            combine_dims=True,
        )
    )
```

This handles cases where shortcuts and block outputs have different shapes.

**Sources:** [speechbrain/nnet/containers.py:346-364]()

### Combine Functions

The `shortcut_combine_fn` parameter specifies how to combine shortcuts with outputs. Default is `torch.add`, but can be any function:

[speechbrain/nnet/containers.py:271-275]()

```python
shortcut_combine_fn : str or function
    Either a pre-defined function (one of "add", "sub", "mul", "div",
    "avg", "cat") or a user-defined function that takes the shortcut
    and next input, and combines them
```

The combination happens in the `_combine()` method [speechbrain/nnet/containers.py:400-408]().

**Sources:** [speechbrain/nnet/containers.py:271-275](), [speechbrain/nnet/containers.py:400-408]()

---

## ModuleList Container

### Purpose

`ModuleList` is a simple wrapper around `torch.nn.ModuleList` with a `forward()` method. It's provided for backward compatibility with older SpeechBrain models that used a previous implementation of `Sequential`:

[speechbrain/nnet/containers.py:215-250]()

```python
class ModuleList(torch.nn.Module):
    """This class implements a wrapper to torch.nn.ModuleList with a forward()
    method to forward all the layers sequentially.
    For some pretrained model with the SpeechBrain older implementation of
    Sequential class, user can use this class to load those pretrained models
    """
```

**Sources:** [speechbrain/nnet/containers.py:215-250]()

### Basic Usage

Unlike `Sequential`, `ModuleList` does not perform shape inference and requires manually passing layer objects:

[speechbrain/nnet/containers.py:227-242]()

```python
>>> layers = [
...     Linear(n_neurons=100, input_size=50),
...     Linear(n_neurons=200, input_size=100),
... ]
>>> model = ModuleList(*layers)
>>> model.forward(inputs)
```

**Sources:** [speechbrain/nnet/containers.py:227-242]()

---

## Adapters for Parameter-Efficient Tuning

### Overview

SpeechBrain provides parameter-efficient fine-tuning (PEFT) capabilities through `speechbrain.nnet.adapters` [speechbrain/nnet/adapters.py:1-173](). The core container class for this is `AdaptedModel`, which wraps a pre-trained PyTorch module, freezes its base weights, and selectively injects adapters (such as LoRA) into target layers or linear/convolutional submodules [speechbrain/nnet/adapters.py:25-104]().

```mermaid
graph LR
    BaseModel["Pretrained Base Model<br/>(weights frozen)"] --> Matcher["Layer Selector<br/>target_layers / all_linear / all_conv"]
    Matcher --> Insert["AdaptedModel.insert_adapters()<br/>replaces target layers"]
    Insert --> Adapted["AdaptedModel<br/>(Base + Adapter modules trainable)"]
```

### AdaptedModel Class Structure

- **Freezing Base Parameters**: Iterates through `model_to_adapt.parameters()` and sets `requires_grad = False` [speechbrain/nnet/adapters.py:110-111]().
- **Target Selection**: Uses `fnmatch` wildcard pattern matching against model submodule names (`target_layers`, `unfrozen_layers`) [speechbrain/nnet/adapters.py:115-130]().
- **Checkpoint Integration**: Implements `@checkpoints.mark_as_saver` and `@checkpoints.mark_as_loader` hooks to save and load only trainable adapter parameters (`state_dict` filtering by `requires_grad`) [speechbrain/nnet/adapters.py:149-172]().

**Sources:** [speechbrain/nnet/adapters.py:25-173]()

---

## Composite Architecture Example: CRDNN

### Architecture Overview

The CRDNN (CNN→RNN→DNN) model demonstrates how to build complex architectures by extending `Sequential` and composing building blocks:

```mermaid
graph LR
    Input["Input<br/>[batch, time, features]"] --> CNN["CNN Blocks<br/>CNN_Block Sequential"]
    CNN --> TimePool["Time Pooling<br/>(optional)"]
    TimePool --> Proj["Projection Layer<br/>(optional)"]
    Proj --> RNN["RNN Layers<br/>LSTM/GRU/LiGRU"]
    RNN --> DNN["DNN Blocks<br/>DNN_Block Sequential"]
    DNN --> Output["Output<br/>[batch, time, dnn_neurons]"]
```

**Sources:** [speechbrain/lobes/models/CRDNN.py:16-197]()

### CRDNN Class Structure

`CRDNN` inherits from `Sequential` and uses its `append()` method to build the pipeline:

[speechbrain/lobes/models/CRDNN.py:16-197]()

```python
class CRDNN(sb.nnet.containers.Sequential):
    def __init__(
        self,
        input_size=None,
        input_shape=None,
        activation=torch.nn.LeakyReLU,
        cnn_blocks=2,
        cnn_channels=[128, 256],
        rnn_layers=4,
        rnn_neurons=512,
        dnn_blocks=2,
        dnn_neurons=512,
        ...
    ):
        super().__init__(input_shape=input_shape)
```

The constructor builds the architecture by appending components in sequence.

**Sources:** [speechbrain/lobes/models/CRDNN.py:83-196]()

---

## Design Patterns and Integration

### When to Use Each Container

```mermaid
graph TD
    Start["Need to compose modules?"]
    Start --> NeedShapeInf{"Need automatic<br/>shape inference?"}
    
    NeedShapeInf -->|Yes| NeedLengths{"Pass lengths<br/>to RNNs?"}
    NeedShapeInf -->|No| UseModuleList["Use ModuleList<br/>or plain Sequential"]
    
    NeedLengths -->|Yes| UseLengthsCapable["Use<br/>LengthsCapableSequential"]
    NeedLengths -->|No| NeedShortcuts{"Need shortcut<br/>connections?"}
    
    NeedShortcuts -->|Yes| UseConnectBlocks["Use ConnectBlocks<br/>with shortcut_type"]
    NeedShortcuts -->|No| UseSequential["Use Sequential"]
```

### Composing Custom Architectures

To create a reusable composite architecture:

1. **Extend Sequential** - Inherit from `Sequential` to get shape inference [speechbrain/lobes/models/CRDNN.py:16]().
2. **Pass input_shape to super** - Initialize with `super().__init__(input_shape=input_shape)` [speechbrain/lobes/models/CRDNN.py:112]().
3. **Use append() to build pipeline** - Add layers in order using `self.append()` [speechbrain/lobes/models/CRDNN.py:117-196]().
4. **Use nested Sequential for sub-blocks** - Create named sub-components as Sequential containers [speechbrain/lobes/models/CRDNN.py:115]().
5. **Provide named access** - Use `layer_name` parameter for component access [speechbrain/lobes/models/CRDNN.py:115]().

**Sources:** [speechbrain/lobes/models/CRDNN.py:16-197](), [speechbrain/nnet/containers.py:20-163]()

---

# Page: Complex and Quaternion Networks

# Complex and Quaternion Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/nnet/complex_networks/c_CNN.py](speechbrain/nnet/complex_networks/c_CNN.py)
- [speechbrain/nnet/complex_networks/c_linear.py](speechbrain/nnet/complex_networks/c_linear.py)
- [speechbrain/nnet/complex_networks/c_normalization.py](speechbrain/nnet/complex_networks/c_normalization.py)
- [speechbrain/nnet/complex_networks/c_ops.py](speechbrain/nnet/complex_networks/c_ops.py)
- [speechbrain/nnet/quaternion_networks/q_CNN.py](speechbrain/nnet/quaternion_networks/q_CNN.py)
- [speechbrain/nnet/quaternion_networks/q_RNN.py](speechbrain/nnet/quaternion_networks/q_RNN.py)
- [speechbrain/nnet/quaternion_networks/q_linear.py](speechbrain/nnet/quaternion_networks/q_linear.py)
- [speechbrain/nnet/quaternion_networks/q_normalization.py](speechbrain/nnet/quaternion_networks/q_normalization.py)
- [speechbrain/nnet/quaternion_networks/q_ops.py](speechbrain/nnet/quaternion_networks/q_ops.py)
- [speechbrain/nnet/quaternion_networks/q_pooling.py](speechbrain/nnet/quaternion_networks/q_pooling.py)
- [tests/unittests/test_quaternion_networks.py](tests/unittests/test_quaternion_networks.py)

</details>



## Purpose and Scope

Section 4.5 documents the complex-valued and quaternion-valued neural network building blocks implemented in SpeechBrain (`speechbrain/nnet/complex_networks` and `speechbrain/nnet/quaternion_networks`). These specialized architectures are designed to natively process multi-dimensional algebraic structures (such as Short-Time Fourier Transform coefficients, phase-aware speech representations, and multichannel audio features) without separating real and imaginary components into independent channels. This page covers tensor formatting rules, layer implementations (`CLinear`, `CConv1d`, `CBatchNorm`, `QLinear`, `QConv1d`, `QLSTM`, `QBatchNorm`, `QPooling2d`), optimization techniques like custom backpropagation, and primary speech processing use cases.

---

## 1. Complex-Valued Neural Networks

Complex-valued neural networks process data represented in the complex domain ($\mathbb{C}$). In SpeechBrain, a complex tensor of shape `[batch, time, features]` stores the real and imaginary parts concatenated along the feature or channel axis. Specifically, the feature dimension is divided in half (`in_features = input_shape[-1] // 2`), where the first half corresponds to the real component and the second half to the imaginary component [speechbrain/nnet/complex_networks/c_linear.py:21-27]().

### Core Components and Modules

*   **`CLinear`**: Implements a fully connected complex linear transformation $y = Wx + b$ using structured real and imaginary weight matrices [speechbrain/nnet/complex_networks/c_linear.py:21-24]().
*   **`CConv1d`**: Implements complex-valued 1D convolutions by constructing block matrices for the real and imaginary convolution filters [speechbrain/nnet/complex_networks/c_CNN.py:23-28]().
*   **`CBatchNorm`**: Implements complex batch normalization following Trabelsi et al., tracking multi-variate statistical covariances ($V_{rr}, V_{ii}, V_{ri}$) of complex activations [speechbrain/nnet/complex_networks/c_normalization.py:14-110]().
*   **Operations (`c_ops.py`)**: Provides helper utilities such as `get_real()`, `get_imag()`, `get_conjugate()`, `complex_linear_op()`, `complex_conv_op()`, and `unitary_init()` [speechbrain/nnet/complex_networks/c_ops.py:15-224]().

### Diagram: Complex Network Architecture to Code Entities

```mermaid
graph TD
    ComplexInputData["Complex Input Tensor [batch, time, 2*N]"] --> CLinear["CLinear (c_linear.py)"]
    ComplexInputData --> CConv1d["CConv1d (c_CNN.py)"]
    CLinear --> complex_linear_op["complex_linear_op (c_ops.py)"]
    CConv1d --> complex_conv_op["complex_conv_op (c_ops.py)"]
    complex_linear_op --> CBatchNorm["CBatchNorm (c_normalization.py)"]
    complex_conv_op --> CBatchNorm
    CBatchNorm --> MultiMean["multi_mean (c_ops.py)"]
```

Sources: `speechbrain/nnet/complex_networks/c_linear.py`, `speechbrain/nnet/complex_networks/c_CNN.py`, `speechbrain/nnet/complex_networks/c_normalization.py`, `speechbrain/nnet/complex_networks/c_ops.py`

---

## 2. Quaternion-Valued Neural Networks

Quaternion-valued neural networks extend complex numbers to four dimensions ($\mathbb{H}$), defined as $q = r + xi + yj + zk$. In SpeechBrain, quaternion tensors expect input feature dimensions or channel dimensions that are divisible by 4. The tensor is split into four equal components representing the real part ($r$) and three imaginary parts ($i, j, k$) [speechbrain/nnet/quaternion_networks/q_linear.py:25-32]().

### Core Components and Modules

*   **`QLinear`**: Fully connected quaternion linear layer utilizing the Hamilton product for quaternion matrix multiplication [speechbrain/nnet/quaternion_networks/q_linear.py:25-28](). Supports `spinor` transformations ($W x W^{-1}$) and custom memory-efficient backpropagation [speechbrain/nnet/quaternion_networks/q_linear.py:56-76]().
*   **`QConv1d` / `QConv2d`**: Quaternion convolutional layers supporting 1D and 2D spatial/temporal feature maps [speechbrain/nnet/quaternion_networks/q_CNN.py:28-35]().
*   **`QLSTM` & `QLSTM_Layer`**: Quaternion Recurrent Neural Network architecture featuring quaternion gate activations and weight initializations (`quaternion` or `unitary`) [speechbrain/nnet/quaternion_networks/q_RNN.py:18-124]().
*   **`QBatchNorm`**: Quaternion batch normalization scaling and centering variance across all four sub-components simultaneously [speechbrain/nnet/quaternion_networks/q_normalization.py:12-71]().
*   **`QPooling2d`**: Quaternion pooling supporting component-wise average pooling or max pooling by quaternion magnitude ($m = r^2 + i^2 + j^2 + k^2$) [speechbrain/nnet/quaternion_networks/q_pooling.py:12-92]().

### Diagram: Quaternion Network Architecture to Code Entities

```mermaid
graph TD
    QuaternionInputData["Quaternion Input Tensor [batch, time, 4*N]"] --> QLinear["QLinear (q_linear.py)"]
    QuaternionInputData --> QConv1d["QConv1d (q_CNN.py)"]
    QuaternionInputData --> QLSTM["QLSTM (q_RNN.py)"]
    QLinear --> CustomBwd["QuaternionLinearCustomBackward (q_ops.py)"]
    QLinear --> QBatchNorm["QBatchNorm (q_normalization.py)"]
    QConv1d --> QPooling2d["QPooling2d (q_pooling.py)"]
    QLSTM --> QLSTMLayer["QLSTM_Layer (q_RNN.py)"]
    QPooling2d --> q_ops["q_ops (q_ops.py)"]
```

Sources: `speechbrain/nnet/quaternion_networks/q_linear.py`, `speechbrain/nnet/quaternion_networks/q_CNN.py`, `speechbrain/nnet/quaternion_networks/q_RNN.py`, `speechbrain/nnet/quaternion_networks/q_normalization.py`, `speechbrain/nnet/quaternion_networks/q_pooling.py`, `speechbrain/nnet/quaternion_networks/q_ops.py`

---

## 3. Mathematical Foundations and Operations

### Complex Multiplication and Block Matrices
A complex linear transformation $W \cdot z$ where $W = R + iI$ and $z = x + iy$ expands into real matrix operations via block concatenation:

$$\begin{pmatrix} \text{Re}(W z) \\ \text{Im}(W z) \end{pmatrix} = \begin{pmatrix} R & -I \\ I & R \end{pmatrix} \begin{pmatrix} x \\ y \end{pmatrix}$$

This block construction is implemented in `complex_linear_op()` and `complex_conv_op()` [speechbrain/nnet/complex_networks/c_ops.py:126-200]().

### Quaternion Hamilton Product & Custom Backward
Quaternion multiplication follows the non-commutative Hamilton product. To optimize memory consumption during training, SpeechBrain provides `QuaternionLinearCustomBackward`, which reduces intermediate activation memory requirements by up to $4\times$ at the cost of computation speed [speechbrain/nnet/quaternion_networks/q_ops.py:23-28](). 

Weights are initialized using specialized distribution strategies:
*   `complex_init`: Samples from a polar form distribution using Glorot/He criteria [speechbrain/nnet/complex_networks/c_ops.py:203-224]().
*   `quaternion_init`: Samples independent distributions across the four quaternion components constrained by polar coordinates [speechbrain/nnet/quaternion_networks/q_ops.py:1-12]().
*   `unitary_init`: Normalizes weights to lie on the unit circle to prevent gradient explosion in deep architectures [speechbrain/nnet/complex_networks/c_ops.py:203-224]().

Sources: `speechbrain/nnet/complex_networks/c_ops.py`, `speechbrain/nnet/quaternion_networks/q_ops.py`

---

## 4. Use Cases in Speech Processing

Complex and quaternion networks are applied in speech and audio pipelines where phase information and multi-attribute correlations are critical:

| Task / Domain | Network Type | Target Data / Representation | Key Advantages |
| :--- | :--- | :--- | :--- |
| **Speech Enhancement & Separation** | Complex (`CConv1d`, `CLinear`) | Complex STFT spectra (phase + magnitude) | Directly models phase relationships and phase rotation without discarding phase components. |
| **Multichannel Acoustic Modeling** | Quaternion (`QLinear`, `QConv1d`) | 4-channel microphone arrays or multi-band features | Encodes spatial and cross-channel correlations within a unified hyper-complex algebra space. |
| **Robust ASR** | Quaternion (`QLSTM`, `QConv1d`) | Acoustic feature representations | Reduces parameter footprint by up to $4\times$ while preserving multi-dimensional feature interactions. |

Sources: `speechbrain/nnet/complex_networks/c_CNN.py`, `speechbrain/nnet/complex_networks/c_linear.py`, `speechbrain/nnet/quaternion_networks/q_CNN.py`, `speechbrain/nnet/quaternion_networks/q_linear.py`, `speechbrain/nnet/quaternion_networks/q_RNN.py`

---

# Page: Advanced Architectures

# Advanced Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/ContextNet.py](speechbrain/lobes/models/ContextNet.py)
- [speechbrain/lobes/models/convolution.py](speechbrain/lobes/models/convolution.py)
- [speechbrain/lobes/models/transformer/Conformer.py](speechbrain/lobes/models/transformer/Conformer.py)
- [speechbrain/lobes/models/transformer/Transformer.py](speechbrain/lobes/models/transformer/Transformer.py)
- [speechbrain/lobes/models/transformer/TransformerASR.py](speechbrain/lobes/models/transformer/TransformerASR.py)
- [speechbrain/lobes/models/transformer/TransformerLM.py](speechbrain/lobes/models/transformer/TransformerLM.py)
- [speechbrain/lobes/models/transformer/TransformerSE.py](speechbrain/lobes/models/transformer/TransformerSE.py)
- [speechbrain/nnet/attention.py](speechbrain/nnet/attention.py)
- [speechbrain/nnet/complex_networks/c_RNN.py](speechbrain/nnet/complex_networks/c_RNN.py)
- [tests/unittests/test_transformer_src_tgt_masks.py](tests/unittests/test_transformer_src_tgt_masks.py)

</details>



## Purpose and Scope

This page serves as a high-level parent overview of sophisticated model architectures available in SpeechBrain for advanced speech tasks such as Automatic Speech Recognition (ASR), speech enhancement, speaker recognition, and generative modeling. These architectures integrate foundational building blocks into powerful composite systems, supporting flexible encoder-decoder configurations, attention mechanisms, streaming inference, and generative pipelines.

As a parent page, this document provides brief summaries of each architecture family. For deep technical details, configuration options, and implementation specifics, refer to the respective child pages:
- TransformerASR Framework: See [TransformerASR Framework](#5.1)
- Conformer and Variants: See [Conformer and Variants](#5.2)
- Streaming and Dynamic Chunk Training: See [Streaming and Dynamic Chunk Training](#5.3)
- CRDNN and Composite Architectures: See [CRDNN and Composite Architectures](#5.4)
- Generative Models: Diffusion, GANs and Vocoders: See [Generative Models: Diffusion, GANs and Vocoders](#5.5)

Sources:
- [speechbrain/lobes/models/transformer/Transformer.py:24-129]()
- [speechbrain/lobes/models/transformer/TransformerASR.py:169-210]()

---

## Architecture Ecosystem Overview

```mermaid
graph TB
    subgraph "Natural Language Space"
        TransASR["Transformer ASR System"]
        ConfArch["Conformer Architecture"]
        StreamTrain["Dynamic Chunk Streaming"]
        Composite["CRDNN & Composite Lobes"]
        Generative["Diffusion & GAN Vocoders"]
    end

    subgraph "Code Entity Space"
        TASR["TransformerASR<br/>speechbrain/lobes/models/transformer/TransformerASR.py:169"]
        CE["ConformerEncoder<br/>speechbrain/lobes/models/transformer/Conformer.py"]
        DC["DynChunkTrainConfig<br/>speechbrain/utils/dynamic_chunk_training.py"]
        CRDNNClass["CRDNN<br/>speechbrain/lobes/models/CRDNN.py:16"]
        GenMods["Generative/Vocoder Modules<br/>speechbrain/lobes/models/"]
    end

    TransASR --> TASR
    ConfArch --> CE
    StreamTrain --> DC
    Composite --> CRDNNClass
    Generative --> GenMods

    style TransASR fill:#f9f9f9
    style ConfArch fill:#f9f9f9
    style StreamTrain fill:#f9f9f9
    style Composite fill:#f9f9f9
    style Generative fill:#f9f9f9
```
**Diagram: Bridging Architecture Concepts to Code Entities**

Sources:
- [speechbrain/lobes/models/transformer/TransformerASR.py:169-210]()
- [speechbrain/lobes/models/CRDNN.py:16-50]()

---

## 5.1 TransformerASR Framework

The `TransformerASR` framework [speechbrain/lobes/models/transformer/TransformerASR.py:169]() builds upon `TransformerInterface` [speechbrain/lobes/models/transformer/Transformer.py:24]() to deliver sequence-to-sequence and hybrid encoder-decoder speech recognition models. It supports diverse attention mechanisms including standard multi-head attention (`regularMHA`), relative positional multi-head attention (`RelPosMHAXL`), and rotary embeddings (`RoPEMHA`).

For comprehensive documentation on encoder-decoder setups, attention options, and source/target masking functions like `make_transformer_src_tgt_masks` [speechbrain/lobes/models/transformer/TransformerASR.py:106](), see [TransformerASR Framework](#5.1).

Sources:
- [speechbrain/lobes/models/transformer/TransformerASR.py:106-210]()
- [speechbrain/lobes/models/transformer/Transformer.py:24-146]()

---

## 5.2 Conformer and Variants

The Conformer architecture combines self-attention with depthwise separable convolutions to capture both global context and local acoustic patterns. SpeechBrain implements `ConformerEncoder` and `ConvolutionModule` [speechbrain/lobes/models/transformer/Conformer.py:75](), alongside alternative parallel architectures like Branchformer and its Convolutional Spatial Gating Unit (`CSGU`) [speechbrain/lobes/models/convolution.py:22]().

For detailed breakdowns of Conformer layer stacks, convolution module normalization, and Branchformer integration, see [Conformer and Variants](#5.2).

Sources:
- [speechbrain/lobes/models/transformer/Conformer.py:75-150]()
- [speechbrain/lobes/models/convolution.py:22-60]()

---

## 5.3 Streaming and Dynamic Chunk Training

To support real-time and low-latency speech processing, SpeechBrain implements dynamic chunk training and inference strategies via `DynChunkTrainConfig` [speechbrain/utils/dynamic_chunk_training.py]() and streaming context classes [speechbrain/lobes/models/transformer/TransformerASR.py:32](). These utilities manage left context caching and chunk-wise attention masks to bridge the gap between offline training and online streaming execution.

For detailed guides on streaming configurations, chunk masking logic, and context state management, see [Streaming and Dynamic Chunk Training](#5.3).

Sources:
- [speechbrain/lobes/models/transformer/TransformerASR.py:32-104]()
- [speechbrain/lobes/models/transformer/Conformer.py:32-74]()

---

## 5.4 CRDNN and Composite Architectures

Composite architectures such as `CRDNN` [speechbrain/lobes/models/CRDNN.py:16]() sequentially chain Convolutional Neural Networks (CNN), Recurrent Neural Networks (RNN), and Deep Neural Networks (DNN) to handle acoustic feature extraction and sequence modeling efficiently. Additional composite models include `ContextNet` [speechbrain/lobes/models/ContextNet.py:19](), speaker embedding extractors (Xvector, ECAPA-TDNN), and ResNet-based lobes.

For complete descriptions of CRDNN blocks, pooling options, and composite acoustic models, see [CRDNN and Composite Architectures](#5.4).

Sources:
- [speechbrain/lobes/models/CRDNN.py:16-65]()
- [speechbrain/lobes/models/ContextNet.py:19-65]()

---

## 5.5 Generative Models: Diffusion, GANs and Vocoders

SpeechBrain supports advanced generative modeling tasks through UNet/diffusion modules, high-fidelity neural vocoders like HiFi-GAN and DiffWave, as well as GAN-based enhancement models such as MetricGAN and SEGAN. These modules generate high-quality waveforms from spectrograms or clean speech from noisy inputs.

For experiment structures, network layouts, and training recipes utilizing generative architectures, see [Generative Models: Diffusion, GANs and Vocoders](#5.5).

Sources:
- [speechbrain/lobes/models/transformer/TransformerSE.py:17-66]()

---

## Composite & Generative Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        CRDNNTask["Composite CRDNN Models"]
        ContextTask["ContextNet ASR Encoders"]
        VocoderTask["Generative Vocoders & GANs"]
    end

    subgraph "Code Entity Space"
        CRDNNFile["speechbrain/lobes/models/CRDNN.py"]
        CtxFile["speechbrain/lobes/models/ContextNet.py"]
        GenFile["speechbrain/lobes/models/"]
    end

    CRDNNTask --> CRDNNFile
    ContextTask --> CtxFile
    VocoderTask --> GenFile

    style CRDNNTask fill:#f9f9f9
    style ContextTask fill:#f9f9f9
    style VocoderTask fill:#f9f9f9
```
**Diagram: Composite and Generative Architecture Mapping**

Sources:
- [speechbrain/lobes/models/CRDNN.py:16-50]()
- [speechbrain/lobes/models/ContextNet.py:19-45]()

---

# Page: TransformerASR Framework

# TransformerASR Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/ContextNet.py](speechbrain/lobes/models/ContextNet.py)
- [speechbrain/lobes/models/convolution.py](speechbrain/lobes/models/convolution.py)
- [speechbrain/lobes/models/transformer/Conformer.py](speechbrain/lobes/models/transformer/Conformer.py)
- [speechbrain/lobes/models/transformer/Transformer.py](speechbrain/lobes/models/transformer/Transformer.py)
- [speechbrain/lobes/models/transformer/TransformerASR.py](speechbrain/lobes/models/transformer/TransformerASR.py)
- [speechbrain/lobes/models/transformer/TransformerLM.py](speechbrain/lobes/models/transformer/TransformerLM.py)
- [speechbrain/lobes/models/transformer/TransformerSE.py](speechbrain/lobes/models/transformer/TransformerSE.py)
- [speechbrain/nnet/attention.py](speechbrain/nnet/attention.py)
- [speechbrain/nnet/complex_networks/c_RNN.py](speechbrain/nnet/complex_networks/c_RNN.py)
- [tests/unittests/test_transformer_src_tgt_masks.py](tests/unittests/test_transformer_src_tgt_masks.py)

</details>



## Purpose and Scope

The TransformerASR framework provides a flexible, modular implementation of transformer-based architectures for Automatic Speech Recognition (ASR) and related tasks. This framework centers around the `TransformerASR` class and its base `TransformerInterface`, supporting both encoder-decoder and encoder-only configurations with multiple encoder architectures (Transformer, Conformer, Branchformer) and attention mechanisms.

For details on Conformer-specific features, see [Conformer and Variants](#5.2). For streaming inference and dynamic chunk training, see [Streaming and Dynamic Chunk Training](#5.3). For encoder-decoder training workflows, see [Core Training Framework](#2).

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:1-46](), [speechbrain/lobes/models/transformer/Transformer.py:24-97]()

---

## Architecture Overview

The TransformerASR framework is built on a layered architecture with three primary components: the base interface, the encoder stack, and the optional decoder stack.

**Class Hierarchy**

```mermaid
graph TB
    TransformerInterface["speechbrain/lobes/models/transformer/Transformer.py:TransformerInterface"]
    TransformerASR["speechbrain/lobes/models/transformer/TransformerASR.py:TransformerASR"]
    CNNTransformerSE["speechbrain/lobes/models/transformer/TransformerSE.py:CNNTransformerSE"]
    
    TransformerInterface --> TransformerASR
    TransformerInterface --> CNNTransformerSE
    
    TransformerASR --> EncoderWrapper["speechbrain/lobes/models/transformer/TransformerASR.py:EncoderWrapper"]
    
    subgraph "Encoder Options"
        TransformerEncoder["TransformerEncoder"]
        ConformerEncoder["speechbrain/lobes/models/transformer/Conformer.py:ConformerEncoder"]
        BranchformerEncoder["BranchformerEncoder"]
    end
    
    subgraph "Decoder"
        TransformerDecoder["TransformerDecoder"]
    end
    
    TransformerInterface --> TransformerEncoder
    TransformerInterface --> ConformerEncoder
    TransformerInterface --> BranchformerEncoder
    TransformerInterface --> TransformerDecoder
    
    subgraph "Layer Components"
        TransformerEncoderLayer["TransformerEncoderLayer"]
        ConformerEncoderLayer["ConformerEncoderLayer"]
        TransformerDecoderLayer["TransformerDecoderLayer"]
    end
    
    TransformerEncoder --> TransformerEncoderLayer
    ConformerEncoder --> ConformerEncoderLayer
    TransformerDecoder --> TransformerDecoderLayer
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:167-676](), [speechbrain/lobes/models/transformer/Transformer.py:24-250]()

---

## TransformerInterface Base Class

`TransformerInterface` serves as the abstract base for all transformer models in SpeechBrain. It handles encoder and decoder initialization with configurable architecture choices.

### Key Parameters

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `d_model` | int | default=512 | Embedding dimension |
| `nhead` | int | default=8 | Number of attention heads |
| `num_encoder_layers` | int | default=6 | Encoder depth |
| `num_decoder_layers` | int | default=6 | Decoder depth (0 for encoder-only) |
| `encoder_module` | str | transformer, conformer, branchformer | Encoder architecture |
| `attention_type` | str | regularMHA, RelPosMHAXL, hypermixing, RoPEMHA | Attention mechanism |
| `positional_encoding` | str | fixed_abs_sine, None | Positional encoding strategy |
| `causal` | bool | True/False | Whether encoder is causal |
| `normalize_before` | bool | default=True | Pre-norm vs post-norm |

### Initialization Flow

```mermaid
graph TD
    Init["speechbrain/lobes/models/transformer/Transformer.py:TransformerInterface.__init__"]
    
    Init --> CheckLayers["Validate num_encoder_layers<br/>+ num_decoder_layers > 0"]
    CheckLayers --> InitPosEnc["Initialize positional encoding<br/>(PositionalEncoding or RelPosEncXL)"]
    
    InitPosEnc --> EncoderChoice{"encoder_module?"}
    
    EncoderChoice -->|"transformer"| InitTransformerEnc["Create TransformerEncoder<br/>(num_encoder_layers)"]
    EncoderChoice -->|"conformer"| InitConformerEnc["speechbrain/lobes/models/transformer/Conformer.py:ConformerEncoder<br/>(num_encoder_layers)"]
    EncoderChoice -->|"branchformer"| InitBranchformerEnc["Create BranchformerEncoder<br/>(num_encoder_layers)"]
    
    InitTransformerEnc --> DecoderCheck{"num_decoder_layers > 0?"}
    InitConformerEnc --> DecoderCheck
    InitBranchformerEnc --> DecoderCheck
    
    DecoderCheck -->|"Yes"| InitDecoder["Create TransformerDecoder<br/>(num_decoder_layers)"]
    DecoderCheck -->|"No"| Done["Encoder-only model"]
    InitDecoder --> Done
```

Sources: [speechbrain/lobes/models/transformer/Transformer.py:99-246]()

---

## TransformerASR Implementation

`TransformerASR` extends `TransformerInterface` with ASR-specific input/output processing and mask generation.

### Architecture Components

The model consists of:
1. **Input projection**: Linear layer mapping input features to `d_model` dimension
2. **Encoder**: Processes source features (audio)
3. **Decoder** (optional): Processes target tokens with attention to encoder outputs
4. **Target embedding** (if decoder present): Learned embeddings for target vocabulary

**Forward Pass Data Flow**

```mermaid
graph LR
    Input["src<br/>[batch, time, fea]"]
    
    Input --> Reshape{"4D input?"}
    Reshape -->|"Yes"| Flatten["Reshape to<br/>[batch, time, fea*ch]"]
    Reshape -->|"No"| MaskGen
    Flatten --> MaskGen["speechbrain/lobes/models/transformer/TransformerASR.py:make_transformer_src_tgt_masks<br/>(causal, wav_len, pad_idx)"]
    
    MaskGen --> SrcProj["custom_src_module<br/>Linear + Dropout"]
    
    SrcProj --> PosEncCheck{"positional_encoding?"}
    PosEncCheck -->|"fixed_abs_sine"| AddPosEnc["src = src + pos_emb"]
    PosEncCheck -->|"RelPosMHAXL"| GenRelPos["speechbrain/nnet/attention.py:RelPosEncXL(src)"]
    PosEncCheck -->|"None/other"| EncoderForward
    
    AddPosEnc --> EncoderForward["speechbrain/lobes/models/transformer/Transformer.py:Encoder.forward(src,<br/>src_mask,<br/>src_key_padding_mask,<br/>pos_embs)"]
    GenRelPos --> EncoderForward
    
    EncoderForward --> EncOut["encoder_out<br/>[batch, time, d_model]"]
    
    EncOut --> HasDecoder{"tgt is not None?"}
    
    HasDecoder -->|"No"| ReturnEncOnly["Return encoder_out"]
    HasDecoder -->|"Yes"| TgtEmbed["speechbrain/lobes/models/transformer/Transformer.py:NormalizedEmbedding(tgt)"]
    
    TgtEmbed --> TgtPosEnc["Add positional encoding<br/>to tgt"]
    
    TgtPosEnc --> DecoderForward["speechbrain/lobes/models/transformer/Transformer.py:Decoder.forward(tgt,<br/>encoder_out,<br/>tgt_mask,<br/>memory_key_padding_mask)"]
    
    DecoderForward --> DecOut["decoder_out<br/>[batch, tgt_len, d_model]"]
    
    DecOut --> ReturnBoth["Return encoder_out,<br/>decoder_out"]
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:326-424]()

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `forward` | `(src, tgt, wav_len, pad_idx)` | Full forward pass (training) |
| `encode` | `(src, wav_len, pad_idx, dynchunktrain_config)` | Encoder-only forward |
| `decode` | `(tgt, encoder_out, enc_len)` | Decoder-only step (inference) |
| `encode_streaming` | `(src, context)` | Streaming encoder inference |
| `make_streaming_context` | `(dynchunktrain_config)` | Initialize streaming state |

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:326-670]()

---

## Encoder Modules

### TransformerEncoder

Standard transformer encoder stacking `TransformerEncoderLayer` modules. Each layer contains:
- Multi-head self-attention
- Position-wise feed-forward network
- Residual connections and layer normalization

**TransformerEncoderLayer Structure**

```mermaid
graph TB
    Input["Input x<br/>[batch, time, d_model]"]
    
    Input --> Norm1Check{"normalize_before?"}
    Norm1Check -->|"Yes"| Norm1a["speechbrain/nnet/normalization.py:LayerNorm"]
    Norm1Check -->|"No"| SelfAttn
    Norm1a --> SelfAttn["self_att<br/>(MultiheadAttention or<br/>speechbrain/nnet/attention.py:RelPosMHAXL or<br/>hypermixing or RoPEMHA)"]
    
    SelfAttn --> Dropout1["Dropout"]
    Dropout1 --> Add1["x = x + dropout_out"]
    
    Add1 --> Norm1bCheck{"normalize_before?"}
    Norm1bCheck -->|"No"| Norm1b["speechbrain/nnet/normalization.py:LayerNorm"]
    Norm1bCheck -->|"Yes"| Norm2Check
    Norm1b --> Norm2Check
    
    Norm2Check{"normalize_before?"}
    Norm2Check -->|"Yes"| Norm2a["speechbrain/nnet/normalization.py:LayerNorm"]
    Norm2Check -->|"No"| FFN
    Norm2a --> FFN["pos_ffn<br/>(speechbrain/nnet/attention.py:PositionalwiseFeedForward)"]
    
    FFN --> Dropout2["Dropout"]
    Dropout2 --> Add2["x = x + dropout_out"]
    
    Add2 --> Norm2bCheck{"normalize_before?"}
    Norm2bCheck -->|"No"| Norm2b["speechbrain/nnet/normalization.py:LayerNorm"]
    Norm2bCheck -->|"Yes"| Output
    Norm2b --> Output["Output<br/>[batch, time, d_model]"]
```

Sources: [speechbrain/lobes/models/transformer/Transformer.py:306-481](), [speechbrain/lobes/models/transformer/Transformer.py:484-656]()

### ConformerEncoder

Conformer combines convolution with self-attention. See [Conformer and Variants](#5.2) for detailed architecture.

### BranchformerEncoder

Branchformer uses parallel branches with CSGU (`ConvolutionalSpatialGatingUnit`) modules. Configuration via `csgu_linear_units`, `gate_activation`, and `use_linear_after_conv` parameters.

Sources: [speechbrain/lobes/models/transformer/Transformer.py:172-227](), [speechbrain/lobes/models/convolution.py:22-114]()

---

## Decoder Architecture

The `TransformerDecoder` stacks `TransformerDecoderLayer` modules for autoregressive sequence generation.

### TransformerDecoderLayer

Each decoder layer contains three sub-layers:
1. **Masked self-attention**: Attends to previous tokens
2. **Cross-attention**: Attends to encoder outputs
3. **Feed-forward network**: Position-wise transformation

**DecoderLayer Processing**

```mermaid
graph TB
    TgtInput["tgt<br/>[batch, tgt_len, d_model]"]
    MemInput["memory (encoder_out)<br/>[batch, src_len, d_model]"]
    
    TgtInput --> SelfAttnBlock["Self-Attention Block"]
    SelfAttnBlock --> SelfAttnNorm["speechbrain/nnet/normalization.py:LayerNorm + self_attn<br/>(with tgt_mask for causality)"]
    SelfAttnNorm --> SelfAttnRes["Residual + Dropout"]
    
    SelfAttnRes --> CrossAttnBlock["Cross-Attention Block"]
    MemInput --> CrossAttnBlock
    CrossAttnBlock --> CrossAttnNorm["speechbrain/nnet/normalization.py:LayerNorm + multihead_attn<br/>(query=tgt, key/value=memory)"]
    CrossAttnNorm --> CrossAttnRes["Residual + Dropout"]
    
    CrossAttnRes --> FFNBlock["Feed-Forward Block"]
    FFNBlock --> FFNNorm["speechbrain/nnet/normalization.py:LayerNorm + pos_ffn"]
    FFNNorm --> FFNRes["Residual + Dropout"]
    
    FFNRes --> Output["tgt output<br/>[batch, tgt_len, d_model]"]
```

Sources: [speechbrain/lobes/models/transformer/Transformer.py:659-840](), [speechbrain/lobes/models/transformer/Transformer.py:843-979]()

---

## Attention Mechanisms

The framework supports multiple attention implementations, selected via the `attention_type` parameter.

### Supported Attention Types

| Type | Class | Positional Encoding | Use Case |
|------|-------|---------------------|----------|
| `regularMHA` | `MultiheadAttention` | fixed_abs_sine | Standard transformer attention |
| `RelPosMHAXL` | `RelPosMHAXL` | Learned relative positions | Transformer-XL style, better for long sequences |
| `hypermixing` | `HyperMixing` | None | Alternative to self-attention |
| `RoPEMHA` | `RoPEMHA` | Rotary position embeddings | Efficient positional encoding |

### RelPosMHAXL Architecture

Relative positional attention computes attention scores using both content-based and position-based terms:

```
attn_score = matrix_ac + matrix_bd
where:
  matrix_ac = (query + pos_bias_u) @ key.T
  matrix_bd = (query + pos_bias_v) @ pos_embeddings.T (with relative shift)
```

**RelPosMHAXL Processing**

```mermaid
graph TB
    QKV["Query, Key, Value<br/>[batch, len, d_model]"]
    PosEmb["pos_embs<br/>[1, 2*len-1, d_model]"]
    
    QKV --> Project["Linear projections<br/>split into num_heads"]
    PosEmb --> PosLinear["speechbrain/nnet/linear.Linear:linear_pos"]
    
    Project --> Q["q [batch, heads, len, head_dim]"]
    Project --> K["k [batch, heads, len, head_dim]"]
    Project --> V["v [batch, heads, len, head_dim]"]
    
    PosLinear --> PK["p_k [1, heads, 2*len-1, head_dim]"]
    
    Q --> QU["q_with_bias_u = q + pos_bias_u"]
    Q --> QV["q_with_bias_v = q + pos_bias_v"]
    
    QU --> MatrixAC["matrix_ac = q_with_bias_u @ k.T"]
    QV --> MatrixBD1["matrix_bd = q_with_bias_v @ p_k.T"]
    K --> MatrixAC
    PK --> MatrixBD1
    
    MatrixBD1 --> RelShift["speechbrain/nnet/attention.py:rel_shift<br/>(align positions)"]
    
    MatrixAC --> Sum["attn_score = matrix_ac + matrix_bd"]
    RelShift --> Sum
    
    Sum --> Mask["Apply masks<br/>(attn_mask, key_padding_mask)"]
    Mask --> Softmax["Softmax + Dropout"]
    
    Softmax --> AttnWeight["attn_weights<br/>[batch, heads, len, len]"]
    AttnWeight --> MatMul["attn_weights @ v"]
    V --> MatMul
    
    MatMul --> Concat["Concatenate heads"]
    Concat --> OutProj["out_proj"]
    OutProj --> Output["Output<br/>[batch, len, d_model]"]
```

Sources: [speechbrain/nnet/attention.py:430-742](), [speechbrain/nnet/attention.py:333-427]()

### Attention for Seq2Seq Decoders

For RNN-based decoders, alternative attention mechanisms are available:
- **ContentBasedAttention**: Bahdanau-style attention with learned alignment
- **LocationAwareAttention**: Incorporates previous attention weights via convolution
- **KeyValueAttention**: Simplified scaled dot-product attention

Sources: [speechbrain/nnet/attention.py:26-330]()

---

## Positional Encoding

Positional encodings provide sequence order information to the model.

### PositionalEncoding (Sinusoidal)

Fixed absolute positional encoding using sine/cosine functions:

```
PE(pos, 2i)   = sin(pos / 10000^(2i/d_model))
PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))
```

Applied as: `src = src + positional_encoding(src)`

### RelPosEncXL

Relative positional encoding for Transformer-XL attention. Creates bidirectional embeddings of shape `[1, 2*seq_len-1, d_model]` where the center position represents the current frame and surrounding positions represent relative distances.

Sources: [speechbrain/lobes/models/transformer/Transformer.py:252-303](), [speechbrain/nnet/attention.py:333-427]()

---

## Masking Strategies

The framework provides sophisticated masking to control attention patterns.

### Mask Generation

**make_transformer_src_tgt_masks Function**

```mermaid
graph TB
    Inputs["src, tgt, wav_len,<br/>pad_idx, causal,<br/>speechbrain/utils/dynamic_chunk_training:DynChunkTrainConfig"]
    
    Inputs --> SrcPadMask{"wav_len provided?"}
    SrcPadMask -->|"Yes"| ComputeSrcPad["src_key_padding_mask =<br/>speechbrain/dataio/dataio:length_to_mask(wav_len)"]
    SrcPadMask -->|"No"| SrcMaskLogic
    ComputeSrcPad --> SrcMaskLogic
    
    SrcMaskLogic["speechbrain/lobes/models/transformer/TransformerASR.py:make_transformer_src_mask<br/>(src, causal, dynchunktrain_config)"]
    
    SrcMaskLogic --> SrcMaskType{"Mask type?"}
    SrcMaskType -->|"causal=True"| CausalMask["speechbrain/lobes/models/transformer/Transformer.py:get_lookahead_mask<br/>(lower triangular)"]
    SrcMaskType -->|"dynchunktrain_config"| ChunkMask["Dynamic chunk mask:<br/>- Mask future beyond chunk<br/>- Mask past beyond left context"]
    SrcMaskType -->|"None"| NoSrcMask["src_mask = None"]
    
    CausalMask --> TgtCheck
    ChunkMask --> TgtCheck
    NoSrcMask --> TgtCheck
    
    TgtCheck{"tgt provided?"}
    TgtCheck -->|"Yes"| TgtMasks["tgt_key_padding_mask<br/>tgt_mask = get_lookahead_mask"]
    TgtCheck -->|"No"| ReturnMasks
    
    TgtMasks --> ReturnMasks["Return:<br/>src_key_padding_mask,<br/>tgt_key_padding_mask,<br/>src_mask, tgt_mask"]
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:47-164]()

### Dynamic Chunk Masking

For streaming training, `make_transformer_src_mask` with `dynchunktrain_config` creates chunk-wise masks:

1. Divide sequence into chunks of size `chunk_size`
2. Each frame can attend to:
   - All frames in its chunk
   - `left_context_size` previous chunks
3. Future frames beyond the chunk boundary are masked

Example mask pattern (chunk_size=4, left_context=1):
```
Frame: 0 1 2 3 | 4 5 6 7 | 8 9 ...
Chunk:   C0    |   C1    |  C2

Frame 6 can attend to: C0 (left context) + C1 (current chunk) = frames 0-7
Frame 6 cannot attend to: C2 (future) = frames 8+
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:74-103]()

---

## Streaming Inference

The framework supports streaming inference for real-time ASR applications. See [Streaming and Dynamic Chunk Training](#5.3) for comprehensive coverage.

### Streaming Context

`TransformerASRStreamingContext` maintains state across chunks:
- `dynchunktrain_config`: Chunk size and context configuration
- `encoder_context`: Encoder-specific streaming state (e.g., Conformer left context)

### Streaming Methods

```mermaid
graph LR
    MakeCtx["speechbrain/lobes/models/transformer/TransformerASR.py:make_streaming_context(config)"]
    MakeCtx --> Ctx["speechbrain/lobes/models/transformer/TransformerASR.py:TransformerASRStreamingContext"]
    
    Ctx --> Loop["For each audio chunk:"]
    
    Loop --> EncStream["speechbrain/lobes/models/transformer/TransformerASR.py:encode_streaming(chunk, context)"]
    EncStream --> EncOut["encoder output for chunk"]
    
    EncOut --> UpdateCtx["Context updated in-place<br/>(left context saved)"]
    UpdateCtx --> Loop
```

Example usage:
```python
# Initialize
ctx = model.make_streaming_context(DynChunkTrainConfig(chunk_size=16, left_context_size=1))

# Stream chunks
chunk1 = torch.rand([8, 16, 64])
out1 = model.encode_streaming(chunk1, ctx)  # ctx updated

chunk2 = torch.rand([8, 16, 64])
out2 = model.encode_streaming(chunk2, ctx)  # uses left context from chunk1
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:32-44](), [speechbrain/lobes/models/transformer/TransformerASR.py:546-670]()

---

## EncoderWrapper Utility

`EncoderWrapper` converts an encoder-decoder model into encoder-only by wrapping the `encode` method as `forward`.

**Usage Pattern**

```mermaid
graph LR
    TransformerASR["speechbrain/lobes/models/transformer/TransformerASR.py:TransformerASR<br/>(encoder + decoder)"]
    
    TransformerASR --> Wrap["speechbrain/lobes/models/transformer/TransformerASR.py:EncoderWrapper(transformer)"]
    
    Wrap --> EncOnly["Encoder-only interface"]
    
    EncOnly --> Forward["forward(x, wav_lens) =<br/>transformer.encode(x, wav_lens)"]
    EncOnly --> ForwardStream["forward_streaming(x, ctx) =<br/>transformer.encode_streaming(x, ctx)"]
```

This is useful when:
- Training with CTC loss (no decoder needed)
- Using encoder outputs for downstream tasks
- Extracting acoustic features

Example:
```python
# Full encoder-decoder model
asr_model = TransformerASR(tgt_vocab=5000, input_size=80, num_decoder_layers=6)

# Extract encoder only
encoder = EncoderWrapper(asr_model)
features = encoder(audio_features)  # Calls asr_model.encode()
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:678-727]()

---

## Configuration Examples

### Encoder-Decoder ASR (Transformer)

```python
model = TransformerASR(
    tgt_vocab=5000,           # Output vocabulary size
    input_size=80,            # Input feature dimension (e.g., mel filterbanks)
    d_model=512,              # Model dimension
    nhead=8,                  # Attention heads
    num_encoder_layers=12,    # Encoder depth
    num_decoder_layers=6,     # Decoder depth
    d_ffn=2048,               # FFN hidden size
    dropout=0.1,
    activation=nn.ReLU,
    positional_encoding="fixed_abs_sine",
    normalize_before=True,
    encoder_module="transformer",
    attention_type="regularMHA",
    causal=False              # Non-causal encoder
)
```

### Encoder-Only with Conformer

```python
model = TransformerASR(
    tgt_vocab=5000,
    input_size=80,
    d_model=256,
    nhead=4,
    num_encoder_layers=12,
    num_decoder_layers=0,      # No decoder (CTC training)
    d_ffn=2048,
    dropout=0.1,
    encoder_module="conformer",
    conformer_activation=Swish,
    kernel_size=31,            # Conformer conv kernel
    attention_type="RelPosMHAXL",
    positional_encoding=None,  # RelPosMHAXL handles positions
    causal=False
)
```

### Streaming Conformer ASR

```python
model = TransformerASR(
    tgt_vocab=5000,
    input_size=80,
    d_model=256,
    nhead=4,
    num_encoder_layers=12,
    num_decoder_layers=0,
    encoder_module="conformer",
    attention_type="RelPosMHAXL",
    causal=False               # Use dynamic chunking instead
)

# Create streaming context
from speechbrain.utils.dynamic_chunk_training import DynChunkTrainConfig
config = DynChunkTrainConfig(chunk_size=16, left_context_size=2)
ctx = model.make_streaming_context(config)

# Stream inference
for chunk in audio_chunks:
    encoder_out = model.encode_streaming(chunk, ctx)
```

### Branchformer with Custom Settings

```python
model = TransformerASR(
    tgt_vocab=5000,
    input_size=80,
    d_model=256,
    nhead=8,
    num_encoder_layers=12,
    num_decoder_layers=6,
    encoder_module="branchformer",
    attention_type="regularMHA",
    csgu_linear_units=3072,        # CSGU hidden units
    gate_activation=nn.Identity,   # Gate activation
    use_linear_after_conv=False,   # Branchformer option
    branchformer_activation=nn.GELU
)
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:233-306]()

---

## Integration with Training

The `TransformerASR` integrates with SpeechBrain's training framework:

```python
class ASR(sb.Brain):
    def compute_forward(self, batch, stage):
        batch = batch.to(self.device)
        wavs, wav_lens = batch.sig
        tokens_bos, _ = batch.tokens_bos
        
        # Extract features
        feats = self.hparams.compute_features(wavs)
        feats = self.modules.normalize(feats, wav_lens)
        
        # Forward pass
        encoder_out, decoder_out = self.modules.transformer(
            src=feats,
            tgt=tokens_bos,
            wav_len=wav_lens
        )
        
        # Output layer
        logits = self.modules.seq_lin(decoder_out)
        predictions = self.hparams.log_softmax(logits)
        
        return predictions, wav_lens
```

The model's encoder can also be extracted for feature extraction or CTC training using `EncoderWrapper`.

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:1-727]()

---

# Page: Conformer and Variants

# Conformer and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/LibriSpeech/ASR/CTC/hparams/train_sb_BEST-RQ.yaml](recipes/LibriSpeech/ASR/CTC/hparams/train_sb_BEST-RQ.yaml)
- [recipes/LibriSpeech/ASR/CTC/train_with_bestrq.py](recipes/LibriSpeech/ASR/CTC/train_with_bestrq.py)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/README.md](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/README.md)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/hparams/BEST-RQ.yaml](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/hparams/BEST-RQ.yaml)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/librispeech_prepare.py](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/librispeech_prepare.py)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/train.py](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/train.py)
- [speechbrain/lobes/models/BESTRQ.py](speechbrain/lobes/models/BESTRQ.py)
- [speechbrain/lobes/models/ContextNet.py](speechbrain/lobes/models/ContextNet.py)
- [speechbrain/lobes/models/convolution.py](speechbrain/lobes/models/convolution.py)
- [speechbrain/lobes/models/transformer/Branchformer.py](speechbrain/lobes/models/transformer/Branchformer.py)
- [speechbrain/lobes/models/transformer/Conformer.py](speechbrain/lobes/models/transformer/Conformer.py)
- [speechbrain/lobes/models/transformer/Transformer.py](speechbrain/lobes/models/transformer/Transformer.py)
- [speechbrain/lobes/models/transformer/TransformerASR.py](speechbrain/lobes/models/transformer/TransformerASR.py)
- [speechbrain/lobes/models/transformer/TransformerLM.py](speechbrain/lobes/models/transformer/TransformerLM.py)
- [speechbrain/lobes/models/transformer/TransformerSE.py](speechbrain/lobes/models/transformer/TransformerSE.py)
- [speechbrain/lobes/models/wav2vec.py](speechbrain/lobes/models/wav2vec.py)
- [speechbrain/nnet/attention.py](speechbrain/nnet/attention.py)
- [speechbrain/nnet/complex_networks/c_RNN.py](speechbrain/nnet/complex_networks/c_RNN.py)
- [speechbrain/nnet/hypermixing.py](speechbrain/nnet/hypermixing.py)
- [speechbrain/nnet/quantisers.py](speechbrain/nnet/quantisers.py)
- [speechbrain/utils/seed.py](speechbrain/utils/seed.py)
- [tests/unittests/test_seed.py](tests/unittests/test_seed.py)
- [tests/unittests/test_transformer_src_tgt_masks.py](tests/unittests/test_transformer_src_tgt_masks.py)

</details>



## Purpose and Scope

This page documents the **Conformer encoder architecture** and its variants as implemented in SpeechBrain. Conformer combines convolutional layers with multi-head attention to efficiently model both local and global dependencies in audio sequences. This implementation serves as an encoder option within the `TransformerASR` framework for automatic speech recognition tasks.

For information about the broader TransformerASR architecture that uses Conformer as one encoder option, see [TransformerASR Framework](#5.1). For details about streaming inference and dynamic chunk training, see [Streaming and Dynamic Chunk Training](#5.3).

Sources: [speechbrain/lobes/models/transformer/Conformer.py:1-10]()

---

## Architecture Overview

The Conformer encoder consists of stacked layers, each combining four main components: two feed-forward modules, a multi-head self-attention module, and a convolution module. The architecture follows the "Conformer: Convolution-augmented Transformer for Speech Recognition" paper, with modifications for streaming support.

### Conformer Encoder Structure

```mermaid
graph TB
    subgraph "ConformerEncoder"
        Input["Input Sequence<br/>(batch, time, d_model)"]
        
        subgraph "ConformerEncoderLayer [speechbrain/lobes/models/transformer/Conformer.py]"
            FFN1["FFN Module 1<br/>PositionalwiseFeedForward<br/>0.5x residual"]
            Norm1["LayerNorm [speechbrain/nnet/normalization.py]"]
            MHA["Multi-Head Attention<br/>RelPosMHAXL / RoPEMHA"]
            Conv["ConvolutionModule<br/>speechbrain.lobes.models.transformer.Conformer.ConvolutionModule"]
            FFN2["FFN Module 2<br/>PositionalwiseFeedForward<br/>0.5x residual"]
            Norm2["LayerNorm [speechbrain/nnet/normalization.py]"]
        end
        
        Output["Encoder Output<br/>(batch, time, d_model)"]
    end
    
    Input --> FFN1
    FFN1 --> Norm1
    Norm1 --> MHA
    MHA --> Conv
    Conv --> FFN2
    FFN2 --> Norm2
    Norm2 --> Output
```

The Conformer layer follows this processing order:
1. **First FFN**: Half-residual feed-forward network (scaled by 0.5)
2. **Multi-Head Attention**: Self-attention with positional encodings
3. **Convolution Module**: Depthwise separable convolution
4. **Second FFN**: Half-residual feed-forward network (scaled by 0.5)
5. **Final LayerNorm**: Output normalization

Sources: [speechbrain/lobes/models/transformer/Conformer.py:333-497](), [speechbrain/lobes/models/transformer/Conformer.py:596-655]()

---

## Conformer Encoder Layer

### Class Hierarchy and Code Mapping

```mermaid
graph LR
    ConformerEncoder["ConformerEncoder<br/>speechbrain/lobes/models/transformer/Conformer.py"]
    ConformerEncoderLayer["ConformerEncoderLayer<br/>Contains: mha_layer, convolution_module,<br/>ffn_module1, ffn_module2"]
    ConvolutionModule["ConvolutionModule<br/>speechbrain/lobes/models/transformer/Conformer.py"]
    AttentionLayer["Attention Layer<br/>speechbrain/nnet/attention.py"]
    
    ConformerEncoder -->|"layers (ModuleList)"| ConformerEncoderLayer
    ConformerEncoderLayer -->|convolution_module| ConvolutionModule
    ConformerEncoderLayer -->|mha_layer| AttentionLayer
```

### ConformerEncoderLayer Implementation

The `ConformerEncoderLayer` class implements a single layer of the Conformer encoder with the following key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_model` | int | - | Model dimension (embedding size) |
| `d_ffn` | int | - | Feed-forward network hidden dimension |
| `nhead` | int | - | Number of attention heads |
| `kernel_size` | int | 31 | Convolution kernel size |
| `activation` | type | Swish | Activation function for FFN and convolution |
| `dropout` | float | 0.0 | Dropout rate |
| `causal` | bool | False | Whether to use causal convolution and attention |
| `attention_type` | str | "RelPosMHAXL" | Type of attention mechanism |

The forward pass signature:
```python
def forward(
    self,
    x,
    src_mask: Optional[torch.Tensor] = None,
    src_key_padding_mask: Optional[torch.Tensor] = None,
    pos_embs: Optional[torch.Tensor] = None,
    dynchunktrain_config: Optional[DynChunkTrainConfig] = None,
)
```

Sources: [speechbrain/lobes/models/transformer/Conformer.py:333-497]()

---

## Convolution Module

The `ConvolutionModule` is a critical component that distinguishes Conformer from standard Transformers. It uses depthwise separable convolution to efficiently capture local dependencies.

### Convolution Module Architecture

```mermaid
graph TB
    Input["Input<br/>(batch, time, d_model)"]
    LN1["LayerNorm"]
    Bottleneck["Pointwise Conv + GLU<br/>1x1 conv: d_model → 2*d_model<br/>GLU: 2*d_model → d_model"]
    DepthConv["Depthwise Conv<br/>kernel_size (e.g., 31)<br/>groups=d_model"]
    LN2["LayerNorm"]
    Act["Activation<br/>(Swish)"]
    Pointwise["Pointwise Conv<br/>1x1 conv: d_model → d_model"]
    Drop["Dropout"]
    Output["Output<br/>(batch, time, d_model)"]
    
    Input --> LN1
    LN1 --> Bottleneck
    Bottleneck --> DepthConv
    DepthConv --> LN2
    LN2 --> Act
    Act --> Pointwise
    Pointwise --> Drop
    Drop --> Output
```

### Depthwise Separable Convolution

The convolution uses **depthwise separable convolution**, which applies a separate convolutional filter for each input channel (by setting `groups=input_size`). This dramatically reduces parameters compared to standard convolution while maintaining expressiveness.

Key features:
- **Pointwise expansion** via 1×1 convolution before depthwise conv
- **GLU (Gated Linear Unit)** for gating mechanism
- **Depthwise convolution** with configurable kernel size (typically 31)
- **LayerNorm** instead of BatchNorm for better stability
- Supports **causal** and **non-causal** modes via padding

### Dynamic Chunk Convolution

The module supports **Dynamic Chunk Convolution (DCConv)** for streaming inference when `dynchunktrain_config` is provided. DCConv divides the input into chunks and applies convolution with appropriate left context padding, enabling efficient streaming while maintaining accuracy.

Sources: [speechbrain/lobes/models/transformer/Conformer.py:75-331]()

---

## Attention Mechanism Variants

Conformer supports multiple attention mechanisms, selectable via the `attention_type` parameter. Each offers different trade-offs between computational efficiency, modeling capacity, and positional encoding strategies.

### Supported Attention Types

| Attention Type | Class | Key Features | Positional Encoding |
|----------------|-------|--------------|---------------------|
| `RelPosMHAXL` | `RelPosMHAXL` | Relative positional encoding from Transformer-XL | Bidirectional sinusoidal |
| `RoPEMHA` | `RoPEMHA` | Rotary Position Embedding | Rotary embeddings |
| `regularMHA` | `MultiheadAttention` | Standard multi-head attention | Fixed absolute sine |
| `hypermixing` | `HyperMixing` | Hypernetwork-based mixing | Fixed absolute sine |

### Attention Type Selection

```mermaid
graph TB
    ConformerLayer["ConformerEncoderLayer<br/>speechbrain/lobes/models/transformer/Conformer.py"]
    AttentionType{"attention_type parameter"}
    
    RelPos["RelPosMHAXL<br/>speechbrain/nnet/attention.py"]
    RoPE["RoPEMHA<br/>speechbrain/nnet/attention.py"]
    Regular["MultiheadAttention<br/>speechbrain/nnet/attention.py"]
    Hyper["HyperMixing<br/>speechbrain/nnet/hypermixing.py"]
    
    ConformerLayer --> AttentionType
    AttentionType -->|"'RelPosMHAXL'"| RelPos
    AttentionType -->|"'RoPEMHA'"| RoPE
    AttentionType -->|"'regularMHA'"| Regular
    AttentionType -->|"'hypermixing'"| Hyper
```

**RelPosMHAXL** (default for Conformer) is most commonly used as it provides superior modeling of relative positions, which is crucial for speech tasks where the relative distance between frames matters more than absolute position.

Sources: [speechbrain/lobes/models/transformer/Conformer.py:372-418](), [speechbrain/nnet/attention.py](), [speechbrain/lobes/models/transformer/Transformer.py:141-146]()

---

## Branchformer Variant

**Branchformer** is an alternative to Conformer that replaces the convolution module with a parallel branch structure. It's available as an encoder option in `TransformerASR` via `encoder_module="branchformer"`.

### Branchformer vs Conformer

```mermaid
graph TB
    subgraph "Conformer Architecture"
        C_FFN1["FFN1 (0.5x)"]
        C_MHA["Multi-Head<br/>Attention"]
        C_Conv["ConvolutionModule<br/>Conformer.py"]
        C_FFN2["FFN2 (0.5x)"]
        
        C_FFN1 --> C_MHA
        C_MHA --> C_Conv
        C_Conv --> C_FFN2
    end
    
    subgraph "Branchformer Architecture"
        B_MHA["MultiheadAttention / RelPosMHAXL<br/>Branchformer.py"]
        B_CSGU["ConvolutionalSpatialGatingUnit<br/>speechbrain/lobes/models/convolution.py"]
        B_Merge["Merge Linear Projection<br/>d_model * 2 → d_model"]
        B_FFN["FFN Layer"]
        
        B_MHA --> B_Merge
        B_CSGU --> B_Merge
        B_Merge --> B_FFN
    end
```

Branchformer uses:
- **Parallel branches** instead of sequential processing
- **CSGU (Convolutional Spatial Gating Unit)** implemented in `speechbrain/lobes/models/convolution.py` instead of depthwise separable convolution
- **Different merge strategies** for combining branch outputs

Configuration parameters specific to Branchformer:
- `csgu_linear_units`: Hidden units in CSGU (typically 3072)
- `gate_activation`: Activation function for gating (typically `nn.Identity`)
- `use_linear_after_conv`: Whether to apply linear transformation after convolution

Sources: [speechbrain/lobes/models/transformer/Branchformer.py:1-188](), [speechbrain/lobes/models/convolution.py:22-114](), [speechbrain/lobes/models/transformer/Transformer.py:213-227]()

---

## Streaming Support

The Conformer encoder supports **streaming inference** for real-time applications through the Dynamic Chunk Training framework. This enables processing audio in chunks while maintaining context from previous chunks.

### Streaming Context Management

```mermaid
graph TB
    subgraph "Streaming Context Hierarchy"
        TransformerCtx["TransformerASRStreamingContext<br/>speechbrain/lobes/models/transformer/TransformerASR.py"]
        ConformerCtx["ConformerEncoderStreamingContext<br/>speechbrain/lobes/models/transformer/Conformer.py"]
        LayerCtx["ConformerEncoderLayerStreamingContext<br/>speechbrain/lobes/models/transformer/Conformer.py"]
        
        TransformerCtx -->|encoder_context| ConformerCtx
        ConformerCtx -->|"layers[i]"| LayerCtx
    end
    
    subgraph "Context Usage"
        Chunk1["Chunk 1"]
        Chunk2["Chunk 2"]
        Chunk3["Chunk 3"]
        
        Chunk1 -->|"Save left context"| Chunk2
        Chunk2 -->|"Save left context"| Chunk3
    end
```

### Streaming Forward Pass

The streaming forward pass maintains two types of context:
1. **MHA Left Context**: Previous frames for multi-head attention to attend to
2. **DCConv Left Context**: Previous frames for dynamic chunk convolution

Key methods:
- `make_streaming_context(dynchunktrain_config)`: Creates initial context
- `forward_streaming(x, context)`: Processes a single chunk using and updating context
- `encode_streaming(src, context)`: Top-level streaming encode in `TransformerASR`

Sources: [speechbrain/lobes/models/transformer/Conformer.py:32-73](), [speechbrain/lobes/models/transformer/Conformer.py:499-595](), [speechbrain/lobes/models/transformer/TransformerASR.py:546-639]()

---

## Integration with TransformerASR

The `TransformerASR` class provides a unified interface for using Conformer, standard Transformer, or Branchformer encoders, along with an optional Transformer decoder for sequence-to-sequence tasks.

### Encoder Module Selection

```mermaid
graph LR
    TransformerASR["TransformerASR<br/>speechbrain/lobes/models/transformer/TransformerASR.py"]
    EncoderModule{"encoder_module parameter"}
    
    TransformerEnc["TransformerEncoder<br/>Standard self-attention encoder"]
    ConformerEnc["ConformerEncoder<br/>speechbrain/lobes/models/transformer/Conformer.py"]
    BranchformerEnc["BranchformerEncoder<br/>speechbrain/lobes/models/transformer/Branchformer.py"]
    
    TransformerASR --> EncoderModule
    EncoderModule -->|"'transformer'"| TransformerEnc
    EncoderModule -->|"'conformer'"| ConformerEnc
    EncoderModule -->|"'branchformer'"| BranchformerEnc
```

### TransformerASR Initialization with Conformer

When initializing `TransformerASR` with `encoder_module="conformer"`, the following parameters are relevant:

| Parameter | Type | Description |
|-----------|------|-------------|
| `encoder_module` | str | Set to `"conformer"` |
| `attention_type` | str | Attention mechanism (e.g., `"RelPosMHAXL"`) |
| `kernel_size` | int | Convolution kernel size (typically 31) |
| `conformer_activation` | type | Activation for convolution module (e.g., `Swish`) |
| `causal` | bool | Whether encoder should be causal |
| `normalize_before` | bool | Must be `True` for Conformer |

Conformer requires `normalize_before=True` (pre-normalization) for stability and performance.

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:167-245](), [speechbrain/lobes/models/transformer/Transformer.py:191-209]()

---

## Configuration Examples

### Small Conformer (LibriSpeech Recipe)

This configuration from the LibriSpeech recipe demonstrates a compact Conformer setup:

```yaml
Transformer: !new:speechbrain.lobes.models.transformer.TransformerASR.TransformerASR
    input_size: 640
    tgt_vocab: 5000
    d_model: 144
    nhead: 4
    num_encoder_layers: 12
    num_decoder_layers: 4
    d_ffn: 1024
    dropout: 0.1
    activation: !name:torch.nn.GELU
    encoder_module: conformer
    attention_type: RelPosMHAXL
    normalize_before: True
    causal: False
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:167-245]()

### Large Conformer (LibriSpeech Recipe)

This configuration represents a high-capacity Conformer model:

```yaml
Transformer: !new:speechbrain.lobes.models.transformer.TransformerASR.TransformerASR
    input_size: 640
    tgt_vocab: 5000
    d_model: 512
    nhead: 8
    num_encoder_layers: 12
    num_decoder_layers: 6
    d_ffn: 2048
    dropout: 0.1
    activation: !name:torch.nn.GELU
    encoder_module: conformer
    attention_type: RoPEMHA
    normalize_before: True
    causal: False
```

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:167-245]()

---

## Usage in Training Pipeline

### ASR Training with Conformer

```mermaid
graph TB
    Audio["Raw Audio Waveform"]
    Features["Feature Extraction<br/>Fbank (80 dims)"]
    CNN["ConvolutionFrontEnd<br/>speechbrain/lobes/models/convolution.py"]
    Conformer["ConformerEncoder<br/>speechbrain/lobes/models/transformer/Conformer.py"]
    Decoder["Transformer Decoder"]
    
    CTC["CTC Head<br/>Linear projection"]
    Seq2Seq["Seq2Seq Head<br/>Linear projection"]
    
    Audio --> Features
    Features --> CNN
    CNN --> Conformer
    Conformer --> CTC
    Conformer --> Decoder
    Decoder --> Seq2Seq
```

### Multi-Task Learning

Conformer-based ASR typically uses **joint CTC/Attention training**:
- **CTC branch**: Frame-level predictions from encoder output
- **Attention branch**: Token-level predictions from decoder output
- **Combined loss**: Weighted sum controlled by `ctc_weight` parameter (typically 0.3)

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:1-728]()

---

## Key Classes and Methods Reference

### Core Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `ConformerEncoder` | [speechbrain/lobes/models/transformer/Conformer.py:596-718]() | Main Conformer encoder |
| `ConformerEncoderLayer` | [speechbrain/lobes/models/transformer/Conformer.py:333-595]() | Single Conformer layer |
| `ConvolutionModule` | [speechbrain/lobes/models/transformer/Conformer.py:75-331]() | Depthwise separable convolution |
| `BranchformerEncoderLayer` | [speechbrain/lobes/models/transformer/Branchformer.py:92-211]() | Single Branchformer layer |
| `ConvolutionalSpatialGatingUnit` | [speechbrain/lobes/models/convolution.py:22-114]() | CSGU for Branchformer |
| `TransformerASR` | [speechbrain/lobes/models/transformer/TransformerASR.py:169-672]() | Unified encoder-decoder interface |

### Key Methods

| Method | Class | Purpose |
|--------|-------|---------|
| `forward()` | `ConformerEncoder` | Standard forward pass |
| `forward_streaming()` | `ConformerEncoder` | Streaming inference |
| `make_streaming_context()` | `ConformerEncoder` | Initialize streaming context |
| `encode()` | `TransformerASR` | Encoder-only forward pass |
| `encode_streaming()` | `TransformerASR` | Streaming encoder forward pass |

Sources: [speechbrain/lobes/models/transformer/Conformer.py:1-721](), [speechbrain/lobes/models/transformer/Branchformer.py:1-409](), [speechbrain/lobes/models/transformer/TransformerASR.py:1-723]()

---

# Page: Streaming and Dynamic Chunk Training

# Streaming and Dynamic Chunk Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/tutorials/assets/attention-chunking-dep.png](docs/tutorials/assets/attention-chunking-dep.png)
- [docs/tutorials/assets/attention-chunking-no-lc.png](docs/tutorials/assets/attention-chunking-no-lc.png)
- [docs/tutorials/assets/attention-chunking.png](docs/tutorials/assets/attention-chunking.png)
- [docs/tutorials/assets/attn-restrict.png](docs/tutorials/assets/attn-restrict.png)
- [docs/tutorials/assets/conformer-simple.png](docs/tutorials/assets/conformer-simple.png)
- [docs/tutorials/assets/dcc-causal.png](docs/tutorials/assets/dcc-causal.png)
- [docs/tutorials/assets/dcc-dcc.png](docs/tutorials/assets/dcc-dcc.png)
- [docs/tutorials/assets/dcc-regular.png](docs/tutorials/assets/dcc-regular.png)
- [docs/tutorials/nn/conformer-streaming-asr.ipynb](docs/tutorials/nn/conformer-streaming-asr.ipynb)
- [speechbrain/lobes/models/ContextNet.py](speechbrain/lobes/models/ContextNet.py)
- [speechbrain/lobes/models/convolution.py](speechbrain/lobes/models/convolution.py)
- [speechbrain/lobes/models/transformer/Conformer.py](speechbrain/lobes/models/transformer/Conformer.py)
- [speechbrain/lobes/models/transformer/Transformer.py](speechbrain/lobes/models/transformer/Transformer.py)
- [speechbrain/lobes/models/transformer/TransformerASR.py](speechbrain/lobes/models/transformer/TransformerASR.py)
- [speechbrain/lobes/models/transformer/TransformerLM.py](speechbrain/lobes/models/transformer/TransformerLM.py)
- [speechbrain/lobes/models/transformer/TransformerSE.py](speechbrain/lobes/models/transformer/TransformerSE.py)
- [speechbrain/nnet/attention.py](speechbrain/nnet/attention.py)
- [speechbrain/nnet/complex_networks/c_RNN.py](speechbrain/nnet/complex_networks/c_RNN.py)
- [tests/unittests/test_transformer_src_tgt_masks.py](tests/unittests/test_transformer_src_tgt_masks.py)

</details>



## Purpose and Scope

This page documents SpeechBrain's support for **streaming inference** and **Dynamic Chunk Training (DCT)**, which enable real-time speech processing by dividing audio into fixed-size chunks. These mechanisms are primarily implemented in the Transformer and Conformer encoder architectures.

Dynamic Chunk Training is a training methodology that prepares models for streaming deployment by simulating chunked processing during training. Streaming inference is the runtime capability to process audio incrementally, maintaining context across chunks for accurate predictions.

For general information about the TransformerASR architecture, see [TransformerASR Framework](#5.1). For Conformer-specific features, see [Conformer and Variants](#5.2).

---

## Overview

### What is Dynamic Chunk Training?

Dynamic Chunk Training (DCT) is a training strategy that divides input sequences into fixed-size chunks and applies restricted attention patterns to simulate streaming conditions. This approach bridges the gap between offline (non-causal) and online (fully causal) models by allowing limited bidirectional context within each chunk while preventing the model from attending to future chunks.

**Key characteristics:**
- Input sequences are divided into chunks of fixed size
- Each position can attend to all positions within its chunk
- Positions can attend to a configurable number of past chunks (left context)
- Future chunks beyond the current one are masked out
- At inference time, the model processes real audio chunks using the same attention pattern

### What is Streaming Inference?

Streaming inference processes audio in real-time by:
1. Receiving audio chunks incrementally
2. Maintaining state (context) across chunks
3. Producing outputs for each chunk without waiting for the complete utterance
4. Using stored left context from previous chunks to maintain accuracy

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:32-46](), [speechbrain/lobes/models/transformer/Conformer.py:32-74]()

---

## Dynamic Chunk Training Configuration

The `DynChunkTrainConfig` class encapsulates the configuration for chunk-based training and inference.

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `chunk_size` | `int` | Number of frames in each chunk |
| `left_context_size` | `int` | Number of past chunks to attend to (for left context) |

### Context Size Semantics

The left context determines how many previous chunks each position can attend to:
- `left_context_size = 0`: Only attend within current chunk (most restrictive)
- `left_context_size = 1`: Attend to current chunk + 1 previous chunk
- `left_context_size = -1` or `is_infinite_left_context()`: Attend to all past chunks (infinite left context)

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:26-29](), [speechbrain/lobes/models/transformer/TransformerASR.py:98-101]()

---

## Mask Generation for Training

### Source Attention Mask Generation

The `make_transformer_src_mask` function generates attention masks that enforce chunk-based constraints during training.

Diagram: Transformer Source Mask Generation Flow
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Input["make_transformer_src_mask(src, causal, dynchunktrain_config)"]
        CheckCausal{"causal == True?"}
        CheckDCT{"dynchunktrain_config is not None?"}
        NormalLookahead["get_lookahead_mask(src)"]
        NoMask["Return None"]
        
        ComputeChunks["timesteps = src.size(1)<br/>chunk_size = dynchunktrain_config.chunk_size"]
        CreateMaskIdx["timestep_idx, mask_idx computation"]
        MaskFuture["src_mask = timestep_idx[None] >= mask_idx[:, None]"]
        
        CheckLeftContext{"is_infinite_left_context()?"}
        MaskPast["src_mask += timestep_idx[None] < mask_idx[:, None]"]
        
        ReturnMask["Return src_mask"]
        
        Input --> CheckCausal
        CheckCausal -->|Yes| NormalLookahead
        CheckCausal -->|No| CheckDCT
        CheckDCT -->|No| NoMask
        CheckDCT -->|Yes| ComputeChunks
        ComputeChunks --> CreateMaskIdx
        CreateMaskIdx --> MaskFuture
        MaskFuture --> CheckLeftContext
        CheckLeftContext -->|No| MaskPast
        CheckLeftContext -->|Yes| ReturnMask
        MaskPast --> ReturnMask
    end
```
Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:47-103]()

### Mask Computation Details

The mask is computed as follows:

1. **Chunk boundaries** are determined by dividing the sequence into `chunk_size` segments
2. **Future masking**: For each position at timestep `t`, positions beyond the current chunk are masked
3. **Past masking**: If left context is finite, positions before the allowed left chunks are masked

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:85-101]()

---

## Dynamic Chunk Convolution

### Motivation

Standard causal convolutions pad only on the left, which prevents the convolution kernel from seeing any future context. Dynamic Chunk Convolution (DCConv) provides a middle ground: it uses "normal" (bidirectional) convolution but masks future frames beyond the current chunk, similar to the attention mask.

### Implementation in ConvolutionModule

The `ConvolutionModule` in Conformer implements DCConv when `dynchunktrain_config` is provided.

Diagram: Convolution Module DCConv Dataflow
```mermaid
graph TB
    subgraph "ConvolutionModule"
        Input["x: torch.Tensor, dynchunktrain_config"]
        CheckConfig["Assert not causal, dilation == 1"]
        LayerNorm["LayerNorm(input_size)"]
        Bottleneck["Pointwise Conv1d + GLU"]
        Unfold["Unfold into Chunks with Left Context"]
        Conv["Depthwise Conv1d (groups=input_size)"]
        Reconstruct["Unflatten and Truncate to Chunk Size"]
        AfterConv["LayerNorm + Swish + Linear + Dropout"]
        
        Input --> CheckConfig
        CheckConfig --> LayerNorm
        LayerNorm --> Bottleneck
        Bottleneck --> Unfold
        Unfold --> Conv
        Conv --> Reconstruct
        Reconstruct --> AfterConv
    end
```
Sources: [speechbrain/lobes/models/transformer/Conformer.py:159-313]()

---

## Streaming Context Management

### Context Dataclasses

Streaming inference requires maintaining state across chunks. SpeechBrain uses dataclasses to encapsulate this state.

Diagram: Streaming Context Class Hierarchy
```mermaid
classDiagram
    class TransformerASRStreamingContext {
        +DynChunkTrainConfig dynchunktrain_config
        +Any encoder_context
    }
    
    class ConformerEncoderStreamingContext {
        +DynChunkTrainConfig dynchunktrain_config
        +List layers
    }
    
    class ConformerEncoderLayerStreamingContext {
        +int mha_left_context_size
        +Optional Tensor mha_left_context
        +Optional Tensor dcconv_left_context
    }
    
    TransformerASRStreamingContext --> ConformerEncoderStreamingContext : encoder_context
    ConformerEncoderStreamingContext --> ConformerEncoderLayerStreamingContext : layers[*]
```
Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:32-44](), [speechbrain/lobes/models/transformer/Conformer.py:32-73]()

---

## Streaming Inference Flow

### TransformerASR.encode_streaming Method

The `encode_streaming` method is the main entry point for streaming inference, updating mutable contexts layer-by-layer and handling chunk inputs incrementally.

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:546-639]()

### ConformerEncoderLayer.forward_streaming Method

Each Conformer encoder layer processes chunks using left context for both MHA and depthwise convolution modules, updating cached tensors in `ConformerEncoderLayerStreamingContext`.

Sources: [speechbrain/lobes/models/transformer/Conformer.py:499-598]()

---

## Usage in Training and Inference

### Configuring Dynamic Chunk Training

To train a model with DCT, pass the `dynchunktrain_config` parameter when calling the encoder inside `compute_forward()`.

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:475-544]()

### Basic Streaming Inference Example

```python
import torch
from speechbrain.lobes.models.transformer.TransformerASR import TransformerASR
from speechbrain.utils.dynamic_chunk_training import DynChunkTrainConfig

# Initialize model
net = TransformerASR(
    tgt_vocab=100,
    input_size=64,
    d_model=64,
    nhead=8,
    num_encoder_layers=2,
    num_decoder_layers=0,
    encoder_module="conformer",
    attention_type="RelPosMHAXL",
    normalize_before=True,
    causal=False,
)

# Create streaming context
dynchunk_config = DynChunkTrainConfig(chunk_size=16, left_context_size=1)
ctx = net.make_streaming_context(dynchunk_config)

# Process chunks sequentially
chunk1 = torch.rand([8, 16, 64])  # (batch, time, features)
out1 = net.encode_streaming(chunk1, ctx)

chunk2 = torch.rand([8, 16, 64])
out2 = net.encode_streaming(chunk2, ctx)  # ctx is mutated with left context
```
Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:563-597](), [speechbrain/lobes/models/transformer/TransformerASR.py:641-666]()

---

## Key Considerations

### Training vs. Inference

| Aspect | Training (DCT) | Inference (Streaming) |
|--------|----------------|----------------------|
| Input | Full utterances divided into chunks | Real-time audio chunks |
| Masking | Applied via attention masks | No masking (only left context concatenation) |
| Context | Simulated (within same sequence) | Real (from previous chunks) |
| Batching | Full batch of utterances | Typically batch size = 1 for real-time |
| Method | `encode()` with `dynchunktrain_config` | `encode_streaming()` with context object |

Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:475-639]()

---

# Page: CRDNN and Composite Architectures

# CRDNN and Composite Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/DNS/dns_download.py](recipes/DNS/dns_download.py)
- [recipes/IEMOCAP/iemocap_prepare.py](recipes/IEMOCAP/iemocap_prepare.py)
- [recipes/Libriheavy/ASR/transformer/README.md](recipes/Libriheavy/ASR/transformer/README.md)
- [recipes/Libriheavy/ASR/transformer/hparams/conformer_large.yaml](recipes/Libriheavy/ASR/transformer/hparams/conformer_large.yaml)
- [recipes/Libriheavy/ASR/transformer/libriheavy_prepare.py](recipes/Libriheavy/ASR/transformer/libriheavy_prepare.py)
- [recipes/Libriheavy/ASR/transformer/train.py](recipes/Libriheavy/ASR/transformer/train.py)
- [recipes/Libriheavy/README.md](recipes/Libriheavy/README.md)
- [recipes/Libriheavy/libriheavy_prepare.py](recipes/Libriheavy/libriheavy_prepare.py)
- [speechbrain/lobes/models/CRDNN.py](speechbrain/lobes/models/CRDNN.py)
- [speechbrain/lobes/models/Cnn14.py](speechbrain/lobes/models/Cnn14.py)
- [speechbrain/lobes/models/RNNLM.py](speechbrain/lobes/models/RNNLM.py)
- [speechbrain/lobes/models/VanillaNN.py](speechbrain/lobes/models/VanillaNN.py)
- [speechbrain/lobes/models/Xvector.py](speechbrain/lobes/models/Xvector.py)
- [speechbrain/nnet/CNN.py](speechbrain/nnet/CNN.py)
- [speechbrain/nnet/RNN.py](speechbrain/nnet/RNN.py)
- [speechbrain/nnet/containers.py](speechbrain/nnet/containers.py)
- [speechbrain/nnet/dropout.py](speechbrain/nnet/dropout.py)
- [speechbrain/nnet/embedding.py](speechbrain/nnet/embedding.py)
- [speechbrain/nnet/linear.py](speechbrain/nnet/linear.py)
- [speechbrain/nnet/normalization.py](speechbrain/nnet/normalization.py)
- [speechbrain/nnet/pooling.py](speechbrain/nnet/pooling.py)
- [speechbrain/utils/callchains.py](speechbrain/utils/callchains.py)
- [speechbrain/utils/kmeans.py](speechbrain/utils/kmeans.py)
- [tests/unittests/test_CNN.py](tests/unittests/test_CNN.py)
- [tests/unittests/test_RNN.py](tests/unittests/test_RNN.py)
- [tests/unittests/test_activations.py](tests/unittests/test_activations.py)
- [tests/unittests/test_callchains.py](tests/unittests/test_callchains.py)
- [tests/unittests/test_containers.py](tests/unittests/test_containers.py)
- [tests/unittests/test_dropout.py](tests/unittests/test_dropout.py)
- [tests/unittests/test_embedding.py](tests/unittests/test_embedding.py)
- [tests/unittests/test_linear.py](tests/unittests/test_linear.py)
- [tests/unittests/test_normalization.py](tests/unittests/test_normalization.py)
- [tests/unittests/test_pooling.py](tests/unittests/test_pooling.py)

</details>



This page documents SpeechBrain's high-level composite architectures and specialized lobes located in `speechbrain/lobes/models/`. These models integrate foundational neural network blocks (`speechbrain/nnet/`) into complete feature extractors and classifiers for tasks such as speech recognition, speaker identification, and acoustic scene classification.

---

## 1. Overview of Composite Architectures

Composite lobes in SpeechBrain encapsulate multi-stage neural pipelines into reusable PyTorch modules. By inheriting from containers like `Sequential` [speechbrain/nnet/containers.py:20-163](), these models automate shape inference, layer concatenation, and sequence length handling.

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Task / Architecture Space"]
        CRDNN_NL["CRDNN<br/>Convolutional-Recurrent-DNN"]
        Xvector_NL["X-vector<br/>Speaker Recognition / TDNN"]
        Cnn14_NL["Cnn14<br/>Audio Tagging / CNN-2D"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CRDNN_CLS["speechbrain.lobes.models.CRDNN.CRDNN"]
        Xvector_CLS["speechbrain.lobes.models.Xvector.Xvector"]
        Cnn14_CLS["speechbrain.lobes.models.Cnn14.Cnn14"]
    end

    CRDNN_NL --> CRDNN_CLS
    Xvector_NL --> Xvector_CLS
    Cnn14_NL --> Cnn14_CLS
```
*Diagram 1: Bridging Natural Language model definitions to SpeechBrain code entities.*

Sources: [speechbrain/lobes/models/CRDNN.py:1-16](), [speechbrain/lobes/models/Xvector.py:19-48](), [speechbrain/lobes/models/Cnn14.py:132-155]()

---

## 2. CRDNN Architecture

The `CRDNN` class combines convolutional neural networks (CNNs), recurrent neural networks (RNNs), and deep neural networks (DNNs) into a unified sequence processor. It is defined in `speechbrain/lobes/models/CRDNN.py`.

### Pipeline Structure

```mermaid
graph LR
    Input["Input<br/>[batch, time, feats]"]
    CNN["CNN Blocks<br/>Conv2d + Norm + Pool"]
    TimePool["Optional TimePooling<br/>Pooling1d"]
    Projection["Optional Projection<br/>Linear + Norm + Act"]
    RNN["RNN Layers<br/>LiGRU/LSTM/GRU"]
    DNN["DNN Blocks<br/>Linear + Norm + Act"]
    Output["Output<br/>[batch, time, neurons]"]

    Input --> CNN
    CNN --> TimePool
    TimePool --> Projection
    Projection --> RNN
    RNN --> DNN
    DNN --> Output
```
*Diagram 2: Data flow through the `CRDNN` pipeline.*

### Implementation Details

The constructor inspects input dimensions and constructs sub-modules dynamically using the `Sequential` base class [speechbrain/nnet/containers.py:20-163]():

- **CNN Stage**: Instantiates `cnn_blocks` containing 2D convolutions, activation layers, and either 1D or 2D pooling [speechbrain/lobes/models/CRDNN.py:114-126]().
- **Projection Stage**: When `projection_dim != -1`, a linear projection layer reduces flattened feature dimensions prior to the RNN stage [speechbrain/lobes/models/CRDNN.py:144-156]().
- **RNN Stage**: Supports vanilla `RNN`, `LSTM`, `GRU`, and `LiGRU`. If `use_rnnp=True`, individual recurrent layers alternate with linear projection layers [speechbrain/lobes/models/CRDNN.py:158-185]().
- **DNN Stage**: Appends fully-connected blocks with normalization and dropout [speechbrain/lobes/models/CRDNN.py:187-197]().

Sources: [speechbrain/lobes/models/CRDNN.py:16-197]()

---

## 3. Xvector Speaker & Diarization Models

The `Xvector` model family (`speechbrain/lobes/models/Xvector.py`) implements Time-Delay Neural Network (TDNN) architectures widely used for speaker verification and diarization.

### Components and Flow

```mermaid
graph TB
    Input["Input Feats<br/>[batch, time, in_channels]"]
    TDNN["TDNN Blocks<br/>Conv1d + Act + BatchNorm1d"]
    StatPool["StatisticsPooling<br/>Computes mean and std over time"]
    Linear["Linear Projection<br/>[batch, 1, lin_neurons]"]
    Output["X-vector Embedding"]

    Input --> TDNN
    TDNN --> StatPool
    StatPool --> Linear
    Linear --> Output
```
*Diagram 3: `Xvector` feature extraction pipeline.*

### Key Classes

- `Xvector`: Sequences 1D convolutional TDNN blocks with dilations, followed by `StatisticsPooling` and a linear bottleneck layer [speechbrain/lobes/models/Xvector.py:19-92]().
- `Classifier`: Appends an MLP classification head with batch normalization and log-softmax on top of X-vector embeddings [speechbrain/lobes/models/Xvector.py:118-184]().
- `Discriminator`: Implements a binary or adversarial discriminator head over latent representations [speechbrain/lobes/models/Xvector.py:186-225]().

Sources: [speechbrain/lobes/models/Xvector.py:19-246]()

---

## 4. Cnn14 Audio Classification Architecture

The `Cnn14` architecture (`speechbrain/lobes/models/Cnn14.py`) implements a deep 2D convolutional network adapted for audio tagging and acoustic scene classification.

### Structure

```mermaid
graph LR
    Input["Mel Spectrogram<br/>[batch, time, mel_bins]"]
    Norm0["Normalization0<br/>BatchNorm2d/InstanceNorm2d"]
    B1["ConvBlock 1<br/>64 channels"]
    B2["ConvBlock 2<br/>128 channels"]
    B3["ConvBlock 3<br/>256 channels"]
    B4["ConvBlock 4<br/>512 channels"]
    B5["ConvBlock 5<br/>1024 channels"]
    B6["ConvBlock 6<br/>emb_dim channels"]
    Output["Embeddings / Representations"]

    Input --> Norm0 --> B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> Output
```
*Diagram 4: `Cnn14` multi-block convolutional hierarchy.*

### Implementation Details

- `ConvBlock`: Implements two `nn.Conv2d` layers with kernel size `(3, 3)`, padding `(1, 1)`, normalization (`bn`, `in`, or `ln`), ReLU activation, and configurable pooling (`avg`, `max`, or `avg+max`) [speechbrain/lobes/models/Cnn14.py:28-130]().
- `Cnn14`: Chains six `ConvBlock` modules with progressively increasing channel dimensions to process 2D time-frequency representations [speechbrain/lobes/models/Cnn14.py:132-217]().

Sources: [speechbrain/lobes/models/Cnn14.py:1-217]()

---

## 5. Container Integration and Sequential Routing

Composite lobes rely heavily on container utilities in `speechbrain/nnet/containers.py` to manage module execution and shape inference.

```mermaid
graph TB
    SequentialBase["speechbrain.nnet.containers.Sequential"]
    LengthsCapable["speechbrain.nnet.containers.LengthsCapableSequential"]
    
    CRDNN_Model["speechbrain.lobes.models.CRDNN.CRDNN"]
    Classifier_Model["speechbrain.lobes.models.Xvector.Classifier"]

    CRDNN_Model --> SequentialBase
    Classifier_Model --> SequentialBase
    LengthsCapable --> SequentialBase
```
*Diagram 5: Relationship between container classes and composite lobes.*

### Shape Inference and Length Propagation
- `Sequential` automatically inspects `input_shape` during initialization and propagates expected tensor dimensions through successive sub-modules using `get_output_shape()` [speechbrain/nnet/containers.py:20-143]().
- `LengthsCapableSequential` extends container logic to forward sequence lengths (`lengths` or `wav_lens`) to layers that require padding awareness, such as recurrent layers or normalization modules [speechbrain/nnet/containers.py:165-189]().

Sources: [speechbrain/nnet/containers.py:20-189]()

---

# Page: Generative Models: Diffusion, GANs and Vocoders

# Generative Models: Diffusion, GANs and Vocoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/AudioMNIST/audiomnist_prepare.py](recipes/AudioMNIST/audiomnist_prepare.py)
- [recipes/AudioMNIST/diffusion/README.md](recipes/AudioMNIST/diffusion/README.md)
- [recipes/AudioMNIST/diffusion/hparams/train.yaml](recipes/AudioMNIST/diffusion/hparams/train.yaml)
- [recipes/AudioMNIST/diffusion/hparams/train_latent.yaml](recipes/AudioMNIST/diffusion/hparams/train_latent.yaml)
- [recipes/AudioMNIST/diffusion/train.py](recipes/AudioMNIST/diffusion/train.py)
- [recipes/CVSS/S2ST/train.py](recipes/CVSS/S2ST/train.py)
- [recipes/LibriSpeech/ASR/CTC/hparams/train_hf_wav2vec_rnn_rescoring.yaml](recipes/LibriSpeech/ASR/CTC/hparams/train_hf_wav2vec_rnn_rescoring.yaml)
- [recipes/Voicebank/ASR/CTC/hparams/train.yaml](recipes/Voicebank/ASR/CTC/hparams/train.yaml)
- [recipes/Voicebank/enhance/MetricGAN/hparams/train.yaml](recipes/Voicebank/enhance/MetricGAN/hparams/train.yaml)
- [recipes/Voicebank/enhance/spectral_mask/hparams/train.yaml](recipes/Voicebank/enhance/spectral_mask/hparams/train.yaml)
- [recipes/Voicebank/enhance/waveform_map/hparams/train.yaml](recipes/Voicebank/enhance/waveform_map/hparams/train.yaml)
- [speechbrain/lobes/models/HifiGAN.py](speechbrain/lobes/models/HifiGAN.py)
- [speechbrain/lobes/models/MetricGAN.py](speechbrain/lobes/models/MetricGAN.py)
- [speechbrain/lobes/models/beats.py](speechbrain/lobes/models/beats.py)
- [speechbrain/nnet/diffusion.py](speechbrain/nnet/diffusion.py)
- [speechbrain/nnet/unet.py](speechbrain/nnet/unet.py)
- [tests/recipes/AudioMNIST.csv](tests/recipes/AudioMNIST.csv)
- [tests/samples/annotation/AudioMNIST_test.json](tests/samples/annotation/AudioMNIST_test.json)
- [tests/samples/annotation/AudioMNIST_train.json](tests/samples/annotation/AudioMNIST_train.json)
- [tests/samples/annotation/AudioMNIST_valid.json](tests/samples/annotation/AudioMNIST_valid.json)

</details>



## Purpose and Scope
This page documents the generative modeling infrastructure within SpeechBrain, covering Denoising Diffusion Probabilistic Models (DDPM) and their UNet backbones (`speechbrain/nnet/diffusion.py`, `speechbrain/nnet/unet.py`), neural vocoders like HiFi-GAN (`speechbrain/lobes/models/HifiGAN.py`), GAN-based speech enhancement models such as MetricGAN (`speechbrain/lobes/models/MetricGAN.py`), and end-to-end generative recipes such as the AudioMNIST diffusion workflow (`recipes/AudioMNIST/diffusion/train.py`).

---

## 1. Denoising Diffusion Probabilistic Models (DDPM) & UNet Backbone

SpeechBrain implements diffusion models through a base `Diffuser` class and a concrete `DenoisingDiffusion` class located in `speechbrain/nnet/diffusion.py`. The underlying network architecture is a flexible UNet model adapted for spectrogram and feature generation in `speechbrain/nnet/unet.py`.

### Core Diffusion Classes
- `Diffuser`: The abstract base class defined in `[speechbrain/nnet/diffusion.py:24-123]()` managing noise configuration, forward distortion via `distort()`, and training sample generation via `train_sample()`.
- `DenoisingDiffusion`: Implements the classic DDPM formulation (`[speechbrain/nnet/diffusion.py:131-207]()`), computing coefficient schedules (`alphas`, `betas`, `alphas_cumprod`) and executing iterative reverse diffusion sampling.
- `UNetModel`: Implements multi-scale residual blocks, spatial/temporal attention layers, and timestep conditioning (`[speechbrain/nnet/unet.py]()`).
- `timestep_embedding`: Generates sinusoidal positional embeddings for diffusion timesteps (`[speechbrain/nnet/unet.py:106-136]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CleanSpectrogramBatch"] --> B["ForwardDiffusionNoiseAddition"]
    end
    subgraph "CodeEntitySpace"
        C["speechbrain/nnet/diffusion.py:DenoisingDiffusion"] --> D["speechbrain/nnet/diffusion.py:Diffuser.distort"]
        D --> E["speechbrain/nnet/unet.py:UNetModel"]
        E --> F["speechbrain/nnet/unet.py:timestep_embedding"]
    end
    A --> C
```
Sources: `[speechbrain/nnet/diffusion.py:24-207]()`, `[speechbrain/nnet/unet.py:46-136]()`

---

## 2. Vocoders and Neural Synthesis (HiFi-GAN)

High-fidelity neural waveform synthesis is supported through HiFi-GAN implementations in SpeechBrain (`[speechbrain/lobes/models/HifiGAN.py]()`). HiFi-GAN acts as a vocoder converting mel-spectrograms into time-domain raw audio waveforms via transposed convolutions and multi-receptive field fusion residual blocks.

### Key Components
- `dynamic_range_compression`: Applies log-compression with clamping to mel-spectrogram features (`[speechbrain/lobes/models/HifiGAN.py:46-48]()`).
- `mel_spectrogram`: Computes mel filterbank representations from raw audio tensors using torchaudio transforms (`[speechbrain/lobes/models/HifiGAN.py:51-121]()`).
- `ResBlock1`: Residual blocks containing multi-dilation convolutional layers (`[speechbrain/lobes/models/HifiGAN.py:190-215]()`) to capture diverse periodic patterns in speech signals.

Sources: `[speechbrain/lobes/models/HifiGAN.py:46-215]()`

---

## 3. GAN-Based Speech Enhancement (MetricGAN)

MetricGAN optimizes speech enhancement generators directly against non-differentiable evaluation metrics (such as PESQ or STOI) by training a discriminator to estimate metric scores.

### Implementation Details
- `xavier_init_layer`: Utility for initializing layers with spectral normalization and Xavier uniform weights (`[speechbrain/lobes/models/MetricGAN.py:14-29]()`).
- `Learnable_sigmoid`: A custom activation module with learnable per-feature slopes (`[speechbrain/lobes/models/MetricGAN.py:37-57]()`).
- `EnhancementGenerator`: A bidirectional LSTM network with custom recurrent orthogonal and linear Xavier initializations (`[speechbrain/lobes/models/MetricGAN.py:59-120]()`).
- `MetricDiscriminator`: A 2D convolutional and linear architecture predicting perceptual quality scores (`[speechbrain/lobes/models/MetricGAN.py:122-195]()`).

Sources: `[speechbrain/lobes/models/MetricGAN.py:14-195]()`

---

## 4. AudioMNIST Diffusion Recipe and Data Pipeline

The AudioMNIST diffusion recipe (`[recipes/AudioMNIST/diffusion/train.py]()`) demonstrates training both standard sample-space diffusion and latent diffusion models on spoken digit recordings.

### Data Preparation & Brain Orchestration
- `prepare_audiomnist`: Automatically downloads the AudioMNIST dataset and metadata splits, applying optional trimming, highpass filtering, and amplitude normalization (`[recipes/AudioMNIST/audiomnist_prepare.py:46-202]()`).
- `DiffusionMode`: Enumeration supporting `SIMPLE` (spectrogram-space) and `LATENT` modes (`[recipes/AudioMNIST/diffusion/train.py:46-50]()`).
- `DiffusionPredictions`: Named tuple holding intermediate predictions, noisy samples, and autoencoder states (`[recipes/AudioMNIST/diffusion/train.py:51-64]()`).
- `DiffusionBrain`: Subclass of `sb.Brain` managing optimizers for the UNet model, autoencoders, and done-detectors, and implementing `compute_forward()` (`[recipes/AudioMNIST/diffusion/train.py:68-193]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AudioMNISTCorpus"] --> B["DatasetManifestGeneration"]
        B --> C["DiffusionTrainingLoop"]
    end
    subgraph "CodeEntitySpace"
        D["recipes/AudioMNIST/audiomnist_prepare.py:prepare_audiomnist"] --> E["recipes/AudioMNIST/diffusion/train.py:DiffusionBrain"]
        E --> F["recipes/AudioMNIST/diffusion/train.py:DiffusionBrain.compute_forward"]
        F --> G["speechbrain/nnet/unet.py:UNetModel"]
    end
    A --> D
```
Sources: `[recipes/AudioMNIST/audiomnist_prepare.py:46-202]()`, `[recipes/AudioMNIST/diffusion/train.py:46-193]()`

---

# Page: Decoding and Inference

# Decoding and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/dataio/sampler.py](speechbrain/dataio/sampler.py)
- [speechbrain/dataio/wer.py](speechbrain/dataio/wer.py)
- [speechbrain/decoders/ctc.py](speechbrain/decoders/ctc.py)
- [speechbrain/decoders/seq2seq.py](speechbrain/decoders/seq2seq.py)
- [speechbrain/utils/logger.py](speechbrain/utils/logger.py)
- [speechbrain/utils/profiling.py](speechbrain/utils/profiling.py)
- [speechbrain/utils/superpowers.py](speechbrain/utils/superpowers.py)

</details>



Decoding algorithms and inference systems are responsible for converting neural network outputs (such as log-probabilities, logits, or continuous waveforms) into discrete predictions, transcriptions, classifications, or enhanced signals. This page provides a high-level overview of SpeechBrain's decoding and inference infrastructure.

As a parent page, this overview outlines the main subsystems. For deep technical details, implementations, and algorithmic specifics, refer to the child pages:
- [Seq2Seq Decoding Strategies](#6.1)
- [CTC and Transducer Decoding](#6.2)
- [Scorers and Rescorers](#6.3)
- [Pretrained Inference Interfaces](#6.4)

---

## Decoding and Inference Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputAudio["Input Audio / Features"] --> ModelExec["Neural Network Execution"]
    end

    subgraph "Code Entity Space"
        ModelExec --> S2SBase["speechbrain/decoders/seq2seq.py: S2SBaseSearcher"]
        ModelExec --> CTCBase["speechbrain/decoders/ctc.py: CTCPrefixScore"]
        ModelExec --> TransducerBase["speechbrain/decoders/transducer.py: TransducerBeamSearcher"]
        ModelExec --> InferenceBase["speechbrain/inference/interfaces.py: Pretrained"]
    end

    S2SBase --> Seq2SeqOut["Seq2Seq Predictions"]
    CTCBase --> CTCOut["CTC / Transducer Predictions"]
    TransducerBase --> CTCOut
    InferenceBase --> AppOut["Task-Specific Outputs (ASR, VAD, TTS, etc.)"]
```
Sources: [speechbrain/decoders/seq2seq.py:54-102](), [speechbrain/decoders/ctc.py:26-44](), [speechbrain/inference/()]()

---

## Seq2Seq Decoding Strategies

Sequence-to-Sequence (Seq2Seq) decoding handles autoregressive encoder-decoder architectures where target tokens are generated step-by-step conditioned on encoder hidden states and previously emitted tokens. 

The core abstraction is `S2SBaseSearcher`, which defines standard interfaces for forward steps, memory management, and hypothesis tracking [speechbrain/decoders/seq2seq.py:54-175](). Specialized subclasses implement greedy decoding and beam search variations optimized for architectures like Transformers, RNNs, and Whisper [speechbrain/decoders/seq2seq.py:176-1012]().

For details, see [Seq2Seq Decoding Strategies](#6.1).

Sources: [speechbrain/decoders/seq2seq.py:1-1012]()

---

## CTC and Transducer Decoding

For alignment-free or streaming speech recognition, SpeechBrain provides Connectionist Temporal Classification (CTC) and Recurrent Neural Network Transducer (RNN-T) decoders. 

CTC decoding supports greedy search, beam search, and prefix scoring via `CTCPrefixScore` to efficiently compute sequence log-probabilities [speechbrain/decoders/ctc.py:26-44](). Transducer models combine transcription and prediction networks through a joint network, supporting dedicated greedy and beam search algorithms with pruning strategies.

For details, see [CTC and Transducer Decoding](#6.2).

Sources: [speechbrain/decoders/ctc.py:1-1905](), [speechbrain/decoders/transducer.py:1-459]()

---

## Scorers and Rescorers

To enhance transcription accuracy, SpeechBrain provides a modular scorer and rescorer system for integrating external Language Models (LMs) during beam search or via n-best list rescoring. 

Utilities such as `ScorerBuilder` and `RescorerBuilder` handle the composition of acoustic scores with N-gram, RNN, or Transformer language model probabilities dynamically during decoding or as a post-processing step.

For details, see [Scorers and Rescorers](#6.3).

Sources: [speechbrain/decoders/seq2seq.py:638-1012]()

---

## Pretrained Inference Interfaces

The `speechbrain/inference` package provides ready-to-use Python interfaces for downstream deployment and inference. Built around the `Pretrained` base class, these modules automate model downloading from HuggingFace, configuration parsing, and input/output preprocessing.

Covered interfaces include automatic speech recognition (`EncoderDecoderASR`), voice activity detection (VAD), speaker identification, source separation, enhancement, text-to-speech (TTS), and audio classification.

For details, see [Pretrained Inference Interfaces](#6.4).

Sources: [speechbrain/inference/()]()

---

# Page: Seq2Seq Decoding Strategies

# Seq2Seq Decoding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/dataio/sampler.py](speechbrain/dataio/sampler.py)
- [speechbrain/dataio/wer.py](speechbrain/dataio/wer.py)
- [speechbrain/decoders/ctc.py](speechbrain/decoders/ctc.py)
- [speechbrain/decoders/seq2seq.py](speechbrain/decoders/seq2seq.py)
- [speechbrain/utils/logger.py](speechbrain/utils/logger.py)
- [speechbrain/utils/profiling.py](speechbrain/utils/profiling.py)
- [speechbrain/utils/superpowers.py](speechbrain/utils/superpowers.py)

</details>



## Purpose and Scope

This page documents the sequence-to-sequence (seq2seq) decoding strategies implemented in SpeechBrain for autoregressive models. These decoders convert encoder representations into sequences of target tokens through either greedy search or advanced beam search algorithms. The implementations support multiple model architectures including Transformers, OpenAI Whisper, and RNN-based attention models.

For CTC and Transducer decoding strategies, see [CTC and Transducer Decoding](#6.2). For high-level inference interfaces that utilize these decoders, see [Pretrained Inference Interfaces](#6.4).

**Sources:** [speechbrain/decoders/seq2seq.py:1-9]()

## Architecture Overview

The seq2seq decoding system follows an object-oriented class hierarchy centered around an abstract base class `S2SBaseSearcher`, with specialized greedy searchers and full beam searchers extending its functionality.

```mermaid
graph TB
    subgraph "speechbrain/decoders/seq2seq.py"
        S2SBaseSearcher["S2SBaseSearcher(bos_index, eos_index, ...)"]
        S2SGreedySearcher["S2SGreedySearcher()"]
        S2STransformerGreedySearcher["S2STransformerGreedySearcher()"]
        S2SWhisperGreedySearcher["S2SWhisperGreedySearcher()"]
        S2SRNNGreedySearcher["S2SRNNGreedySearcher()"]
        S2SBeamSearcher["S2SBeamSearcher()"]
        AlivedHypotheses["AlivedHypotheses(alived_seq, alived_log_probs, sequence_scores)"]
    end
    
    S2SBaseSearcher --> S2SGreedySearcher
    S2SBaseSearcher --> S2SBeamSearcher
    S2SGreedySearcher --> S2STransformerGreedySearcher
    S2SGreedySearcher --> S2SWhisperGreedySearcher
    S2SGreedySearcher --> S2SRNNGreedySearcher
    S2SBeamSearcher --> AlivedHypotheses
```

**Diagram: Seq2Seq Decoder Class Hierarchy and Code Entity Mapping**

**Sources:** [speechbrain/decoders/seq2seq.py:24-176](), [speechbrain/decoders/seq2seq.py:314-636]()

## Base Searcher Interface

The `S2SBaseSearcher` class [speechbrain/decoders/seq2seq.py:54]() defines the abstract interface that all seq2seq decoders inherit. It establishes standard initialization parameters and core contract methods.

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `bos_index` | int | Beginning-of-sequence token index |
| `eos_index` | int | End-of-sequence token index |
| `min_decode_ratio` | float | Minimum decoding steps relative to encoder length |
| `max_decode_ratio` | float | Maximum decoding steps relative to encoder length |

### Core Methods and Code Entities

```mermaid
graph LR
    subgraph "S2SBaseSearcher Interface Methods"
        forward["forward(enc_states, wav_len)"]
        forward_step["forward_step(inp_tokens, memory, enc_states, enc_lens)"]
        reset_mem["reset_mem(batch_size, device)"]
        _check_end_condition["_check_end_condition(memory)"]
    end
```

**Diagram: Abstract Interface Methods in S2SBaseSearcher**

- `forward(enc_states, wav_len)` [speechbrain/decoders/seq2seq.py:79](): Main entry point returning hypotheses, lengths, scores, and log probabilities.
- `forward_step(...)` [speechbrain/decoders/seq2seq.py:105](): Performs a single autoregressive step.
- `reset_mem(...)` [speechbrain/decoders/seq2seq.py:136](): Initializes or resets model memory (e.g., hidden states, KV caches).
- `_check_end_condition(...)` [speechbrain/decoders/seq2seq.py:167](): Evaluates custom termination criteria (such as maximum token limits).

**Sources:** [speechbrain/decoders/seq2seq.py:54-174]()

## Greedy Search Implementations

Greedy search selects the token with the highest probability at each step. SpeechBrain implements a general greedy searcher along with specific variants for Transformers, Whisper, and RNN models.

### General Greedy Search

`S2SGreedySearcher` [speechbrain/decoders/seq2seq.py:176]() implements the base greedy decoding loop with optional temperature-based sampling.

```mermaid
graph TD
    Start["S2SGreedySearcher.forward()"] --> Init["reset_mem() & setup inp_tokens=[BOS]"]
    Init --> Loop{"While step < max_decode_steps"}
    Loop -->|Yes| Step["forward_step(inp_tokens, memory, enc_states, enc_lens)"]
    Step --> Sample["Categorical sampling / argmax(logits, dim=-1)"]
    Sample --> CheckEOS["Check if all hypotheses hit EOS"]
    CheckEOS -->|No| Update["Append tokens & update memory"]
    Update --> Loop
    CheckEOS -->|Yes| Return["Return hyps, top_lengths, top_scores"]
    Loop -->|No| Return
```

**Diagram: Greedy Search Execution Flow**

**Sources:** [speechbrain/decoders/seq2seq.py:176-312]()

### Transformer, Whisper, and RNN Greedy Searchers

- **`S2STransformerGreedySearcher`** [speechbrain/decoders/seq2seq.py:314](): Integrates with Transformer/Conformer encoders and decoders, utilizing `_update_mem` to manage token history and feeding decoder outputs through a linear projection layer (`fc`).
- **`S2SWhisperGreedySearcher`** [speechbrain/decoders/seq2seq.py:352](): Implements specialized decoding for OpenAI Whisper models, supporting KV-caching, initial prompt/language token setup, token suppression (`suppress_tokens`, `suppress_blank`), and no-speech probability detection.
- **`S2SRNNGreedySearcher`** [speechbrain/decoders/seq2seq.py:567](): Tailored for `AttentionalRNNDecoder`, explicitly tracking recurrent hidden states (`hs`), context vectors (`c`), and attention weights (`w`).

**Sources:** [speechbrain/decoders/seq2seq.py:314-636]()

## Beam Search Implementation

`S2SBeamSearcher` [speechbrain/decoders/seq2seq.py:638]() implements full beam search decoding supporting length normalization, EOS thresholds, attention shift constraints, and external scorer integration (such as CTC and Language Models).

### Beam Search Architecture & Workflow

```mermaid
graph TD
    Start["S2SBeamSearcher.forward()"] --> InitBeam["Initialize AlivedHypotheses & Memory"]
    InitBeam --> Loop{"step < max_decode_steps"}
    Loop -->|Yes| StepFwd["forward_step() -> logits, memory, attn"]
    StepFwd --> Scorer["scorer.score() -> Combine CTC / LM / Attention"]
    Scorer --> LengthNorm{"length_normalization == True?"}
    LengthNorm -->|Yes| Norm["Divide cumulative score by sequence length"]
    LengthNorm -->|No| EOSCheck
    Norm --> EOSCheck
    EOSCheck["Apply EOS threshold & min/max decode ratio masks"] --> TopK["Select top beam_size candidates"]
    TopK --> Permute["_scorer_permute_memory_step() & reorder memory"]
    Permute --> CheckEnd{"All beams finished or max steps reached?"}
    CheckEnd -->|No| Loop
    CheckEnd -->|Yes| Finalize["Sort & Return hypotheses"]
    Loop -->|No| Finalize
```

**Diagram: S2SBeamSearcher Execution Pipeline**

### Key Parameters and Configuration

| Parameter | Type | Default | Description |
|-----------| int | — | Number of maintained hypotheses (beam width) |
| `scorer` | ScorerBuilder | `None` | External scorer container for LM/CTC integration |
| `length_normalization` | bool | `True` | Normalizes log-probabilities by length |
| `using_eos_threshold` | bool | `True` | Controls premature EOS emission via dynamic thresholds |
| `eos_threshold` | float | `1.5` | Threshold multiplier for EOS score validation |
| `using_max_attn_shift` | bool | `False` | Restricts rapid attention movement across frames |
| `max_attn_shift` | int | `60` | Maximum allowed frame shift for attention peaks |

**Sources:** [speechbrain/decoders/seq2seq.py:638-794]()

### Memory Permutation and Hypothesis Management

During beam search, hypothesis pruning and expansion require reordering underlying states across batches and beams. `S2SBeamSearcher` uses helper methods such as `_attn_weight_permute_memory_step()`, `_max_attn_shift_permute_memory_step()`, and `_scorer_permute_memory_step()` to synchronize memory tensors with selected beam predecessors. Active hypotheses are encapsulated using the `AlivedHypotheses` data structure [speechbrain/decoders/seq2seq.py:24]().

**Sources:** [speechbrain/decoders/seq2seq.py:24-52](), [speechbrain/decoders/seq2seq.py:946-1012]()

---
**Sources:** [speechbrain/decoders/seq2seq.py:1-1468]()

---

# Page: CTC and Transducer Decoding

# CTC and Transducer Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dict-speechbrain.txt](.dict-speechbrain.txt)
- [recipes/LibriSpeech/ASR/transformer/hparams/train_whisper_lora.yaml](recipes/LibriSpeech/ASR/transformer/hparams/train_whisper_lora.yaml)
- [recipes/TIMIT/ASR/transducer/extra_requirements.txt](recipes/TIMIT/ASR/transducer/extra_requirements.txt)
- [recipes/UrbanSound8k/SoundClassification/extra_requirements.txt](recipes/UrbanSound8k/SoundClassification/extra_requirements.txt)
- [recipes/ZaionEmotionDataset/emotion_diarization/extra_requirements.txt](recipes/ZaionEmotionDataset/emotion_diarization/extra_requirements.txt)
- [recipes/timers-and-such/extra_requirements.txt](recipes/timers-and-such/extra_requirements.txt)
- [speechbrain/alignment/ctc_segmentation.py](speechbrain/alignment/ctc_segmentation.py)
- [speechbrain/dataio/sampler.py](speechbrain/dataio/sampler.py)
- [speechbrain/dataio/wer.py](speechbrain/dataio/wer.py)
- [speechbrain/decoders/ctc.py](speechbrain/decoders/ctc.py)
- [speechbrain/decoders/seq2seq.py](speechbrain/decoders/seq2seq.py)
- [speechbrain/decoders/transducer.py](speechbrain/decoders/transducer.py)
- [speechbrain/inference/ASR.py](speechbrain/inference/ASR.py)
- [speechbrain/lobes/models/discrete/dac.py](speechbrain/lobes/models/discrete/dac.py)
- [speechbrain/nnet/transducer/transducer_joint.py](speechbrain/nnet/transducer/transducer_joint.py)
- [speechbrain/utils/logger.py](speechbrain/utils/logger.py)
- [speechbrain/utils/profiling.py](speechbrain/utils/profiling.py)
- [speechbrain/utils/superpowers.py](speechbrain/utils/superpowers.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/README.md](tests/templates/fetching_ddp_dynbatch_finetuning/README.md)
- [tests/templates/fetching_ddp_dynbatch_finetuning/finetune.py](tests/templates/fetching_ddp_dynbatch_finetuning/finetune.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/finetune.yaml](tests/templates/fetching_ddp_dynbatch_finetuning/finetune.yaml)
- [tests/templates/fetching_ddp_dynbatch_finetuning/finetune_fetch_once.py](tests/templates/fetching_ddp_dynbatch_finetuning/finetune_fetch_once.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/finetune_fetch_once.yaml](tests/templates/fetching_ddp_dynbatch_finetuning/finetune_fetch_once.yaml)
- [tests/templates/fetching_ddp_dynbatch_finetuning/multisource_mini_recipe.py](tests/templates/fetching_ddp_dynbatch_finetuning/multisource_mini_recipe.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/multisource_mini_recipe.yaml](tests/templates/fetching_ddp_dynbatch_finetuning/multisource_mini_recipe.yaml)

</details>



This page covers decoding algorithms for Connectionist Temporal Classification (CTC) and Transducer models in SpeechBrain. These algorithms convert model outputs (frame-level or joint network probabilities) into discrete token sequences. The main components are:

- **CTC Greedy Decoding**: Simple frame-by-frame argmax with repetition collapsing
- **CTC Beam Search**: Efficient prefix-based beam search with optional language model integration
- **Transducer Beam Search and Joint Networks**: Joint network scoring with hypothesis expansion and streaming support
- **CTC Segmentation and Alignment**: Forced alignment and segmentation using CTC scores

For seq2seq decoding strategies, see [Seq2Seq Decoding Strategies](6.1) [speechbrain/decoders/seq2seq.py:1-2247](). For high-level inference interfaces, see [Pretrained Inference Interfaces](6.4) [speechbrain/inference/ASR.py:1-1546]().

Sources: [speechbrain/decoders/ctc.py:1-1905](), [speechbrain/decoders/transducer.py:1-648]()

## CTC Decoding Overview

CTC decoding converts frame-level probability distributions into text by handling the alignment between variable-length input and output sequences. The key insight is that CTC allows repetitions and blank symbols, which must be collapsed during decoding.

### CTC Decoding Data Flow

```mermaid
graph TD
    Encoder["EncoderOutput\n[batch, time, features]"] --> CTCLinear["CTCLinearLayer"]
    CTCLinear --> LogProbs["LogProbabilities\n[batch, time, vocab]"]
    LogProbs --> GreedyPath["GreedySearcher\nctc_greedy_decode"]
    LogProbs --> BeamPath["BeamSearcher\nCTCBeamSearcher"]
    GreedyPath --> FilterCTC["filter_ctc_output"]
    FilterCTC --> Text1["DecodedTextOutput"]
    BeamPath --> Hypotheses["CTCBeamObjects"]
    Hypotheses --> Text2["DecodedTextOutput"]
```

Sources: [speechbrain/decoders/ctc.py:1-1905]()

## CTC Greedy Decoding

The simplest CTC decoding strategy takes the argmax at each frame and collapses repetitions.

### Algorithm and Key Functions

The greedy decoding routine extracts token IDs per frame and cleans up duplicate and blank tokens.

```mermaid
flowchart TD
    Input["FrameProbabilities\n[batch, time, vocab]"] --> Argmax["torch.max\nalong vocab dim"]
    Argmax --> Predictions["TokenIDsPerFrame"]
    Predictions --> Group["groupby\ncollapse repetitions"]
    Group --> Filter["RemoveBlankTokens\nblank_id"]
    Filter --> Output["FinalTokenSequence"]
```

Sources: [speechbrain/decoders/ctc.py:1-1905]()

| Function / Class | Role | File Path |
|------------------|------|-----------|
| `ctc_greedy_decode` | Main greedy decoding entry point over batches | [speechbrain/decoders/ctc.py:1-1905]() |
| `filter_ctc_output` | Applies CTC merge rules (collapse repetitions, remove blanks) | [speechbrain/decoders/ctc.py:1-1905]() |

Sources: [speechbrain/decoders/ctc.py:1-1905]()

## CTC Beam Search

CTC beam search maintains multiple hypotheses and uses the CTC prefix score algorithm for efficient scoring.

### CTCPrefixScore Algorithm

The core of CTC beam search is the prefix score algorithm from Watanabe et al. (2017), implemented via the `CTCPrefixScore` class [speechbrain/decoders/ctc.py:26-44](). It computes prefix probabilities over frames using forward variables stored in two states:
- `r[t, 0]`: Probability of ending in a non-blank at time `t` [speechbrain/decoders/ctc.py:64-74]()
- `r[t, 1]`: Probability of ending in a blank at time `t` [speechbrain/decoders/ctc.py:64-74]()

### CTCPrefixScore Data Structures and Code Entities

```mermaid
graph TD
    subgraph "Code Entity Space"
        CP["CTCPrefixScore.__init__"] --> Mask["length_to_mask"]
        Mask --> TensorStack["torch.stack xnb and xb"]
        TensorStack --> Step["CTCPrefixScore.forward_step"]
        Step --> Scorer["ScoringTableAndCandidates"]
    end
    
    subgraph "Natural Language Space"
        EncoderInputs["Encoder States"] --> Masking["Mask Padding Frames"]
        Masking --> SplitProbs["Separate Non-Blank/Blank Posteriors"]
        SplitProbs --> PrefixScoring["Compute Hypothesis Prefix Scores"]
    end
```

Sources: [speechbrain/decoders/ctc.py:26-192]()

### CTCBeamSearcher and Hypotheses

Each hypothesis in the beam search is managed through structured dataclasses and search classes:

| Class / Component | Purpose |
|-------------------|---------|
| `CTCBeam` | Dataclass tracking score, text, frames, and state for a single beam hypothesis [speechbrain/decoders/ctc.py:380-492]() |
| `CTCBeamSearcher` | Implements beam search with vocabulary pruning and language model rescoring [speechbrain/decoders/ctc.py:539-714]() |

Sources: [speechbrain/decoders/ctc.py:380-714]()

## KenLM Integration

SpeechBrain integrates external n-gram language models via KenLM during CTC and sequence-to-sequence beam search.

### Scorer Architecture

During beam search, language model weights (`alpha`) and word insertion bonuses (`beta`) are combined with CTC prefix scores. When a hypothesis reaches a word boundary (e.g., via space or subword tokens), the language model evaluates the word sequence, returning log-probabilities that influence the overall beam ranking.

Sources: [speechbrain/decoders/ctc.py:616-714]()

## Transducer Decoding

Transducer models (RNN-T, Transformer Transducer) jointly model acoustic and linguistic dependencies using a Transcription Network (TN), a Prediction Network (PN), and a Joint Network (`Transducer_joint`) [speechbrain/nnet/transducer/transducer_joint.py:15-42]().

SpeechBrain provides decoding via `TransducerBeamSearcher` [speechbrain/decoders/transducer.py:25-135]().

### Greedy and Beam Search Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        BS["TransducerBeamSearcher"] --> Mode{"beam_size <= 1?"}
        Mode -- "Yes" --> Greedy["transducer_greedy_decode"]
        Mode -- "No" --> Beam["transducer_beam_search_decode"]
        Greedy --> Joint["Transducer_joint"]
        Beam --> Joint
        Joint --> Classifier["classifier_network"]
    end
    
    subgraph "Natural Language Space"
        EncoderOut["Transcription Network Output"] --> FrameProc["Iterate over Time Steps"]
        FrameProc --> JointFusion["Combine TN and PN representations"]
        JointFusion --> TokenPred["Select Next Token / Blank"]
    end
```

Sources: [speechbrain/decoders/transducer.py:25-139](), [speechbrain/nnet/transducer/transducer_joint.py:15-102]()

### Streaming Transducer Decoding

For streaming ASR applications, `TransducerBeamSearcher` implements `transducer_greedy_decode_streaming` [speechbrain/decoders/transducer.py:16-23](). It uses `TransducerGreedySearcherStreamingContext` to preserve hidden states across incremental audio chunk evaluations.

```mermaid
flowchart LR
    Chunk["AudioInputChunk"] --> Feat["FeatureExtraction"]
    Feat --> TN["TranscriptionNetwork"]
    TN --> Dec["transducer_greedy_decode_streaming"]
    Dec --> Context["TransducerGreedySearcherStreamingContext"]
    Context --> Dec
    Dec --> Output["PartialTranscription"]
```

Sources: [speechbrain/decoders/transducer.py:15-23](), [speechbrain/decoders/transducer.py:152-300]()

## CTC Segmentation and Alignment

CTC-based segmentation and forced alignment utilities are integrated into SpeechBrain under `speechbrain.integrations.alignment.ctc_seg`, preserving backward compatibility via proxy modules [speechbrain/alignment/ctc_segmentation.py:1-11](). These utilities align long audio recordings with transcriptions using frame-level CTC posterior distributions.

Sources: [speechbrain/alignment/ctc_segmentation.py:1-11]()

---

# Page: Scorers and Rescorers

# Scorers and Rescorers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/_apidoc_templates/module.rst](docs/_apidoc_templates/module.rst)
- [docs/_apidoc_templates/package.rst](docs/_apidoc_templates/package.rst)
- [docs/multigpu.md](docs/multigpu.md)
- [pyproject.toml](pyproject.toml)
- [recipes/VoxCeleb/SpeakerRec/extract_speaker_embeddings.py](recipes/VoxCeleb/SpeakerRec/extract_speaker_embeddings.py)
- [speechbrain/dataio/sampler.py](speechbrain/dataio/sampler.py)
- [speechbrain/dataio/wer.py](speechbrain/dataio/wer.py)
- [speechbrain/decoders/ctc.py](speechbrain/decoders/ctc.py)
- [speechbrain/decoders/scorer.py](speechbrain/decoders/scorer.py)
- [speechbrain/decoders/seq2seq.py](speechbrain/decoders/seq2seq.py)
- [speechbrain/utils/distributed.py](speechbrain/utils/distributed.py)
- [speechbrain/utils/logger.py](speechbrain/utils/logger.py)
- [speechbrain/utils/profiling.py](speechbrain/utils/profiling.py)
- [speechbrain/utils/superpowers.py](speechbrain/utils/superpowers.py)
- [speechbrain/utils/torch_audio_backend.py](speechbrain/utils/torch_audio_backend.py)
- [tests/unittests/test_distributed.py](tests/unittests/test_distributed.py)

</details>



## Purpose and Scope

Scorers and rescorers provide language model integration for beam search decoding. **Scorers** operate during beam search, computing scores for candidate tokens at each timestep to guide the search. **Rescorers** operate after beam search completes, re-ranking the top-K hypotheses to select the best output.

This page documents the scorer and rescorer abstractions, their implementations (RNN, Transformer, CTC, KenLM, Coverage, Length), and the builder classes that combine multiple scorers with weighted fusion. For the beam search algorithms that use these scorers, see [Seq2Seq Decoding Strategies](#6.1) and [CTC and Transducer Decoding](#6.2).

Sources: `[speechbrain/decoders/scorer.py:1-42]()`

## Scorer and Rescorer Architecture

The scorer system follows a hierarchical design with abstract base classes defining interfaces and concrete implementations for different language model types.

### Scorer Architecture Hierarchy

Diagram: Scorer Class Hierarchy and Code Entities
```mermaid
graph TB
    BaseScorerInterface["BaseScorerInterface<br/>score(), permute_mem(), reset_mem()"]
    
    CTCScorer["CTCScorer<br/>CTC prefix scoring"]
    RNNLMScorer["RNNLMScorer<br/>RNN language model"]
    TransformerLMScorer["TransformerLMScorer<br/>Transformer language model"]
    KenLMScorer["KenLMScorer<br/>N-gram language model"]
    CoverageScorer["CoverageScorer<br/>Coverage penalty"]
    LengthScorer["LengthScorer<br/>Length rewarding"]
    
    BaseScorerInterface --> CTCScorer
    BaseScorerInterface --> RNNLMScorer
    BaseScorerInterface --> TransformerLMScorer
    BaseScorerInterface --> KenLMScorer
    BaseScorerInterface --> CoverageScorer
    BaseScorerInterface --> LengthScorer
    
    ScorerBuilder["ScorerBuilder<br/>Combines scorers with weights"]
    
    CTCScorer -.instantiated by.-> ScorerBuilder
    RNNLMScorer -.instantiated by.-> ScorerBuilder
    TransformerLMScorer -.instantiated by.-> ScorerBuilder
    KenLMScorer -.instantiated by.-> ScorerBuilder
    CoverageScorer -.instantiated by.-> ScorerBuilder
    LengthScorer -.instantiated by.-> ScorerBuilder
```

Sources: `[speechbrain/decoders/scorer.py:16-106]()`, `[speechbrain/decoders/scorer.py:1075-1342]()`

### Rescorer Architecture Hierarchy

Diagram: Rescorer Class Hierarchy and Code Entities
```mermaid
graph TB
    BaseRescorerInterface["BaseRescorerInterface<br/>rescore_hyps(), normalize_text(), preprocess_func()"]
    
    RNNLMRescorer["RNNLMRescorer<br/>RNN language model"]
    TransformerLMRescorer["TransformerLMRescorer<br/>Transformer language model"]
    HuggingFaceLMRescorer["HuggingFaceLMRescorer<br/>HuggingFace AutoModel"]
    
    BaseRescorerInterface --> RNNLMRescorer
    BaseRescorerInterface --> TransformerLMRescorer
    BaseRescorerInterface --> HuggingFaceLMRescorer
    
    RescorerBuilder["RescorerBuilder<br/>Combines rescorers with weights"]
    
    RNNLMRescorer -.instantiated by.-> RescorerBuilder
    TransformerLMRescorer -.instantiated by.-> RescorerBuilder
    HuggingFaceLMRescorer -.instantiated by.-> RescorerBuilder
```

Sources: `[speechbrain/decoders/scorer.py:1344-1408]()`, `[speechbrain/decoders/scorer.py:2068-2189]()`

## Scorer vs Rescorer Comparison

| Feature | Scorers | Rescorers |
|---------|---------|-----------|
| **Execution Phase** | During beam search (each timestep) | After beam search completes |
| **Input** | Current token, encoder states, memory | Top-K hypothesis strings |
| **Output** | Log probability scores per token | Log probability scores per hypothesis |
| **Vocabulary Scope** | Full vocabulary or top-k candidates | N/A (scores complete sequences) |
| **Memory Management** | `permute_mem()` for batched search | No memory (stateless per hypothesis) |
| **Computational Cost** | Called at every timestep | Called once after search |
| **Use Case** | Guide search in real-time | Re-rank final candidates |

Sources: `[speechbrain/decoders/scorer.py:16-106]()`, `[speechbrain/decoders/scorer.py:1344-1408]()`

## Scorer Integration in Beam Search

Scorers integrate with beam search by computing additional scores at each timestep to guide the search. The following diagram shows how `ScorerBuilder` orchestrates multiple scorers during beam search.

Diagram: Beam Search Scoring Workflow
```mermaid
graph TB
    TimeStep["BeamSearchTimestep"]
    InpTokens["inp_tokens"]
    Memory["memory"]
    LogProbs["log_probs"]
    Attn["attn"]
    
    TimeStep --> InpTokens
    TimeStep --> Memory
    TimeStep --> LogProbs
    TimeStep --> Attn
    
    ScorerBuilderScore["ScorerBuilder.score()"]
    
    InpTokens --> ScorerBuilderScore
    Memory --> ScorerBuilderScore
    LogProbs --> ScorerBuilderScore
    Attn --> ScorerBuilderScore
    
    RNNLMScore["RNNLMScorer.score()"]
    TransLMScore["TransformerLMScorer.score()"]
    CovScore["CoverageScorer.score()"]
    LenScore["LengthScorer.score()"]
    
    ScorerBuilderScore --> RNNLMScore
    ScorerBuilderScore --> TransLMScore
    ScorerBuilderScore --> CovScore
    ScorerBuilderScore --> LenScore
    
    TopK["topk()"]
    
    RNNLMScore --> TopK
    TransLMScore --> TopK
    CovScore --> TopK
    LenScore --> TopK
    
    CTCScore["CTCScorer.score()"]
    KenLMScore["KenLMScorer.score()"]
    
    TopK --> CTCScore
    TopK --> KenLMScore
    
    UpdatedLogProbs["UpdatedLogProbs"]
    
    CTCScore --> UpdatedLogProbs
    KenLMScore --> UpdatedLogProbs
    
    BeamSelect["BeamSelect"]
    UpdatedLogProbs --> BeamSelect
    
    PermuteScorer["ScorerBuilder.permute_scorer_mem()"]
    BeamSelect --> PermuteScorer
```

Sources: `[speechbrain/decoders/scorer.py:1221-1268]()`, `[speechbrain/decoders/scorer.py:1270-1296]()`

## BaseScorerInterface

`BaseScorerInterface` defines the abstract interface that all scorers must implement. It provides three core methods for integration with beam search.

### Core Methods

- **`score(inp_tokens, memory, candidates, attn)`** `[speechbrain/decoders/scorer.py:44-77]()`: Computes log probability scores for the next token given current state. Supports full scoring (`candidates=None`) and partial scoring (`candidates` provided).
- **`permute_mem(memory, index)`** `[speechbrain/decoders/scorer.py:79-91]()`: Reorders scorer memory to synchronize with beam selection.
- **`reset_mem(x, enc_lens)`** `[speechbrain/decoders/scorer.py:93-105]()`: Initializes scorer memory at the beginning of decoding.

Sources: `[speechbrain/decoders/scorer.py:16-106]()`

## Full Scorers vs Partial Scorers

Scorers are categorized based on when they compute scores during beam search:

| Scorer Type | When Called | Vocabulary Scope | Typical Use |
|-------------|-------------|------------------|-------------|
| **Full Scorer** | Before candidate selection | All vocabulary tokens | RNN LM, Transformer LM, Coverage, Length |
| **Partial Scorer** | After candidate selection | Top-k candidates only | CTC, KenLM (expensive N-gram lookups) |

Diagram: Mixed Scoring Pipeline
```mermaid
graph LR
    ModelLogProbs["ModelLogProbs"]
    FullScorers["FullScorers"]
    ModelLogProbs --> FullScorers
    UpdatedLogProbs["UpdatedLogProbs"]
    FullScorers --> UpdatedLogProbs
    SelectCandidates["SelectCandidates"]
    UpdatedLogProbs --> SelectCandidates
    Candidates["Candidates"]
    SelectCandidates --> Candidates
    PartialScorers["PartialScorers"]
    Candidates --> PartialScorers
    FinalLogProbs["FinalLogProbs"]
    PartialScorers --> FinalLogProbs
```

Sources: `[speechbrain/decoders/scorer.py:16-42]()`, `[speechbrain/decoders/scorer.py:1097-1100]`, `[speechbrain/decoders/scorer.py:1256-1260]()`

## CTCScorer

`CTCScorer` provides CTC label-synchronous scoring during beam search, implementing the algorithm from ["CTC-based Continuous Speech Recognition" (2017)](https://www.merl.com/publications/docs/TR2017-190.pdf). It wraps `CTCPrefixScore` to compute probabilities.

Sources: `[speechbrain/decoders/scorer.py:108-256]()`

## RNNLMScorer

`RNNLMScorer` integrates RNN-based language models during beam search, providing next-token probabilities conditioned on the previous hypothesis.

Sources: `[speechbrain/decoders/scorer.py:258-411]()`

## TransformerLMScorer

`TransformerLMScorer` integrates Transformer-based language models during beam search. Unlike RNN scorers, Transformer scorers accumulate the full token history in memory for self-attention.

Sources: `[speechbrain/decoders/scorer.py:413-577]()`

## KenLMScorer

`KenLMScorer` integrates N-gram language models using the KenLM toolkit as a partial scorer operating on top-k candidates only.

Sources: `[speechbrain/decoders/scorer.py:579-786]()`

## CoverageScorer

`CoverageScorer` applies a penalty to prevent beam search from repeatedly attending to the same encoder frames, addressing the "looping" problem.

Sources: `[speechbrain/decoders/scorer.py:788-954]()`

## LengthScorer

`LengthScorer` provides a uniform length reward to counteract the bias of beam search toward shorter hypotheses.

Sources: `[speechbrain/decoders/scorer.py:956-1073]()`

## ScorerBuilder

`ScorerBuilder` combines multiple scorers with weighted fusion, managing both full scorers and partial scorers.

Sources: `[speechbrain/decoders/scorer.py:1075-1342]()`

## Rescorer System

Rescorers operate **after** beam search completes, re-ranking the top-K hypotheses to select the best output.

Diagram: Rescorer Execution Flow
```mermaid
graph TB
    BeamSearch["BeamSearch"] --> TopKHyps["TopKHyps"]
    BeamSearch --> TopKScores["TopKScores"]
    TopKHyps --> RescorerBuilder["RescorerBuilder"]
    TopKScores --> RescorerBuilder
    RescorerBuilder --> RNNLMRescore["RNNLMRescorer"]
    RescorerBuilder --> TransLMRescore["TransformerLMRescorer"]
    RescorerBuilder --> HFLMRescore["HuggingFaceLMRescorer"]
    RNNLMRescore --> WeightedSum["WeightedSum"]
    TransLMRescore --> WeightedSum
    HFLMRescore --> WeightedSum
    WeightedSum --> SortHyps["SortHyps"]
```

Sources: `[speechbrain/decoders/scorer.py:2113-2162]()`

## BaseRescorerInterface

`BaseRescorerInterface` defines the abstract interface for all rescorers (`rescore_hyps()`, `normalize_text()`, `preprocess_func()`, `to_device()`).

Sources: `[speechbrain/decoders/scorer.py:1344-1408]()`

## RNNLMRescorer

`RNNLMRescorer` re-ranks hypotheses using RNN-based language models.

Sources: `[speechbrain/decoders/scorer.py:1410-1640]()`

## TransformerLMRescorer

`TransformerLMRescorer` re-ranks hypotheses using Transformer-based language models.

Sources: `[speechbrain/decoders/scorer.py:1642-1883]()`

## HuggingFaceLMRescorer

`HuggingFaceLMRescorer` uses HuggingFace's `AutoModelForCausalLM` for rescoring.

Sources: `[speechbrain/decoders/scorer.py:1885-2066]()`

## RescorerBuilder

`RescorerBuilder` combines multiple rescorers with weighted fusion.

Sources: `[speechbrain/decoders/scorer.py:2068-2189]()`

## Summary

The scorer and rescorer systems offer flexible plugin components for integrating language models and penalties into beam search and post-processing stages.

Sources: `[speechbrain/decoders/scorer.py:1-2189]()`

---

# Page: Pretrained Inference Interfaces

# Pretrained Inference Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/SEP-28k/stuttering-detection/README.md](recipes/SEP-28k/stuttering-detection/README.md)
- [recipes/SEP-28k/stuttering-detection/extra_requirements.txt](recipes/SEP-28k/stuttering-detection/extra_requirements.txt)
- [recipes/SEP-28k/stuttering-detection/hparams/train.yaml](recipes/SEP-28k/stuttering-detection/hparams/train.yaml)
- [recipes/SEP-28k/stuttering-detection/sep28k_prepare.py](recipes/SEP-28k/stuttering-detection/sep28k_prepare.py)
- [recipes/SEP-28k/stuttering-detection/train.py](recipes/SEP-28k/stuttering-detection/train.py)
- [recipes/SLURP/extra_requirements.txt](recipes/SLURP/extra_requirements.txt)
- [recipes/VoxLingua107/lang_id/README.md](recipes/VoxLingua107/lang_id/README.md)
- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/inference/VAD.py](speechbrain/inference/VAD.py)
- [speechbrain/inference/diarization.py](speechbrain/inference/diarization.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [tests/recipes/SEP-28k.csv](tests/recipes/SEP-28k.csv)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)

</details>



The `speechbrain/inference` module provides high-level, ready-to-use Python interfaces for running inference with pretrained SpeechBrain models. These interfaces abstract away the complexities of data preprocessing, feature extraction, neural network execution, and decoding strategies, allowing users to perform end-to-end tasks (such as ASR, VAD, Speaker Recognition, Speech Separation, and Classification) with minimal code.

---

### 6.4.1 `Pretrained` Base Class and Model Loading

The core foundation of all inference interfaces is the `Pretrained` base class and its associated helper functions in `speechbrain/inference/interfaces.py`. When an inference class is initialized using `.from_hparams()`, it fetches the required files (such as `hyperparams.yaml` and model checkpoints) from local storage, URLs, or the Hugging Face Hub using the `speechbrain/utils/fetching.py` utility.

The `pretrained_from_hparams` function reads the HyperPyYAML configuration file, resolves dependencies, initializes the neural modules, and sets up a `Pretrainer` to load model weights [speechbrain/inference/interfaces.py:123-180](). For loading custom user-defined architectures from external repositories, the `foreign_class` helper dynamically imports Python modules before instantiation [speechbrain/inference/interfaces.py:44-121]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests model via HuggingFace ID"] --> B["Fetch hparams and checkpoints"]
        B --> C["Instantiate custom or base interface class"]
    end

    subgraph "Code Entity Space"
        D["speechbrain/inference/interfaces.py:pretrained_from_hparams"] --> E["speechbrain/utils/fetching.py:fetch"]
        E --> F["hyperpyyaml:load_hyperpyyaml"]
        F --> G["speechbrain/inference/interfaces.py:Pretrained"]
    end

    A --> D
    B --> E
    C --> G
```

**Sources:**
- `speechbrain/inference/interfaces.py` [speechbrain/inference/interfaces.py:1-180]()
- `speechbrain/utils/fetching.py` [speechbrain/utils/fetching.py:1-41]()

---

### 6.4.2 Automatic Speech Recognition (ASR) Interfaces

SpeechBrain provides sequence-to-sequence, CTC, and transducer ASR inference interfaces (such as `EncoderDecoderASR`). These interfaces handle audio resampling, feature extraction, encoder forward passes, and complex decoding loops (including beam search and greedy decoding).

Data flows from raw audio input through an `AudioNormalizer` and feature extractor (e.g., Fbank), passes through the neural encoder and decoder/searcher, and ultimately yields text tokens.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Raw Audio File"] --> I["Feature Extraction & Normalization"]
        I --> J["Neural Encoder & Decoder ASR"]
        J --> K["Beam Search / Greedy Decoding"]
        K --> L["Decoded Transcript Text"]
    end

    subgraph "Code Entity Space"
        M["speechbrain/dataio/preprocess.py:AudioNormalizer"] --> N["speechbrain/lobes/features.py"]
        N --> O["speechbrain/inference/ASR.py:EncoderDecoderASR"]
        O --> P["speechbrain/decoders"]
    end

    H --> M
    I --> N
    J --> O
    K --> P
```

**Sources:**
- `speechbrain/inference/interfaces.py` [speechbrain/inference/interfaces.py:29-41]()

---

### 6.4.3 Voice Activity Detection (VAD) Interface

The `VAD` class located in `speechbrain/inference/VAD.py` provides ready-to-use voice activity detection capabilities using pretrained models like CRDNN trained on LibriParty [speechbrain/inference/VAD.py:25-50](). 

To handle arbitrarily long audio files efficiently and parallelize computation, `VAD` implements a double-windowing chunking mechanism via `get_speech_prob_file()`:
1. Sequentially reads non-overlapping large chunks (e.g., 30 seconds) [speechbrain/inference/VAD.py:61-96]().
2. Splits large chunks into smaller overlapping or non-overlapping sub-chunks (e.g., 10 seconds) [speechbrain/inference/VAD.py:80-89]().
3. Computes frame-level speech probabilities in parallel across small chunks using `torch.nn.functional.unfold` and model forward passes [speechbrain/inference/VAD.py:141-152]().
4. Folds probabilities back together using `torch.nn.functional.fold` to reconstruct continuous timeline predictions [speechbrain/inference/VAD.py:170-178]().

**Sources:**
- `speechbrain/inference/VAD.py` [speechbrain/inference/VAD.py:1-185]()

---

### 6.4.4 Speaker Recognition, Verification, and Classification Interfaces

Interfaces such as `EncoderClassifier` (used across speaker identification, language identification like VoxLingua107, and emotion recognition) process audio inputs to generate fixed-size utterance embeddings or classification logits.

| Interface Class | Primary Module | Typical Output | Example Task |
| :--- | :--- | :--- | :--- |
| `EncoderClassifier` | ECAPA-TDNN / ResNet | Logits / Embeddings | Language ID, Speaker Verification, Emotion Recognition |
| `EncoderDecoderASR` | Transformer / CRDNN | Text strings | Speech-to-Text Transcription |
| `VAD` | CRDNN | Time boundaries / Probs | Voice Activity Detection |

**Sources:**
- `recipes/VoxLingua107/lang_id/README.md` [recipes/VoxLingua107/lang_id/README.md:103-143]()

---

### 6.4.5 Speech Separation, Enhancement, and Diarization Interfaces

SpeechBrain includes specialized inference interfaces for multi-talker separation (e.g., SepFormer, ConvTasNet), speech enhancement/dereverberation (e.g., MetricGAN+, SpectralMaskEnhancement), and speaker diarization pipelines. These interfaces take mixed or noisy audio waveforms and return separated source channels or cleaned single-channel speech tensors.

**Sources:**
- `speechbrain/inference/interfaces.py` [speechbrain/inference/interfaces.py:1-41]()

---

### 6.4.6 TTS, Vocoders, and Interpretability Interfaces

Text-to-Speech (TTS) and neural vocoder interfaces (such as HiFi-GAN) convert text tokens or spectrograms into raw audio waveforms. Additionally, interpretability interfaces provide hooks into model decisions (e.g., via attribution methods or latent space probing).

**Sources:**
- `speechbrain/inference/interfaces.py` [speechbrain/inference/interfaces.py:1-41]()

---

# Page: Tokenization and Language Modeling

# Tokenization and Language Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml](recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml)
- [speechbrain/dataio/dataio.py](speechbrain/dataio/dataio.py)
- [speechbrain/dataio/dataset.py](speechbrain/dataio/dataset.py)
- [speechbrain/dataio/legacy.py](speechbrain/dataio/legacy.py)
- [speechbrain/lm/arpa.py](speechbrain/lm/arpa.py)
- [speechbrain/lm/counting.py](speechbrain/lm/counting.py)
- [speechbrain/lm/ngram.py](speechbrain/lm/ngram.py)
- [speechbrain/lobes/models/fairseq_wav2vec.py](speechbrain/lobes/models/fairseq_wav2vec.py)
- [speechbrain/tokenizers/SentencePiece.py](speechbrain/tokenizers/SentencePiece.py)
- [speechbrain/utils/bleu.py](speechbrain/utils/bleu.py)
- [speechbrain/utils/edit_distance.py](speechbrain/utils/edit_distance.py)
- [speechbrain/utils/metric_stats.py](speechbrain/utils/metric_stats.py)
- [speechbrain/utils/train_logger.py](speechbrain/utils/train_logger.py)
- [tests/unittests/test_arpa.py](tests/unittests/test_arpa.py)
- [tests/unittests/test_counting.py](tests/unittests/test_counting.py)
- [tests/unittests/test_g2p.py](tests/unittests/test_g2p.py)
- [tests/unittests/test_metrics.py](tests/unittests/test_metrics.py)
- [tests/unittests/test_ngram_lm.py](tests/unittests/test_ngram_lm.py)
- [tests/unittests/test_tokenizer.py](tests/unittests/test_tokenizer.py)
- [tools/compute_wer.py](tools/compute_wer.py)

</details>



## Purpose and Scope

This section provides an overview of text processing infrastructure within SpeechBrain, bridging raw text transcripts and neural network sequence generation. Text processing is divided into two major components: subword tokenization, which maps text strings to discrete token IDs, and language modeling, which captures textual priors for beam search rescoring, decoding, and sequence generation. 

- For detailed documentation on tokenization algorithms, training, and streaming utilities, see [SentencePiece Tokenization](#7.1).
- For detailed documentation on N-gram parsing, counting, backoff, and neural language models, see [Language Models and N-grams](#7.2).

---

## 7.1. SentencePiece Tokenization

SpeechBrain integrates Google's SentencePiece library through the `SentencePiece` class to provide unsupervised subword tokenization, supporting Byte-Pair Encoding (BPE), Unigram language models, and character-level tokenization [speechbrain/tokenizers/SentencePiece.py:24-29](). The tokenizer processes text transcriptions from CSV or JSON annotations, builds token vocabularies, and performs bidirectional mapping between text strings and batched integer tensors [speechbrain/tokenizers/SentencePiece.py:38-49]().

Additionally, specialized streaming utilities such as `spm_decode_preserve_leading_space()` handle incremental decoding for real-time speech recognition by preserving token-boundary whitespace across chunks [speechbrain/tokenizers/SentencePiece.py:516-573]().

Diagram: Natural Language Space to Code Entity Space for Tokenization

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawText[""Raw Text / Annotations CSV or JSON""]
        Words[""Word Sequences""]
        Tokens[""Subword Tokens / IDs""]
    end

    subgraph "CodeEntitySpace"
        SPClass[""SentencePiece(model_dir, vocab_size)""]
        Trainer[""SentencePieceTrainer.train()""]
        Encoder[""sp.encode_as_ids()""]
        Decoder[""sp.decode_ids()""]
        StreamDec[""spm_decode_preserve_leading_space()""]
    end

    RawText -->|Training| Trainer
    Trainer --> SPClass
    Words -->|Encoding| Encoder
    Encoder --> Tokens
    Tokens -->|Decoding| Decoder
    Decoder --> Words
    Tokens -->|Streaming| StreamDec
    StreamDec --> Words
```

**Sources:** [speechbrain/tokenizers/SentencePiece.py:24-177]()

For details, see [SentencePiece Tokenization](#7.1).

---

## 7.2. Language Models and N-grams

Language models in SpeechBrain provide probabilistic scoring over text tokens, which are crucial for integrating external text knowledge during beam search decoding and rescoring [speechbrain/lm/arpa.py:73-119](). The framework supports classical N-gram models via ARPA file parsing (`read_arpa()`), N-gram counting and padding utilities (`pad_ends()`, `ngrams()`), as well as neural network language models such as recurrent (RNNLM) and transformer-based (TransformerLM) architectures [speechbrain/lm/arpa.py:73-119](), [speechbrain/lm/counting.py:17-114]().

Diagram: Natural Language Space to Code Entity Space for Language Models

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Corpus[""Text Corpus / Sentences""]
        Ngrams[""N-gram Sequences & Counts""]
        ARPAFile[""ARPA Format LM File""]
        LogProbs[""Token Log Probabilities""]
    end

    subgraph "CodeEntitySpace"
        PadFunc[""pad_ends(sequence)""]
        NgramFunc[""ngrams(sequence, n)""]
        ReadArpa[""read_arpa(fstream)""]
        BackoffLM[""BackoffNgramLM(ngrams, backoffs)""]
        NeuralLM[""RNNLM / TransformerLM""]
    end

    Corpus --> PadFunc
    PadFunc --> NgramFunc
    NgramFunc --> ARPAFile
    ARPAFile --> ReadArpa
    ReadArpa --> BackoffLM
    BackoffLM --> LogProbs
    Corpus --> NeuralLM
    NeuralLM --> LogProbs
```

**Sources:** [speechbrain/lm/arpa.py:73-119](), [speechbrain/lm/counting.py:17-114]()

For details, see [Language Models and N-grams](#7.2).

---

# Page: SentencePiece Tokenization

# SentencePiece Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/LibriSpeech/ASR/seq2seq/hparams/train_BPE_1000.yaml](recipes/LibriSpeech/ASR/seq2seq/hparams/train_BPE_1000.yaml)
- [recipes/LibriSpeech/ASR/seq2seq/hparams/train_BPE_5000.yaml](recipes/LibriSpeech/ASR/seq2seq/hparams/train_BPE_5000.yaml)
- [recipes/LibriSpeech/ASR/seq2seq/train.py](recipes/LibriSpeech/ASR/seq2seq/train.py)
- [recipes/LibriSpeech/Tokenizer/librispeech_prepare.py](recipes/LibriSpeech/Tokenizer/librispeech_prepare.py)
- [recipes/LibriSpeech/Tokenizer/train.py](recipes/LibriSpeech/Tokenizer/train.py)
- [recipes/SLURP/Tokenizer/train.py](recipes/SLURP/Tokenizer/train.py)
- [recipes/fluent-speech-commands/Tokenizer/hparams/tokenizer_bpe51.yaml](recipes/fluent-speech-commands/Tokenizer/hparams/tokenizer_bpe51.yaml)
- [recipes/fluent-speech-commands/Tokenizer/train.py](recipes/fluent-speech-commands/Tokenizer/train.py)
- [recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml](recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml)
- [speechbrain/dataio/dataio.py](speechbrain/dataio/dataio.py)
- [speechbrain/dataio/dataset.py](speechbrain/dataio/dataset.py)
- [speechbrain/dataio/legacy.py](speechbrain/dataio/legacy.py)
- [speechbrain/lobes/models/fairseq_wav2vec.py](speechbrain/lobes/models/fairseq_wav2vec.py)
- [speechbrain/tokenizers/SentencePiece.py](speechbrain/tokenizers/SentencePiece.py)
- [speechbrain/utils/bleu.py](speechbrain/utils/bleu.py)
- [speechbrain/utils/edit_distance.py](speechbrain/utils/edit_distance.py)
- [speechbrain/utils/metric_stats.py](speechbrain/utils/metric_stats.py)
- [speechbrain/utils/train_logger.py](speechbrain/utils/train_logger.py)
- [tests/unittests/test_g2p.py](tests/unittests/test_g2p.py)
- [tests/unittests/test_metrics.py](tests/unittests/test_metrics.py)
- [tests/unittests/test_tokenizer.py](tests/unittests/test_tokenizer.py)
- [tools/compute_wer.py](tools/compute_wer.py)

</details>



## Purpose and Scope

This page documents SpeechBrain's tokenization system, which converts sequences of words or characters into subword token representations for use in neural network training and inference. The primary implementation is the `SentencePiece` class, which wraps Google's SentencePiece library to provide BPE (Byte-Pair Encoding), Unigram, and character-level tokenization.

Tokenization serves as a bridge between raw text transcriptions and the fixed-vocabulary inputs required by sequence-to-sequence models. For information about using tokenizers in decoding pipelines, see [Seq2Seq Decoding Strategies](#6.1). For broader data processing context, see [Dynamic Data Loading and Sampling](#3.1).

---

## SentencePiece Integration

SpeechBrain integrates Google's SentencePiece library through the `SentencePiece` wrapper class, which provides a unified interface for training, encoding, and decoding with multiple tokenization algorithms.

### Core Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        CSV["CSV Annotation Files<br/>ID,wrd,char,..."]
        JSON["JSON Annotation Files<br/>{id: {wrd: text}}]
    end
    
    subgraph "Code Entity Space"
        Init["SentencePiece.__init__()"]
        Train["SentencePiece._train_BPE()"]
        CSV2Text["SentencePiece._csv2text()"]
        JSON2Text["SentencePiece._json2text()"]
        Load["SentencePiece.load()"]
        SPTrainer["spm.SentencePieceTrainer"]
        SPProcessor["spm.SentencePieceProcessor"]
    end
    
    subgraph "Model Artifacts"
        TextFile["text_file.txt<br/>Training corpus"]
        ModelFile["vocab_size_model_type.model<br/>Trained tokenizer"]
        VocabFile["vocab_size_model_type.vocab<br/>Token vocabulary"]
    end
    
    subgraph "Usage Interface"
        Call["SentencePiece.__call__()"]
        Encode["Encode:<br/>words → token IDs"]
        Decode["Decode:<br/>token IDs → words"]
        DecodeList["decode_from_list:<br/>list → words"]
    end
    
    CSV --> CSV2Text
    JSON --> JSON2Text
    CSV2Text --> TextFile
    JSON2Text --> TextFile
    
    Init --> Train
    Train --> CSV2Text
    Train --> JSON2Text
    Train --> SPTrainer
    TextFile --> SPTrainer
    SPTrainer --> ModelFile
    SPTrainer --> VocabFile
    
    Init --> Load
    ModelFile --> Load
    Load --> SPProcessor
    
    Call --> Encode
    Call --> Decode
    Call --> DecodeList
    Encode --> SPProcessor
    Decode --> SPProcessor
    DecodeList --> SPProcessor
    
    SPProcessor --> Encode
    SPProcessor --> Decode
```

Sources: [speechbrain/tokenizers/SentencePiece.py:24-196]()

### Tokenizer Types

The `SentencePiece` class supports three tokenization algorithms configured via the `model_type` parameter:

| Model Type | Description | Vocab Size Required | Use Case |
|------------|-------------|---------------------|----------|
| `bpe` | Byte-Pair Encoding | Yes | General-purpose subword tokenization, balances vocabulary size and granularity |
| `unigram` | Unigram language model | Yes | Probabilistic subword segmentation, often produces better results than BPE |
| `char` | Character-level | No | Fine-grained tokenization, vocab size determined automatically from input |

Sources: [speechbrain/tokenizers/SentencePiece.py:130-147]()

### Key Configuration Parameters

The `SentencePiece` class exposes critical parameters that control tokenization behavior:

```mermaid
graph LR
    subgraph "Core Parameters"
        VocabSize["vocab_size<br/>Token count for BPE/Unigram"]
        ModelType["model_type<br/>bpe/unigram/char"]
        CharCov["character_coverage<br/>0.9995 (CJK) or 1.0 (Latin)"]
    end
    
    subgraph "Special Tokens"
        BosID["bos_id<br/>Beginning-of-sequence"]
        EosID["eos_id<br/>End-of-sequence"]
        PadID["pad_id<br/>Padding token"]
        UnkID["unk_id<br/>Unknown token"]
    end
    
    subgraph "Training Control"
        MaxLen["max_sentencepiece_length<br/>Max token chars (default 10)"]
        Split["split_by_whitespace<br/>True for Latin, False for CJK"]
        NumSeq["num_sequences<br/>Limit training data size"]
    end
    
    subgraph "Input Format"
        CharFmt["char_format_input<br/>Handle char sequences"]
        AddDummy["add_dummy_prefix<br/>Prepend whitespace"]
    end
    
    VocabSize --> SentencePiece
    ModelType --> SentencePiece
    CharCov --> SentencePiece
    BosID --> SentencePiece
    EosID --> SentencePiece
    PadID --> SentencePiece
    UnkID --> SentencePiece
    MaxLen --> SentencePiece
    Split --> SentencePiece
    NumSeq --> SentencePiece
    CharFmt --> SentencePiece
    AddDummy --> SentencePiece
    
    SentencePiece["SentencePiece.__init__()"]
```

Sources: [speechbrain/tokenizers/SentencePiece.py:124-145]()

---

## Training Tokenizers

The training process converts annotation files into tokenizer models through a multi-stage pipeline that extracts text, trains the model, and validates coverage.

### Training Pipeline

```mermaid
graph TB
    Start["SentencePiece.__init__()"]
    CheckModel{"Model file<br/>exists?"}
    
    subgraph "Text Extraction (run_on_main)"
        CheckFormat{"annotation_format"}
        CSV2Text["SentencePiece._csv2text()<br/>Read CSV, extract column"]
        JSON2Text["SentencePiece._json2text()<br/>Read JSON, extract field"]
        CharMerge["speechbrain.dataio.dataio.merge_char()<br/>Convert char sequences"]
        WriteText["Write text_file.txt"]
    end
    
    subgraph "Model Training (run_on_main)"
        BuildQuery["Build spm.train() query string"]
        SetParams["Set parameters:<br/>vocab_size, model_type,<br/>special tokens, coverage"]
        SPTrain["spm.SentencePieceTrainer.train()"]
        SaveModel["Save .model and .vocab files"]
    end
    
    subgraph "Model Loading"
        LoadSP["sp.load(model_file)"]
        ValidateVocab{"Vocab size<br/>matches?"}
        WarnVocab["Log warning if mismatch"]
    end
    
    subgraph "Coverage Checking (optional, run_on_main)"
        CheckList{"annotation_list_to_check<br/>provided?"}
        CoverageCheck["SentencePiece._check_coverage_from_bpe()<br/>Encode/decode validation"]
        CompareWER["Compute WER on roundtrip"]
        LogAccuracy["Log recovery accuracy"]
    end
    
    Start --> CheckModel
    CheckModel -->|No| CheckFormat
    CheckModel -->|Yes| LoadSP
    
    CheckFormat -->|csv| CSV2Text
    CheckFormat -->|json| JSON2Text
    CSV2Text --> CharMerge
    JSON2Text --> CharMerge
    CharMerge --> WriteText
    
    WriteText --> BuildQuery
    BuildQuery --> SetParams
    SetParams --> SPTrain
    SPTrain --> SaveModel
    
    SaveModel --> LoadSP
    LoadSP --> ValidateVocab
    ValidateVocab --> WarnVocab
    
    WarnVocab --> CheckList
    CheckList -->|Yes| CoverageCheck
    CheckList -->|No| End["Ready for use"]
    CoverageCheck --> CompareWER
    CompareWER --> LogAccuracy
    LogAccuracy --> End
```

Sources: [speechbrain/tokenizers/SentencePiece.py:185-213](), [speechbrain/tokenizers/SentencePiece.py:294-342]()

### Text Extraction from Annotations

The tokenizer training process begins by converting structured annotation files (CSV or JSON) into plain text files that SentencePiece can process.

**CSV Extraction Process:**
1. Open CSV file with UTF-8 encoding
2. Parse headers to locate the specified `annotation_read` column
3. Iterate through rows (up to `num_sequences` if specified)
4. If `char_format_input=True`, merge character sequences using `merge_char()`
5. Write each sentence to `text_file.txt`

**JSON Extraction Process:**
1. Load entire JSON into memory
2. Extract the `annotation_read` field from each entry
3. Apply same character merging and writing logic as CSV

Sources: [speechbrain/tokenizers/SentencePiece.py:214-253](), [speechbrain/tokenizers/SentencePiece.py:254-292]()

### SentencePiece Training Configuration

The actual model training is performed by constructing a query string for `spm.SentencePieceTrainer.train()`:

```python
# Example query string built in _train_BPE()
query = (
    "--input=text_file.txt "
    "--model_prefix=model_dir/1000_bpe "
    "--model_type=bpe "
    "--bos_id=-1 --eos_id=-1 --pad_id=-1 --unk_id=0 "
    "--max_sentencepiece_length=10 "
    "--character_coverage=1.0 "
    "--add_dummy_prefix=True "
    "--vocab_size=1000 "  # Only for bpe/unigram, not char
    "--user_defined_symbols=<noise>,<music> "  # Optional
    "--split_by_whitespace=true"  # Can be disabled for CJK
)
```

Sources: [speechbrain/tokenizers/SentencePiece.py:312-342]()

### Coverage Validation

After training, the `_check_coverage_from_bpe()` method optionally validates tokenizer quality by performing encode-decode round trips and computing Word Error Rate (WER):

1. For each validation annotation file, encode sentences to token IDs
2. Decode token IDs back to text
3. Compute WER between original and recovered text using `edit_distance.wer_details_for_batch()`
4. Collect words that failed to recover correctly
5. Log accuracy as `1 - (wrong_words / vocab_size)`

This validation helps identify if the vocabulary size is insufficient for the dataset.

Sources: [speechbrain/tokenizers/SentencePiece.py:344-422]()

---

## Encoding and Decoding

The `SentencePiece` class provides bidirectional conversion between word sequences and token representations through its `__call__()` method, which operates on batched tensors.

### Encoding: Words to Tokens

The encoding process converts batches of word/character sequences into tokenized representations suitable for model input.

```mermaid
graph TB
    subgraph "Input (task='encode')"
        BatchTensor["batch: IntTensor<br/>[batch_size, max_length]"]
        BatchLens["batch_lens: FloatTensor<br/>[batch_size]<br/>Relative lengths"]
        IndToLab["ind2lab: dict<br/>{int: str}<br/>Index to label mapping"]
    end
    
    subgraph "Encoding Process"
        ComputeAbsLen["Compute absolute lengths:<br/>abs_len = batch_lens * max_length"]
        IterBatch["For each sequence in batch:"]
        ExtractTokens["Extract tokens up to length:<br/>tokens = [ind2lab[i] for i in seq[:len]]"]
        CheckCharFormat{"char_format_input?"}
        MergeChars["speechbrain.dataio.dataio.merge_char([tokens])<br/>Join chars to words"]
        JoinTokens["Join tokens with spaces"]
        SPEncode["sp.encode_as_ids(sent)<br/>Get BPE token IDs"]
        TrackMaxLen["Track max BPE length"]
    end
    
    subgraph "Output Tensor Construction"
        CreateTensor["Create zero tensor:<br/>[batch_size, max_bpe_len]"]
        FillTensor["Fill with BPE IDs"]
        ComputeRelLen["Compute relative lengths:<br/>rel_len = bpe_len / max_bpe_len"]
    end
    
    subgraph "Output (returns)"
        BPETensor["bpe_tensor: IntTensor<br/>[batch_size, max_bpe_len]"]
        BPELens["bpe_lens: FloatTensor<br/>[batch_size]"]
    end
    
    BatchTensor --> ComputeAbsLen
    BatchLens --> ComputeAbsLen
    IndToLab --> ExtractTokens
    
    ComputeAbsLen --> IterBatch
    IterBatch --> ExtractTokens
    ExtractTokens --> CheckCharFormat
    CheckCharFormat -->|Yes| MergeChars
    CheckCharFormat -->|No| JoinTokens
    MergeChars --> JoinTokens
    JoinTokens --> SPEncode
    SPEncode --> TrackMaxLen
    
    TrackMaxLen --> CreateTensor
    CreateTensor --> FillTensor
    FillTensor --> ComputeRelLen
    
    ComputeRelLen --> BPETensor
    ComputeRelLen --> BPELens
```

Sources: [speechbrain/tokenizers/SentencePiece.py:450-478]()

### Decoding: Tokens to Words

Decoding converts token ID sequences back to word sequences. The class supports two decoding modes:

**Decoding from Tensors (`task='decode'`):**
- Input: Padded batch tensor + relative lengths
- Process: Compute absolute lengths, decode each sequence up to its true length
- Output: List of word lists

**Decoding from Lists (`task='decode_from_list'`):**
- Input: List of variable-length token sequences (no padding)
- Process: Decode each sequence directly
- Output: List of word lists

```mermaid
graph LR
    subgraph "Decode from Tensor"
        TensorInput["batch: [B, T]<br/>batch_lens: [B]"]
        ComputeLens["abs_lens = batch_lens * T"]
        TruncateSeq["seq = batch[i][:abs_lens[i]]"]
        DecodeIDs["SentencePiece.sp.decode_ids()"]
        SplitWords["text.split(' ')"]
    end
    
    subgraph "Decode from List"
        ListInput["hyps: List[List[int]]<br/>Variable length sequences"]
        DirectDecode["SentencePiece.sp.decode_ids()"]
        DirectSplit["text.split(' ')"]
    end
    
    TensorInput --> ComputeLens
    ComputeLens --> TruncateSeq
    TruncateSeq --> DecodeIDs
    DecodeIDs --> SplitWords
    
    ListInput --> DirectDecode
    DirectDecode --> DirectSplit
    
    SplitWords --> Output["List[List[str]]"]
    DirectSplit --> Output
```

Sources: [speechbrain/tokenizers/SentencePiece.py:479-492]()

### Usage Example

```python
# Initialize tokenizer (trains if model doesn't exist)
tokenizer = SentencePiece(
    model_dir="tokenizer/",
    vocab_size=1000,
    annotation_train="data/train.csv",
    annotation_read="wrd",
    model_type="bpe"
)

# Encoding: word indices -> BPE tokens
batch = torch.Tensor([[1, 2, 2, 1], [1, 2, 1, 0]])  # Word IDs
batch_lens = torch.Tensor([1.0, 0.75])  # Relative lengths
ind2lab = {1: "HELLO", 2: "MORNING"}

bpe_ids, bpe_lens = tokenizer(
    batch, batch_lens, ind2lab, task="encode"
)
# bpe_ids: [batch_size, max_bpe_len] BPE token IDs
# bpe_lens: [batch_size] relative BPE lengths

# Decoding: BPE tokens -> words
words = tokenizer(bpe_ids, bpe_lens, task="decode")
# words: [["HELLO", "MORNING", "MORNING", "HELLO"], ["HELLO", "MORNING", "HELLO"]]

# Decoding from list (no padding)
hyps = [[5, 12, 8], [5, 12]]  # Variable-length BPE sequences
words = tokenizer(hyps, task="decode_from_list")
```

Sources: [tests/unittests/test_tokenizer.py:6-42]()

---

## Streaming Decoding

For real-time applications like online ASR, SpeechBrain provides specialized streaming decoding that preserves whitespace across incremental decode calls.

### Streaming Whitespace Problem

Standard SentencePiece decoding assumes full sentence input and strips leading whitespace. When decoding incrementally (e.g., `["▁how", "▁are"]` then `["▁you"]` separately), the second decode incorrectly produces `"you"` instead of `" you"`, resulting in concatenation errors like `"how areyou"`.

### Streaming Solution

The `spm_decode_preserve_leading_space()` function maintains a `SentencePieceDecoderStreamingContext` across decode calls to track emitted symbols and preserve mid-sentence spaces:

```mermaid
graph TB
    subgraph "Streaming Context"
        Context["SentencePieceDecoderStreamingContext<br/>emitted_symbol_count: int"]
    end
    
    subgraph "Decode Function"
        Input["hyps: List[int]<br/>Token IDs to decode"]
        DecodeProto["tokenizer.decode(hyps,<br/>out_type='immutable_proto')"]
        GetText["text = proto.text"]
        
        CheckCount{"emitted_symbol_count > 0?"}
        CheckSpace{"First piece<br/>starts with ▁?"}
        AddSpace["Prepend space to text"]
        
        UpdateCount["emitted_symbol_count +=<br/>len(proto.pieces)"]
    end
    
    subgraph "Output"
        ReturnText["Return text with<br/>preserved spaces"]
    end
    
    Input --> DecodeProto
    Context --> CheckCount
    DecodeProto --> GetText
    GetText --> CheckCount
    
    CheckCount -->|Yes| CheckSpace
    CheckCount -->|No| UpdateCount
    
    CheckSpace -->|Yes| AddSpace
    CheckSpace -->|No| UpdateCount
    AddSpace --> UpdateCount
    
    UpdateCount --> Context
    UpdateCount --> ReturnText
```

Sources: [speechbrain/tokenizers/SentencePiece.py:516-573]()

**Key Implementation Details:**

1. **Immutable Proto Output:** Uses `out_type="immutable_proto"` to access individual token pieces
2. **Unicode Space Marker:** Checks for `\u2581` (▁) which SentencePiece uses to mark spaces
3. **Context Reuse:** Same context object must be passed across all calls in a streaming session
4. **Symbol Counting:** Tracks total emitted symbols to determine if we're mid-sentence

Sources: [speechbrain/tokenizers/SentencePiece.py:516-573]()

### Streaming Context Dataclass

```python
@dataclass
class SentencePieceDecoderStreamingContext:
    """Mutable streaming context for a single SentencePiece streaming session."""
    
    emitted_symbol_count: int = 0
    """The number of symbols that have been emitted for this transcription."""
```

This dataclass maintains state across decode calls. Create one context per utterance being decoded:

```python
# Streaming decode example
tokenizer_model = spm.SentencePieceProcessor()
tokenizer_model.load("model.model")

# Create context for this utterance
context = SentencePieceDecoderStreamingContext()

# First chunk
text1 = spm_decode_preserve_leading_space(
    tokenizer_model, [token_ids_chunk1], context
)
# "how are"

# Second chunk (uses same context)
text2 = spm_decode_preserve_leading_space(
    tokenizer_model, [token_ids_chunk2], context
)
# " you"  <- space preserved!

# Final transcription: "how are you"
```

Sources: [speechbrain/tokenizers/SentencePiece.py:516-522]()

---

## Integration with Training Pipeline

Tokenizers integrate into SpeechBrain's training pipeline at multiple points, from data preparation through model output processing.

### Pipeline Integration Points

```mermaid
graph TB
    subgraph "Data Preparation"
        RawText["Raw text annotations<br/>CSV/JSON files"]
        PrepScript["Data preparation scripts<br/>dataset_prepare.py"]
        Annotations["Processed annotations<br/>train.csv, valid.csv"]
    end
    
    subgraph "Tokenizer Training (Initialization)"
        YAMLConfig["YAML Configuration<br/>!new:speechbrain.tokenizers.SentencePiece"]
        TokenizerInit["SentencePiece.__init__()<br/>Train or load model"]
        ModelFiles["Tokenizer artifacts<br/>1000_bpe.model"]
    end
    
    subgraph "Data Loading"
        DynamicItem["DynamicItemDataset<br/>Load annotations"]
        TextPipeline["Pipeline: text_encoded<br/>Apply tokenizer.encode()"]
        Batching["DynamicBatchSampler<br/>Batch by token count"]
    end
    
    subgraph "Model Training"
        Encoder["Encoder model<br/>Process audio features"]
        Decoder["Decoder model<br/>Generate token predictions"]
        Loss["Loss computation<br/>NLLLoss on token IDs"]
    end
    
    subgraph "Inference/Decoding"
        BeamSearch["Beam search decoder<br/>Generate token sequences"]
        TokenizerDecode["tokenizer.decode()<br/>Convert to words"]
        WERCompute["Compute WER<br/>Against reference text"]
    end
    
    RawText --> PrepScript
    PrepScript --> Annotations
    
    Annotations --> YAMLConfig
    YAMLConfig --> TokenizerInit
    TokenizerInit --> ModelFiles
    
    Annotations --> DynamicItem
    ModelFiles --> TextPipeline
    DynamicItem --> TextPipeline
    TextPipeline --> Batching
    
    Batching --> Encoder
    Encoder --> Decoder
    Decoder --> Loss
    
    Decoder --> BeamSearch
    BeamSearch --> TokenizerDecode
    ModelFiles --> TokenizerDecode
    TokenizerDecode --> WERCompute
```

Sources: [speechbrain/tokenizers/SentencePiece.py:24-196]()

### YAML Configuration Example

Tokenizers are typically configured in recipe YAML files using the `!new:` directive:

```yaml
# Tokenizer configuration
tokenizer: !new:speechbrain.tokenizers.SentencePiece
    model_dir: !ref <save_folder>/tokenizer
    vocab_size: 1000
    annotation_train: !ref <train_csv>
    annotation_read: wrd
    model_type: bpe
    character_coverage: 1.0
    bos_id: -1
    eos_id: -1
    pad_id: -1
    unk_id: 0

# Use in data pipeline
train_data: !name:speechbrain.dataio.dataset.DynamicItemDataset
    data: !ref <train_csv>
    dynamic_items:
        - func: !name:speechbrain.dataio.dataset.lambda_pipeline
          takes: wrd
          provides: tokens
          pipeline:
              - !ref <tokenizer>
```

### Utility Functions

The module also provides utility functions for accessing tokenizer information:

**`get_spm_tokens(model_path)`:**
Returns a list of tokens indexed by token ID, useful for debugging and analysis:

```python
from speechbrain.tokenizers.SentencePiece import get_spm_tokens

# Get token list
tokens = get_spm_tokens("tokenizer/1000_bpe.model")
# tokens[0] = "<unk>"
# tokens[1] = "▁the"
# tokens[2] = "▁a"
# ...
```

This function loads the SentencePiece model and builds a mapping from ID to token piece using `id_to_piece()`.

Sources: [speechbrain/tokenizers/SentencePiece.py:495-513]()

---

## Advanced Configuration

### Character Coverage Tuning

The `character_coverage` parameter controls what fraction of input characters must be included in the vocabulary:

- **0.9995:** Recommended for languages with rich character sets (Japanese, Chinese, Korean)
- **1.0:** Recommended for languages with small character sets (English, European languages)

Lower coverage allows the model to handle rare characters as unknown tokens, reducing vocabulary size at the cost of potential information loss.

Sources: [speechbrain/tokenizers/SentencePiece.py:54-58]()

### User-Defined Symbols

Special symbols can be preserved as atomic tokens by passing a comma-separated string:

```python
tokenizer = SentencePiece(
    model_dir="tokenizer/",
    vocab_size=1000,
    annotation_train="train.csv",
    annotation_read="wrd",
    model_type="bpe",
    user_defined_symbols="<noise>,<music>,<laughter>"
)
```

These symbols are never split during tokenization, ensuring they remain as single tokens in the output.

Sources: [speechbrain/tokenizers/SentencePiece.py:59-62](), [speechbrain/tokenizers/SentencePiece.py:337-338]()

### Distributed Training Support

The tokenizer training process uses `run_on_main()` to ensure model training occurs only on the main process in distributed settings:

```python
if not os.path.isfile(self.prefix_model_file + ".model"):
    run_on_main(self._train_BPE)
else:
    logger.info("Tokenizer is already trained.")
```

This prevents race conditions where multiple processes attempt to train the same model simultaneously.

Sources: [speechbrain/tokenizers/SentencePiece.py:185-188]()

---

## Summary

The SpeechBrain tokenization system provides a comprehensive wrapper around SentencePiece with the following key capabilities:

| Feature | Implementation | Primary Use Case |
|---------|---------------|------------------|
| Training | `_train_BPE()`, `_csv2text()`, `_json2text()` | Building tokenizers from annotation files |
| Encoding | `__call__(task='encode')` | Converting words to token IDs for model input |
| Decoding | `__call__(task='decode')` | Converting model outputs to words |
| Streaming | `spm_decode_preserve_leading_space()` | Real-time ASR with proper whitespace handling |
| Validation | `_check_coverage_from_bpe()` | Ensuring tokenizer quality via round-trip WER |
| Integration | YAML `!new:` directive | Seamless pipeline integration |

The system supports BPE, Unigram, and character-level tokenization, handles both word-level and character-level input formats, and provides robust distributed training support for large-scale experiments.

Sources: [speechbrain/tokenizers/SentencePiece.py:1-574](), [tests/unittests/test_tokenizer.py:1-156]()

---

# Page: Language Models and N-grams

# Language Models and N-grams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/LibriSpeech/LM/dataset.py](recipes/LibriSpeech/LM/dataset.py)
- [recipes/LibriSpeech/LM/extra_requirements.txt](recipes/LibriSpeech/LM/extra_requirements.txt)
- [recipes/LibriSpeech/LM/hparams/RNNLM.yaml](recipes/LibriSpeech/LM/hparams/RNNLM.yaml)
- [recipes/LibriSpeech/LM/hparams/transformer.yaml](recipes/LibriSpeech/LM/hparams/transformer.yaml)
- [recipes/LibriSpeech/LM/train.py](recipes/LibriSpeech/LM/train.py)
- [speechbrain/lm/arpa.py](speechbrain/lm/arpa.py)
- [speechbrain/lm/counting.py](speechbrain/lm/counting.py)
- [speechbrain/lm/ngram.py](speechbrain/lm/ngram.py)
- [tests/recipes/setup/recipes_LibriSpeech_LM_train/hparams_RNNLM](tests/recipes/setup/recipes_LibriSpeech_LM_train/hparams_RNNLM)
- [tests/recipes/setup/recipes_LibriSpeech_LM_train/hparams_transformer](tests/recipes/setup/recipes_LibriSpeech_LM_train/hparams_transformer)
- [tests/recipes/setup/recipes_LibriSpeech_LM_train/tear_down](tests/recipes/setup/recipes_LibriSpeech_LM_train/tear_down)
- [tests/samples/annotation/ASR_train_39p.json](tests/samples/annotation/ASR_train_39p.json)
- [tests/unittests/test_arpa.py](tests/unittests/test_arpa.py)
- [tests/unittests/test_counting.py](tests/unittests/test_counting.py)
- [tests/unittests/test_ngram_lm.py](tests/unittests/test_ngram_lm.py)

</details>



Language modeling forms a critical component of Automatic Speech Recognition (ASR) pipelines in SpeechBrain, used both for beam search decoding rescoring and text generation. SpeechBrain provides a complete suite of tools spanning classical statistical language modeling (N-gram counting, sentence padding, ARPA format parsing, and backoff evaluation) as well as deep neural network language models (RNNLM and TransformerLM), backed by end-to-end training recipes such as LibriSpeech LM.

---

## 1. N-gram Counting and Sequence Padding

Statistical N-gram models rely on sequence preprocessing, unigram/ngram generation, and evaluation routines implemented under `speechbrain/lm/counting.py`.

### Sequence Padding and N-gram Extraction
Before counting N-grams or evaluating sentences, sequences must be padded with start-of-sentence (`<s>`) and end-of-sentence (`</s>`) tokens using `pad_ends()` [speechbrain/lm/counting.py:17-61](). N-grams of order $N$ are generated via `ngrams()` [speechbrain/lm/counting.py:63-113](), and evaluation token-context pairs are produced using `ngrams_for_evaluation()` [speechbrain/lm/counting.py:116-166]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    Seq["Raw Sentence Iterator"] -->|pad_ends() [speechbrain/lm/counting.py:17-61]()| Padded["Padded Sequence (<s>, tokens, </s>)"]
    Padded -->|ngrams() [speechbrain/lm/counting.py:63-113]()| Ngrams["N-gram Tuples"]
    Padded -->|ngrams_for_evaluation() [speechbrain/lm/counting.py:116-166]()| EvalPairs["Token & Context Tuples"]
```
Sources: [speechbrain/lm/counting.py:1-166]()

---

## 2. ARPA Parsing and Backoff N-gram Models

To utilize pre-trained statistical language models (e.g., standard SRILM or KenLM exports), SpeechBrain parses ARPA text streams and provides a lightweight query engine in `speechbrain/lm/arpa.py` and `speechbrain/lm/ngram.py`.

### ARPA Format Parsing
The `read_arpa()` function [speechbrain/lm/arpa.py:73-190]() reads an ARPA file stream, extracting the `\data\` section counts, log probabilities for each N-gram order into a triply nested dictionary, and backoff weights into a doubly nested dictionary.

### Backoff N-gram Query Engine
`BackoffNgramLM` [speechbrain/lm/ngram.py:13-110]() serves as the query interface. It calculates log probabilities using recursive backoff when direct N-gram matches are absent:

```python
# Query example with BackoffNgramLM [speechbrain/lm/arpa.py:52-57]()
lm = BackoffNgramLM(ngrams, backoffs)
log_prob = lm.logprob("a", context=("b",))
```

Evaluation details and perplexity are computed via `ngram_evaluation_details()` [speechbrain/lm/ngram.py:111-178]() and `ngram_perplexity()` [speechbrain/lm/ngram.py:180-210]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    ARPA["ARPA Text Stream"] -->|read_arps() [speechbrain/lm/arpa.py:73-190]()| Dicts["Ngrams Dict & Backoffs Dict"]
    Dicts -->|__init__() [speechbrain/lm/ngram.py:71-80]()| BackoffLM["BackoffNgramLM [speechbrain/lm/ngram.py:13-110]()"]
    BackoffLM -->|logprob() [speechbrain/lm/ngram.py:82-108]()| Prob["Log Probability"]
    EvalData["Evaluation Sentences"] -->|ngram_evaluation_details() [speechbrain/lm/ngram.py:111-178]()| Counters["Sentence Counters"]
    Counters -->|ngram_perplexity() [speechbrain/lm/ngram.py:180-210]()| Perplexity["Perplexity Score"]
```
Sources: [speechbrain/lm/arpa.py:73-190](), [speechbrain/lm/ngram.py:13-210]()

---

## 3. Neural Language Models (RNNLM & TransformerLM)

For neural sequence modeling, SpeechBrain supports recurrent and transformer-based language models configured via YAML hyperparameter manifests and trained using the core `Brain` abstraction.

### RNNLM Architecture
Configured via `recipes/LibriSpeech/LM/hparams/RNNLM.yaml` [recipes/LibriSpeech/LM/hparams/RNNLM.yaml:67-76](), the `RNNLM` model (`speechbrain.lobes.models.RNNLM.RNNLM`) incorporates:
- Token embedding lookup (`embedding_dim`)
- Stacked recurrent layers (RNN, LSTM, or GRU via `rnn_layers` and `rnn_neurons`)
- Feedforward/DNN projection blocks (`dnn_blocks`, `dnn_neurons`)
- Activation functions (`LeakyReLU`, etc.) and dropout.

### TransformerLM Architecture
Configured via `recipes/LibriSpeech/LM/hparams/transformer.yaml` [recipes/LibriSpeech/LM/hparams/transformer.yaml:63-72](), the `TransformerLM` model (`speechbrain.lobes.models.transformer.TransformerLM.TransformerLM`) features:
- Multi-head self-attention encoder layers (`nhead`, `num_encoder_layers`)
- Feedforward dimensions (`d_ffn`, `d_model`)
- Normalization options and activation layers (`torch.nn.GELU`).

Sources: [recipes/LibriSpeech/LM/hparams/RNNLM.yaml:50-76](), [recipes/LibriSpeech/LM/hparams/transformer.yaml:58-73]()

---

## 4. LibriSpeech LM Training Recipe and Data Pipelines

The LibriSpeech LM recipe (`recipes/LibriSpeech/LM/train.py`) orchestrates corpus downloading, dataset formatting, tokenization, and training iterations.

### Data Preparation and Dynamic Datasets
The `dataio_prepare()` function [recipes/LibriSpeech/LM/train.py:89-159]() gathers transcript files, loads datasets using HuggingFace datasets integration (`datasets.GeneratorBasedBuilder` in `recipes/LibriSpeech/LM/dataset.py`), converts them into `DynamicItemDataset` instances, and applies a text tokenization pipeline (`SentencePieceProcessor`).

```python
# Text pipeline definition in train.py [recipes/LibriSpeech/LM/train.py:142-150]()
@sb.utils.data_pipeline.takes("text")
@sb.utils.data_pipeline.provides("text", "tokens_bos", "tokens_eos")
def text_pipeline(text):
    yield text
    tokens_list = tokenizer.encode_as_ids(text)
    tokens_bos = torch.LongTensor([hparams["bos_index"]] + (tokens_list))
    yield tokens_bos
    tokens_eos = torch.LongTensor(tokens_list + [hparams["eos_index"]])
    yield tokens_eos
```

### The Training Loop (`LM` Brain Class)
The training procedure inherits from `sb.core.Brain` [recipes/LibriSpeech/LM/train.py:28-87]() and implements:
- `compute_forward()` [recipes/LibriSpeech/LM/train.py:29-35](): Feeds BOS tokens through the model to produce log-softmax probability outputs.
- `compute_objectives()` [recipes/LibriSpeech/LM/train.py:37-44](): Computes Negative Log-Likelihood (NLL) cost against EOS target tokens.
- `on_fit_batch_end()` [recipes/LibriSpeech/LM/train.py:46-55]() & `on_stage_end()` [recipes/LibriSpeech/LM/train.py:57-87](): Manages learning rate schedulers (e.g., `NoamScheduler` or `NewBobScheduler`) and checkpoint saving.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Transcripts["Transcript Files & lm_corpus"] -->|load_dataset() [recipes/LibriSpeech/LM/dataset.py:61-112]()| HFDataset["HuggingFace Dataset"]
    HFDataset -->|DynamicItemDataset.from_arrow_dataset() [recipes/LibriSpeech/LM/train.py:125-133]()| DynDataset["DynamicItemDataset"]
    DynDataset -->|text_pipeline() [recipes/LibriSpeech/LM/train.py:142-150]()| Tokens["tokens_bos / tokens_eos"]
    Tokens -->|compute_forward() [recipes/LibriSpeech/LM/train.py:29-35]()| Forward["Logits & Log Softmax"]
    Forward -->|compute_objectives() [recipes/LibriSpeech/LM/train.py:37-44]()| Loss["NLL Loss [recipes/LibriSpeech/LM/hparams/transformer.yaml:100-100]()"]
    Loss -->|fit() [recipes/LibriSpeech/LM/train.py:194-200]()| Brain["LM Brain Class [recipes/LibriSpeech/LM/train.py:28-87]()"]
```
Sources: [recipes/LibriSpeech/LM/train.py:28-204](), [recipes/LibriSpeech/LM/dataset.py:47-112]()

---

# Page: Third-Party Integrations

# Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [docs/conf.py](docs/conf.py)
- [docs/coverage.md](docs/coverage.md)
- [docs/docs-requirements.txt](docs/docs-requirements.txt)
- [docs/index.rst](docs/index.rst)
- [speechbrain/__init__.py](speechbrain/__init__.py)
- [speechbrain/integrations/README.md](speechbrain/integrations/README.md)
- [speechbrain/integrations/__init__.py](speechbrain/integrations/__init__.py)
- [speechbrain/integrations/alignment/__init__.py](speechbrain/integrations/alignment/__init__.py)
- [speechbrain/integrations/alignment/ctc_seg.py](speechbrain/integrations/alignment/ctc_seg.py)
- [speechbrain/integrations/audio_tokenizers/__init__.py](speechbrain/integrations/audio_tokenizers/__init__.py)
- [speechbrain/integrations/decoders/__init__.py](speechbrain/integrations/decoders/__init__.py)
- [speechbrain/integrations/huggingface/__init__.py](speechbrain/integrations/huggingface/__init__.py)
- [speechbrain/integrations/models/__init__.py](speechbrain/integrations/models/__init__.py)
- [speechbrain/integrations/numba/README.md](speechbrain/integrations/numba/README.md)
- [speechbrain/integrations/numba/__init__.py](speechbrain/integrations/numba/__init__.py)
- [speechbrain/integrations/numba/transducer_loss.py](speechbrain/integrations/numba/transducer_loss.py)
- [speechbrain/nnet/loss/__init__.py](speechbrain/nnet/loss/__init__.py)
- [tests/.run-doctests.sh](tests/.run-doctests.sh)

</details>



## Purpose and Scope

The `speechbrain/integrations` package isolates optional-dependency wrappers and external library interfaces within SpeechBrain. Because complex toolkits such as HuggingFace Transformers, k2, Numba, and various audio tokenizers or NLP metrics require specialized or heavy external libraries, SpeechBrain encapsulates them under `speechbrain.integrations` [speechbrain/__init__.py:30-36](). This modular design ensures that core training loops, tensor operations, and standard recipes remain lightweight and functional even when optional third-party packages are absent.

This page serves as a high-level parent overview of the third-party integration infrastructure. For detailed API specifications, internal wrapper logic, and advanced configuration, please consult the respective child pages.

Sources: [speechbrain/__init__.py:30-36](), [conftest.py:13-14]()

---

## Integration Ecosystem Architecture

The following diagram maps the natural language domains of third-party dependencies to their corresponding code entities within `speechbrain/integrations`.

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Integration Domains"]
        HFDomain["HuggingFace Transformers & LLMs"]
        SSLDomain["Self-Supervised Pretraining"]
        TokenizerDomain["Audio Tokenizers & Codecs"]
        GraphDomain["k2 FSA & Lattice Decoding"]
        NumbaDomain["Numba CUDA Transducer Loss"]
        NLPDir["NLP Metrics & Embeddings"]
    end

    subgraph CodeEntitySpace["Code Entity Space (speechbrain/integrations)"]
        HFInterface["speechbrain.integrations.huggingface<br/>HFTransformersInterface"]
        Wav2Vec2Mod["speechbrain.integrations.huggingface.wav2vec2<br/>Wav2Vec2, Wav2Vec2Pretrain"]
        AudioTok["speechbrain.integrations.audio_tokenizers<br/>SpeechTokenizer, WavTokenizer"]
        K2FSA["speechbrain.integrations.k2_fsa<br/>Graph compiler & lattice decoders"]
        NumbaLoss["speechbrain.integrations.numba.transducer_loss<br/>cu_kernel_forward()"]
        NLPMetrics["speechbrain.integrations.nlp<br/>BLEU, BERTScore, SemDist"]
    end

    HFDomain --> HFInterface
    SSLDomain --> Wav2Vec2Mod
    TokenizerDomain --> AudioTok
    GraphDomain --> K2FSA
    NumbaDomain --> NumbaLoss
    NLPDir --> NLPMetrics
```

Sources: [speechbrain/__init__.py:30-67](), [speechbrain/integrations/numba/transducer_loss.py:40-115]()

---

## 8.1 HuggingFace Model Wrappers

SpeechBrain provides unified integration wrappers for HuggingFace Transformers, enabling seamless loading, freezing, and fine-tuning of pretrained models such as `wav2vec2`, `HuBERT`, `WavLM`, `Whisper`, `w2v-BERT`, `mBART`, `NLLB`, `LLaMA`, `GPT`, `LaBSE`, and word embedding models. 

The base interface `HFTransformersInterface` handles automatic source detection, configuration overrides, and state dictionary adaptation between HuggingFace format and SpeechBrain conventions.

For detailed information, code structures, and configuration examples, see [HuggingFace Model Wrappers](#8.1).

Sources: [speechbrain/__init__.py:30-36](), [speechbrain/integrations/huggingface/__init__.py:1-5]()

---

## 8.2 Self-Supervised Models and Pretraining

The self-supervised learning (SSL) integration package contains pretraining lobes, contrastive loss utilities, quantisers, and wrapper classes for frameworks like fairseq. These components support training speech representations from scratch or fine-tuning existing self-supervised checkpoints.

Key modules include wav2vec2 and BEST-RQ pretraining lobes, weighted SSL aggregators, and specialized SSL training recipes.

For detailed information, see [Self-Supervised Models and Pretraining](#8.2).

Sources: [conftest.py:21-22](), [speechbrain/integrations/models/__init__.py:1-3]()

---

## 8.3 Discrete Audio Tokenizers and Codecs

SpeechBrain integrates discrete audio tokenization and neural audio compression packages, including `SpeechTokenizer`, `WavTokenizer`, `DAC`, `EnCodec`, `Vocos`, and `FocalCodec`. These tools convert continuous speech waveforms into discrete token sequences or compressed representations suitable for generative modeling, speech synthesis, and neural codecs.

For detailed information regarding quantization pipelines and tokenizer wrappers, see [Discrete Audio Tokenizers and Codecs](#8.3).

Sources: [conftest.py:17](), [speechbrain/integrations/audio_tokenizers/__init__.py:1-3]()

---

## 8.4 k2 FSA, NLP and Other Integrations

Advanced graph compilation, decoding, and evaluation utilities are isolated in specialized integration modules:
- **k2 FSA**: Integrates the `k2` graph compiler for advanced finite-state automaton operations, lattice decoding, and lexicon compilation [conftest.py:13]().
- **Numba Transducer Loss**: Provides CUDA-accelerated forward-backward kernels for Transducer loss via Numba [speechbrain/integrations/numba/transducer_loss.py:40-117]().
- **NLP Metrics**: Includes evaluation wrappers for BLEU, BERTScore, SemDist, and bgeM3 embeddings.
- **HDF5 Caching**: Streamlines cached feature loading and large-scale data storage.

For detailed information on these advanced tools, see [k2 FSA, NLP and Other Integrations](#8.4).

Sources: [speechbrain/__init__.py:58-66](), [speechbrain/integrations/numba/transducer_loss.py:40-117](), [conftest.py:13]()

---

# Page: HuggingFace Model Wrappers

# HuggingFace Model Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/nn/using-wav2vec-2.0-hubert-wavlm-and-whisper-from-huggingface-with-speechbrain.ipynb](docs/tutorials/nn/using-wav2vec-2.0-hubert-wavlm-and-whisper-from-huggingface-with-speechbrain.ipynb)
- [docs/tutorials/preprocessing/environmental-corruption.ipynb](docs/tutorials/preprocessing/environmental-corruption.ipynb)
- [docs/tutorials/preprocessing/fourier-transform-and-spectrograms.ipynb](docs/tutorials/preprocessing/fourier-transform-and-spectrograms.ipynb)
- [docs/tutorials/preprocessing/multi-microphone-beamforming.ipynb](docs/tutorials/preprocessing/multi-microphone-beamforming.ipynb)
- [docs/tutorials/preprocessing/speech-features.ipynb](docs/tutorials/preprocessing/speech-features.ipynb)
- [docs/tutorials/tasks/speech-enhancement-from-scratch.ipynb](docs/tutorials/tasks/speech-enhancement-from-scratch.ipynb)
- [recipes/CommonVoice/SENSE/README.md](recipes/CommonVoice/SENSE/README.md)
- [recipes/CommonVoice/SENSE/common_voice_sense_prepare.py](recipes/CommonVoice/SENSE/common_voice_sense_prepare.py)
- [recipes/CommonVoice/SENSE/hparams/train_sense.yaml](recipes/CommonVoice/SENSE/hparams/train_sense.yaml)
- [recipes/CommonVoice/SENSE/train.py](recipes/CommonVoice/SENSE/train.py)
- [recipes/CommonVoice/common_voice_prepare.py](recipes/CommonVoice/common_voice_prepare.py)
- [recipes/CommonVoice/common_voice_sense_prepare.py](recipes/CommonVoice/common_voice_sense_prepare.py)
- [speechbrain/integrations/huggingface/w2v_bert.py](speechbrain/integrations/huggingface/w2v_bert.py)
- [speechbrain/integrations/nlp/bgeM3_embeddings.py](speechbrain/integrations/nlp/bgeM3_embeddings.py)
- [tests/recipes/CommonVoice.csv](tests/recipes/CommonVoice.csv)
- [tests/recipes/DVoice.csv](tests/recipes/DVoice.csv)
- [tests/utils/check_HF_repo.py](tests/utils/check_HF_repo.py)

</details>



This document details SpeechBrain's integration layer with HuggingFace's `transformers` ecosystem, centering around the `HFTransformersInterface` base class and specialized wrappers for speech encoders (`wav2vec2`, `HuBERT`, `WavLM`, `Whisper`, `w2v-BERT`), sequence-to-sequence/language models (`mBART`, `NLLB`, `LLaMA`, `GPT`), and text/semantic embedding models (`LaBSE`, `BGEM3SentenceEmbeddings`).

Sources: [speechbrain/integrations/huggingface/huggingface.py:1-455](), [speechbrain/integrations/huggingface/w2v_bert.py:1-200](), [speechbrain/integrations/nlp/bgeM3_embeddings.py:1-180]()

## 1. Overview and Architecture (`HFTransformersInterface`)

The `HFTransformersInterface` class serves as the foundational integration point for loading, configuring, freezing, and fine-tuning HuggingFace models within SpeechBrain experiments. It automatically handles source detection (local filesystem vs. HuggingFace Hub), checkpoint format conversion (SpeechBrain `.ckpt` versus HuggingFace `.bin` / `.safetensors`), feature extractor loading, and gradient configuration.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HFHub["HuggingFaceHubModel"]
        LocalModel["LocalCheckpointFiles"]
    end

    subgraph "CodeEntitySpace"
        Interface["HFTransformersInterface<br/>speechbrain/integrations/huggingface/huggingface.py"]
        Subclasses["SpecializedWrappers<br/>Wav2Vec2, W2VBert, BGEM3SentenceEmbeddings"]
        AutoLoader["AutoModel / AutoFeatureExtractor / AutoTokenizer"]
    end

    HFHub -->|SourceIdentifier| Interface
    LocalModel -->|FilePath| Interface
    Interface --> AutoLoader
    Interface --> Subclasses
```

Sources: [speechbrain/integrations/huggingface/huggingface.py:48-126](), [speechbrain/integrations/huggingface/w2v_bert.py:27-71]()

### Key Methods and Initialization Flow

When initialized, `HFTransformersInterface` inspects the source string and configuration arguments to instantiate the appropriate HuggingFace `AutoModel` variant:

- `for_pretraining=True`: Instantiates via `AutoModelForPreTraining` [speechbrain/integrations/huggingface/huggingface.py:127-147]()
- `with_lm_head=True` or `with_casual_lm=True`: Instantiates via `AutoModelForCausalLM` [speechbrain/integrations/huggingface/huggingface.py:127-147]()
- `seq2seqlm=True`: Instantiates via `AutoModelForSeq2SeqLM` [speechbrain/integrations/huggingface/huggingface.py:127-147]()
- Default: Instantiates via `AutoModel` [speechbrain/integrations/huggingface/huggingface.py:127-147]()

Sources: [speechbrain/integrations/huggingface/huggingface.py:127-157]()

## 2. Speech and Audio Pretrained Wrappers

SpeechBrain provides dedicated subclasses wrapping foundational self-supervised speech models from HuggingFace, ensuring seamless tensor shape handling, padding management, and feature extractor configuration.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SpeechEncoders["SelfSupervisedSpeechEncoders<br/>Wav2Vec2, HuBERT, WavLM, Whisper, W2VBert"]
    end

    subgraph "CodeEntitySpace"
        Base["HFTransformersInterface<br/>speechbrain/integrations/huggingface/huggingface.py"]
        W2VBertClass["W2VBert<br/>speechbrain/integrations/huggingface/w2v_bert.py"]
        Wav2Vec2Class["Wav2Vec2<br/>speechbrain/integrations/huggingface/wav2vec2.py"]
    end

    SpeechEncoders --> Base
    Base --> W2VBertClass
    Base --> Wav2Vec2Class
```

Sources: [speechbrain/integrations/huggingface/huggingface.py:1-455](), [speechbrain/integrations/huggingface/w2v_bert.py:27-121]()

### `W2VBert` Implementation

The `W2VBert` class integrates `w2v-bert-2.0` models into SpeechBrain pipelines. It extracts acoustic features via `load_feature_extractor`, applies optional output normalization (`output_norm`), supports full model freezing (`freeze`), feature-extractor-only freezing (`freeze_feature_extractor`), and multi-layer hidden state output (`output_all_hiddens`).

```python
# Typical forward pass flow in W2VBert
def forward(self, wav: torch.Tensor, wav_lens: Optional[torch.Tensor] = None) -> torch.Tensor:
    if self.freeze:
        with torch.no_grad():
            return self._forward_hf(wav, wav_lens)
    return self._forward_hf(wav, wav_lens)
```

Sources: [speechbrain/integrations/huggingface/w2v_bert.py:27-200]()

### HuBERT, WavLM, and Whisper Wrappers
- **HuBERT / WavLM**: Subclass or interface identically to `Wav2Vec2`, accepting raw audio tensors `[batch, time]`, processing them through HuggingFace feature extractors, and returning transformer hidden representations.
- **Whisper**: Integrates HuggingFace's `WhisperForConditionalGeneration` or `WhisperEncoder`, supporting both encoder feature extraction for classification/embedding tasks and full encoder-decoder generation for ASR.

Sources: [speechbrain/integrations/huggingface/huggingface.py:48-200](), [docs/tutorials/nn/using-wav2vec-2.0-hubert-wavlm-and-whisper-from-huggingface-with-speechbrain.ipynb:1-129]()

## 3. Sequence-to-Sequence and Language Model Wrappers

For text generation, machine translation, and LLM-based rescoring/decoding, SpeechBrain wraps HuggingFace causal and sequence-to-sequence architectures:

- **mBART and NLLB**: Multilingual sequence-to-sequence models utilized in speech translation and text generation tasks, loaded via `seq2seqlm=True`.
- **LLaMA and GPT**: Causal language models instantiated via `with_lm_head=True` (`AutoModelForCausalLM`), integrated into beam search scorers, language model rescorers, and spoken language understanding (SLU) decoders.

Sources: [speechbrain/integrations/huggingface/huggingface.py:127-160]()

## 4. Text Embedding and NLP Integrations

SpeechBrain integrates advanced text and multilingual embedding models to support cross-modal alignment (e.g., SENSE models aligning speech encoders with semantic text embedding spaces).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TextEmbeddingTasks["MultilingualTextEmbeddings<br/>BGE-M3, LaBSE, WordEmbeddings"]
    end

    subgraph "CodeEntitySpace"
        BGEM3Class["BGEM3SentenceEmbeddings<br/>speechbrain/integrations/nlp/bgeM3_embeddings.py"]
        FlagModel["FlagEmbedding.BGEM3FlagModel"]
    end

    TextEmbeddingTasks --> BGEM3Class
    BGEM3Class --> FlagModel
```

Sources: [speechbrain/integrations/nlp/bgeM3_embeddings.py:28-102]()

### `BGEM3SentenceEmbeddings`

The `BGEM3SentenceEmbeddings` class wraps `BGEM3FlagModel` to compute dense, sparse, or ColBERT-style token embeddings for text strings. It exposes a PyTorch-compatible `forward` method that returns tensors on the designated device.

```python
class BGEM3SentenceEmbeddings(torch.nn.Module):
    def __init__(self, source="BAAI/bge-m3", use_fp16=False, return_dense=True, ...):
        super().__init__()
        self.model = BGEM3FlagModel(source, use_fp16=use_fp16, **kwargs)
```

Sources: [speechbrain/integrations/nlp/bgeM3_embeddings.py:28-101]()

## 5. Model Loading, Source Detection, and Freezing Strategies

The integration detects model sources through `_check_model_source()`, parsing file extensions (`.ckpt`, `.bin`, `.safetensors`) across local filesystem paths and HuggingFace Hub cached directories.

| Source/Extension | Format | Resolution Mechanism |
|------------------|--------|----------------------|
| `.ckpt` | SpeechBrain Checkpoint | `AutoClass.from_config()` + `load_state_dict()` via `_modify_state_dict()` |
| `.bin` / `.safetensors` | HuggingFace Native | `AutoClass.from_pretrained()` |

Sources: [speechbrain/integrations/huggingface/huggingface.py:212-300]()

### Freezing Configurations

- **Full Freezing (`freeze=True`)**: Sets `model.eval()` and `requires_grad = False` across all model weights.
- **Partial Freezing (`freeze=False, freeze_feature_extractor=True`)**: Freezes convolutional feature extractors while permitting fine-tuning of transformer layers.

Sources: [speechbrain/integrations/huggingface/huggingface.py:112-121](), [speechbrain/integrations/huggingface/w2v_bert.py:46-51]()

---

# Page: Self-Supervised Models and Pretraining

# Self-Supervised Models and Pretraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/CommonVoice/self-supervised-learning/wav2vec2/README.md](recipes/CommonVoice/self-supervised-learning/wav2vec2/README.md)
- [recipes/CommonVoice/self-supervised-learning/wav2vec2/common_voice_prepare.py](recipes/CommonVoice/self-supervised-learning/wav2vec2/common_voice_prepare.py)
- [recipes/CommonVoice/self-supervised-learning/wav2vec2/train_hf_wav2vec2.py](recipes/CommonVoice/self-supervised-learning/wav2vec2/train_hf_wav2vec2.py)
- [recipes/LibriSpeech/ASR/CTC/hparams/train_sb_BEST-RQ.yaml](recipes/LibriSpeech/ASR/CTC/hparams/train_sb_BEST-RQ.yaml)
- [recipes/LibriSpeech/ASR/CTC/train_with_bestrq.py](recipes/LibriSpeech/ASR/CTC/train_with_bestrq.py)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/README.md](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/README.md)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/hparams/BEST-RQ.yaml](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/hparams/BEST-RQ.yaml)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/librispeech_prepare.py](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/librispeech_prepare.py)
- [recipes/LibriSpeech/self-supervised-learning/BEST-RQ/train.py](recipes/LibriSpeech/self-supervised-learning/BEST-RQ/train.py)
- [recipes/LibriSpeech/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml](recipes/LibriSpeech/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml)
- [recipes/LibriSpeech/self-supervised-learning/wav2vec2/train_sb_wav2vec2.py](recipes/LibriSpeech/self-supervised-learning/wav2vec2/train_sb_wav2vec2.py)
- [recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml](recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml)
- [speechbrain/dataio/dataio.py](speechbrain/dataio/dataio.py)
- [speechbrain/dataio/dataset.py](speechbrain/dataio/dataset.py)
- [speechbrain/dataio/legacy.py](speechbrain/dataio/legacy.py)
- [speechbrain/lobes/models/BESTRQ.py](speechbrain/lobes/models/BESTRQ.py)
- [speechbrain/lobes/models/fairseq_wav2vec.py](speechbrain/lobes/models/fairseq_wav2vec.py)
- [speechbrain/lobes/models/transformer/Branchformer.py](speechbrain/lobes/models/transformer/Branchformer.py)
- [speechbrain/lobes/models/wav2vec.py](speechbrain/lobes/models/wav2vec.py)
- [speechbrain/nnet/hypermixing.py](speechbrain/nnet/hypermixing.py)
- [speechbrain/nnet/quantisers.py](speechbrain/nnet/quantisers.py)
- [speechbrain/tokenizers/SentencePiece.py](speechbrain/tokenizers/SentencePiece.py)
- [speechbrain/utils/bleu.py](speechbrain/utils/bleu.py)
- [speechbrain/utils/edit_distance.py](speechbrain/utils/edit_distance.py)
- [speechbrain/utils/metric_stats.py](speechbrain/utils/metric_stats.py)
- [speechbrain/utils/seed.py](speechbrain/utils/seed.py)
- [speechbrain/utils/train_logger.py](speechbrain/utils/train_logger.py)
- [tests/unittests/test_g2p.py](tests/unittests/test_g2p.py)
- [tests/unittests/test_metrics.py](tests/unittests/test_metrics.py)
- [tests/unittests/test_seed.py](tests/unittests/test_seed.py)
- [tests/unittests/test_tokenizer.py](tests/unittests/test_tokenizer.py)
- [tools/compute_wer.py](tools/compute_wer.py)

</details>



## Purpose and Scope

This document covers SpeechBrain's self-supervised learning (SSL) and pretraining infrastructure. It details native SpeechBrain pretraining lobes and quantisers for **wav2vec2** and **BEST-RQ**, the **Fairseq wav2vec wrapper**, and complete self-supervised pretraining recipes (e.g., LibriSpeech wav2vec2/BEST-RQ). For general HuggingFace model wrappers and downstream fine-tuning, see [HuggingFace Model Wrappers](#8.1).

---

## 1. Overview of SSL and Pretraining Architecture

SpeechBrain provides modular blocks for self-supervised speech pretraining. The framework bridges high-level architectural concepts with concrete Python classes in `speechbrain/lobes/models/` and `speechbrain/nnet/quantisers.py`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        RawAudio["Raw Audio Waveform"]
        FeatureExtraction["CNN Feature Extraction"]
        LatentEncoder["Transformer Latent Encoder"]
        Quantisation["Vector Quantisation / Random Projection"]
        ContrastiveLoss["Contrastive / Masked Prediction Objective"]
    end

    subgraph "Code Entity Space"
        Wav["wavs, wav_lens, mask"] --> W2VLatentExtractor["speechbrain.lobes.models.wav2vec.W2VLatentExtractor"]
        W2VLatentExtractor --> EncoderWrapper["speechbrain.lobes.models.wav2vec.EncoderWrapper"]
        EncoderWrapper --> W2VTargetQuantiser["speechbrain.lobes.models.wav2vec.W2VTargetQuantiser"]
        W2VTargetQuantiser --> GumbelVectorQuantizer["speechbrain.nnet.quantisers.GumbelVectorQuantizer"]
        W2VTargetQuantiser --> ContrastiveLossCls["speechbrain.nnet.losses.ContrastiveLoss"]
        RawAudio --> BESTRQ["speechbrain.lobes.models.BESTRQ.BESTRQ"]
    end

    RawAudio -.-> Wav
    FeatureExtraction -.-> W2VLatentExtractor
    LatentEncoder -.-> EncoderWrapper
    Quantisation -.-> W2VTargetQuantiser
    ContrastiveLoss -.-> ContrastiveLossCls
```

**Sources:** `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/train_sb_wav2vec2.py:38-78]()`, `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml:82-118]()`

---

## 2. Wav2Vec2 Pretraining Lobes & Quantisers

Native wav2vec2 pretraining in SpeechBrain is built from dedicated lobes handling feature extraction, transformer encoding, masking, quantisation, and contrastive loss computation.

### Key Classes and Functions
- `W2VLatentExtractor`: Implements the multi-layer convolutional feature encoder that maps raw waveforms to latent representations `[speechbrain/lobes/models/wav2vec.py]()`.
- `EncoderWrapper`: Wraps a Transformer encoder (e.g., `TransformerEncoder`) to process latents with layer dropout and projection `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml:87-102]()`.
- `W2VTargetQuantiser`: Quantises latent targets using codebooks and Gumbel-Softmax or vector quantisation for the contrastive task `[speechbrain/nnet/quantisers.py]()`.
- `sample_negatives`: Samples distractors from other masked spans within the same batch for the contrastive loss `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/train_sb_wav2vec2.py:85-86]()`.

```mermaid
graph LR
    subgraph "Data & Masking"
        InputWav["Raw Waveform"] --> MaskCollate["w2v_mask_collate_fn()"]
        MaskCollate --> LatentExt["W2VLatentExtractor"]
    end

    subgraph "Encoder & Quantiser"
        LatentExt --> LatentEnc["EncoderWrapper"]
        LatentExt --> TargetQuant["W2VTargetQuantiser"]
        TargetQuant --> GumbelQ["GumbelVectorQuantizer"]
    end

    subgraph "Objective"
        LatentEnc --> FeatProj["feat_proj (Linear)"]
        FeatProj --> Contrastive["ContrastiveLoss"]
        GumbelQ --> Contrastive
    end
```

**Sources:** `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/train_sb_wav2vec2.py:38-124]`, `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml:82-118]()`

---

## 3. BEST-RQ Pretraining Architecture

**BEST-RQ** (BERT-Pretraining via Residual Quantisation) simplifies SSL by replacing learned vector quantisers with a fixed random projection followed by a codebook (or k-means quantiser).

### Key Components
- `BESTRQ`: Main pretraining lobe located in `speechbrain/lobes/models/BESTRQ.py` that handles random projection and shared codebook lookup.
- Integration recipes: `recipes/LibriSpeech/self-supervised-learning/BEST-RQ/` provide training scripts (`train.py`) and hyperparameter YAML configurations (`hparams/BEST-RQ.yaml`).

```mermaid
graph TB
    subgraph "BEST-RQ Pipeline"
        Audio["Raw Audio Input"] --> CNN["CNN Feature Extractor"]
        CNN --> RandProj["Random Projection"]
        RandProj --> Quant["Codebook Quantisation"]
        Quant --> CrossEntropy["Masked Language Modeling Loss / CE"]
    end
```

**Sources:** `[recipes/LibriSpeech/self-supervised-learning/BEST-RQ/train.py]()`, `[recipes/LibriSpeech/self-supervised-learning/BEST-RQ/hparams/BEST-RQ.yaml]()`

---

## 4. Fairseq Wav2Vec Wrapper

The `FairseqWav2Vec2` class located in `speechbrain/lobes/models/fairseq_wav2vec.py` enables the integration of pretrained Fairseq `.pt` checkpoints into SpeechBrain models.

### Constructor & Freezing Strategies
- `pretrained_path`: URL or local file path to the Fairseq checkpoint `[speechbrain/lobes/models/fairseq_wav2vec.py:51-52]()`.
- `freeze`: Freezes all parameters in the underlying Fairseq model `[speechbrain/lobes/models/fairseq_wav2vec.py:101]()`.
- `freeze_feature_extractor`: Freezes only the convolutional feature encoder while keeping the Transformer layers trainable `[speechbrain/lobes/models/fairseq_wav2vec.py:102]()`.

```mermaid
graph TB
    subgraph "Fairseq Integration"
        CKPT["Fairseq Checkpoint (*.pt)"] --> Load["fairseq.checkpoint_utils.load_model_ensemble_and_task()"]
        Load --> ModuleInit["FairseqWav2Vec2.__init__()"]
        ModuleInit --> Clean["remove_pretraining_modules()"]
        Clean --> Forward["forward(wav, wav_lens)"]
    end
```

**Sources:** `[speechbrain/lobes/models/fairseq_wav2vec.py:38-234]()`

---

## 5. SSL Recipes and Training Framework

SpeechBrain provides complete recipes for training self-supervised models on corpora such as LibriSpeech.

### Recipe Structure
- `train_sb_wav2vec2.py`: Orchestrates native wav2vec2 training loops using `sb.core.Brain`, handling dynamic batching, gradient accumulation, and temperature annealing for Gumbel-Softmax `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/train_sb_wav2vec2.py:38-188]()`.
- `wav2vec2_base.yaml`: Hyperparameter configuration defining optimizer (`AdamW`), learning rate schedulers (`WarmCoolDecayLRSchedule`), and checkpointers `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml:1-140]()`.

```mermaid
graph LR
    subgraph "Training Execution"
        Yaml["wav2vec2_base.yaml"] --> TrainScript["train_sb_wav2vec2.py"]
        TrainScript --> BrainClass["W2V2Brain (sb.core.Brain)"]
        BrainClass --> FitBatch["fit_batch() / compute_forward()"]
        FitBatch --> Checkpointer["Checkpointer / FileTrainLogger"]
    end
```

**Sources:** `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/train_sb_wav2vec2.py:1-188]`, `[recipes/LibriSpeech/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml:1-140]()`

---

# Page: Discrete Audio Tokenizers and Codecs

# Discrete Audio Tokenizers and Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/CVSS/S2ST/README.md](recipes/CVSS/S2ST/README.md)
- [recipes/CommonVoice/LM/README.md](recipes/CommonVoice/LM/README.md)
- [recipes/DNS/dns_download.py](recipes/DNS/dns_download.py)
- [recipes/IEMOCAP/iemocap_prepare.py](recipes/IEMOCAP/iemocap_prepare.py)
- [recipes/LibriTTS/README.md](recipes/LibriTTS/README.md)
- [recipes/LibriTTS/focalcodec/README.md](recipes/LibriTTS/focalcodec/README.md)
- [recipes/LibriTTS/focalcodec/extra_requirements.txt](recipes/LibriTTS/focalcodec/extra_requirements.txt)
- [recipes/LibriTTS/focalcodec/hparams/bsq.yaml](recipes/LibriTTS/focalcodec/hparams/bsq.yaml)
- [recipes/LibriTTS/focalcodec/hparams/vocos.yaml](recipes/LibriTTS/focalcodec/hparams/vocos.yaml)
- [recipes/LibriTTS/focalcodec/libritts_prepare.py](recipes/LibriTTS/focalcodec/libritts_prepare.py)
- [recipes/LibriTTS/focalcodec/metrics/dwer.py](recipes/LibriTTS/focalcodec/metrics/dwer.py)
- [recipes/LibriTTS/focalcodec/metrics/speaker_similarity.py](recipes/LibriTTS/focalcodec/metrics/speaker_similarity.py)
- [recipes/LibriTTS/focalcodec/metrics/utmos.py](recipes/LibriTTS/focalcodec/metrics/utmos.py)
- [recipes/LibriTTS/focalcodec/train_decoder.py](recipes/LibriTTS/focalcodec/train_decoder.py)
- [recipes/LibriTTS/focalcodec/train_quantizer.py](recipes/LibriTTS/focalcodec/train_quantizer.py)
- [recipes/LibriTTS/focalcodec/utils.py](recipes/LibriTTS/focalcodec/utils.py)
- [recipes/Libriheavy/ASR/transformer/README.md](recipes/Libriheavy/ASR/transformer/README.md)
- [recipes/Libriheavy/ASR/transformer/hparams/conformer_large.yaml](recipes/Libriheavy/ASR/transformer/hparams/conformer_large.yaml)
- [recipes/Libriheavy/ASR/transformer/libriheavy_prepare.py](recipes/Libriheavy/ASR/transformer/libriheavy_prepare.py)
- [recipes/Libriheavy/ASR/transformer/train.py](recipes/Libriheavy/ASR/transformer/train.py)
- [recipes/Libriheavy/README.md](recipes/Libriheavy/README.md)
- [recipes/Libriheavy/libriheavy_prepare.py](recipes/Libriheavy/libriheavy_prepare.py)
- [recipes/TIMIT/ASR/transducer/extra_requirements.txt](recipes/TIMIT/ASR/transducer/extra_requirements.txt)
- [recipes/UrbanSound8k/SoundClassification/extra_requirements.txt](recipes/UrbanSound8k/SoundClassification/extra_requirements.txt)
- [recipes/ZaionEmotionDataset/emotion_diarization/extra_requirements.txt](recipes/ZaionEmotionDataset/emotion_diarization/extra_requirements.txt)
- [recipes/timers-and-such/extra_requirements.txt](recipes/timers-and-such/extra_requirements.txt)
- [speechbrain/decoders/transducer.py](speechbrain/decoders/transducer.py)
- [speechbrain/inference/ASR.py](speechbrain/inference/ASR.py)
- [speechbrain/lobes/models/Cnn14.py](speechbrain/lobes/models/Cnn14.py)
- [speechbrain/lobes/models/discrete/dac.py](speechbrain/lobes/models/discrete/dac.py)
- [speechbrain/nnet/transducer/transducer_joint.py](speechbrain/nnet/transducer/transducer_joint.py)
- [speechbrain/utils/kmeans.py](speechbrain/utils/kmeans.py)
- [tests/recipes/LibriTTS.csv](tests/recipes/LibriTTS.csv)

</details>



This page documents SpeechBrain's infrastructure for discrete audio representation, audio tokenizers, self-supervised learning (SSL) quantization, neural audio codecs (such as DAC and EnCodec), and advanced coding frameworks like FocalCodec and Vocos. These components bridge continuous speech representations with discrete token spaces used in conversational AI, speech synthesis, and low-bitrate compression.

---

## 1. Overview of Discrete Audio Tokenization

Discrete audio tokenization converts continuous speech waveforms into sequences of discrete tokens (codebook indices). SpeechBrain supports two primary approaches:
1. **Discrete SSL Representations**: Extracting features from pre-trained SSL models (HuBERT, WavLM, Wav2Vec2) and discretizing them using k-means clustering.
2. **Neural Audio Codecs**: End-to-end neural codecs (e.g., Descript Audio Codec [speechbrain/lobes/models/dac.py](), EnCodec, SpeechTokenizer, WavTokenizer, and FocalCodec) that optimize both compression and reconstruction via vector quantization (VQ) or binary spherical quantization (BSQ).

These discrete tokens serve as inputs for generative models, text-to-speech (TTS) systems, and discrete speech benchmarks (DASB).

```mermaid
graph TD
    A["RawWaveform"] -->|Encoder| B["ContinuousFeatures"]
    B -->|K-MeansClustering| C["DiscreteSSLTokens"]
    B -->|VectorQuantization| D["NeuralCodecCodes"]
    C -->|UnitVocoder| E["ResynthesizedAudio"]
    D -->|Decoder| E
```
*Sources: [speechbrain/utils/kmeans.py:36-62](), [speechbrain/lobes/models/dac.py:216-231](), [recipes/LibriTTS/README.md:54-72]()*

---

## 2. K-Means Clustering and Discrete SSL Modules

To build discrete tokenizers from self-supervised models, SpeechBrain provides utility pipelines that accumulate SSL features and fit `MiniBatchKMeans` models [speechbrain/utils/kmeans.py:16-23].

### Key Functions and Classes

- `accumulate_and_extract_features(...)`: Extracts layer-specific outputs from an SSL model and accumulates them in CPU memory [speechbrain/utils/kmeans.py:36-62].
- `fetch_kmeans_model(...)`: Initializes or loads a `MiniBatchKMeans` clustering model from disk [speechbrain/utils/kmeans.py:64-127].
- `train(...)`: Iterates through data loaders, extracts features, performs partial fits, and periodically saves checkpoints [speechbrain/utils/kmeans.py:151-212].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["train()"] -->|Calls| B["accumulate_and_extract_features()"]
        B -->|Extracts SSL Layer| C["MiniBatchKMeans"]
        C -->|Partial Fit| D["process_chunks()"]
        E["fetch_kmeans_model()"] -->|Loads / Initializes| C
    end
```
*Sources: [speechbrain/utils/kmeans.py:36-127](), [speechbrain/utils/kmeans.py:151-212]()*

---

## 3. Neural Audio Codecs (DAC)

The Descript Audio Codec (DAC) integration (`speechbrain/lobes/models/dac.py`) provides neural audio compression supporting multiple sample rates and bitrates [speechbrain/lobes/models/dac.py:26-58].

### Key Components

- `WNConv1d` / `WNConvTranspose1d`: Weight-normalized convolutional building blocks [speechbrain/lobes/models/dac.py:61-96].
- `snake(...)`: A JIT-scripted activation function (`snake`) applied across channel dimensions to handle periodicity in audio signals [speechbrain/lobes/models/dac.py:189-213].
- `VectorQuantize`: Implements factorized codebooks and $L_2$-normalized codes to improve codebook usage and training stability [speechbrain/lobes/models/dac.py:216-231].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["DACModel"] -->|WNConv1d| B["EncoderBlock"]
        B -->|snake()| C["VectorQuantize"]
        C -->|Factorized Codes| D["QuantizedLatents"]
        D -->|WNConvTranspose1d| E["DecoderBlock"]
        E -->|snake()| F["ReconstructedAudio"]
    end
```
*Sources: [speechbrain/lobes/models/dac.py:61-96](), [speechbrain/lobes/models/dac.py:189-213](), [speechbrain/lobes/models/dac.py:216-231]()*

---

## 4. FocalCodec and Vocos Recipes

FocalCodec provides low-bitrate single-codebook speech coding via focal modulation networks [recipes/LibriTTS/focalcodec/README.md:1-7]. Training is split into two independent stages: decoder training and quantization pipeline training [recipes/LibriTTS/focalcodec/README.md:32-36].

### Configuration Structure (`vocos.yaml`)

The `vocos.yaml` hyperparameter file configures the WavLM encoder, Vocos generator, HifiGAN discriminator, and augmentation pipelines [recipes/LibriTTS/focalcodec/hparams/vocos.yaml:1-208]:

- **Encoder**: `focalcodec.wavlm.WavLM` configured with hidden dimensions, causal settings, and layer limits [recipes/LibriTTS/focalcodec/hparams/vocos.yaml:141-159].
- **Generator**: `focalcodec.vocos.Vocos` mapping encoded representations to spectral features via inverse STFT [recipes/LibriTTS/focalcodec/hparams/vocos.yaml:160-170].
- **Discriminator & Losses**: Combines hinge adversarial losses (`HingeGLoss`, `HingeDLoss`), feature matching loss, and log-mel L1 spectral loss [recipes/LibriTTS/focalcodec/hparams/vocos.yaml:171-202].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["train_decoder.py"] -->|Instantiates| B["focalcodec.wavlm.WavLM"]
        A -->|Instantiates| C["focalcodec.vocos.Vocos"]
        B -->|Encoder Latents| C
        C -->|Spectrograms| D["HifiganDiscriminator"]
        D -->|Adversarial Loss| E["GeneratorLoss"]
    end
```
*Sources: [recipes/LibriTTS/focalcodec/README.md:32-64](), [recipes/LibriTTS/focalcodec/hparams/vocos.yaml:140-202]()*

---

## 5. Quantization Pipelines and Discrete Unit Vocoders

SpeechBrain supports training unit vocoders (such as HiFi-GAN operating on discrete units) via recipes located in `recipes/LibriTTS/vocoder/hifigan_discrete/` [recipes/LibriTTS/README.md:54-105].

### Pipeline Workflow
1. **Feature Extraction**: Extract continuous representations from HuBERT, WavLM, or Wav2Vec2.
2. **Quantization**: Map continuous features to discrete cluster IDs using pre-computed k-means centroids.
3. **Vocoder Training**: Train `train.py` or `train_spk.py` (with ECAPA-TDNN speaker embeddings) to reconstruct high-quality waveforms from discrete units [recipes/LibriTTS/README.md:86-96].

| Script | Configuration File | Purpose |
| :--- | :--- | :--- |
| `train.py` | `hparams/train.yaml` | Train HiFi-GAN unit vocoder from discrete tokens |
| `train_spk.py` | `hparams/train_spk.yaml` | Train unit vocoder conditioned on speaker embeddings |
| `train_quantizer.py` | `hparams/bsq.yaml` | Train quantization pipeline (FocalCodec) |

*Sources: [recipes/LibriTTS/README.md:54-105](), [tests/recipes/LibriTTS.csv:6-7]*

---

# Page: k2 FSA, NLP and Other Integrations

# k2 FSA, NLP and Other Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [docs/coverage.md](docs/coverage.md)
- [docs/tutorials/advanced.rst](docs/tutorials/advanced.rst)
- [docs/tutorials/basics.rst](docs/tutorials/basics.rst)
- [docs/tutorials/basics/data-loading-pipeline.ipynb](docs/tutorials/basics/data-loading-pipeline.ipynb)
- [docs/tutorials/nn.rst](docs/tutorials/nn.rst)
- [docs/tutorials/nn/neural-network-adapters.ipynb](docs/tutorials/nn/neural-network-adapters.ipynb)
- [docs/tutorials/preprocessing.rst](docs/tutorials/preprocessing.rst)
- [docs/tutorials/tasks.rst](docs/tutorials/tasks.rst)
- [docs/tutorials/tasks/asr-metrics.ipynb](docs/tutorials/tasks/asr-metrics.ipynb)
- [docs/tutorials/tasks/forced-alignment.ipynb](docs/tutorials/tasks/forced-alignment.ipynb)
- [docs/tutorials/tasks/source-separation.ipynb](docs/tutorials/tasks/source-separation.ipynb)
- [docs/tutorials/tasks/voice-activity-detection.ipynb](docs/tutorials/tasks/voice-activity-detection.ipynb)
- [recipes/Voicebank/enhance/SGMSE/README.md](recipes/Voicebank/enhance/SGMSE/README.md)
- [recipes/Voicebank/enhance/SGMSE/enhance.py](recipes/Voicebank/enhance/SGMSE/enhance.py)
- [recipes/Voicebank/enhance/SGMSE/extra_requirements.txt](recipes/Voicebank/enhance/SGMSE/extra_requirements.txt)
- [recipes/Voicebank/enhance/SGMSE/hparams.yaml](recipes/Voicebank/enhance/SGMSE/hparams.yaml)
- [recipes/Voicebank/enhance/SGMSE/train.py](recipes/Voicebank/enhance/SGMSE/train.py)
- [recipes/Voicebank/enhance/SGMSE/voicebank_prepare.py](recipes/Voicebank/enhance/SGMSE/voicebank_prepare.py)
- [recipes/Voicebank/voicebank_prepare.py](recipes/Voicebank/voicebank_prepare.py)
- [speechbrain/__init__.py](speechbrain/__init__.py)
- [speechbrain/inference/enhancement.py](speechbrain/inference/enhancement.py)
- [speechbrain/integrations/hdf5/README.md](speechbrain/integrations/hdf5/README.md)
- [speechbrain/integrations/hdf5/__init__.py](speechbrain/integrations/hdf5/__init__.py)
- [speechbrain/integrations/hdf5/cached_item.py](speechbrain/integrations/hdf5/cached_item.py)
- [speechbrain/integrations/k2_fsa/align.py](speechbrain/integrations/k2_fsa/align.py)
- [speechbrain/integrations/models/README.md](speechbrain/integrations/models/README.md)
- [speechbrain/integrations/models/sgmse_plus.py](speechbrain/integrations/models/sgmse_plus.py)
- [speechbrain/integrations/numba/README.md](speechbrain/integrations/numba/README.md)
- [speechbrain/integrations/numba/__init__.py](speechbrain/integrations/numba/__init__.py)
- [speechbrain/integrations/numba/transducer_loss.py](speechbrain/integrations/numba/transducer_loss.py)
- [speechbrain/integrations/tests/test_cached_item.py](speechbrain/integrations/tests/test_cached_item.py)
- [speechbrain/nnet/loss/__init__.py](speechbrain/nnet/loss/__init__.py)
- [speechbrain/utils/data_pipeline.py](speechbrain/utils/data_pipeline.py)
- [speechbrain/utils/depgraph.py](speechbrain/utils/depgraph.py)
- [templates/hyperparameter_optimization_speaker_id/train.yaml](templates/hyperparameter_optimization_speaker_id/train.yaml)
- [templates/speaker_id/train.py](templates/speaker_id/train.py)
- [templates/speaker_id/train.yaml](templates/speaker_id/train.yaml)
- [tests/.run-doctests.sh](tests/.run-doctests.sh)
- [tests/recipes/Voicebank.csv](tests/recipes/Voicebank.csv)
- [tests/unittests/test_data_pipeline.py](tests/unittests/test_data_pipeline.py)
- [tests/unittests/test_dependency_graph.py](tests/unittests/test_dependency_graph.py)

</details>



## Purpose and Scope

This page documents the third-party and optional-dependency integrations housed under `speechbrain/integrations/`. It covers the `k2` finite-state automata (FSA) graph compiler, lattice decoding, and lexicon utilities (`speechbrain/integrations/k2_fsa/`), Numba-accelerated transducer loss functions (`speechbrain/integrations/numba/`), HDF5-backed cached data items (`speechbrain/integrations/hdf5/`), advanced natural language processing evaluation metrics (`BLEU`, `BERTScore`, `SemDist`, `bgeM3`), and Score-Based Generative Models for Speech Enhancement (`SGMSE`) (`speechbrain/integrations/models/`). 

These integrations provide specialized, high-performance routines that require optional external packages (such as `k2`, `numba`, `h5py`, or `transformers`).

---

## 1. k2 FSA Graph Compiler, Lattice Decoding, and Lexicon

The `speechbrain/integrations/k2_fsa/` package integrates the `k2` library into SpeechBrain workflows. It enables advanced speech recognition features such as graph compilation, on-the-fly decoding graph creation, lexicon compilation, lattice operations, and forced alignment.

### Key Modules and Functions
* **`speechbrain/integrations/k2_fsa/align.py`**: Provides utilities for performing forced alignment using `k2` and a pretrained CTC-based acoustic model. It maps transcript tokens and CTC posteriors onto an FSA representation to compute exact time boundaries.

```mermaid
graph TD
    sub0["Natural Language Space"] --> |"Forced Alignment & Decoding"| sub1["Code Entity Space"]
    sub1 --> A["CTC Posteriors Tensor"]
    sub1 --> B["Token Transcript / Lexicon"]
    A --> C["speechbrain/integrations/k2_fsa/align.py"]
    B --> C
    C --> D["k2 FSA Graph Compiler"]
    D --> E["Lattice Decoding / Token Timings"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `speechbrain/integrations/k2_fsa/align.py`*, `[conftest.py:13-23]()`, `[speechbrain/__init__.py:30-36]()`

---

## 2. Numba-Accelerated Transducer Loss

SpeechBrain provides a high-performance implementation of the Recurrent Neural Network Transducer (RNN-T) loss function accelerated via `numba`.

### Implementation and Redirects
* **Module Path**: `speechbrain/integrations/numba/transducer_loss.py`
* **Deprecation Fallback**: For backward compatibility with SpeechBrain 1.0, importing from `speechbrain.nnet.loss.transducer_loss` automatically triggers a redirect to `speechbrain.integrations.numba.transducer_loss`, raising an informative `ImportError` if `numba` is missing.

```mermaid
graph TD
    sub0["Natural Language Space"] --> |"RNN-T Loss Computation"| sub1["Code Entity Space"]
    sub1 --> F["Log-Probabilities & Alignments"]
    F --> G["speechbrain/integrations/numba/transducer_loss.py"]
    G --> H["Numba JIT Compiled Forward-Backward"]
    H --> I["Scalar Transducer Loss Tensor"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `speechbrain/integrations/numba/transducer_loss.py`*, `[speechbrain/__init__.py:58-66]()`

---

## 3. HDF5 Cached Items for Fast I/O

To accelerate data loading for resource-intensive features or embeddings, SpeechBrain provides HDF5-backed caching utilities in `speechbrain/integrations/hdf5/cached_item.py`.

### Key Classes
* **`CachedHDF5DynamicItem`**: A dynamic pipeline item that reads pre-computed tensors or arrays directly from an HDF5 archive during dataset iteration, bypassing expensive on-the-fly feature extraction (e.g., filterbanks or speaker embeddings).

```mermaid
graph TD
    sub0["Natural Language Space"] --> |"Fast Feature/Embedding Caching"| sub1["Code Entity Space"]
    sub1 --> J["Dynamic Dataset Pipeline"]
    J --> K["speechbrain/integrations/hdf5/cached_item.py : CachedHDF5DynamicItem"]
    K --> L["HDF5 Archive on Disk (.h5)"]
    L --> M["Cached Tensors Loaded to Memory"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `speechbrain/integrations/hdf5/cached_item.py`*, `[templates/speaker_id/train.py:35-37]()`

---

## 4. Advanced NLP Metrics

SpeechBrain includes specialized wrappers for natural language evaluation metrics beyond standard Word Error Rate (WER) and Character Error Rate (CER), enabling semantic and string-level evaluation for text generation, speech translation, and ASR.

### Supported Metrics
* **`BLEU`**: Standard n-gram overlap evaluation metric for machine translation and sequence generation tasks.
* **`BERTScore`**: Contextual embedding-based similarity metric using pretrained Transformer representations.
* **`SemDist`**: Semantic distance metric measuring distance between reference and hypothesis text embeddings to correlate better with human perception.
* **`bgeM3`**: Embedding integration leveraging the BGE-M3 model for dense, sparse, and multi-vector semantic matching.

*Sources: `conftest.py:13-23`*, `[speechbrain/__init__.py:30-36]()`

---

## 5. Score-Based Generative Models for Speech Enhancement (SGMSE)

The `speechbrain/integrations/models/sgmse_plus.py` module integrates Score-Based Generative Models for SGMSE (Score-Based Generative Modeling for Stochastic Speech Enhancement). These models frame speech enhancement as a reverse stochastic differential equation (SDE) or score matching problem in complex STFT space.

### Key Components
* **`sgmse_plus.py`**: Defines score network architectures and integration helpers tailored for Voicebank-DEMAND and similar enhancement recipes.

*Sources: `speechbrain/integrations/models/sgmse_plus.py`*, `[recipes/Voicebank/enhance/SGMSE/train.py]()`

---

# Page: Recipes and Applications

# Recipes and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PERFORMANCE.md](PERFORMANCE.md)
- [README.md](README.md)
- [recipes/AISHELL-1/ASR/transformer/README.md](recipes/AISHELL-1/ASR/transformer/README.md)
- [recipes/CommonVoice/ASR/CTC/README.md](recipes/CommonVoice/ASR/CTC/README.md)
- [recipes/CommonVoice/ASR/seq2seq/README.md](recipes/CommonVoice/ASR/seq2seq/README.md)
- [recipes/CommonVoice/ASR/transducer/README.md](recipes/CommonVoice/ASR/transducer/README.md)
- [recipes/CommonVoice/ASR/transformer/README.md](recipes/CommonVoice/ASR/transformer/README.md)
- [recipes/CommonVoice/ASR/transformer/train_with_whisper.py](recipes/CommonVoice/ASR/transformer/train_with_whisper.py)
- [recipes/LibriSpeech/ASR/transducer/README.md](recipes/LibriSpeech/ASR/transducer/README.md)
- [recipes/TIMIT/ASR/CTC/README.md](recipes/TIMIT/ASR/CTC/README.md)
- [recipes/TIMIT/ASR/seq2seq/README.md](recipes/TIMIT/ASR/seq2seq/README.md)
- [recipes/TIMIT/ASR/transducer/README.md](recipes/TIMIT/ASR/transducer/README.md)
- [recipes/TIMIT/Alignment/README.md](recipes/TIMIT/Alignment/README.md)
- [recipes/WHAMandWHAMR/enhancement/README.md](recipes/WHAMandWHAMR/enhancement/README.md)

</details>



This page serves as the parent overview for SpeechBrain's recipe system and example applications. SpeechBrain provides over 200 competitive training recipes across more than 40 datasets and 20 conversational AI tasks, uniting data preparation scripts, hyperparameter files (`hyperpyyaml`), and training orchestration logic [README.md:32-46](). 

As a parent page, this section introduces the high-level architecture of the recipe ecosystem and provides entry points into task-specific child pages.

Sources: [README.md:32-46]()

---

## Overview of the Recipe Ecosystem

The SpeechBrain recipe framework bridges natural language experiment goals and concrete execution code through a consistent three-level directory hierarchy (`dataset/task/method`) [README.md:32-46](). Every experiment is driven by a unified command-line invocation pointing to a YAML configuration file managed by `hyperpyyaml` [README.md:38-43]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS1[""LibriSpeech ASR Transformer Experiment""]
        NS2[""VoxCeleb Speaker Verification""]
        NS3[""WSJ0Mix Speech Separation""]
    end
    
    subgraph "CodeEntitySpace"
        CE1[""recipes/LibriSpeech/ASR/transformer/train.py""]
        CE2[""recipes/VoxCeleb/SpeakerRec/hparams/train_ecapa_tdnn.yaml""]
        CE3[""speechbrain.core.Brain""]
        CE4[""speechbrain.utils.parameter_transfer.Pretrainer""]
    end
    
    NS1 --> CE1
    NS2 --> CE2
    CE1 --> CE3
    CE2 --> CE4
```
**Diagram 1: Bridging Experiment Descriptions to Code Entities**

Sources: [README.md:38-43](), [README.md:127-133]()

---

## 9.1 Recipe System Structure

The recipe system standardizes experiment structures into modular components: data preparation scripts (`*_prepare.py`), training scripts (`train.py`), and hyperparameter configuration files (`*.yaml`) [README.md:38-43](). These files integrate tightly with `DynamicItemDataset` for pipeline-based data loading and the `Brain` class for managing training loops, logging, and distributed execution.

For detailed information on recipe organization, YAML configuration mechanics, data preparation utilities, and performance tracking, see [Recipe System Structure](#9.1).

Sources: [README.md:38-46](), [recipes/CommonVoice/ASR/transformer/train_with_whisper.py:161-170]()

---

## 9.2 ASR Recipes

SpeechBrain offers a comprehensive survey of Automatic Speech Recognition (ASR) recipes spanning major benchmarks such as LibriSpeech, CommonVoice, AISHELL-1, GigaSpeech, Switchboard, and TIMIT [README.md:32-36](). These recipes cover Connectionist Temporal Classification (CTC), sequence-to-sequence attention models, RNN-Transducers, Transformer/Conformer architectures, and fine-tuning pipelines for self-supervised models like Wav2Vec2, HuBERT, WavLM, and Whisper [README.md:32-36]().

```mermaid
graph TB
    subgraph "ASREcosystem"
        A1[""CommonVoice ASRExperiment""]
        A2[""LibriSpeech TransducerRecipe""]
    end
    
    subgraph "ASRCodeEntities"
        B1[""speechbrain.inference.EncoderDecoderASR""]
        B2[""speechbrain.inference.ASR.StreamingASR""]
        B3[""ASR(sb.Brain)""]
    end
    
    A1 --> B3
    A2 --> B2
    B3 --> B1
```
**Diagram 2: ASR Tasks to Inference Classes**

For detailed exploration of ASR model configurations, decoding strategies, and results across datasets, see [ASR Recipes](#9.2).

Sources: [README.md:32-36](), [recipes/CommonVoice/ASR/transformer/train_with_whisper.py:30-66](), [recipes/LibriSpeech/ASR/transducer/README.md:62-72]()

---

## 9.3 Speech Separation and Enhancement

Speech separation and enhancement recipes implement advanced neural architectures for monaural and multi-microphone tasks. Supported datasets include WSJ0Mix, WHAM/WHAMR, LibriMix, Aishell1Mix, and Binaural datasets [PERFORMANCE.md:16-37](). The underlying models feature dual-path processing blocks, SepFormer, ConvTasNet, and DPRNN, alongside dynamic mixing utilities and Voicebank enhancement pipelines [recipes/WHAMandWHAMR/enhancement/README.md:4-41]().

For detailed documentation on separation models, loss functions like Scale-Invariant Source-to-Noise Ratio (SI-SNR) with Permutation Invariant Training (PIT), and dereverberation recipes, see [Speech Separation and Enhancement](#9.3).

Sources: [PERFORMANCE.md:16-37](), [recipes/WHAMandWHAMR/enhancement/README.md:4-41]()

---

## 9.4 Text-to-Speech and Vocoders

The Text-to-Speech (TTS) and vocoder module provides pipelines for generating waveform audio from text sequences. It encompasses architectures such as Tacotron2, Multi-Speaker Tacotron2, FastSpeech2, DiffWave diffusion models, and HiFi-GAN vocoders, supported by text processing utilities (`text_to_sequence`), Grapheme-to-Phoneme (G2P) models, and benchmark recipes on LJSpeech and LibriTTS.

For detailed instructions on acoustic model training, duration predictors, vocoder distillation, and inference pipelines, see [Text-to-Speech and Vocoders](#9.4).

Sources: [README.md:26-26]()

---

## 9.5 Speaker Recognition and Diarization

Speaker recognition recipes implement robust embedding extractors such as ECAPA-TDNN, x-vectors, ResNet, and PLDA scoring backends evaluated on VoxCeleb verification benchmarks [PERFORMANCE.md:54](). For speaker diarization, SpeechBrain provides the AMI pipeline combining acoustic embeddings with clustering backends (e.g., spectral clustering) and Diarization Error Rate (DER) evaluation [PERFORMANCE.md:54]().

For detailed configuration guides on speaker verification, embedding extraction, and diarization scoring systems, see [Speaker Recognition and Diarization](#9.5).

Sources: [PERFORMANCE.md:54]()

---

## 9.6 Classification, SLU and Translation Tasks

SpeechBrain extends beyond traditional ASR and enhancement into broad conversational AI tasks. This includes language identification (CommonLanguage, VoxLingua107), emotion recognition (IEMOCAP), sound classification (ESC50, UrbanSound8k, Google Speech Commands, SEP-28k), Spoken Language Understanding (SLURP, MEDIA, fluent-speech-commands), Voice Activity Detection (LibriParty), and end-to-end speech translation (Fisher-Callhome, IWSLT22, CoVoST, CVSS) [PERFORMANCE.md:41-55]().

For detailed coverage of classification networks, SLU pipelines, interpretability tools (L2I/PIQ), and translation setups, see [Classification, SLU and Translation Tasks](#9.6).

Sources: [PERFORMANCE.md:41-55]()

---

# Page: Recipe System Structure

# Recipe System Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PERFORMANCE.md](PERFORMANCE.md)
- [README.md](README.md)
- [docs/experiment.md](docs/experiment.md)
- [pytest.ini](pytest.ini)
- [recipes/AISHELL-1/Tokenizer/README.md](recipes/AISHELL-1/Tokenizer/README.md)
- [recipes/Loquacious/loquacious_set_prepare.py](recipes/Loquacious/loquacious_set_prepare.py)
- [recipes/PeoplesSpeech/ASR/transformer/README.md](recipes/PeoplesSpeech/ASR/transformer/README.md)
- [recipes/PeoplesSpeech/ASR/transformer/extra_requirements.txt](recipes/PeoplesSpeech/ASR/transformer/extra_requirements.txt)
- [recipes/PeoplesSpeech/ASR/transformer/hparams/conformer_large.yaml](recipes/PeoplesSpeech/ASR/transformer/hparams/conformer_large.yaml)
- [recipes/PeoplesSpeech/ASR/transformer/peoples_speech_prepare.py](recipes/PeoplesSpeech/ASR/transformer/peoples_speech_prepare.py)
- [recipes/PeoplesSpeech/ASR/transformer/train.py](recipes/PeoplesSpeech/ASR/transformer/train.py)
- [recipes/PeoplesSpeech/peoples_speech_prepare.py](recipes/PeoplesSpeech/peoples_speech_prepare.py)
- [speechbrain/utils/hpopt.py](speechbrain/utils/hpopt.py)
- [speechbrain/utils/parallel.py](speechbrain/utils/parallel.py)
- [templates/enhancement/README.md](templates/enhancement/README.md)
- [templates/enhancement/custom_model.py](templates/enhancement/custom_model.py)
- [templates/enhancement/enhance_file.py](templates/enhancement/enhance_file.py)
- [templates/enhancement/inference.yaml](templates/enhancement/inference.yaml)
- [templates/enhancement/train.py](templates/enhancement/train.py)
- [templates/enhancement/train.yaml](templates/enhancement/train.yaml)
- [templates/hyperparameter_optimization_speaker_id/README.md](templates/hyperparameter_optimization_speaker_id/README.md)
- [templates/hyperparameter_optimization_speaker_id/train.py](templates/hyperparameter_optimization_speaker_id/train.py)
- [templates/speech_recognition/ASR/train.py](templates/speech_recognition/ASR/train.py)
- [templates/speech_recognition/ASR/train.yaml](templates/speech_recognition/ASR/train.yaml)
- [templates/speech_recognition/LM/RNNLM.yaml](templates/speech_recognition/LM/RNNLM.yaml)
- [templates/speech_recognition/LM/custom_model.py](templates/speech_recognition/LM/custom_model.py)
- [templates/speech_recognition/LM/train.py](templates/speech_recognition/LM/train.py)
- [templates/speech_recognition/README.md](templates/speech_recognition/README.md)
- [templates/speech_recognition/mini_librispeech_prepare.py](templates/speech_recognition/mini_librispeech_prepare.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/ASR.yaml](tests/templates/fetching_ddp_dynbatch_finetuning/ASR.yaml)
- [tests/unittests/test_parallel.py](tests/unittests/test_parallel.py)

</details>



## Purpose and Scope

This document explains SpeechBrain's recipe system: how recipes are organized into a three-level hierarchy (`dataset/task/method`), how experiments are configured using extended YAML files (`HyperPyYAML`) via `load_hyperpyyaml()` [docs/experiment.md:16-19](), how data preparation scripts utilize parallel processing utilities (`parallel_map`, `get_available_cpu_count`) [docs/experiment.md:131-140](), and how empirical performance is tracked across over 200 pre-configured training experiments spanning 40+ datasets and 20+ tasks [README.md:32-34](). For information on the core training infrastructure (`sb.Brain`, checkpointing, pretraining) that recipes build upon, see [Core Training Framework](#2).

Sources: [README.md:32-46](), [docs/experiment.md:16-19](), [docs/experiment.md:131-140]()

---

## Three-Level Directory Organization

### Hierarchy Structure

SpeechBrain organizes all recipes using a consistent three-level directory structure: `recipes/<dataset>/<task>/<method>/`. This standardized design simplifies codebase navigation and encourages knowledge transfer across similar conversational AI tasks [README.md:44]().

```mermaid
graph TB
    subgraph "Level 1: Dataset Workspace"
        RecipeRoot["recipes/"]
        RecipeRoot --> LibriSpeech["LibriSpeech/"]
        RecipeRoot --> CommonVoice["CommonVoice/"]
        RecipeRoot --> VoxCeleb["VoxCeleb/"]
        RecipeRoot --> WSJ0Mix["WSJ0Mix/"]
    end
    
    subgraph "Level 2: Task Domain"
        LibriSpeech --> ASR1["ASR/"]
        LibriSpeech --> LM["LM/"]
        CommonVoice --> ASR2["ASR/"]
        VoxCeleb --> SpeakerRec["SpeakerRec/"]
        WSJ0Mix --> Separation["separation/"]
    end
    
    subgraph "Level 3: Method / Architecture"
        ASR1 --> Transformer["transformer/"]
        ASR1 --> CTC["CTC/"]
        ASR1 --> Seq2Seq["seq2seq/"]
        Separation --> SepFormer["sepformer/"]
        Separation --> ConvTasNet["convtasnet/"]
    end
    
    subgraph "Code Entities in Recipe Directory"
        Transformer --> TrainScript["train.py"]
        Transformer --> HParamsDir["hparams/train.yaml"]
        Transformer --> PrepScript["*prepare.py"]
        Transformer --> ExtraUtils["extra_utils.py"]
    end
```

**Sources:** [README.md:32-44](), [PERFORMANCE.md:1-454]()

### Task Categories

The following table summarizes primary task categories and representative datasets supported within the recipe ecosystem:

| Task Category | Example Datasets | Common Methods / Architectures |
|--------------|------------------|--------------------------------|
| **Speech Recognition (ASR)** | LibriSpeech, CommonVoice, AISHELL-1, Switchboard | CTC, Seq2Seq, Transformer, Transducer, Whisper/Wav2Vec2 Fine-tuning [README.md:35-36]() |
| **Speaker Recognition** | VoxCeleb | ECAPA-TDNN, X-vectors, ResNet [PERFORMANCE.md:54](), [templates/hyperparameter_optimization_speaker_id/train.py:15-16]() |
| **Speech Separation** | WSJ0Mix, LibriMix, WHAM/WHAMR | SepFormer, ConvTasNet [PERFORMANCE.md:22-37]() |
| **Speech Enhancement** | Voicebank-DEMAND, DNS | Spectral Masking, MetricGAN, SEGAN [templates/enhancement/train.py:35-73]() |
| **Spoken Language Understanding** | SLURP, MEDIA | Direct classification / Decoder-based mapping |
| **Speaker Diarization** | AMI | Embedding extraction + clustering (RTTM evaluation) |
| **Language Modeling** | LibriSpeech, CommonVoice | n-gram, RNNLM, TransformerLM [templates/speech_recognition/LM/custom_model.py:9-10]() |
| **Text-to-Speech** | LJSpeech, LibriTTS | Tacotron2, FastSpeech2, HiFi-GAN vocoders |

**Sources:** [README.md:16-36](), [PERFORMANCE.md:1-454]()

---

## YAML Configuration System (`HyperPyYAML`)

### Configuration Syntax and Features

SpeechBrain relies on an extended variant of YAML named `HyperPyYAML` [docs/experiment.md:16](). It allows parameter files to directly instantiate Python classes, call functions, and reference other keys using custom tags [docs/experiment.md:16-19]():
- `!new:module.ClassName`: Instantiates a Python class with indented keyword arguments [docs/experiment.md:38-46]().
- `!ref <key>`: Evaluates and references other fields defined within the YAML scope [docs/experiment.md:47-48]().
- `!apply:module.function`: Invokes a helper function (e.g., seeding via `speechbrain.utils.seed.seed_everything`) [templates/speech_recognition/ASR/train.yaml:14]().
- `!PLACEHOLDER`: Triggers an error during `load_hyperpyyaml()` if not overridden via command-line arguments [docs/experiment.md:49-51]().

```mermaid
graph TB
    subgraph "HyperPyYAML File Space"
        YAML["train.yaml"]
        YAML --> Seed["seed: 2602<br/>__set_seed: !apply:speechbrain.utils.seed_everything"]
        YAML --> Paths["output_folder: !ref results/CRDNN/<seed><br/>train_logger: !new:speechbrain.utils.train_logger.FileTrainLogger"]
        YAML --> Model["encoder: !new:speechbrain.lobes.models.transformer.Conformer<br/>    d_model: 256"]
    end
    
    subgraph "Python Execution Space"
        Loader["load_hyperpyyaml(hparams_file)"]
        Loader --> Instantiate["Instantiates objects & resolves !ref bindings"]
        Instantiate --> BrainInit["sb.Brain subclass initialization"]
    end
    
    YAML -->|Parsed by| Loader
```

**Sources:** [docs/experiment.md:14-53](), [templates/speech_recognition/ASR/train.yaml:12-60]()

### Security Warning
Because `HyperPyYAML` permits arbitrary Python code execution through its instantiation tags (`!new`, `!apply`), users should review untrusted experiment configuration files with the same caution applied to native Python scripts [docs/experiment.md:21-27]().

Sources: [docs/experiment.md:21-27]()

---

## Experiment Execution Flow and Data Preparation

### Execution Pattern

All training recipes are executed from their respective directories using the standard command structure:

```bash
python train.py hparams/train.yaml --data_folder /path/to/dataset
```

Command-line arguments automatically override corresponding entries in the YAML configuration file [docs/experiment.md:73-74]().

```mermaid
graph TB
    Start["python train.py hparams/train.yaml"] --> LoadYAML["load_hyperpyyaml()"]
    LoadYAML --> ExpDir["sb.core.create_experiment_directory()<br/>Creates output_folder & save/"]
    ExpDir --> CopyArtifacts["Copies train.py & train.yaml to save/"]
    CopyAsync --> PrepCheck{"Data Manifests Exist?"}
    PrepCheck -->|No| RunPrep["Run prepare.py / parallel_map()"]
    PrepCheck -->|Yes| BrainInst["Instantiate sb.Brain Subclass<br/>(e.g., ASR, SEBrain, SpkIdBrain)"]
    RunPrep --> BrainInst
    BrainInst --> Recover["Checkpointer.recover_if_possible()"]
    Recover --> Fit["Brain.fit(epoch_counter, train_data, valid_data)"]
    Fit --> End["Training Completed"]
```

**Sources:** [README.md:37-40](), [docs/experiment.md:11-12](), [templates/speech_recognition/ASR/train.py:59-116](), [templates/enhancement/train.py:32-143]()

### Parallel Data Preparation (`parallel_map`)
SpeechBrain data preparation scripts frequently leverage `parallel_map` from `speechbrain.utils.parallel` to accelerate preprocessing [docs/experiment.md:131-133](). The helper function `get_available_cpu_count()` automatically inspects the environment and respects CPU affinity limits (such as SLURM allocations and cgroup boundaries), or accepts manual overrides via the `SB_NUM_PROC` environment variable [speechbrain/utils/parallel.py:19-83]().

```mermaid
graph LR
    Sub["Data Preparation Script"] --> CPUCheck["speechbrain.utils.parallel.get_available_cpu_count()"]
    CPUCheck --> EnvCheck["Check SB_NUM_PROC env var"]
    CPUCheck --> Affinity["Check os.sched_getaffinity() / SLURM"]
    CPUCheck --> Fallback["Fallback to os.cpu_count()"]
    CPUCheck --> Map["parallel_map(fn, source, process_count)"]
    Map --> Workers["ProcessPoolExecutor Workers"]
```

**Sources:** [docs/experiment.md:131-140](), [speechbrain/utils/parallel.py:19-161]()

---

## Recipe Components & Logging

Each recipe directory follows a clean modular layout containing training scripts, hyperparameter files, optional preparation utilities, and metrics logging infrastructure.

### File Manifest
- `train.py`: Contains the `sb.Brain` subclass implementing `compute_forward()`, `compute_objectives()`, and stage hooks [templates/speech_recognition/ASR/train.py:59-116](), [templates/enhancement/train.py:32-143]().
- `hparams/*.yaml`: Encapsulates architecture definitions, optimization hyperparameters, and dataloader configurations [docs/experiment.md:16-19]().
- `prepare.py`: Downloads raw media, parses transcriptions, and generates CSV/JSON data manifests (`train.csv`, `valid.csv`, `test.csv`) containing utterance metadata (`ID`, `duration`, `wav`, `wrd`, `spk_id`) [templates/speech_recognition/ASR/train.yaml:47-51]().
- Train Logging: Utilizes `speechbrain.utils.train_logger.FileTrainLogger` to write structured training epochs and evaluation metrics to disk and standard output [templates/speech_recognition/ASR/train.yaml:57-60]().

Sources: [docs/experiment.md:11-12](), [templates/speech_recognition/ASR/train.yaml:47-60]()

---

## Performance Tracking and Hyperparameter Optimization

### Performance Reports (`PERFORMANCE.md`)
SpeechBrain maintains a centralized performance tracking ledger (`PERFORMANCE.md`) that links official recipe configurations directly to verified evaluation metrics, Dropbox checkpoints, and HuggingFace model hub repositories [PERFORMANCE.md:1-78]().

```mermaid
graph TB
    subgraph "Experiment Artifacts"
        Output["output_folder/"]
        Output --> Checkpoints["save/ checkpoints (Model, Optimizer, Scheduler)"]
        Output --> Logs["train_log.txt"]
    end
    
    subgraph "Sharing & Archival"
        Output --> Dropbox["Dropbox Checkpoints Repository"]
        Output --> HuggingFace["HuggingFace Model Hub<br/>(e.g., speechbrain/asr-conformer-...)"]
    end
    
    subgraph "Documentation Ledger"
        PerfFile["PERFORMANCE.md"]
        Dropbox --> PerfFile
        HuggingFace --> PerfFile
    end
```

**Sources:** [README.md:46-59](), [PERFORMANCE.md:1-78]()

### Hyperparameter Optimization (`hpopt`)
Recipes supporting hyperparameter optimization integrate with wrapper utilities in `speechbrain.utils.hpopt` [speechbrain/utils/hpopt.py:1-10](). These utilities support reporting objectives back to optimization frameworks such as Oríon via `OrionHyperparameterOptimizationReporter` or generic JSON streaming outputs via `GenericHyperparameterOptimizationReporter` [speechbrain/utils/hpopt.py:124-240]().

Sources: [speechbrain/utils/hpopt.py:1-240](), [templates/hyperparameter_optimization_speaker_id/train.py:1-43]()

---

# Page: ASR Recipes

# ASR Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/AISHELL-1/ASR/CTC/README.md](recipes/AISHELL-1/ASR/CTC/README.md)
- [recipes/AISHELL-1/ASR/CTC/hparams/train_with_wav2vec.yaml](recipes/AISHELL-1/ASR/CTC/hparams/train_with_wav2vec.yaml)
- [recipes/AISHELL-1/ASR/CTC/train_with_wav2vec.py](recipes/AISHELL-1/ASR/CTC/train_with_wav2vec.py)
- [recipes/AISHELL-1/ASR/seq2seq/README.md](recipes/AISHELL-1/ASR/seq2seq/README.md)
- [recipes/AISHELL-1/ASR/seq2seq/hparams/train.yaml](recipes/AISHELL-1/ASR/seq2seq/hparams/train.yaml)
- [recipes/AISHELL-1/ASR/seq2seq/train.py](recipes/AISHELL-1/ASR/seq2seq/train.py)
- [recipes/AISHELL-1/ASR/transformer/hparams/train_ASR_transformer.yaml](recipes/AISHELL-1/ASR/transformer/hparams/train_ASR_transformer.yaml)
- [recipes/AISHELL-1/ASR/transformer/hparams/train_ASR_transformer_with_wav2vect.yaml](recipes/AISHELL-1/ASR/transformer/hparams/train_ASR_transformer_with_wav2vect.yaml)
- [recipes/AISHELL-1/ASR/transformer/train.py](recipes/AISHELL-1/ASR/transformer/train.py)
- [recipes/AISHELL-1/ASR/transformer/train_with_wav2vect.py](recipes/AISHELL-1/ASR/transformer/train_with_wav2vect.py)
- [recipes/AISHELL-1/Tokenizer/hparams/tokenizer_bpe5000.yaml](recipes/AISHELL-1/Tokenizer/hparams/tokenizer_bpe5000.yaml)
- [recipes/AISHELL-1/Tokenizer/hparams/train_transformer_tokenizer_bpe5000.yaml](recipes/AISHELL-1/Tokenizer/hparams/train_transformer_tokenizer_bpe5000.yaml)
- [recipes/AISHELL-1/Tokenizer/train.py](recipes/AISHELL-1/Tokenizer/train.py)
- [recipes/AISHELL-1/aishell_prepare.py](recipes/AISHELL-1/aishell_prepare.py)
- [recipes/CVSS/S2ST/extract_code.py](recipes/CVSS/S2ST/extract_code.py)
- [recipes/CommonVoice/ASR/CTC/hparams/train_ar_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_ar_with_wav2vec.yaml)
- [recipes/CommonVoice/ASR/CTC/hparams/train_de_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_de_with_wav2vec.yaml)
- [recipes/CommonVoice/ASR/CTC/hparams/train_en_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_en_with_wav2vec.yaml)
- [recipes/CommonVoice/ASR/CTC/hparams/train_es_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_es_with_wav2vec.yaml)
- [recipes/CommonVoice/ASR/CTC/hparams/train_fr_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_fr_with_wav2vec.yaml)
- [recipes/CommonVoice/ASR/CTC/hparams/train_it_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_it_with_wav2vec.yaml)
- [recipes/CommonVoice/ASR/CTC/hparams/train_pt_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_pt_with_wav2vec.yaml)
- [recipes/CommonVoice/ASR/CTC/hparams/train_rw_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_rw_with_wav2vec.yaml)
- [recipes/CommonVoice/ASR/CTC/hparams/train_zh-CN_with_wav2vec.yaml](recipes/CommonVoice/ASR/CTC/hparams/train_zh-CN_with_wav2vec.yaml)
- [recipes/DVoice/ASR/CTC/README.md](recipes/DVoice/ASR/CTC/README.md)
- [recipes/DVoice/ASR/CTC/dvoice_prepare.py](recipes/DVoice/ASR/CTC/dvoice_prepare.py)
- [recipes/DVoice/ASR/CTC/hparams/train_amh_with_wav2vec.yaml](recipes/DVoice/ASR/CTC/hparams/train_amh_with_wav2vec.yaml)
- [recipes/DVoice/ASR/CTC/hparams/train_dar_with_wav2vec.yaml](recipes/DVoice/ASR/CTC/hparams/train_dar_with_wav2vec.yaml)
- [recipes/DVoice/ASR/CTC/hparams/train_fon_with_wav2vec.yaml](recipes/DVoice/ASR/CTC/hparams/train_fon_with_wav2vec.yaml)
- [recipes/DVoice/ASR/CTC/hparams/train_multi_with_wav2vec.yaml](recipes/DVoice/ASR/CTC/hparams/train_multi_with_wav2vec.yaml)
- [recipes/DVoice/ASR/CTC/hparams/train_sw_with_wav2vec.yaml](recipes/DVoice/ASR/CTC/hparams/train_sw_with_wav2vec.yaml)
- [recipes/DVoice/ASR/CTC/hparams/train_wol_with_wav2vec.yaml](recipes/DVoice/ASR/CTC/hparams/train_wol_with_wav2vec.yaml)
- [recipes/DVoice/dvoice_prepare.py](recipes/DVoice/dvoice_prepare.py)
- [recipes/GigaSpeech/ASR/CTC/README.md](recipes/GigaSpeech/ASR/CTC/README.md)
- [recipes/GigaSpeech/ASR/CTC/dataset.py](recipes/GigaSpeech/ASR/CTC/dataset.py)
- [recipes/GigaSpeech/ASR/CTC/extra_requirements.txt](recipes/GigaSpeech/ASR/CTC/extra_requirements.txt)
- [recipes/GigaSpeech/ASR/CTC/gigaspeech_prepare.py](recipes/GigaSpeech/ASR/CTC/gigaspeech_prepare.py)
- [recipes/GigaSpeech/ASR/CTC/hparams/train_hf_wavlm.yaml](recipes/GigaSpeech/ASR/CTC/hparams/train_hf_wavlm.yaml)
- [recipes/GigaSpeech/ASR/CTC/train_with_wavlm.py](recipes/GigaSpeech/ASR/CTC/train_with_wavlm.py)
- [recipes/GigaSpeech/ASR/transducer/README.md](recipes/GigaSpeech/ASR/transducer/README.md)
- [recipes/GigaSpeech/ASR/transducer/dataset.py](recipes/GigaSpeech/ASR/transducer/dataset.py)
- [recipes/GigaSpeech/ASR/transducer/extra_requirements.txt](recipes/GigaSpeech/ASR/transducer/extra_requirements.txt)
- [recipes/GigaSpeech/ASR/transducer/gigaspeech_prepare.py](recipes/GigaSpeech/ASR/transducer/gigaspeech_prepare.py)
- [recipes/GigaSpeech/ASR/transducer/hparams/conformer_transducer.yaml](recipes/GigaSpeech/ASR/transducer/hparams/conformer_transducer.yaml)
- [recipes/GigaSpeech/ASR/transducer/train.py](recipes/GigaSpeech/ASR/transducer/train.py)
- [recipes/GigaSpeech/README.md](recipes/GigaSpeech/README.md)
- [recipes/GigaSpeech/dataset.py](recipes/GigaSpeech/dataset.py)
- [recipes/GigaSpeech/gigaspeech_prepare.py](recipes/GigaSpeech/gigaspeech_prepare.py)
- [recipes/IWSLT22_lowresource/prepare_iwslt22.py](recipes/IWSLT22_lowresource/prepare_iwslt22.py)
- [recipes/LibriSpeech/ASR/CTC/README.md](recipes/LibriSpeech/ASR/CTC/README.md)
- [recipes/LibriSpeech/ASR/CTC/hparams/downsampled/train_hf_wavlm_average_downsampling.yaml](recipes/LibriSpeech/ASR/CTC/hparams/downsampled/train_hf_wavlm_average_downsampling.yaml)
- [recipes/LibriSpeech/ASR/CTC/hparams/downsampled/train_hf_wavlm_conv_downsampling.yaml](recipes/LibriSpeech/ASR/CTC/hparams/downsampled/train_hf_wavlm_conv_downsampling.yaml)
- [recipes/LibriSpeech/ASR/CTC/hparams/downsampled/train_hf_wavlm_signal_downsampling.yaml](recipes/LibriSpeech/ASR/CTC/hparams/downsampled/train_hf_wavlm_signal_downsampling.yaml)
- [recipes/LibriSpeech/ASR/CTC/hparams/train_hf_wav2vec.yaml](recipes/LibriSpeech/ASR/CTC/hparams/train_hf_wav2vec.yaml)
- [recipes/LibriSpeech/ASR/CTC/hparams/train_hf_whisper_encoder.yaml](recipes/LibriSpeech/ASR/CTC/hparams/train_hf_whisper_encoder.yaml)
- [recipes/LibriSpeech/ASR/CTC/hparams/train_sb_wav2vec.yaml](recipes/LibriSpeech/ASR/CTC/hparams/train_sb_wav2vec.yaml)
- [recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py](recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py)
- [recipes/LibriSpeech/ASR/CTC/train_with_whisper.py](recipes/LibriSpeech/ASR/CTC/train_with_whisper.py)
- [recipes/LibriSpeech/ASR/seq2seq/README.md](recipes/LibriSpeech/ASR/seq2seq/README.md)
- [recipes/LibriSpeech/ASR/seq2seq/hparams/train_BPE_1000.yaml](recipes/LibriSpeech/ASR/seq2seq/hparams/train_BPE_1000.yaml)
- [recipes/LibriSpeech/ASR/seq2seq/hparams/train_BPE_5000.yaml](recipes/LibriSpeech/ASR/seq2seq/hparams/train_BPE_5000.yaml)
- [recipes/LibriSpeech/ASR/seq2seq/train.py](recipes/LibriSpeech/ASR/seq2seq/train.py)
- [recipes/LibriSpeech/ASR/transducer/hparams/conformer_transducer.yaml](recipes/LibriSpeech/ASR/transducer/hparams/conformer_transducer.yaml)
- [recipes/LibriSpeech/ASR/transducer/train.py](recipes/LibriSpeech/ASR/transducer/train.py)
- [recipes/LibriSpeech/ASR/transformer/hparams/branchformer_large.yaml](recipes/LibriSpeech/ASR/transformer/hparams/branchformer_large.yaml)
- [recipes/LibriSpeech/ASR/transformer/hparams/conformer_large.yaml](recipes/LibriSpeech/ASR/transformer/hparams/conformer_large.yaml)
- [recipes/LibriSpeech/ASR/transformer/hparams/conformer_small.yaml](recipes/LibriSpeech/ASR/transformer/hparams/conformer_small.yaml)
- [recipes/LibriSpeech/ASR/transformer/hparams/train_hf_whisper.yaml](recipes/LibriSpeech/ASR/transformer/hparams/train_hf_whisper.yaml)
- [recipes/LibriSpeech/ASR/transformer/hparams/transformer.yaml](recipes/LibriSpeech/ASR/transformer/hparams/transformer.yaml)
- [recipes/LibriSpeech/ASR/transformer/train.py](recipes/LibriSpeech/ASR/transformer/train.py)
- [recipes/LibriSpeech/ASR/transformer/train_with_whisper.py](recipes/LibriSpeech/ASR/transformer/train_with_whisper.py)
- [recipes/LibriSpeech/G2P/README.md](recipes/LibriSpeech/G2P/README.md)
- [recipes/LibriSpeech/LM/README.md](recipes/LibriSpeech/LM/README.md)
- [recipes/LibriSpeech/Tokenizer/README.md](recipes/LibriSpeech/Tokenizer/README.md)
- [recipes/LibriSpeech/Tokenizer/librispeech_prepare.py](recipes/LibriSpeech/Tokenizer/librispeech_prepare.py)
- [recipes/LibriSpeech/Tokenizer/train.py](recipes/LibriSpeech/Tokenizer/train.py)
- [recipes/LibriSpeech/self-supervised-learning/wav2vec2/README.md](recipes/LibriSpeech/self-supervised-learning/wav2vec2/README.md)
- [recipes/LibriSpeech/self-supervised-learning/wav2vec2/librispeech_prepare.py](recipes/LibriSpeech/self-supervised-learning/wav2vec2/librispeech_prepare.py)
- [recipes/SLURP/Tokenizer/train.py](recipes/SLURP/Tokenizer/train.py)
- [recipes/Switchboard/ASR/CTC/hparams/train_with_wav2vec.yaml](recipes/Switchboard/ASR/CTC/hparams/train_with_wav2vec.yaml)
- [recipes/Switchboard/ASR/CTC/train_with_wav2vec.py](recipes/Switchboard/ASR/CTC/train_with_wav2vec.py)
- [recipes/Switchboard/ASR/seq2seq/hparams/train_BPE_2000.yaml](recipes/Switchboard/ASR/seq2seq/hparams/train_BPE_2000.yaml)
- [recipes/Switchboard/ASR/seq2seq/train.py](recipes/Switchboard/ASR/seq2seq/train.py)
- [recipes/Switchboard/ASR/transformer/hparams/transformer.yaml](recipes/Switchboard/ASR/transformer/hparams/transformer.yaml)
- [recipes/Switchboard/ASR/transformer/hparams/transformer_finetuned_LM.yaml](recipes/Switchboard/ASR/transformer/hparams/transformer_finetuned_LM.yaml)
- [recipes/Switchboard/ASR/transformer/train.py](recipes/Switchboard/ASR/transformer/train.py)
- [recipes/Switchboard/LM/hparams/transformer_finetune.yaml](recipes/Switchboard/LM/hparams/transformer_finetune.yaml)
- [recipes/Switchboard/LM/train.py](recipes/Switchboard/LM/train.py)
- [recipes/Switchboard/Tokenizer/train.py](recipes/Switchboard/Tokenizer/train.py)
- [recipes/Switchboard/switchboard_prepare.py](recipes/Switchboard/switchboard_prepare.py)
- [recipes/TIMIT/ASR/CTC/hparams/train.yaml](recipes/TIMIT/ASR/CTC/hparams/train.yaml)
- [recipes/TIMIT/ASR/CTC/train.py](recipes/TIMIT/ASR/CTC/train.py)
- [recipes/TIMIT/ASR/seq2seq/hparams/train.yaml](recipes/TIMIT/ASR/seq2seq/hparams/train.yaml)
- [recipes/TIMIT/ASR/seq2seq/hparams/train_with_wav2vec2.yaml](recipes/TIMIT/ASR/seq2seq/hparams/train_with_wav2vec2.yaml)
- [recipes/TIMIT/ASR/seq2seq/train.py](recipes/TIMIT/ASR/seq2seq/train.py)
- [recipes/TIMIT/ASR/seq2seq/train_with_wav2vec2.py](recipes/TIMIT/ASR/seq2seq/train_with_wav2vec2.py)
- [recipes/TIMIT/ASR/transducer/hparams/train.yaml](recipes/TIMIT/ASR/transducer/hparams/train.yaml)
- [recipes/TIMIT/ASR/transducer/hparams/train_wav2vec.yaml](recipes/TIMIT/ASR/transducer/hparams/train_wav2vec.yaml)
- [recipes/TIMIT/ASR/transducer/train.py](recipes/TIMIT/ASR/transducer/train.py)
- [recipes/TIMIT/ASR/transducer/train_wav2vec.py](recipes/TIMIT/ASR/transducer/train_wav2vec.py)
- [recipes/fluent-speech-commands/Tokenizer/hparams/tokenizer_bpe51.yaml](recipes/fluent-speech-commands/Tokenizer/hparams/tokenizer_bpe51.yaml)
- [recipes/fluent-speech-commands/Tokenizer/train.py](recipes/fluent-speech-commands/Tokenizer/train.py)
- [tests/recipes/AISHELL-1.csv](tests/recipes/AISHELL-1.csv)
- [tests/recipes/BinauralWSJ0Mix.csv](tests/recipes/BinauralWSJ0Mix.csv)
- [tests/recipes/LibriMix.csv](tests/recipes/LibriMix.csv)

</details>



This page surveys Automatic Speech Recognition (ASR) recipes across SpeechBrain, covering major datasets (LibriSpeech, CommonVoice, AISHELL-1, GigaSpeech, Switchboard, TIMIT, DVoice) and modeling paradigms (CTC, Sequence-to-Sequence, Transducer, Transformer, Conformer, and self-supervised learning/Whisper fine-tuning variants).

---

## 1. Overview of SpeechBrain ASR Recipe Structure

SpeechBrain recipes follow a consistent structural template combining data preparation scripts, hyperparameter configuration files (`.yaml`), and main training scripts inheriting from `sb.core.Brain`. 

Key components across all ASR recipes include:
- **Data Preparation**: Scripts parsing corpus manifests into standardized CSV format containing unique utterances, absolute audio paths, durations, transcriptions, and speaker IDs.
- **HyperPyYAML Configuration**: YAML files defining models, optimizers, schedulers, augmentations, and data loaders using `hyperpyyaml`.
- **Training Brain Class**: Subclasses of `sb.core.Brain` implementing `compute_forward()` and `compute_objectives()`.

Sources: [recipes/LibriSpeech/ASR/transformer/train.py:51-172](), [recipes/LibriSpeech/ASR/transformer/hparams/transformer.yaml:1-202]()

---

## 2. LibriSpeech Reference Recipes

LibriSpeech (960 hours) serves as the primary benchmark corpus in SpeechBrain, supporting diverse architectural families.

### 2.1 Transformer and Conformer Recipes
The Transformer and Conformer recipes combine a convolutional frontend `ConvolutionFrontEnd` with encoder-decoder attention models. Training utilizes a multi-task objective combining CTC loss and sequence cross-entropy (KL-divergence label smoothing loss) with Byte Pairwise Encoding (BPE) or unigram tokens.

- **Files**: `recipes/LibriSpeech/ASR/transformer/train.py`, `recipes/LibriSpeech/ASR/transformer/hparams/transformer.yaml`, `recipes/LibriSpeech/ASR/transformer/hparams/conformer_small.yaml`
- **Forward & Loss Logic**: `ASR.compute_forward()` processes inputs through `compute_features`, feature normalization `InputNormalization`, CNN frontend, and `TransformerASR`. Joint outputs calculate `p_ctc` and `p_seq` [recipes/LibriSpeech/ASR/transformer/train.py:53-113](). `compute_objectives()` weights `loss_ctc` and `loss_seq` [recipes/LibriSpeech/ASR/transformer/train.py:115-171]().

Sources: [recipes/LibriSpeech/ASR/transformer/train.py:53-171](), [recipes/LibriSpeech/ASR/transformer/hparams/transformer.yaml:149-202](), [recipes/LibriSpeech/ASR/transformer/hparams/conformer_small.yaml:136-194]()

### 2.2 Sequence-to-Sequence and Transducer Recipes
Sequence-to-sequence recipes use CRDNN or RNN encoders coupled with recurrent decoders (GRU/LSTM). Transducer recipes employ Conformer encoders coupled with LSTM decoders and a joint network `Tjoint`, optimized via RNN-Transducer loss.

- **Files**: `recipes/LibriSpeech/ASR/seq2seq/train.py`, `recipes/LibriSpeech/ASR/transducer/train.py`, `recipes/LibriSpeech/ASR/transducer/hparams/conformer_transducer.yaml`
- **Streaming & Dynamic Chunk Training**: Transducer models support `DynChunkTrainConfigRandomSampler` for streaming and dynamic chunk-wise attention masking [recipes/LibriSpeech/ASR/transducer/hparams/conformer_transducer.yaml:75-96]().

Sources: [recipes/LibriSpeech/ASR/seq2seq/train.py:51-141](), [recipes/LibriSpeech/ASR/transducer/train.py:51-185](), [recipes/LibriSpeech/ASR/transducer/hparams/conformer_transducer.yaml:75-123]()

### 2.3 Self-Supervised Learning (wav2vec 2.0, WavLM) & Whisper Fine-Tuning
Recipes for fine-tuning pretrained SSL models (wav2vec 2.0, WavLM) and OpenAI Whisper integrate feature extractors or HuggingFace wrappers.

- **Files**: `recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py`, `recipes/LibriSpeech/ASR/transformer/train_with_whisper.py`, `recipes/LibriSpeech/ASR/CTC/hparams/train_sb_wav2vec.yaml`, `recipes/LibriSpeech/ASR/transformer/hparams/train_hf_whisper.yaml`
- **Whisper Integration**: `Whisper` wrapper handles encoder-decoder fine-tuning using `S2SWhisperGreedySearcher` and `S2SWhisperBeamSearcher` [recipes/LibriSpeech/ASR/transformer/train_with_whisper.py:37-75](), [recipes/LibriSpeech/ASR/transformer/hparams/train_hf_whisper.yaml:112-144]().

Sources: [recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py:40-97](), [recipes/LibriSpeech/ASR/transformer/train_with_whisper.py:37-130](), [recipes/LibriSpeech/ASR/CTC/hparams/train_sb_wav2vec.yaml:107-143](), [recipes/LibriSpeech/ASR/transformer/hparams/train_hf_whisper.yaml:112-144]()

---

## 3. Multilingual and Domain-Specific Datasets

SpeechBrain provides recipes for diverse acoustic environments and languages:

- **CommonVoice**: Multilingual recipes supporting CTC and wav2vec fine-tuning across multiple language codes (e.g., French, Italian, German) [recipes/CommonVoice/ASR/CTC/hparams/train_en_with_wav2vec.yaml]().
- **AISHELL-1**: Standard Mandarin ASR recipes using CTC, Transformer, and wav2vec backends [recipes/AISHELL-1/ASR/CTC/train_with_wav2vec.py]().
- **GigaSpeech**: Large-scale English multi-domain ASR corpus preparation and training scripts (`gigaspeech_prepare.py`) handling multi-subset configurations (`XS`, `S`, `M`, `L`, `XL`), punctuation, and filler tags [recipes/GigaSpeech/gigaspeech_prepare.py:25-154]().
- **Switchboard**: Conversational telephone speech (CTS) recipes with CTC, Transformer, and seq2seq models [recipes/Switchboard/ASR/transformer/train.py]().
- **TIMIT**: Phonetic recognition recipes utilizing CTC, sequence-to-sequence, and transducer variants [recipes/TIMIT/ASR/seq2seq/train.py]() [recipes/TIMIT/ASR/transducer/train_wav2vec.py]().
- **DVoice**: African low-resource languages and dialects (Darija, Swahili, Wolof, Fongbe, Amharic) combining DVoice and ALFFA datasets with wav2vec2 CTC training [recipes/DVoice/ASR/CTC/README.md:1-50]().

Sources: [recipes/GigaSpeech/gigaspeech_prepare.py:25-154](), [recipes/DVoice/ASR/CTC/README.md:1-50]()

---

## 4. Architecture Variants & Decoding Paradigms

SpeechBrain ASR recipes implement four primary decoding and scoring methodologies:

1. **CTC Greedy & Beam Search**: Character or BPE-level CTC decoding using `ctc_greedy_decode` [recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py:80-83]() or `CTCBeamSearcher` with optional KenLM rescoring [recipes/LibriSpeech/ASR/CTC/hparams/train_sb_wav2vec.yaml:169-182]().
2. **Sequence-to-Sequence Beam Search**: Attention-based decoder search utilizing neural language models (`TransformerLM`, `RNNLM`).
3. **Transducer Beam Search**: RNN-Transducer decoding combining encoder outputs and prediction network states through a joint network `Tjoint` [recipes/LibriSpeech/ASR/transducer/train.py:112-147]().
4. **Whisper Encoder-Decoder Search**: Specialized greedy and beam search wrappers (`S2SWhisperGreedySearcher`, `S2SWhisperBeamSearcher`) [recipes/LibriSpeech/ASR/transformer/hparams/train_hf_whisper.yaml:134-144]().

Sources: [recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py:80-96](), [recipes/LibriSpeech/ASR/transducer/train.py:112-147](), [recipes/LibriSpeech/ASR/transformer/hparams/train_hf_whisper.yaml:134-144]()

---

## 5. Architectural Entity Mapping

Below are system diagrams bridging natural language recipe concepts to underlying SpeechBrain Python classes and configuration keys.

### Figure 1: LibriSpeech Transformer/Conformer Training & Inference Pipeline
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        LS["LibriSpeech 960h Corpus"] --> TF["Transformer / Conformer ASR Recipe"]
        TF --> BS["CTC/Att Joint Beamsearch"]
    end

    subgraph CodeEntity["Code Entity Space"]
        DID["speechbrain.dataio.dataset.DynamicItemDataset"] --> CF["speechbrain.lobes.features.Fbank"]
        CF --> IN["speechbrain.processing.features.InputNormalization"]
        IN --> CFEN["speechbrain.lobes.models.convolution.ConvolutionFrontEnd"]
        CFEN --> TASR["speechbrain.lobes.models.transformer.TransformerASR.TransformerASR"]
        TASR --> CL["speechbrain.nnet.linear.Linear (ctc_lin/seq_lin)"]
        CL --> LOSS["speechbrain.nnet.losses.ctc_loss / nll_loss"]
    end

    LS -.-> DID
    TF -.-> TASR
    BS -.-> LOSS
```
Sources: [recipes/LibriSpeech/ASR/transformer/train.py:53-171](), [recipes/LibriSpeech/ASR/transformer/hparams/transformer.yaml:149-202]()

---

### Figure 2: SSL & Whisper Fine-Tuning Recipe Architecture
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        W2V["wav2vec2 / WavLM / Whisper Fine-Tuning"] --> DEC["Greedy / Beam Search Decoding"]
    end

    subgraph CodeEntity["Code Entity Space"]
        WAV["batch.sig (Waveforms)"] --> EXT["speechbrain.lobes.models.wav2vec.W2VLatentExtractor or Whisper"]
        EXT --> WRAP["speechbrain.lobes.models.wav2vec.EncoderWrapper"]
        WRAP --> ENC["speechbrain.nnet.containers.Sequential (enc)"]
        ENC --> LIN["speechbrain.nnet.linear.Linear (ctc_lin)"]
        LIN --> S2S["speechbrain.decoders.seq2seq.S2SWhisperBeamSearcher"]
    end

    W2V -.-> EXT
    DEC -.-> S2S
```
Sources: [recipes/LibriSpeech/ASR/CTC/train_with_wav2vec.py:40-97](), [recipes/LibriSpeech/ASR/transformer/train_with_whisper.py:37-75](), [recipes/LibriSpeech/ASR/CTC/hparams/train_sb_wav2vec.yaml:78-143]()

---

# Page: Speech Separation and Enhancement

# Speech Separation and Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/audioloading.rst](docs/audioloading.rst)
- [recipes/Aishell1Mix/prepare_data.py](recipes/Aishell1Mix/prepare_data.py)
- [recipes/Aishell1Mix/separation/README.md](recipes/Aishell1Mix/separation/README.md)
- [recipes/Aishell1Mix/separation/hparams/sepformer-aishell1mix2-wham.yaml](recipes/Aishell1Mix/separation/hparams/sepformer-aishell1mix2-wham.yaml)
- [recipes/Aishell1Mix/separation/hparams/sepformer-aishell1mix2.yaml](recipes/Aishell1Mix/separation/hparams/sepformer-aishell1mix2.yaml)
- [recipes/Aishell1Mix/separation/hparams/sepformer-aishell1mix3-wham.yaml](recipes/Aishell1Mix/separation/hparams/sepformer-aishell1mix3-wham.yaml)
- [recipes/Aishell1Mix/separation/hparams/sepformer-aishell1mix3.yaml](recipes/Aishell1Mix/separation/hparams/sepformer-aishell1mix3.yaml)
- [recipes/Aishell1Mix/separation/train.py](recipes/Aishell1Mix/separation/train.py)
- [recipes/BinauralWSJ0Mix/separation/README.md](recipes/BinauralWSJ0Mix/separation/README.md)
- [recipes/BinauralWSJ0Mix/separation/train.py](recipes/BinauralWSJ0Mix/separation/train.py)
- [recipes/DNS/enhancement/train.py](recipes/DNS/enhancement/train.py)
- [recipes/LibriMix/separation/README.md](recipes/LibriMix/separation/README.md)
- [recipes/LibriMix/separation/dynamic_mixing.py](recipes/LibriMix/separation/dynamic_mixing.py)
- [recipes/LibriMix/separation/train.py](recipes/LibriMix/separation/train.py)
- [recipes/REAL-M/sisnr-estimation/README.md](recipes/REAL-M/sisnr-estimation/README.md)
- [recipes/REAL-M/sisnr-estimation/hparams/pool_sisnrestimator.yaml](recipes/REAL-M/sisnr-estimation/hparams/pool_sisnrestimator.yaml)
- [recipes/REAL-M/sisnr-estimation/train.py](recipes/REAL-M/sisnr-estimation/train.py)
- [recipes/RescueSpeech/ASR/noise-robust/hparams/robust_asr_16k.yaml](recipes/RescueSpeech/ASR/noise-robust/hparams/robust_asr_16k.yaml)
- [recipes/RescueSpeech/ASR/noise-robust/train.py](recipes/RescueSpeech/ASR/noise-robust/train.py)
- [recipes/RescueSpeech/README.md](recipes/RescueSpeech/README.md)
- [recipes/RescueSpeech/dataset.md](recipes/RescueSpeech/dataset.md)
- [recipes/RescueSpeech/extra_requirements.txt](recipes/RescueSpeech/extra_requirements.txt)
- [recipes/RescueSpeech/rescuespeech_prepare.py](recipes/RescueSpeech/rescuespeech_prepare.py)
- [recipes/Voicebank/ASR/CTC/README.md](recipes/Voicebank/ASR/CTC/README.md)
- [recipes/Voicebank/MTL/ASR_enhance/README.md](recipes/Voicebank/MTL/ASR_enhance/README.md)
- [recipes/Voicebank/MTL/ASR_enhance/hparams/enhance_mimic.yaml](recipes/Voicebank/MTL/ASR_enhance/hparams/enhance_mimic.yaml)
- [recipes/Voicebank/MTL/ASR_enhance/hparams/models/enhance_model.yaml](recipes/Voicebank/MTL/ASR_enhance/hparams/models/enhance_model.yaml)
- [recipes/Voicebank/MTL/ASR_enhance/hparams/pretrain_perceptual.yaml](recipes/Voicebank/MTL/ASR_enhance/hparams/pretrain_perceptual.yaml)
- [recipes/Voicebank/MTL/ASR_enhance/hparams/robust_asr.yaml](recipes/Voicebank/MTL/ASR_enhance/hparams/robust_asr.yaml)
- [recipes/Voicebank/MTL/ASR_enhance/train.py](recipes/Voicebank/MTL/ASR_enhance/train.py)
- [recipes/Voicebank/dereverb/MetricGAN-U/README.md](recipes/Voicebank/dereverb/MetricGAN-U/README.md)
- [recipes/Voicebank/dereverb/spectral_mask/README.md](recipes/Voicebank/dereverb/spectral_mask/README.md)
- [recipes/Voicebank/enhance/MetricGAN-U/README.md](recipes/Voicebank/enhance/MetricGAN-U/README.md)
- [recipes/Voicebank/enhance/MetricGAN/README.md](recipes/Voicebank/enhance/MetricGAN/README.md)
- [recipes/Voicebank/enhance/spectral_mask/README.md](recipes/Voicebank/enhance/spectral_mask/README.md)
- [recipes/Voicebank/enhance/waveform_map/README.md](recipes/Voicebank/enhance/waveform_map/README.md)
- [recipes/WHAMandWHAMR/enhancement/train.py](recipes/WHAMandWHAMR/enhancement/train.py)
- [recipes/WHAMandWHAMR/meta/create_whamr_rirs.py](recipes/WHAMandWHAMR/meta/create_whamr_rirs.py)
- [recipes/WHAMandWHAMR/meta/wham_room.py](recipes/WHAMandWHAMR/meta/wham_room.py)
- [recipes/WHAMandWHAMR/separation/README.md](recipes/WHAMandWHAMR/separation/README.md)
- [recipes/WHAMandWHAMR/separation/dynamic_mixing.py](recipes/WHAMandWHAMR/separation/dynamic_mixing.py)
- [recipes/WHAMandWHAMR/separation/train.py](recipes/WHAMandWHAMR/separation/train.py)
- [recipes/WSJ0Mix/meta/preprocess_dynamic_mixing.py](recipes/WSJ0Mix/meta/preprocess_dynamic_mixing.py)
- [recipes/WSJ0Mix/prepare_data.py](recipes/WSJ0Mix/prepare_data.py)
- [recipes/WSJ0Mix/separation/README.md](recipes/WSJ0Mix/separation/README.md)
- [recipes/WSJ0Mix/separation/dynamic_mixing.py](recipes/WSJ0Mix/separation/dynamic_mixing.py)
- [recipes/WSJ0Mix/separation/hparams/convtasnet.yaml](recipes/WSJ0Mix/separation/hparams/convtasnet.yaml)
- [recipes/WSJ0Mix/separation/hparams/dprnn.yaml](recipes/WSJ0Mix/separation/hparams/dprnn.yaml)
- [recipes/WSJ0Mix/separation/hparams/resepformer.yaml](recipes/WSJ0Mix/separation/hparams/resepformer.yaml)
- [recipes/WSJ0Mix/separation/hparams/sepformer-conformerintra.yaml](recipes/WSJ0Mix/separation/hparams/sepformer-conformerintra.yaml)
- [recipes/WSJ0Mix/separation/hparams/sepformer-customdataset.yaml](recipes/WSJ0Mix/separation/hparams/sepformer-customdataset.yaml)
- [recipes/WSJ0Mix/separation/hparams/sepformer.yaml](recipes/WSJ0Mix/separation/hparams/sepformer.yaml)
- [recipes/WSJ0Mix/separation/hparams/skim.yaml](recipes/WSJ0Mix/separation/hparams/skim.yaml)
- [recipes/WSJ0Mix/separation/train.py](recipes/WSJ0Mix/separation/train.py)
- [speechbrain/lobes/models/EnhanceResnet.py](speechbrain/lobes/models/EnhanceResnet.py)
- [speechbrain/lobes/models/conv_tasnet.py](speechbrain/lobes/models/conv_tasnet.py)
- [speechbrain/lobes/models/dual_path.py](speechbrain/lobes/models/dual_path.py)
- [speechbrain/lobes/models/resepformer.py](speechbrain/lobes/models/resepformer.py)
- [speechbrain/utils/bertscore.py](speechbrain/utils/bertscore.py)
- [speechbrain/utils/dictionaries.py](speechbrain/utils/dictionaries.py)
- [speechbrain/utils/importutils.py](speechbrain/utils/importutils.py)
- [speechbrain/utils/semdist.py](speechbrain/utils/semdist.py)
- [tests/recipes/Aishell1Mix.csv](tests/recipes/Aishell1Mix.csv)
- [tests/recipes/RescueSpeech.csv](tests/recipes/RescueSpeech.csv)
- [tests/recipes/WHAMandWHAMR.csv](tests/recipes/WHAMandWHAMR.csv)
- [tests/recipes/WSJ0Mix.csv](tests/recipes/WSJ0Mix.csv)
- [tests/samples/annotation/separation_dev.csv](tests/samples/annotation/separation_dev.csv)
- [tests/samples/annotation/separation_train.csv](tests/samples/annotation/separation_train.csv)
- [tests/unittests/test_attention.py](tests/unittests/test_attention.py)
- [tests/unittests/test_imports.py](tests/unittests/test_imports.py)
- [tests/utils/recipe_tests.py](tests/utils/recipe_tests.py)

</details>



This page documents SpeechBrain's infrastructure and recipes for speech separation, enhancement, dereverberation, and noise suppression. It covers standard benchmark datasets (WSJ0Mix, WHAM/WHAMR, LibriMix, Aishell1Mix, Binaural, Voicebank, and DNS), core neural architectures (ConvTasNet, Dual-Path RNN, SepFormer, RE-SepFormer), dynamic mixing strategies, and specialized training paradigms like MetricGAN and multi-task learning.

---

## 1. Supported Datasets and Recipe Organization

SpeechBrain provides structured recipes for multi-speaker separation, noisy speech enhancement, and dereverberation under `recipes/`. Each recipe folder typically includes data preparation scripts, hyperparameter files (`.yaml`), and a training script inheriting from `sb.Brain` [recipes/WSJ0Mix/separation/train.py:42]().

### 1.1 WSJ0-Mix and WHAM / WHAMR Recipes
* **WSJ0-Mix (`recipes/WSJ0Mix/`)**: Supports 2-speaker (`wsj0-2mix`) and 3-speaker (`wsj0-3mix`) separation using models like SepFormer, RE-SepFormer, DPRNN, ConvTasNet, and SkiM [recipes/WSJ0Mix/separation/README.md:1-4]().
* **WHAM! & WHAMR! (`recipes/WHAMandWHAMR/`)**: Extends WSJ0-Mix with additive non-stationary noise (WHAM!) [recipes/WHAMandWHAMR/separation/README.md:32] and room impulse responses for dereverberation (WHAMR!) [recipes/WHAMandWHAMR/enhancement/train.py:62](). Recipes can operate in either time-domain or frequency-domain (spectral magnitude masks) [recipes/WHAMandWHAMR/enhancement/train.py:103]().

### 1.2 Multilingual and Spatial Datasets
* **LibriMix (`recipes/LibriMix/`)**: Open-source noisy and clean speech separation dataset derived from LibriSpeech.
* **Aishell1Mix (`recipes/Aishell1Mix/`)**: Mandarin Chinese speech separation dataset based on AISHELL-1, supporting 2 and 3 speaker mixtures with optional WHAM noise [recipes/Aishell1Mix/separation/train.py:2]().
* **BinauralWSJ0Mix (`recipes/BinauralWSJ0Mix/`)**: Binaural speech separation using spatial cues (Interaural Phase Difference - IPD, Interaural Level Difference - ILD) with independent, cross-talk, or parallel encoder configurations [recipes/BinauralWSJ0Mix/separation/train.py:91-160]().
* **Voicebank & DNS (`recipes/Voicebank/`)**: Single-channel speech enhancement and dereverberation using spectral masking or generative adversarial networks (MetricGAN, MetricGAN-U).

```mermaid
graph TD
    subg1 ["DatasetPreparation"]
    subg2 ["TrainingEngine"]
    subg3 ["ModelLobes"]

    WSJ0["WSJ0Mix/prepare_data.py"] --> SepTrain["recipes/WSJ0Mix/separation/train.py"]
    WHAM["WHAMandWHAMR/separation/train.py"] --> EnhTrain["recipes/WHAMandWHAMR/enhancement/train.py"]
    Binaural["BinauralWSJ0Mix/separation/train.py"] --> BinTrain["recipes/BinauralWSJ0Mix/separation/train.py"]

    SepTrain --> SepBrain["Separation(sb.Brain)"]
    EnhTrain --> EnhBrain["Separation(sb.Brain)"]
    BinTrain --> BinBrain["Separation(sb.Brain)"]

    SepBrain --> Enc["Encoder(speechbrain.lobes)"]
    SepBrain --> Mask["MaskNet(dual_path/conv_tasnet)"]
    SepBrain --> Dec["Decoder(speechbrain.lobes)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [recipes/WSJ0Mix/separation/train.py:42-95](), [recipes/WHAMandWHAMR/enhancement/train.py:42-133](), [recipes/BinauralWSJ0Mix/separation/train.py:47-160]()*.

---

## 2. Neural Architectures for Separation and Enhancement

SpeechBrain implements several state-of-the-art time-domain and time-frequency separation architectures.

### 2.1 Conv-TasNet
Conv-TasNet uses a 1D convolutional encoder to convert time-domain waveforms into an adaptive feature representation, a temporal convolutional network (TCN) bottleneck with dilated 1D convolutions to estimate source masks, and a 1D transposed convolution (or overlap-and-add decoder) to reconstruct time-domain waveforms [speechbrain/lobes/models/conv_tasnet.py:13-122]().

Key classes in `speechbrain/lobes/models/conv_tasnet.py`:
* `Encoder`: Learns adaptive front-end filter bases using a 1D convolution layer with 50% overlap [speechbrain/lobes/models/conv_tasnet.py:13-60]().
* `Decoder`: Reconstructs time-domain signals from masked embeddings via linear basis signals and overlap-and-add [speechbrain/lobes/models/conv_tasnet.py:62-122]().
* `MaskNet`: Generates speaker separation masks using stacked dilated temporal blocks and normalization layers (Global Layer Norm `gLN` or Cumulative Layer Norm `cLN`) [speechbrain/lobes/models/conv_tasnet.py:175-242]().

### 2.2 Dual-Path RNN (DPRNN), SepFormer, and RE-SepFormer
Dual-path processing splits long temporal sequences into smaller overlapping chunks and processes them via two alternating recurrent or Transformer layers: *intra-chunk* processing (local temporal modeling) and *inter-chunk* processing (long-term context modeling) [speechbrain/lobes/models/dual_path.py:1-216]().

* **SepFormer**: Replaces traditional RNN blocks with Transformer/Conformer encoder blocks inside the dual-path framework to better capture long-range dependencies.
* **RE-SepFormer**: Memory-efficient variant utilizing recurrent/attention approximations.

```mermaid
graph TD
    Mix["MixtureWaveform [B, T]"] --> Enc["Encoder.conv1d [B, N, K]"]
    Enc --> Chunk["Chunking [B, N, L, S]"]
    
    subgraph "DualPathBlock"
        Chunk --> Intra["IntraChunkTransformer [B, N, L, S]"]
        Intra --> Inter["InterChunkTransformer [B, N, L, S]"]
    end

    Inter --> Overlap["OverlapAndCollect [B, N, K]"]
    Overlap --> Mask["EstimatedMask [B, C, N, K]"]
    Enc --> ApplyMask["ElementwiseMultiply"]
    Mask --> ApplyMask
    ApplyMask --> Dec["Decoder [B, C, T]"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [speechbrain/lobes/models/dual_path.py:1-216](), [speechbrain/lobes/models/conv_tasnet.py:13-242]()*.

---

## 3. Dynamic Mixing and Data Augmentation

To prevent overfitting and scale to virtually infinite training variations, SpeechBrain separation recipes support **Dynamic Mixing**.

### 3.1 Dynamic Mixing Pipeline
Instead of using pre-generated static mixtures (e.g., fixed WSJ0-2Mix files), dynamic mixing samples clean speech utterances on-the-fly from a speaker database (like `si_tr_s`), applies random gain adjustments, mixes them at random signal-to-noise ratios (SNRs), and combines them with noise or room impulse responses [recipes/WSJ0Mix/separation/README.md:35-39]().

```mermaid
graph LR
    CleanA["CleanSpeech A"] --> MixOp["DynamicMixingOperator"]
    CleanB["CleanSpeech B"] --> MixOp
    Noise["WHAMNoise / RIR"] --> MixOp
    MixOp --> AugMix["OnTheFlyMixture [B, T]"]
    AugMix --> Forward["compute_forward()"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [recipes/WSJ0Mix/separation/README.md:35-39](), [recipes/WSJ0Mix/separation/train.py:56-70]()*.

### 3.2 Time-Domain Augmentations
Within `compute_forward` in separation/enhancement recipes, utterances undergo batch-level augmentations:
* **Speed Perturbation**: Alters speech tempo before summation [recipes/WSJ0Mix/separation/train.py:59]().
* **WaveDrop (`drop_chunk`, `drop_freq`)**: Randomly zeroes out temporal chunks or frequency bands to improve robustness against missing data [recipes/WSJ0Mix/separation/train.py:64-66]().
* **Reverberation**: Convolves target signals with dynamic Room Impulse Responses (RIRs) via `self.hparams.reverb` [recipes/WHAMandWHAMR/enhancement/train.py:65]().

---

## 4. Training Loop and Loss Functions

Separation and enhancement models inherit from `sb.Brain` and implement customized forward passes, permutation invariant training (PIT), and evaluation metrics [recipes/WSJ0Mix/separation/train.py:42]().

### 4.1 Permutation Invariant Training (PIT) and SI-SNR
Because the assignment of output channels to speaker sources is arbitrary in blind source separation, SpeechBrain employs **Permutation Invariant Training (PIT)** evaluated via Scale-Invariant Signal-to-Noise Ratio (`SI-SNR`):

$$\text{SI-SNR} = 10 \log_{10} \left( \frac{\|\alpha \mathbf{s}\|^2}{\|\alpha \mathbf{s} - \hat{\mathbf{s}}\|^2} \right)$$

where $\mathbf{s}$ is the target source, $\hat{\mathbf{s}}$ is the estimated source, and $\alpha = \frac{\langle \hat{\mathbf{s}}, \mathbf{s} \rangle}{\|\mathbf{s}\|^2}$.

```python
# Example objective computation in Separation Brain
def compute_objectives(self, predictions, targets):
    """Computes the si-snr loss."""
    return self.hparams.loss(targets, predictions)
```
*Sources: [recipes/WSJ0Mix/separation/train.py:96-98](), [recipes/WHAMandWHAMR/enhancement/train.py:141-151]()*

---

## 5. Evaluation and Inference Interfaces

SpeechBrain provides built-in utilities for saving audio samples during test evaluation and running pre-trained checkpoints via HuggingFace hub interfaces [recipes/WSJ0Mix/separation/train.py:157-165]().

* **Audio Saving**: During test stages, `self.save_audio()` logs mixtures, ground-truth targets, and model predictions directly to the experiment output directory [recipes/WSJ0Mix/separation/train.py:158-164]().
* **Pretrained Model Hub**: Models like `sepformer-wsj02mix` and `sepformer-whamr` can be loaded directly for inference using SpeechBrain's pre-trained wrapper classes [recipes/WSJ0Mix/separation/README.md:68-78]().

---
*Sources: [recipes/WSJ0Mix/separation/train.py:1-190](), [speechbrain/lobes/models/dual_path.py:1-216](), [speechbrain/lobes/models/conv_tasnet.py:1-242](), [recipes/WHAMandWHAMR/enhancement/train.py:1-186](), [recipes/BinauralWSJ0Mix/separation/train.py:1-169]()*.

---

# Page: Text-to-Speech and Vocoders

# Text-to-Speech and Vocoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/LJSpeech/TTS/README.md](recipes/LJSpeech/TTS/README.md)
- [recipes/LJSpeech/TTS/fastspeech2/hparams/train.yaml](recipes/LJSpeech/TTS/fastspeech2/hparams/train.yaml)
- [recipes/LJSpeech/TTS/fastspeech2/hparams/train_internal_alignment.yaml](recipes/LJSpeech/TTS/fastspeech2/hparams/train_internal_alignment.yaml)
- [recipes/LJSpeech/TTS/fastspeech2/train.py](recipes/LJSpeech/TTS/fastspeech2/train.py)
- [recipes/LJSpeech/TTS/fastspeech2/train_internal_alignment.py](recipes/LJSpeech/TTS/fastspeech2/train_internal_alignment.py)
- [recipes/LJSpeech/TTS/tacotron2/hparams/train.yaml](recipes/LJSpeech/TTS/tacotron2/hparams/train.yaml)
- [recipes/LJSpeech/TTS/tacotron2/train.py](recipes/LJSpeech/TTS/tacotron2/train.py)
- [recipes/LJSpeech/TTS/vocoder/diffwave/hparams/train.yaml](recipes/LJSpeech/TTS/vocoder/diffwave/hparams/train.yaml)
- [recipes/LJSpeech/TTS/vocoder/diffwave/train.py](recipes/LJSpeech/TTS/vocoder/diffwave/train.py)
- [recipes/LJSpeech/TTS/vocoder/hifigan/hparams/train.yaml](recipes/LJSpeech/TTS/vocoder/hifigan/hparams/train.yaml)
- [recipes/LJSpeech/TTS/vocoder/hifigan/train.py](recipes/LJSpeech/TTS/vocoder/hifigan/train.py)
- [recipes/LJSpeech/TTS/vocoder/hifigan_discrete/hparams/train.yaml](recipes/LJSpeech/TTS/vocoder/hifigan_discrete/hparams/train.yaml)
- [recipes/LJSpeech/TTS/vocoder/hifigan_discrete/train.py](recipes/LJSpeech/TTS/vocoder/hifigan_discrete/train.py)
- [recipes/LibriSpeech/G2P/evaluate.py](recipes/LibriSpeech/G2P/evaluate.py)
- [recipes/LibriSpeech/G2P/extra_requirements.txt](recipes/LibriSpeech/G2P/extra_requirements.txt)
- [recipes/LibriSpeech/G2P/hparams/hparams_g2p_rnn.yaml](recipes/LibriSpeech/G2P/hparams/hparams_g2p_rnn.yaml)
- [recipes/LibriSpeech/G2P/hparams/hparams_g2p_transformer.yaml](recipes/LibriSpeech/G2P/hparams/hparams_g2p_transformer.yaml)
- [recipes/LibriSpeech/G2P/hparams/hparams_lm_rnn.yaml](recipes/LibriSpeech/G2P/hparams/hparams_lm_rnn.yaml)
- [recipes/LibriSpeech/G2P/hparams/hparams_lm_transformer.yaml](recipes/LibriSpeech/G2P/hparams/hparams_lm_transformer.yaml)
- [recipes/LibriSpeech/G2P/train.py](recipes/LibriSpeech/G2P/train.py)
- [recipes/LibriSpeech/G2P/train_lm.py](recipes/LibriSpeech/G2P/train_lm.py)
- [recipes/LibriTTS/TTS/mstacotron2/compute_speaker_embeddings.py](recipes/LibriTTS/TTS/mstacotron2/compute_speaker_embeddings.py)
- [recipes/LibriTTS/TTS/mstacotron2/hparams/train.yaml](recipes/LibriTTS/TTS/mstacotron2/hparams/train.yaml)
- [recipes/LibriTTS/TTS/mstacotron2/train.py](recipes/LibriTTS/TTS/mstacotron2/train.py)
- [recipes/LibriTTS/libritts_prepare.py](recipes/LibriTTS/libritts_prepare.py)
- [recipes/LibriTTS/vocoder/hifigan/hparams/train.yaml](recipes/LibriTTS/vocoder/hifigan/hparams/train.yaml)
- [recipes/LibriTTS/vocoder/hifigan/train.py](recipes/LibriTTS/vocoder/hifigan/train.py)
- [recipes/LibriTTS/vocoder/hifigan_discrete/hparams/train.yaml](recipes/LibriTTS/vocoder/hifigan_discrete/hparams/train.yaml)
- [recipes/LibriTTS/vocoder/hifigan_discrete/hparams/train_spk.yaml](recipes/LibriTTS/vocoder/hifigan_discrete/hparams/train_spk.yaml)
- [recipes/LibriTTS/vocoder/hifigan_discrete/train.py](recipes/LibriTTS/vocoder/hifigan_discrete/train.py)
- [recipes/LibriTTS/vocoder/hifigan_discrete/train_spk.py](recipes/LibriTTS/vocoder/hifigan_discrete/train_spk.py)
- [speechbrain/lobes/models/DiffWave.py](speechbrain/lobes/models/DiffWave.py)
- [speechbrain/lobes/models/FastSpeech2.py](speechbrain/lobes/models/FastSpeech2.py)
- [speechbrain/lobes/models/MSTacotron2.py](speechbrain/lobes/models/MSTacotron2.py)
- [speechbrain/lobes/models/Tacotron2.py](speechbrain/lobes/models/Tacotron2.py)
- [speechbrain/lobes/models/g2p/dataio.py](speechbrain/lobes/models/g2p/dataio.py)
- [speechbrain/lobes/models/g2p/homograph.py](speechbrain/lobes/models/g2p/homograph.py)
- [speechbrain/lobes/models/g2p/model.py](speechbrain/lobes/models/g2p/model.py)
- [speechbrain/utils/text_to_sequence.py](speechbrain/utils/text_to_sequence.py)
- [tests/samples/annotation/TTS_train.json](tests/samples/annotation/TTS_train.json)
- [tools/g2p.py](tools/g2p.py)

</details>



This page documents SpeechBrain's Text-to-Speech (TTS) pipeline, including neural synthesis architectures (`Tacotron2`, `MSTacotron2`, `FastSpeech2`), neural vocoders (`HiFi-GAN`, `DiffWave`), text processing utilities (`text_to_sequence`), Grapheme-to-Phoneme (G2P) models, and complete experiment recipes for `LJSpeech` and `LibriTTS`.

---

## 1. Text-to-Speech Architectures

SpeechBrain provides end-to-end neural TTS models capable of mapping linguistic tokens or phonetic sequences to mel-spectrograms. 

### Tacotron2 and MSTacotron2
`Tacotron2` is an autoregressive sequence-to-sequence architecture consisting of a character embedding layer, a 3-layer convolutional encoder, a location-sensitive attention mechanism, an autoregressive recurrent neural network (RNN) decoder, and a convolutional postnet `[speechbrain/lobes/models/Tacotron2.py:1]()`. 
- **`Tacotron2` Class**: Manages encoder-decoder execution and attention state propagation [speechbrain/lobes/models/Tacotron2.py:1]().
- **`LocationLayer`**: Computes location-sensitive attention features via 1D convolutions over past attention weights [speechbrain/lobes/models/Tacotron2.py:186]().
- **`MSTacotron2`**: Extends Tacotron2 to multi-speaker synthesis by incorporating speaker embeddings into the decoder [speechbrain/lobes/models/MSTacotron2.py:1]().

### FastSpeech2
`FastSpeech2` is a non-autoregressive, Transformer-based TTS model that eliminates autoregressive decoding by predicting duration, pitch, and energy explicitly through variance predictors [speechbrain/lobes/models/FastSpeech2.py:1]().
- **`EncoderPreNet`**: Embeds input text tokens into continuous vector representations [speechbrain/lobes/models/FastSpeech2.py:28]() `[speechbrain/lobes/models/FastSpeech2.py:53]()`.
- **`DurationPredictor` / Pitch / Energy Predictors**: Convolutional sub-networks that predict frame-level variance targets during training and expansion during inference [speechbrain/lobes/models/FastSpeech2.py:169]() `[recipes/LJSpeech/TTS/fastspeech2/hparams/train.yaml:146]()`.
- **`PostNet`**: Refines the predicted mel-spectrogram using a stack of 1D convolutions `[speechbrain/lobes/models/FastSpeech2.py:79]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["InputText"] --> B["Tokenization/G2P"]
    end
    subgraph "Code Entity Space"
      B --> C["EncoderPreNet"]
      C --> D["FastSpeech2Model"]
      D --> E["DurationPredictor"]
      D --> F["PitchPredictor"]
      D --> G["EnergyPredictor"]
      D --> H["PostNet"]
      H --> I["FastSpeech2Brain"]
    end
    I --> J["LossComputation"]
    
    classDef default stroke:#000,fill:#fff;
```

Sources: `speechbrain/lobes/models/Tacotron2.py:1-215()`, `speechbrain/lobes/models/MSTacotron2.py:1-50()`, `speechbrain/lobes/models/FastSpeech2.py:28-170()`, `recipes/LJSpeech/TTS/fastspeech2/hparams/train.yaml:146-196()`

---

## 2. Neural Vocoders and Generative Models

Vocoders convert mel-spectrogram representations into high-fidelity time-domain audio waveforms.

### HiFi-GAN and HiFi-GAN Unit Vocoder
`HiFi-GAN` is a generative adversarial network (GAN) optimized for fast, high-quality speech synthesis. It uses a generator composed of Multi-Receptive Field Fusion (MRF) blocks and multi-scale/multi-period discriminators.
- **`HiFi-GAN Unit Vocoder`**: Adapts HiFi-GAN to consume discrete representations (e.g., k-means cluster IDs derived from self-supervised models like HuBERT, WavLM, or Wav2Vec2) rather than continuous mel-spectrograms [recipes/LJSpeech/TTS/README.md:112]().

### DiffWave
`DiffWave` is a diffusion probabilistic model that generates audio waveforms by iteratively denoising Gaussian noise conditioned on mel-spectrograms [recipes/LJSpeech/TTS/README.md:86]() `[speechbrain/lobes/models/DiffWave.py:1]()`.
- **Fast Sampling**: Supports accelerated sampling schedules to synthesize high-quality audio in fewer steps [recipes/LJSpeech/TTS/README.md:107]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["MelSpectrogram / DiscreteUnits"] --> B["VocoderInference"]
    end
    subgraph "Code Entity Space"
      B --> C["HIFIGAN / DiffWave Generator"]
      C --> D["MultiReceptiveFieldFusion"]
      D --> E["RawWaveformOutput"]
    end
    
    classDef default stroke:#000,fill:#fff;
```

Sources: `recipes/LJSpeech/TTS/README.md:68-115()`, `speechbrain/lobes/models/DiffWave.py:1-60()`

---

## 3. Text Processing, Sequencing, and G2P Models

Text-to-speech pipelines require robust text normalization, sequence conversion, and grapheme-to-phoneme (G2P) conversion.

### Text-to-Sequence Utilities
The module `speechbrain.utils.text_to_sequence` parses raw text and maps characters or phonemes to integer ID arrays expected by models like Tacotron2 [recipes/LJSpeech/TTS/tacotron2/train.py:28]().

### Grapheme-to-Phoneme (G2P) Framework
SpeechBrain provides sequence-to-sequence and Transformer-based G2P models to map spellings to pronunciation lexicons [recipes/LibriSpeech/G2P/train.py:1]() `[speechbrain/lobes/models/g2p/model.py:20]()`.
- **`AttentionSeq2Seq`**: An RNN-based encoder-decoder model with location attention for grapheme-to-phoneme tasks [speechbrain/lobes/models/g2p/model.py:20]() `[speechbrain/lobes/models/g2p/model.py:69]()`.
- **`TransformerG2P`**: A Transformer/Conformer-based alternative supporting subword tokenization and custom vocabulary mapping [speechbrain/lobes/models/g2p/model.py:208]() `[recipes/LibriSpeech/G2P/hparams/hparams_g2p_transformer.yaml:119]()`.
- **`grapheme_pipeline` & `tokenizer_encode_pipeline`**: Dynamic item transformations for dataset preparation and token encoding [speechbrain/lobes/models/g2p/dataio.py:45]() `[speechbrain/lobes/models/g2p/dataio.py:78]()`.

| Component | File Path | Role |
| :--- | :--- | :--- |
| `text_to_sequence` | `speechbrain/utils/text_to_sequence.py` | Converts clean text into padded integer tensors |
| `AttentionSeq2Seq` | `speechbrain/lobes/models/g2p/model.py` | RNN encoder-decoder for token mapping |
| `TransformerG2P` | `speechbrain/lobes/models/g2p/model.py` | Transformer-based G2P model |
| Data Pipelines | `speechbrain/lobes/models/g2p/dataio.py` | Handles G2P dataset item transformations |

Sources: `recipes/LibriSpeech/G2P/train.py:67-111()`, `speechbrain/lobes/models/g2p/model.py:20-68()`, `speechbrain/lobes/models/g2p/dataio.py:45-139()`, `recipes/LJSpeech/TTS/tacotron2/train.py:28()`

---

## 4. Recipes and Training Pipelines (`LJSpeech` & `LibriTTS`)

Complete configuration and training orchestration are provided via YAML hyperparameter files and `Brain` subclasses.

### LJSpeech Recipes
- **Tacotron2**: Configured via `recipes/LJSpeech/TTS/tacotron2/hparams/train.yaml` and orchestrated by `Tacotron2Brain` [recipes/LJSpeech/TTS/tacotron2/train.py:33]() `[recipes/LJSpeech/TTS/tacotron2/hparams/train.yaml:154]()`.
- **FastSpeech2**: Configured via `recipes/LJSpeech/TTS/fastspeech2/hparams/train.yaml` and orchestrated by `FastSpeech2Brain`, supporting pre-extracted durations from the Montreal Forced Aligner or internal alignment [recipes/LJSpeech/TTS/README.md:32]() `[recipes/LJSpeech/TTS/fastspeech2/train.py:33]()`.
- **Vocoders**: Separate subfolders provide training loops for HiFi-GAN and DiffWave using LJSpeech mel-spectrograms `[recipes/LJSpeech/TTS/README.md:68]()` `[recipes/LJSpeech/TTS/README.md:86]()`.

### LibriTTS Recipes
- **MSTacotron2**: Located in `recipes/LibriTTS/TTS/mstacotron2/`, supporting multi-speaker synthesis with precomputed speaker embeddings `[recipes/LibriTTS/TTS/mstacotron2/compute_speaker_embeddings.py]()`.

```mermaid
graph TD
    subgraph "Recipe Execution & Config"
      A["train.yaml"] --> B["Tacotron2Brain / FastSpeech2Brain"]
      B --> C["compute_forward"]
      C --> D["compute_objectives"]
      D --> E["progress_sample_logger"]
      E --> F["Checkpointer / Saved Checkpoints"]
    end
    
    classDef default stroke:#000,fill:#fff;
```

Sources: `recipes/LJSpeech/TTS/README.md:1-110()`, `recipes/LJSpeech/TTS/tacotron2/train.py:33-67()`, `recipes/LJSpeech/TTS/fastspeech2/train.py:33-101()`, `recipes/LJSpeech/TTS/tacotron2/hparams/train.yaml:154-196()`

---

# Page: Speaker Recognition and Diarization

# Speaker Recognition and Diarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/AMI/Diarization/README.md](recipes/AMI/Diarization/README.md)
- [recipes/AMI/Diarization/experiment.py](recipes/AMI/Diarization/experiment.py)
- [recipes/AMI/Diarization/extra_requirements.txt](recipes/AMI/Diarization/extra_requirements.txt)
- [recipes/AMI/Diarization/hparams/ecapa_tdnn.yaml](recipes/AMI/Diarization/hparams/ecapa_tdnn.yaml)
- [recipes/AMI/Diarization/hparams/xvectors.yaml](recipes/AMI/Diarization/hparams/xvectors.yaml)
- [recipes/AMI/ami_prepare.py](recipes/AMI/ami_prepare.py)
- [recipes/AMI/ami_splits.py](recipes/AMI/ami_splits.py)
- [recipes/LibriSpeech/librispeech_prepare.py](recipes/LibriSpeech/librispeech_prepare.py)
- [recipes/TIMIT/timit_prepare.py](recipes/TIMIT/timit_prepare.py)
- [recipes/UrbanSound8k/SoundClassification/UrbanSound8k/UrbanSound8K_README.txt](recipes/UrbanSound8k/SoundClassification/UrbanSound8k/UrbanSound8K_README.txt)
- [recipes/VoxCeleb/SpeakerRec/README.md](recipes/VoxCeleb/SpeakerRec/README.md)
- [recipes/VoxCeleb/SpeakerRec/hparams/train_ecapa_tdnn.yaml](recipes/VoxCeleb/SpeakerRec/hparams/train_ecapa_tdnn.yaml)
- [recipes/VoxCeleb/SpeakerRec/hparams/train_resnet.yaml](recipes/VoxCeleb/SpeakerRec/hparams/train_resnet.yaml)
- [recipes/VoxCeleb/SpeakerRec/hparams/train_x_vectors.yaml](recipes/VoxCeleb/SpeakerRec/hparams/train_x_vectors.yaml)
- [recipes/VoxCeleb/SpeakerRec/hparams/verification_ecapa.yaml](recipes/VoxCeleb/SpeakerRec/hparams/verification_ecapa.yaml)
- [recipes/VoxCeleb/SpeakerRec/hparams/verification_plda_xvector.yaml](recipes/VoxCeleb/SpeakerRec/hparams/verification_plda_xvector.yaml)
- [recipes/VoxCeleb/SpeakerRec/hparams/verification_resnet.yaml](recipes/VoxCeleb/SpeakerRec/hparams/verification_resnet.yaml)
- [recipes/VoxCeleb/SpeakerRec/speaker_verification_cosine.py](recipes/VoxCeleb/SpeakerRec/speaker_verification_cosine.py)
- [recipes/VoxCeleb/SpeakerRec/speaker_verification_plda.py](recipes/VoxCeleb/SpeakerRec/speaker_verification_plda.py)
- [recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py](recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py)
- [recipes/VoxCeleb/voxceleb_prepare.py](recipes/VoxCeleb/voxceleb_prepare.py)
- [speechbrain/lobes/models/ECAPA_TDNN.py](speechbrain/lobes/models/ECAPA_TDNN.py)
- [speechbrain/lobes/models/ResNet.py](speechbrain/lobes/models/ResNet.py)
- [templates/speaker_id/README.md](templates/speaker_id/README.md)
- [templates/speaker_id/custom_model.py](templates/speaker_id/custom_model.py)
- [templates/speaker_id/mini_librispeech_prepare.py](templates/speaker_id/mini_librispeech_prepare.py)
- [tests/recipes/setup/recipes_UrbanSound8k_SoundClassification_train/hparams_train_ecapa_tdnn](tests/recipes/setup/recipes_UrbanSound8k_SoundClassification_train/hparams_train_ecapa_tdnn)
- [tests/recipes/setup/recipes_UrbanSound8k_SoundClassification_train/tear_down](tests/recipes/setup/recipes_UrbanSound8k_SoundClassification_train/tear_down)

</details>



## Purpose and Scope

This document details SpeechBrain's speaker recognition, verification, and diarization systems. It covers training speaker embedding models (ECAPA-TDNN, X-vectors, ResNet) on the VoxCeleb dataset, verification scoring methodologies using cosine similarity and Probabilistic Linear Discriminant Analysis (PLDA), and multi-speaker diarization on the AMI corpus using clustering backends and Diarization Error Rate (DER) evaluation.

Sources: [recipes/VoxCeleb/SpeakerRec/README.md:1-55](), [recipes/AMI/Diarization/README.md:1-20]()

---

## 1. Speaker Recognition and Verification (VoxCeleb)

SpeechBrain provides complete recipes for training speaker encoders and performing speaker verification on the VoxCeleb datasets (`VoxCeleb1` and `VoxCeleb2`). 

### Architecture and Training Pipeline

Speaker embedding models are trained using the `SpeakerBrain` class, a subclass of `sb.core.Brain` defined in `recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py` [recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py:31-84](). The system combines a waveform data pipeline, an optional data augmentation module, a feature extractor (e.g., filterbanks or Tacotron2 mel-spectrograms), an encoder backbone (`ECAPA_TDNN`, X-vector, or ResNet), and a speaker classification layer.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Input["Raw Audio Files"]
        NL_Aug["Waveform Augmentation"]
        NL_Feats["Mel Filterbank Extraction"]
        NL_Backbone["Speaker Encoder Backbone<br/>(ECAPA-TDNN / X-vector / ResNet)"]
        NL_Classifier["Speaker ID Classifier"]
        NL_Loss["Cross-Entropy Loss / Softmax"]
    end

    subgraph "CodeEntitySpace"
        CE_Data["DynamicItemDataset<br/>[recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py:121-124]()"]
        CE_Audio["audio_pipeline()<br/>[recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py:137-150]()"]
        CE_Forward["SpeakerBrain.compute_forward()<br/>[recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py:34-61]()"]
        CE_Model["self.modules.embedding_model<br/>[speechbrain/lobes/models/ECAPA_TDNN.py]()"]
        CE_Obj["SpeakerBrain.compute_objectives()<br/>[recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py:63-83]()"]
    end

    NL_Input --> CE_Data
    CE_Data --> CE_Audio
    CE_Audio --> CE_Forward
    CE_Forward --> CE_Model
    CE_Model --> CE_Obj
```

**Figure 1**: VoxCeleb training bridge from natural language concepts to SpeechBrain code entities.

Sources: [recipes/VoxCeleb/SpeakerRec/train_speaker_embeddings.py:31-176](), [speechbrain/lobes/models/ECAPA_TDNN.py:1-636]()

### Verification Scoring Backends

After training or downloading pretrained checkpoints from HuggingFace (`speechbrain/spkrec-ecapa-voxceleb`, `speechbrain/spkrec-xvect-voxceleb`, `speechbrain/spkrec-resnet-voxceleb`), speaker verification is performed using two primary backends:

1. **Cosine Similarity Scoring**: Implemented in `recipes/VoxCeleb/SpeakerRec/speaker_verification_cosine.py` [recipes/VoxCeleb/SpeakerRec/speaker_verification_cosine.py:32-156](). Embeddings are extracted for enrollment and test audio segments, and similarity is computed using `torch.nn.CosineSimilarity`. Optional score normalization techniques (`z-norm`, `t-norm`, `s-norm`) utilize a background cohort of training embeddings to calibrate scores.
2. **PLDA Scoring**: Implemented in `recipes/VoxCeleb/SpeakerRec/speaker_verification_plda.py` [recipes/VoxCeleb/SpeakerRec/speaker_verification_plda.py:37-111](). Embeddings are stored in `StatObject_SB` containers [recipes/VoxCeleb/SpeakerRec/speaker_verification_plda.py:93-100]() and evaluated using `fast_PLDA_scoring` from `speechbrain.processing.PLDA_LDA`.

Sources: [recipes/VoxCeleb/SpeakerRec/speaker_verification_cosine.py:32-156](), [recipes/VoxCeleb/SpeakerRec/speaker_verification_plda.py:37-147]()

---

## 2. Speaker Diarization Pipeline (AMI Corpus)

The speaker diarization recipe for the AMI corpus (`recipes/AMI/Diarization/experiment.py`) addresses the "who spoke when" task by leveraging deep speaker embeddings extracted via pretrained models, followed by clustering backends.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_AMI["AMI XML Annotations"]
        NL_Emb["Deep Embedding Extraction<br/>(ECAPA-TDNN / X-vector)"]
        NL_Cluster["Spectral / K-means / AHC Clustering"]
        NL_Eval["Diarization Error Rate (DER) Evaluation"]
    end

    subgraph "CodeEntitySpace"
        CE_Prep["prepare_ami()<br/>[recipes/AMI/ami_prepare.py:23-80]()"]
        CE_Loop["embedding_computation_loop()<br/>[recipes/AMI/Diarization/experiment.py:78-136]()"]
        CE_Stat["StatObject_SB<br/>[recipes/AMI/Diarization/experiment.py:118-125]()"]
        CE_Backends["do_spec_clustering() / do_kmeans_clustering() / do_AHC()<br/>[recipes/AMI/Diarization/experiment.py:279-299]()"]
        CE_Eval["DER()<br/>[recipes/AMI/Diarization/experiment.py:338-343]()"]
    end

    NL_AMI --> CE_Prep
    CE_Prep --> CE_Loop
    CE_Loop --> CE_Stat
    CE_Stat --> CE_Backends
    CE_Backends --> CE_Eval
```

**Figure 2**: AMI Diarization pipeline bridging conceptual stages to code execution functions.

Sources: [recipes/AMI/Diarization/experiment.py:1-671](), [recipes/AMI/ami_prepare.py:23-80]()

### Data Preparation and RTTM Generation

The data preparation script (`recipes/AMI/ami_prepare.py`) parses manual XML transcript annotations into Rich Transcription Time Marked (RTTM) format and JSON subsegment lists [recipes/AMI/ami_prepare.py:23-180](). 

- **RTTM Creation**: `prepare_segs_for_RTTM()` [recipes/AMI/ami_prepare.py:237-300]() extracts speaker bounds and writes reference RTTM files (`fullref_ami_*.rttm`).
- **Subsegmentation**: `prepare_metadata()` [recipes/AMI/ami_prepare.py:401-518]() slices continuous speech into overlapping subsegments (default: 3.0s duration, 1.5s overlap) to feed embedding models.

Sources: [recipes/AMI/ami_prepare.py:23-518]()

### Clustering Backends

Extracted embeddings are grouped into speaker clusters per recording using `StatObject_SB` [recipes/AMI/Diarization/experiment.py:118-125]() via three supported backends:

| Backend | Function / Module | Affinity Type | Description |
| :--- | :--- | :--- | :--- |
| **Spectral Clustering (SC)** | `diar.do_spec_clustering()` | `cos` or `nn` | Uses eigengap or oracle speaker count with affinity thresholding. |
| **K-means** | `diar.do_kmeans_clustering()` | `cos` | Partitions embeddings into $K$ clusters (requires oracle or estimated speaker count). |
| **Agglomerative Hierarchical (AHC)** | `diar.do_AHC()` | Distance matrix | Merges clusters hierarchically based on cosine distance thresholds. |

Sources: [recipes/AMI/Diarization/experiment.py:266-299]()

### Evaluation Metrics

Diarization performance is measured using Diarization Error Rate (DER) computed by `speechbrain.utils.DER` [recipes/AMI/Diarization/experiment.py:338-343](). 

$$\text{DER} = \frac{\text{Missed Speech} + \text{False Alarm} + \text{Speaker Error}}{\text{Total Reference Speech}}$$

Evaluation parameters typically ignore overlapping speech (`ignore_overlap=True`) and apply a forgiveness collar (`forgiveness_collar=0.25` seconds) at segment boundaries.

Sources: [recipes/AMI/Diarization/experiment.py:338-343](), [recipes/AMI/Diarization/README.md:21-30]()

---

# Page: Classification, SLU and Translation Tasks

# Classification, SLU and Translation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/CVSS/S2ST/hparams/train_fr-en.yaml](recipes/CVSS/S2ST/hparams/train_fr-en.yaml)
- [recipes/CommonLanguage/common_language_prepare.py](recipes/CommonLanguage/common_language_prepare.py)
- [recipes/CommonLanguage/lang_id/README.md](recipes/CommonLanguage/lang_id/README.md)
- [recipes/CommonLanguage/lang_id/common_language_prepare.py](recipes/CommonLanguage/lang_id/common_language_prepare.py)
- [recipes/CommonLanguage/lang_id/hparams/train_ecapa_tdnn.yaml](recipes/CommonLanguage/lang_id/hparams/train_ecapa_tdnn.yaml)
- [recipes/CommonLanguage/lang_id/train.py](recipes/CommonLanguage/lang_id/train.py)
- [recipes/CommonVoice/ASR/CTC/train_with_wav2vec.py](recipes/CommonVoice/ASR/CTC/train_with_wav2vec.py)
- [recipes/CommonVoice/ASR/seq2seq/train.py](recipes/CommonVoice/ASR/seq2seq/train.py)
- [recipes/CommonVoice/ASR/seq2seq/train_with_wav2vec.py](recipes/CommonVoice/ASR/seq2seq/train_with_wav2vec.py)
- [recipes/CommonVoice/ASR/transducer/train.py](recipes/CommonVoice/ASR/transducer/train.py)
- [recipes/CommonVoice/ASR/transformer/train.py](recipes/CommonVoice/ASR/transformer/train.py)
- [recipes/CommonVoice/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml](recipes/CommonVoice/self-supervised-learning/wav2vec2/hparams/wav2vec2_base.yaml)
- [recipes/DVoice/ASR/CTC/train_with_wav2vec2.py](recipes/DVoice/ASR/CTC/train_with_wav2vec2.py)
- [recipes/ESC50/classification/README.md](recipes/ESC50/classification/README.md)
- [recipes/ESC50/classification/confusion_matrix_fig.py](recipes/ESC50/classification/confusion_matrix_fig.py)
- [recipes/ESC50/classification/esc50_prepare.py](recipes/ESC50/classification/esc50_prepare.py)
- [recipes/ESC50/classification/extra_requirements.txt](recipes/ESC50/classification/extra_requirements.txt)
- [recipes/ESC50/esc50_prepare.py](recipes/ESC50/esc50_prepare.py)
- [recipes/ESC50/interpret/README.md](recipes/ESC50/interpret/README.md)
- [recipes/ESC50/interpret/esc50_prepare.py](recipes/ESC50/interpret/esc50_prepare.py)
- [recipes/ESC50/interpret/extra_requirements.txt](recipes/ESC50/interpret/extra_requirements.txt)
- [recipes/ESC50/interpret/hparams/l2i_cnn14.yaml](recipes/ESC50/interpret/hparams/l2i_cnn14.yaml)
- [recipes/ESC50/interpret/hparams/nmf.yaml](recipes/ESC50/interpret/hparams/nmf.yaml)
- [recipes/ESC50/interpret/hparams/piq.yaml](recipes/ESC50/interpret/hparams/piq.yaml)
- [recipes/ESC50/interpret/interpret_amt.py](recipes/ESC50/interpret/interpret_amt.py)
- [recipes/ESC50/interpret/train_l2i.py](recipes/ESC50/interpret/train_l2i.py)
- [recipes/ESC50/interpret/train_nmf.py](recipes/ESC50/interpret/train_nmf.py)
- [recipes/ESC50/interpret/train_piq.py](recipes/ESC50/interpret/train_piq.py)
- [recipes/Fisher-Callhome-Spanish/README.md](recipes/Fisher-Callhome-Spanish/README.md)
- [recipes/Fisher-Callhome-Spanish/ST/transformer/hparams/conformer.yaml](recipes/Fisher-Callhome-Spanish/ST/transformer/hparams/conformer.yaml)
- [recipes/Fisher-Callhome-Spanish/ST/transformer/hparams/transformer.yaml](recipes/Fisher-Callhome-Spanish/ST/transformer/hparams/transformer.yaml)
- [recipes/Fisher-Callhome-Spanish/ST/transformer/train.py](recipes/Fisher-Callhome-Spanish/ST/transformer/train.py)
- [recipes/Fisher-Callhome-Spanish/Tokenizer/fisher_callhome_prepare.py](recipes/Fisher-Callhome-Spanish/Tokenizer/fisher_callhome_prepare.py)
- [recipes/Fisher-Callhome-Spanish/Tokenizer/hparams/train_bpe_1k.yaml](recipes/Fisher-Callhome-Spanish/Tokenizer/hparams/train_bpe_1k.yaml)
- [recipes/Fisher-Callhome-Spanish/Tokenizer/train.py](recipes/Fisher-Callhome-Spanish/Tokenizer/train.py)
- [recipes/Fisher-Callhome-Spanish/extra_requirements.txt](recipes/Fisher-Callhome-Spanish/extra_requirements.txt)
- [recipes/Fisher-Callhome-Spanish/fisher_callhome_prepare.py](recipes/Fisher-Callhome-Spanish/fisher_callhome_prepare.py)
- [recipes/Google-speech-commands/README.md](recipes/Google-speech-commands/README.md)
- [recipes/Google-speech-commands/hparams/xvect.yaml](recipes/Google-speech-commands/hparams/xvect.yaml)
- [recipes/Google-speech-commands/hparams/xvect_leaf.yaml](recipes/Google-speech-commands/hparams/xvect_leaf.yaml)
- [recipes/Google-speech-commands/prepare_GSC.py](recipes/Google-speech-commands/prepare_GSC.py)
- [recipes/Google-speech-commands/train.py](recipes/Google-speech-commands/train.py)
- [recipes/IEMOCAP/README.md](recipes/IEMOCAP/README.md)
- [recipes/IEMOCAP/emotion_recognition/hparams/train.yaml](recipes/IEMOCAP/emotion_recognition/hparams/train.yaml)
- [recipes/IEMOCAP/emotion_recognition/hparams/train_with_wav2vec2.yaml](recipes/IEMOCAP/emotion_recognition/hparams/train_with_wav2vec2.yaml)
- [recipes/IEMOCAP/emotion_recognition/iemocap_prepare.py](recipes/IEMOCAP/emotion_recognition/iemocap_prepare.py)
- [recipes/IEMOCAP/emotion_recognition/train.py](recipes/IEMOCAP/emotion_recognition/train.py)
- [recipes/IEMOCAP/emotion_recognition/train_with_wav2vec2.py](recipes/IEMOCAP/emotion_recognition/train_with_wav2vec2.py)
- [recipes/IWSLT22_lowresource/AST/transformer/hparams/train_samu_mbart_st.yaml](recipes/IWSLT22_lowresource/AST/transformer/hparams/train_samu_mbart_st.yaml)
- [recipes/IWSLT22_lowresource/AST/transformer/hparams/train_samu_nllb_st.yaml](recipes/IWSLT22_lowresource/AST/transformer/hparams/train_samu_nllb_st.yaml)
- [recipes/IWSLT22_lowresource/AST/transformer/hparams/train_w2v2_mbart_st.yaml](recipes/IWSLT22_lowresource/AST/transformer/hparams/train_w2v2_mbart_st.yaml)
- [recipes/IWSLT22_lowresource/AST/transformer/hparams/train_w2v2_nllb_st.yaml](recipes/IWSLT22_lowresource/AST/transformer/hparams/train_w2v2_nllb_st.yaml)
- [recipes/IWSLT22_lowresource/AST/transformer/hparams/train_w2v2_st.yaml](recipes/IWSLT22_lowresource/AST/transformer/hparams/train_w2v2_st.yaml)
- [recipes/LJSpeech/TTS/tacotron2/ljspeech_prepare.py](recipes/LJSpeech/TTS/tacotron2/ljspeech_prepare.py)
- [recipes/LibriParty/VAD/README.md](recipes/LibriParty/VAD/README.md)
- [recipes/LibriParty/VAD/commonlanguage_prepare.py](recipes/LibriParty/VAD/commonlanguage_prepare.py)
- [recipes/LibriParty/VAD/data_augment.py](recipes/LibriParty/VAD/data_augment.py)
- [recipes/LibriParty/VAD/hparams/train.yaml](recipes/LibriParty/VAD/hparams/train.yaml)
- [recipes/LibriParty/VAD/libriparty_prepare.py](recipes/LibriParty/VAD/libriparty_prepare.py)
- [recipes/LibriParty/VAD/musan_prepare.py](recipes/LibriParty/VAD/musan_prepare.py)
- [recipes/LibriParty/VAD/train.py](recipes/LibriParty/VAD/train.py)
- [recipes/LibriParty/generate_dataset/README.md](recipes/LibriParty/generate_dataset/README.md)
- [recipes/LibriParty/generate_dataset/create_custom_dataset.py](recipes/LibriParty/generate_dataset/create_custom_dataset.py)
- [recipes/LibriParty/generate_dataset/dataset.yaml](recipes/LibriParty/generate_dataset/dataset.yaml)
- [recipes/LibriParty/generate_dataset/download_required_data.py](recipes/LibriParty/generate_dataset/download_required_data.py)
- [recipes/LibriParty/generate_dataset/get_dataset_from_metadata.py](recipes/LibriParty/generate_dataset/get_dataset_from_metadata.py)
- [recipes/LibriParty/generate_dataset/local/__init__.py](recipes/LibriParty/generate_dataset/local/__init__.py)
- [recipes/LibriParty/generate_dataset/local/create_mixtures_from_metadata.py](recipes/LibriParty/generate_dataset/local/create_mixtures_from_metadata.py)
- [recipes/LibriParty/generate_dataset/local/create_mixtures_metadata.py](recipes/LibriParty/generate_dataset/local/create_mixtures_metadata.py)
- [recipes/LibriParty/generate_dataset/local/resample_folder.py](recipes/LibriParty/generate_dataset/local/resample_folder.py)
- [recipes/MEDIA/ASR/CTC/README.md](recipes/MEDIA/ASR/CTC/README.md)
- [recipes/MEDIA/ASR/CTC/hparams/train_hf_wav2vec.yaml](recipes/MEDIA/ASR/CTC/hparams/train_hf_wav2vec.yaml)
- [recipes/MEDIA/ASR/CTC/media_prepare.py](recipes/MEDIA/ASR/CTC/media_prepare.py)
- [recipes/MEDIA/ASR/CTC/train_hf_wav2vec.py](recipes/MEDIA/ASR/CTC/train_hf_wav2vec.py)
- [recipes/MEDIA/README.md](recipes/MEDIA/README.md)
- [recipes/MEDIA/SLU/CTC/README.md](recipes/MEDIA/SLU/CTC/README.md)
- [recipes/MEDIA/SLU/CTC/hparams/train_hf_wav2vec_full.yaml](recipes/MEDIA/SLU/CTC/hparams/train_hf_wav2vec_full.yaml)
- [recipes/MEDIA/SLU/CTC/hparams/train_hf_wav2vec_relax.yaml](recipes/MEDIA/SLU/CTC/hparams/train_hf_wav2vec_relax.yaml)
- [recipes/MEDIA/SLU/CTC/train_hf_wav2vec.py](recipes/MEDIA/SLU/CTC/train_hf_wav2vec.py)
- [recipes/MEDIA/media_prepare.py](recipes/MEDIA/media_prepare.py)
- [recipes/SEP-28k/stuttering-detection/README.md](recipes/SEP-28k/stuttering-detection/README.md)
- [recipes/SEP-28k/stuttering-detection/extra_requirements.txt](recipes/SEP-28k/stuttering-detection/extra_requirements.txt)
- [recipes/SEP-28k/stuttering-detection/hparams/train.yaml](recipes/SEP-28k/stuttering-detection/hparams/train.yaml)
- [recipes/SEP-28k/stuttering-detection/sep28k_prepare.py](recipes/SEP-28k/stuttering-detection/sep28k_prepare.py)
- [recipes/SEP-28k/stuttering-detection/train.py](recipes/SEP-28k/stuttering-detection/train.py)
- [recipes/SLURP/README.md](recipes/SLURP/README.md)
- [recipes/SLURP/direct/train_with_wav2vec2.py](recipes/SLURP/direct/train_with_wav2vec2.py)
- [recipes/SLURP/extra_requirements.txt](recipes/SLURP/extra_requirements.txt)
- [recipes/UrbanSound8k/README.md](recipes/UrbanSound8k/README.md)
- [recipes/UrbanSound8k/SoundClassification/UrbanSound8k/FREESOUNDCREDITS.txt](recipes/UrbanSound8k/SoundClassification/UrbanSound8k/FREESOUNDCREDITS.txt)
- [recipes/UrbanSound8k/SoundClassification/UrbanSound8k/metadata/UrbanSound8K.csv](recipes/UrbanSound8k/SoundClassification/UrbanSound8k/metadata/UrbanSound8K.csv)
- [recipes/UrbanSound8k/SoundClassification/UrbanSound8k/metadata/UrbanSound8k_speechbrain.csv](recipes/UrbanSound8k/SoundClassification/UrbanSound8k/metadata/UrbanSound8k_speechbrain.csv)
- [recipes/UrbanSound8k/SoundClassification/confusion_matrix_fig.py](recipes/UrbanSound8k/SoundClassification/confusion_matrix_fig.py)
- [recipes/UrbanSound8k/SoundClassification/custom_model.py](recipes/UrbanSound8k/SoundClassification/custom_model.py)
- [recipes/UrbanSound8k/SoundClassification/hparams/train_ecapa_tdnn.yaml](recipes/UrbanSound8k/SoundClassification/hparams/train_ecapa_tdnn.yaml)
- [recipes/VoxLingua107/lang_id/README.md](recipes/VoxLingua107/lang_id/README.md)
- [recipes/ZaionEmotionDataset/README.md](recipes/ZaionEmotionDataset/README.md)
- [recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_EMOVDB.py](recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_EMOVDB.py)
- [recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_ESD.py](recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_ESD.py)
- [recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_IEMOCAP.py](recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_IEMOCAP.py)
- [recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_JLCORPUS.py](recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_JLCORPUS.py)
- [recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_RAVDESS.py](recipes/ZaionEmotionDataset/emotion_diarization/datasets/prepare_RAVDESS.py)
- [recipes/ZaionEmotionDataset/emotion_diarization/datasets/vad.py](recipes/ZaionEmotionDataset/emotion_diarization/datasets/vad.py)
- [recipes/ZaionEmotionDataset/emotion_diarization/hparams/train.yaml](recipes/ZaionEmotionDataset/emotion_diarization/hparams/train.yaml)
- [recipes/ZaionEmotionDataset/emotion_diarization/train.py](recipes/ZaionEmotionDataset/emotion_diarization/train.py)
- [recipes/ZaionEmotionDataset/emotion_diarization/zed_prepare.py](recipes/ZaionEmotionDataset/emotion_diarization/zed_prepare.py)
- [recipes/timers-and-such/decoupled/hparams/train_LS_LM.yaml](recipes/timers-and-such/decoupled/hparams/train_LS_LM.yaml)
- [recipes/timers-and-such/decoupled/hparams/train_TAS_LM.yaml](recipes/timers-and-such/decoupled/hparams/train_TAS_LM.yaml)
- [recipes/timers-and-such/decoupled/train.py](recipes/timers-and-such/decoupled/train.py)
- [recipes/timers-and-such/direct/hparams/train.yaml](recipes/timers-and-such/direct/hparams/train.yaml)
- [recipes/timers-and-such/direct/run.sh](recipes/timers-and-such/direct/run.sh)
- [recipes/timers-and-such/direct/train.py](recipes/timers-and-such/direct/train.py)
- [recipes/timers-and-such/direct/train_with_wav2vec2.py](recipes/timers-and-such/direct/train_with_wav2vec2.py)
- [recipes/timers-and-such/multistage/hparams/train_LS_LM.yaml](recipes/timers-and-such/multistage/hparams/train_LS_LM.yaml)
- [recipes/timers-and-such/multistage/hparams/train_TAS_LM.yaml](recipes/timers-and-such/multistage/hparams/train_TAS_LM.yaml)
- [recipes/timers-and-such/multistage/train.py](recipes/timers-and-such/multistage/train.py)
- [recipes/timers-and-such/prepare.py](recipes/timers-and-such/prepare.py)
- [speechbrain/inference/diarization.py](speechbrain/inference/diarization.py)
- [speechbrain/lobes/models/L2I.py](speechbrain/lobes/models/L2I.py)
- [speechbrain/lobes/models/PIQ.py](speechbrain/lobes/models/PIQ.py)
- [speechbrain/lobes/models/segan_model.py](speechbrain/lobes/models/segan_model.py)
- [speechbrain/lobes/models/transformer/TransformerST.py](speechbrain/lobes/models/transformer/TransformerST.py)
- [speechbrain/nnet/loss/stoi_loss.py](speechbrain/nnet/loss/stoi_loss.py)
- [speechbrain/utils/EDER.py](speechbrain/utils/EDER.py)
- [tests/recipes/CommonLanguage.csv](tests/recipes/CommonLanguage.csv)
- [tests/recipes/ESC50.csv](tests/recipes/ESC50.csv)
- [tests/recipes/IEMOCAP.csv](tests/recipes/IEMOCAP.csv)
- [tests/recipes/IWSLT22_lowresource.csv](tests/recipes/IWSLT22_lowresource.csv)
- [tests/recipes/SEP-28k.csv](tests/recipes/SEP-28k.csv)
- [tests/recipes/ZaionEmotionDataset.csv](tests/recipes/ZaionEmotionDataset.csv)
- [tests/samples/annotation/ASR_train.csv](tests/samples/annotation/ASR_train.csv)
- [tests/samples/annotation/VAD_dev_root.json](tests/samples/annotation/VAD_dev_root.json)
- [tests/samples/annotation/VAD_train_root.json](tests/samples/annotation/VAD_train_root.json)
- [tests/samples/annotation/multi_annotation.csv](tests/samples/annotation/multi_annotation.csv)
- [tests/samples/annotation/speech.csv](tests/samples/annotation/speech.csv)
- [tests/samples/annotation/verification.txt](tests/samples/annotation/verification.txt)

</details>



This page covers SpeechBrain recipes and modules dedicated to classification tasks (language identification, emotion recognition, sound classification), model interpretability frameworks (Listen-to-Interpret, PIQ, L-MAC), Spoken Language Understanding (SLU), Voice Activity Detection (VAD), and speech translation. These systems leverage core SpeechBrain building blocks, HuggingFace integrations, and custom hyperparameter YAML setups to process non-ASR and non-speaker recognition downstream targets.

---

## 1. Language, Emotion, and Sound Classification

SpeechBrain provides robust training pipelines for classification tasks across varying domains: language identification (LID), emotion recognition, and environmental sound classification.

### Language Identification (CommonLanguage and VoxLingua107)
The CommonLanguage and VoxLingua107 recipes train embedding extractors (such as `ECAPA_TDNN`) followed by classification heads using cross-entropy or additive angular margin losses [recipes/CommonLanguage/lang_id/hparams/train_ecapa_tdnn.yaml:130-143](). 
- **Data Pipelines**: VoxLingua107 uses a WebDataset streaming pipeline via shards to prevent heavy disk loads during large-scale training [recipes/VoxLingua107/lang_id/README.md:11-16](). CommonLanguage utilizes standard manifest CSV configurations `train_csv`, `dev_csv`, and `test_csv` [recipes/CommonLanguage/lang_id/hparams/train_ecapa_tdnn.yaml:20-22]().
- **Brain Implementation**: The `LID` class inherits from `sb.Brain` and orchestrates feature extraction, normalization, and metric accumulation [recipes/CommonLanguage/lang_id/train.py:27-183]().

### Emotion Recognition (IEMOCAP)
The IEMOCAP recipe processes categorical or dimensional emotion labels using feature extractors and recurrent or transformer neural network modules [recipes/IEMOCAP/emotion_recognition/train.py](). It applies waveform augmentations (`AddNoise`, `AddReverb`) via the `Augmenter` class to enhance robustness against acoustic variability.

### Sound Classification (ESC50 and UrbanSound8k)
The ESC50 recipes support multiple model architectures including `CNN14`, `Conv2d`, `FocalNet`, and `ViT` [recipes/ESC50/classification/README.md:36-74](). Training routines process log-spectra or log-mel filterbanks (`speechbrain.lobes.features.Fbank`), optimizing multi-class cross-entropy objectives.

```mermaid
graph TD
    A["RawAudioInput"] --> B["FbankFeatureExtraction"]
    B --> C["InputNormalization"]
    C --> D["EmbeddingModel / ECAPA_TDNN / CNN14"]
    D --> E["ClassifierHead"]
    E --> F["LogSoftmaxWrapper / CrossEntropyLoss"]
    
    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
    B -.-> B_Code["speechbrain.lobes.features.Fbank"]
    C -.-> C_Code["speechbrain.processing.features.InputNormalization"]
    D -.-> D_Code["speechbrain.lobes.models.ECAPA_TDNN.ECAPA_TDNN"]
    E -.-> E_Code["speechbrain.lobes.models.ECAPA_TDNN.Classifier"]
    F -.-> F_Code["speechbrain.nnet.losses.LogSoftmaxWrapper"]
```
*Figure 1: Classification task data flow bridging natural language description to SpeechBrain code entities.*

**Sources:**
- `recipes/CommonLanguage/lang_id/train.py` [recipes/CommonLanguage/lang_id/train.py:27-183]()
- `recipes/CommonLanguage/lang_id/hparams/train_ecapa_tdnn.yaml` [recipes/CommonLanguage/lang_id/hparams/train_ecapa_tdnn.yaml:20-163]()
- `recipes/VoxLingua107/lang_id/README.md` [recipes/VoxLingua107/lang_id/README.md:11-16]()
- `recipes/ESC50/classification/README.md` [recipes/ESC50/classification/README.md:36-74]()

---

## 2. Model Interpretability Framework (L2I, PIQ, L-MAC, AMT)

SpeechBrain implements several post-hoc and by-design interpretability modules designed to explain predictions made by acoustic classifiers:

- **Listen-to-Interpret (L2I)**: Uses Non-Negative Matrix Factorization (NMF) to reconstruct hidden representations from intermediate classifier layers and generate an interpretable audio signal [speechbrain/lobes/models/L2I.py:1-115](). The `Psi` class converts multi-layer classifier feature maps into NMF activations, while `NMFDecoderAudio` reconstructs spectrograms via a learned dictionary matrix `W` [speechbrain/lobes/models/L2I.py:42-168]().
- **Post-hoc Interpretation via Quantization (PIQ)**: Employs vector quantization on intermediate latent spaces to map model decisions back to quantized representations.
- **Listenable Maps for Audio Classifiers (L-MAC)** and **Activation Map Thresholding (AMT)**: Threshold saliency or activation map norms to extract temporal-spectral localization regions [recipes/ESC50/interpret/README.md:49-140]().

```mermaid
graph TD
    A["ClassifierHiddenRepresentations"] --> B["Psi / PsiOptimized"]
    B --> C["NMFActivations_H"]
    C --> D["NMFDecoderAudio"]
    D --> E["ReconstructedSpectrogram_Xhat"]
    
    sub6["Code Entities"]
    style sub6 fill:none,stroke:none
    B -.-> B_Code["speechbrain.lobes.models.L2I.Psi"]
    D -.-> D_Code["speechbrain.lobes.models.L2I.NMFDecoderAudio"]
```
*Figure 2: L2I interpretability data flow mapping classifier representations to NMF reconstructions.*

**Sources:**
- `speechbrain/lobes/models/L2I.py` [speechbrain/lobes/models/L2I.py:1-174]()
- `recipes/ESC50/interpret/README.md` [recipes/ESC50/interpret/README.md:49-140]()

---

## 3. Spoken Language Understanding (SLU)

SLU tasks map input audio directly to semantic intents, entities, or structured json/token representations. Key datasets supported include SLURP, MEDIA, timers-and-such, and Fluent Speech Commands.

### MEDIA Dataset Preparation and Training
The MEDIA recipe processes complex French audio-to-semantics data using `media_prepare.py` to parse ELRA XML annotations into synchronized train/dev/test CSV manifests [recipes/MEDIA/media_prepare.py:28-185](). 
- **Task Variations**: Supports full concept parsing (retaining specifiers) and relaxed concept parsing (removing specifiers) [recipes/MEDIA/media_prepare.py:58-62]() via `method: relax` or `method: full` in hyperparameters [recipes/MEDIA/SLU/CTC/hparams/train_hf_wav2vec_relax.yaml:24]()
- **Models**: Integrates HuggingFace pretrained waveform encoders (`Wav2Vec2`) with `VanillaNN` projection heads and CTC loss objectives [recipes/MEDIA/SLU/CTC/train_hf_wav2vec.py:38-99]().

### SLURP and Direct SLU
Recipes such as `recipes/SLURP/direct/train_with_wav2vec2.py` feed wav2vec2 feature representations into sequence-to-sequence decoder blocks (`TransformerDec` / RNN decoders) with beam search decoding to output structured intent strings [recipes/SLURP/direct/train_with_wav2vec2.py:30-62]().

**Sources:**
- `recipes/MEDIA/media_prepare.py` [recipes/MEDIA/media_prepare.py:28-185]()
- `recipes/MEDIA/SLU/CTC/train_hf_wav2vec.py` [recipes/MEDIA/SLU/CTC/train_hf_wav2vec.py:38-99]()
- `recipes/MEDIA/SLU/CTC/hparams/train_hf_wav2vec_relax.yaml` [recipes/MEDIA/SLU/CTC/hparams/train_hf_wav2vec_relax.yaml:24-96]()
- `recipes/SLURP/direct/train_with_wav2vec2.py` [recipes/SLURP/direct/train_with_wav2vec2.py:30-62]()

---

## 4. Voice Activity Detection (VAD) and Specialized Tasks

Voice Activity Detection configurations (such as LibriParty VAD pipelines) segment audio streams into speech and non-speech regions. These tasks rely on frame-level binary classification using time-delay neural networks or recurrent architectures, evaluated via frame-level error rates and ROC-AUC metrics.

**Sources:**
- `recipes/LibriParty/VAD/README.md` [recipes/LibriParty/VAD/README.md:1-50]()

---

## 5. Speech Translation (ST)

Speech Translation tasks (covering Fisher-Callhome Spanish, IWSLT22, CoVoST, and CVSS datasets) translate speech audio in a source language directly into text in a target language. 

### Architecture and Implementation
SpeechBrain implements speech translation using encoder-decoder structures such as `TransformerST` [speechbrain/lobes/models/transformer/TransformerST.py:1-100](). 
- **Encoders**: Process filterbank features or pretrained SSL representations (wav2vec2/HuBERT).
- **Decoders**: Autoregressively generate subword target tokens (managed via SentencePiece tokenizers).
- **Loss Functions**: Cross-entropy sequence loss over target vocabulary tokens, evaluated using BLEU score metrics via `speechbrain.utils.metric_stats` or integration wrappers.

**Sources:**
- `speechbrain/lobes/models/transformer/TransformerST.py` [speechbrain/lobes/models/transformer/TransformerST.py:1-100]()
- `recipes/Fisher-Callhome-Spanish/ST/transformer/hparams/transformer.yaml` [recipes/Fisher-Callhome-Spanish/ST/transformer/hparams/transformer.yaml:1-100]()

---

# Page: Development, Testing and CI

# Development, Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [.github/workflows/verify-docs-gen.yml](.github/workflows/verify-docs-gen.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yamllint.yaml](.yamllint.yaml)
- [lint-requirements.txt](lint-requirements.txt)
- [requirements.txt](requirements.txt)
- [speechbrain/augment/codec.py](speechbrain/augment/codec.py)
- [tests/PRE-RELEASE-TESTS.md](tests/PRE-RELEASE-TESTS.md)
- [tests/consistency/README.md](tests/consistency/README.md)
- [tests/recipes/README.md](tests/recipes/README.md)

</details>



## Purpose and Scope
This page provides a high-level overview of the SpeechBrain developer workflow, encompassing test suites, consistency checks, continuous integration (CI) pipelines, linting enforcement, and the release process. 

As a PARENT page, this document outlines the macro structure of the developer tooling. Detailed technical instructions, individual test implementations, and script references are documented in the respective child pages:
- For unit, integration, doctest, and CSV-driven recipe tests, see [Test Suite and Recipe Tests](#10.1).
- For GitHub Actions workflows, pre-commit integration, linting utilities, and release checklists, see [CI, Linting and Release Process](#10.2).
- For starter project templates and auxiliary developer scripts, see [Templates and Tooling](#10.3).

Sources:
- [tests/recipes/README.md:1-113]()
- [.github/workflows/pythonapp.yml:1-58]()

---

## 10.1 Test Suite and Recipe Tests
SpeechBrain implements a multi-layered testing strategy designed to catch regressions early across models, recipes, and core modules. The test suite is divided into unit tests (`tests/unittests`), integration tests (`tests/integration`), consistency checks (`tests/consistency`), and Python doctests run via `pytest` [.github/workflows/pythonapp.yml:47-58]().

Recipe-level tests are driven by CSV configurations located in `tests/recipes/` [tests/recipes/README.md:79-102](). These tests execute end-to-end training loops on minimal audio samples (`tests/samples/`) to verify that data pipelines, hyperparameter YAML parsing via `hyperpyyaml`, and loss computations execute without throwing errors [tests/recipes/README.md:31-53].

```mermaid
graph TD
    A["DeveloperPush"] --> B["pytest"]
    B --> C["tests/consistency"]
    B --> D["tests/unittests"]
    B --> E["tests/integration"]
    B --> F["doctests/speechbrain"]
    
    subgraph "RecipeTesting"
        G["tests/recipes/DATASET.csv"] --> H["tests.utils.recipe_tests.run_recipe_tests"]
        H --> I["tests/samples/ASR"]
    end

    Sources: [.github/workflows/pythonapp.yml:47-58](), [tests/recipes/README.md:79-102]()
```

For detailed documentation on writing unit tests, configuring `conftest`, and running CSV-driven recipe tests with `tests.utils.recipe_tests`, see [Test Suite and Recipe Tests](#10.1).

Sources:
- [.github/workflows/pythonapp.yml:47-58]()
- [tests/recipes/README.md:79-102]()

---

## 10.2 CI, Linting and Release Process
Continuous Integration in SpeechBrain is handled through GitHub Actions workflows that automatically validate code health on every pull request and push to main branches [.github/workflows/pythonapp.yml:5-10]. The CI harness installs pinned dependencies from `requirements.txt` using `uv`, executes test matrices across multiple Python versions, and verifies that Sphinx documentation builds correctly [.github/workflows/pythonapp.yml:16-34, .github/workflows/verify-docs-gen.yml:10-33].

Code formatting and style consistency are strictly enforced using `pre-commit` hooks `.github/workflows/pre-commit.yml:1-18` executing tools such as `ruff`, `yamllint`, and `codespell` [.pre-commit-config.yaml:16-35]. Prior to version releases, maintainers follow a rigid pre-release testing protocol [tests/PRE-RELEASE-TESTS.md:1-98] to confirm that all HuggingFace hubs, external URLs, and integration layers function as expected.

```mermaid
graph TD
    A["GitHubPullRequest"] --> B[".github/workflows/pythonapp.yml"]
    A --> C[".github/workflows/verify-docs-gen.yml"]
    A --> D[".github/workflows/pre-commit.yml"]

    subgraph "LintingAndHooks"
        D --> E["ruff"]
        D --> F["yamllint"]
        D --> G["codespell"]
    end

    subgraph "CIExecution"
        B --> H["pytestConsistency"]
        B --> I["pytestUnittests"]
        B --> J["pytestDoctests"]
        C --> K["SphinxDocsMakeHtml"]
    end

    Sources: [.github/workflows/pythonapp.yml:1-58](), [.github/workflows/verify-docs-gen.yml:1-33](), [.pre-commit-config.yaml:1-35]()
```

For detailed instructions on local linter configurations, workflow triggers, release tagging, and HuggingFace API compatibility checks, see [CI, Linting and Release Process](#10.2).

Sources:
- [.github/workflows/pythonapp.yml:1-58]()
- [.github/workflows/verify-docs-gen.yml:1-33]()
- [.pre-commit-config.yaml:1-35]()
- [tests/PRE-RELEASE-TESTS.md:1-97]()

---

## 10.3 Templates and Tooling
To streamline the creation of new models and recipes, SpeechBrain provides standardized project templates and helper utilities. These starter projects (located under `templates/` or referenced in recipes) offer boilerplate structures for tasks like automatic speech recognition, speaker identification, and signal enhancement.

Additionally, the codebase includes administrative and diagnostic tools such as `tools/readme_builder.py` for automatically updating performance tables [tests/PRE-RELEASE-TESTS.md:29-32], word error rate evaluation scripts (`compute_wer`), grapheme-to-phoneme conversion (`g2p`), and diarization error rate scoring (`der_eval`).

```mermaid
graph TD
    A["DeveloperWorkspace"] --> B["templates/StarterProjects"]
    A --> C["tools/readme_builder.py"]
    A --> D["tests/PRE-RELEASE-TESTS.md"]
    
    subgraph "EvaluationTools"
        C --> E["PERFORMANCE.md"]
        D --> F["tests/.run-recipe-tests.sh"]
        D --> G["tests/.run-HF-checks.sh"]
    end

    Sources: [tests/PRE-RELEASE-TESTS.md:29-54]()
```

For detailed guides on utilizing starter templates, running hyperparameter optimization with `hpopt`, and executing evaluation or profiling tools, see [Templates and Tooling](#10.3).

Sources:
- [tests/PRE-RELEASE-TESTS.md:29-54]()

---

# Page: Test Suite and Recipe Tests

# Test Suite and Recipe Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conftest.py](conftest.py)
- [docs/coverage.md](docs/coverage.md)
- [recipes/CoVoST/AST/README.md](recipes/CoVoST/AST/README.md)
- [recipes/CoVoST/AST/covost_prepare.py](recipes/CoVoST/AST/covost_prepare.py)
- [recipes/CoVoST/AST/extra_requirements.txt](recipes/CoVoST/AST/extra_requirements.txt)
- [recipes/CoVoST/AST/hparams/conformer.yaml](recipes/CoVoST/AST/hparams/conformer.yaml)
- [recipes/CoVoST/AST/hparams/w2v2_llama3.yaml](recipes/CoVoST/AST/hparams/w2v2_llama3.yaml)
- [recipes/CoVoST/AST/train.py](recipes/CoVoST/AST/train.py)
- [recipes/CoVoST/AST/train_w2v2_llama.py](recipes/CoVoST/AST/train_w2v2_llama.py)
- [recipes/CoVoST/covost_prepare.py](recipes/CoVoST/covost_prepare.py)
- [recipes/LJSpeech/quantization/train.py](recipes/LJSpeech/quantization/train.py)
- [recipes/LibriSpeech/ASR/transformer/README.md](recipes/LibriSpeech/ASR/transformer/README.md)
- [recipes/Voicebank/dereverb/MetricGAN-U/train.py](recipes/Voicebank/dereverb/MetricGAN-U/train.py)
- [recipes/Voicebank/enhance/MetricGAN-U/train.py](recipes/Voicebank/enhance/MetricGAN-U/train.py)
- [recipes/Voicebank/enhance/MetricGAN/train.py](recipes/Voicebank/enhance/MetricGAN/train.py)
- [recipes/VoxLingua107/lang_id/hparams/train_ecapa.yaml](recipes/VoxLingua107/lang_id/hparams/train_ecapa.yaml)
- [speechbrain/__init__.py](speechbrain/__init__.py)
- [speechbrain/integrations/nlp/bleu.py](speechbrain/integrations/nlp/bleu.py)
- [speechbrain/integrations/numba/README.md](speechbrain/integrations/numba/README.md)
- [speechbrain/integrations/numba/__init__.py](speechbrain/integrations/numba/__init__.py)
- [speechbrain/integrations/numba/transducer_loss.py](speechbrain/integrations/numba/transducer_loss.py)
- [speechbrain/lobes/downsampling.py](speechbrain/lobes/downsampling.py)
- [speechbrain/nnet/loss/__init__.py](speechbrain/nnet/loss/__init__.py)
- [templates/enhancement/mini_librispeech_prepare.py](templates/enhancement/mini_librispeech_prepare.py)
- [templates/speech_recognition/ASR/README.md](templates/speech_recognition/ASR/README.md)
- [templates/speech_recognition/ASR/mini_librispeech_prepare.py](templates/speech_recognition/ASR/mini_librispeech_prepare.py)
- [templates/speech_recognition/LM/README.md](templates/speech_recognition/LM/README.md)
- [templates/speech_recognition/LM/extra_requirements.txt](templates/speech_recognition/LM/extra_requirements.txt)
- [templates/speech_recognition/Tokenizer/tokenizer.yaml](templates/speech_recognition/Tokenizer/tokenizer.yaml)
- [templates/speech_recognition/Tokenizer/train.py](templates/speech_recognition/Tokenizer/train.py)
- [tests/.run-HF-checks.sh](tests/.run-HF-checks.sh)
- [tests/.run-doctests.sh](tests/.run-doctests.sh)
- [tests/.run-load-yaml-tests.sh](tests/.run-load-yaml-tests.sh)
- [tests/.run-recipe-tests.sh](tests/.run-recipe-tests.sh)
- [tests/.run-url-checks.sh](tests/.run-url-checks.sh)
- [tests/__init__.py](tests/__init__.py)
- [tests/consistency/DOCSTRINGS.md](tests/consistency/DOCSTRINGS.md)
- [tests/consistency/test_HF_repo.py](tests/consistency/test_HF_repo.py)
- [tests/consistency/test_docstrings.py](tests/consistency/test_docstrings.py)
- [tests/consistency/test_recipe.py](tests/consistency/test_recipe.py)
- [tests/consistency/test_yaml.py](tests/consistency/test_yaml.py)
- [tests/recipes/AMI.csv](tests/recipes/AMI.csv)
- [tests/recipes/CoVoST.csv](tests/recipes/CoVoST.csv)
- [tests/recipes/GigaSpeech.csv](tests/recipes/GigaSpeech.csv)
- [tests/recipes/Google-speech-commands.csv](tests/recipes/Google-speech-commands.csv)
- [tests/recipes/LJSpeech.csv](tests/recipes/LJSpeech.csv)
- [tests/recipes/LibriParty.csv](tests/recipes/LibriParty.csv)
- [tests/recipes/LibriSpeech.csv](tests/recipes/LibriSpeech.csv)
- [tests/recipes/REAL-M.csv](tests/recipes/REAL-M.csv)
- [tests/recipes/SLURP.csv](tests/recipes/SLURP.csv)
- [tests/recipes/TIMIT.csv](tests/recipes/TIMIT.csv)
- [tests/recipes/UrbanSound8k.csv](tests/recipes/UrbanSound8k.csv)
- [tests/recipes/VoxCeleb.csv](tests/recipes/VoxCeleb.csv)
- [tests/recipes/VoxLingua107.csv](tests/recipes/VoxLingua107.csv)
- [tests/recipes/fluent-speech-commands.csv](tests/recipes/fluent-speech-commands.csv)
- [tests/recipes/full_inference.csv](tests/recipes/full_inference.csv)
- [tests/recipes/timers-and-such.csv](tests/recipes/timers-and-such.csv)
- [tests/samples/annotation/ASR_dev.json](tests/samples/annotation/ASR_dev.json)
- [tests/samples/annotation/ASR_test_librispeech_clean.csv](tests/samples/annotation/ASR_test_librispeech_clean.csv)
- [tests/samples/annotation/ASR_train.json](tests/samples/annotation/ASR_train.json)
- [tests/samples/annotation/enhance_dev.json](tests/samples/annotation/enhance_dev.json)
- [tests/samples/annotation/enhance_train.json](tests/samples/annotation/enhance_train.json)
- [tests/utils/check_docstrings.py](tests/utils/check_docstrings.py)
- [tests/utils/check_url.py](tests/utils/check_url.py)

</details>



## Purpose and Scope
This page documents the testing infrastructure, quality assurance pipelines, and validation systems used in SpeechBrain. The test suite spans unit tests, doctests, integration tests, CSV-driven recipe end-to-end tests, and a comprehensive suite of static consistency checks (validating YAML syntax, docstrings, HuggingFace repositories, and remote resource URLs). 

---

## 1. Test Framework and `conftest.py` Setup
SpeechBrain utilizes `pytest` as its primary test runner. The test environment is configured via `conftest.py` at the repository root, which manages command-line options such as test device selection and automatically handles module collection skips for optional or deprecated components.

The `conftest.py` file defines custom pytest hooks [conftest.py:1-11]:
* `pytest_addoption`: Registers custom CLI flags like `--device` (defaulting to `cpu`) [conftest.py:1-3].
* `pytest_generate_tests`: Automatically parametrizes test functions requesting the `device` fixture [conftest.py:5-11].
* `collect_ignore`: Excludes optional integration directories (e.g., `speechbrain/integrations/`) and legacy/deprecated paths from standard test collection [conftest.py:13-23].

```mermaid
graph TD
    A["pytest"] --> B["conftest.py"]
    B --> C["pytest_addoption('--device')"]
    B --> D["pytest_generate_tests"]
    B --> E["collect_ignore (speechbrain/integrations/, deprecated modules)"]
    D --> F["Test Functions (device parameter)"]
    E --> G["Skipped Collection Paths"]
```
Sources: [conftest.py:1-23]()

---

## 2. Unit Tests and Doctests
Unit tests verify individual components under `tests/`, while doctests ensure that inline code examples within docstrings remain accurate and executable.

Doctests are executed via a dedicated shell script `tests/.run-doctests.sh` [tests/.run-doctests.sh:1-10]:
* It queries git-tracked python files using `git ls-files speechbrain` [tests/.run-doctests.sh:9].
* It filters out modules requiring heavy optional dependencies (e.g., `transducer_loss.py`, `bleu.py`, `ctc_segmentation.py`, `integrations/`) [tests/.run-doctests.sh:8].
* It invokes `pytest --doctest-modules` on the filtered files [tests/.run-doctests.sh:9].

```mermaid
graph TD
    A["tests/.run-doctests.sh"] --> B["git ls-files speechbrain"]
    B --> C["Filter out optional dependencies (avoid_list)"]
    C --> D["pytest --doctest-modules"]
    D --> E["Executed Doctests in Source Modules"]
```
Sources: [tests/.run-doctests.sh:1-9]()

---

## 3. CSV-Driven Recipe Tests and Data Flow Testing
To ensure that complex training recipes remain functional, SpeechBrain uses CSV-driven recipe tests located in `tests/recipes/` (e.g., `LibriSpeech.csv` [tests/recipes/LibriSpeech.csv:1-12], `VoxCeleb.csv` [tests/recipes/VoxCeleb.csv:1-8], `LJSpeech.csv` [tests/recipes/LJSpeech.csv:1-9], and `full_inference.csv` [tests/recipes/full_inference.csv:1-7]).

### Recipe CSV Structure and Execution
Each row in a recipe CSV file defines a test case containing:
* `Task`, `Dataset`, `Script_file`, `Hparam_file`, `Data_prep_file`, `Readme_file`
* `Result_url`, `HF_repo`
* `test_debug_flags`: CLI arguments passed during debug runs (e.g., `--skip_prep=True --number_of_epochs=2`) [tests/recipes/LibriSpeech.csv:1-12, tests/recipes/VoxCeleb.csv:1-8]
* `test_debug_checks`: Assertions on generated files and performance bounds (e.g., `"file_exists=[train_log.txt, hyperparams.yaml] performance_check=[...]"` [tests/recipes/LibriSpeech.csv:2])

Recipe tests are executed via `tests/.run-recipe-tests.sh`, which invokes `tests.utils.recipe_tests.run_recipe_tests` [tests/.run-recipe-tests.sh:1-4]. For inference validation, `tests/recipes/full_inference.csv` downloads pre-trained assets and test subsets to verify end-to-end evaluation metrics (e.g., Word Error Rate bounds) [tests/recipes/full_inference.csv:1-7].

```mermaid
graph TD
    A["tests/.run-recipe-tests.sh"] --> B["tests.utils.recipe_tests.run_recipe_tests"]
    B --> C["tests/recipes/*.csv"]
    C --> D["Script_file & Hparam_file"]
    C --> E["test_debug_flags"]
    C --> F["test_debug_checks"]
    D --> G["Execution Engine"]
    E --> G
    G --> H["Assertion Verification (file_exists & performance_check)"]
```
Sources: [tests/recipes/LibriSpeech.csv:1-12](), [tests/recipes/LJSpeech.csv:1-8](), [tests/recipes/VoxCeleb.csv:1-8](), [tests/recipes/full_inference.csv:1-6](), [tests/.run-recipe-tests.sh:1-3]()

---

## 4. Consistency Checks Suite
The `tests/consistency/` directory contains automated checks to verify repository hygiene, metadata correctness, and link validity. These checks are implemented in modules such as `tests/consistency/test_recipe.py` [tests/consistency/test_recipe.py:1-205].

Key consistency checks include:
* **Recipe Coverage (`test_recipe_list`)**: Ensures every HyperPyYAML configuration file in `recipes/` is listed in the corresponding recipe CSV file and includes debug flags [tests/consistency/test_recipe.py:15-86].
* **File Existence (`test_recipe_files` & `test_mandatory_files`)**: Validates that all script paths, hparam paths, data preparation scripts, and README files referenced in CSVs actually exist on disk [tests/consistency/test_recipe.py:88-158].
* **README Links (`test_README_links`)**: Verifies that README files contain correct links to DropBox results and HuggingFace repositories [tests/consistency/test_recipe.py:160-205].
* **YAML and Docstring Validation (`test_yaml.py`, `test_docstrings.py`, `test_HF_repo.py`)**: Checks HyperPyYAML syntax validity, docstring formatting compliance, and HuggingFace repository accessibility.

```mermaid
graph TD
    A["tests/consistency/"] --> B["test_recipe.py"]
    A --> C["test_yaml.py"]
    A --> D["test_docstrings.py"]
    A --> E["test_HF_repo.py"]
    B --> F["test_recipe_list (Hparam coverage)"]
    B --> G["test_recipe_files (Path existence)"]
    B --> H["test_mandatory_files (Required fields)"]
    B --> I["test_README_links (DropBox / HF URLs)"]
    C --> J["HyperPyYAML Parsing Validation"]
    D --> K["Docstring Style Verification"]
    E --> L["HuggingFace Hub Repo Checks"]
```
Sources: [tests/consistency/test_recipe.py:1-204]()

---

# Page: CI, Linting and Release Process

# CI, Linting and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/workflows/newtag.yml](.github/workflows/newtag.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/verify-docs-gen.yml](.github/workflows/verify-docs-gen.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pre-push-config.yaml](.pre-push-config.yaml)
- [.yamllint.yaml](.yamllint.yaml)
- [docs/codereview.md](docs/codereview.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/devtools.md](docs/devtools.md)
- [docs/guidance.md](docs/guidance.md)
- [docs/installation.md](docs/installation.md)
- [docs/newversion.md](docs/newversion.md)
- [lint-requirements.txt](lint-requirements.txt)
- [requirements.txt](requirements.txt)
- [speechbrain/augment/codec.py](speechbrain/augment/codec.py)
- [tests/.run-linters.sh](tests/.run-linters.sh)
- [tests/.run-unittests.sh](tests/.run-unittests.sh)
- [tests/samples/separation_processed_16k/mixture_0_peak_0.5.wav](tests/samples/separation_processed_16k/mixture_0_peak_0.5.wav)
- [tests/samples/separation_processed_16k/mixture_1_peak_0.5.wav](tests/samples/separation_processed_16k/mixture_1_peak_0.5.wav)
- [tests/samples/separation_processed_16k/mixture_2_peak_0.5.wav](tests/samples/separation_processed_16k/mixture_2_peak_0.5.wav)
- [tests/samples/separation_processed_16k/mixture_3_peak_0.5.wav](tests/samples/separation_processed_16k/mixture_3_peak_0.5.wav)
- [tests/samples/separation_processed_16k/source1_0_peak_0.5.wav](tests/samples/separation_processed_16k/source1_0_peak_0.5.wav)
- [tests/samples/separation_processed_16k/source1_1_peak_0.5.wav](tests/samples/separation_processed_16k/source1_1_peak_0.5.wav)
- [tests/samples/separation_processed_16k/source1_2_peak_0.5.wav](tests/samples/separation_processed_16k/source1_2_peak_0.5.wav)
- [tests/samples/separation_processed_16k/source1_3_peak_0.5.wav](tests/samples/separation_processed_16k/source1_3_peak_0.5.wav)
- [tests/samples/separation_processed_16k/source2_0_peak_0.5.wav](tests/samples/separation_processed_16k/source2_0_peak_0.5.wav)
- [tests/samples/separation_processed_16k/source2_1_peak_0.5.wav](tests/samples/separation_processed_16k/source2_1_peak_0.5.wav)
- [tests/utils/README.md](tests/utils/README.md)
- [tests/utils/overrides.yaml](tests/utils/overrides.yaml)
- [tests/utils/refactoring_checks.py](tests/utils/refactoring_checks.py)

</details>



## Purpose and Scope
This page documents the continuous integration (CI) infrastructure, automated linting and formatting tooling, pre-commit and pre-push hook configurations, documentation verification workflows, and the release/publishing process for SpeechBrain. The goal is to maintain code quality, compatibility across Python versions, and reliable distribution via PyPI.

---

## 1. GitHub Actions Workflows and CI Pipeline
SpeechBrain utilizes GitHub Actions to execute automated testing, dependency installation via `uv`, documentation generation checks, and PyPI publishing. The primary workflows are defined in `.github/workflows/`.

The main CI test pipeline is triggered on pushes to `main` and `develop` branches as well as all pull requests (when not marked as draft) `[.github/workflows/pythonapp.yml:5-13]()`. It tests across multiple Python versions using matrix builds and runs consistency tests, unittests, doctests, and integration tests `[.github/workflows/pythonapp.yml:16-58]()`.

```mermaid
graph TD
    Trigger["Push / PR Event"] -->|pythonapp.yml| Matrix[fa:fa-laptop Python Matrix 3.11 / 3.14]
    Matrix -->|install uv & deps| EnvSetup[fa:fa-cogs requirements.txt & torch]
    EnvSetup --> Test1[fa:fa-check pytest tests/consistency]
    EnvSetup --> Test2[fa:fa-check pytest tests/unittests]
    EnvSetup --> Test3[fa:fa-check pytest --doctest-modules speechbrain]
    EnvSetup --> Test4[fa:fa-check pytest tests/integration]
    
    Trigger -->|verify-docs-gen.yml| DocsJob[fa:fa-book Sphinx Docs Build]
    Trigger -->|release.yml| ReleaseJob[fa:fa-rocket PyPI Publish]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: GitHub Actions CI Workflows and Pipeline Execution.*

Sources: `[.github/workflows/pythonapp.yml:1-58](), [.github/workflows/verify-docs-gen.yml:1-33](), [.github/workflows/release.yml:1-30]()`

---

## 2. Local Quality Assurance Hooks
To prevent broken code or failing linters from reaching the remote repository, SpeechBrain provides local hook configurations for `pre-commit` and `pre-push`.

### Pre-commit Configuration
The `.pre-commit-config.yaml` file defines hooks executed prior to committing changes. These include general file cleanups (trailing whitespace, end-of-file fixer, requirements fixer, large file checks) alongside static analysis tools `[.pre-commit-config.yaml:1-45]`.

### Pre-push Configuration
The `.pre-push-config.yaml` configuration executes shell scripts validating linters, unit tests, and doctests before git push operations complete `[.pre-push-config.yaml:1-26]()`.

```mermaid
graph TD
    GitCommit["git commit"] --> PreCommit["fa:fa-shield .pre-commit-config.yaml"]
    PreCommit --> Whitespace["trailing-whitespace"]
    PreCommit --> RuffHook["ruff & ruff-format"]
    PreCommit --> YamlLintHook["yamllint"]
    PreCommit --> SpellCheck["codespell"]

    GitPush["git push"] --> PrePush["fa:fa-shield .pre-push-config.yaml"]
    PrePush --> ScriptLinters["tests/.run-linters.sh"]
    PrePush --> ScriptUnits["tests/.run-unittests.sh"]
    PrePush --> ScriptDocs["tests/.run-doctests.sh"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Local Quality Control via Pre-Commit and Pre-Push Hooks.*

Sources: `[.pre-commit-config.yaml:1-44](), [.pre-push-config.yaml:1-26]()`

---

## 3. Linting, Formatting, and Static Checking Stack
SpeechBrain enforces strict code formatting and correctness rules using a curated toolchain specified in `lint-requirements.txt` `[lint-requirements.txt:1-4]()`.

| Tool | Purpose | Configuration / Integration |
| :--- | :--- | :--- |
| **Ruff** | Fast Python linter and code formatter | `.pre-commit-config.yaml:16-24` |
| **Yamllint** | YAML syntax and style verification | `.pre-commit-config.yaml:25-29` |
| **Codespell** | Spell checker for code and documentation | `.pre-commit-config.yaml:30-44` (ignores `.dict-speechbrain.txt`) |
| **Pytest** | Test runner for consistency, unit, and integration tests | `[.github/workflows/pythonapp.yml:47-58]()` |

Sources: `[lint-requirements.txt:1-4](), [.pre-commit-config.yaml:16-44]()`

---

## 4. Documentation Generation Verification
Documentation integrity is verified automatically in pull requests and pushes via `.github/workflows/verify-docs-gen.yml` `[.github/workflows/verify-docs-gen.yml:1-33]()`. 

The verification job performs the following steps:
1. Sets up Python 3.12 `[.github/workflows/verify-docs-gen.yml:20-23]()`.
2. Installs `sphinx>=7.4.1,<9.0`, core requirements, and documentation requirements `[.github/workflows/verify-docs-gen.yml:26-28]()`.
3. Compiles the documentation in `docs/` using `SPHINXOPTS="-j=auto" make html` `[.github/workflows/verify-docs-gen.yml:30-33]()`.

Sources: `[.github/workflows/verify-docs-gen.yml:1-33]()`

---

## 5. Versioning and Release Process
When a new release tag is published on GitHub, the release workflow automatically packages and publishes the toolkit to PyPI `[.github/workflows/release.yml:1-30]()`.

```mermaid
graph TD
    GitHubRelease["GitHub Release Published"] -->|release.yml trigger| SetupPy[fa:fa-python Setup Python 3.12]
    SetupPy --> BuildPkg[fa:fa-box python -m build --sdist --wheel]
    BuildPkg --> PublishPyPI[fa:fa-cloud-upload pypa/gh-action-pypi-publish]
    PublishPyPI --> PyPI[fa:fa-globe PyPI Repository]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 3: PyPI Release Publishing Pipeline.*

Sources: `[.github/workflows/release.yml:1-30]()`

---

# Page: Templates and Tooling

# Templates and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/notebook-header.md](docs/tutorials/notebook-header.md)
- [pytest.ini](pytest.ini)
- [recipes/AISHELL-1/Tokenizer/README.md](recipes/AISHELL-1/Tokenizer/README.md)
- [recipes/UrbanSound8k/SoundClassification/UrbanSound8k/UrbanSound8K_README.txt](recipes/UrbanSound8k/SoundClassification/UrbanSound8k/UrbanSound8K_README.txt)
- [speechbrain/utils/hpopt.py](speechbrain/utils/hpopt.py)
- [templates/enhancement/README.md](templates/enhancement/README.md)
- [templates/enhancement/custom_model.py](templates/enhancement/custom_model.py)
- [templates/enhancement/enhance_file.py](templates/enhancement/enhance_file.py)
- [templates/enhancement/inference.yaml](templates/enhancement/inference.yaml)
- [templates/enhancement/train.py](templates/enhancement/train.py)
- [templates/enhancement/train.yaml](templates/enhancement/train.yaml)
- [templates/hyperparameter_optimization_speaker_id/README.md](templates/hyperparameter_optimization_speaker_id/README.md)
- [templates/hyperparameter_optimization_speaker_id/train.py](templates/hyperparameter_optimization_speaker_id/train.py)
- [templates/speaker_id/README.md](templates/speaker_id/README.md)
- [templates/speaker_id/custom_model.py](templates/speaker_id/custom_model.py)
- [templates/speaker_id/mini_librispeech_prepare.py](templates/speaker_id/mini_librispeech_prepare.py)
- [templates/speech_recognition/ASR/train.py](templates/speech_recognition/ASR/train.py)
- [templates/speech_recognition/ASR/train.yaml](templates/speech_recognition/ASR/train.yaml)
- [templates/speech_recognition/LM/RNNLM.yaml](templates/speech_recognition/LM/RNNLM.yaml)
- [templates/speech_recognition/LM/custom_model.py](templates/speech_recognition/LM/custom_model.py)
- [templates/speech_recognition/LM/train.py](templates/speech_recognition/LM/train.py)
- [templates/speech_recognition/README.md](templates/speech_recognition/README.md)
- [templates/speech_recognition/mini_librispeech_prepare.py](templates/speech_recognition/mini_librispeech_prepare.py)
- [tests/templates/fetching_ddp_dynbatch_finetuning/ASR.yaml](tests/templates/fetching_ddp_dynbatch_finetuning/ASR.yaml)
- [tools/tutorial-cell-updater.py](tools/tutorial-cell-updater.py)

</details>



This page documents SpeechBrain's starter project templates (`speech_recognition`, `speaker_id`, `enhancement`, and hyperparameter optimization configurations) and developer tooling/utility scripts (such as `hpopt` wrappers and documentation/tutorial maintenance scripts). These starter projects provide robust, self-contained reference implementations designed to be copied and modified for custom speech tasks.

---

## 1. Starter Templates Architecture and Workflow

SpeechBrain provides minimal, fully working templates for standard speech processing tasks under the `templates/` directory. Each template includes a self-contained data preparation script, a model definition file (`custom_model.py`), a training script (`train.py`), and a configuration file (`train.yaml`) driven by `HyperPyYAML`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["SpeechRecognitionTemplate"]
        B["SpeakerIdentificationTemplate"]
        C["SpeechEnhancementTemplate"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["templates/speech_recognition/ASR/train.py:ASR"]
        E["templates/speaker_id/mini_librispeech_prepare.py:prepare_mini_librispeech"]
        F["templates/enhancement/train.py:SEBrain"]
        G["templates/speech_recognition/LM/custom_model.py:CustomModel"]
    end

    A --> D
    A --> G
    B --> E
    C --> F

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Mapping natural language starter projects to their respective core code entities.*

### Speech Recognition Template
Located in `templates/speech_recognition/`, this template implements an end-to-end attention-based automatic speech recognition (ASR) system combined with CTC loss, an encoder-decoder architecture, and beam search decoding backed by an RNN language model [templates/speech_recognition/README.md:1-36]().
- **Data Preparation**: `mini_librispeech_prepare.py` downloads Mini LibriSpeech and sets up JSON manifests [templates/speech_recognition/mini_librispeech_prepare.py]().
- **Model Execution**: The `ASR` class inherits from `sb.Brain` [templates/speech_recognition/ASR/train.py:59-60]() and implements `compute_forward()` to process acoustic features through the encoder, embedding layers, and decoder [templates/speech_recognition/ASR/train.py:62-116]().
- **Configurations**: `train.yaml` sets hyperparameters, augmentation pipelines (waveform and feature-level), and checkpointers [templates/speech_recognition/ASR/train.yaml:1-159]().

### Speaker Identification Template
Located in `templates/speaker_id/`, this template provides a pipeline for training speaker classification or verification models [templates/speaker_id/README.md:1-31]().
- **Data Handling**: `prepare_mini_librispeech()` splits utterances across training, validation, and test sets based on speaker identities [templates/speaker_id/mini_librispeech_prepare.py:25-88]().
- **Custom Architectures**: Uses `custom_model.py` to define embedding extractors and classification layers [templates/speaker_id/custom_model.py]().

### Speech Enhancement Template
Located in `templates/enhancement/`, this template demonstrates spectral masking and time-domain resynthesis for noise reduction [templates/enhancement/train.py:1-20]().
- **Brain Implementation**: `SEBrain` [templates/speech_recognition/ASR/train.py:59-60] / [templates/enhancement/train.py:32-33]() overrides `compute_forward()` to compute STFT features, apply spectral masks via signal approximation (SA), and reconstruct waveforms using `compute_ISTFT` [templates/enhancement/train.py:35-74]().
- **Objectives**: Evaluates Mean Squared Error (MSE) loss on logarithmic spectral features alongside Perceptual Evaluation of Speech Quality (PESQ) or Short-Time Objective Intelligibility (`stoi_metric`) [templates/enhancement/train.py:97-143]().

Sources:
- `templates/speech_recognition/README.md`
- `templates/speech_recognition/ASR/train.py`
- `templates/speech_recognition/ASR/train.yaml`
- `templates/speaker_id/README.md`
- `templates/speaker_id/mini_librispeech_prepare.py`
- `templates/enhancement/train.py`
- `templates/enhancement/train.yaml`

---

## 2. Hyperparameter Optimization Framework (`hpopt`)

SpeechBrain provides native integration for hyperparameter tuning via the `speechbrain.utils.hpopt` module [speechbrain/utils/hpopt.py:1-10](). This module decouples optimization engines (such as Oríon) from the training recipe through reporter abstraction classes.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        H["speechbrain.utils.hpopt:HyperparameterOptimizationReporter"]
        I["speechbrain.utils.hpopt:GenericHyperparameterOptimizationReporter"]
        J["speechbrain.utils.hpopt:OrionHyperparameterOptimizationReporter"]
        K["templates/hyperparameter_optimization_speaker_id/train.py:SpkIdBrain"]
    end

    H <|-- I
    H <|-- J
    K --> I

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Hierarchy and relationships of hyperparameter optimization reporters.*

### Core Classes and Decorators
- **`hpopt_mode(mode)`**: A registry decorator that maps string identifiers to custom reporter classes [speechbrain/utils/hpopt.py:43-82]().
- **`HyperparameterOptimizationReporter`**: Base interface defining the protocol for tracking optimization objectives (`report_objective`) and trial identification (`trial_id`) [speechbrain/utils/hpopt.py:85-122]().
- **`GenericHyperparameterOptimizationReporter`**: Outputs trial results as JSON dictionaries to standard output or arbitrary data streams [speechbrain/utils/hpopt.py:123-190]().
- **`OrionHyperparameterOptimizationReporter`**: Integrates with Oríon client libraries to report objective metrics back to the distributed hyperparameter optimization service [speechbrain/utils/hpopt.py:191-240]().

Sources:
- `speechbrain/utils/hpopt.py`
- `templates/hyperparameter_optimization_speaker_id/train.py`

---

## 3. Developer Tooling and Utility Scripts

SpeechBrain includes various maintenance and automation scripts within the repository, particularly for documentation, testing, and recipe validation.

### Tutorial and Documentation Updaters
Located under `tools/`, scripts like `tutorial-cell-updater.py` automate mass updates across Jupyter notebooks (`docs/tutorials/**/*.ipynb`) by parsing metadata tags (`sb_auto_header`, `sb_auto_footer`) and injecting standardized markdown headers and footers [tools/tutorial-cell-updater.py:1-138]().

```python
# Example snippet showing how tagged cells are located and refreshed
cell = find_first_cell_with_tag(cells, "sb_auto_header")
update_header_cell(cell, tutorial_path)
```

- **`find_first_cell_with_tag()`**: Searches notebook cell lists for specific metadata tags [tools/tutorial-cell-updater.py:24-48]().
- **`update_notebook()`**: Loads JSON notebook files, updates structural header/footer cells, and writes formatted output back to disk [tools/tutorial-cell-updater.py:92-134]().

Sources:
- `tools/tutorial-cell-updater.py`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PERFORMANCE.md](PERFORMANCE.md)
- [README.md](README.md)
- [recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml](recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml)
- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/dataio/__init__.py](speechbrain/dataio/__init__.py)
- [speechbrain/dataio/dataio.py](speechbrain/dataio/dataio.py)
- [speechbrain/dataio/dataset.py](speechbrain/dataio/dataset.py)
- [speechbrain/dataio/legacy.py](speechbrain/dataio/legacy.py)
- [speechbrain/decoders/__init__.py](speechbrain/decoders/__init__.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/lm/__init__.py](speechbrain/lm/__init__.py)
- [speechbrain/lobes/__init__.py](speechbrain/lobes/__init__.py)
- [speechbrain/lobes/models/ContextNet.py](speechbrain/lobes/models/ContextNet.py)
- [speechbrain/lobes/models/convolution.py](speechbrain/lobes/models/convolution.py)
- [speechbrain/lobes/models/fairseq_wav2vec.py](speechbrain/lobes/models/fairseq_wav2vec.py)
- [speechbrain/lobes/models/transformer/Conformer.py](speechbrain/lobes/models/transformer/Conformer.py)
- [speechbrain/lobes/models/transformer/Transformer.py](speechbrain/lobes/models/transformer/Transformer.py)
- [speechbrain/lobes/models/transformer/TransformerASR.py](speechbrain/lobes/models/transformer/TransformerASR.py)
- [speechbrain/lobes/models/transformer/TransformerLM.py](speechbrain/lobes/models/transformer/TransformerLM.py)
- [speechbrain/lobes/models/transformer/TransformerSE.py](speechbrain/lobes/models/transformer/TransformerSE.py)
- [speechbrain/nnet/__init__.py](speechbrain/nnet/__init__.py)
- [speechbrain/nnet/attention.py](speechbrain/nnet/attention.py)
- [speechbrain/nnet/complex_networks/__init__.py](speechbrain/nnet/complex_networks/__init__.py)
- [speechbrain/nnet/complex_networks/c_RNN.py](speechbrain/nnet/complex_networks/c_RNN.py)
- [speechbrain/nnet/quaternion_networks/__init__.py](speechbrain/nnet/quaternion_networks/__init__.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/nnet/transducer/__init__.py](speechbrain/nnet/transducer/__init__.py)
- [speechbrain/tokenizers/SentencePiece.py](speechbrain/tokenizers/SentencePiece.py)
- [speechbrain/tokenizers/__init__.py](speechbrain/tokenizers/__init__.py)
- [speechbrain/utils/__init__.py](speechbrain/utils/__init__.py)
- [speechbrain/utils/bleu.py](speechbrain/utils/bleu.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/edit_distance.py](speechbrain/utils/edit_distance.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/metric_stats.py](speechbrain/utils/metric_stats.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [speechbrain/utils/train_logger.py](speechbrain/utils/train_logger.py)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/unittests/test_g2p.py](tests/unittests/test_g2p.py)
- [tests/unittests/test_metrics.py](tests/unittests/test_metrics.py)
- [tests/unittests/test_tokenizer.py](tests/unittests/test_tokenizer.py)
- [tests/unittests/test_transformer_src_tgt_masks.py](tests/unittests/test_transformer_src_tgt_masks.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)
- [tools/compute_wer.py](tools/compute_wer.py)

</details>



## Purpose and Scope

This page defines codebase-specific terminology, core abstractions, evaluation metrics, data structures, and architectural jargon used throughout the SpeechBrain toolkit. Each entry provides technical implementation details, operational data flows, and direct citations to the underlying source code entities.

---

## Core Training and Experiment Infrastructure

### Brain
The `Brain` class (`sb.core.Brain`) is the core training orchestrator in SpeechBrain. It encapsulates boilerplate training, validation, and testing loops, parameter optimization, gradient accumulation, and hook registration. Subclasses override methods such as `compute_forward()` and `compute_objectives()` to define custom neural network operations and loss computations.

* **Implementation & Code Pointer:** Defined in `[speechbrain/core.py:156-184]()`.
* **Data Flow:** During `fit()`, the training loop iterates over data loaders, invokes `fit_batch()`, which internally calls `compute_forward()` followed by `compute_objectives()`, executes backward passes, and updates weights.

### Stage
An enumeration (`sb.core.Stage`) representing the execution phase of an experiment. It defines three states: `TRAIN`, `VALID`, and `TEST`. It is passed to hook methods and batch processing functions to conditionally execute evaluation metrics or gradient updates.

* **Implementation & Code Pointer:** Defined in `[speechbrain/core.py:148-154]()`.

### Recoverable & Checkpointer
A `recoverable` is any stateful object (such as a PyTorch `nn.Module`, optimizer, scheduler, or custom counter) whose state can be saved to disk and restored via the `Checkpointer` class (`sb.utils.checkpoints.Checkpointer`). Checkpoints store object states in individual `.ckpt` files alongside a metadata YAML file (`CKPT.yaml`).

* **Implementation & Code Pointer:** Defined in `[speechbrain/utils/checkpoints.py:25-48]()`.

### HyperPyYAML & hparams
`HyperPyYAML` is an extension of YAML that integrates Python expressions, function calls, and object instantiation directly into configuration files. In SpeechBrain recipes, `hparams` refers to the loaded hyperparameter dictionary or namespace parsed from these YAML configuration files.

* **Implementation & Code Pointer:** Experiment creation and YAML resolution are implemented in `[speechbrain/core.py:62-105]()`.

---

## Diagram: Training Orchestration and Recovery

The following diagram bridges natural language training concepts to their corresponding classes and methods in the SpeechBrain codebase.

```mermaid
graph TD
    A["Experiment YAML Configuration"] -->|Resolved via HyperPyYAML| B["hparams Dictionary"]
    B -->|Passed to| C["Brain Class (core.py)"]
    C -->|Orchestrates Stages| D["Stage Enum (TRAIN, VALID, TEST)"]
    C -->|Delegates State Saving| E["Checkpointer (checkpoints.py)"]
    E -->|Manages| F["Recoverable Modules & Optimizers"]
    
    style C fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: [speechbrain/core.py:62-184](), [speechbrain/utils/checkpoints.py:25-48]()*

---

## Data Pipeline and Tokenization

### DynamicItemDataset
`DynamicItemDataset` is SpeechBrain's core dataset class. Unlike traditional PyTorch datasets that pre-load or statically transform data items, `DynamicItemDataset` allows users to register dynamic data processing functions (dynamic items) that execute lazily on-the-fly when samples are retrieved by index.

* **Implementation & Code Pointer:** Defined in `[speechbrain/dataio/dataset.py:1-50]()` (referenced via `[speechbrain/dataio/dataio.py:1-40]()`).

### BPE (Byte-Pair Encoding) & SentencePiece
BPE is a subword tokenization algorithm that iteratively merges frequent character pairs. SpeechBrain integrates Google's `SentencePiece` library (`sb.tokenizers.SentencePiece.SentencePiece`) to train unsupervised tokenizers supporting BPE, Unigram language models, and character-level tokenization.

* **Implementation & Code Pointer:** Defined in `[speechbrain/tokenizers/SentencePiece.py:24-122]()`.

---

## Diagram: Tokenization and Architecture Mapping

The following diagram associates high-level NLP tokenization and transformer architecture concepts with their respective Python classes in SpeechBrain.

```mermaid
graph TD
    A["Subword Tokenization (BPE/Unigram)"] -->|Implemented by| B["SentencePiece (SentencePiece.py)"]
    B -->|Encodes/Decodes Text| C["TransformerASR (TransformerASR.py)"]
    C -->|Inherits Interface| D["TransformerInterface (Transformer.py)"]
    D -->|Utilizes Attention| E["RelPosEncXL / MultiHeadAttention (attention.py)"]
    
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Sources: [speechbrain/tokenizers/SentencePiece.py:24-122](), [speechbrain/lobes/models/transformer/TransformerASR.py:169-197](), [speechbrain/lobes/models/transformer/Transformer.py:24-97](), [speechbrain/nnet/attention.py:1-25]() *

---

## Loss Functions, Metrics, and Evaluation Jargon

### PIT (Permutation Invariant Training)
A training strategy used for multi-talker speech separation and enhancement. Because the assignment of speaker streams in the output to target speakers is ambiguous, PIT computes losses across all possible speaker permutation orderings and selects the permutation yielding the minimum loss.

* **Implementation & Code Pointer:** Implemented across separation recipes and loss utility modules.

### CTC (Connectionist Temporal Classification)
A loss function and decoding framework used for sequence-to-sequence tasks (such as ASR) where alignments between input acoustic frames and target text labels are unknown. CTC sums probabilities over all valid alignments using dynamic programming.

* **Implementation & Code Pointer:** Supported via PyTorch native CTC loss integrations and decoding modules in `[speechbrain/decoders/__init__.py]()`.

### SI-SNR (Scale-Invariant Source-to-Noise Ratio)
A standard objective metric and loss function for speech separation and enhancement. SI-SNR measures the ratio between the scaled target signal and artifact/noise energy, invariant to global amplitude scaling differences.

* **Implementation & Code Pointer:** Implemented in speech enhancement and separation metric utilities.

### WER / CER (Word / Character Error Rate)
Metrics evaluating automatic speech recognition (ASR) performance. WER and CER compute the Levenshtein distance (insertions, deletions, and substitutions) between decoded text hypotheses and reference transcripts, aggregated via `MetricStats`.

* **Implementation & Code Pointer:** Defined in `[speechbrain/utils/metric_stats.py:31-70]()` and `[speechbrain/utils/edit_distance.py:1-35]()`.

### DER (Diarization Error Rate)
The standard evaluation metric for speaker diarization ("who spoke when"). DER computes the percentage of time misallocated due to speaker confusion, false alarm speech, and missed speech relative to ground-truth RTTM annotations.

* **Implementation & Code Pointer:** Evaluated via diarization evaluation scripts and metric utilities (`[tools/compute_wer.py]()` and speaker toolsets).

### EER (Equal Error Rate)
The operating point on a Detection Error Tradeoff (DET) curve where the False Acceptance Rate (FAR) equals the False Rejection Rate (FRR). Widely used to evaluate speaker verification systems.

* **Implementation & Code Pointer:** Implemented in speaker recognition evaluation scripts and verification pipelines.

*Sources: [speechbrain/utils/metric_stats.py:31-147](), [speechbrain/utils/edit_distance.py:1-30]()*

---

## Advanced Architecture and Signal Processing Terms

### Lobe
In SpeechBrain terminology, a **lobe** (`speechbrain/lobes/`) refers to a self-contained neural network module, composite sub-network, or feature extractor (e.g., ECAPA-TDNN, Xvector, Conformer encoder, or pretrained HuggingFace wrapper). Lobes encapsulate complex architectural blocks designed for easy reuse across different task recipes.

* **Implementation & Code Pointer:** Directory structure under `[speechbrain/lobes/__init__.py]()`.

### DCT Chunk Training (Dynamic Chunk Training)
An architectural configuration used in streaming ASR and Transformers to restrict self-attention to fixed-size temporal chunks with limited left/right context. `DynChunkTrainConfig` parameterizes chunk sizes during training to seamlessly transition models between streaming and non-streaming inference modes.

* **Implementation & Code Pointer:** Defined in `[speechbrain/utils/dynamic_chunk_training.py]()` and utilized in `[speechbrain/lobes/models/transformer/TransformerASR.py:32-104]()`.

### RTTM (Rich Transcription Time Marked)
A standard time-annotated text file format used in speaker diarization and speech activity detection to specify speech segment boundaries, speaker IDs, and channel metadata.

* **Implementation & Code Pointer:** Parsed and evaluated within speaker diarization data preparation and scoring scripts (`[speechbrain/dataio/dataset.py]()`).

### SSL (Self-Supervised Learning)
A paradigm where models (such as Wav2Vec2, HuBERT, WavLM, or Whisper) are pre-trained on large unlabelled corpora using auxiliary tasks (e.g., masked prediction or contrastive learning). SpeechBrain wraps these models to extract contextual representations or fine-tune them downstream.

* **Implementation & Code Pointer:** Integrated via `[speechbrain/lobes/models/fairseq_wav2vec.py]()` and `[speechbrain/integrations/huggingface/]()`.

*Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:32-104](), [speechbrain/utils/dynamic_chunk_training.py]()*