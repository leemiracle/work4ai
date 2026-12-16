<!-- source: DeepWiki mcp.deepwiki.com · repo hexgrad/kokoro · page 4 Languages and Voices · fetched 2026-11-25 -->

# Languages and Voices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/phoneme_example.py](examples/phoneme_example.py)
- [kokoro.js/src/voices.js](kokoro.js/src/voices.js)
- [kokoro/pipeline.py](kokoro/pipeline.py)

</details>



This page documents Kokoro's language support and voice capabilities, explaining how to use different languages and voices across the TTS system, as well as covering language-specific processing and voice management mechanisms.

## Supported Languages

Kokoro supports multiple languages through its language-aware processing pipeline. Each language is identified by a single-character code for efficient reference.

| Code | Language | G2P Module | Required Dependencies |
|------|----------|------------|----------------------|
| `a`  | American English | misaki.en.G2P + EspeakFallback | `pip install misaki[en]` |
| `b`  | British English | misaki.en.G2P + EspeakFallback | `pip install misaki[en]` |
| `e`  | Spanish | espeak.EspeakG2P | espeak-ng |
| `f`  | French | espeak.EspeakG2P | espeak-ng |
| `h`  | Hindi | espeak.EspeakG2P | espeak-ng |
| `i`  | Italian | espeak.EspeakG2P | espeak-ng |
| `p`  | Brazilian Portuguese | espeak.EspeakG2P | espeak-ng |
| `j`  | Japanese | misaki.ja.JAG2P | `pip install misaki[ja]` |
| `z`  | Mandarin Chinese | misaki.zh.ZHG2P | `pip install misaki[zh]` |

Kokoro also provides language code aliases (e.g., `en-us` for `a`, `en-gb` for `b`) for more intuitive usage.

Sources: [kokoro/pipeline.py:11-39]()

### Language Processing System

Each language in Kokoro follows a different path for grapheme-to-phoneme (G2P) conversion, depending on its specific requirements.

```mermaid
graph TD
    Text["Input Text"] --> KPipeline["KPipeline"]
    KPipeline --> LanguageDetect["Language Code Selection"]
    
    subgraph "G2P Processing"
        LanguageDetect --> English["English Processing (a/b)"]
        LanguageDetect --> Japanese["Japanese Processing (j)"]
        LanguageDetect --> Chinese["Chinese Processing (z)"]
        LanguageDetect --> EspeakBased["Espeak-based Languages (e/f/h/i/p)"]
        
        English --> EnG2P["misaki.en.G2P"]
        EnG2P --> Fallback["EspeakFallback (OOD words)"]
        Japanese --> JaG2P["misaki.ja.JAG2P"]
        Chinese --> ZhG2P["misaki.zh.ZHG2P"]
        EspeakBased --> EspeakG2P["espeak.EspeakG2P"]
    end
    
    EnG2P --> Phonemes["Phoneme Sequence"]
    Fallback --> Phonemes
    JaG2P --> Phonemes
    ZhG2P --> Phonemes
    EspeakG2P --> Phonemes
    
    Phonemes --> TextChunking["Text Chunking"]
    TextChunking --> ModelReady["Model-Ready Phoneme Chunks"]
```

Sources: [kokoro/pipeline.py:42-144]()

### Language-Specific Processing

Language processing in Kokoro adapts to the unique characteristics of each language:

1. **English (a/b)**: Uses a specialized tokenization process with fallback to espeak-ng for out-of-dictionary words, and includes advanced text chunking for longer passages
2. **Japanese (j)**: Uses specialized JAG2P processor optimized for Japanese phonology
3. **Chinese (z)**: Uses ZHG2P with optional English callable for mixing languages
4. **Espeak-based languages (e/f/h/i/p)**: Leverage espeak-ng for phonemization with simpler chunking logic

The G2P process converts input text into phoneme sequences that the model understands, handling language-specific pronunciation rules and text normalization.

Sources: [kokoro/pipeline.py:64-144]()

## Voice System

Voices in Kokoro are represented as tensor files (`.pt`) that contain style vectors. These vectors influence the speech characteristics including tone, prosody, and speaking style.

### Voice Storage and Naming Convention

Voices are stored as `.pt` files within the model repository (default: `hexgrad/Kokoro-82M`) under the `voices/` directory. Voice names follow a convention that indicates the language they were designed for:

```
{language_code}{voice_category}_{voice_name}.pt
```

