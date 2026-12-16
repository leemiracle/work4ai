<!-- source: DeepWiki mcp.deepwiki.com · repo kaldi-asr/kaldi · page 6 Feature Extraction · fetched 2026-11-19 -->

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/wsj/s5/steps/nnet3/chain/get_egs.sh](egs/wsj/s5/steps/nnet3/chain/get_egs.sh)
- [egs/wsj/s5/steps/nnet3/get_egs.sh](egs/wsj/s5/steps/nnet3/get_egs.sh)
- [egs/wsj/s5/steps/nnet3/get_egs_discriminative.sh](egs/wsj/s5/steps/nnet3/get_egs_discriminative.sh)
- [egs/wsj/s5/steps/nnet3/get_egs_targets.sh](egs/wsj/s5/steps/nnet3/get_egs_targets.sh)
- [egs/wsj/s5/steps/nnet3/tdnn/train.sh](egs/wsj/s5/steps/nnet3/tdnn/train.sh)
- [egs/wsj/s5/steps/nnet3/tdnn/train_raw_nnet.sh](egs/wsj/s5/steps/nnet3/tdnn/train_raw_nnet.sh)
- [egs/wsj/s5/steps/online/prepare_online_decoding.sh](egs/wsj/s5/steps/online/prepare_online_decoding.sh)
- [src/chain/Makefile](src/chain/Makefile)
- [src/chain/chain-datastruct.h](src/chain/chain-datastruct.h)
- [src/chain/chain-den-graph.cc](src/chain/chain-den-graph.cc)
- [src/chain/chain-den-graph.h](src/chain/chain-den-graph.h)
- [src/chain/chain-denominator.cc](src/chain/chain-denominator.cc)
- [src/chain/chain-denominator.h](src/chain/chain-denominator.h)
- [src/chain/chain-kernels-ansi.h](src/chain/chain-kernels-ansi.h)
- [src/chain/chain-kernels.cu](src/chain/chain-kernels.cu)
- [src/chain/chain-numerator.cc](src/chain/chain-numerator.cc)
- [src/chain/chain-numerator.h](src/chain/chain-numerator.h)
- [src/chain/chain-supervision-test.cc](src/chain/chain-supervision-test.cc)
- [src/chain/chain-supervision.cc](src/chain/chain-supervision.cc)
- [src/chain/chain-supervision.h](src/chain/chain-supervision.h)
- [src/chain/chain-training.cc](src/chain/chain-training.cc)
- [src/chain/chain-training.h](src/chain/chain-training.h)
- [src/chainbin/Makefile](src/chainbin/Makefile)
- [src/chainbin/chain-make-num-fst-e2e.cc](src/chainbin/chain-make-num-fst-e2e.cc)
- [src/chainbin/nnet3-chain-get-egs.cc](src/chainbin/nnet3-chain-get-egs.cc)
- [src/cudamatrix/cu-sparse-matrix-test.cc](src/cudamatrix/cu-sparse-matrix-test.cc)
- [src/cudamatrix/cu-sparse-matrix.h](src/cudamatrix/cu-sparse-matrix.h)
- [src/feat/feature-common-inl.h](src/feat/feature-common-inl.h)
- [src/feat/feature-common.h](src/feat/feature-common.h)
- [src/feat/online-feature.cc](src/feat/online-feature.cc)
- [src/feat/online-feature.h](src/feat/online-feature.h)
- [src/feat/pitch-functions-test.cc](src/feat/pitch-functions-test.cc)
- [src/feat/pitch-functions.cc](src/feat/pitch-functions.cc)
- [src/feat/pitch-functions.h](src/feat/pitch-functions.h)
- [src/feat/resample-test.cc](src/feat/resample-test.cc)
- [src/feat/resample.cc](src/feat/resample.cc)
- [src/feat/resample.h](src/feat/resample.h)
- [src/featbin/compare-feats.cc](src/featbin/compare-feats.cc)
- [src/featbin/compute-and-process-kaldi-pitch-feats.cc](src/featbin/compute-and-process-kaldi-pitch-feats.cc)
- [src/featbin/compute-kaldi-pitch-feats.cc](src/featbin/compute-kaldi-pitch-feats.cc)
- [src/featbin/process-kaldi-pitch-feats.cc](src/featbin/process-kaldi-pitch-feats.cc)
- [src/itf/decodable-itf.h](src/itf/decodable-itf.h)
- [src/itf/online-feature-itf.h](src/itf/online-feature-itf.h)
- [src/matrix/Makefile](src/matrix/Makefile)
- [src/matrix/compressed-matrix.cc](src/matrix/compressed-matrix.cc)
- [src/matrix/compressed-matrix.h](src/matrix/compressed-matrix.h)
- [src/matrix/kaldi-matrix-inl.h](src/matrix/kaldi-matrix-inl.h)
- [src/matrix/matrix-common.h](src/matrix/matrix-common.h)
- [src/matrix/matrix-lib.h](src/matrix/matrix-lib.h)
- [src/matrix/sparse-matrix-test.cc](src/matrix/sparse-matrix-test.cc)
- [src/matrix/sparse-matrix.cc](src/matrix/sparse-matrix.cc)
- [src/matrix/sparse-matrix.h](src/matrix/sparse-matrix.h)
- [src/nnet3/nnet-chain-example.cc](src/nnet3/nnet-chain-example.cc)
- [src/nnet3/nnet-chain-example.h](src/nnet3/nnet-chain-example.h)
- [src/nnet3/nnet-discriminative-example.cc](src/nnet3/nnet-discriminative-example.cc)
- [src/nnet3/nnet-discriminative-example.h](src/nnet3/nnet-discriminative-example.h)
- [src/nnet3/nnet-example-test.cc](src/nnet3/nnet-example-test.cc)
- [src/nnet3/nnet-example-utils.cc](src/nnet3/nnet-example-utils.cc)
- [src/nnet3/nnet-example-utils.h](src/nnet3/nnet-example-utils.h)
- [src/nnet3/nnet-example.cc](src/nnet3/nnet-example.cc)
- [src/nnet3/nnet-example.h](src/nnet3/nnet-example.h)
- [src/nnet3bin/cuda-gpu-available.cc](src/nnet3bin/cuda-gpu-available.cc)
- [src/nnet3bin/nnet3-compute-batch.cc](src/nnet3bin/nnet3-compute-batch.cc)
- [src/nnet3bin/nnet3-discriminative-get-egs.cc](src/nnet3bin/nnet3-discriminative-get-egs.cc)
- [src/nnet3bin/nnet3-discriminative-merge-egs.cc](src/nnet3bin/nnet3-discriminative-merge-egs.cc)
- [src/nnet3bin/nnet3-get-egs-dense-targets.cc](src/nnet3bin/nnet3-get-egs-dense-targets.cc)
- [src/nnet3bin/nnet3-get-egs.cc](src/nnet3bin/nnet3-get-egs.cc)
- [src/nnet3bin/nnet3-latgen-faster-batch.cc](src/nnet3bin/nnet3-latgen-faster-batch.cc)
- [src/nnet3bin/nnet3-xvector-compute.cc](src/nnet3bin/nnet3-xvector-compute.cc)
- [src/online2/Makefile](src/online2/Makefile)
- [src/online2/online-endpoint.cc](src/online2/online-endpoint.cc)
- [src/online2/online-endpoint.h](src/online2/online-endpoint.h)
- [src/online2/online-feature-pipeline.cc](src/online2/online-feature-pipeline.cc)
- [src/online2/online-feature-pipeline.h](src/online2/online-feature-pipeline.h)
- [src/online2/online-gmm-decoding.cc](src/online2/online-gmm-decoding.cc)
- [src/online2/online-gmm-decoding.h](src/online2/online-gmm-decoding.h)
- [src/online2/online-nnet2-decoding.cc](src/online2/online-nnet2-decoding.cc)
- [src/online2/online-nnet2-decoding.h](src/online2/online-nnet2-decoding.h)
- [src/online2bin/Makefile](src/online2bin/Makefile)
- [src/online2bin/online2-wav-gmm-latgen-faster.cc](src/online2bin/online2-wav-gmm-latgen-faster.cc)

