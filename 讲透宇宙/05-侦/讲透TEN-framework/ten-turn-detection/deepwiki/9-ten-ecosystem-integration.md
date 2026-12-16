<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 9 TEN Ecosystem Integration · fetched 2026-11-25 -->

# TEN Ecosystem Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



TEN Turn Detection operates as a specialized component within the TEN ecosystem for conversational AI. This page describes how it integrates with TEN Framework, TEN VAD, and other ecosystem components, along with distribution via HuggingFace and practical integration patterns for building conversational agents.

For the three-state classification system, see page 5. For model acquisition and inference.py usage, see pages 3 and 6.

## TEN Ecosystem Overview

The TEN ecosystem consists of five primary repositories that provide infrastructure for building conversational AI agents. TEN Turn Detection functions as an independent inference component that integrates via text input/output interfaces.

**TEN Ecosystem Repository Structure**

```mermaid
graph TB
    subgraph "TEN-framework/ten_framework"
        Framework["TEN Framework"]
        AgentExamples["ai_agents/agents/examples/"]
        DesignerFrontend["core/src/ten_manager/designer_frontend/"]
    end
    
    subgraph "TEN-framework/ten-turn-detection"
        InferencePy["inference.py"]
        TestSet["TEN-Turn-TestSet/"]
    end
    
    subgraph "TEN-framework/ten-vad"
        VADImpl["Silero VAD implementation"]
    end
    
    subgraph "TEN-framework/portal"
        Docs["Documentation and blog"]
    end
    
    subgraph "HuggingFace Distribution"
        HFModel["TEN-framework/TEN_Turn_Detection"]
        HFSpace["spaces/TEN-framework/ten-agent-demo"]
    end
    
    Framework -->|"provides runtime for"| AgentExamples
    Framework -->|"provides designer framework for"| DesignerFrontend
    
    InferencePy -->|"loads model from"| HFModel
    AgentExamples -->|"integrates"| InferencePy
    AgentExamples -->|"integrates"| VADImpl
    
    HFSpace -->|"demonstrates"| VADImpl
    HFSpace -->|"demonstrates"| InferencePy
    
    Docs -->|"documents"| Framework
    Docs -->|"documents"| InferencePy
    Docs -->|"documents"| VADImpl
```

| Repository | Location | Function |
|-----------|----------|----------|
| **TEN Framework** | `github.com/ten-framework/ten_framework` | Core runtime for agent orchestration |
| **TEN Turn Detection** | `github.com/TEN-framework/ten-turn-detection` | This repository - utterance classification |
| **TEN VAD** | `github.com/ten-framework/ten-vad` | Voice activity detection for audio preprocessing |
| **Agent Examples** | `ten_framework/ai_agents/agents/examples/` | Reference implementations |
| **TEN Portal** | `github.com/ten-framework/portal` | Documentation website |

**Sources:** [README.md:37-41](), [README.md:211-220]()

## Conversational Agent Processing Pipeline

TEN Turn Detection integrates into voice AI agents as a text-based classification component. The standard pipeline connects audio input through VAD, ASR, turn detection, and agent response logic.

**Audio-to-Response Pipeline with Code Entities**

```mermaid
graph LR
    AudioInput["Audio stream<br/>PCM samples"] --> VAD
    
    VAD["ten-vad<br/>Silero VAD<br/>speech/silence"] --> Segments["Speech segments"]
    
    Segments --> ASR["ASR service<br/>Whisper/STT"]
    
    ASR --> Text["Transcribed text<br/>string"]
    
    Text --> InferencePy["inference.py --input text"]
    
    InferencePy --> Classification["finished | wait | unfinished"]
    
    Classification --> Agent["Agent controller<br/>ai_agents/agents/examples/"]
    
    Agent --> Decision{"state?"}
    
    Decision -->|"finished"| Respond["Generate response"]
    Decision -->|"wait"| Silent["Suppress response"]
    Decision -->|"unfinished"| Buffer["Continue buffering"]
```

**Pipeline Stages:**

| Stage | Component | Input | Output | Integration Point |
|-------|-----------|-------|--------|-------------------|
| 1. VAD | `ten-vad` | Audio frames | Speech/silence labels | Audio preprocessing |
| 2. ASR | Whisper/other STT | Audio segments | Text string | Text generation |
| 3. Classification | `inference.py` | Text string | `finished`/`wait`/`unfinished` | [inference.py:43-67]() |
| 4. Decision | Agent controller | Classification token | Response action | Agent logic |

The `inference.py` script processes text and returns a single classification token. Agents consume this output to control turn-taking behavior.

**Sources:** [README.md:73-88](), [README.md:175-194]()

## HuggingFace Model Distribution

The Qwen2.5-7B-based TEN Turn Detection model is distributed via HuggingFace Hub at `TEN-framework/TEN_Turn_Detection`. The `inference.py` script automatically downloads model weights on first execution.

**Model Loading in inference.py**

