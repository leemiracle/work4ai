<!-- source: DeepWiki mcp.deepwiki.com · repo debpalash/VoiceStudio · page 12 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [backend/api/routers/generation.py](backend/api/routers/generation.py)
- [backend/core/archetypes.py](backend/core/archetypes.py)
- [backend/core/error_journal.py](backend/core/error_journal.py)
- [backend/core/failure.py](backend/core/failure.py)
- [backend/main.py](backend/main.py)
- [backend/services/model_manager.py](backend/services/model_manager.py)
- [backend/services/tts_backend.py](backend/services/tts_backend.py)
- [backend/tests/test_archetypes.py](backend/tests/test_archetypes.py)
- [docs/engines/openai-compatible-asr.md](docs/engines/openai-compatible-asr.md)
- [docs/features.yaml](docs/features.yaml)
- [docs/install/troubleshooting.md](docs/install/troubleshooting.md)
- [docs/superpowers/specs/2026-05-31-voice-gallery-design.md](docs/superpowers/specs/2026-05-31-voice-gallery-design.md)
- [notebooks/OmniVoice_Studio_Colab.ipynb](notebooks/OmniVoice_Studio_Colab.ipynb)
- [tests/test_asr_openai_compat_877.py](tests/test_asr_openai_compat_877.py)
- [tests/test_colab_asr_setup.py](tests/test_colab_asr_setup.py)
- [tests/test_cold_load_exclusion_2394.py](tests/test_cold_load_exclusion_2394.py)
- [tests/test_engines.py](tests/test_engines.py)
- [tests/test_failure_classify.py](tests/test_failure_classify.py)
- [tests/test_generation_audio_guard.py](tests/test_generation_audio_guard.py)
- [tests/test_host_memory_failure_2462.py](tests/test_host_memory_failure_2462.py)
- [tests/test_model_load_extends_generate_budget.py](tests/test_model_load_extends_generate_budget.py)
- [tests/test_no_hardcoded_cjk.py](tests/test_no_hardcoded_cjk.py)

</details>



This page defines the core technical domain, architectural terms, and codebase-specific concepts used within VoiceStudio. It serves as a detailed reference to understand how high-level features map to internal implementations, including engines, sidecars, dub jobs, spans, archetypes, instruct strings, GPU pool, worker protocol, failure classes, and more.

---

## 1. Core Architecture Terms

### Sidecar Engines
VoiceStudio uses a **sidecar architecture** where TTS or ASR engines that require isolation or have native dependencies run as separate subprocesses ("sidecars") supervised by the FastAPI backend. This prevents a native crash or hang in one engine from taking down the whole system.

- Sidecars run in isolated Python virtual environments, often provisioned via `sidecar_install.py` which creates venvs, manages weights, and persists state for each engine [backend/services/model_manager.py:1-152](), [backend/services/tts_backend.py:1-162]().

- Engines like OmniVoice can run in-process or as sidecars. Sidecars communicate with the backend via JSON-based wire protocols over local sockets or stdio.

---

### GPU Pool (_ResilientGpuPool)
A specialized thread pool that controls concurrent GPU TTS tasks safely by budgeting ~5GB VRAM per job to avoid illegal memory access and CUDA crashes. This VRAM-aware admission control serializes tasks when VRAM is insufficient.

- Configured to limit up to 4 simultaneous workers, with dynamic self-healing and timeout detection [backend/services/model_manager.py:97-151]().
- Jobs submitted to the GPU pool execute synthesizer calls guarded to catch bare `StopIteration` exceptions, translating silent hangs into reconstructible errors [backend/services/model_manager.py:112-146]().

---

### Worker Protocol & Remote GPU Workers
- The **worker protocol** uses gRPC for communication between the backend and remote GPU workers, managing routing, TLS, key management, capacity, and scheduling [docs/feature-catalog.md:52]().

- The remote workers support execution, artifact upload, voice conversion, and migration of jobs transparently across machines [backend/worker: omitted here but referenced in docs/feature-catalog.md]()

---

### Dub Jobs & Spans

- A **dub job** represents a single dubbing task that converts a source video/audio into a new language's voiced-over audio track. It includes ingestion, transcription, translation, segment generation, and export [docs/feature-catalog.md: various dubbing routes].

- **Spans** represent atomic time-aligned text regions within dubbing or audiobook segments, often linked to speaker diarization or voice profile bindings [docs/feature-catalog.md:5.1]()

---

### Archetypes
- Archetypes are predefined voice templates or personas based on the voice-design taxonomy. They serve as the base for voice design and cloning, available via `/archetypes` API and the Voice Gallery UI [docs/feature-catalog.md:4.4](), [backend/core/archetypes.py: omitted].

---

### Instruct Strings & Voice Design States
- **Instruct strings** encode a voice description for the OmniVoice backend. They drive zero-shot cloning or voice design by specifying parameters like age, gender, style, and tone [backend/api/routers/generation.py:38-46](), [backend/services/tts_backend.py:1-62]()

- **VD States** (voice design states) are serialized models or parameter sets capturing voice design information.

---

## 2. TTS Engine Adapter Layer

- `TTSBackend` (Abstract Base Class) defines the interface for all TTS engines. Implementations include:

  - `OmniVoiceBackend`: Wraps the default OmniVoice synthesis model, supporting cloning and design modes with a 24 kHz sample rate [backend/services/tts_backend.py:10-160]().

  - `VoxCPM2Backend`: A placeholder engine that is disabled until user installs proper dependencies [tests/test_engines.py:30-50]().

  - Others include `MossTTSNanoBackend`, `KittenTTSBackend`, `MLXAudioBackend`.

