<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/resemble-enhance · page 5 Command Line Interface · fetched 2026-12-09 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemble_enhance/enhancer/__main__.py](resemble_enhance/enhancer/__main__.py)

</details>



This page documents the Command Line Interface (CLI) for Resemble Enhance, which provides a straightforward way to apply audio enhancement and denoising to speech files. The CLI allows users to process audio files in batch mode through the command line without writing any code.

For information about using the Python API directly, see the Enhancer Module documentation [Enhancer Module](#4). For information about the web interface, see [Web Demo](#7).

## Overview

The Resemble Enhance CLI is installed as the `resemble-enhance` command and serves as the primary interface for batch processing audio files. It supports both full enhancement (denoising + enhancement) and denoising-only modes, with various configurable parameters to fine-tune the process.

```mermaid
flowchart TD
    User["User"] -->|"executes"| Command["resemble-enhance command"]
    Command -->|"parses arguments"| ArgumentParser["Argument Parser"]
    ArgumentParser -->|"configures"| EnhancementPipeline["Enhancement Pipeline"]
    EnhancementPipeline -->|"processes files in"| InputDir["Input Directory"]
    EnhancementPipeline -->|"writes results to"| OutputDir["Output Directory"]
    
    subgraph "Processing Options"
        FullEnhancement["Full Enhancement\n(Denoising + Enhancement)"]
        DenoiseOnly["Denoising Only"]
    end
    
    ArgumentParser -->|"determines mode"| ProcessingOptions
    
    EnhancementPipeline -->|"uses"| ModelDownloader["Model Downloader"]
    ModelDownloader -->|"fetches from"| HuggingFace["HuggingFace Repository"]
```

Sources: [README.md:30-38](), [resemble_enhance/enhancer/__main__.py:13-129]()

## Installation

The CLI is automatically installed when you install the `resemble-enhance` package:

```bash
pip install resemble-enhance --upgrade
```

For the latest pre-release version:

```bash
pip install resemble-enhance --upgrade --pre
```

Sources: [README.md:15-26]()

## Basic Usage

### Full Enhancement (Denoising + Enhancement)

To enhance audio files:

```bash
resemble-enhance input_directory output_directory
```

This command processes all audio files in the input directory, applying both denoising and enhancement, and saves the processed files to the output directory.

### Denoising Only

To only remove noise without applying enhancement:

```bash
resemble-enhance input_directory output_directory --denoise_only
```

Sources: [README.md:30-38](), [resemble_enhance/enhancer/__main__.py:30-40]()

## Command Line Arguments

The CLI provides numerous arguments to customize the enhancement process:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `in_dir` | Path | (required) | Path to input audio folder |
| `out_dir` | Path | (required) | Output folder |
| `--run_dir` | Path | None | Path to a custom enhancer model. If None, uses the default pre-trained model |
| `--suffix` | str | ".wav" | Audio file suffix to process |
| `--device` | str | "cuda" | Device to use for computation (cuda/cpu) |
| `--denoise_only` | flag | False | Only apply denoising without enhancement |
| `--lambd` | float | 1.0 | Denoise strength for enhancement (0.0 to 1.0) |
| `--tau` | float | 0.5 | CFM prior temperature (0.0 to 1.0) |
| `--solver` | str | "midpoint" | Numerical solver to use (options: midpoint, rk4, euler) |
| `--nfe` | int | 64 | Number of function evaluations |
| `--parallel_mode` | flag | False | Enables multiple jobs to run in parallel by shuffling input and skipping existing outputs |

Sources: [resemble_enhance/enhancer/__main__.py:15-70]()

## Argument Details and Parameter Effects

### Enhancement Parameters

The enhancement quality and characteristics can be fine-tuned using several parameters:

```mermaid
flowchart LR
    subgraph "CLI Parameters"
        direction TB
        Lambd["--lambd\n(Denoiser Strength)"]
        Tau["--tau\n(CFM Temperature)"]
        Solver["--solver\n(Numerical Method)"]
        NFE["--nfe\n(Function Evaluations)"]
    end

    subgraph "Code Components"
        direction TB
        DenoiserModule["Denoiser Module"]
        LCFM["Latent Conditional\nFlow Matching"]
        CFMSolver["CFM Solver"]
    end

    Lambd -->|"controls"| DenoiserModule
    Tau -->|"configures"| LCFM
    Solver -->|"sets method in"| CFMSolver
    NFE -->|"sets iterations for"| CFMSolver

    DenoiserModule -->|"feeds into"| LCFM
    LCFM -->|"uses"| CFMSolver
    
    subgraph "Effect"
        direction TB
        Quality["Audio Quality"]
        Speed["Processing Speed"]
        Fidelity["Speech Fidelity"]
    end
    
    Lambd -->|"affects"| Fidelity
    Tau -->|"affects"| Quality
    Solver -->|"affects"| Quality
    NFE -->|"affects"| Quality
    NFE -->|"inversely affects"| Speed
```

Sources: [resemble_enhance/enhancer/__main__.py:42-65]()

#### Parameter Details

- **`--lambd` (0.0 to 1.0)**: Controls the denoising strength. Higher values apply stronger denoising.
  
- **`--tau` (0.0 to 1.0)**: Controls the CFM prior temperature, affecting how the enhancement model balances between preserving the original audio characteristics and applying enhancements.
  
- **`--solver`**: Selects the numerical solver method:
  - `midpoint`: Balanced between speed and accuracy (default)
  - `rk4`: Higher accuracy but slower (Runge-Kutta 4th order)
  - `euler`: Faster but less accurate
  
- **`--nfe`**: Number of function evaluations. Higher values typically yield better quality at the cost of slower processing.

### Device Selection

By default, the CLI uses CUDA for GPU acceleration. If CUDA is specified but not available, it automatically falls back to CPU:

```python
if device == "cuda" and not torch.cuda.is_available():
    print("CUDA is not available but --device is set to cuda, using CPU instead")
    device = "cpu"
```

Sources: [resemble_enhance/enhancer/__main__.py:76-78]()

### Parallel Processing Mode

The `--parallel_mode` flag enables a simple form of parallel processing, making it possible to run multiple CLI instances simultaneously on different subsets of files:

- When enabled, the order of file processing is randomized
- Already processed files (those that exist in the output directory) are skipped
- This allows multiple processes to work on the same input directory without conflicts

Sources: [resemble_enhance/enhancer/__main__.py:67-70](), [resemble_enhance/enhancer/__main__.py:86-98]()

## Processing Flow

The CLI processes files in the following sequence:

```mermaid
flowchart TD
    Start["Start CLI"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> SetDevice["Set Processing Device\n(GPU/CPU)"]
    SetDevice --> FindFiles["Find Audio Files in Input Directory"]
    FindFiles --> ProcessFiles["Process Files Loop"]
    
    subgraph "For Each File"
        LoadAudio["Load Audio File"] --> CheckMode["Check Processing Mode"]
        CheckMode -->|"denoise_only=True"| DenoiseOnly["Apply Denoising Only"]
        CheckMode -->|"denoise_only=False"| FullEnhance["Apply Full Enhancement"]
        DenoiseOnly --> SaveResult["Save Result to Output Directory"]
        FullEnhance --> SaveResult
    end
    
    ProcessFiles --> ForEachFile
    ForEachFile --> DisplaySummary["Display Processing Summary"]
    
    subgraph "Full Enhancement"
        ApplyDenoiser["Apply Denoiser"] --> ConvertToMel["Convert to Mel-Spectrogram"]
        ConvertToMel --> ApplyLCFM["Apply Latent CFM"]
        ApplyLCFM --> ApplyVocoder["Apply UnivNet Vocoder"]
    end
    
    FullEnhance -.- FullEnhancement
```

Sources: [resemble_enhance/enhancer/__main__.py:80-125]()

## Examples

### Basic Enhancement

Process all WAV files in the input directory with default settings:

```bash
resemble-enhance ~/audio/raw ~/audio/enhanced
```

### Denoising Only

Remove noise from files without enhancing them:

```bash
resemble-enhance ~/audio/raw ~/audio/denoised --denoise_only
```

### Custom Enhancement Settings

Adjust enhancement quality with custom parameters:

```bash
resemble-enhance ~/audio/raw ~/audio/enhanced_custom --nfe 128 --solver rk4 --tau 0.7 --lambd 0.8
```

### Process MP3 Files

Process MP3 files instead of the default WAV files:

```bash
resemble-enhance ~/audio/raw ~/audio/enhanced --suffix .mp3
```

### Parallel Processing

Run multiple instances of the CLI in parallel:

```bash
# Terminal 1
resemble-enhance ~/audio/raw ~/audio/enhanced --parallel_mode

# Terminal 2
resemble-enhance ~/audio/raw ~/audio/enhanced --parallel_mode
```

Sources: [README.md:30-38](), [resemble_enhance/enhancer/__main__.py:13-129]()

## Debugging and Troubleshooting

The CLI provides progress information using a progress bar from the tqdm library. Upon completion, it displays a summary of the processed files and the total processing time.

If you encounter issues:

1. Verify your input files are in the correct format (default is WAV)
2. Ensure you have sufficient disk space for output files
3. For CUDA errors, try the CPU mode using `--device cpu`
4. Increase available memory by processing smaller batches of files

Sources: [resemble_enhance/enhancer/__main__.py:93-125]()

---

