<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · extra page Unified Release Workflow · fetched 2026-11-19 -->

# Unified Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-build.yml](.github/workflows/pr-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/secret-scan.yml](.github/workflows/secret-scan.yml)
- [.gitleaks.toml](.gitleaks.toml)
- [engines/llamacpp/CMakeLists.txt](engines/llamacpp/CMakeLists.txt)
- [engines/llamacpp/patch_ggml_armv7.cmake](engines/llamacpp/patch_ggml_armv7.cmake)
- [engines/llamacpp/patches/001-metal-residency-set-guard.patch](engines/llamacpp/patches/001-metal-residency-set-guard.patch)
- [examples/android/RunAnywhereAI/app/gradle.lockfile](examples/android/RunAnywhereAI/app/gradle.lockfile)
- [examples/android/RunAnywhereAI/scripts/verify.sh](examples/android/RunAnywhereAI/scripts/verify.sh)
- [examples/flutter/RunAnywhereAI/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java](examples/flutter/RunAnywhereAI/android/app/src/main/java/io/flutter/plugins/GeneratedPluginRegistrant.java)
- [examples/flutter/RunAnywhereAI/ios/Runner/GeneratedPluginRegistrant.m](examples/flutter/RunAnywhereAI/ios/Runner/GeneratedPluginRegistrant.m)
- [examples/flutter/RunAnywhereAI/pubspec.yaml](examples/flutter/RunAnywhereAI/pubspec.yaml)
- [examples/web/RunAnywhereAI/AGENTS.md](examples/web/RunAnywhereAI/AGENTS.md)
- [sdk/runanywhere-cli/packaging/homebrew/rcli.rb.in](sdk/runanywhere-cli/packaging/homebrew/rcli.rb.in)
- [sdk/runanywhere-cli/scripts/package-rcli.sh](sdk/runanywhere-cli/scripts/package-rcli.sh)
- [sdk/runanywhere-commons/scripts/build-android.sh](sdk/runanywhere-commons/scripts/build-android.sh)
- [sdk/runanywhere-commons/scripts/build-ios.sh](sdk/runanywhere-commons/scripts/build-ios.sh)
- [sdk/runanywhere-commons/scripts/build-linux.sh](sdk/runanywhere-commons/scripts/build-linux.sh)
- [sdk/runanywhere-commons/src/core/internal/platform_compat.h](sdk/runanywhere-commons/src/core/internal/platform_compat.h)
- [sdk/runanywhere-flutter/pubspec.yaml](sdk/runanywhere-flutter/pubspec.yaml)
- [sdk/runanywhere-flutter/scripts/package-sdk.sh](sdk/runanywhere-flutter/scripts/package-sdk.sh)
- [sdk/runanywhere-kotlin/scripts/package-sdk.sh](sdk/runanywhere-kotlin/scripts/package-sdk.sh)
- [sdk/runanywhere-react-native/packages/onnx/RunAnywhereONNX.podspec](sdk/runanywhere-react-native/packages/onnx/RunAnywhereONNX.podspec)
- [sdk/runanywhere-react-native/scripts/package-sdk.sh](sdk/runanywhere-react-native/scripts/package-sdk.sh)
- [sdk/runanywhere-swift/scripts/build-core-xcframework.sh](sdk/runanywhere-swift/scripts/build-core-xcframework.sh)
- [sdk/runanywhere-swift/scripts/package-sdk.sh](sdk/runanywhere-swift/scripts/package-sdk.sh)
- [sdk/runanywhere-swift/scripts/release-swift-binaries.sh](sdk/runanywhere-swift/scripts/release-swift-binaries.sh)
- [sdk/runanywhere-swift/scripts/sync-checksums.sh](sdk/runanywhere-swift/scripts/sync-checksums.sh)
- [sdk/runanywhere-web/AGENTS.md](sdk/runanywhere-web/AGENTS.md)
- [sdk/runanywhere-web/scripts/package-sdk.sh](sdk/runanywhere-web/scripts/package-sdk.sh)

</details>



The unified release workflow is the centralized orchestration mechanism that coordinates releasing all components of the RunAnywhere SDK ecosystem simultaneously under a single GitHub Release tag. This workflow ensures that all core libraries, backend engines, and platform SDKs are versioned and published together, maintaining consistency, version coherence, and a unified delivery pipeline.

