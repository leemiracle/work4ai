<!-- source: DeepWiki mcp.deepwiki.com · repo espnet/espnet · page 5 TTS: Text-to-Speech Synthesis · fetched 2026-11-19 -->

# TTS: Text-to-Speech Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [espnet/nets/pytorch_backend/e2e_tts_fastspeech.py](espnet/nets/pytorch_backend/e2e_tts_fastspeech.py)
- [espnet/nets/pytorch_backend/e2e_tts_tacotron2.py](espnet/nets/pytorch_backend/e2e_tts_tacotron2.py)
- [espnet/nets/pytorch_backend/e2e_tts_transformer.py](espnet/nets/pytorch_backend/e2e_tts_transformer.py)
- [espnet/nets/pytorch_backend/e2e_vc_tacotron2.py](espnet/nets/pytorch_backend/e2e_vc_tacotron2.py)
- [espnet/nets/pytorch_backend/e2e_vc_transformer.py](espnet/nets/pytorch_backend/e2e_vc_transformer.py)
- [espnet/nets/pytorch_backend/fastspeech/duration_calculator.py](espnet/nets/pytorch_backend/fastspeech/duration_calculator.py)
- [espnet/nets/pytorch_backend/fastspeech/duration_predictor.py](espnet/nets/pytorch_backend/fastspeech/duration_predictor.py)
- [espnet/nets/pytorch_backend/fastspeech/length_regulator.py](espnet/nets/pytorch_backend/fastspeech/length_regulator.py)
- [espnet/nets/pytorch_backend/rnn/encoders.py](espnet/nets/pytorch_backend/rnn/encoders.py)
- [espnet/nets/pytorch_backend/tacotron2/cbhg.py](espnet/nets/pytorch_backend/tacotron2/cbhg.py)
- [espnet/nets/pytorch_backend/tacotron2/decoder.py](espnet/nets/pytorch_backend/tacotron2/decoder.py)
- [espnet/nets/pytorch_backend/tacotron2/encoder.py](espnet/nets/pytorch_backend/tacotron2/encoder.py)
- [espnet/nets/pytorch_backend/transformer/multi_layer_conv.py](espnet/nets/pytorch_backend/transformer/multi_layer_conv.py)
- [espnet/nets/pytorch_backend/transformer/optimizer.py](espnet/nets/pytorch_backend/transformer/optimizer.py)
- [espnet2/bin/tts_inference.py](espnet2/bin/tts_inference.py)
- [espnet2/tts/abs_tts.py](espnet2/tts/abs_tts.py)
- [espnet2/tts/espnet_model.py](espnet2/tts/espnet_model.py)
- [espnet2/tts/feats_extract/dio.py](espnet2/tts/feats_extract/dio.py)
- [espnet2/tts/feats_extract/energy.py](espnet2/tts/feats_extract/energy.py)
- [espnet2/tts/gst/style_encoder.py](espnet2/tts/gst/style_encoder.py)
- [test/espnet2/tts/feats_extract/test_dio.py](test/espnet2/tts/feats_extract/test_dio.py)
- [test/espnet2/tts/feats_extract/test_energy.py](test/espnet2/tts/feats_extract/test_energy.py)
- [test/espnet2/tts/test_fastspeech.py](test/espnet2/tts/test_fastspeech.py)
- [test/espnet2/tts/test_fastspeech2.py](test/espnet2/tts/test_fastspeech2.py)
- [test/espnet2/tts/test_tacotron2.py](test/espnet2/tts/test_tacotron2.py)
- [test/espnet2/tts/test_transformer.py](test/espnet2/tts/test_transformer.py)
- [test/test_e2e_tts_fastspeech.py](test/test_e2e_tts_fastspeech.py)
- [test/test_e2e_tts_tacotron2.py](test/test_e2e_tts_tacotron2.py)
- [test/test_e2e_tts_transformer.py](test/test_e2e_tts_transformer.py)
- [tools/installers/install_flash_attn.sh](tools/installers/install_flash_attn.sh)

</details>



This page provides a complete guide to text-to-speech (TTS) synthesis in ESPnet, covering acoustic modeling, vocoding, and end-to-end approaches. ESPnet supports both ESPnet1 (legacy) and ESPnet2 (modern) TTS implementations, with ESPnet2 providing a more modular and extensible framework.

**Key TTS Components:**
- **Acoustic Models**: Convert text to acoustic features (mel-spectrograms)
- **Vocoders**: Convert acoustic features to waveforms
- **End-to-End Models**: Directly generate waveforms from text

For training and inference workflow, see page 2.3. For recipe usage, see page 7.1.

## TTS Architecture Overview

ESPnet supports multiple TTS architectures categorized by their generation strategy:

1. **Autoregressive (AR) models** - Generate acoustic features sequentially, conditioning each frame on previous outputs
2. **Non-autoregressive (Non-AR) models** - Generate all frames in parallel for faster inference
3. **End-to-End models** - Directly generate waveforms without separate vocoder

