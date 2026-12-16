<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 4 Model Architectures · fetched 2026-11-19 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/tts/layers/generic/wavenet.py](TTS/tts/layers/generic/wavenet.py)
- [TTS/tts/layers/glow_tts/decoder.py](TTS/tts/layers/glow_tts/decoder.py)
- [TTS/tts/layers/glow_tts/duration_predictor.py](TTS/tts/layers/glow_tts/duration_predictor.py)
- [TTS/tts/layers/glow_tts/encoder.py](TTS/tts/layers/glow_tts/encoder.py)
- [TTS/tts/layers/glow_tts/glow.py](TTS/tts/layers/glow_tts/glow.py)
- [TTS/tts/layers/glow_tts/transformer.py](TTS/tts/layers/glow_tts/transformer.py)
- [TTS/tts/layers/vits/networks.py](TTS/tts/layers/vits/networks.py)
- [TTS/tts/layers/vits/stochastic_duration_predictor.py](TTS/tts/layers/vits/stochastic_duration_predictor.py)
- [TTS/tts/models/align_tts.py](TTS/tts/models/align_tts.py)
- [TTS/tts/models/base_tacotron.py](TTS/tts/models/base_tacotron.py)
- [TTS/tts/models/glow_tts.py](TTS/tts/models/glow_tts.py)
- [TTS/tts/models/tacotron.py](TTS/tts/models/tacotron.py)
- [TTS/tts/models/tacotron2.py](TTS/tts/models/tacotron2.py)
- [TTS/vocoder/layers/melgan.py](TTS/vocoder/layers/melgan.py)

</details>



This wiki page provides a detailed overview of the text-to-speech model architectures implemented in the Coqui TTS framework. It covers the design, components, and relationships between different model types, helping developers understand how these architectures function and how they're implemented in the codebase.

