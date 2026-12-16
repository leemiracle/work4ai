<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 12 Development Guides · fetched 2026-11-19 -->

# Development Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-build.yml](.github/workflows/pr-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [engines/llamacpp/CMakeLists.txt](engines/llamacpp/CMakeLists.txt)
- [engines/llamacpp/patch_ggml_armv7.cmake](engines/llamacpp/patch_ggml_armv7.cmake)
- [engines/llamacpp/patches/001-metal-residency-set-guard.patch](engines/llamacpp/patches/001-metal-residency-set-guard.patch)
- [examples/android/RunAnywhereAI/app/gradle.lockfile](examples/android/RunAnywhereAI/app/gradle.lockfile)
- [examples/android/RunAnywhereAI/scripts/verify.sh](examples/android/RunAnywhereAI/scripts/verify.sh)
- [examples/flutter/RunAnywhereAI/README.md](examples/flutter/RunAnywhereAI/README.md)
- [examples/flutter/RunAnywhereAI/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java](examples/flutter/RunAnywhereAI/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java)
- [examples/flutter/RunAnywhereAI/ios/Runner/GeneratedPluginRegistrant.m](examples/flutter/RunAnywhereAI/ios/Runner/GeneratedPluginRegistrant.m)
- [examples/flutter/RunAnywhereAI/pubspec.yaml](examples/flutter/RunAnywhereAI/pubspec.yaml)
- [examples/ios/RunAnywhereAI/AGENTS.md](examples/ios/RunAnywhereAI/AGENTS.md)
- [examples/ios/RunAnywhereAI/README.md](examples/ios/RunAnywhereAI/README.md)
- [examples/ios/RunAnywhereAI/RunAnywhereExportedSymbols.txt](examples/ios/RunAnywhereAI/RunAnywhereExportedSymbols.txt)
- [examples/ios/RunAnywhereAI/docs/RELEASE_INSTRUCTIONS.md](examples/ios/RunAnywhereAI/docs/RELEASE_INSTRUCTIONS.md)
- [examples/react-native/RunAnywhereAI/README.md](examples/react-native/RunAnywhereAI/README.md)
- [sdk/runanywhere-cli/packaging/homebrew/rcli.rb.in](sdk/runanywhere-cli/packaging/homebrew/rcli.rb.in)
- [sdk/runanywhere-cli/scripts/package-rcli.sh](sdk/runanywhere-cli/scripts/package-rcli.sh)
- [sdk/runanywhere-commons/README.md](sdk/runanywhere-commons/README.md)
- [sdk/runanywhere-commons/docs/DEVELOPMENT.md](sdk/runanywhere-commons/docs/DEVELOPMENT.md)
- [sdk/runanywhere-commons/scripts/build-android.sh](sdk/runanywhere-commons/scripts/build-android.sh)
- [sdk/runanywhere-commons/scripts/build-ios.sh](sdk/runanywhere-commons/scripts/build-ios.sh)
- [sdk/runanywhere-commons/scripts/build-linux.sh](sdk/runanywhere-commons/scripts/build-linux.sh)
- [sdk/runanywhere-flutter/pubspec.yaml](sdk/runanywhere-flutter/pubspec.yaml)
- [sdk/runanywhere-flutter/scripts/package-sdk.sh](sdk/runanywhere-flutter/scripts/package-sdk.sh)
- [sdk/runanywhere-kotlin/scripts/package-sdk.sh](sdk/runanywhere-kotlin/scripts/package-sdk.sh)
- [sdk/runanywhere-react-native/packages/onnx/RunAnywhereONNX.podspec](sdk/runanywhere-react-native/packages/onnx/RunAnywhereONNX.podspec)
- [sdk/runanywhere-react-native/scripts/package-sdk.sh](sdk/runanywhere-react-native/scripts/package-sdk.sh)
- [sdk/runanywhere-swift/README.md](sdk/runanywhere-swift/README.md)
- [sdk/runanywhere-swift/VERSION](sdk/runanywhere-swift/VERSION)
- [sdk/runanywhere-swift/docs/DEVELOPMENT.md](sdk/runanywhere-swift/docs/DEVELOPMENT.md)
- [sdk/runanywhere-swift/scripts/build-core-xcframework.sh](sdk/runanywhere-swift/scripts/build-core-xcframework.sh)
- [sdk/runanywhere-swift/scripts/package-sdk.sh](sdk/runanywhere-swift/scripts/package-sdk.sh)
- [sdk/runanywhere-swift/scripts/release-swift-binaries.sh](sdk/runanywhere-swift/scripts/release-swift-binaries.sh)
- [sdk/runanywhere-swift/scripts/sync-checksums.sh](sdk/runanywhere-swift/scripts/sync-checksums.sh)
- [sdk/runanywhere-web/scripts/package-sdk.sh](sdk/runanywhere-web/scripts/package-sdk.sh)

