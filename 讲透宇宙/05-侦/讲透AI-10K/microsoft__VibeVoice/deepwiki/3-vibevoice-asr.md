<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeVoice · page 3 VibeVoice-ASR · fetched 2026-11-19 -->

# VibeVoice-ASR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Figures/VibeVoice_ASR_archi.png](Figures/VibeVoice_ASR_archi.png)
- [Figures/language_distribution_horizontal.png](Figures/language_distribution_horizontal.png)
- [demo/vibevoice_asr_gradio_demo.py](demo/vibevoice_asr_gradio_demo.py)
- [demo/vibevoice_asr_inference_from_file.py](demo/vibevoice_asr_inference_from_file.py)
- [docs/vibevoice-asr.md](docs/vibevoice-asr.md)
- [vibevoice/modular/modeling_vibevoice.py](vibevoice/modular/modeling_vibevoice.py)

</details>



[![Hugging Face](https://img.shields.io/badge/HuggingFace-Collection-orange?logo=huggingface)](https://huggingface.co/microsoft/VibeVoice-ASR)
[![Live Playground](https://img.shields.io/badge/Live-Playground-green?logo=gradio)](https://aka.ms/vibevoice-asr)

This page is the landing section for **VibeVoice-ASR**, covering what the model is, what it produces, and how the codebase is organized around it. The five sub-pages go deeper into each operational area:

- **[Features and Capabilities](#3.1)** — Evaluation benchmarks (DER, cpWER, tcpWER, WER), supported languages (50+), and the Rich Transcription output format.
- **[Python Inference](#3.2)** — Direct inference classes (`VibeVoiceASRBatchInference`, `VibeVoiceASRInference`), the Gradio demo, and model forward pass logic.
- **[vLLM Deployment](#3.3)** — High-throughput OpenAI-compatible serving via Docker, plugin registration, and auto-recovery mechanisms.
- **[LoRA Fine-tuning](#3.4)** — Adapting the 7B model to custom domains using JSON+audio training pairs and merging weights.
- **[Streaming ASR](#3.5)** — The `VibeVoice-ASR-Streaming-7B` variant for real-time transcription with chunked processing and prefix-cached sessions.

For information about the shared acoustic/semantic tokenizer architecture that underpins VibeVoice-ASR, see [Core Architecture](#2.2). For a side-by-side comparison with VibeVoice-TTS and VibeVoice-Realtime, see [Model Variants](#2.1).

---

## What VibeVoice-ASR Does

VibeVoice-ASR is a 7-billion-parameter speech-to-text model designed to handle **60-minute long-form audio in a single pass** [docs/vibevoice-asr.md:6-10](). It operates within a 64K token context window, ensuring consistent speaker tracking and semantic coherence without the need to slice audio into short chunks [docs/vibevoice-asr.md:18-19]().

The model generates a structured transcription combining three dimensions of information, collectively referred to as **Rich Transcription**:

| Dimension | Label | Description |
|-----------|-------|-------------|
| Speaker identity | **WHO** | Joint diarization — identifying which speaker is talking [docs/vibevoice-asr.md:24-25](). |
| Timing | **WHEN** | Precise timestamps for each speech segment [docs/vibevoice-asr.md:24-25](). |
| Content | **WHAT** | Multilingual ASR text, including native code-switching support [docs/vibevoice-asr.md:24-28](). |

The model also supports **User-Customized Context** (Customized Hotwords). Users can provide specific names, technical terms, or background information to guide the recognition process, improving accuracy on domain-specific content [docs/vibevoice-asr.md:21-22]().

Sources: [docs/vibevoice-asr.md:1-29]()

---

## Model at a Glance

| Property | Value |
|----------|-------|
| Parameter count | 7B [demo/vibevoice_asr_gradio_demo.py:113]() |
| Max audio input | 60 minutes [docs/vibevoice-asr.md:19]() |
| Context window | 64K tokens [docs/vibevoice-asr.md:19]() |
| LLM backbone | Qwen2.5 [demo/vibevoice_asr_inference_from_file.py:50]() |
| Tokenizer type | Acoustic + Semantic [vibevoice/modular/modeling_vibevoice.py:125-126]() |
| Languages | 50+ (Multilingual & Code-Switching) [docs/vibevoice-asr.md:27-28]() |
| Weights | `microsoft/VibeVoice-ASR` on Hugging Face [docs/vibevoice-asr.md:8]() |
| Live demo | `https://aka.ms/vibevoice-asr` [docs/vibevoice-asr.md:9]() |
| Technical report | arXiv 2601.18184 [docs/vibevoice-asr.md:10]() |

Sources: [docs/vibevoice-asr.md:6-29](), [demo/vibevoice_asr_gradio_demo.py:113](), [vibevoice/modular/modeling_vibevoice.py:120-130]()

---

## Codebase Layout

The following diagram maps the major code entities that implement, serve, and tune VibeVoice-ASR.

**VibeVoice-ASR System Map**

```mermaid
graph TD
    subgraph "Core_Model_Logic"
        MCfg["VibeVoiceASRConfig\n(vibevoice/modular/configuration_vibevoice_asr.py)"]
        MModel["VibeVoiceASRForConditionalGeneration\n(vibevoice/modular/modeling_vibevoice_asr.py)"]
    end

    subgraph "Audio_Processing"
        Proc["VibeVoiceASRProcessor\n(vibevoice/processor/vibevoice_asr_processor.py)"]
        FFmpeg["load_audio_use_ffmpeg\n(vibevoice/processor/audio_utils.py)"]
    end

    subgraph "Python_Inference_Paths"
        Batch["VibeVoiceASRBatchInference\n(demo/vibevoice_asr_inference_from_file.py)"]
        Single["VibeVoiceASRInference\n(demo/vibevoice_asr_gradio_demo.py)"]
    end

    subgraph "vLLM_Deployment_Stack"
        Plugin["VibeVoiceForCausalLM\n(vllm_plugin/model.py)"]
        Server["start_server.py\n(vllm_plugin/scripts/start_server.py)"]
    end

    subgraph "Streaming_Variant"
        StreamDemo["vibevoice_asr_streaming_fastapi_demo.py"]
        StreamServer["start_streaming_server.py"]
    end

    MCfg --> MModel
    MModel --> Proc
    Proc --> FFmpeg

    MModel --> Batch
    MModel --> Single
    
    MModel --> Plugin
    Plugin --> Server

    MModel --> StreamDemo
    MModel --> StreamServer
```

Sources: [demo/vibevoice_asr_gradio_demo.py:54-56](), [demo/vibevoice_asr_inference_from_file.py:21-23](), [vibevoice/modular/modeling_vibevoice.py:120-130]()

---

## Deployment and Inference Paths

VibeVoice-ASR supports distinct operational modes depending on the scale and environment of the task.

**Request Flow: Direct Python vs. vLLM Server**

```mermaid
flowchart LR
    Audio["Audio File\n(up to 60 min)"]
    Hotwords["context_info\n(Hotwords)"]

    subgraph "Direct_Inference"
        PA1["VibeVoiceASRBatchInference"]
        PA2["VibeVoiceASRProcessor"]
        PA3["VibeVoiceASRForConditionalGeneration"]
        PA1 --> PA2 --> PA3
    end

    subgraph "High_Throughput_vLLM"
        PB1["/v1/chat/completions\n(OpenAI API)"]
        PB2["VIBEVOICE_FFMPEG_MAX_CONCURRENCY"]
        PB3["VibeVoiceForCausalLM"]
        PB1 --> PB2 --> PB3
    end

    Audio --> PA1
    Audio --> PB1
    Hotwords --> PA1
    Hotwords --> PB1

    PA3 --> Output["WHO, WHEN, WHAT\nStructured Output"]
    PB3 --> Output
```

| Feature | Direct Python Path | vLLM Deployment Path |
|---|---|---|
| **Entry Point** | `demo/vibevoice_asr_inference_from_file.py` [demo/vibevoice_asr_inference_from_file.py:3]() | `vllm_plugin/scripts/start_server.py` |
| **Primary Class** | `VibeVoiceASRForConditionalGeneration` [demo/vibevoice_asr_gradio_demo.py:54]() | `VibeVoiceForCausalLM` |
| **Concurrency** | Manual `batch_size` | Continuous batching via vLLM engine |
| **Interface** | CLI or Gradio UI [docs/vibevoice-asr.md:78-88]() | OpenAI-compatible HTTP API |
| **Best For** | Research, prototyping, single-pass scripts | Production, high-throughput, API services |

Sources: [demo/vibevoice_asr_gradio_demo.py:59-128](), [demo/vibevoice_asr_inference_from_file.py:26-108](), [docs/vibevoice-asr.md:76-88]()

---

## Fine-tuning Support

VibeVoice-ASR supports LoRA (Low-Rank Adaptation) fine-tuning to adapt the base 7B model to specific domains or languages [docs/vibevoice-asr.md:91-92](). The workflow utilizes `lora_finetune.py` and requires training data in a JSON format that specifies `audio_path`, `audio_duration`, and segments containing `speaker`, `text`, `start`, and `end` times.

For detailed instructions on data preparation and weight merging via `PeftModel.merge_and_unload()`, see [LoRA Fine-tuning](#3.4).

Sources: [docs/vibevoice-asr.md:91-92]()

---

## Quick Reference: Entry Points

| Task | Command / File |
|------|---------------|
| **Gradio Web Demo** | `python demo/vibevoice_asr_gradio_demo.py --model_path microsoft/VibeVoice-ASR --share` [docs/vibevoice-asr.md:82]() |
| **File Inference** | `python demo/vibevoice_asr_inference_from_file.py --model_path microsoft/VibeVoice-ASR --audio_files <path>` [docs/vibevoice-asr.md:87]() |
| **vLLM Server** | `python vllm_plugin/scripts/start_server.py` (Inside Docker) |
| **Streaming Demo** | `python demo/vibevoice_asr_streaming_fastapi_demo.py` |

Sources: [docs/vibevoice-asr.md:78-92]()

---

