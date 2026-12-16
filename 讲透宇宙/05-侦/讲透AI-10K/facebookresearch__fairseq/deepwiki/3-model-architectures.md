<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fairseq · page 3 Model Architectures · fetched 2026-11-19 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/incremental_decoding_utils.py](fairseq/incremental_decoding_utils.py)
- [fairseq/models/fairseq_decoder.py](fairseq/models/fairseq_decoder.py)
- [fairseq/models/fairseq_encoder.py](fairseq/models/fairseq_encoder.py)
- [fairseq/models/fairseq_incremental_decoder.py](fairseq/models/fairseq_incremental_decoder.py)
- [fairseq/models/fairseq_model.py](fairseq/models/fairseq_model.py)
- [fairseq/models/fconv.py](fairseq/models/fconv.py)
- [fairseq/models/fconv_lm.py](fairseq/models/fconv_lm.py)
- [fairseq/models/fconv_self_att.py](fairseq/models/fconv_self_att.py)
- [fairseq/models/lightconv.py](fairseq/models/lightconv.py)
- [fairseq/models/lightconv_lm.py](fairseq/models/lightconv_lm.py)
- [fairseq/models/lstm.py](fairseq/models/lstm.py)
- [fairseq/models/transformer_lm.py](fairseq/models/transformer_lm.py)
- [fairseq/modules/__init__.py](fairseq/modules/__init__.py)
- [fairseq/modules/character_token_embedder.py](fairseq/modules/character_token_embedder.py)
- [fairseq/modules/dynamic_convolution.py](fairseq/modules/dynamic_convolution.py)
- [fairseq/modules/dynamicconv_layer/dynamicconv_layer.py](fairseq/modules/dynamicconv_layer/dynamicconv_layer.py)
- [fairseq/modules/lightconv_layer/lightconv_layer.py](fairseq/modules/lightconv_layer/lightconv_layer.py)
- [fairseq/modules/lightweight_convolution.py](fairseq/modules/lightweight_convolution.py)
- [fairseq/modules/unfold.py](fairseq/modules/unfold.py)
- [tests/test_binaries.py](tests/test_binaries.py)
- [tests/test_character_token_embedder.py](tests/test_character_token_embedder.py)

</details>



This document provides an overview of the model architecture system in Fairseq, including the base classes, main model types, and how they're organized. For information about how models are used during training, see [Core Training System](#2). For generation and inference details, see [Generation and Inference](#4).

## Base Model Structure

Fairseq implements a modular architecture with clear hierarchies for different types of neural network models. All models inherit from a common base class and follow established design patterns.

```mermaid
classDiagram
    class BaseFairseqModel {
        +__init__()
        +forward()
        +get_normalized_probs()
        +make_generation_fast_()
        +upgrade_state_dict()
    }
    
    class FairseqEncoderDecoderModel {
        +encoder: FairseqEncoder
        +decoder: FairseqDecoder
        +forward()
        +forward_decoder()
        +extract_features()
    }
    
    class FairseqLanguageModel {
        +decoder: FairseqDecoder
        +forward()
        +extract_features()
    }
    
    class FairseqMultiModel {
        +models: ModuleDict
        +forward()
    }
    
    class FairseqEncoderModel {
        +encoder: FairseqEncoder
        +forward()
    }
    
    BaseFairseqModel <|-- FairseqEncoderDecoderModel
    BaseFairseqModel <|-- FairseqLanguageModel
    BaseFairseqModel <|-- FairseqMultiModel
    BaseFairseqModel <|-- FairseqEncoderModel
```

### BaseFairseqModel

`BaseFairseqModel` is the root class for all models in Fairseq, providing common functionality like:

- State dictionary upgrading to ensure backward compatibility
- Model optimization for faster generation
- Normalized probability generation
- Parameter freezing and unfreezing

Sources: [fairseq/models/fairseq_model.py:39-286](fairseq/models/fairseq_model.py:39-286)

### Model Types

Fairseq implements several model types derived from `BaseFairseqModel`:

1. **FairseqEncoderDecoderModel**: The standard encoder-decoder architecture for sequence-to-sequence tasks like translation. It contains both encoder and decoder components.

2. **FairseqLanguageModel**: For decoder-only models like language models, which only use a decoder to predict the next token in a sequence.

3. **FairseqMultiModel**: For combining multiple encoder-decoder models, useful for multi-task or multilingual settings.

4. **FairseqEncoderModel**: For encoder-only models that generate representations of inputs without decoding to a sequence.

Sources: [fairseq/models/fairseq_model.py:287-579](fairseq/models/fairseq_model.py:287-579)

## Encoders and Decoders

