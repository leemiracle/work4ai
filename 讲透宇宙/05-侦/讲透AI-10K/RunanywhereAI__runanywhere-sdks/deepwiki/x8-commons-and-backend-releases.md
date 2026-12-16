<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · extra page Commons and Backend Releases · fetched 2026-11-19 -->

# Commons and Backend Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-build.yml](.github/workflows/pr-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [engines/llamacpp/CMakeLists.txt](engines/llamacpp/CMakeLists.txt)
- [engines/llamacpp/patch_ggml_armv7.cmake](engines/llamacpp/patch_ggml_armv7.cmake)
- [engines/llamacpp/patches/001-metal-residency-set-guard.patch](engines/llamacpp/patches/001-metal-residency-set-guard.patch)
- [examples/android/RunAnywhereAI/app/gradle.lockfile](examples/android/RunAnywhereAI/app/gradle.lockfile)
- [examples/android/RunAnywhereAI/scripts/verify.sh](examples/android/RunAnywhereAI/scripts/verify.sh)
- [examples/flutter/RunAnywhereAI/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java](examples/flutter/RunAnywhereAI/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java)
- [examples/flutter/RunAnywhereAI/ios/Runner/GeneratedPluginRegistrant.m](examples/flutter/RunAnywhereAI/ios/Runner/GeneratedPluginRegistrant.m)
- [examples/flutter/RunAnywhereAI/pubspec.yaml](examples/flutter/RunAnywhereAI/pubspec.yaml)
- [sdk/runanywhere-cli/packaging/homebrew/rcli.rb.in](sdk/runanywhere-cli/packaging/homebrew/rcli.rb.in)
- [sdk/runanywhere-cli/scripts/package-rcli.sh](sdk/runanywhere-cli/scripts/package-rcli.sh)
- [sdk/runanywhere-commons/CMakeLists.txt](sdk/runanywhere-commons/CMakeLists.txt)
- [sdk/runanywhere-commons/exports/RACommons.exports](sdk/runanywhere-commons/exports/RACommons.exports)
- [sdk/runanywhere-commons/include/rac/infrastructure/http/rac_http_client.h](sdk/runanywhere-commons/include/rac/infrastructure/http/rac_http_client.h)
- [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_endpoints.h](sdk/runanywhere-commons/include/rac/infrastructure/network/rac_endpoints.h)
- [sdk/runanywhere-commons/scripts/build-android.sh](sdk/runanywhere-commons/scripts/build-android.sh)
- [sdk/runanywhere-commons/scripts/build-ios.sh](sdk/runanywhere-commons/scripts/build-ios.sh)
- [sdk/runanywhere-commons/scripts/build-linux.sh](sdk/runanywhere-commons/scripts/build-linux.sh)
- [sdk/runanywhere-commons/src/infrastructure/http/rac_http_client_default.cpp](sdk/runanywhere-commons/src/infrastructure/http/rac_http_client_default.cpp)
- [sdk/runanywhere-commons/src/infrastructure/http/rac_http_client_emscripten.cpp](sdk/runanywhere-commons/src/infrastructure/http/rac_http_client_emscripten.cpp)
- [sdk/runanywhere-commons/src/infrastructure/http/rac_http_transport.cpp](sdk/runanywhere-commons/src/infrastructure/http/rac_http_transport.cpp)
- [sdk/runanywhere-commons/src/infrastructure/http/rac_http_transport_ref.h](sdk/runanywhere-commons/src/infrastructure/http/rac_http_transport_ref.h)
- [sdk/runanywhere-commons/src/infrastructure/network/endpoints.cpp](sdk/runanywhere-commons/src/infrastructure/network/endpoints.cpp)
- [sdk/runanywhere-commons/src/jni/runanywhere_commons_jni.cpp](sdk/runanywhere-commons/src/jni/runanywhere_commons_jni.cpp)
- [sdk/runanywhere-commons/tests/CMakeLists.txt](sdk/runanywhere-commons/tests/CMakeLists.txt)
- [sdk/runanywhere-flutter/pubspec.yaml](sdk/runanywhere-flutter/pubspec.yaml)
- [sdk/runanywhere-flutter/scripts/package-sdk.sh](sdk/runanywhere-flutter/scripts/package-sdk.sh)
- [sdk/runanywhere-kotlin/scripts/package-sdk.sh](sdk/runanywhere-kotlin/scripts/package-sdk.sh)
- [sdk/runanywhere-react-native/packages/onnx/RunAnywhereONNX.podspec](sdk/runanywhere-react-native/packages/onnx/RunAnywhereONNX.podspec)
- [sdk/runanywhere-react-native/scripts/package-sdk.sh](sdk/runanywhere-react-native/scripts/package-sdk.sh)
- [sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_http_client.h](sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_http_client.h)
- [sdk/runanywhere-swift/scripts/build-core-xcframework.sh](sdk/runanywhere-swift/scripts/build-core-xcframework.sh)
- [sdk/runanywhere-swift/scripts/package-sdk.sh](sdk/runanywhere-swift/scripts/package-sdk.sh)
- [sdk/runanywhere-swift/scripts/release-swift-binaries.sh](sdk/runanywhere-swift/scripts/release-swift-binaries.sh)
- [sdk/runanywhere-swift/scripts/sync-checksums.sh](sdk/runanywhere-swift/scripts/sync-checksums.sh)
- [sdk/runanywhere-web/scripts/package-sdk.sh](sdk/runanywhere-web/scripts/package-sdk.sh)
- [sdk/runanywhere-web/wasm/CMakeLists.txt](sdk/runanywhere-web/wasm/CMakeLists.txt)

