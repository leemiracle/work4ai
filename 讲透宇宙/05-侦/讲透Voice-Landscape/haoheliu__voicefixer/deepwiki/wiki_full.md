# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to VoiceFixer, a speech restoration system designed to restore degraded human speech regardless of the severity or type of degradation. It covers the system's purpose, core capabilities, architecture, and available interfaces.

For installation instructions, see [Installation & Setup](#1.1).

## What is VoiceFixer?

VoiceFixer is a neural network-based audio restoration tool that aims to enhance degraded speech recordings. It combines a specialized analysis module with a neural vocoder to restore speech affected by various types of degradation, including:

- Noise
- Reverberation
- Low resolution (2kHz to 44.1kHz)
- Clipping (0.1-1.0 threshold)

The system provides a unified approach to speech restoration, handling multiple types of degradation within a single model.

Sources: [README.md:14-16]()

## Key Components

VoiceFixer consists of two main components:

1. **Pretrained VoiceFixer Model**: The analysis module for speech restoration
2. **Universal Neural Vocoder**: A 44.1kHz speaker-independent neural vocoder for high-quality audio synthesis

```mermaid
flowchart TD
    subgraph "VoiceFixer System"
        input["Input Audio\n(Degraded Speech)"] --> analysis["Analysis Module\n(VoiceFixer Model)"]
        analysis --> melspec["Enhanced Mel Spectrogram"]
        melspec --> vocoder["Neural Vocoder\n(44.1kHz Universal)"]
        vocoder --> output["Restored Audio\n(High Quality Speech)"]
    end
```

Sources: [README.md:18-20]()

## Processing Pipeline

The VoiceFixer processing pipeline follows these steps:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Frequency-Domain\nConversion"]
    B --> C["Mel Spectrogram\nGeneration"]
    C --> D["VoiceFixer Model\nProcessing"]
    D --> E["Enhanced Mel\nSpectrogram"]
    E --> F["Neural Vocoding"]
    F --> G["Restored Audio"]
```

VoiceFixer first converts the input audio to a mel spectrogram representation. The specialized neural network then enhances this representation by removing degradations. Finally, the neural vocoder converts the enhanced mel spectrogram back to a high-quality audio waveform at 44.1kHz.

## Processing Modes

VoiceFixer supports three different processing modes to handle various degradation scenarios:

| Mode | Description | Use Case |
|------|-------------|----------|
| 0 | Original Model | Default recommendation for most cases |
| 1 | With Preprocessing | Adds preprocessing to remove higher frequencies |
| 2 | Train Mode | May work better on severely degraded real speech |

Sources: [README.md:43-50]()

## Available Interfaces

VoiceFixer can be accessed through multiple interfaces:

```mermaid
flowchart TD
    VF["VoiceFixer"] --> CLI["Command Line Interface"]
    VF --> API["Python API"]
    VF --> WebUI["Streamlit Web UI"]
    VF --> Docker["Docker Container"]
```

### Command Line Interface

The command line tool allows for quick processing of individual files or entire folders:

```bash
# Process a single file
voicefixer --infile input.wav --outfile output.wav --mode 0

# Process a folder
voicefixer --infolder /path/to/input --outfolder /path/to/output
```

Sources: [README.md:52-92]()

### Python API

VoiceFixer can be used programmatically through its Python API:

```python
from voicefixer import VoiceFixer

# Initialize
voicefixer = VoiceFixer()

# Restore audio
voicefixer.restore(input="input.wav", 
                  output="output.wav", 
                  cuda=False,  # GPU acceleration
                  mode=0)      # Processing mode
```

Sources: [README.md:129-154]()

### Web Interface

A Streamlit-based web interface provides an interactive way to process audio files:

```bash
streamlit run test/streamlit.py
```

Sources: [README.md:93-123]()

### Docker

VoiceFixer can be deployed via Docker for a consistent environment:

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu --infile data/input.wav --outfile data/output.wav
```

Sources: [README.md:192-226]()

## Technical Architecture

The system is built with a modular design that separates analysis and synthesis:

```mermaid
classDiagram
    class VoiceFixer {
        +restore(input, output, cuda, mode, vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, vocoder_func)
        -_load_wav(path, sample_rate, threshold)
        -_pre(model, input, cuda)
        +remove_higher_frequency(wav, ratio)
    }
    
    class Vocoder {
        +sample_rate
        +forward(mel, cuda)
        +oracle(fpath, out_path, cuda)
    }
    
    class FDomainHelper {
        +complex_spectrogram(input, eps)
        +spectrogram(input, eps)
        +wav_to_spectrogram_phase(input, eps)
    }
    
    VoiceFixer --> FDomainHelper : uses
    VoiceFixer --> Vocoder : uses
```

This modular architecture allows for flexibility, such as the ability to use custom vocoders by providing a specialized helper function that converts mel spectrograms to audio waveforms.

Sources: [README.md:230-255]()

## Additional Information

For more detailed information on specific aspects of VoiceFixer, refer to these pages:

- [Architecture](#2): Detailed system architecture and component relationships
- [Core Components](#3): In-depth information about each component
- [Interfaces](#4): Comprehensive guides for each interface
- [Deployment](#5): Deployment options and considerations

VoiceFixer is available under the MIT License and provides pretrained models for immediate use.

Sources: [LICENSE:1-22]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up VoiceFixer in various environments. VoiceFixer is a tool for restoring degraded human speech, capable of handling noise, reverberation, low resolution (2kHz~44.1kHz) and clipping effects. For information about how to use VoiceFixer after installation, see [Command Line Interface](#4.1) or [Python API](#4.2).

## System Requirements

- Python 3.7 or higher
- Internet connection (for automatic model weight download)
- Sufficient disk space (~1GB for model weights)

```mermaid
flowchart LR
    subgraph "System Requirements"
        python["Python ≥ 3.7.0"]
        disk["Disk Space (~1GB)"]
        internet["Internet Connection"]
    end
    
    subgraph "Dependencies"
        torch["torch ≥ 1.7.0"]
        librosa["librosa"]
        torchlibrosa["torchlibrosa"]
        streamlit["streamlit ≥ 1.12.0"]
        other["Other dependencies"]
    end
    
    python --> VoiceFixer
    disk --> VoiceFixer
    internet --> VoiceFixer
    Dependencies --> VoiceFixer
    
    VoiceFixer --> CLI["Command Line Interface"]
    VoiceFixer --> API["Python API"]
    VoiceFixer --> WebUI["Web UI (Streamlit)"]
    VoiceFixer --> Docker["Docker Container"]
```

Sources: [setup.py:33-46](). [README.md:52-192]()

## Standard Installation Methods

### Via pip (Recommended)

You can install VoiceFixer directly from PyPI:

```bash
pip install voicefixer
```

### Via pip from GitHub

Alternatively, you can install the latest version directly from GitHub:

```bash
pip install git+https://github.com/haoheliu/voicefixer.git
```

Sources: [README.md:54-56](), [README.md:99-100]()

### Dependencies

VoiceFixer depends on the following Python packages, which will be automatically installed during the pip installation:

| Dependency | Purpose |
|------------|---------|
| librosa | Audio processing utilities |
| matplotlib | Visualization tools |
| torch (≥1.7.0) | Deep learning framework |
| progressbar | Progress display |
| torchlibrosa | Audio processing for PyTorch |
| GitPython | Git operations |
| streamlit (≥1.12.0) | Web interface |
| pyyaml | Configuration file parsing |

Sources: [setup.py:36-46]()

## Installation Verification

After installation, you can verify that VoiceFixer is working correctly by running:

```bash
git clone https://github.com/haoheliu/voicefixer.git
cd voicefixer
python3 test/test.py
```

A successful test should display:
```
Initializing VoiceFixer...
Test voicefixer mode 0, Pass
Test voicefixer mode 1, Pass
Test voicefixer mode 2, Pass
Initializing 44.1kHz speech vocoder...
Test vocoder using groundtruth mel spectrogram...
Pass
```

Sources: [README.md:139-151]()

## Web UI Setup (Streamlit)

VoiceFixer provides a web-based user interface powered by Streamlit:

```mermaid
flowchart TD
    install["Install VoiceFixer"]
    clone["Clone Repository"]
    run["Run Streamlit App"]
    web["Web Browser Interface"]
    process["Process Audio Files"]
    
    install --> clone
    clone --> run
    run --> web
    web --> process
    
    subgraph "Setup Flow"
        install
        clone
        run
    end
    
    subgraph "User Interaction"
        web
        process
    end
```

1. Install VoiceFixer via pip
2. Clone the repository:
   ```bash
   git clone https://github.com/haoheliu/voicefixer.git
   cd voicefixer
   ```
3. Start the Streamlit web app:
   ```bash
   streamlit run test/streamlit.py
   ```

**Note**: On first run, the web page may remain blank for several minutes while the models are being downloaded. Check the terminal for download progress.

Sources: [README.md:94-121]()

## Docker Setup

For containerized deployment, VoiceFixer provides Docker support:

```mermaid
flowchart LR
    build["Build Docker Image"]
    run["Run Container"]
    process["Process Audio"]
    
    build --> run
    run --> process
    
    subgraph "Docker Process"
        direction TB
        build["docker build -t voicefixer:cpu ."]
        run["docker run with volume mount"]
    end
    
    subgraph "Container"
        direction TB
        VoiceFixer
        CLI["CLI Tool"]
    end
    
    run --> CLI
    CLI --> VoiceFixer
```

### Building the Docker Image

```bash
cd voicefixer
docker build -t voicefixer:cpu .
```

### Running the Container

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu --infile data/my-input.wav --outfile data/my-output.wav
```

### Using Wrapper Scripts (Linux and MacOS)

Build:
```bash
./docker-build-local.sh
```

Run:
```bash
./run.sh --infile data/my-input.wav --outfile data/my-output.wav
```

Sources: [README.md:192-226]()

## Model Weights Management

VoiceFixer automatically downloads and caches model weights on first use. This process happens transparently but may take time initially.

### Pre-loading Weights

You can pre-load the model weights without processing any files:

```bash
voicefixer --weight_prepare
```

This is useful for preparing the system before actual use.

### Manual Weight Download (For Users in China)

If you experience difficulty downloading checkpoints, alternative download links are available:

1. Download checkpoints from [Baidu Cloud (提取密码: qis6)](https://pan.baidu.com/s/194ufkUR_PYf1nE1KqkEZjQ)
2. Place **vf.ckpt** in `~/.cache/voicefixer/analysis_module/checkpoints/`
3. Place **model.ckpt-1490000_trimed.pt** in `~/.cache/voicefixer/synthesis_module/44100/`

Note: `~` represents your home directory.

```mermaid
flowchart TD
    subgraph "File Placement Structure"
        direction TB
        home["User Home Directory (~)"]
        cache[".cache"]
        vf["voicefixer"]
        am["analysis_module"]
        ckpt["checkpoints"]
        vfckpt["vf.ckpt"]
        sm["synthesis_module"]
        rate["44100"]
        modelckpt["model.ckpt-1490000_trimed.pt"]
        
        home --> cache
        cache --> vf
        vf --> am
        vf --> sm
        am --> ckpt
        ckpt --> vfckpt
        sm --> rate
        rate --> modelckpt
    end
```

Sources: [README.md:125-128](), [README.md:84-86]()

## Special Notes for Windows Users

Windows users need to install [WGET](https://eternallybored.org/misc/wget) and add it to the system path to enable automatic model downloading.

Sources: [README.md:110]()

## Troubleshooting

If you encounter issues during installation or setup:

1. Ensure you have the correct Python version (3.7+)
2. Check that all dependencies were installed correctly
3. For model download issues, try the manual download method
4. For Windows users, verify WGET is installed and in the system path

Sources: [README.md:125-128]()

---

# Page: License & Contribution

# License & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document details the licensing information for the VoiceFixer project and provides guidelines for contributing to the codebase. For information about installation and setup, see [Installation & Setup](#1.1).

## License Information

VoiceFixer is released under the MIT License, which is a permissive open-source license allowing for significant freedom in using, modifying, and distributing the software.

### MIT License Terms

```
MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE]()

## Citing VoiceFixer

If you use VoiceFixer in your research or projects, please cite the following paper:

```bibtex
@misc{liu2021voicefixer,   
    title={VoiceFixer: Toward General Speech Restoration With Neural Vocoder},   
    author={Haohe Liu and Qiuqiang Kong and Qiao Tian and Yan Zhao and DeLiang Wang and Chuanzeng Huang and Yuxuan Wang},  
    year={2021},  
    eprint={2109.13731},  
    archivePrefix={arXiv},  
    primaryClass={cs.SD}  
}
```

Sources: [README.md:26-35]()

## Contribution Guidelines

### Contribution Flow

The diagram below illustrates the general workflow for contributing to the VoiceFixer project:

```mermaid
flowchart LR
    A["Find Issue or<br>Improvement Idea"] --> B["Fork Repository"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Submit Pull Request"]
    F --> G["Code Review"]
    G --> H["Merge into Main"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```

Sources: [CHANGELOG.md]()

### Areas for Contribution

VoiceFixer welcomes contributions in various areas of the codebase:

```mermaid
graph TD
    VF["VoiceFixer Project"]
    
    VF --> CoreComp["Core Components"]
    VF --> UI["User Interfaces"]
    VF --> Doc["Documentation"]
    VF --> Test["Testing"]
    VF --> Depl["Deployment"]
    
    CoreComp --> AM["Analysis Module<br>Sound restoration logic"]
    CoreComp --> VM["Vocoder Module<br>Audio synthesis"]
    
    UI --> CLI["Command Line Interface"]
    UI --> PyAPI["Python API"]
    UI --> WebUI["Streamlit Web UI"]
    
    Depl --> Docker["Docker Support"]
    
    style VF fill:none
    style CoreComp fill:none
    style UI fill:none
    style Doc fill:none
    style Test fill:none
    style Depl fill:none
    style AM fill:none
    style VM fill:none
    style CLI fill:none
    style PyAPI fill:none
    style WebUI fill:none
    style Docker fill:none
```

Sources: [README.md]()

### Types of Contributions

| Contribution Type | Description | Examples from Change Log |
|-------------------|-------------|--------------------------|
| Bug Fixes | Resolving issues in existing functionality | Fix for newer librosa compatibility |
| Feature Additions | New capabilities for users | Command line voicefixer tool |
| Documentation | Improving or adding documentation | Clarified run modes in documentation |
| Infrastructure | Improving build, deployment, or testing | Added Dockerfile for replicable environment |
| Performance | Making the system faster or more efficient | Optimizations of processing pipelines |

Sources: [CHANGELOG.md:3-27]()

## Recent Contributors

VoiceFixer has benefited from several contributors who have helped improve the project:

1. **@haoheliu** (Project Creator)
   - Created the VoiceFixer project
   - Fixed bugs on command line tool for Windows users
   - Added command line voicefixer tool to the pip package

2. **@manmay-nakhashi**
   - Fixed support for newer `librosa` library

3. **@francocm**
   - Integrated fixes for newer library support
   - Fixed compatibility with newer NumPy interfaces
   - Added ability to initialize weights only
   - Added Docker support
   - Improved documentation

Sources: [CHANGELOG.md:3-27]()

## How to Contribute

### Setting Up the Development Environment

1. Fork the repository from https://github.com/haoheliu/voicefixer
2. Clone your fork locally
3. Install dependencies:
   ```
   pip install -e .
   ```

### Making and Submitting Changes

1. Create a branch for your changes
2. Make your changes with appropriate tests
3. Run tests to ensure functionality
4. Submit a pull request to the main repository

### Coding Standards

When contributing to VoiceFixer, please:

- Follow PEP 8 Python style guidelines
- Add tests for new functionality
- Update documentation to reflect changes
- Add an entry to the CHANGELOG.md file describing your changes

## Support and Sponsorship

If you find VoiceFixer helpful, you can support the project by:

1. **Citing the paper** in your work
2. **Contributing code improvements** via pull requests
3. **Financial support** through "Buy Me A Coffee"

```mermaid
graph LR
    A["Support Options"]
    A --> B["Code<br>Contributions"]
    A --> C["Citation in<br>Academic Work"]
    A --> D["Financial<br>Support"]
    
    B --> B1["Pull Requests"]
    B --> B2["Bug Reports"]
    
    C --> C1["Use Citation<br>Format"]
    
    D --> D1["Buy Me A Coffee"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style B1 fill:none
    style B2 fill:none
    style C1 fill:none
    style D1 fill:none
```

Sources: [README.md:24-25]()

## Related Resources

- VoiceFixer training repository: https://github.com/haoheliu/voicefixer_main.git
- Demo page: https://haoheliu.github.io/demopage-voicefixer/

Sources: [README.md:257-258]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [voicefixer/base.py](voicefixer/base.py)
- [voicefixer/restorer/model.py](voicefixer/restorer/model.py)
- [voicefixer/tools/mel_scale.py](voicefixer/tools/mel_scale.py)
- [voicefixer/vocoder/base.py](voicefixer/vocoder/base.py)

</details>



This document describes the high-level architecture of VoiceFixer, explaining how the different components work together to restore degraded audio. It focuses on the system's core modules, data flow, and processing pipeline. For information about installation and usage, see [Installation & Setup](#1.1).

## System Architecture Overview

VoiceFixer is designed with a modular architecture that separates audio analysis (degradation assessment and restoration) from synthesis (vocoding). This separation allows each component to be optimized independently while maintaining a cohesive workflow.

```mermaid
graph TD
    subgraph "VoiceFixer System"
        input["Input Audio"] --> vf["VoiceFixer Class"]
        
        subgraph "Analysis Module"
            vf --> sp["Spectrogram Conversion"]
            sp --> mel["Mel Spectrogram Transformation"]
            mel --> gen["Generator (Restoration)"]
        end
        
        subgraph "Synthesis Module"
            gen --> voc["Vocoder"]
        end
        
        voc --> output["Restored Audio"]
    end
    
    subgraph "Processing Modes"
        mode0["Mode 0: Original Model"]
        mode1["Mode 1: With Preprocessing"]
        mode2["Mode 2: Train Mode"]
        
        vf --- mode0
        vf --- mode1
        vf --- mode2
    end
```

The architecture consists of two main modules:
1. **Analysis Module**: Converts input audio to spectrogram representations and applies neural network-based restoration.
2. **Synthesis Module**: Transforms the restored representations back to audio waveforms.

Sources: [voicefixer/base.py:10-146](), [voicefixer/restorer/model.py:123-406](), [voicefixer/vocoder/base.py:10-57]()

## Core Components

VoiceFixer's architecture is built around several key components that handle different aspects of the audio restoration process:

```mermaid
classDiagram
    class VoiceFixer {
        +restore(input, output, cuda, mode, your_vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, your_vocoder_func)
        -_pre(model, input, cuda)
        -_load_wav(path, sample_rate, threshold)
        +remove_higher_frequency(wav, ratio)
    }
    
    class FDomainHelper {
        +wav_to_spectrogram_phase(input)
        +complex_spectrogram(input, eps)
        +spectrogram(input, eps)
    }
    
    class MelScale {
        +forward(specgram)
    }
    
    class Generator {
        +forward(sp, mel_orig)
        +denoiser
        +unet
    }
    
    class Vocoder {
        +forward(mel, cuda)
        +oracle(fpath, out_path, cuda)
        -_load_pretrain(pth)
        +sample_rate
    }
    
    VoiceFixer --> FDomainHelper : uses
    VoiceFixer --> MelScale : uses
    VoiceFixer --> Generator : contains
    VoiceFixer --> Vocoder : uses
```

### 1. VoiceFixer Class
The main entry point for audio restoration. It coordinates the flow between components and provides the public API for restoring audio files.

Key methods:
- `restore()`: Restores audio from a file
- `restore_inmem()`: Restores audio from memory
- `remove_higher_frequency()`: Used in preprocessing (mode 1)

### 2. FDomainHelper
Handles conversion between time-domain (waveform) and frequency-domain (spectrogram) representations.

### 3. MelScale
Converts linear-scale spectrograms to mel-scale spectrograms, which better represent human auditory perception.

### 4. Generator
The neural network responsible for the actual restoration process. It has two main components:
- `denoiser`: A sequence of neural network layers that clean the audio representation
- `unet`: A U-Net architecture that enhances the audio details

### 5. Vocoder
Converts mel spectrograms back to time-domain audio waveforms.

Sources: [voicefixer/base.py:10-146](), [voicefixer/restorer/model.py:65-113](), [voicefixer/vocoder/base.py:10-78](), [voicefixer/tools/mel_scale.py:9-79]()

## Audio Processing Pipeline

The VoiceFixer audio processing pipeline transforms degraded audio through several stages to produce high-quality output:

```mermaid
flowchart LR
    A["Input Audio Waveform"] --> B["Split into Segments"]
    B --> C["Mode-specific Preprocessing"]
    
    subgraph "Analysis Module"
        C --> D["STFT\n(Short-Time Fourier Transform)"]
        D --> E["Linear Spectrogram"]
        E --> F["Mel Spectrogram"]
        F --> G["Neural Restoration\n(Generator)"]
    end
    
    subgraph "Synthesis Module"
        G --> H["Enhanced Mel Spectrogram"]
        H --> I["Neural Vocoder"]
    end
    
    I --> J["Restored Audio Segments"]
    J --> K["Merge Segments"]
    K --> L["Output Audio Waveform"]
```

### Detailed Pipeline Steps:

1. **Input Segmentation**:
   - Long audio files are split into 30-second segments for efficient processing.

2. **Mode-specific Preprocessing**:
   - If using mode 1, higher frequencies are removed using the `remove_higher_frequency()` method.

3. **Spectrogram Conversion**:
   - The `FDomainHelper` converts audio to a spectrogram using Short-Time Fourier Transform (STFT).

4. **Mel Transformation**:
   - The linear spectrogram is converted to a mel spectrogram using the `MelScale` class.

5. **Neural Restoration**:
   - The `Generator` model processes the mel spectrogram to remove degradation.
   - First, the denoiser cleans the representation.
   - Then, the UNet enhances the details.

6. **Vocoding**:
   - The enhanced mel spectrogram is converted back to audio using the neural vocoder.

7. **Segment Merging**:
   - The processed segments are combined into the final output.

Sources: [voicefixer/base.py:106-146](), [voicefixer/restorer/model.py:390-405](), [voicefixer/vocoder/base.py:42-57]()

## Processing Modes

VoiceFixer offers three processing modes to handle different types of audio degradation:

| Mode | Description | Implementation |
|------|-------------|----------------|
| Mode 0 | Original Model | Uses the base restoration pipeline without special preprocessing |
| Mode 1 | Add Preprocessing | Applies `remove_higher_frequency()` to filter out high-frequency content before restoration |
| Mode 2 | Train Mode | Puts the model in training mode, which can sometimes work better on severely degraded speech |

```mermaid
flowchart TB
    A["Input Audio"] --> B{"Select Mode"}
    
    B -->|"Mode 0"| C["Standard Processing"]
    B -->|"Mode 1"| D["Remove Higher Frequencies\nThen Process"]
    B -->|"Mode 2"| E["Use Training Mode\nFor Processing"]
    
    C --> F["Neural Restoration"]
    D --> F
    E --> F
    
    F --> G["Vocoder Synthesis"]
    G --> H["Restored Audio"]
```

The processing mode is selected when calling the `restore()` or `restore_inmem()` methods:

- **Mode 0**: Best for general purpose restoration
- **Mode 1**: Useful when high frequencies are particularly noisy
- **Mode 2**: Can provide better results for extremely degraded speech

Sources: [voicefixer/base.py:106-145](), [README.md:43-50]()

## Model Loading and Management

VoiceFixer automatically manages model weights, downloading them when needed and storing them in the user's cache directory:

```mermaid
flowchart LR
    A["VoiceFixer\nInitialization"] --> B{"Check for\nModel Weights"}
    
    B -->|"Not Found"| C["Download from\nRemote Source"]
    B -->|"Found"| D["Load from Cache"]
    
    C --> E["Store in\n~/.cache/voicefixer/"]
    D --> F["Initialize Models"]
    E --> F
    
    subgraph "Cache Locations"
        G["Analysis Module:\n~/.cache/voicefixer/analysis_module/checkpoints/vf.ckpt"]
        H["Synthesis Module:\n~/.cache/voicefixer/synthesis_module/44100/model.ckpt-1490000_trimed.pt"]
    end
    
    F --- G
    F --- H
```

The system uses two main model files:
- **Analysis Module**: Located at `~/.cache/voicefixer/analysis_module/checkpoints/vf.ckpt`
- **Synthesis Module**: Located at `~/.cache/voicefixer/synthesis_module/44100/model.ckpt-1490000_trimed.pt`

If the models aren't found locally, the system will attempt to download them automatically.

Sources: [voicefixer/base.py:12-22](), [voicefixer/vocoder/base.py:15-19]()

## Customization and Extension Points

VoiceFixer allows for customization through several extension points:

### 1. Custom Vocoder

Users can provide their own vocoder implementation through the `your_vocoder_func` parameter:

```python
def custom_vocoder(mel):
    """
    Process a mel spectrogram and return audio waveform
    :param mel: [batchsize, 1, t-steps, n_mel]
    :return: [batchsize, 1, samples]
    """
    # Custom vocoder implementation
    return waveform

voicefixer.restore(input="input.wav", 
                  output="output.wav", 
                  mode=0, 
                  your_vocoder_func=custom_vocoder)
```

### 2. CUDA Acceleration

All main processing methods accept a `cuda` parameter to enable GPU acceleration:

```python
voicefixer.restore(input="input.wav", output="output.wav", cuda=True)
```

Sources: [voicefixer/base.py:107-139](), [voicefixer/base.py:141-146](), [README.md:230-255]()

## Integration with Interfaces

The architecture is designed to be accessible through multiple interfaces:

```mermaid
flowchart LR
    subgraph "Interfaces"
        A["Command Line Interface\nvoicefixer --infile input.wav"]
        B["Python API\nVoiceFixer().restore(...)"]
        C["Streamlit Web UI\nstreamlit run test/streamlit.py"]
        D["Docker Container"]
    end
    
    subgraph "Core Architecture"
        E["VoiceFixer Class"]
        F["Restorer Module"]
        G["Vocoder Module"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
```

Each interface ultimately utilizes the same core architecture to process audio, ensuring consistent results regardless of how the system is accessed.

Sources: [README.md:52-228]()

## Technical Specifications

The VoiceFixer system is configured to work with the following audio specifications:

| Parameter | Value |
|-----------|-------|
| Sample Rate | 44.1 kHz |
| Mel Bins | 128 |
| Window Size | 2048 |
| Hop Size | 441 |
| Processing Segments | 30 seconds |

The selection of these parameters enables high-quality restoration while maintaining computational efficiency.

Sources: [voicefixer/restorer/model.py:142-157](), [voicefixer/base.py:117-118]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [voicefixer/base.py](voicefixer/base.py)

</details>



This document provides a technical overview of the VoiceFixer system architecture, core components, and their relationships. For information about the specific audio processing steps, see [Audio Processing Pipeline](#2.2).

## Purpose and Function

VoiceFixer is a speech restoration system designed to restore degraded human speech regardless of the type or severity of degradation. It handles multiple degradation types simultaneously within a single model, including:

- Noise removal
- Reverberation reduction
- Resolution upsampling (2kHz to 44.1kHz)
- Clipping repair (0.1-1.0 threshold)

The system comprises two primary modules:
1. An analysis module for audio enhancement
2. A 44.1kHz universal speaker-independent neural vocoder for high-quality speech synthesis

Sources: [README.md:14-21]()

## High-Level Architecture

### VoiceFixer System Architecture

```mermaid
graph TD
    input["Input Audio"] --> VF["VoiceFixer"]
    
    subgraph "Core Components"
        VF --> Analysis["Analysis Module<br>voicefixer_fe"]
        Analysis --> MelProc["Mel Spectrogram<br>Processing"]
        MelProc --> Vocoder["Neural Vocoder"]
    end
    
    Vocoder --> output["Restored Audio"]
    
    subgraph "Processing Configuration"
        Modes["Processing Modes"] --> VF
        Modes -->|"Mode 0"| Original["Original Model"]
        Modes -->|"Mode 1"| Preproc["Add Preprocessing"]
        Modes -->|"Mode 2"| Train["Train Mode"]
    end
```

The VoiceFixer system takes degraded audio as input and processes it through a pipeline of specialized modules to produce restored audio. The core processing occurs in the analysis module which transforms the audio into mel spectrograms, enhances them, and then uses the neural vocoder to generate the final output.

Sources: [voicefixer/base.py:10-31](), [README.md:16-21]()

## Core Components

### Component Hierarchy

```mermaid
classDiagram
    class VoiceFixer {
        +restore(input, output, cuda, mode, vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, vocoder_func)
        -_load_wav(path, sample_rate, threshold)
        -_pre(model, input, cuda)
        +remove_higher_frequency(wav, ratio)
    }
    
    class voicefixer_fe {
        +f_helper
        +mel
        +vocoder
        +forward(sp, mel_noisy)
    }
    
    class FDomainHelper {
        +wav_to_spectrogram_phase(input)
        +spectrogram(input)
    }
    
    class MelScale {
        +forward(specgram)
    }
    
    class Vocoder {
        +forward(mel, cuda)
    }
    
    VoiceFixer --> voicefixer_fe : uses as _model
    voicefixer_fe --> FDomainHelper : uses as f_helper
    voicefixer_fe --> MelScale : uses as mel
    voicefixer_fe --> Vocoder : contains
```

Sources: [voicefixer/base.py:10-31](), [voicefixer/base.py:78-85]()

### VoiceFixer Class

The `VoiceFixer` class serves as the main entry point for the system. It initializes the restoration model, handles audio loading, processing, and output generation.

Key methods:
- `restore()`: Process audio file from disk to disk
- `restore_inmem()`: Process in-memory audio data
- `remove_higher_frequency()`: Preprocessing for mode 1

Sources: [voicefixer/base.py:10-146]()

### Code Structure Mapping

```mermaid
graph TD
    Main["VoiceFixer<br>voicefixer/base.py"] --> LoadModel["_model = voicefixer_fe()<br>Line 13"]
    Main --> RestoreMethod["restore()<br>Line 141"]
    Main --> RestoreInmem["restore_inmem()<br>Line 107"]
    
    RestoreInmem --> PreMethod["_pre()<br>Line 78"]
    RestoreInmem --> ModelProcess["_model(sp, mel_noisy)<br>Line 124"]
    RestoreInmem --> VocoderProcess["_model.vocoder(denoised_mel)<br>Line 127"]
    
    PreMethod --> WavToSpec["f_helper.wav_to_spectrogram_phase()<br>Line 82"]
    PreMethod --> MelConvert["mel(sp)<br>Line 83"]
```

This diagram shows how code functions in `voicefixer/base.py` relate to each other in the processing pipeline.

Sources: [voicefixer/base.py:78-139]()

## Data Flow Pipeline

### Audio Processing Pipeline

```mermaid
flowchart LR
    A["Input Audio"] --> B["FDomainHelper"]
    B --> C["Spectrogram"]
    C --> D["MelScale"]
    D --> E["Mel Spectrogram"]
    E --> F["VoiceFixer Model"]
    F --> G["Enhanced Mel Spectrogram"]
    G --> H["Vocoder"]
    H --> I["Enhanced Audio Waveform"]
    
    subgraph "Analysis Module"
        B
        C
        D
        E
        F
    end
    
    subgraph "Synthesis Module"
        G
        H
    end
```

The data flow through the VoiceFixer system follows these steps:

1. Input audio is loaded and segmented (30-second segments for long files)
2. For mode 1, higher frequencies are optionally removed as preprocessing
3. The FDomainHelper converts audio to a spectrogram
4. The spectrogram is converted to a mel spectrogram
5. The VoiceFixer model enhances the mel spectrogram
6. The vocoder synthesizes the audio waveform from the enhanced mel spectrogram
7. If necessary, the output is energy-normalized
8. For segmented inputs, the processed segments are combined

Sources: [voicefixer/base.py:106-139]()

## Processing Modes

VoiceFixer supports three processing modes for different types of audio degradation:

| Mode | Description | Recommended Use |
|------|-------------|----------------|
| 0 | Original Model | Default for most cases |
| 1 | Add preprocessing module (remove higher frequency) | For audio with specific high-frequency issues |
| 2 | Train mode | May work better on seriously degraded real speech |

### Processing Workflow by Mode

```mermaid
flowchart TD
    Input["Input Audio"] --> Mode{"Processing Mode"}
    
    Mode -->|"Mode 0"| Original["Original Model<br>model.eval()"]
    Mode -->|"Mode 1"| Preproc["Add preprocessing<br>Remove higher frequencies"]
    Mode -->|"Mode 2"| Train["Train mode<br>model.train()<br>For severely degraded speech"]
    
    Original --> RestoreProcess
    Preproc --> RestoreProcess
    Train --> RestoreProcess
    
    subgraph RestoreProcess["Restoration Process"]
        direction LR
        A["Split into segments"] --> B["Convert to spectrogram"]
        B --> C["Process through model"]
        C --> D["Vocoder synthesis"]
        D --> E["Combine segments"]
    end
    
    RestoreProcess --> Output["Restored Audio"]
```

Sources: [README.md:43-50](), [voicefixer/base.py:107-115]()

## User Interfaces

VoiceFixer can be accessed through multiple interfaces:

```mermaid
graph TD
    User(["User"]) --> Interfaces
    
    subgraph "Interfaces"
        CLI["Command Line Interface<br>voicefixer --infile input.wav --outfile output.wav"]
        API["Python API<br>VoiceFixer().restore(input, output, cuda, mode)"]
        WebUI["Streamlit Web UI<br>streamlit run test/streamlit.py"]
        Docker["Docker Container<br>docker run voicefixer:cpu"]
    end
    
    CLI --> VF["VoiceFixer System"]
    API --> VF
    WebUI --> VF
    Docker --> VF
    
    VF --> Output["Restored Audio"]
```

For detailed information about these interfaces, see:
- [Command Line Interface](#4.1)
- [Python API](#4.2)
- [Streamlit App](#4.3)
- [Docker](#5.1)

Sources: [README.md:52-226]()

## Technical Specifications

- **Supported Sample Rate**: 44.1kHz
- **Mel Frequency Bins**: 128
- **Processing Segment Length**: 30 seconds (see [voicefixer/base.py:117]())
- **Model Weights**: Automatically downloaded and cached in `~/.cache/voicefixer/`
- **Custom Vocoder Support**: Users can provide their own vocoder function via the `your_vocoder_func` parameter

Sources: [voicefixer/base.py:15-22](), [voicefixer/base.py:117](), [README.md:229-255]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voicefixer/base.py](voicefixer/base.py)
- [voicefixer/restorer/model.py](voicefixer/restorer/model.py)
- [voicefixer/tools/mel_scale.py](voicefixer/tools/mel_scale.py)
- [voicefixer/tools/modules/fDomainHelper.py](voicefixer/tools/modules/fDomainHelper.py)
- [voicefixer/vocoder/base.py](voicefixer/vocoder/base.py)

</details>



## Purpose and Scope

This document details the audio processing pipeline in VoiceFixer, explaining how audio signals are transformed, processed, and restored as they flow through the system. It covers the complete signal path from input waveform to enhanced output, including all intermediate representations and transformations.

For information about the overall system architecture, see [System Overview](#2.1). For details about specific components like the vocoder, see [Vocoder Module](#3.3).

## Pipeline Overview

VoiceFixer transforms degraded audio through a series of domain transformations and neural processing steps to restore quality.

```mermaid
flowchart LR
    input["Input Waveform"] --> segment["Segment Audio"]
    segment --> wavToSpec["Convert to Spectrogram"]
    wavToSpec --> wavToMel["Convert to Mel Spectrogram"]
    wavToMel --> modelProcess["Model Processing"]
    modelProcess --> melToWav["Vocoder Synthesis"]
    melToWav --> combine["Combine Segments"]
    combine --> output["Enhanced Output Waveform"]
```

Sources: [voicefixer/base.py:106-139]()

## Domain Transformations

The pipeline performs several domain transformations to efficiently process and enhance audio signals:

```mermaid
flowchart TD
    subgraph "Time Domain"
        wav["Audio Waveform<br>(1D Time Series)"]
    end
    
    subgraph "Frequency Domain"
        stft["Linear Spectrogram<br>(Time-Frequency Representation)"]
        mel["Mel Spectrogram<br>(Perceptual Representation)"]
    end
    
    wav --> |"STFT"| stft
    stft --> |"Mel Filter Bank"| mel
    mel --> |"Enhancement Network"| enhMel["Enhanced Mel Spectrogram"]
    enhMel --> |"Neural Vocoder"| enhWav["Enhanced Waveform"]
    
    classDef domain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Time Domain" domain;
    class "Frequency Domain" domain;
```

Sources: [voicefixer/tools/modules/fDomainHelper.py:66-110](), [voicefixer/tools/mel_scale.py:9-77]()

### Waveform to Spectrogram Conversion

The first transformation converts the time-domain audio waveform to a frequency-domain spectrogram using the Short-Time Fourier Transform (STFT) through the `FDomainHelper` class.

```mermaid
flowchart LR
    wav["Input Waveform"] --> stft["STFT"]
    stft --> spec["Spectrogram"]
    stft --> phase["Phase Information"]

    subgraph "FDomainHelper Methods"
        wav_to_spec["wav_to_spectrogram()"]
        spec_phase["spectrogram_phase()"]
        wav_to_spec_phase["wav_to_spectrogram_phase()"]
    end
```

This transformation captures both magnitude and phase information of the audio signal. The magnitude component represents the energy at each time-frequency point, while the phase component preserves timing information.

Sources: [voicefixer/tools/modules/fDomainHelper.py:77-110]()

### Spectrogram to Mel Spectrogram

The linear spectrogram is then converted to a mel spectrogram using the `MelScale` class:

```mermaid
flowchart LR
    spec["Linear Spectrogram"] --> melFilter["Mel Filter Bank"]
    melFilter --> melSpec["Mel Spectrogram"]
    
    subgraph "MelScale Process"
        direction TB
        create["Create triangular filters"]
        warp["Warp to mel scale"]
        apply["Apply filter bank"]
    end
```

The mel scale is a perceptual scale that better approximates human hearing perception, with higher resolution in the lower frequencies. This transformation is performed by applying triangular filters to the linear spectrogram.

Sources: [voicefixer/tools/mel_scale.py:9-77](), [voicefixer/restorer/model.py:203]()

## Model Processing Stage

Once the audio is transformed into a mel spectrogram, it's processed by the restoration model:

```mermaid
flowchart TD
    noisy["Noisy Mel Spectrogram"] --> generator["Generator"]
    
    subgraph "Generator Components"
        denoiser["Mel Denoiser<br>(GRU Network)"]
        unet["U-Net<br>(Frequency Enhancement)"]
    end
    
    generator --> denoiser
    denoiser --> |"Denoised Mel"| unet
    unet --> enhMel["Enhanced Mel Spectrogram"]
```

The model processing consists of two main components:
1. **Denoiser**: A sequence of linear layers and GRU blocks that removes noise from the mel spectrogram
2. **U-Net**: A convolutional network that enhances frequency details in the spectrogram

Sources: [voicefixer/restorer/model.py:65-120](), [voicefixer/base.py:123-125]()

## Vocoder Synthesis

The final stage converts the enhanced mel spectrogram back to a time-domain waveform:

```mermaid
flowchart LR
    enhMel["Enhanced Mel Spectrogram"] --> preprocess["Normalize & Preprocess"]
    preprocess --> vocoder["Neural Vocoder<br>(Generator)"]
    vocoder --> enhWav["Enhanced Waveform"]
```

The vocoder is a neural network model trained to generate high-quality audio waveforms from mel spectrograms. Unlike traditional signal processing methods, this neural vocoder can reconstruct natural-sounding audio even from highly processed spectrograms.

Sources: [voicefixer/vocoder/base.py:42-56](), [voicefixer/base.py:126-129]()

## End-to-End Pipeline Implementation

The complete pipeline is implemented in the `restore_inmem` method of the `VoiceFixer` class:

```mermaid
sequenceDiagram
    participant Client
    participant VF as VoiceFixer
    participant FD as FDomainHelper
    participant Model as VoiceFixer Model
    participant Voc as Vocoder
    
    Client->>VF: restore_inmem(wav_10k, cuda, mode)
    
    loop For each audio segment
        VF->>VF: segment = wav_10k[start:end]
        
        alt mode == 1
            VF->>VF: segment = remove_higher_frequency(segment)
        end
        
        VF->>VF: sp, mel_noisy = _pre(model, segment, cuda)
        VF->>Model: out_model = model(sp, mel_noisy)
        
        VF->>VF: denoised_mel = from_log(out_model["mel"])
        
        alt custom_vocoder provided
            VF->>Client: out = your_vocoder_func(denoised_mel)
        else
            VF->>Voc: out = model.vocoder(denoised_mel, cuda)
        end
        
        VF->>VF: out, _ = _trim_center(out, segment)
        VF->>VF: res.append(out)
    end
    
    VF->>VF: out = torch.cat(res, -1)
    VF->>Client: return tensor2numpy(out.squeeze(0))
```

Sources: [voicefixer/base.py:106-139]()

## Processing Modes

VoiceFixer supports three different processing modes to handle various types of audio degradation:

| Mode | Description | Usage Scenario | Implementation |
|------|-------------|----------------|----------------|
| 0 | Standard processing | General purpose restoration | No preprocessing |
| 1 | Higher frequency removal | Audio with distorted high frequencies | Applies `remove_higher_frequency()` first |
| 2 | Train mode | Severely degraded speech | Uses model in train mode for more aggressive restoration |

Sources: [voicefixer/base.py:110-115](), [voicefixer/base.py:121-122]()

## Segmentation for Long Audio

To handle long audio files efficiently, VoiceFixer processes audio in segments of 30 seconds (44,100 * 30 samples):

```mermaid
flowchart TB
    input["Long Audio Input"] --> split["Split into 30s Segments"]
    split --> |"Segment 1"| process1["Process Segment"]
    split --> |"Segment 2"| process2["Process Segment"]
    split --> |"..."| process3["..."]
    split --> |"Segment N"| processN["Process Segment"]
    process1 --> concat["Concatenate Results"]
    process2 --> concat
    process3 --> concat
    processN --> concat
    concat --> output["Final Output"]
```

This segmentation approach has several advantages:
1. Memory efficiency: Prevents out-of-memory errors for long files
2. Parallel processing potential: Could be processed in parallel (though not currently implemented)
3. Consistent quality: Each segment receives full attention from the model

Sources: [voicefixer/base.py:117-119](), [voicefixer/base.py:136-138]()

## Code Components Mapping

The following diagram maps the conceptual pipeline steps to the actual code components and methods:

```mermaid
flowchart LR
    subgraph "Pipeline Steps"
        direction TB
        input["Input Waveform"]
        toSpec["To Spectrogram"]
        toMel["To Mel Spectrogram"]
        enhance["Model Enhancement"]
        toWav["To Waveform"]
        output["Output Waveform"]
    end
    
    subgraph "Code Implementation"
        direction TB
        f_helper["FDomainHelper<br>wav_to_spectrogram_phase()"]
        mel_scale["MelScale<br>forward()"]
        model["VoiceFixer<br>forward()"]
        vocoder["Vocoder<br>forward()"]
    end
    
    input --> toSpec
    toSpec --> toMel
    toMel --> enhance
    enhance --> toWav
    toWav --> output
    
    toSpec --- f_helper
    toMel --- mel_scale
    enhance --- model
    toWav --- vocoder
```

Sources: [voicefixer/base.py:77-85](), [voicefixer/tools/modules/fDomainHelper.py:87-110](), [voicefixer/tools/mel_scale.py:63-77](), [voicefixer/restorer/model.py:395-405](), [voicefixer/vocoder/base.py:42-56]()

## Key Considerations and Limitations

When working with or modifying the audio processing pipeline, be aware of these important considerations:

1. **Sample Rate**: The system is optimized for 44.1 kHz audio. Different sample rates require adjustments to window sizes and hop lengths.

2. **Frame Alignment**: The `_trim_center` method ensures the vocoder output is properly aligned with the input frames.

3. **Energy Normalization**: Output is normalized if it exceeds energy limits to prevent clipping.

4. **Memory Usage**: Processing is done in 30-second segments to manage memory usage efficiently.

Sources: [voicefixer/base.py:131-135](), [voicefixer/base.py:63-76]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voicefixer/base.py](voicefixer/base.py)
- [voicefixer/restorer/__init__.py](voicefixer/restorer/__init__.py)
- [voicefixer/vocoder/__init__.py](voicefixer/vocoder/__init__.py)
- [voicefixer/vocoder/base.py](voicefixer/vocoder/base.py)

</details>



This page provides a detailed overview of the main components that make up the VoiceFixer system. It explains the core modules, their functionality, and how they interact to restore degraded audio. For information about the high-level architecture, see [Architecture](#2), and for details on how to use these components through various interfaces, see [Interfaces](#4).

## Component Overview

VoiceFixer consists of several core components that work together to analyze and restore degraded audio. These components handle different stages of the audio restoration pipeline, from initial processing to final synthesis.

```mermaid
graph TD
    A["Input Audio"] --> B["VoiceFixer Class"]
    
    subgraph "Core Components"
        B --> C["Restorer Module"]
        C --> D["Analysis Module"]
        D --> E["Mel Spectrogram Processing"]
        B -.-> F["Vocoder Module"]
        E --> F
    end
    
    F --> G["Restored Audio"]
    
    B -.-> H["Utilities"]
    H -.-> C
    H -.-> F
```

Sources: [voicefixer/base.py](), [voicefixer/vocoder/base.py](), [voicefixer/restorer/__init__.py]()

## VoiceFixer Class

The `VoiceFixer` class serves as the main entry point for audio restoration functionality. It coordinates the restoration process by leveraging both the restorer and vocoder modules.

```mermaid
classDiagram
    class VoiceFixer {
        -_model: voicefixer_fe
        -analysis_module_ckpt: String
        +__init__()
        +restore(input, output, cuda, mode, your_vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, your_vocoder_func)
        -_load_wav(path, sample_rate, threshold)
        -_pre(model, input, cuda)
        +remove_higher_frequency(wav, ratio)
    }

    VoiceFixer --> "voicefixer_fe" : uses
    VoiceFixer --> "Vocoder" : uses
```

Key functionalities:

1. **Initialization**: Loads the pre-trained model weights for audio analysis.
2. **Audio Restoration**: Processes degraded audio files through the restoration pipeline.
3. **Mode Selection**: Supports different processing modes for various types of audio degradation.
4. **Segment Processing**: Handles long audio files by processing them in segments.
5. **Frequency Manipulation**: Can selectively remove higher frequencies for better restoration in certain cases.

The class provides two main methods for restoration:
- `restore()`: Takes input and output file paths, processes the input and saves the restored audio.
- `restore_inmem()`: Processes audio data already loaded in memory and returns the restored data.

Sources: [voicefixer/base.py:10-146]()

## Restorer Module

The Restorer module forms the core of the audio analysis and enhancement system. It's responsible for analyzing degraded audio and generating improved mel spectrograms.

```mermaid
flowchart TD
    A["Degraded Audio"] --> B["FDomainHelper"]
    B --> C["Spectrogram"]
    C --> D["MelScale"]
    D --> E["Mel Spectrogram"]
    E --> F["VoiceFixer Model"]
    F --> G["Enhanced Mel Spectrogram"]
    
    subgraph "Restorer Module"
        B
        C
        D
        E
        F
    end
```

Key components:

1. **Model Loading**: The module automatically downloads pre-trained model weights if they're not available locally.
2. **Spectral Analysis**: Converts audio waveforms to spectrograms for analysis.
3. **Mel Processing**: Transforms spectrograms to mel spectrograms for restoration.
4. **Neural Enhancement**: Uses neural networks to enhance degraded spectrograms.

The restorer module's weights are stored in `~/.cache/voicefixer/analysis_module/checkpoints/vf.ckpt` and are automatically downloaded when the module is first initialized.

Sources: [voicefixer/restorer/__init__.py:1-45](), [voicefixer/base.py:13-29]()

## Vocoder Module

The Vocoder module converts mel spectrograms back to audio waveforms using a neural network-based generator. This component is crucial for synthesizing high-quality audio from the enhanced spectrograms produced by the restorer module.

```mermaid
classDiagram
    class Vocoder {
        +sample_rate: int
        +model: Generator
        +weight_torch: Tensor
        +__init__(sample_rate)
        +forward(mel, cuda)
        +oracle(fpath, out_path, cuda)
        -_load_pretrain(pth)
    }
    
    class Generator {
        +forward(conditions, use_res, f0)
        +remove_weight_norm()
    }
    
    Vocoder --> Generator : contains
```

Key aspects:

1. **Neural Generation**: Uses a neural network generator to synthesize audio from mel spectrograms.
2. **Model Management**: Automatically downloads vocoder weights if they're not present.
3. **Normalization**: Handles normalization of mel spectrograms before synthesis.
4. **GPU Acceleration**: Supports CUDA for faster processing.

The vocoder weights are stored in a location defined by the Config class and are downloaded automatically during initialization.

Sources: [voicefixer/vocoder/base.py:10-79](), [voicefixer/vocoder/__init__.py:1-31]()

## Data Flow and Processing Pipeline

The following diagram illustrates how data flows through VoiceFixer's components during the restoration process:

```mermaid
flowchart LR
    A["Input Audio"] --> B["VoiceFixer.restore()"]
    B --> C["Load Audio"]
    C --> D["Segment Audio"]
    D --> E["Process Segments"]
    
    subgraph "Processing Loop"
        E --> F["Optional Preprocessing"]
        F --> G["Convert to Spectrogram"]
        G --> H["Process with Model"]
        H --> I["Vocoder Synthesis"]
        I --> J["Post-processing"]
    end
    
    J --> K["Combine Segments"]
    K --> L["Save Restored Audio"]
```

Processing steps:

1. **Audio Loading**: The input audio is loaded using librosa.
2. **Segmentation**: Long audio is split into manageable segments (30 seconds each).
3. **Preprocessing**: Optional frequency manipulation based on the selected mode.
4. **Spectral Conversion**: Audio is converted to spectrograms and mel spectrograms.
5. **Model Processing**: The core model enhances the mel spectrograms.
6. **Vocoding**: The enhanced mel spectrograms are converted back to audio waveforms.
7. **Segment Combination**: Processed segments are combined into the final output.

Sources: [voicefixer/base.py:106-146]()

## Processing Modes

VoiceFixer supports three different processing modes to handle various types of audio degradation:

| Mode | Description | Use Case |
|------|-------------|----------|
| 0 | Original model | General audio restoration |
| 1 | With preprocessing | Adds frequency filtering before restoration |
| 2 | Train mode | For severely degraded speech |

The mode parameter affects how the model processes the audio:

```mermaid
flowchart TD
    A["Input Audio"] --> B{"Processing Mode"}
    
    B -->|"Mode 0"| C["Original Model"]
    B -->|"Mode 1"| D["Add preprocessing"]
    B -->|"Mode 2"| E["Train mode"]
    
    C --> F["Restoration Pipeline"]
    D --> G["Remove Higher Frequencies"]
    G --> F
    E --> F
    
    F --> Z["Restored Audio"]
```

Sources: [voicefixer/base.py:110-115]()

## Utility Functions

VoiceFixer includes several utility functions that support the core processing pipeline:

1. **Audio Processing**:
   - `_load_wav`: Loads audio files at a specific sample rate
   - `remove_higher_frequency`: Filters out higher frequencies based on energy distribution
   - `_trim_center`: Aligns the lengths of estimated and reference audio

2. **Spectrogram Processing**:
   - `_pre`: Prepares audio for model processing by converting to spectrograms
   - `_amp_to_original_f`: Adjusts amplitudes to match original frequency characteristics

3. **CUDA Management**:
   - `check_cuda_availability`: Verifies CUDA availability
   - `try_tensor_cuda`: Moves tensors to CUDA device if available

These utilities ensure the proper functioning of the core components and handle various aspects of audio processing, conversion, and optimization.

Sources: [voicefixer/base.py:32-105](), [voicefixer/vocoder/base.py:24-33]()

## Automatic Model Management

One significant feature of VoiceFixer's core components is the automatic downloading and caching of model weights:

```mermaid
flowchart TD
    A["Initialize Component"] --> B{"Check if weights exist"}
    
    B -->|"Yes"| C["Load weights"]
    B -->|"No"| D["Create cache directory"]
    D --> E["Download weights from Zenodo"]
    E --> F["Save to cache"]
    F --> C
    
    C --> G["Initialize model with weights"]
```

Both the restorer and vocoder modules automatically check for pre-trained weights in the user's cache directory (`~/.cache/voicefixer/`). If the weights aren't found, they are downloaded from Zenodo and stored locally for future use. This ensures that users always have access to the necessary model weights without manual intervention.

Sources: [voicefixer/restorer/__init__.py:17-44](), [voicefixer/vocoder/__init__.py:17-28]()

---

# Page: VoiceFixer Class

# VoiceFixer Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voicefixer/base.py](voicefixer/base.py)

</details>



## Purpose and Scope

This document details the `VoiceFixer` class, which serves as the main entry point for the audio restoration functionality in the VoiceFixer system. This class encapsulates the core restoration algorithm, model loading, and processing methods. For information about the Vocoder module that's used by VoiceFixer, see [Vocoder Module](#3.3).

Sources: [voicefixer/base.py:10-146]()

## Class Overview

The `VoiceFixer` class provides a wrapper around the underlying deep learning models used for audio restoration. It inherits from PyTorch's `nn.Module` and implements methods for loading, processing, and restoring degraded audio.

```mermaid
classDiagram
    class VoiceFixer {
        -_model: voicefixer_fe
        -analysis_module_ckpt: string
        +__init__()
        -_load_wav_energy(path, sample_rate, threshold): tuple
        -_load_wav(path, sample_rate, threshold): array
        -_amp_to_original_f(mel_sp_est, mel_sp_target, cutoff): tuple
        -_trim_center(est, ref): tuple
        -_pre(model, input, cuda): tuple
        +remove_higher_frequency(wav, ratio): array
        +restore_inmem(wav_10k, cuda, mode, your_vocoder_func): array
        +restore(input, output, cuda, mode, your_vocoder_func): void
    }
    
    class nn.Module {
        +forward()
        +parameters()
        +state_dict()
        +load_state_dict(state_dict)
    }
    
    class voicefixer_fe {
        +f_helper: FDomainHelper
        +mel: MelScale
        +vocoder: Vocoder
    }
    
    VoiceFixer --|> nn.Module: inherits
    VoiceFixer o-- voicefixer_fe: contains
```

Sources: [voicefixer/base.py:10-30]()

## Initialization and Model Loading

When initialized, the `VoiceFixer` class:

1. Creates an instance of the `voicefixer_fe` model (the frontend restoration model)
2. Locates and loads the pre-trained model checkpoint from the user's cache directory
3. Sets the model to evaluation mode

The model checkpoint is expected to be located at `~/.cache/voicefixer/analysis_module/checkpoints/vf.ckpt`. If not found, an error is raised with information on how to download it manually.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant VF as "VoiceFixer"
    participant Cache as "Cache Directory"
    participant Model as "voicefixer_fe"
    
    User->>VF: Create instance
    VF->>Model: Initialize model
    VF->>Cache: Check for checkpoint
    alt Checkpoint exists
        Cache-->>VF: Return checkpoint file
        VF->>Model: Load state dictionary
    else Checkpoint missing
        Cache-->>VF: File not found
        VF->>User: Raise RuntimeError with download instructions
    end
    VF->>Model: Set to eval mode
    VF-->>User: Ready to use
```

Sources: [voicefixer/base.py:11-30]()

## Public Methods

### restore

The `restore` method is the primary interface for restoring audio files. It:

1. Loads a WAV file from disk
2. Calls `restore_inmem` to process the audio
3. Saves the restored audio to the specified output file

```
restore(input, output, cuda=False, mode=0, your_vocoder_func=None)
```

**Parameters:**
- `input`: Path to the input audio file
- `output`: Path to save the restored audio
- `cuda`: Whether to use CUDA acceleration (default: False)
- `mode`: Processing mode (0, 1, or 2)
- `your_vocoder_func`: Optional custom vocoder function

Sources: [voicefixer/base.py:141-146]()

### restore_inmem

The `restore_inmem` method performs in-memory audio restoration without file I/O. This is useful for integrating VoiceFixer into larger processing pipelines.

```
restore_inmem(wav_10k, cuda=False, mode=0, your_vocoder_func=None)
```

**Parameters:**
- `wav_10k`: NumPy array containing the audio waveform
- `cuda`: Whether to use CUDA acceleration (default: False)
- `mode`: Processing mode (0, 1, or 2)
- `your_vocoder_func`: Optional custom vocoder function

**Returns:**
- NumPy array containing the restored audio waveform

This method processes audio in segments of 30 seconds to manage memory efficiently, especially for longer recordings.

Sources: [voicefixer/base.py:106-139]()

### remove_higher_frequency

This utility method removes higher frequencies from an audio signal based on an energy threshold ratio.

```
remove_higher_frequency(wav, ratio=0.95)
```

**Parameters:**
- `wav`: Input audio waveform
- `ratio`: Energy threshold ratio (default: 0.95)

**Returns:**
- Audio waveform with higher frequencies removed

Sources: [voicefixer/base.py:87-104]()

## Restoration Process

The audio restoration process involves several steps:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Load Audio"]
    B --> C["Process by Segment"]
    C --> D{"Processing Mode?"}
    
    D -->|"Mode 0"| F["Standard Restoration"]
    D -->|"Mode 1"| E["Remove Higher Frequencies"] --> F
    D -->|"Mode 2"| G["Train Mode for Severely Degraded Audio"] --> F
    
    F --> H["Convert to Spectrogram"]
    H --> I["Convert to Mel Spectrogram"]
    I --> J["Process through Model"]
    J --> K["Convert Mel to Waveform using Vocoder"]
    K --> L["Trim and Normalize"]
    L --> M["Concatenate Segments"]
    M --> N["Output Audio"]
```

Sources: [voicefixer/base.py:106-139]()

## Processing Modes

The `VoiceFixer` class supports three processing modes, each designed for different audio degradation scenarios:

| Mode | Description | Method Call | Use Case |
|------|-------------|------------|----------|
| 0 | Standard mode | `model.eval()` | General purpose audio restoration |
| 1 | Preprocessing mode | `model.eval()` + `remove_higher_frequency()` | Audio with excessive high-frequency noise |
| 2 | Train mode | `model.train()` | Severely degraded speech |

The processing mode is specified when calling `restore()` or `restore_inmem()`.

Sources: [voicefixer/base.py:110-116]()

## Helper Methods

The `VoiceFixer` class includes several private helper methods:

### _load_wav

Loads an audio file from disk and returns it as a NumPy array.

Sources: [voicefixer/base.py:47-49]()

### _load_wav_energy

Similar to `_load_wav` but also calculates the energy distribution across frequency bands.

Sources: [voicefixer/base.py:32-45]()

### _pre

Preprocesses audio for the model by:
1. Converting the audio to a tensor and moving it to the appropriate device
2. Converting the audio to a spectrogram
3. Converting the spectrogram to a mel spectrogram

Sources: [voicefixer/base.py:78-85]()

### _amp_to_original_f

Adjusts the amplitude of the estimated mel spectrogram to match the target.

Sources: [voicefixer/base.py:51-61]()

### _trim_center

Ensures the estimated and reference audio have the same length by trimming from the center.

Sources: [voicefixer/base.py:63-76]()

## Internal Structure and Model Flow

```mermaid
flowchart LR
    subgraph "VoiceFixer Class"
        direction TB
        A["restore()"] --> B["restore_inmem()"]
        B --> C["_pre()"]
        C --> D["Model Processing"]
        D --> E["Vocoder"]
        E --> F["_trim_center()"]
    end
    
    subgraph "External Components"
        G["FDomainHelper"] --> C
        H["MelScale"] --> C
        I["Vocoder"] --> E
    end
    
    P["Input Audio File"] --> A
    B --> Q["Output Audio File"]
```

Sources: [voicefixer/base.py:106-146]()

## Integration with Vocoder

The `VoiceFixer` class uses a vocoder to convert the processed mel spectrogram back to a waveform. By default, it uses the vocoder from the loaded model, but users can provide a custom vocoder function through the `your_vocoder_func` parameter.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant VF as "VoiceFixer"
    participant Model as "voicefixer_fe"
    participant Vocoder as "Vocoder"
    
    App->>VF: restore(input, output)
    VF->>VF: restore_inmem(wav_10k)
    VF->>Model: Process audio
    Model-->>VF: Return denoised mel spectrogram
    
    alt Custom vocoder provided
        VF->>App: Call your_vocoder_func(denoised_mel)
        App-->>VF: Return waveform
    else Default vocoder
        VF->>Vocoder: model.vocoder(denoised_mel)
        Vocoder-->>VF: Return waveform
    end
    
    VF->>VF: Post-process (trim, normalize)
    VF-->>App: Return restored audio
```

Sources: [voicefixer/base.py:125-129]()

## Example Usage

### Basic File Restoration

```python
from voicefixer import VoiceFixer

# Create VoiceFixer instance
vf = VoiceFixer()

# Restore audio file
vf.restore(
    input="degraded_audio.wav", 
    output="restored_audio.wav",
    cuda=True,  # Use GPU if available
    mode=0      # Standard restoration mode
)
```

### In-Memory Restoration

```python
import librosa
from voicefixer import VoiceFixer

# Load audio
wav, sr = librosa.load("degraded_audio.wav", sr=44100)

# Create VoiceFixer instance
vf = VoiceFixer()

# Restore in memory
restored_wav = vf.restore_inmem(
    wav_10k=wav,
    cuda=True,
    mode=1  # Use preprocessing mode
)

# Save or further process the restored audio
```

---

# Page: Restorer Module

# Restorer Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voicefixer/restorer/__init__.py](voicefixer/restorer/__init__.py)
- [voicefixer/restorer/model.py](voicefixer/restorer/model.py)
- [voicefixer/tools/mel_scale.py](voicefixer/tools/mel_scale.py)
- [voicefixer/vocoder/__init__.py](voicefixer/vocoder/__init__.py)

</details>



The Restorer Module (also known as the Analysis Module in some parts of the codebase) is a core component of the VoiceFixer system responsible for analyzing and enhancing degraded audio. This module transforms low-quality audio representations into enhanced mel spectrograms that can be converted back to high-quality audio waveforms by the Vocoder Module (see [Vocoder Module](#3.3)).

## Overview

The Restorer Module serves as the main processing engine of VoiceFixer, employing deep learning techniques to identify and correct degradations in audio signals. It works by transforming audio into time-frequency representations (spectrograms), processing them through neural networks, and generating enhanced spectrograms for further synthesis.

```mermaid
flowchart TD
    A["Input Audio"] --> B["Spectral Analysis"]
    B --> C["Mel Conversion"]
    C --> D["Neural Enhancement"]
    D --> E["Enhanced Mel Spectrogram"]
    E --> F["To Vocoder Module"]
    
    subgraph "Restorer Module"
        B
        C
        D
        E
    end
    
    style A fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Sources: [voicefixer/restorer/model.py:123-405](), [voicefixer/tools/mel_scale.py:9-77]()

## Model Architecture

The Restorer Module is built around two main classes:

1. **VoiceFixer**: The main class that orchestrates the restoration process
2. **Generator**: The neural network model that performs the actual enhancement

### VoiceFixer Class

The `VoiceFixer` class initializes and manages the components needed for audio restoration:

```mermaid
classDiagram
    class VoiceFixer {
        -generator: Generator
        -f_helper: FDomainHelper
        -mel: MelScale
        -vocoder: Vocoder
        +pre(input)
        +forward(sp, mel_orig)
        +training_step(batch, batch_nb, optimizer_idx)
    }
    
    class Generator {
        -denoiser: nn.Sequential
        -unet: UNetResComplex_100Mb
        +forward(sp, mel_orig)
    }
    
    class FDomainHelper {
        +wav_to_spectrogram_phase(input)
    }
    
    class MelScale {
        +forward(specgram)
    }
    
    VoiceFixer --> Generator: "creates"
    VoiceFixer --> FDomainHelper: "uses"
    VoiceFixer --> MelScale: "uses"
    VoiceFixer ..> Vocoder: "references"
```

Sources: [voicefixer/restorer/model.py:123-406]()

Key operations of the `VoiceFixer` class include:

1. **Preprocessing**: Converting input audio to spectrograms and mel spectrograms
2. **Forward Processing**: Passing spectrograms through the Generator model
3. **Training**: Implementing the training logic for the neural networks

### Generator Class

The `Generator` class is the neural network that performs the spectral enhancement:

```mermaid
graph TD
    A["Input Mel Spectrogram"] --> B["Denoiser Pipeline"]
    A --> C["Log Transformation"]
    B --> D["Cleaned Mel Spectrogram"]
    D --> E["Log Transformation"]
    C --> F["Concatenate"]
    E --> F
    F --> G["U-Net Processing"]
    G --> H["Addition"]
    E --> H
    H --> I["Enhanced Mel Spectrogram"]
    
    subgraph "Generator.forward()"
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [voicefixer/restorer/model.py:65-120]()

The Generator consists of two main components:

1. **Denoiser**: A sequence of neural network layers including batch normalization, linear transformations, and Gated Recurrent Units (GRUs)
2. **U-Net**: A convolutional neural network (`UNetResComplex_100Mb`) that refines the spectrogram

### BN_GRU Component

The Generator uses a specialized recurrent neural network component called `BN_GRU` (Batch-Normalized Gated Recurrent Unit):

```mermaid
classDiagram
    class BN_GRU {
        -bn: nn.BatchNorm2d
        -gru: nn.GRU
        +forward(inputs)
        -init_weights()
    }
    
    class nn.BatchNorm2d {
    }
    
    class nn.GRU {
    }
    
    BN_GRU --> "nn.BatchNorm2d": "contains"
    BN_GRU --> "nn.GRU": "contains"
```

Sources: [voicefixer/restorer/model.py:22-62]()

## Data Flow

The data flow through the Restorer Module follows these steps:

```mermaid
flowchart LR
    A["Input Audio"] --> B["FDomainHelper.wav_to_spectrogram_phase()"]
    B --> C["Complex Spectrogram (sp)"]
    C --> D["MelScale.forward(sp)"]
    D --> E["Mel Spectrogram (mel_orig)"]
    E --> F["Generator.forward(sp, mel_orig)"]
    F --> G["Enhanced Mel Spectrogram"]
    G --> H["To Vocoder Module"]
```

Sources: [voicefixer/restorer/model.py:390-405]()

### Processing Steps

1. **Spectral Analysis**:
   - The `pre` method performs initial spectrogram conversion
   - `FDomainHelper.wav_to_spectrogram_phase` converts waveforms to spectrograms
   - `MelScale.forward` converts spectrograms to mel spectrograms

2. **Neural Enhancement**:
   - The `forward` method passes spectrograms through the Generator
   - The Generator processes the spectrograms through its denoiser and U-Net components
   - The result is an enhanced mel spectrogram

## Configuration and Sample Rates

The Restorer Module automatically configures its parameters based on the sample rate of the input audio:

| Sample Rate | Window Size | Hop Size | Mel Bands |
|-------------|-------------|----------|-----------|
| 44100 Hz    | 2048        | 441      | 128       |
| 24000 Hz    | 768         | 240      | 80        |
| 16000 Hz    | 512         | 160      | 80        |

Sources: [voicefixer/restorer/model.py:142-157]()

## Model Weights

The module uses pre-trained weights that are automatically downloaded and cached upon first use. The weights are stored in the user's home directory:

```
~/.cache/voicefixer/analysis_module/checkpoints/vf.ckpt
```

Sources: [voicefixer/restorer/__init__.py:13-39]()

## Integration with VoiceFixer System

The Restorer Module connects with other components in the VoiceFixer system:

```mermaid
flowchart TD
    A["Main VoiceFixer Interface"] --> B["Restorer Module"]
    B --> C["Vocoder Module"]
    
    subgraph "Restorer Module"
        D["FDomainHelper"] --> E["MelScale"]
        E --> F["Generator"]
    end
    
    A --"degraded audio"--> D
    F --"enhanced mel"--> C
    C --"restored audio"--> G["Output"]
```

Sources: [voicefixer/restorer/model.py:180](), [voicefixer/restorer/model.py:193-203]()

The main VoiceFixer interface calls the Restorer Module to process degraded audio, and the enhanced output is then passed to the Vocoder Module for final audio synthesis.

## Training Process

The Restorer Module includes functionality for training the neural networks through the `training_step` method. The training process involves:

1. Preprocessing training batches
2. Calculating losses based on reconstruction quality
3. Optimizing the generator and discriminator networks

Sources: [voicefixer/restorer/model.py:494-644]()

## Summary

The Restorer Module is the heart of the VoiceFixer system, responsible for the core audio analysis and enhancement functionality. It transforms degraded audio into enhanced mel spectrograms through a sophisticated neural network architecture combining recurrent neural networks and U-Net structures. These enhanced spectrograms are then passed to the Vocoder Module for conversion back to high-quality audio waveforms.

For information about how the Restorer Module is used by the main interface, see [VoiceFixer Class](#3.1). For details about how the enhanced spectrograms are converted back to audio, see [Vocoder Module](#3.3).

---

# Page: Vocoder Module

# Vocoder Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voicefixer/vocoder/base.py](voicefixer/vocoder/base.py)
- [voicefixer/vocoder/model/generator.py](voicefixer/vocoder/model/generator.py)
- [voicefixer/vocoder/model/modules.py](voicefixer/vocoder/model/modules.py)
- [voicefixer/vocoder/model/res_msd.py](voicefixer/vocoder/model/res_msd.py)
- [voicefixer/vocoder/model/util.py](voicefixer/vocoder/model/util.py)

</details>



## Overview

The Vocoder Module is a critical component of the VoiceFixer system responsible for synthesizing audio waveforms from mel spectrograms. After the VoiceFixer restoration process enhances a damaged audio's mel spectrogram representation, the vocoder transforms this frequency-domain representation back into a time-domain waveform that can be played as audio.

For information about the overall audio restoration pipeline, see [Audio Processing Pipeline](#2.2). For details about the restoration process that happens before vocoding, see [Restorer Module](#3.2).

```mermaid
flowchart LR
    subgraph "Vocoder Module"
        direction LR
        mel["Enhanced Mel Spectrogram"] --> v["Vocoder.forward()"]
        v --> norm["Normalize and Preprocess Mel"]
        norm --> generator["Generator Network"]
        generator --> wave["Generated Audio Waveform"]
    end
    
    mel:::input
    wave:::output
    
    classDef input fill:#f9f9f9,stroke:#333
    classDef output fill:#f9f9f9,stroke:#333
```

Sources: [voicefixer/vocoder/base.py:42-56](). [voicefixer/vocoder/model/util.py:1-40]()

## Architecture

The Vocoder Module implements a neural synthesizer that generates audio waveforms from mel spectrograms. It consists of two main components: the `Vocoder` class that manages the synthesis process and the `Generator` neural network that performs the actual waveform generation.

### Vocoder Class

The `Vocoder` class serves as the main interface for the vocoding process, handling model loading, preprocessing, and inference.

```mermaid
classDiagram
    class Vocoder {
        +model: Generator
        +weight_torch: Tensor
        +rate: int
        +forward(mel, cuda): Tensor
        +oracle(fpath, out_path, cuda): void
        -_load_pretrain(pth): void
    }
    
    class Generator {
        +channels: int
        +out_channels: int
        +upsample_scales: List
        +forward(conditions, use_res, f0): Tensor
        +remove_weight_norm(): void
    }
    
    Vocoder --> Generator : contains
```

Sources: [voicefixer/vocoder/base.py:10-33](). [voicefixer/vocoder/base.py:42-56]()

The `Vocoder` class:
- Initializes with a specified sample rate
- Downloads or loads pretrained model weights
- Preprocesses mel spectrograms for the generator
- Manages CUDA/CPU processing

### Generator Network 

The Generator network is a complex neural architecture responsible for transforming mel spectrograms into waveforms. It uses a series of upsampling layers and residual blocks to progressively generate high-resolution audio.

```mermaid
flowchart TD
    subgraph "Generator Network"
        direction TB
        input["Input Mel Spectrogram"] --> condnet["CondNet (Optional)"]
        condnet --> reflpad1["ReflectionPad1d"]
        reflpad1 --> conv1["WeightNorm Conv1d"]
        conv1 --> act1["Activation"]
        
        act1 --> up1["UpsampleNet 1"]
        up1 --> res1["ResStack 1"]
        res1 --> act2["Activation"]
        
        act2 --> up2["UpsampleNet 2"]
        up2 --> res2["ResStack 2"]
        res2 --> act3["Activation"]
        
        act3 --> up3["UpsampleNet 3"]
        up3 --> res3["ResStack 3"]
        res3 --> act4["Activation"]
        
        act4 --> up4["UpsampleNet 4"]
        up4 --> res4["ResStack 4"]
        res4 --> act5["Activation"]
        
        act5 --> reflpad2["ReflectionPad1d"]
        reflpad2 --> conv2["WeightNorm Conv1d"]
        conv2 --> tanh["Tanh"]
        
        tanh --> output["Output Waveform"]
    end
```

Sources: [voicefixer/vocoder/model/generator.py:12-145](). [voicefixer/vocoder/model/modules.py:433-528]()

## Key Components

### UpsampleNet

The `UpsampleNet` is a crucial component that progressively increases the temporal resolution of the signal through transposed convolutions, effectively transforming the compact mel representation into a high-resolution waveform.

```mermaid
classDiagram
    class UpsampleNet {
        +input_size: int
        +output_size: int
        +upsample_factor: int
        +skip_conv: Conv1d
        +layer: ConvTranspose1d or Sequential
        +forward(inputs): Tensor
    }
```

Sources: [voicefixer/vocoder/model/modules.py:433-528]()

UpsampleNet performs several key functions:
- Increases temporal resolution by a specified factor
- Uses transposed convolution or custom upsampling
- Includes skip connections to maintain information fidelity
- Optionally applies smoothing to reduce artifacts

### ResStack

The `ResStack` component provides residual connections that help maintain gradient flow through the deep network, allowing for better training of the model and higher quality generation.

```mermaid
classDiagram
    class ResStack {
        +channel: int
        +layers: ModuleList
        +use_wn: bool
        +use_shift_scale: bool
        +forward(x): Tensor
    }
```

Sources: [voicefixer/vocoder/model/modules.py:531-609](). [voicefixer/vocoder/model/res_msd.py:21-72]()

ResStack features:
- Multiple dilated convolution layers to capture different receptive fields
- Residual connections to improve gradient flow
- Optional wavenet-style processing
- Configurable depth and kernel sizes

## Preprocessing and Normalization

Before the mel spectrogram can be fed into the Generator, it undergoes several preprocessing steps:

1. **Mel Weighting**: The mel spectrogram is divided by a weight matrix to normalize frequency bands
2. **Amplitude to dB Conversion**: Conversion to decibel scale with configurable minimum level
3. **Normalization**: Values are normalized to a specific range
4. **Padding**: The input is padded to ensure proper processing by the network

```python
# Simplified preprocessing flow
mel = mel / self.weight_torch                     # Apply mel weighting
mel = tr_normalize(tr_amp_to_db(torch.abs(mel)) - 20.0)  # Convert to dB and normalize
mel = tr_pre(mel[:, 0, ...])                      # Padding and reshaping
```

Sources: [voicefixer/vocoder/base.py:42-56](). [voicefixer/vocoder/model/util.py:8-80]()

## Usage

The Vocoder Module can be used in two main ways:

### 1. Through the forward() method

```python
# Example usage of forward method
vocoder = Vocoder(sample_rate=44100)
waveform = vocoder.forward(mel_spectrogram, cuda=True)
```

The `forward()` method takes:
- A mel spectrogram tensor with shape [batchsize, 1, t-steps, 128]
- A boolean flag indicating whether to use CUDA acceleration
- Returns a waveform tensor with shape [batchsize, 1, samples]

### 2. Through the oracle() method

```python
# Example usage of oracle method
vocoder = Vocoder(sample_rate=44100)
vocoder.oracle(input_file_path, output_file_path, cuda=True)
```

The `oracle()` method:
- Takes an input audio file path
- Extracts its mel spectrogram
- Synthesizes a new waveform
- Saves the result to the specified output path

Sources: [voicefixer/vocoder/base.py:42-77]()

## Model Loading and Configuration

The vocoder automatically handles model downloading and loading:

1. The model checkpoint is expected in a cache directory (`~/.cache/voicefixer/synthesis_module/[sample_rate]`)
2. If not found, the system should download it automatically
3. The model weights are loaded with a custom function that handles potential state dictionary mismatches

```mermaid
flowchart TD
    start["Vocoder Initialization"] --> check{"Is checkpoint\nin cache?"}
    check -->|Yes| load["Load checkpoint"]
    check -->|No| download["Download from Zenodo"]
    download --> load
    load --> init["Initialize Generator"]
    init --> config["Configure network parameters"]
    config --> ready["Vocoder ready"]
```

Sources: [voicefixer/vocoder/base.py:10-33](). [voicefixer/vocoder/model/util.py:97-112]()

## Technical Specifications

| Parameter | Value |
|-----------|-------|
| Input dimensions | [batch, 1, time_steps, 128] |
| Output dimensions | [batch, 1, samples] |
| Sample rate | 44100 Hz (default) |
| Model type | Neural upsampling vocoder |
| Mel bins | 128 |
| Upsample scales | [3, 4, 5, 5] |
| Main components | UpsampleNet, ResStack |

Sources: [voicefixer/vocoder/base.py:10-77](). [voicefixer/vocoder/model/generator.py:12-169]()

## Integration with VoiceFixer

The Vocoder Module is called in the final stage of the VoiceFixer restoration process. The overall system:

1. Loads and segments the input audio
2. Converts audio to spectrograms
3. Processes spectrograms through the restoration model
4. Uses the vocoder to convert back to waveforms
5. Combines segments into the final output

```mermaid
flowchart LR
    subgraph "VoiceFixer Pipeline"
        direction LR
        input["Input Audio"] --> segmentation["Audio Segmentation"]
        segmentation --> spec["Spectrogram Conversion"]
        spec --> mels["Mel Spectrogram Processing"]
        mels --> enhancement["Enhancement Model"]
        enhancement --> enhanced_mel["Enhanced Mel Spectrogram"]
        enhanced_mel --> vocoder["Vocoder Module"]
        vocoder --> segments["Enhanced Audio Segments"]
        segments --> combine["Segment Combining"]
        combine --> output["Restored Audio"]
    end
    
    classDef highlight fill:#f9f9f9,stroke:#333
    vocoder:::highlight
```

Sources: [voicefixer/vocoder/base.py:1-87]()

The `VoiceFixer` class calls the vocoder's `forward()` method after processing the mel spectrogram through the restoration model, passing the appropriate CUDA settings depending on the user's hardware configuration.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voicefixer/tools/io.py](voicefixer/tools/io.py)
- [voicefixer/tools/modules/fDomainHelper.py](voicefixer/tools/modules/fDomainHelper.py)
- [voicefixer/tools/modules/pqmf.py](voicefixer/tools/modules/pqmf.py)
- [voicefixer/tools/pytorch_util.py](voicefixer/tools/pytorch_util.py)

</details>



This page documents the utility modules that support the core functionality of the VoiceFixer system. These utilities provide essential functions for audio processing in the frequency domain, subband analysis and synthesis, file I/O operations, and various PyTorch-related operations.

For information about the core VoiceFixer class, see [VoiceFixer Class](#3.1). For details on the audio restoration process, see [Restorer Module](#3.2).

## Overview of Utility Modules

VoiceFixer relies on several utility modules that provide specialized functionality used throughout the system:

```mermaid
graph LR
    A["VoiceFixer Core"] --> B["Frequency Domain Utilities"]
    A --> C["Subband Processing"]
    A --> D["File I/O Utilities"]
    A --> E["PyTorch Utilities"]
    
    subgraph "Audio Processing Utilities"
        B -->|"STFT/ISTFT"| B1["FDomainHelper"]
        B -->|"Spectrogram Conversions"| B1
        C -->|"Subband Analysis/Synthesis"| C1["PQMF"]
    end
    
    subgraph "General Utilities"
        D -->|"Data Persistence"| D1["IO Functions"]
        E -->|"CUDA Management"| E1["PyTorch Functions"]
        E -->|"Tensor Operations"| E1
    end
```

Sources: [voicefixer/tools/modules/fDomainHelper.py](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/fDomainHelper.py), [voicefixer/tools/modules/pqmf.py](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/pqmf.py), [voicefixer/tools/io.py](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/io.py), [voicefixer/tools/pytorch_util.py](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/pytorch_util.py)

## Frequency Domain Helper

The `FDomainHelper` class is a key utility for audio processing in the frequency domain. It provides methods for converting between the time domain (waveform) and frequency domain (spectrogram), and is used extensively in the voice restoration process.

### Class Structure and Key Methods

```mermaid
classDiagram
    class FDomainHelper {
        +__init__(window_size, hop_size, center, pad_mode, window, freeze_parameters, subband, root)
        +complex_spectrogram(input, eps)
        +reverse_complex_spectrogram(input, eps, length)
        +spectrogram(input, eps)
        +spectrogram_phase(input, eps)
        +wav_to_spectrogram_phase(input, eps)
        +spectrogram_phase_to_wav(sps, coss, sins, length)
        +wav_to_spectrogram(input, eps)
        +spectrogram_to_wav(input, spectrogram, length)
        +wav_to_complex_spectrogram(input, eps)
        +complex_spectrogram_to_wav(input, eps, length)
        +wav_to_complex_subband_spectrogram(input, eps)
        +complex_subband_spectrogram_to_wav(input, eps)
        +wav_to_mag_phase_subband_spectrogram(input, eps)
        +mag_phase_subband_spectrogram_to_wav(sps, coss, sins, length, eps)
    }
    
    class STFT {
        +forward(input)
    }
    
    class ISTFT {
        +forward(real, imag, length)
    }
    
    FDomainHelper --> STFT : uses
    FDomainHelper --> ISTFT : uses
    FDomainHelper --> PQMF : uses when subband is enabled
```

Sources: [voicefixer/tools/modules/fDomainHelper.py:7-198](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/fDomainHelper.py)

### Functionality Overview

The `FDomainHelper` provides a comprehensive set of transformations between time and frequency domains:

1. **Basic Spectrogram Operations**:
   - `spectrogram()`: Converts waveform to magnitude spectrogram
   - `spectrogram_phase()`: Extracts magnitude, cosine, and sine components
   - `wav_to_spectrogram()`: Multi-channel waveform to spectrogram

2. **Complex Spectrogram Operations**:
   - `complex_spectrogram()`: Waveform to complex spectrogram (real and imaginary parts)
   - `reverse_complex_spectrogram()`: Complex spectrogram back to waveform

3. **Conversion Back to Audio**:
   - `spectrogram_to_wav()`: Spectrogram back to waveform with phase information
   - `spectrogram_phase_to_wav()`: Magnitude, cosine, and sine components back to waveform

4. **Subband Processing** (when subband is enabled):
   - `wav_to_complex_subband_spectrogram()`: Waveform to subband complex spectrogram
   - `complex_subband_spectrogram_to_wav()`: Subband complex spectrogram back to waveform
   - `wav_to_mag_phase_subband_spectrogram()`: Waveform to subband magnitude-phase spectrogram
   - `mag_phase_subband_spectrogram_to_wav()`: Subband magnitude-phase spectrogram back to waveform

Sources: [voicefixer/tools/modules/fDomainHelper.py:66-233](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/fDomainHelper.py)

### Usage in VoiceFixer

The `FDomainHelper` is primarily used in the audio processing pipeline to:

1. Convert input audio to a frequency-domain representation
2. Process and enhance this representation
3. Convert back to the time domain for output

This facilitates the core voice restoration process, which operates in the frequency domain to better address specific types of audio degradation.

## Pseudo Quadrature Mirror Filter (PQMF)

The `PQMF` class provides subband analysis and synthesis functionality, which is useful for processing audio in multiple frequency bands independently.

### Class Structure and Key Methods

```mermaid
classDiagram
    class PQMF {
        +__init__(N, M, project_root)
        +analysis(inputs)
        +synthesis(data)
        +forward(inputs)
        -__analysis_channel(inputs)
        -__systhesis_channel(inputs)
    }
    
    class Conv1d {
        +forward(input)
    }
    
    PQMF --> Conv1d : uses for analysis and synthesis
```

Sources: [voicefixer/tools/modules/pqmf.py:25-116](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/pqmf.py)

### Functionality Overview

The PQMF (Pseudo Quadrature Mirror Filter) class implements a filter bank for audio subband decomposition and reconstruction:

1. **Initialization**: Loads filter coefficients from MAT files with specified number of subbands (N) and filter length (M)
2. **Analysis**: Decomposes an audio signal into multiple subbands
3. **Synthesis**: Reconstructs the original audio from subbands

This approach allows:
- Independent processing of different frequency regions
- More effective handling of frequency-specific degradations
- Improved restoration quality in complex audio restoration tasks

### Parameters

| Parameter | Description | Supported Values |
|-----------|-------------|------------------|
| N | Number of subbands | 2, 4, 8 |
| M | Filter length | 64 |

Sources: [voicefixer/tools/modules/pqmf.py:26-73](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/pqmf.py)

### Usage Flow

```mermaid
flowchart TD
    A["Input Audio"] --> B["PQMF.analysis()"]
    B --> C["Multiple Subbands"]
    C --> D["Process each subband<br>independently"]
    D --> E["PQMF.synthesis()"]
    E --> F["Reconstructed Audio"]
```

Sources: [voicefixer/tools/modules/pqmf.py:83-113](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/pqmf.py)

## File I/O Utilities

The VoiceFixer project includes simple utility functions for file operations, primarily focused on reading and writing various data formats.

### Available Functions

| Function | Description | File Format |
|----------|-------------|-------------|
| `read_list(fname)` | Read a text file as a list of strings | Text |
| `write_list(list, fname)` | Write a list of strings to a text file | Text |
| `write_json(my_dict, fname)` | Serialize a Python dictionary to a JSON file | JSON |
| `load_json(fname)` | Load a JSON file as a Python dictionary | JSON |
| `save_pickle(obj, fname)` | Serialize any Python object to a pickle file | Pickle |
| `load_pickle(fname)` | Load a pickle file into a Python object | Pickle |

Sources: [voicefixer/tools/io.py:1-44](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/io.py)

### Usage

These functions provide a standardized way to handle file I/O operations across the VoiceFixer project. They are particularly useful for:

1. Saving and loading configuration data
2. Persisting model state between sessions
3. Managing lists of files for batch processing
4. Storing and retrieving processing results

## PyTorch Utilities

The PyTorch utilities provide helper functions for working with PyTorch tensors and models, with a focus on CUDA management, tensor operations, and model diagnostics.

### Key Functions

```mermaid
graph TD
    A["PyTorch Utilities"] --> B["CUDA Management"]
    A --> C["Tensor Operations"]
    A --> D["Model Diagnostics"]
    
    subgraph "CUDA Management"
        B1["check_cuda_availability(cuda)"]
        B2["try_tensor_cuda(tensor, cuda)"]
        B3["move_data_to_device(x, device)"]
    end
    
    subgraph "Tensor Operations"
        C1["to_log(input)"]
        C2["from_log(input)"]
        C3["tensor2numpy(tensor)"]
    end
    
    subgraph "Model Diagnostics"
        D1["count_parameters(model)"]
        D2["count_flops(model, audio_length)"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
```

Sources: [voicefixer/tools/pytorch_util.py:1-180](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/pytorch_util.py)

### Functionality Overview

1. **CUDA Management**:
   - `check_cuda_availability(cuda)`: Validates that CUDA is available when requested
   - `try_tensor_cuda(tensor, cuda)`: Moves a tensor to CUDA if available and requested
   - `move_data_to_device(x, device)`: Converts numpy arrays to appropriate tensor types and moves to the specified device

2. **Tensor Operations**:
   - `to_log(input)`: Safely converts tensors to logarithmic scale
   - `from_log(input)`: Converts logarithmic scale tensors back to linear scale
   - `tensor2numpy(tensor)`: Safely converts tensors to numpy arrays, handling CUDA tensors appropriately

3. **Model Diagnostics**:
   - `count_parameters(model)`: Counts trainable parameters in a model
   - `count_flops(model, audio_length)`: Estimates floating-point operations for a model with given audio length

Sources: [voicefixer/tools/pytorch_util.py:6-180](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/pytorch_util.py)

## Integration with VoiceFixer

The utility modules are integrated throughout the VoiceFixer system. Here's how they fit into the overall architecture:

```mermaid
graph TD
    A["VoiceFixer.restore()"] --> B["Audio Loading"]
    B --> C["Preprocessing"]
    C --> D["Audio Restoration"]
    D --> E["Vocoder Processing"]
    E --> F["Final Output"]
    
    subgraph "Utility Dependencies"
        B -.->|"IO Utilities"| IO["io.py"]
        C -.->|"PyTorch Utilities"| PU["pytorch_util.py"]
        D -.->|"Frequency Domain Processing"| FD["fDomainHelper.py"]
        D -.->|"Subband Processing"| PQ["pqmf.py"]
        E -.->|"PyTorch Utilities"| PU
    end
```

Sources: [voicefixer/tools/modules/fDomainHelper.py](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/fDomainHelper.py), [voicefixer/tools/modules/pqmf.py](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/modules/pqmf.py), [voicefixer/tools/io.py](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/io.py), [voicefixer/tools/pytorch_util.py](https://github.com/haoheliu/voicefixer/blob/main/voicefixer/tools/pytorch_util.py)

---

# Page: Interfaces

# Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bin/voicefixer](bin/voicefixer)
- [test/streamlit.py](test/streamlit.py)
- [voicefixer/__main__.py](voicefixer/__main__.py)

</details>



This document describes the various interfaces available for interacting with the VoiceFixer system. VoiceFixer offers multiple ways to access its audio restoration capabilities, catering to different user needs and technical environments. This page focuses on how to use each interface rather than the underlying restoration algorithms. For details about the core architecture and processing pipeline, see [Architecture](#2) and [Core Components](#3).

## Interface Overview

VoiceFixer provides four primary interfaces:

1. Command Line Interface (CLI) - for batch processing and script integration
2. Python API - for programmatic use within Python applications
3. Streamlit Web UI - for interactive use through a browser
4. Docker Interface - for containerized deployment

The following diagram illustrates how these interfaces connect to the core VoiceFixer functionality:

```mermaid
graph TD
    User(["User"]) --> Interfaces
    
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        PythonAPI["Python API"]
        WebUI["Streamlit Web UI"]
        DockerCont["Docker Container"]
    end
    
    CLI --> Core
    PythonAPI --> Core
    WebUI --> Core
    DockerCont --> Core
    
    subgraph "Core"
        VF["VoiceFixer Class"]
        VF --> Processor["Audio Processing"]
        VF --> Vocoder["Neural Vocoder"]
    end
    
    Processor --> Output["Restored Audio"]
    Vocoder --> Output
```

Sources: [README.md:42-196](). [voicefixer/__main__.py:1-219]()

## Command Line Interface

The Command Line Interface (CLI) provides a straightforward way to process audio files using VoiceFixer. It supports processing individual files or entire directories of audio files.

### Installation

To use the CLI, first install VoiceFixer via pip:

```bash
pip install git+https://github.com/haoheliu/voicefixer.git
```

### Command Structure and Arguments

The CLI is implemented as a shell command `voicefixer` with the following structure:

```mermaid
flowchart TD
    VF["voicefixer command"] --> Input["Input Specification"]
    VF --> Options["Processing Options"]
    
    subgraph "Input Specification"
        SingleFile["Single File Mode"]
        Folder["Batch Processing Mode"]
        
        SingleFile --> infile["--infile/-i\nInput file path"]
        SingleFile --> outfile["--outfile/-o\nOutput file path"]
        
        Folder --> infolder["--infolder/-ifdr\nInput folder path"]
        Folder --> outfolder["--outfolder/-ofdr\nOutput folder path"]
    end
    
    subgraph "Processing Options"
        mode["--mode\n0, 1, 2, or all"]
        cuda["--disable-cuda\nDisable GPU"]
        silent["--silent\nSuppress messages"]
        weights["--weight_prepare\nOnly download weights"]
    end
```

The key arguments include:

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--infile` | `-i` | Path to input audio file | - |
| `--outfile` | `-o` | Path for output file | "outfile.wav" |
| `--infolder` | `-ifdr` | Input folder for batch processing | - |
| `--outfolder` | `-ofdr` | Output folder for batch processing | "outfolder" |
| `--mode` | - | Processing mode (0, 1, 2, or all) | "0" |
| `--disable-cuda` | - | Disable GPU acceleration | False |
| `--silent` | - | Suppress output messages | False |
| `--weight_prepare` | - | Only download weights | False |

Sources: [voicefixer/__main__.py:69-126](), [README.md:52-91]()

### Processing Modes

VoiceFixer provides three processing modes:

| Mode | Description |
|------|-------------|
| `0` | Original Model (default) |
| `1` | Add preprocessing module (remove higher frequencies) |
| `2` | Train mode (might work on seriously degraded real speech) |
| `all` | Run all modes - will output 1 wav file for each supported mode |

Sources: [README.md:43-50]()

### Example Usage

Basic file processing:
```bash
voicefixer --infile input.wav --outfile output.wav
```

Specifying a processing mode:
```bash
voicefixer --infile input.wav --outfile output.wav --mode 1
```

Processing all files in a folder:
```bash
voicefixer --infolder /path/to/input --outfolder /path/to/output
```

Running all processing modes:
```bash
voicefixer --infile input.wav --outfile output.wav --mode all
```

Sources: [README.md:59-82](), [voicefixer/__main__.py:147-212]()

### CLI Processing Flow

```mermaid
flowchart LR
    Input["Input File"] -->|"parse arguments"| Parse["Argument Parser"]
    Parse -->|"initialize"| VF["VoiceFixer()"]
    VF -->|"process file(s)"| Mode{"Mode Selection"}
    Mode -->|"mode 0, 1, or 2"| Process["Process with selected mode"]
    Mode -->|"mode all"| ProcessAll["Process with all 3 modes"]
    Process --> Output["Output File(s)"]
    ProcessAll --> Output
```

Sources: [voicefixer/__main__.py:69-216]()

## Python API

The Python API allows developers to integrate VoiceFixer directly into their Python applications.

### Installation

```bash
pip install voicefixer
```

### Key Components

The API consists of two main classes:

```mermaid
classDiagram
    class VoiceFixer {
        +restore(input, output, cuda, mode, vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, vocoder_func)
        -_load_wav(path, sample_rate, threshold)
        -_pre(model, input, cuda)
        +remove_higher_frequency(wav, ratio)
    }
    
    class Vocoder {
        +sample_rate
        +forward(mel, cuda)
        +oracle(fpath, out_path, cuda)
        -_load_pretrain(pth)
    }
    
    VoiceFixer ..> Vocoder : uses
```

Sources: [README.md:129-188]()

### VoiceFixer Class

The `VoiceFixer` class is the main entry point for audio restoration:

| Method | Description |
|--------|-------------|
| `restore(input, output, cuda, mode, vocoder_func)` | Processes an audio file and saves results |
| `restore_inmem(wav_10k, cuda, mode, vocoder_func)` | Processes in-memory audio data and returns results |
| `remove_higher_frequency(wav, ratio)` | Utility to remove higher frequencies from audio |

#### Example Usage:

```python
from voicefixer import VoiceFixer

# Initialize
voicefixer = VoiceFixer()

# Process a file
voicefixer.restore(
    input="input.wav",     # Input file path
    output="output.wav",   # Output file path
    cuda=True,            # Use GPU if available
    mode=0                # Processing mode
)
```

### Vocoder Class

The `Vocoder` class handles the conversion between mel spectrograms and audio:

| Method | Description |
|--------|-------------|
| `forward(mel, cuda)` | Converts mel spectrogram to audio |
| `oracle(fpath, out_path, cuda)` | Processes a file through the vocoder |

#### Example Usage:

```python
from voicefixer.vocoder import Vocoder

# Initialize a vocoder
vocoder = Vocoder(sample_rate=44100)

# Process a file through the vocoder
vocoder.oracle(
    fpath="input.wav",     # Input file
    out_path="output.wav", # Output file
    cuda=True              # Use GPU if available
)
```

### Custom Vocoder Integration

VoiceFixer supports using custom vocoders through the `vocoder_func` parameter:

```python
def convert_mel_to_wav(mel):
    """
    :param mel: [batchsize, 1, t-steps, n_mel]
    :return: [batchsize, 1, samples]
    """
    # Your custom vocoder implementation
    return wav

voicefixer.restore(
    input="input.wav",
    output="output.wav",
    cuda=True,
    mode=0,
    vocoder_func=convert_mel_to_wav
)
```

Sources: [README.md:230-253]()

## Streamlit Web UI

The Streamlit Web UI provides a user-friendly browser interface for VoiceFixer.

### Setup and Launching

First, clone the repository and install dependencies:

```bash
git clone https://github.com/haoheliu/voicefixer.git
cd voicefixer
```

Then, launch the Streamlit application:

```bash
streamlit run test/streamlit.py
```

Note: For Windows users, ensure you have [WGET](https://eternallybored.org/misc/wget) installed and added to the system path.

### Features and Usage

```mermaid
flowchart TD
    Upload["Upload WAV file"] --> Process["Process Audio"]
    Process --> Select["Select Processing Mode\n(0, 1, or 2)"]
    Select --> GPU{"GPU Available?"}
    GPU -->|"Yes"| ChooseGPU["Select GPU/CPU"]
    GPU -->|"No"| CPU["Process on CPU"]
    ChooseGPU --> Run["Run Processing"]
    CPU --> Run
    Run --> Results["Display Results\n- Original Audio\n- Processed Audio\n- Processing Time"]
```

The web interface allows users to:
1. Upload a WAV audio file
2. Select a processing mode (0, 1, or 2)
3. Choose whether to use GPU acceleration (if available)
4. Process the file and listen to the results directly in the browser

Sources: [README.md:94-128](), [test/streamlit.py:1-69]()

## Docker Interface

The Docker interface provides a containerized environment for running VoiceFixer.

### Building the Docker Image

```bash
# Clone the repository
git clone https://github.com/haoheliu/voicefixer.git
cd voicefixer

# Build the Docker image
docker build -t voicefixer:cpu .
```

For Linux and macOS users, a wrapper script is available:
```bash
./docker-build-local.sh
```

### Running VoiceFixer in Docker

The basic command structure for running VoiceFixer in Docker is:

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu [arguments]
```

Where `[arguments]` are the same arguments you would pass to the CLI.

For Linux and macOS users, a wrapper script is available:
```bash
./run.sh [arguments]
```

### Example

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu --infile data/my-input.wav --outfile data/my-output.wav --mode all
```

Sources: [README.md:192-226]()

## Interface Selection Guide

The following table can help you choose the most appropriate interface for your needs:

| Interface | Best For | Requirements | Advantages |
|-----------|----------|--------------|------------|
| Command Line | Batch processing, script integration | Python environment | Simple, scriptable |
| Python API | Integration with other Python code | Python environment | Flexible, programmable |
| Streamlit UI | Casual users, testing | Python environment, web browser | User-friendly, visual |
| Docker | Deployment, isolation | Docker | Consistent environment, no dependency conflicts |

Sources: [README.md:42-226]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bin/voicefixer](bin/voicefixer)
- [voicefixer/__main__.py](voicefixer/__main__.py)

</details>



This document explains how to use the VoiceFixer Command Line Interface (CLI) to restore degraded speech audio files from the terminal. The CLI provides a straightforward way to apply VoiceFixer's audio restoration capabilities to individual files or batches of files.

For programmatic usage of VoiceFixer in Python applications, see [Python API](#4.2) instead.

## Overview

The VoiceFixer CLI is a command-line tool that allows you to:
- Process individual audio files or all files in a directory
- Select from different restoration modes for different degradation types
- Control GPU usage for acceleration
- Monitor processing progress or run silently

## CLI Architecture

### Command Flow Diagram

```mermaid
flowchart TD
    User["User"] -->|"Executes"| BinScript["bin/voicefixer"]
    BinScript -->|"Calls"| MainModule["voicefixer.__main__.main()"]
    MainModule -->|"Parses"| Args["Command Arguments"]
    MainModule -->|"Validates"| CheckArgs["check_arguments()"]
    MainModule -->|"Initializes"| VF["VoiceFixer Instance"]
    
    subgraph "Processing Logic"
        VF -->|"For files"| WriteFile["writefile()"]
        VF -->|"For folders"| ProcessFolder["Process All WAV Files"]
        WriteFile -->|"Calls"| RestoreMethod["VoiceFixer.restore()"]
        ProcessFolder -->|"For each file"| WriteFile
    end
    
    CheckArgs -->|"Validates"| InFile["Input Path"]
    CheckArgs -->|"Creates if needed"| OutDir["Output Directory"]
    CheckArgs -->|"Validates"| OutFormat["Output Format"]
```

Sources: [bin/voicefixer:1-4](), [voicefixer/__main__.py:13-66](), [voicefixer/__main__.py:69-127]()

## Installation

To use the VoiceFixer CLI, install the package via pip:

```shell
pip install git+https://github.com/haoheliu/voicefixer.git
```

After installation, the `voicefixer` command becomes available in your terminal.

Sources: [README.md:52-57]()

## Command Arguments

The CLI accepts the following arguments:

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--infile` | `-i` | Input audio file path | "" |
| `--outfile` | `-o` | Output audio file path | "outfile.wav" |
| `--infolder` | `-ifdr` | Input folder containing WAV files | "" |
| `--outfolder` | `-ofdr` | Output folder for processed files | "outfolder" |
| `--mode` | - | Processing mode (0, 1, 2, or all) | "0" |
| `--disable-cuda` | - | Disable GPU acceleration | False |
| `--silent` | - | Suppress progress messages | False |
| `--weight_prepare` | - | Only download model weights without processing | False |

Sources: [voicefixer/__main__.py:70-126]()

## Processing Modes

VoiceFixer supports three processing modes, each designed for different types of audio degradation:

| Mode | Description | Use Case |
|------|-------------|----------|
| `0` | Original Model | Default choice for most degraded speech |
| `1` | Add preprocessing module | When higher frequencies need to be removed |
| `2` | Train mode | Experimental option for severely degraded speech |
| `all` | Run all modes | Creates 3 output files, one for each mode |

Sources: [README.md:43-50](), [voicefixer/__main__.py:103-113]()

### Processing Flow

```mermaid
flowchart TB
    Input["Input Audio File"]
    
    subgraph "Processing Pipeline"
        direction TB
        Mode{"--mode Parameter"}
        Mode -->|"0"| Original["Original Model"]
        Mode -->|"1"| Preproc["Add Preprocessing"]
        Mode -->|"2"| Train["Train Mode"]
        Mode -->|"all"| RunAll["Run all 3 modes"]
        
        Original --> Process["VoiceFixer.restore()"]
        Preproc --> Process
        Train --> Process
        RunAll --> MultipleOutputs["Generate 3 separate files"]
    end
    
    Input --> Mode
    Process --> Output["Restored Audio"]
    MultipleOutputs --> OutputFiles["output-mode0.wav<br>output-mode1.wav<br>output-mode2.wav"]
```

Sources: [voicefixer/__main__.py:147-174](), [README.md:72-81]()

## Usage Examples

### Processing a Single File

```shell
# Basic usage with default output name
voicefixer --infile recording.wav

# Specify output file
voicefixer --infile recording.wav --outfile fixed_recording.wav

# Process with mode 1
voicefixer --infile recording.wav --outfile fixed_recording.wav --mode 1

# Process with all modes
voicefixer --infile recording.wav --outfile fixed_recording.wav --mode all
```

When using `--mode all`, three output files will be created:
- `fixed_recording-mode0.wav`
- `fixed_recording-mode1.wav`
- `fixed_recording-mode2.wav`

Sources: [README.md:59-81]()

### Processing Multiple Files

To process all WAV files in a directory:

```shell
voicefixer --infolder /path/to/input_folder --outfolder /path/to/output_folder
```

You can also specify the mode:

```shell
voicefixer --infolder /path/to/input_folder --outfolder /path/to/output_folder --mode 2
```

Sources: [README.md:67-69](), [voicefixer/__main__.py:176-212]()

### Advanced Usage

```shell
# Disable GPU acceleration
voicefixer --infile recording.wav --outfile fixed.wav --disable-cuda

# Run silently (suppress progress messages)
voicefixer --infile recording.wav --outfile fixed.wav --silent

# Download and cache model weights without processing any files
voicefixer --weight_prepare
```

Sources: [voicefixer/__main__.py:114-126](), [CHANGELOG.md:8]()

## Implementation Details

### File Processing Function

The core function for processing files is `writefile()` [voicefixer/__main__.py:13-27](). This function:

1. Handles appending mode information to output filenames
2. Times the restoration process
3. Calls `VoiceFixer.restore()` with the appropriate parameters

### Argument Validation

Input arguments are validated by the `check_arguments()` function [voicefixer/__main__.py:36-66](), which:

1. Verifies that necessary inputs are provided
2. Checks that input files/folders exist
3. Creates output directories if needed
4. Validates output file format

### Processing Flow

The main processing flow [voicefixer/__main__.py:69-216]() is:

1. Parse command-line arguments
2. Set up CUDA based on availability and user preference
3. Initialize a VoiceFixer instance
4. Process files or folders based on provided arguments
5. Handle different processing modes

## Current Limitations

- Currently, only WAV files are supported as input
- Processing time varies depending on file length and hardware

Sources: [voicefixer/__main__.py:148-153]()

## Related Features

### Docker Container

If you prefer using Docker, VoiceFixer provides a Docker container that encapsulates the command-line interface. For more information, see [Docker](#5.1).

Sources: [README.md:192-226]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [voicefixer/base.py](voicefixer/base.py)

</details>



The VoiceFixer Python API provides programmatic access to the speech restoration capabilities of the VoiceFixer system. This documentation explains how to use the Python interface to restore degraded speech recordings, process audio files or in-memory audio data, and customize the restoration process. For command-line usage, see [Command Line Interface](#4.1).

## Installation

To use the VoiceFixer Python API, first install the package:

```bash
pip install voicefixer
```

Or install directly from the GitHub repository:

```bash
pip install git+https://github.com/haoheliu/voicefixer.git
```

Sources: [README.md:55-57]()

## API Overview

The VoiceFixer Python API consists of two main classes:

```mermaid
classDiagram
    class "VoiceFixer" {
        +restore(input, output, cuda, mode, your_vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, your_vocoder_func)
        +remove_higher_frequency(wav, ratio)
        -_load_wav(path, sample_rate, threshold)
        -_pre(model, input, cuda)
    }
    
    class "Vocoder" {
        +sample_rate: int
        +forward(mel, cuda)
        +oracle(fpath, out_path, cuda)
        -_load_pretrain(pth)
    }
    
    "VoiceFixer" ..> "Vocoder" : uses
```

Sources: [voicefixer/base.py:10-146]()

## Basic Usage

### Restoring an Audio File

The most common use case is restoring a degraded audio file:

```python
from voicefixer import VoiceFixer

# Initialize VoiceFixer
voicefixer = VoiceFixer()

# Restore a degraded audio file
voicefixer.restore(
    input="path/to/degraded.wav",  # Input audio file path
    output="path/to/restored.wav", # Output audio file path
    cuda=False,                    # Whether to use GPU acceleration
    mode=0                         # Processing mode (0, 1, or 2)
)
```

Sources: [README.md:158-174]()

### Processing Modes

VoiceFixer supports three different processing modes:

| Mode | Description |
|------|-------------|
| 0    | Original Model (default) - Standard restoration |
| 1    | Add preprocessing module - Removes higher frequencies |
| 2    | Train mode - May work better on seriously degraded speech |

```python
# Standard restoration
voicefixer.restore(input="input.wav", output="output_mode0.wav", mode=0)

# With preprocessing (for recordings with noise in higher frequencies)
voicefixer.restore(input="input.wav", output="output_mode1.wav", mode=1)

# For severely degraded speech
voicefixer.restore(input="input.wav", output="output_mode2.wav", mode=2)
```

Sources: [README.md:43-50]()

## Audio Processing Pipeline

When you call the `restore()` method, VoiceFixer processes audio through the following pipeline:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Load Audio"]
    B --> C["Split into Segments"]
    
    subgraph "For Each Segment"
        C --> D1{"Mode Selection"}
        D1 -->|"Mode 1"| D2["Remove Higher Frequencies"]
        D2 --> E
        D1 -->|"Mode 0/2"| E["Convert to Spectrogram"]
        
        E --> F["Convert to Mel"]
        F --> G["Neural Model Processing"]
        G --> H["Enhanced Mel Spectrogram"]
        H --> I["Vocoder Synthesis"]
        I --> J["Segment Alignment"]
    end
    
    J --> K["Combine Segments"]
    K --> L["Save Output Audio"]
```

Sources: [voicefixer/base.py:107-146]()

## Advanced Usage

### Processing In-Memory Audio

For applications that need to process audio in memory:

```python
import librosa
import numpy as np
from voicefixer import VoiceFixer

# Initialize VoiceFixer
voicefixer = VoiceFixer()

# Load audio into memory
wav_data, sr = librosa.load("input.wav", sr=44100)

# Process in memory
restored_wav = voicefixer.restore_inmem(
    wav_10k=wav_data,       # Audio waveform (numpy array)
    cuda=False,             # Whether to use GPU acceleration
    mode=0                  # Processing mode
)

# Now restored_wav is a numpy array containing the restored audio
```

Sources: [voicefixer/base.py:107-139]()

### Using Custom Vocoders

VoiceFixer allows you to use your own vocoder for generating audio from the enhanced mel spectrograms:

```python
def custom_vocoder_function(mel):
    """
    :param mel: [batchsize, 1, t-steps, n_mel] - Mel spectrogram
    :return: [batchsize, 1, samples] - Waveform
    """
    # Your vocoder implementation here
    return wav

# Use your custom vocoder
voicefixer.restore(
    input="input.wav",
    output="output.wav",
    cuda=False,
    mode=0,
    your_vocoder_func=custom_vocoder_function
)
```

Note that for compatibility, your vocoder should work with 44.1kHz audio and mel spectrograms with 128 frequency bins.

Sources: [README.md:229-255]()

## API Reference

### VoiceFixer Class

```mermaid
classDiagram
    class "VoiceFixer" {
        -_model: voicefixer_fe
        -analysis_module_ckpt: str
        +__init__()
        +restore(input, output, cuda, mode, your_vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, your_vocoder_func)
        +remove_higher_frequency(wav, ratio)
        -_load_wav_energy(path, sample_rate, threshold)
        -_load_wav(path, sample_rate, threshold)
        -_amp_to_original_f(mel_sp_est, mel_sp_target, cutoff)
        -_trim_center(est, ref)
        -_pre(model, input, cuda)
    }
```

#### Methods

##### `__init__()`
Initializes the VoiceFixer instance and loads the pre-trained model.

##### `restore(input, output, cuda=False, mode=0, your_vocoder_func=None)`
Restores a degraded audio file.

Parameters:
- `input` (str): Path to input audio file
- `output` (str): Path to save restored audio
- `cuda` (bool): Whether to use GPU acceleration
- `mode` (int): Processing mode (0, 1, or 2)
- `your_vocoder_func` (callable, optional): Custom vocoder function

##### `restore_inmem(wav_10k, cuda=False, mode=0, your_vocoder_func=None)`
Restores in-memory audio data.

Parameters:
- `wav_10k` (numpy.ndarray): Audio waveform at 44.1kHz
- `cuda` (bool): Whether to use GPU acceleration
- `mode` (int): Processing mode (0, 1, or 2)
- `your_vocoder_func` (callable, optional): Custom vocoder function

Returns:
- (numpy.ndarray): Restored audio waveform

##### `remove_higher_frequency(wav, ratio=0.95)`
Removes higher frequency components from audio.

Parameters:
- `wav` (numpy.ndarray): Audio waveform
- `ratio` (float): Energy ratio threshold for frequency cutoff

Returns:
- (numpy.ndarray): Processed audio waveform

Sources: [voicefixer/base.py:10-146]()

### Vocoder Class

The VoiceFixer package also includes a Vocoder class that can be used independently:

```python
from voicefixer import Vocoder

# Initialize the vocoder
vocoder = Vocoder(sample_rate=44100)

# Synthesize audio from an original file's mel spectrogram
vocoder.oracle(
    fpath="input.wav",       # Source audio file
    out_path="output.wav",   # Output file path
    cuda=False               # Whether to use GPU
)
```

This is useful for testing the vocoder component separately or for specialized applications.

Sources: [README.md:176-188]()

## Internal Processing Flow

When you call the `restore()` method, VoiceFixer performs the following sequence of operations:

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "VoiceFixer" as VF
    participant "Neural Model" as NM
    participant "Vocoder" as V
    
    C->>VF: restore(input, output, cuda, mode)
    VF->>VF: _load_wav(input)
    VF->>VF: restore_inmem(wav_10k, cuda, mode)
    
    loop For each 30-second segment
        alt mode == 1
            VF->>VF: remove_higher_frequency(segment)
        end
        
        VF->>VF: _pre(model, segment, cuda)
        VF->>NM: forward(sp, mel_noisy)
        NM-->>VF: out_model
        
        alt custom_vocoder_func is None
            VF->>V: forward(denoised_mel, cuda)
            V-->>VF: audio_output
        else
            VF->>C: your_vocoder_func(denoised_mel)
            C-->>VF: audio_output
        end
        
        VF->>VF: _trim_center(audio_output, segment)
    end
    
    VF->>VF: save_wave(out_np_wav, output)
    VF-->>C: return
```

Note that for long files, VoiceFixer processes audio in 30-second segments to manage memory efficiently.

Sources: [voicefixer/base.py:107-146]()

## Example Test Script

The repository includes a test script that demonstrates the basic functionality:

```python
from voicefixer import VoiceFixer, Vocoder
import os

# Initialize VoiceFixer
voicefixer = VoiceFixer()

# Test different modes
for mode in [0, 1, 2]:
    voicefixer.restore(
        input="test/utterance/original/original.flac",
        output=f"test/utterance/output/output_mode_{mode}.flac",
        cuda=False,
        mode=mode
    )

# Test Vocoder
vocoder = Vocoder(sample_rate=44100)
vocoder.oracle(
    fpath="test/utterance/original/p360_001_mic1.flac",
    out_path="test/utterance/output/oracle.flac",
    cuda=False
)
```

Sources: [README.md:156-188]()

## Best Practices

1. **Mode Selection**: Start with mode 0 (default). If results are unsatisfactory, try mode 1 for audio with high-frequency noise or mode 2 for severely degraded recordings.

2. **GPU Acceleration**: For faster processing, set `cuda=True` if you have a CUDA-compatible GPU.

3. **File Format**: VoiceFixer works with WAV and FLAC formats. For best results, ensure input audio is at 44.1kHz sample rate.

4. **Segment Processing**: Be aware that very long files are processed in 30-second segments and then recombined. This is done automatically.

5. **Custom Vocoders**: When implementing a custom vocoder, ensure it works with 44.1kHz audio and 128 mel frequency bins for compatibility.

Sources: [voicefixer/base.py:107-146](), [README.md:43-50]()

---

# Page: Streamlit App

# Streamlit App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [test/streamlit.py](test/streamlit.py)

</details>



This document describes the Streamlit-based web interface for VoiceFixer, which provides a user-friendly way to interact with the VoiceFixer audio restoration system through a browser. For information about other interfaces like the Command Line Interface, see [Command Line Interface](#4.1), or for programmatic usage, see [Python API](#4.2).

## Overview

The Streamlit app offers a simple web interface where users can:
- Upload audio files in WAV format
- Select the processing mode (0, 1, or 2)
- Enable/disable GPU acceleration (if available)
- Listen to both original and restored audio
- View processing time information

```mermaid
flowchart TD
    U["User"] --> WUI["Web UI (Streamlit)"]
    WUI --> UL["Upload WAV file"]
    UL --> MS["Mode Selection 
    (0, 1, or 2)"]
    MS --> GA{"GPU Available?"}
    GA -->|"Yes"| GS["GPU Selection"]
    GA -->|"No"| PR["Process with CPU"]
    GS --> PR
    PR --> VF["VoiceFixer.restore_inmem()"]
    VF --> PA["Play Result Audio"]
    PA --> U
```

Sources: [test/streamlit.py:25-68](), [README.md:103-123]()

## Installation and Setup

To use the Streamlit app, follow these steps:

1. Install VoiceFixer via pip:
   ```
   pip install voicefixer
   ```

2. Clone the VoiceFixer repository:
   ```
   git clone https://github.com/haoheliu/voicefixer.git
   cd voicefixer
   ```

3. Start the Streamlit web server:
   ```
   streamlit run test/streamlit.py
   ```

**Note for Windows Users**: Ensure you have [WGET](https://eternallybored.org/misc/wget) installed and added to the system path.

**First-Time Users**: When running for the first time, the web page may remain blank for several minutes while downloading model weights. You can monitor the download progress in the terminal.

Sources: [README.md:103-117]()

## Technical Implementation

### Initialization

The Streamlit app uses Streamlit's experimental singleton feature to ensure the VoiceFixer is initialized only once and shared across sessions:

```mermaid
classDiagram
    class "StreamlitApp" {
        voice_fixer: VoiceFixer
        sample_rate: int
    }
    
    class "VoiceFixer" {
        +restore_inmem(wav, mode, cuda)
        -_model
    }
    
    "StreamlitApp" --> "VoiceFixer" : initializes
```

Sources: [test/streamlit.py:12-18]()

The initialization code creates a singleton instance of `VoiceFixer` that is reused throughout the application's lifecycle:

```python
@st.experimental_singleton
def init_voicefixer():
    return VoiceFixer()

# init with global shared singleton instance
voice_fixer = init_voicefixer()
```

This approach ensures that the model weights are loaded only once, improving performance and resource utilization.

Sources: [test/streamlit.py:12-18]()

### User Interface Components

The user interface consists of several key components:

1. **File Uploader**: Allows users to upload WAV files for processing
2. **Mode Selector**: Radio buttons to select the VoiceFixer processing mode
3. **GPU Toggle** (if available): Option to enable/disable GPU acceleration
4. **Audio Players**: To play both original and processed audio

```mermaid
flowchart LR
    subgraph "Streamlit UI Components"
        FU["File Uploader
        (.wav files)"]
        MS["Mode Selector
        (0, 1, 2)"]
        GT["GPU Toggle
        (if available)"]
        AP["Audio Players
        (original & restored)"]
        TI["Time Information
        Display"]
    end

    FU --> PR["Processing Logic"]
    MS --> PR
    GT --> PR
    PR --> AP
    PR --> TI
```

Sources: [test/streamlit.py:24-68]()

### Processing Flow

When a user uploads a WAV file, the following processing flow occurs:

1. The WAV file is loaded using `librosa.load()` with the specified sample rate (44100 Hz)
2. The user selects the processing mode and GPU option (if available)
3. Processing time is measured
4. The audio is processed using `voice_fixer.restore_inmem()`
5. The original and processed audio are displayed with audio players
6. Processing time is displayed

```mermaid
sequenceDiagram
    participant User
    participant UI as "Streamlit UI"
    participant VF as "VoiceFixer"
    participant LibAudio as "Audio Libraries"
    
    User->>UI: Upload WAV file
    User->>UI: Select mode & GPU option
    UI->>LibAudio: Load audio with librosa
    LibAudio-->>UI: Return audio array
    
    Note over UI: Start timing
    
    UI->>VF: restore_inmem(audio, mode, cuda)
    VF-->>UI: Return processed audio
    
    Note over UI: End timing
    
    UI->>LibAudio: Convert to WAV format
    LibAudio-->>UI: Return WAV buffer
    UI->>User: Display original audio
    UI->>User: Display processed audio
    UI->>User: Show processing time
```

Sources: [test/streamlit.py:30-68]()

## GPU Acceleration

If CUDA is available on the system, the Streamlit app offers an option to enable GPU acceleration for faster processing:

```python
if torch.cuda.is_available():
    is_cuda = st.radio("Turn on GPU", [True, False])
    if is_cuda != list(voice_fixer._model.parameters())[0].is_cuda:
        device = "cuda" if is_cuda else "cpu"
        voice_fixer._model = voice_fixer._model.to(device)
else:
    is_cuda = False
```

This code checks if the model is already on the desired device and moves it if necessary, avoiding unnecessary device transfers.

Sources: [test/streamlit.py:38-44]()

## Integration with VoiceFixer Core

The Streamlit app integrates with the core VoiceFixer functionality through the `restore_inmem()` method, which processes audio data in memory:

```mermaid
flowchart TD
    subgraph "Streamlit App"
        UI["User Interface"]
        UA["Upload Audio"]
        PA["Play Audio"]
    end
    
    subgraph "VoiceFixer Core"
        VF["VoiceFixer Class"]
        RM["Restoration Method"]
        VM["VoiceFixer Model"]
        VO["Vocoder"]
    end
    
    UI --> UA
    UA --> VF
    VF --> RM
    RM --> VM
    VM --> VO
    VO --> PA
    PA --> UI
```

Sources: [test/streamlit.py:52](), [README.md:130-155]()

## Example Usage

A typical usage scenario of the Streamlit app would be:

1. Start the Streamlit app with `streamlit run test/streamlit.py`
2. Upload a WAV file using the file uploader
3. Select the appropriate processing mode:
   - Mode 0: Original Model (default)
   - Mode 1: Add preprocessing module (remove higher frequency)
   - Mode 2: Train mode (for seriously degraded speech)
4. Enable GPU acceleration if available and desired
5. Listen to the original and processed audio
6. Check the processing time displayed

For first-time users, a sample low-quality audio file is available in the repository at `test/utterance/original/original.wav` for testing.

Sources: [README.md:121-123](), [test/streamlit.py:34-37]()

## Performance Considerations

The Streamlit app's performance depends on:

1. **Hardware Specifications**: CPU/GPU capabilities affect processing speed
2. **Audio Length**: Longer files take more time to process
3. **Processing Mode**: Different modes may have different performance characteristics
4. **Device Selection**: GPU acceleration can significantly improve performance

The app displays the processing time after each operation, allowing users to compare the performance of different configurations.

Sources: [test/streamlit.py:46-54](), [test/streamlit.py:67]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-build-local.sh](docker-build-local.sh)

</details>



This page documents the various methods for deploying VoiceFixer in different environments. While the [Interfaces](#4) section covers how to interact with VoiceFixer, this page focuses on how to package, distribute, and run VoiceFixer in production scenarios.

## Deployment Options Overview

VoiceFixer offers several deployment options to accommodate different usage scenarios and environments.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        PIP["Python Package Installation"]
        CLI["Command Line Interface Deployment"]
        WEB["Web Application (Streamlit)"]
        DOCKER["Docker Container"]
    end
    
    USER(["User"]) --> PIP
    USER --> CLI
    USER --> WEB
    USER --> DOCKER
    
    PIP --> VOICEFIXER["VoiceFixer Core System"]
    CLI --> VOICEFIXER
    WEB --> VOICEFIXER
    DOCKER --> VOICEFIXER
    
    VOICEFIXER --> AUDIO["Audio Restoration"]
```

Sources: [README.md:41-226]()

## Python Package Deployment

The simplest deployment method is installing VoiceFixer as a Python package via pip. This allows you to integrate VoiceFixer into your Python applications or use it programmatically.

### Installation Process

```mermaid
flowchart LR
    START["Start Installation"] --> INSTALL["pip install git+https://github.com/haoheliu/voicefixer.git"]
    INSTALL --> IMPORT["Import VoiceFixer in Python script"]
    IMPORT --> INITIALIZE["Initialize VoiceFixer instance"]
    INITIALIZE --> USE["Use restore() method to process audio"]
```

Sources: [README.md:54-57](), [README.md:130-134]()

### Usage Example

After installation, you can import and use VoiceFixer in your Python scripts:

```python
from voicefixer import VoiceFixer

# Initialize a VoiceFixer instance
voicefixer = VoiceFixer()

# Restore an audio file
voicefixer.restore(
    input="path/to/input.wav",     # Input audio file
    output="path/to/output.wav",   # Output destination
    cuda=False,                    # GPU acceleration
    mode=0                         # Processing mode
)
```

Sources: [README.md:136-154]()

## Command Line Interface Deployment

VoiceFixer provides a command-line interface for direct usage without writing code. This is useful for batch processing or integration into shell scripts.

### CLI Installation

```
pip install git+https://github.com/haoheliu/voicefixer.git
```

Sources: [README.md:54-57]()

### CLI Usage Patterns

The command-line interface supports various operations:

| Operation | Command Example |
|-----------|----------------|
| Process a single file | `voicefixer --infile input.wav --outfile output.wav` |
| Process a folder of files | `voicefixer --infolder /path/to/input --outfolder /path/to/output` |
| Select processing mode | `voicefixer --infile input.wav --mode 1` |
| Run all processing modes | `voicefixer --infile input.wav --mode all` |
| Pre-load weights only | `voicefixer --weight_prepare` |

Sources: [README.md:52-92](), [CHANGELOG.md:8]()

## Web Application Deployment

VoiceFixer can be deployed as a web application using Streamlit, providing a user-friendly interface for audio restoration.

```mermaid
sequenceDiagram
    participant User
    participant Streamlit as "Streamlit Web Server"
    participant VF as "VoiceFixer System"
    participant Models as "Model Weights"
    
    User->>Streamlit: Access web interface
    Streamlit->>VF: Initialize
    VF-->>Models: Download models (first run)
    User->>Streamlit: Upload audio file
    User->>Streamlit: Select processing mode
    User->>Streamlit: Click "Process"
    Streamlit->>VF: Process audio
    VF-->>Streamlit: Return processed audio
    Streamlit-->>User: Display waveform and play controls
    User->>Streamlit: Download processed file
```

### Deployment Steps

1. Clone the repository:
   ```
   git clone https://github.com/haoheliu/voicefixer.git
   cd voicefixer
   ```

2. Launch the Streamlit application:
   ```
   streamlit run test/streamlit.py
   ```

3. Access the web interface through your browser (typically at http://localhost:8501)

Sources: [README.md:94-127]()

## Docker Deployment

Docker provides an isolated, consistent environment for running VoiceFixer regardless of the host system configuration. This is especially useful for production deployments or when avoiding dependency conflicts.

```mermaid
flowchart TD
    subgraph "Docker Deployment Process"
        BUILD["Build Docker Image<br>docker build -t voicefixer:cpu ."]
        RUN["Run Container<br>docker run --rm -v $(pwd)/data:/opt/voicefixer/data voicefixer:cpu"]
        CMD["Run VoiceFixer Commands<br>--infile data/input.wav --outfile data/output.wav"]
    end
    
    BUILD --> RUN
    RUN --> CMD
    
    subgraph "Docker Container Structure"
        PYTHON["Python 3.11"]
        DEPS["Dependencies<br>(NumPy, Librosa, PyTorch, etc.)"]
        VF["VoiceFixer Package"]
        CACHE["Cached Model Weights"]
        MOUNTS["Mounted Data Volume"]
    end
```

### Docker Image Details

The Docker image is based on Python 3.11 and includes all necessary dependencies. The image size is approximately 10GB, with most of that (9.8GB) being dependencies. The Dockerfile handles all configuration automatically.

Key features of the Docker deployment:
- Pre-loaded model weights
- Isolated environment with correct dependencies
- Volume mounting for easy file access
- Compatible with all VoiceFixer CLI arguments

Sources: [README.md:192-199](), [Dockerfile:1-31]()

### Building and Running the Docker Image

#### Manual Build and Run

```bash
# Build the Docker image
cd voicefixer
docker build -t voicefixer:cpu .

# Run VoiceFixer in a Docker container
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu --infile data/input.wav --outfile data/output.wav
```

Sources: [README.md:203-214]()

#### Using Wrapper Scripts (Linux and macOS)

VoiceFixer provides wrapper scripts to simplify Docker usage on Linux and macOS:

```bash
# Build the Docker image
./docker-build-local.sh

# Run VoiceFixer in a Docker container
./run.sh --infile data/input.wav --outfile data/output.wav --mode all
```

Sources: [README.md:216-226](), [docker-build-local.sh:1-4]()

### Docker Container Architecture

The Docker container provides a clean, isolated environment with:

1. All dependencies pre-installed
2. Model weights pre-downloaded
3. VoiceFixer installed and ready to use
4. A non-root user (voicefixer) for better security
5. Volume mounting for easy data exchange

```mermaid
flowchart TD
    subgraph "Host System"
        HDATA["Local Data Directory"]
    end
    
    subgraph "Docker Container"
        USER["Non-root User: voicefixer"]
        APP["VoiceFixer Application<br>/opt/voicefixer"]
        CDATA["Container Data Directory<br>/opt/voicefixer/data"]
        MODELS["Pre-downloaded Model Weights<br>~/.cache/voicefixer/"]
    end
    
    HDATA <--> CDATA
    USER --> APP
    APP --> MODELS
```

Sources: [Dockerfile:1-31]()

## Environment-Specific Considerations

### Windows Deployment Notes

When deploying on Windows, particularly with the Streamlit interface, ensure that:
- WGET is installed and added to the system path
- Model weights are properly cached in the user directory

For users experiencing difficulties downloading model weights in China, alternative download sources are available via Baidu Netdisk.

Sources: [README.md:110-127]()

### Production Deployment Recommendations

For production environments:
1. Use Docker for consistent deployments
2. Pre-download model weights to avoid startup delays
3. Consider resource requirements (Docker image is ~10GB)
4. For high-throughput applications, use GPU acceleration when available

Sources: [README.md:192-199]()

## Integration with Other Services

VoiceFixer can be integrated with other services using its Python API or command-line interface:

```mermaid
flowchart LR
    subgraph "Integration Options"
        API["Python API"]
        CLI["Command Line Interface"]
        DOCKER["Docker Container"]
    end
    
    API --> WEB["Web Services"]
    API --> APP["Desktop Applications"]
    CLI --> SCRIPTS["Shell Scripts"]
    CLI --> BATCH["Batch Processing"]
    DOCKER --> CI["CI/CD Pipelines"]
    DOCKER --> CLOUD["Cloud Services"]
```

Sources: [README.md:129-155](), [README.md:192-226]()

---

# Page: Docker

# Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-build-local.sh](docker-build-local.sh)

</details>



This document details how to use VoiceFixer through Docker, providing a containerized environment that ensures consistent runtime behavior across different platforms. Docker deployment simplifies environment setup and dependency management when using VoiceFixer. For other deployment options, such as Python API or command-line interface, see [Command Line Interface](#4.1) and [Python API](#4.2).

## Overview of VoiceFixer Docker Integration

VoiceFixer provides Docker support to enable portable and isolated execution environments, ensuring that all dependencies are properly installed without affecting the host system.

```mermaid
flowchart TD
    User["User"] --> Command["Docker Command"]
    Command --> Docker["Docker Container"]
    
    subgraph "Host System"
        InputFiles["Input Audio Files"]
        OutputFiles["Output Audio Files"]
    end
    
    subgraph "Docker Container"
        Entrypoint["voicefixer CLI"]
        VoiceFixer["VoiceFixer Engine"]
        Models["Pre-downloaded Models"]
    end
    
    InputFiles --> Docker
    Docker --> OutputFiles
    Entrypoint --> VoiceFixer
    Models --> VoiceFixer
```

Sources: [README.md:192-227](), [Dockerfile:1-32]()

## Docker Image Structure

The VoiceFixer Docker image is built on a Python base image and includes all necessary dependencies and pre-downloaded model weights to ensure the system is ready to use without additional setup.

```mermaid
flowchart TD
    Base["Python 3.11 Base Image"]
    Dependencies["Python Dependencies"]
    VoiceFixer["VoiceFixer Package"]
    Models["Pre-downloaded Models"]
    User["Non-root User: voicefixer"]
    
    Base --> Dependencies
    Dependencies --> VoiceFixer
    VoiceFixer --> Models
    VoiceFixer --> User
    
    subgraph "Key Dependencies"
        numpy["numpy"]
        librosa["librosa"]
        torch["torch"]
        torchlibrosa["torchlibrosa"]
        streamlit["streamlit"]
    end
    
    Dependencies --> Key Dependencies
```

Sources: [Dockerfile:1-32]()

## Docker Image Size Considerations

The Docker image for VoiceFixer is approximately 10GB in size. This is primarily due to the dependencies that consume around 9.8GB, while the VoiceFixer code itself accounts for only about 200MB, including the model weights.

| Component | Approximate Size |
|-----------|------------------|
| Python dependencies | 9.8GB |
| VoiceFixer code and models | 200MB |
| Total image size | 10GB |

Sources: [README.md:194-198]()

## Building the Docker Image

The Docker image must be built locally as it's not published to any container registry. Building the image also automatically downloads the model weights, preparing the container for immediate use.

### Manual Build Method

```bash
cd voicefixer
docker build -t voicefixer:cpu .
```

### Using the Helper Script (Linux/macOS)

```bash
cd voicefixer
./docker-build-local.sh
```

Sources: [README.md:204-220](), [docker-build-local.sh:1-4]()

## Running VoiceFixer with Docker

When running VoiceFixer via Docker, you need to mount a volume to share files between your host system and the container. The container is configured to use the VoiceFixer CLI as its entrypoint.

```mermaid
sequenceDiagram
    participant User
    participant Docker as Docker Container
    participant VF as VoiceFixer
    
    User->>Docker: Run container with volume mount
    User->>Docker: Pass CLI arguments
    Docker->>VF: Initialize VoiceFixer
    Docker->>VF: Process audio with specified mode
    VF->>Docker: Return processed audio
    Docker->>User: Save output file to mounted volume
```

### Basic Docker Run Command

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu [CLI arguments]
```

Where:
- `--rm`: Removes the container after execution
- `-v "$(pwd)/data:/opt/voicefixer/data"`: Mounts the local `data` directory to `/opt/voicefixer/data` in the container
- `voicefixer:cpu`: The Docker image name
- `[CLI arguments]`: Any standard VoiceFixer CLI arguments

Sources: [README.md:211-214]()

### Using the Wrapper Script (Linux/macOS)

```bash
./run.sh [CLI arguments]
```

This wrapper script simplifies the Docker run command by abstracting the volume mounting details.

Sources: [README.md:222-226]()

## Usage Examples

### Processing a Single File with Default Mode

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu --infile data/input.wav --outfile data/output.wav
```

### Processing a File with a Specific Mode

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu --infile data/input.wav --outfile data/output.wav --mode 1
```

### Processing a File with All Modes

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu --infile data/input.wav --outfile data/output.wav --mode all
```

Sources: [README.md:213-214]()

## Docker File Organization

The Docker setup in VoiceFixer uses a specific directory structure to organize files within the container.

| Path | Purpose |
|------|---------|
| `/opt/voicefixer` | Working directory within the container |
| `/opt/voicefixer/data` | Mount point for input/output files |
| `~/.cache/voicefixer` | Cache directory for model weights (inside the container) |

Sources: [Dockerfile:6](), [README.md:211-214]()

## Technical Details

### Dockerfile Breakdown

The Dockerfile performs the following operations:

1. Uses Python 3.11 on Debian Bookworm as the base image
2. Installs all necessary Python dependencies
3. Copies the VoiceFixer codebase into the container
4. Creates a non-root user to run the application
5. Installs the VoiceFixer package
6. Downloads model weights during build
7. Sets the entrypoint to the `voicefixer` command

Sources: [Dockerfile:1-32]()

### Environment Configuration

The Dockerfile sets several environment variables:

- `PYTHONUNBUFFERED=1`: Ensures Python output is not buffered
- `PATH="${PATH}:${WORKDIR_PATH}/.local/bin"`: Adds the local bin directory to the PATH

Sources: [Dockerfile:7-27]()

## Best Practices

1. Always mount a volume to share input and output files with the container
2. Use the `--rm` flag to automatically remove the container after execution
3. Organize your input files in a dedicated directory to simplify volume mounting
4. Use relative paths inside the container to refer to files in the mounted volume

Sources: [README.md:211-214]()

## Troubleshooting

### Common Issues

- **Volume mounting errors**: Ensure the host directory exists before mounting
- **Permission issues**: Check that the mounted directory has appropriate read/write permissions
- **Path problems**: Use paths relative to the mounted directory (e.g., `data/input.wav` not `/opt/voicefixer/data/input.wav`)

Sources: [README.md:192-227]()

## How Docker Fits into VoiceFixer's Architecture

Docker provides an alternative interface to the VoiceFixer system, alongside the CLI, Python API, and Streamlit web UI, allowing users to choose the method that best fits their environment and workflow.

```mermaid
graph TD
    User([User]) --> Interfaces
    
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        API["Python API"]
        WebUI["Streamlit Web UI"]
        Docker["Docker Container"]
    end
    
    subgraph "VoiceFixer Core"
        VF["VoiceFixer Class"]
        Vocoder["Vocoder Module"]
        FDomainHelper["Frequency Domain Helper"]
        MelScale["Mel Scale Processor"]
    end
    
    CLI --> VF
    API --> VF
    WebUI --> VF
    Docker --> CLI
    
    VF --> FDomainHelper
    VF --> MelScale
    VF --> Vocoder
    
    subgraph "Processing Flow"
        Input["Input Audio"]
        Processing["Audio Processing"]
        Output["Restored Audio"]
    end
    
    Docker --> Input
    Input --> Processing
    Processing --> Output
```

Sources: [README.md:192-227]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/test.py](test/test.py)

</details>



This page describes the testing framework and methodology used for verifying the VoiceFixer system functionality. It covers the test structure, sample data, validation approach, and instructions for running tests. For information about deploying VoiceFixer, see [Deployment](#5).

## Test Overview

The VoiceFixer testing framework validates two core components of the system:

1. The main `VoiceFixer` class with its restoration capabilities
2. The `Vocoder` module responsible for audio synthesis

Tests ensure that both CPU and GPU execution paths work correctly and produce consistent results across different operating modes.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        test["test/test.py"]
        check["check() validation function"]
        sampleData["Sample Audio Files"]
    end

    test --> |"invokes"| vfTest["VoiceFixer Tests"]
    test --> |"invokes"| vocTest["Vocoder Tests"]
    
    vfTest --> |"validates with"| check
    vocTest --> |"validates with"| check
    
    sampleData --> vfTest
    sampleData --> vocTest

    vfTest --> |"tests"| vfCPU["CPU Execution"]
    vfTest --> |"tests"| vfGPU["GPU Execution"]
    vocTest --> |"tests"| vocCPU["CPU Execution"]
    vocTest --> |"tests"| vocGPU["GPU Execution"]
    
    vfTest --> |"tests"| mode0["Mode 0: Original"]
    vfTest --> |"tests"| mode1["Mode 1: Preprocessing"]
    vfTest --> |"tests"| mode2["Mode 2: Train Mode"]
```

Sources: [test/test.py:38-75]()

## Test Environment Setup

The test script automatically sets up the required environment by:

1. Finding the Git repository root
2. Adding the repository to the Python path
3. Creating output directories if they don't exist
4. Importing the required VoiceFixer components

```mermaid
flowchart LR
    setup["Test Setup"] --> gitRoot["Find Git Root"]
    gitRoot --> addPath["Add to System Path"]
    addPath --> imports["Import VoiceFixer & Vocoder"]
    imports --> createDirs["Create Output Directories"]
```

Sources: [test/test.py:13-24]()

## Test Directory Structure

The test suite uses a structured directory layout for managing test files:

| Directory | Purpose |
|-----------|---------|
| test/utterance/original/ | Input audio files for testing |
| test/utterance/target/ | Expected output files for validation |
| test/utterance/output/ | Generated output files from tests |

The system compares files in the output directory against the target directory to validate results.

Sources: [test/test.py:24](), [test/test.py:31-32]()

## Testing VoiceFixer Class

The VoiceFixer tests validate the core restoration functionality across all supported modes:

```mermaid
flowchart TD
    input["Input: original.flac"] --> vf["VoiceFixer.restore()"]
    
    vf --> mode0["Mode 0: Original Model"]
    vf --> mode1["Mode 1: With Preprocessing"]
    vf --> mode2["Mode 2: Train Mode"]
    
    mode0 --> cpu0["CPU Execution"]
    mode0 --> gpu0["GPU Execution"]
    
    mode1 --> cpu1["CPU Execution"]
    mode1 --> gpu1["GPU Execution"]
    
    mode2 --> cpu2["CPU Execution"]
    mode2 --> gpu2["GPU Execution"]
    
    cpu0 --> validate["Validate Output"]
    gpu0 --> validate
    cpu1 --> validate
    gpu1 --> validate
    
    subgraph "Note: Mode 2 output not validated"
        cpu2
        gpu2
    end
```

The test process for the VoiceFixer class:

1. Initializes the VoiceFixer object
2. For each mode (0, 1, 2):
   - Tests restoration on CPU
   - Tests restoration on GPU (if available)
   - Validates output against target files (modes 0 and 1 only)

Note that mode 2 (train mode) outputs are not validated against reference files as they may vary.

Sources: [test/test.py:38-75]()

## Testing Vocoder Module

The Vocoder tests verify that the module correctly synthesizes audio from mel spectrograms:

```mermaid
flowchart LR
    input["Input Audio: p360_001_mic1.flac"] --> vocoder["Vocoder.oracle()"]
    vocoder --> cpuExec["CPU Execution"]
    vocoder --> gpuExec["GPU Execution"]
    cpuExec --> validate["Validate Against Target"]
    gpuExec --> validate
```

The test procedure:

1. Initializes the Vocoder with a 44.1kHz sample rate
2. Tests the oracle function on CPU (converting audio to mel spectrogram and back)
3. Tests the oracle function on GPU if available
4. Validates the output against the target file

Sources: [test/test.py:77-104]()

## Validation Methodology

The test suite uses a precise validation approach to ensure output quality:

```mermaid
flowchart TD
    outputFile["Output Audio File"] --> loadOutput["Load with librosa"]
    targetFile["Target Audio File"] --> loadTarget["Load with librosa"]
    
    loadOutput --> audioOutput["Output Audio Array"]
    loadTarget --> audioTarget["Target Audio Array"]
    
    audioOutput --> diff["Calculate Mean Absolute Difference"]
    audioTarget --> diff
    
    diff --> compare["Compare to Threshold"]
    compare --> |"< 0.01"| pass["Pass Test"]
    compare --> |"≥ 0.01"| fail["Test Failure"]
```

The validation process:

1. Loads both output and target audio files using librosa at 44.1kHz sample rate
2. Calculates the mean absolute difference between the audio arrays
3. Asserts that the difference is less than 0.01
4. Raises an exception if the difference exceeds the threshold

This ensures that the processed outputs remain consistent with expected results.

Sources: [test/test.py:27-35]()

## Running Tests

To run the test suite, execute the test script from the repository root:

```bash
python test/test.py
```

The test script will:

1. Test VoiceFixer in all three modes on CPU and GPU (if available)
2. Test the Vocoder on CPU and GPU (if available)
3. Print progress and "Pass" messages for successful tests
4. Raise exceptions for any failed validations

A successful test run will output "Pass" for each test component.

Sources: [test/test.py:38-104]()

## Sample Test Data

The repository includes sample audio files for testing:

| Filename | Purpose |
|----------|---------|
| original.flac | Input file for VoiceFixer tests |
| p360_001_mic1.flac | Input file for Vocoder tests |
| output_mode_0.flac | Target file for mode 0 output |
| output_mode_1.flac | Target file for mode 1 output |
| oracle.flac | Target file for Vocoder output |

These files provide consistent inputs for repeatable testing across different environments.

Sources: [test/test.py:49-51](), [test/test.py:86-87]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/voicefixer.cmd](bin/voicefixer.cmd)
- [test/test.py](test/test.py)
- [test/utterance/original/original.flac](test/utterance/original/original.flac)
- [test/utterance/original/original.wav](test/utterance/original/original.wav)
- [test/utterance/original/p360_001_mic1.flac](test/utterance/original/p360_001_mic1.flac)
- [test/utterance/output/oracle.flac](test/utterance/output/oracle.flac)
- [test/utterance/output/output_mode_0.flac](test/utterance/output/output_mode_0.flac)
- [test/utterance/output/output_mode_1.flac](test/utterance/output/output_mode_1.flac)
- [test/utterance/output/output_mode_2.flac](test/utterance/output/output_mode_2.flac)
- [test/utterance/target/oracle.flac](test/utterance/target/oracle.flac)
- [test/utterance/target/output_mode_0.flac](test/utterance/target/output_mode_0.flac)

</details>



This document describes the testing framework for VoiceFixer, which validates the core functionality of both the VoiceFixer restoration model and the Vocoder component. The test suite ensures that audio processing works correctly across different processing modes and hardware configurations.

## Overview

The test suite consists of a primary test script that methodically tests:
1. The VoiceFixer model across all three processing modes
2. The Vocoder's ability to synthesize audio from mel spectrograms
3. CPU and GPU (if available) compatibility for both components

All tests verify that outputs match expected reference files within a defined tolerance.

Sources: [test/test.py:1-105]()

## Test Script Architecture

### Test Script Components

The main test script organizes testing into logical sections:

```mermaid
flowchart TB
    subgraph "Test Initialization"
        FindRoot["Find Git Root Directory"]
        ImportModules["Import VoiceFixer and Vocoder"]
        SetupOutputDir["Create Output Directory"]
        DefineCheck["Define check() Function"]
    end
    
    subgraph "VoiceFixer Testing"
        InitVF["Initialize VoiceFixer"]
        TestModes["Test All 3 Modes"]
        subgraph "For Each Mode (0,1,2)"
            direction LR
            TestCPU["Test CPU Processing"]
            TestGPU["Test GPU Processing (if available)"]
            VerifyOutput["Verify Output (modes 0,1 only)"]
        end
    end
    
    subgraph "Vocoder Testing"
        InitVocoder["Initialize Vocoder (44.1kHz)"]
        TestOracle["Test Oracle Function"]
        VerifyVocoder["Verify Vocoder Output"]
    end
    
    FindRoot --> ImportModules --> SetupOutputDir --> DefineCheck
    DefineCheck --> InitVF --> TestModes
    TestModes --> InitVocoder --> TestOracle --> VerifyVocoder
    
    TestCPU --> TestGPU --> VerifyOutput
```

Sources: [test/test.py:13-25](), [test/test.py:27-36](), [test/test.py:39-75](), [test/test.py:78-104]()

### Output Verification

The `check()` function validates test outputs by comparing them to reference files:

```mermaid
flowchart LR
    subgraph "check() Function"
        LoadOutput["Load Output Audio (44.1kHz)"]
        LoadTarget["Load Target Audio (44.1kHz)"]
        ComputeDiff["Compute Mean Absolute Difference"]
        Verify["Assert Difference < 0.01"]
    end
    OutputFile[("Output File\n(44.1kHz FLAC)")] --> LoadOutput
    TargetFile[("Target File\n(44.1kHz FLAC)")] --> LoadTarget
    LoadOutput --> ComputeDiff
    LoadTarget --> ComputeDiff
    ComputeDiff --> Verify
```

Sources: [test/test.py:27-36]()

## Test Files Structure

The test suite is organized with a clear separation of input, target, and output files:

```mermaid
flowchart TD
    Test["test/"]
    TestPy["test.py (Main Test Script)"]
    Utterance["utterance/"]
    Original["original/ (Input Files)"]
    Target["target/ (Reference Files)"]
    Output["output/ (Test Results)"]
    
    Test --> TestPy
    Test --> Utterance
    Utterance --> Original
    Utterance --> Target
    Utterance --> Output
    
    Original --> OriginalFlac["original.flac (VoiceFixer Input)"]
    Original --> P360Flac["p360_001_mic1.flac (Vocoder Input)"]
    
    Target --> OracleTarget["oracle.flac (Vocoder Reference)"]
    Target --> Mode0Target["output_mode_0.flac (Reference for Mode 0)"]
    Target --> Mode1Target["output_mode_1.flac (Reference for Mode 1)"]
    
    Output --> Mode0Output["output_mode_0.flac"]
    Output --> Mode1Output["output_mode_1.flac"] 
    Output --> Mode2Output["output_mode_2.flac"]
    Output --> OracleOutput["oracle.flac"]
```

Sources: [test/test.py:24](), [test/test.py:31-32](), [test/test.py:49-53](), [test/test.py:85-89]()

### Test Files

| File Type | Path | Purpose |
|-----------|------|---------|
| Input | `test/utterance/original/original.flac` | Source file for VoiceFixer tests |
| Input | `test/utterance/original/p360_001_mic1.flac` | Source file for Vocoder tests |
| Target | `test/utterance/target/oracle.flac` | Reference for Vocoder output |
| Target | `test/utterance/target/output_mode_0.flac` | Reference for VoiceFixer mode 0 |
| Target | `test/utterance/target/output_mode_1.flac` | Reference for VoiceFixer mode 1 |
| Output | `test/utterance/output/output_mode_0.flac` | VoiceFixer mode 0 output |
| Output | `test/utterance/output/output_mode_1.flac` | VoiceFixer mode 1 output |
| Output | `test/utterance/output/output_mode_2.flac` | VoiceFixer mode 2 output (not verified) |
| Output | `test/utterance/output/oracle.flac` | Vocoder oracle output |

Sources: [test/test.py:31-32](), [test/test.py:49-53](), [test/test.py:66-68](), [test/test.py:85-89](), [test/test.py:97-98]()

## VoiceFixer Testing

The test script verifies VoiceFixer's core restoration functionality across all processing modes:

```mermaid
flowchart LR
    Input["original.flac"] --> VoiceFixer
    
    VoiceFixer --> Mode0["Mode 0: Original Model"]
    VoiceFixer --> Mode1["Mode 1: With Preprocessing"]
    VoiceFixer --> Mode2["Mode 2: Train Mode"]
    
    Mode0 --> Output0["output_mode_0.flac"] --> Check0["check()"]
    Mode1 --> Output1["output_mode_1.flac"] --> Check1["check()"]
    Mode2 --> Output2["output_mode_2.flac"] -.- NoCheck["(No verification)"]
    
    Check0 --> Pass0["Pass/Fail"]
    Check1 --> Pass1["Pass/Fail"]
```

The test loops through all three processing modes:
- **Mode 0**: Original model (default)
- **Mode 1**: With preprocessing to remove higher frequencies
- **Mode 2**: Train mode for severely degraded speech

For each mode, it tests with both CPU and GPU (if available), but only verifies modes 0 and 1 against reference files.

Sources: [test/test.py:39-75]()

## Vocoder Testing

The test script verifies the Vocoder's ability to synthesize audio from mel spectrograms:

```mermaid
flowchart LR
    Input["p360_001_mic1.flac"] --> Vocoder["Vocoder.oracle()"]
    Vocoder --> Output["oracle.flac"]
    Output --> Check["check()"]
    Check --> Pass["Pass/Fail"]
    
    subgraph "Vocoder.oracle() Process"
        direction TB
        LoadAudio["Load Audio"] --> ExtractMel["Extract Mel Spectrogram"]
        ExtractMel --> Synthesize["Synthesize Audio"]
        Synthesize --> SaveAudio["Save Audio"]
    end
```

The `oracle()` method:
1. Loads the input audio file
2. Extracts its mel spectrogram
3. Synthesizes new audio from the mel spectrogram
4. Saves the result to an output file
5. Verifies the output against a reference file

Sources: [test/test.py:78-104]()

## Running the Tests

To execute the test suite:

```bash
python test/test.py
```

The script automatically:
1. Determines the project root directory
2. Creates the output directory if necessary
3. Tests VoiceFixer in all three modes
4. Tests the Vocoder's oracle functionality
5. Verifies outputs against reference files

A successful test run will display "Pass" messages for each component tested.

Sources: [test/test.py:13-25](), [test/test.py:39-75](), [test/test.py:78-104]()

## What Gets Verified

The test suite confirms:

1. **Core Processing Accuracy**
   - VoiceFixer produces consistent outputs in modes 0 and 1
   - Vocoder accurately reconstructs audio from mel spectrograms

2. **GPU Compatibility**
   - Both components function with GPU acceleration when available

3. **Processing Mode Behavior**
   - All three VoiceFixer modes can process audio files
   - Output verification confirms expected behavior of modes 0 and 1

Note that VoiceFixer's mode 2 (train mode) is executed but not verified against a reference, as it's designed for experimental use with severely degraded speech.

Sources: [test/test.py:39-75](), [test/test.py:58-59](), [test/test.py:73-74]()

## Integration with CI/CD

The test suite can be integrated into continuous integration workflows by executing the test script and checking for successful completion. The script will raise an assertion error if any test fails, providing an automated way to verify that code changes don't break core functionality.

Sources: [test/test.py:35]()