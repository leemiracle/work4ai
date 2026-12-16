<!-- source: DeepWiki mcp.deepwiki.com · repo espnet/espnet · page 6 Speech Enhancement and Separation · fetched 2026-11-19 -->

# Speech Enhancement and Separation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/test_integration_espnet2.sh](ci/test_integration_espnet2.sh)
- [ci/test_integration_espnetez.sh](ci/test_integration_espnetez.sh)
- [egs2/TEMPLATE/asr1/asr.sh](egs2/TEMPLATE/asr1/asr.sh)
- [egs2/TEMPLATE/diar1/diar.sh](egs2/TEMPLATE/diar1/diar.sh)
- [egs2/TEMPLATE/enh1/enh.sh](egs2/TEMPLATE/enh1/enh.sh)
- [egs2/TEMPLATE/enh_asr1/enh_asr.sh](egs2/TEMPLATE/enh_asr1/enh_asr.sh)
- [egs2/TEMPLATE/enh_diar1/enh_diar.sh](egs2/TEMPLATE/enh_diar1/enh_diar.sh)
- [egs2/TEMPLATE/enh_st1/enh_st.sh](egs2/TEMPLATE/enh_st1/enh_st.sh)
- [egs2/TEMPLATE/slu1/slu.sh](egs2/TEMPLATE/slu1/slu.sh)
- [egs2/TEMPLATE/svs1/svs.sh](egs2/TEMPLATE/svs1/svs.sh)
- [egs2/TEMPLATE/tts1/tts.sh](egs2/TEMPLATE/tts1/tts.sh)
- [egs2/TEMPLATE/uasr1/uasr.sh](egs2/TEMPLATE/uasr1/uasr.sh)
- [egs2/librimix/tse1/cmd.sh](egs2/librimix/tse1/cmd.sh)
- [egs2/librimix/tse1/conf/pbs.conf](egs2/librimix/tse1/conf/pbs.conf)
- [egs2/librimix/tse1/conf/queue.conf](egs2/librimix/tse1/conf/queue.conf)
- [egs2/librimix/tse1/conf/slurm.conf](egs2/librimix/tse1/conf/slurm.conf)
- [egs2/librimix/tse1/conf/train.yaml](egs2/librimix/tse1/conf/train.yaml)
- [egs2/librimix/tse1/conf/tuning/train_enh_tse_td_speakerbeam_16k.yaml](egs2/librimix/tse1/conf/tuning/train_enh_tse_td_speakerbeam_16k.yaml)
- [egs2/librimix/tse1/db.sh](egs2/librimix/tse1/db.sh)
- [egs2/librimix/tse1/local/asr_data_prep.sh](egs2/librimix/tse1/local/asr_data_prep.sh)
- [egs2/librispeech/ssl1/conf/tuning/train_ssl_torchaudiohubert_base_960h_pretrain_it2_40ms.yaml](egs2/librispeech/ssl1/conf/tuning/train_ssl_torchaudiohubert_base_960h_pretrain_it2_40ms.yaml)
- [egs2/mini_an4/asr2/conf/train_asr_transformer_debug.yaml](egs2/mini_an4/asr2/conf/train_asr_transformer_debug.yaml)
- [egs2/mini_an4/enh_asr1/conf/train_debug.yaml](egs2/mini_an4/enh_asr1/conf/train_debug.yaml)
- [egs2/mini_an4/spk1/conf/train_conformer.yaml](egs2/mini_an4/spk1/conf/train_conformer.yaml)
- [egs2/mini_an4/spk1/conf/train_ecapa.yaml](egs2/mini_an4/spk1/conf/train_ecapa.yaml)
- [egs2/mini_an4/spk1/conf/train_identity.yaml](egs2/mini_an4/spk1/conf/train_identity.yaml)
- [egs2/mini_an4/spk1/conf/train_rawnet3_dataaug_debug.yaml](egs2/mini_an4/spk1/conf/train_rawnet3_dataaug_debug.yaml)
- [egs2/mini_an4/spk1/conf/train_rawnet3_debug.yaml](egs2/mini_an4/spk1/conf/train_rawnet3_debug.yaml)
- [egs2/mini_an4/spk1/conf/train_rawnet3_sampler.yaml](egs2/mini_an4/spk1/conf/train_rawnet3_sampler.yaml)
- [egs2/mini_an4/spk1/conf/train_ska.yaml](egs2/mini_an4/spk1/conf/train_ska.yaml)
- [egs2/mini_an4/spk1/conf/train_xvector.yaml](egs2/mini_an4/spk1/conf/train_xvector.yaml)
- [egs2/mini_an4/tse1/local/data.sh](egs2/mini_an4/tse1/local/data.sh)
- [egs2/mini_an4/tts1/conf/gan_tts/train_vits_debug.yaml](egs2/mini_an4/tts1/conf/gan_tts/train_vits_debug.yaml)
- [egs2/wsj0_2mix/enh1/conf/tuning/train_enh_rnn_tf.yaml](egs2/wsj0_2mix/enh1/conf/tuning/train_enh_rnn_tf.yaml)
- [espnet2/asr/encoder/hubert_encoder.py](espnet2/asr/encoder/hubert_encoder.py)
- [espnet2/bin/enh_inference.py](espnet2/bin/enh_inference.py)
- [espnet2/bin/enh_scoring.py](espnet2/bin/enh_scoring.py)
- [espnet2/bin/hubert_train.py](espnet2/bin/hubert_train.py)
- [espnet2/enh/espnet_model.py](espnet2/enh/espnet_model.py)
- [espnet2/enh/espnet_model_tse.py](espnet2/enh/espnet_model_tse.py)
- [espnet2/enh/extractor/abs_extractor.py](espnet2/enh/extractor/abs_extractor.py)
- [espnet2/enh/extractor/td_speakerbeam_extractor.py](espnet2/enh/extractor/td_speakerbeam_extractor.py)
- [espnet2/enh/loss/criterions/abs_loss.py](espnet2/enh/loss/criterions/abs_loss.py)
- [espnet2/enh/loss/criterions/tf_domain.py](espnet2/enh/loss/criterions/tf_domain.py)
- [espnet2/enh/loss/criterions/time_domain.py](espnet2/enh/loss/criterions/time_domain.py)
- [espnet2/enh/loss/wrappers/abs_wrapper.py](espnet2/enh/loss/wrappers/abs_wrapper.py)
- [espnet2/enh/loss/wrappers/pit_solver.py](espnet2/enh/loss/wrappers/pit_solver.py)
- [espnet2/hubert/espnet_model.py](espnet2/hubert/espnet_model.py)
- [espnet2/hubert/hubert_loss.py](espnet2/hubert/hubert_loss.py)
- [espnet2/main_funcs/collect_stats.py](espnet2/main_funcs/collect_stats.py)
- [espnet2/tasks/enh.py](espnet2/tasks/enh.py)
- [espnet2/tasks/enh_s2t.py](espnet2/tasks/enh_s2t.py)
- [espnet2/tasks/enh_tse.py](espnet2/tasks/enh_tse.py)
- [espnet2/tasks/hubert.py](espnet2/tasks/hubert.py)
- [espnet2/train/collate_fn.py](espnet2/train/collate_fn.py)
- [espnet2/train/preprocessor.py](espnet2/train/preprocessor.py)
- [test/espnet2/bin/test_enh_inference.py](test/espnet2/bin/test_enh_inference.py)
- [test/espnet2/enh/loss/criterions/test_tf_domain.py](test/espnet2/enh/loss/criterions/test_tf_domain.py)
- [test/espnet2/enh/loss/criterions/test_time_domain.py](test/espnet2/enh/loss/criterions/test_time_domain.py)
- [test/espnet2/enh/loss/wrappers/test_dpcl_solver.py](test/espnet2/enh/loss/wrappers/test_dpcl_solver.py)
- [test/espnet2/enh/separator/test_dan_separator.py](test/espnet2/enh/separator/test_dan_separator.py)
- [test/espnet2/enh/separator/test_dpcl_separator.py](test/espnet2/enh/separator/test_dpcl_separator.py)
- [test/espnet2/enh/test_espnet_model.py](test/espnet2/enh/test_espnet_model.py)
- [test/espnetez/test_integration_espnetez.py](test/espnetez/test_integration_espnetez.py)
- [test/espnetez/test_integration_espnetez_ft.py](test/espnetez/test_integration_espnetez_ft.py)