</details>



This document details the `commons-release.yml` GitHub Actions workflow responsible for building and publishing *RACommons* and the backend XCFrameworks and native libraries. It explains the workflow's implementation, critical build steps, versioning strategies, and artifact sanitization procedures that ensure deterministic builds, reproducible archives, and checksum verification. 

---

## Scope and Purpose

The **Commons and Backend Releases** cover:

- The `commons-release.yml` workflow that builds *RACommons* (the C++ core infrastructure) for iOS and Android.
- The production of backend libraries supporting ML inference engines, including llama.cpp (LLM, VLM) and ONNX Runtime with Sherpa (STT, TTS, VAD).
- The sanitization of artifacts to remove developer-specific paths and timestamps, enabling deterministic archives.
- Generating cryptographic checksums (`sha256`) for release packages to verify integrity and authenticity.
- Publishing these artifacts as versioned GitHub Releases, consumed by various platform SDKs (Swift, Kotlin).

This workflow is a foundation for downstream platform SDKs and unified releases coordinated by `release-all.yml`.

Sources: [.github/workflows/commons-release.yml:1-461](), [sdk/runanywhere-commons/scripts/build-ios.sh:1-104]()

---

## Overview of RACommons

RACommons is the essential C++ shared infrastructure library that all platform SDKs and backends depend on. Its responsibilities include:

- Logging, error handling, and event telemetry (`rac_logger`).
- Service registry and modular provider infrastructure (`rac_service_registry`).
- Model lifecycle and management (download orchestration, storage abstractions).
- Platform adapters with Apple-specific backends (Foundation Models, System TTS on iOS/macOS).

Artifacts produced:

- **iOS/macOS:** `RACommons.xcframework` containing device, simulator, and macOS slices.
- **Android:** `librac_commons.so` and `librac_commons_jni.so` for various ABIs (`arm64-v8a`, `armeabi-v7a`, `x86_64`).

RACommons lays the groundwork, unifying core ABI and shared runtime logic for all RunAnywhere platform SDKs.

Sources: [sdk/runanywhere-commons/CMakeLists.txt:1-130](), [.github/workflows/commons-release.yml:54-85]()

---

## commons-release.yml Workflow Architecture

The `commons-release.yml` workflow triggers on:

- Tag pushes matching `commons-v*` (e.g., `commons-v0.2.0`).
- Being called as a reusable workflow by `release-all.yml` with an explicit version input.
- Manual dispatch with version input.

### Version Determination Logic

