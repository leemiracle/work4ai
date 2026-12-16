<!-- source: DeepWiki mcp.deepwiki.com · repo debpalash/VoiceStudio · extra page Engine Catalog · fetched 2026-11-17 -->

# Engine Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-omnivoice-tts.yml](.github/workflows/build-omnivoice-tts.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [backend/engines/confucius4/__init__.py](backend/engines/confucius4/__init__.py)
- [backend/engines/confucius4/bootstrap.py](backend/engines/confucius4/bootstrap.py)
- [backend/engines/confucius4/main.py](backend/engines/confucius4/main.py)
- [backend/engines/cosyvoice_subprocess/__init__.py](backend/engines/cosyvoice_subprocess/__init__.py)
- [backend/engines/cosyvoice_subprocess/main.py](backend/engines/cosyvoice_subprocess/main.py)
- [backend/engines/cosyvoice_subprocess/requirements.txt](backend/engines/cosyvoice_subprocess/requirements.txt)
- [backend/engines/dots_tts/bootstrap.py](backend/engines/dots_tts/bootstrap.py)
- [backend/engines/dots_tts/install.py](backend/engines/dots_tts/install.py)
- [backend/engines/dots_tts/main.py](backend/engines/dots_tts/main.py)
- [backend/engines/moss_tts_nano_subprocess/__init__.py](backend/engines/moss_tts_nano_subprocess/__init__.py)
- [backend/engines/moss_tts_nano_subprocess/main.py](backend/engines/moss_tts_nano_subprocess/main.py)
- [backend/engines/moss_tts_v15/bootstrap.py](backend/engines/moss_tts_v15/bootstrap.py)
- [backend/engines/moss_tts_v15/main.py](backend/engines/moss_tts_v15/main.py)
- [backend/engines/omnivoice_gguf/README.md](backend/engines/omnivoice_gguf/README.md)
- [backend/engines/omnivoice_gguf/__init__.py](backend/engines/omnivoice_gguf/__init__.py)
- [backend/engines/omnivoice_gguf/hardware_probe.py](backend/engines/omnivoice_gguf/hardware_probe.py)
- [backend/engines/omnivoice_gguf/quant_map.json](backend/engines/omnivoice_gguf/quant_map.json)
- [backend/engines/pockettts/__init__.py](backend/engines/pockettts/__init__.py)
- [backend/engines/pockettts/main.py](backend/engines/pockettts/main.py)
- [backend/engines/voxcpm2_subprocess/__init__.py](backend/engines/voxcpm2_subprocess/__init__.py)
- [backend/engines/voxcpm2_subprocess/main.py](backend/engines/voxcpm2_subprocess/main.py)
- [backend/services/gpu_gateway.py](backend/services/gpu_gateway.py)
- [backend/services/outbound_http.py](backend/services/outbound_http.py)
- [bin/README.md](bin/README.md)
- [docs/adr/SPIKE-01-gguf-research.md](docs/adr/SPIKE-01-gguf-research.md)
- [docs/adr/SPIKE-01-gguf.md](docs/adr/SPIKE-01-gguf.md)
- [docs/engines/confucius4-tts.md](docs/engines/confucius4-tts.md)
- [docs/engines/cosyvoice.md](docs/engines/cosyvoice.md)
- [docs/engines/dots-tts.md](docs/engines/dots-tts.md)
- [docs/engines/gpt-sovits.md](docs/engines/gpt-sovits.md)
- [docs/engines/kittentts.md](docs/engines/kittentts.md)
- [docs/engines/mlx-audio.md](docs/engines/mlx-audio.md)
- [docs/engines/moss-tts-nano.md](docs/engines/moss-tts-nano.md)
- [docs/engines/moss-tts-v15.md](docs/engines/moss-tts-v15.md)
- [docs/engines/omnivoice-gguf.md](docs/engines/omnivoice-gguf.md)
- [docs/engines/pockettts.md](docs/engines/pockettts.md)
- [docs/engines/sherpa-onnx.md](docs/engines/sherpa-onnx.md)
- [docs/engines/supertonic3.md](docs/engines/supertonic3.md)
- [docs/engines/voxcpm2.md](docs/engines/voxcpm2.md)
- [docs/languages.md](docs/languages.md)
- [scripts/build-omnivoice-tts.sh](scripts/build-omnivoice-tts.sh)
- [scripts/smoke-cosyvoice-dependencies.py](scripts/smoke-cosyvoice-dependencies.py)
- [tests/backend/services/test_tts_backend_language_enforcement_2104.py](tests/backend/services/test_tts_backend_language_enforcement_2104.py)
- [tests/test_cloning_gate_model_dependent_2201.py](tests/test_cloning_gate_model_dependent_2201.py)
- [tests/test_confucius4_scaffold.py](tests/test_confucius4_scaffold.py)
- [tests/test_confucius4_sidecar.py](tests/test_confucius4_sidecar.py)
- [tests/test_cosyvoice_subprocess.py](tests/test_cosyvoice_subprocess.py)
- [tests/test_dots_constraints_path.py](tests/test_dots_constraints_path.py)
- [tests/test_dots_tts_accelerator_precision.py](tests/test_dots_tts_accelerator_precision.py)
- [tests/test_gguf_source_build_runtime_1348.py](tests/test_gguf_source_build_runtime_1348.py)
- [tests/test_gptsovits_endpoint_security.py](tests/test_gptsovits_endpoint_security.py)
- [tests/test_mlx_audio_instruct_1405.py](tests/test_mlx_audio_instruct_1405.py)
- [tests/test_mlx_audio_sample_rate.py](tests/test_mlx_audio_sample_rate.py)
- [tests/test_moss_tts_nano_subprocess.py](tests/test_moss_tts_nano_subprocess.py)
- [tests/test_moss_tts_v15.py](tests/test_moss_tts_v15.py)
- [tests/test_npu_memory.py](tests/test_npu_memory.py)
- [tests/test_pockettts_deferred.py](tests/test_pockettts_deferred.py)
- [tests/test_pockettts_sidecar.py](tests/test_pockettts_sidecar.py)
- [tests/test_profile_language_rejection_2156.py](tests/test_profile_language_rejection_2156.py)
- [tests/test_voxcpm2_subprocess.py](tests/test_voxcpm2_subprocess.py)

