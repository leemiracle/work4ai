<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 10 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/gemma-embedding-model.cpp](core/gemma-embedding-model.cpp)
- [examples/android/Transcriber/gradle/libs.versions.toml](examples/android/Transcriber/gradle/libs.versions.toml)
- [examples/raspberry-pi/my-dalek/README.md](examples/raspberry-pi/my-dalek/README.md)
- [examples/raspberry-pi/my-dalek/my-dalek.py](examples/raspberry-pi/my-dalek/my-dalek.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [scripts/build-all-platforms.sh](scripts/build-all-platforms.sh)
- [scripts/publish-binary.bat](scripts/publish-binary.bat)
- [scripts/publish-binary.sh](scripts/publish-binary.sh)
- [scripts/update-version.sh](scripts/update-version.sh)

</details>



This page describes the overall build infrastructure: how the repository is versioned, how each platform artifact is compiled and packaged, and how the `build-all-platforms.sh` orchestration script ties them together. For details on what `CMakeLists.txt` compiles into `libmoonshine`, see [Building the C++ Core](#10.1). For the Python wheel build pipeline specifically, see [Python Package Build](#10.2). For the Swift XCFramework pipeline, see [Swift Package Distribution](#10.3). For binary tarball releases, see [Binary Releases](#10.4).

---

## Repository Layout

The build system spans several directories. Understanding their roles is necessary before tracing any individual build pipeline.

| Directory / File | Role |
|---|---|
| `core/CMakeLists.txt` | Defines `libmoonshine` and all test executables for all non-Android/non-Python targets |
| `build.gradle.kts` | Android library module; invokes `core/CMakeLists.txt` via AGP's `externalNativeBuild` |
| `python/pyproject.toml` | Python package metadata and `setuptools` build backend declaration |
| `python/setup.py` | Custom `bdist_wheel` / `BinaryDistribution` subclasses that mark the wheel as platform-specific |
| `scripts/build-all-platforms.sh` | Top-level orchestrator; calls all per-platform scripts and remote SSH builds |
| `scripts/update-version.sh` | Validates and applies a version bump across every versioned file |
| `scripts/publish-binary.sh` | Builds and uploads a C++ binary tarball on Unix/macOS |
| `scripts/publish-binary.bat` | Equivalent for Windows |

Sources: [scripts/build-all-platforms.sh:1-37](), [scripts/update-version.sh:1-74](), [core/CMakeLists.txt:1-10](), [build.gradle.kts:1-52](), [python/pyproject.toml:1-50](), [python/setup.py:1-91]()

---

## Version Management

The canonical version string is `0.0.49` (at the time of writing). It is embedded in multiple files, and `scripts/update-version.sh` is the single tool that manages version bumps.

**Usage:**
```
scripts/update-version.sh <OLD_VERSION> <NEW_VERSION>
```

The script operates in two passes:

1. **Audit pass** — it greps the entire repository for files containing `OLD_VERSION`. Any file found that is not in the `KNOWN_FILES` list causes the script to exit with an error, prompting the developer to register the new file.
2. **Replacement pass** — it runs `sed -i ''` on every `KNOWN_FILES` entry, substituting `OLD_VERSION` with `NEW_VERSION`.

**Registered files** (the `KNOWN_FILES` array):

| File | What it versions |
|---|---|
| `./README.md` | Badge / install instructions |
| `./core/CMakeLists.txt` | `MOONSHINE_VERSION` CMake variable |
| `./python/pyproject.toml` | `version` field |
| `./python/setup.py` | `version` argument to `setup()` |
| `./build.gradle.kts` | `coordinates(...)` in `mavenPublishing` block |
| `./scripts/publish-swift.sh` | `VERSION` variable |
| `./scripts/publish-binary.sh` | `VERSION` variable |
| `./scripts/publish-binary.bat` | `set VERSION=...` |
| Xcode `.pbxproj` files | `MARKETING_VERSION` in example projects |
| `./examples/android/Transcriber/gradle/libs.versions.toml` | `moonshineVoice` version catalog entry |

The script enforces a strict bidirectional contract: every file in `KNOWN_FILES` must contain `OLD_VERSION`, and no other file may contain it. This prevents silent version drift.

Sources: [scripts/update-version.sh:1-74](), [core/CMakeLists.txt:7](), [python/pyproject.toml:6](), [python/setup.py:49](), [build.gradle.kts:58](), [examples/android/Transcriber/gradle/libs.versions.toml:11]()

---

## Build Orchestration

**Diagram: `build-all-platforms.sh` execution flow**

```mermaid
flowchart TD
    START["build-all-platforms.sh"]
    ENV["source .env (optional)"]
    TESTS["run-core-tests.sh (local)"]
    SWIFT_BUILD["build-swift.sh"]
    SWIFT_PUB["publish-swift.sh"]
    ANDROID["publish-android.sh"]
    PIP["build-pip.sh upload"]
    PIP_DOCKER["build-pip-docker.sh"]
    BIN["publish-binary.sh upload (macOS local)"]
    LINUX_SSH["ssh LINUX_CLOUD_HOST"]
    RPI_SSH["ssh RPI_CLOUD_HOST"]
    WIN_SSH["ssh WINDOWS_CLOUD_HOST"]
    LINUX_STEPS["run-core-tests.sh + publish-binary.sh"]
    RPI_STEPS["run-core-tests.sh + build-pip.sh + publish-binary.sh"]
    WIN_STEPS["run-core-tests.bat + publish-binary.bat + build-pip.bat"]

    START --> ENV
    ENV --> TESTS
    TESTS --> SWIFT_BUILD
    SWIFT_BUILD --> SWIFT_PUB
    SWIFT_PUB --> ANDROID
    ANDROID --> PIP
    PIP --> PIP_DOCKER
    PIP_DOCKER --> BIN
    BIN --> LINUX_SSH
    BIN --> RPI_SSH
    BIN --> WIN_SSH
    LINUX_SSH --> LINUX_STEPS
    RPI_SSH --> RPI_STEPS
    WIN_SSH --> WIN_STEPS
```

The script sources an optional `.env` file at the repository root for credentials and hostnames (`LINUX_CLOUD_HOST`, `RPI_CLOUD_HOST`, `RPI_CLOUD_PORT`, `WINDOWS_CLOUD_HOST`, `WINDOWS_CLOUD_USER`). After running local steps, it SSHs into three remote hosts to run the platform-native parts of the build.

Sources: [scripts/build-all-platforms.sh:1-37]()

---

## Platform Build Pipelines

### C++ Core (CMake)

`core/CMakeLists.txt` declares `MOONSHINE_VERSION`, sets C++20, and assembles `libmoonshine` from sources listed in `MOONSHINE_SRC_FILES` [core/CMakeLists.txt:44-58](). The library type is determined by platform flags:

| Condition | Output type |
|---|---|
| `IOS` or `MOONSHINE_BUILD_SWIFT` or `WIN32` (and `NOT MOONSHINE_BUILD_SHARED`) | `STATIC` library / framework |
| All other platforms | `SHARED` library |

On Apple platforms, the build merges `ort-utils`, `bin-tokenizer`, `moonshine-utils`, and the ORT library into a single static framework binary using `libtool -static` [core/CMakeLists.txt:130-141]().

For Android, `build.gradle.kts` points `externalNativeBuild.cmake.path` at `core/CMakeLists.txt` and restricts the ABI filter to `arm64-v8a` [build.gradle.kts:47-51]().

**Diagram: CMake target graph**

```mermaid
graph TD
    moonshine["moonshine (STATIC or SHARED)"]
    ort_utils["ort-utils"]
    bin_tokenizer["bin-tokenizer"]
    moonshine_utils["moonshine-utils"]
    onnxruntime["libonnxruntime (pre-built)"]
    capi_test["moonshine-c-api-test"]
    cpp_test["moonshine-cpp-test"]
    benchmark["benchmark"]
    vad_test["voice-activity-detector-test"]
    resampler_test["resampler-test"]
    cosine_test["cosine-distance-test"]
    transcriber_test["transcriber-test"]
    intent_test["intent-recognizer-test"]
    gemma_test["gemma-embedding-model-test"]
    speaker_test["speaker-embedding-model-test"]
    clusterer_test["online-clusterer-test"]
    jni["moonshine-jni (ANDROID only)"]

    moonshine --> ort_utils
    moonshine --> bin_tokenizer
    moonshine --> onnxruntime
    capi_test --> moonshine
    cpp_test --> moonshine
    cpp_test --> moonshine_utils
    benchmark --> moonshine
    vad_test --> ort_utils
    vad_test --> onnxruntime
    resampler_test --> moonshine_utils
    cosine_test --> moonshine
    transcriber_test --> moonshine
    intent_test --> moonshine
    intent_test --> bin_tokenizer
    intent_test --> onnxruntime
    gemma_test --> bin_tokenizer
    gemma_test --> ort_utils
    gemma_test --> onnxruntime
    speaker_test --> moonshine
    speaker_test --> onnxruntime
    clusterer_test --> moonshine
    jni --> moonshine
```

Sources: [core/CMakeLists.txt:27-475](), [build.gradle.kts:44-51]()

### Python Wheel

`python/pyproject.toml` declares `setuptools` as the build backend [python/pyproject.toml:1-3](). `python/setup.py` customises two classes:

- `BinaryDistribution` — overrides `has_ext_modules()` to return `True`, forcing a platform-specific wheel tag.
- `PlatformWheel` — overrides `get_tag()` to return `"py3", "none", <platform>`, allowing the same wheel to work with any CPython 3.x interpreter on that platform.

Package data includes `*.dylib`, `*.so`, `*.dll`, and `assets/**/*` [python/pyproject.toml:48-49](), meaning the compiled `libmoonshine` shared library is bundled inside the wheel. The `build-pip.sh` script (not shown here but called from `build-all-platforms.sh`) handles copying the built library into `python/src/moonshine_voice/` before packaging. A Docker-based pipeline (`build-pip-docker.sh`) handles cross-architecture Linux builds for `manylinux` compliance.

Sources: [python/pyproject.toml:1-50](), [python/setup.py:1-91]()

### Android (Gradle + AGP)

`build.gradle.kts` defines the `ai.moonshine:moonshine-voice` Android library. The `mavenPublishing` block configures publishing to Maven Central via Sonatype's Central Portal, coordinates `ai.moonshine:moonshine-voice:0.0.49` [build.gradle.kts:54-83](). Signing is enabled for all publications. The Android Gradle Plugin invokes CMake at build time, so there is no separate binary bundling step needed — AGP handles `.so` packaging.

Sources: [build.gradle.kts:1-84]()

### Swift (XCFramework)

`build-swift.sh` (called locally) compiles `libmoonshine` as a static framework for macOS/iOS targets. `publish-swift.sh` wraps it into an XCFramework, computes a SHA256 checksum, patches `Package.swift.remote`, and uploads to a GitHub Release. See [Swift Package Distribution](#10.3) for full details.

### Binary Releases (Unix and Windows)

`scripts/publish-binary.sh` and `scripts/publish-binary.bat` handle platform-native binary packaging. See [Binary Releases](#10.4) for a detailed breakdown. At a high level, the scripts:

1. Detect platform (`macos`, `linux-x86_64`, `linux-arm64`, `rpi-arm64`, `windows-x86_64`).
2. Run CMake configure and build in `core/build/`.
3. Assemble a staging directory containing `include/` (headers) and `lib/` (compiled library).
4. Pack as `moonshine-voice-<platform>.tar.gz`.
5. Upload to the GitHub Release for `v<VERSION>` using the `gh` CLI.
6. Package each subdirectory under `examples/` as a separate tarball and upload it alongside the binary.

**Diagram: `publish-binary.sh` artifact assembly**

```mermaid
flowchart LR
    cmake["cmake configure + build\n(core/build/)"]
    headers["moonshine-c-api.h\nmoonshine-cpp.h"]
    lib_macos["lib/libmoonshine.a\n(from moonshine.framework)"]
    lib_linux["lib/libmoonshine.so"]
    lib_windows["lib/moonshine.lib\nlib/onnxruntime.lib\nlib/onnxruntime.dll\n..."]
    staging["moonshine-voice-PLATFORM/\n  include/\n  lib/"]
    tarball["moonshine-voice-PLATFORM.tar.gz"]
    gh_release["gh release upload v0.0.49"]

    cmake --> lib_macos
    cmake --> lib_linux
    cmake --> lib_windows
    headers --> staging
    lib_macos --> staging
    lib_linux --> staging
    lib_windows --> staging
    staging --> tarball
    tarball --> gh_release
```

Sources: [scripts/publish-binary.sh:1-84](), [scripts/publish-binary.bat:1-69]()

---

## Remote Build Hosts

`build-all-platforms.sh` connects to three remote hosts to produce artifacts that cannot be cross-compiled locally:

| Variable | Platform | Build actions |
|---|---|---|
| `LINUX_CLOUD_HOST` | Linux x86_64 | `run-core-tests.sh`, `publish-binary.sh` |
| `RPI_CLOUD_HOST` / `RPI_CLOUD_PORT` | Raspberry Pi (Linux ARM64) | `run-core-tests.sh`, `build-pip.sh`, `publish-binary.sh` |
| `WINDOWS_CLOUD_HOST` / `WINDOWS_CLOUD_USER` | Windows x86_64 | `run-core-tests.bat`, `publish-binary.bat`, `build-pip.bat` |

Credentials and hostnames are read from a `.env` file at the repository root before any SSH commands are executed [scripts/build-all-platforms.sh:6-10]().

Sources: [scripts/build-all-platforms.sh:21-37]()

---

