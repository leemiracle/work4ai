<!-- source: DeepWiki mcp.deepwiki.com · repo jhj0517/Whisper-WebUI · page 8 Testing Framework · fetched 2026-11-25 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/utils/constants.py](modules/utils/constants.py)
- [modules/whisper/base_transcription_pipeline.py](modules/whisper/base_transcription_pipeline.py)
- [modules/whisper/data_classes.py](modules/whisper/data_classes.py)
- [tests/test_bgm_separation.py](tests/test_bgm_separation.py)
- [tests/test_diarization.py](tests/test_diarization.py)
- [tests/test_transcription.py](tests/test_transcription.py)
- [tests/test_vad.py](tests/test_vad.py)

</details>



This page documents the testing infrastructure for Whisper-WebUI, focusing on the pytest-based test suite for the core transcription pipeline and audio processing modules. It covers test organization, parameterization, GPU-dependent test skipping, and accuracy validation using Word Error Rate (WER).

## Overview

The Whisper-WebUI testing framework is built on `pytest` and targets the main application logic, especially the transcription pipeline and its modular components. Tests are designed to be reproducible, parameterized across all supported Whisper implementations, and to validate both functional correctness and transcription accuracy.

### Testing System and Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Test System"
        T1["tests/test_transcription.py"]
        T2["tests/test_vad.py"]
        T3["tests/test_bgm_separation.py"]
        T4["tests/test_diarization.py"]
    end
    subgraph "Core Pipeline Entities"
        P1["modules/whisper/base_transcription_pipeline.py:BaseTranscriptionPipeline"]
        P2["modules/whisper/data_classes.py:TranscriptionPipelineParams"]
        P3["modules/whisper/whisper_factory.py:WhisperFactory"]
    end
    T1 -- "calls" --> P3
    T1 -- "uses" --> P2
    T1 -- "tests" --> P1
    T2 -- "calls" --> T1
    T3 -- "calls" --> T1
    T4 -- "calls" --> T1
```
Sources: [tests/test_transcription.py](), [tests/test_vad.py](), [tests/test_bgm_separation.py](), [tests/test_diarization.py](), [modules/whisper/base_transcription_pipeline.py](), [modules/whisper/data_classes.py](), [modules/whisper/whisper_factory.py]()


## Main Application Test Suite

The main application tests are located in the `tests/` directory and focus on the transcription pipeline and its modular audio processing features. All tests use `pytest` and are designed to be run both locally and in CI.

### Test File and Function Structure

```mermaid
classDiagram
    class "tests/test_transcription.py" {
        +run_asr_pipeline()
        +test_transcribe()
    }
    class "tests/test_vad.py" {
        +test_vad_pipeline()
        +test_vad()
    }
    class "tests/test_bgm_separation.py" {
        +test_bgm_separation_pipeline()
        +test_bgm_separation_with_vad_pipeline()
    }
    class "tests/test_diarization.py" {
        +test_diarization_pipeline()
    }
    "tests/test_vad.py" --> "tests/test_transcription.py" : uses run_asr_pipeline
    "tests/test_bgm_separation.py" --> "tests/test_transcription.py" : uses run_asr_pipeline
    "tests/test_diarization.py" --> "tests/test_transcription.py" : uses run_asr_pipeline
```
Sources: [tests/test_transcription.py](), [tests/test_vad.py](), [tests/test_bgm_separation.py](), [tests/test_diarization.py]()

#### Key Test Functions

| File | Function | Purpose |
|------|----------|---------|
| `test_transcription.py` | `run_asr_pipeline` | Orchestrates a full transcription pipeline test with configurable VAD, BGM, and diarization |
| `test_transcription.py` | `test_transcribe` | Parametrized test for all Whisper implementations |
| `test_vad.py` | `test_vad_pipeline` | Tests pipeline with VAD enabled |
| `test_vad.py` | `test_vad` | Directly tests SileroVAD model |
| `test_bgm_separation.py` | `test_bgm_separation_pipeline` | Tests pipeline with BGM separation enabled |
| `test_bgm_separation.py` | `test_bgm_separation_with_vad_pipeline` | Tests pipeline with both BGM and VAD enabled |
| `test_diarization.py` | `test_diarization_pipeline` | Tests pipeline with diarization enabled |

Sources: [tests/test_transcription.py:13-101](), [tests/test_vad.py:12-58](), [tests/test_bgm_separation.py:17-52](), [tests/test_diarization.py:16-30]()


### Transcription Test Pipeline: Code-to-Function Flow

The central orchestrator for transcription tests is `run_asr_pipeline` in `test_transcription.py`. This function configures the pipeline, runs transcription on file, YouTube, and microphone inputs, and validates output accuracy.

```mermaid
flowchart TD
    subgraph "run_asr_pipeline Execution"
        A["run_asr_pipeline()"] --> B["WhisperFactory.create_whisper_inference()"]
        B --> C["TranscriptionPipelineParams (data class)"]
        C --> D["transcribe_file()"]
        D --> E["read_file()"]
        E --> F["calculate_wer()"]
        F --> G["assert WER < 0.1"]
        D --> H["transcribe_youtube()"]
        H --> I["assert output exists"]
        D --> J["transcribe_mic()"]
        J --> K["assert WER < 0.1"]
    end
