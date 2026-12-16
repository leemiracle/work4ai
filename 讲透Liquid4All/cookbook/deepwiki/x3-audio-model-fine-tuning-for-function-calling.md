<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Audio Model Fine-Tuning for Function Calling · fetched 2026-11-26 -->

# Audio Model Fine-Tuning for Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/voice-assistant/.env.example](examples/voice-assistant/.env.example)
- [examples/voice-assistant/.gitignore](examples/voice-assistant/.gitignore)
- [examples/voice-assistant/.python-version](examples/voice-assistant/.python-version)
- [examples/voice-assistant/CLAUDE.md](examples/voice-assistant/CLAUDE.md)
- [examples/voice-assistant/CONTEXT.md](examples/voice-assistant/CONTEXT.md)
- [examples/voice-assistant/README.md](examples/voice-assistant/README.md)
- [examples/voice-assistant/configs/baseline.yaml](examples/voice-assistant/configs/baseline.yaml)
- [examples/voice-assistant/configs/demo.yaml](examples/voice-assistant/configs/demo.yaml)
- [examples/voice-assistant/configs/finetuned-f16.yaml](examples/voice-assistant/configs/finetuned-f16.yaml)
- [examples/voice-assistant/configs/finetuned-q4.yaml](examples/voice-assistant/configs/finetuned-q4.yaml)

</details>



This page documents the end-to-end workflow for fine-tuning `LiquidAI/LFM2.5-Audio-1.5B` to map spoken Home Assistant commands directly to pipe-delimited function calls. This approach eliminates the traditional multi-step pipeline (Speech-to-Text -> Natural Language Understanding -> Tool Execution) in favor of a direct "audio-in, function-out" architecture [examples/voice-assistant/README.md:1-7]().

## Overview and Architecture

The implementation leverages the multimodal capabilities of LFM2.5-Audio, where a single backbone processes interleaved text and audio tokens [examples/voice-assistant/README.md:122-127](). By fine-tuning on the **OHF-Voice dataset**, the model learns to emit structured strings like `HassStartTimer|$minutes=5|$name=oven` directly from raw 24 kHz WAV audio [examples/voice-assistant/CONTEXT.md:7-12]().

### Data Flow: Natural Language to Code Entity

The following diagram illustrates how spoken natural language is transformed into a structured "Code Entity" (the Function Call) which can be parsed by home automation systems.

**Spoken Command to Function Call Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space (Audio)"
        A["'turn on the fan in the living room'"] -- "24 kHz WAV" --> B["LFM2.5-Audio-1.5B"]
    end

    subgraph "Code Entity Space (Structured String)"
        B -- "Direct Inference" --> C["HassTurnOn|$area=living room|$domain=fan"]
        C -- "parse_call()" --> D["Function: HassTurnOn"]
        C -- "parse_call()" --> E["Args: {area: 'living room', domain: 'fan'}"]
    end

    style B stroke-width:4px
```
Sources: [examples/voice-assistant/README.md:12-19](), [examples/voice-assistant/scripts/eval.py:40-40]()

## Dataset: OHF-Voice

The training uses `LiquidAI/OHF-Voice-audio-20260504`, consisting of 55,302 (audio, function call) pairs [examples/voice-assistant/CONTEXT.md:7-8]().
*   **Function Signatures**: 41 closed-set operations (e.g., `HassStartTimer`, `HassLightSet`) [examples/voice-assistant/CONTEXT.md:15-17]().
*   **Arguments**: Key-value pairs in the format `$name=value` [examples/voice-assistant/CONTEXT.md:19-21]().
*   **Split**: A deterministic 95/5 train/test split is used to prevent overlap [examples/voice-assistant/README.md:97-105]().

Sources: [examples/voice-assistant/CONTEXT.md:7-21](), [examples/voice-assistant/README.md:97-118]()

## Fine-Tuning Workflow

The fine-tuning process is orchestrated using **Modal** for serverless GPU compute, typically requiring an A100-80GB for approximately 20 minutes [examples/voice-assistant/README.md:59-60]().

### Training and Quantization Pipeline

**Training and Deployment Lifecycle**
```mermaid
sequenceDiagram
    participant D as "OHF-Voice Dataset"
    participant T as "scripts/train.py (Modal A100)"
    participant Q as "scripts/quantize.py"
    participant L as "llama.cpp (audio-mtmd branch)"
    participant E as "scripts/eval.py"

    D->>T: "Load 52k training samples"
    T->>T: "SFT: LFM2.5-Audio-1.5B"
    T->>Q: "Export model.safetensors"
    Q->>L: "convert_hf_to_gguf.py (LM backbone)"
    Q->>L: "convert_hf_to_gguf.py --mmproj (Audio Encoder)"
    L->>Q: "GGUF Artifacts"
    Q->>E: "Deploy to llama-liquid-audio-server"
```
Sources: [examples/voice-assistant/scripts/quantize.py:5-18](), [examples/voice-assistant/README.md:21-34]()

## Quantization and Artifacts

Inference requires a "GGUF set" consisting of four primary files [examples/voice-assistant/scripts/quantize.py:16-18]():
1.  **Language Model GGUF**: The main LFM backbone (F16, Q8_0, or Q4_0).
2.  **Mmproj GGUF**: The multimodal projector containing the audio encoder and adapter [examples/voice-assistant/CONTEXT.md:31-33]().
3.  **Vocoder GGUF**: Required for the audio generation pipeline (though not used for text-only output).
4.  **Tokenizer GGUF**: For text processing.

Sources: [examples/voice-assistant/scripts/quantize.py:5-28](), [examples/voice-assistant/CONTEXT.md:31-33]()

## Evaluation Methodology

Performance is measured against a **Baseline mode** (unmodified model in ASR mode) using three layered metrics on a stratified **Eval subset** (~410 samples) [examples/voice-assistant/CONTEXT.md:23-51]().

| Metric | Definition |
| :--- | :--- |
| **Format Compliance** | Fraction of predictions that parse as a valid `Func|Args` string [examples/voice-assistant/CONTEXT.md:43-45](). |
| **Function-name Accuracy** | Fraction of parseable predictions where the signature matches ground truth [examples/voice-assistant/CONTEXT.md:46-48](). |
| **Argument Accuracy** | Fraction of correct functions where all `$key=value` pairs match exactly [examples/voice-assistant/CONTEXT.md:49-51](). |

The evaluation script `scripts/eval.py` boots a local `llama-liquid-audio-server`, which is a custom build of `llama.cpp` with audio multimodal support [examples/voice-assistant/scripts/eval.py:41-41](), [examples/voice-assistant/README.md:131-137]().

Sources: [examples/voice-assistant/CONTEXT.md:39-51](), [examples/voice-assistant/scripts/eval.py:183-193](), [examples/voice-assistant/README.md:131-137]()

## Browser Demo (Push-to-Talk)

The final step is a browser-based demo that utilizes a local server to provide real-time interaction.
*   **Frontend**: A web interface that captures audio via the MediaDevices API.
*   **Proxy**: A wrapper (configured in `configs/demo.yaml`) that serves the static frontend and proxies streaming completions from the `llama-liquid-audio-server` [examples/voice-assistant/configs/demo.yaml:9-10]().
*   **Behavior**: The user holds a key (e.g., Space), speaks a command, and the model streams the raw function-call output, which is then rendered as a UI card [examples/voice-assistant/README.md:8-10]().

Sources: [examples/voice-assistant/configs/demo.yaml:1-23](), [examples/voice-assistant/README.md:8-10]()

---

