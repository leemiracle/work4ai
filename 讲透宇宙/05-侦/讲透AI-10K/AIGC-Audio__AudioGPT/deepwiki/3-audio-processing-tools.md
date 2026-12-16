<!-- source: DeepWiki mcp.deepwiki.com · repo AIGC-Audio/AudioGPT · page 3 Audio Processing Tools · fetched 2026-11-19 -->

# Audio Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [assets/README.md](assets/README.md)
- [assets/detection.png](assets/detection.png)
- [assets/m2b.png](assets/m2b.png)
- [assets/mix1.wav](assets/mix1.wav)
- [assets/sound_extraction.png](assets/sound_extraction.png)
- [assets/tsd.png](assets/tsd.png)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of the various audio processing tools available in the AudioGPT system. These tools enable users to perform a wide range of audio-related tasks including speech synthesis, audio generation, audio analysis, singing voice synthesis, and conversion between visual and audio modalities. For information about how these tools fit into the overall system architecture, see [System Architecture](#2).

## Tool Categories

The audio processing tools in AudioGPT are organized into five main categories, each containing specialized tools for different audio-related tasks.

```mermaid
graph TD
    AudioTools["Audio Processing Tools"] --> SpeechTools["Speech Processing Tools"]
    AudioTools --> GenTools["Audio Generation Tools"]
    AudioTools --> AnalysisTools["Audio Analysis Tools"]
    AudioTools --> SingingTools["Singing Voice Synthesis"]
    AudioTools --> VisualAudioTools["Visual-Audio Conversion Tools"]
    
    SpeechTools --> TTS["TTS (PortaSpeech)"]
    SpeechTools --> StyleTTS["TTS_OOD (GenerSpeech)"]
    SpeechTools --> ASR["ASR (Whisper)"]
    SpeechTools --> Binaural["Binaural (NeuralWarp)"]
    
    GenTools --> T2A["T2A (Make-An-Audio)"]
    GenTools --> Inpaint["Inpaint (Make-An-Audio)"]
    
    AnalysisTools --> A2T["A2T (AudioCap)"]
    AnalysisTools --> SD["SoundDetection (PVT)"]
    AnalysisTools --> TSD["TargetSoundDetection (CLIP+TSDNet)"]
    AnalysisTools --> SE["SoundExtraction (LASSNet)"]
    
    SingingTools --> T2S["T2S (DiffSinger)"]
    SingingTools --> VISinger["t2s_VISinger (VISinger)"]
    
    VisualAudioTools --> I2A["I2A (Make-An-Audio)"]
    VisualAudioTools --> GeneFace["GeneFace (GeneFace)"]
```

Sources: [audio-chatgpt.py:1-773](), [README.md:19-55]()

## Speech Processing Tools

### Text-to-Speech (TTS)

The Text-to-Speech tool converts written text into spoken words. It uses the PortaSpeech model to generate high-quality speech.

Implementation:
- Class: `TTS` defined in [audio-chatgpt.py:275-296]()
- Foundation model: PortaSpeech
- Input: Text string
- Output: Audio file with synthetic speech (.wav format)

Example usage:
```python
tts = TTS(device)
audio_filename = tts.inference("Here is some text to be converted to speech.")
```

Sources: [audio-chatgpt.py:275-296](), [README.md:22-26]()

### Style Transfer TTS (GenerSpeech)

This tool allows transferring the speaking style from a reference audio to a new piece of text, enabling style-controlled speech synthesis.

Implementation:
- Class: `TTS_OOD` defined in [audio-chatgpt.py:383-416]()
- Foundation model: GenerSpeech
- Input: Reference audio path and text, comma-separated
- Output: Audio file with style-transferred speech (.wav format)

Example usage:
```python
tts_ood = TTS_OOD(device)
audio_filename = tts_ood.inference("reference_audio.wav,Text to be spoken in the style of the reference audio.")
```

Sources: [audio-chatgpt.py:383-416](), [README.md:22-26]()

### Automatic Speech Recognition (ASR)

This tool converts spoken language into written text. It uses the Whisper model for accurate speech recognition.

Implementation:
- Class: `ASR` defined in [audio-chatgpt.py:560-576]()
- Foundation model: OpenAI's Whisper
- Input: Audio file path
- Output: Transcribed text

Example usage:
```python
asr = ASR(device)
text = asr.inference("speech_audio.wav")
```

Sources: [audio-chatgpt.py:560-576](), [README.md:22-26]()

### Mono-to-Binaural Conversion

This tool converts mono audio to binaural, creating a 3D audio effect that simulates how we naturally hear sounds.

Implementation:
- Class: `Binaural` defined in [audio-chatgpt.py:713-773]()
- Foundation model: NeuralWarp
- Input: Mono audio file path
- Output: Binaural audio file (.wav format)

Example usage:
```python
binaural = Binaural(device)
binaural_audio = binaural.inference("mono_audio.wav")
```

Sources: [audio-chatgpt.py:713-773](), [README.md:22-26]()

## Audio Generation Tools

### Text-to-Audio (T2A)

This tool generates audio based on textual descriptions. It can create various sounds from simple descriptions.

Implementation:
- Class: `T2A` defined in [audio-chatgpt.py:140-212]()
- Foundation model: Make-An-Audio
- Input: Text description
- Output: Audio file (.wav format)

Example usage:
```python
t2a = T2A(device)
audio_filename = t2a.inference("A piano playing a gentle melody.")
```

Sources: [audio-chatgpt.py:140-212](), [README.md:40-44]()

### Audio Inpainting

This tool fills in missing or corrupted portions of audio. It's useful for restoring audio quality by replacing damaged or unwanted sections.

Implementation:
- Class: `Inpaint` defined in [audio-chatgpt.py:418-558]()
- Foundation model: Make-An-Audio inpainting model
- Input: Audio file and a mask indicating regions to inpaint
- Output: Inpainted audio file (.wav format) and visualization (.png format)

Example usage:
```python
inpaint = Inpaint(device)
image_filename, audio_filename = inpaint.inference(input_audio, mel_and_mask)
```

Sources: [audio-chatgpt.py:418-558](), [README.md:40-44](), [assets/README.md:44-51]()

## Audio Analysis Tools

### Audio-to-Text (A2T)

This tool generates textual descriptions of audio content. It's useful for understanding what's happening in an audio clip.

Implementation:
- Class: `A2T` defined in [audio-chatgpt.py:578-587]()
- Foundation model: AudioCap
- Input: Audio file path
- Output: Textual description

Example usage:
```python
a2t = A2T(device)
caption = a2t.inference("audio_sample.wav")
```

Sources: [audio-chatgpt.py:578-587](), [README.md:45-47](), [assets/README.md:61-67]()

### Sound Detection

This tool identifies different sounds present in an audio clip. It can detect a wide range of sound events across the duration of the audio.

Implementation:
- Class: `SoundDetection` defined in [audio-chatgpt.py:612-673]()
- Foundation model: PVT (Pyramid Vision Transformer)
- Input: Audio file path
- Output: Visualization of detected sounds over time (.png format)

Example usage:
```python
sd = SoundDetection(device)
image_filename = sd.inference("audio_sample.wav")
```

Sources: [audio-chatgpt.py:612-673](), [README.md:45-47](), [assets/README.md:70-76]()

### Target Sound Detection

This tool detects specific sounds in audio based on textual descriptions. It's useful for finding particular sounds of interest.

Implementation:
- Class: `TargetSoundDetection` defined in [audio-chatgpt.py:775-805]()
- Foundation models: CLIP for text encoding + TSDNet for sound detection
- Input: Audio file path and textual description
- Output: Visualization showing where the target sound occurs (.png format)

Example usage:
```python
tsd = TargetSoundDetection(device)
result = tsd.inference("audio_sample.wav", "barking dog")
```

Sources: [audio-chatgpt.py:775-805](), [README.md:45-47](), [assets/README.md:86-90]()

### Sound Extraction

This tool extracts specific sounds from audio based on textual descriptions. It's useful for isolating sounds of interest from a mixed audio source.

Implementation:
- Class: `SoundExtraction` defined in [audio-chatgpt.py:675-711]()
- Foundation model: LASSNet
- Input: Audio file path and textual description, comma-separated
- Output: Extracted audio file (.wav format)

Example usage:
```python
se = SoundExtraction(device)
audio_filename = se.inference("audio_sample.wav,bird singing")
```

Sources: [audio-chatgpt.py:675-711](), [README.md:45-47](), [assets/README.md:92-97]()

## Singing Voice Synthesis

### Text-to-Singing (T2S)

This tool converts text and musical notation into singing. It generates a singing voice with the specified lyrics and melody.

Implementation:
- Class: `T2S` defined in [audio-chatgpt.py:298-339]()
- Foundation model: DiffSinger
- Input: Text, notes, and note durations, comma-separated
- Output: Audio file with singing (.wav format)

Example usage:
```python
t2s = T2S(device)
audio_filename = t2s.inference("Text to sing,C4 D4 E4,0.5 0.5 1.0")
```

Sources: [audio-chatgpt.py:298-339](), [README.md:33-37](), [NeuralSeq/inference/svs/ds_e2e.py:1-67]()

### VISinger

An alternative singing voice synthesis tool that offers different voice characteristics.

Implementation:
- Class: `t2s_VISinger` defined in [audio-chatgpt.py:341-381]()
- Foundation model: VISinger
- Input: Text, notes, and note durations, comma-separated
- Output: Audio file with singing (.wav format)

Example usage:
```python
visinger = t2s_VISinger(device)
audio_filename = visinger.inference("Text to sing,C4 D4 E4,0.5 0.5 1.0")
```

Sources: [audio-chatgpt.py:341-381](), [README.md:33-37]()

## Visual-Audio Conversion Tools

### Image-to-Audio (I2A)

This tool generates audio based on images. It can create sounds that match the content of an image.

Implementation:
- Class: `I2A` defined in [audio-chatgpt.py:214-273]()
- Foundation model: Make-An-Audio
- Input: Image file path
- Output: Audio file (.wav format)

Example usage:
```python
i2a = I2A(device)
audio_filename = i2a.inference("image.png")
```

Sources: [audio-chatgpt.py:214-273](), [README.md:53-54](), [assets/README.md:53-59]()

### GeneFace (Audio to Talking Head)

This tool animates a face to match a given audio clip, creating a talking head video.

Implementation:
- Class: `GeneFace` defined in [audio-chatgpt.py:589-611]()
- Foundation model: GeneFace
- Input: Audio file path
- Output: Video file with talking head (.mp4 format)

Example usage:
```python
geneface = GeneFace(device)
video_filename = geneface.inference("speech_audio.wav")
```

Sources: [audio-chatgpt.py:589-611](), [README.md:52-54]()

## Tool Implementation Architecture

Each audio processing tool in AudioGPT follows a similar implementation pattern, making it easy to understand and extend the system.

```mermaid
classDiagram
    class "AudioTool" {
        +__init__(device: str)
        +inference(input: str) -> str
    }
    
    class "T2A" {
        -sampler: DDIMSampler
        -vocoder: VocoderBigVGAN
        +__init__(device: str)
        +_initialize_model(config: str, ckpt: str, device: str) -> DDIMSampler
        +txt2audio(text: str, seed: int, scale: float, ddim_steps: int, n_samples: int, W: int, H: int) -> tuple
        +select_best_audio(prompt: str, wav_list: list) -> tuple
        +inference(text: str, seed: int, scale: float, ddim_steps: int, n_samples: int, W: int, H: int) -> str
    }
    
    class "ASR" {
        -model: WhisperModel
        +__init__(device: str)
        +inference(audio_path: str) -> str
        +translate_english(audio_path: str) -> str
    }
    
    class "SoundDetection" {
        -device: str
        -sample_rate: int
        -window_size: int
        -hop_size: int
        -model: PVT
        +__init__(device: str)
        +inference(audio_path: str) -> str
    }
    
    "AudioTool" <|-- "T2A"
    "AudioTool" <|-- "ASR"
    "AudioTool" <|-- "SoundDetection"
```

The typical implementation includes:
1. An `__init__` method that initializes the necessary models and device settings
2. An `inference` method that processes inputs and returns outputs (typically file paths)
3. Helper methods for preprocessing inputs and postprocessing outputs
4. Model loading and configuration code

Sources: [audio-chatgpt.py:140-805]()

## Data Flow in Audio Processing

The typical data flow when using audio processing tools is shown in the diagram below. It illustrates how user inputs are processed through the system and how outputs are generated.

```mermaid
flowchart TD
    User["User"] --> |"Request (text/audio/image)"| LangchainAgent["Langchain Agent"]
    LangchainAgent --> |"Selects appropriate tool"| AudioTool["Audio Processing Tool"]
    
    subgraph "Tool Execution Flow"
        AudioTool --> |"Loads input"| Preprocessing["Input Preprocessing"]
        Preprocessing --> |"Prepared input"| FoundationModel["Foundation Model"]
        FoundationModel --> |"Raw output"| Postprocessing["Output Postprocessing"]
        Postprocessing --> |"Saves output"| OutputFile["Output File"]
    end
    
    OutputFile --> |"File path"| LangchainAgent
    LangchainAgent --> |"Response with file reference"| User
```

The flow typically involves:
1. User submits a request through the Gradio interface
2. The Langchain agent analyzes the request and selects the appropriate tool
3. The tool preprocesses the input (e.g., loading audio, text tokenization)
4. The foundation model generates the output (e.g., audio waveform, text)
5. The output is postprocessed and saved to a file
6. The file path is returned to the agent
7. The agent formulates a response to the user with a reference to the file

Sources: [audio-chatgpt.py:37-73]()

## Tool Class Structure and Relationships

The following diagram shows the relationship between the different tool classes in the codebase and their foundation models.

```mermaid
graph TD
    subgraph "Speech Processing"
        TTS["TTS Class\n[audio-chatgpt.py:275-296]"] --> PortaSpeech["PortaSpeech Model"]
        TTS_OOD["TTS_OOD Class\n[audio-chatgpt.py:383-416]"] --> GenerSpeech["GenerSpeech Model"]
        ASR["ASR Class\n[audio-chatgpt.py:560-576]"] --> Whisper["Whisper Model"]
        Binaural["Binaural Class\n[audio-chatgpt.py:713-773]"] --> NeuralWarp["NeuralWarp Model"]
    end
    
    subgraph "Audio Generation"
        T2A["T2A Class\n[audio-chatgpt.py:140-212]"] --> MakeAnAudio["Make-An-Audio Model"]
        Inpaint["Inpaint Class\n[audio-chatgpt.py:418-558]"] --> MakeAnAudioInpaint["Make-An-Audio Inpaint Model"]
        
        T2A --> VocoderBigVGAN["BigVGAN Vocoder"]
        Inpaint --> VocoderBigVGAN
    end
    
    subgraph "Audio Analysis"
        A2T["A2T Class\n[audio-chatgpt.py:578-587]"] --> AudioCap["AudioCap Model"]
        SoundDetection["SoundDetection Class\n[audio-chatgpt.py:612-673]"] --> PVT["PVT Model"]
        TargetSoundDetection["TargetSoundDetection Class\n[audio-chatgpt.py:775-805]"] --> CLIP["CLIP Model"]
        TargetSoundDetection --> TSDNet["TSDNet Model"]
        SoundExtraction["SoundExtraction Class\n[audio-chatgpt.py:675-711]"] --> LASSNet["LASSNet Model"]
    end
    
    subgraph "Singing Voice Synthesis"
        T2S["T2S Class\n[audio-chatgpt.py:298-339]"] --> DiffSinger["DiffSinger Model"]
        t2s_VISinger["t2s_VISinger Class\n[audio-chatgpt.py:341-381]"] --> VISinger["VISinger Model"]
    end
    
    subgraph "Visual-Audio Conversion"
        I2A["I2A Class\n[audio-chatgpt.py:214-273]"] --> MakeAnAudio
        GeneFace["GeneFace Class\n[audio-chatgpt.py:589-611]"] --> GeneFaceModel["GeneFace Model"]
    end
```

This diagram shows how each tool class is connected to its underlying foundation models. Note that some tools share the same foundation models, such as T2A and I2A both using Make-An-Audio.

Sources: [audio-chatgpt.py:140-805](), [README.md:19-55](), [download.sh:1-43]()

## Vocoder Architecture

Many of the audio generation tools rely on the BigVGAN vocoder to convert spectrograms into waveforms. The vocoder is a critical component for high-quality audio synthesis.

```mermaid
graph LR
    ToolOutput["Tool Output\n(Mel Spectrogram)"] --> Vocoder["VocoderBigVGAN\n[audio-chatgpt.py:26]"]
    Vocoder --> WaveformOutput["Audio Waveform\n(.wav file)"]
    
    subgraph "BigVGAN Components"
        UpsampleLayers["Upsample Layers"]
        AMPBlocks["Anti-aliased Multi-Period Blocks"]
        SnakeActivation["Snake Activation Functions"]
        MPD["Multi-Period Discriminator"]
    end
    
    Vocoder --> UpsampleLayers
    UpsampleLayers --> AMPBlocks
    AMPBlocks --> SnakeActivation
    SnakeActivation --> MPD
```

The vocoder transforms mel-spectrograms (frequency-time representations) into audio waveforms. It's used by multiple tools including:
- Text-to-Audio (T2A)
- Image-to-Audio (I2A)
- Audio Inpainting (Inpaint)

Sources: [audio-chatgpt.py:26, 145, 146, 423, 424]()

## Supported Formats and Capabilities

The following table summarizes the input and output formats for each audio processing tool:

| Tool | Input Format | Output Format | Key Capability |
|------|-------------|--------------|----------------|
| TTS | Text string | .wav audio file | Convert text to natural speech |
| TTS_OOD | Reference audio + text | .wav audio file | Style-controlled speech synthesis |
| ASR | .wav audio file | Text string | Transcribe speech to text |
| Binaural | Mono .wav audio | Binaural .wav audio | Create 3D audio effect |
| T2A | Text description | .wav audio file | Generate sounds from text descriptions |
| Inpaint | Audio + mask | .wav audio + .png visualization | Fill missing or unwanted audio sections |
| A2T | .wav audio file | Text description | Describe audio content |
| SoundDetection | .wav audio file | .png visualization | Detect multiple sound events |
| TargetSoundDetection | .wav audio + text | .png visualization | Detect specific sounds |
| SoundExtraction | .wav audio + text | .wav audio file | Extract specific sounds |
| T2S | Text + notes + durations | .wav audio file | Generate singing voice |
| t2s_VISinger | Text + notes + durations | .wav audio file | Alternative singing voice synthesis |
| I2A | .png/.jpg image | .wav audio file | Generate audio from images |
| GeneFace | .wav audio file | .mp4 video file | Create talking head animation |

Sources: [audio-chatgpt.py:140-805](), [README.md:19-55](), [assets/README.md:1-97]()

## Conclusion

The audio processing tools in AudioGPT provide a comprehensive suite of capabilities for working with audio data. Whether you need to generate speech, create realistic sounds, analyze audio content, synthesize singing voices, or convert between visual and audio modalities, these tools offer powerful solutions built on state-of-the-art foundation models. The consistent implementation pattern across tools makes the system easy to understand and extend with new capabilities.

Sources: [audio-chatgpt.py:1-805](), [README.md:1-67]()

---

