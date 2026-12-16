<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · extra page Mixing, DRC, Pacing and Observability · fetched 2026-11-16 -->

# Mixing, DRC, Pacing and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GENESIS_AUDIO_FIDELITY.md](GENESIS_AUDIO_FIDELITY.md)
- [runner/audio/observability.c](runner/audio/observability.c)
- [runner/audio/observability.h](runner/audio/observability.h)
- [runner/frame_pacer.h](runner/frame_pacer.h)
- [runner/host_timing.h](runner/host_timing.h)
- [runner/recomp_audio_drc.h](runner/recomp_audio_drc.h)
- [tests/runtime/audio_drc_test.c](tests/runtime/audio_drc_test.c)
- [tests/runtime/frame_pacer_test.c](tests/runtime/frame_pacer_test.c)
- [tools/frame_wram_diff.py](tools/frame_wram_diff.py)
- [tools/host-stall-observer/CMakeLists.txt](tools/host-stall-observer/CMakeLists.txt)
- [tools/host-stall-observer/README.md](tools/host-stall-observer/README.md)
- [tools/host-stall-observer/fixture.c](tools/host-stall-observer/fixture.c)
- [tools/host-stall-observer/observe.c](tools/host-stall-observer/observe.c)
- [tools/ring_window_dump.py](tools/ring_window_dump.py)

</details>



## Purpose and Scope

This section covers the subsystems responsible for bridging guest emulation rates to host hardware: the clock-domain audio bridge with Dynamic Range Compression (DRC), host presentation frame pacing, audio observability ("boop" detection), and chip-level tracing tools. Because the runner operates as video-master and audio-slaved, audio samples produced at guest clock rates must be resampled and paced smoothly to match the host audio callback without crackling or dropping frames.

---

## 1. Audio Clock-Domain Bridge and DRC

The audio clock-domain bridge is implemented in `runner/recomp_audio_drc.h` [runner/recomp_audio_drc.h:1-128](). It provides a persistent band-limited polyphase windowed-sinc fractional resampler driven by a proportional (P-only) normalized-fill controller. It solves clock drift between the emulation thread (producer) and the host audio callback thread (consumer) without dropping samples or causing audible clicks.

