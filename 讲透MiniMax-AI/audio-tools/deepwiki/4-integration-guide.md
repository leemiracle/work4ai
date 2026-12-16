<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/audio-tools · page 4 Integration Guide · fetched 2026-12-14 -->

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide explains how to effectively integrate the Audio Tools libraries (korean_romanizer and num2words) into text-to-audio systems. These specialized text preprocessing components help improve pronunciation, linguistic accuracy, and natural speech patterns in text-to-audio applications.

For detailed information about each specific library, refer to [Korean Romanizer](#2) and [Num2words](#3).

## Overview of Audio Tools in Text-to-Audio Systems

The Audio Tools repository provides essential text preprocessing components for high-quality text-to-audio conversion:

1. **korean_romanizer**: Converts Korean text into romanized form to ensure consistent pronunciation in speech synthesis
2. **num2words**: Transforms numerical values into their word equivalents for natural-sounding speech

These components have been specifically optimized for robustness and performance in text-to-audio applications, addressing common issues like edge cases and error handling.

### Text Preprocessing Pipeline

```mermaid
graph LR
    Input["Raw Text Input"] --> TextAnalysis["Text Analysis"]
    
    TextAnalysis --> KoreanText["Korean Text Detection"]
    TextAnalysis --> NumberText["Numerical Text Detection"]
    
    KoreanText --> KR["korean_romanizer.Romanizer"]
    NumberText --> N2W["num2words.num2words()"]
    
    KR --> Romanized["Romanized Korean Text"]
    N2W --> WordNumbers["Numbers as Words"]
    
    Romanized --> ProcessedText["Processed Text"]
    WordNumbers --> ProcessedText
    
    ProcessedText --> TTS["Text-to-Speech Engine"]
    TTS --> Audio["Audio Output"]
```

Sources: [README.md:1-12]()

## Setting Up the Libraries

### Directory Structure

The recommended setup is to place the required library folders (`korean_romanizer` and/or `num2words`) directly in your project:

```
project_root/
├── your_module/
├── korean_romanizer/
├── num2words/
└── your_main_script.py
```

### Basic Import Statements

Following the patterns from the README:

```python
# For korean_romanizer
from path.to.korean_romanizer.romanizer import Romanizer
r = Romanizer("안녕하세요")
r.romanize() 

# For num2words
from path.to.num2words import num2words
num2words(42)
```

Sources: [README.md:13-26]()

## Integration Patterns

### Basic Integration Flow

When integrating these libraries into your text-to-audio pipeline, the typical flow is as follows:

```mermaid
graph TD
    Input["Raw Text Input"] --> TextPrep["Text Preprocessing"]
    TextPrep --> AudioGen["Audio Generation"]
    AudioGen --> Output["Audio Output"]
    
    subgraph "Audio Tools Components"
        KR["korean_romanizer.Romanizer"]
        N2W["num2words.num2words()"]
    end
    
    TextPrep --> KR
    TextPrep --> N2W
    KR --> TextPrep
    N2W --> TextPrep
```

The diagram shows that Audio Tools components operate during the text preprocessing phase, which occurs before audio generation.

Sources: [README.md:3-4]()

### Robust Integration Pattern

For production systems, implement error handling to ensure robustness:

```mermaid
graph TD
    Input["Text Input"] --> Preprocess["Preprocess Text"]
    
    Preprocess --> CheckKorean{"Contains Korean?"}
    Preprocess --> CheckNumbers{"Contains Numbers?"}
    
    CheckKorean -->|"Yes"| TryKR["Try korean_romanizer"]
    CheckNumbers -->|"Yes"| TryN2W["Try num2words"]
    
    TryKR --> KRSuccess{"Success?"}
    TryN2W --> N2WSuccess{"Success?"}
    
    KRSuccess -->|"Yes"| KROutput["Romanized Output"]
    KRSuccess -->|"No"| KRFallback["Fallback: Original Text"]
    
    N2WSuccess -->|"Yes"| N2WOutput["Word Form Output"]
    N2WSuccess -->|"No"| N2WFallback["Fallback: Original Numbers"]
    
    KROutput --> Merge["Merge Processed Text"]
    KRFallback --> Merge
    N2WOutput --> Merge
    N2WFallback --> Merge
    
    Merge --> TTS["Text-to-Speech Processing"]
```

Sources: [README.md:11]()

## Integration Considerations

### Error Handling

The Audio Tools libraries have been enhanced with improved error handling. Key robustness features include:

| Feature | Description |
|---------|-------------|
| Graceful failure | Falls back to original input when processing fails |
| Edge case handling | Properly handles unusual inputs and corner cases |
| Exception management | Structured exception hierarchy for better error diagnosis |

For production systems, always implement try-except blocks when calling these libraries.

Sources: [README.md:11]()

### Performance Considerations

These libraries have been optimized for both training and inference scenarios:

#### Training Pipeline
- Process and cache text data before training begins
- Use batch processing for large datasets
- Consider parallel processing where appropriate

#### Inference Pipeline
- Implement caching for frequently used patterns
- Use lazy loading for less commonly used language modules
- Reuse instances of `Romanizer` when processing multiple texts

Sources: [README.md:3]()

## Language-Specific Considerations

### Korean Text

When processing Korean text:
- Use `Romanizer` for consistent romanization of Korean characters
- Apply before text-to-speech processing for better pronunciation
- Handle mixed-script text (Korean with English, numbers, etc.) appropriately

### Numerical Text

When processing numbers:
- Use `num2words` to convert digits to their word equivalents
- Specify the appropriate language for conversion
- Consider different number formats (cardinals, ordinals, currency, etc.)

```mermaid
classDiagram
    class TextProcessor {
        +process_text(text: str): str
    }
    
    class KoreanHandler {
        +detect_korean(text: str): bool
        +romanize(text: str): str
    }
    
    class NumberHandler {
        +detect_numbers(text: str): bool
        +convert_to_words(number: int, lang: str): str
    }
    
    class Romanizer {
        +text: str
        +romanize(): str
    }
    
    class num2words {
        +convert(number: int, lang: str, to: str): str
    }
    
    TextProcessor --> KoreanHandler: uses
    TextProcessor --> NumberHandler: uses
    KoreanHandler --> Romanizer: uses
    NumberHandler --> num2words: uses
```

Sources: [README.md:18-26]()

## Integration Use Cases

### Basic Text Preprocessing

- Single-language text preprocessing
- Simple number-to-word conversion
- Korean romanization for improved pronunciation

### Advanced Use Cases

- Mixed-language text processing
- Handling specialized number formats (dates, currencies, etc.)
- Integration with other text preprocessing steps

## Error Recovery Strategy

When integrating these libraries, implement a robust error recovery strategy:

| Error Type | Recovery Strategy |
|------------|-------------------|
| Romanization failure | Fall back to original Korean text |
| Number conversion failure | Keep original numerical format |
| Language detection issues | Use default processing path |
| Unsupported languages | Skip processing for that language |

Sources: [README.md:11]()

## Summary

This guide has covered the integration of Audio Tools libraries (korean_romanizer and num2words) into text-to-audio systems, focusing on:

1. Setting up the libraries in your project
2. Basic and robust integration patterns
3. Error handling and recovery strategies
4. Performance considerations for training and inference

These libraries are specifically optimized for text-to-audio applications, with improvements in robustness, error handling, and overall stability to ensure reliable performance in various scenarios.

For detailed information about each library and their internal components, refer to:
- [Korean Romanizer](#2)
- [Num2words](#3)

Sources: [README.md:3-11]()

---

