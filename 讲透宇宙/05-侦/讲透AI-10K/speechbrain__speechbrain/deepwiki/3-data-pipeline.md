<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 3 Data Pipeline · fetched 2026-11-19 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/basics/data-loading-pipeline.ipynb](docs/tutorials/basics/data-loading-pipeline.ipynb)
- [recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml](recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml)
- [speechbrain/dataio/dataio.py](speechbrain/dataio/dataio.py)
- [speechbrain/dataio/dataset.py](speechbrain/dataio/dataset.py)
- [speechbrain/dataio/legacy.py](speechbrain/dataio/legacy.py)
- [speechbrain/integrations/hdf5/README.md](speechbrain/integrations/hdf5/README.md)
- [speechbrain/integrations/hdf5/__init__.py](speechbrain/integrations/hdf5/__init__.py)
- [speechbrain/integrations/hdf5/cached_item.py](speechbrain/integrations/hdf5/cached_item.py)
- [speechbrain/integrations/tests/test_cached_item.py](speechbrain/integrations/tests/test_cached_item.py)
- [speechbrain/lobes/models/fairseq_wav2vec.py](speechbrain/lobes/models/fairseq_wav2vec.py)
- [speechbrain/tokenizers/SentencePiece.py](speechbrain/tokenizers/SentencePiece.py)
- [speechbrain/utils/bleu.py](speechbrain/utils/bleu.py)
- [speechbrain/utils/data_pipeline.py](speechbrain/utils/data_pipeline.py)
- [speechbrain/utils/depgraph.py](speechbrain/utils/depgraph.py)
- [speechbrain/utils/edit_distance.py](speechbrain/utils/edit_distance.py)
- [speechbrain/utils/metric_stats.py](speechbrain/utils/metric_stats.py)
- [speechbrain/utils/train_logger.py](speechbrain/utils/train_logger.py)
- [templates/hyperparameter_optimization_speaker_id/train.yaml](templates/hyperparameter_optimization_speaker_id/train.yaml)
- [templates/speaker_id/train.py](templates/speaker_id/train.py)
- [templates/speaker_id/train.yaml](templates/speaker_id/train.yaml)
- [tests/unittests/test_data_pipeline.py](tests/unittests/test_data_pipeline.py)
- [tests/unittests/test_dependency_graph.py](tests/unittests/test_dependency_graph.py)
- [tests/unittests/test_g2p.py](tests/unittests/test_g2p.py)
- [tests/unittests/test_metrics.py](tests/unittests/test_metrics.py)
- [tests/unittests/test_tokenizer.py](tests/unittests/test_tokenizer.py)
- [tools/compute_wer.py](tools/compute_wer.py)

</details>



## Purpose and Scope

This document describes the complete data processing pipeline in SpeechBrain, covering the flow of data from raw annotations to model-ready tensors. The pipeline encompasses five major domains: dynamic data loading and sampling, audio feature extraction, loss functions and evaluation metrics, data augmentation techniques, and signal processing utilities.