```bash
if (workflow_call || workflow_dispatch) then
  VERSION = inputs.version
else if tag matches refs/tags/commons-v* then
  VERSION = Extracted version suffix from tag
else if tag matches refs/tags/v* then
  VERSION = Extracted suffix from unified release tag
else
  VERSION = "0.0.0-" + <short commit SHA>
fi
```

This logic ensures the workflow can build deterministic versioned artifacts regardless of trigger method.

---

### High-Level Job Flow

```mermaid
graph TB

subgraph commons-release.yml
    Trigger["GitHub Trigger:<br>Tag 'commons-v*' or Workflow Call"]
    DetermineVersion["Determine Version from Tag or Input"]

    subgraph iOSBuildJob["build-ios"]
        SetupXcode["Setup Xcode + Tools"]
        GenerateDevConfig["Generate development_config.cpp (Supabase creds)"]
        BuildCommons["Invoke build-ios.sh (RACommons)"]
        UploadiOSArtifacts["Upload RACommons.xcframework and ZIP"]
    end

    subgraph AndroidBuildJob["build-android (matrix)"]
        SetupAndroidSDK["Setup JDK 17, Android SDK & NDK"]
        GenerateDevConfigAndroid["Generate development_config.cpp for Android"]
        DownloadSherpa["Download Sherpa-ONNX for Android"]
        BuildCommonsAndroid["Invoke build-android.sh for ABIs"]
        UploadAndroidArtifacts["Upload Android native libs per ABI"]
    end

    subgraph PublishJob["publish"]
        DownloadAllArtifacts["Download all iOS & Android build artifacts"]
        PackageReleaseAssets["Package unified RACommons zip per platform"]
        CreateGitHubRelease["Create GitHub Release 'commons-v${VERSION}'"]
    end

    Trigger --> DetermineVersion
    DetermineVersion --> iOSBuildJob
    DetermineVersion --> AndroidBuildJob
    iOSBuildJob --> PublishJob
    AndroidBuildJob --> PublishJob
end
```

**Development Configuration Injection**: At build time, the workflow injects credentials from secrets into `development_config.cpp` so RACommons can access backend services without hardcoded keys. This file is generated separately for iOS and Android builds.

Sources: [.github/workflows/commons-release.yml:15-192](), [.github/workflows/commons-release.yml:94-165](), [sdk/runanywhere-commons/scripts/build-ios.sh:1-104]()

---

## iOS Build Process Details

The iOS build job executes `sdk/runanywhere-commons/scripts/build-ios.sh` which delegates to the Swift SDK script:

- Builds multi-architecture slices: iOS device (arm64), iOS simulator (x86_64 + arm64), and optionally macOS (arm64).
- Produces `RACommons.xcframework`, optionally with backends excluded (`--skip-backends` flag).
- Packages output as a versioned ZIP archive with SHA-256 checksum in `dist/packages/RACommons-ios-v${VERSION}.zip`.
- Uses environment variable `ZERO_AR_DATE=1` to strip timestamp differences from static archives for deterministic builds.

Finally, the workflow uploads these artifacts for later download in the publish step.

Sources: [.github/workflows/commons-release.yml:166-182](), [sdk/runanywhere-commons/scripts/build-ios.sh:1-104]()

---

## Android Build Process Details

Android build runs with a **matrix** over the supported ABIs:

| ABI         | Description          | Rationale            |
|-------------|----------------------|----------------------|
| `arm64-v8a` | 64-bit ARM           | Majority of Android devices |
| `armeabi-v7a`| 32-bit ARM          | Older devices         |
| `x86_64`    | Intel 64-bit         | Emulator support      |

Process per ABI:

- Download Sherpa-ONNX Android dependencies containing ONNX Runtime and Sherpa native libraries.
- Verify existence of the native `.so` dynamic libraries necessary for the backend.
- Invoke `./scripts/build-android.sh all <abi>` to build RACommons native libraries for that architecture.
- Package as versioned ZIP files containing `jniLibs/<abi>/*.so` and headers.

This ABI-specific packaging minimizes download size on the Kotlin SDK side, supporting incremental updates.

Sources: [.github/workflows/commons-release.yml:196-343]()

---

## Backend Build and Packaging

The `backends-release.yml` workflow builds the native ML backends:

