<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 1 Overview · fetched 2026-11-19 -->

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