**TTS Model Taxonomy**

```mermaid
flowchart TD
    subgraph "ESPnet TTS Architecture"
        TTS["TTS Models"]
        
        AR["Autoregressive<br/>Sequential Generation"]
        NAR["Non-Autoregressive<br/>Parallel Generation"]
        E2E["End-to-End<br/>Text-to-Waveform"]
        
        TTS --> AR
        TTS --> NAR
        TTS --> E2E
        
        AR --> Tacotron2["Tacotron2<br/>espnet/nets/pytorch_backend/<br/>e2e_tts_tacotron2.py"]
        AR --> Transformer["Transformer<br/>espnet/nets/pytorch_backend/<br/>e2e_tts_transformer.py"]
        
        NAR --> FastSpeech["FastSpeech<br/>espnet/nets/pytorch_backend/<br/>e2e_tts_fastspeech.py"]
        NAR --> FastSpeech2["FastSpeech2<br/>espnet2/tts/fastspeech2.py"]
        
        E2E --> VITS["VITS<br/>espnet2/gan_tts/vits.py"]
        E2E --> JETS["JETS<br/>espnet2/gan_tts/jets.py"]
    end
```

Sources: 
- [espnet/nets/pytorch_backend/e2e_tts_tacotron2.py]()
- [espnet/nets/pytorch_backend/e2e_tts_transformer.py]()
- [espnet/nets/pytorch_backend/e2e_tts_fastspeech.py]()
- [espnet2/tts/fastspeech2.py]()
- [espnet2/gan_tts/vits.py]()

## Common TTS Components

Most acoustic models in ESPnet follow a similar encoder-decoder structure with optional post-processing:

**Standard TTS Pipeline**

```mermaid
flowchart LR
    subgraph "Acoustic Model Pipeline"
        Input["Text Tokens"]
        
        subgraph Encoder["Text Encoder"]
            Embed["Embedding<br/>torch.nn.Embedding"]
            EncBlocks["Encoder Blocks<br/>Transformer/Conformer/LSTM"]
        end
        
        subgraph Decoder["Acoustic Decoder"]
            DecBlocks["Decoder Blocks"]
            Attn["Attention Mechanism<br/>AttLoc/AttForward/MultiHeadedAttention"]
        end
        
        subgraph PostProcessing["Post-Processing"]
            FeatOut["Linear Projection<br/>feat_out"]
            PostNet["Postnet<br/>Conv1d layers"]
        end
        
        Feats["Mel-Spectrogram<br/>before_outs/after_outs"]
        Vocoder["Vocoder<br/>Griffin-Lim/Neural"]
        Wav["Waveform"]
        
        Input --> Embed --> EncBlocks
        EncBlocks --> Attn
        DecBlocks --> Attn
        Attn --> DecBlocks
        DecBlocks --> FeatOut
        FeatOut --> Feats
        FeatOut --> PostNet --> Feats
        Feats --> Vocoder --> Wav
    end
```

**Key Shared Components:**

| Component | Class/Module | Purpose |
|-----------|-------------|---------|
| Encoder Prenet | `EncoderPrenet` | Character/phoneme embedding preprocessing |
| Decoder Prenet | `Prenet` | Acoustic feature preprocessing |
| Postnet | `Postnet` | Refines predicted spectrograms with conv layers |
| Attention | `AttLoc`, `AttForward`, `MultiHeadedAttention` | Aligns text and speech |

Sources: 
- [espnet/nets/pytorch_backend/tacotron2/encoder.py:19-173]()
- [espnet/nets/pytorch_backend/tacotron2/decoder.py:94-147]()
- [espnet/nets/pytorch_backend/tacotron2/decoder.py:149-252]()
- [espnet/nets/pytorch_backend/rnn/attentions.py]()

## Autoregressive Models

### Tacotron2

Tacotron2 is a sequence-to-sequence acoustic model that generates mel-spectrograms autoregressively using attention-based alignment.

**Tacotron2 Architecture**

```mermaid
flowchart TD
    subgraph "Tacotron2 Class Structure"
        Input["Text IDs<br/>idim"]
        
        subgraph Encoder["self.enc<br/>tacotron2.encoder.Encoder"]
            Embedding["embed<br/>torch.nn.Embedding"]
            ConvLayers["convs<br/>econv_layers × Conv1d<br/>+ BatchNorm + ReLU"]
            BLSTM["blstm<br/>torch.nn.LSTM<br/>bidirectional=True"]
        end
        
        subgraph Decoder["self.dec<br/>tacotron2.decoder.Decoder"]
            DecoderPrenet["prenet<br/>Prenet(dprenet_layers)"]
            DecoderLSTM["decoder_lstm<br/>ZoneOutCell"]
            Attention["att<br/>AttLoc/AttForward/AttForwardTA"]
            FrameProj["feat_out<br/>Linear(dunits, odim*r)"]
            StopProj["prob_out<br/>Linear(dunits, r)"]
        end
        
        subgraph PostNet["self.postnet<br/>tacotron2.decoder.Postnet"]
            PostConvs["postnet_layers × Conv1d<br/>+ BatchNorm + Tanh"]
        end
        
        BeforeOuts["before_outs<br/>(B, Lmax, odim)"]
        AfterOuts["after_outs<br/>(B, Lmax, odim)"]
        StopLogits["logits<br/>(B, Lmax)"]
        
        Input --> Embedding --> ConvLayers --> BLSTM
        BLSTM --> Attention
        DecoderPrenet --> DecoderLSTM --> Attention
        Attention --> DecoderLSTM
        DecoderLSTM --> FrameProj --> BeforeOuts
        DecoderLSTM --> StopProj --> StopLogits
        BeforeOuts --> PostConvs --> AfterOuts
    end
```