```mermaid
graph TB
    InferenceScript["inference.py"] --> LoadFunction["load_model() function"]
    
    LoadFunction --> ModelCall["AutoModelForCausalLM.from_pretrained"]
    LoadFunction --> TokenizerCall["AutoTokenizer.from_pretrained"]
    
    ModelCall --> HFHub["HuggingFace Hub<br/>TEN-framework/TEN_Turn_Detection"]
    TokenizerCall --> HFHub
    
    HFHub --> Cache["~/.cache/huggingface/hub/<br/>models--TEN-framework--TEN_Turn_Detection/"]
    
    Cache --> LoadedModel["model: Qwen2ForCausalLM<br/>tokenizer: Qwen2Tokenizer"]
    
    LoadedModel --> InferFunction["infer(text, model, tokenizer)"]
    
    InferFunction --> Output["Classification token<br/>finished/wait/unfinished"]
```

**Model Acquisition Methods:**

| Method | Command | Description |
|--------|---------|-------------|
| Automatic | `python inference.py --input "text"` | Transformers downloads on first run |
| Git LFS | `git lfs clone https://huggingface.co/TEN-framework/TEN_Turn_Detection` | Clone full repository |
| Hub Library | `snapshot_download(repo_id="TEN-framework/TEN_Turn_Detection")` | Programmatic download |

The automatic method is recommended. Model weights are cached at `~/.cache/huggingface/hub/` for subsequent executions.

**Code References:**
- Model loading: [inference.py:38-40]()
- Inference function: [inference.py:43-67]()

**Sources:** [README.md:147-173]()

## HuggingFace Spaces Demo

The HuggingFace Space at `spaces/TEN-framework/ten-agent-demo` demonstrates TEN Turn Detection integrated with TEN VAD. The demo provides a web interface for testing full-duplex dialogue with real-time classification.

**Demo Component Flow**

```mermaid
graph LR
    User["User microphone"] --> WebUI["Web interface"]
    
    WebUI --> VAD["ten-vad<br/>Silero VAD"]
    
    VAD --> ASR["ASR engine<br/>Whisper"]
    
    ASR --> TurnDetect["TEN Turn Detection<br/>inference.py"]
    
    TurnDetect --> StateDisplay["State display<br/>finished/wait/unfinished"]
    
    TurnDetect --> AgentLogic["Agent response logic"]
    
    AgentLogic --> Response["AI response"]
    
    Response --> WebUI
    StateDisplay --> WebUI
```

**Demo Features:**

| Feature | Implementation |
|---------|----------------|
| Audio capture | Browser WebRTC microphone access |
| Speech detection | `ten-vad` Silero VAD model |
| Transcription | ASR service (Whisper or similar) |
| Turn classification | `inference.py` with `TEN-framework/TEN_Turn_Detection` |
| State visualization | Real-time display of `finished`/`wait`/`unfinished` |
| Response generation | Agent controller with turn-aware logic |

Access the demo at: `https://huggingface.co/spaces/TEN-framework/ten-agent-demo`

**Sources:** [README.md:66-70]()

## Integration with TEN VAD

TEN VAD and TEN Turn Detection operate sequentially in the audio pipeline. VAD processes raw audio to detect speech segments, while Turn Detection classifies transcribed text.

**VAD and Turn Detection Coordination**

```mermaid
graph TB
    Audio["Raw audio<br/>16kHz PCM"] --> VAD["ten-vad"]
    
    VAD --> SpeechSeg["Speech segments<br/>timestamp boundaries"]
    
    SpeechSeg --> ASR["ASR engine"]
    
    ASR --> Text["Transcribed text<br/>string"]
    
    Text --> InferencePy["inference.py"]
    
    InferencePy --> State["finished/wait/unfinished"]
    
    State --> AgentControl["Agent decision logic"]
```

**Component Separation:**

| Component | Input | Processing | Output | Location |
|-----------|-------|------------|--------|----------|
| TEN VAD | Audio frames (PCM) | Acoustic analysis | Speech/silence labels | `ten-framework/ten-vad` |
| ASR | Audio segments | Speech-to-text | Text strings | Third-party (Whisper, etc.) |
| TEN Turn Detection | Text strings | Semantic classification | `finished`/`wait`/`unfinished` | `inference.py` |

VAD and Turn Detection are independent components connected via text output from ASR. This separation enables testing and deployment of each component independently.

**Sources:** [README.md:73-88](), [README.md:211-220]()

## Building Conversational Agents

TEN Turn Detection integrates into conversational agents through three patterns: command-line invocation, Python API import, or agent framework integration.

### Command-Line Integration

Use `inference.py` as a subprocess for language-agnostic integration:

```bash
python inference.py --input "Hello I have a question about"
# Output: Turn Detection Result: 'unfinished'
```

The script outputs classification to stdout, suitable for shell scripts or non-Python environments.

**Code Reference:** [inference.py:1-67]()

### Python API Integration

