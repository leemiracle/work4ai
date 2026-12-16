<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/chatterbox · page 5 S3Gen Model Architecture · fetched 2026-11-19 -->

# S3Gen Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/__init__.py](src/chatterbox/models/__init__.py)
- [src/chatterbox/models/s3gen/configs.py](src/chatterbox/models/s3gen/configs.py)
- [src/chatterbox/models/s3gen/s3gen.py](src/chatterbox/models/s3gen/s3gen.py)
- [src/chatterbox/models/utils.py](src/chatterbox/models/utils.py)

</details>



The S3Gen model architecture implements a two-stage speech synthesis pipeline that converts S3 speech tokens into high-quality audio waveforms. This system is the core synthesis engine for both text-to-speech and voice conversion in ChatterboxTTS, operating at a 24kHz sample rate with support for streaming inference.

The architecture consists of two main components: conditional flow matching for token-to-mel conversion (`S3Token2Mel`) and neural vocoding for mel-to-waveform synthesis (`S3Token2Wav`). The system integrates multiple neural models including speaker encoders, conformer encoders, and conditional decoders.

For high-level pipeline and sample rate details, see [S3Gen Overview and Pipeline](#5.1). For flow matching implementation details, see [Flow Matching and Diffusion](#5.2). For decoder architecture specifics, see [CausalMaskedDiffWithXvec Decoder](#5.3).

## System Architecture Overview

S3Gen Architecture with Code Entity Mapping

```mermaid
graph TB
    subgraph "S3Gen Pipeline Classes"
        S3Token2Mel["S3Token2Mel<br/>s3gen.py:47-210"]
        S3Token2Wav["S3Token2Wav<br/>s3gen.py:212-306<br/>extends S3Token2Mel"]
    end
    
    subgraph "Input Processing"
        speech_tokens["speech_tokens: torch.LongTensor<br/>[B, T] S3 tokens"]
        ref_wav["ref_wav: torch.Tensor<br/>[B, samples] reference audio"]
        ref_sr["ref_sr: int<br/>reference sample rate"]
    end
    
    subgraph "Neural Components"
        S3Tokenizer_comp["self.tokenizer<br/>S3Tokenizer('speech_tokenizer_v2_25hz')"]
        CAMPPlus_comp["self.speaker_encoder<br/>CAMPPlus()"]
        UpsampleConformerEncoder_comp["encoder<br/>UpsampleConformerEncoder()"]
        ConditionalDecoder_comp["estimator<br/>ConditionalDecoder()"]
        CausalConditionalCFM_comp["decoder<br/>CausalConditionalCFM()"]
        CausalMaskedDiffWithXvec_comp["self.flow<br/>CausalMaskedDiffWithXvec()"]
        HiFTGenerator_comp["self.mel2wav<br/>HiFTGenerator()"]
    end
    
    subgraph "Output Tensors"
        output_mels["output_mels<br/>[B, 80, T*2] mel spectrograms"]
        output_wavs["output_wavs<br/>[B, samples] @ S3GEN_SR=24000"]
    end
    
    speech_tokens --> S3Token2Mel
    ref_wav --> S3Token2Mel
    ref_sr --> S3Token2Mel
    
    S3Token2Mel --> S3Tokenizer_comp
    S3Token2Mel --> CAMPPlus_comp
    S3Token2Mel --> UpsampleConformerEncoder_comp
    S3Token2Mel --> ConditionalDecoder_comp
    S3Token2Mel --> CausalConditionalCFM_comp
    S3Token2Mel --> CausalMaskedDiffWithXvec_comp
    
    S3Token2Mel --> output_mels
    S3Token2Wav --> HiFTGenerator_comp
    S3Token2Wav --> output_wavs
```

Key Method Signatures

```mermaid
graph LR
    subgraph "S3Token2Mel Methods"
        embed_ref["embed_ref(ref_wav, ref_sr)<br/>→ dict[str, torch.Tensor]"]
        forward_mel["forward(speech_tokens, ref_wav, ref_sr)<br/>→ torch.Tensor"]
    end
    
    subgraph "S3Token2Wav Methods"
        forward_wav["forward(speech_tokens, ref_wav, ref_sr)<br/>→ torch.Tensor"]
        inference["inference(speech_tokens, ref_wav, ref_sr)<br/>→ tuple[torch.Tensor, torch.Tensor]"]
        flow_inference["flow_inference(...)<br/>→ torch.Tensor"]
        hift_inference["hift_inference(speech_feat)<br/>→ tuple[torch.Tensor, torch.Tensor]"]
    end
    
    embed_ref --> forward_mel
    forward_mel --> forward_wav
    forward_wav --> inference
    inference --> flow_inference
    inference --> hift_inference
```

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:47-306](), [src/chatterbox/models/s3gen/const.py:1-2]()

## Core Classes

### S3Token2Mel Class

