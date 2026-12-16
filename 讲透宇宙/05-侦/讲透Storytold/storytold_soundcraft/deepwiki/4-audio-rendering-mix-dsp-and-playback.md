<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/soundcraft · page 4 Audio Rendering: Mix, DSP and Playback · fetched 2026-11-16 -->

# Audio Rendering: Mix, DSP and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/midi.rs](crates/engine/src/cmd/midi.rs)
- [crates/mix/src/lib.rs](crates/mix/src/lib.rs)
- [crates/playback/src/lib.rs](crates/playback/src/lib.rs)
- [crates/playback/src/record.rs](crates/playback/src/record.rs)

</details>



## Purpose and Scope

This section provides an overview of SoundCraft's realtime and offline audio rendering pipeline. The architecture unifies playback, multi-track mixing, digital signal processing (DSP), and plugin hosting into a deterministic, zero-allocation audio path. The same rendering logic drives both low-latency live system playback and off-line file rendering (bounces and stems).

For detailed specifications, see the child pages:
- [Mix Engine](#4.1) — MixEngine strips, routing, delay compensation, surround panning, plugin instance lifecycle.
- [Playback and Recording](#4.2) — Player cpal output, silent clock fallback, transport commands, Recorder and InputRing monitoring.
- [DSP Library and Built-in Plugins](#4.3) — soundcraft-dsp: biquads, meters/loudness, spectrum, pitch detection, pan laws, offline processing, built-in plugin set.
- [Plugin Hosting (CLAP, VST3, AU)](#4.4) — FFI host crates, registries, scanning, editor main-thread rules, module shutdown tests, plugin state capture.

### Audio Pipeline Architecture

```mermaid
graph TD
    UI["Session (Arc<Session>)"] -->|Commands & Sync| Player["Player (crates/playback)"]
    Input["Recorder / InputRing"] -->|Monitor Stream| Player
    Player -->|Realtime Audio Callback| MixEngine["MixEngine (crates/mix)"]
    MixEngine -->|Built-in / Hosted Plugins| DSP["soundcraft-dsp"]
    MixEngine -->|Rendered Audio Blocks| CPAL["cpal Output Device"]

    subgraph "Control Thread (UI)"
        UI
        Recorder
    end

    subgraph "Audio Thread (Realtime)"
        Player
        MixEngine
        DSP
    end
```
Sources: `[crates/mix/src/lib.rs:1-8]()`, `[crates/playback/src/lib.rs:1-10](), [crates/playback/src/record.rs:1-6]()`

---

## 4.1 Mix Engine

The mix engine coordinates strip evaluation, bus routing, delay compensation, and surround panning across channels. [`MixEngine::render`] evaluates clips, applies clip gain and fades, processes trim and phase, runs insert chains, computes pre- and post-fader sends, and sums into busses and the master output [crates/mix/src/lib.rs:1-8](). 

Steady-state rendering operates under strict zero-allocation rules to prevent audio dropouts on the realtime thread. Surround routing supports multichannel layouts up to 16 channels (such as 7.1.4 or 9.1.6) using SMPTE/WAV channel order and pairwise constant-power panning [crates/mix/src/lib.rs:9-22]().

For detailed strip execution, delay compensation algorithms, and routing rules, see [Mix Engine](#4.1).

Sources: `[crates/mix/src/lib.rs:1-46]()`

---

## 4.2 Playback and Recording

Playback is managed by the [`Player`] structure, which interfaces with system audio drivers via the `cpal` crate (supporting CoreAudio, WASAPI, ALSA, PulseAudio, PipeWire, JACK, and WebAudio) [crates/playback/src/lib.rs:1-10](). The UI thread owns the player, while the audio callback executes the [`MixEngine`] using lock-free atomics and channels. When no hardware device is present, a silent clock fallback thread keeps meters, transport counters, and automation running [crates/playback/src/lib.rs:1-10]().

Input monitoring and audio capture are handled by `Recorder` and `InputRing`, streaming interleaved input data into lock-free buffers without stalling the audio thread [crates/playback/src/record.rs:1-6]().

For detailed transport control states, cpal configuration, and recording workflows, see [Playback and Recording](#4.2).

Sources: `[crates/playback/src/lib.rs:1-23](), [crates/playback/src/record.rs:1-10]()`

---

## 4.3 DSP Library and Built-in Plugins

The `soundcraft-dsp` crate supplies the low-level signal processing primitives used throughout the engine and built-in effects. This includes biquad filter implementations, loudness and peak meters, spectrum analyzers, pitch detection routines, pan law calculators, and offline processing algorithms [crates/mix/src/lib.rs:49-51](). Built-in plugins (such as EQs, dynamics processors, and utility effects) rely entirely on this library for deterministic, allocation-free execution on the audio thread.

For implementations of filter coefficients, metering math, and built-in effect parameters, see [DSP Library and Built-in Plugins](#4.3).

Sources: `[crates/mix/src/lib.rs:49-51]()`

---

## 4.4 Plugin Hosting (CLAP, VST3, AU)

Third-party plugins (`clap:`, `vst3:`, and `au:`) introduce heavy computational loads and strict main-thread constraints that are incompatible with direct audio thread execution [crates/mix/src/lib.rs:23-27](). Soundcraft isolates third-party plugins by performing instance creation, state restoration, and editor handling on the UI thread [crates/mix/src/lib.rs:28-35](). 

Instances are prepared externally and handed to the [`MixEngine`] via [`MixEngine::adopt`], while retired instances are returned to a garbage collection queue to be dropped safely off the audio thread [crates/mix/src/lib.rs:28-35]().

### Plugin Lifecycle & Thread Separation

```mermaid
graph TD
    UI["UI Thread (create_instance & prepare)"] -->|PreparedInstance| Adopt["MixEngine::adopt"]
    Adopt -->|Live Processing| Audio["Realtime Audio Thread"]
    Audio -->|Retired Instances| Garbage["Retired List"]
    Garbage -->|Safe Destruction| UI

    subgraph "Thread Boundaries"
        UI
        Garbage
    end

    subgraph "Audio Path"
        Adopt
        Audio
    end
```
Sources: `[crates/mix/src/lib.rs:23-45](), [crates/playback/src/lib.rs:15-22]()`

For scanning registries, FFI wrapper crates, and module shutdown protocols, see [Plugin Hosting (CLAP, VST3, AU)](#4.4).

Sources: `[crates/mix/src/lib.rs:23-46](), [crates/playback/src/lib.rs:15-23]()`

---

