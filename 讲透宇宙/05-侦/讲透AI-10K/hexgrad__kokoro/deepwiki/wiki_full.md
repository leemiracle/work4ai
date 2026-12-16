# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kokoro/__init__.py](kokoro/__init__.py)

</details>



This document provides a high-level introduction to the kokoro text-to-speech (TTS) system, its dual Python/JavaScript implementation architecture, and core capabilities. For detailed API usage, see [Python API](#3.1) and [JavaScript Integration](#3.3). For deployment-specific information, see [Deployment](#5).

## Purpose and Scope

Kokoro is an open-weight text-to-speech inference library built around the 82-million parameter Kokoro-82M model. The system provides both Python and JavaScript implementations, enabling deployment across diverse environments from command-line tools to web browsers. The library supports multiple languages and offers both programmatic APIs and demo applications.

**Core System Components:**

| Component | Python Implementation | JavaScript Implementation | Purpose |
|-----------|----------------------|---------------------------|---------|
| Main Pipeline | `KPipeline` class | `KokoroTTS` class | Text processing and orchestration |
| Neural Model | `KModel` class | Integrated inference | Neural TTS synthesis |
| Audio Processing | `istftnet.py` modules | ONNX-based processing | Waveform generation |
| Text Processing | `misaki` + `espeak-ng` | `phonemize.js` | G2P conversion and chunking |

Sources: [kokoro/__init__.py:22-24](), [README.md:1-6]()

## System Architecture

The kokoro system implements a dual-platform architecture with shared functionality across Python and JavaScript environments:

**Dual Implementation Architecture**
```mermaid
graph TB
    subgraph "Python Implementation"
        INIT["kokoro.__init__.py<br/>Package Entry Point"]
        KPIPE["KPipeline<br/>pipeline.py"]
        KMODEL["KModel<br/>model.py"]
        ISTFT["istftnet.py<br/>Audio Synthesis"]
        CLI["__main__.py<br/>CLI Interface"]
    end
    
    subgraph "JavaScript Implementation"
        KOKOROJS["KokoroTTS<br/>kokoro.js"]
        VOICESJS["voices.js<br/>Voice Management"]
        SPLITTERJS["splitter.js<br/>Text Processing"]
        PHONEMIZEJS["phonemize.js<br/>G2P Conversion"]
    end
    
    subgraph "Shared Resources"
        HFHUB["HuggingFace Hub<br/>Models & Voices"]
        MISAKI["misaki Library<br/>G2P Processing"]
        ESPEAK["espeak-ng<br/>Fallback G2P"]
    end
    
    subgraph "Demo Applications"
        PYDEMO["demo/app.py<br/>Gradio Interface"]
        JSDEMO["kokoro.js/demo<br/>React Application"]
    end
    
    INIT --> KPIPE
    INIT --> KMODEL
    KPIPE --> KMODEL
    KMODEL --> ISTFT
    
    KOKOROJS --> VOICESJS
    KOKOROJS --> SPLITTERJS
    KOKOROJS --> PHONEMIZEJS
    
    HFHUB --> KPIPE
    HFHUB --> KOKOROJS
    MISAKI --> KPIPE
    ESPEAK --> KPIPE
    
    KPIPE --> PYDEMO
    KMODEL --> PYDEMO
    KOKOROJS --> JSDEMO
    
    CLI --> KPIPE
```

Sources: [kokoro/__init__.py:1-24](), [README.md:3-5]()

## Core Processing Pipeline

The TTS processing pipeline transforms input text through multiple stages to generate audio output:

**Text-to-Speech Processing Flow**
```mermaid
flowchart TD
    INPUT["Input Text"]
    
    subgraph "KPipeline Processing"
        SPLIT["Text Splitting<br/>split_pattern regex"]
        G2P["G2P Conversion<br/>misaki/espeak-ng"]
        VOICE["Voice Loading<br/>HuggingFace Hub"]
        CHUNK["Text Chunking"]
    end
    
    subgraph "KModel Neural Synthesis"
        BERT["CustomAlbert<br/>Text Encoding"]
        PROSODY["ProsodyPredictor<br/>Duration/F0/Energy"]
        TEXENC["TextEncoder<br/>Feature Processing"]
        DECODER["Decoder<br/>Mel Spectrogram"]
    end
    
    subgraph "Audio Generation"
        GENERATOR["Generator<br/>istftnet.py"]
        STFT["CustomSTFT<br/>Spectral Processing"]
        OUTPUT["Audio Waveform<br/>24kHz PCM"]
    end
    
    INPUT --> SPLIT
    SPLIT --> G2P
    G2P --> VOICE
    VOICE --> CHUNK
    CHUNK --> BERT
    
    BERT --> PROSODY
    BERT --> TEXENC
    PROSODY --> DECODER
    TEXENC --> DECODER
    
    DECODER --> GENERATOR
    GENERATOR --> STFT
    STFT --> OUTPUT
```

Sources: [README.md:16-25](), [kokoro/__init__.py:22-23]()

## Language Support and Voice System

Kokoro supports multiple languages through configurable language codes and voice selection:

| Language Code | Language | Example Voice | G2P Backend |
|---------------|----------|---------------|-------------|
| `'a'` | American English | `af_heart` | misaki |
| `'b'` | British English | Various | misaki |
| `'e'` | Spanish (es) | Various | misaki |
| `'f'` | French (fr-fr) | Various | misaki |
| `'h'` | Hindi (hi) | Various | espeak-ng |
| `'i'` | Italian (it) | Various | misaki |
| `'j'` | Japanese | Various | misaki[ja] |
| `'p'` | Brazilian Portuguese (pt-br) | Various | misaki |
| `'z'` | Mandarin Chinese | Various | misaki[zh] |

Sources: [README.md:41-48]()

## Installation and Deployment Options

The system supports multiple installation and deployment patterns:

**Deployment Target Matrix**
```mermaid
graph LR
    subgraph "Python Ecosystem"
        PYPI["PyPI Package<br/>pip install kokoro"]
        CONDA["Conda Environment<br/>environment.yml"]
        CLI_USAGE["Command Line<br/>python -m kokoro"]
    end
    
    subgraph "JavaScript Ecosystem"
        NPM["NPM Package<br/>kokoro-js"]
        BROWSER["Browser Environment<br/>ONNX.js Runtime"]
        NODE["Node.js Environment"]
    end
    
    subgraph "Demo Deployments"
        GRADIO["Gradio Web App<br/>demo/app.py"]
        REACT["React Demo<br/>kokoro.js/demo"]
        COLAB["Google Colab<br/>Notebook Integration"]
        HF_SPACES["HuggingFace Spaces"]
    end
    
    PYPI --> CLI_USAGE
    PYPI --> GRADIO
    PYPI --> COLAB
    CONDA --> PYPI
    
    NPM --> BROWSER
    NPM --> NODE
    NPM --> REACT
    
    GRADIO --> HF_SPACES
    REACT --> HF_SPACES
```

Sources: [README.md:3](), [README.md:89-96](), [README.md:106-119]()

## Basic Usage Examples

### Python Quick Start
```python
from kokoro import KPipeline
pipeline = KPipeline(lang_code='a')
generator = pipeline(text, voice='af_heart')
for i, (gs, ps, audio) in enumerate(generator):
    # gs = graphemes, ps = phonemes, audio = waveform
    pass
```

### Command Line Interface
```bash
python -m kokoro --text "Hello world" --voice af_heart --output hello.wav
```

The system returns generators that yield tuples of `(graphemes, phonemes, audio_waveform)` for each processed text segment.

Sources: [README.md:12-25](), [kokoro/__init__.py:22-24]()

## System Requirements

**Dependencies:**
- Python 3.9+ with PyTorch and Transformers
- `espeak-ng` for fallback G2P processing
- `misaki` library for primary G2P conversion
- `soundfile` for audio I/O operations
- HuggingFace Hub for model and voice downloads

**Hardware:**
- CPU inference supported on all platforms
- GPU acceleration via CUDA (NVIDIA) or MPS (Apple Silicon)
- Minimum 2GB RAM for model loading
- Network connectivity for initial model downloads

Sources: [README.md:10-11](), [README.md:98-104](), [README.md:106-119]()

---

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/export.py](examples/export.py)
- [examples/phoneme_example.py](examples/phoneme_example.py)
- [kokoro/model.py](kokoro/model.py)
- [kokoro/pipeline.py](kokoro/pipeline.py)

</details>



This document details the two primary classes that form the heart of the kokoro TTS system: `KPipeline` and `KModel`. These components work together to transform text input into synthesized speech, with `KPipeline` handling language-specific text processing and voice management, while `KModel` performs the neural network inference for audio synthesis.