| Backend          | Capabilities             | Main Dependencies         |
|------------------|--------------------------|---------------------------|
| LlamaCPP         | LLM & VLM inference      | llama.cpp, ggml           |
| ONNX             | STT, TTS, VAD components | ONNX Runtime, Sherpa-ONNX |

Build process:

- iOS:
  - Download vendored ONNX Runtime and Sherpa-ONNX XCFrameworks.
  - Build static libraries for backends, then assemble them into `RABackendLLAMACPP.xcframework` and `RABackendONNX.xcframework`.
- Android:
  - Download Sherpa-ONNX Android `.so` binaries.
  - Build per ABI `.so` backend libraries in parallel.
  - Package per ABI archives with all required `.so` files.

All backend libraries link dependencies statically or side-by-side as needed to simplify SDK usage.

Sources: [.github/workflows/backends-release.yml:1-500](), [sdk/runanywhere-commons/scripts/build-ios.sh:486-520]()

---

## Artifact Packaging and Sanitization

### Deterministic Archives for iOS XCFrameworks

- Stripping timestamps from `.a` archive members using `ZERO_AR_DATE=1` environment variable.
- Removing absolute developer-specific paths from Mach-O binaries to avoid reproducibility drift.
- Signing and notarization are handled separately by downstream workflows.
- A dedicated script (`create-reproducible-xcframework-zip.sh`) packages the XCFramework folder into a zip archive with fixed metadata.

### Android Binary Sanitization

- Verifying that `.so` files contain no unwanted embedded paths or developer toolchain references.
- Packaging native libs with headers per ABI to facilitate Kotlin SDK downloads.
- SHA256 hashes are computed and staged for GitHub Release artifacts.

### SHA256 Checksum Generation

- Checksums computed after packaging.
- Sidecar `.sha256` files are included with zip archives.
- CI gates verify no placeholders or unintended content inside any package.

Sources: [sdk/runanywhere-swift/scripts/build-core-xcframework.sh:1-50]() (referenced by build-ios.sh), [sdk/runanywhere-commons/scripts/build-ios.sh:34-100](), [.github/workflows/commons-release.yml:100-110]().

---

## Versioning and Dependency Coordination

The release workflows follow strict versioning and tagging conventions:

| Artifact        | Tag Pattern          | Description                    |
|-----------------|----------------------|--------------------------------|
| RACommons       | `commons-v<version>` | Core infra only                |
| Backends        | `backends-v<version>`| ML backends (llamacpp, onnx)  |
| Unified Releases| `v<version>`          | All components combined        |

**Dependency Chain:**  
1. RACommons builds first, publishing core libraries for all platforms.  
2. Backends build next, linking against and depending on RACommons.  
3. Platform SDK releases refer to these artifacts, ensuring consistent API compatibility.

Unified releases (`release-all.yml`) orchestrate all components with aligned versioning, propagating the version via workflow inputs.

### Kotlin SDK Version Resolution

The Kotlin SDK uses a tri-level version resolution strategy to accommodate local, JitPack, and CI builds:

```kotlin
val resolvedVersion =
    System.getenv("SDK_VERSION")?.removePrefix("v") ?:  // CI release tag
    System.getenv("VERSION")?.removePrefix("v") ?:     // JitPack artifact version
    "0.1.5-SNAPSHOT"                                   // Local fallback
```

Downloads of native libraries for Android are controlled per ABI, minimizing network overhead during app build time.

Sources: [.github/workflows/release-all.yml:84-175](), [sdk/runanywhere-kotlin/build.gradle.kts:59-64](), [sdk/runanywhere-kotlin/build.gradle.kts:530-590]()

---

## Integration with Platform SDKs

| Platform SDK | Consume Artifacts | Method                                   | Artifact Location                |
|--------------|-------------------|------------------------------------------|--------------------------------|
| Swift        | RACommons & Backends | `Package.swift` binary targets referencing XCFramework ZIPs | `Binaries/` directory or GitHub Release |
| Kotlin       | RACommons & Backends | Gradle `downloadJniLibs` task downloads ZIPs per ABI | `src/androidMain/jniLibs/<abi>/` |