**Key Implementation Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `Tacotron2` | [espnet/nets/pytorch_backend/e2e_tts_tacotron2.py:270-850]() | Main model class |
| `Encoder` | [espnet/nets/pytorch_backend/tacotron2/encoder.py:19-173]() | Character/phoneme encoder |
| `Decoder` | [espnet/nets/pytorch_backend/tacotron2/decoder.py:254-681]() | Autoregressive acoustic decoder |
| `Prenet` | [espnet/nets/pytorch_backend/tacotron2/decoder.py:94-147]() | Dropout-based bottleneck |
| `Postnet` | [espnet/nets/pytorch_backend/tacotron2/decoder.py:149-252]() | Convolutional refinement |
| `ZoneOutCell` | [espnet/nets/pytorch_backend/tacotron2/decoder.py:21-92]() | LSTM regularization |
| `AttLoc` | [espnet/nets/pytorch_backend/rnn/attentions.py]() | Location-sensitive attention |
| `GuidedAttentionLoss` | [espnet/nets/pytorch_backend/e2e_tts_tacotron2.py:22-161]() | Attention alignment loss |
| `Tacotron2Loss` | [espnet/nets/pytorch_backend/e2e_tts_tacotron2.py:163-268]() | L1 + MSE + BCE loss |

**Training and Inference:**

The `forward()` method computes:
- `l1_loss`: L1 loss on before/after outputs
- `mse_loss`: MSE loss on before/after outputs  
- `bce_loss`: Binary cross-entropy for stop token
- Optional `attn_loss`: Guided attention loss

The `inference()` method generates spectrograms autoregressively:
1. Encode input text
2. Initialize decoder state
3. For each frame: decode → predict mel + stop prob → feed back as input
4. Stop when threshold reached or max length hit
5. Apply postnet refinement

**Configuration Parameters:**

Key arguments in `add_arguments()`:
- `--reduction-factor`: Number of frames generated per decoder step (default: 1)
- `--atype`: Attention type (`location`, `forward`, `forward_ta`)
- `--use-guided-attn-loss`: Enable attention alignment loss
- `--use-cbhg`: Enable CBHG module for linear spectrogram prediction

Sources:
- [espnet/nets/pytorch_backend/e2e_tts_tacotron2.py:270-850]()
- [espnet/nets/pytorch_backend/tacotron2/decoder.py:254-681]()
- [espnet/nets/pytorch_backend/tacotron2/encoder.py:19-173]()
- [test/test_e2e_tts_tacotron2.py]()

### Transformer TTS

Transformer TTS replaces RNN layers with self-attention mechanisms for parallelizable training while maintaining autoregressive inference.

**Transformer TTS Architecture**

```mermaid
flowchart TD
    subgraph "Transformer Class Structure"
        Input["Text IDs<br/>(B, Tmax)"]
        
        subgraph EncoderSide["self.encoder<br/>transformer.encoder.Encoder"]
            EncPrenet["encoder_input_layer<br/>EncoderPrenet or Embedding"]
            EncPosEnc["embed[-1]<br/>PositionalEncoding/<br/>ScaledPositionalEncoding"]
            EncBlocks["encoders<br/>elayers × EncoderLayer"]
            EncSelfAttn["EncoderLayer.self_attn<br/>MultiHeadedAttention"]
            EncFFN["EncoderLayer.feed_forward<br/>PositionwiseFeedForward"]
        end
        
        subgraph DecoderSide["self.decoder<br/>transformer.decoder.Decoder"]
            DecPrenet["decoder_input_layer<br/>DecoderPrenet + Linear"]
            DecPosEnc["embed[-1]<br/>PositionalEncoding/<br/>ScaledPositionalEncoding"]
            DecBlocks["decoders<br/>dlayers × DecoderLayer"]
            DecSelfAttn["DecoderLayer.self_attn<br/>MultiHeadedAttention"]
            DecSrcAttn["DecoderLayer.src_attn<br/>MultiHeadedAttention"]
            DecFFN["DecoderLayer.feed_forward"]
        end
        
        subgraph Output["Output Layers"]
            FeatOut["self.feat_out<br/>Linear(adim, odim*r)"]
            ProbOut["self.prob_out<br/>Linear(adim, r)"]
            PostnetLayer["self.postnet<br/>Postnet or None"]
        end
        
        BeforeOuts["before_outs<br/>(B, Lmax, odim)"]
        AfterOuts["after_outs<br/>(B, Lmax, odim)"]
        Logits["logits<br/>(B, Lmax)"]
        
        Input --> EncPrenet --> EncPosEnc --> EncBlocks
        EncBlocks --> EncSelfAttn --> EncFFN
        
        DecPrenet --> DecPosEnc --> DecBlocks
        DecBlocks --> DecSelfAttn --> DecSrcAttn --> DecFFN
        EncBlocks --> DecSrcAttn
        
        DecBlocks --> FeatOut --> BeforeOuts
        DecBlocks --> ProbOut --> Logits
        BeforeOuts --> PostnetLayer --> AfterOuts
    end
```

