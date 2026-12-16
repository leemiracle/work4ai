<!-- source: DeepWiki mcp.deepwiki.com · repo hexgrad/kokoro · page 2 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/export.py](examples/export.py)
- [examples/phoneme_example.py](examples/phoneme_example.py)
- [kokoro/__init__.py](kokoro/__init__.py)
- [kokoro/model.py](kokoro/model.py)
- [kokoro/pipeline.py](kokoro/pipeline.py)

</details>



This document describes the system architecture of Kokoro, a multilingual text-to-speech (TTS) system. It covers the key components, their relationships, and the overall system design. For specific usage instructions, see [Usage Guide](#3), and for language support details, see [Languages and Voices](#4).

## System Overview

Kokoro implements a dual-platform architecture with both Python and JavaScript implementations sharing core TTS functionality. The system is built around two primary Python components - `KModel` and `KPipeline` - that together form a modular, language-agnostic TTS system. The architecture separates text processing from audio synthesis, enabling efficient handling of multiple languages while maintaining high-quality output.

### Overall Repository Architecture

```mermaid
graph TB
    subgraph "Python Core TTS System"
        kokoro_init["kokoro/__init__.py<br/>Package Entry Point"]
        KPipeline["kokoro/pipeline.py<br/>KPipeline Class"]
        KModel["kokoro/model.py<br/>KModel Class"]
        istftnet["kokoro/istftnet.py<br/>Decoder Module"]
        modules["kokoro/modules.py<br/>Neural Components"]
    end
    
    subgraph "JavaScript/Browser System"
        kokorojs["kokoro.js/kokoro.js<br/>Browser TTS Implementation"]
        voicesjs["kokoro.js/voices.js<br/>Voice Data Management"]
        splitterjs["kokoro.js/splitter.js<br/>Text Segmentation"]
    end
    
    subgraph "Demo Applications"
        gradio_demo["demo/app.py<br/>Python/Gradio Demo"]
        react_demo["kokoro.js/demo<br/>React Demo App"]
    end
    
    subgraph "Build & Configuration"
        pyproject["pyproject.toml<br/>Python Build Config"]
        package_json["kokoro.js/package.json<br/>JS Build Config"]
    end
    
    kokoro_init --> KPipeline
    kokoro_init --> KModel
    KPipeline --> KModel
    KPipeline --> istftnet
    KModel --> istftnet
    KModel --> modules
    
    kokorojs --> voicesjs
    kokorojs --> splitterjs
    
    gradio_demo --> KPipeline
    gradio_demo --> KModel
    react_demo --> kokorojs
    
    pyproject --> kokoro_init
    package_json --> kokorojs
```

### Core Processing Flow

```mermaid
flowchart LR
    Text[/"Input Text"/] --> KPipeline["KPipeline.__call__()"]
    KPipeline --> g2p["self.g2p()"]
    g2p --> tokenize["en_tokenize()"]
    tokenize --> phonemes[/"Phoneme String"/]
    
    Voice[/"Voice Name"/] --> load_voice["load_voice()"]
    load_voice --> ref_vector[/"Reference Vector"/]
    
    phonemes --> KModel["KModel.forward()"]
    ref_vector --> KModel
    KModel --> audio[/"Audio Waveform"/]
```

Sources: [kokoro/__init__.py:22-23](), [kokoro/pipeline.py:42-63](), [kokoro/model.py:11-21](), [kokoro/pipeline.py:361-443](), [kokoro/model.py:121-137]()

## Core Components

### KModel Class

`KModel` is a `torch.nn.Module` that handles the neural processing for TTS synthesis. It's designed to be language-agnostic, operating on phoneme sequences rather than raw text.

| Property/Method | Purpose | Code Location |
|----------------|---------|---------------|
| `self.vocab` | Phoneme to token ID mapping | [kokoro/model.py:50]() |
| `self.bert` | CustomAlbert text encoder | [kokoro/model.py:51]() |
| `self.predictor` | ProsodyPredictor module | [kokoro/model.py:54-57]() |
| `self.text_encoder` | TextEncoder module | [kokoro/model.py:58-61]() |
| `self.decoder` | Decoder (iSTFT) module | [kokoro/model.py:62-65]() |
| `forward()` | Main inference method | [kokoro/model.py:121-137]() |
| `forward_with_tokens()` | Token-based inference | [kokoro/model.py:87-119]() |

### KModel Neural Architecture

```mermaid
graph TD
    phonemes[/"phonemes: str"/] --> vocab_lookup["self.vocab.get(p)"]
    vocab_lookup --> input_ids["input_ids: LongTensor"]
    ref_s[/"ref_s: FloatTensor"/] --> style_split["ref_s[:, 128:]"]
    
    subgraph "KModel.forward_with_tokens()"
        input_ids --> bert["self.bert()"]
        bert --> bert_encoder["self.bert_encoder()"]
        bert_encoder --> d_en["d_en: encoded text"]
        
        style_split --> s["s: style vector"]
        d_en --> predictor_text["self.predictor.text_encoder()"]
        s --> predictor_text
        predictor_text --> lstm["self.predictor.lstm()"]
        lstm --> duration_proj["self.predictor.duration_proj()"]
        duration_proj --> pred_dur["pred_dur: duration"]
        
        input_ids --> text_encoder["self.text_encoder()"]
        text_encoder --> asr["asr: aligned text"]
        
        lstm --> f0_pred["self.predictor.F0Ntrain()"]
        s --> f0_pred
        f0_pred --> f0_n["F0_pred, N_pred"]
        
        asr --> decoder["self.decoder()"]
        f0_n --> decoder
        ref_s --> decoder
        decoder --> audio["audio: FloatTensor"]
    end
```

Sources: [kokoro/model.py:11-138](), [kokoro/model.py:87-119](), [kokoro/model.py:121-137]()

### KPipeline Class

`KPipeline` handles language-specific text processing and voice management. It serves as the interface between raw text input and the `KModel`.

| Property/Method | Purpose | Code Location |
|----------------|---------|---------------|
| `self.lang_code` | Language identifier (a,b,e,f,h,i,p,j,z) | [kokoro/pipeline.py:87-90]() |
| `self.g2p` | Language-specific G2P processor | [kokoro/pipeline.py:116-144]() |
| `self.voices` | Voice cache dictionary | [kokoro/pipeline.py:115]() |
| `self.model` | KModel instance | [kokoro/pipeline.py:91-114]() |
| `__call__()` | Main processing method | [kokoro/pipeline.py:361-443]() |
| `generate_from_tokens()` | Process pre-tokenized input | [kokoro/pipeline.py:244-293]() |
| `load_voice()` | Voice loading and caching | [kokoro/pipeline.py:167-177]() |
| `en_tokenize()` | English text chunking | [kokoro/pipeline.py:205-232]() |

### KPipeline Processing Flow

```mermaid
flowchart TD
    text[/"text: str or List[str]"/] --> call_method["KPipeline.__call__()"]
    voice[/"voice: str"/] --> load_voice["self.load_voice()"]
    
    subgraph "Language-Specific Processing"
        call_method --> lang_check{"self.lang_code in 'ab'?"}
        lang_check -->|"English"| g2p_en["self.g2p(graphemes)"]
        lang_check -->|"Other"| g2p_other["self.g2p(chunk)"]
        
        g2p_en --> tokens["tokens: List[MToken]"]
        tokens --> en_tokenize["self.en_tokenize(tokens)"]
        en_tokenize --> phonemes_en["phonemes: str"]
        
        g2p_other --> phonemes_other["phonemes: str"]
    end
    
    load_voice --> pack["pack: FloatTensor"]
    
    subgraph "Audio Generation"
        phonemes_en --> infer["KPipeline.infer()"]
        phonemes_other --> infer
        pack --> infer
        infer --> kmodel_forward["model.forward()"]
        kmodel_forward --> output["KModel.Output"]
    end
    
    output --> result["KPipeline.Result"]
```

Sources: [kokoro/pipeline.py:42-443](), [kokoro/pipeline.py:205-232](), [kokoro/pipeline.py:234-242](), [kokoro/pipeline.py:361-443]()

## Architectural Design Patterns

Kokoro employs several key design patterns:

1. **Factory Pattern**: `KPipeline.__init__()` creates language-specific G2P processors based on `lang_code`
2. **Builder Pattern**: Text processing pipeline builds incrementally from text to phonemes to audio through method chaining
3. **Adapter Pattern**: Different G2P modules (`misaki.en`, `misaki.ja`, `misaki.zh`, `espeak`) adapt to common interface
4. **Lazy Loading**: Voices are loaded on-demand via `load_voice()` from local files or Hugging Face Hub via `hf_hub_download()`

### Component Relationships and Dependencies

```mermaid
classDiagram
    class KPipeline {
        +lang_code: str
        +model: KModel
        +g2p: Union[en.G2P, ja.JAG2P, zh.ZHG2P, espeak.EspeakG2P]
        +voices: Dict[str, torch.FloatTensor]
        +repo_id: str
        +__call__(text, voice, speed) Generator[Result]
        +generate_from_tokens(tokens, voice, speed) Generator[Result]
        +load_voice(voice) torch.FloatTensor
        +load_single_voice(voice) torch.FloatTensor
        +en_tokenize(tokens) Generator[Tuple]
        +infer(model, ps, pack, speed) KModel.Output
    }
    
    class KModel {
        +vocab: Dict[str, int]
        +bert: CustomAlbert
        +bert_encoder: torch.nn.Linear
        +predictor: ProsodyPredictor
        +text_encoder: TextEncoder
        +decoder: Decoder
        +repo_id: str
        +context_length: int
        +forward(phonemes, ref_s, speed) Union[Output, torch.FloatTensor]
        +forward_with_tokens(input_ids, ref_s, speed) Tuple[torch.FloatTensor, torch.LongTensor]
    }
    
    class Result {
        +graphemes: str
        +phonemes: str
        +tokens: Optional[List[MToken]]
        +output: Optional[KModel.Output]
        +text_index: Optional[int]
        +audio: Optional[torch.FloatTensor]
        +pred_dur: Optional[torch.LongTensor]
    }
    
    class KModelOutput {
        +audio: torch.FloatTensor
        +pred_dur: Optional[torch.LongTensor]
    }
    
    KPipeline --> KModel : "self.model"
    KPipeline --> Result : "yields via __call__()"
    KModel --> KModelOutput : "returns from forward()"
    Result --> KModelOutput : "self.output"
```

Sources: [kokoro/pipeline.py:42-143](), [kokoro/model.py:11-138](), [kokoro/pipeline.py:332-359](), [kokoro/model.py:81-84]()

## Data Flow

The full data flow through the Kokoro system illustrates how text is transformed into audio:

```mermaid
flowchart LR
    Text[/"Input Text"/] --> KPipeline
    
    subgraph "Text Processing (KPipeline)"
        G2P["G2P Conversion<br>pipeline.g2p()"] --> Tokenize["Tokenization"]
        Tokenize --> Chunking["en_tokenize()"]
    end
    
    subgraph "Voice Management"
        VoiceSelect["Voice Selection"] --> VoiceLoader["load_voice()"]
        VoiceLoader --> RefVector["Reference Style Vector"]
    end
    
    subgraph "Audio Generation (KModel)"
        Phonemes["Phoneme Sequence"] --> InputIDs["Phoneme to Token IDs"]
        InputIDs --> BertEncoder["bert_encoder"]
        BertEncoder --> ProsodyPred["predictor"]
        RefVector --> ProsodyPred
        ProsodyPred --> |"Duration<br>F0<br>Noise"| iSTFTDecoder["decoder (iSTFT)"]
        InputIDs --> TextEnc["text_encoder"]
        TextEnc --> iSTFTDecoder
        RefVector --> iSTFTDecoder
    end
    
    KPipeline --> G2P
    Chunking --> Phonemes
    iSTFTDecoder --> Audio[/"Audio Output"/]
```

Sources: [kokoro/pipeline.py:178-202](), [kokoro/pipeline.py:361-442](), [kokoro/model.py:86-138]()

## Language Support System

Kokoro's language support is implemented through the `LANG_CODES` and `ALIASES` dictionaries, with specialized G2P modules for different languages:

### Language Code Mapping

| Lang Code | Alias | Language | G2P Implementation | Requirements |
|-----------|-------|----------|-------------------|--------------|
| `a` | `en-us` | American English | `misaki.en.G2P(british=False)` | `pip install misaki[en]` |
| `b` | `en-gb` | British English | `misaki.en.G2P(british=True)` | `pip install misaki[en]` |
| `e` | `es` | Spanish | `espeak.EspeakG2P(language='es')` | `espeak-ng` |
| `f` | `fr-fr` | French | `espeak.EspeakG2P(language='fr-fr')` | `espeak-ng` |
| `h` | `hi` | Hindi | `espeak.EspeakG2P(language='hi')` | `espeak-ng` |
| `i` | `it` | Italian | `espeak.EspeakG2P(language='it')` | `espeak-ng` |
| `p` | `pt-br` | Portuguese (Brazil) | `espeak.EspeakG2P(language='pt-br')` | `espeak-ng` |
| `j` | `ja` | Japanese | `misaki.ja.JAG2P()` | `pip install misaki[ja]` |
| `z` | `zh` | Mandarin Chinese | `misaki.zh.ZHG2P()` | `pip install misaki[zh]` |

### G2P Module Initialization

```mermaid
graph TD
    lang_code[/"lang_code: str"/] --> aliases_lookup["ALIASES.get(lang_code, lang_code)"]
    aliases_lookup --> lang_check{"lang_code in LANG_CODES?"}
    
    lang_check -->|"a,b"| english_init["misaki.en.G2P(trf=trf, british=lang_code=='b')"]
    lang_check -->|"j"| japanese_init["misaki.ja.JAG2P()"]
    lang_check -->|"z"| chinese_init["misaki.zh.ZHG2P(version=...)"]
    lang_check -->|"e,f,h,i,p"| espeak_init["espeak.EspeakG2P(language=LANG_CODES[lang_code])"]
    
    english_init --> espeak_fallback["espeak.EspeakFallback(british=lang_code=='b')"]
    english_init --> g2p_instance["self.g2p"]
    japanese_init --> g2p_instance
    chinese_init --> g2p_instance
    espeak_init --> g2p_instance
```

Sources: [kokoro/pipeline.py:11-40](), [kokoro/pipeline.py:87-90](), [kokoro/pipeline.py:116-144]()

## Deployment and Integration

Kokoro implements a dual-platform architecture supporting both Python and JavaScript ecosystems:

### Multi-Platform Architecture

```mermaid
graph TD
    subgraph "Python Ecosystem"
        pypi_pkg["PyPI Package<br/>kokoro>=0.9.4"]
        python_core["Python Core<br/>KModel + KPipeline"]
        cli_interface["CLI Interface<br/>kokoro.__main__"]
        gradio_demo["Gradio Demo<br/>demo/app.py"]
    end
    
    subgraph "JavaScript Ecosystem"
        npm_pkg["NPM Package<br/>kokoro-js"]
        js_core["JavaScript Core<br/>kokoro.js/kokoro.js"]
        react_demo["React Demo<br/>kokoro.js/demo"]
        browser_env["Browser Environment"]
        node_env["Node.js Environment"]
    end
    
    subgraph "Shared Infrastructure"
        hf_hub["HuggingFace Hub<br/>hexgrad/Kokoro-82M"]
        voice_files["Voice Files<br/>voices/*.pt"]
        model_weights["Model Weights<br/>kokoro-v1_0.pth"]
    end
    
    subgraph "Export Targets"
        onnx_export["ONNX Export<br/>KModelForONNX"]
        production_deploy["Production Deployment"]
    end
    
    pypi_pkg --> python_core
    python_core --> cli_interface
    python_core --> gradio_demo
    python_core --> onnx_export
    
    npm_pkg --> js_core
    js_core --> react_demo
    js_core --> browser_env
    js_core --> node_env
    
    python_core --> hf_hub
    js_core --> hf_hub
    hf_hub --> voice_files
    hf_hub --> model_weights
    
    onnx_export --> production_deploy
```

### Package Structure and Entry Points

| Platform | Package | Entry Point | Main Classes |
|----------|---------|-------------|--------------|
| Python | `kokoro` | `from kokoro import KModel, KPipeline` | `KModel`, `KPipeline` |
| CLI | `kokoro` | `python -m kokoro` | `kokoro.__main__` |
| JavaScript | `kokoro-js` | `import { KokoroTTS } from 'kokoro-js'` | `KokoroTTS` |
| ONNX | N/A | `KModelForONNX(kmodel).export()` | `KModelForONNX` |

Sources: [kokoro/__init__.py:22-23](), [kokoro/__main__.py](), [examples/export.py:11-33](), [examples/export.py:139-148]()
</old_str>

<old_str>
## Implementation Details

### Voice Management System

Voice management in `KPipeline` implements caching and lazy loading through the `load_voice()` and `load_single_voice()` methods:

```mermaid
flowchart LR
    voice_input[/"voice: str"/] --> cache_check{"voice in self.voices?"}
    cache_check -->|"Hit"| return_cached["return self.voices[voice]"]
    cache_check -->|"Miss"| check_multiple{"',' in voice?"}
    
    check_multiple -->|"Single"| load_single["load_single_voice(voice)"]
    check_multiple -->|"Multiple"| split_voices["voice.split(',')"]
    split_voices --> load_each["[load_single_voice(v) for v in voices]"]
    load_each --> average_voices["torch.mean(torch.stack(packs), dim=0)"]
    
    load_single --> check_extension{"voice.endswith('.pt')?"}
    check_extension -->|"Yes"| load_file["torch.load(voice, weights_only=True)"]
    check_extension -->|"No"| download_hf["hf_hub_download(repo_id, f'voices/{voice}.pt')"]
    download_hf --> load_file
    
    load_file --> cache_voice["self.voices[voice] = pack"]
    average_voices --> cache_voice
    cache_voice --> return_cached
```

### Voice File Structure

| Voice Component | Tensor Shape | Purpose |
|----------------|--------------|---------|
| Style Vector | `[256]` | Voice characteristics embedding |
| Reference Data | `[len(phonemes)-1, 256]` | Context-dependent style modulation |

Sources: [kokoro/pipeline.py:146-177](), [kokoro/pipeline.py:167-177]()
</old_str>
<new_str>
### ONNX Export Implementation

The `KModelForONNX` wrapper enables deployment to ONNX runtime environments:

```mermaid
graph LR
    kmodel["KModel instance"] --> wrapper["KModelForONNX(kmodel)"]
    wrapper --> export["torch.onnx.export()"]
    
    subgraph "ONNX Export Configuration"
        inputs["input_ids: LongTensor<br/>style: FloatTensor<br/>speed: IntTensor"]
        outputs["waveform: FloatTensor<br/>duration: LongTensor"]
        dynamic["Dynamic Axes:<br/>input_ids_len<br/>num_samples"]
    end
    
    export --> onnx_file["kokoro.onnx"]
    onnx_file --> ort_session["ort.InferenceSession()"]
    ort_session --> inference["Production Inference"]
```

| Export Parameter | Value | Purpose |
|-----------------|-------|---------|
| `input_names` | `['input_ids', 'style', 'speed']` | ONNX input naming |
| `output_names` | `['waveform', 'duration']` | ONNX output naming |
| `opset_version` | `17` | ONNX operator set version |
| `dynamic_axes` | `{'input_ids': {1: 'input_ids_len'}, 'waveform': {0: 'num_samples'}}` | Variable length support |
| `do_constant_folding` | `True` | Optimization flag |

Sources: [examples/export.py:11-33](), [kokoro/model.py:139-151](), [examples/export.py:19-33]()

### ONNX Export

The system supports ONNX export for optimized deployment, handling:
- Dynamic input shapes for varying text lengths
- Conversion of PyTorch operations to ONNX format
- Preservation of model weights and architecture

| Component | Input | Output | Dynamic Axes |
|-----------|-------|--------|-------------|
| KModelForONNX | input_ids, style, speed | waveform, duration | input_ids_len, num_samples |

Sources: [examples/export.py:11-33](), [kokoro/model.py:139-151]()

### Text Chunking Implementation

Text chunking handles the 510-phoneme context length limitation through different strategies for English and non-English languages:

```mermaid
flowchart TD
    text_input[/"text: Union[str, List[str]]"/] --> split_check{"split_pattern?"}
    split_check -->|"Yes"| regex_split["re.split(split_pattern, text)"]
    split_check -->|"No"| single_text["[text]"]
    
    regex_split --> process_segments["for graphemes in text_segments"]
    single_text --> process_segments
    
    process_segments --> lang_check{"self.lang_code in 'ab'?"}
    
    subgraph "English Processing (a,b)"
        lang_check -->|"English"| g2p_en["_, tokens = self.g2p(graphemes)"]
        g2p_en --> en_tokenize_call["self.en_tokenize(tokens)"]
        en_tokenize_call --> waterfall["waterfall_last() chunking"]
        waterfall --> yield_en["yield Result()"]
    end
    
    subgraph "Non-English Processing"
        lang_check -->|"Other"| sentence_split["re.split(r'([.!?]+)', graphemes)"]
        sentence_split --> chunk_400["400-char chunks"]
        chunk_400 --> fallback_char["character-based fallback"]
        fallback_char --> g2p_other["ps, _ = self.g2p(chunk)"]
        g2p_other --> truncate_510{"len(ps) > 510?"}
        truncate_510 -->|"Yes"| truncate["ps = ps[:510]"]
        truncate_510 -->|"No"| yield_other["yield Result()"]
        truncate --> yield_other
    end
```

### English Tokenization (`en_tokenize`)

| Method | Limit | Strategy |
|--------|-------|----------|
| `waterfall_last()` | 510 phonemes | Split on punctuation: `!.?…`, `:;`, `,—` |
| `tokens_to_ps()` | Character counting | Concatenate phonemes with spaces |
| `tokens_to_text()` | Text reconstruction | Preserve original graphemes |

Sources: [kokoro/pipeline.py:179-239](), [kokoro/pipeline.py:361-443](), [kokoro/pipeline.py:184-199]()

### Text Chunking

Long texts are processed in chunks to handle context length limitations:

```mermaid
flowchart TD
    Text["Input Text"] --> Split{"Split Pattern?"}
    Split -->|"Yes"| Segments["Split into Segments"]
    Split -->|"No"| SingleSegment["Single Segment"]
    
    Segments --> ProcessEach["Process Each Segment"]
    SingleSegment --> ProcessEach
    
    ProcessEach --> LangCheck{"Language Code?"}
    LangCheck -->|"English (a/b)"| EnProcess["English Processing<br>with Tokenization"]
    LangCheck -->|"Other"| OtherProcess["Non-English Processing<br>with Sentence Chunking"]
    
    EnProcess --> G2P["G2P Conversion"]
    G2P --> Tokenize["Tokenization"]
    Tokenize --> EnChunk["en_tokenize() Chunking"]
    
    OtherProcess --> SentenceSplit["Split on Sentence Boundaries"]
    SentenceSplit --> FallbackChunk["Character-based Chunking<br>(if needed)"]
```

Sources: [kokoro/pipeline.py:179-239](), [kokoro/pipeline.py:361-442]()

## Model Processing

The KModel processes phoneme sequences through several stages:

1. **Token Encoding**: Convert phonemes to token IDs using vocab dictionary
2. **Text Encoding**: Process tokens through ALBERT and text encoder
3. **Prosody Prediction**: Generate duration, F0 (pitch), and noise values
4. **Audio Synthesis**: Generate audio using iSTFT network

| Processing Stage | Component | Input | Output |
|------------------|-----------|-------|--------|
| Token Encoding | vocab lookup | phonemes (string) | input_ids (tensor) |
| Text Encoding | bert + bert_encoder | input_ids | encoded representation |
| Prosody Prediction | predictor | encoded text + style | duration, F0, noise |
| Audio Synthesis | decoder | encoded text + prosody | audio waveform |

Sources: [kokoro/model.py:86-138]()

## Error Handling and Limitations

Kokoro includes several safeguards for robust operation:

- Input length validation (maximum 510 phoneme characters)
- Voice loading with fallback options
- Configurable device selection (CUDA, MPS, CPU)
- Explicit error messages for common failure cases

```mermaid
flowchart TD
    Input["Input Text"] --> Check1{"Too Long?"}
    Check1 -->|"Yes"| Truncate["Truncate to 510 chars"]
    Check1 -->|"No"| Process["Process Text"]
    
    Voice["Voice Selection"] --> CheckVoice{"Voice File?"}
    CheckVoice -->|"Local File"| LoadLocal["Load Local File"]
    CheckVoice -->|"Name Only"| DownloadHF["Download from HF Hub"]
    CheckVoice -->|"Multiple"| LoadMultiple["Load & Average Voices"]
    
    Device["Device Selection"] --> CheckCUDA{"CUDA Available?"}
    CheckCUDA -->|"Yes"| UseCUDA["Use CUDA"]
    CheckCUDA -->|"No"| CheckMPS{"MPS Available?"}
    CheckMPS -->|"Yes"| UseMPS["Use MPS"]
    CheckMPS -->|"No"| UseCPU["Use CPU"]
```

Sources: [kokoro/pipeline.py:93-114](), [kokoro/pipeline.py:146-177](), [kokoro/model.py:131-137]()

---

