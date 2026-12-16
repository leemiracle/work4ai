<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · extra page Opus Audio Encoder · fetched 2026-11-16 -->

# Opus Audio Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/opusenc/Cargo.toml](crates/opusenc/Cargo.toml)
- [crates/opusenc/README.md](crates/opusenc/README.md)
- [crates/opusenc/src/lib.rs](crates/opusenc/src/lib.rs)
- [crates/opusenc/src/resample.rs](crates/opusenc/src/resample.rs)
- [crates/opusenc/src/silk/analysis.rs](crates/opusenc/src/silk/analysis.rs)
- [crates/opusenc/src/silk/lpc.rs](crates/opusenc/src/silk/lpc.rs)
- [crates/opusenc/src/silk/mod.rs](crates/opusenc/src/silk/mod.rs)
- [crates/opusenc/src/silk/nlsf.rs](crates/opusenc/src/silk/nlsf.rs)
- [crates/opusenc/src/silk/pulses.rs](crates/opusenc/src/silk/pulses.rs)
- [crates/opusenc/src/silk/tables.rs](crates/opusenc/src/silk/tables.rs)
- [crates/opusenc/tests/modes.rs](crates/opusenc/tests/modes.rs)

</details>



This page details the `effectcraft-opusenc` crate, a clean-room, pure-Rust implementation of the Opus audio encoder tailored for EffectCraft’s WebM audio export. It comprehensively supports SILK, CELT, and hybrid coding modes as specified by RFC 6716 (Opus specification) and RFC 7845 for headers. The encoder operates on a fixed frame size of 20 ms at 48 kHz, processing mono or stereo float input.

Being a Layer L0 component in the EffectCraft architecture, it depends solely on Rust's standard library, forbids any unsafe code, and is compatible with `wasm32-unknown-unknown`, making it suitable for multi-platform deployment, including web targets.

---

## Architecture and Data Flow

At the core is the `OpusEncoder` struct [crates/opusenc/src/lib.rs:132-151](), which manages encoding state, configuration, and orchestrates the SILK and CELT coding paths. The overall data flow proceeds from receiving PCM input, selecting the coding mode and bandwidth based on application and bitrate constraints, processing the audio through the appropriate encoder(s), and producing Opus packets.

```mermaid
graph TD
    InputPCM["Input PCM (48 kHz float)"]
    Encode["OpusEncoder::encode_float(pcm)"]
    ChooseMode["choose_mode(Application, bitrate_per_channel)"]
    ModeSelect["Mode & Bandwidth selection"]
    Encoder["OpusEncoder Instance"]

    ModeSilk["Mode::Silk"]
    ModeCelt["Mode::Celt"]
    ModeHybrid["Mode::Hybrid"]

    SilkEncoder["SilkEncoder (SILK)"]
    CeltEncoder["CELT Encoder"]
    HybridSilk["Hybrid SILK portion"]
    HybridCelt["Hybrid CELT portion"]

    OutputPacket["Encoded Opus Packet"]

    InputPCM --> Encode
    Encode --> ChooseMode
    ChooseMode --> ModeSelect
    ModeSelect --> Encoder

    Encoder -->|mode=Silk| ModeSilk
    Encoder -->|mode=Celt| ModeCelt
    Encoder -->|mode=Hybrid| ModeHybrid

    ModeSilk --> SilkEncoder --> OutputPacket
    ModeCelt --> CeltEncoder --> OutputPacket
    ModeHybrid --> HybridSilk & HybridCelt --> OutputPacket
```

The encoder supports:

- **SILK**: linear predictive coding specialized for speech frequencies (narrowband to wideband).
- **Hybrid**: combination of SILK at lower bands and CELT at higher bands (super-wideband and fullband).
- **CELT**: MDCT-based coding optimized for fullband audio, typically music.

### Mode Selection Logic

The internal `choose_mode` function [crates/opusenc/src/lib.rs:103-119]() selects the mode and bandwidth given the target application (`Application::Audio` or `Application::Voip`) and per-channel bitrate. The application influences the mode thresholds, favoring SILK modes at low bitrates for voice and CELT for music and higher bitrates.

| Per-Channel Bitrate Range (bps) | VoIP Mode & Bandwidth       | Audio Mode & Bandwidth (default) |
|---------------------------------|-----------------------------|----------------------------------|
| < 10,000                       | SILK Narrowband (8 kHz)      | SILK Wideband (16 kHz)            |
| 10,000–12,000                  | SILK Mediumband (12 kHz)     | SILK Wideband (16 kHz)            |
| 12,000–18,000                  | SILK Wideband (16 kHz)       | Hybrid Fullband                   |
| 18,000–28,000                  | Hybrid Super-Wideband        | Hybrid Fullband                   |
| 28,000–40,000                  | Hybrid Fullband              | CELT Fullband                    |
| ≥ 40,000                      | CELT Fullband               | CELT Fullband                    |

