<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · extra page Chips: YM2612 and SN76489 · fetched 2026-11-16 -->

# Chips: YM2612 and SN76489

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COSIM.md](COSIM.md)
- [runner/audio/event_queue.c](runner/audio/event_queue.c)
- [runner/audio/event_queue.h](runner/audio/event_queue.h)
- [runner/audio/sn76489.c](runner/audio/sn76489.c)
- [runner/audio/ym2612_ymfm.cpp](runner/audio/ym2612_ymfm.cpp)
- [runner/cosim.c](runner/cosim.c)
- [runner/cosim.h](runner/cosim.h)
- [runner/cosim_cycles.c](runner/cosim_cycles.c)
- [runner/cosim_state.c](runner/cosim_state.c)
- [runner/cosim_visible.c](runner/cosim_visible.c)
- [runner/include/genesis_clocks.h](runner/include/genesis_clocks.h)
- [tests/runtime/psg_span_test.c](tests/runtime/psg_span_test.c)
- [tools/divergence_report.py](tools/divergence_report.py)
- [tools/genesis_cosim.py](tools/genesis_cosim.py)

</details>



## Purpose and Scope
This page details the implementation of the audio subsystem chips in `segagenesisrecomp`, specifically the YM2612 FM synthesizer wrapper (`ym2612_ymfm.cpp`) and the clean-room SN76489 Programmable Sound Generator (`sn76489.c`). It covers clock domains, master timing derivations, the cycle-stamped audio event queue (`event_queue.c`), and differential co-simulation stream tracing.

Sources: `runner/audio/sn76489.c`, `runner/audio/ym2612_ymfm.cpp`, `runner/audio/event_queue.h`

---

## 1. Clock Domains and Master Timing
The Genesis hardware runs on a primary NTSC master clock crystal defined as `GENESIS_MASTER_CLOCK_NTSC` (`53693175` Hz) [runner/include/genesis_clocks.h:11-11](). All internal sub-systems derive their operating frequencies from this master rate:

- **PSG / Z80 Clock Domain**: The PSG and Z80 run at master divided by 15 (`~3.58` MHz), and the PSG sample divisor combines the Z80 divider and PSG sample divider to yield a sample rate tick per `240` master cycles (`~223.7` kHz) [runner/audio/sn76489.c:14-22]().
- **YM2612 FM Clock Domain**: The YM2612 chip runs at the 68K clock rate, which is master divided by 7 (`7,670,453` Hz) [runner/audio/ym2612_ymfm.cpp:42-43](). It emits one stereo sample every `144` chip clocks, translating to exactly `1008` master cycles per sample (`144 * 7`) [runner/audio/ym2612_ymfm.cpp:44-45]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Clock Domain Hierarchy"]
        A["Master Crystal NTSC"] --> B["Z80 / PSG Clock (Master / 15)"]
        A --> C["68K / YM2612 Clock (Master / 7)"]
        B --> D["PSG Sample Tick (Master / 240)"]
        C --> E["YM2612 Sample Tick (Master / 1008)"]
    end

    subgraph CodeEntitySpace ["Code Implementation Entities"]
        AA["GENESIS_MASTER_CLOCK_NTSC\ngenesis_clocks.h"] --> BB["PSG_SAMPLE_DIVISOR_MASTER\nsn76489.c"]
        AA --> CC["YM_CLOCK\nym2612_ymfm.cpp"]
        BB --> DD["sn76489.c: sn_advance()"]
        CC --> EE["ym2612_ymfm.cpp: ym2612_advance()"]
    end

    A --- AA
    B --- BB
    C --- CC
    D --- DD
    E --- EE
