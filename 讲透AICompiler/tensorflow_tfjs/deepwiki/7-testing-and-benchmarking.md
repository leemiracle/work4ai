<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tfjs · page 7 Testing and Benchmarking · fetched 2026-11-17 -->

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/benchmarks/SpecRunner.html](e2e/benchmarks/SpecRunner.html)
- [e2e/benchmarks/benchmark_util.js](e2e/benchmarks/benchmark_util.js)
- [e2e/benchmarks/benchmark_util_test.js](e2e/benchmarks/benchmark_util_test.js)
- [e2e/benchmarks/browserstack-benchmark/app_test.js](e2e/benchmarks/browserstack-benchmark/app_test.js)
- [e2e/benchmarks/browserstack-benchmark/benchmark_models.js](e2e/benchmarks/browserstack-benchmark/benchmark_models.js)
- [e2e/benchmarks/local-benchmark/README.md](e2e/benchmarks/local-benchmark/README.md)
- [e2e/benchmarks/local-benchmark/SpecRunner.html](e2e/benchmarks/local-benchmark/SpecRunner.html)
- [e2e/benchmarks/local-benchmark/dump.js](e2e/benchmarks/local-benchmark/dump.js)
- [e2e/benchmarks/local-benchmark/index.html](e2e/benchmarks/local-benchmark/index.html)
- [e2e/benchmarks/local-benchmark/index.js](e2e/benchmarks/local-benchmark/index.js)
- [e2e/benchmarks/local-benchmark/index_test.js](e2e/benchmarks/local-benchmark/index_test.js)
- [e2e/benchmarks/local-benchmark/loader.js](e2e/benchmarks/local-benchmark/loader.js)
- [e2e/benchmarks/local-benchmark/main.css](e2e/benchmarks/local-benchmark/main.css)
- [e2e/benchmarks/local-benchmark/tflite_worker.js](e2e/benchmarks/local-benchmark/tflite_worker.js)
- [e2e/benchmarks/local-benchmark/util.js](e2e/benchmarks/local-benchmark/util.js)
- [e2e/benchmarks/model_config.js](e2e/benchmarks/model_config.js)
- [tfjs-automl/scripts/test-ci.sh](tfjs-automl/scripts/test-ci.sh)
- [tfjs-backend-wasm/BUILD.bazel](tfjs-backend-wasm/BUILD.bazel)
- [tfjs-backend-webgl/BUILD.bazel](tfjs-backend-webgl/BUILD.bazel)
- [tfjs-converter/src/flags.ts](tfjs-converter/src/flags.ts)
- [tfjs-converter/src/index.ts](tfjs-converter/src/index.ts)
- [tfjs-core/BUILD.bazel](tfjs-core/BUILD.bazel)
- [tfjs-core/src/BUILD.bazel](tfjs-core/src/BUILD.bazel)
- [tfjs-layers/BUILD.bazel](tfjs-layers/BUILD.bazel)
- [tfjs-tfdf/BUILD.bazel](tfjs-tfdf/BUILD.bazel)
- [tfjs-tflite/src/BUILD.bazel](tfjs-tflite/src/BUILD.bazel)
- [tfjs-vis/scripts/test-ci.sh](tfjs-vis/scripts/test-ci.sh)
- [tfjs/scripts/test-ci.sh](tfjs/scripts/test-ci.sh)
- [tools/karma_template.conf.js](tools/karma_template.conf.js)
- [tools/tfjs_web_test.bzl](tools/tfjs_web_test.bzl)

</details>



This document covers TensorFlow.js's comprehensive testing and benchmarking infrastructure, including unit tests, integration tests, cross-browser testing, performance benchmarking, and quality assurance processes. The system ensures reliability across multiple JavaScript execution environments (browsers, Node.js) and backend implementations (WebGL, WebGPU, WebAssembly, CPU).