**Key Implementation Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `Transformer` | [espnet/nets/pytorch_backend/e2e_tts_transformer.py:120-977]() | Main TTS model |
| `Encoder` | [espnet/nets/pytorch_backend/transformer/encoder.py]() | Text encoder with self-attention |
| `Decoder` | [espnet/nets/pytorch_backend/transformer/decoder.py]() | Autoregressive decoder |
| `EncoderPrenet` | [espnet/nets/pytorch_backend/tacotron2/encoder.py]() | Conv + BLSTM preprocessing |
| `DecoderPrenet` | [espnet/nets/pytorch_backend/tacotron2/decoder.py:94-147]() | Linear + dropout preprocessing |
| `MultiHeadedAttention` | [espnet/nets/pytorch_backend/transformer/attention.py]() | Self/cross attention |
| `PositionalEncoding` | [espnet/nets/pytorch_backend/transformer/embedding.py]() | Fixed positional encoding |
| `ScaledPositionalEncoding` | [espnet/nets/pytorch_backend/transformer/embedding.py]() | Learnable-scale positional encoding |
| `GuidedMultiHeadAttentionLoss` | [espnet/nets/pytorch_backend/e2e_tts_transformer.py:35-73]() | Multi-head guided attention loss |
| `TransformerLoss` | [espnet/nets/pytorch_backend/e2e_tts_transformer.py:15]() | Reuses `Tacotron2Loss` |

**Training Forward Pass:**

The `forward()` method ([espnet/nets/pytorch_backend/e2e_tts_transformer.py:697-849]()):
1. Encode text: `hs, h_masks = self.encoder(xs, x_masks)`
2. Integrate speaker embedding if provided
3. Apply reduction factor to target frames if r > 1
4. Add first zero frame, remove last frame for autoregressive input
5. Decode: `zs, _ = self.decoder(ys_in, y_masks, hs, h_masks)`
6. Project to features: `before_outs = self.feat_out(zs)`
7. Predict stop token: `logits = self.prob_out(zs)`
8. Refine with postnet: `after_outs = before_outs + self.postnet(...)`
9. Calculate losses (L1/L2 + BCE + optional guided attention)

**Autoregressive Inference:**

The `inference()` method ([espnet/nets/pytorch_backend/e2e_tts_transformer.py:851-977]()):
1. Encode: `hs, _ = self.encoder(xs, None)`
2. Initialize: `ys = hs.new_zeros(1, 1, self.odim)`
3. Autoregressive loop:
   - Forward one step: `z, z_cache = self.decoder.forward_one_step(ys, y_masks, hs, cache=z_cache)`
   - Generate frame: `outs += [self.feat_out(z).view(r, odim)]`
   - Predict stop: `probs += [torch.sigmoid(self.prob_out(z))[0]]`
   - Append output to input: `ys = torch.cat((ys, outs[-1][-1].view(1, 1, odim)), dim=1)`
4. Stop when probability threshold reached or max length hit
5. Apply postnet refinement

**Key Configuration:**

Arguments defined in `add_arguments()` ([espnet/nets/pytorch_backend/e2e_tts_transformer.py:133-440]()):
- `--use-scaled-pos-enc`: Use trainable scaled positional encoding (default: True)
- `--reduction-factor`: Frame reduction factor (default: 1)
- `--use-guided-attn-loss`: Enable guided attention loss
- `--modules-applied-guided-attn`: Which modules to apply guided attention to

Sources:
- [espnet/nets/pytorch_backend/e2e_tts_transformer.py:120-977]()
- [espnet/nets/pytorch_backend/transformer/encoder.py]()
- [espnet/nets/pytorch_backend/transformer/decoder.py]()
- [test/test_e2e_tts_transformer.py]()

## Non-Autoregressive Models

### FastSpeech

FastSpeech is a feed-forward (non-autoregressive) TTS model that generates spectrograms in parallel by predicting phoneme durations and expanding the sequence accordingly.

**FastSpeech Architecture**