```mermaid
graph TD
    subgraph "Producer Thread (Emulator)"
        A["rab_push"] --> B["SPSC Ring Buffer"]
    end
    subgraph "Bridge Controller & Resampler"
        B --> C["rab_pull"]
        C --> D["Polyphase Windowed-Sinc Resampler"]
        D --> E["P-Only Fill Controller"]
        E -->|"-= +/-0.5% Ratio Nudge"| D
    end
    subgraph "Consumer Thread (Host Audio)"
        C --> F["Host Audio Callback Output"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Audio clock-domain bridge data flow mapping Natural Language Space concepts to `rab_bridge` and `rab_push`/`rab_pull` functions.*

Sources: `runner/recomp_audio_drc.h` [runner/recomp_audio_drc.h:1-128]()

The configuration and control parameters are held in `rab_config` [runner/recomp_audio_drc.h:36-61](), while operational metrics and stats (such as `underrun_events` and `overflow_drops`) are tracked via `rab_stats` [runner/recomp_audio_drc.h:63-72](). The core bridge state structure `rab_bridge` manages the ring buffers, coefficients, and tracking cursors [runner/recomp_audio_drc.h:74-103]().

Sources: `runner/recomp_audio_drc.h` [runner/recomp_audio_drc.h:36-103]()

---

## 2. Frame Pacing Mechanics

Host presentation deadlines are managed independently of guest cycles using `FramePacer` in `runner/frame_pacer.h` [runner/frame_pacer.h:1-52](). It uses fractional accumulator steps to ensure NTSC timing (e.g., $60 / 1.001$ FPS) does not accumulate truncation error over millions of frames [tests/runtime/frame_pacer_test.c:8-22]().

```mermaid
graph TD
    subgraph "Host Presentation Pacing"
        FP["FramePacer struct"] -->|frame_pacer_init| NI["Initialize period & fraction"]
        NI --> DL["frame_pacer_deadline"]
        DL -->|Check active & drift| TC["Calculate Next Target Tick"]
        TC -->|Accumulate remainder| RA["Update Fractional Remainder"]
        RA -->|Return deadline| HP["Host Presentation"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Frame pacing workflow demonstrating deadline computation and fractional remainder adjustments.*

Sources: `runner/frame_pacer.h` [runner/frame_pacer.h:8-50](), `tests/runtime/frame_pacer_test.c` [tests/runtime/frame_pacer_test.c:8-22]()

The pacer resets cleanly upon entering or leaving turbo mode, preventing bursts of overdue frames after a stall [tests/runtime/frame_pacer_test.c:29-37]().

Sources: `runner/frame_pacer.h` [runner/frame_pacer.h:26-50](), `tests/runtime/frame_pacer_test.c` [tests/runtime/frame_pacer_test.c:29-37]()

---

## 3. Audio Observability and Transient Detector

Audio output inspection and transient detection are handled by `runner/audio/observability.h` [runner/audio/observability.h:1-45]() and `runner/audio/observability.c` [runner/audio/observability.c:1-175](). This subsystem tracks sample-to-sample derivative statistics (`|d/dt|`) per wall frame to flag potential clicks, pops, or audio "boops".

```mermaid
graph TD
    subgraph "Audio Observability Pipeline"
        FM["audio_obs_ingest_fm"] --> AC["Accumulate Peak & Sum Sq Delta"]
        PSG["audio_obs_ingest_psg"] --> AC
        AC --> TF["audio_obs_tick_frame"]
        TF --> RM["Compute Rolling Median (OBS_BASELINE_WIN)"]
        RM --> Eval{"Exceeds Threshold or Hard Peak?"}
        Eval -->|Yes| Log["Print [BOOP] Diagnostic to stderr"]
        Eval -->|No| Roll["Roll Baseline & Reset Accumulators"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 3: Ingestion and anomaly detection flow for FM and PSG audio output.*

Sources: `runner/audio/observability.h` [runner/audio/observability.h:24-37](), `runner/audio/observability.c` [runner/audio/observability.c:67-175]()

Mono PSG and stereo FM streams are ingested separately due to differing clock rates and amplitude ranges [runner/audio/observability.c:11-16](). A rolling baseline window (`OBS_BASELINE_WIN = 120` frames) tracks quiet frames to dynamically flag sudden spikes without triggering on normal musical attacks [runner/audio/observability.c:37-42]().

Sources: `runner/audio/observability.c` [runner/audio/observability.c:11-16](), `runner/audio/observability.c` [runner/audio/observability.c:37-51]()

---

## 4. Chip Tracing, Tooling, and Fidelity Validation

Audio fidelity and chip behavior are validated against reference emulators using the Genesis Audio Fidelity Scorecard framework and inspection scripts.

- **`GENESIS_AUDIO_FIDELITY.md`**: Records deterministic validation passes, regression investigations (such as Sonic 1 jump-tail corrections), and spectral distance comparisons against oracle builds [GENESIS_AUDIO_FIDELITY.md:1-74]().
- **`tools/ring_window_dump.py`**: Pulls wall-frame windows from paged always-on Tier-1 `rdb_dump` or Tier-3 `t3_dump` rings into JSONL files [tools/ring_window_dump.py:1-81]().
- **`tools/frame_wram_diff.py`**: Performs wall-aligned WRAM comparisons between native and oracle builds using always-on frame rings to pinpoint exact divergence frames [tools/frame_wram_diff.py:1-73]().
- **`runner/host_timing.h`**: Captures bounded host hitch history and phase timings (input, simulation, audio, present) at session exit without impacting simulation clocks [runner/host_timing.h:1-61]().

Sources: `GENESIS_AUDIO_FIDELITY.md` [GENESIS_AUDIO_FIDELITY.md:1-80](), `tools/ring_window_dump.py` [tools/ring_window_dump.py:1-81](), `tools/frame_wram_diff.py` [tools/frame_wram_diff.py:1-73](), `runner/host_timing.h` [runner/host_timing.h:1-61]()

---