---

## SILK Path

The SILK encoder [crates/opusenc/src/silk/mod.rs:122-148]() enables efficient predictive speech coding at an internal sampling rate of 8, 12, or 16 kHz.

### Resampling

The 48 kHz input float PCM is downsampled using a **Downsampler** [crates/opusenc/src/resample.rs:50-85](), which is a finely designed linear-phase FIR filter with Kaiser-windowed sinc taps. The decimation factor depends on the target SILK internal rate (e.g., 48 kHz → 12 kHz is a factor of 4). This stage ensures proper alignment and minimal aliasing.

### Signal Analysis and Coding

The SILK encoder performs:

- **Voice Activity Detection (VAD)** by RMS thresholding to classify frames as inactive, unvoiced, or voiced.
- **Open-loop Pitch Search** via normalized cross-correlation to estimate the best pitch lags [crates/opusenc/src/silk/analysis.rs:166-202]().
- **Autocorrelation LPC** estimation and Levinson-Durbin recursion for linear prediction coefficients (LPC) [crates/opusenc/src/silk/analysis.rs:8-45]().
- **LPC to Normalized Line Spectral Frequency (NLSF) conversion** for stability and quantization [crates/opusenc/src/silk/analysis.rs:112-142]().

These quantified NLSFs feed into the linear predictive synthesis, while the pitch search drives long-term prediction.

### Excitation Encoding

Using an **analysis-by-synthesis** approach, the excitation signal (innovation) is encoded sample by sample by replicating decoder fixed-point reconstruction to prevent encoder-decoder drift. Pulses are entropy-coded using a range coder in a carefully ordered manner, covering rate levels, pulse counts, and sign bits [crates/opusenc/src/silk/pulses.rs:40-112]().

### Rate Control and Stereo Coding

SILK maintains a bit reservoir to manage varying packet sizes and performs frame-by-frame gain offset searches to fit the target bitrate. Stereo is encoded via mid/side prediction with ridge-regularized least squares and quantization to decoder grids.

```mermaid
graph TD
    PCM48kHz["48 kHz float PCM Input"]
    DownsamplerF["Downsampler (Kaiser-windowed sinc FIR)"]
    LowRatePCM["8/12/16 kHz Downsampled Signal"]
    SILKAnalysis["SilkEncoder::analyze()"]
    VAD["Voice Activity Detection (RMS)"]
    PitchSearch["Open-loop Pitch Search"]
    LPCAnalysis["Windowed Autocorrelation LPC"]
    NLSFQuant["NLSF Quantization"]
    LTPCodebook["LTP Codebook Search"]
    Excitation["Analysis-by-synthesis Excitation"]
    PulseEncode["pulses::encode()"]
    RangeCoder["RangeEncoder"]
    SILKBits["Encoded SILK Data"]

    PCM48kHz --> DownsamplerF --> LowRatePCM --> SILKAnalysis
    SILKAnalysis --> VAD
    SILKAnalysis --> PitchSearch
    SILKAnalysis --> LPCAnalysis --> NLSFQuant --> LTPCodebook --> Excitation
    Excitation --> PulseEncode --> RangeCoder --> SILKBits
```

---

## CELT Path

The CELT coding path targets fullband audio, applying MDCT (Modified Discrete Cosine Transform) transform coding on 20 ms frames. Key steps include:

- Forward MDCT with low-overlap windowing.
- Band energy quantization using coarse and fine prediction.
- Bit allocation following the Opus standard bit allocation tables and spreading.
- A greedy PVQ (Pyramid Vector Quantization) search for the excitation vector.
- Silence frames are encoded as 3-byte silence packets.

The CELT encoder produces constant packet sizes in compliance with RFC 6716.

---

## Hybrid Path

The hybrid mode combines SILK and CELT in a single packet:

- The SILK portion codes up to band 16 (up to 8 kHz).
- The CELT portion codes bands 17 and above (above 8 kHz).

Encoding proceeds by first producing the SILK frame and then appending the CELT frame. The packet size remains constant, though the bitrate allocation between SILK and CELT is weighted (approximately 72% SILK for super wideband, 62% for fullband).

---

## OpusHead Structure and Pre-Skip

The `OpusEncoder` exposes an `opus_head()` interface providing a byte-array OpusHead packet conforming to RFC 7845 [crates/opusenc/src/lib.rs:21]().

An important timing alignment value is `pre_skip()`, which is fixed at 120 samples for all modes. It accounts for:

- CELT MDCT overlap.
- SILK decimator and decoder internal-delay.
- Resampler delays as specified in RFC 6716 Table 54.

