<!-- source: DeepWiki mcp.deepwiki.com · repo neonbjb/tortoise-tts · page 5 Voice System · fetched 2026-11-19 -->

# Voice System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/finetuned/lj/1.mp3](examples/finetuned/lj/1.mp3)
- [examples/finetuned/lj/2.mp3](examples/finetuned/lj/2.mp3)
- [examples/finetuned/lj/3.mp3](examples/finetuned/lj/3.mp3)
- [examples/finetuned/lj/4.mp3](examples/finetuned/lj/4.mp3)
- [tortoise/utils/audio.py](tortoise/utils/audio.py)

</details>



This document explains the voice system in Tortoise TTS, a core feature that enables the platform's multi-voice capabilities. It covers how voices are represented, stored, and used, as well as how to create custom voices and manipulate existing ones. For information about the high-level architecture, see [Tortoise TTS Overview](#1), and for details on the underlying autoregressive model, see [Autoregressive Model](#6.1).

## Voice System Overview

The Voice System is what allows Tortoise TTS to generate speech that mimics the characteristics of specified voices without requiring separate models for each voice. This is accomplished through voice conditioning, where reference audio samples are processed to extract voice characteristics that then guide the speech generation process.

```mermaid
graph TD
    subgraph "Voice System Components"
        VoiceInput["Voice Input"] --> |"can be"| BuiltIn["Built-in Voice"]
        VoiceInput --> |"can be"| CustomVoice["Custom Voice"]
        VoiceInput --> |"can be"| RandomVoice["Random Voice"]
        
        BuiltIn --> VoiceDir["Voice Directory"]
        CustomVoice --> AudioSamples["Audio Samples"]
        
        VoiceDir --> |"contains"| WavFiles["WAV Files"]
        VoiceDir --> |"contains"| Mp3Files["MP3 Files"]
        VoiceDir --> |"may contain"| PthFile["PTH File (cached latents)"]
        
        WavFiles --> VoiceProcess["Voice Processing"]
        Mp3Files --> VoiceProcess
        AudioSamples --> VoiceProcess
        PthFile --> |"skips processing"| CondLatents["Conditioning Latents"]
        
        VoiceProcess --> CondLatents
        RandomVoice --> |"generates"| RandomLatents["Random Latents"]
        
        CondLatents --> TTSPipeline["TTS Pipeline"]
        RandomLatents --> TTSPipeline
    end
```

Sources: [tortoise/utils/audio.py:89-148](). [README.md:1-39]().

## Voice Storage and Organization

Voices in Tortoise TTS are organized in a directory structure under the built-in voices directory. Each voice is represented by a subdirectory containing one or more WAV, MP3, or PTH files.

```mermaid
graph TD
    VoicesDir["BUILTIN_VOICES_DIR"] --> |"contains"| Voice1["voice1/"]
    VoicesDir --> |"contains"| Voice2["voice2/"]
    VoicesDir --> |"can contain"| CustomVoice["custom_voice/"]
    
    Voice1 --> |"contains"| AudioFile1["sample1.wav"]
    Voice1 --> |"contains"| AudioFile2["sample2.mp3"]
    Voice1 --> |"may contain"| LatentFile["voice1.pth"]
    
    CustomVoice --> |"contains"| CustomFile1["sample1.wav"]
    CustomVoice --> |"contains"| CustomFile2["sample2.mp3"]
    
    subgraph "Code Representation"
        GetVoices["get_voices()"] --> VoiceDict["Dictionary {voice_name: file_paths}"]
        LoadVoice["load_voice(voice_name)"] --> |"returns"| ReturnValue["(audio_samples, latents)"]
    end
```

Sources: [tortoise/utils/audio.py:13-13](), [tortoise/utils/audio.py:89-98]().

## Voice Representation and Processing

Voices in Tortoise TTS are represented internally as conditioning latents that capture the unique characteristics of a voice. These latents are used to guide both the autoregressive model and the diffusion model during speech generation.

```mermaid
graph LR
    subgraph "Voice Processing Pipeline"
        AudioInput["Audio Files"] --> LoadAudio["load_audio()"]
        LoadAudio --> AudioTensor["Audio Tensor"]
        AudioTensor --> AudioProcessing["Audio Processing"]
        AudioProcessing --> ConditioningEncoder["ConditioningEncoder"]
        ConditioningEncoder --> ConditioningLatents["Conditioning Latents"]
        
        ConditioningLatents --> |"conditions"| ARModel["UnifiedVoice Model"]
        ConditioningLatents --> |"conditions"| DiffModel["DiffusionTts Model"]
        
        Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> TokenIDs["Token IDs"]
        TokenIDs --> ARModel
        ARModel --> MelCodes["Mel Codes"]
        MelCodes --> DiffModel
        DiffModel --> MelSpec["Mel Spectrogram"]
        MelSpec --> Vocoder["HiFiGAN Vocoder"]
        Vocoder --> Audio["Audio Output"]
    end
```

Sources: [tortoise/utils/audio.py:16-56](), [tortoise/utils/audio.py:104-124]().

## Using Voices

### Built-in Voices

Tortoise TTS comes with several built-in voices stored in the `voices` directory. To use a built-in voice:

```python
# Via Command Line
python tortoise/do_tts.py --text "Hello world" --voice <voice_name> --preset fast

# Via API
from tortoise.api import TextToSpeech
tts = TextToSpeech()
pcm_audio = tts.tts_with_preset("Hello world", voice="<voice_name>", preset="fast")
```

### Random Voice

You can generate speech with random voice characteristics by specifying "random" as the voice:

```python
# Via Command Line
python tortoise/do_tts.py --text "Hello world" --voice random --preset fast

# Via API
from tortoise.api import TextToSpeech
tts = TextToSpeech()
pcm_audio = tts.tts_with_preset("Hello world", voice="random", preset="fast")
```

