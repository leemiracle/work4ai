<!-- source: DeepWiki mcp.deepwiki.com · repo espnet/espnet · page 3 Neural Network Architectures · fetched 2026-11-19 -->

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/an4/asr1/conf/decode_v2_ctcweight1.0.yaml](egs/an4/asr1/conf/decode_v2_ctcweight1.0.yaml)
- [egs/librispeech/asr1/conf/tuning/train_pytorch_conformer_selfconditioned.yaml](egs/librispeech/asr1/conf/tuning/train_pytorch_conformer_selfconditioned.yaml)
- [egs/mini_an4/asr1/conf/decode_v2.yaml](egs/mini_an4/asr1/conf/decode_v2.yaml)
- [espnet/asr/pytorch_backend/recog.py](espnet/asr/pytorch_backend/recog.py)
- [espnet/nets/batch_beam_search.py](espnet/nets/batch_beam_search.py)
- [espnet/nets/beam_search.py](espnet/nets/beam_search.py)
- [espnet/nets/ctc_prefix_score.py](espnet/nets/ctc_prefix_score.py)
- [espnet/nets/lm_interface.py](espnet/nets/lm_interface.py)
- [espnet/nets/pytorch_backend/conformer/convolution.py](espnet/nets/pytorch_backend/conformer/convolution.py)
- [espnet/nets/pytorch_backend/conformer/encoder.py](espnet/nets/pytorch_backend/conformer/encoder.py)
- [espnet/nets/pytorch_backend/conformer/encoder_layer.py](espnet/nets/pytorch_backend/conformer/encoder_layer.py)
- [espnet/nets/pytorch_backend/e2e_asr_conformer.py](espnet/nets/pytorch_backend/e2e_asr_conformer.py)
- [espnet/nets/pytorch_backend/lm/default.py](espnet/nets/pytorch_backend/lm/default.py)
- [espnet/nets/pytorch_backend/lm/seq_rnn.py](espnet/nets/pytorch_backend/lm/seq_rnn.py)
- [espnet/nets/pytorch_backend/lm/transformer.py](espnet/nets/pytorch_backend/lm/transformer.py)
- [espnet/nets/pytorch_backend/rnn/decoders.py](espnet/nets/pytorch_backend/rnn/decoders.py)
- [espnet/nets/pytorch_backend/transformer/argument.py](espnet/nets/pytorch_backend/transformer/argument.py)
- [espnet/nets/pytorch_backend/transformer/attention.py](espnet/nets/pytorch_backend/transformer/attention.py)
- [espnet/nets/pytorch_backend/transformer/decoder.py](espnet/nets/pytorch_backend/transformer/decoder.py)
- [espnet/nets/pytorch_backend/transformer/decoder_layer.py](espnet/nets/pytorch_backend/transformer/decoder_layer.py)
- [espnet/nets/pytorch_backend/transformer/embedding.py](espnet/nets/pytorch_backend/transformer/embedding.py)
- [espnet/nets/pytorch_backend/transformer/encoder.py](espnet/nets/pytorch_backend/transformer/encoder.py)
- [espnet/nets/pytorch_backend/transformer/encoder_layer.py](espnet/nets/pytorch_backend/transformer/encoder_layer.py)
- [espnet/nets/pytorch_backend/transformer/layer_norm.py](espnet/nets/pytorch_backend/transformer/layer_norm.py)
- [espnet/nets/pytorch_backend/transformer/positionwise_feed_forward.py](espnet/nets/pytorch_backend/transformer/positionwise_feed_forward.py)
- [espnet/nets/pytorch_backend/transformer/repeat.py](espnet/nets/pytorch_backend/transformer/repeat.py)
- [espnet/nets/scorer_interface.py](espnet/nets/scorer_interface.py)
- [espnet/nets/scorers/ctc.py](espnet/nets/scorers/ctc.py)
- [espnet/nets/scorers/length_bonus.py](espnet/nets/scorers/length_bonus.py)
- [test/test_batch_beam_search.py](test/test_batch_beam_search.py)
- [test/test_beam_search.py](test/test_beam_search.py)
- [test/test_e2e_vc_tacotron2.py](test/test_e2e_vc_tacotron2.py)
- [test/test_e2e_vc_transformer.py](test/test_e2e_vc_transformer.py)
- [test/test_positional_encoding.py](test/test_positional_encoding.py)
- [test/test_transformer_decode.py](test/test_transformer_decode.py)

