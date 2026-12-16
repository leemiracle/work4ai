<!-- source: DeepWiki mcp.deepwiki.com · repo suno-ai/bark · page 7 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bark/generation.py](bark/generation.py)

</details>



This page covers advanced techniques and features for the Bark text-to-audio system that go beyond basic generation. For standard usage patterns, see [Python API](#3.1) and for system architecture details, see [System Architecture](#2).

## Long-form Generation

Bark's generation is optimized for short audio clips (approximately 13-14 seconds). For generating longer content, you need to split your input text into smaller segments and stitch them together while maintaining voice consistency.

```mermaid
flowchart TD
    LongText["Long Text Input"] --> TextSplitter["Text Chunking"]
    TextSplitter --> Chunks["Manageable Text Chunks"]
    Chunks --> GenerationLoop["Generation Loop"]
    
    subgraph "Generation Loop"
        FirstChunk["First Chunk"] --> GenerateFirstChunk["Generate Audio\n(with optional history_prompt)"]
        GenerateFirstChunk --> SavePrompt["Save as Voice Prompt\nsave_as_prompt()"]
        SavePrompt --> GenerateNextChunk["Generate Next Chunk\n(using previous output as history_prompt)"]
        GenerateNextChunk --> HasMoreChunks{"More Chunks?"}
        HasMoreChunks -->|"Yes"| SavePrompt
        HasMoreChunks -->|"No"| Complete["Complete"]
    end
    
    Complete --> Concatenate["Concatenate Audio Segments"]
    Concatenate --> FinalAudio["Final Long-form Audio"]
```

The key technique is to use the output of each generation as the history prompt for the next segment, ensuring voice consistency throughout the longer audio:

1. Split long text into natural sections (sentences or paragraphs)
2. Generate audio for the first segment using a voice preset if desired
3. Save the generated audio as a prompt using `save_as_prompt()`
4. Use this saved prompt as history for the next segment
5. Repeat steps 3-4 for all segments
6. Concatenate the audio segments

Sources: [README.md:149-159]()

## Special Tokens

Bark supports various special tokens that trigger non-speech sounds or modify speech characteristics. These tokens should be included directly in your input text.

| Token/Pattern | Description | Example |
|---------------|-------------|---------|
| `[laughter]` | Generates laughing sounds | "That's funny [laughter]" |
| `[laughs]` | Alternative for laughing | "That's hilarious [laughs]" |
| `[sighs]` | Generates sighing sounds | "I can't believe it [sighs]" |
| `[music]` | Generates musical sounds | "[music] This is a song" |
| `[gasps]` | Generates gasping sounds | "Oh my! [gasps]" |
| `[clears throat]` | Generates throat clearing | "[clears throat] Let me explain" |
| `—` or `...` | Creates hesitations in speech | "I'm not sure... what to say" |
| `♪` | Indicates song lyrics | "♪ Happy birthday to you ♪" |
| CAPITALIZATION | Emphasizes specific words | "This is REALLY important" |
| `[MAN]`/`[WOMAN]` | Biases toward male/female voices | "[MAN] Hello there" |

Sources: [README.md:249-258]()

## Voice Customization with History Prompts

History prompts are used to maintain consistency in voice characteristics across generations or to use specific voice presets.

```mermaid
flowchart LR
    subgraph "History Prompt Sources"
        Preset["Predefined Presets\n(en_speaker_1, etc.)"] 
        CustomAudio["Custom Audio\nsave_as_prompt()"]
        NPZFile["NPZ File\n(.npz format)"]
        Dictionary["Dictionary with Keys:\n- semantic_prompt\n- coarse_prompt\n- fine_prompt"]
    end
    
    subgraph "History Prompt Usage"
        LoadPrompt["_load_history_prompt()"] --> SemanticHistory["Semantic History Tokens"]
        LoadPrompt --> CoarseHistory["Coarse History Tokens"]
        LoadPrompt --> FineHistory["Fine History Tokens"]
    end
    
    Preset --> LoadPrompt
    CustomAudio --> LoadPrompt
    NPZFile --> LoadPrompt
    Dictionary --> LoadPrompt
    
    SemanticHistory --> TextModel["Text Model"]
    CoarseHistory --> CoarseModel["Coarse Model"]
    FineHistory --> FineModel["Fine Model"]
```

You can provide a history prompt in various formats:
- Predefined speaker preset (e.g., `"v2/en_speaker_6"`)
- Path to a saved `.npz` file
- Dictionary with required keys
- Custom audio saved using `save_as_prompt()`

Sources: [bark/generation.py:356-374]()

## Advanced Generation Parameters

Each stage of Bark's generation pipeline accepts parameters for fine-tuning the output.

### Text-to-Semantic Parameters

```python
generate_text_semantic(
    text,
    history_prompt=None,
    temp=0.7,
    top_k=None,
    top_p=None,
    silent=False,
    min_eos_p=0.2,
    max_gen_duration_s=None,
    allow_early_stop=True,
    use_kv_caching=False
)
```

The key parameters for controlling semantic token generation:

| Parameter | Description | Default | Usage Notes |
|-----------|-------------|---------|------------|
| `temp` | Temperature for sampling | 0.7 | Higher values (>1.0) increase randomness, lower values (<0.7) increase determinism |
| `top_k` | Restricts sampling to top k tokens | None | Lower values increase output consistency |
| `top_p` | Nucleus sampling threshold | None | Values 0.7-0.9 balance creativity and coherence |
| `min_eos_p` | Minimum probability threshold for early stopping | 0.2 | Prevents cut-off generations |
| `max_gen_duration_s` | Maximum duration in seconds | None | Limits generation length |
| `use_kv_caching` | Enables key-value caching for faster inference | False | Speeds up generation at cost of small quality loss |

Sources: [bark/generation.py:377-514]()

### Semantic-to-Coarse Parameters

```python
generate_coarse(
    x_semantic,
    history_prompt=None,
    temp=0.7,
    top_k=None,
    top_p=None,
    silent=False,
    max_coarse_history=630,
    sliding_window_len=60,
    use_kv_caching=False
)
```

Parameters specific to coarse token generation:

| Parameter | Description | Default | Usage Notes |
|-----------|-------------|---------|------------|
| `max_coarse_history` | Maximum tokens of history to use | 630 | Range: 60-630, higher values provide more context |
| `sliding_window_len` | Window size for generation | 60 | Affects performance and generation quality |

Sources: [bark/generation.py:531-688]()

### Coarse-to-Fine Parameters

```python
generate_fine(
    x_coarse_gen,
    history_prompt=None,
    temp=0.5,
    silent=True
)
```

The final generation stage has fewer parameters but uses a different default temperature.

Sources: [bark/generation.py:691-797]()

## KV Caching for Performance Optimization

Key-Value (KV) caching is an optimization technique that can significantly speed up the generation process by storing previously computed attention keys and values.

```mermaid
flowchart TB
    Input["Input Tokens"] --> FirstPass["First Forward Pass"]
    FirstPass --> KVCache["KV Cache\nStores Attention Keys/Values"]
    
    subgraph "Subsequent Token Generation"
        NewToken["New Token"] --> ReducedPass["Reduced Forward Pass\n(Only processes new token)"]
        KVCache --> ReducedPass
        ReducedPass --> UpdatedKVCache["Updated KV Cache"]
        UpdatedKVCache --> NextToken["Next Token"]
        NextToken -.-> NewToken
    end
```

To enable KV caching:

1. Set `use_kv_caching=True` in `generate_text_semantic()` and `generate_coarse()`
2. This can provide up to 2x speedup on longer generations
3. May have a slight impact on generation quality

Sources: [bark/generation.py:459-460](), [bark/generation.py:641-646]()

## Advanced Environmental Configuration

Bark provides several environment variables to configure the system behavior:

| Environment Variable | Purpose | Default | Effect when True |
|---------------------|---------|---------|------------------|
| `SUNO_USE_SMALL_MODELS` | Use smaller models | False | Reduces VRAM usage to ~8GB, faster but lower quality |
| `SUNO_OFFLOAD_CPU` | Offload models to CPU when not in use | False | Reduces VRAM usage but slower switching between models |
| `SUNO_ENABLE_MPS` | Enable Metal Performance Shaders (Apple Silicon) | False | Enables GPU acceleration on Mac with M-series chips |

To set these variables in your Python code:

```python
import os
os.environ["SUNO_USE_SMALL_MODELS"] = "True"
os.environ["SUNO_OFFLOAD_CPU"] = "True"
```

Sources: [bark/generation.py:92-94](), [README.md:318-326]()

## Multilingual Voice Consistency

When generating audio in multiple languages with the same voice, you can leverage the history prompt mechanism to maintain voice consistency across languages.

```mermaid
flowchart TD
    Input["Text in Multiple Languages"] --> SplitByLanguage["Split Text by Language"]
    SplitByLanguage --> FirstLanguage["Generate First Language Segment"]
    FirstLanguage --> SaveVoice["Save as Voice Prompt"]
    SaveVoice --> NextLanguage["Generate Next Language Segment\nusing Same Voice Prompt"]
    NextLanguage --> MoreSegments{"More Segments?"}
    MoreSegments -->|"Yes"| NextLanguage
    MoreSegments -->|"No"| Combine["Combine Audio Segments"]
```

The technique:
1. Generate the first language segment with a preferred voice preset
2. Save that output as a voice prompt
3. Use this prompt for generating other language segments
4. This preserves voice characteristics while adapting to the target language

Sources: [README.md:86-110]()

## Using the Internal Generation Pipeline

For applications requiring more control, you can access Bark's internal generation pipeline directly instead of using the high-level `generate_audio()` function.

```mermaid
flowchart LR
    Text["Text Input"] --> TextToSemantic["text_to_semantic()"]
    TextToSemantic --> SemanticTokens["Semantic Tokens"]
    SemanticTokens --> SemanticToWaveform["semantic_to_waveform()"]
    SemanticToWaveform --> Audio["Audio Output"]
    
    subgraph "Fine-grained Control"
        SemanticTokens --> GenerateCoarse["generate_coarse()"]
        GenerateCoarse --> CoarseTokens["Coarse Tokens"]
        CoarseTokens --> GenerateFine["generate_fine()"]
        GenerateFine --> FineTokens["Fine Tokens"]
        FineTokens --> CodecDecode["codec_decode()"]
        CodecDecode -.-> Audio
    end
```

Example pipeline usage:

```python
# Generate semantic tokens with specific parameters
semantic_tokens = generate_text_semantic(
    text="Hello world",
    history_prompt="v2/en_speaker_1",
    temp=0.6,
    top_k=50
)

# Optional: Modify semantic tokens programmatically
# ...

# Generate coarse tokens with different parameters
coarse_tokens = generate_coarse(
    semantic_tokens,
    history_prompt="v2/en_speaker_1",
    temp=0.7
)

# Generate fine tokens
fine_tokens = generate_fine(
    coarse_tokens,
    history_prompt="v2/en_speaker_1",
    temp=0.5
)

# Decode to audio
audio_array = codec_decode(fine_tokens)
```

This approach gives you:
1. Access to intermediate representations
2. Ability to apply different parameters at each stage
3. Opportunity to modify tokens before the next generation stage

Sources: [bark/generation.py:377-820]()

## Integration with HuggingFace Transformers

For integration with HuggingFace's ecosystem, Bark provides a Transformers-compatible interface with the same capabilities:

```python
from transformers import AutoProcessor, BarkModel

processor = AutoProcessor.from_pretrained("suno/bark")
model = BarkModel.from_pretrained("suno/bark")

# Advanced processing with custom parameters
inputs = processor(
    "Hello world", 
    voice_preset="v2/en_speaker_6",
    text_temp=0.7,
    waveform_temp=0.5
)

# Generation with custom settings
audio_array = model.generate(
    **inputs,
    max_new_tokens=256,
    semantic_top_p=0.9,
    coarse_top_p=0.8,
    fine_top_p=0.7
)
```

This interface provides similar advanced capabilities while making it easy to integrate with other HuggingFace models and pipelines.

Sources: [README.md:182-228]()

---