</details>



This page documents ESPnet2's speech enhancement and separation framework. It covers single-channel and multi-channel speech enhancement, multi-speaker source separation, and target speaker extraction. For joint enhancement with ASR, see [ENH_ASR](#234). For diarization, see [DIAR](#7.4).

## Overview

The enhancement framework in ESPnet2 provides a modular architecture for speech enhancement and separation tasks. It supports:

- **Speech Enhancement**: Removing noise and reverberation from single or multi-channel audio
- **Speech Separation**: Separating multiple speakers from a mixture
- **Target Speaker Extraction (TSE)**: Extracting a specific speaker using enrollment audio
- **Multi-condition Training**: Handling various acoustic conditions in a unified model

The framework is built around an encoder-separator-decoder architecture with flexible loss functions and supports both time-domain and frequency-domain processing.

**Sources**: [espnet2/enh/espnet_model.py:1-160](), [espnet2/tasks/enh.py:1-100]()

## Core Architecture

### Model Components

```mermaid
graph TB
    subgraph "ESPnetEnhancementModel"
        Input["speech_mix<br/>(Batch, samples)"]
        Encoder["encoder: AbsEncoder<br/>STFTEncoder | ConvEncoder | NullEncoder"]
        Separator["separator: AbsSeparator<br/>RNN | DPRNN | TCN | Transformer<br/>Conformer | BSRNN | TFGridNet"]
        Decoder["decoder: AbsDecoder<br/>STFTDecoder | ConvDecoder | NullDecoder"]
        Output["speech_pre<br/>(Batch, num_spk, samples)"]
        
        LossWrappers["loss_wrappers: List[AbsLossWrapper]<br/>PITSolver | FixedOrderSolver<br/>MultiLayerPITSolver | MixITSolver"]
        Criterion["criterion: AbsEnhLoss<br/>SISNRLoss | SDRLoss<br/>FrequencyDomainMSE | etc."]
    end
    
    subgraph "Training References"
        SpeechRef["speech_ref1..N<br/>(Batch, samples)"]
        NoiseRef["noise_ref1 (optional)<br/>(Batch, samples)"]
        DereverbRef["dereverb_ref1 (optional)<br/>(Batch, samples)"]
    end
    
    Input --> Encoder
    Encoder --> |"Features<br/>(e.g., STFT spec)"| Separator
    Separator --> |"Enhanced Features<br/>(Batch, num_spk, ...)"| Decoder
    Decoder --> Output
    
    Output --> LossWrappers
    SpeechRef --> LossWrappers
    NoiseRef -.-> LossWrappers
    DereverbRef -.-> LossWrappers
    LossWrappers --> Criterion
    Criterion --> Loss["Loss Value"]
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
    style Loss fill:#f9f9f9
```

**ESPnetEnhancementModel Structure**