### Custom Voices

You can create custom voices by providing audio samples of the target voice.

#### Using Raw Audio Samples

```python
from tortoise.api import TextToSpeech
from tortoise.utils.audio import load_audio

# Load voice samples
voice_samples = [
    load_audio("path/to/sample1.wav", 22050),
    load_audio("path/to/sample2.wav", 22050)
]

# Initialize TTS
tts = TextToSpeech()

# Generate speech with the custom voice
pcm_audio = tts.tts_with_preset("Hello world", voice_samples=voice_samples, preset="fast")
```

#### Creating a Custom Voice Directory

To create a reusable custom voice, create a directory under your voices directory with WAV or MP3 files:

```
tortoise/voices/my_custom_voice/
    sample1.wav
    sample2.mp3
```

Then use it like a built-in voice:

```python
pcm_audio = tts.tts_with_preset("Hello world", voice="my_custom_voice", preset="fast")
```

The first time a voice is used, a `.pth` file may be created in the voice directory to cache the processed voice data for faster loading in the future.

Sources: [README.md:137-146](), [tortoise/utils/audio.py:104-124]().

## Voice Manipulation

### Combining Multiple Voices

Tortoise TTS allows combining multiple voices to create a blended voice:

```python
# Using voice names
pcm_audio = tts.tts_with_preset("Hello world", voice=["voice1", "voice2"], preset="fast")

# Using raw samples
from tortoise.utils.audio import load_voices
voice_clips, _ = load_voices(["voice1", "voice2"])
pcm_audio = tts.tts_with_preset("Hello world", voice_samples=voice_clips, preset="fast")
```

Note that you can only combine voices of the same type (either all raw audio samples or all latent PTH files).

Sources: [tortoise/utils/audio.py:127-148]().

## Voice System API

The Voice System provides several key functions for working with voices:

| Function | Description |
|----------|-------------|
| `get_voices(extra_voice_dirs=[])` | Lists available voices in the built-in and extra directories |
| `load_audio(audiopath, sampling_rate)` | Loads an audio file and returns a tensor |
| `load_voice(voice, extra_voice_dirs=[])` | Loads a voice by name, returning either audio samples or latents |
| `load_voices(voices, extra_voice_dirs=[])` | Loads and optionally combines multiple voices |
| `save_pth(conds, save_path)` | Saves conditioning data to a PTH file |

### Voice Loading Process

```mermaid
graph TD
    VoiceName["Voice Name"] --> LoadVoice["load_voice()"]
    LoadVoice --> CheckRandom{"Is 'random'?"}
    CheckRandom -- "Yes" --> ReturnNull["Return None, None"]
    CheckRandom -- "No" --> GetVoices["get_voices()"]
    GetVoices --> FindVoice["Find voice paths"]
    FindVoice --> CheckPTH{"Is single .pth file?"}
    CheckPTH -- "Yes" --> LoadPTH["Load PTH file"]
    LoadPTH --> ReturnLatents["Return None, latents"]
    CheckPTH -- "No" --> LoadAudioFiles["Load audio files"]
    LoadAudioFiles --> CreatePTH{"Need to create PTH?"}
    CreatePTH -- "Yes" --> SaveLatents["Save audio as PTH"]
    SaveLatents --> ReturnSamples["Return samples, None"]
    CreatePTH -- "No" --> ReturnSamples
```

Sources: [tortoise/utils/audio.py:89-148](), [tortoise/utils/audio.py:29-56]().

## Technical Details

### Audio Loading

Voice audio samples are loaded using the `load_audio` function, which handles both WAV and MP3 formats. The function:

1. Loads the audio file
2. Converts it to a mono channel if necessary
3. Resamples it to the target sampling rate (usually 22050 Hz)
4. Normalizes the amplitude

```python
# Example of loading voice samples
from tortoise.utils.audio import load_audio
samples = load_audio("path/to/voice_sample.wav", 22050)
```

### Voice Latent Generation

The actual conditioning latents are generated through a two-step process:

1. Audio processing: The raw audio is processed to extract relevant features
2. Conditioning encoding: These features are encoded into latent vectors that capture the voice characteristics

The conditioning latents are then used to guide both the autoregressive model and the diffusion model to generate speech that mimics the target voice.

Sources: [tortoise/utils/audio.py:16-56]().

## Example: Complete Voice Usage Flow

```python
from tortoise.api import TextToSpeech
from tortoise.utils.audio import load_audio, load_voice, load_voices

# Initialize TTS
tts = TextToSpeech()

# 1. Using a built-in voice
pcm_audio = tts.tts_with_preset("Using a built-in voice", voice="random", preset="fast")

# 2. Using a custom voice from audio samples
voice_samples = [
    load_audio("path/to/sample1.wav", 22050),
    load_audio("path/to/sample2.wav", 22050)
]
pcm_audio = tts.tts_with_preset("Using custom voice samples", voice_samples=voice_samples, preset="fast")

# 3. Loading a voice by name
voice_clips, voice_latents = load_voice("my_custom_voice")
if voice_clips is not None:
    pcm_audio = tts.tts_with_preset("Using loaded voice clips", voice_samples=voice_clips, preset="fast")
elif voice_latents is not None:
    # The API handles latents internally
    pcm_audio = tts.tts_with_preset("Using loaded voice latents", voice="my_custom_voice", preset="fast")

# 4. Combining multiple voices
voice_clips, voice_latents = load_voices(["voice1", "voice2"])
if voice_clips is not None:
    pcm_audio = tts.tts_with_preset("Using combined voices", voice_samples=voice_clips, preset="fast")
```

Sources: [README.md:177-211](), [tortoise/utils/audio.py:89-148]().

---