</details>



This page provides comprehensive guides for developers contributing to the RunAnywhere SDK or building custom integrations. It covers the high-level overview of the development workflows including building the SDK from source and understanding the release process across platforms.

For detailed SDK usage documentation, see [Overview](#1). For platform-specific API documentation and examples, refer to [iOS/Swift SDK](#4), [Android/Kotlin SDK](#5), [Web SDK](#6), and [React Native SDK](#7).

This page serves as a PARENT page to detailed specialized child pages:

- [Building from Source](#12.1) — Step-by-step instructions to build the SDK and each component from source, including platform-specific prerequisites and scripts organization.
- [Release Process](#12.2) — Overview and details of the CI/CD workflows for building, packaging, versioning, and publishing the SDK across all platforms.

---

## Purpose and Scope

The RunAnywhere SDK development environment includes multiple languages and platforms unified by a shared C++ core with a modular backend system. Contributors may need to build native C++ libraries, platform SDK wrappers, and related tooling like CLI or example apps. Managing releases involves orchestrated CI workflows for building and publishing binary artifacts for all supported platforms.

This page orients contributors to the development tooling and workflow landscape, clarifies how the build and release processes relate, and points to child pages for comprehensive technical details.

---

## Building from Source Overview

The RunAnywhere SDK build system features multiple layers:

- **C++ Commons Core and Backends:**  
  The RACommons C++ library and ML backends (LlamaCPP, ONNX, Sherpa, etc.) form the foundation. They are built using CMake with platform-specific configurations, producing static or shared libraries.

- **Platform SDK Wrappers:**  
  Wrappers target multiple platforms and languages:
  - Swift Package for iOS/macOS (XCFrameworks)
  - Kotlin Multiplatform for Android/JVM (.so native libraries bundled in AAR)
  - TypeScript-based Web SDK with Emscripten WASM compilation
  - React Native SDK with Native Modules bridging native iOS/Android

- **Helper Scripts and CI Integration:**  
  Build helper scripts (e.g. `build-core-xcframework.sh`, `build-kotlin.sh`, `build-web.sh`) automate compilation and packaging.
  
Refer to [Building from Source](#12.1) for details including required tools, recommended environment setup, build targets, and troubleshooting tips.

---

## Release Process Overview

The release process is automated via GitHub Actions workflows that coordinate multiple build stages:

1. **Commons/Backend Release:**  
   Builds base C++ libraries and ML backends for iOS and Android. Produces versioned XCFrameworks and .so shared libs.

2. **Platform SDK Releases:**  
   Each platform SDK has its own release workflow (e.g., Swift, Kotlin). These workflows download pre-built native binaries, wrap them for each platform, package with metadata, and publish to distribution channels such as GitHub Releases, Maven Central, or npm.

3. **Unified Release Workflow:**  
   Orchestrates the release trains coordinating commons, backends, and platform SDKs to produce atomic, version-coherent releases across the monorepo.

All workflow scripts enforce version consistency via a centralized `VERSIONS` file and use reproducible archive packaging to ensure binary integrity.

Refer to [Release Process](#12.2) for in-depth explanations of workflow jobs, artifact staging, signing, checksum verification, and publishing steps.

---

## How Building and Releasing Interact

- Developers first build native C++ libraries and backends either locally or via CI.  
- Platform SDK releases depend on these native binaries being available as artifacts. For example, the Swift SDK release workflow fetches the commons and backend XCFramework zip files to assemble its package.  
- The overall release-all workflow triggers commons/backend builds first and then platform SDK builds, publishing all artifacts under the same version tag.

This layered approach decouples components to enhance build efficiency and supports flexible release strategies including partial component releases or dry runs.

---

## Bridging Natural Language Space to Code Entities

The following diagrams connect high-level concepts (natural language) with their corresponding code artifacts or build scripts to facilitate navigation for contributors.

### Diagram 1: Mapping System Concepts to C++ Core Build Entities

```mermaid
graph LR
    NL_Core["RACommons C++ Core"] --> CMakeCommons["sdk/runanywhere-commons/CMakeLists.txt"]
    NL_Backend_Llama["LlamaCPP Backend (LLM)"] --> LlamaCMake["engines/llamacpp/CMakeLists.txt"]
    NL_Backend_Onnx["ONNX Backend (STT, TTS)"] --> OnnxCMake["engines/onnx/CMakeLists.txt"]
    NL_BuildScript["iOS Build Script"] --> iOSBuild["sdk/runanywhere-commons/scripts/build-ios.sh"]
    NL_BuildScript --> SwiftXCFramework["sdk/runanywhere-swift/scripts/build-core-xcframework.sh"]
```

*This diagram shows how the core C++ system concepts map to specific build configuration files and scripts that manage their compilation and packaging.*

Sources: [sdk/runanywhere-commons/CMakeLists.txt](), [engines/llamacpp/CMakeLists.txt](), [sdk/runanywhere-commons/scripts/build-ios.sh](), [sdk/runanywhere-swift/scripts/build-core-xcframework.sh]()

---

### Diagram 2: CI/CD Release Workflow and Artifact Flow

```mermaid
graph TD
    TriggerTag["Git Tag Push: e.g. v1.2.3"] --> Validate["validate job: Check version & secrets"]
    Validate --> CommonsRelease["commons-release.yml\nBuild RACommons & Backends"]
    CommonsRelease --> CommonsArtifacts["Artifacts: racommons-ios-v<ver>.zip\nracommons-android-<abi>-v<ver>.zip"]
    CommonsArtifacts --> BackendRelease["backends-release.yml\nBuild ML backends"]
    BackendRelease --> BackendArtifacts["Artifacts: backend-llamacpp-ios-v<ver>.zip\nbackend-onnx-android-<abi>-v<ver>.zip"]
    BackendArtifacts --> SwiftRelease["swift-sdk-release.yml\nUpdate binaries, Publish"]
    BackendArtifacts --> KotlinRelease["kotlin-sdk-release.yml\nDownload JNI libs, Build, Publish"]
    SwiftRelease --> GitHubRelease["GitHub Release with checksums"]
    KotlinRelease --> GitHubRelease
    KotlinRelease --> MavenCentral["Publish artifacts to Maven Central"]
```

*This shows the stages triggered by a version tag, starting with validating inputs, building core native binaries, then backends, followed by platform SDK packaging and publishing.*

Sources: [.github/workflows/release.yml](), [.github/workflows/release-all.yml]()

---

## Summary and Next Steps

To contribute or build custom integrations:

1. Familiarize yourself with the layered architecture of the SDK and its platform abstractions.
2. Follow the step-by-step instructions in the [Building from Source](#12.1) page for your target platform(s).
3. Understand the release mechanics in the [Release Process](#12.2) to create or troubleshoot CI/CD build and distribution pipelines.
4. Leverage the detailed build scripts and CI workflows as references to automate your local or remote builds.

For detailed tutorial-style guides on building each SDK and the full release pipeline, visit the child pages:

- [Building from Source](#12.1)
- [Release Process](#12.2)

---

# Links to Child Pages

### 12.1. Building from Source  
Step-by-step instructions for compiling all SDK components from source, covering prerequisites, platform-dependent considerations, and the scripts directory organization.

### 12.2. Release Process  
Detailed documentation of the GitHub CI/CD release workflows, versioning strategy, and orchestration of commons, backend, platform SDK, and unified releases.

---

**Sources:**  
- sdk/runanywhere-commons/CMakeLists.txt  
- engines/llamacpp/CMakeLists.txt  
- sdk/runanywhere-commons/scripts/build-ios.sh  
- .github/workflows/release.yml  
- .github/workflows/release-all.yml  
- sdk/runanywhere-swift/Package.swift  
- sdk/runanywhere-kotlin/build.gradle.kts  
- sdk/runanywhere-web/scripts/build-web.sh  
- sdk/runanywhere-react-native/scripts/package-sdk.sh

---