The `ESPnetEnhancementModel` class orchestrates the enhancement pipeline. Key attributes:
- `encoder`: Converts time-domain waveforms to feature representations
- `separator`: Processes features to produce enhanced/separated outputs
- `decoder`: Reconstructs time-domain waveforms from features
- `loss_wrappers`: Wraps loss criteria with permutation solvers
- `num_spk`: Number of target speakers (sources)
- `flexible_numspk`: Whether to allow variable number of speakers

**Sources**: [espnet2/enh/espnet_model.py:31-160](), [espnet2/tasks/enh.py:196-220]()

### Data Flow Through the Model

```mermaid
graph LR
    subgraph "Forward Pass"
        Mix["speech_mix<br/>(B, T)"] --> NormVar["Normalize Variance<br/>(optional)"]
        NormVar --> Resample["Resample to 48kHz<br/>(if always_forward_in_48k)"]
        Resample --> EncFwd["encoder(speech, lengths, fs)"]
        EncFwd --> EncOut["feature<br/>(B, T', F)"]
        
        EncOut --> SepFwd["separator(feature, lengths)"]
        
        subgraph "Separator Types"
            SepFwd --> Output1["Time-freq mask output"]
            SepFwd --> Output2["Time-domain signal output"]
            SepFwd --> Output3["Complex spectrum output"]
        end
        
        Output1 --> MaskMul["mask * mix_spectrum"]
        Output2 --> DecFwd["decoder(feature, lengths)"]
        Output3 --> DecFwd
        MaskMul --> DecFwd
        
        DecFwd --> DecOut["speech_pre<br/>(B, num_spk, T)"]
        DecOut --> DownSample["Downsample to orig fs<br/>(if needed)"]
        DownSample --> RestoreVar["Restore Variance<br/>(if normalized)"]
    end
    
    subgraph "Loss Computation"
        RestoreVar --> LossCalc["loss_wrappers.forward()"]
        Ref["speech_ref<br/>(B, num_spk, T)"] --> LossCalc
        LossCalc --> PITSolve["Permutation Search<br/>(if using PITSolver)"]
        PITSolve --> CritLoss["criterion.forward()"]
        CritLoss --> FinalLoss["loss, stats, weight"]
    end
```

**Forward Pass Details**

The forward method in `ESPnetEnhancementModel` performs:

1. **Input Processing** [espnet2/enh/espnet_model.py:161-307]():
   - Organize reference signals (speech_ref, noise_ref, dereverb_ref)
   - Handle variable number of speakers if `flexible_numspk=True`
   - Optionally normalize signal variance per channel or globally
   - Resample to 48kHz if `always_forward_in_48k=True` for bandwidth unification

2. **Encoding** [espnet2/enh/espnet_model.py:308-340]():
   - Convert waveform to feature representation (e.g., STFT spectrogram)
   - Pass sampling frequency `fs` for adaptive processing (BSRNN, USES, TFGridNetV3)

3. **Separation** [espnet2/enh/espnet_model.py:341-390]():
   - Process features through separator network
   - Output can be masks, enhanced features, or time-domain signals
   - Apply masks to mixture if separator outputs masks

4. **Decoding** [espnet2/enh/espnet_model.py:391-420]():
   - Reconstruct time-domain waveforms
   - Optionally enforce STFT consistency for frequency-domain losses

5. **Loss Calculation** [espnet2/enh/espnet_model.py:421-550]():
   - Iterate through loss wrappers in order
   - Each wrapper handles permutation solving if needed
   - Aggregate losses with per-wrapper weights and per-category weights

**Sources**: [espnet2/enh/espnet_model.py:161-550]()

## Encoder-Separator-Decoder Architecture

### Encoder Options

| Encoder Type | Class | Feature Type | Use Case |
|-------------|-------|--------------|----------|
| `stft` | `STFTEncoder` | STFT complex spectrum | Frequency-domain processing |
| `conv` | `ConvEncoder` | Learned embeddings | End-to-end time-domain models |
| `same` | `NullEncoder` | Raw waveform | Time-domain models without encoding |

**STFTEncoder** [espnet2/enh/encoder/stft_encoder.py]():
- Parameters: `n_fft`, `hop_length`, `win_length`, `window`
- Outputs complex-valued STFT features
- Option to use PyTorch built-in complex tensors (`use_builtin_complex`)

