<!-- source: DeepWiki mcp.deepwiki.com · repo nari-labs/dia · page 3 Using Dia · fetched 2026-11-19 -->

# Using Dia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/simple.py](example/simple.py)

</details>



This document provides a comprehensive overview of how to use the Dia text-to-speech system for generating dialogue from text. It covers the various interfaces available, input formatting guidelines, and basic usage patterns. For more detailed information about specific interfaces, please refer to the following pages:

- [Python API](#3.1)
- [Voice Cloning](#3.2)
- [Command Line Interface](#3.3)
- [Gradio Web Interface](#3.4)

## Available Interfaces

Dia offers multiple ways to interact with the system, each designed for different use cases and user preferences.

```mermaid
graph TD
    User["User"]
    
    subgraph "Interface Options"
        PythonAPI["Python API\ndia.model.Dia"]
        CLI["Command Line Interface\ncli.py"]
        GradioUI["Gradio Web Interface\napp.py"]
    end
    
    subgraph "Core Functionality"
        ModelLoading["Model Loading\nDia.from_pretrained()"]
        TextGeneration["Text Generation\nDia.generate()"]
        AudioSaving["Audio Saving\nDia.save_audio()"]
    end
    
    User --> PythonAPI
    User --> CLI
    User --> GradioUI
    
    PythonAPI --> ModelLoading
    CLI --> ModelLoading
    GradioUI --> ModelLoading
    
    ModelLoading --> TextGeneration
    TextGeneration --> AudioSaving
    
    AudioSaving --> Output["Generated MP3 Audio"]
```

Sources: [README.md:69-86](), [example/simple.py:1-10]()

## Input Format

### Speaker Tags

Dia recognizes speaker tags in the input text to differentiate between speakers in a dialogue:

- `[S1]` - Indicates the first speaker
- `[S2]` - Indicates the second speaker

Example: `[S1] Hello there! [S2] Hi, how are you today?`

### Non-verbal Communications

The model can generate various non-verbal sounds when they are included in parentheses within the text:

```
[S1] That's really funny! (laughs)
[S2] Just a moment. (clears throat) Let me explain.
```

The following non-verbal cues are supported:

| Category | Supported Cues |
|----------|----------------|
| Vocal reactions | laughs, chuckle, sighs, gasps, groans, screams |
| Respiratory | coughs, sneezes, inhales, exhales, sniffs |
| Sound effects | claps, beep, applause, burps |
| Musical | singing, sings, humming, whistles |
| Other | clears throat, mumbles |

Sources: [README.md:60-66]()

## Basic Usage

### Using the Python API

The most direct way to use Dia is through its Python API:

1. **Install the package**:
   ```bash
   pip install git+https://github.com/nari-labs/dia.git
   ```

2. **Load and use the model**:
   ```python
   from dia.model import Dia
   
   # Load the model
   model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")
   
   # Prepare text input with speaker tags
   text = "[S1] Dia is an open weights text to dialogue model. [S2] You get full control over scripts and voices."
   
   # Generate audio
   output = model.generate(text, use_torch_compile=True, verbose=True)
   
   # Save the output to an MP3 file
   model.save_audio("output.mp3", output)
   ```

Sources: [README.md:72-84](), [example/simple.py:1-10]()

### Using the Gradio Interface

For a user-friendly graphical interface:

1. **Clone and set up the repository**:
   ```bash
   git clone https://github.com/nari-labs/dia.git
   cd dia
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   ```

2. **Run the Gradio application**:
   ```bash
   python app.py
   ```

3. The web interface will open in your browser, allowing you to input text and generate audio interactively.

Sources: [README.md:37-55]()

## Generation Process

The following diagram illustrates the data flow from input text to output audio:

```mermaid
flowchart LR
    subgraph "Input"
        text["Text Input\nWith [S1]/[S2] Tags"]
        audioPrompt["Optional Audio Prompt\nFor Voice Cloning"]
    end
    
    subgraph "Dia.generate() Process"
        textProcessing["Text Processing\nTokenization"]
        modelEncoding["Encoder Processing\nEncoderInferenceState"]
        modelDecoding["Decoder Processing\nDecoderInferenceState"]
        audioProcessing["DAC Audio Decoding"]
    end
    
    subgraph "Output"
        audioOutput["Audio Waveform"]
        saveFunc["Dia.save_audio()\nWrites MP3 File"]
    end
    
    text --> textProcessing
    audioPrompt --> modelDecoding
    
    textProcessing --> modelEncoding
    modelEncoding --> modelDecoding
    modelDecoding --> audioProcessing
    audioProcessing --> audioOutput
    audioOutput --> saveFunc
```

Sources: [README.md:16-20](), [example/simple.py:1-10]()

## Voice Cloning

Dia supports voice cloning by conditioning the output on an audio prompt. This allows the model to mimic the voice characteristics of the provided audio sample.

For detailed voice cloning instructions, see the [Voice Cloning](#3.2) page.

Basic voice cloning workflow:
1. Obtain an audio sample of the voice you want to clone
2. Provide both the audio sample and its transcript to the model
3. Add your script (the text you want converted to speech)
4. The model will generate audio in a voice similar to the provided sample

Sources: [README.md:66-68]()

## Performance Considerations

Dia's performance varies depending on hardware and precision settings:

| Precision | Real-time factor with compile | Real-time factor without compile | VRAM Usage |
|:---------:|:-----------------------------:|:--------------------------------:|:----------:|
| `bfloat16` | 2.1x | 1.5x | ~10GB |
| `float16` | 2.2x | 1.3x | ~10GB |
| `float32` | 1.0x | 0.9x | ~13GB |

*Note*: A real-time factor of 2.0x means the model generates audio twice as fast as the duration of the audio itself.

Currently, Dia has been tested primarily on GPUs (requires PyTorch 2.0+ and CUDA 12.6). The initial run will take longer as the Descript Audio Codec needs to be downloaded.

Sources: [README.md:88-101]()

## Usage Workflow

The following sequence diagram illustrates the typical workflow when using Dia:

```mermaid
sequenceDiagram
    actor User
    participant Interface as "Interface (Python/CLI/Gradio)"
    participant DiaModel as "dia.model.Dia"
    participant DAC as "Descript Audio Codec"
    
    User->>Interface: Provide text with speaker tags
    opt Voice Cloning
        User->>Interface: Provide audio prompt
    end
    
    Interface->>DiaModel: Dia.from_pretrained()
    Note over DiaModel: Loads model weights and DAC
    
    Interface->>DiaModel: Dia.generate(text)
    
    DiaModel->>DiaModel: Process text and tokenize
    
    loop Until generation complete
        DiaModel->>DiaModel: Run encoder/decoder inference
    end
    
    DiaModel->>DAC: Decode audio tokens
    DAC->>DiaModel: Return waveform
    
    DiaModel->>Interface: Return audio data
    Interface->>User: Present audio output
    
    opt Save to file
        Interface->>DiaModel: Dia.save_audio()
        DiaModel->>User: Save MP3 file
    end
```

Sources: [README.md:69-86](), [example/simple.py:1-10]()

## Common Parameters

When using the `generate()` method, you can customize generation with these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `audio_prompt` | Audio file for voice cloning | None |
| `audio_prompt_text` | Transcript of audio prompt | None |
| `use_torch_compile` | Whether to use torch.compile for faster inference | False |
| `temperature` | Controls randomness of generation | 1.0 |
| `top_p` | Controls diversity of generation | 0.9 |
| `seed` | Random seed for reproducibility | None |
| `verbose` | Whether to print progress information | False |

Note that the model does not maintain a persistent voice by default. To achieve consistent voices across multiple generations, either provide an audio prompt or set a fixed seed value.

Sources: [README.md:57-59](), [example/simple.py:8]()

## Limitations and Ethical Considerations

Dia is intended for research and educational use only. The following uses are strictly prohibited:

- Identity misuse (producing audio resembling real individuals without permission)
- Creating deceptive content (fake news, misinformation)
- Any illegal or malicious activities

The model currently supports only English generation.

Sources: [README.md:110-117]()

---

