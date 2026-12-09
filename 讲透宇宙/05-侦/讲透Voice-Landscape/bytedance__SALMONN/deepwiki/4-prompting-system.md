<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/SALMONN · page 4 Prompting System · fetched 2026-12-09 -->

# Prompting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/test_prompt.json](prompts/test_prompt.json)
- [prompts/train_prompt.json](prompts/train_prompt.json)
- [quality_assessment/prompts/test_prompts.json](quality_assessment/prompts/test_prompts.json)
- [quality_assessment/prompts/train_prompts.json](quality_assessment/prompts/train_prompts.json)

</details>



This document details the prompting system used in SALMONN (Speech Audio Language Music Open Neural Network) to guide the model's responses for various audio and speech-related tasks. The prompting system defines standardized templates that structure how inputs are presented to the model and how outputs should be formatted.

## Purpose and Overview

The SALMONN prompting system serves as the interface between users and the multimodal model, enabling interaction with audio, speech, and music content. It provides specialized task-specific instructions that direct the model to perform operations like transcription, translation, emotion recognition, and audio description.

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

## Prompt Structure

All prompts in SALMONN follow a consistent structure that encapsulates audio content within special tags and provides instructions for processing that content.

### Basic Structure

```
<Speech><SpeechHere></Speech> [Instruction text]
```

- `<Speech><SpeechHere></Speech>`: Special tags that mark where audio content will be injected
- `[Instruction text]`: Task-specific instructions directing the model's response

In some cases, prompts include formatting placeholders (`{}`) that can be populated with additional context or questions at runtime.

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

## Prompt Organization

The prompting system organizes prompts into separate files based on their purpose:

```mermaid
graph TD
    subgraph "Prompt Organization"
        A["Prompt System"]
        B["Core Prompts"]
        C["Quality Assessment Prompts"]
        
        A --> B
        A --> C
        
        B1["test_prompt.json"]
        B2["train_prompt.json"]
        
        C1["test_prompts.json"]
        C2["train_prompts.json"]
        
        B --> B1
        B --> B2
        
        C --> C1
        C --> C2
    end
```

**Prompt Organization Diagram**

Sources: [prompts/test_prompt.json](), [prompts/train_prompt.json](), [quality_assessment/prompts/test_prompts.json](), [quality_assessment/prompts/train_prompts.json]()

## Task-Specific Prompts

SALMONN supports a wide range of audio and speech-related tasks through specialized prompts. The table below summarizes the main task categories:

| Task Category | Description | Example Prompt Key |
|---------------|-------------|-------------------|
| Speech Recognition | Transcribing speech to text | `asr` |
| Translation | Converting speech from one language to another | `translation_ec` |
| Audio Description | Describing audio content | `audiocaption` |
| Question Answering | Answering questions about audio content | `QA` |
| Emotion Recognition | Identifying emotions in speech | `emotion_recognition` |
| Music Analysis | Describing music content | `music_description` |
| Speaker Verification | Determining if speakers are the same | `speaker_verification` |
| Speech Separation | Distinguishing multiple speakers | `speech_separation` |
| Phonetic Recognition | Transcribing phonetic content | `phone_recognition` |

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

### Speech Recognition Prompts

For speech recognition (ASR), multiple prompt variants are provided to handle different languages and contexts:

```mermaid
graph LR
    subgraph "ASR Prompt Variants"
        ASR["Speech Recognition\n(ASR)"]
        EN["English ASR\n(asr)"]
        ZH["Chinese ASR\n(asr_zh)"]
        DE["German ASR\n(asr_de)"]
        KW["Keywords\n(keywords)"]
        SPK["Speaker Diarization\n(speaker_diarization_asr)"]
        
        ASR --> EN
        ASR --> ZH
        ASR --> DE
        ASR --> KW
        ASR --> SPK
    end
```

**ASR Prompt Variants Diagram**

Sources: [prompts/test_prompt.json:2-4](), [prompts/train_prompt.json:2-43](), [prompts/test_prompt.json:25-26]()

### Multilingual Support

The prompting system includes support for multiple languages:

| Language | Prompt Keys | Example |
|----------|-------------|---------|
| English | `asr` | "Recognize the speech and give me the transcription." |
| Chinese | `asr_zh` | "请将语音中的内容写下来。" |
| German | `asr_de` | "Hören Sie sich die Rede an und schreiben Sie ihren Inhalt auf." |

