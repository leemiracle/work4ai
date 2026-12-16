<!-- source: DeepWiki mcp.deepwiki.com · repo dpirch/libfvad · page 6 Testing · fetched 2026-11-25 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/audio_tiny16.wav](tests/data/audio_tiny16.wav)
- [tests/data/audio_tiny32.wav](tests/data/audio_tiny32.wav)
- [tests/data/audio_tiny48.wav](tests/data/audio_tiny48.wav)
- [tests/data/audio_tiny8.wav](tests/data/audio_tiny8.wav)
- [tests/signal_processing_unittest.c](tests/signal_processing_unittest.c)
- [tests/vad_core_unittest.c](tests/vad_core_unittest.c)
- [tests/vad_filterbank_unittest.c](tests/vad_filterbank_unittest.c)
- [tests/vad_gmm_unittest.c](tests/vad_gmm_unittest.c)
- [tests/vad_sp_unittest.c](tests/vad_sp_unittest.c)
- [tests/vad_unittest.h](tests/vad_unittest.h)

</details>



This document provides a comprehensive overview of the testing infrastructure in libfvad, including unit tests, integration tests, and test data. The testing system validates both the Voice Activity Detection algorithms and the underlying signal processing components.

For information about the build systems that compile and run these tests, see [Build Systems](#5). For details about the example applications used in integration testing, see [Examples](#7).

## Test Framework Architecture

libfvad uses a custom test framework built around conditional compilation and test macros. The framework is designed to run individual test functions in isolation, with each test suite focusing on a specific component.

```mermaid
graph TD
    subgraph "Test Framework"
        A[test_common.h] --> B["Test Macros"]
        A --> C["Test Parameters"]
        D[test_common.c] --> E["Test Main Function"]
        D --> F["Assertion Functions"]
    end
    
    subgraph "Test Definitions"
        G[vad_unittest.h] --> H["Common Test Constants"]
        G --> I["ValidRatesAndFrameLengths()"]
        G --> J["kModes[], kRates[], kFrameLengths[]"]
    end
    
    subgraph "Unit Test Suites"
        K[vad_core_unittest.c] --> L["TEST_VAD_CORE_INIT"]
        K --> M["TEST_VAD_CORE_SET_MODE"]
        K --> N["TEST_VAD_CORE_CALC_VAD"]
        O[signal_processing_unittest.c] --> P["TEST_SPL_MACRO"]
        O --> Q["TEST_SPL_INLINE"]
        O --> R["TEST_SPL_LEADING_ZEROS"]
        S[vad_filterbank_unittest.c] --> T["Feature Extraction Tests"]
        U[vad_gmm_unittest.c] --> V["Gaussian Probability Tests"]
        W[vad_sp_unittest.c] --> X["Signal Processing Tests"]
    end
    
    A --> K
    A --> O
    A --> S
    A --> U
    A --> W
    G --> K
    G --> S
    G --> U
    G --> W
```

**Sources:** [tests/test_common.h](), [tests/test_common.c](), [tests/vad_unittest.h]()

## Test Execution Model

The testing framework uses preprocessor macros to enable specific test functions. Each test file contains multiple test functions, but only one is compiled and executed at a time based on the defined macro.

```mermaid
graph LR
    subgraph "Build System"
        A[Makefile] --> B["Define TEST_* Macro"]
        B --> C["Compile Single Test"]
    end
    
    subgraph "Test Execution"
        C --> D[test_main]
        D --> E["EXPECT_EQ()"]
        D --> F["ASSERT_EQ()"]
        E --> G["Test Pass/Fail"]
        F --> G
    end
    
    subgraph "Test Results"
        G --> H["Exit Code 0"]
        G --> I["Exit Code 1"]
        H --> J["Success"]
        I --> K["Failure"]
    end
```

**Sources:** [tests/test_common.c](), [tests/vad_core_unittest.c:15-30](), [tests/signal_processing_unittest.c:17-26]()

## VAD Core Testing

The VAD core tests validate the primary Voice Activity Detection functionality, including initialization, mode setting, and VAD calculation functions.

### Core Initialization Tests

The `TEST_VAD_CORE_INIT` test verifies proper initialization of the `VadInstT` structure:

```mermaid
graph TD
    A[WebRtcVad_InitCore] --> B["Null Pointer Check"]
    A --> C["Valid Pointer Check"]
    B --> D["Returns -1"]
    C --> E["Returns 0"]
    C --> F["Sets init_flag = 42"]
    
    G[test_main] --> H["malloc(sizeof(VadInstT))"]
    H --> A
    E --> I["EXPECT_EQ(0, result)"]
    F --> J["EXPECT_EQ(42, self->init_flag)"]
```

**Sources:** [tests/vad_core_unittest.c:15-30]()

### Mode Setting Tests

The `TEST_VAD_CORE_SET_MODE` test validates the mode setting functionality across all supported VAD modes:

| Test Case | Expected Result |
|-----------|----------------|
| Invalid mode (-1) | Returns -1 |
| Invalid mode (1000) | Returns -1 |
| Valid modes (0-3) | Returns 0 |

**Sources:** [tests/vad_core_unittest.c:33-52](), [tests/vad_unittest.h:16-18]()

### VAD Calculation Tests

The `TEST_VAD_CORE_CALC_VAD` test verifies VAD calculation functions for different sample rates:

- `WebRtcVad_CalcVad8khz()`
- `WebRtcVad_CalcVad16khz()`
- `WebRtcVad_CalcVad32khz()`
- `WebRtcVad_CalcVad48khz()`

**Sources:** [tests/vad_core_unittest.c:55-105](), [tests/vad_unittest.h:20-29]()

## Signal Processing Tests

The signal processing tests validate the WebRTC Signal Processing Library functions used by the VAD algorithm.

### Macro Tests

The `TEST_SPL_MACRO` test validates mathematical macros:

```mermaid
graph TD
    A[WEBRTC_SPL_MUL] --> B["Input: a=-3, B=21"]
    A --> C["Input: a=-3, b=WEBRTC_SPL_WORD32_MAX"]
    B --> D["Expected: -63"]
    C --> E["Expected: -2147483645"]
    
    F[test_main] --> G["EXPECT_EQ(-63, WEBRTC_SPL_MUL(a, B))"]
    F --> H["EXPECT_EQ(-2147483645, WEBRTC_SPL_MUL(a, b))"]
```

**Sources:** [tests/signal_processing_unittest.c:16-26]()

### Inline Function Tests

The `TEST_SPL_INLINE` test validates inline mathematical functions:

- `WebRtcSpl_GetSizeInBits()`
- `WebRtcSpl_NormW32()`
- `WebRtcSpl_NormU32()`

**Sources:** [tests/signal_processing_unittest.c:29-46]()

### Leading Zeros Tests

The `TEST_SPL_LEADING_ZEROS` test validates bit counting functions:

- `WebRtcSpl_CountLeadingZeros32()`
- `WebRtcSpl_CountLeadingZeros32_NotBuiltin()`

**Sources:** [tests/signal_processing_unittest.c:49-62]()

## Filterbank and GMM Tests

### Filterbank Tests

The filterbank tests validate feature extraction functionality using the `WebRtcVad_CalculateFeatures()` function with known reference values.

**Sources:** [tests/vad_filterbank_unittest.c:18-84]()

### GMM Tests  

The GMM tests validate Gaussian probability calculations using the `WebRtcVad_GaussianProbability()` function:

| Test Case | Input | Mean | Precision | Expected Output |
|-----------|-------|------|-----------|-----------------|
| At mean | 0 | 0 | 128 | 1048576 |
| Edge case | 59 | 0 | 128 | 1024 |
| Out of range | 105 | 0 | 128 | 0 |

**Sources:** [tests/vad_gmm_unittest.c:15-36]()

## Test Data and Audio Files

The test suite includes audio files in WAV format for different sample rates, used for integration testing and validation:

```mermaid
graph TD
    subgraph "Test Audio Files"
        A[audio_tiny8.wav] --> B["8kHz Sample Rate"]
        C[audio_tiny16.wav] --> D["16kHz Sample Rate"]
        E[audio_tiny32.wav] --> F["32kHz Sample Rate"]
        G[audio_tiny48.wav] --> H["48kHz Sample Rate"]
    end
    
    subgraph "Usage"
        I[wavtest.sh] --> J["Integration Test Script"]
        K[fvadwav] --> L["Example Application"]
        J --> A
        J --> C
        J --> E
        J --> G
        L --> A
        L --> C
        L --> E
        L --> G
    end
```

**Sources:** [tests/data/audio_tiny8.wav](), [tests/data/audio_tiny16.wav](), [tests/data/audio_tiny32.wav](), [tests/data/audio_tiny48.wav]()

## Test Parameter Constants

The test framework defines common constants used across multiple test suites:

- **Modes:** `kModes[] = {0, 1, 2, 3}` - All supported VAD modes
- **Sample Rates:** `kRates[] = {8000, 12000, 16000, 24000, 32000, 48000}` - Supported sample rates
- **Frame Lengths:** `kFrameLengths[] = {80, 120, 160, 240, 320, 480, 640, 960, 1440}` - Valid frame sizes

The `ValidRatesAndFrameLengths()` function validates combinations of sample rates and frame lengths to ensure only supported configurations are tested.

**Sources:** [tests/vad_unittest.h:16-35]()

---

