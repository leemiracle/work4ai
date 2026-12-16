<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · page 6 Example Applications · fetched 2026-11-26 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This page catalogs ready-to-run example applications in the Liquid AI Cookbook repository (`examples/`) and associated SDK repositories [README.md:17-45](). These examples demonstrate LFM model capabilities across diverse platforms and use cases, ranging from local CLI utilities and serverless GPU services to mobile apps and in-browser WebGPU demos [README.md:17-85]().

As a parent page, this section provides a high-level overview of application categories and architectural patterns. For deep technical details, implementation specifics, and configuration guides, refer to the respective child pages:
- For command-line tools, see [Local CLI Tools](#6.1)
- For agentic workflows and tool execution, see [AI Agents and Tool Calling](#6.2)
- For Android and iOS mobile apps, see [Mobile Applications](#6.3)
- For client-side WebGPU browser applications, see [WebGPU Browser Demos](#6.4)
- For domain-specific and multi-model specialized apps, see [Specialized Applications](#6.5)

**Example Application Categories and Repository Locations**

```mermaid
graph TB
    subgraph "examples/"
        subgraph "Local CLI Tools"
            invoice["invoice-parser/<br/>Vision extraction pipeline"]
            audio_trans["audio-transcription-cli/<br/>ASR streaming"]
            meeting_sum["meeting-summarization/<br/>Transcript processing"]
        end
        
        subgraph "AI Agents"
            flight["flight-search-assistant/<br/>Tool calling workflow"]
            meeting_agent["meeting-intelligence-agent/<br/>Multi-tool orchestration"]
            localcowork["localcowork/<br/>MCP + dual-model system"]
            coding_asst["local-coding-assistant/<br/>Agentic IDE loop"]
            home_asst["home-assistant/<br/>IoT tool calling"]
        end
        
        subgraph "WebGPU Demos"
            audio_web["audio-webgpu-demo/<br/>Browser ASR+TTS"]
            vl_web["vl-webgpu-demo/<br/>Video captioning"]
            hand_voice["hand-voice-racer/<br/>MediaPipe game control"]
        end
        
        subgraph "Specialized Apps"
            car["audio-car-cockpit/<br/>Voice + CAN bus simulator"]
            voice_chat["voice-chat/<br/>Modal-based conversation"]
        end
    end
    
    subgraph "External: LeapSDK-Examples"
        subgraph "Android"
            leap_chat_a["LeapChat/MainActivity.kt"]
            audio_demo_a["LeapAudioDemo/MainActivity.kt"]
            vlm_a["VLMExample/MainActivity.kt"]
        end
        
        subgraph "iOS"
            leap_chat_i["LeapChatExample/ContentView.swift"]
            audio_demo_i["LeapAudioDemo/AudioManager.swift"]
            telco_i["TelcoTriage/Pipeline.swift"]
        end
    end
    
    invoice -->|"uses"| llama_cpp["llama-server<br/>GGUF inference"]
    audio_trans -->|"uses"| llama_cpp
    meeting_sum -->|"uses"| llama_cpp
    flight -->|"uses"| llama_cpp
    meeting_agent -->|"uses"| llama_cpp
    localcowork -->|"uses"| llama_cpp
    coding_asst -->|"uses"| llama_cpp
    home_asst -->|"uses"| llama_cpp
    
    audio_web -->|"uses"| onnx["ONNX Runtime Web<br/>WebGPU"]
    vl_web -->|"uses"| onnx
    hand_voice -->|"uses"| onnx
    
    leap_chat_a -->|"uses"| leap["LEAP SDK Runtime<br/>.bundle models"]
    audio_demo_a -->|"uses"| leap
    vlm_a -->|"uses"| leap
    leap_chat_i -->|"uses"| leap
    audio_demo_i -->|"uses"| leap
    telco_i -->|"uses"| leap
```

Sources: [README.md:31-84]()

## Application Categories

### Local CLI Tools

Command-line applications demonstrate local inference using `llama.cpp` and `llama-server` [README.md:31-38](). These tools execute entirely on local hardware without network dependencies or cloud API keys, providing fast processing for invoice data extraction, real-time audio transcription [README.md:7-16](), and meeting transcript summarization.

For detailed documentation, architecture guides, and execution parameters, see [Local CLI Tools](#6.1).

Sources: [README.md:31-40]()

### AI Agents and Tool Calling

Agentic workflows implement multi-step reasoning, dynamic tool routing, and iterative execution loops [README.md:39-42](). Applications in this category include flight search and booking [README.md:39-39](), meeting intelligence processors, Model Context Protocol (MCP) desktop orchestrators like `localcowork` [README.md:41-41](), home IoT assistants [README.md:42-42](), and readable coding assistants.

For detailed architecture, agent loop implementations, and benchmark metrics, see [AI Agents and Tool Calling](#6.2).

Sources: [README.md:31-45]()

### Mobile Applications

Native mobile apps leverage the LEAP SDK (`LeapSDK-Examples`) to execute LFM models directly on Android and iOS devices [README.md:59-84](). These applications highlight edge-first architectures, low-latency streaming responses, and enterprise reference implementations such as the Telco Triage support assistant [README.md:84-84]().

For platform-specific integration guides, UI wiring, and model bundling pipelines, see [Mobile Applications](#6.3).

Sources: [README.md:59-84]()

### WebGPU Browser Demos

Browser-based AI applications run LFM models entirely client-side using WebGPU and ONNX Runtime Web [README.md:46-58](). These zero-install demos provide instant access to speech recognition, text-to-speech, video captioning [examples/vl-webgpu-demo/README.md:42-42](), and interactive browser games controlled by hand gestures and voice commands [README.md:56-56]().

For browser runtime setup, model conversion, and performance optimization, see [WebGPU Browser Demos](#6.4).

Sources: [README.md:46-58](), [examples/audio-webgpu-demo/README.md:1-53](), [examples/vl-webgpu-demo/README.md:1-53]()

### Specialized Applications

Domain-specific applications combine multiple model modalities and serverless cloud execution. Examples include voice-controlled car cockpits integrating audio models with CAN-bus simulation [README.md:40-40](), bidirectional translation systems, and serverless voice chat applications powered by Modal [README.md:31-45]().

For comprehensive walkthroughs of specialized architectures, see [Specialized Applications](#6.5).

Sources: [README.md:31-45]()

## Example Application Architecture Patterns

**Code Entity Mapping: Applications to Core Components**

```mermaid
graph TB
    subgraph "Local CLI Applications"
        invoice_main["invoice-parser/main.py"]
        audio_cli["audio-transcription-cli/transcribe.py"]
        coding_asst_main["local-coding-assistant/main.py"]
    end
    
    subgraph "Agent Applications"
        flight_agent["flight-search-assistant/agent.py"]
        home_asst_main["home-assistant/main.py"]
        localcowork_main["localcowork/src-tauri/src/agent/"]
    end
    
    subgraph "WebGPU Applications"
        audio_web_main["audio-webgpu-demo/src/main.js"]
        vl_web_main["vl-webgpu-demo/src/main.js"]
        racer_main["hand-voice-racer/src/game.js"]
    end
    
    subgraph "Mobile Applications"
        android_main["LeapSDK-Examples/Android/*/MainActivity.kt"]
        ios_main["examples/telco-triage-ios/TelcoTriage/Pipeline.swift"]
    end
    
    subgraph "Inference Runtimes"
        llama_server["llama-server<br/>HTTP API"]
        llama_py["llama_cpp.Llama<br/>Python binding"]
        onnx_web["ort.InferenceSession<br/>ONNX Runtime Web"]
        leap_runtime["LeapModel<br/>LEAP SDK"]
    end
    
    invoice_main -->|"HTTP requests"| llama_server
    coding_asst_main -->|"HTTP requests"| llama_server
    localcowork_main -->|"HTTP requests"| llama_server
    
    audio_cli -->|"Direct calls"| llama_py
    flight_agent -->|"Direct calls"| llama_py
    
    audio_web_main -->|"WebGPU"| onnx_web
    vl_web_main -->|"WebGPU"| onnx_web
    racer_main -->|"WebGPU"| onnx_web
    
    android_main -->|"JNI"| leap_runtime
    ios_main -->|"Native binding"| leap_runtime
```

Sources: [README.md:31-84](), [examples/vl-webgpu-demo/README.md:130-139]()

**Application Complexity Tiers**

```mermaid
graph LR
    subgraph "Tier 1: Basic"
        T1A["audio-transcription-cli/transcribe.py"]
        T1B["LeapSDK-Examples/iOS/LeapSloganExample/"]
    end
    
    subgraph "Tier 2: Intermediate"
        T2A["invoice-parser/"]
        T2B["vl-webgpu-demo/"]
    end
    
    subgraph "Tier 3: Advanced"
        T3A["local-coding-assistant/"]
        T3B["home-assistant/"]
    end
    
    subgraph "Tier 4: Expert"
        T4A["localcowork/"]
        T4B["telco-triage-ios/"]
    end
```

Sources: [README.md:31-84](), [examples/vl-webgpu-demo/README.md:124-139]()

---