The encoder and decoder components are the building blocks of Fairseq models. They follow standardized interfaces defined by `FairseqEncoder` and `FairseqDecoder` classes.

```mermaid
classDiagram
    class FairseqEncoder {
        +dictionary
        +forward(src_tokens, src_lengths)
        +reorder_encoder_out()
        +max_positions()
    }
    
    class FairseqDecoder {
        +dictionary
        +forward(prev_output_tokens, encoder_out)
        +extract_features()
        +output_layer()
        +get_normalized_probs()
        +max_positions()
    }
    
    class FairseqIncrementalDecoder {
        +forward(prev_output_tokens, encoder_out, incremental_state)
        +reorder_incremental_state()
    }
    
    FairseqDecoder <|-- FairseqIncrementalDecoder
```

### FairseqEncoder

`FairseqEncoder` defines the interface for all encoders, which transform input tokens into contextualized representations:

```python
def forward(self, src_tokens, src_lengths=None, **kwargs):
    """
    Args:
        src_tokens (LongTensor): tokens in the source language of shape
            `(batch, src_len)`
        src_lengths (LongTensor): lengths of each source sentence of shape
            `(batch)`
    """
    # Implementation in subclasses
```

Sources: [fairseq/models/fairseq_encoder.py:26-92](fairseq/models/fairseq_encoder.py:26-92)

### FairseqDecoder and FairseqIncrementalDecoder

`FairseqDecoder` defines the interface for all decoders, which generate output sequences:

```python
def forward(self, prev_output_tokens, encoder_out=None, **kwargs):
    """
    Args:
        prev_output_tokens (LongTensor): shifted output tokens of shape
            `(batch, tgt_len)`, for teacher forcing
        encoder_out (dict, optional): output from the encoder, used for
            encoder-side attention
    
    Returns:
        tuple:
            - the decoder's output of shape `(batch, tgt_len, vocab)`
            - a dictionary with any model-specific outputs
    """
    # Implementation in subclasses
```

`FairseqIncrementalDecoder` extends `FairseqDecoder` with additional functionality for incremental decoding (generating one token at a time), which is crucial for efficient autoregressive generation:

```python
def forward(self, prev_output_tokens, encoder_out=None, incremental_state=None, **kwargs):
    """
    Args:
        incremental_state (dict): dictionary used for storing state during
            incremental decoding
    """
    # Implementation in subclasses
```

Sources: [fairseq/models/fairseq_decoder.py:13-105](fairseq/models/fairseq_decoder.py:13-105), [fairseq/models/fairseq_incremental_decoder.py:17-119](fairseq/models/fairseq_incremental_decoder.py:17-119)

## Specific Model Architectures

Fairseq implements various neural architecture families based on these interfaces. Let's examine the main ones:

```mermaid
flowchart LR
    subgraph "Model Types"
        direction TB
        M1["Transformer Models"] 
        M2["LSTM Models"]
        M3["Convolutional Models"]
        M4["LightConv/DynamicConv"]
    end
    
    subgraph "Implementation Classes"
        direction TB
        I1["TransformerModel/TransformerLM"]
        I2["LSTMModel"]
        I3["FConvModel"]
        I4["LightConvModel/DynamicConv"]
    end
    
    M1 --> I1
    M2 --> I2
    M3 --> I3
    M4 --> I4
    
    subgraph "Base Components"
        BC1["FairseqEncoderDecoderModel"]
        BC2["FairseqLanguageModel"]
    end
    
    I1 --> BC1
    I1 --> BC2
    I2 --> BC1
    I3 --> BC1
    I4 --> BC1
```

### LSTM Models

The `LSTMModel` implements a sequence-to-sequence model with LSTM (Long Short-Term Memory) networks for both the encoder and decoder.

Key features:
- Bidirectional LSTM encoder option
- Attention mechanism in decoder
- Support for pre-trained embeddings
- Ability to share embeddings

Example architecture definition:

```python
@register_model_architecture("lstm", "lstm_wiseman_iwslt_de_en")
def lstm_wiseman_iwslt_de_en(args):
    args.dropout = getattr(args, "dropout", 0.1)
    args.encoder_embed_dim = getattr(args, "encoder_embed_dim", 256)
    args.encoder_dropout_in = getattr(args, "encoder_dropout_in", 0)
    args.encoder_dropout_out = getattr(args, "encoder_dropout_out", 0)
    args.decoder_embed_dim = getattr(args, "decoder_embed_dim", 256)
    args.decoder_out_embed_dim = getattr(args, "decoder_out_embed_dim", 256)
    args.decoder_dropout_in = getattr(args, "decoder_dropout_in", 0)
    args.decoder_dropout_out = getattr(args, "decoder_dropout_out", args.dropout)
    base_architecture(args)
```