```
Sources: `runner/include/genesis_clocks.h:8-15]`, `runner/audio/sn76489.c:14-25]`, `runner/audio/ym2612_ymfm.cpp:40-47]()`

---

## 2. Audio Event Queue and Synchronization
To maintain synchronization between the recompiled M68K game fiber and the audio synthesizers, all register writes to FM ports (`$A04000-$A04006`) and PSG ports (`$C00011`) are intercepted and pushed into a single-producer, single-consumer event ring buffer (`AudioEvent`) [runner/audio/event_queue.h:1-12]().

Each event records a monotonic cycle stamp (`cycle_stamp`), a target port (`port`), and a data value (`value`) [runner/audio/event_queue.h:27-31](). The queue is dimensioned with `QUEUE_CAP` (`262144` entries) to handle large burst frames, such as the Sonic 1 PCM "Sega" scream processed inside a single V-int handler [runner/audio/event_queue.c:16-17]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Audio Event Flow"]
        F1["M68K Game Fiber / Z80 Write"] --> F2["audio_event_push()"]
        F2 --> F3["AudioEvent Ring Buffer s_ring"]
        F3 --> F4["Main Fiber Frame End Drain"]
        F4 --> F5["YM2612 & SN76489 Advance & Render"]
    end

    subgraph CodeEntitySpace ["Code Entity Binding"]
        P1["audio_event_push()\nevent_queue.c:124"] --> P2["s_ring[QUEUE_CAP]\nevent_queue.c:19"]
        P2 --> P3["audio_event_pop()\nevent_queue.h:38"]
        P3 --> P4["ym2612_advance()\nsn76489.c"]
    end

    F1 --- P1
    F2 --- P2
    F3 --- P3
    F4 --- P4
```
Sources: `runner/audio/event_queue.h:1-62]`, `runner/audio/event_queue.c:16-125]()`

---

## 3. YM2612 FM Synthesis Wrapper (`ym2612_ymfm.cpp`)
The YM2612 FM synthesis is handled by an AGPL-free wrapper backed by Aaron Giles' `ymfm` library (BSD-3-Clause, vendored under `runner/external/ymfm/`) [runner/audio/ym2612_ymfm.cpp:1-7](). 

- **Initialization**: `ym2612_init()` instantiates the `ymfm::ym2612` object using a minimal default interface struct (`YmfmIface`) and resets internal state [runner/audio/ym2612_ymfm.cpp:58-63]().
- **Advancement and Accumulation**: `ym2612_advance(uint32_t cycles_master)` accumulates master cycles in `s_master_accum`. When the accumulator reaches `MASTER_PER_SAMPLE` (`1008`), it generates sample blocks via `emit_samples()` [runner/audio/ym2612_ymfm.cpp:150-159]().
- **Gain & Low-Pass Filtering**: To match reference render levels and tame excess high-frequency energy from raw `ymfm` output, an attenuation factor (`YM_GAIN_NUM` / `YM_GAIN_DEN` = `195 / 256`) and a first-order hardware low-pass filter (`fm_lpf()`) are applied prior to storing samples in `s_scratch` [runner/audio/ym2612_ymfm.cpp:47-56, 80-98]().

Sources: `runner/audio/ym2612_ymfm.cpp:1-163]()`

---

## 4. SN76489 PSG Implementation (`sn76489.c`)
The SN76489 PSG model is implemented independently in clean-room C to avoid third-party copyleft code [runner/audio/sn76489.c:1-7](). 

- **Channels and Attenuation**: It models 3 square-tone channels and 1 LFSR noise channel with 4-bit logarithmic volume steps (`SN_VOL`, 2 dB/step, `0xF` = silence) [runner/audio/sn76489.c:9-12, 61-64]().
- **LFSR Noise Generation**: Implements the SMS/Genesis 16-bit noise LFSR with white-noise taps at bits 0 and 3, clocked via an internal divide-by-2 flip-flop (`noise_ff`) [runner/audio/sn76489.c:9-13, 123-130]().
- **Filtering**: A first-order low-pass filter defined by `SN_LPF_SAMPLE_MAGIC` (`2517`) and `SN_LPF_OUTPUT_MAGIC` (`60504`) rounds step edges and matches hardware output characteristics [runner/audio/sn76489.c:48-54, 134-142]().

Sources: `runner/audio/sn76489.c:1-158]()`

---

## 5. Co-Simulation and Stream Hashing
When compiled under `GENESIS_COSIM`, audio events pushed into `event_queue.c` are recorded in an always-on history ring (`s_hist`) [runner/audio/event_queue.c:77-87](). 

- **Stream Hash**: A stamp-independent cumulative FNV-1a hash (`s_stream_hash`) of all FM/PSG write port-value pairs is updated on every push (`audio_event_cosim_stream_hash()`) [runner/audio/event_queue.c:90-105](). This allows differential co-simulation harnesses to verify that both execution backends issue identical audio register sequences regardless of minor timing variations [runner/cosim_visible.c:32-34, 108-109]().

Sources: `runner/audio/event_queue.c:77-122]`, `runner/cosim_visible.c:32-35]()`

---