```mermaid
flowchart TD
    subgraph "FeedForwardTransformer Class"
        Input["Text IDs<br/>(B, Tmax)"]
        
        subgraph EncoderPart["self.encoder<br/>transformer.encoder.Encoder"]
            EncEmbed["encoder_input_layer<br/>torch.nn.Embedding"]
            EncPosEnc["PositionalEncoding/<br/>ScaledPositionalEncoding"]
            EncFFT["num_blocks × EncoderLayer<br/>self_attn + feed_forward"]
        end
        
        subgraph DurationPart["self.duration_predictor<br/>DurationPredictor"]
            DPConv["n_layers × Conv1d<br/>+ ReLU + LayerNorm<br/>+ Dropout"]
            DPLinear["Linear(n_chans, 1)"]
        end
        
        subgraph LengthReg["self.length_regulator<br/>LengthRegulator"]
            Expand["expand()<br/>repeat based on durations"]
        end
        
        subgraph DecoderPart["self.decoder<br/>transformer.encoder.Encoder"]
            DecPosEnc["PositionalEncoding/<br/>ScaledPositionalEncoding"]
            DecFFT["num_blocks × EncoderLayer"]
        end
        
        subgraph OutputPart["Output Layers"]
            FeatOut["self.feat_out<br/>Linear(adim, odim*r)"]
            PostnetOpt["self.postnet<br/>Postnet or None"]
        end
        
        Durations["Predicted Durations<br/>d_outs (B, Tmax)"]
        BeforeOuts["before_outs<br/>(B, Lmax, odim)"]
        AfterOuts["after_outs<br/>(B, Lmax, odim)"]
        
        Input --> EncEmbed --> EncPosEnc --> EncFFT
        EncFFT --> DPConv --> DPLinear --> Durations
        EncFFT --> Expand
        Durations --> Expand
        Expand --> DecPosEnc --> DecFFT --> FeatOut --> BeforeOuts
        BeforeOuts --> PostnetOpt --> AfterOuts
    end
```

**Key Implementation Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `FeedForwardTransformer` | [espnet/nets/pytorch_backend/e2e_tts_fastspeech.py:112-866]() | Main FastSpeech model |
| `DurationPredictor` | [espnet/nets/pytorch_backend/fastspeech/duration_predictor.py:14-119]() | Predicts phoneme durations |
| `LengthRegulator` | [espnet/nets/pytorch_backend/fastspeech/length_regulator.py:16-82]() | Expands sequence by durations |
| `DurationCalculator` | [espnet/nets/pytorch_backend/fastspeech/duration_calculator.py:15-112]() | Extracts durations from teacher |
| `FeedForwardTransformerLoss` | [espnet/nets/pytorch_backend/e2e_tts_fastspeech.py:34-110]() | L1 + duration loss |

**Training with Knowledge Distillation:**

FastSpeech requires a pre-trained teacher model (Tacotron2 or Transformer TTS):

1. **Teacher Training**: Train autoregressive model
2. **Duration Extraction**: Use `DurationCalculator` to extract attention-based durations
3. **Student Training**: Train FastSpeech with extracted durations

The `_forward()` method ([espnet/nets/pytorch_backend/e2e_tts_fastspeech.py:567-626]()):
- **Training mode**: 
  - Extracts durations from teacher: `ds = self.duration_calculator(xs, ilens, ys, olens, spembs)`
  - Predicts durations: `d_outs = self.duration_predictor(hs, d_masks)`
  - Expands by ground truth durations: `hs = self.length_regulator(hs, ds)`
- **Inference mode**:
  - Predicts durations: `d_outs = self.duration_predictor.inference(hs, d_masks)`
  - Expands by predicted durations with speed control: `hs = self.length_regulator(hs, d_outs, alpha)`

**Speed Control:**

The `alpha` parameter in inference controls speech speed:
- `alpha < 1.0`: Faster speech (shorter durations)
- `alpha = 1.0`: Normal speed
- `alpha > 1.0`: Slower speech (longer durations)

**Configuration:**

Key arguments in `add_arguments()` ([espnet/nets/pytorch_backend/e2e_tts_fastspeech.py:127-375]()):
- `--teacher-model`: Path to pre-trained teacher model
- `--transfer-encoder-from-teacher`: Initialize encoder from teacher
- `--duration-predictor-layers`: Number of duration predictor layers
- `--reduction-factor`: Frame reduction factor

Sources:
- [espnet/nets/pytorch_backend/e2e_tts_fastspeech.py:112-866]()
- [espnet/nets/pytorch_backend/fastspeech/duration_predictor.py:14-119]()
- [espnet/nets/pytorch_backend/fastspeech/length_regulator.py:16-82]()
- [test/test_e2e_tts_fastspeech.py]()

### FastSpeech2

FastSpeech2 extends FastSpeech with variance predictors for pitch and energy, enabling better prosody control without requiring a teacher model.

**FastSpeech2 Architecture (ESPnet2)**