</details>



This section provides a detailed per-engine technical reference for the TTS engines integrated in VoiceStudio. Each engine is described with respect to its install paths, capabilities, implementation architecture, key classes/functions, data flow, and known gotchas. This is a LEAF page describing standalone engine modules without child pages. The goal is to give developers and advanced users a clear understanding of each engine's internal wiring, isolation strategy, and operational constraints.

---

## Overview

VoiceStudio supports a rich variety of text-to-speech engines, ranging from fully in-process backends to sandboxed subprocesses with isolated Python virtual environments (venvs), to external HTTP servers. Engines differ by model architectures, supported languages, cloning capabilities, hardware acceleration compatibility, and platform-specific nuances.

The engines catalogued here are:

- IndexTTS2
- CosyVoice (subprocess)
- VoxCPM2 (subprocess)
- MOSS-TTS (nano / v15) (subprocess)
- dots.tts (subprocess)
- Confucius4 (subprocess)
- PocketTTS (subprocess with gating)
- Supertonic3
- audio.cpp
- OmniVoice GGUF
- MLX Audio (Apple Silicon)
- KittenTTS
- GPT-SoVITS (external HTTP API)

---

## Design Patterns Across Engines

- **Subprocess Isolation:** Engines with heavy or version-conflicting dependencies run in separate Python subprocesses inside isolated venvs. These communicate with the main FastAPI backend using a length-prefixed JSON wire protocol over stdin/stdout, encapsulated by the `SubprocessBackend` adapter.
- **Venv Management:** Engines often require bespoke environment provisioning in dedicated directories, enabled by environment variables like `OMNIVOICE_<ENGINE>_DIR`. Bootstrapping installs dependencies on-demand.
- **Hardware Honesty:** Engines declare supported GPU backends (`cuda`, `rocm`, `cpu`, etc.) honestly. MPS (Apple Silicon GPU) support is often limited or unsupported.
- **Voice Cloning:** Most engines support zero-shot or few-shot voice cloning, typically requiring a reference audio clip and sometimes its transcript.
- **Language Support & Voice Design:** Engines support various languages; some provide voice design via text instruct strings.
- **Model Catalogue UI:** The Model Catalogue UI installs and enables engines with install hints referencing environment variables and versions; failed installs or platform incompatibilities are reflected in availability.