The `S3Token2Mel` class implements conditional flow matching to convert S3 speech tokens to mel-spectrograms [src/chatterbox/models/s3gen/s3gen.py:47-49](). This class serves as the base for the complete synthesis pipeline.

| Component Instance | Class/Function | Configuration Details |
|-------------------|----------------|----------------------|
| `self.tokenizer` | `S3Tokenizer` | `"speech_tokenizer_v2_25hz"` model [src/chatterbox/models/s3gen/s3gen.py:55-55]() |
| `self.mel_extractor` | `mel_spectrogram` | Function for 24kHz mel extraction [src/chatterbox/models/s3gen/s3gen.py:56-56]() |
| `self.speaker_encoder` | `CAMPPlus` | Speaker embedding model with `memory_efficient=False` [src/chatterbox/models/s3gen/s3gen.py:57-61]() |
| `encoder` | `UpsampleConformerEncoder` | `output_size=512, attention_heads=8, num_blocks=6` [src/chatterbox/models/s3gen/s3gen.py:64-79]() |
| `estimator` | `ConditionalDecoder` | `in_channels=320, out_channels=80, n_blocks=4, num_mid_blocks=12` [src/chatterbox/models/s3gen/s3gen.py:81-93]() |
| `decoder` | `CausalConditionalCFM` | `spk_emb_dim=80, cfm_params=CFM_PARAMS` [src/chatterbox/models/s3gen/s3gen.py:95-99]() |
| `self.flow` | `CausalMaskedDiffWithXvec` | Combines encoder and CFM decoder [src/chatterbox/models/s3gen/s3gen.py:101-104]() |

S3Token2Mel.forward() Execution Flow

```mermaid
graph TB
    subgraph "forward() Method Flow"
        forward_start["forward(speech_tokens, ref_wav, ref_sr)"]
        
        ref_check["ref_dict is None?"]
        embed_ref_call["self.embed_ref(ref_wav, ref_sr)"]
        ref_dict_cast["Cast ref_dict tensors to device"]
        
        reshape_tokens["speech_tokens.unsqueeze(0) if needed"]
        token_lens["speech_token_lens = torch.LongTensor([tokens.size(1)])"]
        
        flow_inference["self.flow.inference(<br/>token=speech_tokens,<br/>token_len=speech_token_lens,<br/>**ref_dict)"]
        
        return_mels["return output_mels"]
    end
    
    forward_start --> ref_check
    ref_check -->|Yes| embed_ref_call
    ref_check -->|No| ref_dict_cast
    embed_ref_call --> reshape_tokens
    ref_dict_cast --> reshape_tokens
    reshape_tokens --> token_lens
    token_lens --> flow_inference
    flow_inference --> return_mels
```

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:47-210](), [src/chatterbox/models/s3gen/configs.py:3-10]()

### S3Token2Wav Class

The `S3Token2Wav` class extends `S3Token2Mel` by adding a neural vocoder stage to produce final audio waveforms [src/chatterbox/models/s3gen/s3gen.py:212-214](). This class implements the complete token-to-waveform pipeline.

| Additional Component | Class/Function | Purpose |
|--------------------|----------------|---------|
| `f0_predictor` | `ConvRNNF0Predictor` | F0 contour prediction [src/chatterbox/models/s3gen/s3gen.py:221-221]() |
| `self.mel2wav` | `HiFTGenerator` | Neural source-filter vocoder [src/chatterbox/models/s3gen/s3gen.py:222-226]() |
| `self.trim_fade` | `torch.Tensor` | Fade-in buffer for artifact reduction [src/chatterbox/models/s3gen/s3gen.py:233-237]() |

S3Token2Wav Architecture

```mermaid
graph TB
    subgraph "S3Token2Wav Architecture"
        PARENT["S3Token2Mel<br/>Inherits CFM Pipeline"]
        F0PRED["ConvRNNF0Predictor<br/>F0 Prediction"]
        HIFT["HiFTGenerator<br/>Neural Source Filter"]
        FADE["trim_fade Buffer<br/>Artifact Reduction"]
    end
    
    subgraph "Forward Pass Flow"
        TOKENS["speech_tokens"]
        SUPER["super().forward()<br/>Get Mel Spectrograms"]
        VOCODER["mel2wav.inference()<br/>HiFT Generation"]
        TRIM["Fade In Processing<br/>output_wavs *= trim_fade"]
        WAVEFORM["output_wavs<br/>[B, samples] @ 24kHz"]
    end
    
    TOKENS --> SUPER
    SUPER --> VOCODER
    VOCODER --> TRIM
    TRIM --> WAVEFORM
    
    PARENT --> SUPER
    F0PRED --> HIFT
    HIFT --> VOCODER
    FADE --> TRIM
```

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:212-306]()

## Data Flow and Sample Rate Management

The S3Gen pipeline manages multiple sample rates and tensor formats throughout the processing chain.

