# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [README.md](README.md)

</details>



This document provides an overview of the Audio Tools repository, which contains optimized text processing libraries specifically enhanced for text-to-audio training and inference applications. The repository contains modified versions of two open-source libraries designed to improve robustness, error handling, and stability in text-to-audio pipelines.

For detailed information about repository structure, see [Repository Structure](#1.1). For licensing details, see [License Information](#1.2).

## Repository Contents

The Audio Tools repository contains modified versions of the following libraries:

1. **korean_romanizer**: A library for converting Korean text to its romanized form (Hangul to Latin alphabet)
2. **num2words**: A library for converting numerical values into their word representations in multiple languages

Both libraries have been optimized for use in text-to-audio training and inference processes, with significant improvements to error handling, edge case management, and overall stability.

```mermaid
graph TD
    subgraph "audio-tools Repository"
        kr["korean_romanizer/"]
        n2w["num2words/"]
        readme["README.md"]
        notice["NOTICE"]
        git[".gitignore"]
    end

    subgraph "Text Processing Components"
        kr --> kr_comp["Korean Text to Roman Characters"]
        n2w --> n2w_comp["Numbers to Word Representation"]
    end

    subgraph "Application Context"
        text["Text Processing Pipeline"]
        audio["Audio Generation System"]
        
        kr_comp --> text
        n2w_comp --> text
        text --> audio
    end
```

**Diagram: Repository Components and Context**

Sources: [README.md:1-11]()

## Primary Use Cases

The libraries in this repository are specifically enhanced for:

1. **Text Preprocessing**: Normalizing text input before audio generation
2. **Training Data Preparation**: Ensuring consistent text representations for training text-to-audio models
3. **Inference Pipeline**: Providing reliable text normalization during audio generation

Both components contribute to a more robust text-to-audio system by handling special cases in text that might otherwise cause issues in audio rendering.

## Korean Romanizer

The Korean Romanizer library converts Korean Hangul text into its romanized form using a three-stage process:

1. **Syllable Decomposition**: Breaking Korean characters into their phonetic components
2. **Pronunciation Rules Application**: Applying Korean pronunciation rules
3. **Romanization**: Converting to Roman characters following standard conventions

```mermaid
flowchart LR
    input["Korean Text Input"] --> syllable["Syllable.separate_syllable()"]
    syllable --> pronounce["Pronouncer.final_substitute()"]
    pronounce --> romanize["Romanizer.romanize()"]
    romanize --> output["Romanized Output"]
```

**Diagram: Korean Romanizer Processing Flow**

Sources: [README.md:17-21]()

## Num2words

The Num2words library converts numerical values to their word representations across multiple languages and formats:

1. **Language-specific Conversion**: Supports numerous languages with proper grammatical rules
2. **Multiple Output Formats**: Supports cardinal numbers, ordinal numbers, currency, and year formats
3. **Extensible Framework**: Language-specific modules inherit from base converter classes

```mermaid
flowchart LR
    input["Numerical Input"] --> convert["num2words() function"]
    convert --> lang["CONVERTER_CLASSES registry"]
    lang --> specific["Language-specific converter"]
    specific --> format["Apply format (cardinal, ordinal, etc.)"]
    format --> output["Word Representation"]
```

**Diagram: Num2words Processing Flow**

Sources: [README.md:23-25]()

## System Integration Architecture

The following diagram illustrates how the Audio Tools components integrate into a text-to-audio system:

```mermaid
classDiagram
    class Romanizer {
        +text: str
        +romanize(): str
    }
    
    class num2words {
        +convert(number, lang, to, **kwargs): str
    }
    
    class TextProcessor {
        +process_text(input_text): str
    }
    
    class AudioGenerator {
        +generate(processed_text): AudioData
    }
    
    TextProcessor --> Romanizer: uses
    TextProcessor --> num2words: uses
    AudioGenerator --> TextProcessor: consumes output from
```

**Diagram: Component Integration in Text-to-Audio Systems**

Sources: [README.md:1-11]()

## Modifications and Enhancements

The libraries in this repository have been modified from their original versions with the following improvements:

1. **Enhanced Error Handling**: Better management of exceptional cases
2. **Edge Case Handling**: Improved processing of corner cases and unusual inputs
3. **Increased Stability**: More reliable operation in production environments
4. **Performance Optimization**: Improved efficiency for text-to-audio applications

These modifications ensure that the components function reliably as part of automated text-to-audio pipelines.

Sources: [README.md:5-11](), [NOTICE:1-13]()

## Basic Usage

### Korean Romanizer

```python
from path.to.korean_romanizer.romanizer import Romanizer
r = Romanizer("안녕하세요")
r.romanize()  # Returns "annyeonghaseyo"
```

### Num2words

```python
from path.to.num2words import num2words
num2words(42)  # Returns "forty-two"
num2words(42, lang="fr")  # Returns "quarante-deux"
```

For more detailed usage instructions, see [Korean Romanizer Usage Guide](#2.5) and [Num2words Usage Guide](#3.4).

Sources: [README.md:13-28]()

## License Information

The repository contains code derived from two open-source projects:

| Library | Original Project | Copyright | License |
|---------|------------------|-----------|---------|
| korean-romanizer | https://github.com/osori/korean-romanizer | Ilkyu Ju and contributors | GPL-3.0 |
| num2words | https://github.com/savoirfairelinux/num2words | Savoir-faire Linux and contributors | LGPL-2.1 |

The combined work in this repository is distributed under the GPL-3.0 license. For complete license information, see [License Information](#1.2).

Sources: [NOTICE:1-13](), [README.md:30-32]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose

This document describes the organization of the Audio Tools repository and the relationships between its components. It provides a detailed overview of the file structure, code organization, and the relationship between the two main libraries (korean_romanizer and num2words) within the repository.

For information about the overall purpose and high-level overview of the repository, see [Overview](#1). For license information, see [License Information](#1.2).

## Repository Root Contents

The Audio Tools repository is organized with a simple top-level structure that houses the two modified libraries and supporting files.

```mermaid
graph TB
    Root["Audio-Tools Repository Root"]
    KR["korean_romanizer/"]
    N2W["num2words/"]
    README["README.md"]
    NOTICE["NOTICE"]
    GI[".gitignore"]
    
    Root --> KR
    Root --> N2W
    Root --> README
    Root --> NOTICE
    Root --> GI
```

Sources: [README.md:1-31](), [.gitignore:1-130]()

The repository contains:

| Component | Description |
|-----------|-------------|
| korean_romanizer/ | Directory containing the modified Korean romanization library |
| num2words/ | Directory containing the modified number-to-words conversion library |
| README.md | Overview of the repository, usage instructions, and attribution information |
| NOTICE | Contains license and copyright notices for the included libraries |
| .gitignore | Standard Python .gitignore file for excluding build artifacts and temporary files |

Sources: [README.md:3-11]()

## Library Organization

Both libraries have been modified to improve robustness, error handling, and stability for text-to-audio processing systems.

```mermaid
graph TB
    subgraph "Audio-Tools Repository"
        subgraph "korean_romanizer/"
            KRSrc["Source Files"]
            KRTests["Tests"]
        end
        
        subgraph "num2words/"
            N2WSrc["Source Files"]
            N2WLang["Language Modules"]
            N2WTests["Tests"]
        end
        
        README["README.md"]
        NOTICE["NOTICE"]
    end
    
    Client["Client Application"] -- "imports" --> KRSrc
    Client -- "imports" --> N2WSrc
```

Sources: [README.md:15-26]()

## Korean Romanizer Structure

The korean_romanizer library is organized around three main classes that form a processing pipeline for Korean text romanization.

```mermaid
classDiagram
    class Syllable {
        +char
        +initial
        +medial
        +final
        +separate_syllable(char)
        +construct_syllable(initial, medial, final)
        +is_hangul(char)
        +final_to_initial(char)
    }
    
    class Pronouncer {
        +text
        +_syllables
        +pronounced
        +final_substitute()
    }
    
    class Romanizer {
        +text
        +romanize(han_sylla)
    }
    
    Romanizer --> Pronouncer: uses
    Pronouncer --> Syllable: uses
    Romanizer --> Syllable: uses
```

Sources: [README.md:18-21]()

The file organization of the korean_romanizer library is as follows:

```mermaid
graph TD
    KR["korean_romanizer/"]
    Init["__init__.py"]
    Rom["romanizer.py"]
    Syl["syllable.py"]
    Pro["pronouncer.py"]
    Test["tests/"]
    
    KR --> Init
    KR --> Rom
    KR --> Syl
    KR --> Pro
    KR --> Test
```

Sources: [README.md:18-21]()

## Num2words Structure

The num2words library is structured around a registry pattern that maps language codes to specific converter implementations.

```mermaid
classDiagram
    class num2words {
        +convert(number, lang, to, **kwargs)
    }
    
    class Num2Word_Base {
        +setup()
        +to_cardinal(number)
        +to_ordinal(number)
    }
    
    class Num2Word_EU {
        +to_cardinal(number)
        +to_ordinal(number)
    }
    
    class Num2Word_Language {
        +to_cardinal(number)
        +to_ordinal(number)
        +language-specific methods()
    }
    
    num2words --> Num2Word_Language: uses
    Num2Word_Base <|-- Num2Word_EU: extends
    Num2Word_EU <|-- Num2Word_Language: extends
```

Sources: [README.md:23-26]()

The file organization of the num2words library follows this structure:

```mermaid
graph TD
    N2W["num2words/"]
    Init["__init__.py"]
    Base["base.py"]
    
    LangDir["lang/"]
    LangInit["lang/__init__.py"]
    LangEU["lang/base_eu.py"]
    LangEN["lang/en.py"]
    LangES["lang/es.py"]
    LangOther["lang/other language modules..."]
    
    Test["tests/"]
    
    N2W --> Init
    N2W --> Base
    N2W --> LangDir
    N2W --> Test
    
    LangDir --> LangInit
    LangDir --> LangEU
    LangDir --> LangEN
    LangDir --> LangES
    LangDir --> LangOther
```

Sources: [README.md:23-26]()

## Integration with Client Applications

The libraries are designed to be integrated into text-to-audio systems by importing them directly into the client codebase.

```mermaid
graph TB
    subgraph "Client Text-to-Audio Application"
        TextProc["Text Processing"]
        AudioGen["Audio Generation"]
        Training["Training Process"]
        Inference["Inference Process"]
    end
    
    subgraph "Audio Tools"
        ROM["korean_romanizer.romanizer.Romanizer"]
        N2W["num2words.num2words()"]
    end
    
    TextProc --> ROM: "Import and use"
    TextProc --> N2W: "Import and use"
    
    ROM --> AudioGen: "Processed text"
    N2W --> AudioGen: "Processed text"
    
    AudioGen --> Training
    AudioGen --> Inference
```

Sources: [README.md:15-26]()

## Usage Pattern

The typical usage pattern for these libraries involves importing them directly from their location in your project:

```mermaid
graph LR
    Project["Project Root"]
    LibDir["Library Directory"]
    KR["korean_romanizer/"]
    N2W["num2words/"]
    AppCode["Application Code"]
    
    Project --> LibDir
    Project --> AppCode
    LibDir --> KR
    LibDir --> N2W
    
    AppCode -- "import" --> KR
    AppCode -- "import" --> N2W
```

Sources: [README.md:15-26]()

## Implementation Note

Both libraries maintain their original structure while including robustness improvements:

1. Korean Romanizer:
   - Enhanced error handling for invalid Korean syllables
   - Improved stability for edge cases in pronunciation rules
   - Better handling of mixed text (Korean and non-Korean characters)

2. Num2words:
   - More robust number parsing
   - Enhanced error handling for unsupported languages
   - Stability improvements for large numbers and special formats

For more details on the specific robustness improvements, see [Robustness Improvements](#4.2).

Sources: [README.md:6-11]()

---

# Page: License Information

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [korean_romanizer/LICENSE](korean_romanizer/LICENSE)
- [num2words/LICENSE](num2words/LICENSE)

</details>



This document provides detailed information about the licensing framework of the Audio Tools repository. It covers the licenses of the original projects incorporated into this repository, the license under which the combined work is distributed, and the implications for users and developers.

For information about the repository structure and components, see [Repository Structure](#1.1).

## Repository License Overview

The Audio Tools repository is a derivative work that incorporates and modifies two open-source libraries:

1. **korean_romanizer**: A library that converts Korean text to its romanized form
2. **num2words**: A library that converts numerical values to word representations

Each of these components was originally released under different open-source licenses, but the combined work in this repository is distributed under the terms of the GNU General Public License version 3 (GPL-3.0).

```mermaid
graph TD
    subgraph "Audio Tools Repository License: GPL-3.0"
        KR["korean_romanizer\nOriginal License: GPL-3.0"]
        N2W["num2words\nOriginal License: LGPL-2.1"]
    end

    User["User/Developer"]
    User -->|"Uses under GPL-3.0 terms"| KR
    User -->|"Uses under GPL-3.0 terms"| N2W
```

Sources: [NOTICE:1-13]()

## Original Projects and Their Licenses

### korean_romanizer

The original korean_romanizer project is licensed under the GNU General Public License version 3 (GPL-3.0).

| **Aspect** | **Details** |
|------------|-------------|
| Original Project | https://github.com/osori/korean-romanizer |
| Copyright | Ilkyu Ju and contributors |
| License | GPL-3.0 |
| License Path | [korean_romanizer/LICENSE]() |

### num2words

The original num2words project is licensed under the GNU Lesser General Public License version 2.1 (LGPL-2.1).

| **Aspect** | **Details** |
|------------|-------------|
| Original Project | https://github.com/savoirfairelinux/num2words |
| Copyright | Savoir-faire Linux and contributors |
| License | LGPL-2.1 |
| License Path | [num2words/LICENSE]() |

Sources: [NOTICE:3-11](), [korean_romanizer/LICENSE:1-676](), [num2words/LICENSE:1-151]()

## License Inheritance and Compatibility

```mermaid
flowchart LR
    subgraph "Original Projects"
        KR_orig["korean_romanizer\nGPL-3.0"]
        N2W_orig["num2words\nLGPL-2.1"]
    end
    
    subgraph "Audio Tools Repository"
        KR_mod["Modified korean_romanizer"]
        N2W_mod["Modified num2words"]
        Combined["Combined Work"]
    end
    
    KR_orig -->|"Modified under\nGPL-3.0"| KR_mod
    N2W_orig -->|"Modified under\nLGPL-2.1"| N2W_mod
    
    KR_mod -->|"Combined under\nGPL-3.0"| Combined
    N2W_mod -->|"Combined under\nGPL-3.0"| Combined
```

Sources: [NOTICE:13]()

## License Implications

### GPL-3.0 License Requirements

As the entire repository is distributed under GPL-3.0, any application that uses this code must also be released under GPL-3.0 or a compatible license. The GPL-3.0 is a "copyleft" license that requires derivative works to be distributed under the same license terms.

Key requirements of the GPL-3.0 include:

1. **Source Code Availability**: You must make the complete source code available when distributing the software.
2. **License Preservation**: You must include the license and copyright notices with all distributions.
3. **No Additional Restrictions**: You cannot impose additional restrictions on recipients.
4. **Modification Notices**: You must clearly mark modified files with notices stating you changed them.

Sources: [korean_romanizer/LICENSE:156-177](), [korean_romanizer/LICENSE:209-234]()

### License Upgrade from LGPL-2.1 to GPL-3.0

While the original num2words library was licensed under LGPL-2.1 (which allows linking with non-free software), the combined work in this repository is under GPL-3.0. This represents a license upgrade for the num2words component.

The LGPL-2.1 allows for this upgrade as stated in Section 3 of the LGPL:

> "You may opt to apply the terms of the ordinary GNU General Public License instead of this License to a given copy of the Library."

Sources: [num2words/LICENSE:73-78]()

## Code and License Relationship

```mermaid
classDiagram
    class Repository {
        +NOTICE
        +korean_romanizer/
        +num2words/
    }
    
    class korean_romanizer {
        +LICENSE: GPL-3.0
        +__init__.py
        +romanizer.py
        +...
    }
    
    class num2words {
        +LICENSE: LGPL-2.1
        +__init__.py
        +...
    }
    
    class CombinedWork {
        License: GPL-3.0
    }
    
    Repository --> korean_romanizer: contains
    Repository --> num2words: contains
    Repository --> CombinedWork: distributed as
```

Sources: [NOTICE:1-13](), [korean_romanizer/LICENSE:1-676](), [num2words/LICENSE:1-151]()

## Using the Audio Tools Repository

When you use the Audio Tools repository in your project, you must adhere to the GPL-3.0 license terms. This means:

1. Your application must also be licensed under GPL-3.0 or a compatible license
2. You must make the source code of your application available
3. You must include the original license and copyright notices
4. You must clearly indicate any modifications you've made to the code

### Legal Notice Requirements

When distributing software that incorporates this repository, you should include:

1. A copy of the GPL-3.0 license text
2. The NOTICE file from this repository
3. Appropriate copyright notices in your source files

Sources: [korean_romanizer/LICENSE:197-206](), [korean_romanizer/LICENSE:633-648]()

## License Verification

You can verify the license information for this repository by examining the following files:

1. [NOTICE]() - Contains the license overview for the combined work
2. [korean_romanizer/LICENSE]() - Contains the full GPL-3.0 license text
3. [num2words/LICENSE]() - Contains the full LGPL-2.1 license text

For official license text and more information about these licenses, you can visit the Free Software Foundation website:
- GPL-3.0: https://www.gnu.org/licenses/gpl-3.0.html
- LGPL-2.1: https://www.gnu.org/licenses/lgpl-2.1.html

---

# Page: Korean Romanizer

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

# Page: Korean Romanizer Architecture

# Korean Romanizer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [korean_romanizer/__init__.py](korean_romanizer/__init__.py)
- [korean_romanizer/romanizer.py](korean_romanizer/romanizer.py)

</details>



## Purpose and Scope

This document outlines the architecture and internal processing flow of the Korean Romanizer library within the Audio Tools repository. The Korean Romanizer converts Korean text (Hangul) into its Romanized equivalent using the Revised Romanization of Korean standard. For detailed information about individual classes, see [Syllable Class](#2.2), [Pronouncer Class](#2.3), and [Romanizer Class](#2.4). For usage examples, refer to [Korean Romanizer Usage Guide](#2.5).

## High-Level Architecture

The Korean Romanizer system consists of three main components that work together to transform Korean text into Romanized form:

```mermaid
graph TD
    subgraph "Korean Romanizer Architecture"
        Input["Korean Text Input"] --> Syllable["Syllable Component\n(Decomposes Korean characters)"]
        Syllable --> Pronouncer["Pronouncer Component\n(Applies pronunciation rules)"]
        Pronouncer --> Romanizer["Romanizer Component\n(Maps to Roman characters)"]
        Romanizer --> Output["Romanized Output"]
    end
```

Sources: [korean_romanizer/__init__.py:1-3]()

### Component Overview

| Component | Primary Responsibility | 
|-----------|------------------------|
| Syllable | Decomposes Korean syllables into initial consonant (초성/choseong), medial vowel (중성/jungseong), and final consonant (종성/jongseong) |
| Pronouncer | Applies Korean pronunciation rules to the text to account for phonological changes |
| Romanizer | Maps the pronounced Korean syllables to their Romanized equivalents according to established transliteration rules |

Sources: [korean_romanizer/__init__.py:1-3](), [korean_romanizer/romanizer.py:3-4]()

## Class Relationships

The Korean Romanizer architecture follows a sequential processing pattern with clear dependencies between components:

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
    }
    
    class Pronouncer {
        +text
        +_syllables
        +pronounced
        +final_substitute()
    }
    
    class Romanizer {
        +text
        +romanize(han_sylla)
    }
    
    Romanizer --> Pronouncer: uses
    Pronouncer --> Syllable: uses
    Romanizer --> Syllable: uses directly
```

Sources: [korean_romanizer/romanizer.py:100-146]()

## Processing Flow

The processing flow shows how Korean text is transformed through each component to produce Romanized output:

```mermaid
flowchart LR
    A["Korean Text\n(e.g., '안녕하세요')"] --> B["Syllable Decomposition\n(ㅇ+ㅏ+ㄴ, ㄴ+ㅕ+ㅇ, etc.)"]
    B --> C["Apply Pronunciation Rules\n(Handle sound changes)"]
    C --> D["Map to Roman Characters\n(an-nyeong-ha-se-yo)"]
    D --> E["Romanized Output"]

    subgraph "Internal Processing"
        B
        C
        D
    end
```

Sources: [korean_romanizer/romanizer.py:104-145]()

## Data Flow and Transformation Process

The following diagram illustrates how data flows through the system components and undergoes transformation:

```mermaid
graph TD
    Input["Korean Text Input"] --> SyllableClass["Syllable.separate_syllable()"]
    SyllableClass --> DecomposedChars["Decomposed Characters\n(초성/중성/종성)"]
    DecomposedChars --> PronouncerClass["Pronouncer.pronounced"]
    PronouncerClass --> ModifiedSyllables["Syllables with\nPronunciation Rules Applied"]
    ModifiedSyllables --> RomanizerClass["Romanizer.romanize()"]
    RomanizerClass --> MappedChars["Characters Mapped to\nRoman Equivalents"]
    MappedChars --> Output["Romanized Output"]
```

Sources: [korean_romanizer/romanizer.py:108-143]()

## Key Components

### Syllable Component

The Syllable component is responsible for decomposing Korean characters (Hangul) into their constituent parts: initial consonant (초성), medial vowel (중성), and final consonant (종성). Each Hangul character is a syllable block that can be separated into these components.

When processing a Korean character:
1. The Syllable class checks if it's a valid Hangul character
2. If valid, it separates the character into its components
3. These components are then used by other parts of the system

Sources: [korean_romanizer/romanizer.py:3]()

### Pronouncer Component

The Pronouncer component applies Korean pronunciation rules to text. This is necessary because written Korean and spoken Korean can differ due to various phonological rules. For example:

- Final consonant assimilation (e.g., 백마 → [뱅마])
- Consonant palatalization (e.g., 굳이 → [구지])
- Aspiration (e.g., 축하 → [추카])

The Pronouncer ensures that the Romanization reflects how the Korean text is actually pronounced rather than simply mapping the written form.

Sources: [korean_romanizer/romanizer.py:4](), [korean_romanizer/romanizer.py:108]()

### Romanizer Component

The Romanizer component is responsible for the final transformation from Korean to Roman characters. It maps each component of the Korean syllable to its Romanized equivalent according to established transliteration rules.

The Romanizer uses three mapping dictionaries:
1. Vowel mapping (for medial position)
2. Onset consonant mapping (for initial position)
3. Coda consonant mapping (for final position)

Sources: [korean_romanizer/romanizer.py:10-98](), [korean_romanizer/romanizer.py:100-146]()

## Romanization Mappings

The Korean Romanizer uses specific mapping rules for different components of Korean syllables:

### Vowel Mappings

```mermaid
graph LR
    subgraph "Vowel Mappings"
        ㅏ["ㅏ"] --> a["'a'"]
        ㅓ["ㅓ"] --> eo["'eo'"]
        ㅗ["ㅗ"] --> o["'o'"]
        ㅜ["ㅜ"] --> u["'u'"]
        ㅡ["ㅡ"] --> eu["'eu'"]
        ㅣ["ㅣ"] --> i["'i'"]
    end
```

Sources: [korean_romanizer/romanizer.py:10-35]()

### Consonant Mappings

Korean consonants are mapped differently depending on their position in the syllable:

```mermaid
graph TD
    subgraph "Initial Position (Onset)"
        ᄀ["ᄀ"] --> g["'g'"]
        ᄂ["ᄂ"] --> n["'n'"]
        ᄃ["ᄃ"] --> d["'d'"]
        ᄅ["ᄅ"] --> r["'r'"]
        ᄇ["ᄇ"] --> b["'b'"]
    end
    
    subgraph "Final Position (Coda)"
        ᆨ["ᆨ"] --> k["'k'"]
        ᆫ["ᆫ"] --> n2["'n'"]
        ᆮ["ᆮ"] --> t["'t'"]
        ᆯ["ᆯ"] --> l["'l'"]
        ᆸ["ᆸ"] --> p["'p'"]
    end
```

Sources: [korean_romanizer/romanizer.py:50-98]()

## Romanization Process Implementation

The `romanize()` method in the Romanizer class contains the core logic for converting Korean text to its Romanized form:

1. It first processes the text through the Pronouncer to apply pronunciation rules
2. It then iterates through each character in the pronounced text
3. For valid Hangul syllables, it:
   - Decomposes the syllable using the Syllable class
   - Maps each component using the appropriate dictionaries
   - Constructs the Romanized output
4. Non-Hangul characters are passed through unchanged

The method supports two modes:
- `han_sylla=True`: Returns the decomposed Korean components (for specialized applications)
- `han_sylla=False`: Returns the fully Romanized text

Sources: [korean_romanizer/romanizer.py:104-145]()

## Integration with Audio Tools

The Korean Romanizer is designed to work as an independent module within the Audio Tools repository but can be integrated with text-to-audio systems to process Korean text for proper pronunciation in audio synthesis applications.

```mermaid
graph TD
    subgraph "Audio Tools Repository"
        KR["korean_romanizer"] --> Romanizer["Romanizer Class"]
        N2W["num2words"]
    end
    
    subgraph "Text-to-Audio System"
        TextProc["Text Processing Pipeline"]
        AudioGen["Audio Generation"]
    end
    
    TextProc -- "Korean Text" --> KR
    KR -- "Romanized Text" --> TextProc
    TextProc --> AudioGen
```

Sources: [korean_romanizer/__init__.py:1-3]()

This architecture ensures that Korean text is properly Romanized before being processed by text-to-audio systems, resulting in more accurate pronunciation in the generated audio.

---

# Page: Syllable Class

# Syllable Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [korean_romanizer/syllable.py](korean_romanizer/syllable.py)

</details>



## Purpose and Scope

The `Syllable` class is a fundamental component of the Korean Romanizer library that handles the decomposition and representation of Korean syllables. It provides functionality to separate Korean characters into their constituent components, reconstruct syllables from these components, and perform necessary conversions between different character types.

This page documents the `Syllable` class specifically. For information about how syllables are processed for pronunciation, see [Pronouncer Class](#2.3). For the final romanization step, see [Romanizer Class](#2.4).

Sources: [korean_romanizer/syllable.py](korean_romanizer/syllable.py)

## Overview

Korean syllables in Hangul consist of three components:
- Initial consonant (초성/choseong)
- Medial vowel (중성/jungseong)
- Final consonant (종성/jongseong), which is optional

The `Syllable` class handles the mathematical decomposition and reconstruction of these components based on Unicode code points, providing a programmable interface to work with Korean characters.

```mermaid
classDiagram
    class Syllable {
        +char: str
        +initial: str
        +medial: str
        +final: str
        +__init__(char)
        +separate_syllable(char)
        +construct_syllable(initial, medial, final)
        +is_hangul(char)
        +final_to_initial(char)
        +__repr__()
        +__str__()
    }
```

Sources: [korean_romanizer/syllable.py:15-82](korean_romanizer/syllable.py)

## Korean Syllable Structure

Korean syllables follow a specific structure, which the `Syllable` class programmatically manages using Unicode mappings.

```mermaid
graph TD
    subgraph "Korean Syllable Example: 한"
        syllable["한 (han)"]
        initial["ㅎ (h) - Initial"]
        medial["ㅏ (a) - Medial"]
        final["ㄴ (n) - Final"]
        
        syllable --> initial
        syllable --> medial
        syllable --> final
    end
```

Sources: [korean_romanizer/syllable.py:35-45](korean_romanizer/syllable.py)

## Unicode Representation

The `Syllable` class leverages Unicode representations and mathematical formulas to decompose and construct Korean syllables.

### Unicode Constants

The class relies on several constants defined at the module level:

| Constant | Description | Value |
|----------|-------------|-------|
| `unicode_initial` | List of initial consonants | Unicode range 4352-4370 |
| `unicode_medial` | List of medial vowels | ㅏ, ㅐ, ㅑ, etc. |
| `unicode_final` | List of final consonants | Unicode range 0x11a8-0x11c2, with None at index 0 |
| `unicode_offset` | Base offset for syllable calculation | 44032 |
| `unicode_initial_offset` | Multiplier for initial position | 588 |
| `unicode_medial_offset` | Multiplier for medial position | 28 |

Sources: [korean_romanizer/syllable.py:1-9](korean_romanizer/syllable.py)

### Mathematical Formula

The Unicode value for a Korean syllable can be calculated using the formula:

```
Code point = ((initial_index × 588) + (medial_index × 28) + final_index) + 44032
```

Where:
- `initial_index` is the index of the initial consonant (0-18)
- `medial_index` is the index of the medial vowel (0-20)
- `final_index` is the index of the final consonant (0-27, with 0 meaning no final consonant)

This formula is implemented in the `construct_syllable` method.

Sources: [korean_romanizer/syllable.py:47-63](korean_romanizer/syllable.py)

## Class Methods

### Constructor

The constructor initializes a `Syllable` object with a given character and decomposes it into its components.

```python
def __init__(self, char):
    # Initialize and decompose the character
```

If the input is `None`, all components are set to `None`. Otherwise, the character is decomposed into its initial, medial, and final components.

Sources: [korean_romanizer/syllable.py:16-33](korean_romanizer/syllable.py)

### Core Methods

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `separate_syllable(char)` | Decomposes a character into its components | `char`: Character to decompose | Tuple: (is_hangul, [initial, medial, final]) |
| `construct_syllable(initial, medial, final)` | Constructs a character from components | `initial`, `medial`, `final`: Components | Constructed character |
| `is_hangul(char)` | Checks if a character is Hangul | `char`: Character to check | Boolean |
| `final_to_initial(char)` | Converts a final consonant to an initial | `char`: Final consonant | Initial consonant |

Sources: [korean_romanizer/syllable.py:35-70](korean_romanizer/syllable.py)

### String Representation

The class implements `__repr__` and `__str__` methods that return the constructed syllable as a string.

Sources: [korean_romanizer/syllable.py:72-82](korean_romanizer/syllable.py)

## Processing Flow

The following diagram illustrates how the `Syllable` class processes Korean characters:

```mermaid
flowchart LR
    input["Input Korean Character"] --> create["Create Syllable Object"]
    create --> separate["separate_syllable()"]
    separate --> components["Extract Components:\ninitial, medial, final"]
    components --> process["Process Components\n(by client code)"]
    process --> modify["Modify Components\n(if needed)"]
    modify --> construct["construct_syllable()"]
    construct --> output["Output Modified Character"]
```

Sources: [korean_romanizer/syllable.py:35-63](korean_romanizer/syllable.py)

## Integration with Korean Romanizer

The `Syllable` class is a foundational component in the Korean Romanizer system:

```mermaid
graph TD
    subgraph "Korean Romanizer System"
        input["Korean Text Input"] --> syllables["Syllable Class\nDecompose characters"]
        syllables --> pronouncer["Pronouncer Class\nApply pronunciation rules"]
        pronouncer --> romanizer["Romanizer Class\nConvert to Roman characters"]
        romanizer --> output["Romanized Output"]
    end
    
    subgraph "Syllable Class Operations"
        decompose["separate_syllable()"] --> extract["Extract Components"]
        extract --> modify["Modify if needed"]
        modify --> construct["construct_syllable()"]
    end
    
    syllables -.-> decompose
```

Sources: [korean_romanizer/syllable.py](korean_romanizer/syllable.py)

## Example Usage

Here's how the `Syllable` class would be used to decompose and manipulate Korean characters:

```python
# Create a Syllable object for the Korean character '한'
syllable = Syllable('한')

# Access its components
print(syllable.initial)  # Output: 'ㅎ'
print(syllable.medial)   # Output: 'ㅏ'
print(syllable.final)    # Output: 'ㄴ'

# Modify components
syllable.initial = 'ㄱ'

# Get the modified character
print(syllable)  # Output: '간'
```

This demonstrates the basic workflow of decomposing a Korean character, manipulating its components, and reconstructing it.

Sources: [korean_romanizer/syllable.py](korean_romanizer/syllable.py)

## Technical Implementation Details

### Unicode Range Checking

The `is_hangul` method checks if a character is within the Hangul syllable Unicode block (U+AC00 to U+D7A3):

```python
def is_hangul(self, char):
    return 0xAC00 <= ord(char) <= 0xD7A3
```

Sources: [korean_romanizer/syllable.py:65-66](korean_romanizer/syllable.py)

### Compatible Consonant Mappings

The class uses mapping tables to convert between compatible consonant forms:

```python
unicode_compatible_consonants = ['ㄱ', 'ㄲ', 'ㄴ', 'ㄷ', 'ㄸ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅃ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅉ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']
unicode_compatible_finals =     ['ᆨ', 'ᆩ', 'ᆫ', 'ᆮ', '_', 'ᆯ', 'ᆷ', 'ᆸ', '_', 'ᆺ', 'ᆻ', 'ᆼ', 'ᆽ', '_', 'ᆾ', 'ᆿ', 'ᇀ', 'ᇁ', 'ᇂ']
```

This facilitates the conversion of final consonants to initial consonants using the `final_to_initial` method.

Sources: [korean_romanizer/syllable.py:12-13](korean_romanizer/syllable.py), [korean_romanizer/syllable.py:68-70](korean_romanizer/syllable.py)

## Conclusion

The `Syllable` class is a core component of the Korean Romanizer library that provides the foundation for processing Korean text. By handling the decomposition and reconstruction of Korean syllables, it enables the pronunciation rules to be applied correctly by the Pronouncer class and facilitates the subsequent romanization process.

---

# Page: Pronouncer Class

# Pronouncer Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [korean_romanizer/pronouncer.py](korean_romanizer/pronouncer.py)

</details>



## Purpose and Overview

The Pronouncer class is a core component of the Korean Romanizer system that applies Korean pronunciation rules to Hangul text. It serves as the middle layer in the Korean text romanization process, handling the transformation of written Korean characters to their pronounced form according to standard Korean phonological rules.

For information about decomposing Korean syllables, see [Syllable Class](#2.2). For details on converting pronounced Korean text to Roman characters, see [Romanizer Class](#2.4).

Sources: [korean_romanizer/pronouncer.py:21-126]()

## Class Structure and Functionality

The Pronouncer class is instantiated with Korean text and automatically processes it through the following steps:

1. Converts each character in the input text to a `Syllable` object
2. Applies Korean pronunciation rules through the `final_substitute()` method
3. Returns a string that represents how the text would be pronounced according to standard Korean phonological rules

```mermaid
classDiagram
    class Pronouncer {
        -_syllables: List[Syllable]
        +pronounced: String
        +__init__(text: String)
        +final_substitute(): List[Syllable]
    }
    
    class Syllable {
        +char: Character
        +initial: Character
        +medial: Character
        +final: Character
        +final_to_initial(final: Character): Character
    }
    
    Pronouncer --> Syllable: "contains list of"
```

Sources: [korean_romanizer/pronouncer.py:21-25]()

## Initialization and Processing

When a Pronouncer object is created, it:

1. Takes a Korean text string as input
2. Creates a list of Syllable objects from each character
3. Immediately applies pronunciation rules via `final_substitute()`
4. Makes the result available through the `pronounced` property

```python
pronouncer = Pronouncer("안녕하세요")  # Creates object and processes text
result = pronouncer.pronounced  # Accesses processed result
```

Sources: [korean_romanizer/pronouncer.py:22-24]()

## Korean Pronunciation Rules

The `final_substitute()` method implements a comprehensive set of Korean pronunciation rules that transform written text to match standard pronunciation. These rules primarily deal with how final consonants (받침) are pronounced in different contexts.

```mermaid
flowchart TD
    Start["Input Text"] --> SyllableDecomp["Decompose into Syllables"]
    SyllableDecomp --> Rules["Apply Pronunciation Rules"]
    Rules --> FinalConsonants["Final Consonant Rules"]
    Rules --> DoubleConsonants["Double Consonant Rules"]
    Rules --> HieuhRules["'ㅎ' Specific Rules"]
    Rules --> ConsonantVowel["Consonant + Vowel Rules"]
    FinalConsonants --> Result
    DoubleConsonants --> Result
    HieuhRules --> Result
    ConsonantVowel --> Result
    Result["Reconstructed Syllables"] --> Output["Pronounced Text"]
```

The main rules implemented include:

1. **Final Consonant Simplification** - Final consonants at the end of a word or before another consonant are often simplified to their representative sounds [ㄱ, ㄴ, ㄷ, ㄹ, ㅁ, ㅂ]
2. **ㅎ (Hieuh) Consonant Rules** - Special handling for the aspirated consonant ㅎ in various positions
3. **Double Consonant Handling** - Transformation rules for double final consonants (겹받침)
4. **Syllable Boundary Adjustments** - Rules for shifting final consonants to the initial position of the next syllable when followed by vowels

Sources: [korean_romanizer/pronouncer.py:26-126](), [korean_romanizer/pronouncer.py:3-16]()

## Implementation Details

### Constants and Supporting Data

The class uses two important constants:

- `double_consonant_final`: A dictionary mapping compound final consonants to their component consonants
- `NULL_CONSONANT`: Represents the null/empty initial consonant 'ᄋ'

```python
double_consonant_final = {
    'ᆪ': ('ᆨ', 'ᆺ'),
    'ᆬ': ('ᆫ', 'ᆽ'),
    # Other mappings...
}

NULL_CONSONANT = 'ᄋ'
```

Sources: [korean_romanizer/pronouncer.py:3-18]()

### Final Consonant Rules

The class implements rules for final consonants in various contexts:

1. **Word-Final or Before Consonant**: Certain final consonants are simplified:
   - 'ㄲ, ㅋ' → 'ㄱ'
   - 'ㅅ, ㅆ, ㅈ, ㅊ, ㅌ' → 'ㄷ'
   - 'ㅍ' → 'ㅂ'
   - Double consonants are simplified to their representative sounds

2. **ㅎ (Hieuh) Rules**:
   - 'ㅎ' + 'ㄱ, ㄷ, ㅈ' → 'ㅋ, ㅌ, ㅊ'
   - 'ㅎ' + 'ㅅ' → 'ㅆ'
   - 'ㅎ' + 'ㄴ' → 'ㄴ'
   - 'ㅎ' before vowels is often silent

3. **Double Consonant Rules**:
   - When double consonants are followed by vowels, only the second consonant moves to the next syllable
   
4. **Consonant + Vowel Rules**:
   - When single consonants are followed by vowels, the consonant shifts to the initial position of the next syllable

Sources: [korean_romanizer/pronouncer.py:50-124]()

## Processing Flow

The following diagram illustrates how the Pronouncer class processes Korean text:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Pronouncer as "Pronouncer"
    participant Syllable as "Syllable Class"
    
    Client->>Pronouncer: Create with text "안녕하세요"
    Pronouncer->>Syllable: Create syllable objects
    loop for each character
        Syllable-->>Pronouncer: Return syllable object
    end
    Pronouncer->>Pronouncer: final_substitute()
    loop for each syllable
        Pronouncer->>Pronouncer: Apply pronunciation rules
    end
    Pronouncer-->>Client: Return pronounced text
```

Sources: [korean_romanizer/pronouncer.py:21-126]()

## Usage Example

The Pronouncer class is typically used as part of the full Korean Romanizer pipeline but can be used independently:

```python
from korean_romanizer.pronouncer import Pronouncer

# Example with word-final consonant simplification
text = "밖에"  # "Outside" - contains ㄲ final consonant
pronouncer = Pronouncer(text)
pronounced = pronouncer.pronounced
# Result: The ㄲ final consonant is simplified to ㄱ

# Example with consonant+vowel rule
text = "한국어"  # "Korean language"
pronouncer = Pronouncer(text)
pronounced = pronouncer.pronounced
# Result: ㄴ final consonant in 한 moves to initial position of 국
```

Sources: [korean_romanizer/pronouncer.py:21-25]()

## Role in Korean Romanizer System

The Pronouncer class is the second step in a three-stage process for romanizing Korean text:

```mermaid
flowchart LR
    Input["Korean Text\n(e.g., '안녕하세요')"] --> Syllable["Syllable\nDecomposition"]
    Syllable --> Pronouncer["Pronouncer\nApply Pronunciation Rules"]
    Pronouncer --> Romanizer["Romanizer\nConvert to Roman Letters"]
    Romanizer --> Output["Romanized Text\n(e.g., 'annyeonghaseyo')"]
    
    style Input fill:none,stroke:black
    style Output fill:none,stroke:black
```

The Pronouncer class ensures that the romanization follows Korean pronunciation rules rather than just mapping characters directly, producing more natural and accurate transliterations.

Sources: [korean_romanizer/pronouncer.py:21-126]()

---

# Page: Romanizer Class

# Romanizer Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [korean_romanizer/romanizer.py](korean_romanizer/romanizer.py)

</details>



## Purpose

The Romanizer class is the final component in the Korean-to-Roman conversion pipeline. It transforms Korean text that has been processed through pronunciation rules into Romanized text following standard romanization conventions. This class is part of the `korean_romanizer` module within the Audio Tools repository and works in conjunction with `Syllable` and `Pronouncer` classes.

For information about the overall Korean Romanizer architecture, see [Korean Romanizer Architecture](#2.1).

Sources: [korean_romanizer/romanizer.py:100-145]()

## Class Definition and Components

The Romanizer class is defined in `romanizer.py` and provides functionality to convert Korean characters to their Roman alphabet equivalents. It leverages the pronunciation patterns determined by the Pronouncer class and decomposes Korean syllables using the Syllable class.

```mermaid
classDiagram
    class Romanizer {
        +text: str
        +__init__(text)
        +romanize(han_sylla): str
    }

    class Pronouncer {
        +text: str
        +pronounced: str
    }

    class Syllable {
        +char: str
        +initial: str
        +medial: str
        +final: str
    }

    Romanizer --> Pronouncer: uses
    Romanizer --> Syllable: uses for decomposition
```

Sources: [korean_romanizer/romanizer.py:100-106](), [korean_romanizer/romanizer.py:3-4]()

## Romanization Process

The romanization process follows these sequential steps:

```mermaid
flowchart LR
    input["Korean Text Input"] --> pronounce["Apply Pronunciation Rules\n(Pronouncer)"]
    pronounce --> iterate["Iterate Through Characters"]
    iterate --> check["Check if Hangul Character"]
    check -->|Yes| decompose["Decompose with Syllable Class"]
    check -->|No| keep["Keep Character as Is"]
    decompose --> map["Map Components to Roman Letters"]
    keep --> concat["Concatenate Results"]
    map --> concat
    concat --> output["Romanized Output"]
```

Sources: [korean_romanizer/romanizer.py:104-145]()

## Character Mapping Dictionaries

The Romanizer uses three primary mapping dictionaries to convert Korean characters to their Roman equivalents:

1. **Vowel Dictionary**: Maps Korean vowels to Roman representations
2. **Onset Dictionary**: Maps consonants in syllable-initial position
3. **Coda Dictionary**: Maps consonants in syllable-final position

### Vowel Mapping

The vowel dictionary contains mappings for both monophthongs (single vowels) and diphthongs (compound vowels).

| Korean | Roman | Type |
|--------|-------|------|
| ㅏ | a | Monophthong |
| ㅓ | eo | Monophthong |
| ㅗ | o | Monophthong |
| ㅜ | u | Monophthong |
| ㅡ | eu | Monophthong |
| ㅣ | i | Monophthong |
| ㅐ | ae | Monophthong |
| ㅔ | e | Monophthong |
| ㅚ | oe | Monophthong |
| ㅟ | wi | Monophthong |
| ㅑ | ya | Diphthong |
| ㅕ | yeo | Diphthong |
| ㅛ | yo | Diphthong |
| ㅠ | yu | Diphthong |
| ㅒ | yae | Diphthong |
| ㅖ | ye | Diphthong |
| ㅘ | wa | Diphthong |
| ㅙ | wae | Diphthong |
| ㅝ | wo | Diphthong |
| ㅞ | we | Diphthong |
| ㅢ | ui | Diphthong |

Sources: [korean_romanizer/romanizer.py:10-35]()

### Consonant Mapping

Korean consonants are mapped differently depending on their position in the syllable.

#### Onset (Initial Position) Consonant Mapping

| Korean | Roman | Phonetic Category |
|--------|-------|------------------|
| ᄀ | g | Stop/Plosive |
| ᄁ | kk | Stop/Plosive |
| ᄏ | k | Stop/Plosive |
| ᄃ | d | Stop/Plosive |
| ᄄ | tt | Stop/Plosive |
| ᄐ | t | Stop/Plosive |
| ᄇ | b | Stop/Plosive |
| ᄈ | pp | Stop/Plosive |
| ᄑ | p | Stop/Plosive |
| ᄌ | j | Affricate |
| ᄍ | jj | Affricate |
| ᄎ | ch | Affricate |
| ᄉ | s | Fricative |
| ᄊ | ss | Fricative |
| ᄒ | h | Fricative |
| ᄂ | n | Nasal |
| ᄆ | m | Nasal |
| ᄅ | r | Liquid |
| ᄋ | (empty) | Null sound |

Sources: [korean_romanizer/romanizer.py:50-76]()

#### Coda (Final Position) Consonant Mapping

Only seven consonants (known as "The 7 Jongseongs") can appear in the final position:

| Korean | Roman | Phonetic Category |
|--------|-------|------------------|
| ᆨ | k | Stop/Plosive |
| ᆮ | t | Stop/Plosive |
| ᆸ | p | Stop/Plosive |
| ᆫ | n | Nasal |
| ᆼ | ng | Nasal |
| ᆷ | m | Nasal |
| ᆯ | l | Liquid |
| None | (empty) | No final consonant |

Sources: [korean_romanizer/romanizer.py:85-98]()

## Implementation Details

The `Romanizer` class has two main methods:

1. `__init__(self, text)`: Initializes the class with Korean text to be romanized
2. `romanize(self, han_sylla=True)`: Performs the romanization process

```mermaid
sequenceDiagram
    participant Client
    participant Romanizer
    participant Pronouncer
    participant Syllable
    
    Client->>Romanizer: Create(korean_text)
    Client->>Romanizer: romanize(han_sylla)
    Romanizer->>Pronouncer: Create(text)
    Pronouncer-->>Romanizer: return pronounced
    
    loop For each character in pronounced
        Romanizer->>Romanizer: Check if Hangul
        alt Is Hangul
            Romanizer->>Syllable: Create(char)
            Syllable-->>Romanizer: return syllable components
            
            alt han_sylla=True
                Romanizer->>Romanizer: Append syllable components directly
            else
                Romanizer->>Romanizer: Map syllable components to Roman equivalents
            end
        else
            Romanizer->>Romanizer: Append character as is
        end
    end
    
    Romanizer-->>Client: return romanized text
```

Sources: [korean_romanizer/romanizer.py:100-145]()

### Romanization Algorithm

The `romanize` method follows these steps:

1. Gets the pronounced version of the text using the `Pronouncer` class
2. Iterates through each character in the pronounced text
3. For each character:
   - If it's a Hangul character (Unicode range 0xAC00 to 0xD7A3), decomposes it using the `Syllable` class
   - Depending on the `han_sylla` parameter:
     - If `True`, directly appends the syllable components (initial, medial, final)
     - If `False`, converts the syllable components to their Roman equivalents using the mapping dictionaries
   - If it's not a Hangul character, keeps it as is
4. Returns the resulting romanized text

Sources: [korean_romanizer/romanizer.py:104-145]()

## han_sylla Parameter

The `romanize` method takes an optional boolean parameter `han_sylla` which controls the romanization output format:

- When `han_sylla=True` (default): Returns the components of Korean syllables (초성/중성/종성) directly
- When `han_sylla=False`: Performs traditional romanization by mapping each component to its Roman equivalent

Sources: [korean_romanizer/romanizer.py:104-141]()

## Relationship to Other Classes

The Romanizer class is the final component in the Korean romanization pipeline:

```mermaid
flowchart LR
    subgraph "Korean Romanizer Pipeline"
        direction LR
        text["Korean Text"] --> syllable["Syllable Class\nDecomposes Korean characters"]
        syllable --> pronouncer["Pronouncer Class\nApplies pronunciation rules"]
        pronouncer --> romanizer["Romanizer Class\nMaps to Roman characters"]
        romanizer --> output["Romanized Output"]
    end
```

The Romanizer depends on both the Syllable class (for character decomposition) and the Pronouncer class (for applying pronunciation rules before romanization).

Sources: [korean_romanizer/romanizer.py:3-4](), [korean_romanizer/romanizer.py:108]()

## Integration with Text-to-Audio Systems

The Romanizer class plays a crucial role in text-to-audio systems by standardizing the representation of Korean text. This standardization helps ensure consistent pronunciation when generating audio from text.

```mermaid
flowchart TD
    subgraph "Text Processing Pipeline"
        direction TB
        input["Korean Text Input"] --> romanizer["Romanizer Class"]
        romanizer --> standardized["Standardized Text Representation"]
        standardized --> audio["Audio Generation System"]
    end
```

Sources: [korean_romanizer/romanizer.py:100-145]()

## Summary

The Romanizer class is essential for converting Korean text to its romanized form. It works in conjunction with the Syllable and Pronouncer classes to ensure accurate and standardized romanization. The class provides flexibility through the `han_sylla` parameter, allowing for different output formats depending on the application needs.

---

# Page: Korean Romanizer Usage Guide

# Korean Romanizer Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [korean_romanizer/__init__.py](korean_romanizer/__init__.py)

</details>



This document provides comprehensive instructions on how to use the Korean Romanizer library for converting Korean text (Hangul) into its Romanized equivalent. This guide focuses on practical usage patterns and examples rather than internal implementation details.

For information about the architecture and components of the Korean Romanizer, see [Korean Romanizer Architecture](#2.1). For detailed documentation on individual classes, see [Syllable Class](#2.2), [Pronouncer Class](#2.3), and [Romanizer Class](#2.4).

## Basic Usage

The simplest way to use the Korean Romanizer is to create an instance of the `Romanizer` class with Korean text and call the `romanize()` method:

```python
from korean_romanizer.romanizer import Romanizer

# Create a Romanizer instance with Korean text
romanizer = Romanizer("안녕하세요")

# Romanize the text
result = romanizer.romanize()
print(result)  # Output: annyeonghaseyo
```

Sources: [README.md:17-22]()

## Romanization Process

### Romanization Flow

```mermaid
flowchart TD
    Input["Korean Text Input"] --> Decompose["Syllable Decomposition"]
    Decompose --> Rules["Apply Pronunciation Rules"]
    Rules --> Convert["Convert to Roman Characters"]
    Convert --> Output["Romanized Output"]
    
    subgraph "Korean Romanizer Process"
        Decompose
        Rules
        Convert
    end
```

Sources: [korean_romanizer/__init__.py:1-3]()

### Class Interaction During Romanization

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Romanizer" as R
    participant "Pronouncer" as P
    participant "Syllable" as S
    
    C->>R: Create Romanizer("한글")
    R->>P: Apply pronunciation rules
    P->>S: Decompose syllables
    S-->>P: Return decomposed syllables
    P-->>R: Return pronounced text
    C->>R: Call romanize()
    R-->>C: Return romanized text
```

Sources: [korean_romanizer/__init__.py:1-3](), [README.md:17-22]()

## Usage Examples

### Basic Examples

```python
from korean_romanizer.romanizer import Romanizer

# Single word romanization
romanizer = Romanizer("안녕하세요")
result = romanizer.romanize()
print(result)  # annyeonghaseyo

# Romanizing a sentence
romanizer = Romanizer("한국어는 멋진 언어입니다.")
result = romanizer.romanize()
print(result)  # hangugeoneun meotjin eoneoimnida.
```

### Processing Multiple Texts

```python
from korean_romanizer.romanizer import Romanizer

# Processing a list of Korean texts
korean_texts = [
    "안녕하세요",
    "감사합니다",
    "한국어"
]

for text in korean_texts:
    romanizer = Romanizer(text)
    romanized = romanizer.romanize()
    print(f"{text} → {romanized}")
```

### Handling Mixed Text

The Korean Romanizer can process text containing both Korean and non-Korean characters:

```python
from korean_romanizer.romanizer import Romanizer

# Mixed text with Korean, English, numbers, and symbols
mixed_text = "안녕하세요 2023! Hello World."
romanizer = Romanizer(mixed_text)
result = romanizer.romanize()
print(result)  # annyeonghaseyo 2023! Hello World.
```

## Advanced Usage

### Working with Component Classes

For advanced cases, you can work directly with the component classes:

```python
from korean_romanizer.syllable import Syllable
from korean_romanizer.pronouncer import Pronouncer
from korean_romanizer.romanizer import Romanizer

# Working with individual components
syllable = Syllable("한")  # Analyze a single character
print(f"Initial: {syllable.initial}, Medial: {syllable.medial}, Final: {syllable.final}")

# Using Pronouncer to apply pronunciation rules
pronouncer = Pronouncer("한국어")
pronounced_text = pronouncer.pronounced

# Passing pronounced text to Romanizer
romanizer = Romanizer(pronounced_text)
result = romanizer.romanize()
```

Sources: [korean_romanizer/__init__.py:1-3]()

### Class Relationships

The following diagram shows the relationships between the classes you'll interact with:

```mermaid
classDiagram
    class Romanizer {
        +text: String
        +romanize(): String
    }
    
    class Pronouncer {
        +text: String
        +pronounced: String
    }
    
    class Syllable {
        +char: String
        +initial: String
        +medial: String
        +final: String
    }
    
    Romanizer --> Pronouncer: uses
    Pronouncer --> Syllable: uses for decomposition
    Romanizer --> Syllable: uses for romanization
```

Sources: [korean_romanizer/__init__.py:1-3]()

## Integration with Text-to-Audio Systems

The Korean Romanizer is particularly useful for text-to-audio systems that require romanized text for pronunciation:

```mermaid
flowchart LR
    Input["Korean Text Input"] --> KR["Korean Romanizer"]
    KR --> RT["Romanized Text"]
    RT --> TTA["Text-to-Audio System"]
    TTA --> Audio["Audio Output"]
    
    subgraph "Processing Pipeline"
        KR
        RT
        TTA
    end
```

Example integration code:

```python
from korean_romanizer.romanizer import Romanizer

def preprocess_korean_for_tts(text):
    """
    Preprocess Korean text for text-to-speech systems by romanizing it
    """
    romanizer = Romanizer(text)
    romanized_text = romanizer.romanize()
    return romanized_text

# Usage in a TTS pipeline
korean_text = "안녕하세요, 반갑습니다."
romanized = preprocess_korean_for_tts(korean_text)
# Pass romanized text to TTS system
```

Sources: [README.md:3]()

## Error Handling

The library includes robust error handling to manage unexpected inputs:

```python
from korean_romanizer.romanizer import Romanizer

try:
    # Handle various inputs
    romanizer1 = Romanizer("")  # Empty string
    print(romanizer1.romanize())  # Returns empty string
    
    romanizer2 = Romanizer("ABC123")  # Non-Korean text
    print(romanizer2.romanize())  # Returns original text: "ABC123"
    
    romanizer3 = Romanizer("한글 with English")  # Mixed text
    print(romanizer3.romanize())  # Romanizes Korean characters only
except Exception as e:
    print(f"Error: {e}")
```

## Performance Considerations

When working with large volumes of text, consider processing it in chunks:

```python
from korean_romanizer.romanizer import Romanizer

def romanize_large_text(text, chunk_size=1000):
    """Romanize a large text by processing it in chunks"""
    result = []
    for i in range(0, len(text), chunk_size):
        chunk = text[i:i+chunk_size]
        romanizer = Romanizer(chunk)
        result.append(romanizer.romanize())
    return ''.join(result)

# Example usage
large_korean_text = "매우 긴 한국어 텍스트..." * 1000
romanized_large_text = romanize_large_text(large_korean_text)
```

## Summary

The Korean Romanizer library provides a straightforward way to convert Korean text to its romanized form. The main entry point is the `Romanizer` class, which handles the complete romanization process by:

1. Decomposing Korean syllables (using `Syllable` class)
2. Applying pronunciation rules (using `Pronouncer` class)
3. Converting to Roman characters

This library is particularly useful for text-to-audio systems where romanized text is needed for proper pronunciation handling.

| Common Use Cases | Example |
|-----------------|---------|
| Names | `Romanizer("김철수").romanize()` → "gimcheolsu" |
| Sentences | `Romanizer("감사합니다").romanize()` → "gamsahamnida" |
| Mixed text | `Romanizer("안녕 2023").romanize()` → "annyeong 2023" |
| Text-to-audio preprocessing | Used to convert Korean text for TTS systems |

For more details about the internal workings of the library, refer to the documentation of individual classes: [Syllable Class](#2.2), [Pronouncer Class](#2.3), and [Romanizer Class](#2.4).

---

# Page: Num2words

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

# Page: Num2words Architecture

# Num2words Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [num2words/__init__.py](num2words/__init__.py)

</details>



## Purpose and Scope

The Num2words library is a specialized component of the Audio Tools repository that converts numerical values into their word representations across multiple languages and formats. This document explains the architectural design, components, and processing flow of the Num2words library.

For information on practical usage, see [Num2words Usage Guide](#3.4). For details on available languages, see [Language Support](#3.2).

## High-Level Architecture

Num2words uses a modular architecture centered around a main conversion function (`num2words()`) that delegates conversion tasks to language-specific converter classes.

### Core Architecture Diagram

```mermaid
graph TD
    Client["Client Code"] -->|"num2words(number, lang, to)"| MainFunc["num2words() function"]
    MainFunc -->|"Lookup lang in registry"| ConverterClasses["CONVERTER_CLASSES registry"]
    ConverterClasses -->|"Return language converter"| LangConverter["Language-specific Converter\n(e.g., Num2Word_EN)"]
    MainFunc -->|"Call conversion method"| ConvMethod["to_cardinal()/to_ordinal()/etc.\nmethod on converter"]
    ConvMethod --> Result["Word Representation"]
```

Sources: [num2words/__init__.py:92-111](), [num2words/__init__.py:30-87]()

## Core Components

### Main Conversion Function

The `num2words()` function serves as the primary entry point for the library. It takes the following parameters:
- `number`: The numerical value to convert
- `ordinal`: Boolean flag for backward compatibility
- `lang`: The language code (e.g., 'en', 'fr')
- `to`: The conversion type (e.g., 'cardinal', 'ordinal')
- `**kwargs`: Additional keyword arguments for specific languages

```mermaid
flowchart TD
    Start["num2words(number, ordinal, lang, to, **kwargs)"] --> ValidLang{"Is lang in\nCONVERTER_CLASSES?"}
    ValidLang -->|"No"| TryShort["Try first 2 letters of lang"]
    TryShort --> ValidShort{"Is short lang in\nCONVERTER_CLASSES?"}
    ValidShort -->|"No"| Error["Raise NotImplementedError"]
    ValidShort -->|"Yes"| GetConverter["converter = CONVERTER_CLASSES[lang]"]
    ValidLang -->|"Yes"| GetConverter
    GetConverter --> IsString{"isinstance(number, str)?"}
    IsString -->|"Yes"| ConvertToNum["number = converter.str_to_number(number)"]
    IsString -->|"No"| CheckOrdinal
    ConvertToNum --> CheckOrdinal{"ordinal parameter\n(backwards compatibility)"}
    CheckOrdinal -->|"True"| SetToOrdinal["to = 'ordinal'"]
    CheckOrdinal -->|"False"| ValidConversion
    SetToOrdinal --> ValidConversion{"Is to in\nCONVERTES_TYPES?"}
    ValidConversion -->|"No"| ConvError["Raise NotImplementedError"]
    ValidConversion -->|"Yes"| CallMethod["Call getattr(converter, 'to_{}'.format(to))(number, **kwargs)"]
    CallMethod --> Return["Return result"]
```

Sources: [num2words/__init__.py:92-111]()

### Converter Registry

The `CONVERTER_CLASSES` dictionary maps language codes to instances of language-specific converter classes:

| Language Code | Converter Class Instance |
|---------------|--------------------------|
| 'en'          | lang_EN.Num2Word_EN()    |
| 'fr'          | lang_FR.Num2Word_FR()    |
| 'de'          | lang_DE.Num2Word_DE()    |
| 'es'          | lang_ES.Num2Word_ES()    |
| 'ko'          | lang_KO.Num2Word_KO()    |
| ... (40+ languages) | ...                |

This registry allows the `num2words()` function to dynamically select the appropriate converter based on the requested language.

Sources: [num2words/__init__.py:30-87]()

### Conversion Types

The `CONVERTES_TYPES` list defines the supported conversion types:

```
CONVERTES_TYPES = ['cardinal', 'ordinal', 'ordinal_num', 'year', 'currency']
```

Each language converter implements methods corresponding to these types:

| Conversion Type | Method          | Example Output                       |
|-----------------|-----------------|--------------------------------------|
| cardinal        | to_cardinal()   | "one hundred twenty-three"           |
| ordinal         | to_ordinal()    | "one hundred twenty-third"           |
| ordinal_num     | to_ordinal_num()| "123rd"                              |
| year            | to_year()       | "nineteen ninety-nine"               |
| currency        | to_currency()   | "one hundred twenty-three dollars"   |

Sources: [num2words/__init__.py:89]()

## Class Hierarchy

Num2words employs an inheritance-based architecture to share common conversion logic while allowing language-specific customizations.

### Class Structure Diagram

```mermaid
classDiagram
    class Num2Word_Base {
        +to_cardinal(number)
        +to_ordinal(number)
        +to_ordinal_num(number)
        +to_year(number)
        +to_currency(number, currency)
        +str_to_number(string)
    }
    
    class Num2Word_EU {
        +base_setup()
        +to_cardinal(number)
        +to_ordinal(number)
        +pluralize(noun, count)
    }
    
    class Num2Word_EN {
        +setup()
        +to_cardinal(number)
        +to_ordinal(number)
        +to_ordinal_num(number)
        +to_year(number)
        +to_currency(number, currency)
    }
    
    class Num2Word_FR {
        +setup()
        +to_cardinal(number)
        +to_ordinal(number)
        +to_ordinal_num(number)
    }
    
    Num2Word_Base <|-- Num2Word_EU : extends
    Num2Word_EU <|-- Num2Word_EN : extends
    Num2Word_EU <|-- Num2Word_FR : extends
    
    class num2words {
        +function(number, lang, to, **kwargs)
    }
    
    num2words --> Num2Word_Base : uses
```

Sources: [num2words/__init__.py:20-28](), [num2words/__init__.py:30-87]()

## Processing Flow

The following sequence diagram illustrates the processing flow of a number conversion through the Num2words library:

### Conversion Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant N2W as "num2words function"
    participant Registry as "CONVERTER_CLASSES"
    participant Converter as "Language Converter"
    
    Client->>N2W: num2words(123, lang='en', to='cardinal')
    Note over N2W: Validate language parameter
    N2W->>Registry: Get converter for 'en'
    Registry-->>N2W: Return Num2Word_EN instance
    Note over N2W: Validate conversion type
    N2W->>Converter: to_cardinal(123)
    Note over Converter: Apply language-specific conversion rules
    Converter-->>N2W: "one hundred twenty-three"
    N2W-->>Client: "one hundred twenty-three"
```

Sources: [num2words/__init__.py:92-111]()

## Data Flow

The following diagram shows how a number is transformed into its word representation:

### Number Conversion Flow

```mermaid
flowchart LR
    Input["Input\n(e.g., 123)"] --> MainFunc["num2words(123, lang='en', to='cardinal')"]
    MainFunc --> GetConverter["Get Num2Word_EN converter"]
    GetConverter --> ConvMethod["Call to_cardinal(123)"]
    ConvMethod --> Process["Language-specific processing\n(decomposition, rules application)"]
    Process --> Output["Output\n'one hundred twenty-three'"]
```

Sources: [num2words/__init__.py:92-111]()

## Language Module Structure

Language-specific modules follow a consistent structure:

1. **Imports**: Required imports from base classes and other modules
2. **Class Definition**: A class that extends either `Num2Word_Base` or `Num2Word_EU`
3. **Setup Method**: Defines language-specific constants, word mappings, and rules
4. **Conversion Methods**: Implementations of methods like `to_cardinal()`, `to_ordinal()`, etc.

### Language Support Organization

```mermaid
graph TD
    subgraph "Language Module Organization"
        Import["Import base classes"] --> ClassDef["Define language-specific class"]
        ClassDef --> Setup["Implement setup() method"]
        Setup --> Methods["Implement conversion methods"]
    end

    subgraph "Language Variants"
        Base["Base language module\n(e.g., lang_EN.py)"] --> Variant1["Regional variant\n(e.g., lang_EN_IN.py)"]
        Base --> Variant2["Regional variant\n(e.g., lang_EN_NG.py)"]
    end
```

Sources: [num2words/__init__.py:20-28]()

## Extension Points

The Num2words library is designed to be extensible in the following ways:

1. **Adding new languages**: 
   - Create a new language module (e.g., `lang_XX.py`)
   - Define a converter class extending an appropriate base class
   - Implement required conversion methods
   - Register the language in `CONVERTER_CLASSES`

2. **Supporting new conversion types**: 
   - Add the new type to `CONVERTES_TYPES` 
   - Implement corresponding method (e.g., `to_new_type()`) in language converter classes

For detailed instructions on extending the library with new languages, see [Adding New Languages](#3.3).

Sources: [num2words/__init__.py:20-28](), [num2words/__init__.py:30-87](), [num2words/__init__.py:89]()

---

# Page: Language Support

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [num2words/README.md](num2words/README.md)
- [num2words/__init__.py](num2words/__init__.py)

</details>



## Purpose and Scope

This document provides technical details about the language support system in the num2words library. It covers the languages currently implemented, how the language selection mechanism works, and the architecture of the language implementation system. For information about adding new languages to the library, see [Adding New Languages](#3.3).

## Supported Languages

The num2words library supports a comprehensive set of languages, each identified by its ISO 639-1 or ISO 639-3 language code. Many languages also have regional variants to account for local number word representation differences.

### Language Registry

The library maintains a registry of language converters in the `CONVERTER_CLASSES` dictionary, which maps language codes to their respective converter class instances.

```mermaid
graph TD
    subgraph "Language Registry System"
        n2w["num2words() function"]
        cc["CONVERTER_CLASSES\n(Dictionary)"]
        langs["Language Modules\n(lang_XX.py files)"]
        
        n2w -->|"accesses"| cc
        cc -->|"instantiates"| langs
    end
    
    subgraph "Language Selection Process"
        input["Input: lang parameter"]
        check1["Check if full language code exists"]
        check2["Check if first 2 letters exist"]
        error["Raise NotImplementedError"]
        select["Select converter class"]
        
        input --> check1
        check1 -->|"Yes"| select
        check1 -->|"No"| check2
        check2 -->|"Yes"| select
        check2 -->|"No"| error
    end
```

Sources: [num2words/__init__.py:30-87](), [num2words/__init__.py:92-99]()

### Currently Supported Languages

The library supports the following languages:

| Language Code | Language               | Regional Variants                               |
|---------------|------------------------|------------------------------------------------|
| am            | Amharic                |                                                |
| ar            | Arabic                 |                                                |
| az            | Azerbaijani            |                                                |
| be            | Belarusian             |                                                |
| bn            | Bengali                |                                                |
| ca            | Catalan                |                                                |
| ce            | Chechen                |                                                |
| cs            | Czech                  |                                                |
| cy            | Welsh                  |                                                |
| da            | Danish                 |                                                |
| de            | German                 |                                                |
| en            | English                | en_IN (Indian), en_NG (Nigerian)               |
| eo            | Esperanto              |                                                |
| es            | Spanish                | es_CO, es_CR, es_GT, es_NI, es_VE              |
| fa            | Persian                |                                                |
| fi            | Finnish                |                                                |
| fr            | French                 | fr_BE (Belgian), fr_CH (Swiss), fr_DZ (Algerian) |
| he            | Hebrew                 |                                                |
| hu            | Hungarian              |                                                |
| id            | Indonesian             |                                                |
| is            | Icelandic              |                                                |
| it            | Italian                |                                                |
| ja            | Japanese               |                                                |
| kn            | Kannada                |                                                |
| ko            | Korean                 |                                                |
| kz            | Kazakh                 |                                                |
| lt            | Lithuanian             |                                                |
| lv            | Latvian                |                                                |
| nl            | Dutch                  |                                                |
| no            | Norwegian              |                                                |
| pl            | Polish                 |                                                |
| pt            | Portuguese             | pt_BR (Brazilian)                              |
| ro            | Romanian               |                                                |
| ru            | Russian                |                                                |
| sk            | Slovak                 |                                                |
| sl            | Slovenian              |                                                |
| sr            | Serbian                |                                                |
| sv            | Swedish                |                                                |
| te            | Telugu                 |                                                |
| tet           | Tetum                  |                                                |
| tg            | Tajik                  |                                                |
| th            | Thai                   |                                                |
| tr            | Turkish                |                                                |
| uk            | Ukrainian              |                                                |
| vi            | Vietnamese             |                                                |

Sources: [num2words/__init__.py:20-28](), [num2words/__init__.py:30-87]()

## Language Implementation Architecture

Each language in the num2words library is implemented as a separate module file (`lang_XX.py`) containing a language-specific class that inherits from common base classes. This design ensures consistency while allowing for language-specific customization.

### Class Hierarchy

```mermaid
classDiagram
    class Num2Word_EU {
        +setup()
        +to_cardinal(number)
        +to_ordinal(number)
        +to_ordinal_num(number)
        +to_year(number)
        +to_currency(number)
        +base_setup()
        +set_high_numwords()
        +set_mid_numwords()
    }
    
    class Num2Word_XX {
        +setup()
        +to_cardinal(number)
        +to_ordinal(number)
        +language_specific_methods()
    }
    
    class Num2Word_XX_Regional {
        +setup()
        +override_methods()
    }
    
    Num2Word_EU <|-- Num2Word_XX: extends
    Num2Word_XX <|-- Num2Word_XX_Regional: extends
```

Sources: [num2words/README.md:6-11](), [num2words/__init__.py:30-87]()

## Language Selection Mechanism

When the `num2words()` function is called, it selects the appropriate language converter based on the provided language code. The function implements a fallback mechanism to handle partial matches.

```mermaid
flowchart TD
    start["num2words(number, lang='xx')"] --> lang_check{"Is lang in\nCONVERTER_CLASSES?"}
    lang_check -->|"Yes"| get_conv["Get converter for lang"]
    lang_check -->|"No"| try_short{"Try lang[:2]\nin CONVERTER_CLASSES?"}
    try_short -->|"Yes"| get_conv
    try_short -->|"No"| error["Raise NotImplementedError"]
    get_conv --> convert["Convert number using\nappropriate method"]
    convert --> return["Return text result"]
```

Sources: [num2words/__init__.py:92-111]()

### Language Selection Process Detail

1. The `num2words()` function receives a language code parameter (`lang`)
2. It first tries to find an exact match in the `CONVERTER_CLASSES` dictionary
3. If no exact match is found, it attempts to match the first two characters of the language code
4. If still no match is found, it raises a `NotImplementedError`
5. Once a converter is found, it calls the appropriate method based on the conversion type

Sources: [num2words/__init__.py:92-99]()

## Language Implementation Features

### Required Methods

Each language implementation must provide at minimum:

- `to_cardinal(number)`: Converts a number to its cardinal representation (e.g., "one hundred twenty-three")
- `to_ordinal(number)`: Converts a number to its ordinal representation (e.g., "one hundred twenty-third")

### Optional Methods

Languages may also implement additional conversion methods:

- `to_ordinal_num(number)`: Returns the number with ordinal suffix (e.g., "123rd")
- `to_year(number)`: Formats a number as a year (e.g., "nineteen ninety-nine")
- `to_currency(number)`: Formats a number as currency (e.g., "one hundred twenty-three dollars")

Sources: [num2words/__init__.py:89](), [num2words/README.md:8-11]()

### Language-Specific Parameters

Many language implementations support additional parameters to handle language-specific features:

```mermaid
graph TD
    subgraph "Language-Specific Parameters"
        gender["Gender\n(masculine/feminine/neuter)"]
        formality["Formality\n(formal/informal)"]
        currency["Currency Type\n(EUR/USD/etc.)"]
        inflection["Grammatical Inflection\n(nominative/genitive/etc.)"]
    end
    
    lang["Language Implementation"] --> gender
    lang --> formality
    lang --> currency
    lang --> inflection
```

Sources: [num2words/README.md:43-51]()

## Regional Variants

The library supports regional variants of languages to account for differences in number representation across regions that share a common language.

### Regional Variant Implementation

Regional variants are typically implemented by extending the base language class and overriding specific methods to change behavior.

```mermaid
flowchart TD
    subgraph "Regional Variant Structure"
        base["Base Language\n(e.g., lang_EN.Num2Word_EN)"]
        regional1["Regional Variant 1\n(e.g., lang_EN_IN.Num2Word_EN_IN)"]
        regional2["Regional Variant 2\n(e.g., lang_EN_NG.Num2Word_EN_NG)"]
        
        base --> regional1
        base --> regional2
    end
    
    register["CONVERTER_CLASSES Dictionary"]
    register -->|"'en': "| base
    register -->|"'en_IN': "| regional1
    register -->|"'en_NG': "| regional2
```

Sources: [num2words/__init__.py:30-87]()

## Conversion Types

The library supports several types of number-to-word conversions, accessible through the `to` parameter of the `num2words()` function:

| Conversion Type | Description | Example |
|-----------------|-------------|---------|
| cardinal | Basic number words | one hundred twenty-three |
| ordinal | Ordinal number words | one hundred twenty-third |
| ordinal_num | Number with ordinal suffix | 123rd |
| year | Year format | nineteen ninety-nine |
| currency | Currency format | one hundred twenty-three dollars |

Sources: [num2words/__init__.py:89](), [num2words/__init__.py:104-111]()

## Integration with num2words Function

The main `num2words()` function serves as the central interface for all language converters. It handles language selection, number parsing, and dispatches to the appropriate conversion method.

```mermaid
graph TD
    subgraph "num2words Function Flow"
        input["Input:\n- number\n- lang\n- to\n- kwargs"]
        lang_select["Select Language Converter"]
        parse["Parse Number\n(if string)"]
        convert["Call Converter Method:\nto_cardinal, to_ordinal, etc."]
        output["Return Word Representation"]
        
        input --> lang_select
        lang_select --> parse
        parse --> convert
        convert --> output
    end
```

Sources: [num2words/__init__.py:92-111]()

---

# Page: Adding New Languages

# Adding New Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [num2words/README.md](num2words/README.md)

</details>



This document provides detailed instructions for extending the num2words library with support for additional languages. It covers the process of creating new language modules, implementing required methods, and integrating them into the main library. For information on using existing language support, see [Language Support](#3.2) and for general usage guidance, see [Num2words Usage Guide](#3.4).

## Overview

The num2words library is designed to be extensible, allowing developers to add new language modules that implement number-to-word conversion logic specific to their target language. Adding a new language involves creating a language module file, implementing required conversion methods, and registering the new language with the library's main module.

```mermaid
flowchart TD
    A["Create lang_NN.py file"] --> B["Implement Num2Word_NN class"]
    B --> C["Implement required methods"]
    C --> D["Register in __init__.py"]
    D --> E["Test the implementation"]
    
    subgraph "Required Methods"
        F["to_cardinal()"]
        G["to_ordinal()"]
        H["Optional specialized methods"]
    end
    
    C --> F
    C --> G
    C --> H
```

Sources: [num2words/README.md:1-16]()

## File Structure and Naming Convention

When adding a new language, you must create a Python module file following this naming convention:

- File name: `lang_NN.py` where `NN` is the ISO 639-1 or ISO 639-3 language code
- Class name: `Num2Word_NN` where `NN` is the same language code

The file should be placed in the root of the num2words package directory.

```mermaid
graph TD
    subgraph "num2words Package"
        A["__init__.py"]
        B["lang_EU.py\n(Base class)"]
        C["lang_EN.py\n(English)"]
        D["lang_FR.py\n(French)"]
        E["lang_NN.py\n(Your new language)"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        
        B --> C
        B --> D
        B --> E
    end
```

Sources: [num2words/README.md:3-4]()

## Creating a Language Module

To create a language module, follow these steps:

1. Create a new file named `lang_NN.py` (replace `NN` with your language code)
2. Import the base class `Num2Word_EU` from the European language module
3. Create a new class that inherits from `Num2Word_EU`
4. Implement the required methods

Here's the basic structure of a language module:

```
from .lang_EU import Num2Word_EU

class Num2Word_NN(Num2Word_EU):
    def setup(self):
        Num2Word_EU.setup(self)
        # Set up language-specific variables here
        
    def to_cardinal(self, number):
        # Convert number to cardinal representation
        pass
        
    def to_ordinal(self, number):
        # Convert number to ordinal representation
        pass
```

The class must inherit from `Num2Word_EU` and implement at least the `to_cardinal()` and `to_ordinal()` methods.

Sources: [num2words/README.md:6-41]()

## Required Methods

Each language module must implement at least the following two methods:

| Method | Purpose | Parameter | Return Type |
|--------|---------|-----------|-------------|
| `to_cardinal(self, number)` | Converts a number to its cardinal representation (e.g., "twenty-three") | `number` (int) | str |
| `to_ordinal(self, number)` | Converts a number to its ordinal representation (e.g., "twenty-third") | `number` (int) | str |

The implementation of these methods will vary depending on the rules of the target language. You can add as many auxiliary methods as needed to make your code efficient and readable.

Sources: [num2words/README.md:6-11](), [num2words/README.md:30-40]()

## Language-Specific Parameters

Many languages have specific requirements for number conversion, such as grammatical gender, formality levels, or case variations. You can add additional parameters to your methods to handle these variations:

```
def to_cardinal(self, number, gender='m', formal=False):
    # Implement conversion with gender and formality variations
    pass

def to_ordinal(self, number, gender='m'):
    # Implement conversion with gender variations
    pass
```

Make sure to document these parameters and provide appropriate default values.

Sources: [num2words/README.md:43-51]()

## Class Hierarchy and Inheritance

The num2words library uses a class hierarchy for language implementations, with most language classes inheriting from the `Num2Word_EU` base class. This allows for code reuse and standardized interfaces.

```mermaid
classDiagram
    class Num2Word_EU {
        +setup()
        +to_cardinal(number)
        +to_ordinal(number)
        +to_currency(val, currency)
        +to_year(val)
    }
    
    class Num2Word_NN {
        +setup()
        +to_cardinal(number)
        +to_ordinal(number)
        +custom_methods()
    }
    
    Num2Word_EU <|-- Num2Word_NN
```

When implementing a new language, you can:
1. Override methods from the base class that need different behavior
2. Extend the base class with additional methods specific to your language
3. Reuse common logic from the base class where appropriate

Sources: [num2words/README.md:23-28]()

## Registering Your Language Module

To integrate your new language into the num2words library, you need to:

1. Add your module to the import list in `num2words/__init__.py`
2. Add your language to the `CONVERTER_CLASSES` dictionary in the same file

```
# In num2words/__init__.py
from . import lang_NN  # Add import for your language module

CONVERTER_CLASSES = {
    # Existing languages...
    'nn': lang_NN.Num2Word_NN(),  # Add your language
}
```

Replace `'nn'` with your language code. This enables users to select your language using this code when calling the `num2words()` function.

Sources: [num2words/README.md:13-16]()

## Testing and Validation

Before submitting your language implementation, you should test it thoroughly to ensure it handles all expected cases correctly.

### Basic Testing

Test your implementation with various numbers, including:
- Zero
- Single-digit numbers
- Double-digit numbers
- Large numbers
- Negative numbers
- Special cases specific to your language

### Formal Validation

For code validation and to ensure your contribution meets the project requirements:

1. Install the test requirements:
   ```
   pip install -r requirements-test.txt
   ```

2. Run the tests using `tox`:
   ```
   tox
   ```

3. Check code coverage:
   ```
   python3 -m coverage report -m
   ```

This ensures your code follows the project's style guidelines and that all parts of your code are tested.

Sources: [num2words/README.md:55-69]()

## Examples from Existing Implementations

When implementing a new language, it can be helpful to examine existing language implementations for guidance. The num2words repository contains many language modules that can serve as examples, each with its own approach to handling language-specific requirements.

```mermaid
graph TD
    A["num2words()"] --> B["CONVERTER_CLASSES"]
    B --> C["lang_EN.Num2Word_EN"]
    B --> D["lang_FR.Num2Word_FR"]
    B --> E["lang_DE.Num2Word_DE"]
    B --> F["lang_NN.Num2Word_NN\n(Your new language)"]
    
    subgraph "Implementation Pattern"
        G["Base class methods"] --> H["Language-specific methods"]
        H --> I["Cardinal conversion"]
        H --> J["Ordinal conversion"]
        H --> K["Currency conversion"]
        H --> L["Year conversion"]
    end
```

Common patterns include:
- Breaking down numbers into manageable units (hundreds, thousands, etc.)
- Handling special cases (teens, zero, negative numbers)
- Managing gender and case variations
- Implementing specialized conversions (currency, years, etc.)

Sources: [num2words/README.md:53]()

## Best Practices

When implementing a new language module, consider these best practices:

1. **Documentation**: Include comments explaining language-specific rules and edge cases
2. **Modularization**: Break complex conversion logic into smaller, reusable methods
3. **Comprehensive Testing**: Test all number ranges and special cases
4. **Consistency**: Follow the structure of existing language modules
5. **Error Handling**: Include appropriate error handling for input validation

By following these guidelines, you can create a robust language implementation that integrates seamlessly with the num2words library.

Sources: [num2words/README.md:43-53]()

## Conclusion

Adding support for a new language to the num2words library involves creating a language-specific module, implementing required conversion methods, and registering the language with the main library. By following the steps and best practices outlined in this document, you can extend the library's capabilities to support additional languages, making it more versatile and useful for a wider range of applications.

For more information on using the library after implementation, see the [Num2words Usage Guide](#3.4).

---

# Page: Num2words Usage Guide

# Num2words Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [num2words/__init__.py](num2words/__init__.py)

</details>



## Purpose and Scope

This guide provides comprehensive instructions for using the num2words library, which converts numerical values into their word representations. The library has been optimized by MiniMax for robust performance in text-to-audio training and inference processes. For information about the architecture of num2words, see [Num2words Architecture](#3.1). For details on language support, see [Language Support](#3.2).

## Installation and Import

To use num2words in your project, place the num2words directory in your project structure and import it as follows:

```python
from path.to.num2words import num2words
```

Sources: [README.md:23-25]()

## Basic Usage

The core function of the library is `num2words()`, which converts a numerical value to its word representation:

```python
# Convert integer to words (default: English cardinal numbers)
result = num2words(42)  # returns "forty-two"

# Convert float to words
result = num2words(42.75)  # returns "forty-two point seven five"
```

### Processing Flow

```mermaid
flowchart LR
    input["Number Input"] --> func["num2words()"]
    func --> lang["Language Selection"]
    lang --> converter["Language Converter"]
    converter --> type["Conversion Type"]
    type --> output["Word Output"]
```

Sources: [num2words/__init__.py:92-111]()

## Function Parameters

The `num2words()` function accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `number` | int, float, str | (required) | The number to convert |
| `lang` | str | 'en' | Language code for conversion |
| `to` | str | 'cardinal' | Conversion type |
| `ordinal` | bool | False | Backward compatibility for ordinal conversion |
| `**kwargs` | dict | {} | Additional language-specific parameters |

### Parameter Details

#### number
Can be an integer, float, or string. If a string is provided, it will be converted to a number using the language-specific `str_to_number` method.

#### lang
Language code for the conversion (e.g., 'en' for English, 'fr' for French). If the specified language is not supported, the function tries to use the first two characters of the code. If that fails, a `NotImplementedError` is raised.

#### to
Specifies the conversion type. Must be one of:
- 'cardinal' (e.g., "forty-two")
- 'ordinal' (e.g., "forty-second")
- 'ordinal_num' (e.g., "42nd")
- 'year' (e.g., "nineteen ninety-nine")
- 'currency' (e.g., "forty-two dollars")

Sources: [num2words/__init__.py:89-111]()

## Language Support

The library supports a wide range of languages. Each language has its own converter class that implements language-specific conversion rules.

```mermaid
flowchart TD
    num2words["num2words() function"] --> langs["Language Selection"]
    
    langs --> en["English (en)"]
    langs --> fr["French (fr)"]
    langs --> es["Spanish (es)"]
    langs --> de["German (de)"]
    langs --> ja["Japanese (ja)"]
    langs --> ko["Korean (ko)"]
    langs --> ru["Russian (ru)"]
    langs --> others["... and 40+ others"]
    
    en --> enConv["lang_EN.Num2Word_EN"]
    fr --> frConv["lang_FR.Num2Word_FR"]
    es --> esConv["lang_ES.Num2Word_ES"]
    
    subgraph "Conversion Types"
        enConv --> to_cardinal
        enConv --> to_ordinal
        enConv --> to_currency
        enConv --> to_year
    end
```

### Supported Languages

The library supports over 40 languages, including:
- English (en)
- French (fr, fr_BE, fr_CH, fr_DZ)
- Spanish (es, es_CO, es_CR, es_GT, es_NI, es_VE)
- German (de)
- Japanese (ja)
- Korean (ko)
- Russian (ru)
- Chinese
- Arabic (ar)
- And many more

For a complete list of supported languages, refer to the `CONVERTER_CLASSES` dictionary in [num2words/__init__.py:30-87]().

Sources: [num2words/__init__.py:30-87]()

## Conversion Examples

### Cardinal Numbers (Default)

```python
num2words(42)  # "forty-two"
num2words(42, lang='fr')  # "quarante-deux"
num2words(42, lang='es')  # "cuarenta y dos"
```

### Ordinal Numbers

```python
num2words(42, to='ordinal')  # "forty-second"
num2words(42, to='ordinal', lang='fr')  # "quarante-deuxième"
```

### Ordinal Numbers with Digits

```python
num2words(42, to='ordinal_num')  # "42nd"
num2words(42, to='ordinal_num', lang='fr')  # "42e"
```

### Years

```python
num2words(1999, to='year')  # "nineteen ninety-nine"
num2words(2023, to='year')  # "twenty twenty-three"
```

### Currency

```python
num2words(42.75, to='currency')  # "forty-two dollars and seventy-five cents"
num2words(42.75, to='currency', lang='fr')  # "quarante-deux euros et soixante-quinze centimes"
```

## Error Handling

The num2words library has been optimized by MiniMax to improve error handling and robustness:

1. **Language Fallback**: If a specific language variant is not supported, the function attempts to use the base language (first two characters of the language code).

2. **Type Conversion**: String inputs are automatically converted to numbers using language-specific converters.

3. **Validation**: The function checks if the requested conversion type is supported, raising a `NotImplementedError` if not.

```mermaid
flowchart TD
    start["num2words() Call"] --> langCheck{"Is language\nsupported?"}
    
    langCheck -- Yes --> convertType{"Is conversion\ntype supported?"}
    langCheck -- No --> fallback["Try base language\n(first 2 letters)"]
    
    fallback --> fallbackCheck{"Is base language\nsupported?"}
    fallbackCheck -- Yes --> convertType
    fallbackCheck -- No --> error1["Raise\nNotImplementedError"]
    
    convertType -- Yes --> inputCheck{"Is input a string?"}
    convertType -- No --> error2["Raise\nNotImplementedError"]
    
    inputCheck -- Yes --> strConvert["Convert string to number"]
    inputCheck -- No --> convert["Convert number to words"]
    
    strConvert --> convert
    convert --> return["Return result"]
```

Sources: [num2words/__init__.py:92-111]()

## Advanced Usage

### Custom Parameters

Some language converters accept additional parameters that can be passed as keyword arguments:

```python
# Example with currency - specify the currency unit
num2words(42.75, to='currency', lang='en', currency='EUR')  # "forty-two euros and seventy-five cents"
```

### Integration with Text-to-Audio Systems

In text-to-audio applications, num2words can be used to normalize numerical text for more natural speech synthesis:

```mermaid
flowchart LR
    input["Text Input"] --> preproc["Text Preprocessing"]
    preproc --> numDetect["Number Detection"]
    numDetect --> num2words["num2words Conversion"]
    num2words --> merged["Normalized Text"]
    merged --> tts["Text-to-Audio Model"]
    tts --> audio["Audio Output"]
```

#### Example Integration

```python
def normalize_text_for_tts(text):
    # Regular expression to find numbers in text
    import re
    
    def replace_number(match):
        number = match.group(0)
        try:
            # Convert to words using num2words
            return num2words(number)
        except:
            # Return original if conversion fails
            return number
    
    # Replace all numbers with their word representation
    normalized_text = re.sub(r'\b\d+(\.\d+)?\b', replace_number, text)
    return normalized_text

# Usage example
text = "There are 42 students in the classroom, and 3.14 is an approximation of pi."
normalized = normalize_text_for_tts(text)
# Result: "There are forty-two students in the classroom, and three point one four is an approximation of pi."
```

## Performance Considerations

The num2words library optimized by MiniMax includes improvements in:

1. **Error handling**: Graceful handling of edge cases
2. **Robustness**: Better stability for various inputs
3. **Performance**: Optimized for text-to-audio applications

This makes it particularly suitable for production environments where reliability is critical.

## Summary

The num2words library provides a powerful and flexible way to convert numerical values into their word representations across many languages and formats. The optimized version in the Audio Tools repository enhances robustness and error handling, making it ideal for text-to-audio applications.

For information on extending the library with support for additional languages, see [Adding New Languages](#3.3).

Sources: [README.md:1-32](), [num2words/__init__.py:1-111]()

---

# Page: Integration Guide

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

# Page: Text-to-Audio Integration

# Text-to-Audio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to effectively integrate the korean_romanizer and num2words libraries into text-to-audio systems. It covers integration patterns, specific considerations for text preprocessing, and best practices for both training and inference pipelines. For information about specific robustness improvements made to these libraries, see [Robustness Improvements](#4.2).

## Integration Overview

The korean_romanizer and num2words libraries serve as essential text preprocessing components in text-to-audio workflows. They convert Korean text and numerical expressions into forms that are more suitable for audio generation.

### High-Level Integration Architecture

```mermaid
flowchart LR
    subgraph "Text-to-Audio System"
        direction TB
        rawText["Raw Text Input"] --> textProc["Text Processing"]
        textProc --> audioGen["Audio Generation"]
        audioGen --> audioOut["Audio Output"]
        
        subgraph "Text Processing"
            direction TB
            krProc["Korean Text Processing"]
            numProc["Numerical Text Processing"]
        end
    end
    
    subgraph "Audio Tools Libraries"
        kr["korean_romanizer"]
        n2w["num2words"]
    end
    
    krProc --> kr
    numProc --> n2w
```

The diagram illustrates how text preprocessing in a text-to-audio system needs to handle specialized text formats before audio generation can occur.

Sources: README.md

### Component Integration Flow

```mermaid
flowchart TB
    subgraph "Text Preprocessing Pipeline"
        direction LR
        input["Input Text"] --> tokenize["Tokenize Text"]
        tokenize --> identify["Identify Special Text"]
        identify --> process["Process Special Cases"]
        process --> normalize["Normalize Text"]
        normalize --> output["Processed Text"]
        
        subgraph "Special Case Processing"
            direction TB
            koreanText["Korean Text"] --> koreanRom["Romanizer.romanize()"]
            numbers["Numbers"] --> num2w["num2words()"]
        end
        
        identify --> koreanText
        identify --> numbers
        koreanRom --> process
        num2w --> process
    end
```

Sources: README.md

## Integration Patterns

### Korean Romanizer Integration

The Korean Romanizer is used to convert Korean Hangul text into romanized form that can be processed by text-to-audio systems.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Rom as "Romanizer"
    participant Pron as "Pronouncer"
    participant Syl as "Syllable"
    
    App->>Rom: Create Romanizer(korean_text)
    App->>Rom: romanize()
    Rom->>Pron: Create Pronouncer(korean_text)
    Pron->>Syl: Process syllables
    Syl-->>Pron: Return processed syllables
    Pron-->>Rom: Return pronounced text
    Rom-->>App: Return romanized text
```

The implementation code typically follows this pattern:

```python
from path.to.korean_romanizer.romanizer import Romanizer

def preprocess_korean_text(text):
    romanizer = Romanizer(text)
    romanized_text = romanizer.romanize()
    return romanized_text
```

Sources: README.md

### Num2words Integration

The num2words library converts numerical values to their word representations, which is essential for proper vocalization.

```mermaid
flowchart TB
    subgraph "Num2words Processing Flow"
        input["Number Input (42)"] --> detect["Detect Number Type"]
        detect --> convert["Convert to Words"]
        convert --> format["Apply Format"]
        format --> output["Word Output ('forty-two')"]
        
        subgraph "Conversion Types"
            format -- "Cardinal" --> cardinal["'42' → 'forty-two'"]
            format -- "Ordinal" --> ordinal["'42' → 'forty-second'"]
            format -- "Currency" --> currency["'42' → 'forty-two dollars'"]
            format -- "Year" --> year["'1984' → 'nineteen eighty-four'"]
        end
    end
```

Basic implementation example:

```python
from path.to.num2words import num2words

def preprocess_numbers(text):
    # Process tokens that might be numbers
    words = []
    for token in text.split():
        if token.isdigit():
            words.append(num2words(int(token)))
        else:
            words.append(token)
    return ' '.join(words)
```

Sources: README.md

## Complete Text-to-Audio Preprocessing Pipeline

A comprehensive text preprocessing pipeline for text-to-audio systems usually includes multiple steps:

```mermaid
flowchart LR
    input["Input Text"] --> cleanup["Clean Up Text"]
    cleanup --> expand["Expand Abbreviations"]
    expand --> numbers["Convert Numbers"]
    numbers --> korean["Romanize Korean"]
    korean --> normalize["Final Normalization"]
    normalize --> output["Processed Text for Audio"]
    
    subgraph "Audio Tools Integration Points"
        numbers -- "Uses" --> n2w["num2words()"]
        korean -- "Uses" --> kr["Romanizer.romanize()"]
    end
```

Sources: README.md

### Implementation Example

Here's a more complete implementation example showing how both libraries are integrated:

```python
from path.to.korean_romanizer.romanizer import Romanizer
from path.to.num2words import num2words
import re

class TextToAudioPreprocessor:
    def __init__(self, lang='en'):
        self.lang = lang
        
    def preprocess(self, text):
        # 1. Basic cleanup
        text = self._cleanup(text)
        
        # 2. Expand abbreviations
        text = self._expand_abbreviations(text)
        
        # 3. Convert numbers to words
        text = self._convert_numbers(text)
        
        # 4. Romanize Korean text if present
        text = self._romanize_korean(text)
        
        # 5. Final normalization
        text = self._normalize(text)
        
        return text
    
    def _cleanup(self, text):
        # Remove extra whitespace, normalize punctuation, etc.
        return text.strip()
    
    def _expand_abbreviations(self, text):
        # Expand common abbreviations
        return text
    
    def _convert_numbers(self, text):
        # Find numbers and convert them to words
        def replace_num(match):
            num = match.group(0)
            try:
                return num2words(int(num), lang=self.lang)
            except:
                return num
                
        return re.sub(r'\b\d+\b', replace_num, text)
    
    def _romanize_korean(self, text):
        # Check if text contains Korean characters
        # This is a simplified check - would need proper implementation
        if any(ord(char) >= 0xAC00 and ord(char) <= 0xD7A3 for char in text):
            try:
                romanizer = Romanizer(text)
                return romanizer.romanize()
            except:
                return text
        return text
    
    def _normalize(self, text):
        # Final normalization steps
        return text
```

Sources: README.md

## Integration in Training vs. Inference

### Training Pipeline Integration

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        dataset["Training Dataset"] --> preprocess["Text Preprocessing"]
        preprocess --> features["Feature Extraction"]
        features --> train["Model Training"]
        
        subgraph "Text Preprocessing"
            text["Raw Text"] --> tokenize["Tokenization"]
            tokenize --> numbers["Number Conversion"]
            numbers --> korean["Korean Romanization"]
            korean --> normalize["Normalization"]
            normalize --> processed["Processed Text"]
        end
    end
```

When integrating these libraries in a training pipeline:

1. **Consistency** is critical - all training data must be processed with identical steps
2. **Batch processing** is more efficient than processing individual examples
3. **Error handling** should log issues but continue processing the dataset

Sources: README.md

### Inference Pipeline Integration

```mermaid
flowchart TB
    subgraph "Inference Pipeline"
        input["User Input"] --> validate["Input Validation"]
        validate --> preprocess["Text Preprocessing"]
        preprocess --> generate["Audio Generation"]
        generate --> output["Audio Output"]
        
        subgraph "Text Preprocessing"
            text["Raw Text"] --> cache["Check Cache"]
            cache -- "Cache Miss" --> process["Process Text"]
            process --> numbers["Convert Numbers"]
            numbers --> korean["Romanize Korean"]
            korean --> store["Store in Cache"]
            store --> processed["Processed Text"]
            cache -- "Cache Hit" --> processed
        end
    end
```

For inference pipelines:

1. **Performance** is often more critical than in training
2. **Caching** can improve response times for repeated inputs
3. **Graceful degradation** is essential - if preprocessing fails, fall back to reasonable alternatives

Sources: README.md

## Performance Considerations

### Optimizing Processing Speed

For real-time text-to-audio applications, processing speed is critical. Consider these optimizations:

1. **Caching processed results** for common inputs
2. **Selective processing** - only apply romanization to Korean text segments
3. **Parallelization** for batch processing of multiple texts

Implementation example of a simple caching wrapper:

```python
class CachedTextProcessor:
    def __init__(self, max_cache_size=1000):
        self.cache = {}
        self.max_cache_size = max_cache_size
        
    def process_text(self, text):
        if text in self.cache:
            return self.cache[text]
        
        # Process text with korean_romanizer and num2words
        processed = self._do_processing(text)
        
        # Manage cache size
        if len(self.cache) >= self.max_cache_size:
            # Remove oldest entry (simple implementation)
            self.cache.pop(next(iter(self.cache)))
            
        # Store in cache
        self.cache[text] = processed
        return processed
    
    def _do_processing(self, text):
        # Implementation of text processing with both libraries
        # [...]
        return processed_text
```

Sources: README.md

## Error Handling and Robustness

When integrating these libraries into production systems, robust error handling is essential:

```python
def safe_romanize(text):
    try:
        romanizer = Romanizer(text)
        return romanizer.romanize()
    except Exception as e:
        logger.warning(f"Failed to romanize text: {e}")
        return text  # Fall back to original text

def safe_num2words(number, **kwargs):
    try:
        return num2words(number, **kwargs)
    except Exception as e:
        logger.warning(f"Failed to convert number to words: {e}")
        return str(number)  # Fall back to original number as string
```

Key robustness considerations:
- Always implement fallback mechanisms
- Log errors but avoid stopping the pipeline
- Validate inputs before processing
- Handle edge cases like empty strings, very large numbers, etc.

Sources: README.md

## Complex Integration Scenarios

### Mixed Language Text

When processing text with multiple languages, implement language detection and specialized processing:

```python
def process_mixed_language(text):
    # Segment text by language (simplified example)
    segments = []
    current_segment = []
    current_lang = detect_language(text[0])
    
    for char in text:
        char_lang = detect_language(char)
        if char_lang != current_lang:
            segments.append((''.join(current_segment), current_lang))
            current_segment = [char]
            current_lang = char_lang
        else:
            current_segment.append(char)
    
    # Process last segment
    if current_segment:
        segments.append((''.join(current_segment), current_lang))
    
    # Process each segment according to its language
    processed_segments = []
    for segment, language in segments:
        if language == 'korean':
            processed = safe_romanize(segment)
        else:
            processed = segment
        processed_segments.append(processed)
    
    return ''.join(processed_segments)
```

### Context-Aware Number Processing

Different number formats may be required based on context:

```python
def process_numbers_with_context(text, lang='en'):
    # This is a simplified example
    # Real implementation would need more sophisticated context detection
    
    # Process dates - convert day numbers to ordinals
    date_pattern = r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d+)'
    
    def date_replacement(match):
        month = match.group(1)
        day = match.group(2)
        return f"{month} {num2words(int(day), to='ordinal', lang=lang)}"
    
    text = re.sub(date_pattern, date_replacement, text)
    
    # Process years differently than regular numbers
    year_pattern = r'\b(19|20)\d{2}\b'
    
    def year_replacement(match):
        year = match.group(0)
        return num2words(int(year), to='year', lang=lang)
    
    text = re.sub(year_pattern, year_replacement, text)
    
    # Process remaining numbers as cardinal numbers
    # [...]
    
    return text
```

Sources: README.md

## Conclusion

Proper integration of the korean_romanizer and num2words libraries is essential for creating high-quality text-to-audio systems. By following the patterns and considerations outlined in this document, you can ensure that your text preprocessing pipeline effectively handles multilingual text and numerical expressions, resulting in more natural and accurate audio output.

For more information about the specific robustness improvements made to these libraries, refer to the [Robustness Improvements](#4.2) documentation.

---

# Page: Robustness Improvements

# Robustness Improvements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [korean_romanizer/pronouncer.py](korean_romanizer/pronouncer.py)
- [korean_romanizer/romanizer.py](korean_romanizer/romanizer.py)
- [num2words/__init__.py](num2words/__init__.py)

</details>



## Purpose and Scope

This document details the specific modifications made to the korean_romanizer and num2words libraries to enhance their error handling, edge case management, and overall stability for text-to-audio applications. These improvements ensure reliable performance in production environments where unexpected inputs or processing errors could otherwise impair system function.

For information about how to integrate these libraries with text-to-audio systems, see [Text-to-Audio Integration](#4.1).

## Overview of Robustness Enhancement Approach

The robustness improvements follow these key principles:

1. **Defensive programming** - Adding proper validation and error handling
2. **Edge case management** - Identifying and handling unusual inputs
3. **Graceful degradation** - Providing reasonable fallbacks when optimal processing is not possible
4. **Stability prioritization** - Ensuring consistent behavior over strict linguistic correctness in ambiguous cases

```mermaid
flowchart TD
    subgraph "Robustness Enhancement Strategy"
        Input["Input Text"] --> Validation["Input Validation"]
        Validation --> EdgeDetection["Edge Case Detection"]
        EdgeDetection --> Processing["Processing with Error Handling"]
        Processing --> FallbackMechanisms["Fallback Mechanisms"]
        FallbackMechanisms --> GracefulOutput["Graceful Output"]
    end
```

Sources: [README.md:10-11]()

## Korean Romanizer Robustness Improvements

### Error Handling Enhancements

The korean_romanizer library has been enhanced with robust error handling throughout the pronunciation and romanization pipeline:

1. **Try-except blocks in Pronouncer**: Added to prevent crashes when processing syllables with unusual structures or when encountering index errors.
   
2. **Null syllable handling**: The `final_substitute` method now properly checks for `None` values and empty syllables before attempting to process them.

3. **AttributeError prevention**: Added checks to handle potential AttributeError exceptions when accessing syllable components.

4. **Edge case handling for double consonant finals**: Added protection against malformed or incomplete sentences where double consonant finals might appear at the end.

```mermaid
flowchart TD
    subgraph "Korean Romanizer Error Handling"
        Input["Korean Text Input"] --> SyllableCheck["Check Valid Syllables"]
        SyllableCheck -->|Valid| NormalPath["Normal Processing"]
        SyllableCheck -->|Invalid| SafeHandling["Safe Character Handling"]
        
        NormalPath --> TryProcess["Try Processing w/ Exception Handling"]
        TryProcess -->|Success| Romanized["Romanized Output"]
        TryProcess -->|Error| Fallback["Fallback to Original Character"]
        SafeHandling --> Fallback
        Fallback --> Romanized
    end
```

Sources: [korean_romanizer/pronouncer.py:21-126](), [korean_romanizer/romanizer.py:100-145]()

### Specific Code Improvements

#### Enhanced Syllable Checking

The Pronouncer class now includes protective checks:

1. Empty syllable validation:
```python
if not syllable:
    continue
```

2. Error-protected access to next syllables:
```python
try:
    next_syllable = self._syllables[idx+1]
except IndexError:
    next_syllable = None
```

3. Protected attribute access:
```python
try:
    final_is_before_C = syllable.final and next_syllable and next_syllable.initial not in (
        None, NULL_CONSONANT)
except AttributeError:
    final_is_before_C = False
```

#### Romanizer Robustness

The Romanizer class has been improved to:

1. Handle incomplete syllables gracefully
2. Pass through unprocessable characters without causing errors
3. Safely process edge cases in Korean text that may not follow standard rules

```mermaid
classDiagram
    class Romanizer {
        +text: String
        +romanize(han_sylla): String
    }
    
    class Pronouncer {
        +_syllables: Array
        +pronounced: String
        +final_substitute(): Array
        -try/except blocks
        -null checks
        -edge case handling
    }
    
    class Syllable {
        +char: Character
        +initial: Character
        +medial: Character
        +final: Character
        +is_hangul(char): Boolean
    }
    
    Romanizer --> Pronouncer: uses
    Pronouncer --> Syllable: processes
    
    note for Romanizer "Enhanced error handling for\nnon-standard input"
    note for Pronouncer "Robust handling of edge cases\nin pronunciation rules"
    note for Syllable "Safe decomposition of\nKorean characters"
```

Sources: [korean_romanizer/pronouncer.py:21-126](), [korean_romanizer/romanizer.py:100-145]()

## Num2words Robustness Improvements

### Language Support Validation

The num2words library has been enhanced to gracefully handle language code validation:

1. **Two-stage language resolution**: Attempts to match the full language code first, then falls back to the 2-letter language code
2. **Clear error reporting**: Raises appropriate exceptions when a language is not supported
3. **String number handling**: Added support for handling string representations of numbers

```mermaid
flowchart TD
    subgraph "Num2words Language Resolution"
        Input["Input: Number + Language Code"] --> FullLangCheck["Check Full Language Code"]
        FullLangCheck -->|Found| Converter["Get Language Converter"]
        FullLangCheck -->|Not Found| ShortCode["Try 2-letter Language Code"]
        ShortCode -->|Found| Converter
        ShortCode -->|Not Found| Error["Raise NotImplementedError"]
        
        Converter --> StringCheck["Check if Number is String"]
        StringCheck -->|Yes| StringConversion["Convert String to Number"]
        StringCheck -->|No| TypeCheck["Check Conversion Type"]
        StringConversion --> TypeCheck
        
        TypeCheck -->|Valid| Convert["Perform Conversion"]
        TypeCheck -->|Invalid| TypeError["Raise NotImplementedError"]
        
        Convert --> Result["Return Word Representation"]
    end
```

Sources: [num2words/__init__.py:92-111]()

### Input Validation Improvements

1. **String to number conversion**: Added the ability to convert string representations of numbers to actual numeric values
   ```python
   if isinstance(number, str):
       number = converter.str_to_number(number)
   ```

2. **Conversion type validation**: Ensures the requested conversion type is supported
   ```python
   if to not in CONVERTES_TYPES:
       raise NotImplementedError()
   ```

3. **Backwards compatibility**: Maintains compatibility with older code that uses the `ordinal` parameter

### Integration Benefits for Text-to-Audio Systems

These robustness improvements provide several key benefits for text-to-audio applications:

| Benefit | Korean Romanizer | Num2words |
|---------|------------------|-----------|
| Error Prevention | Prevents crashes on malformed Korean text | Handles invalid number formats gracefully |
| Consistency | Ensures consistent romanization output | Provides uniform word representations |
| Fallback Mechanisms | Preserves original characters when romanization fails | Validates language and conversion types |
| Performance | Efficiently handles edge cases without unnecessary processing | Streamlined language resolution process |

```mermaid
flowchart TD
    subgraph "Text-to-Audio Integration Flow"
        RawText["Raw Text Input"] --> TextAnalysis["Text Analysis"]
        TextAnalysis --> NumberDetection["Number Detection"]
        TextAnalysis --> KoreanDetection["Korean Text Detection"]
        
        NumberDetection --> Num2words["num2words()\nwith Error Handling"]
        KoreanDetection --> KoreanRomanizer["Romanizer().romanize()\nwith Error Handling"]
        
        Num2words --> TextNormalization["Normalized Text"]
        KoreanRomanizer --> TextNormalization
        
        TextNormalization --> AudioGeneration["Audio Generation"]
    end
```

Sources: [README.md:1-28](), [num2words/__init__.py:92-111](), [korean_romanizer/romanizer.py:100-145]()

## Error Case Handling Comparison

Below is a comparison of how the original libraries and the improved versions handle various error cases:

| Error Case | Original Behavior | Improved Behavior |
|------------|------------------|-------------------|
| Incomplete Korean syllable | Potential crash or unexpected output | Safely returns original character |
| Invalid next syllable reference | IndexError exception | Gracefully handles edge of text |
| Non-standard Korean text | Unpredictable results | Consistent fallback behavior |
| Unsupported language code | Immediate exception | Two-stage resolution with clear error |
| String number input | Type error | Automatic conversion to numeric value |
| Invalid conversion type | Unpredictable behavior | Clear NotImplementedError exception |

## Testing For Robustness

When integrating these libraries, we recommend testing with the following edge cases:

1. **Korean Romanizer**:
   - Incomplete Korean text fragments
   - Mixed Korean and non-Korean characters
   - Special characters alongside Korean text
   - Korean texts with rare syllable combinations

2. **Num2words**:
   - Very large numbers
   - Negative numbers
   - Decimal values with varying precision
   - String representations of numbers
   - Numbers in different regional formats (e.g., using commas vs periods)

Sources: [README.md:10-11](), [num2words/__init__.py:92-111](), [korean_romanizer/pronouncer.py:21-126](), [korean_romanizer/romanizer.py:100-145]()