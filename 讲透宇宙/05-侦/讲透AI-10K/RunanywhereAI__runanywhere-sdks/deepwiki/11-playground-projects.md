<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 11 Playground Projects · fetched 2026-11-19 -->

# Playground Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [LICENSE](LICENSE)
- [Playground/README.md](Playground/README.md)
- [Playground/YapRun/YapRun.xcodeproj/project.pbxproj](Playground/YapRun/YapRun.xcodeproj/project.pbxproj)
- [Playground/YapRun/YapRun.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](Playground/YapRun/YapRun.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [Playground/YapRun/YapRun/ContentView.swift](Playground/YapRun/YapRun/ContentView.swift)
- [Playground/YapRun/YapRun/Core/AppTypes.swift](Playground/YapRun/YapRun/Core/AppTypes.swift)
- [Playground/YapRun/YapRun/Core/ModelRegistry.swift](Playground/YapRun/YapRun/Core/ModelRegistry.swift)
- [Playground/YapRun/YapRun/Features/Home/HomeViewModel.swift](Playground/YapRun/YapRun/Features/Home/HomeViewModel.swift)
- [Playground/YapRun/YapRun/Features/Home/ModelCardView.swift](Playground/YapRun/YapRun/Features/Home/ModelCardView.swift)
- [Playground/YapRun/YapRun/Features/Onboarding/OnboardingViewModel.swift](Playground/YapRun/YapRun/Features/Onboarding/OnboardingViewModel.swift)
- [Playground/YapRun/YapRun/Features/Onboarding/Steps/KeyboardSetupStepView.swift](Playground/YapRun/YapRun/Features/Onboarding/Steps/KeyboardSetupStepView.swift)
- [Playground/YapRun/YapRun/Features/Playground/PlaygroundViewModel.swift](Playground/YapRun/YapRun/Features/Playground/PlaygroundViewModel.swift)
- [Playground/YapRun/YapRun/Features/VoiceKeyboard/FlowSessionManager.swift](Playground/YapRun/YapRun/Features/VoiceKeyboard/FlowSessionManager.swift)
- [Playground/YapRun/YapRun/Shared/SharedConstants.swift](Playground/YapRun/YapRun/Shared/SharedConstants.swift)
- [Playground/YapRun/YapRun/Shared/SharedDataBridge.swift](Playground/YapRun/YapRun/Shared/SharedDataBridge.swift)
- [Playground/YapRun/YapRun/YapRunApp.swift](Playground/YapRun/YapRun/YapRunApp.swift)
- [Playground/YapRun/YapRun/macOS/Features/FlowBarView.swift](Playground/YapRun/YapRun/macOS/Features/FlowBarView.swift)
- [Playground/YapRun/YapRun/macOS/Features/MacHomeView.swift](Playground/YapRun/YapRun/macOS/Features/MacHomeView.swift)
- [Playground/YapRun/YapRun/macOS/MacAppDelegate.swift](Playground/YapRun/YapRun/macOS/MacAppDelegate.swift)
- [Playground/YapRun/YapRun/macOS/Services/MacDictationService.swift](Playground/YapRun/YapRun/macOS/Services/MacDictationService.swift)
- [Playground/YapRun/YapRunKeyboard/KeyboardView.swift](Playground/YapRun/YapRunKeyboard/KeyboardView.swift)
- [Playground/YapRun/YapRunKeyboard/KeyboardViewController.swift](Playground/YapRun/YapRunKeyboard/KeyboardViewController.swift)
- [Playground/YapRun/YapRunKeyboard/SharedConstants.swift](Playground/YapRun/YapRunKeyboard/SharedConstants.swift)
- [Playground/YapRun/YapRunKeyboard/SharedDataBridge.swift](Playground/YapRun/YapRunKeyboard/SharedDataBridge.swift)
- [Playground/android-use-agent/ASSESSMENT.md](Playground/android-use-agent/ASSESSMENT.md)
- [Playground/android-use-agent/README.md](Playground/android-use-agent/README.md)
- [Playground/android-use-agent/X_POST.md](Playground/android-use-agent/X_POST.md)
- [Playground/android-use-agent/app/src/main/AndroidManifest.xml](Playground/android-use-agent/app/src/main/AndroidManifest.xml)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/AgentApplication.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/AgentApplication.kt)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/AgentForegroundService.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/AgentForegroundService.kt)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/AgentViewModel.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/AgentViewModel.kt)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/accessibility/AgentAccessibilityService.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/accessibility/AgentAccessibilityService.kt)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/actions/AppActions.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/actions/AppActions.kt)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/kernel/ActionExecutor.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/kernel/ActionExecutor.kt)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/kernel/ActionHistory.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/kernel/ActionHistory.kt)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/kernel/AgentKernel.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/kernel/AgentKernel.kt)
- [Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/kernel/SystemPrompts.kt](Playground/android-use-agent/app/src/main/java/com/runanywhere/agent/kernel/SystemPrompts.kt)
- [Playground/android-use-agent/assets/android_agent_muted.mp4](Playground/android-use-agent/assets/android_agent_muted.mp4)
- [Playground/linux-voice-assistant/CMakeLists.txt](Playground/linux-voice-assistant/CMakeLists.txt)
- [Playground/linux-voice-assistant/README.md](Playground/linux-voice-assistant/README.md)
- [Playground/linux-voice-assistant/scripts/download-models.sh](Playground/linux-voice-assistant/scripts/download-models.sh)
- [Playground/linux-voice-assistant/src/audio/audio_playback.h](Playground/linux-voice-assistant/src/audio/audio_playback.h)
- [Playground/on-device-browser-agent/package.json](Playground/on-device-browser-agent/package.json)
- [Playground/openclaw-hybrid-assistant/CMakeLists.txt](Playground/openclaw-hybrid-assistant/CMakeLists.txt)
- [Playground/openclaw-hybrid-assistant/README.md](Playground/openclaw-hybrid-assistant/README.md)
- [Playground/openclaw-hybrid-assistant/build.sh](Playground/openclaw-hybrid-assistant/build.sh)
- [Playground/openclaw-hybrid-assistant/scripts/download-models.sh](Playground/openclaw-hybrid-assistant/scripts/download-models.sh)
- [Playground/openclaw-hybrid-assistant/tests/test_integration.cpp](Playground/openclaw-hybrid-assistant/tests/test_integration.cpp)
- [sdk/runanywhere-commons/.clang-format](sdk/runanywhere-commons/.clang-format)
- [sdk/runanywhere-commons/src/server/http_server.cpp](sdk/runanywhere-commons/src/server/http_server.cpp)

