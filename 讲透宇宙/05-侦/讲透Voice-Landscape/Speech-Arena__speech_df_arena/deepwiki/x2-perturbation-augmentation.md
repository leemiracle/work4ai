<!-- source: DeepWiki mcp.deepwiki.com · repo Speech-Arena/speech_df_arena · extra page Perturbation Augmentation · fetched 2026-12-09 -->

# Perturbation Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/augmentation_utils/perturbation.py](utils/augmentation_utils/perturbation.py)

</details>



The `perturbation.py` module provides a suite of signal processing transformations designed to simulate channel effects, recording artifacts, and temporal distortions. This module leverages the `audiomentations` library to apply stochastic perturbations to audio samples, which is critical for evaluating the robustness of deepfake detection models against non-additive noise distortions.

## Core Transformation Logic

The perturbation system is built around a factory function that defines a set of available transformations and a selection function that applies a single random transformation to an input waveform.

### Transformation Factory: `generate_transformations()`
The `generate_transformations()` function initializes a list of specific `audiomentations` objects, each configured with predefined parameter ranges [utils/augmentation_utils/perturbation.py:13-21]().

| Transformation | Type | Configuration Range | Purpose |
| :--- | :--- | :--- | :--- |
| `lowpass` | `LowPassFilter` | 200 Hz - 4000 Hz | Simulates muffled audio or low-bandwidth sensors. |
| `highpass` | `HighPassFilter` | 200 Hz - 4000 Hz | Simulates thin audio or small speakers. |
| `bandpass` | `BandPassFilter` | 500 Hz - 3000 Hz | Simulates telephonic or restricted band communication. |
| `pitchshift` | `PitchShift` | -4 to +4 semitones | Simulates playback speed variations or vocal tract modification. |
| `timemask` | `TimeMask` | 10% - 30% of band | Simulates packet loss or temporal dropouts. |
| `bitcrush` | `BitCrush` | 4 - 8 bits | Simulates quantization noise and digital degradation. |

**Sources:**
- [utils/augmentation_utils/perturbation.py:13-21]()

### Selection Strategy: `perturb()`
The `perturb()` function serves as the primary entry point for applying transformations. It follows a "pick-one" strategy where a single transformation is randomly selected from the list provided by the factory and applied to the waveform [utils/augmentation_utils/perturbation.py:23-30]().

1. **Initialization**: Calls `generate_transformations(sampling_rate)` to get the available augmenters [utils/augmentation_utils/perturbation.py:25]().
2. **Random Selection**: Uses `random.choice()` to select a single `(aug_name, augmenter)` tuple [utils/augmentation_utils/perturbation.py:26]().
3. **Application**: Executes the `augmenter` on the `samples` array and returns the modified waveform [utils/augmentation_utils/perturbation.py:28-30]().

**Sources:**
- [utils/augmentation_utils/perturbation.py:23-30]()

## Data Flow and Integration

The perturbation module operates on raw NumPy arrays (`samples`) and assumes a consistent sampling rate (typically 16 kHz as defined in the broader system).

### Logic Flow: Waveform Transformation
The following diagram illustrates the flow from a raw audio sample to a perturbed output via the `perturb` function.

**Perturbation Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Audio Waveform"]
        B["Randomly Selected Distortion"]
        C["Transformed Audio"]
    end

    subgraph "Code Entity Space"
        A --> D["perturb(samples, sampling_rate)"]
        D --> E["generate_transformations(sr)"]
        E --> F["random.choice(transforms)"]
        F --> G["audiomentations.augmenter(samples)"]
        G --> C
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
**Sources:**
- [utils/augmentation_utils/perturbation.py:13-30]()

### Code Entity Association
This diagram maps the high-level augmentation concepts to the specific `audiomentations` classes and the factory structure in `perturbation.py`.

**Entity Mapping**
```mermaid
classDiagram
    class PerturbationModule {
        +generate_transformations(sr)
        +perturb(samples, sr)
    }
    class AudiomentationsLibrary {
        <<external>>
        +LowPassFilter
        +HighPassFilter
        +BandPassFilter
        +PitchShift
        +TimeMask
        +BitCrush
    }
    PerturbationModule ..> AudiomentationsLibrary : "instantiates"
    PerturbationModule : "Returns list of (name, object) tuples"
```
**Sources:**
- [utils/augmentation_utils/perturbation.py:8-21]()

## Implementation Details

The module utilizes `Compose` from `audiomentations` conceptually, though in the `perturb()` function, it manually selects from a list to ensure only one transformation is applied per call, rather than a chain [utils/augmentation_utils/perturbation.py:25-26](). 

Key technical constraints:
- **Probability (`p`)**: Every individual augmenter in the factory is initialized with `p=1.0` [utils/augmentation_utils/perturbation.py:15-20](). This is because the randomness is handled at the selection level in `perturb()` rather than within the `audiomentations` internal logic.
- **Sampling Rate**: The sampling rate `sr` is passed through to the filters to ensure cutoff frequencies (in Hz) are correctly mapped to normalized frequencies [utils/augmentation_utils/perturbation.py:28]().

**Sources:**
- [utils/augmentation_utils/perturbation.py:13-30]()

---