For example:
- `af_heart` - American English (a) female voice named "heart"
- `bf_james` - British English (b) male voice named "james"
- `jf_sakura` - Japanese (j) female voice named "sakura"

### Voice Loading Mechanism

```mermaid
flowchart TD
    subgraph "Voice Loading Flow"
        Request["Voice Request\n(String or Tensor)"]
        Cache["Voice Cache\n(self.voices dict)"]
        
        Request --> IsCached{"In Cache?"}
        IsCached -->|"Yes"| ReturnCached["Return Cached Voice"]
        IsCached -->|"No"| IsTensor{"Is Tensor?"}
        
        IsTensor -->|"Yes"| ReturnDirect["Return Directly"]
        IsTensor -->|"No"| HasComma{"Contains Comma?"}
        
        HasComma -->|"Yes"| SplitVoices["Split Voice Names"]
        HasComma -->|"No"| SingleVoice["Single Voice"]
        
        SplitVoices --> LoadMultiple["Load Multiple Voices"]
        SingleVoice --> LoadSingle["Load Single Voice"]
        
        LoadMultiple --> Average["Average Voice Vectors"]
        LoadSingle --> HFDownload["Download from HF\nif needed"]
        
        HFDownload --> LoadTensor["Load Tensor\nfrom File"]
        Average --> CacheMulti["Cache Result"]
        LoadTensor --> CacheSingle["Cache Result"]
        
        CacheMulti --> ReturnResult["Return Voice Tensor"]
        CacheSingle --> ReturnResult
        ReturnCached --> ReturnResult
        ReturnDirect --> ReturnResult
    end
```

Sources: [kokoro/pipeline.py:146-177]()

The voice loading system provides several key capabilities:

1. **Voice caching**: Once loaded, voices are stored in memory for fast reuse
2. **Custom voice support**: Users can load their own voice tensors directly
3. **Voice blending**: Multiple voices can be averaged together using comma-separated names
4. **Lazy downloading**: Voices are downloaded from Hugging Face Hub on first use

### Voice Language Compatibility

While voices are designed for specific languages, they can be used with other languages. However, this may produce suboptimal results. The system provides warnings when a voice is used with a non-matching language:

```python
if not voice.startswith(self.lang_code):
    v = LANG_CODES.get(voice, voice)
    p = LANG_CODES.get(self.lang_code, self.lang_code)
    logger.warning(f'Language mismatch, loading {v} voice into {p} pipeline.')
```

Sources: [kokoro/pipeline.py:153-156]()

## Using Languages and Voices

### Python API

The primary way to use languages and voices is through the `KPipeline` class:

```python
from kokoro import KPipeline

# Initialize a pipeline for a specific language
pipeline = KPipeline(lang_code='a')  # American English

# Generate speech with a specific voice
results = pipeline(
    text="Hello world!", 
    voice="af_heart",  # American English female voice
    speed=1.0
)

# Process results
for result in results:
    # Access the audio data
    audio_data = result.audio
```

For multiple languages, you would create separate pipeline instances:

```python
# Multiple language pipelines
en_pipeline = KPipeline(lang_code='a')  # American English
ja_pipeline = KPipeline(lang_code='j')  # Japanese
zh_pipeline = KPipeline(lang_code='z')  # Mandarin Chinese

# Generate speech in different languages
en_result = list(en_pipeline("Hello world!", voice="af_heart"))[0]
ja_result = list(ja_pipeline("こんにちは世界", voice="jf_akira"))[0]
zh_result = list(zh_pipeline("你好世界", voice="zf_mei"))[0]
```

Sources: [kokoro/pipeline.py:361-442](), [examples/phoneme_example.py:1-56]()

### Command Line Interface

The command-line interface allows using different languages and voices:

```bash
python -m kokoro \
  --text "Hello world!" \
  --language a \
  --voice af_heart \
  --output-file output.wav
```

The CLI options for language and voice selection are:

- `-l, --language`: Language code (a, b, e, f, h, i, j, p, z)
- `-m, --voice`: Voice identifier (e.g., af_heart, jf_akira)

If no language is specified, it will be inferred from the first character of the voice identifier.

Sources: [kokoro/__main__.py:23-33](), [kokoro/__main__.py:68-144]()

## Voice Management System