This design ensures SILK and CELT components are precisely synchronized in hybrid frames without extra buffering.

---

## Key Structures and Functions

| Structure/Function        | Role                                                                                                                           | Reference                             |
|--------------------------|--------------------------------------------------------------------------------------------------------------------------------|-------------------------------------|
| `OpusEncoder`            | Main encoder struct, manages channel count, bitrate, application, mode, bandwidth, and internal encoding states (SILK+CELT)    | [lib.rs:132-151]()                   |
| `Application`            | Stream application type (`Audio` or `Voip`) determining coding preferences                                                    | [lib.rs:68-74]()                    |
| `Mode`                   | Coding mode enum: `Silk`, `Celt`, `Hybrid`                                                                                    | [lib.rs:78-85]()                    |
| `Bandwidth`              | Audio bandwidth enum: `Narrowband` to `Fullband`                                                                              | [lib.rs:89-100]()                   |
| `choose_mode`             | Function selecting mode and bandwidth based on app and bitrate per channel                                                    | [lib.rs:103-119]()                  |
| `SilkEncoder`             | SILK encoding engine: incorporates analysis, LPC, pitch, NLSF quantization, and pulse coding                                  | [silk/mod.rs:122-148]()             |
| `analysis::lpc`           | LPC analysis with windowed autocorrelation and Levinson-Durbin recursion                                                     | [silk/analysis.rs:8-45]()           |
| `analysis::a2nlsf`        | LPC to Normalized Line Spectral Frequencies conversion and root search                                                        | [silk/analysis.rs:112-142]()        |
| `analysis::pitch_search`  | Open-loop pitch detection with contour codebooks                                                                             | [silk/analysis.rs:166-202]()        |
| `pulses::encode`          | Entropy coding of excitation pulses via shell code and range encoder                                                         | [silk/pulses.rs:40-112]()           |
| `Downsampler`             | Performs 48 kHz to 8/12/16 kHz downsampling with linear-phase FIR filter                                                      | [resample.rs:50-85]()               |

---

## Testing

The crate includes exhaustive tests [crates/opusenc/tests/modes.rs]() validating decoder roundtrips and audio quality metrics against a spec-derived Opus decoder (FilmCraft’s implementation). Testing highlights:

- **All Mode and Bandwidth Combinations**: Each codec mode and bandwidth is verified to decode and produce valid packets with correct TOC bytes.
- **Speech and Music Quality**: Signal-to-Noise Ratio (SNR) and segmental SNR are measured on synthetic speech and music inputs.
- **Bitrate Tracking**: Verifies actual bitrate adherence within acceptable margins across bitrates.
- **Stereo Encoding Checks**: Mid/side stereo and two-channel stereo coding are confirmed.
- **Delay Alignment**: Ensures residual delay after pre-skip matches the expected encoder-decoder alignment.
  
Example test flow for mode validation:

```mermaid
graph TD
    TestRunner["Test Runner"] --> TestEveryMode["every_mode_and_bandwidth_decodes"]
    TestEveryMode --> Encode["OpusEncoder::with_mode().encode_float()"]
    Encode --> Decode["Decoder"]
    Decode --> Metrics["Compute SNR, segSNR, Delay"]
    Metrics --> Assert["Assert packet TOC, bitrate, delay, quality"]
```

Tests such as `silk_beats_celt_on_speech_at_low_rate` highlight SILK’s superiority for speech signals at low bitrates, demonstrating encoder design decisions.

---

## Time Model Integration

The encoder enforces a fixed frame duration of 20 ms at 48 kHz corresponding to 960 samples per channel, accessible as `OpusEncoder::FRAME_SIZE` [crates/opusenc/src/lib.rs:50](). This fixed frame size aligns with EffectCraft’s internal `Tick` time model [crates/time/src/lib.rs:17-22](), ensuring consistent timing and synchronization across audio and media components.

---

# Summary

The `effectcraft-opusenc` crate embodies a fully self-contained, robust Opus audio encoder implementation in Rust, covering all three Opus coding modes, advanced resampling, bitrate-aware mode selection, and detailed encoder analysis and quantization procedures. Its immutable pre-skip and header support guarantee seamless integration with other media components and strict alignment to RFC standards. Comprehensive testing assures high audio fidelity and encoding correctness.

---

## References and Sources

- [crates/opusenc/src/lib.rs:1-177]()
- [crates/opusenc/src/silk/mod.rs:1-187]()
- [crates/opusenc/src/silk/analysis.rs:1-202]()
- [crates/opusenc/src/silk/pulses.rs:1-113]()
- [crates/opusenc/src/resample.rs:1-85]()
- [crates/opusenc/tests/modes.rs:1-165]()
- [crates/time/src/lib.rs:17-22]()

---