As a parent page, this document provides a high-level overview. For detailed technical specifications, refer to the child pages:
- Dynamic data loading, `DynamicItemDataset`, and sampling strategies: see [Dynamic Data Loading and Sampling](#3.1)
- Audio feature extraction, spectral transforms, and normalization: see [Feature Extraction](#3.2)
- Loss functions and statistical metric evaluators: see [Loss Functions and Metrics](#3.3)
- Waveform and spectral data augmentation: see [Data Augmentation](#3.4)
- Multi-microphone signal processing, beamforming, and diarization: see [Signal Processing and Multi-Microphone](#3.5)

For information about how the data pipeline integrates with the training infrastructure, see [Brain Training Loop](#2.1).

Sources: [speechbrain/dataio/dataset.py:24-184](), [speechbrain/utils/data_pipeline.py:1-25]()

## Pipeline Architecture

```mermaid
graph TB
    subgraph "CodeEntitySpace [speechbrain.dataio]"
        CSV["load_data_csv<br/>speechbrain/dataio/dataio.py"]
        DynamicDS["DynamicItemDataset<br/>speechbrain/dataio/dataset.py"]
        Pipeline["DataPipeline<br/>speechbrain/utils/data_pipeline.py"]
        DynBatch["DynamicBatchSampler<br/>speechbrain/dataio/sampler.py"]
        DataLoader["SaveableDataLoader<br/>speechbrain/dataio/dataloader.py"]
        
        CSV --> DynamicDS
        DynamicDS --> Pipeline
        Pipeline --> DynBatch
        DynBatch --> DataLoader
    end
    
    subgraph "CodeEntitySpace [speechbrain.processing & augment]"
        Augmenter["Augmentation.Compose"]
        STFT["STFT<br/>speechbrain/processing/features.py"]
        Filterbank["Filterbank<br/>speechbrain/processing/features.py"]
        InputNorm["InputNormalization<br/>speechbrain/processing/features.py"]
        
        DataLoader --> Augmenter
        Augmenter --> STFT
        STFT --> Filterbank
        Filterbank --> InputNorm
    end
    
    subgraph "CodeEntitySpace [speechbrain.nnet]"
        Model["Neural Network Model"]
        CTCLoss["ctc_loss<br/>speechbrain/nnet/losses.py"]
        PITWrapper["PitWrapper<br/>speechbrain/nnet/losses.py"]
        
        InputNorm --> Model
        Model --> CTCLoss
        Model --> PITWrapper
    end
```

**Diagram: End-to-End Data Pipeline Flow Bridging Natural Language and Code Entities**

Sources: [speechbrain/dataio/dataset.py:24-184](), [speechbrain/utils/data_pipeline.py:1-25](), [speechbrain/processing/features.py:58-760](), [speechbrain/nnet/losses.py:30-654]()

---

## 3.1. Dynamic Data Loading and Sampling

SpeechBrain uses a lazy-loading dataset architecture centered around `DynamicItemDataset` [speechbrain/dataio/dataset.py:24-184]() and `DataPipeline` [speechbrain/utils/data_pipeline.py:1-25](). Rather than loading entire audio files and performing static preprocessing upfront, data points are parsed dynamically using dependency graphs (`DependencyGraph`) managed via `@takes` and `@provides` decorators [speechbrain/utils/data_pipeline.py:47-154](). 

Batching is optimized via `DynamicBatchSampler` [speechbrain/dataio/sampler.py:321-820](), which groups variable-length sequences into discrete length buckets to minimize padding overhead during collation with `PaddedBatch` [speechbrain/dataio/batch.py]().

For detailed documentation, see [Dynamic Data Loading and Sampling](#3.1).

Sources: [speechbrain/dataio/dataset.py:24-184](), [speechbrain/utils/data_pipeline.py:1-25](), [speechbrain/dataio/sampler.py:321-820]()

---

## 3.2. Feature Extraction

The feature extraction subsystem transforms raw audio waveforms into model-ready time-frequency representations. Implemented in `speechbrain/processing/features.py` [speechbrain/processing/features.py:1-1300](), this module provides modular PyTorch layers for:
- Short-Time Fourier Transform (`STFT`) [speechbrain/processing/features.py:58-200]()
- Mel-scale filterbanks (`Filterbank`) [speechbrain/processing/features.py:381-760]()
- Discrete Cosine Transform (`DCT`) [speechbrain/processing/features.py:762-850]() for MFCC extraction
- First and second temporal derivatives (`Deltas`) [speechbrain/processing/features.py:1153-1250]()
- Context window stacking (`ContextWindow`)
- Adaptive feature normalization (`InputNormalization`) [speechbrain/processing/features.py:880-1150]() operating at sentence, batch, or global scope.

For detailed documentation, see [Feature Extraction](#3.2).

Sources: [speechbrain/processing/features.py:58-1250]()

---

## 3.3. Loss Functions and Metrics

SpeechBrain provides a comprehensive collection of task-specific loss functions and evaluation utilities:
- **Loss Functions**: Includes connectionist temporal classification (`ctc_loss`) [speechbrain/nnet/losses.py:254-308](), RNN-Transducer loss (`transducer_loss`) [speechbrain/nnet/losses.py:30-104](), Permutation Invariant Training (`PitWrapper`) [speechbrain/nnet/losses.py:106-252](), negative log-likelihood (`nll_loss`) [speechbrain/nnet/losses.py:430-490](), and signal enhancement metrics like SI-SNR and STOI.
- **Metrics and Statistics**: The `MetricStats` class [speechbrain/utils/metric_stats.py:31-70]() tracks running averages, minimums, and maximums across evaluation utterances. Specialized error rate utilities compute Word/Character Error Rate (WER/CER) [speechbrain/utils/edit_distance.py:27-77](), Diarization Error Rate (DER), and BLEU scores, accompanied by training loggers (`FileTrainLogger`, `TensorboardLogger`, `WandBLogger`) [speechbrain/utils/train_logger.py]().

For detailed documentation, see [Loss Functions and Metrics](#3.3).

Sources: [speechbrain/nnet/losses.py:30-490](), [speechbrain/utils/metric_stats.py:31-171](), [speechbrain/utils/train_logger.py:18-184]()

---

## 3.4. Data Augmentation

To improve model generalization and robustness against noise and acoustic variability, SpeechBrain offers the `Augmenter` framework and time/frequency-domain augmentation modules located in `speechbrain/augment/time_domain.py`:
- **Time-Domain Augmentation**: `SpeedPerturb` (time-stretching via torchaudio) [speechbrain/augment/time_domain.py:313-420](), `AddNoise` (background noise mixing at specified SNR) [speechbrain/augment/time_domain.py:32-180](), `AddReverb` (room impulse response convolution) [speechbrain/augment/time_domain.py:183-310](), and `DropChunk` (zeroing out temporal segments) [speechbrain/augment/time_domain.py:533-680]().
- **Frequency-Domain Augmentation**: `DropFreq` (notch filtering across frequency bands) [speechbrain/augment/time_domain.py:423-530]().

For detailed documentation, see [Data Augmentation](#3.4).

Sources: [speechbrain/augment/time_domain.py:32-680]()

---

## 3.5. Signal Processing and Multi-Microphone

The `speechbrain/processing` package houses foundational Digital Signal Processing (DSP) and multi-microphone utilities designed for complex acoustic environments:
- Multi-microphone beamforming algorithms (e.g., MVDR, Delay-and-Sum)
- Speech decomposition, Non-Negative Matrix Factorization (NMF)
- Statistical feature projections including Linear Discriminant Analysis (LDA) and Probabilistic Linear Discriminant Analysis (PLDA)
- Speaker diarization utilities and RTTM segmentation helpers.

For detailed documentation, see [Signal Processing and Multi-Microphone](#3.5).

Sources: [speechbrain/processing/](), [speechbrain/utils/metric_stats.py:31-171]()

---

