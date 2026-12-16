<!-- source: DeepWiki mcp.deepwiki.com · repo neonbjb/tortoise-tts · page 3 Command-line Interfaces · fetched 2026-11-19 -->

# Command-line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/tortoise_tts.py](scripts/tortoise_tts.py)
- [tortoise/data/layman.txt](tortoise/data/layman.txt)
- [tortoise/do_tts.py](tortoise/do_tts.py)
- [tortoise/models/transformer.py](tortoise/models/transformer.py)
- [tortoise/read.py](tortoise/read.py)
- [tortoise/utils/text.py](tortoise/utils/text.py)

</details>



This page documents the command-line interfaces (CLIs) available in Tortoise TTS. These tools provide different ways to generate speech from text, ranging from single phrases to long-form documents, with various options for performance optimization and voice customization. For programmatic access to Tortoise TTS, see [API Reference](#4).

## Overview of CLI Tools

Tortoise TTS provides several command-line tools designed for different use cases:

```mermaid
graph TD
    User["User"] --> |"Single phrase or sentence"| DoTTS["do_tts.py"]
    User --> |"Long text documents"| Read["read.py"]
    User --> |"Long text (optimized)"| ReadFast["read_fast.py"]
    User --> |"Network streaming"| SocketServer["socket_server.py"]

    DoTTS --> TTS["TextToSpeech API"]
    Read --> TTS
    ReadFast --> |"Uses optimizations"| TTS
    SocketServer --> TTS
    
    TTS --> AudioOut["Audio Output (.wav)"]
```

Sources: [README.md:137-169](). [tortoise/do_tts.py:1-52](), [tortoise/read.py:1-102]()

## Single Phrase Generation (do_tts.py)

The `do_tts.py` script is designed for generating speech from a single phrase or short text. It's the simplest entry point to Tortoise TTS.

### Basic Usage

```bash
python tortoise/do_tts.py --text "Your text here" --voice voice_name --preset fast
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--text` | Text to speak | Example text |
| `--voice` | Voice to use for generation | "random" |
| `--preset` | Voice quality preset | "fast" |
| `--output_path` | Directory for output files | "results/" |
| `--candidates` | Number of output candidates | 3 |
| `--seed` | Random seed for reproducibility | None |
| `--use_deepspeed` | Use DeepSpeed for acceleration | False |
| `--kv_cache` | Use KV cache for faster inference | True |
| `--half` | Use half precision | True |
| `--cvvp_amount` | CVVP model influence amount | 0.0 |

### Example

```bash
python tortoise/do_tts.py --text "Hello, this is Tortoise TTS!" --voice random --preset fast --output_path my_results/
```

This command will generate speech using a random voice with the "fast" quality preset and save the output to the "my_results/" directory.

Sources: [tortoise/do_tts.py:10-52](), [README.md:137-142]()

## Long-form Text Reading

Tortoise provides two scripts for handling longer texts:

1. `read.py` - Standard long-form text processing
2. `read_fast.py` - Optimized version for faster processing

These scripts break text into manageable chunks, process them sequentially, and combine the results.

```mermaid
graph TD
    Input["Text Input"] --> TextProcessor["Text Processor\n(split_and_recombine_text)"]
    TextProcessor --> Chunks["Text Chunks"]
    
    VoiceInput["Voice Selection"] --> VoiceLoader["Voice Loader\n(load_voices)"]
    VoiceLoader --> VoiceSamples["Voice Samples/Latents"]
    
    Chunks --> |"Process each chunk"| TTS["TextToSpeech API"]
    VoiceSamples --> TTS
    
    TTS --> AudioClips["Audio Segments"]
    AudioClips --> Combiner["Audio Combiner\n(torch.cat)"]
    Combiner --> FinalAudio["Final Audio\n(combined.wav)"]
    
    AudioClips --> |"Save individual segments"| SavedSegments["Individual .wav Files"]
```

Sources: [tortoise/read.py:1-102](), [tortoise/utils/text.py:1-74]()

### read.py Usage

```bash
python tortoise/read.py --textfile your_text_file.txt --voice voice_name --preset standard
```

### Key Parameters for read.py

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--textfile` | File containing text to read | Sample text |
| `--voice` | Voice to use | "pat" |
| `--preset` | Voice quality preset | "standard" |
| `--output_path` | Directory for outputs | "results/longform/" |
| `--output_name` | Output filename | "combined.wav" |
| `--regenerate` | Clip numbers to regenerate | None |
| `--candidates` | Output candidates per voice | 1 |
| `--use_deepspeed` | Use DeepSpeed | False |
| `--kv_cache` | Use KV cache | True |
| `--half` | Use half precision | True |

### Text Processing

The `read.py` and `read_fast.py` scripts use the `split_and_recombine_text` function to intelligently break text into manageable chunks while preserving sentence integrity:

1. Text is split at natural sentence boundaries (periods, question marks, exclamation points)
2. Quoted text is kept together when possible
3. Chunks are balanced to avoid being too short or too long
4. The `|` character can be used as an explicit split marker

### Example

```bash
python tortoise/read.py --textfile story.txt --voice emma --preset standard --output_path my_long_readings/
```

This command will convert the text in "story.txt" to speech using the "emma" voice with standard quality, breaking it into appropriate chunks and saving both individual segments and a combined audio file to "my_long_readings/".

Sources: [tortoise/read.py:13-102](), [tortoise/utils/text.py:4-73](), [README.md:158-171]()

## Performance Optimization Options

Tortoise TTS command-line interfaces provide several options for optimizing performance:

### Optimization Flags

| Flag | Purpose | Impact |
|------|---------|--------|
| `--use_deepspeed` | Enables DeepSpeed integration | Accelerates processing on supported hardware |
| `--kv_cache` | Enables key-value caching | Significantly speeds up autoregressive generation |
| `--half` | Uses half-precision (float16) | Reduces memory usage and increases speed |

### Quality Presets

| Preset | Quality | Speed | Use Case |
|--------|---------|-------|----------|
| `ultra_fast` | Lowest | Fastest | Quick drafts, streaming |
| `fast` | Lower | Fast | General use, decent quality |
| `standard` | Medium | Medium | Balanced quality/speed |
| `high_quality` | Highest | Slowest | Production-quality outputs |

```mermaid
graph LR
    subgraph "TTS Processing Pipeline"
        direction LR
        Text["Text Input"] --> AR["Autoregressive Model"]
        AR --> |"Mel Codes"| Diff["Diffusion Model"]
        Diff --> |"Mel Spectrogram"| Voc["HiFiGAN Vocoder"]
        Voc --> Audio["Audio Output"]
    end
    
    subgraph "Optimization Techniques"
        DS["--use_deepspeed"] --> |"Accelerates"| AR
        KV["--kv_cache"] --> |"Accelerates"| AR
        Half["--half"] --> |"Reduces memory usage in"| AR
        Half --> |"Reduces memory usage in"| Diff
        
        Preset["Quality Preset"] --> |"Controls iterations in"| Diff
        Preset --> |"Controls samples in"| AR
    end
```

Sources: [tortoise/do_tts.py:16-18](), [tortoise/read.py:27-29](), [README.md:183-212]()

## Voice Options

Tortoise TTS provides flexible voice selection options across all command-line interfaces:

### Voice Selection Syntax

| Syntax | Example | Description |
|--------|---------|-------------|
| Single voice | `--voice emma` | Uses a specific voice from the voices/ directory |
| Random voice | `--voice random` | Selects a random voice from available options |
| Voice combination | `--voice emma&pat` | Combines characteristics of two voices |
| Multiple voices | `--voice emma,pat` | Generates separate outputs for each voice |

When using multiple voices with comma separation, each voice will generate a separate output file. When using the `&` operator, voices are blended to create a hybrid voice.

Sources: [tortoise/do_tts.py:13-14](), [tortoise/read.py:15-16](), [README.md:140-141]()

## Socket Streaming

The `socket_server.py` script provides a socket server implementation for streaming TTS:

```bash
python tortoise/socket_server.py
```

This starts a socket server that listens on port 5000 for TTS requests, enabling network-based integration with other applications.

Sources: [README.md:144-146]()

## Command-Line Interfaces and System Architecture

The following diagram illustrates how the command-line interfaces connect to the underlying Tortoise TTS system:

```mermaid
graph TD
    subgraph "Command-line Interfaces"
        DoTTS["do_tts.py"]
        Read["read.py"]
        ReadFast["read_fast.py"]
        SocketServer["socket_server.py"]
    end
    
    subgraph "API Layer"
        API["TextToSpeech class"]
        TtsWithPreset["tts_with_preset method"]
    end
    
    subgraph "Core Models"
        AR["UnifiedVoice Model\n(Autoregressive)"]
        Diffusion["DiffusionTts Model"]
        Vocoder["HiFiGAN Vocoder"]
    end
    
    subgraph "Processing Utilities"
        TextProc["Text Processing\n(split_and_recombine_text)"]
        VoiceLoader["Voice Loading\n(load_voices)"]
        AudioUtils["Audio Processing"]
    end
    
    DoTTS --> API
    Read --> API
    ReadFast --> API
    SocketServer --> API
    
    API --> TtsWithPreset
    TtsWithPreset --> TextProc
    TtsWithPreset --> VoiceLoader
    
    TtsWithPreset --> AR
    AR --> |"Mel Codes"| Diffusion
    Diffusion --> |"Mel Spectrogram"| Vocoder
    Vocoder --> |"Audio Waveform"| AudioUtils
    
    AudioUtils --> |".wav files"| Output["Audio Output"]
```

Sources: [tortoise/do_tts.py:30-47](), [tortoise/read.py:32-90](), [README.md:137-171]()

## Advanced Usage Examples

### Generating Multiple Candidates

```bash
python tortoise/do_tts.py --text "Hello world" --voice random --candidates 5
```
This generates 5 different renditions of the same text with the same voice, allowing you to select the best one.

### Regenerating Specific Segments in Long-form

```bash
python tortoise/read.py --textfile book.txt --voice pat --regenerate 3,7,12
```
This regenerates only segments 3, 7, and 12 of a previously processed text, useful for fixing problematic segments.

### Using a Custom Voice

```bash
python tortoise/do_tts.py --text "Custom voice example" --voice my_custom_voice
```
This uses a custom voice from the voices/ directory (which should contain audio samples of the voice).

Sources: [tortoise/do_tts.py:22-24](), [tortoise/read.py:21-22]()

---

