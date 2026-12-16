<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · extra page Audio: APU, DSP and MSU-1 · fetched 2026-11-16 -->

# Audio: APU, DSP and MSU-1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ISSUES.md](ISSUES.md)
- [docs/SHADOW_ENHANCEMENTS.md](docs/SHADOW_ENHANCEMENTS.md)
- [runner/src/audio_trace.c](runner/src/audio_trace.c)
- [runner/src/audio_trace.h](runner/src/audio_trace.h)
- [runner/src/guarded_patch.c](runner/src/guarded_patch.c)
- [runner/src/guarded_patch.h](runner/src/guarded_patch.h)
- [runner/src/mod_audio.c](runner/src/mod_audio.c)
- [runner/src/mod_audio.h](runner/src/mod_audio.h)
- [runner/src/snes/apu.c](runner/src/snes/apu.c)
- [runner/src/snes/apu.h](runner/src/snes/apu.h)
- [runner/src/snes/audio_shadow.c](runner/src/snes/audio_shadow.c)
- [runner/src/snes/audio_shadow.h](runner/src/snes/audio_shadow.h)
- [runner/src/snes/color_lut.c](runner/src/snes/color_lut.c)
- [runner/src/snes/color_lut.h](runner/src/snes/color_lut.h)
- [runner/src/snes/dsp.c](runner/src/snes/dsp.c)
- [runner/src/snes/dsp.h](runner/src/snes/dsp.h)
- [runner/src/snes/dsp_shadow.c](runner/src/snes/dsp_shadow.c)
- [runner/src/snes/dsp_shadow.h](runner/src/snes/dsp_shadow.h)
- [runner/src/snes/msu1.c](runner/src/snes/msu1.c)
- [runner/src/snes/msu1.h](runner/src/snes/msu1.h)
- [tests/guarded_patch/guarded_patch_test.c](tests/guarded_patch/guarded_patch_test.c)
- [tests/guarded_patch/run.ps1](tests/guarded_patch/run.ps1)
- [tests/mod_audio/mod_audio_test.c](tests/mod_audio/mod_audio_test.c)

</details>



This wiki page covers the technical architecture and implementation details of the audio subsystems in `snesrecomp`, located under `runner/src/snes/` and `runner/src/`. This includes the S-SMP/APU core, the S-DSP sound processor, audio trace and forensic observability, the opt-in verification shadow mixer, the MSU-1 streaming coprocessor, and the mod audio overlay mixer.

---

## 1. APU Architecture and Port Queueing (`apu.c`, `apu.h`)

The audio processing unit container (`struct Apu`) houses the SPC700 CPU core emulation (`Spc* spc`) and the S-DSP (`Dsp* dsp`), alongside RAM and communication ports (`runner/src/snes/apu.h:38-62`()). 

Because the recompiled CPU thread and the host audio callback run asynchronously, CPU-to-APU port writes ($2140–$2143 mapping to $F4–$F7) cannot be delivered instantly without causing timing jitter or order inversion. The runner uses a power-of-two ring buffer (`ApuPortWrite portQueue[APU_PORT_QUEUE_LEN]`) to preserve global CPU bus order (`runner/src/snes/apu.h:24-36`()).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["apu_cpuWrite()"] --> B["apu_schedulePortWrite()"]
        B --> C["ApuPortWrite portQueue"]
        C --> D["apu_drainPortQueue()"]
        D --> E["apu_applyPortWrite()"]
        E --> F["apu_writePortNow()"]
    end
    
    subgraph "Natural Language Space"
        CPU["CPU Thread Port Write"] --> Schedule["Timestamped Guest Mapping"]
        Schedule --> Queue["Port Queue FIFO"]
        Queue --> Drain["APU Cycle Synchronization"]
        Drain --> Apply["InPorts Update"]
    end
```

Key functions managing the port scheduling pipeline include:
- `apu_schedulePortWrite()`: Maps a monotonic guest APU cycle timestamp onto the live SPC timeline and enqueues the port write (`[runner/src/snes/apu.c:89-121]()`).
- `apu_drainPortQueue()`: Applies all CPU bus events due before the current SPC cycle executes (`[runner/src/snes/apu.c:124-132]()`).
- `apu_port_sched_save()` / `apu_port_sched_restore()`: Serializes the port queue and its guest-to-target anchor mapping for rollback support (`[runner/src/snes/apu.c:198-219]()`).

Sources: `[runner/src/snes/apu.h:24-87](), [runner/src/snes/apu.c:89-132]()`

---

## 2. S-DSP Emulation, Interpolation, and Rings (`dsp.c`, `dsp.h`)

The S-DSP (`struct Dsp`) models eight independent voices executing Bit-Rate Reduction (BRR) decoding, ADSR envelope generation, Gaussian interpolation, noise, and echo FIR filters (`[runner/src/snes/dsp.h:24-103]()`).

To prevent buffer starvation or clipping during high-frequency catch-up bursts (such as when the CPU thread catches up on APU port access), the DSP feeds a thread-safe circular output buffer (`DSP_SAMPLE_RING`) instead of a fixed 534-sample block (`[runner/src/snes/dsp.h:92-103]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        DS["dsp_cycle()"] --> BRR["dsp_decodeBrr()"]
        BRR --> GAUSS["dsp_getSample()"]
        GAUSS --> RING["sampleBuffer[DSP_SAMPLE_RING]"]
        RING --> GET["dsp_getSamples()"]
    end
    
    subgraph "Natural Language Space"
        Cycle["Voice & Echo Tick"] --> Decode["BRR Block Decoding"]
        Decode --> Interp["Gaussian Interpolation"]
        Interp --> Buffering["Monotonic Ring Buffer"]
        Buffering --> Host["Audio Thread Consumption"]
    end
