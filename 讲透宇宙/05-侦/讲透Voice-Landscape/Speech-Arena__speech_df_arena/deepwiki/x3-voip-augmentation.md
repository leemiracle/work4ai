<!-- source: DeepWiki mcp.deepwiki.com · repo Speech-Arena/speech_df_arena · extra page VoIP Augmentation · fetched 2026-12-09 -->

# VoIP Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/augmentation_utils/voip_augmentation.py](utils/augmentation_utils/voip_augmentation.py)

</details>



The `voip_augmentation.py` module provides a comprehensive pipeline for simulating the degradations typically encountered in Voice over IP (VoIP) communications. This includes packet loss, network jitter, bandwidth constraints, and audio codec compression. The primary entry point is the `voip_augment()` function, which applies a stochastic sequence of transformations to an input waveform.

### VoIP Pipeline Overview

The augmentation pipeline is designed to process 1D audio waveforms and return both the augmented signal and a metadata list describing the transformations applied. Each stage of the pipeline has a 50% probability of being executed, allowing for a diverse range of combined effects.

#### Data Flow and Entity Mapping
The following diagram maps the logical VoIP components to their implementation functions within `voip_augmentation.py`.

**VoIP Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Network Packet Loss"]
        B["Jitter / Buffer Delay"]
        C["Narrowband Filtering"]
        D["Audio Compression"]
    end

    subgraph "Code Entity Space (voip_augmentation.py)"
        A --> F1["simulate_packet_loss()"]
        B --> F2["simulate_jitter()"]
        C --> F3["simulate_bandwidth()"]
        D --> F4["apply_random_codec_in_memory()"]
    end

    F1 & F2 & F3 & F4 --> P["voip_augment()"]
```
Sources: `[utils/augmentation_utils/voip_augmentation.py:119-156]()`

---

### Core Augmentation Functions

#### 1. Packet Loss Simulation
The `simulate_packet_loss` function models network data loss by zeroing out discrete segments of the audio.
*   **Implementation**: It divides the waveform into frames of a specified duration (default 20ms) `[utils/augmentation_utils/voip_augmentation.py:13-16]()`.
*   **Logic**: A mask is generated where frames are randomly selected for "dropping" based on the `loss_rate` `[utils/augmentation_utils/voip_augmentation.py:19-23]()`. Dropped frames are replaced with `torch.zeros_like` to maintain the original signal length `[utils/augmentation_utils/voip_augmentation.py:30-31]()`.

#### 2. Jitter Simulation
Jitter represents the variation in packet arrival time.
*   **Implementation**: This is simulated using `torch.roll` to shift the waveform samples `[utils/augmentation_utils/voip_augmentation.py:40-44]()`.
*   **Logic**: The shift amount is randomly sampled between `-max_shift_ms` and `+max_shift_ms` `[utils/augmentation_utils/voip_augmentation.py:42]()`.

#### 3. Bandwidth Limitation
Simulates the frequency response of traditional telephony networks (e.g., the 300Hz - 3.4kHz range).
*   **Implementation**: Uses `torchaudio.functional.lowpass_biquad` `[utils/augmentation_utils/voip_augmentation.py:102-103]()`.
*   **Parameters**: Typically uses cutoff frequencies of 3000Hz, 3400Hz, or 4000Hz `[utils/augmentation_utils/voip_augmentation.py:131]()`.

#### 4. In-Memory Codec Emulation
This function simulates the artifacts introduced by lossy compression codecs. Unlike standard DSP filters, this uses `ffmpeg` to perform actual encoding and decoding.
*   **Supported Codecs**: G.711 µ-law, G.711 A-law, G.722, and Opus `[utils/augmentation_utils/voip_augmentation.py:50-55]()`.
*   **Process**:
    1.  The waveform is written to an in-memory `io.BytesIO` buffer as a WAV file `[utils/augmentation_utils/voip_augmentation.py:58-60]()`.
    2.  An `ffmpeg` pipeline is constructed to read from `pipe:` and apply the selected codec flags `[utils/augmentation_utils/voip_augmentation.py:63-77]()`.
    3.  The output is captured via `stdout`, read back into a numpy array, and resampled to the target sample rate if necessary `[utils/augmentation_utils/voip_augmentation.py:79-88]()`.

Sources: `[utils/augmentation_utils/voip_augmentation.py:13-113]()`

---

### Execution Pipeline

The `voip_augment` function orchestrates the individual simulations. It maintains the original waveform length `l` and appends metadata for every transformation that successfully passes its probability check.

**Pipeline Sequence and Data Flow**
```mermaid
sequenceDiagram
    participant W as Waveform (torch.Tensor)
    participant N as add_noise()
    participant B as simulate_bandwidth()
    participant C as apply_random_codec_in_memory()
    participant P as simulate_packet_loss()
    participant J as simulate_jitter()

    W->>N: 50% chance
    N-->>W: Updated Waveform + Metadata
    W->>B: 50% chance
    B-->>W: Updated Waveform + Metadata
    W->>C: 50% chance (FFmpeg)
    C-->>W: Updated Waveform + Metadata
    W->>P: 50% chance
    P-->>W: Updated Waveform + Metadata
    W->>J: 50% chance
    J-->>W: Final Augmented Waveform
```

| Step | Transformation | Parameter Range | Code Reference |
| :--- | :--- | :--- | :--- |
| 1 | Add Noise | SNR 10-30 dB | `[utils/augmentation_utils/voip_augmentation.py:123-128]()` |
| 2 | Bandwidth | 3000, 3400, 4000 Hz | `[utils/augmentation_utils/voip_augmentation.py:130-135]()` |
| 3 | Codec | G.711, G.722, Opus | `[utils/augmentation_utils/voip_augmentation.py:137-142]()` |
| 4 | Packet Loss | 1% to 10% rate | `[utils/augmentation_utils/voip_augmentation.py:144-148]()` |
| 5 | Jitter | 5ms to 20ms shift | `[utils/augmentation_utils/voip_augmentation.py:150-154]()` |

Sources: `[utils/augmentation_utils/voip_augmentation.py:119-156]()`

---