For information about training these models, see [Training System](#5), and for inference, see [Inference](#6).

## Model Hierarchy

Coqui TTS implements several major TTS model architectures that share common base classes but employ different approaches to speech synthesis. The following diagram shows the inheritance hierarchy of the main model types:

```mermaid
classDiagram
    BaseTTS <|-- BaseTacotron
    BaseTTS <|-- GlowTTS
    BaseTTS <|-- AlignTTS
    BaseTTS <|-- VITS
    BaseTTS <|-- XTTS
    BaseTacotron <|-- Tacotron
    BaseTacotron <|-- Tacotron2
    
    class BaseTTS {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class BaseTacotron {
        +encoder
        +decoder
        +postnet
        +embedding
        +compute_masks()
        +compute_gst()
    }
    
    class GlowTTS {
        +encoder
        +decoder
        +duration_predictor
        +inference()
        +inference_with_MAS()
    }
    
    class AlignTTS {
        +encoder
        +decoder
        +duration_predictor
        +mdn_block
        +compute_align_path()
    }
    
    class Tacotron {
        +encoder: Encoder
        +decoder: Decoder
        +postnet: PostCBHG
    }
    
    class Tacotron2 {
        +encoder: Encoder
        +decoder: Decoder
        +postnet: Postnet
    }
```

Sources: 
- [TTS/tts/models/base_tts.py]()
- [TTS/tts/models/base_tacotron.py]()
- [TTS/tts/models/glow_tts.py]()
- [TTS/tts/models/align_tts.py]()
- [TTS/tts/models/tacotron.py]()
- [TTS/tts/models/tacotron2.py]()

## Base Model Structure

All TTS models inherit from the `BaseTTS` class, which provides common functionality:

```mermaid
flowchart TD
    subgraph BaseTTS["BaseTTS Common Flow"]
        Input["Text Input"] --> Tokenizer["Tokenizer"]
        Tokenizer --> Forward["forward()"]
        Forward --> Model["Model-specific processing"]
        Model --> Output["Spectrogram Output"]
        
        Input2["Text Input"] --> Inference["inference()"]
        Inference --> ModelInf["Model-specific inference"]
        ModelInf --> Output2["Spectrogram Output"]
        
        Train["train_step()"] --> Forward
        Eval["eval_step()"] --> Forward
    end
```

The `BaseTTS` class defines the interface that all TTS models must implement:

- `forward()`: Main computation path during training
- `inference()`: Generation path during inference (typically without teacher forcing)
- `train_step()`: Training loop function
- `eval_step()`: Evaluation function
- `load_checkpoint()`: Model loading function

Models differ in how they process inputs (text) to produce outputs (spectrograms), their internal architectures, and how they address key challenges in TTS such as alignment between text and speech.

Sources:
- [TTS/tts/models/base_tts.py]()

## GlowTTS Model Architecture

GlowTTS is a flow-based generative model that enables fast, parallel text-to-speech synthesis.

### Key Characteristics:
- **Flow-based generative model** - uses normalizing flows for invertible transformations
- **Non-autoregressive** - generates all spectrogram frames in parallel
- **Monotonic alignment search** - learns alignments without attention mechanisms

### Architecture Diagram:

```mermaid
flowchart TD
    Input["Text Input"] --> Embed["Character Embedding"]
    Embed --> Encoder["Encoder"]
    Encoder --> Mean["Mean μ"]
    Encoder --> LogVar["Log Variance σ"]
    Encoder --> DurPredictor["Duration Predictor"]
    
    subgraph Training["Training Path"]
        Mean --> MAS["Monotonic Alignment Search"]
        LogVar --> MAS
        Target["Target Mel-Spectrogram"] --> DecoderBack["Backward Decoder"]
        DecoderBack --> Z["Latent Z"]
        Z --> MAS
        MAS --> AlignDur["Aligned Durations"]
    end
    
    subgraph Inference["Inference Path"]
        DurPredictor --> Durations["Predicted Durations"]
        Durations --> LengthReg["Length Regulator"]
        Mean --> LengthReg
        LogVar --> LengthReg
        LengthReg --> Flow["Flow-based Decoder"]
        NoiseGen["Noise Generator"] --> Flow
    end
    
    Flow --> MelSpec["Mel-Spectrogram"]
```

### Key Components:

1. **Encoder**: Transforms text embeddings into a latent distribution (mean and log variance)
   ```python
   self.encoder = Encoder(
       self.num_chars,
       out_channels=self.out_channels,
       hidden_channels=self.hidden_channels_enc,
       hidden_channels_dp=self.hidden_channels_dp,
       encoder_type=self.encoder_type,
       encoder_params=self.encoder_params,
       mean_only=self.mean_only,
       use_prenet=self.use_encoder_prenet,
       dropout_p_dp=self.dropout_p_dp,
       c_in_channels=self.c_in_channels,
   )
   ```

2. **Duration Predictor**: Predicts the duration of each input token
   ```python
   # In Encoder class:
   self.duration_predictor = DurationPredictor(
       hidden_channels + c_in_channels, hidden_channels_dp, 3, dropout_p_dp
   )
   ```

3. **Decoder**: Flow-based decoder to transform latent variables to mel-spectrograms
   ```python
   self.decoder = Decoder(
       self.out_channels,
       self.hidden_channels_dec,
       self.kernel_size_dec,
       self.dilation_rate,
       self.num_flow_blocks_dec,
       self.num_block_layers,
       dropout_p=self.dropout_p_dec,
       num_splits=self.num_splits,
       num_squeeze=self.num_squeeze,
       sigmoid_scale=self.sigmoid_scale,
       c_in_channels=self.c_in_channels,
   )
   ```

4. **Flow Layers**: Series of invertible transformations in the decoder
   ```python
   # In Decoder class:
   self.flows.append(ActNorm(channels=in_channels * num_squeeze))
   self.flows.append(InvConvNear(channels=in_channels * num_squeeze, num_splits=num_splits))
   self.flows.append(CouplingBlock(...))
   ```

5. **Monotonic Alignment Search**: Algorithm to learn the alignment between text and speech during training
   ```python
   # Finding the alignment path:
   with torch.no_grad():
       o_scale = torch.exp(-2 * o_log_scale)
       logp1 = torch.sum(-0.5 * math.log(2 * math.pi) - o_log_scale, [1]).unsqueeze(-1)
       logp2 = torch.matmul(o_scale.transpose(1, 2), -0.5 * (z**2))
       logp3 = torch.matmul((o_mean * o_scale).transpose(1, 2), z)
       logp4 = torch.sum(-0.5 * (o_mean**2) * o_scale, [1]).unsqueeze(-1)
       logp = logp1 + logp2 + logp3 + logp4
       attn = maximum_path(logp, attn_mask.squeeze(1)).unsqueeze(1).detach()
   ```

Sources:
- [TTS/tts/models/glow_tts.py:59-162]()
- [TTS/tts/models/glow_tts.py:241-259]()
- [TTS/tts/layers/glow_tts/encoder.py:15-179]()
- [TTS/tts/layers/glow_tts/decoder.py:50-142]()
- [TTS/tts/layers/glow_tts/glow.py:70-142]()
- [TTS/tts/layers/glow_tts/glow.py:144-233]()

## Tacotron Models

Tacotron and Tacotron2 are autoregressive encoder-attention-decoder architectures. These models generate speech sequentially, one frame at a time, using attention to align text and speech.

### Key Characteristics:
- **Autoregressive** - generates spectrogram frames sequentially
- **Attention-based** - uses attention mechanisms to align text and speech
- **Encoder-decoder architecture** - transforms text embeddings to acoustic features

### Architecture Diagram:

```mermaid
flowchart TD
    Input["Text Input"] --> Embed["Character Embedding"]
    Embed --> Encoder["Encoder"]
    
    subgraph Optional["Optional Components"]
        GST["Global Style Tokens"] -.-> EncoderOutput
        SpeakerEmb["Speaker Embedding"] -.-> EncoderOutput
        CapacitronVAE["Capacitron VAE"] -.-> EncoderOutput
    end
    
    Encoder --> EncoderOutput["Encoder Output"]
    EncoderOutput --> Attention["Attention Mechanism"]
    Attention --> Decoder["Decoder (RNN)"]
    PrevOutput["Previous Output"] --> Decoder
    
    Decoder --> DecoderOutput["Decoder Output"]
    DecoderOutput --> Postnet["Postnet"]
    DecoderOutput --> Stop["Stop Token Prediction"]
    
    Postnet --> MelSpec["Mel-Spectrogram"]
```

### Tacotron vs Tacotron2 Differences:

| Feature | Tacotron | Tacotron2 |
|---------|----------|-----------|
| Encoder | CBHG Encoder | Bi-directional LSTM |
| Decoder | GRU with content-based attention | LSTM with location-sensitive attention |
| Postnet | CBHG Network | 5-layer CNN |
| Output  | Linear spectrograms | Mel-spectrograms |

### Key Components:

1. **Embedding Layer**: Converts character/phoneme IDs to embeddings
   ```python
   # Tacotron:
   self.embedding = nn.Embedding(self.num_chars, 256, padding_idx=0)
   
   # Tacotron2:
   self.embedding = nn.Embedding(self.num_chars, 512, padding_idx=0)
   ```

2. **Encoder**: Processes input embeddings
   ```python
   # Tacotron:
   self.encoder = Encoder(self.encoder_in_features)
   
   # Tacotron2:
   self.encoder = Encoder(self.encoder_in_features)
   ```

3. **Decoder**: Generates mel frames using attention
   ```python
   # Tacotron:
   self.decoder = Decoder(
       self.decoder_in_features,
       self.decoder_output_dim,
       self.r,
       self.memory_size,
       self.attention_type,
       # ... other parameters
   )
   
   # Tacotron2:
   self.decoder = Decoder(
       self.decoder_in_features,
       self.decoder_output_dim,
       self.r,
       self.attention_type,
       # ... other parameters
   )
   ```

4. **Postnet**: Enhances the quality of generated spectrograms
   ```python
   # Tacotron:
   self.postnet = PostCBHG(self.decoder_output_dim)
   self.last_linear = nn.Linear(self.postnet.cbhg.gru_features * 2, self.out_channels)
   
   # Tacotron2:
   self.postnet = Postnet(self.out_channels)
   ```

5. **Optional Components** (for both models):
   - Global Style Tokens (GST)
   - Speaker embeddings for multi-speaker models
   - Capacitron VAE for enhanced expressiveness

Sources:
- [TTS/tts/models/tacotron.py:21-116]()
- [TTS/tts/models/tacotron2.py:21-145]()
- [TTS/tts/models/base_tacotron.py:21-77]()

## AlignTTS Model Architecture

AlignTTS is a feed-forward, non-autoregressive TTS model that uses a mixture density network (MDN) to learn the alignment between text and speech.

### Key Characteristics:
- **Non-autoregressive** - generates all spectrogram frames in parallel
- **Feed-Forward Transformer** - uses transformer blocks instead of recurrent networks
- **MDN-based alignment** - uses mixture density networks to model text-speech alignment

### Architecture Diagram:

```mermaid
flowchart TD
    Input["Text Input"] --> Embed["Character Embedding"]
    Embed --> Encoder["Encoder (Transformer)"]
    
    subgraph Training["Training Path"]
        Encoder --> MDN["Mixture Density Network"]
        TargetMel["Target Mel-Spectrogram"] --> MDN
        MDN --> AlignPath["Alignment Path"]
        AlignPath --> DurMAS["Durations (MAS)"]
        Encoder --> Expander["Output Expander"]
        DurMAS --> Expander
        Expander --> Decoder["Decoder (Transformer)"]
    end
    
    subgraph Inference["Inference Path"]
        Encoder --> DurPredictor["Duration Predictor"]
        DurPredictor --> Durations["Predicted Durations"]
        Durations --> LengthReg["Length Regulator"]
        Encoder --> LengthReg
        LengthReg --> DecoderInf["Decoder (Transformer)"]
    end
    
    Decoder --> MelSpec["Mel-Spectrogram"]
    DecoderInf --> MelSpecInf["Mel-Spectrogram"]
```

### Key Components:

1. **Embedding Layer**: Converts character/phoneme IDs to embeddings
   ```python
   self.emb = nn.Embedding(self.config.model_args.num_chars, self.config.model_args.hidden_channels)
   ```

2. **Encoder**: Processes embeddings using transformers or other architectures
   ```python
   self.encoder = Encoder(
       config.model_args.hidden_channels,
       config.model_args.hidden_channels,
       config.model_args.encoder_type,
       config.model_args.encoder_params,
       self.embedded_speaker_dim,
   )
   ```

3. **Decoder**: Transforms encoder outputs to mel-spectrograms
   ```python
   self.decoder = Decoder(
       config.model_args.out_channels,
       config.model_args.hidden_channels,
       config.model_args.decoder_type,
       config.model_args.decoder_params,
   )
   ```

4. **Duration Predictor**: Predicts the duration of each input token
   ```python
   self.duration_predictor = DurationPredictor(config.model_args.hidden_channels_dp)
   ```

5. **MDN Block**: Mixture Density Network for alignment modeling
   ```python
   self.mdn_block = MDNBlock(config.model_args.hidden_channels, 2 * config.model_args.out_channels)
   ```

6. **Training Phases**: AlignTTS uses a phased training approach
   ```python
   # Different training phases:
   if phase == 0:
       # train encoder and MDN
       # ...
   elif phase == 1:
       # train decoder
       # ...
   elif phase == 2:
       # train the whole except duration predictor
       # ...
   elif phase == 3:
       # train duration predictor
       # ...
   ```

Sources:
- [TTS/tts/models/align_tts.py:70-448]()
- [TTS/tts/models/align_tts.py:162-264]()
- [TTS/tts/models/align_tts.py:320-307]()

## Other Architecture Components

Several key components are shared across different model architectures:

### Duration Predictors

Duration predictors estimate how long each input token (character/phoneme) should be pronounced:

```mermaid
flowchart LR
    Input["Input Features"] --> Conv1["Conv1D Layer"]
    Conv1 --> Activation1["Activation (ReLU)"]
    Activation1 --> Norm1["Normalization"]
    Norm1 --> Dropout1["Dropout"]
    Dropout1 --> Conv2["Conv1D Layer"]
    Conv2 --> Activation2["Activation (ReLU)"]
    Activation2 --> Norm2["Normalization"]
    Norm2 --> Dropout2["Dropout"]
    Dropout2 --> ProjectionLayer["Projection Layer"]
    ProjectionLayer --> Durations["Duration Predictions"]
```

Implemented as:

```python
# GlowTTS Duration Predictor
class DurationPredictor(nn.Module):
    def __init__(self, in_channels, hidden_channels, kernel_size, dropout_p, cond_channels=None, language_emb_dim=None):
        # ...
        self.conv_1 = nn.Conv1d(in_channels, hidden_channels, kernel_size, padding=kernel_size // 2)
        self.norm_1 = LayerNorm(hidden_channels)
        self.conv_2 = nn.Conv1d(hidden_channels, hidden_channels, kernel_size, padding=kernel_size // 2)
        self.norm_2 = LayerNorm(hidden_channels)
        self.proj = nn.Conv1d(hidden_channels, 1, 1)
        # ...
```

For more advanced models like VITS, a stochastic duration predictor is used instead, based on normalizing flows:

```python
# VITS Stochastic Duration Predictor
class StochasticDurationPredictor(nn.Module):
    def __init__(self, in_channels, hidden_channels, kernel_size, dropout_p, num_flows=4, cond_channels=0, language_emb_dim=0):
        # ...
        self.flows = nn.ModuleList()
        self.flows.append(ElementwiseAffine(2))
        self.flows += [ConvFlow(2, hidden_channels, kernel_size, num_layers=3) for _ in range(num_flows)]
        # ...
```

Sources:
- [TTS/tts/layers/glow_tts/duration_predictor.py:7-69]()
- [TTS/tts/layers/vits/stochastic_duration_predictor.py:150-294]()

### Flow Blocks

Flow blocks are the core component of flow-based models like GlowTTS:

```mermaid
flowchart TD
    Input["Input"] --> ActNorm["Activation Normalization"]
    ActNorm --> InvConv["Invertible 1x1 Convolution"]
    InvConv --> Coupling["Affine Coupling Layer"]
    Coupling --> Output["Output"]

    subgraph AffineCoupling["Affine Coupling Block"]
        Split["Split Input"] --> Transform["Transform Half"]
        Transform --> Scale["Scale & Shift"]
        Split --> Unchanged["Unchanged Half"]
        Scale --> Concat["Concatenate"]
        Unchanged --> Concat
    end
```

The coupling block is particularly important for maintaining invertibility:

```python
class CouplingBlock(nn.Module):
    def __init__(self, in_channels, hidden_channels, kernel_size, dilation_rate, num_layers,
                c_in_channels=0, dropout_p=0, sigmoid_scale=False):
        # ...
        self.start = torch.nn.utils.parametrizations.weight_norm(nn.Conv1d(in_channels // 2, hidden_channels, 1))
        self.end = nn.Conv1d(hidden_channels, in_channels, 1)
        self.wn = WN(hidden_channels, hidden_channels, kernel_size, dilation_rate, num_layers, 
                     c_in_channels, dropout_p)
        # ...
```

Sources:
- [TTS/tts/layers/glow_tts/glow.py:144-233]()
- [TTS/tts/layers/glow_tts/glow.py:70-142]()
- [TTS/tts/layers/glow_tts/decoder.py:50-142]()

### Speaker Conditioning

Models with multi-speaker capabilities can condition the synthesis on speaker information in various ways:

```mermaid
flowchart LR
    subgraph SpeakerEmbedding["Speaker Embedding Methods"]
        ID["Speaker ID"] --> Embedding["Lookup Embedding"]
        DVector["D-Vector"] --> Normalize["Normalization"]
    end
    
    subgraph ConditioningMethods["Conditioning Methods"]
        Add["Addition"]
        Concat["Concatenation"]
    end
    
    SpeakerEmbedding --> ConditioningMethods
    ConditioningMethods --> ModelFeatures["Model Feature Maps"]
```

Implemented as:

```python
# Initialize speaker embedding layer
def init_multispeaker(self, config: Coqpit):
    # ...
    if config.use_speaker_embedding and not config.use_d_vector_file:
        self.embedded_speaker_dim = self.hidden_channels_enc
        self.emb_g = nn.Embedding(self.num_speakers, self.hidden_channels_enc)
    # ...

# Adding speaker embedding to features
def _sum_speaker_embedding(self, x, g):
    if hasattr(self, "proj_g"):
        g = self.proj_g(g)
    return x + g

# Concatenating speaker embedding
def _concat_speaker_embedding(self, x, g):
    g_exp = g.expand(-1, -1, x.size(-1))
    x = torch.cat([x, g_exp], 1)
    return x
```

Sources:
- [TTS/tts/models/align_tts.py:210-217]()
- [TTS/tts/models/glow_tts.py:107-135]()
- [TTS/tts/models/base_tacotron.py:276-287]()

## Model Implementation Patterns

Across the different model architectures, several common implementation patterns are used:

### Forward and Inference Methods

All models implement two key methods:
- `forward()`: Used during training, often with teacher forcing
- `inference()`: Used during inference, without teacher forcing

```python
# GlowTTS example
def forward(self, x, x_lengths, y, y_lengths=None, aux_input={"d_vectors": None, "speaker_ids": None}):
    # Training forward pass with access to ground truth
    # ...

@torch.no_grad()
def inference(self, x, aux_input={"x_lengths": None, "d_vectors": None, "speaker_ids": None}):
    # Inference without ground truth
    # ...
```

### Training and Evaluation Steps

Models also implement training and evaluation steps:

```python
def train_step(self, batch: dict, criterion: nn.Module):
    # Extract inputs from batch
    text_input = batch["text_input"]
    text_lengths = batch["text_lengths"]
    mel_input = batch["mel_input"]
    # ...
    
    # Forward pass
    outputs = self.forward(text_input, text_lengths, mel_input, mel_lengths, aux_input)
    
    # Compute loss
    loss_dict = criterion(...)
    
    return outputs, loss_dict
```

### Initialization from Config

Models can be initialized from a configuration object:

```python
@staticmethod
def init_from_config(config: "ModelConfig", samples: Union[List[List], List[Dict]] = None):
    # Initialize audio processor
    ap = AudioProcessor.init_from_config(config)
    
    # Initialize tokenizer
    tokenizer, new_config = TTSTokenizer.init_from_config(config)
    
    # Initialize speaker manager
    speaker_manager = SpeakerManager.init_from_config(config, samples)
    
    # Return initialized model
    return ModelClass(new_config, ap, tokenizer, speaker_manager)
```

Sources:
- [TTS/tts/models/glow_tts.py:193-374]()
- [TTS/tts/models/glow_tts.py:376-426]()
- [TTS/tts/models/glow_tts.py:543-557]()
- [TTS/tts/models/tacotron.py:280-330]()
- [TTS/tts/models/align_tts.py:342-363]()

## Model Selection Guidelines

When choosing a model architecture for a TTS application, consider these factors:

| Model | Parallel? | Quality | Training Speed | Inference Speed | Use Case |
|-------|-----------|---------|---------------|----------------|----------|
| Tacotron/Tacotron2 | No | High | Slow | Medium | High-quality with medium-sized datasets |
| GlowTTS | Yes | Good | Medium | Fast | Applications requiring fast inference |
| AlignTTS | Yes | Good | Medium | Fast | Balance between quality and speed |

For more detailed information on specific model variants, see:
- [VITS Model](#4.1)
- [XTTS Model](#4.2)
- [Tacotron Models](#4.3)
- [GlowTTS and AlignTTS](#4.4)
- [Vocoder Models](#4.5)

---