Import `inference.py` functions directly:

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `parse_args()` | [inference.py:6-19]() | Parse CLI arguments |
| `load_model(model_path)` | [inference.py:22-41]() | Load model and tokenizer |
| `infer(text, model, tokenizer)` | [inference.py:43-67]() | Run classification |

Integration pattern:

```python
# Load model once at startup
from inference import load_model, infer
model, tokenizer = load_model("TEN-framework/TEN_Turn_Detection")

# Classify each utterance
def classify_utterance(text):
    return infer(text, model, tokenizer)
    # Returns: "finished" | "wait" | "unfinished"
```

### Agent Framework Integration

TEN Agent examples in `ai_agents/agents/examples/` demonstrate full integration with VAD, ASR, and turn detection.

**Agent Decision Logic**

```mermaid
graph TB
    AgentLoop["Agent main loop"] --> Transcript["Receive transcript<br/>from ASR"]
    
    Transcript --> CallInfer["infer(text, model, tokenizer)"]
    
    CallInfer --> Decision{"Classification?"}
    
    Decision -->|"finished"| Respond["Generate LLM response<br/>Speak output"]
    Decision -->|"wait"| Silence["Suppress response<br/>Continue listening"]
    Decision -->|"unfinished"| Buffer["Buffer transcript<br/>Wait for more input"]
    
    Respond --> AgentLoop
    Silence --> AgentLoop
    Buffer --> AgentLoop
```

**Agent Control Flow:**

| Classification | Agent Action |
|----------------|--------------|
| `finished` | Generate and deliver response |
| `wait` | Suppress response, continue listening |
| `unfinished` | Buffer transcript, wait for continuation |

Agent examples demonstrate integrating turn detection output into response control logic for full-duplex conversation.

**Sources:** [README.md:175-194](), [README.md:217-220]()

## Community and Support

TEN Turn Detection participates in the TEN ecosystem community infrastructure spanning multiple platforms and languages.

**Community Channels:**

| Platform | Purpose | Link Reference |
|----------|---------|----------------|
| Discord | Developer support and discussions | [README.md:48]() |
| Twitter/LinkedIn | Updates and announcements | [README.md:46-47]() |
| WeChat | Chinese community discussions | [README.md:50]() |
| GitHub Issues | Bug reports and feature requests | Repository issues |
| DeepWiki | Documentation search | [README.md:12]() |

**Distribution Channels:**

| Channel | Resource | URL Structure |
|---------|----------|---------------|
| HuggingFace Hub | Model weights | `huggingface.co/TEN-framework/TEN_Turn_Detection` |
| HuggingFace Spaces | Live demo | `huggingface.co/spaces/TEN-framework/ten-agent-demo` |
| GitHub | Source code | `github.com/TEN-framework/ten-turn-detection` |
| TEN Portal | Documentation | `github.com/ten-framework/portal` |

The ecosystem provides multilingual support for English and Chinese users through separate community channels.

**Sources:** [README.md:43-56](), [README.md:224-234]()

## Community and Distribution Ecosystem

TEN Turn Detection participates in a comprehensive community ecosystem that spans multiple platforms and languages, providing support channels and distribution mechanisms for different user segments.

| Platform | Purpose | Component Integration |
|----------|---------|----------------------|
| Discord | Developer community, real-time support | Cross-component troubleshooting |
| WeChat | Chinese community discussions | Localized support for multilingual features |
| Twitter/LinkedIn | Updates and announcements | Ecosystem-wide news and releases |
| Hugging Face | Model distribution and demos | Direct integration with TEN Agent demo |
| GitHub | Source code and issue tracking | Individual component development |
| DeepWiki | Documentation search | Cross-component documentation |

```mermaid
graph LR
    subgraph "Distribution_Channels" ["Distribution Channels"]
        GitHub_Release["GitHub Releases<br/>Source code distribution"]
        HuggingFace_Hub["Hugging Face Hub<br/>Model distribution"]
        PyPI_Packages["PyPI Dependencies<br/>transformers, torch"]
    end
    
    subgraph "Community_Support" ["Community Support"]
        Technical_Support["Discord/GitHub Issues<br/>Technical troubleshooting"]
        Documentation["TEN Portal + DeepWiki<br/>Searchable documentation"]
        Multilingual_Support["WeChat Group<br/>Chinese language support"]
    end
    
    subgraph "Integration_Demos" ["Integration Demos"]
        HF_Space_Demo["Hugging Face Space<br/>VAD + Turn Detection demo"]
        Agent_Showcase["TEN Agent<br/>Complete system demo"]
        Portal_Examples["TEN Portal<br/>Integration examples"]
    end
    
    GitHub_Release --> Technical_Support
    HuggingFace_Hub --> HF_Space_Demo
    PyPI_Packages --> Agent_Showcase
    
    Documentation --> Portal_Examples
    Multilingual_Support --> Technical_Support
    HF_Space_Demo --> Agent_Showcase
```

**Sources:** [README.md:49-56](), [README.md:229-234](), [README.md:255-257]()

---