For information about the build system that orchestrates these tests, see [Build and Release System](#6). For details on individual backend implementations being tested, see [Core Architecture](#2).

## Testing Infrastructure Overview

The TensorFlow.js testing system is built around several key components that work together to provide comprehensive coverage across platforms and use cases.

```mermaid
graph TB
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>(per package)"]
        INTEGRATION["Integration Tests<br/>(e2e package)"] 
        PERFORMANCE["Performance Tests<br/>(benchmarks)"]
        GOLDEN["Golden Tests<br/>(regression)"]
    end
    
    subgraph "Test Infrastructure"
        KARMA["Karma Test Runner"]
        BAZEL["Bazel Test Rules"]
        BROWSERSTACK["BrowserStack Integration"]
        JASMINE["Jasmine Framework"]
    end
    
    subgraph "Execution Environments" 
        BROWSERS["Browser Matrix<br/>(Chrome, Firefox, Safari, iOS, Android)"]
        NODEJS["Node.js Tests"]
        WEBWORKERS["Web Workers"]
    end
    
    subgraph "Backend Coverage"
        CPU_BACKEND["CPU Backend"]
        WEBGL_BACKEND["WebGL Backend"] 
        WEBGPU_BACKEND["WebGPU Backend"]
        WASM_BACKEND["WASM Backend"]
    end
    
    UNIT --> KARMA
    INTEGRATION --> KARMA
    PERFORMANCE --> KARMA
    GOLDEN --> KARMA
    
    KARMA --> BROWSERSTACK
    KARMA --> JASMINE
    BAZEL --> KARMA
    
    BROWSERSTACK --> BROWSERS
    KARMA --> NODEJS
    KARMA --> WEBWORKERS
    
    BROWSERS --> CPU_BACKEND
    BROWSERS --> WEBGL_BACKEND
    BROWSERS --> WEBGPU_BACKEND
    BROWSERS --> WASM_BACKEND
```

**Testing Infrastructure Components**

The infrastructure utilizes `tfjs_web_test` Bazel rules [tools/tfjs_web_test.bzl:117-189]() to orchestrate tests across a variety of browsers defined in the `CUSTOM_LAUNCHERS` map [tools/karma_template.conf.js:30-153]().

Sources: [tools/karma_template.conf.js:1-232](), [tools/tfjs_web_test.bzl:1-189]()

## Browser Testing with Karma

The browser testing infrastructure uses Karma as the test runner with extensive BrowserStack integration for cross-browser compatibility testing.

```mermaid
graph TB
    subgraph "Karma Configuration System"
        TEMPLATE["karma_template.conf.js<br/>Base configuration"]
        BAZEL_RULE["tfjs_web_test<br/>Bazel rule"]
        CONFIG_GEN["_make_karma_config<br/>Dynamic generation"]
    end
    
    subgraph "Browser Matrix"
        MAC_CHROME["bs_chrome_mac<br/>Chrome on macOS"]
        MAC_FIREFOX["bs_firefox_mac<br/>Firefox on macOS"] 
        MAC_SAFARI["bs_safari_mac<br/>Safari on macOS"]
        IOS["bs_ios_12, bs_ios_17<br/>iPhone testing"]
        ANDROID["bs_android_10<br/>Pixel 4 XL"]
        WIN_CHROME["win_10_chrome<br/>Windows Chrome"]
        LOCAL["chrome_no_sandbox<br/>Local development"]
    end
    
    subgraph "Test Execution"
        BROWSERSTACK_SERVICE["BrowserStack Service"]
        LOCAL_CHROME["Local Chrome"]
        WEBGPU_FLAGS["WebGPU Feature Flags"]
    end
    
    TEMPLATE --> CONFIG_GEN
    BAZEL_RULE --> CONFIG_GEN
    CONFIG_GEN --> MAC_CHROME
    CONFIG_GEN --> MAC_FIREFOX
    CONFIG_GEN --> MAC_SAFARI
    CONFIG_GEN --> IOS
    CONFIG_GEN --> ANDROID
    CONFIG_GEN --> WIN_CHROME
    CONFIG_GEN --> LOCAL
    
    MAC_CHROME --> BROWSERSTACK_SERVICE
    MAC_FIREFOX --> BROWSERSTACK_SERVICE
    MAC_SAFARI --> BROWSERSTACK_SERVICE
    IOS --> BROWSERSTACK_SERVICE
    ANDROID --> BROWSERSTACK_SERVICE
    WIN_CHROME --> BROWSERSTACK_SERVICE
    LOCAL --> LOCAL_CHROME
    
    BROWSERSTACK_SERVICE --> WEBGPU_FLAGS
    LOCAL_CHROME --> WEBGPU_FLAGS
```

**Browser Configuration Details**

The system supports a wide range of launchers, including specialized ones for WebGPU:
- **WebGPU Testing**: Configured via `chrome_webgpu_linux` [tools/karma_template.conf.js:122-130]() and `bs_chrome_mac_webgpu` [tools/karma_template.conf.js:91-105](), utilizing flags like `--enable-unsafe-webgpu`.
- **Mobile Support**: Includes `bs_ios_17` (iPhone 15 Pro Max) [tools/karma_template.conf.js:66-72]() and `bs_android_10` (Google Pixel 4 XL) [tools/karma_template.conf.js:73-79]().
- **Bazel Integration**: The `tfjs_web_test` macro [tools/tfjs_web_test.bzl:117-160]() handles the creation of individual test targets for each browser in the matrix.

For details, see [Testing Infrastructure](#7.1).

Sources: [tools/karma_template.conf.js:30-153](), [tools/tfjs_web_test.bzl:117-189](), [tfjs-backend-webgl/BUILD.bazel:99-125]()

## Performance Benchmarking

The benchmarking system provides performance measurement and regression detection across different backends and platforms, using both local and remote (BrowserStack) environments.

**Benchmarking Utility Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space"
        GEN_IN["generateInput()"]
        GEN_DEF["generateInputFromDef()"]
        TIME_INF["timeInference()"]
        PROF_INF["profileInference()"]
        PRED_FN["getPredictFnForModel()"]
    end

    subgraph "Natural Language Space"
        INPUT["Random Data Generation"]
        TIMING["Execution Latency Timing"]
        MEM["Memory Profiling"]
        WRAPPER["Model Inference Wrapper"]
    end

    GEN_IN -- "implements" --> INPUT
    GEN_DEF -- "implements" --> INPUT
    TIME_INF -- "implements" --> TIMING
    PROF_INF -- "implements" --> MEM
    PRED_FN -- "implements" --> WRAPPER
```

**Benchmarking Components**

The infrastructure provides tools to measure inference speed and memory consumption:
- **Local Benchmarking**: A web-based UI [e2e/benchmarks/local-benchmark/index.html:28-89]() allows manual performance and correctness testing with tunable environment flags [e2e/benchmarks/local-benchmark/index.js:18-60]().
- **Automated Benchmarking**: The `benchmark_util.js` file provides functions like `timeModelInference` [e2e/benchmarks/benchmark_util.js:176-200]() and `profileInference` [e2e/benchmarks/benchmark_util.js:254-280]() to programmatically capture metrics.
- **Model Coverage**: Standard models like `MobileNetV3` and `HandPoseDetector` are pre-configured for benchmarking [e2e/benchmarks/model_config.js:98-157]().
- **BrowserStack Benchmarks**: Automated suites like `benchmark_models.js` [e2e/benchmarks/browserstack-benchmark/benchmark_models.js:113-147]() report results via `console.log` for CI ingestion.

For details, see [Performance Benchmarking](#7.2).

Sources: [e2e/benchmarks/benchmark_util.js:40-300](), [e2e/benchmarks/local-benchmark/index.html:90-205](), [e2e/benchmarks/model_config.js:98-157](), [e2e/benchmarks/browserstack-benchmark/benchmark_models.js:61-111]()

## Operation and Unit Testing

Unit tests are distributed across packages, typically using Jasmine and executed via Karma or Node.js.

- **Core Tests**: `tfjs-core` tests are bundled and executed in both browser [tfjs-core/src/BUILD.bazel:107-124]() and Node.js [tfjs-core/src/BUILD.bazel:148-161]() environments.
- **Backend Tests**: Specific backends like `tfjs-backend-webgl` run extensive operation tests across different WebGL versions and flags (e.g., `WEBGL_PACK`, `WEBGL_CPU_FORWARD`) [tfjs-backend-webgl/BUILD.bazel:153-247]().
- **Layers Tests**: Validates neural network layers with specific seeds for reproducibility [tfjs-layers/BUILD.bazel:47-71]().

Sources: [tfjs-core/BUILD.bazel:107-184](), [tfjs-backend-webgl/BUILD.bazel:99-247](), [tfjs-layers/BUILD.bazel:47-96]()

---

