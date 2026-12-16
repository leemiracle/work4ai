<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 6 Web Example: LeapVoiceAssistantDemo · fetched 2026-11-26 -->

# Web Example: LeapVoiceAssistantDemo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapVoiceAssistantDemo/app/proguard-rules.pro](Android/LeapVoiceAssistantDemo/app/proguard-rules.pro)
- [Web/LeapVoiceAssistantDemo/.gitignore](Web/LeapVoiceAssistantDemo/.gitignore)
- [Web/LeapVoiceAssistantDemo/README.md](Web/LeapVoiceAssistantDemo/README.md)
- [Web/LeapVoiceAssistantDemo/build.gradle.kts](Web/LeapVoiceAssistantDemo/build.gradle.kts)
- [Web/LeapVoiceAssistantDemo/gradle.properties](Web/LeapVoiceAssistantDemo/gradle.properties)
- [Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml](Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties)
- [Web/LeapVoiceAssistantDemo/gradlew](Web/LeapVoiceAssistantDemo/gradlew)
- [Web/LeapVoiceAssistantDemo/gradlew.bat](Web/LeapVoiceAssistantDemo/gradlew.bat)
- [Web/LeapVoiceAssistantDemo/settings.gradle.kts](Web/LeapVoiceAssistantDemo/settings.gradle.kts)
- [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html](Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html)
- [Web/LeapVoiceAssistantDemo/webpack.config.d/inference-engine-copy.js](Web/LeapVoiceAssistantDemo/webpack.config.d/inference-engine-copy.js)

</details>



The `LeapVoiceAssistantDemo` for Web is a Kotlin/Wasm port of the voice assistant experience. It demonstrates how to integrate the LeapSDK into a browser environment using the `wasmJs` target and Jetpack Compose for Web. The demo features the `VoiceAssistantWidget` from the `leap-ui` library, providing a full-screen, interactive AI voice assistant that performs real-time inference directly in the browser.

### System Overview

The application bridges the high-level Compose UI with a low-level WebAssembly inference engine. Because web browsers have strict security requirements for multi-threaded WASM and microphone access, the project includes specific configuration for security headers and binary management.

#### High-Level Architecture
```mermaid
graph TD
    subgraph "Browser Tab (Main Thread)"
        UI["Compose-for-Web UI"] -- "renders" --> VAW["VoiceAssistantWidget"]
        VAW -- "interacts with" --> SDK["LeapSDK (Kotlin/Wasm)"]
        SDK -- "manages" --> AP["AudioPipeline.kt"]
    end

    subgraph "Web Workers"
        IE["inference_engine.wasm"]
        IEW["inference_engine_worker.js"]
    end

    SDK -- "postMessage / SharedArrayBuffer" --> IE
    AP -- "AudioContext / getUserMedia" --> UI
```
**Sources:** [Web/LeapVoiceAssistantDemo/README.md:1-20](), [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html:19-24]()

### Key Components

| Component | Responsibility |
| :--- | :--- |
| **`wasmJs` Target** | The Kotlin Multiplatform target that compiles Kotlin code to WebAssembly [build.gradle.kts:10-17](). |
| **`VoiceAssistantWidget`** | A shared UI component from `leap-ui` that handles the visual state of the assistant [README.md:3-6](). |
| **`AudioPipeline.kt`** | Handles browser-specific audio I/O using `getUserMedia` for the microphone and `AudioContext` for playback [README.md:61-61](). |
| **Inference Engine** | A multi-threaded binary suite (`inference_engine.wasm`, `inference_engine.js`, `inference_engine_worker.js`) extracted from the SDK klib [build.gradle.kts:36-55](). |

### Build and Deployment Workflows

The project uses Gradle to manage the complex toolchain required for Kotlin/Wasm, including Node.js, Yarn, and Binaryen.

#### Development Workflow
To run the demo locally, use the `wasmJsBrowserDevelopmentRun` task. This starts a development server at `http://localhost:8080`.
*   **Security:** The server automatically applies COOP/COEP headers via `webpack.config.d/headers.js` to enable `SharedArrayBuffer` [README.md:28-30]().
*   **Proxying:** API requests for model manifests are proxied to `https://leap.liquid.ai` via `webpack.config.d/dev-proxy.js` [README.md:32-33]().

#### Production Workflow
The `wasmJsBrowserDistribution` task generates a static bundle in `build/dist/wasmJs/productionExecutable/`. This bundle is self-contained but requires a web server configured with the correct security headers to function [README.md:38-43]().

### Technical Deep Dives

For detailed information on specific aspects of the web implementation, refer to the following child pages:

#### [Web Build System and Kotlin/Wasm Toolchain](#6.1)
Covers the Gradle configuration, the `extractWasmVendor` task that pulls native binaries from the `.klib` file, and the Webpack scripts used to bundle the application.
*   **See also:** [Web/LeapVoiceAssistantDemo/build.gradle.kts:40-66]()

#### [Web Runtime: Browser Audio and Inference Engine](#6.2)
Details the runtime requirements, including the necessity of HTTPS/localhost for microphone access, the multi-threaded execution model of the inference engine, and the role of `index.html` in bootstrapping the environment.
*   **See also:** [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html:20-24](), [Web/LeapVoiceAssistantDemo/README.md:10-14]()

---
**Sources:** 
* [Web/LeapVoiceAssistantDemo/README.md:1-63]()
* [Web/LeapVoiceAssistantDemo/build.gradle.kts:10-66]()
* [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html:1-25]()

---

