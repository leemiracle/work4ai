<!-- source: DeepWiki mcp.deepwiki.com · repo suno-ai/bark · page 6 Multilingual Support · fetched 2026-11-19 -->

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bark/generation.py](bark/generation.py)

</details>



This document explains Bark's multilingual capabilities, detailing how the system supports text-to-audio generation across multiple languages, how language detection works, and best practices for multilingual content generation. For information about voice customization and history prompts, see [Voice Customization](#4).

## 1. Supported Languages

Bark has built-in support for 13 languages, each with language-specific voice presets:

| Language | Code | Status |
| --- | :---: | :---: |
| English | en | ✓ |
| German | de | ✓ |
| Spanish | es | ✓ |
| French | fr | ✓ |
| Hindi | hi | ✓ |
| Italian | it | ✓ |
| Japanese | ja | ✓ |
| Korean | ko | ✓ |
| Polish | pl | ✓ |
| Portuguese | pt | ✓ |
| Russian | ru | ✓ |
| Turkish | tr | ✓ |
| Chinese, simplified | zh | ✓ |

These language codes are used internally by Bark to manage language-specific processing and are defined in the system's constants.

Sources: [bark/generation.py:55-69]()

## 2. Language Detection Architecture

Bark automatically detects the language from input text without requiring explicit language specification. This is accomplished through the use of a multilingual tokenizer from the BERT model.

```mermaid
flowchart LR
    Input["Input Text\n(Any Language)"] --> Tokenizer["BertTokenizer\n(bert-base-multilingual-cased)"]
    Tokenizer --> EncodedText["Encoded Text Tokens"]
    EncodedText --> TEXT_MODEL["Text Model\nGPT-style Transformer"]
    TEXT_MODEL --> SemanticTokens["Semantic Tokens"]
    SemanticTokens --> GENERATION["Remaining Generation Pipeline"]
```

The multilingual tokenizer is loaded during the text model initialization:

```mermaid
flowchart TD
    load_model["`load_model(model_type='text')`"] --> _load_model
    _load_model --> checkpoint["`Load checkpoint from disk`"]
    checkpoint --> model_creation["`Create GPT Model`"]
    model_creation --> tokenizer["`Load BertTokenizer\n(bert-base-multilingual-cased)`"]
    tokenizer --> return["`Return model and tokenizer`"]
```

Sources: [bark/generation.py:243-248]()

## 3. Multilingual Voice Presets

For each supported language, Bark provides multiple voice presets that help establish the appropriate language characteristics and accents.

```mermaid
flowchart TD
    subgraph "Voice Preset Structure"
        PromptDirectory["assets/prompts/"] --> LanguageDirectories["Language-specific directories"]
        LanguageDirectories --> EnglishPresets["en_speaker_0..9.npz"]
        LanguageDirectories --> GermanPresets["de_speaker_0..9.npz"]
        LanguageDirectories --> OtherLanguages["Other language presets..."]
    end

    subgraph "Voice Preset Loading"
        generate_audio["generate_audio()"] --> text_to_semantic
        text_to_semantic --> _load_history_prompt["_load_history_prompt()"]
        _load_history_prompt --> HistoryPrompt["Load history prompt by language code\n(e.g., 'v2/en_speaker_1')"]
    end
```

The system dynamically builds a list of allowed prompts from the supported languages:

```mermaid
flowchart LR
    SUPPORTED_LANGS["SUPPORTED_LANGS list"] --> Loop["For each language code"]
    Loop --> AddPrompts["Add language-specific\nvoice presets to ALLOWED_PROMPTS"]
    AddPrompts --> PromptFormat["Format: '{prefix}{lang}_speaker_{n}'\nExample: 'en_speaker_0', 'v2/zh_speaker_3'"]
```

Sources: [bark/generation.py:71-75](), [bark/generation.py:356-374]()

## 4. Multilingual Generation Process

When generating audio from text in different languages, Bark follows these steps:

