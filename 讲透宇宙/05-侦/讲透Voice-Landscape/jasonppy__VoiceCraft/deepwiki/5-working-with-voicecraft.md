<!-- source: DeepWiki mcp.deepwiki.com · repo jasonppy/VoiceCraft · page 5 Working with VoiceCraft · fetched 2026-12-09 -->

# Working with VoiceCraft

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference_speech_editing.ipynb](inference_speech_editing.ipynb)
- [inference_tts.ipynb](inference_tts.ipynb)

</details>



This document provides a practical guide for using VoiceCraft for various speech synthesis tasks. It covers the common workflows, essential components, and best practices for working with the system. For specific task implementations, see the dedicated pages for [Zero-Shot Text-to-Speech](#5.1), [Speech Editing](#5.2), and [Long-Form Text-to-Speech](#5.3).

## General Workflow Overview

Working with VoiceCraft follows a general pattern regardless of the specific task you're performing. Understanding this workflow will help you successfully implement any voice synthesis scenario.

### Basic Workflow Diagram

```mermaid
flowchart TD
    subgraph "Input Phase"
        refAudio["Reference Audio"]
        transcript["Transcript"]
        targetText["Target Text"]
    end

    subgraph "Processing Phase"
        alignment["Text-Audio Alignment"]
        promptExtraction["Voice Prompt Extraction"]
        tokenization["Text Tokenization"]
    end

    subgraph "Generation Phase"
        inference["VoiceCraft Inference"]
        audioDecoding["Audio Decoding"]
        outputAudio["Output Audio"]
    end

    refAudio --> alignment
    transcript --> alignment
    alignment --> promptExtraction
    promptExtraction --> inference
    targetText --> tokenization
    tokenization --> inference
    inference --> audioDecoding
    audioDecoding --> outputAudio
```

Sources: [README.md:5-9](), [inference_tts.ipynb:111-209]()

## Setting Up the Environment

Before working with VoiceCraft, you need to set up the necessary environment and components. This includes loading the model, tokenizers, and ensuring the Montreal Forced Aligner (MFA) is available.

### Code Components and Data Flow

```mermaid
flowchart LR
    subgraph "Model Loading"
        model["VoiceCraft Model"]
        huggingface["HuggingFace Hub"]
        config["Model Config"]
        phn2num["Phoneme-to-Number Mapping"]
    end

    subgraph "Tokenizers"
        audioTokenizer["AudioTokenizer"]
        textTokenizer["TextTokenizer"]
        encodec["Encodec Model"]
        espeak["eSpeak Backend"]
    end

    subgraph "Alignment Tools"
        mfa["Montreal Forced Aligner"]
        mfaDict["MFA English Dictionary"]
        mfaAcoustic["MFA Acoustic Model"]
    end

    huggingface --> model
    model --> config
    model --> phn2num
    encodec --> audioTokenizer
    espeak --> textTokenizer
    mfaDict --> mfa
    mfaAcoustic --> mfa
```

Sources: [inference_tts.ipynb:71-102](), [README.md:100-125]()

## Common Workflow Steps

Regardless of whether you're performing text-to-speech synthesis or speech editing, the following steps are common to all VoiceCraft workflows:

1. **Model and Tokenizer Setup**
2. **Reference Audio Processing**
3. **Text Alignment**
4. **Voice Prompt Extraction**
5. **Target Text Processing**
6. **Inference and Generation**

Let's explore each of these steps in detail.

### 1. Model and Tokenizer Setup

The first step is to load the VoiceCraft model and set up the necessary tokenizers:

```mermaid
flowchart TD
    subgraph "Model Loading Process"
        chooseModel["Choose Model Variant"]
        loadModel["Load VoiceCraft Model"]
        setupAudioTokenizer["Setup Audio Tokenizer"]
        setupTextTokenizer["Setup Text Tokenizer"]
    end

    chooseModel -- "giga330M, giga830M, 330M_TTSEnhanced, or 830M_TTSEnhanced" --> loadModel
    loadModel --> setupAudioTokenizer
    loadModel --> setupTextTokenizer
```

The VoiceCraft model is loaded from HuggingFace, along with the audio and text tokenizers:

```
# Load VoiceCraft model
model = voicecraft.VoiceCraft.from_pretrained("pyp1/VoiceCraft_[model_name]")

# Setup tokenizers
audio_tokenizer = AudioTokenizer(signature="[encodec_model_path]", device=device)
text_tokenizer = TextTokenizer(backend="espeak")
```

Sources: [inference_tts.ipynb:71-102]()

#### Available Model Variants

| Model Name | Size | Optimized For | Characteristics |
|------------|------|---------------|-----------------|
| giga330M | 330M parameters | General purpose | Base model trained on GigaSpeech |
| giga830M | 830M parameters | General purpose | Larger capacity base model |
| 330M_TTSEnhanced | 330M parameters | TTS | Fine-tuned for text-to-speech quality |
| 830M_TTSEnhanced | 830M parameters | TTS | Larger model with TTS enhancements |

Sources: [README.md:26-30](), [inference_tts.ipynb:74]()

### 2. Reference Audio Processing and 3. Text Alignment

To clone a voice, VoiceCraft needs a reference audio sample and its transcript. The Montreal Forced Aligner (MFA) is used to create a precise alignment between the text and audio:

```mermaid
flowchart TD
    subgraph "Alignment Process"
        prepAudio["Prepare Reference Audio"]
        prepTranscript["Prepare Transcript"]
        runMFA["Run Montreal Forced Aligner"]
        alignmentOutput["Alignment CSV Output"]
        determinePrompt["Determine Prompt Segment"]
    end

    prepAudio --> runMFA
    prepTranscript --> runMFA
    runMFA --> alignmentOutput
    alignmentOutput --> determinePrompt
```

Sources: [inference_tts.ipynb:111-136]()

### 4. Voice Prompt Extraction

Once alignment is completed, a segment of the reference audio is selected as the voice prompt:

```
cut_off_sec = 3.6  # Example cutoff time based on alignment
prompt_end_frame = int(cut_off_sec * sample_rate)
```

Sources: [inference_tts.ipynb:145-155]()

### 5. Target Text Processing and 6. Inference

The target text (what you want the cloned voice to say) is tokenized, and inference is performed using the VoiceCraft model:

```mermaid
flowchart TD
    subgraph "Inference Process"
        tokenizeText["Tokenize Target Text"]
        setupHyperparams["Setup Inference Hyperparameters"]
        runInference["Run Inference"]
        decodeAudio["Decode Audio Tokens"]
        finalOutput["Final Audio Output"]
    end

    tokenizeText --> runInference
    setupHyperparams --> runInference
    runInference --> decodeAudio
    decodeAudio --> finalOutput
```

Sources: [inference_tts.ipynb:156-208]()

## Key Inference Hyperparameters

The quality and characteristics of the generated speech can be controlled through various hyperparameters:

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| top_k | Number of tokens considered for sampling | 20-50 | Higher values increase diversity |
| top_p | Cumulative probability threshold | 0.8-1.0 | Lower values increase predictability |
| temperature | Randomness of sampling | 0.7-1.2 | Higher values increase randomness |
| stop_repetition | Stops generation after repeated tokens | 1-5 | Lower values reduce silence/stuttering |
| sample_batch_size | Number of parallel samples to generate | 1-5 | Higher values help find natural speech rate |
| seed | Random seed for reproducibility | Any integer | Same seed produces same output |

Sources: [inference_tts.ipynb:157-181]()

## Using VoiceCraft for Different Tasks

VoiceCraft can be used for various speech synthesis tasks. Here's how the workflow varies for each task:

```mermaid
flowchart TD
    subgraph "Common Setup"
        setup["Load Model & Tokenizers"]
    end
    
    subgraph "Task-Specific Workflows"
        ttsWorkflow["Zero-Shot TTS\n(inference_tts.ipynb)"]
        editingWorkflow["Speech Editing\n(inference_speech_editing.ipynb)"]
        longTTSWorkflow["Long-Form TTS\n(Break text into chunks)"]
    end
    
    subgraph "Interfaces"
        notebook["Jupyter Notebooks"]
        gradio["Gradio Web UI\n(gradio_app.py)"]
        cmdLine["Command Line\n(tts_demo.py, speech_editing_demo.py)"]
    end
    
    setup --> ttsWorkflow
    setup --> editingWorkflow
    setup --> longTTSWorkflow
    
    ttsWorkflow --> notebook
    ttsWorkflow --> gradio
    ttsWorkflow --> cmdLine
    
    editingWorkflow --> notebook
    editingWorkflow --> gradio
    editingWorkflow --> cmdLine
    
    longTTSWorkflow --> gradio
```

Sources: [README.md:10-63](), [inference_tts.ipynb:1-10]()

### Zero-Shot Text-to-Speech

Zero-shot TTS involves generating speech in a new voice based on a short reference sample. The implementation is in [inference_tts.ipynb]() and [tts_demo.py]().

Key steps:
1. Process reference audio and transcript with MFA
2. Extract voice prompt (typically 3-6 seconds)
3. Tokenize target text
4. Run inference with appropriate hyperparameters

Sources: [inference_tts.ipynb:111-208](), [README.md:49-53]()

### Speech Editing

Speech editing involves modifying parts of existing speech while preserving the speaker's voice and other characteristics. The implementation is in [inference_speech_editing.ipynb]() and [speech_editing_demo.py]().

Key differences from TTS:
1. Both original audio and the desired modified transcript are inputs
2. The model preserves more characteristics of the original speech
3. Different hyperparameters may be needed for natural editing

Sources: [README.md:52-53]()

### Long-Form Text-to-Speech

For generating longer audio outputs, the text needs to be split into manageable chunks:

1. Split long text into sentences or paragraphs
2. Process each chunk separately
3. Concatenate the results

This is primarily implemented through the Gradio interface in [gradio_app.py]().

Sources: [README.md:152-160]()

## Integration Patterns

VoiceCraft can be integrated into various workflows and applications:

```mermaid
flowchart LR
    subgraph "Integration Options"
        notebook["Jupyter Notebooks"]
        pythonAPI["Python API"]
        cmdLineAPI["Command Line Tools"]
        gradioWeb["Gradio Web Interface"]
        huggingface["HuggingFace Spaces"]
    end
    
    subgraph "VoiceCraft Core"
        model["VoiceCraft Model"]
        inferenceFuncs["Inference Functions"]
    end
    
    notebook --> inferenceFuncs
    pythonAPI --> inferenceFuncs
    cmdLineAPI --> inferenceFuncs
    gradioWeb --> inferenceFuncs
    huggingface --> gradioWeb
    
    inferenceFuncs --> model
```

Sources: [README.md:10-17](), [README.md:134-161]()

### Command Line Usage

For straightforward integration or script-based workflows, VoiceCraft offers command-line tools:

```
python tts_demo.py --reference_audio path/to/audio.wav --target_text "Text to synthesize"
```

Sources: [README.md:55-62]()

### Programmatic Usage

For integration into larger Python applications, you can use the inference functions directly:

```python
# Import key components
from models import voicecraft
from data.tokenizer import AudioTokenizer, TextTokenizer
from inference_tts_scale import inference_one_sample

# Load model and tokenizers
model = voicecraft.VoiceCraft.from_pretrained("pyp1/VoiceCraft_[model_name]")
audio_tokenizer = AudioTokenizer(signature="[encodec_model_path]", device=device)
text_tokenizer = TextTokenizer(backend="espeak")

# Configure inference parameters
decode_config = {
    'top_k': 40, 
    'top_p': 1, 
    'temperature': 1,
    'stop_repetition': 3,
    'kvcache': 1,
    'codec_audio_sr': 16000,
    'codec_sr': 50,
    'silence_tokens': [1388, 1898, 131],
    'sample_batch_size': 3
}

# Run inference
concated_audio, gen_audio = inference_one_sample(
    model, config, phn2num, text_tokenizer, audio_tokenizer,
    audio_fn, target_transcript, device, decode_config, prompt_end_frame
)
```

Sources: [inference_tts.ipynb:157-184]()

### Web Interface

For user-friendly access, VoiceCraft provides a Gradio web interface:

```
python gradio_app.py
```

The interface provides options for:
- Model selection
- Task selection (TTS, Edit, Long TTS)
- Parameter adjustment
- Audio upload and playback

Sources: [README.md:134-161]()

## Tips for Optimal Results

For best results when working with VoiceCraft:

1. **Quality of reference audio**: Use clear, clean audio with minimal background noise
2. **Reference length**: 3-6 seconds of reference audio is typically sufficient
3. **Prompt selection**: Choose a prompt segment that captures the voice well
4. **Hyperparameter tuning**:
   - Increase `sample_batch_size` if speech rate seems unnatural
   - Reduce `stop_repetition` if there are long silences
   - Try different `seed` values for varied results
5. **Transcript alignment**: Ensure accurate transcription of reference audio

Sources: [inference_tts.ipynb:145-169]()

## Conclusion

This page has provided an overview of how to work with VoiceCraft for various speech synthesis tasks. For more detailed information about specific tasks, refer to:

- [Zero-Shot Text-to-Speech](#5.1) for voice cloning
- [Speech Editing](#5.2) for modifying existing speech
- [Long-Form Text-to-Speech](#5.3) for generating longer audio outputs

---

