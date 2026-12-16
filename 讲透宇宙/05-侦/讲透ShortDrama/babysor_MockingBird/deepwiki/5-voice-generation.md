<!-- source: DeepWiki mcp.deepwiki.com · repo babysor/MockingBird · page 5 Voice Generation · fetched 2026-11-12 -->

# Voice Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/cli/train_ppg2mel.py
- gen_voice.py
- models/vocoder/hifigan/models.py
- run.py
- train.py
- utils/util.py

</details>



This page documents the voice generation capabilities of the MockingBird system, explaining how it transforms inputs (text or source audio) into target voice outputs. The system supports two main voice generation approaches: Text-to-Speech (TTS) using a reference voice and Voice Conversion (VC) between different speakers. For information about training the underlying models, see [Model Training](#4).

## Voice Generation Overview

MockingBird's voice generation functionality leverages the three core components of the system - encoder, synthesizer, and vocoder - to produce speech in a target voice. The two primary voice generation capabilities are:

1. **Text-to-Speech (TTS)**: Converts text input to speech using a reference voice's characteristics
2. **Voice Conversion (VC)**: Transforms speech from one speaker to sound like another speaker

```mermaid
flowchart LR
    subgraph "Voice Generation Capabilities"
        subgraph "Text-to-Speech"
            txt["Text Input"] --> tts_process["TTS Process"]
            ref_audio1["Reference Audio"] --> tts_process
            tts_process --> tts_output["Generated Speech in Reference Voice"]
        end
        
        subgraph "Voice Conversion"
            src_audio["Source Speaker Audio"] --> vc_process["VC Process"]
            ref_audio2["Target Speaker Audio"] --> vc_process
            vc_process --> vc_output["Source Speech in Target Voice"]
        end
    end
```

Sources: [README.md:147-158](), [README-CN.md:149-163](), [README-CN.md:163-191]()

## Voice Generation Pipeline

The voice generation process follows different pipelines depending on whether you're performing Text-to-Speech or Voice Conversion.

### Text-to-Speech Pipeline

For Text-to-Speech, the system uses the following pipeline:

```mermaid
sequenceDiagram
    participant User
    participant GenVoice as "gen_voice.py"
    participant Encoder as "Encoder (speaker embedding)"
    participant Synthesizer as "Synthesizer (mel spectrogram)"
    participant Vocoder as "Vocoder (waveform)"
    
    User->>GenVoice: Input text and reference audio
    GenVoice->>Encoder: Load reference audio
    Encoder->>GenVoice: Extract speaker embedding
    GenVoice->>GenVoice: Preprocess/split text
    loop For each text segment
        GenVoice->>Synthesizer: Generate mel spectrogram from text + embedding
        Synthesizer->>GenVoice: Return mel spectrogram
        GenVoice->>Vocoder: Convert spectrogram to waveform
        Vocoder->>GenVoice: Return audio waveform
    end
    GenVoice->>User: Output generated audio file
```

The key files and components involved in this pipeline are:
- `gen_voice.py`: Main script that orchestrates the TTS process
- Encoder module: Extracts speaker embeddings from reference audio
- Synthesizer module: Generates mel spectrograms from text and speaker embeddings
- Vocoder module: Converts mel spectrograms to audio waveforms

Sources: [gen_voice.py:1-119]()

### Voice Conversion Pipeline

For Voice Conversion, the system uses a different pipeline based on Phonetic PosteriorGrams (PPG):

```mermaid
sequenceDiagram
    participant User
    participant Run as "run.py"
    participant PPGExtractor as "PPG Extractor"
    participant F0Converter as "F0 Converter"
    participant PPG2Mel as "PPG2Mel Model"
    participant Vocoder as "HiFi-GAN Vocoder"
    
    User->>Run: Input source and reference audio
    Run->>Run: Load pretrained models
    Run->>PPGExtractor: Extract phonetic features from source
    PPGExtractor->>Run: Return PPG features
    Run->>F0Converter: Convert F0 from source to target range
    F0Converter->>Run: Return converted F0 values
    Run->>Run: Get speaker embedding from reference
    Run->>PPG2Mel: Generate mel with PPG + F0 + speaker embedding
    PPG2Mel->>Run: Return target mel spectrogram
    Run->>Vocoder: Convert spectrogram to waveform
    Vocoder->>Run: Return converted audio
    Run->>User: Output voice-converted audio file
```

The Voice Conversion pipeline uses:
- PPG extractor: Extracts phonetic content from source speech
- Speaker encoder: Gets target speaker embedding from reference audio
- F0 conversion: Adjusts pitch characteristics from source to target
- PPG2Mel model: Generates target mel spectrogram
- Vocoder: Converts mel spectrograms to audio waveforms

Sources: [README-CN.md:163-171](), [run.py:1-142]()

## Text-to-Speech Implementation Details

The Text-to-Speech functionality is primarily implemented in `gen_voice.py`, which provides a command-line interface for generating speech from text files.

### TTS Data Flow

```mermaid
flowchart LR
    subgraph "TextToSpeech"
        direction LR
        TextInput["Text Input"] --> TextProcessing["Text Processing\n(Split into segments)"]
        ReferenceAudio["Reference Audio"] --> EncoderModule["Encoder Module\nembed_utterance()"]
        EncoderModule --> SpeakerEmbedding["Speaker Embedding"]
        TextProcessing --> TextSegments["Text Segments"]
        
        subgraph "For Each Segment"
            TextSegments --> SynthesizerModule["Synthesizer Module\nsynthesizer.synthesize_spectrograms()"]
            SpeakerEmbedding --> SynthesizerModule
            SynthesizerModule --> MelSpectrogram["Mel Spectrogram"]
            MelSpectrogram --> VocoderModule["Vocoder Module\nvocoder.infer_waveform()"]
            VocoderModule --> AudioWaveform["Audio Waveform"]
        end
        
        AudioWaveform --> PostProcessing["Post Processing\n(Trimming, Normalization)"]
        PostProcessing --> FinalAudio["Final Audio Output"]
    end
```

Sources: [gen_voice.py:15-49](), [gen_voice.py:52-97]()

### Key TTS Functions

The core of the TTS implementation lies in the `gen_voice.py` file, with two main functions:

1. `generate_wav()`: Orchestrates the overall TTS process
   - Loads the encoder, synthesizer, and vocoder models
   - Extracts speaker embedding from reference audio
   - Splits input text into manageable segments
   - Calls `gen_one_wav()` for each batch of text segments

2. `gen_one_wav()`: Processes a batch of text segments
   - Generates mel spectrograms using the synthesizer
   - Converts mel spectrograms to audio using the vocoder
   - Adds pauses between segments
   - Post-processes the audio (trimming silence, normalization)
   - Saves the output as a WAV file

Sources: [gen_voice.py:15-49](), [gen_voice.py:52-97]()

### TTS Configuration

The Text-to-Speech process can be customized through various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Encoder Model | Path to the encoder model | encoder/saved_models/pretrained.pt |
| Synthesizer Model | Path to the synthesizer model | synthesizer/saved_models/mandarin.pt |
| Vocoder Model | Path to the vocoder model | vocoder/saved_models/pretrained/g_hifigan.pt |
| Text Processing | Chinese number conversion using cn2an | Enabled |
| Text Segment Size | Maximum characters per segment | 1500 |
| Inter-segment Pause | Silence between segments | 0.15 seconds |

Sources: [gen_voice.py:98-118]()

## Voice Conversion Implementation

Voice Conversion uses a different approach based on Phonetic PosteriorGrams (PPG) to convert speech from one speaker to another while preserving the linguistic content.

### VC Data Flow

```mermaid
flowchart LR
    subgraph "VoiceConversion"
        direction LR
        SourceAudio["Source Audio"] --> PPGExtractor["PPG Extractor\nload_model()"]
        PPGExtractor --> PhoneticFeatures["Phonetic Features (PPG)"]
        
        SourceAudio --> F0Extraction["F0 Extraction\ncompute_f0()"]
        F0Extraction --> F0Values["F0 Values"]
        
        ReferenceAudio["Reference Audio"] --> F0Statistics["F0 Statistics\ncompute_mean_std()"]
        F0Statistics --> TargetF0Range["Target F0 Range"]
        
        F0Values --> F0Conversion["F0 Conversion\nget_converted_lf0uv()"]
        TargetF0Range --> F0Conversion
        F0Conversion --> ConvertedF0["Converted F0"]
        
        ReferenceAudio --> SpeakerEncoder["Speaker Encoder\nembed_utterance()"]
        SpeakerEncoder --> TargetEmbedding["Target Speaker Embedding"]
        
        PhoneticFeatures --> PPG2MelModel["PPG2Mel Model\ninference()"]
        ConvertedF0 --> PPG2MelModel
        TargetEmbedding --> PPG2MelModel
        PPG2MelModel --> TargetMelSpec["Target Mel Spectrogram"]
        
        TargetMelSpec --> Vocoder["HiFi-GAN Vocoder\ninfer_waveform()"]
        Vocoder --> ConvertedAudio["Converted Audio"]
    end
```

Sources: [run.py:30-95](), [README-CN.md:163-171]()

### VC Components

The Voice Conversion system consists of several specialized components:

1. **PPG Extractor**: Extracts phonetic content from source speech, independent of speaker characteristics
2. **F0 Conversion**: Transforms pitch information from source to target speaker range
3. **Speaker Encoder**: Produces embeddings that capture the target speaker's voice characteristics
4. **PPG2Mel Model**: Generates mel spectrograms using the phonetic content, converted F0, and target speaker embedding
5. **Vocoder**: Converts mel spectrograms to audio waveforms (same as in TTS)

The Voice Conversion process is implemented in the `run.py` file, which orchestrates these components to convert speech between speakers.

Sources: [run.py:20-27](), [run.py:30-95]()

### VC Configuration

Voice Conversion can be configured through various command-line arguments to `run.py`:

| Argument | Description | Required |
|----------|-------------|----------|
| --wav_dir | Directory containing source audio files | Yes |
| --ref_wav_path | Path to reference (target) speaker audio | Yes |
| --ppg2mel_model_train_config | PPG2Mel model configuration file | Yes |
| --ppg2mel_model_file | Path to PPG2Mel model checkpoint | Yes |
| --output_dir | Directory for saving converted audio | No |

Sources: [run.py:97-133]()

## User Interfaces for Voice Generation

MockingBird provides three different interfaces for voice generation:

```mermaid
flowchart TD
    subgraph "VoiceGeneration"
        User["User"] --> CommandLine["Command Line Interface\ngen_voice.py"]
        User --> WebInterface["Web Interface\nweb.py"]
        User --> Toolbox["Toolbox Interface\ndemo_toolbox.py"]
        
        CommandLine --> CoreComponents["Core Voice Generation Components"]
        WebInterface --> CoreComponents
        Toolbox --> CoreComponents
        
        CoreComponents --> Encoder["Encoder"]
        CoreComponents --> Synthesizer["Synthesizer"]
        CoreComponents --> Vocoder["Vocoder"]
        
        Encoder --> VoiceOutput["Generated Voice Output"]
        Synthesizer --> VoiceOutput
        Vocoder --> VoiceOutput
    end
```

Sources: [README.md:147-158](), [README-CN.md:149-163]()

### Command Line Interface

The simplest way to generate speech is through the command-line interface provided by `gen_voice.py`:

```
python gen_voice.py <text_file.txt> <reference_audio.wav>
```

This reads text from the specified file, uses the reference audio to capture the target voice characteristics, and generates speech output.

Sources: [README.md:156-158](), [gen_voice.py:98-118]()

### Web Interface

For a more user-friendly experience, MockingBird provides a web interface through `web.py`:

```
python web.py
```

This starts a web server (default at http://localhost:8080) where users can upload reference audio and input text to generate speech.

Sources: [README.md:149-150](), [README-CN.md:152-156]()

### Toolbox Interface

The most feature-rich interface is the Toolbox, accessed via `demo_toolbox.py`:

```
python demo_toolbox.py -d <datasets_root>
```

For Voice Conversion mode:

```
python demo_toolbox.py -vc -d <datasets_root>
```

The Toolbox provides a desktop GUI for interactive voice cloning and conversion, with various options for customizing the generation process.

Sources: [README.md:152-153](), [README-CN.md:157-159](), [README-CN.md:187-191]()

## Practical Considerations

### Performance Metrics

Voice generation in MockingBird is optimized for real-time or near-real-time performance:

1. **RTF (Real-Time Factor)**: The system measures RTF during voice conversion, with lower values indicating faster generation.
2. **Memory Usage**: Generation requires GPU memory proportional to the length of the input.
3. **Quality vs. Speed**: Different vocoder options (WaveRNN, HiFi-GAN, Fre-GAN) offer different trade-offs between quality and generation speed.

Sources: [run.py:85-94]()

### Best Practices

For optimal results with voice generation:

1. **Reference Audio Quality**: Use clear, high-quality audio samples (5-15 seconds) for reference voices.
2. **Text Preprocessing**: For Chinese text, the system automatically converts numbers to their spoken form using the cn2an library.
3. **Text Segmentation**: Long texts are automatically split into manageable segments with appropriate pauses.
4. **Model Selection**: Different pre-trained models may be better suited for different languages or accents.

Sources: [README-CN.md:155-156](), [gen_voice.py:78-92](), [gen_voice.py:108]()

---