```mermaid
flowchart TD
    subgraph "FastSpeech2 Class Structure"
        Input["Text IDs<br/>(B, T_text)"]
        
        subgraph Encoder["encoder<br/>Encoder (Transformer/Conformer)"]
            EncEmbed["embed<br/>torch.nn.Embedding"]
            EncBlocks["encoders<br/>num_blocks layers"]
        end
        
        subgraph Predictors["Variance Predictors"]
            DurPred["duration_predictor<br/>DurationPredictor"]
            PitchPred["pitch_predictor<br/>VariancePredictor"]
            EnergyPred["energy_predictor<br/>VariancePredictor"]
        end
        
        subgraph Adapters["Variance Adapters"]
            PitchEmbed["pitch_embed<br/>Embedding or Conv1d"]
            EnergyEmbed["energy_embed<br/>Embedding or Conv1d"]
        end
        
        subgraph LengthReg["length_regulator<br/>LengthRegulator"]
            Expand["Expand by durations"]
        end
        
        subgraph Decoder["decoder<br/>Encoder (Transformer/Conformer)"]
            DecBlocks["encoders<br/>num_blocks layers"]
        end
        
        Output["feat_out<br/>Linear → (B, L, odim)"]
        
        Input --> EncEmbed --> EncBlocks
        
        EncBlocks --> DurPred
        EncBlocks --> PitchPred --> PitchEmbed
        EncBlocks --> EnergyPred --> EnergyEmbed
        
        EncBlocks --> Expand
        DurPred --> Expand
        PitchEmbed --> Expand
        EnergyEmbed --> Expand
        
        Expand --> DecBlocks --> Output
    end
```

**Key Implementation Classes (ESPnet2):**

| Class | File | Purpose |
|-------|------|---------|
| `FastSpeech2` | [espnet2/tts/fastspeech2.py]() | Main FastSpeech2 model |
| `VariancePredictor` | [espnet2/tts/fastspeech2/variance_predictor.py]() | Predicts pitch/energy |
| `DurationPredictor` | [espnet2/tts/fastspeech2/duration_predictor.py]() | Predicts phoneme durations |
| `LengthRegulator` | [espnet2/tts/fastspeech2/length_regulator.py]() | Expands sequences |
| `Dio` | [espnet2/tts/feats_extract/dio.py:22-188]() | F0 extraction with DIO+Stonemask |
| `Energy` | [espnet2/tts/feats_extract/energy.py:18-140]() | Energy extraction from STFT |

**Feature Extraction:**

FastSpeech2 requires auxiliary features extracted during data preparation:

1. **Pitch (F0)**: Extracted using `Dio` class
   - Uses DIO + Stonemask algorithm from PyWorld
   - Converts to continuous F0 and log scale
   - Token-averaged or frame-level
   
2. **Energy**: Extracted using `Energy` class
   - Computes RMS energy from STFT power spectrum
   - Token-averaged or frame-level

**Training:**

The model can be trained in two modes:

1. **With Ground Truth** (`use_teacher_forcing=True`):
   - Uses ground truth durations, pitch, energy
   - Faster convergence, better quality
   
2. **Self-supervised** (`use_teacher_forcing=False`):
   - Uses predicted durations, pitch, energy
   - No need for teacher model

**Inference:**

The `inference()` method:
1. Encode text: `hs = self.encoder(text)`
2. Predict durations: `d_predicted = self.duration_predictor(hs)`
3. Predict pitch: `p_predicted = self.pitch_predictor(hs)`
4. Predict energy: `e_predicted = self.energy_predictor(hs)`
5. Convert to embeddings: `p_embs = self.pitch_embed(p_predicted)`
6. Expand: `hs = self.length_regulator(hs, d_predicted) + p_embs + e_embs`
7. Decode: `feats = self.decoder(hs)`

**Speed and Prosody Control:**

FastSpeech2 inference supports:
- `alpha`: Duration scaling (speed control)
- Manual pitch/energy override for fine-grained prosody control

Sources:
- [espnet2/tts/fastspeech2.py]()
- [espnet2/tts/feats_extract/dio.py:22-188]()
- [espnet2/tts/feats_extract/energy.py:18-140]()
- [test/espnet2/tts/test_fastspeech2.py]()

### End-to-End Models (VITS)

VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) generates waveforms directly from text using variational inference and adversarial training.

**VITS Architecture**