It consolidates multiple individual workflows into a single, integrated release train that produces platform-specific archives, computes and updates checksums, and updates package manifests such as `Package.swift` for the Swift SDK. It is designed for triggered version tags as well as manual invocation with fine-grained control over which components to build and release.

---

## Overview

Implemented in the `.github/workflows/release-all.yml` file, the unified release workflow runs across all platforms and SDK components, including RACommons C++ core infrastructure, backend modules (LlamaCPP, ONNX), and the Swift and Kotlin SDKs. It bundles all builds into one release named after the version tag (e.g., `v1.0.0`).

### Key Features

- **Unified version tag triggering:** Single version tag triggers the entire release across all sub-workflows.
- **Component selection:** Control which components to build and release via workflow inputs.
- **Artifact aggregation:** Downloads artifacts from individual sub-workflows and consolidates them.
- **Checksum generation:** Creates SHA256 checksums for all binary assets and updates source manifests.
- **Package manifest updates:** Automatically inserts correct checksums into platform-specific package manifests (e.g., Swift `Package.swift`).
- **Split Android ABI packaging:** Packages Android native libraries per ABI to optimize download size.
- **Does not publish Flutter/React Native packages:** These are released separately due to their external registry publication flows.

**Excluded components:**
- Flutter SDK
- React Native SDK

Sources: [.github/workflows/release-all.yml:1-25]()

---

## Workflow Triggers and Version Resolution

### Trigger Sources

The workflow can be triggered by:

1. **Git Tag Push**: When a version tag matching the pattern `v*` is pushed.
2. **Manual Workflow Dispatch**: Triggered from the GitHub UI with inputs.

```mermaid
graph TB
    subgraph "Trigger Sources"
        TagPush["Git Tag Push<br/>(v1.0.0)"]
        ManualDispatch["Workflow Dispatch<br/>(GitHub UI)"]
    end
    
    subgraph "Version Determination"
        ExtractTag["Extract Version from Tag<br/>GITHUB_REF#refs/tags/v"]
        InputVersion["Use Input Version<br/>github.event.inputs.version"]
        FallbackVersion["Fallback<br/>0.0.0-{git-sha}"]
    end
    
    subgraph "Release Flags"
        SetFlags["Set Release Flags<br/>release_commons, release_backends<br/>release_swift, release_kotlin"]
        DefaultAll["Tag Push:<br/>All = true"]
        CustomFlags["Manual:<br/>User-Selected"]
    end
    
    TagPush --> ExtractTag
    ManualDispatch --> InputVersion
    ExtractTag --> SetFlags
    InputVersion --> SetFlags
    
    TagPush --> DefaultAll
    ManualDispatch --> CustomFlags
    DefaultAll --> SetFlags
    CustomFlags --> SetFlags
    
    SetFlags --> ReleaseExecution["Execute Release Jobs"]
    
    style TagPush fill:#f9f9f9
    style ManualDispatch fill:#f9f9f9
    style SetFlags fill:#f9f9f9
```

### Version Resolution Logic

The workflow resolves the version string in this order of precedence:

- If invoked as a workflow call (`inputs.version`) - highest priority
- If manual dispatch input `github.event.inputs.version` is provided
- If triggered by a tag push, extract version from tag (`refs/tags/vX.Y.Z`)
- Otherwise, fallback to `0.0.0-{short-git-sha}` for dev builds

This ensures consistent handling of the version string under multiple invocation contexts.

Example snippet handling this logic:

```bash
if [ "${{ github.event_name }}" = "workflow_dispatch" ]; then
  VERSION="${{ github.event.inputs.version }}"
else
  VERSION="${GITHUB_REF#refs/tags/v}"
fi
```

Sources: [.github/workflows/release-all.yml:27-79](), [.github/workflows/release-all.yml:87-116]()

---

## Job Orchestration and Dependencies

The workflow defines logical phases and dependencies between jobs to build and release components in a staged manner:

