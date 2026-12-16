<!-- source: DeepWiki mcp.deepwiki.com · repo supertone-oss-archive/supertonic · page 4 Client Applications (Web, iOS, Flutter) · fetched 2026-11-19 -->

# Client Applications (Web, iOS, Flutter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flutter/README.md](flutter/README.md)
- [ios/README.md](ios/README.md)
- [web/README.md](web/README.md)

</details>



The client applications layer provides graphical user interface (GUI) wrappers around the Supertonic on-device text-to-speech inference pipeline. These applications enable end-users to interact with the multilingual TTS engine across different platforms—including modern web browsers, iOS devices, and cross-platform desktop/mobile environments—without interacting directly with the command-line interface. Each client application embeds or dynamically loads the core ONNX models and voice styles from `assets/onnx/` and `assets/voice_styles/` to deliver real-time synthesis, performance tracking (such as RTF metrics), and audio playback [web/README.md:1-42, ios/README.md:9-18, flutter/README.md:1-13]().

```mermaid
graph TD
    UI["UI Layer"] -->|Input Text & Config| Service["Inference Service Wrapper"]
    Service -->|Tokenization & Preprocessing| Preproc["UnicodeProcessor / Preprocessor"]
    Preproc -->|Tensors| Runtime["ONNX Runtime Execution Provider"]
    Runtime -->|Mel Spectrogram / Audio| Audio["Audio Playback & WAV Export"]

    subgraph "NaturalLanguageSpace"
        UI
    end

    subgraph "CodeEntitySpace"
        Service
        Preproc
        Runtime
        Audio
    end
```
*Sources: web/README.md:31-42, ios/README.md:67-72, flutter/README.md:1-10*

---

## Architecture and Client Overview

The repository provides three distinct GUI client implementations, each tailored to its host ecosystem while sharing the same underlying model assets and processing logic. 

```mermaid
graph TD
    ClientApps["Client Applications"] --> Web["Web Demo (ONNX Runtime Web)"]
    ClientApps --> iOS["iOS Demo App (SwiftUI)"]
    ClientApps --> Flutter["Flutter App (macOS/Desktop)"]

    Web --> WebFiles["web/README.md"]
    iOS --> iOSFiles["ios/README.md"]
    Flutter --> FlutterFiles["flutter/README.md"]

    subgraph "NaturalLanguageSpace"
        ClientApps
    end

    subgraph "CodeEntitySpace"
        WebFiles
        iOSFiles
        FlutterFiles
    end
```
*Sources: web/README.md:1-10, ios/README.md:1-18, flutter/README.md:1-12*

---

## 4.1 Web Demo (ONNX Runtime Web + Vite)

The web client runs entirely client-side inside modern web browsers using ONNX Runtime Web [web/README.md:9-35](). It leverages WebGPU acceleration with automatic fallback to WebAssembly (WASM) for broad device compatibility [web/README.md:34](). Users can input multilingual text across 31 supported languages, select from pre-extracted voice style presets (`M1-M5`, `F1-F5`), adjust denoising steps, and export generated audio directly as WAV files [web/README.md:31-42].

For complete details on setup, Vite configuration, and browser execution semantics, see [Web Demo (ONNX Runtime Web + Vite)](#4.1).

*Sources: web/README.md:1-130*

---

## 4.2 iOS Demo App

The iOS application is a native SwiftUI implementation designed to run Supertonic 3 on-device [ios/README.md:1-10](). Built using `xcodegen` [ios/README.md:37-56](), the app structures its architecture around modular components including `App.swift`, `ContentView.swift`, `TTSViewModel.swift`, `TTSService.swift`, and `AudioPlayer.swift` [ios/README.md:67-72]. It supports multiline text input, NFE (denoising step) adjustment sliders, language selection, and real-time RTF (Real-Time Factor) calculation displaying elapsed time versus generated audio duration [ios/README.md:9-16].

For complete details on project generation, asset bundling, and runtime wrapper implementation, see [iOS Demo App](#4.2).

*Sources: ios/README.md:1-86*

---

## 4.3 Flutter Desktop/Mobile App

The Flutter client provides a cross-platform wrapper utilizing the `flutter_onnxruntime` package [flutter/README.md:9-12](). Centered around `lib/main.dart` and helper utilities, the application manages asset bundling, pubspec dependencies, and platform-specific configurations [flutter/README.md:1-12](). Current testing and verification focus primarily on macOS desktop execution via Xcode project runners, Podfiles, and security entitlements [flutter/README.md:11-26].

For complete details on package dependencies, build steps, and desktop integration, see [Flutter Desktop/Mobile App](#4.3).

*Sources: flutter/README.md:1-45*

---