---

## 1. IndexTTS2  
*(Details not fully extracted here; commonly a subprocess-isolated engine similar to MOSS-TTS and dots.tts)*

---

## 2. CosyVoice (subprocess)

### Implementation

- Runs in its own subprocess with a dedicated venv under `backend/engines/cosyvoice_subprocess`.
- Uses `cosyvoice.cli.cosyvoice.AutoModel` for TTS inference.
- Communicates over JSON wire framing (length-prefixed frames).
- Supports multiple inference modes: instruct2, zero-shot cloning, cross-lingual, and style-finetuned (SFT).
- The sidecar accepts inputs including text, reference audio path, reference transcript, language, and various inference parameters.
- Voice design prompts and language tags are prefixed according to the upstream expectations.
- Uses a default 24 kHz sample rate.
- Supports optional model directory overrides via `OMNIVOICE_COSYVOICE_MODEL`.

### Key Code Entities

- `backend/engines/cosyvoice_subprocess/main.py`: sidecar entry and communication handler.
- Supports passing `ref_audio` and `ref_text` for improved voice cloning.
- Model loading paths resolved from the clone or env var `OMNIVOICE_COSYVOICE_DIR`.

### Gotchas

- The sidecar refuses requests with missing model folders, raising clear errors.
- Voice profiles require careful text and audio pairing for cloning.
- Uses upstream system prompt for instruct mode.
- Reference audio must be local file paths, no URLs.
- Venv dependencies are pinned and isolation avoids conflicts with main app.

---

## 3. VoxCPM2 (subprocess)

### Implementation

- Runs in a dedicated venv and subprocess in `backend/engines/voxcpm2_subprocess`.
- Implements a similar wire protocol as other subprocess isolation engines.
- Uses `voxcpm.VoxCPM.from_pretrained()` to load models.
- Parameters like `cfg_value`, `inference_timesteps`, and `max_len` are bounded before synthesis.
- Supports cloning by passing reference audio and optionally its transcript.
- Outputs 48 kHz audio by default.

### Key Code Entities

- `backend/engines/voxcpm2_subprocess/main.py`: sidecar runtime, synthesizes audio on demand.
- Logic for graceful retries on transient errors during model loading.
- Upper-bounds on generation parameters to avoid runaway resource use.

### Gotchas

- Reference audio must be local; URLs rejected.
- Supports strictly local cloning context.
- Checked timeout and retry handling on the receive side of the subprocess.
- Model directory override by environment variable `OMNIVOICE_VOXCPM2_DIR`.

---

## 4. MOSS-TTS (nano/v15) (subprocess)

### Implementation

- Runs isolated subprocess backend with dedicated Python environment under `backend/engines/moss_tts_v15`.
- Requires transformers version pinned to 5.0.0 (fixed via constraints).
- Supports CUDA, ROCm, XPU, NPU, and CPU hardware backends but no MPS.
- The sidecar lazy-loads the model; progress messages indicate stages.
- Sample rate: 24 kHz.
- Generation parameters transform duration seconds to token count (12.5 tokens/sec rate).
- Custom model source/repos can be overridden but only with locked SHA revisions and trusted code flags for safety.

### Key Code Entities

