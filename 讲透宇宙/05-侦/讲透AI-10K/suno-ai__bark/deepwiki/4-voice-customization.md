<!-- source: DeepWiki mcp.deepwiki.com · repo suno-ai/bark · page 4 Voice Customization · fetched 2026-11-19 -->

# Voice Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bark/api.py](bark/api.py)
- [bark/generation.py](bark/generation.py)

</details>



This document explains how to customize voices in Bark text-to-audio generation. Voice customization in Bark is achieved through "history prompts," which allow you to influence the characteristics of the generated audio. This page covers how to use built-in voice presets, how history prompts work internally, and how to save your own custom voice presets.

For information about the overall generation pipeline, see [Generation Pipeline](#2.2).

## Understanding History Prompts

History prompts are a key feature for voice customization in Bark. They provide context to guide the model in generating audio with specific voice characteristics.

### What are History Prompts?

History prompts are pre-generated audio samples that Bark uses as a reference to maintain consistent voice characteristics throughout the generation process. When you provide a history prompt, the model analyzes its semantic, coarse, and fine-grained features to continue generating audio with similar voice qualities.

```mermaid
flowchart TD
    subgraph "History Prompt Structure"
        HistoryPrompt["History Prompt File (.npz)"] --> SemanticPrompt["semantic_prompt\n(linguistic patterns)"]
        HistoryPrompt --> CoarsePrompt["coarse_prompt\n(voice identity)"]
        HistoryPrompt --> FinePrompt["fine_prompt\n(audio details)"]
    end
    
    SemanticPrompt -.-> TextModel["Text Model"]
    CoarsePrompt -.-> CoarseModel["Coarse Model"]
    FinePrompt -.-> FineModel["Fine Model"]
    
    TextInput["Text Input"] --> TextModel
    TextModel --> SemanticTokens["Semantic Tokens"]
    SemanticTokens --> CoarseModel
    CoarseModel --> CoarseTokens["Coarse Tokens"]
    CoarseTokens --> FineModel
    FineModel --> FineTokens["Fine Tokens"]
    FineTokens --> AudioOutput["Audio Output"]
```

Sources: [bark/generation.py:356-374](), [bark/api.py:8-33](), [bark/api.py:35-74]()

### Built-in Voice Presets

Bark includes over 100 pre-built voice presets across multiple languages. These presets are stored in the repository's assets directory and can be accessed using a simple string identifier.

```mermaid
flowchart TD
    subgraph "Voice Preset Library"
        EnglishPresets["English Presets\n(v2/en_speaker_0 to v2/en_speaker_9)"]
        GermanPresets["German Presets\n(v2/de_speaker_0 to v2/de_speaker_9)"]
        SpanishPresets["Spanish Presets\n(v2/es_speaker_0 to v2/es_speaker_9)"]
        OtherLanguages["Other Language Presets\n(fr, hi, it, ja, ko, pl, pt, ru, tr, zh)"]
    end
    
    User["User"] --> SelectPreset["Select History Prompt"]
    SelectPreset --> EnglishPresets
    SelectPreset --> GermanPresets
    SelectPreset --> SpanishPresets
    SelectPreset --> OtherLanguages
    SelectPreset --> CustomPrompt["Custom Prompt (.npz file)"]
    
    SelectPreset --> LoadHistoryPrompt["_load_history_prompt()"]
    LoadHistoryPrompt --> GenerationPipeline["Generation Pipeline"]
```

Sources: [bark/generation.py:71-75](), [README.md:132-134]()

## Using History Prompts

### Basic Usage

To use a history prompt, simply pass it to the `generate_audio` function:

```python
from bark import generate_audio, SAMPLE_RATE
from scipy.io.wavfile import write as write_wav

# Generate audio with a specific voice preset
audio_array = generate_audio("Hello, my name is Suno.", history_prompt="v2/en_speaker_6")

# Save the audio to a file
write_wav("output.wav", SAMPLE_RATE, audio_array)
```

History prompts can be specified in three ways:

1. As a string identifier for built-in presets (e.g., `"v2/en_speaker_6"`)
2. As a path to a `.npz` file containing a saved prompt
3. As a dictionary containing semantic, coarse, and fine prompt components

Sources: [bark/api.py:86-125](), [bark/generation.py:356-374]()

### History Prompt Flow in Generation Pipeline

The following diagram illustrates how history prompts are integrated into Bark's generation pipeline:

```mermaid
flowchart TD
    User["User Input"] --> GenerateAudio["generate_audio()\ntext, history_prompt"]
    
    GenerateAudio --> TextToSemantic["text_to_semantic()\ntext, history_prompt"]
    TextToSemantic --> GenerateTextSemantic["generate_text_semantic()\ntext, history_prompt"]
    
    GenerateTextSemantic --> LoadHistoryPrompt1["_load_history_prompt()\nExtract semantic_prompt"]
    LoadHistoryPrompt1 --> SemanticTokens["Generate Semantic Tokens"]
    
    SemanticTokens --> SemanticToWaveform["semantic_to_waveform()\nsemantic_tokens, history_prompt"]
    
    SemanticToWaveform --> GenerateCoarse["generate_coarse()\nsemantic_tokens, history_prompt"]
    GenerateCoarse --> LoadHistoryPrompt2["_load_history_prompt()\nExtract coarse_prompt"]
    LoadHistoryPrompt2 --> CoarseTokens["Generate Coarse Tokens"]
    
    SemanticToWaveform --> GenerateFine["generate_fine()\ncoarse_tokens, history_prompt"]
    GenerateFine --> LoadHistoryPrompt3["_load_history_prompt()\nExtract fine_prompt"]
    LoadHistoryPrompt3 --> FineTokens["Generate Fine Tokens"]
    
    FineTokens --> CodecDecode["codec_decode()\nfine_tokens"]
    CodecDecode --> AudioArray["Audio Array"]
```

Sources: [bark/api.py:86-125](), [bark/generation.py:377-514](), [bark/generation.py:531-688](), [bark/generation.py:691-797]()

### Language and Voice Selection

Bark supports voice presets in multiple languages. The naming convention for voice presets is:

```
v2/{language_code}_speaker_{number}
```

Where:
- `{language_code}` is a two-letter language code (e.g., "en", "de", "fr")
- `{number}` is a digit from 0 to 9

For example:
- `v2/en_speaker_0` - English speaker 0
- `v2/de_speaker_3` - German speaker 3
- `v2/fr_speaker_7` - French speaker 7

The full list of supported languages:

| Language | Code |
|----------|------|
| English | en |
| German | de |
| Spanish | es |
| French | fr |
| Hindi | hi |
| Italian | it |
| Japanese | ja |
| Korean | ko |
| Polish | pl |
| Portuguese | pt |
| Russian | ru |
| Turkish | tr |
| Chinese | zh |

Sources: [bark/generation.py:55-68](), [README.md:260-277]()

## Creating Custom Voice Prompts

### Saving a Generation as a Prompt

You can save any generated audio as a custom voice prompt for future use. To do this, use the `output_full=True` parameter in the `generate_audio` function and then save the result using `save_as_prompt`:

```python
from bark import generate_audio, SAMPLE_RATE, save_as_prompt
from scipy.io.wavfile import write as write_wav

# Generate audio and get the full generation data
full_generation, audio_array = generate_audio(
    "I have a unique voice that you can reuse.",
    output_full=True
)

# Save the audio as usual
write_wav("output.wav", SAMPLE_RATE, audio_array)

# Save the generation as a prompt
save_as_prompt("my_custom_voice.npz", full_generation)

# Later, use your custom voice
new_audio = generate_audio(
    "This is using my custom voice.",
    history_prompt="my_custom_voice.npz"
)
```

Sources: [bark/api.py:77-83](), [bark/api.py:86-125]()

### Custom Voice Prompt API Flow

```mermaid
sequenceDiagram
    participant User
    participant generate_audio
    participant text_to_semantic
    participant semantic_to_waveform
    participant save_as_prompt
    
    User->>generate_audio: text, output_full=True
    generate_audio->>text_to_semantic: text
    text_to_semantic-->>generate_audio: semantic_tokens
    generate_audio->>semantic_to_waveform: semantic_tokens, output_full=True
    
    semantic_to_waveform->>semantic_to_waveform: Generate coarse tokens
    semantic_to_waveform->>semantic_to_waveform: Generate fine tokens
    semantic_to_waveform->>semantic_to_waveform: Create full_generation dict
    
    semantic_to_waveform-->>generate_audio: full_generation, audio_arr
    generate_audio-->>User: full_generation, audio_arr
    
    User->>save_as_prompt: "my_voice.npz", full_generation
    
    Note over User,save_as_prompt: Later usage
    
    User->>generate_audio: new_text, history_prompt="my_voice.npz"
    generate_audio-->>User: new_audio_arr
```

Sources: [bark/api.py:77-83](), [bark/api.py:86-125](), [bark/api.py:35-74]()

## Advanced Usage and Tips

### Voice Consistency in Long-Form Generation

For long-form audio generation, using the same history prompt throughout all segments helps maintain voice consistency. See the Long-Form Generation notebook in the repository for detailed examples.

### Temperature Control

Voice characteristics can be further controlled using temperature parameters:

- `text_temp`: Controls variation in semantic token generation (language patterns)
- `waveform_temp`: Controls variation in coarse token generation (voice characteristics)

Lower temperature values (closer to 0.0) result in more conservative and consistent outputs, while higher values (closer to 1.0) introduce more variation.

```python
# More consistent voice with lower temperatures
audio_array = generate_audio(
    "This voice should be very consistent.",
    history_prompt="v2/en_speaker_6",
    text_temp=0.4,      # Lower temperature for semantic tokens
    waveform_temp=0.4   # Lower temperature for coarse tokens
)

# More varied voice with higher temperatures
audio_array = generate_audio(
    "This voice will have more variation.",
    history_prompt="v2/en_speaker_6",
    text_temp=0.8,      # Higher temperature for semantic tokens
    waveform_temp=0.8   # Higher temperature for coarse tokens
)
```

Sources: [bark/api.py:86-125](), [bark/generation.py:377-514](), [bark/generation.py:531-688]()

### Limitations

It's important to note that Bark does not currently support true voice cloning. The history prompts help match tone, pitch, emotion and prosody of the reference audio, but cannot perfectly replicate a specific person's voice. Additionally, each generation may still have some variation even when using the same history prompt.

Sources: [README.md:132-134]()

## Internal Implementation

Internally, history prompts are processed by the `_load_history_prompt` function in the generation pipeline:

```mermaid
flowchart TD
    LoadHistoryPrompt["_load_history_prompt()"] --> CheckType{"Input Type?"}
    
    CheckType -->|".npz file path"| LoadNPZ["Load NPZ File"]
    CheckType -->|"preset name"| LoadBuiltIn["Load Built-in Preset\nfrom assets/prompts/"]
    CheckType -->|"dictionary"| ValidateDict["Validate Dictionary\nKeys: semantic_prompt,\ncoarse_prompt, fine_prompt"]
    
    LoadNPZ --> ExtractComponents["Extract Components:\n- semantic_prompt\n- coarse_prompt\n- fine_prompt"]
    LoadBuiltIn --> ExtractComponents
    ValidateDict --> ReturnPrompt["Return History Prompt"]
    ExtractComponents --> ReturnPrompt
    
    ReturnPrompt --> UseInGeneration["Use in Generation Pipeline"]
```

The `_load_history_prompt` function handles three types of inputs:
1. NPZ file path: Loads a saved prompt file
2. Preset name: Loads a built-in preset from assets/prompts/
3. Dictionary: Uses a directly provided prompt dictionary

Sources: [bark/generation.py:356-374]()

Each component of the history prompt is used in a different stage of the generation pipeline:
- `semantic_prompt`: Used in the text-to-semantic stage
- `coarse_prompt`: Used in the semantic-to-coarse stage
- `fine_prompt`: Used in the coarse-to-fine stage

This modular approach allows the model to maintain consistent voice characteristics throughout the entire generation process.

---

