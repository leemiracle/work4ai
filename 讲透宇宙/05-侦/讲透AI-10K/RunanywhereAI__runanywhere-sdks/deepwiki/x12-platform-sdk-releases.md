<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · extra page Platform SDK Releases · fetched 2026-11-19 -->

# Platform SDK Releases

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
- [sdk/runanywhere-commons/VERSION](sdk/runanywhere-commons/VERSION)
- [sdk/runanywhere-commons/VERSIONS](sdk/runanywhere-commons/VERSIONS)
- [sdk/runanywhere-commons/scripts/build-android.sh](sdk/runanywhere-commons/scripts/build-android.sh)
- [sdk/runanywhere-commons/scripts/build-ios.sh](sdk/runanywhere-commons/scripts/build-ios.sh)
- [sdk/runanywhere-commons/scripts/build-linux.sh](sdk/runanywhere-commons/scripts/build-linux.sh)
- [sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml)
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml)
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml)
- [sdk/runanywhere-flutter/pubspec.yaml](sdk/runanywhere-flutter/pubspec.yaml)
- [sdk/runanywhere-flutter/scripts/package-sdk.sh](sdk/runanywhere-flutter/scripts/package-sdk.sh)
- [sdk/runanywhere-kotlin/scripts/package-sdk.sh](sdk/runanywhere-kotlin/scripts/package-sdk.sh)
- [sdk/runanywhere-react-native/package.json](sdk/runanywhere-react-native/package.json)
- [sdk/runanywhere-react-native/packages/core/package.json](sdk/runanywhere-react-native/packages/core/package.json)
- [sdk/runanywhere-react-native/packages/llamacpp/package.json](sdk/runanywhere-react-native/packages/llamacpp/package.json)
- [sdk/runanywhere-react-native/packages/onnx/RunAnywhereONNX.podspec](sdk/runanywhere-react-native/packages/onnx/RunAnywhereONNX.podspec)
- [sdk/runanywhere-react-native/packages/onnx/package.json](sdk/runanywhere-react-native/packages/onnx/package.json)
- [sdk/runanywhere-react-native/scripts/package-sdk.sh](sdk/runanywhere-react-native/scripts/package-sdk.sh)
- [sdk/runanywhere-swift/scripts/build-core-xcframework.sh](sdk/runanywhere-swift/scripts/build-core-xcframework.sh)
- [sdk/runanywhere-swift/scripts/package-sdk.sh](sdk/runanywhere-swift/scripts/package-sdk.sh)
- [sdk/runanywhere-swift/scripts/release-swift-binaries.sh](sdk/runanywhere-swift/scripts/release-swift-binaries.sh)
- [sdk/runanywhere-swift/scripts/sync-checksums.sh](sdk/runanywhere-swift/scripts/sync-checksums.sh)
- [sdk/runanywhere-web/package.json](sdk/runanywhere-web/package.json)
- [sdk/runanywhere-web/packages/core/package.json](sdk/runanywhere-web/packages/core/package.json)
- [sdk/runanywhere-web/packages/llamacpp/package.json](sdk/runanywhere-web/packages/llamacpp/package.json)
- [sdk/runanywhere-web/packages/onnx/package.json](sdk/runanywhere-web/packages/onnx/package.json)
- [sdk/runanywhere-web/scripts/package-sdk.sh](sdk/runanywhere-web/scripts/package-sdk.sh)

</details>



This document details the release workflows of the platform-specific RunAnywhere SDKs: Swift (iOS/macOS), Kotlin (Android/JVM), React Native, and Flutter. Each platform SDK has an independent release CI workflow responsible for building, testing, packaging, and optionally publishing SDK artifacts. Additionally, a unified packaging contract (`package-sdk.sh`) standardizes how SDKs package outputs during release.

