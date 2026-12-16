<!-- source: DeepWiki mcp.deepwiki.com · repo myshell-ai/OpenVoice · page 1 Overview · fetched 2026-11-19 -->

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

