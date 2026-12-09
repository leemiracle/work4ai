<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 6 Phonemizer System · fetched 2026-12-09 -->

# Phonemizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Api/G2pDictionary.cs](OpenUtau.Core/Api/G2pDictionary.cs)
- [OpenUtau.Core/Api/G2pDictionaryData.cs](OpenUtau.Core/Api/G2pDictionaryData.cs)
- [OpenUtau.Core/Api/G2pFallbacks.cs](OpenUtau.Core/Api/G2pFallbacks.cs)
- [OpenUtau.Core/Api/G2pPack.cs](OpenUtau.Core/Api/G2pPack.cs)
- [OpenUtau.Core/Api/G2pRemapper.cs](OpenUtau.Core/Api/G2pRemapper.cs)
- [OpenUtau.Core/Api/IG2p.cs](OpenUtau.Core/Api/IG2p.cs)
- [OpenUtau.Core/Api/Phonemizer.cs](OpenUtau.Core/Api/Phonemizer.cs)
- [OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs](OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs)

</details>



The **Phonemizer System** is the subsystem responsible for converting user-input lyrics (graphemes) into a sequence of phonemes (aliases) that exist within a specific voicebank's `oto.ini`. It bridges the gap between natural language text and the specific recording style (CV, VCV, CVVC, etc.) of a singer.

### System Architecture

The system is built on a plugin architecture where language-specific logic is encapsulated in classes inheriting from the `Phonemizer` base class. These plugins are discovered at runtime and executed asynchronously to provide real-time phonetic feedback in the UI.

Phonemizers often utilize the **G2P (Grapheme-to-Phoneme)** framework to translate words into phonetic symbols before mapping those symbols to the available samples in a voicebank.

#### Code Entity Map: Phonemizer Pipeline
This diagram shows how the system transitions from the user's `UNote` data to the final `Phoneme` results used by the renderer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UNote.lyric"] -- "e.g., 'hello'" --> B["Phonemizer.Process()"]
        H["UNote.phoneticHint"] -- "e.g., '[h eh l ow]'" --> B
    end

    subgraph "Code Entity Space"
        B --> C["IG2p.Query()"]
        C --> D["G2pDictionary / G2pPack"]
        D -- "Phonetic Symbols" --> E["Phonemizer Logic"]
        E --> F["USinger.TryGetMappedOto()"]
        F -- "Oto Alias" --> G["Phonemizer.Result"]
    end

    subgraph "Output Space"
        G -- "Phoneme Array" --> I["UPhoneme"]
    end
