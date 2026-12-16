<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 8 Tooling, Performance and Testing Samples · fetched 2026-11-22 -->

# Tooling, Performance and Testing Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sanitizers/README.md](sanitizers/README.md)
- [unit-test/README.md](unit-test/README.md)
- [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt](unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt)
- [unit-test/app/src/main/cpp/adder.cpp](unit-test/app/src/main/cpp/adder.cpp)
- [unit-test/app/src/main/cpp/adder.h](unit-test/app/src/main/cpp/adder.h)
- [unit-test/app/src/main/cpp/adder_test.cpp](unit-test/app/src/main/cpp/adder_test.cpp)
- [unit-test/app/src/main/java/com/example/unittest/MainActivity.kt](unit-test/app/src/main/java/com/example/unittest/MainActivity.kt)
- [unit-test/screenshot.png](unit-test/screenshot.png)
- [vectorization/.gitignore](vectorization/.gitignore)
- [vectorization/README.md](vectorization/README.md)
- [vectorization/build.gradle.kts](vectorization/build.gradle.kts)
- [vectorization/src/main/AndroidManifest.xml](vectorization/src/main/AndroidManifest.xml)
- [vectorization/src/main/cpp/auto_vectorization.h](vectorization/src/main/cpp/auto_vectorization.h)
- [vectorization/src/main/cpp/benchmark.cpp](vectorization/src/main/cpp/benchmark.cpp)
- [vectorization/src/main/cpp/benchmark.h](vectorization/src/main/cpp/benchmark.h)
- [vectorization/src/main/cpp/clang_vector.h](vectorization/src/main/cpp/clang_vector.h)
- [vectorization/src/main/cpp/matrix.h](vectorization/src/main/cpp/matrix.h)

</details>



The NDK samples repository includes a specialized suite of modules designed to demonstrate native tooling, code quality diagnostics, performance optimization, and testing workflows rather than core platform APIs. These samples cover memory error detection, GoogleTest integration, compiler vectorization techniques, and startup performance tuning.

As a parent overview page, this document outlines the high-level scope of these tooling samples and links to detailed child pages for deep technical dives.

```mermaid
graph TD
    ToolingRoot["Tooling, Performance and Testing Samples"] --> Sanitizers["Memory Sanitizers (#8.1)"]
    ToolingRoot --> UnitTesting["Native Unit Testing (#8.2)"]
    ToolingRoot --> OrderFiles["Order Files & Startup (#8.3)"]
    ToolingRoot --> Vectorization["Vectorization & SIMD (#8.4)"]
    ToolingRoot --> Deprecated["Removed & Deprecated (#8.5)"]
```
Sources: [sanitizers/README.md](), [unit-test/README.md](), [vectorization/src/main/cpp/benchmark.cpp]()

## 8.1 Memory Sanitizers

For details, see [Memory Sanitizers](#8.1).

The `sanitizers` sample demonstrates how to integrate LLVM-based sanitizers into an Android NDK application to catch memory corruption, use-after-free bugs, and undefined behavior during native execution. It uses custom Gradle build variants to configure compiler flags and runtime packaging (`wrap.sh` for ASan/HWASan).

```mermaid
graph LR
    SanitizersModule["sanitizers"] --> HWASan["HWASan Variant\narm64-v8a"]
    SanitizersModule --> ASan["ASan Variant\nAll ABIs"]
    SanitizersModule --> UBSan["UBSan Variant\nAll ABIs"]
    HWASan --> NativeLibCPP["native-lib.cpp:UseAfterFree"]
    ASan --> NativeLibCPP
    UBSan --> NativeLibCPP2["native-lib.cpp:SignedIntegerOverflow"]
```
Sources: [sanitizers/README.md]()

## 8.2 Native Unit Testing

For details, see [Native Unit Testing](#8.2).

The `unit-test` sample shows how to write and execute native unit tests using [googletest](https://github.com/google/googletest) packaged via Prefab. Native test binaries (e.g., `app_tests`) are executed on-device via Android instrumentation tests using `GtestRunner`.

```mermaid
graph TD
    UnitTest["unit-test Module"] --> AdderCPP["adder.cpp:add"]
    UnitTest --> AdderTestCPP["adder_test.cpp:TEST"]
    UnitTest --> NativeTestsKT["NativeTests.kt:GtestRunner"]
    AdderTestCPP --> AdderCPP
    NativeTestsKT --> AppTests["app_tests Shared Library"]
```
Sources: [unit-test/README.md](), [unit-test/app/src/main/cpp/adder.cpp](), [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt]()

## 8.3 Order Files and Startup Optimization

For details, see [Order Files and Startup Optimization](#8.3).

The `orderfile` sample demonstrates how to profile startup behavior and generate linker order files (`.order`) to reorder functions in the binary. This reduces page faults and improves native application cold startup performance on Android.

Sources: [vectorization/src/main/cpp/benchmark.cpp]()

## 8.4 Vectorization and SIMD

For details, see [Vectorization and SIMD](#8.4).

The `vectorization` sample evaluates multiple vectorization and SIMD implementation strategies for matrix and vector math: auto-vectorization, Clang vector extensions, Clang built-in matrices (`matrix.h`), and OpenMP SIMD. The runtime benchmarking harness is driven by `BenchmarkMatrixMultiplication` in `benchmark.cpp`.

```mermaid
graph TD
    BenchmarkCPP["benchmark.cpp:BenchmarkMatrixMultiplication"] --> AutoVec["auto_vectorization.h"]
    BenchmarkCPP --> ClangVec["clang_vector.h"]
    BenchmarkCPP --> ClangMat["matrix.h:Matrix"]
    BenchmarkCPP --> OpenMP["omp_simd.h"]
```
Sources: [vectorization/src/main/cpp/benchmark.cpp](), [vectorization/src/main/cpp/matrix.h](), [vectorization/src/main/cpp/benchmark.h]()

## 8.5 Removed and Deprecated Samples

For details, see [Removed and Deprecated Samples](#8.5).

Several older samples, such as `hello-oboe`, `nn-samples`, `native-media`, `audio-echo`, `san-angeles`, `prefab`, and `hello-libs`, have been deprecated or stubbed out in recent repository revisions. This section documents where to find modern replacements or alternative repositories (such as the standalone Oboe library repository).

Sources: [sanitizers/README.md]()

---

