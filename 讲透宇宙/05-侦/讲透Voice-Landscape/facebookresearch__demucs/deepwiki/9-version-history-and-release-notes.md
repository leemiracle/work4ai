<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 9 Version History and Release Notes · fetched 2026-12-09 -->

# Version History and Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demucs/__init__.py](demucs/__init__.py)
- [docs/release.md](docs/release.md)

</details>



This page documents the evolution of Demucs through its major and minor releases, highlighting significant features, improvements, and breaking changes in each version. For information about installation instructions, see [Installation](#2), and for model architecture details, see [Model Architecture](#5).

## Version Timeline Overview

Demucs has evolved through several major versions, each introducing significant improvements to separation quality, model architecture, and usability features.

```mermaid
timeline
    title "Demucs Version Evolution"
    section Major Versions
        April 2021 : "v2.0.0" : "Major rewrite with new augmentations"
        November 2021 : "v3.0.1" : "Hybrid domain separation"
        December 2022 : "v4.0.0" : "Hybrid Transformer architecture"
    section Current
        September 2023 : "v4.0.1" : "Memory optimization, FLAC support"
        Present : "v4.1.0a2" : "API improvements, additional separation methods"
```

Sources: [docs/release.md:34-93](). [demucs/__init__.py:7]()

## Major Versions and Architectural Evolution

Demucs has undergone significant architectural changes across its major versions, with each iteration improving separation quality and introducing new capabilities.

```mermaid
graph TD
    subgraph "Version 2.x"
        v2["Demucs v2.0.0 (April 2021)"]
        aug["New augmentations:<br>- Random scaling<br>- Pitch & tempo augmentation"]
        quant["Quantized models (DiffQ)<br>Model size: 150MB"]
        v2 --- aug
        v2 --- quant
        v2 --- overlap["Overlap mode for separation<br>(25% overlap)"]
    end
    
    subgraph "Version 3.x"
        v3["Demucs v3.0.1 (November 2021)"]
        hybrid["Hybrid Domain Separation<br>(time & frequency domain)"]
        v3 --- hybrid
        v3 --- memory["Memory usage improvements"]
    end
    
    subgraph "Version 4.x"
        v4["Demucs v4.0.0 (December 2022)"]
        transformer["Hybrid Transformer architecture<br>(HTDemucs)"]
        v4 --- transformer
        v4 --- sixstem["Six-source separation model<br>(htdemucs_6s)"]
        v4 --- torch["Torchaudio implementation support"]
    end
    
    v2 --> v3
    v3 --> v4
```

Sources: [docs/release.md:34-41](), [docs/release.md:72-76](), [docs/release.md:91-112]()

## Feature Evolution by Version

The following table summarizes key features introduced in each significant version:

| Version | Release Date | Key Features | Python Requirements |
|---------|--------------|--------------|---------------------|
| v4.1.0a2 | Current | API improvements, Additional separation methods | Python 3.8+ |
| v4.0.1 | Sept 2023 | FLAC output support, Memory optimizations, CPU/MPS device improvements | Python 3.8+ |
| v4.0.0 | Dec 2022 | Hybrid Transformer model, 6-source separation model, Torchaudio implementation | Python 3.8+ |
| v3.0.6 | Nov 2022 | Customizable output path | Python 3.7+ |
| v3.0.5 | Aug 2022 | Customizable segment length | Python 3.7+ |
| v3.0.4 | Feb 2022 | Two-stem separation mode, Output format options | Python 3.7+ |
| v3.0.3 | Dec 2021 | Improved memory usage, Multithreaded CPU evaluation | Python 3.7+ |
| v3.0.1 | Nov 2021 | Hybrid domain separation | Python 3.7+ |
| v2.0.2 | May 2021 | FFmpeg priority for audio processing | Python 3.7+ |
| v2.0.1 | May 2021 | MusDB HQ support, Custom WAV dataset support | Python 3.7+ |
| v2.0.0 | Apr 2021 | On-the-fly resampling, Audio augmentations, Quantized models | Python 3.7+ |

Sources: [docs/release.md:3-112](), [demucs/__init__.py:7]()

## Detailed Version History

### Version 4.x Series: Transformer-based Models

#### v4.1.0a2 (Current Development)

The current development version introduces:

- Addition of `api.py` for easier integration with other programs
- New `--other-method` option with three approaches for handling non-targeted stems:
  - `add`: Sum up all other stems
  - `minus`: Subtract specific stem from original track
  - `none`: Discard other stems
- Support for `HTDemucs` type in the `AnyModel` type alias

Sources: [docs/release.md:3-15](), [demucs/__init__.py:7]()

#### v4.0.1 (September 8, 2023)

This release dropped Python 3.7 support and introduced:

- Support for `segment` parameter in HTDemucs models
- FLAC (Free Lossless Audio Codec) output format
- MPS device optimization (uses CPU for complex numbers, GPU for other computations)
- Memory usage optimizations
- Customizable MP3 preset settings
- Made the `diffq` dependency optional

Sources: [docs/release.md:17-32]()

#### v4.0.0 (December 7, 2022)

Major release introducing the transformer-based architecture:

- Hybrid Transformer Demucs model (HTDemucs)
- Support for Torchaudio implementation of HDemucs
- Experimental 6-source model (`htdemucs_6s`) that separates:
  - drums
  - bass
  - other
  - vocals
  - piano
  - guitar

Sources: [docs/release.md:34-41]()

### Version 3.x Series: Hybrid Domain Separation

```mermaid
graph LR
    subgraph "v3.x Component Evolution"
        input["Input Audio"]
        
        subgraph "v3.0.1: Hybrid Domain Architecture"
            time["Time Domain Branch"]
            freq["Frequency Domain Branch"]
            hybrid["Hybrid Combination"]
        end
        
        subgraph "v3.0.3-v3.0.6: Usability Improvements"
            mem["Memory Optimization"]
            mt["Multi-threaded CPU"]
            segment["Custom Segment Length"]
            output["Custom Output Paths"]
        end
        
        subgraph "v3.0.4: Output Options"
            two["Two-stem Mode"]
            fmt["Output Format Options:<br>- float32<br>- int24<br>- clip-mode"]
        end
        
        input --> time
        input --> freq
        time --> hybrid
        freq --> hybrid
        hybrid --> mem
        mem --> segment
        segment --> output
        hybrid --> two
        two --> fmt
    end
```

Sources: [docs/release.md:42-76]()

#### v3.0.6 (November 16, 2022)
- Added option to customize output path of stems
- Fixed bug in pad1d causing occasional failures

#### v3.0.5 (August 17, 2022)
- Added `--segment` flag to customize segment length and reduce memory usage
- Fixed reflect padding bug on small inputs
- Compatibility with PyTorch 1.12

#### v3.0.4 (February 24, 2022)
- Added option to split into two stems (e.g., vocals vs. non-vocals)
- Added `--float32`, `--int24`, and `--clip-mode` options for output customization

#### v3.0.3 (December 2, 2021)
- Fixed bug in weights used for different sources
- Drastically improved memory usage on GPU for long files
- Added multithreaded evaluation on CPU (`-j` option)

#### v3.0.1 (November 12, 2021)
- Released Demucs v3 with hybrid domain separation
- Dropped support for Conv-Tasnet and non-HQ MusDB dataset training

Sources: [docs/release.md:42-76]()

### Version 2.x Series: Foundational Improvements

```mermaid
graph TD
    subgraph "v2.x Feature Evolution"
        v2["Demucs v2.0.0"]
        
        audio["Audio Processing"]
        model["Model Improvements"]
        train["Training Enhancements"]
        dist["Distribution Improvements"]
        
        v2 --> audio
        v2 --> model
        v2 --> train
        v2 --> dist
        
        audio --> resample["On-the-fly Resampling (2x)"]
        audio --> overlap["25% Overlap Mode"]
        audio --> ffmpeg["FFmpeg Priority"]
        
        model --> channels["Reduced Channels: 100→64"]
        model --> size["Smaller Model: 2.4GB→1GB"]
        model --> quant["Quantized Model: 150MB (DiffQ)"]
        
        train --> scale["Random Source Scaling"]
        train --> pitch["Pitch & Tempo Augmentation"]
        train --> hq["MusDB HQ Support"]
        train --> wav["Custom WAV Dataset Support"]
        
        dist --> hub["TorchHub Integration"]
        dist --> pypi["PyPI Packaging"]
    end
```

Sources: [docs/release.md:77-112]()

#### v2.0.2 (May 26, 2021)
- Fixed issues in Tasnet
- Prioritized FFmpeg over torchaudio to avoid small shifts in MP3 data

#### v2.0.1 (May 11, 2021)
- Added MusDB HQ support
- Added custom WAV dataset support
- Fixed padding issues with MP3 files and torchaudio reading
- Updated pre-trained Demucs model

#### v2.0.0 (April 28, 2021)
Major release with many breaking changes:
- On-the-fly resampling by a factor of 2 (improved SDR by ~0.3 points)
- Random scaling of each source (from Uhlich et al. 2017)
- Random pitch and tempo augmentation (from Cohen-Hadria et al. 2019)
- Reduced model size from 2.4GB to 1GB (64 channels instead of 100)
- Improved SDR from 5.6 to 6.3 when trained only on MusDB
- Added quantized model using DiffQ (150MB size)
- Added TorchHub interface for pre-trained models
- Added overlap mode for separation (25% overlap) to limit inconsistencies at frame boundaries

Sources: [docs/release.md:77-112]()

## Breaking Changes and Compatibility Notes

```mermaid
graph TD
    subgraph "Breaking Changes Timeline"
        py37["Python 3.7 Support"]
        convt["Conv-Tasnet Support"]
        musdb["Non-HQ MusDB Support"]
        
        py37 --- drop37["Dropped in v4.0.1 (Sept 2023)"]
        convt --- dropconv["Dropped in v3.0.1 (Nov 2021)"]
        musdb --- dropmusdb["Dropped in v3.0.1 (Nov 2021)"]
        
        major["Major API Changes"]
        major --- v2["v2.0.0: Complete rewrite"]
        
        dep["Dependencies"]
        dep --- torch["PyTorch 1.12+ (v3.0.5)"]
        dep --- diffq["diffq became optional (v4.0.1)"]
    end
```

Sources: [docs/release.md:17-19](), [docs/release.md:72-76](), [docs/release.md:91-94]()

### Key Compatibility Notes:

1. **Python Version Requirements**:
   - v4.0.1 and later: Python 3.8+
   - v3.0.1 - v4.0.0: Python 3.7+

2. **Dropped Features**:
   - v3.0.1: Dropped Conv-Tasnet support
   - v3.0.1: Dropped training on non-HQ MusDB dataset

3. **Major Rewrites**:
   - v2.0.0: Complete rewrite with breaking changes requiring fresh installation

4. **Dependencies**:
   - v4.0.1: Made diffq optional (with error message if needed but not installed)
   - v3.0.5: Compatible with PyTorch 1.12+

Sources: [docs/release.md:17-19](), [docs/release.md:72-76](), [docs/release.md:91-94]()

## Model Capability Evolution

The following table shows how model capabilities have evolved across versions:

| Version | Model Architecture | Sources | Model Size | SDR Performance | Key Features |
|---------|-------------------|---------|------------|-----------------|--------------|
| v4.0.0+ | HTDemucs (Hybrid Transformer) | 4 or 6 | Not specified | Not specified | Transformer architecture, 6-source option |
| v3.0.1+ | HDemucs (Hybrid Domain) | 4 | Not specified | Not specified | Time + frequency domain processing |
| v2.0.0+ | Demucs (Improved) | 4 | 1GB (64 channels) | 6.3 SDR | Advanced augmentations |
| v2.0.0+ | Demucs (Quantized) | 4 | 150MB | Similar to full model | DiffQ quantization |
| Pre-v2.0.0 | Demucs (Original) | 4 | 2.4GB (100 channels) | 5.6 SDR | Time domain processing only |

Sources: [docs/release.md:34-41](), [docs/release.md:72-76](), [docs/release.md:91-112]()

## Feature Availability by Version

This table highlights when specific features became available:

| Feature | Introduced In | Notes |
|---------|---------------|-------|
| Python API | v4.1.0a1 | Dedicated API for integration with other programs |
| Six-source separation | v4.0.0 | Added piano and guitar as separate sources |
| FLAC output | v4.0.1 | Added lossless compression option |
| Customizable output path | v3.0.6 | Control over where stems are saved |
| Customizable segment length | v3.0.5 | Memory usage control via `--segment` flag |
| Two-stem mode | v3.0.4 | Extract one source vs. everything else |
| Multi-threaded CPU processing | v3.0.3 | Added with `-j` option |
| Hybrid domain separation | v3.0.1 | Combined time and frequency domain processing |
| Custom WAV dataset support | v2.0.1 | Train on custom datasets |
| Quantized models | v2.0.0 | 150MB model size using DiffQ |
| TorchHub integration | v2.0.0 | Simplified model loading |
| Overlap mode | v2.0.0 | 25% overlap to reduce boundary artifacts |

Sources: [docs/release.md:3-112]()