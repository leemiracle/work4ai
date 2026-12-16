<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 6 Text Processing · fetched 2026-11-19 -->

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/tokenizer.py](faster_whisper/tokenizer.py)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/data/hotwords.mp3](tests/data/hotwords.mp3)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



Text processing in faster-whisper handles the conversion between raw text and token sequences that the Whisper model can process. This encompasses tokenization, special token management, and text decoding strategies that enable multilingual support and precise control over model behavior.

For detailed information about audio-to-feature conversion that precedes text processing, see [Audio Processing Pipeline](#5). For the complete transcription workflow that utilizes text processing, see [Core Transcription System](#4).

## Purpose and Scope

The text processing subsystem manages:
- **Tokenization**: Converting text strings to token IDs and vice versa using BPE (Byte Pair Encoding)
- **Special token handling**: Managing control tokens for language selection, task specification, and timestamps
- **Multilingual support**: Language-specific tokenization behavior for 99 languages
- **Word boundary detection**: Splitting tokens into word-level units for timestamp alignment

This page provides an architectural overview of text processing components. For detailed API documentation, see:
- [Tokenizer](#6.1) - Complete `Tokenizer` class reference
- [Special Tokens and Sequences](#6.2) - Control token specifications

## Text Processing Architecture

The text processing flow operates bidirectionally: encoding text to tokens for model input, and decoding tokens to text for output.

```mermaid
graph TB
    subgraph Input["Input Text Processing"]
        TEXT["Text String"]
        ENCODE["Tokenizer.encode()"]
        TOKENS["Token IDs<br/>[int, int, ...]"]
        
        TEXT --> ENCODE
        ENCODE --> TOKENS
    end
    
    subgraph Special["Special Token Injection"]
        SOT["SOT Token<br/>tokenizer.sot"]
        LANG["Language Token<br/>tokenizer.language"]
        TASK["Task Token<br/>tokenizer.task"]
        PROMPT["Prompt Sequence<br/>sot + lang + task"]
        
        SOT --> PROMPT
        LANG --> PROMPT
        TASK --> PROMPT
    end
    
    subgraph Model["Model Interaction"]
        CTRANSLATE["CTranslate2<br/>model.generate()"]
        OUTPUT_TOKENS["Output Token IDs"]
        
        PROMPT --> CTRANSLATE
        TOKENS --> CTRANSLATE
        CTRANSLATE --> OUTPUT_TOKENS
    end
    
    subgraph Decode["Output Text Processing"]
        DECODE_METHOD["Tokenizer.decode()"]
        FILTER["Filter EOT<br/>token < eot"]
        RESULT["Transcribed Text"]
        
        OUTPUT_TOKENS --> DECODE_METHOD
        DECODE_METHOD --> FILTER
        FILTER --> RESULT
    end
    
    subgraph Timestamps["Word-Level Processing"]
        SPLIT["split_to_word_tokens()"]
        WORDS["Word Strings"]
        WORD_TOKENS["Token Lists per Word"]
        
        OUTPUT_TOKENS --> SPLIT
        SPLIT --> WORDS
        SPLIT --> WORD_TOKENS
    end
```

**Sources:** [faster_whisper/tokenizer.py:9-212](), [faster_whisper/transcribe.py:963-969]()

## Tokenizer Class Structure

The `Tokenizer` class wraps the Hugging Face `tokenizers.Tokenizer` and provides Whisper-specific functionality:

```mermaid
graph TB
    subgraph Core["Tokenizer Core Components"]
        INIT["__init__()<br/>tokenizer, multilingual, task, language"]
        HF_TOK["self.tokenizer<br/>tokenizers.Tokenizer"]
        LANG_CODE["self.language_code<br/>ISO 639-1"]
        
        INIT --> HF_TOK
        INIT --> LANG_CODE
    end
    
    subgraph Properties["Special Token Properties"]
        SOT_PROP["sot<br/>@cached_property"]
        EOT_PROP["eot<br/>@cached_property"]
        LANG_PROP["language<br/>token ID"]
        TASK_PROP["task<br/>token ID"]
        TS_BEGIN["timestamp_begin<br/>no_timestamps + 1"]
        SOT_SEQ["sot_sequence<br/>[sot, lang, task]"]
        
        SOT_PROP -.-> SOT_SEQ
        LANG_PROP -.-> SOT_SEQ
        TASK_PROP -.-> SOT_SEQ
    end
    
    subgraph Methods["Encoding/Decoding Methods"]
        ENCODE["encode(text)<br/>returns List[int]"]
        DECODE["decode(tokens)<br/>returns str"]
        DECODE_TS["decode_with_timestamps()<br/>includes timestamp tokens"]
        SPLIT_WORD["split_to_word_tokens()<br/>language-aware splitting"]
        
        ENCODE --> HF_TOK
        DECODE --> HF_TOK
        DECODE_TS --> HF_TOK
    end
    
    subgraph Support["Language Support"]
        LANG_CODES["_LANGUAGE_CODES<br/>99 languages"]
        TASKS["_TASKS<br/>transcribe, translate"]
        NON_SPEECH["non_speech_tokens()<br/>suppress list"]
        
        LANG_CODES -.-> LANG_PROP
        TASKS -.-> TASK_PROP
    end
    
    HF_TOK --> ENCODE
    HF_TOK --> DECODE
    LANG_CODE --> SPLIT_WORD
```

**Sources:** [faster_whisper/tokenizer.py:9-212]()

## Integration with Transcription Pipeline

The tokenizer integrates at multiple stages of the transcription process:

| Stage | Component | Tokenizer Method | Purpose |
|-------|-----------|------------------|---------|
| Initialization | `WhisperModel.__init__` | Load `hf_tokenizer` from file | Prepare BPE vocabulary |
| Language Detection | `WhisperModel.detect_language` | Create `Tokenizer` with detected language | Set language token |
| Prompt Construction | `WhisperModel.get_prompt` | Use `tokenizer.sot_sequence` | Build initial prompt |
| Text Encoding | `BatchedInferencePipeline.generate_segment_batched` | `tokenizer.encode(initial_prompt)` | Convert context to tokens |
| Generation | `model.generate()` | Token IDs from prompt | CTranslate2 inference |
| Text Decoding | `BatchedInferencePipeline.forward` | `tokenizer.decode(tokens)` | Convert output to text |
| Word Timestamps | `WhisperModel.add_word_timestamps` | `tokenizer.split_to_word_tokens` | Align words to audio |

**Sources:** [faster_whisper/transcribe.py:700-708](), [faster_whisper/transcribe.py:963-969](), [faster_whisper/transcribe.py:182-191]()

## Tokenizer Initialization Flow

```mermaid
sequenceDiagram
    participant WM as WhisperModel
    participant HF as hf_tokenizer
    participant T as Tokenizer
    participant CT as CTranslate2

    WM->>HF: Load tokenizer.json<br/>from model path
    Note over HF: tokenizers.Tokenizer.from_file()<br/>or from_pretrained()
    
    WM->>WM: detect_language() or<br/>use provided language
    
    WM->>T: __init__(hf_tokenizer,<br/>is_multilingual,<br/>task, language)
    
    alt Multilingual Model
        T->>T: self.task = token_to_id("<|transcribe|>")
        T->>T: self.language = token_to_id("<|en|>")
        T->>T: self.language_code = "en"
    else English-only Model
        T->>T: self.task = None
        T->>T: self.language = None
        T->>T: self.language_code = "en"
    end
    
    WM->>CT: Pass tokenizer to<br/>generate_segments()
    
    CT->>T: encode(initial_prompt)
    T-->>CT: List[int] token IDs
    
    CT->>T: decode(output_tokens)
    T-->>CT: Transcribed text string
```

**Sources:** [faster_whisper/transcribe.py:700-708](), [faster_whisper/tokenizer.py:12-40](), [faster_whisper/transcribe.py:963-969]()

## Language-Specific Word Splitting

The tokenizer employs different strategies for splitting tokens into words based on the language:

```mermaid
graph TB
    INPUT["Token List<br/>[int, int, int, ...]"]
    
    LANG_CHECK{"language_code in<br/>{zh, ja, th, lo,<br/>my, yue}?"}
    
    UNICODE["split_tokens_on_unicode()<br/>Unicode boundary detection"]
    SPACES["split_tokens_on_spaces()<br/>Whitespace-based splitting"]
    
    UNICODE_WORDS["Words: List[str]<br/>Word Tokens: List[List[int]]"]
    SPACE_WORDS["Words: List[str]<br/>Word Tokens: List[List[int]]"]
    
    INPUT --> LANG_CHECK
    LANG_CHECK -->|Yes| UNICODE
    LANG_CHECK -->|No| SPACES
    
    UNICODE --> UNICODE_WORDS
    SPACES --> SPACE_WORDS
    
    SPACES --> UNICODE
    
    style UNICODE_WORDS fill:#f9f9f9
    style SPACE_WORDS fill:#f9f9f9
```

### Unicode-Based Splitting (CJK Languages)

For languages without spaces (Chinese, Japanese, Thai, Lao, Burmese, Cantonese):
- Decode tokens incrementally
- Split at valid Unicode codepoint boundaries
- Detect replacement character `\ufffd` to identify byte boundaries
- Each valid character becomes a "word"

### Space-Based Splitting (Other Languages)

For space-delimited languages:
1. First apply unicode splitting to get subwords
2. Merge subwords based on:
   - Leading whitespace: starts a new word
   - Punctuation: standalone word
   - No leading space: append to previous word

**Sources:** [faster_whisper/tokenizer.py:150-212]()

## Non-Speech Token Suppression

The tokenizer identifies tokens that should be suppressed during generation to avoid non-speech artifacts:

| Token Category | Examples | Purpose |
|----------------|----------|---------|
| Symbols | `#`, `*`, `+`, `@`, `[`, `]`, `{`, `}` | Prevent markup characters |
| Brackets | `<<`, `>>`, `((`, `))`, `[[`, `]]` | Prevent annotation markers |
| Music Notes | `♪`, `♫`, `♬` | Prevent musical notation |
| Hyphens/Quotes | ` -`, ` '` (with leading space) | Prevent word-initial punctuation |
| Speaker Tags | `[DAVID]`, `(SPEAKING)` | Prevent speaker annotations |

The `non_speech_tokens()` method returns a tuple of token IDs to suppress via the `suppress_tokens` parameter.

**Sources:** [faster_whisper/tokenizer.py:114-148]()

## Special Token Encoding

Special tokens control model behavior through their position in the input sequence:

```mermaid
graph LR
    subgraph Prompt["Standard Prompt Sequence"]
        SOT_TOKEN["<|startoftranscript|><br/>50258"]
        LANG_TOKEN["<|en|><br/>50259"]
        TASK_TOKEN["<|transcribe|><br/>50359"]
        TS_TOKEN["<|notimestamps|><br/>50363<br/>or timestamp"]
    end
    
    subgraph Optional["Optional Context"]
        PREV_TEXT["Previous output tokens<br/>(if condition_on_previous_text)"]
        HOTWORDS["Hotword tokens<br/>(if hotwords specified)"]
        PREFIX["Prefix tokens<br/>(if prefix specified)"]
    end
    
    SOT_TOKEN --> LANG_TOKEN
    LANG_TOKEN --> TASK_TOKEN
    TASK_TOKEN --> TS_TOKEN
    TS_TOKEN --> PREV_TEXT
    PREV_TEXT --> HOTWORDS
    HOTWORDS --> PREFIX
```

### Token ID Ranges

| Range | Purpose | Access Method |
|-------|---------|---------------|
| `< 50257` | Regular vocabulary | N/A |
| `50257` | End of text (EOT) | `tokenizer.eot` |
| `50258` | Start of transcript (SOT) | `tokenizer.sot` |
| `50259-50357` | Language tokens (99 languages) | `tokenizer.language` |
| `50358` | Start of previous | `tokenizer.sot_prev` |
| `50359` | Transcribe task | `tokenizer.transcribe` |
| `50360` | Translate task | `tokenizer.translate` |
| `50361` | Start of LM | `tokenizer.sot_lm` |
| `50362` | No speech | `tokenizer.no_speech` |
| `50363` | No timestamps | `tokenizer.no_timestamps` |
| `50364-51864` | Timestamp tokens (0.00s-30.00s) | `>= tokenizer.timestamp_begin` |

**Sources:** [faster_whisper/tokenizer.py:42-78](), [faster_whisper/tokenizer.py:99-112]()

## Text Decoding Strategies

The tokenizer provides two decoding methods:

### Standard Decoding (`decode`)

```python
# Filter out special tokens, decode remaining
text_tokens = [token for token in tokens if token < self.eot]
return self.tokenizer.decode(text_tokens)
```

- Filters tokens >= EOT (50257)
- Returns plain text without timestamps
- Used for final transcription output

### Timestamp-Aware Decoding (`decode_with_timestamps`)

```python
# Preserve timestamp tokens as formatted strings
outputs = [[]]
for token in tokens:
    if token >= self.timestamp_begin:
        timestamp = f"<|{(token - self.timestamp_begin) * 0.02:.2f}|>"
        outputs.append(timestamp)
        outputs.append([])
    else:
        outputs[-1].append(token)
```

- Converts timestamp tokens to `<|0.00|>` format
- Interleaves text and timestamps
- Used for debugging or detailed output inspection

**Sources:** [faster_whisper/tokenizer.py:92-112]()

## Multilingual Configuration

The tokenizer adapts its behavior based on the model type and target language:

| Configuration | English-only Model | Multilingual Model |
|---------------|-------------------|-------------------|
| Language codes | `["en"]` only | 99 languages in `_LANGUAGE_CODES` |
| Task token | Not used (`None`) | `<|transcribe|>` or `<|translate|>` |
| Language token | Not used (`None`) | `<|en|>`, `<|fr|>`, etc. |
| SOT sequence | `[50258]` | `[50258, <lang>, <task>]` |
| Validation | No validation | Raises `ValueError` if invalid |

**Sources:** [faster_whisper/tokenizer.py:21-40](), [faster_whisper/tokenizer.py:214-320]()

## Usage in Transcription

### Standard Mode Example

```mermaid
sequenceDiagram
    participant WM as WhisperModel
    participant T as Tokenizer
    participant Model as CTranslate2

    WM->>T: Create Tokenizer(hf_tokenizer,<br/>is_multilingual, task="transcribe",<br/>language="en")
    
    WM->>T: encode(initial_prompt="Previous text")
    T-->>WM: [1234, 5678, ...]
    
    WM->>WM: Build full prompt<br/>[sot, lang, task, ...prev_tokens]
    
    WM->>Model: generate(encoder_output, prompt)
    Model-->>WM: [token_ids]
    
    WM->>T: decode(token_ids)
    T-->>WM: "Transcribed text"
    
    alt Word Timestamps
        WM->>T: split_to_word_tokens(token_ids)
        T-->>WM: (["word1", "word2"], [[tok1], [tok2, tok3]])
    end
```

**Sources:** [faster_whisper/transcribe.py:1103-1305]()

### Batched Mode Example

In batched processing, the tokenizer handles multiple prompts simultaneously:

1. Create base prompt: `prompt = [sot, lang, task]` if not multilingual
2. Replicate for batch: `prompts = [prompt.copy() for _ in range(batch_size)]`
3. Multilingual detection: Replace language token per segment if needed
4. Pass to model: `model.generate(encoder_output, prompts, ...)`

**Sources:** [faster_whisper/transcribe.py:174-252]()

## Error Handling

The tokenizer validates configuration at initialization:

```python
if multilingual:
    if task not in _TASKS:
        raise ValueError("'%s' is not a valid task (accepted tasks: %s)")
    if language not in _LANGUAGE_CODES:
        raise ValueError("'%s' is not a valid language code")
```

Invalid configurations are rejected immediately rather than failing during generation.

**Sources:** [faster_whisper/tokenizer.py:21-32]()

---

For implementation details of individual methods and properties, see [Tokenizer](#6.1).  
For comprehensive special token specifications and control sequences, see [Special Tokens and Sequences](#6.2).

---