</details>



Playground projects are experimental demonstration projects that showcase advanced SDK integration patterns beyond what the standard example applications cover. These projects explore specialized use cases such as hybrid cloud/local architectures, custom network protocols, and performance-optimized pipelines across multiple platforms.

Each playground project is self-contained and demonstrates techniques that can inspire production deployments or serve as reference implementations for advanced usage scenarios.

For standard platform-specific example applications (iOS, Android, Web, React Native), see [Example Applications](#10).

---

## Project Portfolio Overview

The playground currently hosts four main projects plus additional smaller ones, each illustrating different advanced integration strategies and platform targets:

| Project                      | Platform(s)              | Description                                                                                      |
|------------------------------|-------------------------|--------------------------------------------------------------------------------------------------|
| [OpenClaw Hybrid Assistant](#11.1) | Linux (ALSA)            | Hybrid cloud/local voice assistant integrating local STT/TTS with a cloud LLM over raw WebSocket. |
| [YapRun Voice Dictation App](#11.2) | iOS/macOS (SwiftUI)     | On-device voice dictation featuring a custom keyboard extension, multiple Whisper backends, and Live Activity support. |
| [Android Use Agent](#11.3)          | Android (Kotlin)        | Fully on-device autonomous agent navigating Android UI via Accessibility API and on-device LLM with tool calling. |
| [Additional Playground Projects](#11.4) | iOS, Linux, Chrome      | Miscellaneous experimental projects including an iOS AI demo, a Linux voice assistant, and a Chrome extension AI agent. |

These projects collectively demonstrate integration of RunAnywhere SDK capabilities with various platform-specific features, network patterns, and user experience designs.

---

## 11.1 OpenClaw Hybrid Assistant

The OpenClaw Hybrid Assistant is a Linux-based voice assistant designed for edge devices like Raspberry Pi. Unlike fully local assistants, it performs on-device voice activity detection (VAD), speech-to-text (STT), and text-to-speech (TTS), but delegates natural language understanding and reasoning to a cloud LLM accessed via a raw WebSocket client following RFC 6455.

This hybrid architecture protects privacy by doing sensitive audio processing locally, while leveraging powerful cloud reasoning.

### High-Level Architecture

```mermaid
graph TB
  subgraph "Linux Device (Raspberry Pi)"
    MC["Microphone (ALSA)"]
    CP["AudioCapture (src/audio/audio_capture.cpp)"]
    WW["WakeWord (ONNX openWakeWord)"]
    VD["Voice Activity Detection (Silero VAD)"]
    STT["Speech-to-Text (Parakeet TDT-CTC 110M)"]
    WS["OpenClawClient WebSocket (src/network/openclaw_client.cpp)"]
    TTSQ["TTSQueue (src/pipeline/tts_queue.cpp)"]
    TTS["Text-to-Speech (Piper Lessac Medium)"]
    SPK["Speaker (ALSA)"]
    CHM["WaitingChime (src/audio/waiting_chime.cpp)"]
    VP["VoicePipeline (src/pipeline/voice_pipeline.cpp)"]
  end

  subgraph "Cloud OpenClaw Gateway"
    CLOUD["Cloud LLM (WebSocket Port 8082)"]
  end

  MC --> CP --> WW --> VD --> STT --> WS -->|send transcriptions| CLOUD
  CLOUD --> WS --> VP --> TTSQ --> TTS --> SPK
  VP --> CHM --> TTS
```

Key points:

- ALSA handles audio capture/playback.
- On-device ONNX models run VAD, STT, and TTS.
- The WebSocket client implements raw RFC 6455 handshake and framing without external libraries.
- The system supports barge-in via continuous wake word detection even during TTS playback.
- Streaming TTS producer/consumer queue allows overlapping synthesis and playback for low latency.

For full details, see the [OpenClaw Hybrid Assistant](#11.1) child page.

**Sources:** [Playground/openclaw-hybrid-assistant/README.md:1-88](), [Playground/openclaw-hybrid-assistant/CMakeLists.txt:60-94]()

---

## 11.2 YapRun Voice Dictation App

YapRun is an iOS and macOS multiplatform app showcasing a fully on-device voice dictation experience powered by RunAnywhere SDK.

Key features include:

- A custom keyboard extension for use system-wide.
- Multiple Whisper backend options allowing users to select between optimized engines for different hardware.
- Live Activity support on iOS showing real-time transcription progress on Lock Screen and Dynamic Island.
- A macOS menu bar agent enabling global hotkey dictation and status monitoring.
- Offline-ready architecture with downloaded models cached locally and no cloud dependencies for speech recognition.

YapRun integrates deeply with platform features like SwiftUI, keyboard extensions, Live Activities, and system services to create a seamless dictation experience.

For implementation details, see the [YapRun Voice Dictation App](#11.2) page.

**Sources:** [Playground/README.md:7-34](), [Playground/YapRun/YapRun.xcodeproj/project.pbxproj:1-150]()

---

## 11.3 Android Use Agent

The Android Use Agent is a fully autonomous AI agent running entirely on-device without cloud dependency. It leverages the RunAnywhere SDK combined with llama.cpp for local LLM inference and Android's Accessibility API to perceive and navigate the phone UI.

Highlights:

- Implements a robust observe-reason-act loop that captures screen state, reasons next UI actions via LLM, and executes actions like tap, input, scroll.
- Parses accessibility trees to extract an indexed, compact representation of interactive UI elements.
- Supports sophisticated tool calling formats from LLM output including XML `<tool_call>`, function calls like `ui_tap(index=5)`, and JSON decision objects.
- Includes hardware-specific optimizations such as Samsung foreground boost to circumvent background throttling.
- Features smart pre-launch of apps via Android intents based on user goals.
- Optional vision-language model analysis to enhance context.
- Voice integration with Whisper-based STT and Android TTS for spoken feedback.

The Android Use Agent exemplifies advanced on-device AI automation on mobile devices.

For comprehensive information, see the [Android Use Agent](#11.3) page.

**Sources:** [Playground/android-use-agent/README.md:1-112](), [Playground/android-use-agent/X_POST.md:1-110]()

---

## 11.4 Additional Playground Projects

Several smaller experimental projects round out the playground collection:

- **swift-starter-app:** A privacy-first iOS demo app built with SwiftUI demonstrating core RunAnywhere SDK capabilities including LLM chat, Whisper-powered speech-to-text, neural TTS, and voice pipelines with VAD support.

- **linux-voice-assistant:** A fully on-device Linux voice assistant running VAD (Silero), STT (Whisper Tiny EN), LLM inference (Qwen3 via llama.cpp), and neural TTS (Piper). This project runs on Raspberry Pi 5 and x86_64/Linux platforms with no cloud dependencies.

  Architecture includes tightly integrated ALSA audio capture/playback and a complete voice pipeline orchestrating VAD → STT → LLM → TTS in local inference loops.

- **on-device-browser-agent:** A Chrome extension that automates browser tasks completely on-device by combining WebLLM with WebGPU acceleration. This project features a two-agent architecture (Planner + Navigator), DOM and Vision modes for page understanding, and site-specific automation workflows for Amazon, YouTube, and others.

These projects extend the range of RunAnywhere SDK applications into new domains and provide varied integration examples across platforms and languages.

See the [Additional Playground Projects](#11.4) page for details.

**Sources:** [Playground/README.md:5-66](), [Playground/linux-voice-assistant/README.md:1-167]()

---

## Bridging Natural Language Concepts to Code Entities

To understand how natural language system components correspond to actual code artifacts, the following diagrams map key system concepts to code entities across the major playground projects.

### Diagram 1: OpenClaw Hybrid Assistant - From Voice Interaction to Code

```mermaid
graph LR
  Mic["Microphone (ALSA)"] --> AudioCapture["AudioCapture (src/audio/audio_capture.cpp)"]
  AudioCapture --> WakeWord["ONNX WakeWord Backend<br/>rac_wakeword_onnx_create()"]
  WakeWord --> VAD["Silero VAD (ONNX)<br/>rac_vad_onnx_create()"]
  VAD --> STT["Parakeet STT (ONNX)<br/>rac_stt_onnx_create()"]
  STT --> OpenClawClient["OpenClawClient WebSocket<br/>src/network/openclaw_client.cpp"]
  OpenClawClient --> Cloud["OpenClaw Gateway (WebSocket)"]
  Cloud --> WSReceive["handle_speak_message()"]
  WSReceive --> VoicePipeline["VoicePipeline (src/pipeline/voice_pipeline.cpp)"]
  VoicePipeline --> TTSQueue["TTSQueue (src/pipeline/tts_queue.cpp)"]
  TTSQueue --> TTS["Piper TTS (ONNX)<br/>rac_tts_onnx_create()"]
  TTS --> AudioPlayback["AudioPlayback (src/audio/audio_playback.cpp)"]
  AudioPlayback --> Speaker["Speaker (ALSA)"]
```

This diagram outlines the exact files and functions responsible for each stage in the hybrid voice assistant pipeline.

### Diagram 2: Android Use Agent - From User Goal to UI Action Execution

```mermaid
graph TB
  UserGoal["User Goal (Natural Language)"]
  UserGoal --> AgentKernel["AgentKernel (app/src/main/java/com/runanywhere/agent/kernel/AgentKernel.kt)"]
  AgentKernel --> ScreenParser["ScreenParser (Accessibility Tree Parser)"]
  ScreenParser --> UIElements["Indexed UI Elements List"]
  AgentKernel --> LLMInference["LLM Inference (RunAnywhere SDK + llama.cpp)"]
  LLMInference --> ToolCallParser["ToolCallParser (parse <tool_call> XML, ui_tap())"]
  ToolCallParser --> ActionExecutor["ActionExecutor (app/src/main/java/com/runanywhere/agent/kernel/ActionExecutor.kt)"]
  ActionExecutor --> AccessibilityAPI["Android Accessibility API (perform gestures)"]
  AccessibilityAPI --> UIUpdate["UI updates visible to user"]
```

This graph clarifies the flow from natural language user commands down to concrete UI actions via code components.

---

## Conclusion

The playground projects in the RunAnywhere SDK repository provide a rich set of advanced, experimental examples that illustrate how to integrate, orchestrate, and optimize AI capabilities across diverse platforms and architectures.

These are valuable resources for understanding the full breadth of RunAnywhere SDK usage beyond the standard example apps, showcasing patterns such as:

- Hybrid architecture combining local inference with cloud services
- On-device autonomy using accessibility and LLM tool calling
- Cross-platform voice UI paradigms including custom keyboards and menu bar agents
- Advanced audio I/O with low-latency cancellation and streaming synthesis
- Custom protocol implementations such as raw WebSocket clients
- Multi-threaded producer-consumer concurrency models for efficient pipeline throughput
- Comprehensive and layered testing strategies including fake servers and integration tests

For full technical details on each project, follow the linked child pages:

- [OpenClaw Hybrid Assistant](#11.1)
- [YapRun Voice Dictation App](#11.2)
- [Android Use Agent](#11.3)
- [Additional Playground Projects](#11.4)

---

**Sources:**  
- [Playground/README.md:1-68]()  
- [Playground/openclaw-hybrid-assistant/README.md:1-127]()  
- [Playground/openclaw-hybrid-assistant/CMakeLists.txt:60-94]()  
- [Playground/openclaw-hybrid-assistant/tests/test_integration.cpp:88-426]()  
- [Playground/YapRun/YapRun.xcodeproj/project.pbxproj:1-150]()  
- [Playground/android-use-agent/README.md:1-112]()  
- [Playground/android-use-agent/X_POST.md:1-110]()  
- [Playground/linux-voice-assistant/README.md:1-167]()

---