Sources: [fairseq/models/lstm.py:27-755](fairseq/models/lstm.py:27-755)

### Convolutional Models (FConv)

The `FConvModel` implements the fully convolutional sequence-to-sequence architecture described in "Convolutional Sequence to Sequence Learning" (Gehring et al., 2017).

Key features:
- Stacked convolutional layers instead of recurrent ones
- Faster training due to parallelization
- Multi-step attention in the decoder
- Residual connections between layers

Example architecture definition:

```python
@register_model_architecture("fconv", "fconv_iwslt_de_en")
def fconv_iwslt_de_en(args):
    args.encoder_embed_dim = getattr(args, "encoder_embed_dim", 256)
    args.encoder_layers = getattr(args, "encoder_layers", "[(256, 3)] * 4")
    args.decoder_embed_dim = getattr(args, "decoder_embed_dim", 256)
    args.decoder_layers = getattr(args, "decoder_layers", "[(256, 3)] * 3")
    args.decoder_out_embed_dim = getattr(args, "decoder_out_embed_dim", 256)
    base_architecture(args)
```

Sources: [fairseq/models/fconv.py:29-739](fairseq/models/fconv.py:29-739)

### LightConv and DynamicConv Models

The `LightConvModel` and its variants implement optimized convolutional architectures from "Pay Less Attention with Lightweight and Dynamic Convolutions" (Wu et al., 2019).

Key features:
- Lightweight convolutions that use a fixed weight pattern for all channels
- Dynamic convolutions that compute weights conditioned on the current timestep
- Significantly faster and more memory-efficient than standard convolutions
- Performance comparable to or better than Transformer models for many tasks

Example architecture definition:

```python
@register_model_architecture("lightconv", "lightconv_iwslt_de_en")
def lightconv_iwslt_de_en(args):
    args.encoder_embed_dim = getattr(args, "encoder_embed_dim", 512)
    args.encoder_ffn_embed_dim = getattr(args, "encoder_ffn_embed_dim", 1024)
    args.encoder_attention_heads = getattr(args, "encoder_attention_heads", 4)
    args.encoder_layers = getattr(args, "encoder_layers", 7)
    args.decoder_embed_dim = getattr(args, "decoder_embed_dim", 512)
    args.decoder_ffn_embed_dim = getattr(args, "decoder_ffn_embed_dim", 1024)
    args.decoder_attention_heads = getattr(args, "decoder_attention_heads", 4)
    args.decoder_layers = getattr(args, "decoder_layers", 6)
    base_architecture(args)
```

Sources: [fairseq/models/lightconv.py:34-4444](fairseq/models/lightconv.py:34-4444), [fairseq/modules/lightweight_convolution.py:15-506](fairseq/modules/lightweight_convolution.py:15-506), [fairseq/modules/dynamic_convolution.py:22-487](fairseq/modules/dynamic_convolution.py:22-487)

## Model Registration and Configuration

Fairseq uses a registration mechanism to make models and architectures available to the framework. This allows models to be selected at runtime based on command-line arguments.

```mermaid
flowchart TD
    A["Command Line Args"] --> B["Model Name (--arch)"]
    B --> C["Registry Lookup"]
    C --> D["Model Class"]
    D --> E["build_model() Method"]
    E --> F["Instantiated Model"]
    
    B --> G["Architecture Name"]
    G --> H["Architecture Function"]
    H --> I["Set Default Args"]
    I --> E
```

### Model Registration

Models are registered using the `@register_model` decorator:

```python
@register_model("lstm")
class LSTMModel(FairseqEncoderDecoderModel):
    # implementation...
```

This registers the model with the name "lstm" in the model registry.

### Architecture Registration

Model architectures (specific configurations of hyperparameters) are registered using the `@register_model_architecture` decorator:

```python
@register_model_architecture("lstm", "lstm_wiseman_iwslt_de_en")
def lstm_wiseman_iwslt_de_en(args):
    # Set specific architecture parameters
```

This registers the architecture "lstm_wiseman_iwslt_de_en" for the "lstm" model.

Sources: [fairseq/models/lstm.py:27-755](fairseq/models/lstm.py:27-755), [fairseq/models/fconv.py:699-740](fairseq/models/fconv.py:699-740), [fairseq/models/lightconv.py:1054-1112](fairseq/models/lightconv.py:1054-1112)

## Special Input Embedding Types

Fairseq supports several types of input embeddings beyond standard token embeddings:

### Character-Level Embeddings

`CharacterTokenEmbedder` provides token representations based on character-level features:

Key features:
- Convolutional filters over character sequences
- Highway networks for deeper representations
- Ability to handle unknown words better than standard token embeddings