**ConvEncoder** [espnet2/enh/encoder/conv_encoder.py]():
- 1D convolutional layer with configurable `kernel_size` and `stride`
- Typically used with Conv-TasNet architectures
- Output: (Batch, channel, Time')

**Sources**: [espnet2/tasks/enh.py:87-92](), [espnet2/enh/encoder/stft_encoder.py:1-50](), [espnet2/enh/encoder/conv_encoder.py:1-40]()

### Separator Architectures

```mermaid
graph TB
    subgraph "Separator Categories"
        FreqDomain["Frequency-Domain Separators"]
        TimeDomain["Time-Domain Separators"]
        Hybrid["Hybrid Separators"]
    end
    
    FreqDomain --> RNN["RNNSeparator<br/>BLSTM layers"]
    FreqDomain --> DPRNN["DPRNNSeparator<br/>Dual-path RNN"]
    FreqDomain --> TCN["TCNSeparator<br/>Temporal Conv Network"]
    FreqDomain --> Trans["TransformerSeparator<br/>Self-attention"]
    FreqDomain --> Conf["ConformerSeparator<br/>Convolution + Attention"]
    
    TimeDomain --> ConvTas["ConvTasNet<br/>(via Conv encoder/decoder)"]
    TimeDomain --> DPT["DPTNetSeparator<br/>Dual-path Transformer"]
    
    Hybrid --> DCCRN["DCCRNSeparator<br/>Complex conv-recurrent"]
    Hybrid --> BSRNN["BSRNNSeparator<br/>Band-split RNN"]
    Hybrid --> TFGrid["TFGridNet/V2/V3<br/>Time-Freq Grid Network"]
    Hybrid --> USES["USESSeparator<br/>Unconstrained separation"]
    
    subgraph "Beamforming-based"
        Neural["NeuralBeamformer<br/>WPE + MVDR beamforming"]
    end
    
    style RNN fill:#e8f4f8
    style DPRNN fill:#e8f4f8
    style ConvTas fill:#f8e8e8
    style BSRNN fill:#f8f8e8
    style Neural fill:#e8f8e8
```

**Separator Architecture Overview**

**Frequency-Domain Separators** operate on STFT features:
- **RNNSeparator** [espnet2/enh/separator/rnn_separator.py](): Stacked BLSTM layers with linear projection
- **DPRNNSeparator** [espnet2/enh/separator/dprnn_separator.py](): Dual-path processing (intra-chunk and inter-chunk RNNs)
- **TCNSeparator** [espnet2/enh/separator/tcn_separator.py](): Temporal convolutional network with residual blocks
- **TransformerSeparator** [espnet2/enh/separator/transformer_separator.py](): Multi-head self-attention
- **ConformerSeparator** [espnet2/enh/separator/conformer_separator.py](): Combines convolution and self-attention

**Time-Domain Separators** process encoded waveforms directly:
- Used with `ConvEncoder`/`ConvDecoder`
- Examples: Conv-TasNet architecture

**Hybrid Separators**:
- **BSRNNSeparator** [espnet2/enh/separator/bsrnn_separator.py](): Band-split RNN with full-band and sub-band modeling
- **TFGridNet/V2/V3** [espnet2/enh/separator/tfgridnet_separator.py](): Grid-like architecture processing time and frequency axes
- **DCCRNSeparator** [espnet2/enh/separator/dccrn_separator.py](): Complex-valued conv-recurrent network
- **USESSeparator** [espnet2/enh/separator/uses_separator.py](): Unconstrained separation with sub-band processing

**Beamforming-Based**:
- **NeuralBeamformer** [espnet2/enh/separator/neural_beamformer.py](): Combines WPE (dereverberation) and MVDR beamforming with neural mask estimation

**Sources**: [espnet2/tasks/enh.py:94-124](), [espnet2/enh/separator/]()

### Decoder Options

| Decoder Type | Class | Operation | Inverse Of |
|-------------|-------|-----------|-----------|
| `stft` | `STFTDecoder` | Inverse STFT | `STFTEncoder` |
| `conv` | `ConvDecoder` | Transposed convolution | `ConvEncoder` |
| `same` | `NullDecoder` | Identity (pass-through) | `NullEncoder` |

**STFTDecoder** [espnet2/enh/decoder/stft_decoder.py]():
- Reconstructs time-domain signal via overlap-add
- Must have matching parameters with `STFTEncoder`

**ConvDecoder** [espnet2/enh/decoder/conv_decoder.py]():
- Transposed 1D convolution
- Parameters must match `ConvEncoder` for proper reconstruction

**Sources**: [espnet2/tasks/enh.py:133-138](), [espnet2/enh/decoder/]()

## Loss Functions and Training

### Loss Function Hierarchy

```mermaid
graph TB
    subgraph "Loss Wrappers (Permutation Solvers)"
        PIT["PITSolver<br/>espnet2.enh.loss.wrappers.pit_solver"]
        Fixed["FixedOrderSolver<br/>espnet2.enh.loss.wrappers.fixed_order"]
        MultiPIT["MultiLayerPITSolver<br/>espnet2.enh.loss.wrappers.multilayer_pit_solver"]
        DPCL["DPCLSolver<br/>espnet2.enh.loss.wrappers.dpcl_solver"]
        MixIT["MixITSolver<br/>espnet2.enh.loss.wrappers.mixit_solver"]
    end
    
    subgraph "Time-Domain Criteria"
        SISNR["SISNRLoss<br/>Scale-Invariant SNR"]
        SDR["SDRLoss<br/>Signal-to-Distortion Ratio"]
        SNR["SNRLoss<br/>Signal-to-Noise Ratio"]
        CISDR["CISDRLoss<br/>Convolutive Invariant SDR"]
        TDL1["TimeDomainL1"]
        TDMSE["TimeDomainMSE"]
    end
    
    subgraph "Frequency-Domain Criteria"
        FDL1["FrequencyDomainL1<br/>L1 on magnitude spectrum"]
        FDMSE["FrequencyDomainMSE<br/>MSE on spectrum/mask"]
        DPCLLOSS["FrequencyDomainDPCL<br/>Deep clustering"]
        Coh["FrequencyDomainAbsCoherence<br/>Coherence-based"]
    end
    
    PIT -.-> |wraps| SISNR
    PIT -.-> |wraps| SDR
    Fixed -.-> |wraps| FDMSE
    MultiPIT -.-> |wraps| SISNR
    DPCL -.-> |wraps| DPCLLOSS
    MixIT -.-> |wraps| SISNR
    
    style PIT fill:#e8f4f8
    style Fixed fill:#e8f4f8
    style SISNR fill:#f8e8e8
    style SDR fill:#f8e8e8
    style FDMSE fill:#f8f8e8
```

**Loss Function Architecture**

**Loss Wrappers** [espnet2/enh/loss/wrappers/]():

1. **PITSolver** [espnet2/enh/loss/wrappers/pit_solver.py:1-150]():
   - Permutation Invariant Training for speaker separation
   - Searches all permutations to find the best assignment
   - Formula: `loss = min_{perm} sum_i criterion(pred[perm[i]], ref[i])`
   - Used for multi-speaker separation where speaker order is unknown

2. **FixedOrderSolver** [espnet2/enh/loss/wrappers/fixed_order.py]():
   - No permutation search, fixed order matching
   - Useful when speaker order is known or single speaker enhancement

3. **MultiLayerPITSolver** [espnet2/enh/loss/wrappers/multilayer_pit_solver.py]():
   - Applies PIT at multiple layers of the network
   - Helps with gradient flow and multi-scale supervision

4. **MixITSolver** [espnet2/enh/loss/wrappers/mixit_solver.py]():
   - Mixture Invariant Training
   - Handles cases where number of outputs > number of references
   - Useful for single-channel training with mixture of mixtures

**Time-Domain Loss Criteria** [espnet2/enh/loss/criterions/time_domain.py]():

1. **SISNRLoss** (SI-SNR, Scale-Invariant Signal-to-Noise Ratio):
   - Most commonly used for speech separation
   - Invariant to scaling of the signal
   - Formula: `SI-SNR = 10 * log10(||s_target||^2 / ||e_noise||^2)`
   - Where `s_target = <s, s'> / ||s||^2 * s`, `e_noise = s' - s_target`

2. **SDRLoss** (Signal-to-Distortion Ratio) [espnet2/enh/loss/criterions/time_domain.py:142-200]():
   - Allows slight distortion via time-invariant filtering
   - Uses fast_bss_eval library for efficient computation

3. **CISDRLoss** (Convolutive Invariant SDR) [espnet2/enh/loss/criterions/time_domain.py:64-108]():
   - Invariant to time-invariant filtering
   - Better for reverberant conditions

**Frequency-Domain Loss Criteria** [espnet2/enh/loss/criterions/tf_domain.py]():

1. **FrequencyDomainMSE**:
   - MSE on magnitude spectrum, complex spectrum, or masks
   - `compute_on_mask=True`: Compute loss on estimated masks
   - Supported mask types: IBM, IRM, IAM, PSM, NPSM, PSM^2, CIRM

2. **FrequencyDomainL1**:
   - L1 loss on magnitude spectrum or masks

**Loss Configuration Example**:

```yaml
criterions:
  - name: si_snr
    conf: {}
    wrapper: pit
    wrapper_conf: {}
  - name: l1_fd
    conf:
      compute_on_mask: true
      mask_type: IAM
    wrapper: fixed_order
    wrapper_conf: {}
```

**Sources**: [espnet2/enh/loss/](), [espnet2/tasks/enh.py:248-260](), [espnet2/enh/espnet_model.py:115-122]()

### Training Configuration

The model supports multiple loss functions with different weights:

```python
# In ESPnetEnhancementModel.forward()
# Loss computation with multiple wrappers
tf_loss, tf_stats, tf_weight = 0.0, dict(), 0.0
for idx, loss_wrapper in enumerate(self.loss_wrappers):
    criterion = loss_wrapper.criterion
    
    # Compute loss for this wrapper
    loss, stats, weight = loss_wrapper(
        ref=speech_ref,
        inf=speech_pre,
        # ... other inputs
    )
    
    # Weight by wrapper weight and category weight
    loss = loss * loss_wrapper.weight * category_weight
    tf_loss = tf_loss + loss
    # ... aggregate stats
```

**Special Training Features**:

- `flexible_numspk=True`: Train models that handle variable numbers of speakers [espnet2/enh/espnet_model.py:74-77]()
- `normalize_variance=True`: Normalize signal variance before forward, restore after [espnet2/enh/espnet_model.py:82-86]()
- `always_forward_in_48k=True`: Unified bandwidth extension + enhancement [espnet2/enh/espnet_model.py:97-101]()
- `categories` and `category_weights`: Different loss weights for different acoustic conditions [espnet2/enh/espnet_model.py:89-95]()

**Sources**: [espnet2/enh/espnet_model.py:421-550](), [espnet2/tasks/enh.py:248-260]()

## Recipe System and Training Pipeline

### Recipe Structure

```mermaid
graph TB
    Start["egs2/TEMPLATE/enh1/enh.sh"] --> Stage1["Stage 1: Data Preparation<br/>local/data.sh"]
    
    Stage1 --> Stage2["Stage 2: Speed Perturbation<br/>(optional)"]
    Stage2 --> Stage3["Stage 3: Format wav.scp<br/>scripts/audio/format_wav_scp.sh"]
    
    Stage3 --> Stage4["Stage 4: Remove long/short data"]
    Stage4 --> Stage5["Stage 5: Generate data<br/>for variable #speakers<br/>(if variable_num_refs=true)"]
    
    Stage5 --> Stage6["Stage 6: Collect Statistics<br/>espnet2.bin.enh_train<br/>--collect_stats true"]
    Stage6 --> Stats["enh_stats_dir/<br/>train/speech_shape<br/>train/speech_stats.npz"]
    
    Stats --> Stage7["Stage 7: Enhancement Training<br/>espnet2.bin.enh_train"]
    
    subgraph "Training Loop"
        Stage7 --> BuildModel["EnhancementTask.build_model()"]
        BuildModel --> Trainer["Trainer.run()"]
        Trainer --> Epoch["For each epoch:<br/>- Forward pass<br/>- Loss computation<br/>- Backprop<br/>- Validation"]
        Epoch --> Save["Save checkpoint<br/>exp/enh_*/checkpoint.pth"]
    end
    
    Save --> Stage8["Stage 8: Average Checkpoints<br/>scripts/utils/average_checkpoints.py"]
    Stage8 --> Stage9["Stage 9: Enhancement Inference<br/>espnet2.bin.enh_inference"]
    
    Stage9 --> Stage10["Stage 10: Scoring<br/>espnet2.bin.enh_scoring"]
    
    subgraph "Scoring Metrics"
        Stage10 --> STOI["STOI<br/>(Short-Time Objective Intelligibility)"]
        Stage10 --> SDRScore["SDR/SAR/SIR<br/>(Signal-to-Distortion/Artifact/Interference)"]
        Stage10 --> SISNRScore["SI-SNR<br/>(Scale-Invariant SNR)"]
        Stage10 --> PESQ["PESQ (optional)<br/>(Perceptual Evaluation)"]
        Stage10 --> DNSMOS["DNSMOS (optional)<br/>(Deep Noise Suppression MOS)"]
    end
    
    Stage10 --> Results["exp/enh_*/RESULTS.txt"]
```

**Recipe Pipeline Stages**

**Stage 1: Data Preparation** [egs2/TEMPLATE/enh1/enh.sh:323-327]()
- Corpus-specific data preparation in `local/data.sh`
- Creates Kaldi-format data directories with `wav.scp`, `spk1.scp`, `spk2.scp`, etc.
- For TSE: `enroll_spk1.scp` for enrollment audio

**Stage 2: Speed Perturbation** [egs2/TEMPLATE/enh1/enh.sh:329-351]()
- Optionally perturb training data with factors like "0.9 1.0 1.1"
- Expands training set for better generalization

**Stage 3: Format wav.scp** [egs2/TEMPLATE/enh1/enh.sh:357-430]()
- Converts audio to standard format (wav, flac)
- Sets sampling rate with `--fs` option
- Creates `utt2fs` (sampling frequency per utterance) and `utt2category` files

**Stage 4-5: Data Filtering** [egs2/TEMPLATE/enh1/enh.sh:432-540]()
- Remove utterances outside duration range
- For variable speaker number: generate data based on `utt2category`

**Stage 6: Collect Statistics** [egs2/TEMPLATE/enh1/enh.sh:542-612]()
```bash
${python} -m espnet2.bin.enh_train \
    --collect_stats true \
    --train_data_path_and_name_and_type "dump/train/wav.scp,speech_mix,sound" \
    --train_data_path_and_name_and_type "dump/train/spk1.scp,speech_ref1,sound" \
    --train_data_path_and_name_and_type "dump/train/spk2.scp,speech_ref2,sound" \
    # ... other data paths ...
    --output_dir "${enh_stats_dir}/stats.${job}"
```
- Computes mean, std, and shape statistics
- Required for normalization during training

**Stage 7: Training** [egs2/TEMPLATE/enh1/enh.sh:614-728]()
```bash
${python} -m espnet2.bin.enh_train \
    --config "${enh_config}" \
    --train_data_path_and_name_and_type "dump/train/wav.scp,speech_mix,sound" \
    --train_data_path_and_name_and_type "dump/train/spk1.scp,speech_ref1,sound" \
    --valid_data_path_and_name_and_type "dump/valid/wav.scp,speech_mix,sound" \
    # ... other options ...
    --output_dir "${enh_exp}"
```

**Key Training Options**:
- `--encoder`, `--encoder_conf`: Encoder architecture
- `--separator`, `--separator_conf`: Separator architecture  
- `--decoder`, `--decoder_conf`: Decoder architecture
- `--criterions`: Loss functions with wrappers
- `--init_param`: Pretrained model initialization

**Stage 8-10: Inference and Evaluation** [egs2/TEMPLATE/enh1/enh.sh:730-840]()
- Average best N checkpoints
- Run inference with `espnet2.bin.enh_inference`
- Compute evaluation metrics with `espnet2.bin.enh_scoring`

**Sources**: [egs2/TEMPLATE/enh1/enh.sh:1-900](), [espnet2/bin/enh_train.py]()

### Data Format

**Required Files in Data Directory**:

| File | Content | Example |
|------|---------|---------|
| `wav.scp` | Mixture audio paths | `utt1 /path/to/mix.wav` |
| `spk1.scp` | Reference speaker 1 | `utt1 /path/to/spk1.wav` |
| `spk2.scp` | Reference speaker 2 (if num_spk≥2) | `utt1 /path/to/spk2.wav` |
| `utt2fs` | Sampling frequency | `utt1 16000` |
| `utt2category` | Category ID (optional) | `utt1 0` |

**For Target Speaker Extraction**:
- `enroll_spk1.scp`: Enrollment audio for speaker 1
- Additional enrollment files for multi-speaker TSE

**For Dereverberation**:
- `dereverb1.scp`: Dereverberated reference
- Set `--use_dereverb_ref true`

**For Denoising**:
- `noise_ref1.scp`: Noise reference
- Set `--use_noise_ref true`

**Sources**: [egs2/TEMPLATE/enh1/enh.sh:101-200](), [espnet2/tasks/enh.py:310-347]()

## Inference

### SeparateSpeech Interface

```mermaid
graph TB
    subgraph "SeparateSpeech Class"
        Init["__init__()<br/>train_config, model_file,<br/>inference_config"]
        Call["__call__(speech)<br/>Main inference method"]
    end
    
    Init --> LoadModel["Load Model<br/>EnhancementTask.build_model_from_file()"]
    LoadModel --> ConfigOverride["Override model config<br/>(if inference_config provided)"]
    
    Call --> Segment["Segment Audio<br/>(if segment_size > 0)"]
    Segment --> Normalize["Normalize Segment<br/>(if normalize_segment_scale)"]
    
    Normalize --> Forward["Model Forward<br/>encoder → separator → decoder"]
    Forward --> Collect["Collect Outputs"]
    
    Collect --> Overlap["Overlap-Add<br/>(for segmented processing)"]
    Overlap --> NormOut["Normalize Output<br/>(if normalize_output_wav)"]
    
    NormOut --> Return["Return List[ndarray]<br/>separated signals"]
    
    subgraph "Output Formats"
        Return --> FormatWav["--output_format wav"]
        Return --> FormatFlac["--output_format flac"]
        Return --> FormatNpy["--output_format npy"]
    end
```

**Usage Example**:

```python
from espnet2.bin.enh_inference import SeparateSpeech
import soundfile

# Initialize separator
separate_speech = SeparateSpeech(
    train_config="exp/enh_train/config.yaml",
    model_file="exp/enh_train/valid.loss.best.pth",
    segment_size=2.4,  # seconds, for long audio
    hop_size=0.8,      # seconds, overlap between segments
    normalize_segment_scale=False,
    show_progressbar=True,
    device="cuda:0",
)

# Load audio
audio, rate = soundfile.read("mixture.wav")

# Separate
separated = separate_speech(audio)
# Returns: List of numpy arrays, one per speaker

# Save outputs
for i, wav in enumerate(separated):
    soundfile.write(f"separated_spk{i+1}.wav", wav, rate)
```

**Key Features**:

1. **Segment-based Processing** [espnet2/bin/enh_inference.py:200-280]():
   - For long audio files, process in overlapping segments
   - `segment_size`: Duration of each segment in seconds
   - `hop_size`: Overlap between segments
   - Uses overlap-add to reconstruct full audio

2. **Inference Config Override** [espnet2/bin/enh_inference.py:124-175]():
   - Can override model attributes during inference
   - Supported: encoder, separator, decoder configurations
   - Example: Change separator's `num_spk` for flexible inference

3. **Normalization Options** [espnet2/bin/enh_inference.py:110-115]():
   - `normalize_segment_scale`: Normalize each segment before processing
   - `normalize_output_wav`: Scale output to [-1, 1] range
   - `ref_channel`: Reference channel for multi-channel input

4. **Batch Inference** [espnet2/bin/enh_inference.py:395-520]():
   - Process multiple files efficiently
   - Use `--batch_size` for GPU batch processing
   - Supports multi-GPU inference with `--ngpu`

**Inference Script**:
```bash
# Single file
enh_inference.py \
    --train_config exp/enh_train/config.yaml \
    --model_file exp/enh_train/valid.loss.best.pth \
    --speech_file mixture.wav \
    --output_dir outputs/

# Batch inference from scp
enh_inference.py \
    --train_config exp/enh_train/config.yaml \
    --model_file exp/enh_train/valid.loss.best.pth \
    --data_path_and_name_and_type data/test/wav.scp,speech_mix,sound \
    --key_file data/test/wav.scp \
    --output_dir outputs/ \
    --batch_size 4 \
    --ngpu 1
```

**Sources**: [espnet2/bin/enh_inference.py:90-660](), [egs2/TEMPLATE/enh1/enh.sh:730-810]()

## Evaluation Metrics

### Scoring with enh_scoring.py

The `espnet2.bin.enh_scoring` script computes various objective metrics:

**Time-Domain Metrics** [espnet2/bin/enh_scoring.py:52-300]():

| Metric | Description | Implementation |
|--------|-------------|----------------|
| **SI-SNR** | Scale-Invariant Signal-to-Noise Ratio | `SISNRLoss` class |
| **SDR** | Signal-to-Distortion Ratio | `mir_eval.separation.bss_eval_sources` |
| **SAR** | Signal-to-Artifact Ratio | `mir_eval.separation.bss_eval_sources` |
| **SIR** | Signal-to-Interference Ratio | `mir_eval.separation.bss_eval_sources` |

**Perceptual Metrics**:

| Metric | Description | Library |
|--------|-------------|---------|
| **STOI** | Short-Time Objective Intelligibility | `pystoi` |
| **PESQ** | Perceptual Evaluation of Speech Quality | `pesq` (optional) |
| **DNSMOS** | Deep Noise Suppression MOS | Microsoft DNS-Challenge models (optional) |

**Usage**:
```bash
enh_scoring.py \
    --ref_scp data/test/spk1.scp data/test/spk2.scp \
    --inf_scp outputs/spk1.scp outputs/spk2.scp \
    --key_file data/test/wav.scp \
    --output_dir scores/ \
    --ref_channel 0 \
    --use_pesq true \
    --use_dnsmos true
```

**Output Format**:
```
utt1 SI_SNR: 15.2 SDR: 14.8 SAR: 16.3 SIR: 18.1 STOI: 0.92
utt2 SI_SNR: 12.5 SDR: 11.9 SAR: 13.2 SIR: 15.7 STOI: 0.88
...
Average SI_SNR: 13.85 SDR: 13.35 SAR: 14.75 SIR: 16.90 STOI: 0.90
```

**Sources**: [espnet2/bin/enh_scoring.py:1-450](), [egs2/TEMPLATE/enh1/enh.sh:812-840]()

## Target Speaker Extraction (TSE)

Target Speaker Extraction is a variant of speech separation where the goal is to extract a specific target speaker using auxiliary information (enrollment speech).

### TSE Model Architecture

```mermaid
graph TB
    subgraph "Input"
        Mix["speech_mix<br/>(Batch, T)"]
        Enroll["enrollment1<br/>(Batch, T_enroll)"]
    end
    
    Mix --> EncMix["Encoder<br/>(mixture)"]
    Enroll --> EncEnroll["Encoder<br/>(enrollment)"]
    
    EncMix --> MixFeat["Mix Features"]
    EncEnroll --> EnrollFeat["Enrollment Features"]
    
    subgraph "TSE Separator"
        MixFeat --> Concat["Concatenate or<br/>Attention-based Fusion"]
        EnrollFeat --> Concat
        Concat --> SepNet["Separator Network<br/>(speaker-conditioned)"]
        SepNet --> TargetFeat["Target Features"]
    end
    
    TargetFeat --> Decoder["Decoder"]
    Decoder --> Output["speech_pre<br/>(Batch, T)<br/>single speaker"]
```

**TSE-Specific Configuration**:

In recipe: `--is_tse_task true` [egs2/TEMPLATE/enh1/enh.sh:68]()

**Data Preparation for TSE**:
- `wav.scp`: Mixture audio
- `spk1.scp`: Target speaker reference
- `enroll_spk1.scp`: Enrollment audio for target speaker
- Optionally `enroll_spk2.scp`, etc. for multi-speaker TSE

**TSE Models**:
- Most separators can be adapted for TSE
- `TFGridNetV3` has specific TSE support [espnet2/enh/separator/tfgridnetv3_separator.py]()
- Use enrollment features as conditioning information

**Training with Variable Enrollment**:
- `--variable_num_refs true`: Handle variable number of speakers in each mixture
- Useful for training TSE models that generalize to different speaker counts

**Sources**: [egs2/TEMPLATE/enh1/enh.sh:68-69, 230-243](), [ci/test_integration_espnet2.sh:200-221]()

## Advanced Features

### Dynamic Mixing

The `DynamicMixingPreprocessor` enables on-the-fly mixing during training [espnet2/train/preprocessor.py:641-800]():

**Features**:
- Mix clean speech sources on-the-fly
- Add reverberation via RIR convolution
- Add noise dynamically
- Reduces need for pre-mixed datasets

**Configuration**:
```yaml
preprocessor: dynamic_mixing
preprocessor_conf:
    rir_scp: data/rirs.scp
    rir_apply_prob: 0.5
    noise_scp: data/noises.scp
    noise_apply_prob: 0.5
    noise_db_range: "3_10"
```

**Sources**: [espnet2/train/preprocessor.py:641-800](), [ci/test_integration_espnet2.sh:184-186]()

### Multi-Condition Training

Train a single model for multiple acoustic conditions using categories:

```yaml
categories: ["1ch_8k_reverb", "1ch_8k_both", "2ch_16k_reverb"]
category_weights: [1.0, 1.0, 0.5]
```

Each batch is assigned a category ID via `utt2category`, and losses are weighted accordingly [espnet2/enh/espnet_model.py:89-95, 279-286]().

**Sources**: [espnet2/enh/espnet_model.py:89-95, 279-286]()

### Flexible Number of Speakers

Train models that can handle variable numbers of speakers [espnet2/enh/espnet_model.py:74-77, 189-190]():

```yaml
model_conf:
    flexible_numspk: true
```

Requirements:
- Set `--variable_num_refs true` in recipe
- Prepare `utt2category` file assigning same category to samples with same #speakers
- Use separators that support flexible output sizes

**Sources**: [espnet2/enh/espnet_model.py:74-77, 189-190](), [egs2/TEMPLATE/enh1/enh.sh:297-317]()

### Integration with ASR (ENH_ASR)

Joint enhancement and ASR training is available through the `enh_asr1` recipe:

- Frontend enhancement model processes noisy input
- ASR backend transcribes enhanced speech
- End-to-end joint optimization possible

See [ENH_ASR recipes](egs2/TEMPLATE/enh_asr1/) and [test integration](ci/test_integration_espnet2.sh:234-243).

**Sources**: [egs2/TEMPLATE/enh_asr1/enh_asr.sh](), [ci/test_integration_espnet2.sh:234-243]()

## Configuration Examples

### Simple Speech Enhancement (Single Speaker)

```yaml
# config.yaml
encoder: stft
encoder_conf:
    n_fft: 512
    hop_length: 128

separator: transformer
separator_conf:
    num_spk: 1
    predict_noise: false
    input_dim: 257
    adim: 256
    aheads: 4
    layers: 6
    linear_units: 2048

decoder: stft
decoder_conf:
    n_fft: 512
    hop_length: 128

criterions:
  - name: si_snr
    conf: {}
    wrapper: fixed_order
    wrapper_conf: {}
```

### Speech Separation (Two Speakers)

```yaml
encoder: stft
encoder_conf:
    n_fft: 512
    hop_length: 128

separator: dprnn
separator_conf:
    num_spk: 2
    input_dim: 257
    layer: 6
    unit: 256
    segment_size: 50

decoder: stft
decoder_conf:
    n_fft: 512
    hop_length: 128

criterions:
  - name: si_snr
    conf: {}
    wrapper: pit  # Permutation Invariant Training
    wrapper_conf: {}
```

### Time-Domain Conv-TasNet

```yaml
encoder: conv
encoder_conf:
    channel: 512
    kernel_size: 16
    stride: 8

separator: tcn
separator_conf:
    num_spk: 2
    input_dim: 512
    layer: 8
    stack: 3
    bottleneck_dim: 128
    hidden_dim: 512
    kernel: 3

decoder: conv
decoder_conf:
    channel: 512
    kernel_size: 16
    stride: 8

criterions:
  - name: si_snr
    conf: {}
    wrapper: pit
    wrapper_conf: {}
```

**Sources**: [egs2/*/enh1/conf/](), [espnet2/tasks/enh.py:87-172]()

---