Additionally, translation prompts support various language pairs:
- English to Chinese (`translation_ec`)
- English to Japanese (`translation_en2ja`)
- English to German (`translation_en2de`)

Sources: [prompts/test_prompt.json:2-5](), [prompts/test_prompt.json:22-23](), [prompts/train_prompt.json:2-43](), [prompts/train_prompt.json:44-58]()

## Quality Assessment Prompts

The system includes specialized prompts for quality assessment of speech and audio:

```mermaid
graph TD
    subgraph "Quality Assessment Prompts"
        QA["Quality Assessment"]
        MOS["MOS Evaluation"]
        SPK["Speaker Similarity"]
        AB["A/B Testing"]
        
        QA --> MOS
        QA --> SPK
        QA --> AB
        
        MOS1["General MOS\n(mos_evaluation_description)"]
        MOS2["Score-only MOS\n(mos_evaluation_onlyscore)"]
        MOS3["NISQA Standard\n(mos_evaluation_onlyscore_nisqa)"]
        MOS4["SOMOS Standard\n(mos_evaluation_onlyscore_somos)"]
        MOS5["BVCC Standard\n(mos_evaluation_onlyscore_bvcc)"]
        
        MOS --> MOS1
        MOS --> MOS2
        MOS --> MOS3
        MOS --> MOS4
        MOS --> MOS5
    end
```

**Quality Assessment Prompts Diagram**

These prompts are designed for structured evaluation according to specific standards:
- General quality assessment
- Mean Opinion Score (MOS) evaluation
- Speaker similarity evaluation
- A/B testing between different speech samples
- Standard-specific evaluation (NISQA, SOMOS, BVCC)

Sources: [quality_assessment/prompts/test_prompts.json:1-9](), [quality_assessment/prompts/train_prompts.json:1-36]()

## Integration with Model Inference

During inference, the prompting system integrates with the model as follows:

```mermaid
flowchart LR
    subgraph "Prompt Processing Flow"
        A["User Input\nAudio + Task"]
        B["Prompt Selection"]
        C["Prompt Template"]
        D["Audio Embedding"]
        E["Complete Prompt\nwith Audio"]
        F["SALMONN Model"]
        G["Generated Response"]
        
        A --> B
        B --> C
        A --> D
        C --> E
        D --> E
        E --> F
        F --> G
    end
```

**Prompt Processing Flow Diagram**

1. User selects a task and provides audio input
2. System selects the appropriate prompt template based on the task
3. Audio is embedded and inserted into the `<SpeechHere>` tag
4. Complete prompt is sent to the SALMONN model
5. Model generates a response according to the prompt instruction

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

## Training vs. Testing Prompts

The system maintains separate sets of prompts for training and testing:

1. **Training Prompts**: Located in `train_prompt.json`, these provide multiple variations of instructions for each task to improve model robustness.

2. **Testing Prompts**: Located in `test_prompt.json`, these provide standardized instructions for consistent evaluation.

For example, the ASR task has 15 prompt variations for training but only one definitive version for testing.

Sources: [prompts/test_prompt.json:2](), [prompts/train_prompt.json:2-18]()

## Extending the Prompting System

To add new tasks or languages to the prompting system:

1. Add new prompt keys and templates to the appropriate JSON files
2. Follow the established format with `<Speech><SpeechHere></Speech>` tags
3. For training prompts, create multiple variations of instructions for better generalization
4. For multilingual support, add appropriate language versions

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

## Relationship to Other Components

The prompting system works in conjunction with other SALMONN components:

```mermaid
graph TD
    subgraph "SALMONN System Components"
        A["SALMONN Model"]
        B["Configuration System"]
        C["Prompting System"]
        D["Web Demo Interface"]
        E["CLI Interface"]
        F["Quality Assessment"]
        
        C -->|"Provides task instructions"| A
        B -->|"Controls model parameters"| A
        A -->|"Generates responses"| D
        A -->|"Generates responses"| E
        C -->|"Provides evaluation templates"| F
        F -->|"Assesses model outputs"| A
    end
```

**SALMONN System Components Diagram**

The prompting system provides the templates that guide the model's behavior, while the Configuration System (see [Configuration System](#3)) controls model parameters and the Inference Interfaces (see [Inference Interfaces](#5)) handle user interaction.

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132](), [quality_assessment/prompts/test_prompts.json:1-9](), [quality_assessment/prompts/train_prompts.json:1-36]()

---