- `backend/engines/moss_tts_v15/main.py` contains sidecar logic, including model loading and dispatch.
- Environmental variables for model directories and revisions: `OMNIVOICE_MOSS_TTS_V15_*`.
- Uses a `SubprocessBackend` base for communication and orchestration.

### Gotchas

- Sidecar requires explicit installation and environment provisioning.
- Installation advice references `OMNIVOICE_MOSS_TTS_V15_DIR` and official docs.
- MPS GPU not claimed for compatibility; reported unavailable on Apple Silicon GPU.
- Handles retries and load failures gracefully, offering actionable error messages.

---

## 5. dots.tts (subprocess)

### Implementation

- Runs as a subprocess backend in an isolated Python venv (`backend/engines/dots_tts`).
- Uses an upstream 2B parameter autoregressive model covering 24 languages.
- Produces 48 kHz audio output.
- Requires CUDA GPUs or CPU fallback (no MPS support).
- Is opt-in and must be explicitly installed; large checkpoint (~9 GB).
- Conditioning on reference clip enables voice cloning; transcript recommended for best fidelity.
- Environment variable `OMNIVOICE_DOTS_TTS_DIR` points to the clone root.
- Has a multi-tiered priority venv resolution:
  1. User-provided clone venv (`${OMNIVOICE_DOTS_TTS_DIR}/.venv`)
  2. Official VoiceStudio-provided venv (`backend/engines/dots_tts/.venv`)
  3. Lazy bootstrap installs if no venv exists.

### Key Code Entities

- `backend/engines/dots_tts/main.py`: sidecar runtime.
- `backend/engines/dots_tts/bootstrap.py`: lazy provisioning and pip install helpers.
- Transmit `ref_audio` and `ref_text` for cloning.
- Supports overriding parameters like `num_step` for checkpoint-specific settings.
  
### Gotchas

- Requires system-level dependencies for Pynini (text normalization).
- Relative paths in config files require `cwd` adjustment.
- Unsupported platforms or missing dependencies cause unavailability with clear UI indication.
- Large checkpoint download may cause timeouts on slow networks; increase compute budgets as needed.

---

## 6. Confucius4 (subprocess)

### Implementation

- Runs completely independent subprocess venv isolated from parent and other engines.
- Uses the `confuciustts.cli.inference.ConfuciusTTS` upstream API.
- Protocol: length-prefixed JSON over stdin/stdout.
- Implements `ready → ping/pong → synthesize → progress/audio → shutdown` sequence.
- Supports 14 languages including Chinese, English, Japanese, Korean, and European languages.
- Clones voices zero-shot without transcript requirement.
- Outputs audio at 22050 Hz sample rate.
- Devices selected: prioritizes CUDA GPU, falls back to CPU. MPS explicitly rejected due to slow performance.

### Key Code Entities

- Sidecar is implemented in `backend/engines/confucius4/main.py`.
- Lazy imports `confuciustts` only on first request to keep parent start responsive.
- Locates config from `OMNIVOICE_CONFUCIUS4_CONFIG` or a default path inside the clone.
- Adjusts `cwd` and `sys.path` dynamically to upstream clone directories for seamless operation.
- Audio tensors converted to 16-bit PCM base64 for IPC.

### Gotchas

- Upstream is not pip-installable; clone must be on sys.path.
- MPS is supported by upstream but sidecar disables it due to poor speed.
- The engine is gated behind `OMNIVOICE_CONFUCIUS4_TTS_DIR` environment variable; inert otherwise.
- Large downloads (~5GB) triggered on first synthesis.
- CPU usage on Apple Silicon is very slow (~17× realtime).

### Diagram: Confucius4 Sidecar Data Flow

