<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/audio-tools · page 2 Korean Romanizer · fetched 2026-12-14 -->

# Korean Romanizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [korean_romanizer/__init__.py](korean_romanizer/__init__.py)

</details>



## Purpose and Scope

The Korean Romanizer is a library for converting Korean text (Hangul) into its Romanized equivalent using standard romanization rules. This component is optimized for use in text-to-audio training and inference processes to improve performance when handling Korean text. It provides a reliable way to convert Korean characters into Latin alphabet representations that approximate their pronunciation.

For details on the architecture and implementation, see [Korean Romanizer Architecture](#2.1). For usage examples and integration patterns, see [Korean Romanizer Usage Guide](#2.5).

## System Overview

The Korean Romanizer is one of two main components in the Audio Tools repository, alongside the [Num2words](#3) library. It provides text preprocessing capabilities specifically for Korean language content, enabling proper pronunciation in text-to-audio applications.

```mermaid
flowchart TD
    subgraph "Korean Romanizer System"
        Input["Korean Text Input"] --> Syllable["Syllable\nDecomposition"]
        Syllable --> Pronouncer["Pronunciation\nRules Application"]
        Pronouncer --> Romanizer["Roman Character\nConversion"]
        Romanizer --> Output["Romanized Output"]
    end
```

Sources: [korean_romanizer/__init__.py](), [README.md:17-23]()

## Components

The Korean Romanizer consists of three primary classes that work together to perform the romanization process:

```mermaid
classDiagram
    class Syllable {
        +char
        +initial
        +medial
        +final
        +separate_syllable()
        +construct_syllable()
        +is_hangul()
        +final_to_initial()
    }
    
    class Pronouncer {
        +text
        +_syllables
        +pronounced
        +final_substitute()
    }
    
    class Romanizer {
        +text
        +romanize()
    }
    
    Romanizer --> Pronouncer: uses
    Pronouncer --> Syllable: uses
    Romanizer --> Syllable: uses
```

Sources: [korean_romanizer/__init__.py:1-3]()

### Syllable

The Syllable class handles the decomposition of Korean characters into their constituent parts (initial, medial, and final components). It provides methods for separating and constructing syllables, checking if characters are Hangul, and converting final consonants to initial consonants when needed.

### Pronouncer

The Pronouncer class applies Korean pronunciation rules to the decomposed syllables. It handles various phonological transformations that occur in spoken Korean, ensuring that the romanization accurately reflects how the text would be pronounced rather than just transliterating the written form.

### Romanizer

The Romanizer class is the main interface for users. It takes Korean text as input and coordinates the process of syllable decomposition, pronunciation rule application, and conversion to Roman characters to produce the final romanized output.

## Processing Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        KoreanText["Korean Text\n(안녕하세요)"]
    end
    
    subgraph "Internal Processing"
        direction TB
        Decomposition["Syllable Decomposition\n(ㅇㅏㄴ ㄴㅕㅇ ㅎㅏ ㅅㅔ ㅇㅛ)"]
        PronunciationRules["Apply Pronunciation Rules\n(handle sound changes)"]
        RomanConversion["Convert to Roman Characters\n(using romanization standard)"]
    end
    
    subgraph "Output"
        RomanizedText["Romanized Text\n(annyeonghaseyo)"]
    end
    
    KoreanText --> Decomposition
    Decomposition --> PronunciationRules
    PronunciationRules --> RomanConversion
    RomanConversion --> RomanizedText
```

Sources: [README.md:17-23]()

## Basic Usage

The Korean Romanizer is designed to be simple to use. Here's a basic example of how to romanize Korean text:

```python
from path.to.korean_romanizer.romanizer import Romanizer

# Create a Romanizer instance with Korean text
r = Romanizer("안녕하세요")

# Perform romanization
romanized_text = r.romanize()
# Result: "annyeonghaseyo"
```

Sources: [README.md:17-23]()

## Integration with Text-to-Audio Systems

The Korean Romanizer is particularly valuable in text-to-audio applications where proper pronunciation of Korean text is required. It serves as a preprocessing step that converts Korean characters into a form that text-to-audio systems can more easily process.

```mermaid
flowchart TD
    subgraph "Text Processing Pipeline"
        KoreanText["Korean Text Input"] --> KoreanRomanizer["Korean Romanizer"]
        KoreanRomanizer --> RomanizedText["Romanized Text"]
        RomanizedText --> TextToAudio["Text-to-Audio System"]
        TextToAudio --> AudioOutput["Audio Output"]
    end
    
    subgraph "Korean Romanizer Internal Flow"
        SyllableClass["Syllable Class"] --> PronouncerClass["Pronouncer Class"]
        PronouncerClass --> RomanizerClass["Romanizer Class"]
    end
    
    KoreanRomanizer -.-> SyllableClass
```

Sources: [README.md:3](), [korean_romanizer/__init__.py:1-3]()

## System Modifications

The Korean Romanizer in this repository is adapted from the open-source [korean-romanizer](https://github.com/osori/korean-romanizer) library. Modifications have been made to enhance its robustness, with a focus on:

1. Improved error handling
2. Better support for edge cases
3. Enhanced overall stability

These improvements ensure reliable performance in various scenarios, particularly in the context of text-to-audio applications where consistent and accurate romanization is critical.

For more information about the specific robustness improvements made to the library, see [Robustness Improvements](#4.2).

Sources: [README.md:5-11]()

---