```mermaid
graph TB
    Setup["setup<br/>Determine Version + Flags"]
    
    subgraph "Phase 1: Foundation"
        Commons["release-commons<br/>RACommons C++ Core<br/>iOS + Android"]
    end
    
    subgraph "Phase 2: Backends (Parallel)"
        Backends["release-backends<br/>LlamaCPP + ONNX<br/>iOS + Android"]
    end
    
    subgraph "Phase 3: Platform SDKs (Parallel)"
        Swift["release-swift<br/>Swift Package<br/>Update Binaries"]
        Kotlin["release-kotlin<br/>Kotlin SDK + AAR<br/>Download Natives"]
    end
    
    subgraph "Phase 4: Consolidation"
        Unified["create-unified-release<br/>Collect Artifacts<br/>Generate Checksums<br/>Update Package.swift"]
    end
    
    Setup -->|"version + flags"| Commons
    Commons -->|"artifacts:<br/>racommons-ios-{version}<br/>racommons-android-{abi}-{version}"| Backends
    
    Backends -->|"artifacts:<br/>backend-llamacpp-ios-{version}<br/>backend-onnx-ios-{version}<br/>backends-android-{abi}-{version}"| Swift
    Backends --> Kotlin
    
    Swift -->|"artifacts:<br/>swift-sdk-build-{version}"| Unified
    Kotlin -->|"artifacts:<br/>kotlin-sdk-aar-{version}"| Unified
    Commons --> Unified
    Backends --> Unified
    
    style Setup fill:#f9f9f9
    style Unified fill:#f9f9f9
```

### Execution Flow

1. **Setup Job:**  
   Determines version and sets flags for release components. Outputs flags such as `release_commons`, `release_backends`, `release_swift`, `release_kotlin`, and `dry_run`.

2. **Build Core Infrastructure (`release-commons`):**  
   Builds RACommons for all platforms with the flag `skip_publish: true` indicating artifact build but no individual release.

3. **Build Backends (`release-backends`):**  
   Builds LlamaCPP and ONNX backends in parallel. Uses `always()` condition to allow running even if commons was skipped.

4. **Build Platform SDKs (Swift + Kotlin):**  
   Parallel jobs:
   - Swift SDK: Updates XCFramework binary packages.
   - Kotlin SDK: Downloads native libraries and packages the Kotlin AAR.

5. **Create Unified Release:**  
   Collects all build artifacts, generates release ZIP archives, computes SHA256 checksums, updates `Package.swift` manifest with new checksums, and creates the GitHub Release tagged with the version.

### Conditional Job Execution

Each job uses the workflow input flags to conditionally run or skip phases:

```yaml
if: |
  always() &&
  needs.setup.outputs.release_backends == 'true' &&
  (needs.release-commons.result == 'success' || needs.release-commons.result == 'skipped')
```

This permits selective component rebuilding and supports dry runs.

Sources: [.github/workflows/release-all.yml:84-247]()

---

## Artifact Collection and Packaging

The unified release job downloads artifacts from all sub-workflow runs and assembles them into platform-specific archives.

```mermaid
graph LR
    subgraph "Workflow: release-commons"
        CommonsIOS["racommons-ios-{version}<br/>RACommons.xcframework"]
        CommonsAndroid["racommons-android-{abi}-{version}<br/>.so files per ABI"]
    end
    
    subgraph "Workflow: release-backends"
        LlamaIOS["backend-llamacpp-ios-{version}<br/>RABackendLLAMACPP.xcframework"]
        ONNXIOS["backend-onnx-ios-{version}<br/>RABackendONNX.xcframework + dependencies"]
        BackendsAndroid["backends-android-{abi}-{version}<br/>llamacpp/ + onnx/"]
    end
    
    subgraph "Workflow: release-swift"
        SwiftBuild["swift-sdk-build-{version}<br/>Build artifacts"]
    end
    
    subgraph "Workflow: release-kotlin"
        KotlinAAR["kotlin-sdk-aar-{version}<br/>runanywhere-kotlin.aar"]
    end
    
    subgraph "Job: create-unified-release"
        DownloadAll["actions/download-artifact@v4<br/>Download all artifacts"]
        PrepareAssets["Prepare Release Assets<br/>ZIP + Checksums"]
        CreateRelease["Create GitHub Release<br/>v{version}"]
    end
    
    CommonsIOS --> DownloadAll
    CommonsAndroid --> DownloadAll
    LlamaIOS --> DownloadAll
    ONNXIOS --> DownloadAll
    BackendsAndroid --> DownloadAll
    SwiftBuild --> DownloadAll
    KotlinAAR --> DownloadAll
    
    DownloadAll --> PrepareAssets
    PrepareAssets --> CreateRelease
    
    style DownloadAll fill:#f9f9f9
    style PrepareAssets fill:#f9f9f9
```

