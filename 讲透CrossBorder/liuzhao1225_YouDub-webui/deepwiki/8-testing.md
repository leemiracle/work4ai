<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 8 Testing · fetched 2026-11-17 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app/adapters/ffmpeg.py](backend/app/adapters/ffmpeg.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/test_ffmpeg.py](backend/tests/test_ffmpeg.py)
- [backend/tests/test_pipeline.py](backend/tests/test_pipeline.py)
- [backend/tests/test_settings_and_api.py](backend/tests/test_settings_and_api.py)
- [backend/tests/test_worker.py](backend/tests/test_worker.py)
- [requirements-pytorch-cu128.txt](requirements-pytorch-cu128.txt)

</details>



The YouDub-webui test infrastructure is built on `pytest` and focuses on verifying the task lifecycle, pipeline orchestration, API security, and the robustness of media processing adapters. Tests utilize a combination of unit tests with extensive mocking and integration tests that exercise the FastAPI backend and SQLite database.

## Test Infrastructure and Setup

The testing environment is configured via `backend/tests/conftest.py`. It ensures that all tests run in a predictable environment, specifically forcing the compute device to CPU to avoid dependency on GPU hardware during CI/CD or local testing.

```mermaid
graph TD
    subgraph "Test Setup"
        A["pytest"] --> B["conftest.py"]
        B --> C["sys.path.insert(ROOT)"]
        B --> D["default_test_device fixture"]
    end

    subgraph "Test Execution"
        E["test_settings_and_api.py"]
        F["test_pipeline.py"]
        G["test_ffmpeg.py"]
        H["test_worker.py"]
    end

    D -->|"monkeypatch DEVICE=cpu"| E
    D -->|"monkeypatch DEVICE=cpu"| F
    D -->|"monkeypatch DEVICE=cpu"| G
    D -->|"monkeypatch DEVICE=cpu"| H
```

Sources: [backend/tests/conftest.py:1-17]()

## API and Settings Testing

The `backend/tests/test_settings_and_api.py` module verifies the FastAPI endpoints and database persistence. A key pattern used here is `configure_tmp_runtime`, which redirects the database path, workfolders, and log directories to a temporary path provided by `pytest`'s `tmp_path` fixture.

### Key Test Cases

| Test Function | Target Logic | Verification |
| :--- | :--- | :--- |
| `test_openai_key_is_masked` | `database.get_openai_settings` | Ensures API keys are returned as `********` to the frontend [backend/tests/test_settings_and_api.py:29-41](). |
| `test_masked_openai_key_is_not_saved_back` | `database.save_openai_settings` | Ensures that sending a masked key back to the API does not overwrite the real key in the DB [backend/tests/test_settings_and_api.py:43-62](). |
| `test_task_id_is_video_id_and_dedupes` | `main.create_task` | Validates that YouTube URLs are parsed for IDs and duplicate submissions do not create new tasks [backend/tests/test_settings_and_api.py:131-146](). |
| `test_delete_task_removes_session_log` | `database.delete_task` | Verifies that deleting a task cleans up the filesystem (logs and session folders) [backend/tests/test_settings_and_api.py:192-205](). |

Sources: [backend/tests/test_settings_and_api.py:13-27](), [backend/tests/test_settings_and_api.py:29-160]()

## Pipeline Orchestration Testing

Pipeline tests in `backend/tests/test_pipeline.py` verify the `PipelineRunner` state machine. These tests use `monkeypatch` to mock the heavy lifting stages (ASR, TTS, etc.) while testing the logic for stage progression, failure handling, and resuming from cache.

### Pipeline State Transitions

```mermaid
stateDiagram-v2
    [*] --> test_pipeline_marks_all_stages_succeeded
    test_pipeline_marks_all_stages_succeeded --> Succeeded: All _noop_stage calls finish
    
    [*] --> test_pipeline_fails_when_succeeded_stage_cache_is_missing
    test_pipeline_fails_when_succeeded_stage_cache_is_missing --> Failed: Artifact check fails

    [*] --> test_pipeline_failure_stops_following_stages
    test_pipeline_failure_stops_following_stages --> Failed: RuntimeError in _asr
```

### Resume Logic Verification
The function `test_pipeline_skips_already_succeeded_stages` verifies that if a task is resumed, the `PipelineRunner` checks `database.update_stage` status and skips stages that are already marked `succeeded`, provided the `PipelineArtifacts` (like `video_source.mp4`) exist on disk [backend/tests/test_pipeline.py:61-124]().

Sources: [backend/tests/test_pipeline.py:38-173]()

## Media Adapter Testing (FFmpeg)

The `backend/tests/test_ffmpeg.py` module focuses on the complex logic of subtitle generation and video synthesis.

### Subtitle Splitting and Styling
The tests verify that `split_subtitle_text` correctly handles punctuation and "protected" characters (like Chinese quotes `《》`) to prevent awkward line breaks in the middle of titles [backend/tests/test_ffmpeg.py:161-167]().

### Video Orientation Logic
The `test_video_orientation_uses_height_greater_than_width` test mocks `ffprobe` output to ensure the system correctly identifies "portrait" vs "landscape" videos, which triggers different font sizes and vertical margins in the final render [backend/tests/test_ffmpeg.py:10-17]().

| Orientation | Font Size (zh) | MarginV | Source Code Reference |
| :--- | :--- | :--- | :--- |
| Portrait | 12 | 70 | [backend/app/adapters/ffmpeg.py:25]() |
| Landscape | 24 | 5 | [backend/app/adapters/ffmpeg.py:25]() |

Sources: [backend/app/adapters/ffmpeg.py:10-40](), [backend/tests/test_ffmpeg.py:28-54]()

## Worker Thread Testing

The `backend/tests/test_worker.py` module ensures the background task queue correctly picks up tasks. It verifies that the worker:
1. Scans the database for existing `pending` tasks on startup [backend/tests/test_worker.py:11-13]().
2. Correcty processes new tasks added via the `enqueue` function while the worker is running [backend/tests/test_worker.py:26-30]().

The test uses a `threading.Event` to synchronize the test runner with the background worker thread [backend/tests/test_worker.py:17-28]().

Sources: [backend/tests/test_worker.py:1-31]()

---