```mermaid
flowchart TB
    NL["Natural Language Request"] -->|Generate request (text, lang, ref audio)| Backend["FastAPI Backend"]
    Backend -->|Spawn subprocess (venv)| Sidecar["Confucius4 Sidecar\n(backend/engines/confucius4/main.py)"]
    Sidecar -->|Load Model (`ConfuciusTTS(config_path, device)`) | Model["ConfuciusTTS Model"]
    Sidecar -->|Generate audio tensor| Tensor["Audio Tensor"]
    Tensor -->|Convert to PCM Base64| PCM["PCM Base64 Audio"]
    Sidecar -->|Send framed JSON over stdout| Backend
    Backend -->|Stream audio frames| Electron["Electron Renderer"]
```

Sources: `backend/engines/confucius4/main.py:1-174`(), `tests/test_confucius4_sidecar.py`()

---

## 7. PocketTTS (subprocess with gating)

### Implementation

- Requires explicit license acceptance and user gating.
- Runs in isolated subprocess backend.
- Uses `pocket_tts` Python package (version 2.1.0), installed as an optional extra.
- Supports zero-shot cloning in multiple languages but warns Intel Macs are unsupported due to wheel availability.
- Communicates via the standard JSON length-prefixed wire protocol.
- Provides voice cloning by passing reference audio paths and language tags.
- Sample rate: typically 24 kHz.

### Key Code Entities

- `backend/engines/pockettts/main.py`: main backend class.
- License gating flags in the settings store.
- Checks platform compatibility (excludes Intel Mac).
- Uses subprocess isolation like other heavy models.

### Gotchas

- Access to gated model repo requires you to share contact info.
- Raises errors clearly prompting users to accept license.
- Intel Macs have no prebuilt PyTorch wheels; unsupported for now.
- Model weights downloaded only after gating accepted.
  
Sources: `tests/test_pockettts_deferred.py`()

---

## 8. Supertonic3

*(Detailed code not provided here; typically an in-process or subprocess engine with its own unique model and synthesis call flow.)*

---

## 9. audio.cpp

*(Low-level C++ audio manipulation utilities used for postprocessing, maybe outside the scope of TTS engine specifics.)*

---

## 10. OmniVoice GGUF

*(Details not fully specified; likely integration of the OmniVoice model using GGUF format. Uses the core `omnivoice` package.)*

---

## 11. MLX Audio (Apple Silicon only)

### Implementation

- Wraps multiple individual small TTS engines behind a single adapter.
- Apple Silicon-only, not shipped for Linux/Windows/Intel Macs.
- Models include Kokoro (multilingual), CSM (cloning), Qwen3-TTS (voice design), Dia (dialogue), etc.
- Installed via `pip install mlx-audio`.
- Sample rate: output is mostly 24 kHz mono; some models produce rates like 44.1 kHz internally but are resampled.
- Voice cloning only supported by the CSM model.

### Key Code Entities

- Uses `mlx-audio` namespace and APIs externally.
- Select model via `OMNIVOICE_MLX_AUDIO_MODEL` or curated keys.
- Enforces strict platform gating — availability false on non-Apple Silicon.
- Voice design available via Qwen3-TTS voice design model.

### Gotchas

- Non-Apple Silicon platforms show as unavailable in Model Catalogue with explanatory reasons.
- Cloning disabled unless CSM model selected.
- Language support varies per model; Kokoro supports about 8 languages.
- Silent refusal of cloning features on models other than CSM.

Source: `docs/engines/mlx-audio.md`()

---

## 12. KittenTTS

*(Not detailed in provided content.)*

---

## 13. GPT-SoVITS (external HTTP API)

### Implementation

- Unlike other engines, GPT-SoVITS runs as a standalone external HTTP API server, not inside VoiceStudio.
- VoiceStudio connects via HTTP interface (`OMNIVOICE_GPTSOVITS_URL`, default `http://127.0.0.1:9880`).
- Communicates by posting to `POST /tts` endpoint (api_v2 protocol).
- Supports zero-shot and few-shot cloning in Chinese, English, Japanese, Cantonese, Korean.
- Outputs 32 kHz mono audio.
- Requires a reference audio clip path and transcript for synthesis; these must be accessible to the GPT-SoVITS server.
- Supports multiple langs but limited to 5 official languages.
- Has network access gating; only loopback allowed unless trusted networks configured for remote servers.

