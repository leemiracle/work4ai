<!-- source: DeepWiki mcp.deepwiki.com · repo jaywalnut310/vits · page 5 Inference Process · fetched 2026-12-09 -->

# Inference Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models.py](models.py)

</details>



This document explains the inference process in VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech), focusing on how a trained model generates speech from text inputs. Unlike the [Training Process](#4), which involves optimizing model parameters, inference is about using those parameters to synthesize speech.

## Inference Pipeline Overview

The VITS inference pipeline consists of several key stages that transform text input into audio output. The following diagram illustrates this flow:

```mermaid
flowchart LR
    subgraph "VITS Inference Pipeline"
        TextInput["Text Input"] --> TextEncoder["TextEncoder"]
        TextEncoder --> PriorParams["Prior Distribution\n(m_p, logs_p)"]
        
        SpeakerID["Speaker ID\n(optional)"] -.-> SpeakerEmb["Speaker Embedding"]
        SpeakerEmb -.-> TextEncoder
        SpeakerEmb -.-> DurPredictor
        SpeakerEmb -.-> FlowModule
        SpeakerEmb -.-> Generator
        
        TextEncoder --> DurPredictor["StochasticDurationPredictor"]
        DurPredictor --> Durations["Durations (w)"]
        Durations --> PathGen["Path Generation"]
        
        PriorParams --> PriorExpand["Prior Expansion"]
        PathGen --> PriorExpand
        
        PriorExpand --> NoiseSample["Noise Sampling\n(z_p)"]
        NoiseSample --> FlowModule["ResidualCouplingBlock\n(reverse mode)"]
        
        FlowModule --> Generator["Generator"]
        Generator --> Audio["Output Audio"]
    end
```

Sources: [models.py:499-523](), [README.md:17-23]()

## Components and Data Flow

The inference process involves multiple components with specific responsibilities:

```mermaid
graph TD
    subgraph "SynthesizerTrn.infer"
        TextEnc["enc_p\n(TextEncoder)"]
        DurPred["dp\n(StochasticDurationPredictor)"]
        Flow["flow\n(ResidualCouplingBlock)"]
        Dec["dec\n(Generator)"]
        
        Input["x (text tokens)"] --> TextEnc
        TextEnc --> X["x (encoded text)"]
        TextEnc --> M_P["m_p (prior mean)"]
        TextEnc --> LOGS_P["logs_p (prior log variance)"]
        
        X --> DurPred
        DurPred --> Logw["logw (log durations)"]
        Logw --> W["w (durations)"]
        W --> W_CEIL["w_ceil (ceil durations)"]
        W_CEIL --> PathGen["commons.generate_path"]
        PathGen --> Attn["attn (alignment matrix)"]
        
        Attn --> M_P_EXPANDED["m_p (expanded)"]
        Attn --> LOGS_P_EXPANDED["logs_p (expanded)"]
        
        M_P_EXPANDED --> Sample["z_p = m_p + noise * exp(logs_p)"]
        LOGS_P_EXPANDED --> Sample
        Sample --> Z_P["z_p (prior samples)"]
        
        Z_P --> Flow
        Flow --> Z["z (transformed samples)"]
        
        Z --> Dec
        Dec --> Output["o (audio output)"]
    end
```

Sources: [models.py:499-523]()

## Text-to-Speech Inference Steps

The text-to-speech inference is implemented in the `infer` method of the `SynthesizerTrn` class. Let's break down the process in detail:

### 1. Text Encoding

The input text is first encoded by the text encoder:

```python
x, m_p, logs_p, x_mask = self.enc_p(x, x_lengths)
```

This produces:
- `m_p`: Mean parameters of the prior distribution
- `logs_p`: Log-variance parameters of the prior distribution
- `x_mask`: Mask indicating valid positions in the text sequence

Sources: [models.py:500]()

### 2. Speaker Embedding (Multi-Speaker Models)

For multi-speaker models, a speaker embedding is generated from the speaker ID:

```python
if self.n_speakers > 0:
    g = self.emb_g(sid).unsqueeze(-1)  # [b, h, 1]
else:
    g = None
```

This embedding conditions various components of the model to produce speaker-specific characteristics.

Sources: [models.py:501-504]()

### 3. Duration Prediction

The model predicts the duration of each phoneme/token:

```python
if self.use_sdp:
    logw = self.dp(x, x_mask, g=g, reverse=True, noise_scale=noise_scale_w)
else:
    logw = self.dp(x, x_mask, g=g)
w = torch.exp(logw) * x_mask * length_scale
```

The stochastic duration predictor generates log-durations which are then exponentiated to get the actual durations. The `length_scale` parameter allows controlling the overall speech speed.

Sources: [models.py:506-510]()

### 4. Alignment Path Generation

The predicted durations are used to create an alignment between text tokens and audio frames:

```python
w_ceil = torch.ceil(w)
y_lengths = torch.clamp_min(torch.sum(w_ceil, [1, 2]), 1).long()
y_mask = torch.unsqueeze(commons.sequence_mask(y_lengths, None), 1).to(x_mask.dtype)
attn_mask = torch.unsqueeze(x_mask, 2) * torch.unsqueeze(y_mask, -1)
attn = commons.generate_path(w_ceil, attn_mask)
```

This creates an attention matrix that maps each text token to a corresponding segment in the output audio sequence.

Sources: [models.py:511-515]()

### 5. Prior Distribution Expansion

The prior distribution parameters are expanded according to the generated alignment:

```python
m_p = torch.matmul(attn.squeeze(1), m_p.transpose(1, 2)).transpose(1, 2)
logs_p = torch.matmul(attn.squeeze(1), logs_p.transpose(1, 2)).transpose(1, 2)
```

This step matches the dimensions of the prior parameters to the length of the output audio sequence.

Sources: [models.py:517-518]()

### 6. Noise Sampling and Flow Transformation

Random noise is sampled from the prior distribution and transformed through the flow module:

```python
z_p = m_p + torch.randn_like(m_p) * torch.exp(logs_p) * noise_scale
z = self.flow(z_p, y_mask, g=g, reverse=True)
```

The `noise_scale` parameter controls the variation in the generated speech. Higher values produce more varied speech patterns.

Sources: [models.py:520-521]()

### 7. Audio Generation

Finally, the latent representation is passed to the generator (decoder) to produce the audio waveform:

```python
o = self.dec((z * y_mask)[:,:,:max_len], g=g)
```

The generator converts the latent representation into an audio waveform through a series of upsampling and residual convolution operations.

Sources: [models.py:522]()

## Voice Conversion Inference

VITS also supports voice conversion through the `voice_conversion` method. This allows converting speech from one speaker to another while preserving content.

```mermaid
flowchart LR
    subgraph "voice_conversion method"
        AudioInput["Input Audio (y)"] --> PosteriorEnc["enc_q\n(PosteriorEncoder)"]
        
        SrcID["Source Speaker ID"] --> SrcEmbed["Source Speaker Embedding (g_src)"]
        TgtID["Target Speaker ID"] --> TgtEmbed["Target Speaker Embedding (g_tgt)"]
        
        SrcEmbed --> PosteriorEnc
        PosteriorEnc --> Z["Latent z"]
        
        Z --> FlowForward["flow\n(forward direction)"]
        SrcEmbed --> FlowForward
        FlowForward --> Z_P["Intermediate z_p"]
        
        Z_P --> FlowReverse["flow\n(reverse direction)"]
        TgtEmbed --> FlowReverse
        FlowReverse --> Z_HAT["Transformed z_hat"]
        
        Z_HAT --> Generator["dec\n(Generator)"]
        TgtEmbed --> Generator
        Generator --> ConvertedAudio["Converted Audio (o_hat)"]
    end
```

Sources: [models.py:525-533]()

The voice conversion process involves:

1. Encoding input audio using the posterior encoder with source speaker conditioning
2. Forward transformation through the flow module with source speaker information
3. Reverse transformation through the flow module with target speaker information
4. Decoding the transformed representation to generate audio with the target speaker's voice

This effectively transfers speaker characteristics while preserving the content of the original speech.

## Inference Parameters

VITS inference supports several parameters that can control the characteristics of the generated speech:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `noise_scale` | Controls variation in speech | Higher values → more variation in pitch and prosody |
| `length_scale` | Controls speech speed | Values > 1 → slower speech, < 1 → faster speech |
| `noise_scale_w` | Controls randomness in durations | Higher values → more varied timing |
| `max_len` | Maximum output length | Limits the length of generated audio |

Sources: [models.py:499-523]()

## Using the Inference Process

The repository includes an example notebook (`inference.ipynb`) that demonstrates how to use the inference process. The basic workflow involves:

1. Loading a trained model
2. Preprocessing text input (converting to phonemes and numeric tokens)
3. Running the `infer` method with desired parameters
4. Post-processing the audio output (if needed)

For voice conversion, the workflow involves:
1. Loading a multi-speaker model
2. Processing source audio
3. Running the `voice_conversion` method with source and target speaker IDs
4. Processing the resulting audio

The inference process can be used interactively through the provided Colab notebook mentioned in the README, making it accessible even without local setup.

Sources: [README.md:57-58](), [README.md:13]()

## Inference Modes Comparison

Below is a comparison of the different inference modes available in VITS:

| Feature | Text-to-Speech | Voice Conversion |
|---------|---------------|------------------|
| **Input** | Text tokens | Audio waveform |
| **Output** | Audio waveform | Audio waveform |
| **Main Method** | `SynthesizerTrn.infer()` | `SynthesizerTrn.voice_conversion()` |
| **Flow Direction** | Reverse only | Forward then Reverse |
| **Speaker Control** | Optional | Required (source and target) |
| **Content Source** | Input text | Input audio |
| **Use Case** | Generating speech from text | Changing speaker characteristics |

Sources: [models.py:499-533]()

---