```mermaid
graph TD
    subgraph "Voice Management Architecture"
        KPipeline["KPipeline"] --> VoiceCache["Voice Cache Dictionary"]
        KPipeline --> LoadVoice["load_voice()"]
        LoadVoice --> LoadSingleVoice["load_single_voice()"]
        
        LoadSingleVoice --> HFHub["Hugging Face Hub"]
        HFHub --> VoiceFiles["voices/*.pt files"]
        
        LoadSingleVoice --> LocalFile["Local .pt File"]
        
        VoiceFiles --> TorchLoad["torch.load()"]
        LocalFile --> TorchLoad
        
        TorchLoad --> StyleVector["Style Vector Tensor"]
        StyleVector --> VoiceCache
        
        LoadVoice --> BlendVoices["Voice Blending\n(torch.mean())"]
        BlendVoices --> VoiceCache
        
        VoiceCache --> KModel["KModel.forward()"]
    end
```

Sources: [kokoro/pipeline.py:146-177]()

## Advanced Voice Features

### Voice Blending

Kokoro supports blending multiple voices together to create hybrid styles. This is done by averaging the voice vectors:

```python
# Blend two voices together
result = pipeline(
    text="This is a blended voice example.",
    voice="af_heart,af_bella",  # Comma-separated voice names
    speed=1.0
)
```

When multiple voices are specified with commas, the system:
1. Loads each individual voice tensor
2. Computes the mean of all tensors
3. Caches the result for future use

Sources: [kokoro/pipeline.py:167-177]()

### Custom Voices

You can use custom voice files by providing the path to the `.pt` file:

```python
# Use a custom voice file
result = pipeline(
    text="This uses a custom voice file.",
    voice="path/to/custom_voice.pt",
    speed=1.0
)
```

Alternatively, you can provide a pre-loaded voice tensor directly:

```python
# Load voice tensor directly
voice_tensor = torch.load('path/to/voice.pt', weights_only=True)
result = pipeline(
    text="This uses a pre-loaded voice tensor.",
    voice=voice_tensor,
    speed=1.0
)
```

Sources: [kokoro/pipeline.py:167-169](), [README.md:74-79]()

## Language-Voice Interaction

```mermaid
graph TD
    Text["Input Text"] --> Pipeline["KPipeline"]
    Pipeline --> LangProcessor["Language-specific Processor"]
    LangProcessor --> Phonemes["Phoneme Sequence"]
    
    Voice["Voice Selection\n(from user)"] --> VoiceLoader["Voice Loader"]
    VoiceLoader --> StyleVector["Style Vector"]
    
    Phonemes --> KModel["KModel"]
    StyleVector --> KModel
    
    KModel --> Audio["Generated Audio"]
    
    subgraph "Language-Voice Compatibility Check"
        Voice ---> LangCheck{"Language Match?"}
        Pipeline ---> LangCheck
        LangCheck -->|"No Match"| Warning["Warning: Language Mismatch"]
    end
```

Sources: [kokoro/pipeline.py:153-156](), [kokoro/__main__.py:44-45]()

## Phoneme-Level Control

For advanced users, Kokoro allows direct phoneme input for precise pronunciation control:

```python
# Direct phoneme input
phonemes = "hˌW ɑɹ ju tədˈA? ˌI ɐm dˈuɪŋ ɹˈizənəbli wˈɛl, θˈæŋk ju fɔɹ ˈæskɪŋ"
results = pipeline.generate_from_tokens(
    tokens=phonemes,
    voice="af_bella",
    speed=1.0
)
```

This allows completely bypassing the language-specific G2P process when precise phonetic control is needed.

Sources: [examples/phoneme_example.py:25-37]()

## Pronunciation Customization

For special pronunciations in English, you can use a phoneme override syntax:

```python
text = '''
[Kokoro](/kˈOkəɹO/) is an open-weight TTS model with 82 million parameters.
'''
```

This syntax allows specifying custom pronunciations for specific words or phrases, which is useful for proper nouns, technical terms, or words with ambiguous pronunciations.

Sources: [README.md:17-19]()

## Dependencies for Language Support

Different languages require different dependencies:

| Language | Required Dependencies |
|----------|----------------------|
| English (a/b) | `pip install misaki[en]` |
| Japanese (j) | `pip install misaki[ja]` |
| Chinese (z) | `pip install misaki[zh]` |
| All others | Install `espeak-ng` system package |

The espeak-ng installation varies by platform:
- Linux: `apt-get install espeak-ng`
- macOS: `brew install espeak-ng`
- Windows: Download and install from GitHub releases

Sources: [README.md:32-48](), [README.md:89-96]()

---