Swift Package Manager uses XCFrameworks packaged at ZIP root to avoid nested paths.

The Kotlin SDK downloads only needed ABIs, performing extraction and linking automatically in the build process.

Sources: [.github/workflows/swift-sdk-release.yml:100-230](), [sdk/runanywhere-kotlin/build.gradle.kts:520-650]()

---

## Skip Publish Feature for Unified Releases

To avoid duplicated releases during unified release trains, both commons and backends release workflows support a `skip_publish` input flag.

- When `skip_publish=true`, no GitHub Release is created by that workflow.
- The `release-all.yml` workflow later assembles all artifacts and creates a singular unified GitHub release tag.
- This prevents confusion and keeps the release train atomic.

Example usage in `release-all.yml`:

```yaml
release-commons:
  uses: ./.github/workflows/commons-release.yml
  with:
    version: ${{ needs.setup.outputs.version }}
    skip_publish: true
```

Sources: [.github/workflows/commons-release.yml:30-35](), [.github/workflows/release-all.yml:140-160]()

---

# Diagram: Commons and Backends Artifacts Flow to SDKs

```mermaid
graph LR

subgraph "Release Assets on GitHub"
    RACommonsIOSZip[/"RACommons-ios-vX.Y.Z.zip\n(RACommons.xcframework zipped at root)"/]
    RACommonsAndroidZip[/"RACommons-android-arm64-v8a-vX.Y.Z.zip\n(and other ABIs)"/]

    LlamaIOSZip[/"RABackendLLAMACPP-ios-vX.Y.Z.zip"/]
    LlamaAndroidZip[/"RABackendLLAMACPP-android-*-vX.Y.Z.zip"/]

    OnnxIOSZip[/"RABackendONNX-ios-vX.Y.Z.zip"/]
    OnnxAndroidZip[/"RABackendONNX-android-*-vX.Y.Z.zip"/]
end

subgraph SwiftSDK["Swift SDK"]
    SwiftBinariesDir["Binaries/ Directory\n(latest downloaded binaries)"]
    SwiftPackageSwift["Package.swift\n(binaryTarget references)"]
end

subgraph KotlinSDK["Kotlin SDK"]
    GradleBuildGradle["build.gradle.kts\n(downloadJniLibs task)"]
    JNI_LIBS["src/androidMain/jniLibs/\n(arm64-v8a, armeabi-v7a, x86_64)"]
end

RACommonsIOSZip --> SwiftBinariesDir
LlamaIOSZip --> SwiftBinariesDir
OnnxIOSZip --> SwiftBinariesDir
SwiftBinariesDir --> SwiftPackageSwift

RACommonsAndroidZip --> GradleBuildGradle
LlamaAndroidZip --> GradleBuildGradle
OnnxAndroidZip --> GradleBuildGradle
GradleBuildGradle --> JNI_LIBS
```

This diagram summarizes how built artifacts flow from the Commons and Backend release pipelines into their respective platform SDK consumption paths.

---

# Summary

The **Commons and Backend Releases** automate the robust, repeatable build and packaging of:

- RACommons core C++ infrastructure libraries for iOS and Android.
- Machine Learning backend libraries (LlamaCPP and ONNX) encapsulating LLM, VLM, STT, TTS, and VAD capabilities.
- Deterministic XCFramework and native library archive creation with path sanitization and timestamp normalization.
- Provision of cryptographically hashed release artifacts published as GitHub Releases, versioned independently (`commons-v*`, `backends-v*`) or unified (`v*`).
- Enablement of platform SDKs to consume stable binary targets, providing seamless AI feature integration without native build burdens.

This modular, cross-platform release infrastructure underpins the entire RunAnywhere SDK ecosystem's native binary deployment strategy.

---

## References

- [sdk/runanywhere-commons/scripts/build-ios.sh:1-104]()
- [.github/workflows/commons-release.yml:1-461]()
- [.github/workflows/backends-release.yml:1-500]()
- [.github/workflows/release-all.yml:1-200]()
- [sdk/runanywhere-kotlin/build.gradle.kts:500-650]()

---