For context, releasing the RACommons native core and backend libraries is documented separately under [Commons and Backend Releases](#7.2.1). Coordinated multi-component releases occur via a unified orchestration workflow described at [Unified Release Workflow](#7.2.3).

---

## Version Tagging Strategy

Each platform SDK listens for Git tags with a platform-specific prefix to trigger its release workflow. This approach allows independent or orchestrated releases per platform.

| Platform     | Tag Prefix      | Example          | Workflow File                         |
|--------------|-----------------|------------------|-------------------------------------|
| Swift        | `swift-v`       | `swift-v1.0.0`   | `.github/workflows/swift-sdk-release.yml`      |
| Kotlin       | `kotlin-v`      | `kotlin-v1.0.0`  | `.github/workflows/kotlin-sdk-release.yml`     |
| React Native | `react-native-v`| `react-native-v1.0.0` | `.github/workflows/react-native-sdk-release.yml` |
| Flutter      | `flutter-v`     | `flutter-v1.0.0` | `.github/workflows/flutter-sdk-release.yml`     |

The main unified release workflow (triggered by tags like `v1.0.0`) calls these platform SDK workflows with the `skip_publish` flag enabled. This prevents individual GitHub releases per platform and creates instead a single consolidated GitHub release.

Sources:  
[.github/workflows/swift-sdk-release.yml:20-21](),  
[.github/workflows/kotlin-sdk-release.yml:20-21](),  
[.github/workflows/react-native-sdk-release.yml:20-21](),  
[.github/workflows/release-all.yml:29-30]()

---

## Swift SDK Release Workflow

The Swift SDK is released via `.github/workflows/swift-sdk-release.yml`. It builds the Swift Package wrapping RACommons and backend XCFrameworks, updates binary references, and optionally creates a GitHub release.

### Trigger & Version Resolution

Three triggering events lead to version resolution: tag push, manual workflow dispatch, or unified release workflow call.

```mermaid
graph TB
    subgraph "Trigger Events"
        TAG["Tag Push<br/>swift-v*"]
        DISPATCH["Manual Dispatch<br/>with version input"]
        UNIFIED["Unified Release<br/>workflow_call"]
    end
    
    subgraph "Version Resolution"
        EXTRACT["Extract Version<br/>from tag or input"]
        SET["Set version output<br/>for downstream jobs"]
    end
    
    subgraph "Build Configuration"
        BINARIES["update_binaries flag<br/>(download latest backends)"]
        DRY_RUN["dry_run flag<br/>(skip release creation)"]
        SKIP["skip_publish flag<br/>(for unified release)"]
    end
    
    TAG --> EXTRACT
    DISPATCH --> EXTRACT
    UNIFIED --> EXTRACT
    
    EXTRACT --> SET
    SET --> BINARIES
    SET --> DRY_RUN
    SET --> SKIP
    
    style TAG fill:#f9f9f9
    style DISPATCH fill:#f9f9f9
    style UNIFIED fill:#f9f9f9
```

Sources: [.github/workflows/swift-sdk-release.yml:18-59]()

### Build and Test Job

The `build-test` job downloads RACommons and backend XCFramework binaries built in earlier commons/backend workflows. It extracts these frameworks into `sdk/runanywhere-swift/Binaries/` and verifies their presence:

- `RACommons.xcframework`
- `RABackendLLAMACPP.xcframework`
- `RABackendONNX.xcframework`

If any framework is missing, the build fails clearly.

Then, it resolves Swift package dependencies and builds the iOS archive targeting devices with `xcodebuild`. Finally, it runs `swiftlint` in strict mode.

```mermaid
graph LR
    subgraph "Artifact Download"
        COMMONS_ART["Download RACommons<br/>iOS artifacts"]
        LLAMA_ART["Download LlamaCPP<br/>iOS artifacts"]
        ONNX_ART["Download ONNX<br/>iOS artifacts"]
    end
    
    subgraph "Setup Phase"
        EXTRACT["Extract XCFrameworks<br/>to Binaries/ directory"]
        VERIFY["Verify required<br/>frameworks present"]
    end
    
    subgraph "Build Phase"
        RESOLVE["swift package resolve"]
        BUILD["xcodebuild<br/>iOS device archive"]
        LINT["swiftlint --strict"]
    end
    
    COMMONS_ART --> EXTRACT
    LLAMA_ART --> EXTRACT
    ONNX_ART --> EXTRACT
    
    EXTRACT --> VERIFY
    VERIFY --> RESOLVE
    RESOLVE --> BUILD
    BUILD --> LINT
    
    style VERIFY fill:#f9f9f9
```

Sources: [.github/workflows/swift-sdk-release.yml:70-305]()

### Binary Update Job

When `update_binaries` is true (default on tag push), the workflow downloads the latest native binary artifacts and updates the Swift SDK's binary version references.

The job:

- Downloads RACommons and backend XCFramework archives matching the release version
- Copies XCFrameworks to `sdk/runanywhere-swift/Binaries/`
- Updates `VERSION` file and `Package.swift` with new binary versions
- Commits the changes to the main branch

```mermaid
graph TB
    subgraph "Download Artifacts"
        DL_COMMONS["Download racommons-ios-{version}"]
        DL_LLAMA["Download backend-llamacpp-ios-{version}"]
        DL_ONNX["Download backend-onnx-ios-{version}"]
    end
    
    subgraph "Update SDK"
        COPY["Copy XCFrameworks<br/>to sdk/runanywhere-swift/Binaries/"]
        VERSION["Update VERSION file<br/>with release version"]
        PACKAGE["Update Package.swift<br/>commonsVersion + coreVersion"]
    end
    
    subgraph "Commit Changes"
        GIT_ADD["git add VERSION<br/>Package.swift"]
        GIT_COMMIT["git commit<br/>chore(swift): update version"]
        GIT_PUSH["git push origin<br/>HEAD:main"]
    end
    
    DL_COMMONS --> COPY
    DL_LLAMA --> COPY
    DL_ONNX --> COPY
    
    COPY --> VERSION
    VERSION --> PACKAGE
    PACKAGE --> GIT_ADD
    GIT_ADD --> GIT_COMMIT
    GIT_COMMIT --> GIT_PUSH
    
    style PACKAGE fill:#f9f9f9
```

The `Package.swift` file contains:

```swift
let commonsVersion = "0.17.5"  // RACommons release version
let coreVersion = "0.17.5"     // Backend libraries release version
```

Sources: [.github/workflows/swift-sdk-release.yml:310-435](), [.github/workflows/swift-sdk-release.yml:389-415]()

### Publish Release Job

This job creates a GitHub Release tagged with `swift-v{version}`. It attaches the built artifacts and includes detailed installation instructions for Swift Package Manager consumers.

The release instruction snippet demonstrates how to declare the SDK dependency referencing the GitHub tag:

```swift
dependencies: [
    .package(
        url: "https://github.com/RunanywhereAI/runanywhere-sdks",
        from: "1.0.0"
    )
]
```

The job only runs if:

- `dry_run` is not true
- `skip_publish` is not true
- Triggered from a relevant tag or manual dispatch

Sources: [.github/workflows/swift-sdk-release.yml:439-539]()

---

## Kotlin SDK Release Workflow

The Kotlin SDK release workflow (`kotlin-sdk-release.yml`) builds and packages the native JNI libraries and JVM artifacts for Android/Multiplatform consumers.

### Native Library Build Matrix

The workflow compiles native binaries for three Android ABIs in parallel:

- `arm64-v8a` (64-bit ARM, ~85% of devices)
- `armeabi-v7a` (32-bit ARM, legacy devices)
- `x86_64` (emulator & Intel devices)

Each ABI build follows these steps:

- Sources checkout
- Android NDK setup (version 27.3.13750724)
- Download Sherpa-ONNX third-party dependencies
- Build all required native libraries for that ABI

Outputs per ABI include native shared libraries (`.so` files) partitioned by functional categories (commons core JNI libs, llama.cpp backend JNI libs, onnx backend JNI libs).

```mermaid
graph TB
    subgraph "Build Matrix Strategy"
        ARM64["Build arm64-v8a<br/>(64-bit ARM, ~85% devices)"]
        ARM32["Build armeabi-v7a<br/>(32-bit ARM, ~12% devices)"]
        X86["Build x86_64<br/>(Intel emulators)"]
    end
    
    subgraph "Build Steps Per ABI"
        CHECKOUT["Checkout source"]
        NDK["Setup Android NDK<br/>27.0.12077973"]
        DEPS["Download Sherpa-ONNX<br/>third-party libs"]
        BUILD["Run build-android.sh<br/>all {abi}"]
    end
    
    subgraph "Artifacts Per ABI"
        JNI["dist/android/jni/{abi}/<br/>librac_commons.so<br/>librac_commons_jni.so"]
        UNIFIED["dist/android/unified/{abi}/<br/>libc++_shared.so"]
        LLAMA["dist/android/llamacpp/{abi}/<br/>librac_backend_llamacpp_jni.so<br/>librunanywhere_llamacpp.so"]
        ONNX["dist/android/onnx/{abi}/<br/>librac_backend_onnx_jni.so<br/>librunanywhere_onnx.so<br/>libonnxruntime.so"]
    end
    
    ARM64 --> CHECKOUT
    ARM32 --> CHECKOUT
    X86 --> CHECKOUT
    
    CHECKOUT --> NDK
    NDK --> DEPS
    DEPS --> BUILD
    
    BUILD --> JNI
    BUILD --> UNIFIED
    BUILD --> LLAMA
    BUILD --> ONNX
    
    style BUILD fill:#f9f9f9
```

Sources: [.github/workflows/kotlin-sdk-release.yml:72-122]()

### SDK Build with Native Library Setup

The SDK build job downloads native library artifacts for all three ABIs, copies them into the Kotlin Multiplatform (KMP) source tree under `src/androidMain/jniLibs/{abi}/`, and validates their presence.

The Android Gradle Plugin automatically packages these `.so` files inside the resulting AAR archives.

The job workflow:

- Downloads JNI libraries for each ABI
- Copies `.so` files into the correct KMP jniLibs folders
- Verifies no .so file count is zero (fails otherwise)
- Configures `gradle.properties` (disables local JNI test downloads)
- Runs `./gradlew build` and `./gradlew test` (tests continue-on-error)
- Uploads the AAR and JVM jar outputs for publishing

```mermaid
graph TB
    subgraph "Native Library Aggregation"
        DL_ARM64["Download native-libs-arm64-v8a"]
        DL_ARM32["Download native-libs-armeabi-v7a"]
        DL_X86["Download native-libs-x86_64"]
    end
    
    subgraph "Copy to KMP Structure"
        JNILIBS["Copy to<br/>src/androidMain/jniLibs/{abi}/"]
        VERIFY["Verify .so files exist<br/>Exit if count == 0"]
    end
    
    subgraph "Gradle Build"
        PROPS["Setup gradle.properties<br/>testLocal=false (default)"]
        BUILD["./gradlew build<br/>assembleRelease"]
        TEST["./gradlew test<br/>(continue-on-error)"]
    end
    
    subgraph "Outputs"
        AAR["Upload AAR<br/>kotlin-sdk-aar-{version}"]
        JAR["Upload JVM JAR<br/>kotlin-sdk-jvm-{version}"]
    end
    
    DL_ARM64 --> JNILIBS
    DL_ARM32 --> JNILIBS
    DL_X86 --> JNILIBS
    
    JNILIBS --> VERIFY
    VERIFY --> PROPS
    PROPS --> BUILD
    BUILD --> TEST
    
    TEST --> AAR
    TEST --> JAR
    
    style VERIFY fill:#f9f9f9
    style JNILIBS fill:#f9f9f9
```

Sources: [.github/workflows/kotlin-sdk-release.yml:126-279](), [.github/workflows/kotlin-sdk-release.yml:167-236]()

### Publishing to Maven Repositories

The Kotlin SDK publishes artifacts to two Maven repositories:

- **GitHub Packages** (automatic in release workflow)
- **Maven Central** (manual workflow via `publish-maven-central.yml`)

The publication includes:

- AAR file for Android platform
- JVM jar
- Maven POM files with dependency and signing info

```mermaid
graph LR
    subgraph "Build Artifacts"
        AAR["runanywhere-sdk-android.aar<br/>Android AAR"]
        JAR["runanywhere-sdk-jvm.jar<br/>JVM JAR"]
        POM["POM with dependencies<br/>+ GPG signatures"]
    end
    
    subgraph "Publication Configuration"
        GROUP["Group ID:<br/>io.github.sanchitmonga22<br/>(verified namespace)"]
        VERSION["Version from<br/>SDK_VERSION env var"]
        SIGNING["GPG signing<br/>(required for Maven Central)"]
    end
    
    subgraph "Distribution Channels"
        GH_PKG["GitHub Packages<br/>maven.pkg.github.com"]
        MAVEN["Maven Central<br/>(manual workflow)"]
    end
    
    AAR --> GROUP
    JAR --> GROUP
    POM --> GROUP
    
    GROUP --> VERSION
    VERSION --> SIGNING
    
    SIGNING --> GH_PKG
    SIGNING --> MAVEN
    
    style SIGNING fill:#f9f9f9
```

The Maven Central publishing workflow:

- Downloads native libs for the specified version
- Builds and signs the publications (e.g. using `signing` Gradle plugin and GPG keys)
- Publishes to Maven Central staging repository
- This workflow is manual due to identity verification requirements

There are separate submodules for:

- Core SDK: runanywhere-sdk (commons + core native libs)
- LlamaCPP backend: runanywhere-llamacpp
- ONNX backend: runanywhere-onnx

Each module has its own Gradle publishing configuration.

Sources: [.github/workflows/kotlin-sdk-release.yml:283-365](),  
[.github/workflows/publish-maven-central.yml:1-120](),  
[sdk/runanywhere-kotlin/build.gradle.kts:694-806]()

### JitPack Alternative Distribution

JitPack offers an on-demand build and Maven distribution for the Kotlin SDK triggered by the `kotlin-v*` tags. It works as follows:

- JitPack clones the tagged repo commit
- Installs Android SDK command-line tools (not included in JitPack by default)
- Accepts licenses, sets `ANDROID_HOME`
- Downloads native JNI libs with `downloadJniLibs` Gradle task (testLocal=false)
- Builds the SDK artifact (AAR)
- Publishes to JitPack Maven local repository

```mermaid
graph TB
    subgraph "JitPack Build Process"
        TAG["Git tag pushed<br/>kotlin-v*"]
        CLONE["JitPack clones repo<br/>at tag reference"]
        SDK["Setup Android SDK<br/>(JitPack doesn't have by default)"]
    end
    
    subgraph "Build Steps"
        DL["Download JNI libs<br/>from GitHub releases<br/>downloadJniLibs task"]
        BUILD["Build SDK<br/>assembleRelease"]
        PUB["Publish to local Maven<br/>publishToMavenLocal"]
    end
    
    subgraph "Consumption"
        REPO["User adds JitPack<br/>maven { url 'https://jitpack.io' }"]
        DEP["Add dependency<br/>com.github.RunanywhereAI<br/>.runanywhere-sdks:sdk"]
    end
    
    TAG --> CLONE
    CLONE --> SDK
    SDK --> DL
    DL --> BUILD
    BUILD --> PUB
    
    PUB --> REPO
    REPO --> DEP
    
    style SDK fill:#f9f9f9
    style DL fill:#f9f9f9
```

Note: JitPack uses `publishToMavenLocal` (the default publishing task) due to its simplified environment.

Sources: [jitpack.yml:1-32]()

---

## React Native SDK Release Workflow

The React Native SDK release, defined in `.github/workflows/react-native-sdk-release.yml`, manages multiple npm sub-packages in a Yarn workspaces monorepo. It includes native libraries bundled inside each package.

### Monorepo Package Structure

The monorepo uses three packages:

| Package                   | Path                 | Description                      |
|---------------------------|----------------------|--------------------------------|
| `@runanywhere/core`       | `packages/core`      | Core SDK with RACommons bindings and native bridges (required) |
| `@runanywhere/llamacpp`   | `packages/llamacpp`  | LLM backend bindings            |
| `@runanywhere/onnx`       | `packages/onnx`      | STT/TTS/VAD backend bindings    |

Each package includes native binaries for iOS and Android:

- iOS: `ios/Frameworks/*.xcframework`
- Android: `android/src/main/jniLibs/{abi}/*.so`

Sources: [.github/workflows/react-native-sdk-release.yml:7-11]()

### Native Binary Embedding Workflow

The workflow builds native libraries via the commons and backend workflows, then uploads per-platform artifacts for iOS and Android. It downloads these artifacts, copies them into the correct package folders, then rebuilds and zips the packages including the native code.

```mermaid
graph TB
    subgraph "iOS Frameworks Build"
        IOS_BUILD["Build on macos-14<br/>RACommons.xcframework<br/>RABackendLLAMACPP.xcframework<br/>RABackendONNX.xcframework"]
        IOS_ART["Upload artifact<br/>rn-ios-frameworks-{version}"]
    end
    
    subgraph "Android Libraries Build"
        AND_ARM64["Build arm64-v8a"]
        AND_ARM32["Build armeabi-v7a"]
        AND_X86["Build x86_64"]
        AND_ART["Upload per-ABI artifacts<br/>rn-android-native-{abi}-{version}"]
    end
    
    subgraph "SDK Assembly"
        DL["Download all artifacts"]
        COPY_IOS["Copy to packages/*/ios/Frameworks/"]
        COPY_AND["Copy to packages/*/android/src/main/jniLibs/{abi}/"]
    end
    
    subgraph "Package Distribution"
        VERSION["Update all package.json versions"]
        BUILD["yarn build<br/>(TypeScript)"]
        ZIP["Zip entire packages/<br/>with native binaries"]
        UPLOAD["Upload artifact<br/>react-native-sdk-package-{version}"]
    end
    
    IOS_BUILD --> IOS_ART
    AND_ARM64 --> AND_ART
    AND_ARM32 --> AND_ART
    AND_X86 --> AND_ART
    
    IOS_ART --> DL
    AND_ART --> DL
    
    DL --> COPY_IOS
    DL --> COPY_AND
    
    COPY_IOS --> VERSION
    COPY_AND --> VERSION
    VERSION --> BUILD
    BUILD --> ZIP
    ZIP --> UPLOAD
    
    style COPY_IOS fill:#f9f9f9
    style COPY_AND fill:#f9f9f9
```

Native library placement detail examples:

- Core package iOS frameworks include `RACommons.xcframework`.
- LlamaCPP package iOS frameworks include `RABackendLLAMACPP.xcframework`.
- ONNX package iOS frameworks include `RABackendONNX.xcframework`, `onnxruntime.xcframework`, `sherpa-onnx.xcframework`.
- Android binaries are similarly split into jniLibs folders per ABI and per package.

Sources: [.github/workflows/react-native-sdk-release.yml:68-417](), [.github/workflows/react-native-sdk-release.yml:256-347]()

### Version Synchronization

The workflow uses a Node.js version-update script to atomically set all individual packages' `package.json` versions, as well as the root manifest version.

```mermaid
graph LR
    subgraph "Version Sources"
        TAG["Git tag or input<br/>react-native-v1.0.0"]
        EXTRACT["Extract version<br/>1.0.0"]
    end
    
    subgraph "Update All Packages"
        ROOT["root package.json<br/>version: 1.0.0"]
        CORE["packages/core/package.json<br/>version: 1.0.0"]
        LLAMA["packages/llamacpp/package.json<br/>version: 1.0.0"]
        ONNX["packages/onnx/package.json<br/>version: 1.0.0"]
    end
    
    TAG --> EXTRACT
    EXTRACT --> ROOT
    EXTRACT --> CORE
    EXTRACT --> LLAMA
    EXTRACT --> ONNX
    
    style EXTRACT fill:#f9f9f9
```

This ensures all React Native SDK packages share a consistent version and meet npm/Yarn distribution requirements.

Sources: [.github/workflows/react-native-sdk-release.yml:349-370]()

---

## Flutter SDK Release Workflow (Overview)

The Flutter SDK release workflow follows similar patterns to Swift and Kotlin, packaging Flutter packages including the core and backend plugins (`runanywhere`, `runanywhere_llamacpp`, `runanywhere_onnx`) with version synchronized across packages.

The Flutter SDK's native binaries are bundled inside `ios/` and `android/` directories within each plugin package.

The `.pubspec.yaml` files specify dependencies including RACommons and lock versions precisely to match native backends. The Flutter release workflow downloads native binaries, injects them into the Flutter plugin folders, packages as versioned artifacts, and publishes them to GitHub Releases.

The packaging scripts include `package-sdk.sh` in `sdk/runanywhere-flutter`.

Sources: [sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml:1-87](),  
[sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml:1-48](),  
[sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml:1-48]()

---

## Unified Packaging Contract: `package-sdk.sh`

Each platform SDK repository contains a `package-sdk.sh` shell script that implements a standardized contract for packaging SDK artifacts during release workflows. This script is responsible for:

- Gathering built binaries (frameworks, shared libraries, JARs, NPM packages, etc.)
- Assembling versioned archives (`zip` or similar) named with a defined pattern, e.g., `<SDK>-ios-v<version>.zip`
- Computing integrity checksums (`.sha256`)
- Pushing artifacts to the designated artifact storage for the GitHub release workflow

By standardizing this contract, the unified release orchestration workflow can uniformly collect platform artifacts and create a consolidated release.

For example:

| Platform           | Package Script Path                      |
|--------------------|----------------------------------------|
| Swift              | `sdk/runanywhere-swift/scripts/package-sdk.sh`       |
| Kotlin             | `sdk/runanywhere-kotlin/scripts/package-sdk.sh`      |
| React Native       | `sdk/runanywhere-react-native/scripts/package-sdk.sh`|
| Web                | `sdk/runanywhere-web/scripts/package-sdk.sh`          |
| Flutter            | `sdk/runanywhere-flutter/scripts/package-sdk.sh`      |

These scripts are invoked by the respective release workflows when assembling final distributables.

Sources:  
- `sdk/runanywhere-swift/scripts/package-sdk.sh`  
- `sdk/runanywhere-kotlin/scripts/package-sdk.sh`  
- `sdk/runanywhere-react-native/scripts/package-sdk.sh`  
- `sdk/runanywhere-web/scripts/package-sdk.sh`  
- `sdk/runanywhere-flutter/scripts/package-sdk.sh`

---

## Integration with Unified Release Workflow

The unified release workflow (`.github/workflows/release-all.yml`) allows a single GitHub tag push (`v1.2.3`) to trigger the entire release train:

- It calls `commons-release.yml` and `backends-release.yml` with `skip_publish:true`
- It calls platform SDK release workflows with `skip_publish:true` to build and upload artifacts but skip individual GitHub releases
- After all jobs complete, it downloads all artifacts, consolidates them, and creates one GitHub release named `v1.2.3` that bundles every SDK artifact

```mermaid
graph TB
    subgraph "Unified Release Workflow"
        TAG["Tag push: v1.0.0"]
        COMMONS["Call commons-release<br/>skip_publish: true"]
        BACKENDS["Call backends-release<br/>skip_publish: true"]
    end
    
    subgraph "Platform SDK Releases"
        SWIFT["Call swift-sdk-release<br/>skip_publish: true"]
        KOTLIN["Call kotlin-sdk-release<br/>skip_publish: true"]
        RN["Call react-native-sdk-release<br/>skip_publish: true"]
    end
    
    subgraph "Unified Release Creation"
        DL["Download all artifacts<br/>from previous jobs"]
        COMBINE["Combine into unified<br/>release assets"]
        CREATE["Create single GitHub release<br/>tag: v1.0.0<br/>All assets attached"]
    end
    
    TAG --> COMMONS
    COMMONS --> BACKENDS
    BACKENDS --> SWIFT
    BACKENDS --> KOTLIN
    BACKENDS --> RN
    
    SWIFT --> DL
    KOTLIN --> DL
    RN --> DL
    
    DL --> COMBINE
    COMBINE --> CREATE
    
    style CREATE fill:#f9f9f9
```

Each platform workflow respects these conditional checks to avoid duplicate publishing:

```yaml
if: |
  inputs.dry_run != true &&
  inputs.skip_publish != true &&
  (startsWith(github.ref, 'refs/tags/<platform-prefix>-v') || ...)
```

where `<platform-prefix>` is e.g. `swift`, `kotlin`, or `react-native`.

This design enables flexible partial or full releases, isolating component builds while enabling centralized coordination.

Sources:  
[.github/workflows/swift-sdk-release.yml:444-455](),  
[.github/workflows/kotlin-sdk-release.yml:373-383](),  
[.github/workflows/react-native-sdk-release.yml:425-433](),  
[.github/workflows/release-all.yml:251-489]()

---

## Summary Table of Platform SDK Packages and Distribution

| Platform       | Package Manager              | Distribution Channel                     | Primary Artifact Format            |
|----------------|-----------------------------|-----------------------------------------|----------------------------------|
| Swift          | Swift Package Manager        | GitHub Releases (official), SPM        | XCFramework ZIP archives           |
| Kotlin         | Maven (GitHub Packages)      | GitHub Packages, Maven Central, JitPack| Android AAR, JVM JAR               |
| React Native   | NPM/Yarn/npm workspaces      | GitHub Releases (zip), Git dependency   | Zip archives with native libs     |
| Flutter        | Pub (Dart package manager)   | GitHub Releases (zip), Git dependency   | Zip archives with native plugins  |
| Web            | NPM                         | Public NPM repository                   | JavaScript + WASM modules         |

---

# Diagrams Bridging Natural Language Components to Code Entities

### 1. Swift SDK Release Workflow Components To Code

```mermaid
graph LR
    "TagPush_swift-v*" --> "Workflow_swift-sdk-release.yml"
    "Workflow_swift-sdk-release.yml" --> "Job_build-test"
    "Job_build-test" --> "ArtifactDownload"["Download RACommons + Backends XCFrameworks"]
    "ArtifactDownload" --> "ExtractToBinaries"["Extract to sdk/runanywhere-swift/Binaries/"]
    "ExtractToBinaries" --> "VerifyFrameworks"[Check RACommons.xcframework etc.]
    "VerifyFrameworks" --> "Build_iOSArchive"[xcodebuild archive]
    "Build_iOSArchive" --> "SwiftLint"[Run swiftlint --strict]
    "Workflow_swift-sdk-release.yml" --> "Job_update-binaries"
    "Job_update-binaries" --> "DownloadArtifacts"
    "DownloadArtifacts" --> "CopyXCFrameworks"
    "CopyXCFrameworks" --> "UpdateVersionFiles"
    "UpdateVersionFiles" --> "GitCommit"
    "Workflow_swift-sdk-release.yml" --> "Job_publish-release"
    "Job_publish-release" --> "CreateGitHubRelease"
```

Symbols are from `.github/workflows/swift-sdk-release.yml` jobs and steps.

### 2. Kotlin SDK Native Library Build Flow to SDK Packaging

```mermaid
graph LR
    subgraph "ABI Builds (Parallel)"
        Arm64["arm64-v8a Build"]
        Arm32["armeabi-v7a Build"]
        X86["x86_64 Build"]
    end

    Arm64 --> LLVMBuild["Native .so Libraries"]
    Arm32 --> LLVMBuild
    X86 --> LLVMBuild

    LLVMBuild --> UploadArtifacts["Upload native .so artifacts"]

    UploadArtifacts --> DownloadInSdkBuild["Download libs in SDK build job"]

    DownloadInSdkBuild --> CopyJniLibs["Copy to src/androidMain/jniLibs/"]

    CopyJniLibs --> GradleBuild["Run ./gradlew build"]

    GradleBuild --> PublishMaven["Publish to GitHub Packages"]

    PublishMaven --> MavenCentral["Manual Maven Central Publish Workflow"]
```

This bridges from the Android ABI-specific native builds to the packaged Kotlin Multiplatform SDK and Maven publication.

---

# Additional Notes

- Version numbers are maintained centrally in the single source of truth file `sdk/runanywhere-commons/VERSIONS`.
- Version bumps and checksum regenerations are critical pre-flight steps before release tagging.
- Release workflows are tightly integrated with native platform builds, artifacts, and language-specific packaging systems.
- The `package-sdk.sh` scripts provide a stable packaging interface for CI automation across all platform SDKs.
- React Native SDK, unlike others, bundles native binaries inside npm packages rather than downloading them at build time, due to the nature of JavaScript packaging.
- The Kotlin SDK supports publishing via GitHub Packages (recommended), Maven Central (manual), and JitPack (on-demand).

# Sources

- [.github/workflows/swift-sdk-release.yml:18-539]()
- [.github/workflows/kotlin-sdk-release.yml:20-370]()
- [.github/workflows/react-native-sdk-release.yml:7-470]()
- [.github/workflows/release-all.yml:1-500]()
- [sdk/runanywhere-swift/scripts/build-ios.sh:1-104]()
- [sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml:1-87]()
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml:1-48]()
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml:1-48]()
- [jitpack.yml:1-32]()
- [sdk/runanywhere-react-native/packages/core/package.json:1-110]()
- Other packaging scripts:  
  - `sdk/runanywhere-swift/scripts/package-sdk.sh`  
  - `sdk/runanywhere-kotlin/scripts/package-sdk.sh`  
  - `sdk/runanywhere-react-native/scripts/package-sdk.sh`  
  - `sdk/runanywhere-web/scripts/package-sdk.sh`  
  - `sdk/runanywhere-flutter/scripts/package-sdk.sh`

---