```
Sources: [tests/test_transcription.py:13-84](), [modules/whisper/base_transcription_pipeline.py:216-449](), [modules/whisper/data_classes.py:580-630]()

Each test validates transcription accuracy by computing the Word Error Rate (WER) between the expected and actual output, asserting that WER is below 0.1 (10%).


## Test Parameterization and GPU Skipping

All major test functions are parameterized to run across all supported Whisper implementations (`whisper`, `faster-whisper`, `insanely-fast-whisper`). Tests that require GPU resources are automatically skipped if CUDA is not available.

```mermaid
flowchart TD
    subgraph "Test Parameterization"
        A["@pytest.mark.parametrize"] --> B["test_transcribe()"]
        A --> C["test_vad_pipeline()"]
        A --> D["test_bgm_separation_pipeline()"]
        A --> E["test_diarization_pipeline()"]
        F["@pytest.mark.skipif(not is_cuda_available())"] --> D
        F --> E
    end
```
Sources: [tests/test_transcription.py:87-101](), [tests/test_vad.py:12-27](), [tests/test_bgm_separation.py:17-53](), [tests/test_diarization.py:16-31]()


## Test Data and Accuracy Validation

The test suite uses a consistent set of test data and validates output using Word Error Rate (WER).

| Test Data Symbol | Description |
|------------------|-------------|
| `TEST_FILE_PATH` | Path to the test audio file (e.g., JFK speech) |
| `TEST_ANSWER` | Expected transcription text |
| `TEST_WHISPER_MODEL` | Whisper model used for testing (e.g., "tiny") |

WER is calculated and asserted to be below 0.1 for all main transcription tests.

```python
def calculate_wer(answer, prediction):
    return jiwer.wer(answer, prediction)
```
Sources: [tests/test_transcription.py:62-84]()


## Running and Extending Tests

### Running Tests Locally

To run all tests:

```bash
python -m pytest -rs tests
```

To run a specific test file or function:

```bash
python -m pytest -rs tests/test_transcription.py
python -m pytest -rs tests/test_vad.py::test_vad
```
Sources: [tests/test_transcription.py](), [tests/test_vad.py]()

### Extending the Test Suite

- Add new test files or functions in `tests/`
- Use `run_asr_pipeline` for end-to-end pipeline tests
- Parameterize tests for all Whisper implementations
- Use `@pytest.mark.skipif` for GPU-dependent tests

Tests should validate both functional correctness and transcription accuracy.


## Test Data Management

The testing framework uses a consistent set of test data across different test components:

| Test Data | Description |
| --- | --- |
| `TEST_FILE_PATH` | Path to the test audio file (JFK speech) |
| `TEST_ANSWER` | Expected transcription text |
| `TEST_WHISPER_MODEL` | Whisper model used for testing (typically "tiny") |
| `TEST_PIPELINE_PARAMS` | Default pipeline parameters for testing |

Test data files are downloaded automatically if they don't exist, making the tests self-contained and reproducible.

Sources: [tests/test_transcription.py:19-21](), [backend/tests/test_backend_config.py:17-28]()

## Running Tests Locally

To run tests locally:

1. **Main Application Tests**:
   ```bash
   python -m pytest -rs tests
   ```

2. **Backend API Tests**:
   ```bash
   python -m pytest -rs backend/tests
   ```

Individual test files or test functions can also be run for more targeted testing:

```bash
# Run a specific test file
python -m pytest -rs tests/test_transcription.py

# Run a specific test function
python -m pytest -rs tests/test_vad.py::test_vad
```

Sources: [.github/workflows/ci.yml:42](), [.github/workflows/ci.yml:71]()

## Extending the Test Framework

When adding new features to the Whisper-WebUI project, extend the testing framework by:

1. Adding new test files or test functions in the appropriate directory
2. Leveraging existing test utilities like `run_asr_pipeline` when possible
3. Following the parametrized testing pattern to test multiple configurations
4. Using GPU-specific test skipping for tests that require GPU resources

Tests should validate both the functionality and accuracy of new features, ensuring they integrate well with the existing system.

---