### Key Code Entities

- Connected at the TTS backend level via `GPTSoVITSBackend`.
- Uses outbound HTTP facilities with endpoint verification and trusted CIDR filtering via `services.outbound_http`.
- Endpoint security rejects spoofed or non-origin URLs.
- Client constructs HTTP requests with fallback parameters for speed and language.
  
### Gotchas

- Remote server must be explicitly trusted via `OMNIVOICE_TRUSTED_NETWORKS`.
- Server must expose `/tts` endpoint and implement api_v2.
- Missing or unmatched reference clip or transcript reduces audio quality or causes failures.
- No voice design capabilities.
- Engine availability depends on HTTP probe success.
  
### Diagram: GPT-SoVITS Integration Flow

```mermaid
flowchart LR
    NLS["Natural Language Input"] -->|HTTP JSON POST /tts| Backend["GPTSoVITSBackend\n(FastAPI TTS Client)"]
    Backend -->|Outbound HTTP| GPTServer["GPT-SoVITS API Server\n(Independent Process)"]
    GPTServer --> Audio["Generated Audio Data\n(32 kHz Mono WAV)"]
    Audio --> Backend
    Backend --> Renderer["Electron / UI"]
```

### Diagram: Engine Name to Code Entity Mappings (Selected Engines)

```mermaid
graph TD
    IndexTTS2["IndexTTS2"]
    CosyVoice["CosyVoice Subprocess\n(backend/engines/cosyvoice_subprocess)"]
    VoxCPM2["VoxCPM2 Subprocess\n(backend/engines/voxcpm2_subprocess)"]
    MOSSNano["MOSS-TTS Nano Subprocess"]
    MOSSV15["MOSS-TTS v15 Subprocess\n(backend/engines/moss_tts_v15)"]
    DotsTTS["dots.tts Subprocess\n(backend/engines/dots_tts)"]
    Confucius4["Confucius4 Subprocess\n(backend/engines/confucius4)"]
    PocketTTS["PocketTTS Gated Subprocess\n(backend/engines/pockettts)"]
    Supertonic3["Supertonic3 Engine"]
    AudioCPP["audio.cpp Utilities"]
    OmniVoiceGGUF["OmniVoice GGUF\n(omnivoice/gguf)"]
    MLXAudio["MLX Audio Adapter\n(mlx-audio)"]
    KittenTTS["KittenTTS Engine"]
    GPTSoVITS["GPT-SoVITS External HTTP API"]

    IndexTTS2 --> |_code_| "services.tts_backend:IndexTTS2Backend"
    CosyVoice --> |main.py| "backend/engines/cosyvoice_subprocess/main.py"
    VoxCPM2 --> |main.py| "backend/engines/voxcpm2_subprocess/main.py"
    MOSSNano --> |bootstrap.py| "backend/engines/moss_tts_nano/bootstrap.py"
    MOSSV15 --> |main.py| "backend/engines/moss_tts_v15/main.py"
    DotsTTS --> |main.py| "backend/engines/dots_tts/main.py"
    Confucius4 --> |main.py| "backend/engines/confucius4/main.py"
    PocketTTS --> |main.py| "backend/engines/pockettts/main.py"
    Supertonic3 --> |main.py| (not shown)
    AudioCPP --> |audio.cpp source| (native/audio.cpp)
    OmniVoiceGGUF --> |gguf runtime| ("bin/omnivoice-gguf")
    MLXAudio --> |adapter| (mlx-audio Python package)
    KittenTTS --> |not specified|
    GPTSoVITS --> |client in TTS backend| "services.tts_backend:GPTSoVITSBackend"

```


---

# Summary Table of Engine Paths and Key Capabilities

