<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 7 Testing and Quality · fetched 2026-11-19 -->

# Testing and Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unittest/apiexample_test.cc](unittest/apiexample_test.cc)
- [unittest/applybox_test.cc](unittest/applybox_test.cc)
- [unittest/baseapi_test.cc](unittest/baseapi_test.cc)
- [unittest/baseapi_thread_test.cc](unittest/baseapi_thread_test.cc)
- [unittest/equationdetect_test.cc](unittest/equationdetect_test.cc)
- [unittest/include_gunit.h](unittest/include_gunit.h)
- [unittest/layout_test.cc](unittest/layout_test.cc)
- [unittest/loadlang_test.cc](unittest/loadlang_test.cc)
- [unittest/lstmtrainer_test.cc](unittest/lstmtrainer_test.cc)
- [unittest/osd_test.cc](unittest/osd_test.cc)
- [unittest/progress_test.cc](unittest/progress_test.cc)
- [unittest/resultiterator_test.cc](unittest/resultiterator_test.cc)
- [unittest/textlineprojection_test.cc](unittest/textlineprojection_test.cc)

</details>



This page provides an overview of Tesseract's testing infrastructure, unit testing framework, and quality assurance processes. Tesseract employs a comprehensive testing architecture built around GoogleTest, cross-platform CI pipelines, and specialized functional test suites to ensure recognition accuracy, thread safety, and API robustness.

As a parent page, this section provides a high-level summary. For deep technical details, implementation specifics, and advanced usage, refer to the child pages:
- [Unit Testing Framework](#7.1)
- [Testing Infrastructure](#7.2)
- [Engine and Training Test Suites](#7.3)

---

## High-Level Overview of the Testing System

The testing subsystem bridges natural language test specifications and OCR expectations directly into C++ unit tests and test fixtures using classes like `tesseract::TessBaseAPI`, `tesseract::ResultIterator`, and GoogleTest macros.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_OCR[""PhototestOCRValidation""[:string]]
        NL_LAYOUT[""PageLayoutAndReadingOrder""[:string]]
        NL_API[""ThreadSafetyAndParallelExecution""[:string]]
    end

    subgraph "CodeEntitySpace"
        API_TEST[""TesseractTest::BasicTesseractTest""<br/>unittest/baseapi_test.cc"]
        LAYOUT_TEST[""LayoutTest::VerifyBlockTextOrder""<br/>unittest/layout_test.cc"]
        THREAD_TEST[""BaseapiThreadTest::TestBasicSanity""<br/>unittest/baseapi_thread_test.cc"]
        GUNIT[""include_gunit.h""<br/>REQUIRE_TRAINEDDATA"]
    end

    NL_OCR --> API_TEST
    NL_LAYOUT --> LAYOUT_TEST
    NL_API --> THREAD_TEST
    API_TEST --> GUNIT
    LAYOUT_TEST --> GUNIT
    THREAD_TEST --> GUNIT
```
Sources: [unittest/baseapi_test.cc:64-100](), [unittest/layout_test.cc:55-113](), [unittest/baseapi_thread_test.cc:63-181](), [unittest/include_gunit.h:82-93]()

---

## 7.1 Unit Testing Framework

The unit testing framework integrates GoogleTest with Tesseract through `unittest/include_gunit.h`, which supplies standard helper utilities, temporary file management via the `file` class, and custom check macros (`CHECK`, `CHECK_EQ`) [unittest/include_gunit.h:25-107](). Test suites rely on helper macros such as `REQUIRE_TRAINEDDATA` to conditionally skip tests if required language models are absent [unittest/include_gunit.h:82-93]().

For detailed documentation on GoogleTest integration, the `include_gunit.h` wrapper, test helper utilities, and the layout of the test suite, see [Unit Testing Framework](#7.1).

Sources: [unittest/include_gunit.h:1-108](), [unittest/baseapi_test.cc:43-73]()

---

## 7.2 Testing Infrastructure

Tesseract's testing infrastructure handles continuous integration execution, test data management (`tessdata`, `tessdata_fast`, `tessdata_best`), sanitizer builds (TSAN, ASAN), and fuzzing targets [unittest/apiexample_test.cc:83-104](). Multi-threaded correctness is validated using specialized scripts and tests like `BaseapiThreadTest` in `unittest/baseapi_thread_test.cc`, which run concurrent engine instances [unittest/baseapi_thread_test.cc:63-181]().

For detailed coverage of CI workflows, test data sets, sanitizer integrations, and OSS-Fuzz targets, see [Testing Infrastructure](#7.2).

```mermaid
graph LR
    subgraph "CIInfrastructure"
        GHA[""GitHubActionsWorkflow""]
        TSAN[""ThreadSanitizerBuilds""]
        FUZZ[""OSSFuzzTargets""]
    end

    subgraph "ExecutionEntities"
        BT_TEST[""BaseapiThreadTest""<br/>unittest/baseapi_thread_test.cc"]
        API_EX[""MatchGroundTruth""<br/>unittest/apiexample_test.cc"]
        LOAD_TEST[""LoadLanguage""<br/>unittest/loadlang_test.cc"]
    end

    GHA --> BT_TEST
    GHA --> API_EX
    GHA --> LOAD_TEST
    TSAN --> BT_TEST
    FUZZ --> API_EX
```
Sources: [unittest/baseapi_thread_test.cc:15-21](), [unittest/apiexample_test.cc:81-104](), [unittest/loadlang_test.cc:48-52]()

For details, see [Testing Infrastructure](#7.2).

---

## 7.3 Engine and Training Test Suites

Tesseract includes dedicated functional test suites validating the LSTM recognition engine, beam search decoders (`RecodeBeamSearch`), weight matrices, textline projections, and paragraph layout algorithms [unittest/textlineprojection_test.cc:33-108](). Additionally, training and alignment tools are verified using regression tests such as `ApplyBoxTest` (`unittest/applybox_test.cc`) and equation detection tests (`unittest/equationdetect_test.cc`) [unittest/applybox_test.cc:27-101](), [unittest/equationdetect_test.cc:114-178]().

For details on LSTM/recodebeam tests, layout and paragraph tests, and training-tool verification, see [Engine and Training Test Suites](#7.3).

Sources: [unittest/textlineprojection_test.cc:33-108](), [unittest/applybox_test.cc:27-101](), [unittest/equationdetect_test.cc:114-178]()

---

