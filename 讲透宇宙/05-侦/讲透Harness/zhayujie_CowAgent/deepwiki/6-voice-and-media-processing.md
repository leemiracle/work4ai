<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 6 Voice and Media Processing · fetched 2026-11-13 -->

# Voice and Media Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [channel/wechatcom/README.md](channel/wechatcom/README.md)
- [channel/wechatcom/wechatcomapp_channel.py](channel/wechatcom/wechatcomapp_channel.py)
- [channel/wechatcom/wechatcomapp_client.py](channel/wechatcom/wechatcomapp_client.py)
- [channel/wechatcom/wechatcomapp_message.py](channel/wechatcom/wechatcomapp_message.py)
- [common/utils.py](common/utils.py)
- [plugins/tool/README.md](plugins/tool/README.md)
- [plugins/tool/config.json.template](plugins/tool/config.json.template)
- [plugins/tool/tool.py](plugins/tool/tool.py)
- [requirements-optional.txt](requirements-optional.txt)
- [requirements.txt](requirements.txt)
- [tests/test_robustness_fixes.py](tests/test_robustness_fixes.py)
- [tests/test_youdao_translator.py](tests/test_youdao_translator.py)
- [translate/baidu/baidu_translate.py](translate/baidu/baidu_translate.py)
- [translate/factory.py](translate/factory.py)
- [translate/translator.py](translate/translator.py)
- [translate/youdao/youdao_translate.py](translate/youdao/youdao_translate.py)
- [voice/audio_convert.py](voice/audio_convert.py)
- [voice/azure/config.json.template](voice/azure/config.json.template)
- [voice/edge/edge_voice.py](voice/edge/edge_voice.py)
- [voice/elevent/elevent_voice.py](voice/elevent/elevent_voice.py)
- [voice/factory.py](voice/factory.py)

</details>



The Voice subsystem in CowAgent provides a unified interface for Speech-to-Text (STT) and Text-to-Speech (TTS) capabilities across multiple cloud and offline providers. It handles the complexities of audio format conversion, sampling rate matching, and provider-specific API protocols, allowing the bot to interact using voice messages across various communication channels.

## Core Architecture

The voice system is built around a factory pattern that abstracts the underlying provider. The `Bridge` interacts with these providers through the `Voice` abstract base class, ensuring that adding a new voice service does not require changes to the core message pipeline.

### Voice Factory and Abstract Class
The `VoiceFactory` is the entry point for creating voice instances based on the `voice_type` defined in the system configuration [voice/factory.py:6-73](). Every provider implementation inherits from the `Voice` class [voice/voice.py:6-7]() and must implement two primary methods:
*   `voiceToText(voice_file)`: Converts an audio file into a `Reply` object of type `TEXT` [voice/elevent/elevent_voice.py:21-22]().
*   `textToVoice(text)`: Converts a string into an audio file, returning a `Reply` object of type `VOICE` [voice/elevent/elevent_voice.py:24-33]().

### Audio Conversion Utilities
Since different channels (e.g., WeChat, Feishu) and different providers (e.g., Baidu, OpenAI) use varying audio formats (SILK, WAV, MP3, AMR), the `audio_convert` utility provides essential transformation functions.

| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `any_to_wav` | Converts any format to WAV | Sets 16000Hz sample rate and mono channel for provider compatibility [voice/audio_convert.py:65-85](). |
| `any_to_mp3` | Converts any format to MP3 | Uses `pydub` for export [voice/audio_convert.py:49-63](). |
| `any_to_sil` | Converts any format to SILK | Uses `pysilk` to encode for WeChat compatibility [voice/audio_convert.py:87-106](). |
| `any_to_amr` | Converts any format to AMR | Sets 8000Hz sample rate for WeCom app channel support [voice/audio_convert.py:108-123](). |
| `split_audio` | Segments long audio files | Splits files into chunks (default 60s) for API limit compliance [voice/audio_convert.py:134-156](). |

**Sources:** [voice/factory.py:1-74](), [voice/audio_convert.py:1-157](), [channel/wechatcom/wechatcomapp_channel.py:23-23]().

## Voice Processing Workflow

The following diagram illustrates how a voice message is processed from a channel through the voice subsystem and back.