```mermaid
flowchart TD
    subgraph "VITS End-to-End System"
        Text["Text Input<br/>(B, T_text)"]
        
        subgraph TextEnc["text_encoder<br/>TextEncoder"]
            TextEmbed["Embedding"]
            TextBlocks["Encoder blocks"]
        end
        
        subgraph PosteriorEnc["posterior_encoder<br/>PosteriorEncoder"]
            LinearSpec["Linear Spectrogram<br/>(B, L, n_fft/2+1)"]
            WavEnc["WaveNet-style encoder"]
            Stats["Predict μ, σ"]
        end
        
        subgraph FlowModule["flow<br/>ResidualCouplingBlock"]
            Coupling["Affine coupling layers"]
            Transformation["z ~ N(μ, σ) → flow(z)"]
        end
        
        subgraph Generator["generator<br/>HiFiGANGenerator"]
            Upsample["Upsampling layers"]
            ResBlocks["Residual blocks"]
        end
        
        subgraph Discriminators["discriminator<br/>HiFiGANMultiScaleMultiPeriodDiscriminator"]
            MPD["MultiPeriodDiscriminator"]
            MSD["MultiScaleDiscriminator"]
        end
        
        Waveform["Waveform Output<br/>(B, T_wav)"]
        
        Text --> TextEmbed --> TextBlocks
        LinearSpec --> WavEnc --> Stats
        
        TextBlocks --> Transformation
        Stats --> Transformation
        
        Transformation --> Upsample --> ResBlocks --> Waveform
        
        Waveform --> MPD
        Waveform --> MSD
    end
```

**Key Components:**

| Component | Class/Module | Purpose |
|-----------|--------------|---------|
| Text Encoder | `TextEncoder` | Converts text to latent representation |
| Posterior Encoder | `PosteriorEncoder` | Encodes linear spectrogram to distribution |
| Normalizing Flow | `ResidualCouplingBlock` | Transforms prior to posterior |
| Duration Predictor | `StochasticDurationPredictor` | Predicts phoneme durations |
| Generator | `HiFiGANGenerator` | Converts latent to waveform |
| Discriminator | `HiFiGANMultiScaleMultiPeriodDiscriminator` | Adversarial training |

**Training Process:**

VITS uses a complex loss function combining:
- **Reconstruction Loss**: Between input and generated spectrogram
- **KL Divergence**: Between prior and posterior distributions
- **Adversarial Loss**: Generator vs discriminator
- **Feature Matching Loss**: Intermediate discriminator features
- **Duration Loss**: For duration predictor

**Advantages:**

1. **End-to-end**: No separate vocoder needed
2. **One-stage training**: Train text-to-wave directly
3. **Fast inference**: Parallel generation
4. **High quality**: State-of-the-art naturalness

**Configuration:**

Key parameters:
- `--tts-type vits`: Select VITS model
- `--generator-type`: Type of waveform generator
- `--use-stochastic-duration-predictor`: Use stochastic duration predictor
- Requires linear spectrogram (not mel) for posterior encoder

Sources:
- [espnet2/gan_tts/vits.py]()
- [espnet2/gan_tts/hifigan/generator.py]()
- [espnet2/bin/tts_inference.py]()

## ESPnet2 TTS Integration

ESPnet2 wraps TTS models in a modular pipeline that handles feature extraction, normalization, and auxiliary processing.

**ESPnet2 TTS Pipeline**

```mermaid
flowchart TD
    subgraph "ESPnetTTSModel Wrapper"
        Input["Text + Speech"]
        
        subgraph Extractors["Feature Extractors"]
            FeatExt["self.feats_extract<br/>AbsFeatsExtract<br/>Log-Mel extraction"]
            PitchExt["self.pitch_extract<br/>Dio/Harvest<br/>F0 extraction"]
            EnergyExt["self.energy_extract<br/>Energy<br/>RMS energy"]
        end
        
        subgraph Normalizers["Normalizers"]
            FeatNorm["self.normalize<br/>GlobalMVN/UtteranceMVN"]
            PitchNorm["self.pitch_normalize<br/>GlobalMVN/UtteranceMVN"]
            EnergyNorm["self.energy_normalize<br/>GlobalMVN/UtteranceMVN"]
        end
        
        subgraph TTSCore["TTS Model"]
            TTSModel["self.tts<br/>AbsTTS<br/>(Tacotron2/Transformer/<br/>FastSpeech/FastSpeech2/VITS)"]
        end
        
        Output["Loss + Stats"]
        
        Input --> FeatExt --> FeatNorm
        Input --> PitchExt --> PitchNorm
        Input --> EnergyExt --> EnergyNorm
        
        FeatNorm --> TTSModel
        PitchNorm --> TTSModel
        EnergyNorm --> TTSModel
        
        TTSModel --> Output
    end
```

**ESPnetTTSModel Class:**

Main wrapper class at [espnet2/tts/espnet_model.py:28-307]():

```python
class ESPnetTTSModel(AbsESPnetModel):
    def __init__(
        self,
        feats_extract: Optional[AbsFeatsExtract],
        pitch_extract: Optional[AbsFeatsExtract],
        energy_extract: Optional[AbsFeatsExtract],
        normalize: Optional[AbsNormalize and InversibleInterface],
        pitch_normalize: Optional[AbsNormalize and InversibleInterface],
        energy_normalize: Optional[AbsNormalize and InversibleInterface],
        tts: AbsTTS,
    ):
```

