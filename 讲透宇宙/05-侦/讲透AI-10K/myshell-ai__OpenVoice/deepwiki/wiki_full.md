# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/USAGE.md](docs/USAGE.md)

</details>



OpenVoice is a versatile instant voice cloning system that enables users to clone a reference voice and generate speech in multiple languages while maintaining precise control over voice styles. This document provides a high-level introduction to OpenVoice, its core capabilities, and its architecture. For more specific information about different versions, see [OpenVoice V1 vs V2](#1.1), and for detailed features, see [Core Features](#1.2).

## Introduction to OpenVoice

OpenVoice is designed to clone voice characteristics from a short reference audio sample and generate natural-sounding speech that matches those characteristics. It can operate across multiple languages regardless of the language in the reference audio, making it a powerful tool for cross-lingual voice applications.

The system has powered the instant voice cloning capability of [myshell.ai](https://app.myshell.ai/explore) since May 2023, processing tens of millions of voice cloning requests.

Sources: [README.md:10-40]()

## Key Capabilities

OpenVoice offers three primary capabilities:

1. **Accurate Tone Color Cloning** - Precisely captures and reproduces the unique vocal characteristics of a reference speaker
2. **Flexible Voice Style Control** - Enables granular control over voice styles including emotion, accent, rhythm, pauses, and intonation
3. **Zero-shot Cross-lingual Voice Cloning** - Generates speech in languages different from the reference audio sample without requiring training data in those languages

The system is available in two versions: V1 and V2, with V2 offering improved audio quality and native support for six languages.

Sources: [README.md:14-36]()

## System Architecture

OpenVoice employs a specialized architecture to achieve high-quality voice cloning. The following diagram illustrates the core components and their interactions:

```mermaid
graph TD
    subgraph "OpenVoice System"
        A["Input Text"] --> B["BaseSpeakerTTS"]
        B --> C["Base Speaker Audio"]
        D["Reference Voice Audio"] --> E["SE Extractor"]
        E --> F["Target Speaker Embedding"]
        G["Base Speaker Embedding"] --> H["ToneColorConverter"]
        C --> H
        F --> H
        H --> I["Final Voice-Cloned Audio"]
    end
```

Sources: [README.md:10-24](), [docs/USAGE.md:49-59]()

### Core Components

OpenVoice consists of three primary components:

1. **BaseSpeakerTTS**: Generates speech from input text using a base speaker's voice. This component handles text processing and initial speech synthesis.

2. **SE Extractor**: Extracts speaker embeddings (voice characteristics) from a reference audio sample. These embeddings capture the unique tone color of the target speaker.

3. **ToneColorConverter**: Transforms the base audio to match the reference speaker's voice characteristics, producing the final voice-cloned output.

These components work together to create a voice cloning pipeline that maintains both content accuracy and voice similarity.

Sources: [docs/USAGE.md:49-59]()

## Voice Cloning Workflow

The following sequence diagram illustrates the typical workflow when using OpenVoice:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "SE Extractor" as SE
    participant "BaseSpeakerTTS" as TTS
    participant "ToneColorConverter" as TC
    
    U->>SE: Provide reference voice audio
    SE->>SE: Extract speaker embeddings
    SE-->>U: Return target speaker embedding
    
    U->>TTS: Request speech synthesis with text
    Note over TTS: Select appropriate language model
    TTS-->>U: Return base speaker audio
    
    U->>TC: Convert tone color (base audio + target embedding)
    TC-->>U: Return converted audio with reference voice
```

This workflow enables users to:
1. Extract voice characteristics from a reference audio sample
2. Generate speech content from text using the base speaker model
3. Transform the base audio to match the reference voice while preserving the content

Sources: [docs/USAGE.md:49-72]()

## Language Support

OpenVoice V2 provides native support for six languages, enabling high-quality voice cloning across multiple languages. The system can use a reference voice in any language and generate speech in any of the supported languages.

```mermaid
graph TD
    subgraph "Input"
        A["Reference Voice<br/>Any Language"] --> B["Speaker Embedding"]
        C["Text Input"] --> D["Language Detection"]
    end
    
    subgraph "Language Models"
        D --> E["English Model"]
        D --> F["Spanish Model"]
        D --> G["French Model"]
        D --> H["Chinese Model"]
        D --> I["Japanese Model"]
        D --> J["Korean Model"]
    end
    
    subgraph "Output Generation"
        E --> K["Base Audio"]
        F --> K
        G --> K
        H --> K
        I --> K
        J --> K
        
        K --> L["ToneColorConverter"]
        B --> L
        
        L --> M["Voice-Cloned Output<br/>in Target Language"]
    end
```

A key feature of OpenVoice is its cross-lingual capability, allowing it to generate speech in a language different from the reference audio. The system selects the appropriate language model based on the input text and applies the reference voice characteristics to produce natural-sounding speech in the target language.

Sources: [README.md:25-36](), [docs/USAGE.md:11-24](), [docs/USAGE.md:65-71]()

## Usage Options

OpenVoice can be used through multiple interfaces:

1. **Pre-deployed services** - Use OpenVoice through already deployed services for various languages
2. **Minimal demo** - Try OpenVoice quickly through MyShell or Hugging Face Spaces
3. **Local installation** - Install OpenVoice locally for development and research
4. **Jupyter notebooks** - Follow example notebooks for different use cases:
   - `demo_part1.ipynb` - Flexible voice style control
   - `demo_part2.ipynb` - Cross-lingual voice cloning
   - `demo_part3.ipynb` - OpenVoice V2 with native multi-lingual support

OpenVoice is licensed under MIT License, allowing free commercial use for both V1 and V2 versions as of April 2024.

Sources: [README.md:35-36](), [docs/USAGE.md:4-72]()

## Summary

OpenVoice is a powerful voice cloning system that offers tone color cloning, voice style control, and cross-lingual capabilities. With two versions available (V1 and V2), it provides researchers and developers with flexible options for voice cloning applications. The system architecture enables high-quality speech synthesis that accurately captures reference voice characteristics while maintaining natural-sounding output across multiple languages.

For more detailed information on installation and setup, see [Installation and Setup](#2), and for a deeper understanding of the system architecture, see [System Architecture](#3).

Sources: [README.md:10-40](), [docs/USAGE.md:1-72]()

---

# Page: OpenVoice V1 vs V2

# OpenVoice V1 vs V2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo_part3.ipynb](demo_part3.ipynb)
- [docs/USAGE.md](docs/USAGE.md)

</details>



This page provides a comprehensive comparison between OpenVoice V1 and V2, highlighting key improvements, architectural differences, and expanded capabilities in the newer version. For detailed information about core features available in both versions, see [Core Features](#1.2).

## Overview

OpenVoice is a versatile instant voice cloning system that has evolved through two major versions. Both versions share fundamental capabilities but differ significantly in audio quality, language support, and integration options. This document examines these differences to help users understand which version might be most suitable for their needs.

```mermaid
graph TB
    subgraph "OpenVoice Evolution"
        OV["OpenVoice"]
        OV --> V1["OpenVoice V1"]
        OV --> V2["OpenVoice V2"]
    end

    subgraph "Shared Features"
        SF["Core Capabilities"]
        SF --> TCL["Tone Color Cloning"]
        SF --> VSC["Voice Style Control"]
        SF --> CL["Cross-lingual Voice Cloning"]
        
        V1 --- SF
        V2 --- SF
    end

    subgraph "V2 Enhancements"
        V2ENH["V2 Improvements"]
        V2ENH --> AQ["Better Audio Quality"]
        V2ENH --> ML["Native Multilingual Support"]
        V2ENH --> FC["Free Commercial Use"]
        
        V2 --- V2ENH
    end
```

Sources: [README.md:10-36]()

## Feature Comparison

The table below summarizes the key differences between OpenVoice V1 and V2:

| Feature | OpenVoice V1 | OpenVoice V2 |
|---------|-------------|-------------|
| **Tone Color Cloning** | ✓ | ✓ (Improved) |
| **Voice Style Control** | ✓ | ✓ |
| **Cross-lingual Voice Cloning** | ✓ | ✓ |
| **Audio Quality** | Standard | Enhanced through new training strategy |
| **Multilingual Support** | Limited native support | Native support for 6 languages |
| **License** | MIT (since April 2024) | MIT |
| **Base TTS Integration** | Various options | Optimized for MeloTTS |

Sources: [README.md:12-36](), [docs/USAGE.md:47-71]()

## Training and Model Differences

OpenVoice V2 employs a different training approach that yields improved audio quality and robustness in voice cloning.

```mermaid
graph LR
    subgraph "Training Strategy Differences"
        direction TB
        V1TR["V1 Training"]
        V2TR["V2 Training"]
        
        V2TR --> AUG["More aggressive augmentations"]
        V2TR --> ROB["Enhanced robustness"]
    end
    
    subgraph "Checkpoint Organization"
        direction TB
        V1CK["V1 Checkpoints"]
        V1CK --> V1P["checkpoints/"]
        
        V2CK["V2 Checkpoints"]
        V2CK --> V2P["checkpoints_v2/"]
        V2CK --> V2S["checkpoints_v2/base_speakers/ses/"]
    end
```

Sources: [demo_part3.ipynb:25-29](), [docs/USAGE.md:49-52](), [docs/USAGE.md:61-64]()

## Multilingual Support

One of the most significant improvements in V2 is native support for multiple languages, eliminating the need for workarounds when generating speech in different languages.

```mermaid
graph TB
    subgraph "V1 Language Support"
        V1L["OpenVoice V1"]
        V1L --> V1CL["Cross-lingual adaptation"]
    end
    
    subgraph "V2 Native Language Support"
        V2L["OpenVoice V2"]
        V2L --> EN["English"]
        V2L --> ES["Spanish"]
        V2L --> FR["French"]
        V2L --> ZH["Chinese"]
        V2L --> JP["Japanese"]
        V2L --> KR["Korean"]
        
        EN --> ENA["American"]
        EN --> ENB["British"]
        EN --> ENI["Indian"]
        EN --> ENAU["Australian"]
        EN --> END["Default"]
    end
```

Sources: [demo_part3.ipynb:70-73](), [README.md:32-33]()

## Integration with MeloTTS

OpenVoice V2 is designed to work seamlessly with MeloTTS, which provides high-quality base speaker models for multiple languages and accents.

```mermaid
sequenceDiagram
    participant Text as "Input Text"
    participant MeloTTS as "MeloTTS"
    participant BSE as "Base Speaker Embedding"
    participant TCC as "ToneColorConverter"
    participant RSE as "Reference Speaker Embedding"
    participant Output as "Voice-Cloned Output"
    
    Text->>MeloTTS: Pass text and language
    MeloTTS->>MeloTTS: Generate base audio
    MeloTTS-->>TCC: Base audio
    
    Note over BSE: From checkpoints_v2/base_speakers/ses/*.pth
    BSE->>TCC: Source speaker embedding
    
    Note over RSE: From reference audio
    RSE->>TCC: Target speaker embedding
    
    TCC->>TCC: Convert tone color
    TCC-->>Output: Final audio with reference voice
```

Sources: [demo_part3.ipynb:80-118]()

## Technical Implementation and Code Organization

The code organization differs between V1 and V2, with V2 having separate checkpoint directories and enhanced integration with MeloTTS.

```mermaid
graph TB
    subgraph "Code Structure Comparison"
        V1CODE["OpenVoice V1 Code Path"]
        V1CODE --> V1DEMO1["demo_part1.ipynb"]
        V1CODE --> V1DEMO2["demo_part2.ipynb"]
        
        V2CODE["OpenVoice V2 Code Path"]
        V2CODE --> V2DEMO["demo_part3.ipynb"]
    end
    
    subgraph "Checkpoint Organization"
        V1CK["V1 Checkpoints"]
        V1CK --> V1PATH["checkpoints/"]
        
        V2CK["V2 Checkpoints"]
        V2CK --> V2PATH["checkpoints_v2/"]
        V2CK --> V2CONV["checkpoints_v2/converter/"]
        V2CK --> V2BASE["checkpoints_v2/base_speakers/ses/"]
    end
    
    subgraph "API Components"
        API["OpenVoice API"]
        API --> TCConverter["ToneColorConverter"]
        API --> SEExtractor["SE Extractor"]
    end
```

Sources: [docs/USAGE.md:53-59](), [docs/USAGE.md:65-71](), [demo_part3.ipynb:15-19]()

## Usage Differences

Using OpenVoice V1 vs V2 involves different setup steps and workflow:

### V1 Workflow

1. Download V1 checkpoints to the `checkpoints` folder
2. Use `demo_part1.ipynb` for voice style control examples
3. Use `demo_part2.ipynb` for cross-lingual voice cloning examples
4. Optionally run a Gradio demo with `python -m openvoice_app --share`

### V2 Workflow

1. Download V2 checkpoints to the `checkpoints_v2` folder
2. Install MeloTTS and its dependencies
3. Use `demo_part3.ipynb` for multi-accent and multi-lingual voice cloning with MeloTTS integration
4. Take advantage of native support for 6 languages

Sources: [docs/USAGE.md:49-59](), [docs/USAGE.md:61-71]()

## Performance and Quality Improvements

OpenVoice V2 provides better audio quality through several technical improvements:

1. **More Aggressive Augmentations** - V2 was trained with more aggressive data augmentation techniques, resulting in more robust voice cloning
2. **Optimized Base Speaker Models** - Integration with MeloTTS provides higher quality base voices for conversion
3. **Enhanced ToneColorConverter** - The tone color conversion process has been refined for better preservation of the reference voice characteristics

Sources: [demo_part3.ipynb:25-29](), [README.md:29-30]()

## Conclusion

OpenVoice V2 represents a significant advancement over V1, particularly in multilingual support and audio quality. Both versions share the same fundamental capabilities but V2 is recommended for users requiring higher quality output, especially for non-English languages. As of April 2024, both versions have been released under MIT License, making them free for commercial use.

Sources: [README.md:35-36](), [README.md:67]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/QA.md](docs/QA.md)
- [resources/tts-guide.png](resources/tts-guide.png)
- [resources/voice-clone-guide.png](resources/voice-clone-guide.png)

</details>



This page details the three primary capabilities that form the foundation of OpenVoice's voice cloning technology. For information about differences between versions, see [OpenVoice V1 vs V2](#1.1).

## Overview of Core Capabilities

OpenVoice is built around three fundamental capabilities that work together to provide high-quality voice cloning:

```mermaid
graph TD
    A["OpenVoice Core Features"] --> B["Tone Color Cloning"]
    A --> C["Voice Style Control"]
    A --> D["Zero-shot Cross-lingual Voice Cloning"]
    
    B --> B1["Speaker Identity Preservation"]
    B --> B2["Speaker Embedding Extraction"]
    
    C --> C1["Emotion Control"]
    C --> C2["Rhythm Control"]
    C --> C3["Intonation Control"]
    
    D --> D1["Language-Independent Voice Cloning"]
    D --> D2["Multi-lingual Speech Generation"]
```

Sources: [README.md:14-23]()

## 1. Accurate Tone Color Cloning

Tone color cloning is the technology that enables OpenVoice to accurately capture and reproduce a speaker's unique vocal characteristics (timbre) from a short reference audio sample. This is the fundamental feature that makes personalized voice cloning possible.

### Technical Implementation

```mermaid
graph LR
    A["Reference Audio"] --> B["SE_Extractor"]
    B --> C["Speaker Embedding (SE)"]
    C --> D["ToneColorConverter"]
    E["Base Speaker Audio"] --> D
    D --> F["Voice-Cloned Output"]
    
    subgraph "Speaker Identity Preservation"
        B
        C
        D
    end
```

The tone color cloning process involves:

1. **Speaker Embedding Extraction**: The `SE_Extractor` processes reference audio to capture the unique voice characteristics
2. **Tone Color Conversion**: The `ToneColorConverter` applies these characteristics to speech generated by the base speaker

Important distinction: OpenVoice clones only the tone color (timbre) of the reference speaker, not their accent or emotion.

Sources: [README.md:16-17](), [docs/QA.md:13-15]()

## 2. Flexible Voice Style Control

Voice style control allows users to modify various aspects of speech delivery while maintaining the cloned voice's identity. This provides fine-grained control over how the synthesized speech sounds.

### Style Control Parameters

| Style Parameter | Description | Control Method |
|-----------------|-------------|---------------|
| Emotion | Emotional tone (happy, sad, etc.) | Controlled by base speaker |
| Accent | Speech accent patterns | Controlled by base speaker |
| Rhythm | Speech timing and flow | Controlled by base speaker |
| Pauses | Strategic breaks in speech | Controlled by base speaker |
| Intonation | Pitch variation patterns | Controlled by base speaker |

### Implementation Architecture

```mermaid
graph TD
    A["Text Input"] --> B["BaseSpeakerTTS"]
    B --> C["Base Speech with Style"]
    D["Reference Audio"] --> E["SE_Extractor"]
    E --> F["Speaker Embedding"]
    C --> G["ToneColorConverter"]
    F --> G
    G --> H["Styled Voice-Cloned Output"]
    
    subgraph "Voice Style Components"
        I["TextEncoder"] --> B
        J["PosteriorEncoder"] --> B
        K["DurationPredictor"] --> B
        L["Generator"] --> B
    end
```

The style parameters are controlled by the base speaker model's components, while the speaker's tone color is preserved through the conversion process.

Sources: [README.md:19-20](), [docs/QA.md:13-15]()

## 3. Zero-shot Cross-lingual Voice Cloning

This feature allows OpenVoice to generate speech in a language different from the reference audio, without requiring training data in that specific language.

### How Cross-lingual Cloning Works

```mermaid
graph TD
    A["Reference Audio<br>(Any Language)"] --> B["SE_Extractor"]
    B --> C["Speaker Embedding"]
    
    D["Text in Target Language"] --> E["Language Detection"]
    E --> F["Language-Specific BaseSpeakerTTS"]
    F --> G["Base Speech in Target Language"]
    
    G --> H["ToneColorConverter"]
    C --> H
    H --> I["Speech in Target Language<br>with Reference Voice"]
    
    subgraph "Language Support Flow"
        E --> J["EN_BaseSpeakerTTS"]
        E --> K["ES_BaseSpeakerTTS"]
        E --> L["FR_BaseSpeakerTTS"]
        E --> M["ZH_BaseSpeakerTTS"]
        E --> N["JP_BaseSpeakerTTS"]
        E --> O["KR_BaseSpeakerTTS"]
    end
```

Key characteristics of this feature:

1. **Language Independence**: The reference speaker's vocal characteristics can be extracted regardless of language
2. **Flexible Output Language**: Speech can be generated in any language with an available base speaker
3. **No Training Requirements**: No need for the target or source language to be present in the original training dataset

With OpenVoice V2, native support is provided for six languages: English, Spanish, French, Chinese, Japanese, and Korean.

Sources: [README.md:22-23](), [README.md:32-33](), [docs/QA.md:27-30]()

## Feature Interaction and Integration

The three core features work together to create a comprehensive voice cloning system:

```mermaid
sequenceDiagram
    participant User
    participant SEExtractor as "SE_Extractor"
    participant BaseTTS as "BaseSpeakerTTS"
    participant TCC as "ToneColorConverter"
    
    User->>SEExtractor: Provide reference audio
    SEExtractor->>User: Return speaker embedding
    
    User->>BaseTTS: Request speech synthesis with style parameters
    Note over BaseTTS: Controls style, accent, emotion
    BaseTTS->>User: Return styled base speech
    
    User->>TCC: Apply reference tone color to base speech
    Note over TCC: Preserves speaker identity
    TCC->>User: Return final voice-cloned output
    
    Note over User,TCC: Cross-lingual capability preserved throughout process
```

### Implementation Considerations

When using these features effectively:

1. **Tone Color Cloning**:
   - Requires clean reference audio without background noise
   - Longer reference samples (5-10 seconds) produce better results
   - Single-speaker audio works best

2. **Voice Style Control**:
   - Style parameters are determined by the base speaker model
   - Custom base speaker models can be integrated for different styles

3. **Cross-lingual Voice Cloning**:
   - Relies on having base speakers for target languages
   - Can be extended by integrating third-party TTS systems like OpenAI TTS

Sources: [docs/QA.md:19-24](), [docs/QA.md:27-30]()

## Practical Applications

The combination of these three core features enables a wide range of practical applications:

1. **Content Creation**: Creating narration in multiple languages with the same voice
2. **Accessibility**: Providing personalized voice options for text-to-speech systems
3. **Entertainment**: Creating character voices that can speak different languages
4. **Translation**: Maintaining speaker identity across translated content

For specific implementation guidance on these features, see [Usage Guide](#4) and the language-specific sections.

Sources: [README.md:14-23]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/USAGE.md](docs/USAGE.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up OpenVoice, a versatile instant voice cloning system. It covers different installation methods, required dependencies, and version-specific setup procedures. For information about how to use OpenVoice after installation, refer to the [Usage Guide](#4).

## System Requirements

Before installing OpenVoice, ensure your system meets these requirements:

- Python 3.9 or higher
- Git for repository access
- Conda (recommended for environment management)
- Storage space for models (approximately 1-2GB)
- Internet connection for downloading dependencies and model checkpoints

Sources: [setup.py:27-27]()

## Installation Options

OpenVoice can be set up through multiple methods depending on your needs and technical environment:

```mermaid
flowchart TD
    A["OpenVoice Installation Options"] --> B["Direct Use"]
    A --> C["Linux Installation"]
    A --> D["Windows Installation"]
    A --> E["Docker Installation"]
    
    B --> B1["Pre-deployed Services"]
    B --> B2["Minimal Demos"]
    
    C --> C1["OpenVoice V1"]
    C --> C2["OpenVoice V2"]
    
    C1 --> F["Base Installation + V1 Checkpoints"]
    C2 --> G["Base Installation + V2 Checkpoints + MeloTTS"]
    
    D --> H["Community Guide by @Alienpups"]
    E --> I["Community Guide by @StevenJSCF"]
```

Sources: [docs/USAGE.md:5-9]()

### Direct Use (No Installation)

For quick testing without installation, OpenVoice offers pre-deployed services for various languages:

| Language | Pre-deployed Service |
|----------|----------------------|
| British English | [Link](https://app.myshell.ai/widget/vYjqae) |
| American English | [Link](https://app.myshell.ai/widget/nEFFJf) |
| Indian English | [Link](https://app.myshell.ai/widget/V3iYze) |
| Australian English | [Link](https://app.myshell.ai/widget/fM7JVf) |
| Spanish | [Link](https://app.myshell.ai/widget/NNFFVz) |
| French | [Link](https://app.myshell.ai/widget/z2uyUz) |
| Chinese | [Link](https://app.myshell.ai/widget/fU7nUz) |
| Japanese | [Link](https://app.myshell.ai/widget/IfIB3u) |
| Korean | [Link](https://app.myshell.ai/widget/q6ZjIn) |

Additionally, minimal demos are available on MyShell AI and Hugging Face for users who want to try OpenVoice without installation.

Sources: [docs/USAGE.md:11-33]()

## Linux Installation

The Linux installation is the official method recommended for developers and researchers who are familiar with Linux, Python, and PyTorch.

### Installation Process Overview

```mermaid
sequenceDiagram
    participant User
    participant Git as "Git Repository"
    participant Conda as "Conda Environment"
    participant Pip as "Pip Package Manager"
    participant Models as "Model Checkpoints"
    
    User->>Git: Clone OpenVoice repository
    User->>Conda: Create Python 3.9 environment
    User->>Conda: Activate environment
    User->>Pip: Install package with "pip install -e ."
    User->>Models: Download checkpoints (V1 or V2)
    User->>User: Extract checkpoints to appropriate folder
    opt For OpenVoice V2
        User->>Pip: Install MeloTTS
        User->>Pip: Download unidic dictionary
    end
    User->>User: Run demo notebooks
```

Sources: [docs/USAGE.md:35-47]()

### Step-by-Step Instructions

1. **Base Installation (Common to V1 and V2)**:
   ```bash
   conda create -n openvoice python=3.9
   conda activate openvoice
   git clone git@github.com:myshell-ai/OpenVoice.git
   cd OpenVoice
   pip install -e .
   ```

2. **OpenVoice V1 Setup**:
   - Download checkpoints from the [V1 checkpoint link](https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_1226.zip)
   - Extract to the `checkpoints` folder in the repository
   - Explore provided notebooks:
     - `demo_part1.ipynb` for flexible style control
     - `demo_part2.ipynb` for cross-lingual voice cloning
   - Optional: Launch gradio demo with `python -m openvoice_app --share`

3. **OpenVoice V2 Setup**:
   - Download checkpoints from the [V2 checkpoint link](https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_v2_0417.zip)
   - Extract to the `checkpoints_v2` folder in the repository
   - Install MeloTTS:
     ```bash
     pip install git+https://github.com/myshell-ai/MeloTTS.git
     python -m unidic download
     ```
   - Explore `demo_part3.ipynb` for examples of using OpenVoice V2 with its enhanced multilingual capabilities

Sources: [docs/USAGE.md:49-71]()

## Alternative Installation Methods

### Windows Installation

Windows installation is supported through a community-contributed guide by [@Alienpups](https://github.com/Alienpups). The installation process follows similar steps as the Linux installation but includes Windows-specific adjustments and troubleshooting.

Refer to the detailed instructions at: [Windows Installation Guide](https://github.com/Alienpups/OpenVoice/blob/main/docs/USAGE_WINDOWS.md)

### Docker Installation

Docker installation provides a containerized setup option through a community-contributed guide by [@StevenJSCF](https://github.com/StevenJSCF). This method is useful for ensuring consistent environment across different systems.

Refer to the detailed instructions at: [Docker Installation Guide](https://github.com/StevenJSCF/OpenVoice/blob/update-docs/docs/DF_USAGE.md)

Sources: [docs/USAGE.md:74-83]()

## Dependencies

OpenVoice depends on several external libraries for audio processing, text processing, and speech recognition. These dependencies are automatically installed when using the setup method described above.

### Dependency Architecture

```mermaid
graph TD
    A["OpenVoice"] --> B["BaseSpeakerTTS"]
    A --> C["ToneColorConverter"]
    A --> D["SE_Extractor"]
    
    B --> E["Text Processing"]
    B --> F["Audio Generation"]
    C --> G["Audio Processing"]
    D --> H["Voice Feature Extraction"]
    
    E --> E1["eng_to_ipa"]
    E --> E2["inflect"]
    E --> E3["unidecode"]
    E --> E4["pypinyin"]
    E --> E5["jieba"]
    E --> E6["cn2an"]
    E --> E7["langid"]
    
    G --> G1["librosa"]
    G --> G2["pydub"]
    G --> G3["wavmark"]
    
    H --> H1["faster-whisper"]
    H --> H2["whisper-timestamped"]
    
    A --> I["gradio Interface"]
```

### Key Dependencies Table

| Dependency | Version | Purpose |
|------------|---------|---------|
| librosa | 0.9.1 | Audio signal processing and feature extraction |
| faster-whisper | 0.9.0 | Efficient speech recognition |
| pydub | 0.25.1 | Audio file manipulation |
| wavmark | 0.0.3 | Audio watermarking |
| numpy | 1.22.0 | Numerical operations |
| eng_to_ipa | 0.0.2 | English text to phonetic conversion |
| inflect | 7.0.0 | Word inflection handling |
| unidecode | 1.3.7 | Unicode to ASCII conversion |
| whisper-timestamped | 1.14.2 | Timestamped speech recognition |
| pypinyin | 0.50.0 | Chinese pinyin conversion |
| cn2an | 0.5.22 | Chinese number conversion |
| jieba | 0.42.1 | Chinese text segmentation |
| gradio | 3.48.0 | Web interface creation |
| langid | 1.1.6 | Language identification |

Sources: [setup.py:28-42](), [requirements.txt:1-16]()

## Installation Verification

After installation, verify that OpenVoice is working correctly by following these steps:

```mermaid
flowchart TD
    A["Installation Verification"] --> B["Activate Environment"]
    B --> C["Run Demo Notebook"]
    C --> D{"Check for Errors"}
    D -->|"No Errors"| E["Generate Test Audio"]
    D -->|"Errors"| F["Troubleshooting"]
    E --> G["Verify Audio Quality"]
    F --> H["Check Dependencies"]
    F --> I["Verify Checkpoints"]
    H --> C
    I --> C
    G -->|"Good Quality"| J["Installation Successful"]
    G -->|"Poor Quality"| F
```

1. **Activate your environment**: `conda activate openvoice`
2. **Navigate to the OpenVoice directory**
3. **Run one of the demo notebooks**:
   - For V1: `jupyter notebook demo_part1.ipynb`
   - For V2: `jupyter notebook demo_part3.ipynb`
4. **Generate test audio** using the provided examples
5. **Verify that audio is generated** properly with the expected voice characteristics

## Troubleshooting

Here are solutions to common installation issues:

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run `pip install -r requirements.txt` to ensure all dependencies are installed |
| Checkpoint loading errors | Verify that checkpoint files are extracted to the correct folders (`checkpoints` for V1 or `checkpoints_v2` for V2) |
| CUDA errors | Ensure you have a compatible PyTorch version installed for your CUDA version |
| MeloTTS installation issues | Verify MeloTTS installation with `pip list \| grep MeloTTS` |
| Audio playback issues in notebooks | Install additional system audio libraries as needed for your platform |
| Import errors | Ensure you're in the correct conda environment with `conda activate openvoice` |

For persistent issues, check the GitHub repository's issues section or consider opening a new issue with detailed information about your environment and the specific error messages you're encountering.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document details the external libraries and dependencies required by OpenVoice. It covers the core packages needed for installation and the role each dependency plays in the voice cloning system. For platform-specific installation instructions, see [Platform-Specific Installation](#2.2).

## System Requirements

OpenVoice requires Python 3.9 or newer to function properly. The system has been tested with the specific dependency versions listed below, and using these exact versions is recommended for optimal compatibility.

```mermaid
graph TD
    A["OpenVoice"] --> B["Python ≥ 3.9"]
    B --> C["Required Dependencies"]
```

Sources: [setup.py:27]()

## Core Dependencies

OpenVoice relies on several external libraries to provide its voice cloning capabilities. These dependencies are organized by their primary function in the system:

### Installation Methods

Dependencies can be installed either through the `requirements.txt` file or via the Python package setup:

```bash
# Using requirements.txt
pip install -r requirements.txt

# Using setup.py
pip install -e .
```

Sources: [setup.py:28-43](), [requirements.txt:1-16]()

### Dependency Categories

The following diagram shows how different dependencies fit into the OpenVoice system architecture:

```mermaid
graph TD
    Root["OpenVoice"] --> A["Audio Processing"]
    Root --> B["Speech Recognition"]
    Root --> C["Text Processing"]
    Root --> D["Language-Specific"]
    Root --> E["Neural Network & Data"]
    Root --> F["User Interface & Integration"]
    
    A --> A1["librosa (0.9.1)"]
    A --> A2["pydub (0.25.1)"]
    A --> A3["wavmark (0.0.3)"]
    
    B --> B1["faster-whisper (0.9.0)"]
    B --> B2["whisper-timestamped (1.14.2)"]
    
    C --> C1["eng_to_ipa (0.0.2)"]
    C --> C2["inflect (7.0.0)"]
    C --> C3["unidecode (1.3.7)"]
    C --> C4["langid (1.1.6)"]
    
    D --> D1["pypinyin (0.50.0)"]
    D --> D2["cn2an (0.5.22)"]
    D --> D3["jieba (0.42.1)"]
    
    E --> E1["numpy (1.22.0)"]
    
    F --> F1["gradio (3.48.0)"]
    F --> F2["openai"]
    F --> F3["python-dotenv"]
```

Sources: [setup.py:28-43](), [requirements.txt:1-16]()

## Detailed Dependency Descriptions

### Audio Processing Libraries

These libraries handle the core audio manipulation tasks within OpenVoice:

| Library | Version | Purpose |
|---------|---------|---------|
| librosa | 0.9.1 | Audio analysis, feature extraction, and processing |
| pydub | 0.25.1 | Audio file manipulation and format conversion |
| wavmark | 0.0.3 | Audio watermarking for output attribution |

Sources: [setup.py:29-31](), [requirements.txt:1-4]()

### Speech Recognition

These libraries enable speech recognition capabilities:

| Library | Version | Purpose |
|---------|---------|---------|
| faster-whisper | 0.9.0 | Optimized implementation of Whisper speech recognition |
| whisper-timestamped | 1.14.2 | Speech recognition with timing information |

Sources: [setup.py:30-38](), [requirements.txt:2-9]() 

### Text Processing

These libraries handle various text processing and normalization tasks:

| Library | Version | Purpose |
|---------|---------|---------|
| eng_to_ipa | 0.0.2 | Converts English text to International Phonetic Alphabet notation |
| inflect | 7.0.0 | Handles word inflections, plurals, and ordinals |
| unidecode | 1.3.7 | Provides ASCII transliterations of Unicode text |
| langid | 1.1.6 | Language identification for multilingual support |

Sources: [setup.py:34-36](), [requirements.txt:6-8]()

### Language-Specific Processing

These libraries provide support for specific languages, particularly Chinese:

| Library | Version | Purpose |
|---------|---------|---------|
| pypinyin | 0.50.0 | Converts Chinese characters to pinyin (phonetic notation) |
| cn2an | 0.5.22 | Converts between Chinese and Arabic numerals |
| jieba | 0.42.1 | Chinese text segmentation |

Sources: [setup.py:38-40](), [requirements.txt:12-14]()

### Neural Network & Data Processing

Fundamental library for numerical operations:

| Library | Version | Purpose |
|---------|---------|---------|
| numpy | 1.22.0 | Scientific computing and array operations |

Sources: [setup.py:33](), [requirements.txt:5]()

### User Interface & Integration

Libraries for creating interfaces and integrating with external services:

| Library | Version | Purpose |
|---------|---------|---------|
| gradio | 3.48.0 | Web-based demo interface creation |
| openai | (latest) | Integration with OpenAI services |
| python-dotenv | (latest) | Environment variable management |

Sources: [setup.py:41-42](), [requirements.txt:10-11, 15]()

## Dependency Flow in OpenVoice Architecture

The following diagram illustrates how dependencies are utilized in the OpenVoice processing pipeline:

```mermaid
flowchart TB
    subgraph "Input Processing"
        A["Text Input"] --> LP["langid - Language Detection"]
        RA["Reference Audio"] --> AP1["librosa/pydub - Audio Processing"]
        LP --> TP["Text Processing"]
    end
    
    subgraph "Text Processing"
        TP --> |"English"| E["eng_to_ipa/inflect/unidecode"]
        TP --> |"Chinese"| C["pypinyin/cn2an/jieba"]
        TP --> |"Other Languages"| O["unidecode"]
    end
    
    subgraph "Voice Synthesis"
        E --> BS["BaseSpeakerTTS"]
        C --> BS
        O --> BS
        BS --> BA["Base Audio"]
    end
    
    subgraph "Voice Conversion"
        AP1 --> SR["faster-whisper/whisper-timestamped"]
        SR --> SE["Speaker Embedding"]
        BA --> TC["ToneColorConverter"]
        SE --> TC
        TC --> OA["Output Audio"]
        OA --> WM["wavmark - Watermarking"]
    end
    
    subgraph "User Interface"
        WM --> UI["gradio - Web Interface"]
        OAI["openai - OpenAI Integration"] --> BS
    end
    
    NP["numpy"] --> BS
    NP --> TC
    NP --> SE
```

Sources: [setup.py:28-43](), [requirements.txt:1-16]()

## Optional Dependencies

While not listed in the core requirements, the following packages may enhance functionality in specific scenarios:

- **torch/torchaudio**: For GPU acceleration
- **ffmpeg**: For advanced audio processing
- **soundfile**: Alternative audio file handling

These dependencies are not installed automatically but may be recommended for certain use cases.

## Version Compatibility

OpenVoice has been tested and confirmed to work with the specific versions listed in this document. Using different versions may result in unexpected behavior or errors. If you encounter issues, ensure you're using the exact versions specified.

Sources: [setup.py:28-43](), [requirements.txt:1-16]()

---

# Page: Platform-Specific Installation

# Platform-Specific Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/USAGE.md](docs/USAGE.md)

</details>



This page provides comprehensive instructions for installing OpenVoice on different operating systems and environments. It covers official installation methods for Linux and community-contributed guides for Windows and Docker deployments. For information about required dependencies before installation, see [Dependencies](#2.1).

## Installation Overview

OpenVoice can be installed in several environments with slightly different procedures. Both versions (V1 and V2) have the same basic installation process, but require different checkpoints and additional components.

```mermaid
graph TD
    A["OpenVoice Installation Options"] --> B["Linux Installation<br>(Official)"]
    A --> C["Windows Installation<br>(Community Guide)"]
    A --> D["Docker Installation<br>(Community Guide)"]
    
    B --> E["Install Base<br>Requirements"]
    E --> F["Download V1<br>Checkpoints"]
    E --> G["Download V2<br>Checkpoints"]
    G --> H["Install MeloTTS<br>(for V2 only)"]
    
    C --> I["Windows-specific<br>Installation Steps"]
    
    D --> J["Docker Container<br>Setup"]
```

Sources: [docs/USAGE.md:35-73]()

## Linux Installation (Official)

The Linux installation is the officially supported method and recommended for developers and researchers who are familiar with Linux, Python, and PyTorch.

### Base Installation Process

The basic installation process is the same for both OpenVoice V1 and V2:

1. Create and activate a Conda environment
2. Clone the GitHub repository
3. Install the package in development mode

```bash
conda create -n openvoice python=3.9
conda activate openvoice
git clone git@github.com:myshell-ai/OpenVoice.git
cd OpenVoice
pip install -e .
```

Sources: [docs/USAGE.md:39-45]()

### OpenVoice V1 Setup

After the base installation, for OpenVoice V1:

1. Download the V1 checkpoints from the official link
2. Extract them to the `checkpoints` folder in the repository root

```mermaid
graph LR
    A["Download V1<br>Checkpoints"] --> B["Extract to<br>'checkpoints' folder"]
    B --> C["Ready to use<br>OpenVoice V1"]
    C --> D["demo_part1.ipynb<br>(Style Control)"]
    C --> E["demo_part2.ipynb<br>(Cross-Lingual Cloning)"]
    C --> F["Gradio Demo<br>(openvoice_app)"]
```

Sources: [docs/USAGE.md:49-59]()

### OpenVoice V2 Setup

For OpenVoice V2, additional steps are required:

1. Download the V2 checkpoints
2. Extract them to the `checkpoints_v2` folder
3. Install MeloTTS for enhanced multilingual support

```bash
# After base installation:
pip install git+https://github.com/myshell-ai/MeloTTS.git
python -m unidic download
```

Once installed, you can use OpenVoice V2 through the `demo_part3.ipynb` notebook that demonstrates its native support for multiple languages.

Sources: [docs/USAGE.md:61-71]()

## Windows Installation (Community Guide)

Windows installation is supported through community-contributed guides. The process has some platform-specific differences from the Linux installation.

```mermaid
graph TD
    A["Windows<br>Installation"] --> B["Follow Community Guide<br>by @Alienpups"]
    B --> C["Windows-specific<br>Environment Setup"]
    C --> D["Git Configuration<br>for Windows"]
    C --> E["Path Configuration<br>for Windows"]
    D --> F["Install OpenVoice<br>Dependencies"]
    E --> F
    F --> G["Download<br>Checkpoints"]
    G --> H["Ready to use<br>OpenVoice on Windows"]
```

The Windows installation guide by [@Alienpups](https://github.com/Alienpups) provides detailed steps for setting up OpenVoice in a Windows environment. This includes handling Windows-specific path issues and environment configurations that differ from the Linux setup.

For the most up-to-date Windows installation instructions, refer to the community guide linked in the OpenVoice documentation.

Sources: [docs/USAGE.md:78-80]()

## Docker Installation (Community Guide)

For users who prefer containerized deployments, a Docker installation guide is available from the community.

```mermaid
graph TD
    A["Docker<br>Installation"] --> B["Follow Community Guide<br>by @StevenJSCF"]
    B --> C["Dockerfile<br>Setup"]
    C --> D["Build Docker<br>Image"]
    D --> E["Run Container<br>with OpenVoice"]
    E --> F["Mount Volumes<br>for Data Persistence"]
    E --> G["Configure Network<br>for Web Interface"]
```

Using Docker provides several advantages:
- Consistent environment across different host systems
- Isolated dependencies that won't conflict with other applications
- Easier deployment and reproducibility

The Docker setup guide by [@StevenJSCF](https://github.com/StevenJSCF) walks through creating and running a Docker container with OpenVoice properly configured.

Sources: [docs/USAGE.md:81-83]()

## Installation Components and Relationships

This diagram shows the key components installed in a complete OpenVoice setup and how they relate to each other:

```mermaid
graph TD
    A["OpenVoice Repository"] --> B["Core Library<br>(pip install -e .)"]
    A --> C["Checkpoints"]
    
    C --> D["V1 Checkpoints<br>(checkpoints folder)"]
    C --> E["V2 Checkpoints<br>(checkpoints_v2 folder)"]
    
    B --> F["BaseSpeakerTTS<br>Component"]
    B --> G["ToneColorConverter<br>Component"]
    B --> H["Speaker Embedding<br>Extractor"]
    
    I["MeloTTS<br>(V2 only)"] --> J["Multilingual TTS<br>Support"]
    J --> K["English"]
    J --> L["Spanish"]
    J --> M["French"]
    J --> N["Chinese"]
    J --> O["Japanese"]
    J --> P["Korean"]
    
    B --> Q["Demo Notebooks"]
    Q --> R["demo_part1.ipynb"]
    Q --> S["demo_part2.ipynb"]
    Q --> T["demo_part3.ipynb<br>(V2 only)"]
    
    B --> U["Gradio Web<br>Interface"]
```

Sources: [docs/USAGE.md:49-73]()

## Verification of Installation

After completing the installation, you can verify it works properly by running one of the provided demo notebooks or the Gradio web interface:

- For V1: 
  - `demo_part1.ipynb` for flexible voice style control
  - `demo_part2.ipynb` for cross-lingual voice cloning
  - Gradio interface: `python -m openvoice_app --share`

- For V2:
  - `demo_part3.ipynb` for native multilingual support

These demo files provide the most straightforward way to confirm your installation is working as expected.

Sources: [docs/USAGE.md:53-59](), [docs/USAGE.md:71]()

## Common Installation Issues

| Issue | Platform | Solution |
|-------|----------|----------|
| Git SSH authentication | Linux, Windows | Use HTTPS clone URL instead: `https://github.com/myshell-ai/OpenVoice.git` |
| Missing checkpoints | All | Ensure checksums match downloaded files and extract to correct folders |
| Conda environment conflicts | All | Create a fresh environment specifically for OpenVoice |
| MeloTTS installation errors | Linux, Windows | Install specific dependencies required by MeloTTS |
| Unidic download failures | All | Run `python -m unidic download` separately with appropriate permissions |

For more detailed troubleshooting and FAQs, see [Troubleshooting and FAQ](#6).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo_part1.ipynb](demo_part1.ipynb)
- [demo_part2.ipynb](demo_part2.ipynb)
- [openvoice/api.py](openvoice/api.py)

</details>



This page describes the overall architecture of OpenVoice, explaining how its components interact to enable voice cloning capabilities. For details about installation and dependencies, see [Installation and Setup](#2), or for usage examples, see [Usage Guide](#4).

## High-Level Architecture Overview

OpenVoice employs a three-stage architecture to transform text into speech that mimics a reference voice. This modular design allows for flexibility in voice style control and cross-lingual voice cloning.

```mermaid
graph TD
    subgraph "System Overview"
        A["Input Text"] --> B["BaseSpeakerTTS"]
        B --> C["Base Speaker Audio"]
        D["Reference Voice Audio"] --> E["SE_Extractor"]
        E --> F["Target Speaker Embedding"]
        G["Base Speaker Embedding"] --> H["ToneColorConverter"]
        C --> H
        F --> H
        H --> I["Final Voice-Cloned Audio"]
    end
```

Sources: [openvoice/api.py:42-99](), [openvoice/api.py:101-202](), [demo_part1.ipynb:39-51]()

The architecture consists of three main components:
1. **BaseSpeakerTTS**: Converts text to speech using a base speaker's voice
2. **SE Extractor**: Extracts speaker embeddings from reference audio
3. **ToneColorConverter**: Transforms the base audio to match the reference speaker's voice characteristics

## Key Components

### BaseSpeakerTTS

The `BaseSpeakerTTS` class is responsible for converting text into speech using a pre-trained base speaker model.

```mermaid
classDiagram
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
    }
    
    class BaseSpeakerTTS {
        +language_marks: dict
        +tts(text, output_path, speaker, language, speed)
        +get_text(text, hps, is_symbol)
        +audio_numpy_concat(segment_data_list, sr, speed)
        +split_sentences_into_pieces(text, language_str)
    }
    
    OpenVoiceBaseClass <|-- BaseSpeakerTTS
```

Sources: [openvoice/api.py:14-40](), [openvoice/api.py:42-99]()

Key methods:
- `tts()`: Main method that converts text to speech
- `split_sentences_into_pieces()`: Splits text into manageable chunks
- `get_text()`: Prepares text for the neural model

### ToneColorConverter

The `ToneColorConverter` class handles the voice conversion process by transferring the voice characteristics from a reference speaker to the base audio.

```mermaid
classDiagram
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
    }
    
    class ToneColorConverter {
        +extract_se(ref_wav_list, se_save_path)
        +convert(audio_src_path, src_se, tgt_se, output_path, tau, message)
        +add_watermark(audio, message)
        +detect_watermark(audio, n_repeat)
    }
    
    OpenVoiceBaseClass <|-- ToneColorConverter
```

Sources: [openvoice/api.py:14-40](), [openvoice/api.py:101-202]()

Key methods:
- `extract_se()`: Extracts speaker embedding from reference audio
- `convert()`: Transforms source audio to match target voice characteristics
- `add_watermark()`: Adds a watermark to the output audio (for ethical use)

### SE Extractor

The SE (Speaker Embedding) Extractor is a utility that extracts voice characteristics from reference audio.

```mermaid
graph TD
    A["Reference Audio"] --> B["ToneColorConverter.extract_se()"]
    B --> C["Speaker Embedding"]
    
    D["SE_Extractor.get_se()"] --> E["Audio Preprocessing"]
    E --> F["Voice Activity Detection (VAD)"]
    F --> G["Speaker Embedding Extraction"]
    G --> H["Normalized Speaker Embedding"]
```

Sources: [demo_part1.ipynb:96-97](), [demo_part2.ipynb:110-114](), [openvoice/api.py:114-139]()

## End-to-End Voice Cloning Workflow

The following sequence diagram illustrates the complete workflow for voice cloning with OpenVoice:

```mermaid
sequenceDiagram
    participant User
    participant SEExtractor as "SE_Extractor"
    participant BaseSpeakerTTS
    participant ToneColorConverter

    User->>SEExtractor: get_se(reference_audio)
    SEExtractor->>SEExtractor: Process audio
    SEExtractor-->>User: Return target_se
    
    User->>BaseSpeakerTTS: tts(text, output_path, speaker, language, speed)
    BaseSpeakerTTS->>BaseSpeakerTTS: Split text into sentences
    BaseSpeakerTTS->>BaseSpeakerTTS: Convert text to phoneme sequence
    BaseSpeakerTTS->>BaseSpeakerTTS: Generate audio with SynthesizerTrn model
    BaseSpeakerTTS-->>User: Return base_audio
    
    User->>ToneColorConverter: convert(base_audio, source_se, target_se, output_path)
    ToneColorConverter->>ToneColorConverter: Transform audio spectrogram
    ToneColorConverter->>ToneColorConverter: Add watermark
    ToneColorConverter-->>User: Return voice_cloned_audio
```

Sources: [demo_part1.ipynb:96-129](), [demo_part2.ipynb:110-167]()

### Typical Usage Pattern

1. **Extract speaker embedding** from reference audio:
   ```python
   target_se, audio_name = se_extractor.get_se(reference_speaker, tone_color_converter, vad=True)
   ```

2. **Generate base audio** from text:
   ```python
   base_speaker_tts.tts(text, src_path, speaker='default', language='English', speed=1.0)
   ```

3. **Convert tone color** to match the reference voice:
   ```python
   tone_color_converter.convert(audio_src_path=src_path, src_se=source_se, tgt_se=target_se, output_path=save_path)
   ```

Sources: [demo_part1.ipynb:115-129](), [demo_part2.ipynb:146-167]()

## Cross-Lingual Voice Cloning

OpenVoice supports cross-lingual voice cloning, allowing it to generate speech in a language different from the reference audio.

```mermaid
graph LR
    subgraph "Cross-Lingual Voice Cloning"
        A["Reference Voice<br>Any Language"] --> B["SE_Extractor"]
        B --> C["Speaker Embedding"]
    
        D["Text Input"] --> E{"Language Detection"}
        E -->|"English"| F["EN Base Speaker"]
        E -->|"Chinese"| G["ZH Base Speaker"]
        E -->|"Spanish"| H["ES Base Speaker"]
        E -->|"French"| I["FR Base Speaker"]
        E -->|"Japanese"| J["JP Base Speaker"]
        E -->|"Korean"| K["KR Base Speaker"]
    
        F --> L["Base Audio"]
        G --> L
        H --> L
        I --> L
        J --> L
        K --> L
    
        L --> M["ToneColorConverter"]
        C --> M
    
        M --> N["Voice Cloned Output<br>in Target Language"]
    end
```

Sources: [demo_part1.ipynb:180-200](), [demo_part2.ipynb:132-167]()

In OpenVoice V2, six languages are natively supported:
- English
- Spanish
- French
- Chinese
- Japanese
- Korean

## Neural Models Architecture

The underlying neural architecture consists of several components that work together to enable voice cloning.

```mermaid
graph TD
    subgraph "Neural Models Architecture"
        A["Input Text"] --> B["TextEncoder"]
        B --> C["Phoneme Embeddings"]
        
        C --> D["PosteriorEncoder"]
        D --> E["Duration Predictor"]
        E --> F["Duration-Adjusted Embeddings"]
        
        F --> G["Generator"]
        G --> H["Mel-Spectrogram"]
        
        I["Reference Audio"] --> J["ReferenceEncoder"]
        J --> K["Speaker Embedding"]
        
        K --> G
        H --> L["VocoderModel"]
        L --> M["Waveform"]
    end
```

Sources: [openvoice/api.py:23-28](), [README.md:70]()

The neural architecture is based on the VITS and VITS2 models, with modifications to enable voice cloning capabilities. The system implements:

1. **TextEncoder**: Converts text to phoneme embeddings
2. **PosteriorEncoder**: Encodes audio features
3. **Duration Predictor**: Predicts phoneme durations for natural speech
4. **Generator**: Generates mel-spectrograms from embeddings
5. **ReferenceEncoder**: Extracts speaker embeddings from reference audio
6. **Vocoder**: Converts mel-spectrograms to waveforms

## Voice Style Control

OpenVoice provides granular control over voice styles, such as emotion and accent.

| Style | Description |
|-------|-------------|
| default | Neutral speaking style |
| friendly | Warm, approachable tone |
| cheerful | Upbeat, positive tone |
| excited | High-energy, enthusiastic tone |
| sad | Melancholic, somber tone |
| angry | Irritated, forceful tone |
| terrified | Fearful, anxious tone |
| shouting | Loud, projected voice |
| whispering | Quiet, hushed tone |

Sources: [demo_part1.ipynb:137-138](), [demo_part1.ipynb:146-162]()

## Implementation Details

The OpenVoice system is implemented as follows:

```mermaid
graph TD
    subgraph "Implementation Architecture"
        A["OpenVoiceBaseClass"] --> B["BaseSpeakerTTS"]
        A --> C["ToneColorConverter"]
        
        D["SynthesizerTrn"] --> B
        D --> C
        
        E["SE_Extractor Utilities"] --> F["get_se()"]
        F --> C
        
        G["Text Processing"] --> H["text_to_sequence()"]
        H --> B
        
        I["Audio Processing"] --> J["spectrogram_torch()"]
        J --> B
        J --> C
        
        K["Watermarking"] --> L["wavmark"]
        L --> C
    end
```

Sources: [openvoice/api.py:14-40](), [openvoice/api.py:42-99](), [openvoice/api.py:101-202]()

### Core Libraries and Dependencies

OpenVoice relies on several external libraries:

| Library | Purpose |
|---------|---------|
| librosa | Audio processing and feature extraction |
| torch | Deep learning framework |
| soundfile | Audio file I/O |
| wavmark | Audio watermarking for ethical use |
| pydub | Audio manipulation |
| faster-whisper | Speech recognition (for some utilities) |

Sources: [openvoice/api.py:1-11](), [README.md:70]()

## Conclusion

The OpenVoice architecture employs a modular design with three main components: BaseSpeakerTTS, SE Extractor, and ToneColorConverter. This design enables flexible voice cloning across different languages and styles, making it a versatile system for text-to-speech applications.

For detailed usage instructions, see [Usage Guide](#4), and for API reference, see [API Reference](#5).

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_part1.ipynb](demo_part1.ipynb)
- [openvoice/api.py](openvoice/api.py)
- [openvoice/se_extractor.py](openvoice/se_extractor.py)

</details>



This page provides a detailed overview of the main components that make up the OpenVoice system. These components work together to enable the core capabilities of voice cloning, tone color conversion, and multi-lingual synthesis. For information about the overall voice cloning process, see [Voice Cloning Process](#3.2). For details about the underlying neural models used in OpenVoice, see [Neural Models](#3.3).

## Component Overview

OpenVoice is comprised of three main components that interact in a pipeline to transform text into speech with a cloned voice:

```mermaid
graph TD
    A["Input Text"] --> B["BaseSpeakerTTS"]
    B --> C["Base Speaker Audio"]
    D["Reference Voice Audio"] --> E["SE Extractor"]
    E --> F["Target Speaker Embedding"]
    G["Base Speaker Embedding"] --> H["ToneColorConverter"]
    C --> H
    F --> H
    H --> I["Final Voice-Cloned Audio"]

    classDef components fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,E,H components;
```

Sources: [openvoice/api.py:42-99](), [openvoice/api.py:101-202](), [openvoice/se_extractor.py:129-152]()

The three key components are:

1. **BaseSpeakerTTS**: Generates speech from text with a base speaker's voice
2. **SE Extractor**: Extracts speaker embeddings from reference audio
3. **ToneColorConverter**: Transforms base speaker audio to match reference voice characteristics

## Class Hierarchy

All the main components are built on a common base class structure:

```mermaid
classDiagram
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
        #model: SynthesizerTrn
        #hps: HParams
        #device: string
    }
    
    class BaseSpeakerTTS {
        +language_marks: dict
        +get_text(text, hps, is_symbol)
        +audio_numpy_concat(segment_data_list, sr, speed)
        +split_sentences_into_pieces(text, language_str)
        +tts(text, output_path, speaker, language, speed)
    }
    
    class ToneColorConverter {
        +watermark_model
        +version: string
        +extract_se(ref_wav_list, se_save_path)
        +convert(audio_src_path, src_se, tgt_se, output_path, tau, message)
        +add_watermark(audio, message)
        +detect_watermark(audio, n_repeat)
    }
    
    OpenVoiceBaseClass <|-- BaseSpeakerTTS
    OpenVoiceBaseClass <|-- ToneColorConverter
```

Sources: [openvoice/api.py:14-40](), [openvoice/api.py:42-99](), [openvoice/api.py:101-202]()

## 1. BaseSpeakerTTS

The `BaseSpeakerTTS` component handles text-to-speech synthesis with the base speaker's voice.

### Features

- Supports multiple languages including English, Chinese, and others
- Provides voice style control (friendly, cheerful, excited, sad, angry, etc.)
- Allows speed adjustment during synthesis
- Handles sentence splitting and processing for natural-sounding speech

### Key Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__` | Initialize the TTS model | `config_path`: Path to config file<br>`device`: Computing device |
| `tts` | Convert text to speech | `text`: Input text to synthesize<br>`output_path`: Path to save audio<br>`speaker`: Voice style to use<br>`language`: Language of the text<br>`speed`: Speech rate |
| `split_sentences_into_pieces` | Break text into processable chunks | `text`: Input text<br>`language_str`: Language code |
| `get_text` | Convert text to sequence of tokens | `text`: Input text<br>`hps`: Hyperparameters<br>`is_symbol`: Whether text is already tokenized |

### Usage Example

```python
# Initialize the base speaker TTS
base_speaker_tts = BaseSpeakerTTS('checkpoints/base_speakers/EN/config.json', device="cuda:0")
base_speaker_tts.load_ckpt('checkpoints/base_speakers/EN/checkpoint.pth')

# Generate speech with the base model
text = "This audio is generated by OpenVoice."
base_speaker_tts.tts(
    text=text,
    output_path="output.wav",
    speaker="default",  # Other options: friendly, cheerful, excited, sad, angry, etc.
    language="English",
    speed=1.0
)
```

Sources: [openvoice/api.py:42-99](), [demo_part1.ipynb:43-50](), [demo_part1.ipynb:115-120]()

## 2. ToneColorConverter

The `ToneColorConverter` component transforms audio from the base speaker's voice to match the characteristics of a target reference voice.

### Features

- Extracts speaker embeddings from reference audio
- Converts the tone color of base audio to match the reference voice
- Optional watermarking for responsible AI use
- Supports different versions (v1, v2)

### Key Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__` | Initialize the converter model | `config_path`: Path to config file<br>`device`: Computing device<br>`enable_watermark`: Whether to add watermarks |
| `extract_se` | Extract speaker embeddings | `ref_wav_list`: Reference audio paths<br>`se_save_path`: Path to save embeddings |
| `convert` | Convert audio to target voice | `audio_src_path`: Source audio path<br>`src_se`: Source speaker embedding<br>`tgt_se`: Target speaker embedding<br>`output_path`: Path to save output<br>`tau`: Temperature parameter<br>`message`: Watermark message |
| `add_watermark` | Add watermark to audio | `audio`: Audio data<br>`message`: Message to encode |
| `detect_watermark` | Detect watermark in audio | `audio`: Audio data<br>`n_repeat`: Number of repeat detections |

### Usage Example

```python
# Initialize the tone color converter
tone_color_converter = ToneColorConverter('checkpoints/converter/config.json', device="cuda:0")
tone_color_converter.load_ckpt('checkpoints/converter/checkpoint.pth')

# Convert the base audio to target voice
tone_color_converter.convert(
    audio_src_path="output.wav",  # Base speaker audio
    src_se=source_se,             # Base speaker embedding
    tgt_se=target_se,             # Target speaker embedding
    output_path="converted.wav",
    message="@MyShell"            # Watermark
)
```

Sources: [openvoice/api.py:101-202](), [demo_part1.ipynb:47-48](), [demo_part1.ipynb:123-129]()

## 3. SE Extractor (Speaker Embedding Extractor)

The `SE Extractor` component extracts speaker embeddings from reference audio, which capture the voice characteristics of the reference speaker.

### Features

- Voice activity detection (VAD) to isolate speech segments
- Audio segmentation for optimal embedding extraction
- Caching of extracted embeddings for efficiency
- Supports Whisper model for advanced audio processing

### Key Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `get_se` | Extract speaker embeddings | `audio_path`: Path to reference audio<br>`vc_model`: ToneColorConverter instance<br>`target_dir`: Directory to store processed files<br>`vad`: Whether to use voice activity detection |
| `split_audio_vad` | Split audio using VAD | `audio_path`: Audio file path<br>`audio_name`: Name for processed files<br>`target_dir`: Output directory<br>`split_seconds`: Segment length |
| `split_audio_whisper` | Split audio using Whisper | `audio_path`: Audio file path<br>`audio_name`: Name for processed files<br>`target_dir`: Output directory |

### Usage Flow

```mermaid
flowchart TB
    A["Reference Audio"] --> B["split_audio_vad/\nsplit_audio_whisper"]
    B --> C["Segmented Audio Files"]
    C --> D["extract_se method in\nToneColorConverter"]
    D --> E["Speaker Embedding"]
    E --> F["Save embedding to\nse.pth file"]
```

Sources: [openvoice/se_extractor.py:19-152](), [demo_part1.ipynb:96-97]()

## Integration of Components

The three key components work together in a sequential pipeline to achieve voice cloning:

```mermaid
sequenceDiagram
    participant User
    participant BaseSpeakerTTS as "BaseSpeakerTTS"
    participant SE_Extractor as "SE_Extractor"
    participant ToneColorConverter as "ToneColorConverter"
    
    User->>SE_Extractor: get_se(reference_audio, tone_color_converter)
    activate SE_Extractor
    SE_Extractor->>ToneColorConverter: extract_se(audio_segments)
    ToneColorConverter-->>SE_Extractor: Return target_se
    SE_Extractor-->>User: Return target_se, audio_name
    deactivate SE_Extractor
    
    User->>BaseSpeakerTTS: tts(text, output_path, speaker, language, speed)
    activate BaseSpeakerTTS
    BaseSpeakerTTS-->>User: Generate source audio
    deactivate BaseSpeakerTTS
    
    User->>ToneColorConverter: convert(audio_src_path, source_se, target_se, output_path)
    activate ToneColorConverter
    ToneColorConverter-->>User: Return converted audio
    deactivate ToneColorConverter
```

Sources: [demo_part1.ipynb:39-163](), [openvoice/api.py:42-202](), [openvoice/se_extractor.py:129-152]()

## Component Configurations

Each component is initialized with a configuration file that defines its behavior and hyperparameters:

```mermaid
graph LR
    A["config.json files"] --> B["BaseSpeakerTTS config"]
    A --> C["ToneColorConverter config"]
    
    B --> D["Language-specific configs"]
    D --> E["EN config"]
    D --> F["ZH config"]
    D --> G["...other languages"]
    
    B --> H["Hyperparameters"]
    H --> I["sampling_rate"]
    H --> J["filter_length"]
    H --> K["hop_length"]
    H --> L["win_length"]
    
    C --> M["Converter hyperparameters"]
    M --> N["model parameters"]
    M --> O["data parameters"]
```

Sources: [openvoice/api.py:21-28](), [demo_part1.ipynb:39-48]()

## Summary

OpenVoice consists of three key components that handle different stages of the voice cloning process:

1. **BaseSpeakerTTS** generates base speech from text with language and style control
2. **SE Extractor** captures voice characteristics from reference audio
3. **ToneColorConverter** transfers reference voice characteristics to base speech

These components are designed to work together but can also be used independently for specific tasks. The modular architecture allows for flexibility and extensibility, enabling features like cross-lingual voice cloning and style control.

---

# Page: Voice Cloning Process

# Voice Cloning Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_part1.ipynb](demo_part1.ipynb)
- [demo_part2.ipynb](demo_part2.ipynb)
- [docs/QA.md](docs/QA.md)
- [resources/tts-guide.png](resources/tts-guide.png)
- [resources/voice-clone-guide.png](resources/voice-clone-guide.png)

</details>



## Purpose and Scope

This document explains the end-to-end process of voice cloning in OpenVoice, covering how the system transforms input text into speech that mimics a reference voice. It details the workflow from speaker embedding extraction to final audio generation, including the interaction between key components. For information about the underlying neural models, see [Neural Models](#3.3), and for details about specific components, see [Key Components](#3.1).

## Overview of the Voice Cloning Process

OpenVoice's voice cloning process consists of three main stages:

1. **Speaker Embedding Extraction**: Extract voice characteristics from a reference speaker
2. **Base Speech Generation**: Generate speech with a base speaker's voice
3. **Tone Color Conversion**: Transform the base speech to match the reference speaker's voice characteristics

The process allows for voice cloning while maintaining control over style, emotion, and language, enabling both same-language and cross-lingual voice cloning.

```mermaid
graph TD
    A["Text Input"] --> B["BaseSpeakerTTS"]
    B --> C["Base Speech"]
    D["Reference Audio"] --> E["SE Extractor"]
    E --> F["Target Speaker Embedding"]
    G["Base Speaker Embedding"] --> H["ToneColorConverter"]
    C --> H
    F --> H
    H --> I["Final Voice-Cloned Audio"]

    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
    style F fill:none,stroke:black
    style G fill:none,stroke:black
    style H fill:none,stroke:black
    style I fill:none,stroke:black
```

Sources: [demo_part1.ipynb:17-21](), [demo_part1.ipynb:39-50](), [demo_part2.ipynb:17-46]()

## Detailed Process Flow

The following sequence diagram illustrates the step-by-step process of voice cloning in OpenVoice:

```mermaid
sequenceDiagram
    participant User
    participant SE_Extractor as "se_extractor.get_se()"
    participant BaseSpeakerTTS as "BaseSpeakerTTS.tts()"
    participant ToneColorConverter as "ToneColorConverter.convert()"
    
    User->>SE_Extractor: Provide reference audio
    Note over SE_Extractor: Extracts speaker<br>embeddings
    SE_Extractor-->>User: Return target_se
    
    User->>BaseSpeakerTTS: Request speech with text, style, language
    Note over BaseSpeakerTTS: Generates speech<br>with base voice
    BaseSpeakerTTS-->>User: Return base speaker audio
    
    User->>ToneColorConverter: Convert with source_se, target_se
    Note over ToneColorConverter: Transforms voice<br>characteristics
    ToneColorConverter-->>User: Return voice-cloned audio
```

Sources: [demo_part1.ipynb:90-129](), [demo_part2.ipynb:110-167]()

## Speaker Embedding Extraction

The first step in the voice cloning process is to extract speaker embeddings, which are numerical representations of the voice characteristics, from both the base speaker and the reference speaker.

### Base Speaker Embedding

The base speaker embedding (source_se) represents the tone color of the base voice that will be used to generate the initial speech. This embedding is typically pre-computed and loaded from a file, though it can also be extracted on-the-fly.

```python
# Pre-computed base speaker embedding
source_se = torch.load(f'{ckpt_base}/en_default_se.pth').to(device)

# Or extract it from an audio file (as in demo_part2.ipynb)
base_speaker = f"{output_dir}/openai_source_output.mp3"
source_se, audio_name = se_extractor.get_se(base_speaker, tone_color_converter, vad=True)
```

### Reference Speaker Embedding

The reference speaker embedding (target_se) represents the voice characteristics of the target speaker whose voice we want to clone. This is extracted from a reference audio file using the SE Extractor.

```python
reference_speaker = 'resources/example_reference.mp3'
target_se, audio_name = se_extractor.get_se(reference_speaker, tone_color_converter, target_dir='processed', vad=True)
```

The `vad=True` parameter enables Voice Activity Detection to ensure only speech segments are used for embedding extraction.

Sources: [demo_part1.ipynb:78](), [demo_part1.ipynb:96-97](), [demo_part2.ipynb:110-114]()

## Base Speech Generation

After obtaining the speaker embeddings, the next step is to generate the base speech from the input text using the BaseSpeakerTTS component.

### Parameters for Speech Generation

The BaseSpeakerTTS.tts() method accepts several parameters that control different aspects of the generated speech:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| text | The input text to convert to speech | "This audio is generated by OpenVoice." |
| output_path | Path to save the audio | "outputs/tmp.wav" |
| speaker | Voice style to use | "default", "friendly", "cheerful", "excited", "sad", "angry", "terrified", "shouting", "whispering" |
| language | Language for speech synthesis | "English", "Chinese", etc. |
| speed | Speech rate multiplier | 0.8 (slower), 1.0 (normal), 1.2 (faster) |

### Example Code for Base Speech Generation

```python
base_speaker_tts.tts(
    text="This audio is generated by OpenVoice.",
    src_path='outputs/tmp.wav',
    speaker='default',
    language='English',
    speed=1.0
)
```

Sources: [demo_part1.ipynb:117-120](), [demo_part1.ipynb:150-153](), [demo_part1.ipynb:190-191]()

## Tone Color Conversion

The final step in the voice cloning process is to convert the tone color of the base speech to match the reference speaker's voice characteristics using the ToneColorConverter component.

### Parameters for Tone Color Conversion

The ToneColorConverter.convert() method accepts several parameters:

| Parameter | Description |
|-----------|-------------|
| audio_src_path | Path to the base speech audio file |
| src_se | Base speaker embedding |
| tgt_se | Reference speaker embedding |
| output_path | Path to save the converted audio |
| message | Optional watermark message to embed |

### Example Code for Tone Color Conversion

```python
tone_color_converter.convert(
    audio_src_path='outputs/tmp.wav',
    src_se=source_se,
    tgt_se=target_se,
    output_path='outputs/output_en_default.wav',
    message="@MyShell"
)
```

Sources: [demo_part1.ipynb:123-129](), [demo_part1.ipynb:156-162](), [demo_part1.ipynb:193-200]()

## Voice Style Control

OpenVoice allows for controlling the voice style (emotion, speaking manner) of the generated speech through the `speaker` parameter in the BaseSpeakerTTS.tts() method. This enables generating speech with different emotions or speaking manners while maintaining the tone color of the reference speaker.

```mermaid
graph LR
    A["Input Text"] --> B["BaseSpeakerTTS"]
    C["Style Parameter<br>e.g., 'cheerful', 'whispering'"] --> B
    B --> D["Base Speech<br>with Style"]
    E["Reference Audio"] --> F["SE Extractor"]
    F --> G["Target Speaker Embedding"]
    H["Base Speaker Embedding"] --> I["ToneColorConverter"]
    D --> I
    G --> I
    I --> J["Styled Voice-Cloned Audio"]

    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
    style F fill:none,stroke:black
    style G fill:none,stroke:black
    style H fill:none,stroke:black
    style I fill:none,stroke:black
    style J fill:none,stroke:black
```

Sources: [demo_part1.ipynb:137-162]()

## Cross-Lingual Voice Cloning

One of OpenVoice's key features is its ability to perform cross-lingual voice cloning, allowing the reference speaker's voice to be used to generate speech in languages different from the reference audio. This is achieved by using different base speaker models for different languages.

```mermaid
graph TD
    A["Input Text<br>in Language X"] --> B["BaseSpeakerTTS<br>for Language X"]
    B --> C["Base Speech<br>in Language X"]
    D["Reference Audio<br>in Language Y"] --> E["SE Extractor"]
    E --> F["Target Speaker Embedding"]
    G["Base Speaker Embedding<br>for Language X"] --> H["ToneColorConverter"]
    C --> H
    F --> H
    H --> I["Voice-Cloned Audio<br>in Language X<br>with Reference Voice"]

    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
    style F fill:none,stroke:black
    style G fill:none,stroke:black
    style H fill:none,stroke:black
    style I fill:none,stroke:black
```

The cross-lingual capability can be achieved in two ways:

1. **Using OpenVoice's provided base speakers**: OpenVoice provides base speaker models for several languages (English, Chinese, etc.). To use a different language, you can simply switch to a different base speaker model.

    ```python
    # Switch to a Chinese base speaker
    ckpt_base = 'checkpoints/base_speakers/ZH'
    base_speaker_tts = BaseSpeakerTTS(f'{ckpt_base}/config.json', device=device)
    base_speaker_tts.load_ckpt(f'{ckpt_base}/checkpoint.pth')
    source_se = torch.load(f'{ckpt_base}/zh_default_se.pth').to(device)
    ```

2. **Using external TTS services**: You can use external TTS services (e.g., OpenAI TTS) as the base speaker to generate speech in various languages, then use OpenVoice's ToneColorConverter to convert the voice characteristics.

    ```python
    # Using OpenAI TTS for multilingual base speech
    response = client.audio.speech.create(
        model="tts-1",
        voice="nova",
        input=text_in_any_language
    )
    response.stream_to_file(src_path)
    
    # Then convert using OpenVoice's ToneColorConverter
    tone_color_converter.convert(
        audio_src_path=src_path,
        src_se=source_se,
        tgt_se=target_se,
        output_path=save_path,
        message=encode_message
    )
    ```

Sources: [demo_part1.ipynb:170-200](), [demo_part2.ipynb:53-167]()

## Considerations for Quality

For optimal voice cloning quality, consider the following factors:

### Reference Audio Quality

The quality of the reference audio significantly impacts the voice cloning results:

- The reference audio should be clean with minimal background noise
- It should contain only one speaker's voice
- It should not contain long blank sections
- Longer reference audio generally leads to better quality (though a few seconds can be sufficient)

### Base Speaker Selection

The selection of the base speaker affects various aspects of the output:

- The base speaker determines the accent and emotion of the output, not the reference speaker
- For cross-lingual voice cloning, select a base speaker proficient in the target language
- Different base speaker models may produce different quality results for different languages

### Technical Limitations

It's important to understand what OpenVoice does and doesn't do:

- OpenVoice clones the tone color (voice characteristics) of the reference speaker
- It does NOT clone accent or emotion, which are determined by the base speaker
- For best results in a specific language, use a native base speaker for that language

Sources: [docs/QA.md:5-9](), [docs/QA.md:14-15](), [docs/QA.md:18-24](), [docs/QA.md:28-30]()

## Complete Workflow Example

The following diagram illustrates the complete workflow for voice cloning in OpenVoice, including the specific function calls and data flow:

```mermaid
flowchart TD
    subgraph "1. Extract Speaker Embeddings"
        A["Reference Audio File<br>example_reference.mp3"] --> B["se_extractor.get_se()"]
        B --> C["target_se"]
        D["Base Speaker Audio/Model<br>en_default_se.pth"] --> E["torch.load()"]
        E --> F["source_se"]
    end
    
    subgraph "2. Generate Base Speech"
        G["Input Text<br>'This audio is generated by OpenVoice.'"] --> H["BaseSpeakerTTS.tts()<br>with speaker='default', language='English'"]
        H --> I["Base Speech Audio<br>tmp.wav"]
    end
    
    subgraph "3. Convert Tone Color"
        I --> J["ToneColorConverter.convert()"]
        C --> J
        F --> J
        J --> K["Final Voice-Cloned Audio<br>output_en_default.wav"]
    end
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
    style F fill:none,stroke:black
    style G fill:none,stroke:black
    style H fill:none,stroke:black
    style I fill:none,stroke:black
    style J fill:none,stroke:black
    style K fill:none,stroke:black
```

Sources: [demo_part1.ipynb:78-97](), [demo_part1.ipynb:117-129]()

---

# Page: Neural Models

# Neural Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openvoice/attentions.py](openvoice/attentions.py)
- [openvoice/models.py](openvoice/models.py)
- [openvoice/modules.py](openvoice/modules.py)
- [openvoice/openvoice_app.py](openvoice/openvoice_app.py)

</details>



The OpenVoice system relies on several specialized neural network models that work together to enable high-quality voice cloning with style control and cross-lingual capabilities. This page details the structure and function of these neural models, which form the backbone of the voice synthesis and tone color conversion processes. For information about how these models are used in the overall voice cloning process, see [Voice Cloning Process](#3.2).

## Neural Model Architecture Overview

OpenVoice's neural architecture consists of several specialized components that handle different aspects of the voice synthesis and conversion pipeline. These components are implemented as PyTorch modules with specific roles in the text-to-speech and voice conversion processes.

```mermaid
graph TD
    A["TextEncoder"] --> B["SynthesizerTrn"]
    C["PosteriorEncoder"] --> B
    D["Generator"] --> B
    E["DurationPredictor"] --> B
    F["StochasticDurationPredictor"] --> B
    G["ReferenceEncoder"] --> B
    H["ResidualCouplingBlock"] --> B
    
    subgraph "Text Processing"
        A
    end
    
    subgraph "Duration Modeling"
        E
        F
    end
    
    subgraph "Audio Generation"
        D
    end
    
    subgraph "Speaker Encoding"
        G
    end
    
    subgraph "Latent Space Transformation"
        C
        H
    end
```

Sources: [openvoice/models.py:16-57](), [openvoice/models.py:60-100](), [openvoice/models.py:102-180](), [openvoice/models.py:182-221](), [openvoice/models.py:224-299](), [openvoice/models.py:301-364](), [openvoice/models.py:367-397](), [openvoice/models.py:399-499]()

## Core Neural Components

### TextEncoder

The TextEncoder transforms input text tokens into a latent representation that captures linguistic features for speech synthesis.

```mermaid
flowchart LR
    A["Text Tokens"] --> B["Embedding Layer"]
    B --> C["Attention Encoder"]
    C --> D["Projection Layer"]
    D --> E["Latent Representation\n(mean & log variance)"]
```

Key implementation details:
- Uses an embedding layer to convert tokens to vectors
- Processes sequences with a multi-head attention encoder
- Outputs both mean and log variance for probabilistic modeling
- Allows for variable-length input sequences with masking

Sources: [openvoice/models.py:16-57]()

### PosteriorEncoder

The PosteriorEncoder converts spectral features (mel-spectrograms) into latent representations with controlled randomness for voice synthesis.

```mermaid
flowchart LR
    A["Mel-Spectrogram"] --> B["Pre-Projection\n(Conv1d)"]
    B --> C["WaveNet Encoder"]
    C --> D["Projection Layer"]
    D --> E["Statistics\n(mean & log variance)"]
    E --> F["Latent Representation\n(z = m + σ·ε)"]
```

Key features:
- Converts spectral features to a latent space
- Uses a WaveNet-like architecture for encoding
- Applies a stochastic sampling process (reparameterization trick)
- Supports conditioning on speaker information

Sources: [openvoice/models.py:182-221]()

### DurationPredictor and StochasticDurationPredictor

These models predict how long each phoneme or token should be when synthesized as speech, which is crucial for natural rhythm and timing.

```mermaid
flowchart LR
    subgraph "Standard DurationPredictor"
        A1["Encoded Text\nRepresentation"] --> B1["Conv Layers"]
        B1 --> C1["Normalization\n& Dropout"]
        C1 --> D1["Projection"]
        D1 --> E1["Duration\nPredictions"]
    end
    
    subgraph "StochasticDurationPredictor"
        A2["Encoded Text\nRepresentation"] --> B2["Conv Layers"]
        B2 --> C2["Normalizing Flows"]
        C2 --> D2["Stochastic\nSampling"]
        D2 --> E2["Duration\nPredictions"]
    end
```

The system offers two duration prediction approaches:
1. **Standard DurationPredictor**: Deterministic model with convolutional layers
2. **StochasticDurationPredictor**: Probabilistic model using normalizing flows for more natural variance

Sources: [openvoice/models.py:60-100](), [openvoice/models.py:102-180]()

### Generator

The Generator converts latent representations into audio waveforms using a convolutional neural network architecture.

```mermaid
flowchart LR
    A["Latent\nRepresentation"] --> B["Pre-Processing\nConv"]
    B --> C["Upsampling Layers"]
    C --> D["Residual Blocks"]
    D --> E["Post-Processing\nConv"]
    E --> F["Audio Waveform"]
```

Key features:
- Hierarchical upsampling to increase temporal resolution
- Uses residual blocks for stable training and better gradient flow
- Can be conditioned on speaker embeddings
- Generates high-fidelity waveforms directly

Sources: [openvoice/models.py:224-299]()

### ReferenceEncoder

The ReferenceEncoder extracts speaker-specific characteristics from reference audio samples to enable voice cloning.

```mermaid
flowchart LR
    A["Reference\nAudio Spectrogram"] --> B["2D Convolutional\nLayers"]
    B --> C["Reshape & Flatten"]
    C --> D["GRU Layer"]
    D --> E["Projection"]
    E --> F["Speaker\nEmbedding"]
```

Key implementation details:
- Uses a stack of 2D convolutional layers to process the spectrogram
- Employs a GRU (Gated Recurrent Unit) to capture sequential patterns
- Outputs a fixed-dimension speaker embedding regardless of input length
- Optional layer normalization for improved training stability

Sources: [openvoice/models.py:301-364]()

### ResidualCouplingBlock

The ResidualCouplingBlock implements normalizing flows to transform latent representations while preserving their informational content.

```mermaid
flowchart LR
    A["Input\nLatent Space"] --> B["Flow Layers"]
    B --> C["Transformed\nLatent Space"]
    
    subgraph "Flow Layer Structure"
        D["Split\nChannels"] --> E["Transform\nHalf"]
        E --> F["Recombine\nChannels"]
    end
```

Key features:
- Implements a series of coupling layers for invertible transformations
- Ensures information preservation through the flow
- Allows bidirectional transformations (forward and reverse)
- Can be conditioned on speaker embeddings

Sources: [openvoice/models.py:367-397]()

## SynthesizerTrn: The Unified Model

The SynthesizerTrn integrates all these components into a complete text-to-speech system with voice conversion capabilities.

```mermaid
flowchart TD
    A["Input Text"] --> B["TextEncoder"]
    B --> C["Duration\nPrediction"]
    C --> D["Length\nRegulation"]
    D --> E["Flow Model"]
    E --> F["Generator"]
    F --> G["Audio Output"]
    
    H["Reference\nAudio"] --> I["PosteriorEncoder"]
    I --> J["Speaker\nEmbedding"]
    J --> K["Conditioning"]
    
    K --> B
    K --> C
    K --> E
    K --> F
```

The SynthesizerTrn offers two primary functions:
1. **Inference**: Converting text to speech with specified voice characteristics
2. **Voice Conversion**: Transforming one voice into another while preserving content

Sources: [openvoice/models.py:399-499]()

## Model Components Relationship

This diagram illustrates how the neural models interact during the voice cloning process:

```mermaid
sequenceDiagram
    participant Text as "Input Text"
    participant TE as "TextEncoder"
    participant DP as "DurationPredictor"
    participant Flow as "ResidualCouplingBlock"
    participant Gen as "Generator"
    participant RefAudio as "Reference Audio"
    participant PE as "PosteriorEncoder"
    participant RE as "ReferenceEncoder"
    
    Text->>TE: Text tokens
    TE->>DP: Encoded text
    DP->>Flow: Duration-adjusted representation
    
    RefAudio->>RE: Extract speaker embedding
    RE->>TE: Condition encoding
    RE->>DP: Condition duration
    RE->>Flow: Condition flow
    RE->>Gen: Condition generation
    
    Flow->>Gen: Transformed latent representation
    Gen->>Output: Generate audio waveform
    
    alt Voice Conversion Mode
        RefAudio->>PE: Convert to latent space
        PE->>Flow: Process through flow
        Flow->>Gen: Generate with new voice
    end
```

Sources: [openvoice/models.py:467-499]()

## Technical Implementation Details

### Model Dimensionality and Parameters

The OpenVoice models use several key hyperparameters that determine their structure and capacity:

| Model Component | Key Parameters | Purpose |
|-----------------|----------------|---------|
| TextEncoder | hidden_channels, filter_channels, n_heads, n_layers | Controls capacity and complexity of text encoding |
| PosteriorEncoder | in_channels, out_channels, hidden_channels, kernel_size | Determines input/output dimensionality and encoder complexity |
| Generator | initial_channel, upsample_rates, upsample_kernel_sizes, resblock_kernel_sizes | Controls audio quality and generation process |
| DurationPredictor | in_channels, filter_channels, kernel_size | Affects duration prediction accuracy |
| ReferenceEncoder | spec_channels, gin_channels | Determines speaker embedding dimensionality |

Sources: [openvoice/models.py:17-25](), [openvoice/models.py:183-192](), [openvoice/models.py:225-234](), [openvoice/models.py:61-63](), [openvoice/models.py:307-308]()

### Attention Mechanisms

The attention mechanisms in OpenVoice are crucial for capturing long-range dependencies in both text and audio:

```mermaid
flowchart LR
    A["Query (Q)"] --> D["Attention\nScores"]
    B["Key (K)"] --> D
    D --> E["Attention\nWeights"]
    E --> F["Weighted\nSum"]
    C["Value (V)"] --> F
    F --> G["Output"]
    
    subgraph "Multi-Head Attention"
        H["Input"] --> I["Split into\nMultiple Heads"]
        I --> J["Parallel\nAttention"]
        J --> K["Concatenate\nHeads"]
        K --> L["Project to\nOutput Dimension"]
    end
```

Key features of the attention implementation:
- Multi-head attention for parallel processing of information
- Relative positional embeddings for better sequence modeling
- Window-based attention for handling long sequences efficiently
- Optional proximal bias for favoring local context

Sources: [openvoice/attentions.py:210-407]()

### Normalization and Activation Functions

Several normalization and activation techniques are used throughout the models:

- **Layer Normalization**: Used in TextEncoder, DurationPredictor, and attention modules
- **Weight Normalization**: Applied to convolution layers in Generator
- **Activation Functions**: Primarily ReLU, Leaky ReLU, GELU, Tanh, and Sigmoid
- **Dropout**: Applied for regularization during training

Sources: [openvoice/modules.py:17-29](), [openvoice/models.py:76-80](), [openvoice/models.py:272-289]()

## Integration with Voice Cloning Pipeline

These neural models form the core of the OpenVoice system, enabling its key features:

1. **Tone Color Cloning**: ReferenceEncoder captures speaker characteristics that are transferred via the voice conversion process
2. **Voice Style Control**: The neural architecture allows controlling various aspects of speech by manipulating intermediate representations
3. **Cross-lingual Voice Cloning**: By separating content and speaker information, the system can apply a voice to text in any supported language

For more details on how these models are used in the overall voice cloning process, refer to the [Voice Cloning Process](#3.2) and [Key Components](#3.1) pages.

Sources: [openvoice/models.py:492-499](), [openvoice/openvoice_app.py:94-141]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/QA.md](docs/QA.md)
- [docs/USAGE.md](docs/USAGE.md)
- [resources/tts-guide.png](resources/tts-guide.png)
- [resources/voice-clone-guide.png](resources/voice-clone-guide.png)

</details>



This guide provides comprehensive instructions on how to use OpenVoice for voice cloning across different scenarios. It covers basic workflows, usage patterns, and common examples to help you effectively utilize OpenVoice's capabilities. For installation instructions, see [Installation and Setup](#2), and for technical details about the system architecture, see [System Architecture](#3).

## Getting Started

OpenVoice offers multiple ways to use the system, from pre-deployed services requiring no installation to local setup for developers and researchers.

### Quick Use Options

For users who want to try OpenVoice without installation, there are pre-deployed services available for multiple languages:

- British English, American English, Indian English, Australian English
- Spanish, French, Chinese, Japanese, Korean

These services allow you to clone voices in any language and use them to speak in multiple supported languages.

Sources: [docs/USAGE.md:11-24]()

### Local Setup

For researchers and developers who want to run OpenVoice locally:

1. Install the required dependencies
2. Download the appropriate checkpoints
   - V1 checkpoints for basic functionality
   - V2 checkpoints for enhanced multilingual support
3. Set up the environment according to your platform

For detailed installation instructions, see [Installation and Setup](#2).

Sources: [docs/USAGE.md:35-47]()

## Voice Cloning Workflow

### Basic Workflow Diagram

```mermaid
graph TD
    A["Reference Audio"] --> B["Extract Speaker Embedding"]
    C["Input Text"] --> D["Generate Base Speech"]
    B --> E["Tone Color Conversion"]
    D --> E
    E --> F["Output Voice-Cloned Audio"]
    
    subgraph "Step 1: Speaker Embedding Extraction"
        A
        B
    end
    
    subgraph "Step 2: Base Speech Generation"
        C
        D
    end
    
    subgraph "Step 3: Voice Cloning"
        E
        F
    end
```

Sources: [docs/USAGE.md:49-72]()

### Step 1: Speaker Embedding Extraction

First, extract speaker embeddings from a reference audio file. This captures the voice characteristics of the speaker you want to clone.

```python
# Extract speaker embedding
from openvoice.utils.se_extractor import SpeakerEncoder
from openvoice.utils.audio_utils import load_voice

se_extractor = SpeakerEncoder('checkpoints/encoder.pt')
target_se = load_voice(se_extractor, 'path/to/reference_audio.wav')
```

**Important**: The reference audio should be clear, without background noise, and contain speech from only one person. Audio quality directly impacts cloning results.

Sources: [docs/QA.md:18-24]()

### Step 2: Base Speech Generation

Next, generate base speech from text using the BaseSpeakerTTS model:

```python
# Generate base speech
from openvoice.utils.baseline_tts import BaseSpeakerTTS

base_speaker_tts = BaseSpeakerTTS('base_speaker_model_path')
base_audio = base_speaker_tts.tts(text="Hello, this is a test.", style=0)
```

Sources: [docs/USAGE.md:53-57]()

### Step 3: Voice Cloning

Finally, transform the base speech to match the voice characteristics of the reference speaker using the ToneColorConverter:

```python
# Apply voice cloning
from openvoice.utils.tone_color_converter import ToneColorConverter

converter = ToneColorConverter('checkpoints/converter.pth')
output_audio = converter.convert(base_audio, target_se, source_se=None)
```

Sources: [docs/USAGE.md:53-59]()

## System Component Architecture

```mermaid
classDiagram
    class SpeakerEncoder {
        +load_model()
        +compute_embedding(audio)
    }
    
    class ToneColorConverter {
        +convert(source_audio, target_se, source_se)
    }
    
    class BaseSpeakerTTS {
        +tts(text, style)
        +tts_chinese(text)
        +tts_multilingual(text, language)
    }
    
    class AudioUtils {
        +load_audio()
        +save_audio()
        +load_voice()
    }
    
    SpeakerEncoder ..> AudioUtils : uses
    BaseSpeakerTTS --> AudioUtils : uses
    ToneColorConverter --> AudioUtils : uses
    ToneColorConverter ..> SpeakerEncoder : can use
```

This diagram shows the primary code entities in OpenVoice and their relationships. The three main components responsible for the voice cloning process are:

1. `SpeakerEncoder`: Extracts voice characteristics from reference audio
2. `BaseSpeakerTTS`: Generates speech from text with a base voice
3. `ToneColorConverter`: Transforms base speech to match the reference voice

Sources: [docs/USAGE.md:53-59]()

## Usage Scenarios

OpenVoice supports several usage scenarios, each with its own workflow. The diagram below illustrates these scenarios:

```mermaid
flowchart TD
    A["Reference Audio"] --> B["Speaker Embedding"]
    
    B --> C["Voice Style Control<br>(demo_part1.ipynb)"]
    B --> D["Cross-Lingual<br>Voice Cloning<br>(demo_part2.ipynb)"]
    B --> E["MeloTTS Integration<br>(demo_part3.ipynb)"]
    
    C --> F["Base Speech<br>with Style Parameter"]
    F --> G["Style-Controlled<br>Voice Clone"]
    
    D --> H["Base Speech in<br>Target Language"]
    H --> I["Cross-Lingual<br>Voice Clone"]
    
    E --> J["MeloTTS Base Speech<br>in Various Languages"]
    J --> K["Multilingual<br>Voice Clone"]
```

Sources: [docs/USAGE.md:53-71]()

### Voice Style Control

OpenVoice allows flexible control over the style of the cloned voice, including aspects like emotion and expressiveness. This functionality is demonstrated in the `demo_part1.ipynb` notebook.

```python
# Style parameter ranges from 0 to 9
# 0: neutral style, 9: most expressive style
base_audio_neutral = base_speaker_tts.tts(text="Hello, this is OpenVoice.", style=0)
base_audio_expressive = base_speaker_tts.tts(text="Hello, this is OpenVoice.", style=8)

# Convert both to the target voice
output_neutral = converter.convert(base_audio_neutral, target_se)
output_expressive = converter.convert(base_audio_expressive, target_se)
```

Sources: [docs/USAGE.md:53-54]()

### Cross-Lingual Voice Cloning

One of OpenVoice's powerful features is its ability to clone a voice in one language and use it to speak in another language. This capability is demonstrated in the `demo_part2.ipynb` notebook.

```python
# Extract embeddings from a reference voice speaking in English
english_voice_se = load_voice(se_extractor, 'english_speaker.wav')

# Generate base speech in Chinese
chinese_base = base_speaker_tts.tts_chinese(text="你好，这是 OpenVoice。")

# Convert to have the English speaker speak Chinese
output_chinese = converter.convert(chinese_base, english_voice_se)
```

**Note**: OpenVoice clones tone color but not accent. The accent is determined by the base speaker.

Sources: [docs/USAGE.md:56-57](), [docs/QA.md:14-15]()

### MeloTTS Integration (OpenVoice V2)

OpenVoice V2 integrates with MeloTTS for enhanced multilingual support, with native support for English, Spanish, French, Chinese, Japanese, and Korean. This integration is demonstrated in the `demo_part3.ipynb` notebook.

```python
# Using OpenVoice V2 with MeloTTS
from openvoice.voice_conversion.tone_color_converter import ToneColorConverter
from melotts import TTS

# Initialize MeloTTS
tts = TTS("en", "v2")

# Extract speaker embeddings
target_se = load_voice(se_extractor_v2, 'reference_audio.wav')

# Generate base speech with MeloTTS
base_audio, sr = tts.tts("Hello, this is OpenVoice version two.")

# Convert the base speech
output_audio = converter_v2.convert(base_audio, target_se)
```

Sources: [docs/USAGE.md:62-71]()

## Common Usage Examples

### Basic Voice Cloning

This example demonstrates the complete voice cloning workflow:

```python
# Step 1: Extract speaker embedding
from openvoice.utils.se_extractor import SpeakerEncoder
from openvoice.utils.audio_utils import load_voice

se_extractor = SpeakerEncoder('checkpoints/encoder.pt')
target_se = load_voice(se_extractor, 'samples/reference.wav')

# Step 2: Generate base speech
from openvoice.utils.baseline_tts import BaseSpeakerTTS

base_speaker_tts = BaseSpeakerTTS('base_speaker_model_path')
base_audio = base_speaker_tts.tts(text="OpenVoice can clone voices instantly.", style=0)

# Step 3: Apply voice cloning
from openvoice.utils.tone_color_converter import ToneColorConverter

converter = ToneColorConverter('checkpoints/converter.pth')
output_audio = converter.convert(base_audio, target_se)
```

Sources: [docs/USAGE.md:53-59]()

### Using OpenAI TTS as Base Speaker

OpenVoice can use OpenAI's TTS model as the base speaker for improved quality and language support:

```python
# Using OpenAI TTS
import openai
from openvoice.utils.audio_utils import load_audio, save_audio

# Set OpenAI API key
openai.api_key = "your_openai_api_key"

# Generate base speech with OpenAI TTS
response = openai.audio.speech.create(
    model="tts-1",
    voice="alloy",
    input="This is an example of using OpenAI TTS with OpenVoice."
)
response.stream_to_file("base_audio.wav")

# Load the base audio
base_audio = load_audio("base_audio.wav")

# Apply voice cloning
output_audio = converter.convert(base_audio, target_se)
save_audio("output_audio.wav", output_audio, sampling_rate=24000)
```

Sources: [docs/USAGE.md:56-57]()

### Batch Processing Multiple Texts

For processing multiple texts with the same reference voice:

```python
# Batch processing
import os
from openvoice.utils.audio_utils import load_audio, save_audio

# Extract speaker embedding once
target_se = load_voice(se_extractor, 'reference.wav')

# Process multiple text inputs
texts = [
    "This is the first sentence.",
    "Here is another example.",
    "Voice cloning is fascinating technology."
]

for i, text in enumerate(texts):
    # Generate base speech
    base_audio = base_speaker_tts.tts(text=text, style=0)
    
    # Apply voice cloning
    output_audio = converter.convert(base_audio, target_se)
    
    # Save the output
    save_audio(f"output_{i}.wav", output_audio, sampling_rate=24000)
```

## Running the Gradio Demo

OpenVoice provides a Gradio-based user interface for easier interaction:

```bash
python -m openvoice_app --share
```

This launches a local web interface where you can:
1. Upload reference audio
2. Enter text to be synthesized
3. Adjust voice style parameters
4. Generate and download voice-cloned audio

Sources: [docs/USAGE.md:59]()

## Troubleshooting

When using OpenVoice, you might encounter these common issues:

### Audio Quality Issues

| Issue | Solution |
|-------|----------|
| Low quality output | Ensure reference audio is clean without background noise |
| Unnatural speech | Try different style parameters (0-9) |
| Robotic voice | Use longer reference audio (at least 3-5 seconds) |

Sources: [docs/QA.md:18-24]()

### Cross-Lingual Issues

| Issue | Solution |
|-------|----------|
| Accent mismatch | Remember that OpenVoice clones tone color but not accent |
| Language support | For unsupported languages, try using OpenAI TTS as base speaker |

Sources: [docs/QA.md:14-15](), [docs/QA.md:28-30]()

### Technical Issues

| Issue | Solution |
|-------|----------|
| Silero download errors | See workaround in documentation for manually downloading |
| Installation errors | Refer to platform-specific guides in [Installation and Setup](#2) |

For more troubleshooting tips, see [Troubleshooting and FAQ](#6).

Sources: [docs/QA.md:33-39]()

## Important Notes

- OpenVoice is a technology, not a polished end-user product
- It works best with clean reference audio without background noise
- Reference audio should be at least a few seconds long and contain only one speaker
- When changing reference audio, delete the `processed` folder to ensure fresh embedding extraction

Sources: [docs/QA.md:5-9]()

---

# Page: Voice Style Control

# Voice Style Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_part1.ipynb](demo_part1.ipynb)
- [resources/demo_speaker0.mp3](resources/demo_speaker0.mp3)
- [resources/demo_speaker1.mp3](resources/demo_speaker1.mp3)
- [resources/demo_speaker2.mp3](resources/demo_speaker2.mp3)

</details>



Voice Style Control is a core feature of OpenVoice that allows users to manipulate the emotional tone, speaking style, and speed of synthesized speech while maintaining the voice characteristics of a reference speaker. This page explains how to use OpenVoice's voice style control capabilities to create speech with different emotional qualities, such as cheerful, sad, or whispering styles.

For information about cross-lingual voice cloning, see [Cross-Lingual Voice Cloning](#4.2). For details about the ToneColorConverter component, see [ToneColorConverter](#5.2).

## Overview of Voice Style Control

Voice Style Control in OpenVoice enables you to modify how speech is delivered without changing the speaker's voice identity. This is accomplished by applying different speaking styles to the base speaker model before performing tone color conversion with the target speaker's voice characteristics.

```mermaid
flowchart TD
    A["Input Text"] --> B["BaseSpeakerTTS"]
    S["Style Selection<br>(friendly, sad, whispering, etc.)"] --> B
    P["Speed Parameter"] --> B
    B --> C["Base Speaker Audio"]
    D["Reference Voice Audio"] --> E["SE Extractor"]
    E --> F["Target Speaker Embedding"]
    G["Base Speaker Embedding"] --> H["ToneColorConverter"]
    C --> H
    F --> H
    H --> I["Final Voice-Cloned Audio<br>with Selected Style"]
```

Sources: [demo_part1.ipynb:107-129]()

## Key Components

Voice style control relies on two main components:

1. **BaseSpeakerTTS**: Generates speech from text with specific style parameters
2. **ToneColorConverter**: Transforms the stylized base speaker audio to match the reference speaker's voice

The style control happens at the BaseSpeakerTTS level, before the tone color conversion process.

```mermaid
classDiagram
    class BaseSpeakerTTS {
        +tts(text, output_path, speaker, language, speed)
    }
    
    class ToneColorConverter {
        +convert(audio_src_path, src_se, tgt_se, output_path, message)
    }
    
    BaseSpeakerTTS -- ToneColorConverter: Provides stylized audio to
```

Sources: [demo_part1.ipynb:39-50]()

## Available Styles and Parameters

OpenVoice supports a range of speaking styles and parameters that can be controlled during speech synthesis.

### Speaking Styles

The following emotional styles are available in OpenVoice:

| Style | Description |
|-------|-------------|
| friendly | Warm, approachable tone |
| cheerful | Upbeat, happy tone |
| excited | Enthusiastic, energetic tone |
| sad | Melancholic, downbeat tone |
| angry | Intense, forceful tone |
| terrified | Fearful, trembling tone |
| shouting | Loud, projected tone |
| whispering | Quiet, hushed tone |
| default | Neutral speaking style |

### Speed Control

Speech speed can be adjusted using the `speed` parameter in the `tts` method, where values:
- < 1.0: Slower speech
- = 1.0: Normal speed
- \> 1.0: Faster speech

Sources: [demo_part1.ipynb:137-138](), [demo_part1.ipynb:146-153]()

## Implementation Workflow

The process for implementing voice style control involves several steps, which are illustrated in the sequence diagram below:

```mermaid
sequenceDiagram
    participant User
    participant BaseSpeakerTTS as "BaseSpeakerTTS"
    participant ToneColorConverter as "ToneColorConverter"
    participant SEExtractor as "SE Extractor"

    User->>SEExtractor: Extract speaker embedding from reference_speaker
    SEExtractor-->>User: Return target_se
    
    User->>BaseSpeakerTTS: Call tts() with text, speaker style, language, speed
    BaseSpeakerTTS-->>User: Generate styled base speaker audio
    
    User->>ToneColorConverter: Call convert() with base audio and embeddings
    ToneColorConverter-->>User: Return final audio with reference voice and selected style
```

Sources: [demo_part1.ipynb:96-129](), [demo_part1.ipynb:146-162]()

## Using Voice Style Control

### Setup and Initialization

First, import the necessary modules and initialize the components:

```python
import os
import torch
from openvoice import se_extractor
from openvoice.api import BaseSpeakerTTS, ToneColorConverter

# Initialize paths
ckpt_base = 'checkpoints/base_speakers/EN'
ckpt_converter = 'checkpoints/converter'
device = "cuda:0" if torch.cuda.is_available() else "cpu"
output_dir = 'outputs'

# Initialize components
base_speaker_tts = BaseSpeakerTTS(f'{ckpt_base}/config.json', device=device)
base_speaker_tts.load_ckpt(f'{ckpt_base}/checkpoint.pth')

tone_color_converter = ToneColorConverter(f'{ckpt_converter}/config.json', device=device)
tone_color_converter.load_ckpt(f'{ckpt_converter}/checkpoint.pth')

os.makedirs(output_dir, exist_ok=True)
```

### Extract Speaker Embedding

Next, load the base speaker embedding and extract the target speaker embedding from a reference audio:

```python
# Load base speaker embedding
source_se = torch.load(f'{ckpt_base}/en_default_se.pth').to(device)

# Extract target speaker embedding from reference audio
reference_speaker = 'path/to/reference_audio.mp3'
target_se, audio_name = se_extractor.get_se(
    reference_speaker, 
    tone_color_converter, 
    target_dir='processed', 
    vad=True
)
```

### Generate Speech with Default Style

To generate speech with the default speaking style:

```python
save_path = f'{output_dir}/output_default.wav'

# Generate base speaker audio
text = "This audio is generated by OpenVoice."
src_path = f'{output_dir}/tmp.wav'
base_speaker_tts.tts(
    text, 
    src_path, 
    speaker='default', 
    language='English', 
    speed=1.0
)

# Convert tone color to target speaker
tone_color_converter.convert(
    audio_src_path=src_path, 
    src_se=source_se, 
    tgt_se=target_se, 
    output_path=save_path
)
```

### Generate Speech with Custom Style

To generate speech with a specific style, such as whispering:

```python
# Load style-specific source embedding
source_se = torch.load(f'{ckpt_base}/en_style_se.pth').to(device)
save_path = f'{output_dir}/output_whispering.wav'

# Generate base speaker audio with whispering style at 0.9x speed
text = "This audio is generated by OpenVoice."
src_path = f'{output_dir}/tmp.wav'
base_speaker_tts.tts(
    text, 
    src_path, 
    speaker='whispering', 
    language='English', 
    speed=0.9
)

# Convert tone color to target speaker
tone_color_converter.convert(
    audio_src_path=src_path, 
    src_se=source_se, 
    tgt_se=target_se, 
    output_path=save_path
)
```

Sources: [demo_part1.ipynb:33-50](), [demo_part1.ipynb:72-129](), [demo_part1.ipynb:142-162]()

## Cross-lingual Style Control

Voice Style Control can be applied across different languages by changing the base speaker model. OpenVoice supports style control in multiple languages including English, Chinese, Spanish, French, Japanese, and Korean.

```mermaid
flowchart LR
    subgraph "Base Speakers"
        EN["English Base<br>Speaker"]
        ZH["Chinese Base<br>Speaker"]
        ES["Spanish Base<br>Speaker"]
        FR["French Base<br>Speaker"]
        JP["Japanese Base<br>Speaker"]
        KR["Korean Base<br>Speaker"]
    end
    
    style["Style Selection"] --> EN & ZH & ES & FR & JP & KR
    
    ref["Reference Speaker<br>Voice"] --> emb["Speaker Embedding"]
    EN & ZH & ES & FR & JP & KR --> base["Styled Base Audio"]
    base --> convert["ToneColorConverter"]
    emb --> convert
    
    convert --> output["Final Output<br>With Reference Voice<br>And Selected Style"]
```

### Example of Cross-lingual Style Control

To apply voice style control in a different language (Chinese in this example):

```python
# Load Chinese base speaker
ckpt_base = 'checkpoints/base_speakers/ZH'
base_speaker_tts = BaseSpeakerTTS(f'{ckpt_base}/config.json', device=device)
base_speaker_tts.load_ckpt(f'{ckpt_base}/checkpoint.pth')

# Load Chinese source embedding
source_se = torch.load(f'{ckpt_base}/zh_default_se.pth').to(device)
save_path = f'{output_dir}/output_chinese.wav'

# Generate base speaker audio in Chinese
text = "今天天气真好，我们一起出去吃饭吧。"  # "The weather is nice today, let's go out for a meal."
src_path = f'{output_dir}/tmp.wav'
base_speaker_tts.tts(
    text, 
    src_path, 
    speaker='default', 
    language='Chinese', 
    speed=1.0
)

# Convert tone color to target speaker (same reference speaker as before)
tone_color_converter.convert(
    audio_src_path=src_path, 
    src_se=source_se, 
    tgt_se=target_se, 
    output_path=save_path
)
```

Sources: [demo_part1.ipynb:170-200]()

## Technical Details

### Speaker Embedding Handling

Voice style control in OpenVoice requires different source speaker embeddings depending on the style being used:

1. `en_default_se.pth` - Used for the default speaking style in English
2. `en_style_se.pth` - Used for emotional styles (friendly, sad, etc.) in English
3. `zh_default_se.pth` - Used for the default speaking style in Chinese

These pre-computed speaker embeddings represent the average tone color of the base speaker in different contexts.

```mermaid
flowchart TD
    subgraph "Speaker Embeddings"
        default["en_default_se.pth<br>For default style"]
        style["en_style_se.pth<br>For emotional styles"]
        zh["zh_default_se.pth<br>For Chinese"]
    end
    
    speak["Speaker Style Selection"] --> |default style| default
    speak --> |emotional style| style
    speak --> |Chinese| zh
    
    default & style & zh --> convert["ToneColorConverter"]
```

Sources: [demo_part1.ipynb:78](), [demo_part1.ipynb:147](), [demo_part1.ipynb:185]()

## Best Practices

1. **Choosing the appropriate speaker embedding**: Always use the correct source speaker embedding:
   - For default style: `en_default_se.pth`
   - For emotional styles: `en_style_se.pth`
   - For other languages: corresponding language embeddings

2. **Speed adjustment**: Speed settings between 0.8 and 1.2 tend to produce the most natural-sounding results.

3. **Style selection**: Choose a style that complements the content of the text for more realistic speech.

4. **Watermarking**: Consider adding a watermark to the generated audio to indicate it's AI-generated and prevent misuse.

## Limitations

1. The quality of style control depends on the base speaker model's ability to express different styles.
2. Extreme style variations might result in less natural speech.
3. Style control capabilities vary between languages, with English typically having the most comprehensive style options.

## Summary

Voice Style Control in OpenVoice provides a powerful way to manipulate the emotional and stylistic qualities of synthesized speech while preserving the voice characteristics of a reference speaker. By selecting different speaking styles and adjusting speed parameters at the BaseSpeakerTTS level, users can create diverse speech outputs with the same voice identity, across multiple languages.

Sources: [demo_part1.ipynb]()

---

# Page: Cross-Lingual Voice Cloning

# Cross-Lingual Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_part2.ipynb](demo_part2.ipynb)
- [resources/demo_speaker0.mp3](resources/demo_speaker0.mp3)
- [resources/demo_speaker1.mp3](resources/demo_speaker1.mp3)
- [resources/demo_speaker2.mp3](resources/demo_speaker2.mp3)

</details>



This page explains OpenVoice's cross-lingual voice cloning capability, which allows users to synthesize speech in languages different from the reference audio while preserving the original speaker's voice characteristics. OpenVoice's architecture specifically enables the separation of a speaker's voice tone color from linguistic content, making multilingual speech synthesis with a consistent voice identity possible.

For information about controlling voice style parameters (like emotion and speed), see [Voice Style Control](#4.1).

## Overview

Cross-lingual voice cloning allows OpenVoice to overcome language barriers by leveraging a two-stage process: first generating speech in the target language using a base speaker, then transforming this speech to match the reference voice characteristics.

### Cross-Lingual Voice Cloning Architecture

```mermaid
graph TD
    A["Reference Voice (Any Language)"] --> B["se_extractor.get_se()"]
    B --> C["target_se (Speaker Embedding)"]
    
    D["Text in Target Language"] --> E["Base Speaker TTS"]
    E --> F["Base Audio in Target Language"]
    
    F --> G["ToneColorConverter.convert()"]
    C --> G
    H["source_se (Base Speaker Embedding)"] --> G
    
    G --> I["Output Speech in Target Language with Reference Voice"]
```

Sources: [demo_part2.ipynb:110-114](), [demo_part2.ipynb:160-167]()

## How It Works

The cross-lingual voice cloning process in OpenVoice consists of three essential steps:

1. **Speaker Embedding Extraction**: Extract voice characteristics (speaker embedding) from both the reference audio and base speaker
2. **Base Speech Synthesis**: Generate speech in the target language using a base speaker TTS
3. **Tone Color Conversion**: Transform the base audio to match the reference speaker's voice characteristics

### Cross-Lingual Voice Cloning Process Flow

```mermaid
sequenceDiagram
    participant User
    participant SE as "se_extractor"
    participant TTS as "Base Speaker TTS"
    participant TCC as "ToneColorConverter"
    
    User->>SE: get_se(reference_speaker, tone_color_converter, vad=True)
    SE-->>User: Return target_se embedding
    
    User->>SE: get_se(base_speaker, tone_color_converter, vad=True)
    SE-->>User: Return source_se embedding
    
    User->>TTS: Generate speech in target language
    TTS-->>User: Return base audio
    
    User->>TCC: convert(base_audio, source_se, target_se, output_path)
    TCC-->>User: Return audio with reference voice in target language
```

Sources: [demo_part2.ipynb:110-114](), [demo_part2.ipynb:148-167]()

## Implementation Details

### Core Components

The cross-lingual voice cloning functionality relies on two main components:

#### ToneColorConverter

The `ToneColorConverter` class handles the transformation of voice characteristics:

```mermaid
classDiagram
    class ToneColorConverter {
        +__init__(config_path, device)
        +load_ckpt(checkpoint_path)
        +convert(audio_src_path, src_se, tgt_se, output_path, message)
    }
```

Sources: [demo_part2.ipynb:20-21](), [demo_part2.ipynb:43-44](), [demo_part2.ipynb:160-167]()

#### Speaker Embedding Extractor

The `se_extractor` module extracts speaker embeddings from audio:

```mermaid
classDiagram
    class se_extractor {
        +get_se(audio_path, tone_color_converter, vad)
    }
```

Sources: [demo_part2.ipynb:20](), [demo_part2.ipynb:110-114]()

## Using Cross-Lingual Voice Cloning with OpenAI TTS

The `demo_part2.ipynb` notebook demonstrates how to perform cross-lingual voice cloning using OpenAI's TTS service as the base speaker. This workflow illustrates the flexibility of OpenVoice in working with different TTS backends.

### Step 1: Initialize ToneColorConverter

```python
ckpt_converter = 'checkpoints/converter'
device = "cuda:0" if torch.cuda.is_available() else "cpu"
tone_color_converter = ToneColorConverter(f'{ckpt_converter}/config.json', device=device)
tone_color_converter.load_ckpt(f'{ckpt_converter}/checkpoint.pth')
```

Sources: [demo_part2.ipynb:39-44]()

### Step 2: Set Up OpenAI TTS as Base Speaker

```python
# Create OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Generate a sample audio to serve as the base speaker
response = client.audio.speech.create(
    model="tts-1",
    voice="nova",
    input="This audio will be used to extract the base speaker tone color embedding..."
)
response.stream_to_file(f"{output_dir}/openai_source_output.mp3")
```

Sources: [demo_part2.ipynb:64-81]()

### Step 3: Extract Speaker Embeddings

```python
# Extract base speaker embedding
base_speaker = f"{output_dir}/openai_source_output.mp3"
source_se, audio_name = se_extractor.get_se(base_speaker, tone_color_converter, vad=True)

# Extract reference speaker embedding
reference_speaker = 'resources/example_reference.mp3'
target_se, audio_name = se_extractor.get_se(reference_speaker, tone_color_converter, vad=True)
```

Sources: [demo_part2.ipynb:110-114]()

### Step 4: Generate Speech and Convert Tone Color

```python
for i, t in enumerate(text):
    # Generate speech with OpenAI TTS
    response = client.audio.speech.create(
        model="tts-1",
        voice="nova",
        input=t,
    )
    response.stream_to_file(src_path)
    
    save_path = f'{output_dir}/output_crosslingual_{i}.wav'
    
    # Run the tone color converter
    encode_message = "@MyShell"
    tone_color_converter.convert(
        audio_src_path=src_path, 
        src_se=source_se, 
        tgt_se=target_se, 
        output_path=save_path,
        message=encode_message)
```

Sources: [demo_part2.ipynb:148-167]()

## Supported Languages

The cross-lingual capability in OpenVoice can work with any language supported by the base speaker TTS system. The `demo_part2.ipynb` notebook demonstrates this with text samples in 11 different languages:

| Language   | Example Text (Excerpt) |
|------------|------------------------|
| English    | "MyShell is a decentralized and comprehensive platform..." |
| Spanish    | "MyShell es una plataforma descentralizada y completa..." |
| French     | "MyShell est une plateforme décentralisée et complète..." |
| German     | "MyShell ist eine dezentralisierte und umfassende Plattform..." |
| Italian    | "MyShell è una piattaforma decentralizzata e completa..." |
| Japanese   | "MyShellは、AIネイティブアプリの発見、作成、およびステーキングのための分散型かつ包括的なプラットフォームです。" |
| Russian    | "MyShell — это децентрализованная и всеобъемлющая платформа..." |
| Arabic     | "MyShell هي منصة لامركزية وشاملة لاكتشاف وإنشاء ورهان تطبيقات الذكاء الاصطناعي الأصلية." |
| Chinese    | "MyShell是一个去中心化且全面的平台，用于发现、创建和投资AI原生应用程序。" |
| Hindi      | "MyShell एक विकेंद्रीकृत और व्यापक मंच है, जो AI-मूल ऐप्स की खोज, सृजन और स्टेकिंग के लिए है।" |
| Portuguese | "MyShell é uma plataforma descentralizada e abrangente..." |

Sources: [demo_part2.ipynb:133-145]()

While OpenVoice V2 natively supports six languages (English, Spanish, French, Chinese, Japanese, Korean), the cross-lingual voice cloning capability extends this by leveraging external TTS systems for the base speech generation, making it highly versatile for multilingual applications.

---

# Page: MeloTTS Integration

# MeloTTS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_part3.ipynb](demo_part3.ipynb)
- [resources/demo_speaker0.mp3](resources/demo_speaker0.mp3)
- [resources/demo_speaker1.mp3](resources/demo_speaker1.mp3)
- [resources/demo_speaker2.mp3](resources/demo_speaker2.mp3)

</details>



This document explains how to use OpenVoice V2 with MeloTTS to enable high-quality multilingual voice cloning. MeloTTS serves as an alternative base speaker system for OpenVoice, providing native support for multiple languages including English, Spanish, French, Chinese, Japanese, and Korean. For general information about cross-lingual voice cloning with other TTS systems, see [Cross-Lingual Voice Cloning](#4.2).

## Integration Overview

MeloTTS is a high-quality multi-lingual text-to-speech library developed by MyShell.ai. While OpenVoice can work with various base speaker systems, MeloTTS integration offers particularly strong multilingual capabilities with support for multiple accents and languages from a single interface.

```mermaid
flowchart LR
    subgraph "MeloTTS Integration"
        A["Input Text"] --> B["MeloTTS"]
        B --> C["Base Speaker Audio"]
        D["Reference Voice"] --> E["SE Extractor"]
        E --> F["Speaker Embedding"]
        C --> G["ToneColorConverter"]
        F --> G
        G --> H["Cloned Voice Output"]
    end

    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
```

Sources: [demo_part3.ipynb:16-20](), [demo_part3.ipynb:70-73]()

## System Architecture

MeloTTS serves as a replacement for the base speaker in the OpenVoice system. The integration leverages OpenVoice's modular design, where the tone color conversion process is independent of the base audio generation.

```mermaid
sequenceDiagram
    participant User
    participant MeloTTS as "MeloTTS"
    participant ToneColorConverter as "ToneColorConverter"
    participant SEExtractor as "SE_Extractor"
    
    User->>SEExtractor: Extract speaker embedding from reference voice
    SEExtractor-->>User: Return target_se
    
    User->>MeloTTS: Generate speech from text in specific language
    MeloTTS-->>User: Return base speaker audio
    
    User->>ToneColorConverter: Convert base audio with target speaker embedding
    ToneColorConverter-->>User: Return voice-cloned output
```

Sources: [demo_part3.ipynb:37-44](), [demo_part3.ipynb:61-64](), [demo_part3.ipynb:94-118]()

## Language Support

MeloTTS offers extensive language support, allowing OpenVoice to clone voices across multiple languages and accents.

```mermaid
graph TD
    MeloTTS["MeloTTS"] --> EN["English Models"]
    MeloTTS --> ES["Spanish Model"]
    MeloTTS --> FR["French Model"]
    MeloTTS --> ZH["Chinese Model"]
    MeloTTS --> JP["Japanese Model"]
    MeloTTS --> KR["Korean Model"]
    
    EN --> EN_DEFAULT["Default English"]
    EN --> EN_US["American English"]
    EN --> EN_BR["British English"]
    EN --> EN_IN["Indian English"]
    EN --> EN_AU["Australian English"]

    style MeloTTS fill:white
    style EN fill:white
    style ES fill:white
    style FR fill:white
    style ZH fill:white
    style JP fill:white
    style KR fill:white
    style EN_DEFAULT fill:white
    style EN_US fill:white
    style EN_BR fill:white
    style EN_IN fill:white
    style EN_AU fill:white
```

Sources: [demo_part3.ipynb:70-73](), [demo_part3.ipynb:83-90]()

## Using MeloTTS with OpenVoice V2

This section provides a detailed guide on how to implement the MeloTTS integration with OpenVoice V2.

### Prerequisites

1. OpenVoice V2 installed
2. MeloTTS installed
3. Checkpoints for OpenVoice V2 converter model

### Step 1: Initialize the ToneColorConverter

First, initialize the ToneColorConverter from OpenVoice V2:

```mermaid
graph LR
    A["Initialize ToneColorConverter"] --> B["Load checkpoint from checkpoints_v2/converter"]
    B --> C["ToneColorConverter ready"]

    style A fill:white
    style B fill:white
    style C fill:white
```

Sources: [demo_part3.ipynb:37-44]()

### Step 2: Extract Speaker Embedding

Extract the speaker embedding (tone color) from a reference voice:

```mermaid
graph LR
    A["Reference Audio"] --> B["SE Extractor"]
    B --> C["Speaker Embedding (target_se)"]

    style A fill:white
    style B fill:white
    style C fill:white
```

Sources: [demo_part3.ipynb:61-64]()

### Step 3: Generate Base Audio with MeloTTS

Use MeloTTS to generate base audio in your desired language:

```mermaid
graph LR
    A["Input Text"] --> B["Initialize MeloTTS with language"]
    B --> C["Select speaker ID"]
    C --> D["Load source_se from checkpoints"]
    D --> E["Generate base audio"]

    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
```

Sources: [demo_part3.ipynb:94-108]()

### Step 4: Apply Tone Color Conversion

Convert the base audio to match the voice characteristics of the reference speaker:

```mermaid
graph LR
    A["Base Audio"] --> B["ToneColorConverter.convert()"]
    C["Source Speaker Embedding"] --> B
    D["Target Speaker Embedding"] --> B
    B --> E["Voice-Cloned Output"]

    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
```

Sources: [demo_part3.ipynb:110-118]()

## Implementation Example

Below is a detailed walkthrough of using MeloTTS with OpenVoice V2, based on the demo notebook.

### Initialization

First, import the necessary modules and initialize the converter:

```python
import os
import torch
from openvoice import se_extractor
from openvoice.api import ToneColorConverter

# Initialize the ToneColorConverter
ckpt_converter = 'checkpoints_v2/converter'
device = "cuda:0" if torch.cuda.is_available() else "cpu"
output_dir = 'outputs_v2'

tone_color_converter = ToneColorConverter(f'{ckpt_converter}/config.json', device=device)
tone_color_converter.load_ckpt(f'{ckpt_converter}/checkpoint.pth')

os.makedirs(output_dir, exist_ok=True)
```

Sources: [demo_part3.ipynb:16-44]()

### Extract Speaker Embedding

Extract the speaker embedding from a reference voice:

```python
reference_speaker = 'resources/example_reference.mp3'  # The voice you want to clone
target_se, audio_name = se_extractor.get_se(reference_speaker, tone_color_converter, vad=True)
```

Sources: [demo_part3.ipynb:61-64]()

### Generate Speech with MeloTTS and Apply Tone Color Conversion

Define the texts in different languages and use MeloTTS to generate speech:

```python
from melo.api import TTS

texts = {
    'EN_NEWEST': "Did you ever hear a folk tale about a giant turtle?",
    'EN': "Did you ever hear a folk tale about a giant turtle?",
    'ES': "El resplandor del sol acaricia las olas, pintando el cielo con una paleta deslumbrante.",
    'FR': "La lueur dorée du soleil caresse les vagues, peignant le ciel d'une palette éblouissante.",
    'ZH': "在这次vacation中，我们计划去Paris欣赏埃菲尔铁塔和卢浮宫的美景。",
    'JP': "彼は毎朝ジョギングをして体を健康に保っています。",
    'KR': "안녕하세요! 오늘은 날씨가 정말 좋네요.",
}

src_path = f'{output_dir}/tmp.wav'
speed = 1.0  # Adjustable speed parameter

for language, text in texts.items():
    model = TTS(language=language, device=device)
    speaker_ids = model.hps.data.spk2id
    
    for speaker_key in speaker_ids.keys():
        speaker_id = speaker_ids[speaker_key]
        speaker_key = speaker_key.lower().replace('_', '-')
        
        # Load source speaker embedding
        source_se = torch.load(f'checkpoints_v2/base_speakers/ses/{speaker_key}.pth', 
                              map_location=device)
        
        # Generate speech with MeloTTS
        model.tts_to_file(text, speaker_id, src_path, speed=speed)
        save_path = f'{output_dir}/output_v2_{speaker_key}.wav'

        # Apply tone color conversion
        encode_message = "@MyShell"
        tone_color_converter.convert(
            audio_src_path=src_path, 
            src_se=source_se, 
            tgt_se=target_se, 
            output_path=save_path,
            message=encode_message)
```

Sources: [demo_part3.ipynb:81-118]()

## Key Components

The integration relies on three main code components:

1. **MeloTTS** (`melo.api.TTS`): Provides the base speaker TTS functionality with multilingual support
2. **SE Extractor** (`openvoice.se_extractor`): Extracts speaker embeddings from reference audio
3. **ToneColorConverter** (`openvoice.api.ToneColorConverter`): Converts the tone color of the base speaker to match the reference voice

| Component | Function | Input | Output |
|-----------|----------|-------|--------|
| MeloTTS | Generate base speech | Text, language, speaker ID | Base audio |
| SE Extractor | Extract speaker embedding | Reference audio | Speaker embedding |
| ToneColorConverter | Convert voice characteristics | Base audio, source embedding, target embedding | Voice-cloned audio |

Sources: [demo_part3.ipynb:16-20](), [demo_part3.ipynb:81-82](), [demo_part3.ipynb:110-118]()

## Benefits of MeloTTS Integration

1. **Native Multilingual Support**: MeloTTS provides native support for multiple languages and accents, improving the quality of cross-lingual voice cloning.

2. **Multiple Voice Options**: Each language in MeloTTS offers multiple speaker options, providing flexibility in choosing the base voice.

3. **Adjustable Speech Parameters**: MeloTTS allows adjusting parameters like speech speed, offering more control over the generated output.

4. **End-to-End Integration**: The integration provides a complete end-to-end solution for multilingual voice cloning, from text input to voice-cloned audio output.

Sources: [demo_part3.ipynb:70-73](), [demo_part3.ipynb:98-99]()

## Conclusion

MeloTTS integration enhances OpenVoice V2's multilingual capabilities by providing high-quality base speakers for multiple languages and accents. This integration enables more natural and accurate voice cloning across languages, making it a powerful tool for creating multilingual voice content with a consistent speaker identity.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openvoice/__init__.py](openvoice/__init__.py)
- [openvoice/api.py](openvoice/api.py)

</details>



This page provides a comprehensive reference for the OpenVoice API, detailing the main classes, methods, and parameters available for developers. The API enables programmatic access to OpenVoice's voice cloning capabilities, including tone color conversion, speaker embedding extraction, and text-to-speech generation.

For information on the overall system architecture, see [System Architecture](#3). For usage examples and tutorials, see [Usage Guide](#4).

## API Overview

OpenVoice exposes three main classes through its API:

1. `OpenVoiceBaseClass` - Base class with shared functionality
2. `BaseSpeakerTTS` - Text-to-speech generation with base speaker voices
3. `ToneColorConverter` - Voice conversion between source and target speakers

```mermaid
classDiagram
    OpenVoiceBaseClass <|-- BaseSpeakerTTS
    OpenVoiceBaseClass <|-- ToneColorConverter
    
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
        -model
        -hps
        -device
    }
    
    class BaseSpeakerTTS {
        +tts(text, output_path, speaker, language, speed)
        +get_text(text, hps, is_symbol)
        +audio_numpy_concat(segment_data_list, sr, speed)
        +split_sentences_into_pieces(text, language_str)
        -language_marks
    }
    
    class ToneColorConverter {
        +extract_se(ref_wav_list, se_save_path)
        +convert(audio_src_path, src_se, tgt_se, output_path, tau, message)
        +add_watermark(audio, message)
        +detect_watermark(audio, n_repeat)
        -watermark_model
        -version
    }
```

Sources: [openvoice/api.py:14-41](), [openvoice/api.py:42-99](), [openvoice/api.py:101-202]()

## Typical API Workflow

The following diagram illustrates the typical workflow when using the OpenVoice API:

```mermaid
sequenceDiagram
    participant User
    participant TCC as "ToneColorConverter"
    participant BTTS as "BaseSpeakerTTS"
    
    User->>TCC: extract_se(reference_audio)
    TCC-->>User: target_speaker_embedding
    
    User->>BTTS: tts(input_text, speaker='base', language='english')
    BTTS-->>User: base_speaker_audio
    
    User->>TCC: convert(base_speaker_audio, src_se=base_embedding, tgt_se=target_embedding)
    TCC-->>User: voice_cloned_audio
```

Sources: [openvoice/api.py:114-139](), [openvoice/api.py:73-98](), [openvoice/api.py:141-161]()

## OpenVoiceBaseClass

The `OpenVoiceBaseClass` serves as the foundation for both `BaseSpeakerTTS` and `ToneColorConverter`, providing shared initialization and checkpoint loading functionality.

### Initialization

```python
def __init__(self, config_path, device='cuda:0')
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `config_path` | str | Path to the hyperparameter configuration file |
| `device` | str | Device to run the model on (default: 'cuda:0') |

### Methods

#### load_ckpt

```python
def load_ckpt(self, ckpt_path)
```

Loads a model checkpoint from the specified path.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ckpt_path` | str | Path to the checkpoint file |

Sources: [openvoice/api.py:14-41]()

## BaseSpeakerTTS

The `BaseSpeakerTTS` class handles text-to-speech synthesis using base speaker voices. It inherits from `OpenVoiceBaseClass`.

### Language Support

The class supports multiple languages through language marks:

```python
language_marks = {
    "english": "EN",
    "chinese": "ZH",
}
```

In OpenVoice V2, additional languages are supported (Spanish, French, Japanese, Korean).

### Methods

#### tts

```python
def tts(self, text, output_path, speaker, language='English', speed=1.0)
```

Generates speech from text using the specified speaker and language.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | str | Input text to synthesize |
| `output_path` | str | Path to save the output audio (None to return audio array) |
| `speaker` | str | Speaker identifier (must be in the model's speaker list) |
| `language` | str | Language of the input text (default: 'English') |
| `speed` | float | Speech speed factor (default: 1.0) |

**Returns**: numpy array of audio samples if `output_path` is None, otherwise saves audio to file

#### split_sentences_into_pieces

```python
def split_sentences_into_pieces(text, language_str)
```

Splits input text into sentences based on the specified language.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | str | Input text to split |
| `language_str` | str | Language identifier (e.g., 'EN', 'ZH') |

**Returns**: List of sentence strings

#### get_text

```python
def get_text(text, hps, is_symbol)
```

Converts text to sequence representation for the model.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | str | Input text to convert |
| `hps` | object | Hyperparameters object |
| `is_symbol` | bool | Whether the input is already in symbol form |

**Returns**: Tensor of token sequences

#### audio_numpy_concat

```python
def audio_numpy_concat(segment_data_list, sr, speed=1.)
```

Concatenates audio segments with silence between them.

| Parameter | Type | Description |
|-----------|------|-------------|
| `segment_data_list` | list | List of audio segments as numpy arrays |
| `sr` | int | Sampling rate |
| `speed` | float | Speed factor (default: 1.0) |

**Returns**: Concatenated audio as numpy array

Sources: [openvoice/api.py:42-99]()

## ToneColorConverter

The `ToneColorConverter` class handles voice conversion by transferring the voice characteristics from a reference speaker to the base speaker audio. It inherits from `OpenVoiceBaseClass`.

### Initialization

```python
def __init__(self, *args, enable_watermark=True, **kwargs)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `enable_watermark` | bool | Whether to enable audio watermarking (default: True) |
| Other parameters are passed to `OpenVoiceBaseClass.__init__` |

### Methods

#### extract_se

```python
def extract_se(self, ref_wav_list, se_save_path=None)
```

Extracts speaker embedding from reference audio files.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ref_wav_list` | str or list | Path to reference audio file(s) |
| `se_save_path` | str | Path to save the speaker embedding (default: None) |

**Returns**: Tensor containing speaker embedding

#### convert

```python
def convert(self, audio_src_path, src_se, tgt_se, output_path=None, tau=0.3, message="default")
```

Converts source audio to match target speaker characteristics.

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio_src_path` | str | Path to source audio file |
| `src_se` | tensor | Source speaker embedding |
| `tgt_se` | tensor | Target speaker embedding |
| `output_path` | str | Path to save converted audio (None to return audio array) |
| `tau` | float | Voice conversion intensity parameter (default: 0.3) |
| `message` | str | Watermark message to embed (default: "default") |

**Returns**: Converted audio as numpy array if `output_path` is None, otherwise saves to file

#### add_watermark

```python
def add_watermark(self, audio, message)
```

Adds a watermark to audio.

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | numpy.array | Audio samples to watermark |
| `message` | str | Message to embed as watermark |

**Returns**: Watermarked audio as numpy array

#### detect_watermark

```python
def detect_watermark(self, audio, n_repeat)
```

Detects watermark in audio.

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | numpy.array | Audio samples to analyze |
| `n_repeat` | int | Number of repetitions to check |

**Returns**: Decoded watermark message string

Sources: [openvoice/api.py:101-202]()

## Voice Cloning Process

The following diagram illustrates the complete voice cloning process using the OpenVoice API:

```mermaid
graph TD
    A["Input Text"] --> B["BaseSpeakerTTS.tts()"]
    C["Reference Audio"] --> D["ToneColorConverter.extract_se()"]
    D --> E["Target Speaker Embedding"]
    B --> F["Base Speaker Audio"]
    F --> G["ToneColorConverter.convert()"]
    E --> G
    G --> H["Voice-Cloned Output Audio"]
    
    subgraph "Speaker Embedding Extraction"
        C
        D
        E
    end
    
    subgraph "Text-to-Speech Generation"
        A
        B
        F
    end
    
    subgraph "Voice Conversion"
        G
        H
    end
```

Sources: [openvoice/api.py:73-98](), [openvoice/api.py:114-139](), [openvoice/api.py:141-161]()

## Speaker Embedding Extraction

Speaker embedding extraction is a critical process in OpenVoice that captures the voice characteristics of a reference speaker. The `extract_se` method in the `ToneColorConverter` class handles this process.

### Process Flow

```mermaid
graph TD
    A["Reference Audio Files"] --> B["Load Audio"]
    B --> C["Convert to Tensor"]
    C --> D["Generate Spectrogram"]
    D --> E["Pass through Reference Encoder"]
    E --> F["Average Embeddings"]
    F --> G["Save/Return Speaker Embedding"]
```

Sources: [openvoice/api.py:114-139]()

### Example Usage

```python
from openvoice.api import ToneColorConverter

# Initialize converter
converter = ToneColorConverter(config_path="path/to/config.json")
converter.load_ckpt("path/to/checkpoint.pth")

# Extract speaker embedding
reference_files = ["reference1.wav", "reference2.wav"]  # Multiple files for better results
speaker_embedding = converter.extract_se(
    ref_wav_list=reference_files,
    se_save_path="speaker_embedding.pth"  # Optional: save embedding to file
)
```

## Cross-Lingual Voice Cloning

One of OpenVoice's key features is cross-lingual voice cloning, which allows generating speech in languages different from the reference audio. This is achieved through the following process:

```mermaid
graph TD
    A["Reference Audio (Any Language)"] --> B["ToneColorConverter.extract_se()"]
    B --> C["Target Speaker Embedding"]
    
    D["Input Text"] --> E["Detect Language"]
    E --> F["Apply Language Mark"]
    F --> G["BaseSpeakerTTS.tts()"]
    G --> H["Base Speaker Audio"]
    
    H --> I["ToneColorConverter.convert()"]
    C --> I
    I --> J["Voice-Cloned Output in Target Language"]
```

Sources: [openvoice/api.py:73-98](), [openvoice/api.py:114-139](), [openvoice/api.py:141-161]()

### Example Usage

```python
from openvoice.api import BaseSpeakerTTS, ToneColorConverter
import torch

# Initialize components
tts = BaseSpeakerTTS(config_path="path/to/tts_config.json")
tts.load_ckpt("path/to/tts_checkpoint.pth")

converter = ToneColorConverter(config_path="path/to/converter_config.json")
converter.load_ckpt("path/to/converter_checkpoint.pth")

# Extract speaker embedding from reference audio (can be in any language)
target_se = converter.extract_se(["reference_speaker.wav"])

# Generate base speech in target language
base_audio_path = "base_speech.wav"
tts.tts(
    text="Hello, this is a test.",
    output_path=base_audio_path,
    speaker="base_speaker",
    language="English"
)

# Load base speaker embedding
base_se = torch.load("path/to/base_speaker_embedding.pth")

# Convert to target voice
converter.convert(
    audio_src_path=base_audio_path,
    src_se=base_se,
    tgt_se=target_se,
    output_path="voice_cloned_output.wav"
)
```

## Audio Processing and Utilities

OpenVoice includes several utility functions for audio processing, such as:

1. `audio_numpy_concat` - Concatenates audio segments with silence
2. `add_watermark` - Adds watermarks to audio
3. `detect_watermark` - Detects watermarks in audio

These functions are used internally by the main API classes but can also be accessed directly for custom processing pipelines.

```python
# Example: Adding a watermark to an existing audio file
import librosa
from openvoice.api import ToneColorConverter

# Load audio
audio, sr = librosa.load("input.wav", sr=16000)

# Initialize converter with watermarking
converter = ToneColorConverter(config_path="path/to/config.json", enable_watermark=True)
converter.load_ckpt("path/to/checkpoint.pth")

# Add watermark
watermarked_audio = converter.add_watermark(audio, "OpenVoice Generated")

# Save watermarked audio
import soundfile as sf
sf.write("watermarked_audio.wav", watermarked_audio, sr)
```

Sources: [openvoice/api.py:162-201]()

---

# Page: BaseSpeakerTTS

# BaseSpeakerTTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_part1.ipynb](demo_part1.ipynb)
- [openvoice/api.py](openvoice/api.py)

</details>



## Purpose and Overview

The `BaseSpeakerTTS` class is a core component of the OpenVoice voice cloning system, responsible for converting text into speech using pretrained base speaker models. It generates the initial audio with specific prosody and style attributes, which can later be transformed by the ToneColorConverter to match the voice characteristics of a target speaker. For information about tone color conversion, see [ToneColorConverter](#5.2).

```mermaid
graph TD
    A["Text Input"] --> B["BaseSpeakerTTS"]
    B --> C["Base Speaker Audio"]
    C --> D["ToneColorConverter"]
    E["Reference Speaker Embedding"] --> D
    F["Base Speaker Embedding"] --> D
    D --> G["Final Voice-Cloned Audio"]

    subgraph "Text to Speech Stage"
        A
        B
        C
    end
    
    subgraph "Voice Conversion Stage"
        D
        E
        F
        G
    end
```
*Diagram: BaseSpeakerTTS in the OpenVoice pipeline*

Sources: [openvoice/api.py:42-99](), [demo_part1.ipynb:117-130]()

## Class Inheritance

`BaseSpeakerTTS` inherits from the `OpenVoiceBaseClass`, which provides common functionality for model initialization and checkpoint loading.

```mermaid
classDiagram
    OpenVoiceBaseClass <|-- BaseSpeakerTTS
    OpenVoiceBaseClass <|-- ToneColorConverter
    
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
        -model
        -hps
        -device
    }
    
    class BaseSpeakerTTS {
        +language_marks
        +get_text(text, hps, is_symbol)
        +audio_numpy_concat(segment_data_list, sr, speed)
        +split_sentences_into_pieces(text, language_str)
        +tts(text, output_path, speaker, language, speed)
    }
    
    class ToneColorConverter {
        +extract_se(ref_wav_list, se_save_path)
        +convert(audio_src_path, src_se, tgt_se, output_path, tau, message)
        +add_watermark(audio, message)
        +detect_watermark(audio, n_repeat)
    }
```
*Diagram: BaseSpeakerTTS Class Hierarchy*

Sources: [openvoice/api.py:14-202]()

## Initialization

The `BaseSpeakerTTS` class is initialized with a configuration file path and a device specification.

```python
base_speaker_tts = BaseSpeakerTTS(config_path, device="cuda:0")
base_speaker_tts.load_ckpt(checkpoint_path)
```

Parameters:
- `config_path`: Path to the JSON configuration file
- `device` (optional): Device to run inference on (`"cuda:0"` or `"cpu"`)

After initialization, the `load_ckpt` method must be called to load the pretrained model weights.

Sources: [openvoice/api.py:14-40](), [demo_part1.ipynb:44-45]()

## Main Methods

### tts

The primary method for text-to-speech conversion:

```python
tts(text, output_path, speaker, language='English', speed=1.0)
```

Parameters:
- `text`: Input text to synthesize
- `output_path`: Path to save the generated audio file (can be `None` to return the audio array)
- `speaker`: Speaker style (e.g., "default", "whispering", "excited")
- `language`: Language of the input text (e.g., "English", "Chinese")
- `speed`: Speech rate factor (1.0 is normal speed)

Returns:
- Audio array if `output_path` is `None`, otherwise saves audio to the specified path

Sources: [openvoice/api.py:73-99](), [demo_part1.ipynb:117-120](), [demo_part1.ipynb:152-153]()

### Supporting Methods

The class includes several helper methods that are used internally by the `tts` method:

#### get_text

Converts text to a sequence representation that the model can understand.

```python
get_text(text, hps, is_symbol)
```

Parameters:
- `text`: Text to convert
- `hps`: HParams object containing symbol information
- `is_symbol`: Whether the text is already in symbol form

Returns:
- `torch.LongTensor` containing the text sequence

Sources: [openvoice/api.py:48-54]()

#### audio_numpy_concat

Concatenates audio segments with short silences between them.

```python
audio_numpy_concat(segment_data_list, sr, speed=1.)
```

Parameters:
- `segment_data_list`: List of audio segment arrays
- `sr`: Sampling rate
- `speed`: Speech rate factor

Returns:
- Combined audio array

Sources: [openvoice/api.py:56-63]()

#### split_sentences_into_pieces

Splits input text into sentences for better processing.

```python
split_sentences_into_pieces(text, language_str)
```

Parameters:
- `text`: Input text to split
- `language_str`: Language identifier (e.g., "EN", "ZH")

Returns:
- List of sentence strings

Sources: [openvoice/api.py:65-71]()

## Language Support

The `BaseSpeakerTTS` class supports multiple languages through language markers:

```python
language_marks = {
    "english": "EN",
    "chinese": "ZH",
}
```

When calling the `tts` method, the language parameter should match one of the supported languages (case-insensitive).

Sources: [openvoice/api.py:43-46]()

## Voice Style Control

The `BaseSpeakerTTS` class supports various voice styles through the `speaker` parameter in the `tts` method. Available styles include:

- default
- friendly
- cheerful
- excited
- sad
- angry
- terrified
- shouting
- whispering

The style parameter affects the prosody and expressiveness of the generated speech.

```mermaid
graph LR
    A["Input Text"] --> B["BaseSpeakerTTS"]
    
    B --> C{"Speaker Style"}
    C -->|"default"| D["Neutral Voice"]
    C -->|"cheerful"| E["Happy Voice"]
    C -->|"whispering"| F["Quiet Voice"]
    C -->|"shouting"| G["Loud Voice"]
    C -->|"Other styles..."| H["Various Expressive Voices"]
    
    subgraph "tts(text, output_path, speaker, language, speed)"
        C
    end
```
*Diagram: Voice Style Control Flow*

Sources: [demo_part1.ipynb:137-162]()

## Usage Example

Here's a typical usage example of the `BaseSpeakerTTS` class:

```python
# Initialize
ckpt_base = 'checkpoints/base_speakers/EN'
device = "cuda:0" if torch.cuda.is_available() else "cpu"
base_speaker_tts = BaseSpeakerTTS(f'{ckpt_base}/config.json', device=device)
base_speaker_tts.load_ckpt(f'{ckpt_base}/checkpoint.pth')

# Generate speech
text = "This audio is generated by OpenVoice."
output_path = "output.wav"
base_speaker_tts.tts(
    text=text,
    output_path=output_path,
    speaker="whispering",
    language="English",
    speed=0.9
)
```

Sources: [demo_part1.ipynb:39-50](), [demo_part1.ipynb:147-153]()

## Integration with ToneColorConverter

In the OpenVoice pipeline, `BaseSpeakerTTS` is typically used in conjunction with `ToneColorConverter` to achieve voice cloning:

1. Generate base speech with `BaseSpeakerTTS`
2. Extract speaker embedding from reference audio
3. Convert the base speech to match the reference voice using `ToneColorConverter`

```mermaid
sequenceDiagram
    participant User
    participant BST as BaseSpeakerTTS
    participant TCC as ToneColorConverter
    
    User->>BST: Initialize with config and checkpoint
    User->>BST: tts(text, src_path, speaker, language, speed)
    BST-->>User: base_speaker_audio
    
    User->>TCC: Initialize with config and checkpoint
    User->>TCC: convert(src_path, source_se, target_se, output_path)
    TCC-->>User: voice_cloned_audio
```
*Diagram: Integration Workflow with ToneColorConverter*

Sources: [demo_part1.ipynb:117-129]()

## Cross-lingual Capabilities

`BaseSpeakerTTS` supports cross-lingual voice cloning by using different base speaker models for different languages. For example, to switch from English to Chinese:

```python
# English base speaker
ckpt_base = 'checkpoints/base_speakers/EN'
base_speaker_tts = BaseSpeakerTTS(f'{ckpt_base}/config.json', device=device)
base_speaker_tts.load_ckpt(f'{ckpt_base}/checkpoint.pth')
source_se = torch.load(f'{ckpt_base}/en_default_se.pth').to(device)

# Later, switch to Chinese base speaker
ckpt_base = 'checkpoints/base_speakers/ZH'
base_speaker_tts = BaseSpeakerTTS(f'{ckpt_base}/config.json', device=device)
base_speaker_tts.load_ckpt(f'{ckpt_base}/checkpoint.pth')
source_se = torch.load(f'{ckpt_base}/zh_default_se.pth').to(device)
```

Sources: [demo_part1.ipynb:169-186]()

## Technical Implementation Details

The `BaseSpeakerTTS` class uses a `SynthesizerTrn` model from the OpenVoice framework, which is loaded during initialization. The model is a neural text-to-speech synthesizer that can generate speech with different voice characteristics.

When processing text, the class:
1. Splits the text into sentences
2. Converts each sentence to a sequence representation
3. Adds language markers to each sentence
4. Generates audio for each sentence
5. Concatenates the audio segments with short silences between them

The generated audio can then be saved to a file or returned as a numpy array for further processing.

Sources: [openvoice/api.py:73-99]()

---

# Page: ToneColorConverter

# ToneColorConverter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_part1.ipynb](demo_part1.ipynb)
- [demo_part2.ipynb](demo_part2.ipynb)
- [openvoice/api.py](openvoice/api.py)

</details>



The `ToneColorConverter` is a core component of the OpenVoice voice cloning system responsible for transforming the tone color (timbre) of a source audio to match that of a target speaker while preserving the linguistic content and speaking style. This document provides detailed information about the `ToneColorConverter` class, its functionality, methods, and usage patterns. For information about generating the base speech audio before tone color conversion, see [BaseSpeakerTTS](#5.1).

## Overview

The `ToneColorConverter` takes speech audio generated by a base speaker (typically from BaseSpeakerTTS) and transforms it to sound like the target speaker using speaker embeddings extracted from reference audio. It serves as the final stage in the OpenVoice voice cloning pipeline.

```mermaid
graph TD
    A["Base Speaker Audio"] --> B["ToneColorConverter"]
    C["Source Speaker Embedding"] --> B
    D["Target Speaker Embedding"] --> B
    B --> E["Voice-Cloned Output Audio"]
    F["Optional Watermark"] -.-> B
```

Sources: [openvoice/api.py:101-202](), [demo_part1.ipynb:47-48](), [demo_part1.ipynb:124-129]()

## Class Definition and Initialization

`ToneColorConverter` inherits from `OpenVoiceBaseClass` and is initialized with the following parameters:

```mermaid
classDiagram
    OpenVoiceBaseClass <|-- ToneColorConverter
    
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
        #model
        #hps
        #device
    }
    
    class ToneColorConverter {
        +__init__(config_path, device, enable_watermark)
        +extract_se(ref_wav_list, se_save_path)
        +convert(audio_src_path, src_se, tgt_se, output_path, tau, message)
        +add_watermark(audio, message)
        +detect_watermark(audio, n_repeat)
        #watermark_model
        #version
    }
```

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `config_path` | string | Path to the configuration JSON file |
| `device` | string | Device to run the model on (e.g., 'cuda:0', 'cpu') |
| `enable_watermark` | boolean | Whether to enable watermarking (default: True) |

### Example Initialization

```python
ckpt_converter = 'checkpoints/converter'
device = "cuda:0" if torch.cuda.is_available() else "cpu"
tone_color_converter = ToneColorConverter(f'{ckpt_converter}/config.json', device=device)
tone_color_converter.load_ckpt(f'{ckpt_converter}/checkpoint.pth')
```

Sources: [openvoice/api.py:101-110](), [demo_part1.ipynb:47-48](), [demo_part2.ipynb:43-44]()

## Core Methods

### extract_se

This method extracts speaker embeddings from one or more reference audio files.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ref_wav_list` | string or list | Path(s) to reference audio file(s) |
| `se_save_path` | string | Optional path to save the extracted speaker embedding |

#### Returns

- `gs` (torch.Tensor): Speaker embedding tensor

#### Workflow

```mermaid
graph TD
    A["Input Audio File(s)"] --> B["Load Audio with librosa"]
    B --> C["Convert to Torch Tensor"]
    C --> D["Generate Spectrogram"]
    D --> E["Pass through Reference Encoder"]
    E --> F["Average Embeddings (if multiple)"]
    F --> G["Return/Save Speaker Embedding"]
```

Sources: [openvoice/api.py:114-139]()

### convert

This method performs the actual tone color conversion, transforming the source audio to match the target speaker's voice characteristics.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio_src_path` | string | Path to source audio file |
| `src_se` | torch.Tensor | Source speaker embedding |
| `tgt_se` | torch.Tensor | Target speaker embedding |
| `output_path` | string | Optional path to save the converted audio |
| `tau` | float | Temperature parameter controlling conversion strength (default: 0.3) |
| `message` | string | Message to encode as watermark (default: "default") |

#### Returns

- If `output_path` is None: Returns the converted audio as a numpy array
- Otherwise: Saves the audio to the specified path and returns None

#### Workflow

```mermaid
graph TD
    A["Source Audio"] --> B["Load and Preprocess"]
    B --> C["Generate Spectrogram"]
    C --> D["Voice Conversion Model"]
    E["Source Speaker Embedding"] --> D
    F["Target Speaker Embedding"] --> D
    D --> G["Converted Audio"]
    G --> H["Add Watermark"]
    H --> I["Return/Save Audio"]
```

Sources: [openvoice/api.py:141-160](), [demo_part1.ipynb:124-129](), [demo_part2.ipynb:161-167]()

### Watermarking Methods

The `ToneColorConverter` includes capability to add and detect watermarks in generated audio:

#### add_watermark

Adds a watermark to the generated audio for attribution and protection against misuse.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | numpy.ndarray | Audio data to watermark |
| `message` | string | Message to encode as watermark |

Sources: [openvoice/api.py:162-184]()

#### detect_watermark

Detects watermarks in audio files.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | numpy.ndarray | Audio data to check for watermarks |
| `n_repeat` | int | Number of message repetitions to check |

Sources: [openvoice/api.py:186-201]()

## Usage Examples

The typical usage pattern for `ToneColorConverter` involves three main steps:

1. Extract speaker embeddings from reference audio
2. Obtain base audio from a text-to-speech system
3. Convert the base audio to match the target speaker

### Example 1: Basic Usage

```python
# Initialize the converter
tone_color_converter = ToneColorConverter('checkpoints/converter/config.json', device=device)
tone_color_converter.load_ckpt('checkpoints/converter/checkpoint.pth')

# Extract speaker embeddings
source_se = torch.load('checkpoints/base_speakers/en_default_se.pth').to(device)
target_se, _ = se_extractor.get_se('reference_speaker.mp3', tone_color_converter, vad=True)

# Convert audio
tone_color_converter.convert(
    audio_src_path='base_audio.wav', 
    src_se=source_se, 
    tgt_se=target_se, 
    output_path='converted_output.wav',
    message="@MyShell"
)
```

Sources: [demo_part1.ipynb:47-50](), [demo_part1.ipynb:78](), [demo_part1.ipynb:97](), [demo_part1.ipynb:124-129]()

### Example 2: Cross-Lingual Voice Cloning

```python
# Extract speaker embeddings from different speakers
base_speaker = "openai_source_output.mp3"
source_se, _ = se_extractor.get_se(base_speaker, tone_color_converter, vad=True)

reference_speaker = "example_reference.mp3"
target_se, _ = se_extractor.get_se(reference_speaker, tone_color_converter, vad=True)

# Convert audio in different languages
tone_color_converter.convert(
    audio_src_path='multilingual_audio.wav', 
    src_se=source_se, 
    tgt_se=target_se, 
    output_path='output_crosslingual.wav',
    message="@MyShell"
)
```

Sources: [demo_part2.ipynb:110-114](), [demo_part2.ipynb:161-167]()

## Integration with OpenVoice Pipeline

The `ToneColorConverter` is typically used as the last component in the OpenVoice voice cloning pipeline. Here's how it integrates with the entire system:

```mermaid
graph TD
    A["Input Text"] --> B["BaseSpeakerTTS"]
    B --> C["Base Speaker Audio"]
    
    D["Reference Voice Recording"] --> E["SE Extractor"]
    E --> F["Target Speaker Embedding"]
    
    G["Source Speaker Embedding"] --> H["ToneColorConverter"]
    C --> H
    F --> H
    
    H --> I["Voice-Cloned Output Audio"]
    
    subgraph "ToneColorConverter Pipeline"
        J["Spectrogram Generation"] --> K["Voice Conversion"]
        K --> L["Watermarking"]
    end
```

Sources: [openvoice/api.py:101-202](), [demo_part1.ipynb:47-129](), [demo_part2.ipynb:43-167]()

## Technical Considerations

### Watermarking

The `ToneColorConverter` includes built-in watermarking capabilities to help prevent misuse of the voice cloning technology. As noted in the demo notebooks: "MyShell reserves the ability to detect whether an audio is generated by OpenVoice, no matter whether the watermark is added or not."

The watermarking is enabled by default but can be disabled during initialization by setting `enable_watermark=False`.

Sources: [openvoice/api.py:105-109](), [openvoice/api.py:162-184](), [demo_part1.ipynb:208-209]()

### Version Compatibility

The `ToneColorConverter` has a version attribute that identifies which version of OpenVoice it supports (V1 or V2). This is determined from the loaded configuration:

```python
self.version = getattr(self.hps, '_version_', "v1")
```

OpenVoice V2 extends the capabilities with better audio quality and native multilingual support, but the core API of the `ToneColorConverter` remains consistent across versions.

Sources: [openvoice/api.py:110]()

## Performance Considerations

The `tau` parameter in the `convert` method controls the temperature of the conversion process, affecting the balance between preserving the source speech characteristics and adopting the target speaker's voice. A typical value is 0.3, but this can be adjusted to fine-tune the conversion quality.

When extracting speaker embeddings from multiple reference files, the embeddings are averaged to create a more robust representation of the target speaker's voice characteristics.

Sources: [openvoice/api.py:141](), [openvoice/api.py:133]()

---

# Page: Speaker Embedding Extraction

# Speaker Embedding Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_part1.ipynb](demo_part1.ipynb)
- [openvoice/se_extractor.py](openvoice/se_extractor.py)

</details>



## Purpose and Scope

This document details the speaker embedding extraction process in OpenVoice, which is a critical component for voice cloning. Speaker embedding is a vector representation of a speaker's unique voice characteristics. The extraction process captures these characteristics from a reference audio sample, enabling the system to clone the voice in synthesized speech. For information about applying these embeddings to transform speech, see [ToneColorConverter](#5.2).

## Overview

Speaker embedding extraction takes a reference audio file and processes it to generate a mathematical representation (embedding) of the speaker's voice characteristics. This embedding is then used by the ToneColorConverter to transform synthesized speech to match the reference voice.

```mermaid
graph TD
    A["Reference Audio File"] --> B["Split Audio into Segments"]
    B --> C["Process Audio Segments"]
    C --> D["Extract Speaker Embedding"]
    D --> E["Store Embedding"]
    
    subgraph "Speaker Embedding Extraction Process"
        B
        C
        D
        E
    end
```

Sources: [openvoice/se_extractor.py:129-152]()

## Architecture and Components

The speaker embedding extraction system integrates with the overall OpenVoice architecture as follows:

```mermaid
graph LR
    A["Input Text"] --> B["BaseSpeakerTTS"]
    B --> C["Base Speaker Audio"]
    
    D["Reference Voice Audio"] --> E["SE Extractor"]
    E --> F["Target Speaker Embedding"]
    
    G["Base Speaker Embedding"] --> H["ToneColorConverter"]
    C --> H
    F --> H
    H --> I["Final Voice-Cloned Audio"]
    
    subgraph "OpenVoice Pipeline"
        B
        E["SE Extractor\n(se_extractor.py)"]
        H
    end
```

Sources: [demo_part1.ipynb:18-21](), [openvoice/se_extractor.py:129-152]()

## Key Functions and Parameters

### Main Function: `get_se()`

The `get_se()` function is the primary API for extracting speaker embeddings from reference audio.

```mermaid
classDiagram
    class get_se {
        +audio_path: str
        +vc_model: ToneColorConverter
        +target_dir: str
        +vad: bool
        +return: speaker_embedding, audio_name
    }
    
    get_se --> split_audio_vad: if vad=True
    get_se --> split_audio_whisper: if vad=False
    get_se --> extract_se: from vc_model
```

Sources: [openvoice/se_extractor.py:129-152]()

| Parameter | Type | Description |
|-----------|------|-------------|
| audio_path | str | Path to the reference audio file |
| vc_model | ToneColorConverter | The tone color converter model that contains the embedding extraction capability |
| target_dir | str | Directory to store processed files (default: 'processed') |
| vad | bool | Whether to use Voice Activity Detection for audio segmentation (default: True) |

Returns:
- `speaker_embedding`: The extracted speaker embedding tensor
- `audio_name`: A unique identifier for the processed audio

Sources: [openvoice/se_extractor.py:129-152]()

## Audio Segmentation Methods

The system offers two methods for segmenting the reference audio before embedding extraction:

### Voice Activity Detection (VAD)

When `vad=True`, the system uses the `split_audio_vad()` function to segment audio based on speech activity detection. This method:

1. Detects speech segments using Silero VAD
2. Concatenates active speech segments
3. Splits the resulting audio into manageable chunks

Sources: [openvoice/se_extractor.py:77-116]()

### Whisper-based Segmentation

When `vad=False`, the system uses the `split_audio_whisper()` function which:

1. Transcribes the audio using the Whisper model
2. Identifies segment boundaries based on the transcription
3. Filters segments based on duration and text quality

Sources: [openvoice/se_extractor.py:19-74]()

The segmentation methods are compared below:

| Feature | VAD Segmentation | Whisper Segmentation |
|---------|------------------|----------------------|
| Primary focus | Speech activity | Transcription boundaries |
| Dependencies | Silero VAD | Faster Whisper model |
| Segment filtering | Based on duration | Based on duration and text quality |
| Use case | Better for clean audio | Better for contextual segmentation |

## Implementation Details

### Audio Processing Workflow

```mermaid
flowchart TD
    A["Input: Reference Audio"] --> B["Generate Unique Audio Name\n(with hash for caching)"]
    B --> C{"Check for Cached Embedding"}
    C -->|"Not Found"| D{"Select Segmentation Method"}
    C -->|"Found"| J["Return Cached Embedding"]
    
    D -->|"vad=True"| E["Split with VAD\n(split_audio_vad)"]
    D -->|"vad=False"| F["Split with Whisper\n(split_audio_whisper)"]
    
    E --> G["Collect Audio Segments"]
    F --> G
    
    G --> H["Extract Speaker Embedding\n(vc_model.extract_se)"]
    H --> I["Save Embedding\n(se_save_path)"]
    I --> K["Return Embedding and Audio Name"]
    J --> K
```

Sources: [openvoice/se_extractor.py:129-152]()

### Unique Audio Identification

The system creates a unique identifier for each reference audio based on:
1. The original filename
2. The OpenVoice version
3. A hash of the audio content

This enables caching of extracted embeddings for efficiency.

```python
audio_name = f"{os.path.basename(audio_path).rsplit('.', 1)[0]}_{version}_{hash_numpy_array(audio_path)}"
```

Sources: [openvoice/se_extractor.py:134]()

## Usage Example

Below is a typical usage example from the demo notebook:

```python
# Reference audio path
reference_speaker = 'resources/example_reference.mp3'

# Extract speaker embedding
target_se, audio_name = se_extractor.get_se(
    reference_speaker, 
    tone_color_converter, 
    target_dir='processed', 
    vad=True
)
```

After extraction, the embedding can be used with the ToneColorConverter:

```python
# Run the tone color converter with the extracted embedding
tone_color_converter.convert(
    audio_src_path=src_path, 
    src_se=source_se, 
    tgt_se=target_se, 
    output_path=save_path
)
```

Sources: [demo_part1.ipynb:96-129]()

## Technical Considerations

### Dependencies

Speaker embedding extraction relies on several external libraries:
- `librosa`: For audio loading and processing
- `faster_whisper`: For Whisper-based audio segmentation
- `whisper_timestamped`: For VAD segmentation

Sources: [openvoice/se_extractor.py:1-14]()

### Performance Optimization

- The system implements caching to avoid reprocessing the same reference audio
- Audio files are hashed to create unique identifiers
- Processed segments and embeddings are stored in the target directory

Sources: [openvoice/se_extractor.py:134-139]()

### Segment Filtering

When using Whisper-based segmentation, segments are filtered based on:
- Duration: Between 1.5 and 20 seconds
- Text quality: Minimum 2 characters, maximum 200 characters
- Confidence: Higher confidence segments are preferred

Sources: [openvoice/se_extractor.py:62-64]()

## Integration with OpenVoice

The speaker embedding extraction is used in conjunction with:
1. **BaseSpeakerTTS**: Generates speech with a base speaker's voice
2. **ToneColorConverter**: Applies the extracted speaker embedding to transform speech

Together, these components enable OpenVoice's core voice cloning capability.

Sources: [demo_part1.ipynb:18-21](), [demo_part1.ipynb:96-129]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openvoice/commons.py](openvoice/commons.py)
- [openvoice/mel_processing.py](openvoice/mel_processing.py)

</details>



This page documents the audio processing utilities in OpenVoice that transform raw audio data into appropriate representations for voice cloning and synthesis. These utilities handle spectral analysis, mel-spectrogram conversion, and dynamic range processing that are essential for both the BaseSpeakerTTS and ToneColorConverter components. For information about speaker embedding extraction, see [Speaker Embedding Extraction](#5.3).

## Overview

OpenVoice relies on specialized audio processing techniques to convert between waveforms and spectral representations. These functions support the conversion pipeline by ensuring consistent audio representations across the system.

```mermaid
flowchart TD
    A["Raw Audio Waveform"] --> B["Spectrogram Generation"]
    B --> C["Mel Spectrogram Conversion"]
    C --> D["Spectral Normalization"]
    
    E["Reference Voice Audio"] --> B
    F["Synthesized Base Speaker Audio"] --> B
    
    C --> G["Voice Model Processing"]
    G --> H["Inverse Processing"]
    H --> I["Converted Audio Waveform"]
```

Sources: [openvoice/mel_processing.py:1-183]()

## Spectrogram Generation

OpenVoice provides two implementations for generating spectrograms from audio waveforms:

1. **Standard STFT-based Spectrogram** - Using the torch.stft function
2. **Convolution-based Spectrogram** - Using convolutional operations (alternative implementation)

Both implementations convert time-domain audio signals into time-frequency representations.

```mermaid
flowchart LR
    A["Audio Input (y)"] --> B["Padding"]
    B --> C1["torch.stft\nTransform"]
    B --> C2["Conv1D\nTransform"]
    
    C1 --> D1["Power\nSpectrum"]
    C2 --> D2["Power\nSpectrum"]
    
    D1 --> E1["Standard\nSpectrogram"]
    D2 --> E2["Conv\nSpectrogram"]
    
    subgraph "spectrogram_torch"
    B
    C1
    D1
    E1
    end
    
    subgraph "spectrogram_torch_conv"
    C2
    D2
    E2
    end
```

### Parameters

| Parameter      | Type    | Description                                        |
|----------------|---------|----------------------------------------------------|
| y              | Tensor  | Input audio waveform                               |
| n_fft          | int     | FFT size                                           |
| sampling_rate  | int     | Audio sampling rate in Hz                          |
| hop_size       | int     | Hop length between frames                          |
| win_size       | int     | Window size for STFT                               |
| center         | bool    | Whether to pad input on both sides                 |

### Implementation Details

The spectrogram generation functions handle caching of Hann windows for efficiency and implement proper padding of the input signal:

```python
# Window caching for efficiency
if wnsize_dtype_device not in hann_window:
    hann_window[wnsize_dtype_device] = torch.hann_window(win_size).to(dtype=y.dtype, device=y.device)

# Reflection padding
y = torch.nn.functional.pad(
    y.unsqueeze(1),
    (int((n_fft - hop_size) / 2), int((n_fft - hop_size) / 2)),
    mode="reflect",
)
```

Sources: [openvoice/mel_processing.py:40-119]()

## Mel Spectrogram Processing

Mel spectrograms are perceptually meaningful representations that emphasize frequencies based on human auditory perception. OpenVoice provides two approaches:

1. **Direct Calculation** - `mel_spectrogram_torch()` directly calculates mel spectrograms from audio 
2. **Two-Step Conversion** - First generate a regular spectrogram with `spectrogram_torch()`, then convert it to mel scale with `spec_to_mel_torch()`

```mermaid
flowchart TD
    A["Audio Waveform"] --> B["spectrogram_torch()"]
    B --> C["spec_to_mel_torch()"]
    C --> D["Mel Spectrogram"]
    
    A --> E["mel_spectrogram_torch()"]
    E --> D
    
    subgraph "Two-Step Approach"
    B
    C
    end
    
    subgraph "Direct Approach"
    E
    end
```

### Mel Filterbank Caching

For efficiency, OpenVoice caches mel filterbank matrices based on their parameters:

```python
if fmax_dtype_device not in mel_basis:
    mel = librosa_mel_fn(sampling_rate, n_fft, num_mels, fmin, fmax)
    mel_basis[fmax_dtype_device] = torch.from_numpy(mel).to(dtype=spec.dtype, device=spec.device)
```

This caching strategy prevents redundant calculations when processing multiple audio segments with the same parameters.

Sources: [openvoice/mel_processing.py:122-182]()

## Dynamic Range Processing

To handle the wide dynamic range of audio spectra, OpenVice includes compression and decompression utilities:

### Spectral Normalization

```mermaid
flowchart LR
    A["Raw Spectrogram"] --> B["dynamic_range_compression_torch()"]
    B --> C["Normalized Spectrogram"]
    
    D["Normalized Spectrogram"] --> E["dynamic_range_decompression_torch()"]
    E --> F["Raw Spectrogram"]
    
    subgraph "Normalization"
    A
    B["log(clamp(x, min) * C)"]
    C
    end
    
    subgraph "Denormalization"
    D
    E["exp(x) / C"]
    F
    end
```

These functions apply logarithmic compression and exponential decompression to spectrograms:

| Function | Purpose | Formula |
|----------|---------|---------|
| `dynamic_range_compression_torch` | Compress magnitude values | log(clamp(x, min=clip_val) * C) |
| `dynamic_range_decompression_torch` | Decompress magnitude values | exp(x) / C |
| `spectral_normalize_torch` | Wrapper for compression | dynamic_range_compression_torch(magnitudes) |
| `spectral_de_normalize_torch` | Wrapper for decompression | dynamic_range_decompression_torch(magnitudes) |

Sources: [openvoice/mel_processing.py:8-33]()

## Audio Segment Handling

OpenVoice includes utilities in the commons module for handling audio segments, which can be useful when processing batches of audio data:

| Function | Purpose |
|----------|---------|
| `slice_segments` | Extract segments from a batch tensor at specified start indices |
| `rand_slice_segments` | Randomly extract segments from a batch tensor |

These functions are primarily used during training to select audio segments for processing:

```python
# Extract a fixed-size segment from each sample in the batch
def slice_segments(x, ids_str, segment_size=4):
    ret = torch.zeros_like(x[:, :, :segment_size])
    for i in range(x.size(0)):
        idx_str = ids_str[i]
        idx_end = idx_str + segment_size
        ret[i] = x[i, :, idx_str:idx_end]
    return ret
```

Sources: [openvoice/commons.py:48-64]()

## Audio Processing Pipeline

The complete audio processing pipeline in OpenVoice involves several transformations between the raw audio domain and the spectral domain:

```mermaid
flowchart TD
    A["Input Audio Wave"] --> B["Spectrogram\nGeneration"]
    B --> C["Mel-scale\nConversion"]
    C --> D["Spectral\nNormalization"]
    
    E["Voice Cloning\nModels"] --> F["Spectral\nDenormalization"]
    F --> G["Vocoder\nConversion"]
    G --> H["Output Audio Wave"]
    
    subgraph "Forward Processing"
    A
    B["spectrogram_torch()"]
    C["spec_to_mel_torch()"]
    D["spectral_normalize_torch()"]
    end
    
    subgraph "Inverse Processing"
    F["spectral_de_normalize_torch()"]
    G
    H
    end
```

The audio processing functions in OpenVoice enable seamless conversion between different audio representations, allowing the voice cloning and synthesis components to operate on the most appropriate representation for each task.

Sources: [openvoice/mel_processing.py:1-183](), [openvoice/commons.py:1-161]()

## Constants and Settings

OpenVoice uses predefined constants for audio processing:

| Constant | Value | Description |
|----------|-------|-------------|
| `MAX_WAV_VALUE` | 32768.0 | Maximum value for 16-bit audio samples |

When using these audio processing functions, it's important to maintain consistent parameters (sampling rate, FFT size, etc.) throughout the processing pipeline to ensure proper conversion between different representations.

Sources: [openvoice/mel_processing.py:5]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/QA.md](docs/QA.md)
- [docs/USAGE.md](docs/USAGE.md)
- [resources/tts-guide.png](resources/tts-guide.png)
- [resources/voice-clone-guide.png](resources/voice-clone-guide.png)

</details>



This document addresses common issues, questions, and solutions when using OpenVoice. It covers installation problems, voice quality concerns, language support challenges, and general technical issues. For detailed usage instructions, refer to the [Usage Guide](#4) and its subsections. For API details, see the [API Reference](#5).

## 1. General Issues

### 1.1 Technology vs. Product Expectations

OpenVoice is designed as a versatile voice cloning technology primarily intended for researchers and developers, not as a consumer-ready product. Understanding this distinction helps set appropriate expectations.

```mermaid
graph TD
    A["OpenVoice Technology Scope"] --> B["What OpenVoice IS"]
    A --> C["What OpenVoice IS NOT"]
    
    B --> D["State-of-the-art open voice cloning technology"]
    B --> E["Framework for developers and researchers"]
    B --> F["Tone color cloning capability"]
    
    C --> G["Ready-to-use perfect product"]
    C --> H["Accent/emotion cloning system"]
    C --> I["Guaranteed to work on all voices"]
```

Sources: [docs/QA.md:3-9]()

### 1.2 Voice Cloning Limitations

One of the most common misconceptions is about what aspects of a voice OpenVoice actually clones.

- **Clones**: Tone color (timbre) of the reference voice
- **Does Not Clone**: Accent, speaking style, or emotional characteristics
- **Controls Via Base Speaker**: Accent, speaking style, and prosody come from the base speaker model

Sources: [docs/QA.md:13-15]()

## 2. Installation Issues

### 2.1 Common Installation Errors

```mermaid
flowchart TD
    A["Installation Error"] --> B{"Error Type"}
    B -->|"Missing Dependencies"| C["Install required packages<br>pip install -e ."]
    B -->|"Checkpoint Issues"| D["Download & extract checkpoints<br>to correct folder"]
    B -->|"Silero Download Failure"| E["Manual download and<br>placement in cache"]
    B -->|"Platform-specific"| F["See platform guides"]
    
    F --> G["Linux: see USAGE.md"]
    F --> H["Windows: community guide"]
    F --> I["Docker: community guide"]
```

Sources: [docs/USAGE.md:35-83](), [docs/QA.md:33-39]()

### 2.2 Silero VAD Download Issues

When OpenVoice fails to download Silero VAD (Voice Activity Detection) models automatically:

1. The error typically occurs in the `get_vad_segments` function in `se_extractor.py`
2. Manual fix: Download the ZIP file from "https://github.com/snakers4/silero-vad/zipball/master"
3. Extract to your cache directory (typically `~/.cache/torch/hub/snakers4_silero-vad_master`)

Sources: [docs/QA.md:33-39]()

### 2.3 Platform-Specific Installation

| Platform | Installation Guide | Contributor |
|----------|-------------------|-------------|
| Linux | Official: Follow instructions in [Installation and Setup](#2) | OpenVoice Team |
| Windows | Community guide by @Alienpups | Community |
| Docker | Community guide by @StevenJSCF | Community |

Sources: [docs/USAGE.md:74-83]()

## 3. Voice Quality Issues

### 3.1 Poor Audio Quality Troubleshooting

If you encounter poor quality in generated audio, check these common causes:

```mermaid
flowchart TD
    A["Poor Audio Quality"] --> B{"Possible Causes"}
    B --> C["Noisy Reference Audio"]
    B --> D["Reference Audio Too Short"]
    B --> E["Multiple Speakers in Reference"]
    B --> F["Long Blank Sections"]
    B --> G["Cached Processing Issues"]
    
    C --> C1["Solution: Use clean reference audio"]
    D --> D1["Solution: Use longer audio samples"]
    E --> E1["Solution: Ensure single speaker"] 
    F --> F1["Solution: Trim silence"]
    G --> G1["Solution: Delete 'processed' folder"]
```

Sources: [docs/QA.md:18-24]()

### 3.2 Voice Style Mismatches

A common complaint is that the generated voice doesn't match the accent or emotion of the reference speaker. This is by design:

1. OpenVoice only clones the **tone color** (timbre) of the reference speaker
2. Accent and emotion come from the base speaker TTS model
3. To change accent/emotion, you need to use a different base speaker model

The separation between tone color and speaking style is a fundamental design choice in OpenVoice's architecture.

Sources: [docs/QA.md:13-15]()

### 3.3 Finding Quality Reference Audio

For best results, use high-quality reference audio with these characteristics:
- Clean recording without background noise
- Single speaker
- At least 10 seconds in length
- Minimal silence/pauses
- Clear pronunciation

The project documentation suggests some sources for high-quality reference speech samples at https://aiartes.com/voiceai.

Sources: [docs/QA.md:20]()

## 4. Language Support Challenges

### 4.1 Using Unsupported Languages

OpenVoice's extensibility for language support works as follows:

```mermaid
graph TD
    A["Language Support Architecture"] --> B["Supported Languages"]
    A --> C["Adding New Languages"]
    
    B --> D["Native Support"]
    B --> E["Cross-lingual Approach"]
    
    D --> F["English, Spanish, French"]
    D --> G["Chinese, Japanese, Korean"]
    
    C --> H["Need base speaker model<br>in target language"]
    C --> I["Tone color converter<br>works across languages"]
    
    E --> J["Use OpenAI TTS as base<br>for unsupported languages"]
    E --> K["See demo_part2.ipynb<br>for cross-lingual usage"]
```

Sources: [docs/QA.md:27-30](), [docs/USAGE.md:58-71]()

### 4.2 Language Support Implementation

OpenVoice offers two approaches for language support:

1. **Native Support** (OpenVoice V2 with MeloTTS):
   - English, Spanish, French, Chinese, Japanese, Korean
   - Provides best quality for these languages
   - Uses dedicated models for each language

2. **Cross-lingual Voice Cloning**:
   - Works with any language if you have a base speaker model
   - Can use OpenAI TTS as base speaker for unsupported languages
   - Demonstrated in `demo_part2.ipynb`

Sources: [docs/USAGE.md:57-71](), [docs/QA.md:27-30]()

## 5. Technical Troubleshooting

### 5.1 System Component Issues

```mermaid
flowchart TD
    A["Technical Issues"] --> B{"Component with Issue"}
    
    B --> C["BaseSpeakerTTS"]
    B --> D["SE Extractor"]
    B --> E["ToneColorConverter"]
    
    C --> C1["Text processing failures"]
    C --> C2["Audio generation issues"]
    
    D --> D1["Speaker embedding extraction errors"]
    D --> D2["Reference audio processing problems"]
    
    E --> E1["Voice conversion failures"]
    E --> E2["Quality degradation issues"]
    
    C1 --> F["Check text input format"]
    C2 --> G["Verify checkpoints are loaded"]
    D1 --> H["Ensure reference audio is valid"]
    D2 --> I["Check VAD segmentation"]
    E1 --> J["Verify both embeddings exist"]
    E2 --> K["Check audio sample rates match"]
```

The diagram above shows the main components that might experience issues and common solutions for each.

### 5.2 Checkpoint and Model Issues

Common checkpoint-related problems:

| Issue | Solution |
|-------|----------|
| Missing checkpoints | Download from correct source ([V1](https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_1226.zip) or [V2](https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_v2_0417.zip)) |
| Wrong checkpoint location | Extract to `checkpoints` folder for V1 or `checkpoints_v2` for V2 |
| Version mismatch | Ensure you're using the right checkpoint for your OpenVoice version |
| Corrupted downloads | Verify file integrity and re-download if necessary |

Sources: [docs/USAGE.md:49-71]()

### 5.3 Integration with Other Systems

When integrating OpenVoice with other systems:

1. **MeloTTS Integration** (for V2):
   - Follow the installation instructions: `pip install git+https://github.com/myshell-ai/MeloTTS.git`
   - For Japanese support: `python -m unidic download`
   - See `demo_part3.ipynb` for example usage

2. **OpenAI TTS Integration** (for cross-lingual use):
   - Follow the examples in `demo_part2.ipynb`
   - Ensure API keys are properly configured

Sources: [docs/USAGE.md:65-71]()

## 6. Optimizing Results

### 6.1 Best Practices for Voice Cloning

For best results with OpenVoice:

1. **Reference Audio**:
   - Use high-quality, clean recordings
   - Ensure 10+ seconds of speech without long pauses
   - Single speaker only
   - Clear pronunciation

2. **Base Speaker Selection**:
   - Match the desired accent and speaking style
   - For cross-lingual use, ensure base speaker model quality in target language

3. **System Configuration**:
   - Use appropriate checkpoints (V1 vs V2)
   - For multilingual support, use OpenVoice V2 with MeloTTS

Sources: [docs/QA.md:18-24](), [docs/USAGE.md:62-71]()

### 6.2 Improving Processing Speed

If experiencing slow processing:

1. Use GPU acceleration if available
2. Process shorter text segments
3. Clear the `processed` folder between runs with different reference audio using the same filename
4. Use V2 which generally has better performance

### 6.3 Experimental Features and Limitations

Understanding the limitations and experimental nature of OpenVoice:

- As an open research technology, perfect results aren't guaranteed for all voices
- Base speaker quality significantly impacts output quality
- The system is designed for researchers and developers to build upon
- Future improvements are expected as the community contributes

Sources: [docs/QA.md:3-9]()

## 7. Getting Additional Help

If your issue isn't covered in this document:

1. Check the demo notebooks (`demo_part1.ipynb`, `demo_part2.ipynb`, `demo_part3.ipynb`) for examples
2. Examine the OpenVoice paper for technical details: https://arxiv.org/pdf/2312.01479.pdf
3. Try the minimal demos available through:
   - MyShell platform
   - Hugging Face spaces
4. For developers, review the source code on GitHub

Sources: [docs/USAGE.md:25-33](), [docs/QA.md:15]()

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms for OpenVoice, proper citation guidelines for academic and research use, and acknowledgment of the contributors and projects that helped make OpenVoice possible. For information about usage instructions, please refer to [Usage Guide](#4).

## License Terms

OpenVoice (both V1 and V2) is released under the MIT License, owned by MyShell.ai. As of April 2024, both versions are free for commercial and research use.

```mermaid
graph TD
    OpenVoice["OpenVoice Repository"] --> MITLicense["MIT License"]
    MITLicense --> Permissions["Permissions"]
    Permissions --> CommercialUse["Commercial Use"]
    Permissions --> ResearchUse["Research Use"]
    Permissions --> Modification["Code Modification"]
    Permissions --> Distribution["Software Distribution"]
    Permissions --> PrivateUse["Private Use"]
    Permissions --> Sublicense["Sublicensing"]
    
    MITLicense --> Conditions["Conditions"]
    Conditions --> CopyrightNotice["Include Copyright Notice"]
    Conditions --> NoWarranty["No Warranty/Liability"]
```

Sources: [README.md:35-36](), [README.md:66-67](), [LICENSE:1-7]()

### MIT License Details

The MIT License grants users extensive rights to use, modify, and distribute the software, subject to minimal conditions:

| Permission | Description |
|------------|-------------|
| Commercial Use | You may use the software for commercial applications |
| Modification | You may modify the source code |
| Distribution | You may distribute original or modified versions |
| Private Use | You may use the software for private projects |
| Sublicensing | You may incorporate the software into your own licensed products |

**Required Conditions:**
- The original copyright notice and permission notice must be included in all copies or substantial portions of the software
- The software is provided "as is" without warranty of any kind

The full license text can be found in the [LICENSE]() file at the root of the repository.

Sources: [LICENSE:1-7]()

## Citation Information

If you use OpenVoice in academic research or publications, please cite the following paper:

```
@article{qin2023openvoice,
  title={OpenVoice: Versatile Instant Voice Cloning},
  author={Qin, Zengyi and Zhao, Wenliang and Yu, Xumin and Sun, Xin},
  journal={arXiv preprint arXiv:2312.01479},
  year={2023}
}
```

```mermaid
flowchart LR
    YourProject["Your Project/Paper"] --> UsesOpenVoice["Uses OpenVoice"]
    UsesOpenVoice --> LicenseCompliance["MIT License Compliance"]
    LicenseCompliance --> IncludeCopyright["Include Copyright Notice"]
    
    UsesOpenVoice --> AcademicCitation["Academic Citation"]
    AcademicCitation --> CiteOpenVoicePaper["Cite: Qin et al. 2023"]
    AcademicCitation --> CiteRepository["Reference: myshell-ai/OpenVoice"]
    
    UsesOpenVoice --> GoodPractice["Good Practice"]
    GoodPractice --> AcknowledgeFoundations["Acknowledge Foundation Projects"]
```

Sources: [README.md:56-64]()

## Attribution and Acknowledgments

OpenVoice implementation is based on several open-source projects that should be acknowledged when using or extending the codebase:

```mermaid
graph TD
    OpenVoice["myshell-ai/OpenVoice"] --> BasedOn["Implementation Based On"]
    
    BasedOn --> TTSProject["coqui-ai/TTS"]
    BasedOn --> VITSProject["jaywalnut310/vits"]
    BasedOn --> VITS2Project["daniilrobnikov/vits2"]
    
    OpenVoice --> Components["Key Components"]
    Components --> BaseSpeakerTTS["BaseSpeakerTTS"]
    Components --> ToneColorConverter["ToneColorConverter"]
    Components --> SEExtractor["SE Extractor"]
    
    BaseSpeakerTTS --> TechFromTTS["Leverages TTS/VITS technology"]
    ToneColorConverter --> TechFromVITS["Adapts VITS architecture"]
    SEExtractor --> TechFromVITS2["Incorporates VITS2 techniques"]
```

Sources: [README.md:69-70]()

## Main Contributors

The following individuals are the main contributors to the OpenVoice project:

| Contributor | Affiliation |
|-------------|-------------|
| Zengyi Qin | MIT |
| Wenliang Zhao | Tsinghua University |
| Xumin Yu | Tsinghua University |
| Ethan Sun | MyShell |

Sources: [README.md:42-48]()

## Responsible Use Guidelines

While OpenVoice is free for commercial use under the MIT License, we recommend the following responsible use practices:

1. **Transparency**: When using OpenVoice for voice cloning, clearly disclose that the voice is AI-generated
2. **Consent**: Obtain permission before cloning someone's voice for public or commercial purposes
3. **Watermarking**: Consider using audio watermarking for AI-generated voice content
4. **Anti-Misuse**: Do not use the technology for impersonation, fraud, or deception

## Commercial Applications

OpenVoice has been powering the instant voice cloning capability of [myshell.ai](https://app.myshell.ai/explore) since May 2023. The software has been used tens of millions of times by users worldwide.

As of April 2024, both OpenVoice V1 and V2 can be freely used in commercial applications under the terms of the MIT License.

Sources: [README.md:35-36](), [README.md:40-41]()

## License History

- **April 2024**: Both OpenVoice V1 and V2 released under MIT License, free for commercial use
- **Prior to April 2024**: Different licensing terms may have applied (refer to version history in repository for details)

Sources: [README.md:35-36]()

## Related Open-Source Projects

When using OpenVoice, it's good practice to also acknowledge the foundational projects that it builds upon:

| Project | Repository | Contribution to OpenVoice |
|---------|------------|---------------------------|
| TTS | [coqui-ai/TTS](https://github.com/coqui-ai/TTS) | Core text-to-speech functionality |
| VITS | [jaywalnut310/vits](https://github.com/jaywalnut310/vits) | Voice conversion architecture |
| VITS2 | [daniilrobnikov/vits2](https://github.com/daniilrobnikov/vits2) | Enhanced voice synthesis techniques |

Sources: [README.md:69-70]()