```mermaid
flowchart TD
    Start["Text Input (Any Language)"] --> Normalize["Normalize whitespace"]
    Normalize --> TokenizeWithBERT["Tokenize with multilingual BERT"]
    TokenizeWithBERT --> EncodeText["Encode text with TEXT_ENCODING_OFFSET"]
    EncodeText --> CombineTokens["Combine with semantic history"]
    CombineTokens --> SemanticGeneration["Generate semantic tokens"]
    SemanticGeneration --> CoarseGeneration["Generate coarse tokens"]
    CoarseGeneration --> FineGeneration["Generate fine tokens"]
    FineGeneration --> AudioGeneration["Generate audio with EnCodec"]
```

Bark's language detection is implicit and happens during the tokenization step, where the BERT multilingual tokenizer processes input text in any supported language.

Sources: [bark/generation.py:377-514]()

## 5. Code-Switching and Accent Handling

Bark has the ability to handle code-switching (mixing multiple languages in the same text) and will attempt to use the native accent for each language portion. This works due to the multilingual BERT tokenizer that can identify and process multiple languages within the same text.

```mermaid
flowchart LR
    subgraph "Code-switching Example"
        Input["Mixed language input\n(e.g., English + German)"] --> Tokenization["Multilingual tokenization"]
        Tokenization --> IdentifyLanguages["Identify language segments"]
        IdentifyLanguages --> ApplyAccents["Apply appropriate accents\nfor each language segment"]
        ApplyAccents --> Output["Generated audio with\nappropriate accents"]
    end
```

When using voice presets from one language with text in another language, Bark typically generates speech with the accent of the voice preset language while speaking the content language.

Sources: [README.md:86-107]()

## 6. Performance and Quality Considerations

The quality of multilingual generation varies:

- English has the highest quality and most natural output
- Other languages continue to improve with model updates
- Language-specific nuances and pronunciations are automatically handled but may have varying accuracy

```mermaid
flowchart LR
    subgraph "Language Quality Hierarchy"
        English["English (Highest Quality)"] --> EuropeanLanguages["European Languages\n(German, French, Spanish, etc.)"]
        EuropeanLanguages --> OtherLanguages["Other Languages\n(Japanese, Korean, Chinese, etc.)"]
    end
```

## 7. Implementation Details

### 7.1 Language Setup and Initialization

The system defines supported languages in the `SUPPORTED_LANGS` list, which is used to create voice preset paths and validate input prompts:

```python
SUPPORTED_LANGS = [
    ("English", "en"),
    ("German", "de"),
    # ... other languages
    ("Chinese", "zh"),
]
```

This list is used to programmatically generate allowed voice preset identifiers with this pattern:

```python
for _, lang in SUPPORTED_LANGS:
    for prefix in ("", f"v2{os.path.sep}"):
        for n in range(10):
            ALLOWED_PROMPTS.add(f"{prefix}{lang}_speaker_{n}")
```

Sources: [bark/generation.py:55-75]()

### 7.2 Voice Preset Loading

The `_load_history_prompt` function handles loading language-specific voice presets:

```python
def _load_history_prompt(history_prompt_input):
    # ... validation and loading logic
    history_prompt = np.load(
        os.path.join(CUR_PATH, "assets", "prompts", f"{history_prompt_input}.npz")
    )
    # ... further processing
    return history_prompt
```

This function loads NPZ files containing pre-generated semantic, coarse, and fine prompts for specific language voices.

Sources: [bark/generation.py:356-374]()

## 8. Best Practices for Multilingual Usage

1. **Automatic Language Detection**: Let Bark automatically detect the language rather than specifying it manually.

2. **Voice Preset Selection**: Use voice presets that match the target language for most natural results.

3. **Code-Switching**: For mixed-language text, Bark handles accent transitions automatically.

4. **Accent Control**: Use a voice preset from one language with text in another language to create specific accents.

Example for generating Korean text:

```python
text_prompt = """
    추석은 내가 가장 좋아하는 명절이다. 나는 며칠 동안 휴식을 취하고 친구 및 가족과 시간을 보낼 수 있습니다.
"""
audio_array = generate_audio(text_prompt, history_prompt="v2/ko_speaker_1")
```

Example for generating accented speech:

```python
text_prompt = """
    This is English text spoken with a German accent.
"""
audio_array = generate_audio(text_prompt, history_prompt="v2/de_speaker_0")
```

Sources: [README.md:86-107]()

---