Key methods:
- `forward()`: Training forward pass with feature extraction and loss computation
- `inference()`: Inference with denormalization for vocoder
- `collect_feats()`: Feature extraction for statistics collection

**Text2Speech Inference Class:**

High-level inference interface at [espnet2/bin/tts_inference.py:34-306]():

```python
class Text2Speech:
    def __init__(
        self,
        train_config: Union[Path, str, None] = None,
        model_file: Union[Path, str, None] = None,
        threshold: float = 0.5,
        minlenratio: float = 0.0,
        maxlenratio: float = 10.0,
        use_teacher_forcing: bool = False,
        vocoder_config: Union[Path, str, None] = None,
        vocoder_file: Union[Path, str, None] = None,
        ...
    ):
```

Usage example:
```python
# Load model
text2speech = Text2Speech.from_pretrained(
    model_tag="kan-bayashi/ljspeech_tacotron2",
    vocoder_tag="parallel_wavegan/ljspeech_parallel_wavegan.v1",
)

# Generate speech
output_dict = text2speech("Hello, world!")
wav = output_dict["wav"]
```

**Multi-Speaker Extensions:**

ESPnet2 supports multiple speaker conditioning methods:

| Method | Integration | File |
|--------|-------------|------|
| Speaker Embedding (X-vector) | `spk_embed_dim` parameter | Model config |
| Speaker ID | `spks` parameter (lookup table) | Model config |
| Language ID | `langs` parameter | Model config |
| Global Style Tokens | `use_gst=True` | [espnet2/tts/gst/style_encoder.py:16-92]() |

**Global Style Tokens (GST):**

GST enables speaker-independent style modeling:

```mermaid
flowchart LR
    subgraph "GST Architecture"
        RefAudio["Reference Audio"]
        
        RefEnc["ReferenceEncoder<br/>Conv + GRU"]
        
        STL["StyleTokenLayer<br/>Multi-head attention"]
        
        GST["gst_embs<br/>Learnable style tokens"]
        
        StyleEmb["Style Embedding"]
        
        RefAudio --> RefEnc --> STL
        GST --> STL
        STL --> StyleEmb
    end
```

Sources:
- [espnet2/tts/espnet_model.py:28-307]()
- [espnet2/bin/tts_inference.py:34-306]()
- [espnet2/tts/gst/style_encoder.py:16-92]()
- [espnet2/tts/abs_tts.py]()

## Multi-Speaker and Expressive TTS

ESPnet supports several approaches for multi-speaker and expressive speech synthesis:

### Speaker Representation Methods

| Method | Description | Implementation |
|--------|-------------|----------------|
| Speaker Embedding | Uses x-vector or other speaker embeddings | `spk_embed_dim` in model config |
| Speaker ID | Uses speaker ID embedding lookup table | `spks` parameter in model config |
| Global Style Tokens (GST) | Speaker-independent style modeling | `espnet2/tts/gst/style_encoder.py` |
| Language ID | For multilingual TTS | `langs` parameter in model config |

### Integration Types

For speaker embedding integration, two methods are supported:
- **Add**: Speaker embedding is added to encoder outputs
- **Concat**: Speaker embedding is concatenated with encoder outputs

Sources:
- `egs2/TEMPLATE/tts1/README.md` (Multi-speaker section)
- `espnet2/tts/gst/style_encoder.py`

## Training Pipeline and Knowledge Distillation

For non-autoregressive models like FastSpeech/FastSpeech2, a teacher-student knowledge distillation approach is used:

```mermaid
flowchart LR
    subgraph "Knowledge Distillation Pipeline"
        text["Text Input"]
        
        subgraph teacher["Teacher Model (AR)"]
            tacotron["Tacotron2/Transformer"]
        end
        
        subgraph student["Student Model (Non-AR)"]
            fastspeech["FastSpeech/FastSpeech2"]
        end
        
        durations["Duration Extraction"]
        features["Feature Extraction"]
        
        text --> tacotron
        tacotron --> durations
        tacotron --> features
        
        durations --> fastspeech
        features --> fastspeech
        text --> fastspeech
    end
```

**Process:**
1. Train an autoregressive model (Tacotron2/Transformer)
2. Extract durations and features from the teacher model
3. Use these to train a non-autoregressive model
4. For FastSpeech2, additional variance features are extracted

Sources:
- `egs2/TEMPLATE/tts1/README.md` (FastSpeech and FastSpeech2 training sections)

## Recipe Usage

For practical use of these models, ESPnet provides recipe templates in `egs2/TEMPLATE/tts1/` with various configuration examples in the `conf/` directory. These recipes handle:

1. Data preparation
2. Feature extraction
3. Model training
4. Inference
5. (Optional) Vocoder training or integration

The recipe flow is described in detail in [Recipe System](#6).

Sources:
- `egs2/TEMPLATE/tts1/README.md`
- `egs2/jsut/tts1/run.sh`
- `egs2/jvs/tts1/README.md`

---