For information about the underlying neural network modules and audio processing, see [Audio Synthesis](#2.2). For usage examples and API guidance, see [Python API](#3.1).

## Component Overview

The kokoro TTS system is built around two core classes that handle distinct but complementary responsibilities:

```mermaid
graph TB
    subgraph "KPipeline - Language-Aware Text Processing"
        G2P["G2P Conversion"]
        VOICE["Voice Management"] 
        CHUNK["Text Chunking"]
        LANG["Language Detection"]
    end
    
    subgraph "KModel - Neural Audio Synthesis"
        BERT["CustomAlbert<br/>Text Encoding"]
        PROSODY["ProsodyPredictor<br/>Duration/F0/N"]
        TEXENC["TextEncoder<br/>Feature Processing"]
        DECODER["Decoder<br/>Audio Generation"]
    end
    
    TEXT["Input Text"] --> G2P
    G2P --> CHUNK
    CHUNK --> BERT
    VOICE --> PROSODY
    BERT --> PROSODY
    BERT --> TEXENC
    PROSODY --> DECODER
    TEXENC --> DECODER
    DECODER --> AUDIO["Audio Output"]
```

Sources: [kokoro/pipeline.py:42-63](), [kokoro/model.py:11-24]()

| Component | Primary Responsibilities | Language Dependency |
|-----------|-------------------------|-------------------|
| `KPipeline` | Text-to-phoneme conversion, voice management, text chunking | Language-specific |
| `KModel` | Neural network inference, audio synthesis | Language-blind |

## KPipeline Architecture

The `KPipeline` class serves as the language-aware frontend that prepares text for neural synthesis. It handles language-specific preprocessing and manages voice embeddings.

```mermaid
graph TD
    INIT["KPipeline.__init__()"] --> LANG_SETUP["Language Setup"]
    LANG_SETUP --> G2P_INIT["G2P Initialization"]
    
    subgraph "Language-Specific G2P"
        EN_G2P["en.G2P<br/>(English a,b)"]
        JA_G2P["ja.JAG2P<br/>(Japanese j)"] 
        ZH_G2P["zh.ZHG2P<br/>(Chinese z)"]
        ESPEAK_G2P["espeak.EspeakG2P<br/>(Other languages)"]
    end
    
    G2P_INIT --> EN_G2P
    G2P_INIT --> JA_G2P
    G2P_INIT --> ZH_G2P
    G2P_INIT --> ESPEAK_G2P
    
    CALL["__call__(text, voice)"] --> LOAD_VOICE["load_voice()"]
    CALL --> G2P_PROCESS["G2P Processing"]
    G2P_PROCESS --> EN_TOKENIZE["en_tokenize()"]
    G2P_PROCESS --> NON_EN_CHUNK["Non-English Chunking"]
    
    EN_TOKENIZE --> INFER["infer()"]
    NON_EN_CHUNK --> INFER
    LOAD_VOICE --> INFER
    
    INFER --> RESULT["KPipeline.Result"]
```

Sources: [kokoro/pipeline.py:64-145](), [kokoro/pipeline.py:361-442]()

### Key Methods and Data Flow

| Method | Purpose | Input | Output |
|--------|---------|--------|--------|
| `load_voice()` | Download and cache voice embeddings | Voice name/path | `torch.FloatTensor` |
| `en_tokenize()` | Chunk English text within phoneme limits | `List[en.MToken]` | Generator of text chunks |
| `__call__()` | Main synthesis pipeline | Text string, voice | Generator of `Result` objects |
| `generate_from_tokens()` | Generate from pre-processed tokens | Tokens/phonemes, voice | Generator of `Result` objects |

The `KPipeline.Result` dataclass encapsulates synthesis outputs:

```mermaid
classDiagram
    class Result {
        +str graphemes
        +str phonemes  
        +List[MToken] tokens
        +KModel.Output output
        +int text_index
        +audio: torch.FloatTensor
        +pred_dur: torch.LongTensor
    }
```

Sources: [kokoro/pipeline.py:332-359]()

## KModel Architecture

The `KModel` class implements the neural network components for text-to-speech synthesis. It operates independently of language specifics, focusing purely on phoneme-to-audio conversion.

```mermaid
graph TD
    subgraph "KModel Neural Components"
        VOCAB["vocab<br/>(Phoneme Mapping)"]
        ALBERT["CustomAlbert<br/>(BERT Text Encoder)"]
        BERT_ENC["bert_encoder<br/>(Linear Layer)"]
        PREDICTOR["ProsodyPredictor<br/>(Duration/F0/N)"]
        TEXT_ENC["TextEncoder<br/>(Feature Processing)"]
        DECODER["Decoder<br/>(Audio Generation)"]
    end
    
    PHONEMES["Input Phonemes"] --> VOCAB
    VOCAB --> INPUT_IDS["input_ids"]
    INPUT_IDS --> ALBERT
    ALBERT --> BERT_ENC
    BERT_ENC --> PREDICTOR
    BERT_ENC --> TEXT_ENC
    
    REF_S["Voice Embedding"] --> PREDICTOR
    PREDICTOR --> F0_N["F0_pred, N_pred"]
    PREDICTOR --> DURATION["pred_dur"]
    
    TEXT_ENC --> ASR["asr features"]
    ASR --> DECODER
    F0_N --> DECODER
    REF_S --> DECODER
    
    DECODER --> AUDIO_OUT["Audio Output"]
```

Sources: [kokoro/model.py:26-76](), [kokoro/model.py:86-137]()

### Neural Network Components

| Component | Class | Purpose | Configuration Source |
|-----------|-------|---------|-------------------|
| Text Encoder | `CustomAlbert` | BERT-based phoneme encoding | `config['plbert']` |
| Prosody Predictor | `ProsodyPredictor` | Duration, F0, and energy prediction | `config['style_dim']`, `config['hidden_dim']` |
| Text Encoder | `TextEncoder` | Feature processing and alignment | `config['text_encoder_kernel_size']` |
| Audio Decoder | `Decoder` | Mel-spectrogram to waveform synthesis | `config['istftnet']` |

### Forward Pass Implementation

The `KModel.forward()` method implements the complete inference pipeline:

```mermaid
sequenceDiagram
    participant Client
    participant KModel
    participant CustomAlbert
    participant ProsodyPredictor
    participant TextEncoder
    participant Decoder
    
    Client->>KModel: forward(phonemes, ref_s, speed)
    KModel->>KModel: phonemes → input_ids (vocab lookup)
    KModel->>CustomAlbert: input_ids → bert_features
    CustomAlbert-->>KModel: encoded_features
    KModel->>ProsodyPredictor: predict_prosody(features, ref_s)
    ProsodyPredictor-->>KModel: duration, F0, N
    KModel->>TextEncoder: encode_text_features(input_ids)
    TextEncoder-->>KModel: asr_features
    KModel->>Decoder: generate_audio(asr, F0, N, ref_s)
    Decoder-->>KModel: audio_waveform
    KModel-->>Client: KModel.Output(audio, pred_dur)
```

Sources: [kokoro/model.py:121-137](), [kokoro/model.py:86-119]()

## Component Interaction Patterns

### Typical Usage Pattern

The standard usage pattern involves one `KModel` instance shared across multiple `KPipeline` instances for different languages:

```mermaid
graph LR
    MODEL["KModel<br/>(Shared)"] 
    
    subgraph "Language Pipelines"
        EN_PIPE["KPipeline<br/>(lang_code='a')"]
        ZH_PIPE["KPipeline<br/>(lang_code='z')"] 
        JA_PIPE["KPipeline<br/>(lang_code='j')"]
    end
    
    MODEL --> EN_PIPE
    MODEL --> ZH_PIPE  
    MODEL --> JA_PIPE
    
    EN_TEXT["English Text"] --> EN_PIPE
    ZH_TEXT["Chinese Text"] --> ZH_PIPE
    JA_TEXT["Japanese Text"] --> JA_PIPE
    
    EN_PIPE --> AUDIO1["Audio Output"]
    ZH_PIPE --> AUDIO2["Audio Output"]
    JA_PIPE --> AUDIO3["Audio Output"]
```

Sources: [kokoro/pipeline.py:48-49](), [kokoro/pipeline.py:92-94]()

### Initialization Strategies

The system supports multiple initialization patterns:

| Pattern | Code Example | Use Case |
|---------|--------------|----------|
| Auto-initialized model | `KPipeline(lang_code='a')` | Simple single-language usage |
| Shared model | `KPipeline(lang_code='a', model=shared_model)` | Multi-language applications |
| Model-less pipeline | `KPipeline(lang_code='a', model=False)` | Text preprocessing only |

The "quiet" pipeline pattern enables text preprocessing without audio generation, useful for batch processing or when separating text processing from synthesis.

Sources: [kokoro/pipeline.py:56-62](), [kokoro/pipeline.py:64-115]()

---

# Page: Audio Synthesis

# Audio Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro/custom_stft.py](kokoro/custom_stft.py)
- [kokoro/istftnet.py](kokoro/istftnet.py)
- [kokoro/modules.py](kokoro/modules.py)
- [tests/test_custom_stft.py](tests/test_custom_stft.py)

</details>



This page documents the audio synthesis subsystem of Kokoro TTS, which is responsible for converting encoded text representations, prosody features, and style information into natural-sounding speech waveforms. The audio synthesis components form the final stage of the text-to-speech pipeline, taking processed phoneme sequences and generating the actual audio output.

For information about the overall TTS architecture, see [Core Components](#2.1).

## Overview of the Audio Synthesis Pipeline

The Kokoro TTS system generates audio using an advanced neural synthesis approach based on the iSTFT (inverse Short-Time Fourier Transform) network architecture. This approach offers high-quality audio generation with efficient computational requirements.

```mermaid
flowchart LR
    subgraph "Audio Synthesis Pipeline"
        direction LR
        TextEncoder["TextEncoder<br/>(modules.py)"] --> ProsodyPredictor["ProsodyPredictor<br/>(modules.py)"]
        ProsodyPredictor --> F0["F0_curve<br/>(pitch contour)"]
        ProsodyPredictor --> N["N<br/>(noise params)"]
        ProsodyPredictor --> duration["duration<br/>(alignment)"]
        
        TextEncoder --> asr["asr<br/>(acoustic features)"]
        asr --> Decoder["Decoder<br/>(istftnet.py)"]
        F0 --> Decoder
        N --> Decoder
        
        style["style vector<br/>(reference voice)"] --> ProsodyPredictor
        style --> Decoder
        
        Decoder --> Generator["Generator<br/>(istftnet.py)"]
        Generator --> CustomSTFT["CustomSTFT/TorchSTFT<br/>(custom_stft.py)"]
        
        CustomSTFT --> waveform["audio waveform<br/>(torch.Tensor)"]
    end
```

Sources: [kokoro/istftnet.py:384-421](), [kokoro/modules.py:35-69](), [kokoro/modules.py:91-135](), [kokoro/custom_stft.py:7-198]()
</thinking>

## Neural Network Architecture

The audio synthesis system is built on several key neural network modules that handle different aspects of the speech generation process. These components work together to transform text representations into natural speech.

### Core Neural Modules

| Module | Location | Purpose | Key Features |
|--------|----------|---------|--------------|
| `TextEncoder` | [kokoro/modules.py:35-69]() | Phoneme processing | CNN + BiLSTM, embedding layers |
| `ProsodyPredictor` | [kokoro/modules.py:91-135]() | Duration, F0, noise prediction | Style-adaptive layers, separate F0/N branches |
| `CustomAlbert` | [kokoro/modules.py:180-183]() | Text understanding | BERT-based contextual encoding |
| `Decoder` | [kokoro/istftnet.py:384-421]() | Feature synthesis | AdaIN residual blocks, style conditioning |
| `Generator` | [kokoro/istftnet.py:257-326]() | Waveform generation | HnNSF source, spectral processing |

```mermaid
flowchart TD
    subgraph "Neural Architecture"
        CustomAlbert["CustomAlbert<br/>(transformers.AlbertModel)"] --> text_features["contextual features"]
        
        text_features --> TextEncoder["TextEncoder<br/>(CNN + BiLSTM)"]
        TextEncoder --> phoneme_enc["phoneme encodings"]
        
        phoneme_enc --> ProsodyPredictor["ProsodyPredictor<br/>(DurationEncoder + F0/N branches)"]
        ProsodyPredictor --> duration_pred["duration predictions"]
        ProsodyPredictor --> f0_curve["F0 curve"]
        ProsodyPredictor --> n_params["noise parameters"]
        
        phoneme_enc --> alignment["alignment expansion"]
        duration_pred --> alignment
        alignment --> asr_expanded["expanded ASR features"]
        
        asr_expanded --> Decoder["Decoder<br/>(AdainResBlk1d layers)"]
        f0_curve --> Decoder
        n_params --> Decoder
        style_vector["style vector"] --> Decoder
        
        Decoder --> Generator["Generator<br/>(SourceModuleHnNSF + upsampling)"]
        f0_curve --> Generator
        style_vector --> Generator
        
        Generator --> audio_output["audio waveform"]
    end
```

Sources: [kokoro/modules.py:35-69](), [kokoro/modules.py:91-135](), [kokoro/modules.py:180-183](), [kokoro/istftnet.py:384-421](), [kokoro/istftnet.py:257-326]()
</old_str>
<new_str>
## Neural Network Architecture

The audio synthesis system is built on several key neural network modules that handle different aspects of the speech generation process. These components work together to transform text representations into natural speech.

### Core Neural Modules

| Module | Location | Purpose | Key Features |
|--------|----------|---------|--------------|
| `TextEncoder` | [kokoro/modules.py:35-69]() | Phoneme processing | CNN + BiLSTM, embedding layers |
| `ProsodyPredictor` | [kokoro/modules.py:91-135]() | Duration, F0, noise prediction | Style-adaptive layers, separate F0/N branches |
| `CustomAlbert` | [kokoro/modules.py:180-183]() | Text understanding | BERT-based contextual encoding |
| `Decoder` | [kokoro/istftnet.py:384-421]() | Feature synthesis | AdaIN residual blocks, style conditioning |
| `Generator` | [kokoro/istftnet.py:257-326]() | Waveform generation | HnNSF source, spectral processing |

```mermaid
flowchart TD
    subgraph "Neural Architecture"
        CustomAlbert["CustomAlbert<br/>(transformers.AlbertModel)"] --> text_features["contextual features"]
        
        text_features --> TextEncoder["TextEncoder<br/>(CNN + BiLSTM)"]
        TextEncoder --> phoneme_enc["phoneme encodings"]
        
        phoneme_enc --> ProsodyPredictor["ProsodyPredictor<br/>(DurationEncoder + F0/N branches)"]
        ProsodyPredictor --> duration_pred["duration predictions"]
        ProsodyPredictor --> f0_curve["F0 curve"]
        ProsodyPredictor --> n_params["noise parameters"]
        
        phoneme_enc --> alignment["alignment expansion"]
        duration_pred --> alignment
        alignment --> asr_expanded["expanded ASR features"]
        
        asr_expanded --> Decoder["Decoder<br/>(AdainResBlk1d layers)"]
        f0_curve --> Decoder
        n_params --> Decoder
        style_vector["style vector"] --> Decoder
        
        Decoder --> Generator["Generator<br/>(SourceModuleHnNSF + upsampling)"]
        f0_curve --> Generator
        style_vector --> Generator
        
        Generator --> audio_output["audio waveform"]
    end
```

Sources: [kokoro/modules.py:35-69](), [kokoro/modules.py:91-135](), [kokoro/modules.py:180-183](), [kokoro/istftnet.py:384-421](), [kokoro/istftnet.py:257-326]()

## Core Components

The audio synthesis system consists of several interconnected components that work together to transform linguistic representations into audio waveforms:

### 1. Decoder

The `Decoder` class is the main component responsible for coordinating the audio synthesis process. It takes four inputs:

- `asr`: Acoustic representation from the text encoder
- `F0_curve`: Fundamental frequency (pitch) contour
- `N`: Noise parameters
- `s`: Style vector (reference voice characteristics)

```mermaid
classDiagram
    class Decoder {
        +forward(asr, F0_curve, N, s)
        -encode(x, s)
        -Generator generator
    }
    
    class Generator {
        +forward(x, s, f0)
        -m_source SourceModule
        -stft CustomSTFT/TorchSTFT
    }
    
    Decoder --> Generator : uses
    Generator --> "CustomSTFT/TorchSTFT" : uses
    Generator --> "SourceModuleHnNSF" : uses
```

Sources: [kokoro/istftnet.py:384-421]()

The `Decoder` processes these inputs through several adaptive residual blocks (`AdainResBlk1d`) that incorporate style information before passing the processed features to the `Generator`.

### 2. Generator

The `Generator` component transforms the features from the `Decoder` into spectrograms, which are then converted to audio waveforms. The implementation contains specific neural components that handle harmonic content generation and spectral processing.

#### Generator Architecture Components

| Component | Type | Location | Function |
|-----------|------|----------|----------|
| `m_source` | `SourceModuleHnNSF` | [kokoro/istftnet.py:262-265]() | Harmonic-plus-noise source generation |
| `f0_upsamp` | `nn.Upsample` | [kokoro/istftnet.py:266]() | F0 temporal upsampling |
| `ups` | `nn.ConvTranspose1d` | [kokoro/istftnet.py:270-273]() | Feature upsampling blocks |
| `resblocks` | `AdaINResBlock1` | [kokoro/istftnet.py:277-278]() | Style-adaptive residual processing |
| `noise_convs` | `nn.Conv1d` | [kokoro/istftnet.py:282-286]() | Harmonic source convolution |
| `conv_post` | `nn.Conv1d` | [kokoro/istftnet.py:289]() | Spectral feature output |
| `stft` | `CustomSTFT/TorchSTFT` | [kokoro/istftnet.py:293-297]() | Spectral transformation |

```mermaid
flowchart TD
    subgraph "Generator Implementation"
        f0_input["f0 (fundamental frequency)"] --> f0_upsamp["self.f0_upsamp<br/>(nn.Upsample)"]
        f0_upsamp --> m_source["self.m_source<br/>(SourceModuleHnNSF)"]
        m_source --> har_source["har_source<br/>(harmonic components)"]
        m_source --> noi_source["noi_source<br/>(noise components)"]
        
        har_source --> stft_transform["self.stft.transform()"]
        stft_transform --> har_spec["har_spec (magnitude)"]
        stft_transform --> har_phase["har_phase (phase)"]
        
        har_spec --> har_cat["torch.cat([har_spec, har_phase])"]
        har_phase --> har_cat
        har_cat --> har["har (harmonic features)"]
        
        x_input["x (encoded features)"] --> ups_loop["for i in self.ups"]
        har --> noise_convs["self.noise_convs[i]"]
        noise_convs --> noise_res["self.noise_res[i]"]
        
        ups_loop --> ups_i["self.ups[i]<br/>(ConvTranspose1d)"]
        noise_res --> add_source(("+"))
        ups_i --> add_source
        
        add_source --> resblocks["self.resblocks<br/>(AdaINResBlock1)"]
        resblocks --> conv_post["self.conv_post<br/>(Conv1d)"]
        
        conv_post --> spec_extract["spec = exp(x[:,:n_fft//2+1,:])"]
        conv_post --> phase_extract["phase = sin(x[:,n_fft//2+1:,:])"]
        
        spec_extract --> stft_inverse["self.stft.inverse()"]
        phase_extract --> stft_inverse
        stft_inverse --> audio_output["audio waveform"]
    end
```

Sources: [kokoro/istftnet.py:257-326]()

### 3. STFT Implementation

Kokoro provides two STFT implementations for flexibility and deployment compatibility:

1. **TorchSTFT**: Standard PyTorch-based implementation using complex number operations
2. **CustomSTFT**: Custom implementation that avoids complex operations for better ONNX compatibility

The STFT/iSTFT components handle the conversion between time-domain audio signals and frequency-domain representations:

```mermaid
flowchart LR
    subgraph "STFT Transform"
        direction LR
        audio["Audio<br/>Waveform"] --> |"transform()"|spec["Magnitude<br/>Spectrogram"]
        audio --> |"transform()"|phase["Phase<br/>Information"]
        
        spec --> |"inverse()"|recon["Reconstructed<br/>Audio"]
        phase --> |"inverse()"|recon
    end
```

Sources: [kokoro/custom_stft.py:7-198](), [kokoro/istftnet.py:80-105]()

## Audio Synthesis Process

The audio synthesis process in Kokoro occurs through the following sequence of operations:

1. **Text Encoding**: Phoneme sequences are encoded into meaningful representations
2. **Prosody Prediction**: Duration, pitch (F0), and noise parameters are predicted
3. **Feature Expansion**: Features are expanded according to predicted durations
4. **Harmonic Source Generation**: F0 is used to generate harmonic sinusoidal components
5. **Feature Processing**: Features are processed through residual blocks and upsampling
6. **Spectrogram Generation**: Processed features are converted to spectrograms
7. **Waveform Synthesis**: Final spectrograms are converted to audio via iSTFT

### Audio Synthesis Processing Flow

```mermaid
sequenceDiagram
    participant KModel as KModel
    participant TextEncoder as TextEncoder
    participant ProsodyPredictor as ProsodyPredictor
    participant Decoder as Decoder
    participant Generator as Generator
    participant SourceModuleHnNSF as SourceModuleHnNSF
    participant CustomSTFT as CustomSTFT
    
    KModel->>TextEncoder: input_ids, input_lengths, text_mask
    TextEncoder->>KModel: t_en (text encodings)
    
    KModel->>ProsodyPredictor: t_en, style, input_lengths, alignment, text_mask
    ProsodyPredictor->>KModel: duration, en (expanded features)
    
    Note over KModel: Alignment expansion using duration
    KModel->>KModel: asr = (t_en.transpose(-1,-2) @ alignment)
    
    KModel->>ProsodyPredictor: en.transpose(-1,-2), style (F0Ntrain)
    ProsodyPredictor->>KModel: F0, N (prosody features)
    
    KModel->>Decoder: asr, F0, N, style
    Decoder->>Generator: processed_features, style, F0
    
    Generator->>SourceModuleHnNSF: F0 (upsampled)
    SourceModuleHnNSF->>Generator: har_source, noi_source, uv
    
    Generator->>CustomSTFT: har_source (transform)
    CustomSTFT->>Generator: har_spec, har_phase
    
    Note over Generator: Upsampling + residual processing
    Generator->>CustomSTFT: final_spec, final_phase (inverse)
    CustomSTFT->>Generator: audio_waveform
    
    Generator->>Decoder: audio_waveform
    Decoder->>KModel: final_audio
```

Sources: [kokoro/model.py:86-137](), [kokoro/istftnet.py:384-421](), [kokoro/istftnet.py:299-325]()

## CustomSTFT Implementation Details

The `CustomSTFT` class provides a specialized implementation of the Short-Time Fourier Transform that avoids complex number operations, making it more compatible with ONNX export and deployment on platforms with limited complex number support.

### CustomSTFT Architecture

The `CustomSTFT` implementation [kokoro/custom_stft.py:7-198]() replaces complex operations with real-valued convolutions:

| Buffer | Type | Shape | Purpose |
|--------|------|-------|---------|
| `weight_forward_real` | `torch.Tensor` | `(freq_bins, 1, n_fft)` | Real DFT coefficients |
| `weight_forward_imag` | `torch.Tensor` | `(freq_bins, 1, n_fft)` | Imaginary DFT coefficients |
| `weight_backward_real` | `torch.Tensor` | `(freq_bins, 1, n_fft)` | Real iDFT coefficients |
| `weight_backward_imag` | `torch.Tensor` | `(freq_bins, 1, n_fft)` | Imaginary iDFT coefficients |
| `window` | `torch.Tensor` | `(n_fft,)` | Hann window function |

### STFT Transform Implementation

The `transform()` method [kokoro/custom_stft.py:103-139]() implements forward STFT using convolution:

```mermaid
flowchart TD
    subgraph "CustomSTFT.transform()"
        waveform["waveform (B, T)"] --> center_pad["F.pad(waveform, (n_fft//2, n_fft//2))"]
        center_pad --> unsqueeze["waveform.unsqueeze(1) → (B, 1, T)"]
        
        unsqueeze --> conv_real["F.conv1d(x, weight_forward_real)"]
        unsqueeze --> conv_imag["F.conv1d(x, weight_forward_imag)"]
        
        conv_real --> real_out["real_out (B, freq_bins, frames)"]
        conv_imag --> imag_out["imag_out (B, freq_bins, frames)"]
        
        real_out --> magnitude["magnitude = sqrt(real²+imag²+1e-14)"]
        imag_out --> magnitude
        
        real_out --> phase["phase = atan2(imag, real)"]
        imag_out --> phase
        
        phase --> correction["ONNX atan2 correction"]
        correction --> phase_out["phase (B, freq_bins, frames)"]
        magnitude --> mag_out["magnitude (B, freq_bins, frames)"]
    end
```

### iSTFT Inverse Implementation

The `inverse()` method [kokoro/custom_stft.py:142-189]() reconstructs waveforms using transposed convolution:

```mermaid
flowchart TD
    subgraph "CustomSTFT.inverse()"
        magnitude["magnitude (B, freq_bins, frames)"] --> real_part["real_part = magnitude * cos(phase)"]
        phase["phase (B, freq_bins, frames)"] --> real_part
        
        magnitude --> imag_part["imag_part = magnitude * sin(phase)"]
        phase --> imag_part
        
        real_part --> conv_t_real["F.conv_transpose1d(real_part, weight_backward_real)"]
        imag_part --> conv_t_imag["F.conv_transpose1d(imag_part, weight_backward_imag)"]
        
        conv_t_real --> real_rec["real_rec (B, 1, time)"]
        conv_t_imag --> imag_rec["imag_rec (B, 1, time)"]
        
        real_rec --> subtract["waveform = real_rec - imag_rec"]
        imag_rec --> subtract
        
        subtract --> center_trim["trim center padding"]
        center_trim --> length_clip["clip to desired length"]
        length_clip --> output["waveform (B, time)"]
    end
```

### Comparison with TorchSTFT

| Feature | `TorchSTFT` | `CustomSTFT` |
|---------|-------------|--------------|
| Complex operations | Uses `torch.stft/istft` | Real-valued convolutions only |
| ONNX compatibility | Limited | Full compatibility |
| Implementation | [kokoro/istftnet.py:80-105]() | [kokoro/custom_stft.py:7-198]() |
| Performance | Native PyTorch optimized | Custom implementation |

Sources: [kokoro/custom_stft.py:7-198](), [kokoro/istftnet.py:80-105]()

## Harmonic Source Generation

The synthesis system uses a harmonic-plus-noise source model to generate natural-sounding speech. The `SourceModuleHnNSF` and `SineGen` classes implement a sophisticated harmonic generation system.

### SourceModuleHnNSF Implementation

The `SourceModuleHnNSF` class [kokoro/istftnet.py:212-254]() coordinates harmonic source generation:

| Component | Type | Purpose |
|-----------|------|---------|
| `l_sin_gen` | `SineGen` | Generates harmonic sine waves with overtones |
| `l_linear` | `nn.Linear` | Merges harmonics into single excitation |
| `l_tanh` | `nn.Tanh` | Applies nonlinear activation |

### SineGen Harmonic Processing

The `SineGen` class [kokoro/istftnet.py:108-209]() implements detailed harmonic synthesis:

```mermaid
flowchart TD
    subgraph "SineGen Harmonic Generation"
        f0_input["f0 (batch, length, 1)"] --> f02uv["_f02uv()<br/>(voiced/unvoiced detection)"]
        f0_input --> harmonic_expand["harmonic expansion<br/>(fundamental + overtones)"]
        
        harmonic_expand --> fn["fn = f0 * [1,2,3...harmonic_num+1]"]
        fn --> f02sine["_f02sine()<br/>(phase accumulation)"]
        
        f02sine --> rad_values["rad_values = f0/sampling_rate"]
        rad_values --> cumsum["torch.cumsum(rad_values, dim=1)"]
        cumsum --> phase["phase = cumsum * 2 * pi"]
        phase --> sine_waves["sine_waves = sin(phase) * sine_amp"]
        
        f02uv --> uv["uv (voiced mask)"]
        uv --> noise_amp["noise_amp calculation"]
        noise_amp --> noise_gen["noise = noise_amp * randn_like()"]
        
        sine_waves --> masking["sine_waves * uv + noise"]
        noise_gen --> masking
        masking --> output["final harmonic output"]
    end
```

### SourceModuleHnNSF Processing Flow

```mermaid
flowchart LR
    subgraph "SourceModuleHnNSF.forward()"
        x_f0["x (F0 input)"] --> l_sin_gen["self.l_sin_gen(x)"]
        l_sin_gen --> sine_wavs["sine_wavs<br/>(harmonic components)"]
        l_sin_gen --> uv_out["uv (voiced/unvoiced)"]
        
        sine_wavs --> l_linear["self.l_linear<br/>(harmonic merging)"]
        l_linear --> l_tanh["self.l_tanh<br/>(nonlinear activation)"]
        l_tanh --> sine_merge["sine_merge<br/>(excitation signal)"]
        
        uv_out --> noise_gen["noise = randn_like(uv) * sine_amp/3"]
        
        sine_merge --> output_excitation["sine_merge output"]
        noise_gen --> output_noise["noise output"]
        uv_out --> output_uv["uv output"]
    end
```

Sources: [kokoro/istftnet.py:108-254]()

## Integration with KModel

The audio synthesis components are integrated into the overall Kokoro system through the `KModel` class, which manages the entire synthesis process from phonemes to audio:

```mermaid
flowchart TD
    KModel["KModel"] --> |"contains"|TextEncoder["TextEncoder"]
    KModel --> |"contains"|ProsodyPredictor["ProsodyPredictor"]
    KModel --> |"contains"|Decoder["Decoder"]
    
    KModel --> |"forward()"|InputProcess["Process Phonemes"]
    InputProcess --> RefStyle["Apply Reference Style"]
    RefStyle --> GenerateFeatures["Generate Features"]
    GenerateFeatures --> SynthesizeAudio["Synthesize Audio"]
    
    SynthesizeAudio --> |"calls"|Decoder
```

Sources: [kokoro/model.py:11-137]()

## ONNX Export and Deployment

The audio synthesis components can be exported to ONNX format for efficient deployment using the `KModelForONNX` wrapper class:

```mermaid
flowchart LR
    KModel["KModel"] --> |"wrapped by"|KModelForONNX["KModelForONNX"]
    KModelForONNX --> |"export"|ONNX["ONNX Model"]
    ONNX --> |"deploy"|Production["Production Systems"]
```

For ONNX export, the system uses `CustomSTFT` instead of `TorchSTFT` to avoid complex number operations that aren't well-supported in ONNX. This is specified through the `disable_complex=True` parameter when initializing `KModel`.

Sources: [kokoro/model.py:139-151](), [examples/export.py:11-148]()

## Summary

The audio synthesis system in Kokoro combines several neural network components to transform text representations and prosody features into high-quality speech waveforms. The iSTFT-based approach offers a good balance between quality and computational efficiency, while the custom STFT implementation ensures deployment flexibility.

The key components work together to handle the multi-stage process of:
1. Encoding text into meaningful representations
2. Predicting prosody features (duration, pitch, noise)
3. Generating harmonic sources based on F0
4. Processing features through adaptive networks
5. Converting processed features to spectrograms
6. Synthesizing final audio waveforms via iSTFT

This architecture allows for natural-sounding speech synthesis with appropriate prosody and voice characteristics determined by the reference style vector.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/phoneme_example.py](examples/phoneme_example.py)
- [kokoro/pipeline.py](kokoro/pipeline.py)

</details>



This document provides comprehensive guidance on using kokoro for text-to-speech synthesis across different platforms and environments. It covers installation, basic setup, core concepts, and common usage patterns for both Python and JavaScript implementations.

For detailed API documentation, see [Python API](#3.1), [Command Line Interface](#3.2), and [JavaScript Integration](#3.3). For voice and language-specific information, see [Languages and Voices](#4). For deployment considerations, see [Deployment](#5).

## Installation and Setup

### Python Installation

Install kokoro via pip with the minimum required dependencies:

```bash
pip install kokoro>=0.9.4 soundfile
```

Install language-specific dependencies for enhanced functionality:

```bash
# For Japanese support
pip install misaki[ja]

# For Chinese support  
pip install misaki[zh]

# For English with transformer-based G2P
pip install misaki[en]
```

Install espeak-ng for fallback G2P processing:

```bash
# Ubuntu/Debian
apt-get install espeak-ng

# macOS
brew install espeak

# Windows: Download from espeak-ng releases
```

### JavaScript Installation

```bash
npm install kokoro-js
```

**Sources:** [README.md:10-11](), [README.md:32-48](), [README.md:89-96]()

## Core Architecture

### Text-to-Speech Pipeline Flow

```mermaid
flowchart TD
    subgraph "User Input"
        TEXT["Input Text"]
        VOICE["Voice Selection"]
        LANG["Language Code"]
    end
    
    subgraph "KPipeline Processing"
        PIPELINE["KPipeline.__call__()"]
        G2P["G2P Conversion"]
        CHUNK["Text Chunking"]
        TOKENS["Token Processing"]
    end
    
    subgraph "KModel Synthesis"
        MODEL["KModel.__call__()"]
        INFERENCE["Neural Inference"]
        AUDIO_GEN["Audio Generation"]
    end
    
    subgraph "Output"
        RESULT["KPipeline.Result"]
        AUDIO["Audio Tensor"]
        PHONEMES["Phonemes"]
        TIMESTAMPS["Timestamps"]
    end
    
    TEXT --> PIPELINE
    VOICE --> PIPELINE
    LANG --> PIPELINE
    
    PIPELINE --> G2P
    G2P --> CHUNK
    CHUNK --> TOKENS
    
    TOKENS --> MODEL
    MODEL --> INFERENCE
    INFERENCE --> AUDIO_GEN
    
    AUDIO_GEN --> RESULT
    RESULT --> AUDIO
    RESULT --> PHONEMES
    RESULT --> TIMESTAMPS
```

**Sources:** [kokoro/pipeline.py:361-443](), [kokoro/pipeline.py:244-293]()

### Language and Voice Management

```mermaid
graph TD
    subgraph "Language Configuration"
        LANG_CODE["lang_code parameter"]
        ALIASES["ALIASES mapping"]
        LANG_CODES["LANG_CODES mapping"]
    end
    
    subgraph "G2P Processing"
        EN_G2P["en.G2P (a,b)"]
        JA_G2P["ja.JAG2P (j)"]
        ZH_G2P["zh.ZHG2P (z)"]
        ESPEAK_G2P["espeak.EspeakG2P (e,f,h,i,p)"]
    end
    
    subgraph "Voice Loading"
        HF_HUB["HuggingFace Hub"]
        VOICE_CACHE["pipeline.voices cache"]
        LOAD_VOICE["load_voice() method"]
        VOICE_TENSOR["torch.FloatTensor"]
    end
    
    LANG_CODE --> ALIASES
    ALIASES --> LANG_CODES
    
    LANG_CODES --> EN_G2P
    LANG_CODES --> JA_G2P
    LANG_CODES --> ZH_G2P
    LANG_CODES --> ESPEAK_G2P
    
    HF_HUB --> LOAD_VOICE
    LOAD_VOICE --> VOICE_CACHE
    VOICE_CACHE --> VOICE_TENSOR
```

**Sources:** [kokoro/pipeline.py:11-40](), [kokoro/pipeline.py:146-178](), [kokoro/pipeline.py:116-144]()

## Basic Usage Patterns

### Simple Text-to-Speech

The most basic usage involves creating a `KPipeline` instance and calling it with text and a voice:

```python
from kokoro import KPipeline

# Initialize pipeline for American English
pipeline = KPipeline(lang_code='a')

# Generate speech
for result in pipeline("Hello, world!", voice='af_heart'):
    # result.audio contains the generated audio tensor
    # result.phonemes contains the phoneme representation
    # result.graphemes contains the processed text
    pass
```

### Language-Specific Usage

Different language codes require different initialization patterns:

| Language Code | Language | G2P Backend | Installation |
|---------------|----------|-------------|--------------|
| `'a'` | American English | `en.G2P` | `pip install misaki[en]` |
| `'b'` | British English | `en.G2P` | `pip install misaki[en]` |
| `'j'` | Japanese | `ja.JAG2P` | `pip install misaki[ja]` |
| `'z'` | Mandarin Chinese | `zh.ZHG2P` | `pip install misaki[zh]` |
| `'e','f','h','i','p'` | Spanish, French, Hindi, Italian, Portuguese | `espeak.EspeakG2P` | `apt-get install espeak-ng` |

**Sources:** [kokoro/pipeline.py:23-40](), [README.md:41-48]()

### Voice Loading and Management

```python
# Single voice
pipeline(text, voice='af_heart')

# Multiple voices (averaged)
pipeline(text, voice='af_heart,af_bella')

# Direct tensor loading
voice_tensor = torch.load('path/to/voice.pt', weights_only=True)
pipeline(text, voice=voice_tensor)
```

The `load_voice()` method handles lazy downloading from HuggingFace Hub and caching:

**Sources:** [kokoro/pipeline.py:167-178](), [README.md:74-79]()

## Advanced Usage Patterns

### Text Chunking and Processing

For long texts, `KPipeline` automatically handles chunking based on language-specific rules:

```python
# Automatic chunking with custom split pattern
generator = pipeline(
    long_text, 
    voice='af_heart',
    split_pattern=r'\n+'  # Split on newlines
)

for i, result in enumerate(generator):
    print(f"Chunk {i}: {result.graphemes[:50]}...")
    # Save each chunk separately
    save_audio(result.audio, f'chunk_{i}.wav')
```

**Sources:** [kokoro/pipeline.py:361-443](), [kokoro/pipeline.py:184-231]()

### Direct Phoneme Generation

For precise control, you can generate speech directly from phonemes:

```python
# Pre-processed phonemes
phonemes = "hˌW ɑɹ ju tədˈA? ˌI ɐm dˈuɪŋ"

# Generate from phonemes
for result in pipeline.generate_from_tokens(
    tokens=phonemes,
    voice='af_heart',
    speed=1.0
):
    # result.audio contains the generated speech
    pass
```

**Sources:** [examples/phoneme_example.py:25-38](), [kokoro/pipeline.py:244-293]()

### Model Sharing and Device Management

```python
# Create shared model instance
model = KModel(repo_id='hexgrad/Kokoro-82M').to('cuda').eval()

# Share across multiple pipelines
en_pipeline = KPipeline(lang_code='a', model=model)
es_pipeline = KPipeline(lang_code='e', model=model)

# Device-specific initialization
pipeline = KPipeline(lang_code='a', device='cuda')  # Force CUDA
pipeline = KPipeline(lang_code='a', device='cpu')   # Force CPU
```

**Sources:** [kokoro/pipeline.py:64-115](), [kokoro/pipeline.py:92-114]()

### Speed Control and Customization

```python
# Static speed
pipeline(text, voice='af_heart', speed=1.2)

# Dynamic speed based on text length
def adaptive_speed(phoneme_length):
    return 1.0 if phoneme_length < 100 else 0.8

pipeline(text, voice='af_heart', speed=adaptive_speed)
```

**Sources:** [kokoro/pipeline.py:234-242](), [README.md:70-73]()

## Platform-Specific Considerations

### macOS Apple Silicon GPU Acceleration

Enable MPS (Metal Performance Shaders) acceleration:

```bash
PYTORCH_ENABLE_MPS_FALLBACK=1 python your_script.py
```

The pipeline automatically detects MPS availability when this environment variable is set.

**Sources:** [README.md:98-104](), [kokoro/pipeline.py:99-105]()

### Windows espeak-ng Installation

For Windows systems, manual installation of espeak-ng is required for fallback G2P processing. Download the MSI installer from the espeak-ng releases page.

**Sources:** [README.md:89-96]()

### Conda Environment Setup

For dependency management issues, use the provided conda environment:

```yaml
name: kokoro
channels:
  - defaults
dependencies:
  - python==3.9       
  - libstdcxx~=12.4.0
  - pip:
      - kokoro>=0.3.1
      - soundfile
      - misaki[en]
```

**Sources:** [README.md:106-119]()

### Result Processing and Compatibility

The `KPipeline.Result` class provides both modern property access and backward compatibility:

```python
for result in pipeline(text, voice='af_heart'):
    # Modern access
    audio = result.audio
    phonemes = result.phonemes
    graphemes = result.graphemes
    
    # Backward compatible tuple unpacking
    gs, ps, audio = result
    
    # Indexing access
    audio = result[2]
```

**Sources:** [kokoro/pipeline.py:332-359]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/device_examples.py](examples/device_examples.py)
- [examples/export.py](examples/export.py)
- [examples/phoneme_example.py](examples/phoneme_example.py)
- [kokoro/model.py](kokoro/model.py)
- [kokoro/pipeline.py](kokoro/pipeline.py)

</details>



This page documents the Python API for the Kokoro text-to-speech system, providing developers with detailed information on how to interact with Kokoro programmatically. The Python API offers direct access to the full capabilities of the Kokoro TTS system, including language selection, voice management, and audio generation with fine-grained control.

For command-line usage, see [Command Line Interface](#3.2). For web and JavaScript integration, see [JavaScript Integration](#3.3).

## Core Components

The Kokoro Python API is built around two main classes:

**Kokoro Python API Class Architecture**

```mermaid
classDiagram
    class KPipeline {
        +__init__(lang_code, repo_id, model, device)
        +load_voice(voice, delimiter) torch.FloatTensor
        +generate_from_tokens(tokens, voice, speed, model) Generator[Result]
        +__call__(text, voice, speed, split_pattern, model) Generator[Result]
        +g2p: G2P
        +voices: Dict[str, torch.FloatTensor]
        +model: KModel
        +lang_code: str
    }
    
    class KModel {
        +__init__(repo_id, config, model, disable_complex)
        +forward(phonemes, ref_s, speed, return_output) Output|torch.FloatTensor
        +forward_with_tokens(input_ids, ref_s, speed) tuple
        +vocab: Dict[str, int]
        +bert: CustomAlbert
        +predictor: ProsodyPredictor
        +text_encoder: TextEncoder
        +decoder: Decoder
    }
    
    class Result {
        +graphemes: str
        +phonemes: str
        +tokens: Optional[List[MToken]]
        +output: Optional[KModel.Output]
        +text_index: Optional[int]
        +audio: torch.FloatTensor
        +pred_dur: torch.LongTensor
    }
    
    class KModelForONNX {
        +__init__(kmodel: KModel)
        +forward(input_ids, ref_s, speed) tuple
        +kmodel: KModel
    }
    
    KPipeline --> KModel : "self.model"
    KPipeline --> Result : "yields from __call__()"
    KModel --> "KModel.Output" : "returns from forward()"
    KModelForONNX --> KModel : "wraps for export"
```

Sources: [kokoro/pipeline.py:42-443](), [kokoro/model.py:11-151](), [kokoro/pipeline.py:332-359]()

## Basic Usage

### Initialization

To use Kokoro, you first need to create a `KPipeline` instance for your target language:

```python
from kokoro import KPipeline

# Initialize with American English
pipeline = KPipeline(lang_code='a')
```

The `lang_code` parameter specifies which language you want to use. See the [Language Codes](#language-codes) section for details.

Sources: [kokoro/pipeline.py:64-144]()

### Text-to-Speech Generation

Once initialized, you can generate speech by calling the pipeline with text and specifying a voice:

```python
# Generate speech
results = pipeline("Hello world!", voice="af_bella")

# Process results
for result in results:
    # Access the generated audio tensor
    audio = result.audio
    
    # You can save this to a WAV file (24kHz sample rate)
    # or process it further
```

The pipeline automatically handles:
- Text-to-phoneme conversion
- Voice style loading
- Audio generation

Sources: [kokoro/pipeline.py:361-443](), [examples/phoneme_example.py:5-19]()

### Language Codes

Kokoro supports multiple languages through single-character language codes:

| Code | Language             | Full Code | Dependencies                  |
|------|----------------------|-----------|-------------------------------|
| `a`  | American English     | `en-us`   | `misaki[en]`                  |
| `b`  | British English      | `en-gb`   | `misaki[en]`                  |
| `e`  | Spanish              | `es`      | `espeak-ng`                   |
| `f`  | French               | `fr-fr`   | `espeak-ng`                   |
| `h`  | Hindi                | `hi`      | `espeak-ng`                   |
| `i`  | Italian              | `it`      | `espeak-ng`                   |
| `j`  | Japanese             | `ja`      | `misaki[ja]`                  |
| `p`  | Brazilian Portuguese | `pt-br`   | `espeak-ng`                   |
| `z`  | Mandarin Chinese     | `zh`      | `misaki[zh]`                  |

You can use either the single-character code or the full code when initializing the pipeline.

Sources: [kokoro/pipeline.py:11-40]()

## Text-to-Speech Pipeline Flow

The following diagram illustrates how text is processed through the Kokoro pipeline:

**KPipeline Text-to-Speech Processing Flow**

```mermaid
flowchart LR
    Input["text: str"] --> Call["KPipeline.__call__()"]
    
    subgraph "Text Processing"
        Call --> G2P["self.g2p(text)"]
        G2P --> Check{"`lang_code in 'ab'?`"}
        Check -->|"Yes"| EnTokenize["en_tokenize(tokens)"]
        Check -->|"No"| NonEnChunk["sentence/char chunking"]
        EnTokenize --> FilterEn["phonemes filtering"]
        NonEnChunk --> FilterNonEn["phonemes filtering"]
    end
    
    subgraph "Voice Loading" 
        Voice["voice: str"] --> LoadVoice["load_voice(voice)"]
        LoadVoice --> Pack["torch.FloatTensor pack"]
    end
    
    subgraph "Model Inference"
        FilterEn --> Phonemes["phonemes: str"]
        FilterNonEn --> Phonemes
        Pack --> RefS["ref_s: torch.FloatTensor"]
        Phonemes --> Forward["KModel.forward()"]
        RefS --> Forward
        Forward --> AudioTensor["audio: torch.FloatTensor"]
    end
    
    AudioTensor --> ResultObj["Result(graphemes, phonemes, audio)"]
```

Sources: [kokoro/pipeline.py:361-443](), [kokoro/pipeline.py:384-442](), [kokoro/pipeline.py:205-231]()

## Advanced Usage

### Device Selection

You can control which device is used for inference:

```python
# Auto-select (CUDA if available, else CPU)
pipeline = KPipeline(lang_code='a')

# Force CUDA
pipeline = KPipeline(lang_code='a', device='cuda')

# Force CPU
pipeline = KPipeline(lang_code='a', device='cpu')

# Apple MPS (require PYTORCH_ENABLE_MPS_FALLBACK=1)
pipeline = KPipeline(lang_code='a', device='mps')
```

The device selection logic handles availability checking and raises appropriate errors when requested devices are unavailable.

Sources: [kokoro/pipeline.py:94-114](), [examples/device_examples.py:14-22]()

### Model Sharing

To save memory when working with multiple languages, you can reuse the same `KModel` instance:

```python
# Create first pipeline with a model
en_us = KPipeline(lang_code='a')

# Create additional pipelines using the same model
ja = KPipeline(lang_code='j', model=en_us.model)
zh = KPipeline(lang_code='z', model=en_us.model)
```

Sources: [kokoro/pipeline.py:91-114](), [examples/device_examples.py:24-36]()

### Voice Management

Voices can be specified in several ways:

```python
# Single voice
results = pipeline("Hello world!", voice="af_bella")

# Voice mixing (comma-separated)
results = pipeline("Hello world!", voice="af_bella,af_jessica")

# Load from local file
results = pipeline("Hello world!", voice="path/to/voice.pt")
```

The pipeline caches loaded voices to avoid redundant loading.

Sources: [kokoro/pipeline.py:146-177]()

### Speech Speed Control

Control the speed of the generated speech:

```python
# Normal speed
results = pipeline("Hello world!", voice="af_bella", speed=1.0)

# Slower speech
results = pipeline("Hello world!", voice="af_bella", speed=0.8)

# Faster speech
results = pipeline("Hello world!", voice="af_bella", speed=1.2)

# Dynamic speed based on text length
def dynamic_speed(phoneme_length):
    return 1.0 if phoneme_length < 100 else 1.2

results = pipeline("Hello world!", voice="af_bella", speed=dynamic_speed)
```

Sources: [kokoro/pipeline.py:233-242]()

### Working with Phonemes Directly

For precise control over pronunciation, you can work directly with phonemes:

```python
# Generate from raw phonemes
phonemes = "hˌW ɑɹ ju tədˈA? ˌI ɐm dˈuɪŋ ɹˈizənəbli wˈɛl, θˈæŋk ju fɔɹ ˈæskɪŋ"
results = pipeline.generate_from_tokens(
    tokens=phonemes,
    voice="af_bella"
)

# Or use pre-processed tokens
text = "How are you today?"
_, tokens = pipeline.g2p(text)
results = pipeline.generate_from_tokens(
    tokens=tokens,
    voice="af_bella"
)
```

Sources: [kokoro/pipeline.py:244-292](), [examples/phoneme_example.py:21-59]()

### Text Chunking

For long texts, the pipeline automatically splits the input into manageable chunks:

- English text is split at natural boundaries like punctuation
- Non-English text is split at sentence boundaries or by character count
- Ensures no chunk exceeds the model's 510 token limit

You can control text splitting with the `split_pattern` parameter:

```python
# Default: split on newlines
results = pipeline("Line 1\nLine 2", voice="af_bella")

# Custom split pattern (regular expression)
results = pipeline("Part 1 | Part 2", voice="af_bella", split_pattern=r'\s*\|\s*')

# No splitting (process as single chunk if possible)
results = pipeline("Process this as one unit", voice="af_bella", split_pattern=None)
```

Sources: [kokoro/pipeline.py:361-378](), [kokoro/pipeline.py:182-232](), [kokoro/pipeline.py:400-428]()

### Word-Level Timestamps

When generating speech from tokens, you can access word-level timestamps:

```python
text = "How are you today?"
_, tokens = pipeline.g2p(text)
for result in pipeline.generate_from_tokens(tokens=tokens, voice="af_bella"):
    for token in result.tokens:
        if hasattr(token, 'start_ts') and hasattr(token, 'end_ts'):
            print(f"Token: {token.text} ({token.start_ts:.2f}s - {token.end_ts:.2f}s)")
```

Sources: [kokoro/pipeline.py:294-331](), [examples/phoneme_example.py:52-56]()

## The Result Object

Each call to the pipeline yields `Result` objects with the following properties:

| Property      | Description                                       |
|---------------|---------------------------------------------------|
| `graphemes`   | Original text segment                             |
| `phonemes`    | Phonetic representation used for synthesis        |
| `tokens`      | Tokenized text with timestamps (when available)   |
| `audio`       | Generated audio tensor                            |
| `output`      | Full model output (includes duration predictions) |
| `text_index`  | Index of the original text segment                |

The `Result` class also supports backward-compatible iteration, allowing unpacking like:
```python
for graphemes, phonemes, audio in pipeline("Hello", voice="af_bella"):
    # Process as before
```

Sources: [kokoro/pipeline.py:332-359]()

## Complete Code Examples

### Basic Text-to-Speech with Audio Saving

```python
from kokoro import KPipeline
import torch
from scipy.io import wavfile

# Initialize pipeline
pipeline = KPipeline(lang_code='a')

# Generate speech
results = pipeline("Hello, this is a test of the Kokoro TTS system.", voice="af_bella")

# Save the audio to a WAV file
for i, result in enumerate(results):
    if result.audio is not None:
        # Ensure audio is on CPU and convert to numpy
        audio_cpu = result.audio.cpu().numpy()
        
        # Save at 24kHz sample rate
        wavfile.write(f'output_{i}.wav', 24000, audio_cpu)
        print(f"Saved segment {i+1} to output_{i}.wav")
```

### Multilingual Speech Generation

```python
from kokoro import KPipeline, KModel

# Create a shared model instance
model = KModel()

# Create pipelines for different languages using the same model
en = KPipeline(lang_code='a', model=model)
fr = KPipeline(lang_code='f', model=model)
ja = KPipeline(lang_code='j', model=model)

# Generate speech in different languages
for i, (pipeline, text, lang) in enumerate([
    (en, "Hello, how are you?", "english"),
    (fr, "Bonjour, comment allez-vous?", "french"),
    (ja, "こんにちは、お元気ですか？", "japanese")
]):
    results = list(pipeline(text, voice="af_bella"))
    if results and results[0].audio is not None:
        # Process or save the audio
        print(f"Generated {lang} audio: {results[0].audio.shape[0]/24000:.2f} seconds")
```

Sources: [examples/device_examples.py:1-45](), [examples/phoneme_example.py:1-62]()

## Quiet Pipeline (No Audio Generation)

If you only need text-to-phoneme conversion without generating audio:

```python
# Create a "quiet" pipeline with no model
pipeline = KPipeline(lang_code='a', model=False)

# This will yield results with phonemes but no audio
for result in pipeline("Hello world!"):
    print(f"Text: {result.graphemes}")
    print(f"Phonemes: {result.phonemes}")
    # result.audio will be None
```

Sources: [kokoro/pipeline.py:55-63](), [kokoro/pipeline.py:91-93]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro/__main__.py](kokoro/__main__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The Command Line Interface (CLI) provides a convenient way to generate speech from text using the kokoro TTS system directly from the terminal. This interface wraps the core `KPipeline` functionality and outputs audio to WAV files.

For information about the Python API and programmatic usage, see [Python API](#3.1). For details about voice management and available languages, see [Languages and Voices](#4).

## Installation and Entry Point

The CLI is installed automatically when the kokoro package is installed. The entry point is configured in the package build system to create a `kokoro` command that maps to the main CLI function.

```mermaid
graph LR
    Install["pip install kokoro"] --> Script["kokoro command"]
    Script --> Main["kokoro.__main__:main"]
    Main --> Parser["argparse.ArgumentParser"]
    Parser --> Pipeline["KPipeline execution"]
    Pipeline --> Output["WAV file output"]
```

**CLI Entry Point Mapping**
```mermaid
flowchart TD
    PyProject["pyproject.toml"] --> Scripts["[project.scripts]"]
    Scripts --> Entry["kokoro = kokoro.__main__:main"]
    Entry --> MainFunc["main() function"]
    MainFunc --> ArgParse["Argument parsing"]
    ArgParse --> Execution["TTS execution"]
```

*Sources: [pyproject.toml:29-30](), [kokoro/__main__.py:68-145]()*

## Basic Usage

The CLI requires an output file and accepts text input through multiple methods:

```bash
# Direct text input
kokoro --text "Hello world" -o output.wav

# From file
kokoro -i input.txt -o output.wav

# From stdin
echo "Hello world" | kokoro -o output.wav
```

## Command Line Arguments

| Argument | Short | Type | Default | Description |
|----------|-------|------|---------|-------------|
| `--voice` | `-m` | string | `"af_heart"` | Voice identifier to use for synthesis |
| `--language` | `-l` | choice | auto-detect | Language code (a,b,h,e,f,i,p,j,z) |
| `--output-file` | `-o` | Path | *required* | Output WAV file path |
| `--input-file` | `-i` | Path | optional | Input text file |
| `--text` | `-t` | string | optional | Direct text input |
| `--speed` | `-s` | float | `1.0` | Speech speed multiplier |
| `--debug` | | flag | false | Enable debug logging |

*Sources: [kokoro/__main__.py:69-114]()*

## Language Support

The CLI supports nine language codes that correspond to different language models:

```mermaid
graph TD
    LangCodes["Language Codes"] --> A["a - American English"]
    LangCodes --> B["b - British English"]
    LangCodes --> H["h - Hindi"]
    LangCodes --> E["e - Spanish"]
    LangCodes --> F["f - French"]
    LangCodes --> I["i - Italian"]
    LangCodes --> P["p - Brazilian Portuguese"]
    LangCodes --> J["j - Japanese"]
    LangCodes --> Z["z - Mandarin Chinese"]
```

The language can be explicitly specified with `-l` or auto-detected from the voice name's first character.

*Sources: [kokoro/__main__.py:23-33](), [kokoro/__main__.py:119]()*

## Audio Processing Pipeline

The CLI orchestrates the TTS pipeline through a series of function calls that process text and generate audio output:

```mermaid
flowchart TD
    Input["Text Input"] --> GenAudio["generate_audio()"]
    GenAudio --> Pipeline["KPipeline(lang_code)"]
    Pipeline --> Process["pipeline(text, voice, speed)"]
    Process --> Results["Generator[KPipeline.Result]"]
    Results --> SaveAudio["generate_and_save_audio()"]
    SaveAudio --> WaveFile["wave.open()"]
    WaveFile --> AudioBytes["Audio conversion to int16"]
    AudioBytes --> WAVOutput["WAV file output"]
    
    VoiceCheck["Voice validation"] --> GenAudio
    SpeedControl["Speed parameter"] --> Process
    Debug["Debug logging"] --> Results
```

**Audio Generation Functions**
```mermaid
flowchart LR
    GenerateAudio["generate_audio()"] --> KPipelineInit["KPipeline initialization"]
    KPipelineInit --> VoiceWarning["Voice/language validation"]
    VoiceWarning --> Yield["Yield pipeline results"]
    
    GenerateAndSave["generate_and_save_audio()"] --> WaveOpen["wave.open() setup"]
    WaveOpen --> ConfigWAV["WAV configuration<br/>24kHz, 16-bit, mono"]
    ConfigWAV --> IterateResults["Iterate audio results"]
    IterateResults --> WriteFrames["writeframes()"]
```

*Sources: [kokoro/__main__.py:39-66]()*

## Input Methods

The CLI supports three mutually exclusive input methods with specific precedence and validation:

```mermaid
graph TD
    InputCheck["Input validation"] --> TextArg{"-t/--text provided?"}
    TextArg -->|Yes| FileArg{"-i/--input-file provided?"}
    FileArg -->|Yes| Error["Exception: Cannot specify both"]
    FileArg -->|No| UseText["Use text argument"]
    
    TextArg -->|No| FileCheck{"-i/--input-file provided?"}
    FileCheck -->|Yes| ReadFile["file.read_text()"]
    FileCheck -->|No| ReadStdin["sys.stdin.read()"]
    
    ReadFile --> ProcessText["Process text"]
    UseText --> ProcessText
    ReadStdin --> ProcessText
```

The stdin input method provides user feedback and waits for `Ctrl+D` to complete input.

*Sources: [kokoro/__main__.py:121-132]()*

## Output Configuration

The CLI generates WAV files with specific audio parameters and includes validation for file extensions:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Channels | 1 (mono) | Single-channel audio output |
| Sample width | 2 bytes | 16-bit audio resolution |
| Frame rate | 24000 Hz | Sample rate matching TTS model |
| Format | PCM WAV | Standard uncompressed audio |

The audio data is converted from floating-point tensors to 16-bit signed integers before writing to the WAV file.

*Sources: [kokoro/__main__.py:53-66]()*

## Error Handling and Validation

The CLI implements several validation checks and provides informative error messages:

```mermaid
graph TD
    Validation["CLI Validation"] --> InputConflict["Text vs File conflict"]
    Validation --> VoiceLanguage["Voice/language mismatch"]
    Validation --> FileExtension["WAV extension warning"]
    Validation --> DebugLevel["Debug logging level"]
    
    InputConflict --> Exception["Exception raised"]
    VoiceLanguage --> Warning["Logger warning"]
    FileExtension --> Warning
    DebugLevel --> LogLevel["logger.level('DEBUG')"]
```

Voice validation checks if the voice identifier's first character matches the specified language code and issues warnings for mismatches.

*Sources: [kokoro/__main__.py:44-45](), [kokoro/__main__.py:121-122](), [kokoro/__main__.py:136-137]()*

## Integration with Core Components

The CLI serves as a thin wrapper around the core TTS pipeline, delegating the actual speech synthesis to the `KPipeline` class:

```mermaid
flowchart TD
    CLI["kokoro CLI"] --> Import["from kokoro import KPipeline"]
    Import --> Init["KPipeline(lang_code=kokoro_language)"]
    Init --> Call["pipeline(text, voice=voice, speed=speed)"]
    Call --> Results["Generator yields"]
    Results --> AudioExtract["result.audio extraction"]
    AudioExtract --> Conversion["numpy to bytes conversion"]
    Conversion --> WAVWrite["WAV file writing"]
```

The CLI handles the audio format conversion and file I/O while the `KPipeline` manages the TTS processing, phoneme generation, and neural synthesis.

*Sources: [kokoro/__main__.py:42-47](), [kokoro/__main__.py:58-65]()*

---

# Page: JavaScript Integration

# JavaScript Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro.js/README.md](kokoro.js/README.md)
- [kokoro.js/package.json](kokoro.js/package.json)
- [kokoro.js/src/kokoro.js](kokoro.js/src/kokoro.js)

</details>



This page documents the JavaScript integration for Kokoro TTS, which enables you to use the Kokoro text-to-speech capabilities in web browsers and Node.js applications. For information about the Python API, see [Python API](#3.1).

The kokoro-js package allows you to run the full Kokoro TTS system entirely in JavaScript environments, bringing high-quality speech synthesis capabilities to web applications and Node.js projects.

## Overview

```mermaid
graph TD
    subgraph "kokoro-js Package Structure"
        KokoroTTS["KokoroTTS class<br/>from kokoro.js"]
        TextSplitterStream["TextSplitterStream class<br/>from splitter.js"]
        phonemize["phonemize() function<br/>from phonemize.js"]
        getVoiceData["getVoiceData() function<br/>from voices.js"]
        VOICES["VOICES object<br/>from voices.js"]
    end
    
    subgraph "External Dependencies"
        StyleTextToSpeech2Model["StyleTextToSpeech2Model<br/>@huggingface/transformers"]
        AutoTokenizer["AutoTokenizer<br/>@huggingface/transformers"]
        PhonemizerLib["phonemizer npm package"]
    end
    
    subgraph "Build Targets"
        WebBuild["dist/kokoro.web.js<br/>Browser Bundle"]
        NodeESM["dist/kokoro.js<br/>Node.js ESM"]
        NodeCJS["dist/kokoro.cjs<br/>Node.js CommonJS"]
    end
    
    KokoroTTS --> StyleTextToSpeech2Model
    KokoroTTS --> AutoTokenizer
    KokoroTTS --> getVoiceData
    KokoroTTS --> VOICES
    phonemize --> PhonemizerLib
    KokoroTTS --> phonemize
    
    KokoroTTS --> WebBuild
    KokoroTTS --> NodeESM
    KokoroTTS --> NodeCJS
    TextSplitterStream --> WebBuild
    TextSplitterStream --> NodeESM
    TextSplitterStream --> NodeCJS
```

Sources: [kokoro.js/src/kokoro.js:1-162](), [kokoro.js/package.json:4-12](), [kokoro.js/package.json:36-38]()

The kokoro-js library is designed to provide seamless access to Kokoro TTS functionality in JavaScript environments. Key features include:

- 100% client-side text-to-speech generation
- Support for both synchronous and streaming TTS
- Multiple voice options with different characteristics
- Cross-platform compatibility (browsers and Node.js)
- Integration with Hugging Face Transformers.js

## Installation and Setup

You can install the kokoro-js package from NPM:

```bash
npm install kokoro-js
```

For browser-based applications, you can also use CDN services:

```html
<script src="https://cdn.jsdelivr.net/npm/kokoro-js/dist/kokoro.web.js"></script>
```

### Package Structure

The package provides different entry points for web and Node.js environments:

| Environment | Import Format | Entry Point |
|-------------|--------------|-------------|
| Web Browser | ESM | `./dist/kokoro.web.js` |
| Node.js | ESM | `./dist/kokoro.js` |
| Node.js | CommonJS | `./dist/kokoro.cjs` |

Sources: [kokoro.js/package.json:4-12]()

## Core Architecture

```mermaid
classDiagram
    class KokoroTTS {
        +StyleTextToSpeech2Model model
        +PreTrainedTokenizer tokenizer
        +constructor(model, tokenizer)
        +from_pretrained(model_id, options)$ Promise~KokoroTTS~
        +voices VOICES
        +list_voices() void
        +_validate_voice(voice) string
        +generate(text, options) Promise~RawAudio~
        +generate_from_ids(input_ids, options) Promise~RawAudio~
        +stream(text, options) AsyncGenerator
    }
    
    class TextSplitterStream {
        +push(text) void
        +flush() void
        +close() void
    }
    
    class RawAudio {
        +Float32Array data
        +number sample_rate
        +save(filename) void
        +play() void
    }
    
    class VOICES {
        +af_heart object
        +af_bella object
        +am_michael object
        +bf_emma object
        +bm_george object
    }
    
    KokoroTTS --> StyleTextToSpeech2Model : uses
    KokoroTTS --> AutoTokenizer : uses
    KokoroTTS --> VOICES : references
    KokoroTTS --> getVoiceData : calls
    KokoroTTS --> phonemize : calls
    KokoroTTS ..> TextSplitterStream : accepts in stream()
    KokoroTTS --> RawAudio : returns
```

Sources: [kokoro.js/src/kokoro.js:21-162]()

The JavaScript integration centers around two main classes:

1. **KokoroTTS**: The primary class that handles model loading, voice management, and text-to-speech generation.
2. **TextSplitterStream**: A utility class that helps with streaming text-to-speech generation by breaking text into manageable chunks.

The integration relies on Hugging Face's Transformers.js to handle the model loading and inference, allowing the TTS model to run entirely in JavaScript environments.

## Basic Usage

To generate speech with kokoro-js:

```javascript
import { KokoroTTS } from "kokoro-js";

// Load the model
const model_id = "onnx-community/Kokoro-82M-v1.0-ONNX";
const tts = await KokoroTTS.from_pretrained(model_id, {
  dtype: "q8",  // Options: "fp32", "fp16", "q8", "q4", "q4f16"
  device: "wasm",  // Options: "wasm", "webgpu" (browser) or "cpu" (Node.js)
});

// Generate speech
const text = "Welcome to the world of text-to-speech!";
const audio = await tts.generate(text, {
  voice: "af_heart",  // Default voice
  speed: 1.0  // Default speed
});

// Play the audio (browser)
audio.play();

// Or save to a file (Node.js)
audio.save("output.wav");
```

Sources: [kokoro.js/README.md:17-38]()

### Voice Selection and Data Loading

The kokoro-js library provides multiple voices with different characteristics defined in the `VOICES` object. Voice selection and loading follows this process:

```mermaid
flowchart TD
    VoiceRequest["voice parameter<br/>(e.g. 'af_heart')"] --> ValidateVoice["_validate_voice(voice)"]
    ValidateVoice --> CheckVOICES["Check VOICES object<br/>from voices.js"]
    CheckVOICES --> ExtractLanguage["Extract language prefix<br/>(a = American, b = British)"]
    ExtractLanguage --> GetVoiceData["getVoiceData(voice)"]
    GetVoiceData --> LoadStyleData["Load voice style array<br/>(Float32Array)"]
    LoadStyleData --> SelectStyle["Select style based on<br/>input token count"]
    SelectStyle --> CreateStyleTensor["Create Tensor with<br/>STYLE_DIM (256) elements"]
```

You can list all available voices and inspect their metadata:

```javascript
// List voices in a table format
tts.list_voices();

// Access the VOICES object directly
console.log(tts.voices);
```

The voice validation system checks against the `VOICES` object and extracts the language code from the voice name prefix to determine which phonemizer to use.

Sources: [kokoro.js/src/kokoro.js:49-65](), [kokoro.js/src/kokoro.js:4](), [kokoro.js/src/kokoro.js:92-99]()

## Advanced Features

### Streaming Generation

For longer texts or interactive applications, kokoro-js supports streaming generation through the `stream()` method:

```mermaid
flowchart TD
    subgraph "Stream Input Processing"
        InputText["string input or<br/>TextSplitterStream"] --> CheckType["Check input type"]
        CheckType --> CreateSplitter["new TextSplitterStream()"]
        CheckType --> UseSplitter["Use existing splitter"]
        CreateSplitter --> PushChunks["splitter.push(...chunks)"]
        PushChunks --> IterateChunks["for await (sentence of splitter)"]
        UseSplitter --> IterateChunks
    end
    
    subgraph "Per-Chunk Processing"
        IterateChunks --> ValidateVoice["_validate_voice(voice)<br/>Extract language"]
        ValidateVoice --> Phonemize["phonemize(sentence, language)"]
        Phonemize --> Tokenize["tokenizer(phonemes, {truncation: true})"]
        Tokenize --> GenerateFromIds["generate_from_ids(input_ids, options)"]
        GenerateFromIds --> YieldResult["yield {text, phonemes, audio}"]
    end
    
    subgraph "Output Stream"
        YieldResult --> AsyncGenerator["AsyncGenerator<br/>{text: string, phonemes: string, audio: RawAudio}"]
    end
```

The streaming implementation uses an async generator that yields objects containing the original text, generated phonemes, and corresponding audio for each processed chunk.

Sources: [kokoro.js/src/kokoro.js:112-149]()

To use streaming generation:

```javascript
import { KokoroTTS, TextSplitterStream } from "kokoro-js";

const tts = await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX");

// Method 1: Using TextSplitterStream for incremental text
const splitter = new TextSplitterStream();
const stream = tts.stream(splitter);

// Process chunks as they're generated
(async () => {
  for await (const { text, phonemes, audio } of stream) {
    console.log(`Generated audio for: ${text}`);
    console.log(`Phonemes: ${phonemes}`);
    audio.play();  // In browsers
  }
})();

// Add text incrementally (useful for LLM streaming)
splitter.push("This is the first sentence.");
splitter.push("This is the second sentence.");
splitter.close();

// Method 2: Using split_pattern for batch processing
const longText = "First sentence. Second sentence! Third question?";
const stream2 = tts.stream(longText, { 
  voice: "af_heart",
  split_pattern: /[.!?]+\s*/  // Custom sentence splitting
});

for await (const { text, phonemes, audio } of stream2) {
  // Process each sentence separately
}
```

The streaming API provides flexibility for both real-time text processing (using `TextSplitterStream`) and batch processing with custom splitting patterns.

Sources: [kokoro.js/README.md:40-76](), [kokoro.js/src/kokoro.js:126-133]()

### Configuration Options

The KokoroTTS class accepts several configuration options:

#### Model Loading Options

| Option | Description | Values |
|--------|-------------|--------|
| `dtype` | Data type for model weights | "fp32", "fp16", "q8", "q4", "q4f16" |
| `device` | Device to run inference on | "wasm", "webgpu" (browser), "cpu" (Node.js) |
| `progress_callback` | Callback for loading progress | Function |

#### Generation Options

The `generate()` and `stream()` methods accept these options:

| Option | Type | Description | Default | Implementation |
|--------|------|-------------|---------|---------------|
| `voice` | `keyof VOICES` | Voice ID to use | "af_heart" | Used in `getVoiceData(voice)` and `_validate_voice(voice)` |
| `speed` | `number` | Speaking speed multiplier | 1.0 | Passed as `Tensor("float32", [speed], [1])` to model |
| `split_pattern` | `RegExp` | Pattern for text splitting (stream only) | undefined | Used in `text.split(split_pattern)` |

#### Voice Processing Pipeline

```mermaid
flowchart TD
    VoiceId["voice: 'af_heart'"] --> GetVoiceData["getVoiceData(voice)"]
    GetVoiceData --> VoiceArray["Float32Array voice data"]
    TokenCount["input_ids.dims.at(-1) - 2"] --> NumTokens["num_tokens = min(max(count, 0), 509)"]
    NumTokens --> Offset["offset = num_tokens * STYLE_DIM"]
    VoiceArray --> SliceData["data.slice(offset, offset + STYLE_DIM)"]
    SliceData --> StyleTensor["new Tensor('float32', voiceData, [1, STYLE_DIM])"]
    
    Speed["speed: 1.0"] --> SpeedTensor["new Tensor('float32', [speed], [1])"]
    
    StyleTensor --> ModelInputs["model inputs object"]
    SpeedTensor --> ModelInputs
```

Sources: [kokoro.js/src/kokoro.js:10-13](), [kokoro.js/src/kokoro.js:74-82](), [kokoro.js/src/kokoro.js:91-105](), [kokoro.js/src/kokoro.js:126-133]()

## Text Processing and Phonemization

The kokoro-js library includes a sophisticated text processing pipeline that converts input text to phonemes before synthesis:

```mermaid
flowchart TD
    InputText["Input text"] --> ValidateVoice["_validate_voice(voice)"]
    ValidateVoice --> ExtractLanguage["Extract language code<br/>(a = American, b = British)"]
    ExtractLanguage --> PhonemeCall["phonemize(text, language)"]
    
    subgraph "phonemize.js Implementation"
        PhonemeCall --> PhonemizerLib["phonemizer npm package"]
        PhonemizerLib --> PhonemeOutput["Phoneme string"]
    end
    
    PhonemeOutput --> TokenizerCall["tokenizer(phonemes, {truncation: true})"]
    TokenizerCall --> InputIds["input_ids Tensor"]
    InputIds --> ModelGeneration["Model generation"]
```

The phonemization process is language-aware, using the voice prefix to determine the appropriate language variant for text processing.

Sources: [kokoro.js/src/kokoro.js:2](), [kokoro.js/src/kokoro.js:63-64](), [kokoro.js/src/kokoro.js:77-80](), [kokoro.js/package.json:38]()

## Deployment Considerations

### Browser Environment

When deploying in a browser environment:

1. **WebGPU Acceleration**: For modern browsers with WebGPU support, use `device: "webgpu"` for better performance.
2. **Model Size**: Consider using quantized models (e.g., `dtype: "q8"`) for faster loading and reduced memory usage.
3. **CORS Headers**: Ensure proper CORS headers are set if loading models from a different domain.
4. **WASM Paths**: Configure `env.wasmPaths` for custom WASM file locations.

### Node.js Environment

For Node.js applications:

1. **CPU Usage**: Node.js uses the CPU backend, which may be slower than GPU-accelerated options.
2. **File System Access**: Node.js version can save files directly using `audio.save()`.
3. **Memory Management**: Consider memory usage when processing long texts or multiple requests.
4. **Import Format**: Use appropriate import format based on your module system (ESM vs CommonJS).

### Package Configuration

The package provides different builds for different environments through conditional exports:

| Environment | Export Key | File Path | Usage |
|-------------|------------|-----------|-------|
| Node.js ESM | `"node"."import"` | `./dist/kokoro.js` | `import { KokoroTTS } from "kokoro-js"` |
| Node.js CommonJS | `"node"."require"` | `./dist/kokoro.cjs` | `const { KokoroTTS } = require("kokoro-js")` |
| Browser | `"default"` | `./dist/kokoro.js` | Standard ESM import |
| CDN | `"jsdelivr"/"unpkg"` | `./dist/kokoro.web.js` | Browser-optimized bundle |

Sources: [kokoro.js/package.json:5-12](), [kokoro.js/package.json:27-30](), [kokoro.js/package.json:63-64](), [kokoro.js/src/kokoro.js:152-159]()

## Demo Application

```mermaid
graph TD
    subgraph "Demo Application Structure"
        App["React App"] --> TTS["KokoroTTS Instance"]
        App --> UI["User Interface"]
        UI --> InputForm["Text Input Form"]
        UI --> VoiceSelector["Voice Selector"]
        UI --> PlayButton["Play Button"]
        TTS --> ModelLoader["Model Loader"]
        TTS --> AudioOutput["Audio Output"]
    end
    
    subgraph "Dependencies"
        App --> React["React"]
        App --> Vite["Vite"]
        TTS --> TransformersJS["Transformers.js"]
        TTS --> KokoroJS["kokoro-js"]
    end
```

Sources: [kokoro.js/demo/README.md:19-56]()

The Kokoro project includes a demo application built with React and Vite to showcase the capabilities of the kokoro-js library in a browser environment. The demo illustrates:

1. Model loading and initialization
2. Text input and processing
3. Voice selection and audio playback
4. 100% client-side text-to-speech generation

To set up and run the demo:

1. Clone the repository: `git clone https://github.com/hexgrad/kokoro.git`
2. Build the dependencies:
   ```
   cd kokoro/kokoro.js
   npm i
   npm run build
   ```
3. Set up the demo project:
   ```
   cd demo
   npm i
   ```
4. Start the development server: `npm run dev`

The demo application will be available at `http://localhost:5173`.

Sources: [kokoro.js/demo/README.md:26-56]()

## Integration with Other Web Technologies

The kokoro-js library can be integrated with various web technologies:

1. **React/Vue/Angular**: Import and use as a standard NPM package
2. **Plain HTML/JS**: Include via CDN and use the global `KokoroTTS` object
3. **Web Workers**: Offload TTS processing to a background thread
4. **Service Workers**: Enable offline TTS capabilities

When integrating with web frameworks, consider the following:

- Initialize the model early in the application lifecycle
- Handle loading states appropriately
- Cache the model to avoid repeated downloads
- Consider using streaming for long texts to improve responsiveness

Sources: [kokoro.js/package.json:62-64]()

---

# Page: Languages and Voices

# Languages and Voices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/phoneme_example.py](examples/phoneme_example.py)
- [kokoro.js/src/voices.js](kokoro.js/src/voices.js)
- [kokoro/pipeline.py](kokoro/pipeline.py)

</details>



This page documents Kokoro's language support and voice capabilities, explaining how to use different languages and voices across the TTS system, as well as covering language-specific processing and voice management mechanisms.

## Supported Languages

Kokoro supports multiple languages through its language-aware processing pipeline. Each language is identified by a single-character code for efficient reference.

| Code | Language | G2P Module | Required Dependencies |
|------|----------|------------|----------------------|
| `a`  | American English | misaki.en.G2P + EspeakFallback | `pip install misaki[en]` |
| `b`  | British English | misaki.en.G2P + EspeakFallback | `pip install misaki[en]` |
| `e`  | Spanish | espeak.EspeakG2P | espeak-ng |
| `f`  | French | espeak.EspeakG2P | espeak-ng |
| `h`  | Hindi | espeak.EspeakG2P | espeak-ng |
| `i`  | Italian | espeak.EspeakG2P | espeak-ng |
| `p`  | Brazilian Portuguese | espeak.EspeakG2P | espeak-ng |
| `j`  | Japanese | misaki.ja.JAG2P | `pip install misaki[ja]` |
| `z`  | Mandarin Chinese | misaki.zh.ZHG2P | `pip install misaki[zh]` |

Kokoro also provides language code aliases (e.g., `en-us` for `a`, `en-gb` for `b`) for more intuitive usage.

Sources: [kokoro/pipeline.py:11-39]()

### Language Processing System

Each language in Kokoro follows a different path for grapheme-to-phoneme (G2P) conversion, depending on its specific requirements.

```mermaid
graph TD
    Text["Input Text"] --> KPipeline["KPipeline"]
    KPipeline --> LanguageDetect["Language Code Selection"]
    
    subgraph "G2P Processing"
        LanguageDetect --> English["English Processing (a/b)"]
        LanguageDetect --> Japanese["Japanese Processing (j)"]
        LanguageDetect --> Chinese["Chinese Processing (z)"]
        LanguageDetect --> EspeakBased["Espeak-based Languages (e/f/h/i/p)"]
        
        English --> EnG2P["misaki.en.G2P"]
        EnG2P --> Fallback["EspeakFallback (OOD words)"]
        Japanese --> JaG2P["misaki.ja.JAG2P"]
        Chinese --> ZhG2P["misaki.zh.ZHG2P"]
        EspeakBased --> EspeakG2P["espeak.EspeakG2P"]
    end
    
    EnG2P --> Phonemes["Phoneme Sequence"]
    Fallback --> Phonemes
    JaG2P --> Phonemes
    ZhG2P --> Phonemes
    EspeakG2P --> Phonemes
    
    Phonemes --> TextChunking["Text Chunking"]
    TextChunking --> ModelReady["Model-Ready Phoneme Chunks"]
```

Sources: [kokoro/pipeline.py:42-144]()

### Language-Specific Processing

Language processing in Kokoro adapts to the unique characteristics of each language:

1. **English (a/b)**: Uses a specialized tokenization process with fallback to espeak-ng for out-of-dictionary words, and includes advanced text chunking for longer passages
2. **Japanese (j)**: Uses specialized JAG2P processor optimized for Japanese phonology
3. **Chinese (z)**: Uses ZHG2P with optional English callable for mixing languages
4. **Espeak-based languages (e/f/h/i/p)**: Leverage espeak-ng for phonemization with simpler chunking logic

The G2P process converts input text into phoneme sequences that the model understands, handling language-specific pronunciation rules and text normalization.

Sources: [kokoro/pipeline.py:64-144]()

## Voice System

Voices in Kokoro are represented as tensor files (`.pt`) that contain style vectors. These vectors influence the speech characteristics including tone, prosody, and speaking style.

### Voice Storage and Naming Convention

Voices are stored as `.pt` files within the model repository (default: `hexgrad/Kokoro-82M`) under the `voices/` directory. Voice names follow a convention that indicates the language they were designed for:

```
{language_code}{voice_category}_{voice_name}.pt
```

For example:
- `af_heart` - American English (a) female voice named "heart"
- `bf_james` - British English (b) male voice named "james"
- `jf_sakura` - Japanese (j) female voice named "sakura"

### Voice Loading Mechanism

```mermaid
flowchart TD
    subgraph "Voice Loading Flow"
        Request["Voice Request\n(String or Tensor)"]
        Cache["Voice Cache\n(self.voices dict)"]
        
        Request --> IsCached{"In Cache?"}
        IsCached -->|"Yes"| ReturnCached["Return Cached Voice"]
        IsCached -->|"No"| IsTensor{"Is Tensor?"}
        
        IsTensor -->|"Yes"| ReturnDirect["Return Directly"]
        IsTensor -->|"No"| HasComma{"Contains Comma?"}
        
        HasComma -->|"Yes"| SplitVoices["Split Voice Names"]
        HasComma -->|"No"| SingleVoice["Single Voice"]
        
        SplitVoices --> LoadMultiple["Load Multiple Voices"]
        SingleVoice --> LoadSingle["Load Single Voice"]
        
        LoadMultiple --> Average["Average Voice Vectors"]
        LoadSingle --> HFDownload["Download from HF\nif needed"]
        
        HFDownload --> LoadTensor["Load Tensor\nfrom File"]
        Average --> CacheMulti["Cache Result"]
        LoadTensor --> CacheSingle["Cache Result"]
        
        CacheMulti --> ReturnResult["Return Voice Tensor"]
        CacheSingle --> ReturnResult
        ReturnCached --> ReturnResult
        ReturnDirect --> ReturnResult
    end
```

Sources: [kokoro/pipeline.py:146-177]()

The voice loading system provides several key capabilities:

1. **Voice caching**: Once loaded, voices are stored in memory for fast reuse
2. **Custom voice support**: Users can load their own voice tensors directly
3. **Voice blending**: Multiple voices can be averaged together using comma-separated names
4. **Lazy downloading**: Voices are downloaded from Hugging Face Hub on first use

### Voice Language Compatibility

While voices are designed for specific languages, they can be used with other languages. However, this may produce suboptimal results. The system provides warnings when a voice is used with a non-matching language:

```python
if not voice.startswith(self.lang_code):
    v = LANG_CODES.get(voice, voice)
    p = LANG_CODES.get(self.lang_code, self.lang_code)
    logger.warning(f'Language mismatch, loading {v} voice into {p} pipeline.')
```

Sources: [kokoro/pipeline.py:153-156]()

## Using Languages and Voices

### Python API

The primary way to use languages and voices is through the `KPipeline` class:

```python
from kokoro import KPipeline

# Initialize a pipeline for a specific language
pipeline = KPipeline(lang_code='a')  # American English

# Generate speech with a specific voice
results = pipeline(
    text="Hello world!", 
    voice="af_heart",  # American English female voice
    speed=1.0
)

# Process results
for result in results:
    # Access the audio data
    audio_data = result.audio
```

For multiple languages, you would create separate pipeline instances:

```python
# Multiple language pipelines
en_pipeline = KPipeline(lang_code='a')  # American English
ja_pipeline = KPipeline(lang_code='j')  # Japanese
zh_pipeline = KPipeline(lang_code='z')  # Mandarin Chinese

# Generate speech in different languages
en_result = list(en_pipeline("Hello world!", voice="af_heart"))[0]
ja_result = list(ja_pipeline("こんにちは世界", voice="jf_akira"))[0]
zh_result = list(zh_pipeline("你好世界", voice="zf_mei"))[0]
```

Sources: [kokoro/pipeline.py:361-442](), [examples/phoneme_example.py:1-56]()

### Command Line Interface

The command-line interface allows using different languages and voices:

```bash
python -m kokoro \
  --text "Hello world!" \
  --language a \
  --voice af_heart \
  --output-file output.wav
```

The CLI options for language and voice selection are:

- `-l, --language`: Language code (a, b, e, f, h, i, j, p, z)
- `-m, --voice`: Voice identifier (e.g., af_heart, jf_akira)

If no language is specified, it will be inferred from the first character of the voice identifier.

Sources: [kokoro/__main__.py:23-33](), [kokoro/__main__.py:68-144]()

## Voice Management System

```mermaid
graph TD
    subgraph "Voice Management Architecture"
        KPipeline["KPipeline"] --> VoiceCache["Voice Cache Dictionary"]
        KPipeline --> LoadVoice["load_voice()"]
        LoadVoice --> LoadSingleVoice["load_single_voice()"]
        
        LoadSingleVoice --> HFHub["Hugging Face Hub"]
        HFHub --> VoiceFiles["voices/*.pt files"]
        
        LoadSingleVoice --> LocalFile["Local .pt File"]
        
        VoiceFiles --> TorchLoad["torch.load()"]
        LocalFile --> TorchLoad
        
        TorchLoad --> StyleVector["Style Vector Tensor"]
        StyleVector --> VoiceCache
        
        LoadVoice --> BlendVoices["Voice Blending\n(torch.mean())"]
        BlendVoices --> VoiceCache
        
        VoiceCache --> KModel["KModel.forward()"]
    end
```

Sources: [kokoro/pipeline.py:146-177]()

## Advanced Voice Features

### Voice Blending

Kokoro supports blending multiple voices together to create hybrid styles. This is done by averaging the voice vectors:

```python
# Blend two voices together
result = pipeline(
    text="This is a blended voice example.",
    voice="af_heart,af_bella",  # Comma-separated voice names
    speed=1.0
)
```

When multiple voices are specified with commas, the system:
1. Loads each individual voice tensor
2. Computes the mean of all tensors
3. Caches the result for future use

Sources: [kokoro/pipeline.py:167-177]()

### Custom Voices

You can use custom voice files by providing the path to the `.pt` file:

```python
# Use a custom voice file
result = pipeline(
    text="This uses a custom voice file.",
    voice="path/to/custom_voice.pt",
    speed=1.0
)
```

Alternatively, you can provide a pre-loaded voice tensor directly:

```python
# Load voice tensor directly
voice_tensor = torch.load('path/to/voice.pt', weights_only=True)
result = pipeline(
    text="This uses a pre-loaded voice tensor.",
    voice=voice_tensor,
    speed=1.0
)
```

Sources: [kokoro/pipeline.py:167-169](), [README.md:74-79]()

## Language-Voice Interaction

```mermaid
graph TD
    Text["Input Text"] --> Pipeline["KPipeline"]
    Pipeline --> LangProcessor["Language-specific Processor"]
    LangProcessor --> Phonemes["Phoneme Sequence"]
    
    Voice["Voice Selection\n(from user)"] --> VoiceLoader["Voice Loader"]
    VoiceLoader --> StyleVector["Style Vector"]
    
    Phonemes --> KModel["KModel"]
    StyleVector --> KModel
    
    KModel --> Audio["Generated Audio"]
    
    subgraph "Language-Voice Compatibility Check"
        Voice ---> LangCheck{"Language Match?"}
        Pipeline ---> LangCheck
        LangCheck -->|"No Match"| Warning["Warning: Language Mismatch"]
    end
```

Sources: [kokoro/pipeline.py:153-156](), [kokoro/__main__.py:44-45]()

## Phoneme-Level Control

For advanced users, Kokoro allows direct phoneme input for precise pronunciation control:

```python
# Direct phoneme input
phonemes = "hˌW ɑɹ ju tədˈA? ˌI ɐm dˈuɪŋ ɹˈizənəbli wˈɛl, θˈæŋk ju fɔɹ ˈæskɪŋ"
results = pipeline.generate_from_tokens(
    tokens=phonemes,
    voice="af_bella",
    speed=1.0
)
```

This allows completely bypassing the language-specific G2P process when precise phonetic control is needed.

Sources: [examples/phoneme_example.py:25-37]()

## Pronunciation Customization

For special pronunciations in English, you can use a phoneme override syntax:

```python
text = '''
[Kokoro](/kˈOkəɹO/) is an open-weight TTS model with 82 million parameters.
'''
```

This syntax allows specifying custom pronunciations for specific words or phrases, which is useful for proper nouns, technical terms, or words with ambiguous pronunciations.

Sources: [README.md:17-19]()

## Dependencies for Language Support

Different languages require different dependencies:

| Language | Required Dependencies |
|----------|----------------------|
| English (a/b) | `pip install misaki[en]` |
| Japanese (j) | `pip install misaki[ja]` |
| Chinese (z) | `pip install misaki[zh]` |
| All others | Install `espeak-ng` system package |

The espeak-ng installation varies by platform:
- Linux: `apt-get install espeak-ng`
- macOS: `brew install espeak-ng`
- Windows: Download and install from GitHub releases

Sources: [README.md:32-48](), [README.md:89-96]()

---

# Page: Text Processing

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/phoneme_example.py](examples/phoneme_example.py)
- [kokoro.js/src/splitter.js](kokoro.js/src/splitter.js)
- [kokoro.js/tests/splitting.test.js](kokoro.js/tests/splitting.test.js)
- [kokoro/pipeline.py](kokoro/pipeline.py)

</details>



This document covers how kokoro processes input text before synthesis, including grapheme-to-phoneme (G2P) conversion, text chunking, and language-specific handling. Text processing is the first stage in the TTS pipeline that transforms raw text into phonemes suitable for neural synthesis.

For information about voice management and neural synthesis, see [Core Components](#2.1). For language and voice configuration, see [Languages and Voices](#4).

## G2P Conversion and Language Support

Kokoro supports multiple languages through different G2P backends, each optimized for specific language families. The `KPipeline` class in [kokoro/pipeline.py]() serves as the primary interface for language-aware text processing.

### Language Code Mapping

```mermaid
graph TD
    subgraph "Language Aliases"
        ENUS["en-us"] --> A["a"]
        ENGB["en-gb"] --> B["b"]
        ES["es"] --> E["e"]
        FRFR["fr-fr"] --> F["f"]
        HI["hi"] --> H["h"]
        IT["it"] --> I["i"]
        PTBR["pt-br"] --> P["p"]
        JA["ja"] --> J["j"]
        ZH["zh"] --> Z["z"]
    end
    
    subgraph "G2P Backends"
        A --> MISEN["misaki.en.G2P"]
        B --> MISEN
        E --> ESP["espeak.EspeakG2P"]
        F --> ESP
        H --> ESP
        I --> ESP
        P --> ESP
        J --> MISJA["misaki.ja.JAG2P"]
        Z --> MISZH["misaki.zh.ZHG2P"]
    end
    
    subgraph "Fallback Support"
        MISEN --> ESPFB["espeak.EspeakFallback"]
        ESP --> NONE["No Fallback"]
        MISJA --> NONE
        MISZH --> ENEN["en.G2P (for mixed text)"]
    end
```

**Sources:** [kokoro/pipeline.py:11-40]()

### G2P Backend Selection

The pipeline automatically selects the appropriate G2P backend based on language code:

| Language Code | Backend | Fallback | Package Requirement |
|---------------|---------|----------|-------------------|
| `a`, `b` | `misaki.en.G2P` | `espeak.EspeakFallback` | `misaki[en]` |
| `j` | `misaki.ja.JAG2P` | None | `misaki[ja]` |
| `z` | `misaki.zh.ZHG2P` | `en.G2P` for mixed text | `misaki[zh]` |
| `e`, `f`, `h`, `i`, `p` | `espeak.EspeakG2P` | None | `espeak-ng` |

**Sources:** [kokoro/pipeline.py:116-144]()

## Text Chunking and Segmentation

### English Text Processing

English text undergoes sophisticated chunking to handle long inputs while preserving sentence boundaries. The `en_tokenize` method implements a waterfall chunking strategy:

```mermaid
flowchart TD
    INPUT["Input Text"] --> G2P["G2P Conversion"]
    G2P --> TOKENS["List[en.MToken]"]
    TOKENS --> CHECK{"Phoneme Length > 510?"}
    
    CHECK -->|No| SINGLE["Single Chunk"]
    CHECK -->|Yes| WATERFALL["Waterfall Chunking"]
    
    subgraph "Waterfall Strategy"
        WATERFALL --> PRI["Primary: !.?…"]
        PRI --> SEC["Secondary: :;"]
        SEC --> TER["Tertiary: ,—"]
        TER --> BUMP["Bumps: ) \""]
    end
    
    SINGLE --> OUTPUT["Text + Phonemes + Tokens"]
    BUMP --> MULTI["Multiple Chunks"]
    MULTI --> OUTPUT
```

**Sources:** [kokoro/pipeline.py:184-231]()

### Non-English Text Processing

Non-English languages use a simpler sentence-based chunking approach with a 400-character target chunk size:

```mermaid
flowchart TD
    NONENG["Non-English Text"] --> SPLIT["Split on [.!?]+"]
    SPLIT --> ACCUM["Accumulate Sentences"]
    ACCUM --> SIZE{"Chunk Size > 400?"}
    
    SIZE -->|No| CONTINUE["Add to Current Chunk"]
    SIZE -->|Yes| EMIT["Emit Chunk"]
    EMIT --> NEWCHUNK["Start New Chunk"]
    NEWCHUNK --> CONTINUE
    CONTINUE --> ACCUM
    
    SPLIT --> FALLBACK{"No Sentence Boundaries?"}
    FALLBACK -->|Yes| CHAR["Character-based Chunking"]
    CHAR --> G2P_PROC["G2P Processing"]
    EMIT --> G2P_PROC
    G2P_PROC --> VALIDATE{"Phonemes > 510?"}
    VALIDATE -->|Yes| TRUNCATE["Truncate to 510"]
    VALIDATE -->|No| RESULT["Chunk Result"]
    TRUNCATE --> RESULT
```

**Sources:** [kokoro/pipeline.py:398-442]()

### JavaScript Text Splitting

The JavaScript implementation provides sophisticated sentence boundary detection through `TextSplitterStream`:

```mermaid
graph TD
    subgraph "TextSplitterStream Processing"
        BUFFER["Text Buffer"] --> SCAN["Character Scanning"]
        SCAN --> TERM{"Sentence Terminator?"}
        
        TERM -->|Yes| STACK{"Nesting Stack Empty?"}
        STACK -->|No| CONT["Continue Scanning"]
        STACK -->|Yes| BOUNDARY["Boundary Detection"]
        
        BOUNDARY --> ABBREV["Abbreviation Check"]
        ABBREV --> URL["URL/Email Protection"]
        URL --> LOOKAHEAD["Lowercase Lookahead"]
        LOOKAHEAD --> EMIT["Emit Sentence"]
        
        TERM -->|No| NEST["Update Nesting Stack"]
        NEST --> CONT
        CONT --> SCAN
    end
    
    subgraph "Special Handling"
        QUOTES["Quote Tracking"]
        PARENS["Parentheses Tracking"]
        INITIALS["Middle Initials"]
        NUMBERS["Numbered Lists"]
    end
    
    NEST --> QUOTES
    NEST --> PARENS
    ABBREV --> INITIALS
    BOUNDARY --> NUMBERS
```

**Sources:** [kokoro.js/src/splitter.js:107-289]()

## Language-Specific Processing

### English Processing Pipeline

```mermaid
flowchart LR
    subgraph "English (a, b)"
        TEXT_EN["Raw Text"] --> G2P_EN["misaki.en.G2P"]
        G2P_EN --> TOKENS_EN["MToken List"]
        TOKENS_EN --> CHUNK_EN["en_tokenize"]
        CHUNK_EN --> TS["Timestamp Joining"]
        TS --> RESULT_EN["Result with Timestamps"]
    end
    
    subgraph "Token Structure"
        MTOKEN["MToken"] --> MTEXT["text: str"]
        MTOKEN --> MPHONE["phonemes: str"]
        MTOKEN --> MWHITE["whitespace: str"]
        MTOKEN --> MSTART["start_ts: float"]
        MTOKEN --> MEND["end_ts: float"]
    end
```

**Sources:** [kokoro/pipeline.py:384-396](), [kokoro/pipeline.py:294-331]()

### Multi-Language Processing

```mermaid
graph TD
    subgraph "KPipeline.__call__"
        LANG_CHECK{"self.lang_code in 'ab'?"}
        LANG_CHECK -->|Yes| EN_PATH["English Processing"]
        LANG_CHECK -->|No| OTHER_PATH["Non-English Processing"]
        
        EN_PATH --> EN_G2P["self.g2p(text)"]
        EN_G2P --> EN_TOKENS["MToken Processing"]
        EN_TOKENS --> EN_CHUNK["en_tokenize"]
        
        OTHER_PATH --> SENT_SPLIT["Sentence Splitting"]
        SENT_SPLIT --> CHUNK_400["400-char Chunking"]
        CHUNK_400 --> OTHER_G2P["self.g2p(chunk)"]
        OTHER_G2P --> BASIC_RESULT["Basic Result"]
    end
```

**Sources:** [kokoro/pipeline.py:383-442]()

## Direct Phoneme Input

Kokoro supports direct phoneme input through the `generate_from_tokens` method, bypassing G2P conversion:

### Phoneme Input Methods

```mermaid
graph TD
    subgraph "generate_from_tokens Input Types"
        INPUT_CHECK{"isinstance(tokens, str)?"}
        INPUT_CHECK -->|Yes| PHONEME_STR["Raw Phoneme String"]
        INPUT_CHECK -->|No| TOKEN_LIST["List[en.MToken]"]
        
        PHONEME_STR --> LEN_CHECK{"len > 510?"}
        LEN_CHECK -->|Yes| ERROR["ValueError"]
        LEN_CHECK -->|No| DIRECT_INFER["Direct Inference"]
        
        TOKEN_LIST --> EN_TOKENIZE["en_tokenize Processing"]
        EN_TOKENIZE --> BATCH_INFER["Batch Inference"]
    end
    
    subgraph "Model Interface"
        DIRECT_INFER --> KMODEL_INFER["KPipeline.infer"]
        BATCH_INFER --> KMODEL_INFER
        KMODEL_INFER --> AUDIO_OUT["Audio Output"]
    end
```

**Sources:** [kokoro/pipeline.py:244-292](), [examples/phoneme_example.py:25-38]()

### Phoneme String Format

Direct phoneme input expects IPA phonemes with space separation:

```
"hˌW ɑɹ ju tədˈA? ˌI ɐm dˈuɪŋ ɹˈizənəbli wˈɛl, θˈæŋk ju fɔɹ ˈæskɪŋ"
```

**Sources:** [examples/phoneme_example.py:27]()

## JavaScript Text Processing

The JavaScript implementation provides browser-compatible text processing with streaming support:

### TextSplitterStream Architecture

```mermaid
classDiagram
    class TextSplitterStream {
        -_buffer: string
        -_sentences: string[]
        -_resolver: Function
        -_closed: boolean
        +push(...texts)
        +close()
        +flush()
        +_process()
        +[Symbol.asyncIterator]()
        +[Symbol.iterator]()
    }
    
    class SplitterFunctions {
        +split(text): string[]
        +isSentenceTerminator(c, includeNewlines)
        +isTrailingChar(c)
        +isAbbreviation(token)
        +updateStack(c, stack, i, buffer)
    }
    
    TextSplitterStream --> SplitterFunctions
```

**Sources:** [kokoro.js/src/splitter.js:109-333]()

### Abbreviation and Special Case Handling

The JavaScript splitter includes comprehensive abbreviation detection and special case handling:

| Category | Examples | Handling |
|----------|----------|----------|
| Titles | `dr`, `mrs`, `prof` | No split after period |
| Initials | `J.R.R.`, `U.S.A.` | No split within sequence |
| URLs | `https://example.com` | No split on internal periods |
| Emails | `user@domain.com` | No split on periods |
| Currency | `$4.99` | No split on decimal point |

**Sources:** [kokoro.js/src/splitter.js:40-50](), [kokoro.js/tests/splitting.test.js:91-238]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro/__main__.py](kokoro/__main__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides comprehensive information on deploying the Kokoro TTS system in various environments. It covers deployment options, hardware considerations, optimization techniques, and best practices for production usage. For specific information about exporting the model to ONNX format, see the detailed guide in [ONNX Export](#5.1).

## Deployment Requirements

Before deploying Kokoro, ensure your environment meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Python Version | >=3.10, <3.13 |
| Key Dependencies | huggingface_hub, loguru, misaki[en]>=0.9.4, numpy, torch, transformers |
| Optional Hardware | CUDA-capable GPU (for acceleration) |
| Disk Space | ~300MB for base model |

Sources: [pyproject.toml:19-27]()

## Deployment Architecture

Kokoro supports multiple deployment options to accommodate different use cases, from simple command-line usage to integration in web applications.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        direction TB
        CLI["Command Line Interface<br/>kokoro command"]
        PythonAPI["Python API<br/>KPipeline, KModel"]
        JS["JavaScript Integration<br/>kokoro.js"]
        ONNX["ONNX Deployment<br/>KModelForONNX"]
    end

    subgraph "Runtime Environments"
        direction TB
        Shell["Terminal Environment"]
        PyApps["Python Applications"]
        Web["Web Browsers"]
        NodeJS["Node.js Applications"]
        Prod["Production Services"]
    end

    CLI --> Shell
    PythonAPI --> PyApps
    JS --> Web
    JS --> NodeJS
    ONNX --> Prod
    PythonAPI --> Prod
```

Sources: [kokoro/model.py:11-21](), [pyproject.toml:29-30]()

## Device Selection

Kokoro can run on both CPU and GPU (CUDA) devices. Device selection significantly impacts performance and should be considered based on your deployment environment.

```mermaid
flowchart LR
    Start["Deployment<br/>KPipeline Initialization"] --> DeviceCheck{"Device<br/>Selection"}
    DeviceCheck -->|"device='cuda'"| CUDA["GPU Acceleration<br/>Faster Inference"]
    DeviceCheck -->|"device='cpu'"| CPU["CPU Processing<br/>Wider Compatibility"]
    DeviceCheck -->|"device=None"| Auto["Automatic Selection<br/>Uses CUDA if available"]
    
    CUDA --> Deploy["Deployed<br/>KPipeline Instance"]
    CPU --> Deploy
    Auto --> Deploy
```

### Performance Considerations

The device selection has significant impact on synthesis performance:

| Device | Relative Performance | Best For |
|--------|---------------------|----------|
| CUDA (GPU) | 5-10x faster | High-volume production, real-time applications |
| CPU | Baseline | Development, environments without GPU |
| Automatic | Depends on hardware | General purpose deployment |

Sources: [examples/device_examples.py:14-22]()

## Deployment Options

### Command Line Deployment

The simplest deployment option is through the command line interface, which is automatically installed as the `kokoro` command when the package is installed:

```
$ kokoro --text "Hello world" --voice "af_bella" --output "hello.wav"
```

The CLI provides a straightforward way to generate speech without writing code and is suitable for script integration.

Sources: [pyproject.toml:29-30]()

### Python Application Integration

For integration into Python applications, use the `KPipeline` class which provides the complete TTS pipeline:

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant KP as "KPipeline"
    participant KM as "KModel"
    participant Voice as "Voice Loader"
    participant Audio as "Audio Output"
    
    App->>KP: "Initialize(lang_code, device)"
    KP->>KM: "Load model"
    App->>KP: "Call with text and voice"
    KP->>Voice: "Load voice"
    KP->>KM: "Generate audio"
    KM-->>KP: "Return waveform"
    KP-->>App: "Return audio data"
    App->>Audio: "Play or save audio"
```

#### Model Sharing

For applications that need to support multiple languages or pipelines, you can optimize memory usage by sharing the KModel instance across multiple KPipeline instances:

```python
# First pipeline initializes the model
en_pipeline = KPipeline(lang_code='a')
# Second pipeline reuses the model
jp_pipeline = KPipeline(lang_code='j', model=en_pipeline.model)
```

This approach reduces memory usage and initialization time when working with multiple language pipelines.

Sources: [examples/device_examples.py:24-36](), [kokoro/model.py:11-21]()

### JavaScript/Web Deployment

Kokoro provides JavaScript bindings through `kokoro.js`, enabling TTS functionality in web browsers and Node.js applications. This deployment option is ideal for web-based interfaces and JavaScript applications requiring speech synthesis.

The JavaScript API communicates with the Python backend, so both components must be properly deployed.

Sources: Based on system architecture diagrams

### ONNX Deployment for Production

For optimized production deployment, Kokoro supports export to ONNX format. ONNX (Open Neural Network Exchange) provides improved inference performance and broader platform compatibility.

```mermaid
flowchart TD
    KModel["KModel<br/>Pytorch Implementation"] --> KModelForONNX["KModelForONNX<br/>ONNX Export Wrapper"]
    KModelForONNX --> Export["export_onnx()<br/>ONNX Conversion"]
    Export --> ONNXModel["kokoro.onnx<br/>Optimized Model"]
    ONNXModel --> ONNXRuntime["ONNX Runtime<br/>Inference Engine"]
    ONNXRuntime --> Production["Production Deployment"]
```

Key benefits of ONNX deployment:
- Improved inference performance
- Platform independence
- Optimized for production environments
- Reduced dependencies

For detailed instructions on ONNX export, refer to [ONNX Export](#5.1).

Sources: [examples/export.py:11-39](), [kokoro/model.py:139-151]()

## Deployment Best Practices

### Resource Optimization

1. **Model Sharing**: When deploying multiple pipelines (e.g., for different languages), share the `KModel` instance to reduce memory usage.
   
2. **Device Selection**: Use `device='cuda'` when a GPU is available for maximum performance, especially for production deployments.

3. **Batch Processing**: For high-volume applications, batch process TTS requests rather than generating them individually.

### Production Considerations

1. **Model Preloading**: Initialize the KModel at application startup to avoid initialization delays during request processing.

2. **Error Handling**: Implement robust error handling around TTS generation, especially for user-provided text that may contain unexpected characters.

3. **Resource Monitoring**: Monitor GPU/CPU usage when deploying on shared infrastructure, as TTS models can be resource-intensive.

4. **ONNX Optimization**: For performance-critical deployments, use the ONNX export functionality to optimize inference speed.

Sources: [examples/device_examples.py:14-37](), [examples/export.py:11-39]()

## Deployment Examples

### Basic CPU Deployment

```python
from kokoro import KPipeline

# Initialize pipeline on CPU
pipeline = KPipeline(lang_code='a', device='cpu')

# Generate audio
for gs, ps, audio in pipeline("Hello world", voice="af_bella"):
    # Process or save audio
    pass
```

### GPU-Accelerated Deployment

```python
from kokoro import KPipeline

# Initialize pipeline on GPU
pipeline = KPipeline(lang_code='a', device='cuda')

# Generate audio
for gs, ps, audio in pipeline("Hello world", voice="af_bella"):
    # Process or save audio
    pass
```

### Multi-Language Deployment with Shared Model

```python
from kokoro import KPipeline

# Initialize primary pipeline
en_pipeline = KPipeline(lang_code='a')

# Create additional pipelines sharing the same model
jp_pipeline = KPipeline(lang_code='j', model=en_pipeline.model)
zh_pipeline = KPipeline(lang_code='z', model=en_pipeline.model)

# Generate audio in different languages using the same model
for gs, ps, audio in en_pipeline("Hello world", voice="af_bella"):
    # Process English audio
    pass

for gs, ps, audio in jp_pipeline("こんにちは世界", voice="jf_sakura"):
    # Process Japanese audio
    pass
```

Sources: [examples/device_examples.py:8-45](), [kokoro/model.py:11-138]()

---

# Page: Build and Packaging

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro.js/package-lock.json](kokoro.js/package-lock.json)
- [kokoro.js/package.json](kokoro.js/package.json)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document covers the build and packaging systems for the kokoro text-to-speech library, which maintains dual Python and JavaScript implementations. It details the build configuration, dependency management, and distribution strategies for both ecosystems. For information about deployment environments and production setup, see [Deployment](#5). For ONNX model export processes, see [ONNX Export](#5.2).

## Python Package Build System

The Python package uses a modern build system configured through `pyproject.toml`. The package is built using `hatchling` as the build backend and manages dependencies through the `uv` package manager.

### Build Configuration

The Python build system is configured in [pyproject.toml:1-39]() with the following key components:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Build Backend | `hatchling.build` | Modern Python build system |
| Package Name | `kokoro` | PyPI package identifier |
| Version | `0.9.4` | Current package version |
| Python Support | `>=3.10, <3.13` | Compatible Python versions |
| Entry Point | `kokoro.__main__:main` | CLI command interface |

The build configuration specifies that only the `kokoro` package directory should be included in wheels [pyproject.toml:32-34](), ensuring clean distribution packages.

### Python Dependencies

Core dependencies are defined in [pyproject.toml:20-27]():

**Python Dependency Graph**
```mermaid
graph TD
    KOKORO["kokoro package"] --> HF["huggingface_hub"]
    KOKORO --> LOGURU["loguru"]
    KOKORO --> MISAKI["misaki[en]>=0.9.4"]
    KOKORO --> NUMPY["numpy"]
    KOKORO --> TORCH["torch"]
    KOKORO --> TRANSFORMERS["transformers"]
    
    HF --> MODELS["Model loading from HF Hub"]
    LOGURU --> LOGGING["Structured logging"]
    MISAKI --> G2P["Grapheme-to-phoneme conversion"]
    NUMPY --> ARRAYS["Numerical computation"]
    TORCH --> ML["Neural network inference"]
    TRANSFORMERS --> NLP["Text processing models"]
```

Sources: [pyproject.toml:20-27]()

## JavaScript Package Build System

The JavaScript package uses `rollup` for bundling and supports multiple output formats for different environments. The build system is configured to produce both ES modules and CommonJS builds.

### Build Configuration

The JavaScript build is managed through [kokoro.js/package.json:1-65]() with multi-format exports:

| Export Target | Path | Purpose |
|---------------|------|---------|
| TypeScript Types | `./types/kokoro.d.ts` | Type definitions |
| Node.js ESM | `./dist/kokoro.js` | ES module for Node.js |
| Node.js CJS | `./dist/kokoro.cjs` | CommonJS for Node.js |
| Browser | `./dist/kokoro.web.js` | Browser-optimized bundle |

The build script [kokoro.js/package.json:14]() performs a complete rebuild: `rm -rf dist types && rollup -c && tsc && cp ../LICENSE LICENSE`.

### JavaScript Dependencies

The JavaScript package has a minimal runtime dependency footprint:

**JavaScript Dependency Graph**
```mermaid
graph TD
    KOKOROJS["kokoro-js package"] --> TRANSFORMERS["@huggingface/transformers ^3.5.1"]
    KOKOROJS --> PHONEMIZER["phonemizer ^1.2.1"]
    
    TRANSFORMERS --> ONNX["ONNX runtime integration"]
    TRANSFORMERS --> JINJA["Template processing"]
    PHONEMIZER --> G2P_JS["G2P processing for JS"]
    
    DEV_DEPS["Development Dependencies"] --> ROLLUP["rollup ^4.30.1"]
    DEV_DEPS --> TERSER["@rollup/plugin-terser ^0.4.4"]
    DEV_DEPS --> TYPESCRIPT["typescript ^5.7.3"]
    DEV_DEPS --> VITEST["vitest ^3.1.2"]
```

Sources: [kokoro.js/package.json:36-46]()

## Build Workflow Architecture

The build system supports both local development and CI/CD workflows:

**Build Pipeline Flow**
```mermaid
flowchart TD
    SOURCE["Source Code"] --> PY_BUILD["Python Build Pipeline"]
    SOURCE --> JS_BUILD["JavaScript Build Pipeline"]
    
    subgraph "Python Build Pipeline"
        PYPROJECT["pyproject.toml"] --> HATCH["hatchling build"]
        UV_LOCK["uv.lock"] --> HATCH
        HATCH --> WHEEL["Python Wheel (.whl)"]
        HATCH --> SDIST["Source Distribution (.tar.gz)"]
    end
    
    subgraph "JavaScript Build Pipeline"
        PACKAGE_JSON["package.json"] --> ROLLUP_BUILD["rollup -c"]
        PACKAGE_LOCK["package-lock.json"] --> ROLLUP_BUILD
        ROLLUP_BUILD --> ESM["kokoro.js (ESM)"]
        ROLLUP_BUILD --> CJS["kokoro.cjs (CommonJS)"]
        ROLLUP_BUILD --> WEB["kokoro.web.js (Browser)"]
        TSC["tsc (TypeScript)"] --> TYPES["kokoro.d.ts"]
    end
    
    WHEEL --> PYPI["PyPI Distribution"]
    SDIST --> PYPI
    ESM --> NPM["NPM Distribution"]
    CJS --> NPM
    WEB --> NPM
    TYPES --> NPM
```

Sources: [pyproject.toml:1-39](), [kokoro.js/package.json:14]()

## Multi-Platform Distribution Strategy

The kokoro library implements a dual-distribution strategy to serve both Python and JavaScript ecosystems:

**Distribution Architecture**
```mermaid
graph TD
    subgraph "Python Ecosystem"
        PY_PKG["kokoro Python Package"] --> PYPI_DIST["PyPI: kokoro>=0.9.4"]
        CLI_ENTRY["CLI Entry Point"] --> PYPI_DIST
        PY_API["Python API Classes"] --> PYPI_DIST
    end
    
    subgraph "JavaScript Ecosystem"
        JS_PKG["kokoro-js Package"] --> NPM_DIST["NPM: kokoro-js@1.2.1"]
        BROWSER_BUNDLE["Browser Bundle"] --> CDN["JSDelivr/UNPKG CDN"]
        NODE_BUNDLE["Node.js Bundle"] --> NPM_DIST
        TS_TYPES["TypeScript Types"] --> NPM_DIST
    end
    
    subgraph "Distribution Channels"
        PYPI_DIST --> PIP_INSTALL["pip install kokoro"]
        NPM_DIST --> NPM_INSTALL["npm install kokoro-js"]
        CDN --> SCRIPT_TAG["<script> tag inclusion"]
    end
```

### Package Metadata Alignment

Both packages maintain consistent metadata for unified branding:

| Metadata Field | Python Value | JavaScript Value |
|----------------|--------------|------------------|
| Author | `hexgrad <hello@hexgrad.com>` | `hexgrad <hello@hexgrad.com>` |
| License | `Apache-2.0` | `Apache-2.0` |
| Homepage | `github.com/hexgrad/kokoro` | `github.com/hexgrad/kokoro` |
| Keywords | TTS, text-to-speech | kokoro, tts, text-to-speech |

Sources: [pyproject.toml:10-38](), [kokoro.js/package.json:23-59]()

## Dependency Management

### Python Dependency Resolution

The Python package uses `uv` for fast dependency resolution and lock file management. The `uv.lock` file maintains exact versions for reproducible builds across environments.

### JavaScript Dependency Resolution

The JavaScript package uses npm's standard resolution with [kokoro.js/package-lock.json:1-2631]() providing cryptographic integrity verification and exact version pinning for the entire dependency tree.

### Cross-Platform Considerations

The build system handles platform-specific dependencies:

**Platform-Specific Dependencies**
```mermaid
graph TD
    SHARED_CORE["Shared TTS Logic"] --> PY_IMPL["Python Implementation"]
    SHARED_CORE --> JS_IMPL["JavaScript Implementation"]
    
    PY_IMPL --> TORCH_DEP["torch (CPU/GPU variants)"]
    PY_IMPL --> MISAKI_DEP["misaki[en] (G2P)"]
    
    JS_IMPL --> ONNX_WEB["onnxruntime-web"]
    JS_IMPL --> ONNX_NODE["onnxruntime-node"]
    JS_IMPL --> PHONEMIZER_JS["phonemizer (JS G2P)"]
    
    TORCH_DEP --> PY_INFERENCE["PyTorch-based inference"]
    ONNX_WEB --> BROWSER_INFERENCE["Browser ONNX inference"]
    ONNX_NODE --> NODE_INFERENCE["Node.js ONNX inference"]
```

Sources: [pyproject.toml:20-27](), [kokoro.js/package.json:36-38](), [kokoro.js/package-lock.json:468-478]()

## Build Automation

### Python Build Commands

The Python package can be built using standard Python packaging tools:

```bash
# Build wheel and source distribution
python -m build

# Install in development mode
pip install -e .

# Using uv (faster)
uv pip install -e .
```

### JavaScript Build Commands

The JavaScript package provides several build commands [kokoro.js/package.json:13-16]():

| Command | Purpose |
|---------|---------|
| `npm run build` | Full production build with cleanup |
| `npm run format` | Code formatting with prettier |
| `npm run test` | Run test suite with vitest |

The build process generates multiple output formats to support different JavaScript environments and import systems.

Sources: [kokoro.js/package.json:13-16]()

---

# Page: ONNX Export

# ONNX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/export.py](examples/export.py)
- [kokoro/custom_stft.py](kokoro/custom_stft.py)
- [kokoro/model.py](kokoro/model.py)

</details>



This page covers the export of kokoro TTS models to ONNX format for deployment in production environments. The ONNX export functionality enables deployment of kokoro models in environments where PyTorch is not available or where optimized inference is required.

For general deployment strategies, see [Deployment](#5). For build and packaging information, see [Build and Packaging](#5.1).

## Overview

The kokoro ONNX export system consists of three main components: a simplified model wrapper (`KModelForONNX`), ONNX-compatible audio processing components (`CustomSTFT`), and export utilities. The export process creates a single ONNX model file that can perform text-to-speech synthesis using standard ONNX runtime environments.

### ONNX Export Architecture

```mermaid
graph TB
    subgraph "PyTorch Model"
        KM["KModel"]
        BERT["CustomAlbert"]
        PRED["ProsodyPredictor"] 
        TENC["TextEncoder"]
        DEC["Decoder"]
        ISTFT["istftnet"]
    end
    
    subgraph "ONNX Compatibility Layer"
        KONNX["KModelForONNX"]
        CSTFT["CustomSTFT"]
    end
    
    subgraph "Export Process"
        TEXPORT["torch.onnx.export()"]
        VALID["onnx.checker.check_model()"]
        ONNXFILE["kokoro.onnx"]
    end
    
    subgraph "Runtime"
        ORT["ONNXRuntime"]
        INFER["Inference Session"]
    end
    
    KM --> KONNX
    ISTFT --> CSTFT
    KONNX --> TEXPORT
    CSTFT --> TEXPORT
    TEXPORT --> VALID
    VALID --> ONNXFILE
    ONNXFILE --> ORT
    ORT --> INFER
    
    KONNX -.-> KM
    CSTFT -.-> ISTFT
```

Sources: [kokoro/model.py:139-151](), [kokoro/custom_stft.py:8-16](), [examples/export.py:11-39]()

## Model Wrapper

The `KModelForONNX` class provides a simplified interface for ONNX export by wrapping the main `KModel` and exposing only the essential forward pass method.

### KModelForONNX Implementation

```mermaid
classDiagram
    class KModel {
        +forward(phonemes, ref_s, speed)
        +forward_with_tokens(input_ids, ref_s, speed)
        +vocab: dict
        +bert: CustomAlbert
        +predictor: ProsodyPredictor
        +text_encoder: TextEncoder
        +decoder: Decoder
    }
    
    class KModelForONNX {
        +kmodel: KModel
        +forward(input_ids, ref_s, speed)
    }
    
    KModelForONNX --> KModel : wraps
```

The wrapper simplifies the interface by:
- Accepting pre-tokenized `input_ids` instead of phoneme strings
- Directly calling `forward_with_tokens()` method
- Returning only waveform and duration outputs

| Input Parameter | Type | Description |
|----------------|------|-------------|
| `input_ids` | `torch.LongTensor` | Tokenized phoneme sequence with start/end tokens |
| `ref_s` | `torch.FloatTensor` | Reference style vector (256-dimensional) |
| `speed` | `float` | Speech rate multiplier |

| Output | Type | Description |
|--------|------|-------------|
| `waveform` | `torch.FloatTensor` | Generated audio waveform |
| `duration` | `torch.LongTensor` | Predicted phoneme durations |

Sources: [kokoro/model.py:139-151]()

## ONNX-Compatible Components

### CustomSTFT

The `CustomSTFT` class replaces PyTorch's native STFT operations with ONNX-compatible implementations using `conv1d` and `conv_transpose1d` operations.

```mermaid
graph LR
    subgraph "PyTorch STFT Issues"
        UNFOLD["F.unfold()"]
        COMPLEX["Complex operations"]
        REFLECT["Reflect padding"]
    end
    
    subgraph "CustomSTFT Solutions"
        CONV1D["conv1d operations"]
        REALIMAG["Separate real/imag"]
        REPPAD["Replicate padding"]
    end
    
    UNFOLD -.-> CONV1D
    COMPLEX -.-> REALIMAG
    REFLECT -.-> REPPAD
    
    subgraph "Operations"
        TRANSFORM["transform()"]
        INVERSE["inverse()"]
        FORWARD["forward()"]
    end
    
    CONV1D --> TRANSFORM
    REALIMAG --> TRANSFORM
    REPPAD --> TRANSFORM
    TRANSFORM --> INVERSE
    INVERSE --> FORWARD
```

#### Key Features

| Feature | Implementation | ONNX Benefit |
|---------|---------------|--------------|
| **Forward STFT** | Real/imaginary conv1d kernels | Avoids `F.unfold()` |
| **Inverse STFT** | conv_transpose1d operations | No complex number operations |
| **Padding** | Replicate/constant modes | Dynamic shape compatibility |
| **Windowing** | Pre-computed Hann window | Deterministic weights |

The CustomSTFT initialization process:
1. Precomputes DFT matrices for forward and inverse transforms
2. Combines window functions with DFT coefficients
3. Registers weight buffers for conv operations
4. Supports configurable filter length, hop length, and window parameters

Sources: [kokoro/custom_stft.py:8-50](), [kokoro/custom_stft.py:103-198]()

## Export Process

### Export Configuration

The export process uses `torch.onnx.export()` with specific configuration for TTS models:

```mermaid
flowchart TD
    subgraph "Model Preparation"
        KMODEL["KModel(disable_complex=True)"]
        WRAPPER["KModelForONNX(kmodel)"]
        EVAL["model.eval()"]
    end
    
    subgraph "Input Generation"
        SAMPLE["Sample input_ids"]
        STYLE["Random style vector"]
        SPEED["Speed parameter"]
    end
    
    subgraph "Export Parameters"
        OPSET["opset_version = 17"]
        DYNAMIC["Dynamic axes config"]
        NAMES["Input/output names"]
        FOLDING["Constant folding"]
    end
    
    subgraph "Validation"
        EXPORT["torch.onnx.export()"]
        CHECK["onnx.checker.check_model()"]
        RUNTIME["ONNXRuntime validation"]
    end
    
    KMODEL --> WRAPPER
    WRAPPER --> EVAL
    
    SAMPLE --> EXPORT
    STYLE --> EXPORT
    SPEED --> EXPORT
    EVAL --> EXPORT
    
    OPSET --> EXPORT
    DYNAMIC --> EXPORT
    NAMES --> EXPORT
    FOLDING --> EXPORT
    
    EXPORT --> CHECK
    CHECK --> RUNTIME
```

#### Dynamic Axes Configuration

| Input/Output | Dynamic Dimension | Purpose |
|-------------|------------------|---------|
| `input_ids` | Dimension 1: `input_ids_len` | Variable text length |
| `waveform` | Dimension 0: `num_samples` | Variable audio length |
| `style` | Fixed: `[1, 256]` | Consistent style vector size |
| `speed` | Fixed: `[1]` | Single speed value |

#### Export Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `opset_version` | 17 | Modern ONNX operator support |
| `do_constant_folding` | True | Optimization for inference |
| `verbose` | True | Detailed export logging |
| `export_params` | True | Include trained parameters |

Sources: [examples/export.py:11-39]()

## Sample Input Generation

The export process requires representative input data to trace the model execution path:

### Input Preparation Pipeline

```mermaid
sequenceDiagram
    participant EP as "export.py"
    participant KP as "KPipeline"
    participant G2P as "G2P Module"
    participant VM as "Voice Manager"
    
    EP->>KP: Initialize pipeline
    EP->>G2P: Convert text to phonemes
    G2P->>EP: Return phoneme sequence
    EP->>KP: Tokenize phonemes to input_ids
    KP->>EP: Return token sequence
    EP->>VM: Load voice reference
    VM->>EP: Return style vector
    EP->>EP: Prepare speed parameter
```

#### Text Processing Examples

The export script includes examples for different languages:

| Language | Text Sample | Voice File |
|----------|-------------|------------|
| English | "The sky above the port..." | `af_heart.pt` |
| Chinese | "2月15日晚，猫眼专业版..." | `zf_xiaoxiao.pt` |

Input preparation steps:
1. Initialize `KPipeline` with appropriate language code
2. Convert text to phonemes using G2P
3. Tokenize phonemes to numerical IDs
4. Load corresponding voice style vector
5. Set speed parameter (typically 1.0)

Sources: [examples/export.py:41-82]()

## Validation and Inference

### ONNX Model Validation

```mermaid
graph TB
    subgraph "Validation Steps"
        LOAD["onnx.load(model_file)"]
        CHECK["onnx.checker.check_model()"]
        SESSION["ort.InferenceSession()"]
        COMPARE["Compare outputs"]
    end
    
    subgraph "Runtime Testing"
        INPUTS["Prepare test inputs"]
        RUN["session.run()"]
        AUDIO["Audio output validation"]
        PLAYBACK["sounddevice.play()"]
    end
    
    LOAD --> CHECK
    CHECK --> SESSION
    SESSION --> COMPARE
    
    INPUTS --> RUN
    RUN --> AUDIO
    AUDIO --> PLAYBACK
```

#### Validation Process

| Step | Function | Purpose |
|------|----------|---------|
| **Model Loading** | `onnx.load()` | Load ONNX model file |
| **Structure Check** | `onnx.checker.check_model()` | Validate model structure |
| **Runtime Session** | `ort.InferenceSession()` | Initialize inference session |
| **Output Comparison** | Compare PyTorch vs ONNX | Verify numerical consistency |

### Inference Example

The exported model accepts numpy arrays as inputs:

```python
# Input preparation
input_ids_np = input_ids.numpy()  # Shape: [1, seq_len]
style_np = style.numpy()          # Shape: [1, 256]  
speed_np = speed.numpy()          # Shape: [1]

# Inference
outputs = session.run(None, {
    'input_ids': input_ids_np,
    'style': style_np, 
    'speed': speed_np
})

waveform = outputs[0]  # Generated audio
duration = outputs[1]  # Predicted durations
```

Sources: [examples/export.py:84-115]()

## Configuration Options

### Model Initialization

When preparing models for ONNX export, specific configuration is required:

| Parameter | Value | Reason |
|-----------|-------|--------|
| `disable_complex` | `True` | Avoids complex number operations |
| `config` | Path to config.json | Model architecture specification |
| `model` | Path to checkpoint | Trained model weights |

### Export Command Line Interface

The export script supports multiple modes:

| Flag | Purpose | Usage |
|------|---------|-------|
| `--check` | Validate PyTorch model | Test before export |
| `--inference` | Test ONNX model | Validate after export |
| (default) | Export to ONNX | Main export operation |

Example usage:
```bash
python examples/export.py -c config.json -p model.pth -o onnx_output/
python examples/export.py --check -c config.json -p model.pth
python examples/export.py --inference -o onnx_output/
```

Sources: [examples/export.py:116-149]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [kokoro/modules.py](kokoro/modules.py)
- [tests/test_custom_stft.py](tests/test_custom_stft.py)

</details>



This page provides essential information for developers who want to contribute to the Kokoro TTS project or extend its functionality. Kokoro is a dual-language project with both Python and JavaScript implementations, requiring different development setups depending on your target platform. For information about running tests specifically, see [Testing](#6.1).

## Development Environment Setup

Kokoro supports both Python and JavaScript development workflows. Choose the appropriate setup based on your development goals.

### Python Development Setup

#### Prerequisites

- Python 3.10-3.12 (recommended for compatibility)
- Git
- CUDA-capable GPU (optional, for accelerated training/inference)
- Development IDE with Python support

#### Setting Up Python Environment

```bash
# Clone the repository
git clone https://github.com/hexgrad/kokoro.git
cd kokoro

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install package in development mode
pip install -e .

# Install development dependencies (if available)
pip install pytest torch torchvision torchaudio transformers
```

### JavaScript Development Setup

#### Prerequisites

- Node.js (version 16 or higher)
- npm or yarn package manager

#### Setting Up JavaScript Environment

```bash
# Navigate to JavaScript package directory
cd kokoro.js

# Install dependencies
npm install

# For demo development
cd demo
npm install
```

Sources: [pyproject.toml:1-39](), [kokoro.js structure from architecture diagrams]

## Project Structure

Kokoro follows a modular architecture with dual Python/JavaScript implementations. The following diagram shows the development structure and relationships between components:

### Development Architecture Overview

```mermaid
graph TD
    subgraph "Python Development"
        PyPackage["kokoro package"]
        PyModules["modules.py"]
        PyPipeline["pipeline.py"]
        PyModel["model.py"]
        PyISTFT["istftnet.py"]
        PyCustomSTFT["custom_stft.py"]
        PyMain["__main__.py"]
        PyInit["__init__.py"]
    end
    
    subgraph "JavaScript Development"
        JSPackage["kokoro.js package"]
        JSKokoro["kokoro.js"]
        JSVoices["voices.js"]
        JSSplitter["splitter.js"]
        JSDemo["demo/ (React app)"]
    end
    
    subgraph "Testing & Build"
        Tests["tests/"]
        TestSTFT["test_custom_stft.py"]
        PyProject["pyproject.toml"]
        PackageJSON["package.json"]
        UVLock["uv.lock"]
    end
    
    PyPackage --> PyModules
    PyPackage --> PyPipeline
    PyPackage --> PyModel
    PyPackage --> PyISTFT
    PyPackage --> PyCustomSTFT
    PyPackage --> PyMain
    PyPackage --> PyInit
    
    JSPackage --> JSKokoro
    JSPackage --> JSVoices
    JSPackage --> JSSplitter
    JSPackage --> JSDemo
    
    Tests --> TestSTFT
    PyProject --> PyPackage
    PackageJSON --> JSPackage
```

### Repository Directory Layout

The repository contains both Python and JavaScript implementations:

```
kokoro/
├── kokoro/               # Python package
│   ├── __init__.py       # Package initialization and logging
│   ├── __main__.py       # CLI entry point
│   ├── pipeline.py       # KPipeline implementation
│   ├── model.py          # KModel neural TTS synthesis
│   ├── istftnet.py       # Audio synthesis networks
│   ├── custom_stft.py    # ONNX-compatible STFT implementation
│   └── modules.py        # Neural network components
├── kokoro.js/            # JavaScript package
│   ├── kokoro.js         # Main TTS class for browser/Node.js
│   ├── voices.js         # Voice management
│   ├── splitter.js       # Text segmentation
│   ├── phonemize.js      # Text processing
│   └── demo/             # React demo application
├── tests/                # Test suite
│   └── test_custom_stft.py  # STFT implementation tests
├── demo/                 # Python/Gradio demo
├── pyproject.toml        # Python build configuration
└── uv.lock              # Python dependency lock file
```

Sources: [kokoro/modules.py:1-184](), [tests/test_custom_stft.py:1-82](), [pyproject.toml structure from architecture diagrams]

## Development Workflow

### Branching Strategy

When contributing to Kokoro, follow these guidelines:

1. Create feature branches from `main`
2. Use descriptive branch names (e.g., `feature/add-new-language`, `fix/device-selection-bug`)
3. Submit pull requests to `main` when ready for review

### Coding Standards

#### Python Code Standards

Kokoro follows standard Python coding practices:

- Use type hints for function and method signatures
- Follow PEP 8 style guidelines
- Document classes and functions using docstrings
- Use proper imports and module organization

#### JavaScript Code Standards

For the JavaScript implementation:

- Use modern ES6+ syntax
- Follow consistent naming conventions
- Document classes and functions
- Use proper module exports/imports

### Neural Network Development

When working with the neural components in `modules.py`, understand the key classes:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `TextEncoder` | Converts text embeddings to features | `forward()` |
| `ProsodyPredictor` | Predicts duration, F0, and energy | `forward()`, `F0Ntrain()` |
| `CustomAlbert` | BERT-based text encoding | `forward()` |
| `LinearNorm` | Normalized linear layers | `forward()` |
| `LayerNorm` | Custom layer normalization | `forward()` |

Sources: [kokoro/modules.py:11-18](), [kokoro/modules.py:35-69](), [kokoro/modules.py:91-135](), [kokoro/modules.py:180-184]()

## Testing Framework

Kokoro includes a comprehensive testing framework to ensure reliability of core components.

### Test Structure

The testing framework validates critical audio processing components:

```mermaid
graph TD
    subgraph "Test Organization"
        TestDir["tests/"]
        TestCustomSTFT["test_custom_stft.py"]
    end
    
    subgraph "Test Targets"
        CustomSTFT["CustomSTFT class"]
        TorchSTFT["TorchSTFT (reference)"]
        AudioProcessing["Audio reconstruction"]
    end
    
    subgraph "Test Cases"
        ReconstructionTest["test_stft_reconstruction"]
        ConsistencyTest["test_magnitude_phase_consistency"]
        BatchTest["test_batch_processing"]
        WindowTest["test_different_window_sizes"]
    end
    
    TestDir --> TestCustomSTFT
    TestCustomSTFT --> ReconstructionTest
    TestCustomSTFT --> ConsistencyTest
    TestCustomSTFT --> BatchTest
    TestCustomSTFT --> WindowTest
    
    ReconstructionTest --> CustomSTFT
    ReconstructionTest --> TorchSTFT
    ConsistencyTest --> AudioProcessing
```

### Key Test Cases

The test suite includes several critical validation scenarios:

| Test Function | Purpose | Validation |
|---------------|---------|------------|
| `test_stft_reconstruction()` | Compare CustomSTFT vs TorchSTFT output | Audio fidelity |
| `test_magnitude_phase_consistency()` | Validate magnitude/phase extraction | Spectral accuracy |
| `test_batch_processing()` | Ensure batch operations work correctly | Scalability |
| `test_different_window_sizes()` | Test various STFT window configurations | Flexibility |

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_custom_stft.py

# Run with verbose output
pytest -v tests/test_custom_stft.py
```

### Test Fixtures and Utilities

The test framework includes reusable fixtures:

- `sample_audio()`: Generates synthetic sine wave test signals
- Audio comparison utilities with configurable tolerance levels
- Batch processing validation for multiple input sizes

Sources: [tests/test_custom_stft.py:9-17](), [tests/test_custom_stft.py:20-31](), [tests/test_custom_stft.py:33-45](), [tests/test_custom_stft.py:47-64](), [tests/test_custom_stft.py:66-82]()

## Building and Packaging

Kokoro supports building for both Python and JavaScript ecosystems.

### Python Package Building

Kokoro uses modern Python packaging with `pyproject.toml` configuration:

```bash
# Install build dependencies
pip install build

# Build the package
python -m build
```

This creates both wheel and source distributions in the `dist/` directory.

### JavaScript Package Building

For the JavaScript implementation:

```bash
# Navigate to JavaScript package
cd kokoro.js

# Build for browser/Node.js distribution
npm run build

# Build demo application
cd demo
npm run build
```

### Build System Architecture

```mermaid
graph TD
    subgraph "Python Build System"
        PyProjectTOML["pyproject.toml"]
        UVLock["uv.lock"]
        PyBuild["python -m build"]
        PyDist["dist/ (wheels + sdist)"]
    end
    
    subgraph "JavaScript Build System"
        PackageJSON["package.json"]
        NPMBuild["npm run build"]
        JSDist["JavaScript distributions"]
    end
    
    subgraph "Deployment Targets"
        PyPI["PyPI Repository"]
        NPM["NPM Registry"]
        HuggingFace["HuggingFace Spaces"]
    end
    
    PyProjectTOML --> PyBuild
    UVLock --> PyBuild
    PyBuild --> PyDist
    PyDist --> PyPI
    PyDist --> HuggingFace
    
    PackageJSON --> NPMBuild
    NPMBuild --> JSDist
    JSDist --> NPM
```

### Package Configuration Details

| Configuration | Python | JavaScript |
|--------------|--------|------------|
| **Main config file** | `pyproject.toml` | `package.json` |
| **Dependencies** | `uv.lock` | `package-lock.json` |
| **Build system** | `hatchling` | `npm`/`webpack` |
| **Target platforms** | PyPI, pip install | NPM, browser, Node.js |

## Performance and Development Considerations

### Audio Processing Performance

When developing audio processing components, consider these optimization strategies:

1. **STFT Implementation**: The `CustomSTFT` class provides ONNX-compatible alternatives to PyTorch's native STFT
2. **Neural Module Efficiency**: Components in `modules.py` use optimized architectures
3. **Memory Management**: Proper tensor handling and device placement

### Neural Network Development Guidelines

When extending or modifying neural components:

| Component | Development Focus | Key Considerations |
|-----------|-------------------|-------------------|
| `TextEncoder` | Text feature extraction | Embedding dimensions, CNN/LSTM balance |
| `ProsodyPredictor` | Prosody modeling | Duration prediction accuracy, F0 modeling |
| `CustomAlbert` | Text understanding | BERT compatibility, performance optimization |

### Testing Performance Components

Use the existing test framework as a model for testing new components:

```python
# Example test pattern from test_custom_stft.py
def test_new_component():
    # Create test data
    test_input = torch.randn(1, 16000)
    
    # Initialize component
    component = NewComponent()
    
    # Test output
    output = component(test_input)
    
    # Validate results
    assert output.shape[0] == test_input.shape[0]
    assert torch.allclose(output, expected_output, rtol=1e-3)
```

Sources: [tests/test_custom_stft.py:20-31](), [kokoro/modules.py:35-69](), [pyproject.toml structure from architecture diagrams]

## License and Contribution

Kokoro is licensed under the Apache License 2.0. All contributions must comply with this license.

Key points from the license:

- You can freely use, modify, and distribute the code
- You must include the original copyright notice
- Modifications must be clearly marked
- No warranty is provided

Sources: [LICENSE:1-202]()

## Next Steps

After setting up your development environment, you may want to:

1. Run the tests to ensure everything is working correctly (see [Testing](#6.1))
2. Try the examples to understand how the API works
3. Explore the implementation of core components (KPipeline, KModel)

Sources: [pyproject.toml:1-39](), [examples/device_examples.py:1-45]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro/custom_stft.py](kokoro/custom_stft.py)
- [kokoro/modules.py](kokoro/modules.py)
- [tests/test_custom_stft.py](tests/test_custom_stft.py)

</details>



This page covers the testing framework and validation strategies used in the kokoro TTS system. The testing approach ensures the reliability of neural network components, audio synthesis quality, and cross-platform compatibility.

For information about deployment validation and ONNX export verification, see [ONNX Export](#5.2). For build system validation, see [Build and Packaging](#5.1).

## Testing Framework Overview

The kokoro project uses `pytest` as the primary testing framework with a focus on component-level validation and audio quality verification. The testing strategy emphasizes comparison testing against reference implementations to ensure accuracy and consistency across different platforms.

```mermaid
graph TD
    subgraph "Testing Architecture"
        PYTEST["pytest Framework"]
        FIXTURES["Test Fixtures"]
        AUDIO_GEN["sample_audio()"]
        COMP_TESTS["Component Tests"]
        INTEGRATION["Integration Tests"]
    end
    
    subgraph "Core Components Under Test"
        CUSTOM_STFT["CustomSTFT"]
        TORCH_STFT["TorchSTFT"]
        MODULES["Neural Modules"]
        PIPELINE["KPipeline"]
    end
    
    subgraph "Test Categories"
        RECONSTRUCTION["Reconstruction Tests"]
        MAGNITUDE["Magnitude/Phase Tests"]
        BATCH["Batch Processing Tests"]
        WINDOW["Window Size Tests"]
    end
    
    PYTEST --> FIXTURES
    FIXTURES --> AUDIO_GEN
    PYTEST --> COMP_TESTS
    PYTEST --> INTEGRATION
    
    COMP_TESTS --> CUSTOM_STFT
    COMP_TESTS --> MODULES
    INTEGRATION --> PIPELINE
    
    CUSTOM_STFT --> RECONSTRUCTION
    CUSTOM_STFT --> MAGNITUDE
    CUSTOM_STFT --> BATCH
    CUSTOM_STFT --> WINDOW
    
    RECONSTRUCTION --> TORCH_STFT
    MAGNITUDE --> TORCH_STFT
```

Sources: [tests/test_custom_stft.py:1-82]()

## Component Testing Strategy

### STFT Implementation Validation

The testing framework implements comprehensive validation for the `CustomSTFT` implementation, which is critical for ONNX compatibility. The tests compare the custom implementation against the reference `TorchSTFT` to ensure mathematical equivalence.

| Test Type | Purpose | Tolerance | Files Tested |
|-----------|---------|-----------|--------------|
| Reconstruction | Validates full STFT/iSTFT cycle | rtol=1e-3, atol=1e-3 | CustomSTFT, TorchSTFT |
| Magnitude/Phase | Compares spectral analysis accuracy | rtol=1e-2, atol=1e-2 | CustomSTFT.transform() |
| Batch Processing | Ensures multi-batch compatibility | Shape validation | CustomSTFT forward() |
| Window Variations | Tests different filter lengths | Output length validation | Multiple configurations |

```mermaid
flowchart TD
    subgraph "STFT Test Pipeline"
        FIXTURE["sample_audio fixture"]
        SINE_WAVE["440Hz sine wave generation"]
        CUSTOM["CustomSTFT instance"]
        TORCH["TorchSTFT reference"]
    end
    
    subgraph "Test Execution Flow"
        FORWARD["Forward Transform"]
        COMPARE["torch.allclose() comparison"]
        INVERSE["Inverse Transform"]
        VALIDATE["Validation"]
    end
    
    subgraph "Test Configurations"
        CONFIG_800["filter_length=800"]
        CONFIG_512["filter_length=512"]
        CONFIG_1024["filter_length=1024"]
        CONFIG_2048["filter_length=2048"]
    end
    
    FIXTURE --> SINE_WAVE
    SINE_WAVE --> CUSTOM
    SINE_WAVE --> TORCH
    
    CUSTOM --> FORWARD
    TORCH --> FORWARD
    FORWARD --> COMPARE
    COMPARE --> INVERSE
    INVERSE --> VALIDATE
    
    CONFIG_800 --> CUSTOM
    CONFIG_512 --> CUSTOM
    CONFIG_1024 --> CUSTOM
    CONFIG_2048 --> CUSTOM
```

Sources: [tests/test_custom_stft.py:9-31](), [tests/test_custom_stft.py:33-45](), [tests/test_custom_stft.py:66-82]()

### Audio Signal Generation

The test suite uses parametric audio generation to create reproducible test signals:

- **Sample Rate**: 16kHz standard for TTS applications
- **Test Signals**: Pure sine waves at 440Hz for deterministic validation
- **Batch Support**: Multi-signal processing validation
- **Duration Variations**: 0.1s for fast tests, 1.0s for comprehensive validation

Sources: [tests/test_custom_stft.py:10-17](), [tests/test_custom_stft.py:49-54]()

## Neural Module Testing

The testing framework validates neural network components defined in the `modules.py` file, including:

### Core Neural Components

| Component | Test Focus | Implementation |
|-----------|------------|----------------|
| `CustomAlbert` | Transformer output consistency | BERT-based text encoding |
| `TextEncoder` | Embedding and CNN processing | Text-to-feature conversion |
| `ProsodyPredictor` | Duration and F0 prediction | LSTM-based prosody modeling |
| `LinearNorm` | Weight initialization | Xavier uniform initialization |
| `LayerNorm` | Normalization accuracy | Channel-wise normalization |

```mermaid
graph TD
    subgraph "Neural Module Test Coverage"
        ALBERT["CustomAlbert"]
        TEXT_ENC["TextEncoder"]
        PROSODY["ProsodyPredictor"]
        LINEAR["LinearNorm"]
        LAYER_NORM["LayerNorm"]
    end
    
    subgraph "Test Validation Points"
        EMBEDDING["embedding layer"]
        CNN_STACK["cnn ModuleList"]
        LSTM_BI["bidirectional LSTM"]
        XAVIER_INIT["xavier_uniform_ weights"]
        GAMMA_BETA["gamma/beta parameters"]
    end
    
    subgraph "Validation Methods"
        SHAPE_CHECK["Output shape validation"]
        GRADIENT_CHECK["Gradient flow verification"]
        NUMERICAL_STABLE["Numerical stability"]
    end
    
    ALBERT --> EMBEDDING
    TEXT_ENC --> CNN_STACK
    TEXT_ENC --> LSTM_BI
    PROSODY --> LSTM_BI
    LINEAR --> XAVIER_INIT
    LAYER_NORM --> GAMMA_BETA
    
    EMBEDDING --> SHAPE_CHECK
    CNN_STACK --> GRADIENT_CHECK
    LSTM_BI --> NUMERICAL_STABLE
    XAVIER_INIT --> NUMERICAL_STABLE
    GAMMA_BETA --> SHAPE_CHECK
```

Sources: [kokoro/modules.py:180-183](), [kokoro/modules.py:35-69](), [kokoro/modules.py:91-134](), [kokoro/modules.py:11-18](), [kokoro/modules.py:21-32]()

## Audio Quality Validation

### STFT Accuracy Metrics

The testing framework implements strict numerical validation for STFT operations:

- **Reconstruction Tolerance**: `rtol=1e-3, atol=1e-3` for full cycle validation
- **Spectral Tolerance**: `rtol=1e-2, atol=1e-2` for magnitude/phase comparison
- **Boundary Handling**: Center frame exclusion (`[..., 2:-2]`) for edge effect mitigation
- **Length Preservation**: Output length validation within acceptable bounds

```mermaid
flowchart LR
    subgraph "Audio Quality Pipeline"
        INPUT["Input Audio Signal"]
        STFT_FORWARD["STFT Transform"]
        MAG_PHASE["Magnitude & Phase"]
        STFT_INVERSE["Inverse STFT"]
        OUTPUT["Reconstructed Audio"]
    end
    
    subgraph "Validation Checkpoints"
        CHECK1["Shape Consistency"]
        CHECK2["Magnitude Accuracy"]
        CHECK3["Phase Coherence"]
        CHECK4["Reconstruction Error"]
    end
    
    INPUT --> STFT_FORWARD
    STFT_FORWARD --> MAG_PHASE
    MAG_PHASE --> STFT_INVERSE
    STFT_INVERSE --> OUTPUT
    
    STFT_FORWARD --> CHECK1
    MAG_PHASE --> CHECK2
    MAG_PHASE --> CHECK3
    OUTPUT --> CHECK4
    
    CHECK1 --> CHECK2
    CHECK2 --> CHECK3
    CHECK3 --> CHECK4
```

Sources: [tests/test_custom_stft.py:20-30](), [tests/test_custom_stft.py:33-44]()

## Integration Testing

### Pipeline Validation

Integration tests validate the complete TTS pipeline from text input to audio output, ensuring proper interaction between components:

- **KPipeline Integration**: Text processing through audio synthesis
- **Model Loading**: HuggingFace Hub integration validation
- **Voice Consistency**: Multi-voice processing verification
- **Cross-Platform**: Python and JavaScript implementation consistency

### ONNX Compatibility Testing

The `CustomSTFT` implementation specifically targets ONNX compatibility by avoiding operations that are problematic for export:

- **No F.unfold Operations**: Uses conv1d/conv_transpose1d instead
- **Dynamic Shape Support**: Replicate/constant padding instead of reflect
- **ATAN2 Correction**: Handles ONNX/PyTorch atan2 differences

Sources: [kokoro/custom_stft.py:8-16](), [kokoro/custom_stft.py:135-138]()

## Test Execution

### Running Tests

Tests are executed using the standard pytest framework:

```bash
pytest tests/
pytest tests/test_custom_stft.py -v
pytest tests/test_custom_stft.py::test_stft_reconstruction
```

### Test Configuration

The test suite supports multiple configurations for comprehensive validation:

| Parameter | Values | Purpose |
|-----------|--------|---------|
| filter_length | 512, 800, 1024, 2048 | Window size validation |
| hop_length | filter_length // 4 | Overlap testing |
| batch_size | 1, 4, 8 | Batch processing |
| duration | 0.1s, 1.0s | Signal length variation |

Sources: [tests/test_custom_stft.py:47-64](), [tests/test_custom_stft.py:66-81]()

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/app.py](demo/app.py)
- [kokoro.js/demo/README.md](kokoro.js/demo/README.md)

</details>



This document provides an overview of the demonstration applications included with kokoro TTS. These applications showcase the system's capabilities across different deployment environments and provide reference implementations for both Python and JavaScript integrations.

For detailed information about the Python Gradio implementation, see [Python Demo](#7.1). For the JavaScript React implementation, see [JavaScript Demo](#7.2). For general usage patterns, see [Usage Guide](#3).

## Overview

Kokoro includes two primary demonstration applications that illustrate different deployment strategies and target audiences:

| Demo Type | Technology Stack | Target Environment | Primary Use Case |
|-----------|-----------------|-------------------|------------------|
| Python Demo | Gradio + PyTorch | Web app/HuggingFace Spaces | Interactive web interface with full features |
| JavaScript Demo | React + Vite + Transformers.js | Browser/Static hosting | Client-side TTS without server dependencies |

## Demo Application Architecture

```mermaid
graph TB
    subgraph "Python Demo (demo/app.py)"
        GRADIO["Gradio Interface"]
        KPIPELINE["KPipeline instances"]
        KMODEL["KModel instances"]
        SPACES["@spaces.GPU decorator"]
        VOICES_PY["Voice loading & management"]
    end
    
    subgraph "JavaScript Demo (kokoro.js/demo)"
        REACT["React Application"]
        VITE["Vite Build System"]
        KOKOROJS["kokoro-js library"]
        TRANSFORMERS["Transformers.js"]
        ONNX["ONNX Runtime"]
    end
    
    subgraph "Shared Resources"
        HFHUB["HuggingFace Hub Models"]
        VOICEDATA["Voice Data Files"]
        ONNXMODELS["onnx-community/Kokoro-82M-ONNX"]
    end
    
    subgraph "Deployment Targets"
        HFSPACES["HuggingFace Spaces"]
        STATICHOST["Static Hosting"]
        LOCALDEV["Local Development"]
    end
    
    GRADIO --> KPIPELINE
    GRADIO --> KMODEL
    KPIPELINE --> VOICES_PY
    KMODEL --> SPACES
    
    REACT --> KOKOROJS
    KOKOROJS --> TRANSFORMERS
    TRANSFORMERS --> ONNX
    
    KPIPELINE --> HFHUB
    KMODEL --> HFHUB
    KOKOROJS --> ONNXMODELS
    VOICES_PY --> VOICEDATA
    
    GRADIO --> HFSPACES
    GRADIO --> LOCALDEV
    REACT --> STATICHOST
    REACT --> LOCALDEV
```

Sources: [demo/app.py:1-182](), [kokoro.js/demo/README.md:1-57]()

## Implementation Comparison

The two demo applications implement different architectural patterns to achieve similar TTS functionality:

```mermaid
flowchart LR
    subgraph "Python Demo Flow"
        PYTEXT["Input Text"]
        PYPIPELINE["KPipeline.call()"]
        PYMODEL["KModel.forward()"]
        PYAUDIO["Audio Output"]
        PYGPU["@spaces.GPU"]
    end
    
    subgraph "JavaScript Demo Flow"
        JSTEXT["Input Text"]
        JSKOKOROTTS["KokoroTTS.generate()"]
        JSTRANSFORMERS["Transformers.js"]
        JSAUDIO["Audio Output"]
        JSBROWSER["Browser APIs"]
    end
    
    PYTEXT --> PYPIPELINE
    PYPIPELINE --> PYMODEL
    PYMODEL --> PYGPU
    PYGPU --> PYAUDIO
    
    JSTEXT --> JSKOKOROTTS
    JSKOKOROTTS --> JSTRANSFORMERS
    JSTRANSFORMERS --> JSBROWSER
    JSBROWSER --> JSAUDIO
```

Sources: [demo/app.py:18-72](), [kokoro.js/demo/README.md:19-21]()

## Code Entity Mapping

### Python Demo Components

The Python demo implements several key functions that map to core kokoro functionality:

| Function | Purpose | Core Integration |
|----------|---------|------------------|
| `generate_first()` | Single audio generation | `KPipeline.__call__()`, `KModel.__call__()` |
| `generate_all()` | Streaming audio generation | Iterator over `KPipeline.__call__()` |
| `tokenize_first()` | Text tokenization preview | `KPipeline.__call__()` tokenization |
| `forward_gpu()` | GPU-accelerated inference | `@spaces.GPU` decorated `KModel.__call__()` |

The demo initializes models and pipelines at startup:

```mermaid
graph TB
    INIT["App Initialization"]
    MODELS["models = {gpu: KModel().to(device)}"]
    PIPELINES["pipelines = {lang_code: KPipeline()}"]
    VOICES["Voice loading for all CHOICES"]
    LEXICON["Custom lexicon entries"]
    
    INIT --> MODELS
    INIT --> PIPELINES
    PIPELINES --> VOICES
    PIPELINES --> LEXICON
    
    MODELS --> CUDA["CUDA_AVAILABLE check"]
    MODELS --> CPU["CPU fallback"]
    
    VOICES --> CHOICESDICT["CHOICES dictionary"]
    LEXICON --> KOKORO_PRONUNCIATION["kokoro pronunciation"]
```

Sources: [demo/app.py:8-13](), [demo/app.py:87-118]()

### JavaScript Demo Components

The JavaScript demo uses a different architecture focused on browser compatibility:

| Component | File | Purpose |
|-----------|------|---------|
| React App | `kokoro.js/demo/` | User interface framework |
| Vite | Build configuration | Module bundling and development server |
| kokoro-js | NPM package | Main TTS library |
| Transformers.js | Dependency | ONNX model execution |

Sources: [kokoro.js/demo/README.md:21](), [kokoro.js/demo/README.md:34-54]()

## Deployment Patterns

### HuggingFace Spaces Configuration

The JavaScript demo includes HuggingFace Spaces metadata for automatic deployment:

```mermaid
graph LR
    METADATA["HF Spaces Metadata"]
    SDK["sdk: static"]
    MODELS["models: onnx-community/Kokoro-82M-ONNX"]
    HEADERS["CORS Headers"]
    DEPLOYMENT["Automatic Deployment"]
    
    METADATA --> SDK
    METADATA --> MODELS
    METADATA --> HEADERS
    METADATA --> DEPLOYMENT
    
    HEADERS --> COEP["cross-origin-embedder-policy"]
    HEADERS --> COOP["cross-origin-opener-policy"]
    HEADERS --> CORP["cross-origin-resource-policy"]
```

Sources: [kokoro.js/demo/README.md:1-17]()

### Local Development Setup

Both demos support local development with different requirements:

| Demo | Dependencies | Build Steps | Dev Server |
|------|-------------|-------------|------------|
| Python | `kokoro`, `gradio`, `spaces` | Import and run | `python app.py` |
| JavaScript | Node.js, npm | `npm i && npm run build` | `npm run dev` |

Sources: [demo/app.py:1-7](), [kokoro.js/demo/README.md:27-56]()

## Voice Management Integration

Both demos integrate with kokoro's voice system but use different approaches:

```mermaid
graph TB
    subgraph "Python Voice Management"
        CHOICES_PY["CHOICES dictionary"]
        PIPELINE_LOAD["pipeline.load_voice()"]
        VOICE_PACK["Voice pack loading"]
        REF_S["Reference audio selection"]
    end
    
    subgraph "JavaScript Voice Management"
        VOICES_JS["voices.js module"]
        KOKOROTTS_VOICES["KokoroTTS voice loading"]
        BROWSER_CACHE["Browser caching"]
        ONNX_VOICES["ONNX voice models"]
    end
    
    CHOICES_PY --> PIPELINE_LOAD
    PIPELINE_LOAD --> VOICE_PACK
    VOICE_PACK --> REF_S
    
    VOICES_JS --> KOKOROTTS_VOICES
    KOKOROTTS_VOICES --> BROWSER_CACHE
    BROWSER_CACHE --> ONNX_VOICES
```

Sources: [demo/app.py:87-118](), [kokoro.js/demo/README.md:12]()

The Python demo supports 24 voice options across American and British English variants, while the JavaScript demo leverages the ONNX model format for browser compatibility. Both implementations provide similar user experiences despite their different underlying architectures.

---

# Page: Python Demo

# Python Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/app.py](demo/app.py)
- [demo/requirements.txt](demo/requirements.txt)

</details>



The Python Demo is a Gradio-based web application that provides an interactive interface for the kokoro text-to-speech system. It serves as both a demonstration of kokoro's capabilities and a practical tool for generating speech from text input. The demo supports voice selection, speed control, hardware acceleration options, and both single-generation and streaming modes.

For information about the JavaScript browser demo, see [JavaScript Demo](#7.2). For details about the underlying kokoro API, see [Python API](#3.1).

## Application Architecture

The demo application is built around Gradio's web framework and integrates directly with kokoro's core components. The following diagram shows the main application structure:

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        INPUT["text: gr.Textbox"]
        VOICE["voice: gr.Dropdown"]
        SPEED["speed: gr.Slider"]
        GPU["use_gpu: gr.Dropdown"]
        GEN_BTN["generate_btn: gr.Button"]
        STREAM_BTN["stream_btn: gr.Button"]
        AUDIO_OUT["out_audio: gr.Audio"]
        STREAM_OUT["out_stream: gr.Audio"]
    end
    
    subgraph "Application Logic"
        GENERATE["generate_first()"]
        STREAM["generate_all()"]
        TOKENIZE["tokenize_first()"]
        PREDICT["predict()"]
    end
    
    subgraph "Kokoro Core"
        MODELS["models: {gpu: KModel}"]
        PIPELINES["pipelines: {lang_code: KPipeline}"]
        FORWARD_GPU["forward_gpu()"]
    end
    
    subgraph "Hardware Support"
        CPU_MODEL["models[False]"]
        GPU_MODEL["models[True]"]
        SPACES_GPU["@spaces.GPU"]
    end
    
    INPUT --> GENERATE
    VOICE --> GENERATE
    SPEED --> GENERATE
    GPU --> GENERATE
    
    INPUT --> STREAM
    VOICE --> STREAM
    SPEED --> STREAM
    GPU --> STREAM
    
    GEN_BTN --> GENERATE
    STREAM_BTN --> STREAM
    
    GENERATE --> MODELS
    STREAM --> MODELS
    GENERATE --> PIPELINES
    STREAM --> PIPELINES
    
    MODELS --> CPU_MODEL
    MODELS --> GPU_MODEL
    
    GPU_MODEL --> FORWARD_GPU
    FORWARD_GPU --> SPACES_GPU
    
    GENERATE --> AUDIO_OUT
    STREAM --> STREAM_OUT
```

**Sources:** [demo/app.py:1-183]()

## Voice Configuration and Management

The demo supports multiple voices across different language variants. The voice system uses a mapping structure that associates display names with voice identifiers:

```mermaid
flowchart LR
    subgraph "Voice Selection"
        CHOICES["CHOICES: dict"]
        DISPLAY["🇺🇸 🚺 Heart ❤️"]
        VOICE_ID["af_heart"]
    end
    
    subgraph "Pipeline Mapping"
        LANG_A["pipelines['a']"]
        LANG_B["pipelines['b']"]
        VOICE_FIRST["voice[0]"]
    end
    
    subgraph "Voice Loading"
        LOAD_VOICE["pipeline.load_voice()"]
        VOICE_PACK["pack[len(ps)-1]"]
        REF_S["ref_s"]
    end
    
    subgraph "Lexicon Customization"
        GOLD_A["pipelines['a'].g2p.lexicon.golds"]
        GOLD_B["pipelines['b'].g2p.lexicon.golds"]
        KOKORO_A["'kokoro': 'kˈOkəɹO'"]
        KOKORO_B["'kokoro': 'kˈQkəɹQ'"]
    end
    
    CHOICES --> DISPLAY
    DISPLAY --> VOICE_ID
    VOICE_ID --> VOICE_FIRST
    VOICE_FIRST --> LANG_A
    VOICE_FIRST --> LANG_B
    
    LANG_A --> LOAD_VOICE
    LANG_B --> LOAD_VOICE
    LOAD_VOICE --> VOICE_PACK
    VOICE_PACK --> REF_S
    
    LANG_A --> GOLD_A
    LANG_B --> GOLD_B
    GOLD_A --> KOKORO_A
    GOLD_B --> KOKORO_B
```

**Sources:** [demo/app.py:87-118](), [demo/app.py:10-12]()

## Audio Generation Functions

The demo implements several audio generation functions that handle different use cases and hardware configurations:

| Function | Purpose | Return Type | Streaming |
|----------|---------|-------------|-----------|
| `generate_first()` | Generate audio for first text chunk | `(sample_rate, audio), tokens` | No |
| `generate_all()` | Generate audio for all chunks | `Generator[audio]` | Yes |
| `predict()` | API-compatible prediction | `(sample_rate, audio)` | No |
| `tokenize_first()` | Tokenize without audio generation | `tokens` | N/A |

The generation flow follows this pattern:

```mermaid
sequenceDiagram
    participant UI as "Gradio Interface"
    participant GEN as "generate_first()"
    participant PIPE as "KPipeline"
    participant MODEL as "KModel"
    participant GPU as "forward_gpu()"
    
    UI->>GEN: text, voice, speed, use_gpu
    GEN->>PIPE: pipeline(text, voice, speed)
    PIPE-->>GEN: yields (_, ps, _)
    GEN->>PIPE: load_voice(voice)
    PIPE-->>GEN: pack[len(ps)-1]
    
    alt use_gpu and CUDA_AVAILABLE
        GEN->>GPU: ps, ref_s, speed
        GPU->>MODEL: models[True](ps, ref_s, speed)
        MODEL-->>GPU: audio
        GPU-->>GEN: audio
    else CPU fallback
        GEN->>MODEL: models[False](ps, ref_s, speed)
        MODEL-->>GEN: audio
    end
    
    GEN-->>UI: (24000, audio.numpy()), ps
```

**Sources:** [demo/app.py:18-71](), [demo/app.py:14-16]()

## Error Handling and Hardware Fallback

The demo implements robust error handling with automatic fallback from GPU to CPU processing:

```mermaid
flowchart TD
    START["Audio Generation Request"]
    CHECK_GPU{"use_gpu and CUDA_AVAILABLE?"}
    TRY_GPU["Try forward_gpu()"]
    GPU_ERROR{"GPU Error?"}
    WARN["gr.Warning(str(e))"]
    INFO["gr.Info('Retrying with CPU')"]
    CPU_FALLBACK["models[False](ps, ref_s, speed)"]
    CPU_DIRECT["models[False](ps, ref_s, speed)"]
    CPU_ERROR{"CPU Error?"}
    RAISE_ERROR["raise gr.Error(e)"]
    SUCCESS["Return audio"]
    
    START --> CHECK_GPU
    CHECK_GPU -->|Yes| TRY_GPU
    CHECK_GPU -->|No| CPU_DIRECT
    
    TRY_GPU --> GPU_ERROR
    GPU_ERROR -->|Error| WARN
    GPU_ERROR -->|Success| SUCCESS
    
    WARN --> INFO
    INFO --> CPU_FALLBACK
    CPU_FALLBACK --> SUCCESS
    
    CPU_DIRECT --> CPU_ERROR
    CPU_ERROR -->|Error| RAISE_ERROR
    CPU_ERROR -->|Success| SUCCESS
```

**Sources:** [demo/app.py:24-36](), [demo/app.py:56-67]()

## User Interface Components

The Gradio interface is organized into two main tabs with shared input controls:

```mermaid
flowchart TD
    subgraph "Shared Input Controls"
        TEXT_INPUT["text: gr.Textbox<br/>Input Text"]
        VOICE_SELECT["voice: gr.Dropdown<br/>CHOICES.items()"]
        GPU_SELECT["use_gpu: gr.Dropdown<br/>ZeroGPU/CPU"]
        SPEED_CTRL["speed: gr.Slider<br/>0.5-2.0"]
        RANDOM_BTN["random_btn: gr.Button<br/>🎲 Random Quote"]
        GATSBY_BTN["gatsby_btn: gr.Button<br/>🥂 Gatsby"]
        FRANK_BTN["frankenstein_btn: gr.Button<br/>💀 Frankenstein"]
    end
    
    subgraph "Generate Tab"
        GEN_AUDIO["out_audio: gr.Audio<br/>autoplay=True"]
        GEN_BTN["generate_btn: gr.Button<br/>Primary"]
        TOKEN_OUT["out_ps: gr.Textbox<br/>Token Output"]
        TOKEN_BTN["tokenize_btn: gr.Button<br/>Secondary"]
        TOKEN_NOTE["TOKEN_NOTE: Markdown<br/>Pronunciation Guide"]
    end
    
    subgraph "Stream Tab"
        STREAM_AUDIO["out_stream: gr.Audio<br/>streaming=True"]
        STREAM_BTN["stream_btn: gr.Button<br/>Primary"]
        STOP_BTN["stop_btn: gr.Button<br/>Stop Variant"]
        STREAM_NOTE["STREAM_NOTE: Markdown<br/>Bug Warning"]
        DUP_BTN["gr.DuplicateButton()"]
    end
    
    TEXT_INPUT --> GEN_BTN
    TEXT_INPUT --> STREAM_BTN
    VOICE_SELECT --> GEN_BTN
    VOICE_SELECT --> STREAM_BTN
    SPEED_CTRL --> GEN_BTN
    SPEED_CTRL --> STREAM_BTN
    GPU_SELECT --> GEN_BTN
    GPU_SELECT --> STREAM_BTN
    
    GEN_BTN --> GEN_AUDIO
    TOKEN_BTN --> TOKEN_OUT
    STREAM_BTN --> STREAM_AUDIO
```

**Sources:** [demo/app.py:130-149](), [demo/app.py:152-171]()

## Sample Text Integration

The demo includes pre-loaded sample texts accessible through dedicated buttons:

| Button | Source File | Function | Content Type |
|--------|-------------|----------|--------------|
| 🎲 Random Quote | `en.txt` | `get_random_quote()` | Single random quote |
| 🥂 Gatsby | `gatsby5k.md` | `get_gatsby()` | Literary excerpt |
| 💀 Frankenstein | `frankenstein5k.md` | `get_frankenstein()` | Literary excerpt |

```mermaid
flowchart LR
    subgraph "Sample Text Sources"
        EN_TXT["en.txt"]
        GATSBY["gatsby5k.md"]
        FRANK["frankenstein5k.md"]
    end
    
    subgraph "Loading Functions"
        RANDOM["get_random_quote()"]
        GATSBY_FN["get_gatsby()"]
        FRANK_FN["get_frankenstein()"]
    end
    
    subgraph "UI Buttons"
        RANDOM_BTN["🎲 Random Quote 💬"]
        GATSBY_BTN["🥂 Gatsby 📕"]
        FRANK_BTN["💀 Frankenstein 📗"]
    end
    
    EN_TXT --> RANDOM
    GATSBY --> GATSBY_FN
    FRANK --> FRANK_FN
    
    RANDOM --> RANDOM_BTN
    GATSBY_FN --> GATSBY_BTN
    FRANK_FN --> FRANK_BTN
```

**Sources:** [demo/app.py:73-85](), [demo/app.py:166-174]()

## Deployment Configuration

The demo is configured for deployment on HuggingFace Spaces with the following specifications:

| Configuration | Value | Purpose |
|---------------|--------|---------|
| `sdk` | `gradio` | Gradio framework |
| `sdk_version` | `5.12.0` | Specific Gradio version |
| `app_file` | `app.py` | Entry point |
| `license` | `apache-2.0` | Open source license |
| `disable_embedding` | `true` | Prevents iframe embedding |

The application launches with API access enabled:

```python
app.queue(api_open=API_OPEN).launch(
    server_name="0.0.0.0", 
    server_port=40001, 
    show_api=API_OPEN
)
```

**Sources:** [demo/README.md:1-15](), [demo/app.py:181-182](), [demo/requirements.txt:1-4]()

---

# Page: JavaScript Demo

# JavaScript Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro.js/demo/README.md](kokoro.js/demo/README.md)
- [kokoro.js/demo/package-lock.json](kokoro.js/demo/package-lock.json)
- [kokoro.js/demo/vite.config.js](kokoro.js/demo/vite.config.js)

</details>



This document covers the React-based browser demo application for the Kokoro text-to-speech system. The demo showcases client-side TTS synthesis using the `kokoro-js` library and runs entirely in the browser without server dependencies. For information about the Python-based Gradio demo, see [Python Demo](#7.1).

## Overview

The JavaScript demo is a React + Vite application that demonstrates browser-based text-to-speech synthesis using the Kokoro model. The application loads ONNX models directly in the browser and performs inference using Web Workers, providing a responsive user interface for real-time speech generation.

**Demo Architecture**

```mermaid
graph TB
    subgraph "Browser Environment"
        REACT["React Application<br/>kokoro-web"]
        UI["User Interface<br/>Text Input & Controls"]
        KOKORO_JS["kokoro-js Library<br/>TTS Engine"]
        TRANSFORMERS["@huggingface/transformers<br/>ONNX Runtime"]
        WORKERS["Web Workers<br/>Background Processing"]
    end
    
    subgraph "External Resources"
        HF_MODELS["Hugging Face Hub<br/>onnx-community/Kokoro-82M-ONNX"]
        STATIC_ASSETS["Static Assets<br/>Voices & Models"]
    end
    
    subgraph "Build System"
        VITE["Vite Bundler<br/>ES Modules"]
        BUILD_OUTPUT["Static Build<br/>Deployable Assets"]
    end
    
    UI --> REACT
    REACT --> KOKORO_JS
    KOKORO_JS --> TRANSFORMERS
    TRANSFORMERS --> WORKERS
    KOKORO_JS --> HF_MODELS
    KOKORO_JS --> STATIC_ASSETS
    
    VITE --> REACT
    VITE --> BUILD_OUTPUT
    
    style REACT fill:#e1f5fe
    style KOKORO_JS fill:#fff3e0
    style VITE fill:#f3e5f5
```

Sources: [kokoro.js/demo/README.md:19-21](), [kokoro.js/demo/package-lock.json:1-50]()

## Application Structure

The demo application follows a standard React + Vite project structure with specific configurations for browser-based TTS processing.

**Component Dependencies**

```mermaid
graph TD
    subgraph "Package Dependencies"
        MAIN_PKG["kokoro-web@0.0.0<br/>Main Application"]
        KOKORO_PKG["kokoro-js@1.2.1<br/>TTS Library"]
        REACT_PKG["react@18.3.1<br/>UI Framework"]
        MOTION_PKG["motion@11.12.0<br/>Animations"]
    end
    
    subgraph "Build Dependencies"
        VITE_PKG["vite@6.0.1<br/>Build Tool"]
        REACT_PLUGIN["@vitejs/plugin-react@4.3.4<br/>React Support"]
        ESLINT_PKG["eslint@9.15.0<br/>Code Quality"]
        TAILWIND_PKG["tailwindcss@3.4.15<br/>Styling"]
    end
    
    subgraph "Kokoro Dependencies"
        TRANSFORMERS_PKG["@huggingface/transformers@3.5.1<br/>ML Runtime"]
        PHONEMIZER_PKG["phonemizer@1.2.1<br/>Text Processing"]
    end
    
    MAIN_PKG --> KOKORO_PKG
    MAIN_PKG --> REACT_PKG
    MAIN_PKG --> MOTION_PKG
    
    KOKORO_PKG --> TRANSFORMERS_PKG
    KOKORO_PKG --> PHONEMIZER_PKG
    
    VITE_PKG --> REACT_PLUGIN
    MAIN_PKG --> VITE_PKG
    
    style MAIN_PKG fill:#e1f5fe
    style KOKORO_PKG fill:#fff3e0
    style VITE_PKG fill:#f3e5f5
```

Sources: [kokoro.js/demo/package-lock.json:7-31](), [kokoro.js/demo/package-lock.json:32-48]()

## Build Configuration

The Vite configuration is optimized for browser-based machine learning workloads with specific settings for Web Worker support and modern JavaScript features.

### Vite Settings

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `plugins` | `[react()]` | React JSX transformation |
| `worker.format` | `"es"` | ES modules in Web Workers |
| `build.target` | `"esnext"` | Modern JavaScript features |

```mermaid
flowchart LR
    subgraph "Build Process"
        SRC["Source Files<br/>React Components"]
        VITE_CONFIG["vite.config.js<br/>Build Configuration"]
        BUNDLER["Vite Bundler<br/>ES Module Processing"]
        OUTPUT["Static Output<br/>Browser-Ready Assets"]
    end
    
    subgraph "Worker Support"
        WORKER_CONFIG["worker.format: 'es'<br/>ES Module Workers"]
        WORKER_FILES["Web Worker Scripts<br/>TTS Processing"]
    end
    
    SRC --> VITE_CONFIG
    VITE_CONFIG --> BUNDLER
    BUNDLER --> OUTPUT
    
    WORKER_CONFIG --> BUNDLER
    WORKER_FILES --> OUTPUT
    
    style VITE_CONFIG fill:#e1f5fe
    style BUNDLER fill:#fff3e0
```

The `worker.format: "es"` setting enables ES module support in Web Workers, which is required for the `@huggingface/transformers` library to load ONNX models in background threads.

Sources: [kokoro.js/demo/vite.config.js:1-11]()

## Deployment Configuration

The demo is configured for deployment on Hugging Face Spaces with specific CORS headers required for browser-based ML inference.

### Hugging Face Spaces Configuration

| Header | Value | Purpose |
|--------|-------|---------|
| `cross-origin-embedder-policy` | `require-corp` | Enables SharedArrayBuffer |
| `cross-origin-opener-policy` | `same-origin` | Isolates browsing context |
| `cross-origin-resource-policy` | `cross-origin` | Allows cross-origin resources |

**Deployment Pipeline**

```mermaid
flowchart TD
    subgraph "Source"
        REPO["kokoro Repository<br/>GitHub"]
        DEMO_DIR["kokoro.js/demo/<br/>Demo Application"]
    end
    
    subgraph "Build Process"
        NPM_BUILD["npm run build<br/>Vite Build"]
        STATIC_FILES["Static Assets<br/>HTML, JS, CSS"]
    end
    
    subgraph "Deployment Target"
        HF_SPACES["Hugging Face Spaces<br/>Static SDK"]
        CORS_HEADERS["CORS Headers<br/>ML Workload Support"]
        MODEL_ACCESS["Model Access<br/>onnx-community/Kokoro-82M-ONNX"]
    end
    
    REPO --> DEMO_DIR
    DEMO_DIR --> NPM_BUILD
    NPM_BUILD --> STATIC_FILES
    STATIC_FILES --> HF_SPACES
    
    HF_SPACES --> CORS_HEADERS
    HF_SPACES --> MODEL_ACCESS
    
    style DEMO_DIR fill:#e1f5fe
    style HF_SPACES fill:#fff3e0
    style MODEL_ACCESS fill:#f3e5f5
```

The CORS headers are essential for enabling SharedArrayBuffer and cross-origin resource loading, which are required for ONNX model inference in the browser.

Sources: [kokoro.js/demo/README.md:1-17]()

## Integration with Kokoro Ecosystem

The JavaScript demo serves as a client-side interface to the broader Kokoro TTS ecosystem, demonstrating browser-native speech synthesis capabilities.

**System Integration**

```mermaid
graph TB
    subgraph "Demo Application Layer"
        REACT_APP["React Demo App<br/>User Interface"]
        STATE_MGMT["State Management<br/>Text Input & Audio Output"]
    end
    
    subgraph "Kokoro JavaScript Layer"
        KOKORO_JS_API["KokoroTTS Class<br/>Main API"]
        VOICE_MGMT["Voice Management<br/>voices.js"]
        TEXT_SPLIT["Text Splitting<br/>splitter.js"]
        PHONEMIZE["Text Processing<br/>phonemize.js"]
    end
    
    subgraph "Runtime Layer"
        TRANSFORMERS_RT["Transformers.js Runtime<br/>ONNX Inference"]
        WEB_WORKERS["Web Worker Pool<br/>Background Processing"]
        AUDIO_CONTEXT["Web Audio API<br/>Audio Playback"]
    end
    
    subgraph "Model Resources"
        ONNX_MODELS["ONNX Models<br/>Hugging Face Hub"]
        VOICE_DATA["Voice Configurations<br/>Language Support"]
    end
    
    REACT_APP --> STATE_MGMT
    STATE_MGMT --> KOKORO_JS_API
    
    KOKORO_JS_API --> VOICE_MGMT
    KOKORO_JS_API --> TEXT_SPLIT
    KOKORO_JS_API --> PHONEMIZE
    
    KOKORO_JS_API --> TRANSFORMERS_RT
    TRANSFORMERS_RT --> WEB_WORKERS
    TRANSFORMERS_RT --> AUDIO_CONTEXT
    
    TRANSFORMERS_RT --> ONNX_MODELS
    VOICE_MGMT --> VOICE_DATA
    
    style REACT_APP fill:#e1f5fe
    style KOKORO_JS_API fill:#fff3e0
    style TRANSFORMERS_RT fill:#f3e5f5
```

Sources: [kokoro.js/demo/README.md:19-21](), [kokoro.js/demo/package-lock.json:32-48]()

## Development Workflow

The demo follows a multi-stage development process that requires building the `kokoro-js` library before setting up the demo application.

### Build Dependencies

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant KOKORO_JS as "kokoro.js Package"
    participant DEMO as "Demo Application"
    participant NPM as "NPM Registry"
    
    DEV->>KOKORO_JS: npm i && npm run build
    KOKORO_JS->>KOKORO_JS: Generate dist/ output
    
    DEV->>DEMO: cd demo && npm i
    DEMO->>KOKORO_JS: Local dependency link
    DEMO->>NPM: Install React dependencies
    
    DEV->>DEMO: npm run dev
    DEMO->>DEMO: Start Vite dev server
    DEMO-->>DEV: http://localhost:5173
```

The demo depends on the locally built `kokoro-js` package using a file reference (`"kokoro-js": "file:.."`), requiring the parent package to be built before the demo can run.

Sources: [kokoro.js/demo/README.md:27-56](), [kokoro.js/demo/package-lock.json:11]()