- Callers should use `get_active_tts_backend()` to obtain the configured engine instead of importing engine classes directly [backend/services/tts_backend.py:1-162]().

- Engines expose `generate(text, voice_profile)` methods returning a 1-channel audio tensor.

---

## 3. GPU Pool and Job Execution

A VoiceStudio TTS generation request passes through these stages:

```mermaid
flowchart TD
  FE["Frontend / Renderer (Electron)"]
  BE["FastAPI Backend (generation.py)"]
  GPU["_ResilientGpuPool (model_manager.py)"]
  TTS["TTSBackend (tts_backend.py)"]
  HW["GPU Device (CUDA/MPS)"]

  FE -->|POST /generate| BE
  BE -->|run_on_gpu_pool_guarded()| GPU
  GPU -->|calls generate()| TTS
  TTS -->|uses PyTorch and GPU| HW
  GPU -->|returns audio tensor| BE
  BE -->|send WAV bytes| FE
```

- `run_on_gpu_pool_guarded()` wraps execution to guard against silent `StopIteration` errors from engines that use generators internally, preventing app hangs [backend/services/model_manager.py:135-146]().

- The GPU pool tracks VRAM usage and serializes jobs to prevent crashes on GPUs with limited memory (~5GB per job) [backend/services/model_manager.py:97-113]().

---

## 4. Failure Classification & Diagnostics

- Failures across the pipeline return structured, sanitized failure objects with guaranteed non-empty explanations, sanitized to remove tokens, keys, and home directory paths [backend/core/failure.py:1-135]()

- There are error "classes" identified by code strings like `GPU_OOM`, `NO_AUDIO_TRACK`, `MODEL_NOT_INSTALLED`, which map to user-visible hints in the UI [backend/core/failure.py:112-125]().

- Examples:

  - `NoAudioTrackError`: Raised if media input has no audio stream, e.g. silent videos [backend/core/failure.py:64-73]().

  - `InvalidMediaFileError`: Indicates corrupted or incomplete media preventing extraction [backend/core/failure.py:80-88]().

- The error classifier distinguishes OOM from network failures or missing files, ensuring proper user remediation [tests/test_generation_audio_guard.py:1-173]().

---

## 5. Additional Domain Terms

| Term                  | Description                                                                                                              | Code Reference                                    |
|-----------------------|--------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------|
| **Span**              | Time-aligned chunk of text in dubbing/audiobook pipelines, often linked to speaker diarization or voice tokens.          | longform_import.py, dub routes                    |
| **Voice Profile**     | A user-defined or cloned voice with associated metadata encoded as instruct strings and voice design states.             | generation.py:34-46, voice_profiles DB table     |
| **Archetype**          | Pre-generated voice design profile template, exposed via `/archetypes` API for user selection and modification.          | core/archetypes.py                                |
| **Instruct String**    | Text-based descriptor used to condition TTS engines to produce a certain voice style or identity.                         | omnivoice/utils/voice_design.py                   |
| **Worker**             | A remote or local computational node that executes TTS or ASR jobs, supports a capacity, deadlines, and failure reporting.| backend/worker/ (gRPC protocol)                   |
| **GPU Pool Slot**      | A reservation of VRAM for a GPU TTS job to prevent overcommit on a multijob GPU.                                           | services/model_manager.py:85-110                  |
| **Failure Class**      | Error code representing common failure causes with standardized remediation hints.                                        | core/failure.py:10-135                             |

---

## 6. Entity Mapping: Natural Language Terms to Code

### Voice Synthesis Components to Code Entities

```mermaid
graph TD
  VoiceProfile["Voice Profile (voice_profiles DB table)"]
  VDState["Voice Design State (vd_states, instruct strings)"]
  Archetype["Archetypes (core/archetypes.py)"]
  TTSBackend["TTS Backend (abstract base, services/tts_backend.py)"]
  GpuPool["GPU Pool (_ResilientGpuPool, model_manager.py)"]
  GenerateAPI["Generation API (generation.py)"]
  Failures["Failure classes (core/failure.py)"]

  "GenerateAPI" --> "GpuPool"
  "GenerateAPI" --> "TTSBackend"
  "TTSBackend" --> "VoiceProfile"
  "VoiceProfile" --> "VDState"
  "VoiceProfile" --> "Archetype"
  "GenerateAPI" --> "Failures"
```

### Worker & Remote Compute Components

```mermaid
graph TD
  Backend["FastAPI backend (backend/main.py)"]
  WorkerPool["Worker Pool (backend/worker with gRPC)"]
  RemoteWorker["Remote GPU Worker (gRPC worker_v1)"]
  Sidecar["Engine Sidecar Process"]
  TTSBackend["TTS Backend Adapter (services/tts_backend.py)"]
  
  Backend --> WorkerPool
  WorkerPool --> RemoteWorker
  Backend --> Sidecar
  Sidecar --> TTSBackend
```

---

# Summary

This glossary documents key domain concepts and their concrete implementations in the VoiceStudio codebase. The system balances modularity (sidecar engines, worker pool), robustness (failure classification), and flexibility (voice profiles, archetypes, instruct strings). The GPU pool and worker infrastructure ensure stable and scalable synthesis across a range of hardware setups.

---

## Sources

- [backend/services/model_manager.py:1-152]()
- [backend/services/tts_backend.py:1-162]()
- [backend/api/routers/generation.py:20-181]()
- [backend/core/failure.py:1-135]()
- [tests/test_generation_audio_guard.py:1-173]()
- [docs/features.yaml:1-100]()
- [CHANGELOG.md:11-64]()
- [README.md:1-137]()