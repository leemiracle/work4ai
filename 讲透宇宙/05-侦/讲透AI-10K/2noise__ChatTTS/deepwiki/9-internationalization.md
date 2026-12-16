<!-- source: DeepWiki mcp.deepwiki.com · repo 2noise/ChatTTS · page 9 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/jp/README.md](docs/jp/README.md)
- [docs/kr/README.md](docs/kr/README.md)
- [docs/ru/README.md](docs/ru/README.md)

</details>



## Purpose and Scope

This document outlines the internationalization (i18n) features of ChatTTS, covering language support for text-to-speech synthesis and documentation availability. It explains how to use ChatTTS with different languages and provides information about current language capabilities and limitations.

## Documentation Internationalization

ChatTTS provides documentation in multiple languages to make the system accessible to a wider audience.

### Available Languages

The project documentation is available in seven languages:

```mermaid
graph LR
    EN["English (Primary)"] --- CN["Chinese (简体中文)"]
    EN --- JP["Japanese (日本語)"]
    EN --- RU["Russian (Русский)"]
    EN --- ES["Spanish (Español)"]
    EN --- FR["French (Français)"]
    EN --- KR["Korean (한국어)"]
```

Sources: [docs/jp/README.md:7](], [docs/ru/README.md:7](], [docs/es/README.md:13-14](], [docs/fr/README.md:15](], [docs/kr/README.md:15]()

Each README file includes a navigation bar at the top that allows users to switch between all available language versions.

### Documentation Synchronization

The English documentation serves as the source of truth. Other language versions may not always be updated simultaneously, as noted in the Japanese documentation:

> 以下の内容は最新情報ではない可能性がありますのでご了承ください。全ての内容は英語版に基準することになります。

(Translation: "Please note that the following content may not be up-to-date. All content will be based on the English version.")

Similar notes appear in Russian, Spanish, Korean, and other non-English documentation.

Sources: [docs/jp/README.md:3](], [docs/ru/README.md:3](], [docs/es/README.md:17-18](], [docs/kr/README.md:20]()

## TTS Language Support

### Officially Supported Languages

ChatTTS currently officially supports text-to-speech generation for:

- English
- Chinese

This is explicitly stated in multiple language versions of the documentation.

Sources: [docs/jp/README.md:9](], [docs/ru/README.md:9](], [docs/es/README.md:26-28]()

### Language Processing Architecture

The following diagram illustrates how different languages are processed in the ChatTTS pipeline:

```mermaid
flowchart TD
    Input["Text Input (Any Language)"] --> Normalizer["Language-Specific Normalizer"]
    Normalizer --> GPT["GPT Model"]
    GPT --> DVAE["DVAE"]
    DVAE --> Vocos["Vocos"]
    Vocos --> Audio["Generated Speech"]
    
    subgraph "Language Processing"
        LangDetect["Language Detection"]
        TextNorm["Text Normalization"]
        ProsodyControl["Prosody Control Application"]
    end
    
    Normalizer --- LangDetect
    Normalizer --- TextNorm
    Normalizer --- ProsodyControl
```

Sources: Inferred from documentation examples and system architecture

### Experimental Language Support

While English and Chinese are the primary supported languages, the documentation contains examples showing that the model can process text in other languages with experimental support:

- Japanese
- Russian
- Spanish
- French
- Korean

Sources: [docs/jp/README.md:86-97](], [docs/ru/README.md:87-98](], [docs/es/README.md:177-191](], [docs/fr/README.md:210-224](], [docs/kr/README.md:244-258]()

### Mixed Language Support

The system supports mixed language input, allowing text in multiple languages within the same prompt:

```mermaid
sequenceDiagram
    participant User
    participant ChatTTS
    participant Normalizer
    participant GPT
    participant Audio
    
    User->>ChatTTS: "Hello 你好 こんにちは"
    ChatTTS->>Normalizer: Process mixed language input
    Normalizer->>GPT: Normalized mixed text
    GPT->>Audio: Generate coherent multilingual speech
    Audio->>User: Unified speech output
```

Sources: [docs/jp/README.md:88-91](], [docs/ru/README.md:89-92]()

## Using ChatTTS with Different Languages

### Basic Usage

The basic usage pattern remains the same regardless of input language:

```python
import ChatTTS
import torch
import torchaudio

chat = ChatTTS.Chat()
chat.load(compile=False)

# Input text in any supported language
texts = ["您好，这是中文示例。", "Hello, this is an English example."]

wavs = chat.infer(texts)

torchaudio.save("output1.wav", torch.from_numpy(wavs[0]), 24000)
```

Sources: [docs/jp/README.md:34-47](], [docs/ru/README.md:34-47](], [docs/es/README.md:120-133](], [docs/fr/README.md:153-165](], [docs/kr/README.md:174-192]()

