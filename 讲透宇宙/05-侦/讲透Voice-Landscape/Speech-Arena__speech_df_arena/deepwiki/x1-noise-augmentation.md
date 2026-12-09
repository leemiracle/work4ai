<!-- source: DeepWiki mcp.deepwiki.com · repo Speech-Arena/speech_df_arena · extra page Noise Augmentation · fetched 2026-12-09 -->

# Noise Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/augmentation_utils/noise_augmentation.py](utils/augmentation_utils/noise_augmentation.py)

</details>



The `NoiseDataAugmentation` class provides a robust mechanism for simulating real-world acoustic environments by applying reverberation and additive noise to audio signals. It utilizes Room Impulse Responses (RIR) for reverberation and leverages established datasets like MUSAN and ESC-50 for background noise injection.

## Overview

The noise augmentation system is designed to increase model robustness against environmental interference. It operates primarily through two modes: RIR-based convolution for spatial acoustics and SNR-based additive mixing for background noise [utils/augmentation_utils/noise_augmentation.py:52-61]().

### Data Sources
The class relies on three primary data repositories:
*   **RIRS_NOISES**: A collection of Room Impulse Response files used for reverberation [utils/augmentation_utils/noise_augmentation.py:22]().
*   **MUSAN**: A corpus of music, speech, and noise recordings [utils/augmentation_utils/noise_augmentation.py:23]().
*   **ESC-50**: A dataset of 2,000 environmental audio recordings, which are categorized as "noise" within this implementation [utils/augmentation_utils/noise_augmentation.py:24,50]().

## Implementation Details

### Class Structure: NoiseDataAugmentation
The `NoiseDataAugmentation` class initializes by scanning the local filesystem for available noise and RIR files, categorizing them into speech, music, and general noise groups [utils/augmentation_utils/noise_augmentation.py:38-50]().

#### Configuration Parameters
The augmentation behavior is governed by SNR ranges and noise density settings defined in the constructor:

| Noise Type | SNR Range (dB) | Description |
| :--- | :--- | :--- |
| `noise` | [0, 15] | General environmental sounds (MUSAN + ESC-50) |
| `speech` | [13, 20] | Background babble or secondary speakers |
| `music` | [5, 15] | Background music tracks |

Sources: [utils/augmentation_utils/noise_augmentation.py:26-35]()

### Augmentation Workflow
The primary entry point is the `augment()` method, which randomly selects between applying reverberation or additive noise [utils/augmentation_utils/noise_augmentation.py:88-92]().

#### 1. Reverberation (add_reverb)
Reverberation is implemented via linear convolution between the input signal and a randomly selected RIR file.
*   **Normalization**: The RIR is normalized by its energy (root sum of squares) to prevent significant volume shifts [utils/augmentation_utils/noise_augmentation.py:66]().
*   **Convolution**: `scipy.signal.convolve` is used in `full` mode, and the output is truncated to match the original audio length [utils/augmentation_utils/noise_augmentation.py:67]().

#### 2. Additive Noise (add_noise)
Additive noise involves mixing the original signal with a secondary audio source at a specific Signal-to-Noise Ratio (SNR).
*   **Waveform Wrapping**: If the noise file is shorter than the input audio, it is extended using `numpy.pad` with the `"wrap"` mode [utils/augmentation_utils/noise_augmentation.py:79]().
*   **SNR Scaling**: The noise power is scaled relative to the input signal's power to achieve the target SNR sampled from the `noisesnr` ranges [utils/augmentation_utils/noise_augmentation.py:83-85]().

## System Architecture Diagrams

### Augmentation Logic Flow
The following diagram illustrates the decision logic and data flow within the `NoiseDataAugmentation` class.

**Noise Augmentation Logic**
```mermaid
graph TD
    "Input Waveform" --> "augment()"
    "augment()" --> "Random Choice"
    "Random Choice" -- "reverb" --> "add_reverb()"
    "Random Choice" -- "noise" --> "add_noise()"
    
    subgraph "Reverberation Process"
    "add_reverb()" --> "Select RIR File"
    "Select RIR File" --> "Normalize RIR"
    "Normalize RIR" --> "scipy.signal.convolve"
    end
    
    subgraph "Additive Noise Process"
    "add_noise()" --> "Select Category (speech/music/noise)"
    "Select Category (speech/music/noise)" --> "Load MUSAN/ESC-50"
    "Load MUSAN/ESC-50" --> "Waveform Wrapping/Truncation"
    "Waveform Wrapping/Truncation" --> "Calculate SNR Scaling"
    "Calculate SNR Scaling" --> "Sum(Audio, ScaledNoise)"
    end
    
    "scipy.signal.convolve" --> "Augmented Waveform"
    "Sum(Audio, ScaledNoise)" --> "Augmented Waveform"
```
Sources: [utils/augmentation_utils/noise_augmentation.py:52-92]()

### Entity Mapping: Natural Language to Code
This diagram maps high-level augmentation concepts to the specific code entities responsible for their execution.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
    "Reverb"
    "Background Noise"
    "SNR Control"
    "Dataset Management"
    end

    subgraph "Code Entities"
    "add_reverb()"
    "add_noise()"
    "noisesnr"
    "noiselist"
    "NoiseDataAugmentation"
    end

    "Reverb" <--> "add_reverb()"
    "Background Noise" <--> "add_noise()"
    "SNR Control" <--> "noisesnr"
    "Dataset Management" <--> "noiselist"
    "NoiseDataAugmentation" -- "manages" --> "add_reverb()"
    "NoiseDataAugmentation" -- "manages" --> "add_noise()"
```
Sources: [utils/augmentation_utils/noise_augmentation.py:19-86]()

## Key Functions

### `augment(waveform, sr)`
The public interface for the class. It accepts a raw waveform and sampling rate, returning the processed waveform [utils/augmentation_utils/noise_augmentation.py:88-92]().

### `_augment(waveform, emphasis)`
An internal routing function that directs the waveform to either `add_reverb` or `add_noise` based on the `emphasis` parameter [utils/augmentation_utils/noise_augmentation.py:52-61]().

### `add_noise(audio)`
Calculates the DB levels of both the input and the noise, then performs the additive mixing [utils/augmentation_utils/noise_augmentation.py:70-86]().

Sources: [utils/augmentation_utils/noise_augmentation.py:19-94]()

---