| Processing Stage | Input Format | Sample Rate Constants | Output Format |
|-----------------|-------------|----------------------|---------------|
| Reference Input | `ref_wav: torch.Tensor` | Variable → `S3_SR=16000` / `S3GEN_SR=24000` | Multi-rate tensors |
| Speaker Encoding | 16kHz audio | `S3_SR` | `ref_x_vector: torch.Tensor` |
| Speech Tokenization | 16kHz audio | `S3_SR` | `ref_speech_tokens: torch.LongTensor` |
| Mel Extraction | 24kHz audio | `S3GEN_SR` | `ref_mels_24: torch.Tensor` |
| Flow Matching | Tokens + embeddings | Token rate (25Hz) | Mel spectrograms (50Hz) |
| Vocoding | Mel spectrograms | `S3GEN_SR` equivalent | `output_wavs @ S3GEN_SR` |

Sample Rate Processing with get_resampler()

```mermaid
graph TB
    subgraph "embed_ref() Sample Rate Handling"
        ref_wav_input["ref_wav: torch.Tensor<br/>@ ref_sr"]
        
        get_resampler_16["get_resampler(ref_sr, S3_SR, device)<br/>→ ta.transforms.Resample"]
        get_resampler_24["get_resampler(ref_sr, S3GEN_SR, device)<br/>→ ta.transforms.Resample"]
        
        ref_wav_16["ref_wav_16<br/>@ S3_SR = 16000"]
        ref_wav_24["ref_wav_24<br/>@ S3GEN_SR = 24000"]
        
        speaker_inference["self.speaker_encoder.inference(ref_wav_16)<br/>→ ref_x_vector"]
        tokenizer_call["self.tokenizer(ref_wav_16)<br/>→ ref_speech_tokens, ref_speech_token_lens"]
        mel_extract["self.mel_extractor(ref_wav_24)<br/>→ ref_mels_24"]
    end
    
    ref_wav_input --> get_resampler_16
    ref_wav_input --> get_resampler_24
    
    get_resampler_16 --> ref_wav_16
    get_resampler_24 --> ref_wav_24
    
    ref_wav_16 --> speaker_inference
    ref_wav_16 --> tokenizer_call
    ref_wav_24 --> mel_extract
```

**Sources:** [src/chatterbox/models/s3gen/const.py:1-2](), [src/chatterbox/models/s3gen/s3gen.py:42-44](), [src/chatterbox/models/s3gen/s3gen.py:127-157]()

## Reference Embedding Pipeline

The `embed_ref()` method processes reference audio to extract representations required for conditional synthesis [src/chatterbox/models/s3gen/s3gen.py:118-124](). It returns a dictionary containing all necessary conditioning information.

Reference Dictionary Schema

| Key | Type | Shape | Description |
|-----|------|-------|-------------|
| `prompt_token` | `torch.LongTensor` | `[B, T_token]` | Speech tokens from reference audio |
| `prompt_token_len` | `torch.LongTensor` | `[B]` | Length of speech tokens |
| `prompt_feat` | `torch.Tensor` | `[B, T_mel, 80]` | Mel-spectrogram features |
| `prompt_feat_len` | `torch.Tensor` or `None` | `[B]` | Length of mel features |
| `embedding` | `torch.Tensor` | `[B, spk_emb_dim]` | Speaker x-vector embedding |

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:165-171]()

## Inference Methods and Streaming Support

The `S3Token2Wav` class provides multiple inference interfaces to support different use cases, including streaming and modular processing.

### Method Signatures and Purpose

| Method | Signature | Returns | Purpose |
|--------|-----------|---------|---------|
| `forward()` | `forward(...)` | `torch.Tensor` | Training/general forward pass with fade processing [src/chatterbox/models/s3gen/s3gen.py:238-251]() |
| `inference()` | `inference(...)` | `tuple[torch.Tensor, torch.Tensor]` | Complete inference pipeline returning waveforms + sources [src/chatterbox/models/s3gen/s3gen.py:253-279]() |
| `flow_inference()` | `flow_inference(...)` | `torch.Tensor` | CFM-only inference returning mel spectrograms [src/chatterbox/models/s3gen/s3gen.py:281-294]() |
| `hift_inference()` | `hift_inference(...)` | `tuple[torch.Tensor, torch.Tensor]` | Vocoder-only inference for mel-to-waveform [src/chatterbox/models/s3gen/s3gen.py:296-306]() |

### Streaming Support with finalize Parameter

The `finalize` parameter controls streaming behavior throughout the pipeline. When `finalize=False`, the system ignores the last 3 tokens to enable real-time processing without edge artifacts [src/chatterbox/models/s3gen/s3gen.py:182-184]().

### Artifact Reduction with trim_fade

The system applies fade-in processing to reduce audio artifacts, particularly "spillover" from reference clips, by using a 20ms cosine fade-in buffer [src/chatterbox/models/s3gen/s3gen.py:233-237]().

**Sources:** [src/chatterbox/models/s3gen/s3gen.py:233-306]()

---