Artifacts are downloaded into the workspace under `all-artifacts/`:

```
all-artifacts/
├── racommons-ios-1.0.0/
│   └── RACommons.xcframework/
├── racommons-android-arm64-v8a-1.0.0/
│   └── *.so
├── backend-llamacpp-ios-1.0.0/
│   └── RABackendLLAMACPP.xcframework/
├── backend-onnx-ios-1.0.0/
│   ├── RABackendONNX.xcframework/
│   ├── onnxruntime.xcframework/
│   └── sherpa-onnx.xcframework/
├── backends-android-arm64-v8a-1.0.0/
│   ├── llamacpp/arm64-v8a/*.so
│   └── onnx/arm64-v8a/*.so
├── swift-sdk-build-1.0.0/
└── kotlin-sdk-aar-1.0.0/
    └── runanywhere-kotlin-release.aar
```

Sources: [.github/workflows/release-all.yml:266-270]()

---

## Release Asset Packaging

### iOS XCFramework Packaging

The Apple Swift Package Manager (SPM) requires XCFrameworks to reside at the root of the ZIP file with a direct URL and an exact checksum specified in `Package.swift`. The workflow prepares iOS ZIP archives by extracting only the `.xcframework` folders and packaging them at the archive root.

Example packaging logic:

```bash
XCFW_PATH=$(find "$COMMONS_DIR" -name "RACommons.xcframework" -type d | head -1)

if [ -n "$XCFW_PATH" ] && [ -d "$XCFW_PATH" ]; then
  mkdir -p commons-package
  cp -R "$XCFW_PATH" commons-package/
  cd commons-package
  zip -r "../release-assets/RACommons-ios-v${VERSION}.zip" RACommons.xcframework
  cd ..
else
  # Fallback: zip entire directory (less ideal)
  zip -r "release-assets/RACommons-ios-v${VERSION}.zip" "$COMMONS_DIR"
fi
```

Resulting ZIP structure:

```
RACommons-ios-v1.0.0.zip
└── RACommons.xcframework/
    ├── Info.plist
    ├── ios-arm64/
    └── ios-arm64_x86_64-simulator/
```

Sources: [.github/workflows/release-all.yml:283-329](), [.github/workflows/release-all.yml:343-368]()

---

### Android ABI Split Packaging

Android libraries are packaged separately for each ABI (`arm64-v8a`, `armeabi-v7a`, `x86_64`) to optimize app size and downloading.

Example packaging loop for RACommons Android native libraries:

```bash
for abi in arm64-v8a armeabi-v7a x86_64; do
  if [ -d "all-artifacts/racommons-android-${abi}-${VERSION}" ]; then
    cd "all-artifacts/racommons-android-${abi}-${VERSION}"
    zip -r "../../release-assets/RACommons-android-${abi}-v${VERSION}.zip" .
    cd ../..
  fi
done
```

For backend libraries (LlamaCPP, ONNX), similar ABI split packaging is performed with JNI library folder structure:

```
RABackendLLAMACPP-android-arm64-v8a-v1.0.0.zip
└── jniLibs/
    └── arm64-v8a/
        ├── librac_backend_llamacpp_jni.so
        └── librunanywhere_llamacpp.so
```

This enables Android Gradle builds to selectively include only required ABIs by specifying ABI filters.

Sources: [.github/workflows/release-all.yml:398-424]()

---

## Checksum Generation and Package.swift Updates

### SHA256 Checksum Computation

After packaging, SHA256 checksums are created for every ZIP and AAR asset. These checksums are required for integrity verification during SDK consumption, especially by Swift Package Manager.

Example snippet:

