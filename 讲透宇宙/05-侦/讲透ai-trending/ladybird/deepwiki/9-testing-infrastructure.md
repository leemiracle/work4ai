<!-- source: DeepWiki mcp.deepwiki.com · repo LadybirdBrowser/ladybird · page 9 Testing Infrastructure · fetched 2026-12-07 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Documentation/AdvancedBuildInstructions.md](Documentation/AdvancedBuildInstructions.md)
- [Documentation/MediaPipelineDesign.md](Documentation/MediaPipelineDesign.md)
- [Libraries/LibGC/CrossHeapMember.h](Libraries/LibGC/CrossHeapMember.h)
- [Libraries/LibGC/Ptr.h](Libraries/LibGC/Ptr.h)
- [Libraries/LibGC/Root.h](Libraries/LibGC/Root.h)
- [Libraries/LibGC/WeakHashMap.h](Libraries/LibGC/WeakHashMap.h)
- [Libraries/LibJS/Rust/CMakeLists.txt](Libraries/LibJS/Rust/CMakeLists.txt)
- [Libraries/LibMedia/PipelineStatus.h](Libraries/LibMedia/PipelineStatus.h)
- [Libraries/LibMedia/PlaybackManager.cpp](Libraries/LibMedia/PlaybackManager.cpp)
- [Libraries/LibMedia/PlaybackManager.h](Libraries/LibMedia/PlaybackManager.h)
- [Libraries/LibMedia/PlaybackStates/PlayingStateHandler.cpp](Libraries/LibMedia/PlaybackStates/PlayingStateHandler.cpp)
- [Libraries/LibMedia/Processors/AudioMixer.cpp](Libraries/LibMedia/Processors/AudioMixer.cpp)
- [Libraries/LibMedia/Processors/AudioMixer.h](Libraries/LibMedia/Processors/AudioMixer.h)
- [Libraries/LibMedia/Processors/AudioTimeStretchProcessor.cpp](Libraries/LibMedia/Processors/AudioTimeStretchProcessor.cpp)
- [Libraries/LibMedia/Processors/AudioTimeStretchProcessor.h](Libraries/LibMedia/Processors/AudioTimeStretchProcessor.h)
- [Libraries/LibMedia/Producers/AudioProducer.h](Libraries/LibMedia/Producers/AudioProducer.h)
- [Libraries/LibMedia/Producers/DecodedAudioProducer.cpp](Libraries/LibMedia/Producers/DecodedAudioProducer.cpp)
- [Libraries/LibMedia/Producers/DecodedAudioProducer.h](Libraries/LibMedia/Producers/DecodedAudioProducer.h)
- [Libraries/LibMedia/Producers/DecodedVideoProducer.cpp](Libraries/LibMedia/Producers/DecodedVideoProducer.cpp)
- [Libraries/LibMedia/Producers/DecodedVideoProducer.h](Libraries/LibMedia/Producers/DecodedVideoProducer.h)
- [Libraries/LibMedia/Producers/RemoteVideoProducer.cpp](Libraries/LibMedia/Producers/RemoteVideoProducer.cpp)
- [Libraries/LibMedia/Producers/RemoteVideoProducer.h](Libraries/LibMedia/Producers/RemoteVideoProducer.h)
- [Libraries/LibMedia/Producers/VideoProducer.h](Libraries/LibMedia/Producers/VideoProducer.h)
- [Libraries/LibMedia/Sinks/AudioPlaybackSink.cpp](Libraries/LibMedia/Sinks/AudioPlaybackSink.cpp)
- [Libraries/LibMedia/Sinks/AudioPlaybackSink.h](Libraries/LibMedia/Sinks/AudioPlaybackSink.h)
- [Libraries/LibMedia/Sinks/DisplayingVideoSink.cpp](Libraries/LibMedia/Sinks/DisplayingVideoSink.cpp)
- [Libraries/LibMedia/Sinks/DisplayingVideoSink.h](Libraries/LibMedia/Sinks/DisplayingVideoSink.h)
- [Libraries/LibMedia/Sinks/RemoteVideoSink.cpp](Libraries/LibMedia/Sinks/RemoteVideoSink.cpp)
- [Libraries/LibMedia/Sinks/RemoteVideoSink.h](Libraries/LibMedia/Sinks/RemoteVideoSink.h)
- [Libraries/LibMedia/Sinks/VideoSink.h](Libraries/LibMedia/Sinks/VideoSink.h)
- [Libraries/LibMedia/Sinks/VideoSinkTicking.h](Libraries/LibMedia/Sinks/VideoSinkTicking.h)
- [Libraries/LibMedia/VideoPresentation/VideoPresentationClientConnection.cpp](Libraries/LibMedia/VideoPresentation/VideoPresentationClientConnection.cpp)
- [Libraries/LibMedia/VideoPresentation/VideoPresentationServer.ipc](Libraries/LibMedia/VideoPresentation/VideoPresentationServer.ipc)
- [Libraries/LibMedia/VideoPresentation/VideoPresentationServerConnection.cpp](Libraries/LibMedia/VideoPresentation/VideoPresentationServerConnection.cpp)
- [Libraries/LibMedia/VideoPresentation/VideoPresentationServerConnection.h](Libraries/LibMedia/VideoPresentation/VideoPresentationServerConnection.h)
- [Libraries/LibMediaClient/Client.cpp](Libraries/LibMediaClient/Client.cpp)
- [Libraries/LibMediaClient/Client.h](Libraries/LibMediaClient/Client.h)
- [Libraries/LibMediaClient/RemotePlaybackManager.cpp](Libraries/LibMediaClient/RemotePlaybackManager.cpp)
- [Libraries/LibMediaClient/RemotePlaybackManager.h](Libraries/LibMediaClient/RemotePlaybackManager.h)
- [Libraries/LibMediaCodecs/VideoDecoder.h](Libraries/LibMediaCodecs/VideoDecoder.h)
- [Libraries/LibWeb/HTML/HTMLMediaElement.cpp](Libraries/LibWeb/HTML/HTMLMediaElement.cpp)
- [Libraries/LibWeb/HTML/HTMLMediaElement.h](Libraries/LibWeb/HTML/HTMLMediaElement.h)
- [Meta/CMake/check_skia_confinement.cmake](Meta/CMake/check_skia_confinement.cmake)
- [Meta/CMake/cmake_options.cmake](Meta/CMake/cmake_options.cmake)
- [Meta/CMake/compile_options.cmake](Meta/CMake/compile_options.cmake)
- [Meta/CMake/cpack_package_format.cmake](Meta/CMake/cpack_package_format.cmake)
- [Meta/CMake/cpack_project_config.cmake](Meta/CMake/cpack_project_config.cmake)
- [Meta/CMake/environment.cmake](Meta/CMake/environment.cmake)
- [Meta/CMake/flatpak/angle/angle-install.sh](Meta/CMake/flatpak/angle/angle-install.sh)
- [Meta/CMake/ladybird_helper_processes.cmake](Meta/CMake/ladybird_helper_processes.cmake)
- [Meta/CMake/lgpl-libraries.txt](Meta/CMake/lgpl-libraries.txt)
- [Meta/CMake/licenses.cmake](Meta/CMake/licenses.cmake)
- [Meta/CMake/packaging.cmake](Meta/CMake/packaging.cmake)
- [Meta/CMake/presets/CMakeBasePresets.json](Meta/CMake/presets/CMakeBasePresets.json)
- [Meta/CMake/presets/CMakeUnixPresets.json](Meta/CMake/presets/CMakeUnixPresets.json)
- [Meta/CMake/rust_crate.cmake](Meta/CMake/rust_crate.cmake)
- [Meta/CMake/sanitizers.cmake](Meta/CMake/sanitizers.cmake)
- [Meta/CMake/setup_ccache.cmake](Meta/CMake/setup_ccache.cmake)
- [Meta/CMake/utils.cmake](Meta/CMake/utils.cmake)
- [Meta/CMake/vcpkg/distribution-triplets/distribution.cmake](Meta/CMake/vcpkg/distribution-triplets/distribution.cmake)
- [Meta/Fuzzers/README.md](Meta/Fuzzers/README.md)
- [Meta/Utils/vcpkg_deps.py](Meta/Utils/vcpkg_deps.py)
- [Meta/generate-licenses.py](Meta/generate-licenses.py)
- [Meta/ladybird.py](Meta/ladybird.py)
- [Services/MediaServer/ConnectionFromClient.cpp](Services/MediaServer/ConnectionFromClient.cpp)
- [Services/MediaServer/ConnectionFromClient.h](Services/MediaServer/ConnectionFromClient.h)
- [Services/MediaServer/MediaClient.ipc](Services/MediaServer/MediaClient.ipc)
- [Services/MediaServer/MediaServer.ipc](Services/MediaServer/MediaServer.ipc)
- [Services/MediaServer/PlaybackSession.cpp](Services/MediaServer/PlaybackSession.cpp)
- [Services/MediaServer/PlaybackSession.h](Services/MediaServer/PlaybackSession.h)
- [Tests/CMakeLists.txt](Tests/CMakeLists.txt)
- [Tests/LibMedia/TestAudioMixer.cpp](Tests/LibMedia/TestAudioMixer.cpp)
- [Tests/LibMedia/TestDecodedAudioProducer.cpp](Tests/LibMedia/TestDecodedAudioProducer.cpp)
- [Tests/LibMedia/TestDecodedVideoProducer.cpp](Tests/LibMedia/TestDecodedVideoProducer.cpp)
- [Tests/LibMedia/TestDisplayingVideoSink.cpp](Tests/LibMedia/TestDisplayingVideoSink.cpp)
- [Tests/LibMedia/TestMediaCommon.h](Tests/LibMedia/TestMediaCommon.h)
- [Tests/LibMedia/TestPipelineNodes.cpp](Tests/LibMedia/TestPipelineNodes.cpp)
- [Tests/LibMedia/TestRemoteVideoNode.cpp](Tests/LibMedia/TestRemoteVideoNode.cpp)
- [Tests/LibMedia/WithholdingVideoDecoder.h](Tests/LibMedia/WithholdingVideoDecoder.h)
- [Tests/LibWeb/CMakeLists.txt](Tests/LibWeb/CMakeLists.txt)
- [Tests/LibWeb/TestConfig.ini](Tests/LibWeb/TestConfig.ini)
- [Tests/WebContent/CMakeLists.txt](Tests/WebContent/CMakeLists.txt)
- [Tests/WebContent/TestWorkerPageHost.cpp](Tests/WebContent/TestWorkerPageHost.cpp)
- [UI/CMakeLists.txt](UI/CMakeLists.txt)
- [UI/cmake/InstallRules.cmake](UI/cmake/InstallRules.cmake)
- [Utilities/CMakeLists.txt](Utilities/CMakeLists.txt)