```
Sources: [OpenUtau.Core/Api/Phonemizer.cs:33-182](), [OpenUtau.Core/Api/IG2p.cs:2-20](), [OpenUtau.Core/Api/G2pPack.cs:11-85]()

---

### Core Components

#### Phonemizer Base Class
The `Phonemizer` abstract class [OpenUtau.Core/Api/Phonemizer.cs:33-182]() is the primary interface for all phoneme-generation logic. 
- **`Process`**: The core method that takes an array of `Note` structs and returns a `Result` containing timed `Phoneme` objects [OpenUtau.Core/Api/Phonemizer.cs:182-182]().
- **`SetSinger`**: Updates the phonemizer when the user changes the track's singer, allowing the plugin to load singer-specific resources [OpenUtau.Core/Api/Phonemizer.cs:171-171]().
- **`PhonemizerAttribute`**: Used for plugin discovery. It defines the name, tag (e.g., "EN ARPA"), and language [OpenUtau.Core/Api/Phonemizer.cs:12-28]().

#### G2P Framework
The G2P (Grapheme-to-Phoneme) subsystem provides tools for converting text to phonetic symbols.
- **`IG2p`**: The interface for all G2P providers [OpenUtau.Core/Api/IG2p.cs:2-22]().
- **`G2pDictionary`**: A trie-based dictionary loader for YAML-formatted phonetic maps [OpenUtau.Core/Api/G2pDictionary.cs:7-153](). It can be built using `G2pDictionary.NewBuilder()` [OpenUtau.Core/Api/G2pDictionary.cs:150-152]() and loaded from `G2pDictionaryData` [OpenUtau.Core/Api/G2pDictionary.cs:131-143]().
- **`G2pPack`**: An ONNX-powered neural G2P implementation for predicting pronunciations of unknown words [OpenUtau.Core/Api/G2pPack.cs:11-135](). It uses an `InferenceSession` [OpenUtau.Core/Api/G2pPack.cs:17-17]() for ONNX model execution and a `PredCache` [OpenUtau.Core/Api/G2pPack.cs:18-18]() for caching predictions.
- **`G2pRemapper`**: Allows remapping phonemes from one G2P system to another, useful for adapting existing G2P models to different phoneme sets [OpenUtau.Core/Api/G2pRemapper.cs:5-52]().
- **`G2pFallbacks`**: A wrapper that chains multiple G2P providers (e.g., checking a user dictionary before falling back to a neural model) [OpenUtau.Core/Api/G2pFallbacks.cs:3-56]().

For details on implementing custom logic or using the G2P framework, see [Phonemizer API & G2P Framework](#6.1).

---

### Implementation Categories

Phonemizers are categorized by the languages and recording styles they support.

| Category | Key Implementations | Description |
| :--- | :--- | :--- |
| **English** | `ArpasingPhonemizer`, `EnglishVCCVPhonemizer` | Supports Arpasing, VCCV, and X-SAMPA styles. See [English Phonemizers](#6.2). |
| **Japanese** | `JapaneseVCVPhonemizer`, `JapaneseCVVCPhonemizer` | Handles VCV, CVVC, and Presamp configurations. See [Japanese Phonemizers](#6.3). |
| **Korean** | `KoreanCVCPhonemizer`, `KoreanVCVPhonemizer` | Manages Jamo decomposition and Korean rules. See [Korean Phonemizers](#6.4). |
| **Chinese** | `ChineseCVVCPhonemizer`, `ChineseCVVPhonemizer` | Supports Pinyin-based CVVC and CVV (October) styles. See [Chinese & Cantonese Phonemizers](#6.5). |
| **Other** | `SpanishVCCVPhonemizer`, `RussianCVCPhonemizer` | Covers Romance, Slavic, and other language families. See [Other Language Phonemizers](#6.6). |

#### Code Entity Map: Implementation Hierarchy
This diagram illustrates how specific phonemizers inherit from base classes to reuse phonetic logic.

```mermaid
classDiagram
    class Phonemizer {
        <<abstract>>
        +Process()
        +SetSinger()
    }
    class MonophonePhonemizer {
        <<abstract>>
    }
    class LatinDiphonePhonemizer {
        <<abstract>>
    }
    class ArpasingPhonemizer {
        +LoadG2p()
    }
    class ChineseCVVCPhonemizer {
        +Process()
    }
    class DefaultPhonemizer {
        +Process()
    }

    Phonemizer <|-- MonophonePhonemizer
    Phonemizer <|-- ChineseCVVCPhonemizer
    Phonemizer <|-- DefaultPhonemizer
    MonophonePhonemizer <|-- LatinDiphonePhonemizer
    LatinDiphonePhonemizer <|-- ArpasingPhonemizer
```
Sources: [OpenUtau.Core/Api/Phonemizer.cs:33](), [OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs:18](), [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:13](), [OpenUtau.Core/DefaultPhonemizer.cs:10]()

---

### Language Specifics

*   **[Phonemizer API & G2P Framework](#6.1)**: Deep dive into the `Phonemizer` base class, the `SyllableBasedPhonemizer` pipeline, and the G2P API including dictionary and ONNX model handling.
*   **[English Phonemizers](#6.2)**: Details on Arpasing, VCCV, and X-SAMPA (Delta) implementations for English.
*   **[Japanese Phonemizers](#6.3)**: Overview of Japanese VCV, CVVC, and the `presamp.ini` integration system.
*   **[Korean Phonemizers](#6.4)**: Explanation of Jamo processing and Korean-specific phoneme structures.
*   **[Chinese & Cantonese Phonemizers](#6.5)**: Details on Mandarin Pinyin (CVVC/CVV) and Cantonese Jyutping systems.
*   **[Other Language Phonemizers](#6.6)**: Documentation for Spanish, French, German, Russian, Vietnamese, and more.

Sources: [OpenUtau.Plugin.Builtin/ChineseCVVCPhonemizer.cs:12](), [OpenUtau.Plugin.Builtin/ChineseCVVPhonemizer.cs:15](), [OpenUtau.Plugin.Builtin/ArpasingPhonemizer.cs:17]()

---