```bash
cd release-assets

# Generate checksums for iOS XCFramework ZIPs
COMMONS_CHECKSUM=$(shasum -a 256 "RACommons-ios-v${VERSION}.zip" | cut -d ' ' -f 1)
LLAMA_CHECKSUM=$(shasum -a 256 "RABackendLLAMACPP-ios-v${VERSION}.zip" | cut -d ' ' -f 1)
ONNX_CHECKSUM=$(shasum -a 256 "RABackendONNX-ios-v${VERSION}.zip" | cut -d ' ' -f 1)

# Also for Kotlin AAR
KOTLIN_AAR_SUM=$(shasum -a 256 "RunAnywhere-Kotlin-SDK-v${VERSION}.aar" | cut -d ' ' -f 1)

# Write combined checksums file for GitHub Release
for f in *.zip *.aar; do
  if [ -f "$f" ]; then
    shasum -a 256 "$f" >> checksums.sha256
  fi
done
```

The `checksums.sha256` file is attached to the GitHub Release for verification by end users.

Sources: [.github/workflows/release-all.yml:480-488](), [.github/workflows/release-all.yml:509-530]()

---

### Package.swift Manifest Update

`Package.swift`, the manifest for the Swift SDK, references iOS SDK binary targets via URLs and SHA256 checksums. These checksums must be updated to match the new release assets.

The workflow automates this by replacing placeholder strings in `Package.swift`:

Original snippet:

```swift
.binaryTarget(
    name: "RACommons",
    url: "https://github.com/RunanywhereAI/runanywhere-sdks/releases/download/v\(sdkVersion)/RACommons-ios-v\(sdkVersion).zip",
    checksum: "CHECKSUM_RACOMMONS"
)
```

After update:

```bash
sed -i 's/let sdkVersion = "[^"]*"/let sdkVersion = "'"$VERSION"'"/' Package.swift
sed -i 's/checksum: "CHECKSUM_RACOMMONS"/checksum: "'"$COMMONS_CHECKSUM"'"/' Package.swift
sed -i 's/checksum: "CHECKSUM_LLAMACPP"/checksum: "'"$LLAMA_CHECKSUM"'"/' Package.swift
sed -i 's/checksum: "CHECKSUM_ONNX"/checksum: "'"$ONNX_CHECKSUM"'"/' Package.swift

git add Package.swift
git commit -m "chore: update Package.swift checksums for v${VERSION}"
git push origin main
```

This process is critical for binary SwiftPM consumers to validate downloads and ensures that package resolution works with the new release binaries.

Sources: [.github/workflows/release-all.yml:503-540]()

---

## GitHub Release Creation

The release job uses `softprops/action-gh-release@v2` to create a GitHub Release tagged with the version and upload all assets.

Release metadata includes:

- Tag name (e.g., `v1.0.0`)
- Release name and description
- Uploaded ZIP and AAR assets
- Checksums file

The release body typically contains:

- Installation instructions per supported platform
- Summary of included assets with download links
- Details on ABI coverage for Android
- Notes about excluded or separately published components
- Documentation links and additional release notes

Example release files layout in the release:

```
v1.0.0 Release Assets
├── RACommons-ios-v1.0.0.zip
├── RABackendLLAMACPP-ios-v1.0.0.zip
├── RABackendONNX-ios-v1.0.0.zip
├── RACommons-android-arm64-v8a-v1.0.0.zip
├── RABackendLLAMACPP-android-arm64-v8a-v1.0.0.zip
├── RABackendONNX-android-arm64-v8a-v1.0.0.zip
├── RunAnywhere-Swift-SDK-v1.0.0.zip
├── RunAnywhere-Kotlin-SDK-v1.0.0.aar
└── checksums.sha256
```

Sources: [.github/workflows/release-all.yml:542-655]()

---

## Workflow Inputs and Flags

### Inputs for Manual Dispatch

The workflow supports manual control over which components to build and release via inputs:

| Input            | Type    | Default | Description                                 |
|------------------|---------|---------|---------------------------------------------|
| `version`        | string  | required| Version string to release, e.g., "1.0.0"  |
| `release_commons`| boolean | true    | Build and release RACommons                 |
| `release_backends`| boolean| true    | Build and release backend libraries (LlamaCPP, ONNX) |
| `release_swift`  | boolean | true    | Build and release Swift SDK                 |
| `release_kotlin` | boolean | true    | Build and release Kotlin SDK                |
| `dry_run`        | boolean | false   | Run builds without creating GitHub release |