### Language-Specific Examples

#### Japanese Example

```python
inputs_jp = """
ChatTTSは、対話アプリケーション用に設計されたテキストから音声へのモデルです。
[uv_break]混合言語入力をサポートし[uv_break]、韻律要素[laugh]の正確な制御を提供します
""".replace('\n', '')

params_refine_text = {
  'prompt': '[oral_2][laugh_0][break_4]'
} 
audio_array_jp = chat.infer(inputs_jp, params_refine_text=params_refine_text)
```

Source: [docs/jp/README.md:86-97]()

#### Russian Example

```python
inputs_ru = """
ChatTTS - это модель преобразования текста в речь, разработанная для диалоговых приложений. 
[uv_break]Она поддерживает смешанный языковой ввод [uv_break]и предлагает возможности множественных говорящих 
""".replace('\n', '')

params_refine_text = {
  'prompt': '[oral_2][laugh_0][break_4]'
} 
audio_array_ru = chat.infer(inputs_ru, params_refine_text=params_refine_text)
```

Source: [docs/ru/README.md:87-98]()

### Korean Example

The Korean documentation also includes examples showing how to use the system with English text (with a note that English is still experimental):

```python
inputs_en = """
chat T T S is a text to speech model designed for dialogue applications. 
[uv_break]it supports mixed language input [uv_break]and offers multi speaker 
capabilities with precise control over prosodic elements like 
[uv_break]laughter[uv_break][laugh], [uv_break]pauses, [uv_break]and intonation. 
""".replace('\n', '')
```

Source: [docs/kr/README.md:244-250]()

## Cross-Language Feature Support

### Prosodic Controls

The prosodic control tokens work consistently across different languages:

| Token | Description | Cross-Language Support |
|-------|-------------|------------------------|
| `[laugh]` | Adds laughter sound | Works in all languages |
| `[uv_break]` | Adds a brief pause | Works in all languages |
| `[lbreak]` | Adds a longer break | Works in all languages |
| `[oral_n]` | Controls oral quality (0-9) | Works in all languages |
| `[break_n]` | Controls pause length (0-7) | Works in all languages |

Sources: [docs/jp/README.md:68-71](], [docs/ru/README.md:68-72](], [docs/es/README.md:154-158](], [docs/fr/README.md:186-190](], [docs/kr/README.md:214-218]()

### Speaker Characteristics

Speaker embeddings work independently of language, allowing consistent voice characteristics across different languages:

```python
# Sample a speaker
rand_spk = chat.sample_random_speaker()

params_infer_code = {
  'spk_emb': rand_spk,
  'temperature': .3,
  'top_P': 0.7,
  'top_K': 20,
}

# Same speaker works for different languages
en_wav = chat.infer(["English text"], params_infer_code=params_infer_code)
zh_wav = chat.infer(["中文文本"], params_infer_code=params_infer_code)
```

Sources: [docs/jp/README.md:55-63](], [docs/ru/README.md:55-63](], [docs/es/README.md:140-149](], [docs/fr/README.md:173-182](], [docs/kr/README.md:202-209]()

## Limitations and Known Issues

The documentation mentions several limitations related to internationalization:

1. **Limited Full Support**: While the model can process text in many languages, optimal performance is currently only guaranteed for English and Chinese.

2. **Experimental Status**: Other languages are described as "experimental" in the documentation.

3. **Stability Issues**: The FAQ sections mention that model stability may not be ideal for all languages:
   > "The stability of the model doesn't seem good enough, with issues like multiple speakers or poor audio quality."

4. **Limited Control Tokens**: In the currently released model, the only token-level control units are `[laugh]`, `[uv_break]`, and `[lbreak]`.

Sources: [docs/jp/README.md:124-126](], [docs/ru/README.md:124-126](], [docs/es/README.md:233-235](], [docs/fr/README.md:265-266](], [docs/kr/README.md:300-301]()

## Future Plans for Language Support

According to the documentation, there are plans to expand language support in future updates:

1. Support for more languages beyond English and Chinese
2. Additional emotional control capabilities across languages
3. Enhanced stability for existing experimental language support

Sources: [docs/jp/README.md:105-110](], [docs/ru/README.md:107-112](], [docs/es/README.md:43-49](], [docs/fr/README.md:44-48](], [docs/kr/README.md:53-58]()

## Conclusion

ChatTTS provides basic internationalization through:

1. Documentation available in seven languages (English, Chinese, Japanese, Russian, Spanish, French, Korean)
2. Official support for English and Chinese TTS
3. Experimental support for other languages
4. Mixed language input capability
5. Language-agnostic prosodic controls and speaker embeddings

For users working with languages other than English and Chinese, it's important to consider the experimental nature of the support and potentially expect varying levels of quality in the generated speech.