| Engine       | Install Path / Env Var                         | Sample Rate (Hz) | Language Support         | Cloning Support               | Isolation         | Notable Notes / Gotchas                                        |
|--------------|------------------------------------------------|------------------|--------------------------|------------------------------|-------------------|---------------------------------------------------------------|
| IndexTTS2    | (Not detailed)                                | ~24k             | Multi language           | Yes                          | Subprocess?       | Similar isolation to MOSS-TTS and dots.tts                    |
| CosyVoice    | `backend/engines/cosyvoice_subprocess`, `OMNIVOICE_COSYVOICE_DIR` | 24000            | Multi (varies)           | Yes (ref audio + text)        | Subprocess        | Upstream system prompt prefixed; supports multiple modes      |
| VoxCPM2      | `backend/engines/voxcpm2_subprocess`, `OMNIVOICE_VOXCPM2_DIR`    | 48000            | Multi                    | Yes                          | Subprocess        | Strict bounds on generation parameters; no URL ref audio      |
| MOSS-TTS-v15 | `backend/engines/moss_tts_v15`, `OMNIVOICE_MOSS_TTS_V15_DIR`    | 24000            | Multi                    | Yes                          | Subprocess        | No MPS support; strict pinning; trusted remote code required  |
| dots.tts     | `backend/engines/dots_tts`, `OMNIVOICE_DOTS_TTS_DIR`            | 48000            | 24 languages             | Yes (clip + transcript)       | Subprocess        | Requires OpenFst for text normalization; large checkpoint      |
| Confucius4   | `backend/engines/confucius4`, `OMNIVOICE_CONFUCIUS4_TTS_DIR`    | 22050            | 14 languages             | Unconstrained zero-shot       | Subprocess        | No pip install; clone added to sys.path; MPS slower than CPU   |
| PocketTTS    | `backend/engines/pockettts`                      | 24000            | Multi                    | Yes                          | Subprocess (+ gating) | License gating, no Intel Mac support                        |
| Supertonic3  | (Not detailed)                                   | (Not detailed)    | (Not detailed)           | (Not detailed)                | (Unknown)         |                                                               |
| audio.cpp    | `native/audio.cpp`                               | N/A              | N/A                      | N/A                          | (N/A)             | Low-level audio utilities                                    |
| OmniVoice GGUF | `bin/omnivoice-gguf`                         | (varies)         | Multi                    | Yes                          | (varies)          | GGUF format runtime                                          |
| MLX Audio    | Python package `mlx-audio`                       | 24000 (mostly)   | Varies per model         | Yes (CSM model only)          | In-process (Apple Silicon only) | Platform gated, strict on unsupported languages           |
| KittenTTS    | (Unknown)                                       | (Unknown)         | (Unknown)                 | (Unknown)                    | (Unknown)          |                                                               |
| GPT-SoVITS   | External HTTP server                              | 32000            | 5 official langs         | Yes (server-side)             | External API        | Requires local or trusted network, reference clip access      |

Sources: various `backend/engines/*` main.py and bootstrap files, `docs/engines/*.md`, tests/, and CI workflows.

---

# References

- Isolation and subprocess wire protocol for engines detailed in `backend/engines/confucius4/main.py:1-174`(), `backend/engines/voxcpm2_subprocess/main.py`(), and `backend/engines/cosyvoice_subprocess/main.py`().
- GPT-SoVITS is an external 3rd-party HTTP server integrated via `services.tts_backend` and secured by `services.outbound_http`.
- MLX Audio is Apple Silicon only integration, wrapping many smaller engines behind a single adapter.
- PocketTTS requires license acceptance, guarded by runtime checks in `backend/engines/pockettts`.
- MOSS-TTS v15 and dots.tts are subprocess-isolated due to transformer version conflicts with main app.

---

This Engine Catalog page should serve as a detailed technical guide for developers working to understand, configure, or extend the TTS engines available in VoiceStudio. For detailed usage, installation, and troubleshooting, consult the respective engine-specific markdown in `docs/engines/` and the installation guides.

---