### Flag Processing

```mermaid
graph TB
    subgraph "Workflow Dispatch Inputs"
        VersionInput["version<br/>e.g., '1.0.0'"]
        CommonsFlag["release_commons<br/>boolean, default: true"]
        BackendsFlag["release_backends<br/>boolean, default: true"]
        SwiftFlag["release_swift<br/>boolean, default: true"]
        KotlinFlag["release_kotlin<br/>boolean, default: true"]
        DryRunFlag["dry_run<br/>boolean, default: false"]
    end
    
    subgraph "Flag Processing"
        SetupJob["setup job<br/>Set Release Flags"]
    end
    
    subgraph "Conditional Execution"
        CommonsJob["release-commons<br/>if: release_commons == true"]
        BackendsJob["release-backends<br/>if: release_backends == true"]
        SwiftJob["release-swift<br/>if: release_swift == true"]
        KotlinJob["release-kotlin<br/>if: release_kotlin == true"]
        UnifiedJob["create-unified-release<br/>if: dry_run != true"]
    end
    
    VersionInput --> SetupJob
    CommonsFlag --> SetupJob
    BackendsFlag --> SetupJob
    SwiftFlag --> SetupJob
    KotlinFlag --> SetupJob
    DryRunFlag --> SetupJob
    
    SetupJob --> CommonsJob
    SetupJob --> BackendsJob
    SetupJob --> SwiftJob
    SetupJob --> KotlinJob
    SetupJob --> UnifiedJob
    
    style SetupJob fill:#f9f9f9
    style DryRunFlag fill:#f9f9f9
```

### Example Invocation

```bash
# Full release (all components)
gh workflow run release-all.yml -f version=1.0.0

# Dry run without publishing releases
gh workflow run release-all.yml -f version=1.0.0 -f dry_run=true

# Swift SDK only
gh workflow run release-all.yml -f version=1.0.0 -f release_commons=false -f release_backends=false -f release_swift=true -f release_kotlin=false
```

Sources: [.github/workflows/release-all.yml:31-79](), [.github/workflows/release-all.yml:119-142]()

---

## Integration with Individual SDK Releases

To integrate tightly with existing per-SDK release workflows, the unified workflow calls these workflows using the `workflow_call` feature, passing `skip_publish: true` to suppress creation of individual GitHub Releases inside those component workflows. This defers all release creation to the unified workflow's final job.

Example from `release-all.yml` invoking `release-swift.yml`:

```yaml
release-swift:
  name: Release Swift SDK
  needs: [setup, release-backends]
  uses: ./.github/workflows/swift-sdk-release.yml
  with:
    version: ${{ needs.setup.outputs.version }}
    update_binaries: true
    dry_run: ${{ needs.setup.outputs.dry_run == 'true' }}
    skip_publish: true
  secrets: inherit
```

In the individual workflows (`swift-sdk-release.yml`, `kotlin-sdk-release.yml`), conditional publish steps check for `skip_publish` to decide whether to create a release.

This pattern ensures:

- When tagged with `swift-v1.0.0`, only Swift release runs.
- When tagged with unified `v1.0.0`, all component workflows run but skip publishing; the unified workflow creates one consolidated release.

Sources: [.github/workflows/swift-sdk-release.yml:22-42](), [.github/workflows/release-all.yml:179-192]()

---

## Platform-Specific Considerations

### Swift Package Manager Binary Targets

- **ZIP placement:** XCFramework folders must be at archive root.
- **URL matching:** Release asset URLs must match those in `Package.swift`.
- **Checksum verification:** SHA256 checksum ensures integrity during package resolution.

The unified workflow enforces these by extracting frameworks from artifacts and zipping freshly to guarantee layout.

### Kotlin/Android Gradle Integration

- **ABI-split artifacts:** Native `.so` libraries grouped by Android ABI in `jniLibs/` directories.
- **Gradle downloads:** Kotlin SDK Gradle scripts download the relevant ABI ZIPs at build time.
- **ABI filtering:** Apps can declare ABI filters to minimize APK size and dependencies.

