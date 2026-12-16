<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 6 Speech Language Models (SpeechLM2) · fetched 2026-11-19 -->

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