</details>



Feature extraction is a critical component of the Kaldi speech recognition toolkit that transforms raw audio waveforms into feature vectors suitable for acoustic modeling. This page documents the feature extraction framework in Kaldi, covering both standard spectral features (MFCC, PLP, Filterbank) and specialized features like pitch tracking. For information about online feature extraction in real-time ASR systems, see [Online Feature Extraction](#6.1).

## Feature Types and Components

Kaldi implements several standard speech feature extraction methods and provides a flexible architecture for processing them in both offline (batch) and online (streaming) modes.

```mermaid
graph TD
    A["Raw Audio"] --> B["Framing & Windowing"]
    B --> C["Feature Computation"]
    
    C --> D1["MFCC"]
    C --> D2["PLP"]
    C --> D3["Filterbank"]
    C --> D4["Pitch"]
    
    D1 --> E["Feature Processing"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    subgraph "Feature Processing"
        E1["CMVN (Mean/Variance Normalization)"]
        E2["Delta Features"]
        E3["Splicing/Context"]
    end
    
    E --> F["Feature Vectors for Model Training/Decoding"]
```

Sources:
- [src/feat/online-feature.h:126-186]()
- [src/feat/pitch-functions.h:41-54]()

### Core Feature Extraction Classes

The feature extraction system is designed around interfaces that enable both offline and online processing. Key classes include:

| Feature Type | Offline Computer | Online Extractor |
|--------------|------------------|------------------|
| MFCC | `MfccComputer` | `OnlineMfcc` |
| PLP | `PlpComputer` | `OnlinePlp` |
| Filterbank | `FbankComputer` | `OnlineFbank` |
| Pitch | N/A | `OnlinePitchFeature` |

These classes handle the computation of features from windowed frames of audio data. The online extractors are instantiations of the `OnlineGenericBaseFeature<C>` template class, where `C` is the corresponding computer class.

Sources:
- [src/feat/online-feature.h:77-156]()
- [src/feat/online-feature.h:158-160]()
- [src/feat/pitch-functions.h:300-325]()

## Feature Extraction Pipeline

The feature extraction pipeline consists of several stages that transform raw audio into feature vectors:

```mermaid
flowchart TD
    A["AcceptWaveform()"] --> B["Resampling (if necessary)"]
    B --> C["Feature frame extraction"]
    C --> D["Window function application"]
    D --> E["Feature computation (MFCC/PLP/etc.)"]
    E --> F["Features storage"]
    F --> G["GetFrame() access"]
```

During extraction, the system:
1. Accepts chunks of waveform data
2. Optionally resamples to the expected sampling rate
3. Extracts frames of the appropriate length with overlap
4. Applies a window function (e.g., Hamming window)
5. Computes the specific feature type
6. Stores features for later retrieval

Sources:
- [src/feat/online-feature.cc:130-186]()
- [src/feat/online-feature.cc:162-204]()

## Pitch Feature Extraction

Kaldi implements a specialized pitch tracking algorithm described in "A Pitch Extraction Algorithm Tuned for Automatic Speech Recognition" (Ghahremani et al., 2014). The pitch extraction provides both pitch estimates and probability-of-voicing (POV) measures.

```mermaid
graph TD
    A["Audio Input"] --> B["Resampling to target rate"]
    B --> C["Frame Extraction"]
    C --> D["NCCF Computation"]
    D --> E["Viterbi Pitch Tracking"]
    E --> F1["Pitch Estimation"]
    E --> F2["POV Estimation"]
    F1 --> G["Post-Processing"]
    F2 --> G
    G --> H["Pitch Features"]
    
    subgraph "Post-Processing Options"
        I1["Normalized log-pitch"]
        I2["Delta pitch"]
        I3["POV feature"]
        I4["Raw log-pitch"]
    end
```

The pitch extraction process involves:

1. **NCCF Computation**: Computing normalized cross-correlation at different time lags
2. **Viterbi Tracking**: Using dynamic programming to find the optimal pitch track
3. **Post-Processing**: Generating final features from raw pitch estimates

The `PitchExtractionOptions` struct controls the pitch extraction parameters, and `ProcessPitchOptions` controls how the raw pitch estimates are converted into final features.

Sources:
- [src/feat/pitch-functions.cc:102-122]()
- [src/feat/pitch-functions.cc:131-150]()
- [src/feat/pitch-functions.cc:157-167]()
- [src/feat/pitch-functions.h:42-210]()
- [src/feat/pitch-functions.h:212-290]()

### Key Pitch Extraction Components

The pitch extraction system includes several interacting components:

| Component | Purpose |
|-----------|---------|
| `OnlinePitchFeature` | Main interface for online pitch extraction |
| `OnlinePitchFeatureImpl` | Implementation class with internal state |
| `OnlineProcessPitch` | Post-processes raw pitch features |
| `PitchFrameInfo` | Stores frame-level pitch information |
| `NccfInfo` | Caches NCCF computations for efficient processing |

The output pitch features can include:
- Probability of voicing (POV)
- Normalized log-pitch
- Delta pitch
- Raw log-pitch

Sources:
- [src/feat/pitch-functions.cc:195-281]()
- [src/feat/pitch-functions.cc:574-713]()
- [src/feat/pitch-functions.h:300-408]()

## Online Feature Processing

The online feature extraction system is designed to process streaming audio in chunks, maintaining state between calls and producing features incrementally. This is crucial for real-time ASR applications.

```mermaid
classDiagram
    class OnlineFeatureInterface {
        <<interface>>
        +Dim()
        +IsLastFrame()
        +NumFramesReady()
        +GetFrame()
        +FrameShiftInSeconds()
    }
    
    class OnlineBaseFeature {
        <<interface>>
        +AcceptWaveform()
        +InputFinished()
    }
    
    class OnlineGenericBaseFeature~C~ {
        -C computer_
        -RecyclingVector features_
        -Vector waveform_remainder_
        +AcceptWaveform()
        +InputFinished()
        +ComputeFeatures()
    }
    
    class OnlineCmvn {
        -OnlineFeatureInterface* src_
        -OnlineCmvnOptions opts_
        +GetFrame()
    }
    
    OnlineFeatureInterface <|-- OnlineBaseFeature
    OnlineBaseFeature <|-- OnlineGenericBaseFeature
    OnlineFeatureInterface <|-- OnlineCmvn
    OnlineCmvn --> OnlineFeatureInterface : processes
    
    OnlineGenericBaseFeature <|-- OnlineMfcc
    OnlineGenericBaseFeature <|-- OnlinePlp
    OnlineGenericBaseFeature <|-- OnlineFbank
```

The `OnlineFeatureInterface` defines methods for accessing feature frames, while the `OnlineBaseFeature` interface adds methods for accepting new audio data. The `RecyclingVector` class efficiently manages memory for feature storage, allowing processing of unlimited-length audio without excessive memory usage.

Sources:
- [src/feat/online-feature.h:42-71]()
- [src/feat/online-feature.cc:26-37]()
- [src/feat/online-feature.h:77-156]()
- [src/feat/online-feature.cc:63-67]()

### CMVN in Online Mode

Cepstral Mean and Variance Normalization (CMVN) is an important technique for improving ASR robustness to different recording conditions. In online mode, CMVN must be applied incrementally, without seeing the entire utterance.

The `OnlineCmvn` class implements online CMVN by:
1. Using a sliding window of frames for statistics computation
2. Optionally leveraging global or speaker-specific statistics for initial frames
3. Supporting both mean and variance normalization

Sources:
- [src/feat/online-feature.h:203-408]()
- [src/feat/online-feature.cc:211-236]()
- [src/feat/online-feature.cc:238-249]()

## Configuration Options

The feature extraction system provides extensive configuration options to customize the behavior of different feature types:

### MFCC/PLP/Fbank Options

These features use common frame extraction options and type-specific spectral options.

### Pitch Extraction Options

`PitchExtractionOptions` provides detailed control over the pitch tracking algorithm:

| Parameter | Purpose |
|-----------|---------|
| `samp_freq` | Input sampling frequency |
| `frame_shift_ms` | Frame shift in milliseconds |
| `frame_length_ms` | Frame length in milliseconds |
| `min_f0` | Minimum F0 to search for (Hz) |
| `max_f0` | Maximum F0 to search for (Hz) |
| `soft_min_f0` | Soft minimum F0 constraint |
| `penalty_factor` | Cost factor for F0 changes |
| `nccf_ballast` | Helps ensure pitch continuity in unvoiced regions |
| `frame_subsampling_factor` | Lowering frame rate in pitch computation |

`ProcessPitchOptions` controls the post-processing of raw pitch features:

| Parameter | Purpose |
|-----------|---------|
| `pitch_scale` | Scaling factor for normalized log-pitch |
| `pov_scale` | Scaling factor for POV feature |
| `delta_pitch_scale` | Scaling for delta pitch feature |
| `normalization_left_context` | Left context for moving window normalization |
| `normalization_right_context` | Right context for moving window normalization |
| `add_pov_feature` | Whether to include POV in output |
| `add_normalized_log_pitch` | Whether to include normalized log-pitch |
| `add_delta_pitch` | Whether to include delta pitch |
| `add_raw_log_pitch` | Whether to include raw log-pitch |

Sources:
- [src/feat/pitch-functions.h:42-199]()
- [src/feat/pitch-functions.h:212-289]()

## Integration with Neural Network Training

The feature extraction system integrates with Kaldi's neural network training infrastructure through example generation scripts. These scripts:

1. Extract features from audio data
2. Apply CMVN and other processing
3. Create training examples for neural networks
4. Package examples in archives for efficient training

The example generation process is managed by scripts like `steps/nnet3/get_egs.sh` which coordinates the feature extraction and example creation pipeline.

Sources:
- [egs/wsj/s5/steps/nnet3/get_egs.sh:196-260]()
- [egs/wsj/s5/steps/nnet3/chain/get_egs.sh:195-230]()

## Performance Considerations

The feature extraction system is designed with performance in mind:

1. **Memory Management**: `RecyclingVector` efficiently manages feature storage for long recordings
2. **Incremental Processing**: Online features process audio in chunks without requiring the entire utterance
3. **Reusable Computations**: Implementations cache intermediate results where possible
4. **Parallelization**: Feature extraction workload can be distributed across multiple jobs

Sources:
- [src/feat/online-feature.cc:26-37]()
- [src/feat/online-feature.cc:84-94]()
- [src/feat/pitch-functions.cc:556-561]()

## Feature Compression

For storage efficiency, Kaldi supports feature compression through the `CompressedMatrix` class. This allows features to be stored with reduced precision while maintaining adequate quality for ASR applications.

Compression options include:
- One-byte per element (suitable for speech features)
- Two-byte per element (higher precision)
- Various automatic range determination methods

Sources:
- [src/matrix/compressed-matrix.h:33-63]()
- [src/matrix/compressed-matrix.cc:26-42]()

---