Example JNI layout inside ZIP:

```
jniLibs/arm64-v8a/
├── librac_commons.so
├── librunanywhere_llamacpp.so
```

Sources: [sdk/runanywhere-kotlin/build.gradle.kts:332-425](), [.github/workflows/release-all.yml:398-424]()

---

## Error Handling and Debugging

The workflow includes detailed debug logging and validation steps to ensure artifact integrity and availability:

- Lists missing artifacts and their directory contents.
- Validates expected XCFrameworks presence.
- Warns and exits if essential release assets are missing.
- Logs artifact counts to detect failures.

Snippet for debugging artifacts:

```bash
echo "=== Looking for artifacts with VERSION=$VERSION ==="
ls -la "all-artifacts/racommons-ios-$VERSION" 2>&1 || echo "NOT FOUND"
find all-artifacts -type d | head -100
ZIP_COUNT=$(ls -1 *.zip 2>/dev/null | wc -l || echo "0")
if [ "$ZIP_COUNT" -eq "0" ]; then
  echo "⚠️  WARNING: No release assets were created!"
fi
```

Sources: [.github/workflows/release-all.yml:272-289](), [.github/workflows/release-all.yml:466-478]()

---

## Version Tag Conventions

| Tag Pattern   | Triggered Workflow               | Release Name                      | Example           |
|---------------|--------------------------------|---------------------------------|-------------------|
| `v*`          | Unified release-all workflow    | RunAnywhere SDK                  | `v1.0.0`          |
| `commons-v*`  | RACommons only                  | RACommons                       | `commons-v1.0.0`   |
| `backends-v*` | Backend libs only               | Backend Libraries               | `backends-v1.0.0` |
| `swift-v*`    | Swift SDK only                 | RunAnywhere Swift SDK           | `swift-v1.0.0`    |
| `kotlin-v*`   | Kotlin SDK only                | RunAnywhere Kotlin SDK          | `kotlin-v1.0.0`   |

The unified workflow matches tags starting with `v`, allowing pre-release or build metadata suffixes:

- `v1.0.0-alpha`
- `v1.0.0-beta.1`
- `v1.0.0-rc.2`

GitHub manages marking pre-releases automatically during creation.

Sources: [.github/workflows/release-all.yml:28-30]()

---

## Summary

The unified release workflow in `release-all.yml` is the backbone of the RunAnywhere SDK release engineering process, enabling:

- **Single versioned release:** One tagged release contains all build outputs.
- **Cross-platform consistency:** Same version, artifacts, and package manifests aligned.
- **Automated packaging:** Platform-appropriate packaging standards enforced.
- **Checksum and manifest updates:** Ensures consumers get verifiable packages.
- **Selective component builds:** Enables partial or dry-run workflows.
- **Error resilience:** Diagnostic outputs to troubleshoot release issues.
- **Integration with individual workflows:** Leverages existing SDK release processes.

This workflow simplifies multi-component versioning and deployment while maintaining precise control over each platform's release requirements.

---

# References for Implementation

- `.github/workflows/release-all.yml:1-655`  
- `.github/workflows/swift-sdk-release.yml:22-42`  
- `.github/workflows/release.yml:1-153` (Release job example)  
- `sdk/runanywhere-kotlin/build.gradle.kts:332-425` (Android artifact download and ABI filtering)  
- `sdk/runanywhere-swift/scripts/build-core-xcframework.sh:1-160` (iOS XCFramework packaging)  
- `sdk/runanywhere-react-native/scripts/package-sdk.sh:1-254` (React Native packaging, insight into native asset staging)  
- `sdk/runanywhere-commons/scripts/build-ios.sh:1-104` (iOS release packaging commands)  

Sources:  
[.github/workflows/release-all.yml:1-655]()  
[.github/workflows/swift-sdk-release.yml:22-42]()  
[sdk/runanywhere-kotlin/build.gradle.kts:332-425]()  
[sdk/runanywhere-swift/scripts/build-core-xcframework.sh:1-160]()  
[sdk/runanywhere-react-native/scripts/package-sdk.sh:1-254]()  
[sdk/runanywhere-commons/scripts/build-ios.sh:1-104]()

---