</details>



## Purpose and Scope

This document describes the core neural network building blocks used throughout ESPnet. These components are shared across all tasks (ASR, TTS, Enhancement, etc.) and form the foundation of both ESPnet1 and ESPnet2 models. The architectures are implemented in PyTorch and located primarily in `espnet/nets/pytorch_backend/`.

For task-specific model architectures that use these components, see [ASR: Automatic Speech Recognition](#4), [TTS: Text-to-Speech Synthesis](#5), and [Speech Enhancement and Separation](#6). For details on how these components are assembled into complete models, see [Model Building and Component Selection](#2.2).

**Detailed sub-topics:**
- [Encoder Architectures](#3.1) - Transformer, Conformer, RNN encoder implementations
- [Decoder Architectures](#3.2) - Transformer, RNN decoder implementations  
- [Attention Mechanisms and Positional Encoding](#3.3) - Multi-head attention, relative positional encoding
- [Beam Search and Scorer Interfaces](#3.4) - Inference algorithms and scorer composition

## Architecture Overview

ESPnet's neural network components follow a modular, composable design. The system separates concerns into distinct layers: input processing (frontends, embeddings), sequence modeling (encoders, decoders), attention mechanisms, and output generation.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Input Processing"
        Embed["PositionalEncoding<br/>espnet/nets/pytorch_backend/<br/>transformer/embedding.py"]
        Conv["Conv2dSubsampling<br/>espnet/nets/pytorch_backend/<br/>transformer/subsampling.py"]
        VGG["VGG2L<br/>espnet/nets/pytorch_backend/<br/>transducer/vgg2l.py"]
    end
    
    subgraph "Encoder Architectures"
        TransEnc["Encoder<br/>espnet/nets/pytorch_backend/<br/>transformer/encoder.py"]
        ConfEnc["Encoder<br/>espnet/nets/pytorch_backend/<br/>conformer/encoder.py"]
        
        TransEnc --> EncLayer["EncoderLayer<br/>transformer/encoder_layer.py"]
        ConfEnc --> ConfEncLayer["EncoderLayer<br/>conformer/encoder_layer.py"]
    end
    
    subgraph "Decoder Architectures"
        TransDec["Decoder<br/>espnet/nets/pytorch_backend/<br/>transformer/decoder.py"]
        RNNDec["Decoder<br/>espnet/nets/pytorch_backend/<br/>rnn/decoders.py"]
        
        TransDec --> DecLayer["DecoderLayer<br/>transformer/decoder_layer.py"]
    end
    
    subgraph "Attention Mechanisms"
        MHA["MultiHeadedAttention<br/>transformer/attention.py"]
        RelMHA["RelPositionMultiHeadedAttention<br/>transformer/attention.py"]
        LegacyRelMHA["LegacyRelPositionMultiHeadedAttention<br/>transformer/attention.py"]
    end
    
    subgraph "Feed-Forward Networks"
        FFN["PositionwiseFeedForward<br/>transformer/positionwise_feed_forward.py"]
        Conv1d["MultiLayeredConv1d<br/>transformer/multi_layer_conv.py"]
    end
    
    subgraph "Conformer Components"
        ConvMod["ConvolutionModule<br/>conformer/convolution.py"]
    end
    
    Embed --> TransEnc
    Embed --> TransDec
    Conv --> TransEnc
    VGG --> TransEnc
    
    EncLayer --> MHA
    EncLayer --> FFN
    ConfEncLayer --> RelMHA
    ConfEncLayer --> FFN
    ConfEncLayer --> ConvMod
    
    DecLayer --> MHA
    DecLayer --> FFN
    
    subgraph "Beam Search & Scoring"
        BeamSearch["BeamSearch<br/>espnet/nets/beam_search.py"]
        BatchBeam["BatchBeamSearch<br/>espnet/nets/batch_beam_search.py"]
        ScorerIf["ScorerInterface<br/>espnet/nets/scorer_interface.py"]
    end
    
    BeamSearch --> ScorerIf
    BatchBeam --> BeamSearch
    TransDec -.implements.-> ScorerIf
    RNNDec -.implements.-> ScorerIf
```

**Sources:** [espnet/nets/pytorch_backend/transformer/encoder.py:1-380](), [espnet/nets/pytorch_backend/conformer/encoder.py:1-300](), [espnet/nets/pytorch_backend/transformer/decoder.py:1-337](), [espnet/nets/beam_search.py:1-605]()

## Core Module Structure

The neural network implementations are organized into a clear directory structure where each component has well-defined responsibilities.

### Module Organization

| Module Path | Purpose | Key Classes |
|------------|---------|-------------|
| `espnet/nets/pytorch_backend/transformer/` | Transformer components | `Encoder`, `Decoder`, `EncoderLayer`, `DecoderLayer` |
| `espnet/nets/pytorch_backend/conformer/` | Conformer-specific components | `Encoder`, `EncoderLayer`, `ConvolutionModule` |
| `espnet/nets/pytorch_backend/rnn/` | RNN-based components | `Decoder` (RNN), `Attentions` |
| `espnet/nets/pytorch_backend/transformer/attention.py` | Attention mechanisms | `MultiHeadedAttention`, `RelPositionMultiHeadedAttention` |
| `espnet/nets/pytorch_backend/transformer/embedding.py` | Positional encoding | `PositionalEncoding`, `RelPositionalEncoding`, `ScaledPositionalEncoding` |
| `espnet/nets/beam_search.py` | Inference algorithms | `BeamSearch`, `Hypothesis` |
| `espnet/nets/scorer_interface.py` | Scorer abstractions | `ScorerInterface`, `BatchScorerInterface`, `PartialScorerInterface` |

**Sources:** [espnet/nets/pytorch_backend/transformer/encoder.py:1-10](), [espnet/nets/pytorch_backend/conformer/encoder.py:1-36](), [espnet/nets/scorer_interface.py:1-195]()

## Encoder Component Structure

Encoders process input sequences and generate contextualized representations. ESPnet supports multiple encoder architectures that share a common interface but differ in their sequence modeling approach.

### Encoder Architecture Variants

```mermaid
graph LR
    Input["Input<br/>(batch, time, idim)"]
    
    Input --> InputLayer{"Input Layer Type"}
    
    InputLayer -->|"'linear'"| Linear["Linear + LayerNorm<br/>+ PositionalEncoding"]
    InputLayer -->|"'conv2d'"| Conv2d["Conv2dSubsampling<br/>subsampling_factor=4"]
    InputLayer -->|"'vgg2l'"| VGG["VGG2L<br/>subsampling_factor=4"]
    InputLayer -->|"'embed'"| Emb["Embedding<br/>+ PositionalEncoding"]
    
    Linear --> Blocks
    Conv2d --> Blocks
    VGG --> Blocks
    Emb --> Blocks
    
    Blocks["Repeated EncoderLayer<br/>num_blocks times"]
    
    Blocks --> NormCheck{normalize_before?}
    NormCheck -->|Yes| AfterNorm["LayerNorm<br/>after_norm"]
    NormCheck -->|No| Output
    AfterNorm --> Output["Output<br/>(batch, time, attention_dim)"]
    
    subgraph "EncoderLayer Contents"
        SelfAttn["Self-Attention<br/>MultiHeadedAttention or<br/>RelPositionMultiHeadedAttention"]
        FeedFwd["Feed-Forward<br/>PositionwiseFeedForward or<br/>MultiLayeredConv1d"]
        SelfAttn --> FeedFwd
    end
    
    Blocks -.composed of.-> SelfAttn
```

The `Encoder` class in [espnet/nets/pytorch_backend/transformer/encoder.py:50-380]() provides extensive configuration options through its `__init__` method:

- **input_layer** (`str`): Selects input processing - `"linear"`, `"conv2d"`, `"conv2d6"`, `"conv2d8"`, `"vgg2l"`, `"embed"`, or a custom `torch.nn.Module`
- **attention_dim** (`int`): Feature dimension throughout encoder (default: 256)
- **attention_heads** (`int`): Number of attention heads (default: 4)
- **num_blocks** (`int`): Number of encoder layers (default: 6)
- **selfattention_layer_type** (`str`): `"selfattn"`, `"rel_selfattn"`, `"legacy_rel_selfattn"`, `"lightconv"`, `"dynamicconv"`, or variants
- **intermediate_layers** (`List[int]`): Layer indices for intermediate CTC outputs

**Sources:** [espnet/nets/pytorch_backend/transformer/encoder.py:50-380](), [espnet/nets/pytorch_backend/transformer/encoder_layer.py:15-120]()

## Decoder Component Structure

Decoders generate output sequences through autoregressive generation, conditioned on encoder outputs. ESPnet implements both Transformer-based and RNN-based decoders.

### Decoder Forward Pass Structure

```mermaid
graph TB
    TgtTokens["Target Tokens<br/>(batch, maxlen_out)"]
    Memory["Encoder Memory<br/>(batch, maxlen_in, feat)"]
    
    TgtTokens --> Embed["Embedding Layer<br/>self.embed"]
    Embed --> DecBlocks["DecoderLayer Stack<br/>self.decoders"]
    
    Memory --> DecBlocks
    
    subgraph "DecoderLayer Operations"
        SelfAttn["Self-Attention<br/>Masked for causality<br/>subsequent_mask"]
        SrcAttn["Source Attention<br/>Cross-attention to<br/>encoder memory"]
        FFN["Feed-Forward<br/>Position-wise"]
        
        SelfAttn --> SrcAttn
        SrcAttn --> FFN
    end
    
    DecBlocks -.contains.-> SelfAttn
    
    DecBlocks --> NormCheck{normalize_before?}
    NormCheck -->|Yes| AfterNorm["after_norm<br/>LayerNorm"]
    NormCheck -->|No| OutputCheck
    AfterNorm --> OutputCheck
    
    OutputCheck{use_output_layer?}
    OutputCheck -->|Yes| OutLinear["output_layer<br/>Linear(attention_dim, odim)"]
    OutputCheck -->|No| DirectOut["Direct output"]
    
    OutLinear --> FinalOut["Output Logits<br/>(batch, maxlen_out, odim)"]
    DirectOut --> FinalOut
```

The `Decoder` class [espnet/nets/pytorch_backend/transformer/decoder.py:44-337]() implements both full-sequence decoding (`forward`) and incremental decoding (`forward_one_step`) for beam search. Key methods:

- **forward(tgt, tgt_mask, memory, memory_mask)**: Full-sequence decoding for training
- **forward_one_step(tgt, tgt_mask, memory, cache)**: Single-step decoding for inference with caching
- **score(ys, state, x)**: `ScorerInterface` method for beam search integration
- **batch_score(ys, states, xs)**: `BatchScorerInterface` method for batched beam search

**Sources:** [espnet/nets/pytorch_backend/transformer/decoder.py:44-337](), [espnet/nets/pytorch_backend/transformer/decoder_layer.py:15-255]()

## Attention Mechanisms

Attention mechanisms compute weighted combinations of value vectors based on query-key similarities. ESPnet implements several attention variants optimized for different use cases.

### Attention Computation Flow

```mermaid
graph LR
    Query["Query<br/>(batch, time1, size)"]
    Key["Key<br/>(batch, time2, size)"]
    Value["Value<br/>(batch, time2, size)"]
    
    Query --> LinearQ["linear_q<br/>Linear(n_feat, n_feat)"]
    Key --> LinearK["linear_k<br/>Linear(n_feat, n_feat)"]
    Value --> LinearV["linear_v<br/>Linear(n_feat, n_feat)"]
    
    LinearQ --> ReshapeQ["Reshape to<br/>(batch, n_head, time1, d_k)"]
    LinearK --> ReshapeK["Reshape to<br/>(batch, n_head, time2, d_k)"]
    LinearV --> ReshapeV["Reshape to<br/>(batch, n_head, time2, d_k)"]
    
    ReshapeQ --> QKNorm{qk_norm?}
    ReshapeK --> QKNorm
    
    QKNorm -->|Yes| QNorm["q_norm<br/>LayerNorm per head"]
    QKNorm -->|Yes| KNorm["k_norm<br/>LayerNorm per head"]
    QKNorm -->|No| Scores
    QNorm --> Scores
    KNorm --> Scores
    
    Scores["Compute Scores<br/>matmul(Q, K.T) / sqrt(d_k)"]
    
    Scores --> MaskCheck{mask provided?}
    MaskCheck -->|Yes| ApplyMask["Mask + Softmax<br/>scores.masked_fill"]
    MaskCheck -->|No| Softmax["Softmax"]
    
    ApplyMask --> Dropout["dropout<br/>Dropout(p)"]
    Softmax --> Dropout
    
    Dropout --> WeightedSum["Weighted Sum<br/>matmul(attn, V)"]
    ReshapeV --> WeightedSum
    
    WeightedSum --> Concat["Concatenate Heads<br/>(batch, time1, n_feat)"]
    Concat --> OutLinear["linear_out<br/>Linear(n_feat, n_feat)"]
    OutLinear --> Output["Output<br/>(batch, time1, size)"]
```

The `MultiHeadedAttention` class [espnet/nets/pytorch_backend/transformer/attention.py:24-266]() supports several advanced features:

- **Flash Attention**: Optimized implementation via `use_flash_attn=True` using `flash_attn_func` or `flash_attn_varlen_func`
- **Scaled Dot Product Attention**: PyTorch native implementation via `use_sdpa=True` 
- **QK Normalization**: Optional normalization via `qk_norm=True` for improved stability
- **Cross Attention**: Support for encoder-decoder attention via `cross_attn=True`
- **Causal Masking**: For autoregressive decoding via `causal=True`

**Sources:** [espnet/nets/pytorch_backend/transformer/attention.py:24-266](), [espnet/nets/pytorch_backend/transformer/attention.py:363-460]()

## Positional Encoding Variants

Since Transformer models lack inherent positional information, ESPnet provides multiple positional encoding strategies to inject sequence order information.

### Positional Encoding Implementations

| Class | Formula/Approach | Use Case | File |
|-------|------------------|----------|------|
| `PositionalEncoding` | Sinusoidal: PE(pos,2i) = sin(pos/10000^(2i/d)) | Standard Transformer | [embedding.py:39-97]() |
| `ScaledPositionalEncoding` | Learnable α · PE(pos) | Adaptive positional importance | [embedding.py:99-133]() |
| `RelPositionalEncoding` | Relative positions: PE(i-j) | Conformer, relative attention | [embedding.py:264-336]() |
| `LegacyRelPositionalEncoding` | Backward-compatible relative PE | Legacy models | [embedding.py:224-262]() |
| `StreamPositionalEncoding` | Streaming-aware PE with start_idx | Online/streaming inference | [embedding.py:338-390]() |
| `LearnableFourierPosEnc` | Learnable Fourier features | Research/experimental | [embedding.py:135-222]() |
| `ConvolutionalPositionalEmbedding` | Conv-based PE (wav2vec2 style) | Self-supervised models | [embedding.py:392-509]() |

All positional encodings implement a `forward(x)` method that takes input tensor `(batch, time, d_model)` and returns encoded tensor with the same shape. The implementations automatically extend the positional encoding cache when input sequences exceed the current maximum length.

**Sources:** [espnet/nets/pytorch_backend/transformer/embedding.py:39-509]()

## Beam Search and Inference

Beam search is the primary inference algorithm for sequence-to-sequence models in ESPnet. It maintains multiple hypotheses and scores them using a combination of model scores and heuristics.

### Beam Search Architecture

```mermaid
graph TB
    InitEnc["Encoder Output<br/>(T, D)"]
    
    InitEnc --> InitHyp["init_hyp(x)<br/>Initialize with SOS token"]
    
    InitHyp --> Hypothesis["Hypothesis<br/>yseq: token sequence<br/>score: cumulative score<br/>scores: dict per scorer<br/>states: dict per scorer"]
    
    Hypothesis --> MainLoop["Main Loop<br/>for i in range(maxlen)"]
    
    MainLoop --> SearchStep["search(running_hyps, x)<br/>Expand hypotheses"]
    
    subgraph "Search Step Details"
        FullScorers["score_full<br/>ScorerInterface.score()<br/>Returns (vocab_size,) logits"]
        PartScorers["score_partial<br/>PartialScorerInterface.score_partial()<br/>Pre-beam filtering"]
        
        FullScorers --> WeightedSum["Weighted Sum<br/>Σ weights[k] * scores[k]"]
        PartScorers --> WeightedSum
    end
    
    SearchStep --> FullScorers
    
    WeightedSum --> TopK["beam(weighted_scores, ids)<br/>Select top beam_size tokens"]
    
    TopK --> NewHyps["Create new hypotheses<br/>append_token(hyp.yseq, token)"]
    
    NewHyps --> EosCheck{Token == EOS?}
    
    EosCheck -->|Yes| EndedHyps["Add to ended_hyps<br/>with final_score()"]
    EosCheck -->|No| RunningHyps["Keep in running_hyps"]
    
    RunningHyps --> MainLoop
    EndedHyps --> MainLoop
    
    MainLoop --> SortResult["Sort ended_hyps by score<br/>Return N-best"]
```

The `BeamSearch` class [espnet/nets/beam_search.py:34-551]() orchestrates multiple scorers:

**Scorer Types:**
- **Full Scorers** (`ScorerInterface`): Score all vocabulary tokens (e.g., attention decoder, language model)
- **Partial Scorers** (`PartialScorerInterface`): Score pre-selected tokens (e.g., CTC prefix scorer)

**Key Configuration:**
- **scorers** (`Dict[str, ScorerInterface]`): Dictionary mapping scorer names to scorer instances
- **weights** (`Dict[str, float]`): Weights for combining scorer outputs
- **beam_size** (`int`): Number of hypotheses to maintain
- **pre_beam_score_key** (`str`): Which scorer to use for pre-beam pruning (reduces computation)
- **pre_beam_ratio** (`float`): Pre-beam size as ratio of vocabulary size

**Batch Beam Search:**
The `BatchBeamSearch` class [espnet/nets/batch_beam_search.py:32-430]() extends `BeamSearch` to process multiple hypotheses in parallel using batched operations, providing significant speedup when all scorers implement `BatchScorerInterface`.

**Sources:** [espnet/nets/beam_search.py:34-551](), [espnet/nets/batch_beam_search.py:32-430](), [espnet/nets/scorer_interface.py:9-195]()

## Scorer Interface Hierarchy

The scorer interface defines how different components (decoders, language models, CTC) provide scores during beam search. This abstraction enables flexible composition of scoring functions.

### Scorer Interface Class Hierarchy

```mermaid
graph TB
    ScorerIf["ScorerInterface<br/>espnet/nets/scorer_interface.py"]
    
    ScorerIf --> Methods1["init_state(x) -> Any<br/>select_state(state, i) -> Any<br/>score(y, state, x) -> Tuple[Tensor, Any]<br/>final_score(state) -> float"]
    
    ScorerIf --> BatchScorerIf["BatchScorerInterface"]
    ScorerIf --> PartialScorerIf["PartialScorerInterface"]
    
    BatchScorerIf --> Methods2["batch_init_state(x)<br/>batch_score(ys, states, xs)"]
    PartialScorerIf --> Methods3["score_partial(y, next_tokens, state, x)"]
    
    BatchScorerIf --> BatchPartialIf["BatchPartialScorerInterface"]
    PartialScorerIf --> BatchPartialIf
    
    BatchPartialIf --> Methods4["batch_score_partial(ys, next_tokens, states, xs)"]
    
    subgraph "Implementations"
        TransDec["Decoder<br/>transformer/decoder.py<br/>BatchScorerInterface"]
        RNNDec["Decoder<br/>rnn/decoders.py<br/>ScorerInterface"]
        RNNLM["DefaultRNNLM<br/>lm/default.py<br/>BatchScorerInterface"]
        TransLM["TransformerLM<br/>lm/transformer.py<br/>BatchScorerInterface"]
        CTCScorer["CTCPrefixScorer<br/>scorers/ctc.py<br/>BatchPartialScorerInterface"]
        LenBonus["LengthBonus<br/>scorers/length_bonus.py<br/>BatchScorerInterface"]
    end
    
    BatchScorerIf -.implemented by.-> TransDec
    ScorerIf -.implemented by.-> RNNDec
    BatchScorerIf -.implemented by.-> RNNLM
    BatchScorerIf -.implemented by.-> TransLM
    BatchPartialIf -.implemented by.-> CTCScorer
    BatchScorerIf -.implemented by.-> LenBonus
```

**Interface Methods:**

**`ScorerInterface`** [espnet/nets/scorer_interface.py:9-81]():
- `init_state(x)`: Initialize decoder state from encoder output
- `select_state(state, i, new_id)`: Select state for hypothesis `i` in beam
- `score(y, state, x)`: Score next token given prefix `y`, returns `(vocab_scores, new_state)`
- `final_score(state)`: Additional score when hypothesis ends (e.g., EOS penalty)

**`BatchScorerInterface`** [espnet/nets/scorer_interface.py:83-127]():
- `batch_init_state(x)`: Initialize state for batch
- `batch_score(ys, states, xs)`: Score batch of prefixes, returns `(batch_vocab_scores, new_states)`

**`PartialScorerInterface`** [espnet/nets/scorer_interface.py:129-160]():
- `score_partial(y, next_tokens, state, x)`: Score only specified tokens (not full vocabulary)

This interface design allows beam search to compose arbitrary combinations of scorers (attention decoder + CTC + language model + length bonus) with configurable weights.

**Sources:** [espnet/nets/scorer_interface.py:9-195](), [espnet/nets/beam_search.py:34-100](), [espnet/nets/pytorch_backend/transformer/decoder.py:285-337]()

## Integration with Task Models

The neural network components described here are assembled into task-specific models through ESPnet2's task system. The task classes instantiate these components based on configuration.

### Component Selection Flow

```mermaid
graph TB
    TaskBuild["Task.build_model()<br/>espnet2/tasks/abs_task.py"]
    
    TaskBuild --> ClassChoices["ClassChoices System<br/>Dynamic component selection"]
    
    ClassChoices --> EncChoice["encoder: ClassChoices<br/>- transformer<br/>- conformer<br/>- rnn<br/>- contextual_block_transformer"]
    
    ClassChoices --> DecChoice["decoder: ClassChoices<br/>- transformer<br/>- lightweight_conv<br/>- rnn"]
    
    ClassChoices --> FrontendChoice["frontend: ClassChoices<br/>- default (STFT)<br/>- s2t_transformer<br/>- fused<br/>- wav_frontend"]
    
    EncChoice --> InstantiateEnc["Instantiate Encoder<br/>from espnet/nets/pytorch_backend"]
    DecChoice --> InstantiateDec["Instantiate Decoder<br/>from espnet/nets/pytorch_backend"]
    FrontendChoice --> InstantiateFront["Instantiate Frontend<br/>from espnet2/asr/frontend"]
    
    InstantiateEnc --> ModelClass["ESPnetASRModel<br/>ESPnetTTSModel<br/>ESPnetEnhancementModel"]
    InstantiateDec --> ModelClass
    InstantiateFront --> ModelClass
    
    ModelClass --> Forward["forward(speech, text)<br/>Compute loss"]
    ModelClass --> Inference["inference(speech)<br/>Generate output"]
```

Example: ASR model assembly in [espnet2/tasks/asr.py]():

1. **Encoder** selected from: `transformer`, `conformer`, `rnn`, `contextual_block_transformer`, `vgg_rnn`, `branchformer`, `e_branchformer`, `whisper`
2. **Decoder** selected from: `transformer`, `lightweight_conv`, `lightweight_conv2d`, `dynamic_conv`, `dynamic_conv2d`, `rnn`, `transducer`
3. **Frontend** selected from: `default`, `sliding_window`, `s2t_transformer`, `fused`, `wav_frontend`, `frontend_for_hubert`

The selected components are instantiated with configuration parameters and composed into an `ESPnetASRModel` that implements the training and inference interface.

**Sources:** [espnet/nets/pytorch_backend/transformer/encoder.py:89-164](), [espnet/nets/pytorch_backend/conformer/encoder.py:74-154](), [espnet/nets/pytorch_backend/transformer/decoder.py:77-216]()

---

