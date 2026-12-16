<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/audio-tools · page 3 Num2words · fetched 2026-12-14 -->

# Num2words

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [num2words/__init__.py](num2words/__init__.py)

</details>



## Purpose and Scope

Num2words is a library that converts numerical values into their word representations in multiple languages. This component is a modified version of the open-source [num2words](https://github.com/savoirfairelinux/num2words) library, optimized for robustness and reliability specifically for text-to-audio applications. The library supports various conversion types, including cardinal numbers, ordinals, years, and currency formats across dozens of languages.

For information about the overall system architecture, see [Overview](#1). For integration with text-to-audio systems, see [Integration Guide](#4).

Sources: [README.md:8-11](), [num2words/__init__.py:1-17]()

## Architecture Overview

The Num2words library follows a modular architecture with language-specific implementations derived from common base classes. The following diagram illustrates the main components and their relationships:

```mermaid
flowchart TD
    Client["Client Code"] --> N2W["num2words() function"]
    N2W --> ConverterClasses["CONVERTER_CLASSES registry"]
    ConverterClasses --> LangModules["Language-specific modules"]
    LangModules --> BaseClasses["Base classes (e.g., Num2Word_EU)"]
    
    N2W --> Types["Conversion Types:
                  - cardinal
                  - ordinal
                  - ordinal_num
                  - year
                  - currency"]
```

Sources: [num2words/__init__.py:20-87](), [num2words/__init__.py:89]()

### Main Function

The core functionality is provided through the `num2words()` function, which serves as the primary entry point for the library. This function handles language selection, input validation, and delegation to the appropriate converter.

```mermaid
flowchart LR
    Input["Input"] --> CheckLang["Check Language"]
    CheckLang --> ConvertStr["Convert String\nto Number\n(if necessary)"]
    ConvertStr --> SelectType["Select Conversion Type"]
    SelectType --> CallConverter["Call Converter Method"]
    CallConverter --> Return["Return Result"]
```

Sources: [num2words/__init__.py:92-111]()

## Components and Process Flow

### Converter Registry

The `CONVERTER_CLASSES` dictionary maps language codes to their respective converter class instances. The library supports over 50 languages and dialects, each with its own converter implementation. Some languages have regional variations (e.g., `en_IN` for Indian English, `fr_CH` for Swiss French).

```mermaid
classDiagram
    class num2words {
        +convert(number, lang, to, **kwargs)
    }
    
    class CONVERTER_CLASSES {
        +en: Num2Word_EN
        +fr: Num2Word_FR
        +de: Num2Word_DE
        +ja: Num2Word_JA
        +ko: Num2Word_KO
        +...
    }
    
    class Num2Word_Base {
        +to_cardinal()
        +to_ordinal()
        +to_ordinal_num()
        +to_year()
        +to_currency()
    }
    
    class Num2Word_Language {
        +language-specific implementations
    }
    
    num2words --> CONVERTER_CLASSES: uses
    CONVERTER_CLASSES --> Num2Word_Language: contains
    Num2Word_Base <|-- Num2Word_Language: extends
```

Sources: [num2words/__init__.py:30-87]()

### Conversion Process

The conversion process follows these steps:

1. **Input Validation**: Check if the language is supported
2. **Language Selection**: Select the appropriate converter instance
3. **String to Number**: Convert string inputs to numerical values if necessary
4. **Conversion Type Selection**: Determine the type of conversion (cardinal, ordinal, etc.)
5. **Conversion**: Call the appropriate method on the converter instance
6. **Return Result**: Return the converted text

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant N2W as "num2words()"
    participant Registry as "CONVERTER_CLASSES"
    participant Converter as "Language Converter"
    
    Client->>N2W: num2words(number, lang, to)
    N2W->>N2W: Validate language
    N2W->>Registry: Get converter for language
    Registry-->>N2W: Return converter instance
    N2W->>Converter: Call to_X method
    Converter-->>N2W: Return word representation
    N2W-->>Client: Return result
```

Sources: [num2words/__init__.py:92-111]()

## Supported Languages

The library supports an extensive list of languages and dialects. Here is a subset of the supported languages:

| Language Code | Description |
|--------------|-------------|
| en | English |
| en_IN | Indian English |
| en_NG | Nigerian English |
| fr | French |
| fr_BE | Belgian French |
| fr_CH | Swiss French |
| fr_DZ | Algerian French |
| de | German |
| es | Spanish |
| es_CO | Colombian Spanish |
| ja | Japanese |
| ko | Korean |
| ru | Russian |
| zh | Chinese |

The full list includes over 50 languages and regional variants, covering most major languages around the world.

Sources: [num2words/__init__.py:30-87]()

## Conversion Types

The library supports the following conversion types:

1. **Cardinal** (default): Basic number to words conversion (e.g., "123" → "one hundred twenty-three")
2. **Ordinal**: Converts to ordinal form (e.g., "123" → "one hundred twenty-third")
3. **Ordinal_num**: Adds ordinal suffix to the number (e.g., "123" → "123rd")
4. **Year**: Converts as a year (e.g., "1999" → "nineteen ninety-nine")
5. **Currency**: Converts as an amount of money (e.g., "123.45" → "one hundred twenty-three dollars and forty-five cents")

```mermaid
graph LR
    Input["Input Number"] --> Type["Conversion Type"]
    Type --> Cardinal["Cardinal: 42 → forty-two"]
    Type --> Ordinal["Ordinal: 42 → forty-second"]
    Type --> OrdinalNum["Ordinal_num: 42 → 42nd"]
    Type --> Year["Year: 1999 → nineteen ninety-nine"]
    Type --> Currency["Currency: 42.50 → forty-two dollars and fifty cents"]
```

Sources: [num2words/__init__.py:89]()

## Usage Examples

Using the Num2words library is straightforward:

1. **Basic Usage (Cardinal Numbers)**:
   ```python
   from num2words import num2words
   num2words(42)  # Returns: "forty-two"
   ```

2. **Specifying a Language**:
   ```python
   num2words(42, lang='fr')  # Returns: "quarante-deux"
   num2words(42, lang='ja')  # Returns: "四十二"
   ```

3. **Different Conversion Types**:
   ```python
   num2words(42, to='ordinal')      # Returns: "forty-second"
   num2words(42, to='ordinal_num')  # Returns: "42nd"
   num2words(42, to='year')         # Returns: "forty-two"
   num2words(1999, to='year')       # Returns: "nineteen ninety-nine"
   ```

4. **Currency Conversion**:
   ```python
   num2words(42.75, to='currency')  # Returns: "forty-two dollars and seventy-five cents"
   ```

Sources: [README.md:23-26](), [num2words/__init__.py:92-111]()

## Robustness Improvements

The library has been modified from its original version to enhance robustness for text-to-audio applications. Key improvements include:

1. Better error handling for unsupported languages
2. Automatic fallback to two-letter language codes if the full code is not supported
3. Support for string inputs that need to be converted to numbers first
4. Exception handling for unsupported conversion types

These improvements ensure more reliable performance when processing text for audio generation, avoiding common issues that might disrupt the text-to-audio pipeline.

For more details on robustness improvements across the audio tools, see [Robustness Improvements](#4.2).

Sources: [README.md:10-11](), [num2words/__init__.py:92-111]()

## Integration with Text-to-Audio Systems

Num2words plays a vital role in text preprocessing for text-to-audio applications. By converting numbers to their word forms, it ensures that numerical content is properly vocalized during audio generation. This is particularly important for natural-sounding speech synthesis, as numbers are typically spoken as words rather than individual digits.

```mermaid
graph TD
    subgraph "Text Preprocessing Pipeline"
        Input["Text with Numbers"]
        Detection["Number Detection"]
        Conversion["Num2words Conversion"]
        Integration["Processed Text"]
    end
    
    subgraph "Audio Generation"
        TTS["Text-to-Speech Engine"]
        Audio["Audio Output"]
    end
    
    Input --> Detection
    Detection --> Conversion
    Conversion --> Integration
    Integration --> TTS
    TTS --> Audio
```

Sources: [README.md:3]()

## Conclusion

The Num2words library provides a robust solution for converting numbers to their word representations across numerous languages and formats. Its comprehensive language support and various conversion types make it a valuable tool for text-to-audio applications, ensuring natural-sounding vocalization of numerical content.

---