```

Key S-DSP mechanisms:
- `gaussValues`: The canonical 512-entry Gaussian weight table used for voice pitch reconstruction (`[runner/src/snes/dsp.c:25-58](), [runner/src/snes/dsp.h:150]()`).
- `dsp_getSamples()`: Exact-consume block read at the native rate, replacing legacy fixed-block samplers that caused ring saturation and sample loss (`[runner/src/snes/dsp.h:137]()`).
- `dsp_output_ring_save()`: Snapshots ring state for rollback while preserving host-side read cursor progression (`[runner/src/snes/dsp.c:135-137](), [runner/src/snes/dsp.h:157-170]()`).

Sources: `[runner/src/snes/dsp.h:22-170](), [runner/src/snes/dsp.c:25-137]()`

---

## 3. Audio Observability and Forensics (`audio_trace.c`, `audio_trace.h`)

The audio observability module tracks processing metrics and forensic history continuously from process start, supporting production diagnostics and co-simulation verification (`[runner/src/audio_trace.h:4-24]()`).

Data structures include:
- `AudioTraceEvent`: Records register writes (`AUDIO_TRACE_EV_REG`), output drops, consume calls, and CPU-SPC port traffic (`[runner/src/audio_trace.h:96-139]()`).
- `AudioTraceSnap`: Once-per-second snapshots of production, consumption, drops, and occupancy high-water marks (`[runner/src/audio_trace.h:141-147]()`).
- Producer Attribution: Differentiates samples generated by CPU-thread catch-up (`AUDIO_TRACE_PRODUCER_CPU`) vs. audio-thread top-up (`AUDIO_TRACE_PRODUCER_AUDIO`) (`[runner/src/audio_trace.h:125-130]()`).

Configured via environment variables like `SNESRECOMP_AUDIO_STATS=<path>`, stats are line-buffered and flushed per second to guarantee data persistence even upon unexpected process termination (`[runner/src/audio_trace.c:137-180]()`).

Sources: `[runner/src/audio_trace.h:1-153](), [runner/src/audio_trace.c:1-185]()`

---

## 4. Enhanced Audio Shadow and Verification (`dsp_shadow.c`, `dsp_shadow.h`)

Controlled by `SNESRECOMP_AUDIO_SHADOW` and `SNESRECOMP_DSP_FORENSICS`, the shadow mixer creates a parallel high-fidelity or alternative-interpolation (e.g., Catmull-Rom cubic) mixing path to compare against canonical hardware output (`[runner/src/snes/dsp_shadow.c:11-72]()`).

- `dsp_shadow_create()`: Initializes verifier state if forensics or shadow arming is requested (`[runner/src/snes/dsp_shadow.c:11-26]()`).
- `shadow_render_dry()`: Re-renders the dry voice mix using floating-point arithmetic to isolate rounding and filtering divergences (`[runner/src/snes/dsp_shadow.c:44-72]()`).
- `dsp_shadow_verify_brr()` & `dsp_shadow_verify_echo()`: Independent bit-exact reference checks against blargg's SPC-DSP implementations (`[runner/src/snes/dsp_shadow.c:100-154]()`).

Sources: `[runner/src/snes/dsp_shadow.c:1-154](), [runner/src/snes/dsp_shadow.h]`

---

## 5. MSU-1 Streaming and Coprocessor (`msu1.c`, `msu1.h`)

The MSU-1 coprocessor emulation (`[runner/src/snes/msu1.h:1-18]`) provides data read channels (`<base>.msu`) and streaming 44.1 kHz PCM audio tracks (`<base>-<N>.pcm`) mapped over registers `$2000`–`$2007`.

- `msu1_init()`: Parses `SNESRECOMP_MSU1` to arm the coprocessor and configure track directory search bases (`[runner/src/snes/msu1.h:25-35]()`).
- `msu1_mix()`: Mixed MSU audio into the host output stream by continuously resampling the fixed 44.1 kHz track rate to the active host device rate across arbitrary call chunk sizes (`[runner/src/snes/msu1.h:53-67]()`).

Sources: `[runner/src/snes/msu1.c:1-166](), [runner/src/snes/msu1.h:1-69]()`

---

## 6. Mod Audio Overlay (`mod_audio.h`)

The mod audio subsystem (`runner/src/mod_audio.h`) provides a host-side PCM overlay mixer for statically linked mods, operating independently of the SNES core clock (`[runner/src/mod_audio.h:1-6]()`).

- `snes_mod_audio_register_pcm_s16()`: Copies interleaved mono/stereo signed-16 PCM clips up to 16 MiB (`[runner/src/mod_audio.h:24-26]()`).
- `snes_mod_audio_play_loop()`: Supports looping instances with bounds for engine hums or continuous sound effects (`[runner/src/mod_audio.h:46-49]()`).
- `snes_mod_audio_mix()`: Performs a saturating mix of active voices into destination PCM buffers during host audio callbacks (`[runner/src/mod_audio.h:71-74]()`).

Sources: `[runner/src/mod_audio.h:1-78](), [tests/mod_audio/mod_audio_test.c:1-144]()`

---