```python
class CharacterTokenEmbedder(torch.nn.Module):
    def __init__(
        self,
        vocab: Dictionary,
        filters: List[Tuple[int, int]],
        char_embed_dim: int,
        word_embed_dim: int,
        highway_layers: int,
        max_char_len: int = 50,
        char_inputs: bool = False,
    ):
        # implementation...
```

Sources: [fairseq/modules/character_token_embedder.py:22-214](fairseq/modules/character_token_embedder.py:22-214), [tests/test_character_token_embedder.py:13-48](tests/test_character_token_embedder.py:13-48)

## Forward Pass and Data Flow

To understand how a model processes data, let's trace the flow of a forward pass through a typical encoder-decoder model:

```mermaid
sequenceDiagram
    participant Input as "Input Tokens"
    participant Encoder as "Encoder"
    participant EncOut as "Encoder Output"
    participant PrevOut as "Previous Output Tokens"
    participant Decoder as "Decoder"
    participant Output as "Output Probabilities"
    
    Input ->> Encoder: src_tokens, src_lengths
    Encoder ->> EncOut: encoder_out (contextual representations)
    EncOut ->> Decoder: encoder_out
    PrevOut ->> Decoder: prev_output_tokens
    Decoder ->> Output: logits
    Output ->> Output: softmax/log_softmax
```

Let's look at a typical forward pass for an encoder-decoder model:

```python
def forward(self, src_tokens, src_lengths, prev_output_tokens, **kwargs):
    # Pass source tokens through encoder
    encoder_out = self.encoder(src_tokens, src_lengths=src_lengths, **kwargs)
    
    # Pass encoder output and previous output tokens through decoder
    decoder_out = self.decoder(
        prev_output_tokens, encoder_out=encoder_out, **kwargs
    )
    
    return decoder_out
```

The encoder processes the source tokens and produces representations. The decoder takes these representations and the previous output tokens (for teacher forcing during training) and generates predictions for the next tokens.

Sources: [fairseq/models/fairseq_model.py:304-331](fairseq/models/fairseq_model.py:304-331)

## Incremental Decoding

Incremental decoding is a critical optimization for generation speed. It allows models to reuse computations from previous timesteps when generating sequences one token at a time.

```mermaid
flowchart TD
    A["Initial State"] --> B["Generate First Token"]
    B --> C["Cache State"]
    C --> D["Generate Next Token"]
    D --> E{More tokens?}
    E -->|Yes| C
    E -->|No| F["Complete Sequence"]
    
    subgraph "Cache Management"
        G["incremental_state Dictionary"]
        H["reorder_incremental_state()"]
        I["get/set_incremental_state()"]
    end
    
    C --> G
    D --> I
    G --> D
```

The `@with_incremental_state` decorator and `FairseqIncrementalDecoder` base class provide functionality for caching and reusing states:

```python
@with_incremental_state
class SomeDecoder(FairseqIncrementalDecoder):
    def forward(self, prev_output_tokens, encoder_out=None, incremental_state=None):
        if incremental_state is not None:
            # Only process the last token for incremental generation
            prev_output_tokens = prev_output_tokens[:, -1:]
            
            # Get cached state from previous timesteps
            cached_state = self.get_incremental_state(incremental_state, "cached_state")
            
            # Update and cache state for next timestep
            self.set_incremental_state(incremental_state, "cached_state", new_state)
```

During beam search, the incremental state needs to be reordered to account for changing hypotheses:

```python
def reorder_incremental_state(self, incremental_state, new_order):
    # Reorder cached states according to new beam ordering
```

Sources: [fairseq/models/fairseq_incremental_decoder.py:17-119](fairseq/models/fairseq_incremental_decoder.py:17-119), [fairseq/incremental_decoding_utils.py:12-51](fairseq/incremental_decoding_utils.py:12-51)

## Conclusion

The Fairseq model architecture system provides a flexible, modular framework for implementing diverse sequence processing models. The clear separation between encoders, decoders, and the base model interfaces enables researchers to quickly implement new architectures while reusing standard components.

Key takeaways:
- All models extend from `BaseFairseqModel` with specific subclasses for different model types
- `FairseqEncoder` and `FairseqDecoder` define standard interfaces for components
- `@register_model` and `@register_model_architecture` enable runtime model selection
- Incremental decoding provides efficient autoregressive generation
- Support for various embedding types like character-level embeddings

To implement a new model, you should:
1. Choose the appropriate base class (`FairseqEncoderDecoderModel`, `FairseqLanguageModel`, etc.)
2. Implement the required encoder and/or decoder
3. Register your model with `@register_model`
4. Define architecture variants with `@register_model_architecture`
5. Add args with `add_args()` and implement `build_model()`

---

