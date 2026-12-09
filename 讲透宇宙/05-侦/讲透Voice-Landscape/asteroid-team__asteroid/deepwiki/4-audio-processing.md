<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 4 Audio Processing · fetched 2026-12-09 -->

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [asteroid/dsp/__init__.py](asteroid/dsp/__init__.py)
- [asteroid/dsp/beamforming.py](asteroid/dsp/beamforming.py)
- [docs/source/package_reference/dsp.rst](docs/source/package_reference/dsp.rst)
- [requirements/install.txt](requirements/install.txt)
- [requirements/torchhub.txt](requirements/torchhub.txt)
- [tests/dsp/beamforming_test.py](tests/dsp/beamforming_test.py)
- [tests/dsp/overlap_add_test.py](tests/dsp/overlap_add_test.py)

</details>



This page provides an overview of the Digital Signal Processing (DSP) components used in Asteroid for processing audio signals. These components form a crucial part of the audio source separation pipeline, enabling efficient and effective transformation and manipulation of audio data. 

The document covers three main audio processing components: Filterbanks, Beamforming, and Overlap-Add techniques. For information about loss functions and metrics used in audio separation, see [Evaluation and Metrics](#6).

## Overview of Audio Processing in Asteroid

Asteroid's audio processing components provide the foundation for manipulating audio signals within the source separation framework. These components handle tasks such as time-frequency transformation, spatial audio processing, and efficient processing of long audio sequences.

```mermaid
flowchart LR
    A["Input Audio"] --> B["Audio Processing"]
    B --> C["Filterbanks"]
    B --> D["Beamforming"]
    B --> E["Overlap-Add"]
    
    C --> F["Time-Frequency Representation"]
    D --> G["Spatial Audio Enhancement"]
    E --> H["Long Sequence Processing"]
    
    F --> I["Model Processing"]
    G --> I
    H --> I
    
    I --> J["Output Audio"]
```

Sources: [asteroid/dsp/__init__.py:1-16](), [docs/source/package_reference/dsp.rst:1-39]()

## Filterbanks

Filterbanks in Asteroid provide time-frequency transforms that convert audio signals from the time domain to a time-frequency representation and back. These transforms are essential for audio source separation tasks, as many separation algorithms operate in the time-frequency domain.

While the core filterbank implementations are provided by the separate `asteroid-filterbanks` package, they integrate seamlessly with Asteroid's architecture. Filterbanks are used as encoders and decoders in encoder-masker-decoder model architectures.

```mermaid
flowchart LR
    A["Time-Domain Signal"] --> B["Encoder/Filterbank"]
    B --> C["Time-Frequency Representation"]
    C --> D["Masker Network"]
    D --> E["Estimated Masks"]
    C --> F["Apply Masks"]
    E --> F
    F --> G["Masked Representation"]
    G --> H["Decoder/Filterbank"]
    H --> I["Separated Time-Domain Signal"]
```

Sources: [requirements/torchhub.txt:1-11](), [tests/dsp/beamforming_test.py:1-100]()

## Beamforming

Beamforming is a spatial audio processing technique used to enhance signals from a specific direction while suppressing noise from other directions. Asteroid provides several beamforming implementations through its `Beamformer` classes.

### Beamforming Architecture

```mermaid
flowchart TD
    A["Multi-Channel Audio"] --> B["STFT"]
    B --> C["Spatial Covariance Matrix Computation"]
    C --> D["Target SCM"]
    C --> E["Noise SCM"]
    D --> F["Beamformer Calculation"]
    E --> F
    F --> G["Apply Beamforming Vector"]
    B --> G
    G --> H["Enhanced STFT"]
    H --> I["ISTFT"]
    I --> J["Enhanced Audio"]
    
    subgraph "Beamformer Types"
        K["RTFMVDRBeamformer"]
        L["SoudenMVDRBeamformer"]
        M["SDWMWFBeamformer"]
        N["GEVBeamformer"]
        O["GEVDBeamformer"]
    end
```

Asteroid provides a comprehensive set of beamformer implementations for multi-channel audio enhancement:

1. **Base Beamformer Class** - `Beamformer`: Provides common utilities for applying beamforming vectors and reference microphone selection.

2. **RTF-based MVDR** - `RTFMVDRBeamformer`: Implements the Minimum Variance Distortionless Response beamformer using Relative Transfer Functions (RTF).

3. **Souden's MVDR** - `SoudenMVDRBeamformer`: Implements Souden's formulation of the MVDR beamformer.

4. **SDW-MWF** - `SDWMWFBeamformer`: Implements the Speech Distortion Weighted Multichannel Wiener Filter.

5. **GEV** - `GEVBeamformer`: Implements the Generalized Eigenvalue beamformer.

6. **GEVD** - `GEVDBeamformer`: Implements the Generalized Eigenvalue Decomposition beamformer.

7. **SCM Computation** - `SCM`: Class for computing the Spatial Covariance Matrix from STFT signals.

Each beamformer works with spatial covariance matrices (SCM) that represent the spatial characteristics of the target and noise signals.

Example usage flow:
1. Compute STFT of the multi-channel mixture
2. Compute target and noise SCMs
3. Apply an appropriate beamformer to get the enhanced signal
4. Convert back to time domain using ISTFT

Sources: [asteroid/dsp/beamforming.py:1-526](), [tests/dsp/beamforming_test.py:1-100](), [docs/source/package_reference/dsp.rst:9-17]()

### Beamforming Mathematical Formulations

The beamformers in Asteroid implement different mathematical approaches to compute the optimal beamforming vector:

| Beamformer | Mathematical Formulation | Description |
|------------|--------------------------|-------------|
| RTFMVDRBeamformer | w = Σₙₙ⁻¹a / (a^H Σₙₙ⁻¹a) | MVDR using Relative Transfer Function |
| SoudenMVDRBeamformer | w = Σₙₙ⁻¹Σₛₛ / Tr(Σₙₙ⁻¹Σₛₛ)u | Souden's formulation of MVDR |
| SDWMWFBeamformer | w = (Σₛₛ + μΣₙₙ)⁻¹Σₛₛ | Speech Distortion Weighted MWF |
| GEVBeamformer | w = MaxEig{Σₙₙ⁻¹Σₛₛ} | Generalized Eigenvalue beamformer |
| GEVDBeamformer | Low-rank approximation based MWF | GEV with low-rank approximation |

Where:
- Σₛₛ: Target speech spatial covariance matrix
- Σₙₙ: Noise spatial covariance matrix
- a: Relative transfer function vector
- u: Reference microphone selection vector
- μ: Speech distortion weight parameter

Sources: [asteroid/dsp/beamforming.py:74-333]()

## Overlap-Add Processing

For processing long audio sequences that exceed the capacity of neural network models, Asteroid provides an overlap-add framework that chunks the audio, processes each chunk, and then recombines them.

```mermaid
flowchart LR
    A["Long Audio Signal"] --> B["Chunk into Segments"]
    B --> C["Apply Window"]
    C --> D["Process Each Segment"]
    D --> E["Apply Window"]
    E --> F["Overlap-Add Reconstruction"]
    F --> G["Reconstructed Long Signal"]
    
    subgraph "Implemented Classes"
        H["LambdaOverlapAdd"]
        I["DualPathProcessing"]
    end
```

### Key Components

1. **LambdaOverlapAdd**: Applies a neural network function to chunks of audio data with overlap-add reconstruction.
   - Handles any callable function (including neural networks)
   - Supports various window functions for smooth transitions
   - Automatically handles proper scaling and overlap

2. **DualPathProcessing**: A specialized form of chunk-based processing inspired by the dual-path RNN architecture.

### Implementation Details

The `LambdaOverlapAdd` class divides the input signal into overlapping chunks, applies the processing function to each chunk, and then reconstructs the output signal by adding the overlapping segments together. This approach enables processing arbitrarily long sequences while maintaining context across chunk boundaries.

The window function (e.g., Hann window) helps ensure smooth transitions between chunks, preventing artifacts at the chunk boundaries. The hop size parameter controls the amount of overlap between consecutive chunks.

Sources: [asteroid/dsp/__init__.py:1-16](), [tests/dsp/overlap_add_test.py:1-19](), [docs/source/package_reference/dsp.rst:19-22]()

## Integration with the Asteroid Framework

The audio processing components are designed to integrate seamlessly with Asteroid's model architecture and training framework.

```mermaid
flowchart TD
    A["Audio Processing Components"] --> B["Models"]
    A --> C["Training"]
    
    B --> D["BaseEncoderMaskerDecoder"]
    D --> E["Encoder"]
    D --> F["Masker"]
    D --> G["Decoder"]
    
    E --> H["Filterbanks"]
    F --> I["Neural Networks"]
    G --> J["Filterbanks"]
    
    K["Multi-Channel Input"] --> L["Beamforming"]
    L --> M["Single-Channel Enhanced Signal"]
    
    N["Long Audio"] --> O["Overlap-Add Processing"]
    O --> P["Processed Long Audio"]
```

The audio processing components fit into the overall framework as follows:

1. **Filterbanks**: Used in encoder-masker-decoder architectures as the encoder and decoder components.

2. **Beamforming**: Used as a pre-processing step for multi-channel inputs or as a post-processing step to enhance separated signals.

3. **Overlap-Add**: Used to process long audio sequences with models designed for shorter segments.

Sources: [asteroid/dsp/__init__.py:1-16](), [docs/source/package_reference/dsp.rst:1-39]()

## Additional Audio Processing Utilities

Asteroid provides additional audio processing utilities for specific tasks:

1. **Mixture Consistency**: Ensures that the separated signals sum to the original mixture.

2. **Voice Activity Detection (VAD)**: Detects regions of speech activity in an audio signal.

3. **Delta Features**: Computes delta and acceleration features from feature vectors.

Sources: [docs/source/package_reference/dsp.rst:29-39](), [asteroid/dsp/__init__.py:1-16]()

## Dependencies

The audio processing components in Asteroid rely on several external libraries:

- **PyTorch**: For tensor operations and automatic differentiation
- **NumPy/SciPy**: For numerical operations
- **asteroid-filterbanks**: For time-frequency transforms
- **torchaudio**: For additional audio processing utilities
- **julius**: For audio resampling and other DSP operations

Sources: [requirements/install.txt:1-12](), [requirements/torchhub.txt:1-11]()

---

