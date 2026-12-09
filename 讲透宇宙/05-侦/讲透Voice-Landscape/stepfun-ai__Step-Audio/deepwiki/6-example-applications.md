<!-- source: DeepWiki mcp.deepwiki.com · repo stepfun-ai/Step-Audio · page 6 Example Applications · fetched 2026-12-09 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/emotional_control1.wav](examples/emotional_control1.wav)
- [examples/emotional_control2.wav](examples/emotional_control2.wav)
- [examples/prompt_wav_yuqian.wav](examples/prompt_wav_yuqian.wav)
- [examples/prompt_wav_zhaobenshan.wav](examples/prompt_wav_zhaobenshan.wav)

</details>



This page showcases example applications and use cases for Step-Audio, demonstrating how to leverage its multilingual conversation capabilities, emotional tone control, voice cloning, and other speech generation features in practical scenarios. For detailed instructions on how to use these applications, see [Usage](#5).

## Voice Cloning Applications

Step-Audio can clone voices based on short audio samples, generating new speech that preserves the identity and characteristics of the original speaker.

### Voice Cloning Workflow

```mermaid
flowchart TD
    PromptWav["Prompt WAV File"] -->|"Input"| FeatureExtractor["Feature Extractor"]
    SpeakerInfo["Speaker Info Dictionary"] -->|"Provides metadata"| CloneProcess
    TargetText["Target Text Input"] -->|"Content to synthesize"| CloneProcess
    
    subgraph "Voice Cloning Process"
        FeatureExtractor -->|"Extract speaker embeddings"| CloneProcess["Voice Cloning Process"]
        CloneProcess -->|"Uses"| StepAudioTTS["Step-Audio-TTS-3B"]
    end
    
    StepAudioTTS -->|"Generates"| ClonedVoice["Cloned Voice Output (WAV)"]
```

Sources: README.md

### Voice Cloning Examples

Step-Audio includes several voice cloning examples:

| Speaker | Description | Prompt Audio | Cloned Audio |
|---------|-------------|-------------|--------------|
| 于谦 (Yu Qian) | Chinese comedian | [prompt_wav_yuqian.wav](examples/prompt_wav_yuqian.wav) | [clone_wav_yuqian.wav](examples/clone_wav_yuqian.wav) |
| 李雪琴 (Li Xueqin) | Chinese talk show host | [prompt_wav_lixueqin.wav](examples/prompt_wav_lixueqin.wav) | [clone_wav_lixueqin.wav](examples/clone_wav_lixueqin.wav) |

To run voice cloning examples or create your own:

```bash
python tts_inference.py --model-path where_you_download_dir --output-path where_you_save_audio_dir --synthesis-type clone
```

The command requires a speaker information dictionary:

```json
{
    "speaker": "speaker id",
    "prompt_text": "content of prompt wav",
    "wav_path": "prompt wav path"
}
```

Sources: README.md

## Speech Control Applications

Step-Audio provides extensive capabilities for customizing speech output, including controlling speech speed, emotional tone, and vocal style.

### Speech Customization Flow

```mermaid
flowchart TD
    Input["Text Input"] -->|"With control parameters"| TextFormat["Format Text with Modifiers"]
    TextFormat -->|"Formatted text"| TTSSystem["Step-Audio-TTS-3B"]
    
    subgraph "Speech Modifiers"
        SpeedControl["Speed Control\n(Fast/Slow)"] -->|"Applied to"| TextFormat
        EmotionControl["Emotion Control\n(Joy/Sadness/Anger)"] -->|"Applied to"| TextFormat
        ToneControl["Tone Control\n(Cute/Professional)"] -->|"Applied to"| TextFormat
    end
    
    TTSSystem -->|"Generates"| AudioOutput["Customized Audio Output"]
```

Sources: README.md

### Speed Control Examples

Step-Audio can dynamically adjust speech speed:

1. **Fast Speech**: Making a tongue twister faster
   - Prompt: "Human: 说一个绕口令 Assistant: 吃葡萄不吐葡萄皮，不吃葡萄倒吐葡萄皮 Human: 哎，你能把这个绕口令说的再快一点吗？"
   - Output: [speed_control1.wav](examples/speed_control1.wav)

2. **Slow Speech**: Making a tongue twister slower
   - Prompt: "Human: 说一个绕口令 Assistant: 吃葡萄不吐葡萄皮，不吃葡萄倒吐葡萄皮 Human: 哎，你能把这个绕口令说的再快一点吗？ Assistant: 吃葡萄不吐葡萄皮，不吃葡萄倒吐葡萄皮 Human: 呃，你再用非常非常慢的速度说一遍的。"
   - Output: [speed_control2.wav](examples/speed_control2.wav)

### Emotional Control Examples

Step-Audio can express different emotions in synthesized speech:

1. **Cute/Flirty Tone**: 
   - Prompt: "Human: 你这语气又不撒娇又不卖萌的，要不你撒个娇卖个萌吧。"
   - Output: [tone_control.wav](examples/tone_control.wav)

2. **Empathetic Tone**: 
   - Prompt: "Human: 怎么办？我感觉我的人生很失败。"
   - Output: [emotional_control1.wav](examples/emotional_control1.wav)

3. **Enthusiastic Tone**: 
   - Prompt: "Human: 小跃。你真的是。特别厉害。"
   - Output: [emotional_control2.wav](examples/emotional_control2.wav)

Sources: README.md

## Multilingual Applications

Step-Audio supports multiple languages, enabling cross-lingual conversation and translation scenarios.

### Multilingual Processing Flow

```mermaid
flowchart TD
    TextInput["Text Input\n(Multiple Languages)"] -->|"Input"| StepAudioChat["Step-Audio-Chat"]
    AudioInput["Audio Input\n(Multiple Languages)"] -->|"Input"| AudioTokenizer["Step-Audio-Tokenizer"]
    
    AudioTokenizer -->|"Tokenized audio"| StepAudioChat
    
    StepAudioChat -->|"Generates"| ResponseText["Generated Text Response"]
    ResponseText -->|"Input"| TTS["Step-Audio-TTS-3B"]
    TTS -->|"Generates"| AudioOutput["Multilingual Audio Output"]
```

Sources: README.md

### Multilingual Examples

1. **English Language Processing**:
   - Prompt: "Human: What did the speaker mean when they said, it's raining cats and dogs?"
   - Response: "Assistant: When they say 'It's raining cats and dogs,' it just means it's raining really hard. The speaker isn't literally saying cats and dogs are falling from the sky! It's just a fun way to describe heavy rain."
   - Output: [multilingual2.wav](examples/multilingual2.wav)

2. **Japanese Language Processing**:
   - Prompt: "Human: こんにちは。（你好）"
   - Response: "Assistant：こんにちは！何か手伝いましょうか？（您好！我可以帮你做点什么吗？）"
   - Output: [multilingual1.wav](examples/multilingual1.wav)

Sources: README.md

## Music and Singing Applications

Step-Audio can generate musical content, including rap and singing in multiple languages.

### Music Generation Flow

```mermaid
flowchart TD
    TextInput["Text Input\n(Singing/Rap Request)"] -->|"Request"| TextFormat["Format with Music Modifiers"]
    TextFormat -->|"Processed request"| ModeSelection["Mode Selection"]
    
    ModeSelection -->|"Is music/rap"| MusicModel["Music-specific CosyVoice Model"]
    ModeSelection -->|"Is regular speech"| RegularTTS["Regular TTS Processing"]
    
    MusicModel -->|"Generates"| MusicOutput["Musical Audio Output"]
    RegularTTS -->|"Generates"| SpeechOutput["Speech Audio Output"]
```

Sources: README.md

### Rap and Singing Examples

1. **Rap Generation**:
   - Prompt: "Human: 唱一段rap"
   - Output: [rap.wav](examples/rap.wav)

2. **Chinese Song**:
   - Prompt: "Human: 唱一段中文的歌曲（Sing Chinese Song）"
   - Output: [singing.wav](examples/singing.wav)

3. **Japanese Song**:
   - Prompt: "Human: 唱一段日语的歌曲（Sing Japanese Song）"
   - Output: [multilingual_singing.wav](examples/multilingual_singing.wav)

Sources: README.md

## Deployment Options for Examples

Step-Audio provides multiple deployment approaches for its example applications, allowing flexibility based on use case and resource availability.

### Deployment Architecture

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebUI["Web Interface"] 
        CLI["Command Line Interface"]
        MobileApp["YueWen Mobile App (跃问)"]
    end
    
    subgraph "Deployment Scripts"
        WebUI -->|"Uses"| AppPy["app.py\n(Chat Demo)"]
        WebUI -->|"Uses"| TTSAppPy["tts_app.py\n(TTS Demo)"]
        CLI -->|"Uses"| OfflineInf["offline_inference.py\n(End-to-end Inference)"]
        CLI -->|"Uses"| TTSInf["tts_inference.py\n(TTS & Voice Cloning)"]
        CLI -->|"Uses"| VLLMServer["vLLM Server\n(Tensor Parallel Inference)"]
        MobileApp -->|"Connects to"| CloudAPI["Cloud API"]
    end
    
    subgraph "Core Components"
        AppPy -->|"Uses"| StepAudio["StepAudio Class"]
        TTSAppPy -->|"Uses"| StepAudioTTS["StepAudioTTS Class"]
        OfflineInf -->|"Uses"| StepAudio
        TTSInf -->|"Uses"| StepAudioTTS
        VLLMServer -->|"Serves"| StepAudioChat["Step-Audio-Chat LLM"]
        CloudAPI -->|"Uses"| AllModels["All Step-Audio Models"]
        
        StepAudio -->|"Uses"| AudioTokenizer["Step-Audio-Tokenizer"]
        StepAudio -->|"Uses"| StepAudioChat
        StepAudio -->|"Uses"| StepAudioTTS
    end
```

Sources: README.md

### Resource Requirements for Examples

Different example applications have different hardware requirements:

| Example Type | Primary Script | GPU Memory Required | Description |
|--------------|---------------|---------------------|-------------|
| Full End-to-End | offline_inference.py | 265GB | Complete Step-Audio system with 130B parameter LLM |
| TTS Only | tts_inference.py | 8GB | Only uses Step-Audio-TTS-3B model |
| Web Interface | app.py / tts_app.py | Variable | Depends on components enabled |
| vLLM Server | vLLM | Distributed | Supports multi-GPU inference via tensor parallelism |

Sources: README.md

### Running the Examples

#### Web Interface
To run the web-based demo interfaces:

```bash
# For the Step-Audio-Chat demo
python app.py --model-path where_you_download_dir

# For the Step-Audio-TTS-3B demo
python tts_app.py --model-path where_you_download_dir
```

#### Command Line Interface
To run the examples through command line:

```bash
# For end-to-end audio/text input and output
python offline_inference.py --model-path where_you_download_dir

# For text-to-speech with default or cloned voice
python tts_inference.py --model-path where_you_download_dir --output-path where_you_save_audio_dir --synthesis-type use_tts_or_clone
```

#### Using vLLM for Efficient Inference
For more efficient inference with tensor parallelism:

```bash
# Set the custom flash attention library
export OPTIMUS_LIB_PATH=where_you_download_dir/Step-Audio-Chat/lib

# Run vLLM server
vllm serve where_you_download_dir/Step-Audio-Chat --dtype auto -tp $tp --served-model-name step-audio-chat --trust-remote-code

# Call the vLLM server
python call_vllm_chat.py
```

Sources: README.md

## Real-world Applications

### YueWen Mobile App

The Step-Audio technology powers the YueWen (跃问) mobile app, which provides access to all the capabilities demonstrated in the examples above. This represents a production-ready application of the Step-Audio framework.

### Benchmark Applications

Step-Audio has been evaluated on various benchmark tasks showing its capabilities:

1. **ASR (Automatic Speech Recognition)**: Benchmark results on datasets like Aishell-1, Aishell-2, Librispeech, etc.

2. **TTS (Text-to-Speech)**: Evaluation on content consistency and acoustic quality metrics

3. **AQTA Chat**: Evaluation on StepEval-Audio-360, a multi-turn Chinese benchmark for assessing response quality

4. **Public Test Sets**: Evaluation on general knowledge and reasoning benchmarks

These benchmarks demonstrate Step-Audio's practical applications across various speech understanding and generation tasks.

Sources: README.md

## Conclusion

The example applications showcase Step-Audio's diverse capabilities in voice interaction, from voice cloning and speech customization to multilingual support and music generation. These examples can be deployed through web interfaces, command line tools, or integrated into mobile applications, depending on specific use cases and available resources.

For more information on setting up and using Step-Audio, see [Usage](#5).

Sources: README.md

---

