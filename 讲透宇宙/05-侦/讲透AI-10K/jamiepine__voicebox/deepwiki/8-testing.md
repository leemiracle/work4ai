<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 8 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md)
- [backend/tests/README.md](backend/tests/README.md)
- [backend/tests/__init__.py](backend/tests/__init__.py)
- [backend/tests/test_qwen_download.py](backend/tests/test_qwen_download.py)
- [backend/tests/test_whisper_download.py](backend/tests/test_whisper_download.py)
- [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)
- [docs/content/docs/overview/troubleshooting.mdx](docs/content/docs/overview/troubleshooting.mdx)

</details>



The Voicebox testing strategy is designed to ensure stability across a complex stack involving a FastAPI backend, ML model inference, and a Tauri-based desktop frontend. Testing is divided into lightweight unit tests for core utilities and heavyweight End-to-End (E2E) tests that validate model generation against frozen binaries.

## Backend Unit and Integration Tests

The backend test suite focuses on isolating and validating critical logic within the Python layer without necessarily requiring full GPU hardware. These tests cover audio processing, security configurations, and task management.

Key test areas include:
*   **Audio Preprocessing**: Validating `preprocess_reference_audio` and `validate_and_load_reference_audio` to ensure uploaded voice samples are normalized, DC-offset is removed, and silence is trimmed correctly [backend/utils/audio.py:56-112]().
*   **CORS Security**: Ensuring the `CORSMiddleware` correctly restricts origins to local development ports and authorized Tauri schemes, while respecting the `VOICEBOX_CORS_ORIGINS` environment variable [backend/main.py:112-134]().
*   **Progress Tracking**: Specialized tests for `MLXTTSBackend` and `HFProgressTracker` to verify that SSE (Server-Sent Events) correctly report download progress by patching `tqdm` before model imports [backend/tests/test_qwen_download.py:1-15]().
*   **Task Management**: Scripts allow developers to inspect the internal state of the `TaskManager` and `ProgressManager` during complex operations, such as task cancellation [backend/tests/README.md:43-50]().
*   **ROCm/AMD Detection**: Validation of AMD GPU detection and the activation of ROCm-specific backends for Windows and Linux [backend/tests/test_rocm_backends.py:1-20]().

For details, see [Backend Unit and Integration Tests](#8.1).

### Audio Processing Validation
| Test Function | Target Logic | Verification |
|---|---|---|
| `test_peak_cap_scales_hot_input` | `preprocess_reference_audio` | Caps audio at 0.95 peak [backend/tests/test_audio_preprocess.py:32-35](). |
| `test_dc_offset_removed` | `preprocess_reference_audio` | Ensures mean amplitude is near zero [backend/tests/test_audio_preprocess.py:44-47](). |
| `test_validate_rejects_too_short` | `validate_and_load_reference_audio` | Rejects samples < 0.5s [backend/tests/test_audio_preprocess.py:100-109](). |

**Sources:** [backend/tests/test_audio_preprocess.py:1-113](), [backend/tests/README.md:1-59](), [backend/tests/test_qwen_download.py:1-92](), [backend/utils/audio.py:56-112]().

## E2E Model Tests

E2E tests are the most critical part of the Voicebox quality assurance pipeline. They exercise the full generation stack—from the FastAPI REST layer down to the model weights—using the actual frozen PyInstaller binaries that users run.

The `test_all_models_e2e.py` script executes a comprehensive matrix of generation runs [backend/tests/E2E_MODEL_TEST_DESIGN.md:7-22](). It covers:
*   **Engine Variety**: Testing `qwen`, `qwen_custom_voice`, `luxtts`, `chatterbox`, `chatterbox_turbo`, `tada`, and `kokoro` [backend/tests/test_all_models_e2e.py:54-65]().
*   **Profile Types**: Validating both `cloned` (requiring reference audio) and `preset` voice profiles [backend/tests/E2E_MODEL_TEST_DESIGN.md:24-27]().
*   **Binary Lifecycle**: The test script can auto-detect or build the server binary using `build_binary.py`, launch it with a temporary data directory, and monitor its health via the `/health` endpoint [backend/tests/test_all_models_e2e.py:94-156]().

For details, see [E2E Model Tests](#8.2).

### E2E Test Workflow
The following diagram illustrates how the E2E test script interacts with the system entities.

```mermaid
graph TD
    subgraph "TestRunner"
        A["test_all_models_e2e.py"] --> B["find_binary()"]
        B --> C["ServerProcess.start()"]
        C --> D["POST /profiles"]
        D --> E["POST /generate"]
    end

    subgraph "SUT (voicebox-server)"
        C -- "Spawn" --> F["voicebox-server"]
        F --> G["app.py (FastAPI)"]
        G --> H["TTSBackend Protocol"]
    end

    subgraph "Data & Models"
        D -- "Uses" --> I["reference_voice.wav"]
        H -- "Loads" --> J["HuggingFace Hub"]
    end

    E -- "Monitor" --> K["SSE /status"]
    K -- "Result" --> L["results/e2e-report.json"]
```
**Sources:** [backend/tests/test_all_models_e2e.py:1-198](), [backend/tests/E2E_MODEL_TEST_DESIGN.md:1-131]().

## Test Infrastructure

The testing environment relies on specific fixtures and directory structures to manage artifacts and logs.

*   **Test Fixtures**: The `backend/tests/fixtures/` directory must contain a `reference_voice.wav` and `reference_voice.txt` for cloning tests [backend/tests/fixtures/README.md:1-8]().
*   **Results Tracking**: E2E runs generate both JSON and Markdown reports in `backend/tests/results/`, including server log tails for failed runs [backend/tests/E2E_MODEL_TEST_DESIGN.md:132-171]().
*   **CI Integration**: The test design is optimized for CI, exiting with non-zero codes on any model failure and using a watchdog (`--parent-pid`) to ensure backend processes do not leak if the test runner crashes [backend/tests/E2E_MODEL_TEST_DESIGN.md:58-69]().

### Test Entity Mapping
This diagram bridges the high-level test concepts to the specific code entities responsible for them.

```mermaid
classDiagram
    class E2ETestSuite {
        +MATRIX list~MatrixRow~
        +find_binary()
        +build_binary()
    }
    class ServerProcess {
        +proc Popen
        +log_path Path
        +start()
        +stop()
        +log_tail()
    }
    class AudioUtilities {
        +preprocess_reference_audio()
        +validate_and_load_reference_audio()
    }
    class ModelResult {
        +status str
        +generation_id str
        +server_log_tail list
    }

    E2ETestSuite --> ServerProcess : "manages"
    E2ETestSuite --> ModelResult : "produces"
    AudioUtilities ..> E2ETestSuite : "prepares fixtures"
```

**Sources:** [backend/tests/test_all_models_e2e.py:45-121](), [backend/tests/fixtures/README.md:1-17](), [backend/tests/E2E_MODEL_TEST_DESIGN.md:132-158]().

---