</details>



## Purpose and scope

Ladybird’s testing infrastructure combines browser-level tests, library test suites, standards-oriented tests, and automated build and quality checks. This page maps those layers at a high level; for implementation details and running instructions, see the child pages below. The available sources show `test-web` is registered from the LibWeb test build, LibWeb has a separate unit-test suite, and test configuration includes imported WPT cases. [Tests/LibWeb/CMakeLists.txt:1-11]()[Tests/LibWeb/TestConfig.ini:6-22]()

The child pages cover the main areas:

- [LibWeb Test Runner (test-web)](#9.1) — runner, test categories, fixtures, expectations, screenshots, and rebaselining.
- [Unit Tests, WPT and Compliance](#9.2) — per-library tests, WPT and test262, style-engine checks, Clang plugin tests, and fuzzers.
- [CI Workflows and Developer Tooling](#9.3) — CI workflows, build actions, linting, developer environments, and packaging.

Sources: [Tests/LibWeb/CMakeLists.txt:1-11]()[Tests/LibWeb/TestConfig.ini:6-22]()

## Overview of Testing Components

The test layers serve different purposes: `test-web` exercises LibWeb through browser-style tests, while library suites test components in isolation. Configuration entries identify cases that need HTTP serving, and the LibWeb CMake setup also registers tests that directly exercise Rust FFI behavior. [Tests/LibWeb/CMakeLists.txt:11-74]()[Tests/LibWeb/TestConfig.ini:6-22]()

**Diagram: Test layers and code entities**

```mermaid
graph TD
    test_web["test-web"] --> test_web_build["Tests/LibWeb/CMakeLists.txt"]
    test_web_build --> categories["Text / Layout / Ref / Crash"]
    categories --> config["Tests/LibWeb/TestConfig.ini"]
    test_web_build --> libweb_suite["ladybird_test_suite(LibWeb)"]
    libweb_suite --> test_sources["TestHTMLTokenizer.cpp / TestFetchController.cpp"]
    test_sources --> ffi_tests["TestCSSSyntaxParser.cpp / TestLengthAbsolutizeParity.cpp"]
    media_suite["Tests/LibMedia"] --> media_cases["TestDecodedVideoProducer.cpp / TestDisplayingVideoSink.cpp"]
```

Sources: [Tests/LibWeb/CMakeLists.txt:1-74]()[Tests/LibWeb/TestConfig.ini:1-22]()[Tests/LibMedia/TestDecodedVideoProducer.cpp:20-24]()[Tests/LibMedia/TestDisplayingVideoSink.cpp:34-45]()

The broader verification picture also includes standards test inputs and checks enforced during compilation. The supplied `TestConfig.ini` includes paths under `wpt-import`, while shared compile options enable warnings-as-errors and compiler diagnostics. [Tests/LibWeb/TestConfig.ini:6-22]()[Meta/CMake/compile_options.cmake:91-120]()

**Diagram: Standards inputs and build checks**

```mermaid
graph LR
    wpt_inputs["Text/input/wpt-import/..."] --> test_config["Tests/LibWeb/TestConfig.ini"]
    test_config --> test_web["test-web"]
    compile_options["Meta/CMake/compile_options.cmake"] --> warnings["-Wall / -Wextra / -Werror"]
    test_sources["TestCSSSyntaxParser.cpp / TestLengthAbsolutizeParity.cpp"] --> ffi_checks["Rust FFI parity tests"]
    ffi_checks --> libweb_tests["Tests/LibWeb/CMakeLists.txt"]
```

Sources: [Tests/LibWeb/TestConfig.ini:6-22]()[Meta/CMake/compile_options.cmake:91-120]()[Tests/LibWeb/CMakeLists.txt:57-71]()

---

## 9.1 LibWeb Test Runner (`test-web`)

The LibWeb test build adds the `test-web` subdirectory, and `TestConfig.ini` configures cases requiring HTTP serving. The configuration also distinguishes test paths such as `Text`, `Layout`, `Ref`, and `Crash`; this page leaves runner behavior, fixtures, expectation formats, screenshot comparison, and rebaselining to the child page. [Tests/LibWeb/CMakeLists.txt:1-5]()[Tests/LibWeb/TestConfig.ini:1-22]()

For details, see [LibWeb Test Runner (test-web)](#9.1).

Sources: [Tests/LibWeb/CMakeLists.txt:1-5]()[Tests/LibWeb/TestConfig.ini:1-22]()

---

## 9.2 Unit Tests, WPT and Compliance

CMake defines a `LibWeb` test suite with cases covering areas including HTML tokenization, fetch, event loops, structured serialization, and the style-engine bridge. On non-Windows platforms, it also includes tests that call Rust FFI symbols directly. A separate LibMedia test file demonstrates focused unit coverage for video sink behavior. [Tests/LibWeb/CMakeLists.txt:11-74]()[Tests/LibMedia/TestDisplayingVideoSink.cpp:34-58]()

The configuration contains imported WPT test paths, showing that WPT inputs participate in the LibWeb test corpus. Other compliance and robustness topics—including test262 tracking, style-engine baselines, Clang plugin tests, and fuzzers—are covered in detail on the child page. [Tests/LibWeb/TestConfig.ini:6-22]()

For details, see [Unit Tests, WPT and Compliance](#9.2).

Sources: [Tests/LibWeb/CMakeLists.txt:11-74]()[Tests/LibWeb/TestConfig.ini:6-22]()[Tests/LibMedia/TestDisplayingVideoSink.cpp:34-58]()

---

## 9.3 CI Workflows and Developer Tooling

Build-time diagnostics are part of the quality baseline: shared CMake compile options enable a range of warnings and treat warnings as errors. The CI workflows, local lint commands, Meta linters, developer containers, and packaging rules are outside the detail available in the sources for this page and are described on the child page. [Meta/CMake/compile_options.cmake:91-120]()

For details, see [CI Workflows and Developer Tooling](#9.3).

Sources: [Meta/CMake/compile_options.cmake:91-120]()

---