### Voice Message Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Audio/Text)"
        A["User Voice (.silk/.amr)"]
        H["Bot Voice (.mp3/.wav/.amr)"]
    end

    subgraph "Code Entity Space (voice/)"
        B["ChatChannel.handle_voice()"]
        C["Bridge.fetch_voice_to_text()"]
        D["VoiceFactory.create_voice()"]
        E["Voice.voiceToText()"]
        F["audio_convert.any_to_wav()"]
        G["Voice.textToVoice()"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> E
    E -- "Returns Reply(TEXT)" --> C
    
    C -- "LLM Logic" --> G
    G -- "Returns Reply(VOICE)" --> H
```
**Sources:** [voice/factory.py:6-73](), [voice/audio_convert.py:65-85](), [voice/elevent/elevent_voice.py:21-33](), [channel/wechatcom/wechatcomapp_channel.py:86-115]().

## Multi-Provider Architecture

CowAgent supports a wide array of providers, ranging from global cloud services to local offline engines. Each provider is encapsulated in its own directory within `voice/`.

### System Component Mapping
The diagram below maps system requirements to specific code entities within the voice subsystem.

```mermaid
graph LR
    subgraph "Provider Logic"
        direction TB
        OpenAI["OpenaiVoice (voice/openai/)"]
        Baidu["BaiduVoice (voice/baidu/)"]
        Ali["AliVoice (voice/ali/)"]
        Eleven["ElevenLabsVoice (voice/elevent/)"]
        Offline["PyttsVoice (voice/pytts/)"]
        Edge["EdgeVoice (voice/edge/)"]
    end

    subgraph "Infrastructure"
        VF["create_voice (voice/factory.py)"]
        AC["audio_convert.py"]
        TD["TmpDir (common/tmp_dir.py)"]
    end

    VF --> OpenAI
    VF --> Baidu
    VF --> Ali
    VF --> Eleven
    VF --> Offline
    VF --> Edge

    Ali -.-> AC
    Eleven -.-> TD
    Offline -.-> TD
```

### Provider Comparison Overview

| Provider | Key Implementation | STT Support | TTS Support | Notable Features |
| :--- | :--- | :---: | :---: | :--- |
| **OpenAI** | `OpenaiVoice` | Yes | Yes | Uses `whisper-1` and `tts-1` models [voice/factory.py:20-23](). |
| **ElevenLabs** | `ElevenLabsVoice` | No | Yes | High-quality multilingual TTS via `eleven_multilingual_v2` [voice/elevent/elevent_voice.py:25-33](). |
| **Azure** | `AzureVoice` | Yes | Yes | Configurable neural voices via `azure_voice.py` [voice/factory.py:28-31](). |
| **Edge** | `EdgeVoice` | No | Yes | Free online TTS using Microsoft Edge's service [voice/factory.py:45-48](). |
| **Offline** | `PyttsVoice` | No | Yes | Cross-platform offline TTS via `pyttsx3` [voice/factory.py:24-27](). |
| **Baidu** | `BaiduVoice` | Yes | Yes | Standard Baidu ASR/TTS support [voice/factory.py:12-15](). |

### Media Handling in Channels
Channels like `WechatComAppChannel` utilize these utilities to manage media uploads. For example, voice replies are converted to `.amr` using `any_to_amr` and split into 60-second segments via `split_audio` before being uploaded to WeChat's media servers [channel/wechatcom/wechatcomapp_channel.py:86-115](). Similarly, images are automatically compressed via `compress_imgfile` if they exceed the 10MB limit [channel/wechatcom/wechatcomapp_channel.py:116-127](), and WEBP images are converted to PNG [channel/wechatcom/wechatcomapp_channel.py:128-133]().

## Translation Subsystem
The codebase also includes a translation layer, often used in conjunction with voice processing for multilingual support. The `Translator` factory creates instances for providers like Baidu and Youdao [translate/factory.py:1-20]().
*   **Baidu Translator**: Implements `translate` using MD5 signing and standard API endpoints [translate/baidu/baidu_translate.py:12-46]().

For details on specific provider configurations and authentication, see [Voice Provider Implementations](#6.1).

**Sources:** [voice/factory.py:12-73](), [voice/elevent/elevent_voice.py:1-33](), [channel/wechatcom/wechatcomapp_channel.py:86-150](), [common/utils.py:22-38](), [translate/baidu/baidu_translate.py:12-50]().

---

