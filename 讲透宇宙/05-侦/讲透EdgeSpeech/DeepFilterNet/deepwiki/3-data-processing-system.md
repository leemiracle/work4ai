<!-- source: DeepWiki mcp.deepwiki.com · repo Rikorose/DeepFilterNet · page 3 Data Processing System · fetched 2026-11-25 -->

# Data Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libDF/src/augmentations.rs](libDF/src/augmentations.rs)
- [libDF/src/dataloader.rs](libDF/src/dataloader.rs)
- [libDF/src/dataset.rs](libDF/src/dataset.rs)
- [libDF/src/transforms.rs](libDF/src/transforms.rs)
- [libDF/src/util.rs](libDF/src/util.rs)
- [pyDF-data/libdfdata/torch_dataloader.py](pyDF-data/libdfdata/torch_dataloader.py)
- [pyDF-data/src/lib.rs](pyDF-data/src/lib.rs)

</details>



This document describes the data processing system in DeepFilterNet, focusing on how audio data is loaded, processed, augmented, and prepared for training and inference. The data processing system bridges raw audio files and the neural network models, ensuring efficient batch processing and feature extraction for speech enhancement tasks.

For information about neural network models and architectures, see [Neural Network Models](#4). For details about the training system, see [Training System](#5).

## Overview of Data Processing Architecture

The DeepFilterNet data processing system is designed for high-performance audio processing with a hybrid Rust/Python architecture. It handles loading audio data from various sources, applying transformations and augmentations, and delivering optimized batches to neural networks for training or inference.

```mermaid
flowchart TD
    subgraph "Audio Data Sources"
        HDF5["HDF5 Datasets"]
        WAV["WAV Files"]
        FLAC["FLAC Files"]
        OGG["OGG Files"]
    end
    
    subgraph "Dataset Management"
        DSConfig["DatasetConfigJson"]
        Hdf5Cfg["Hdf5Cfg"]
        TdDataset["TdDataset\n(Time-domain)"]
        FftDataset["FftDataset\n(Frequency-domain)"]
        DatasetBuilder["DatasetBuilder"]
    end
    
    subgraph "DataLoader System"
        DataLoader["DataLoader"]
        WorkerPool["Worker Thread Pool"]
        SampleQueue["Sample Queue"]
        BatchCreation["Batch Collation"]
    end
    
    subgraph "Data Augmentation"
        Aug["Compose"]
        BiquadFilter["RandBiquadFilter"]
        Resample["RandResample"]
        Clipping["RandClipping"]
        Zeroing["RandZeroingTD"]
        Reverb["RandReverbSim"]
        Noise["NoiseGenerator"]
    end
    
    subgraph "Audio Transformations"
        STFT["STFT"]
        ISTFT["ISTFT"]
        ERB["ERB Filtering"]
        BW["Bandwidth Extension"]
    end
    
    subgraph "PyTorch Integration"
        PyDataLoader["PytorchDataLoader"]
        Batch["Batch"]
        TorchTensor["PyTorch Tensors"]
    end
    
    HDF5 --> DSConfig
    WAV --> TdDataset
    FLAC --> TdDataset
    OGG --> TdDataset
    
    DSConfig --> DatasetBuilder
    Hdf5Cfg --> DatasetBuilder
    DatasetBuilder --> TdDataset
    DatasetBuilder --> FftDataset
    TdDataset --> FftDataset
    
    FftDataset --> DataLoader
    DataLoader --> WorkerPool
    WorkerPool --> SampleQueue
    SampleQueue --> BatchCreation
    
    TdDataset --> Aug
    Aug --> BiquadFilter
    Aug --> Resample
    Aug --> Clipping
    Aug --> Zeroing
    Aug --> Reverb
    Aug --> Noise
    
    FftDataset --> STFT
    FftDataset --> ERB
    FftDataset --> BW
    STFT --> ISTFT
    
    DataLoader --> PyDataLoader
    BatchCreation --> Batch
    Batch --> TorchTensor
```

Sources: [libDF/src/dataset.rs:1-847](). [libDF/src/dataloader.rs:1-101](). [pyDF-data/libdfdata/torch_dataloader.py:1-65]()

## Dataset Management

The dataset management system handles loading and organizing audio data from HDF5 files. It supports three types of datasets: speech, noise, and room impulse responses (RIRs).

### Dataset Configuration Structure

```mermaid
classDiagram
    class DatasetConfigJson {
        +train: Vec~Hdf5Cfg~
        +valid: Vec~Hdf5Cfg~
        +test: Vec~Hdf5Cfg~
        +open(cfg_path: String)
        +split_config(split: Split)
    }
    
    class Hdf5Cfg {
        +filename: String
        +sampling_factor: f32
        +fallback_sr: Option~usize~
        +fallback_max_freq: Option~usize~
        +keys_cache: Option~Hdf5Keys~
        +modified_hash: Option~u64~
    }
    
    class Hdf5Keys {
        +filename: String
        +hash: u64
        +keys: Vec~String~
    }
    
    class Split {
        <<enumeration>>
        Train
        Valid
        Test
    }
    
    class FftDataset {
        +ds: TdDataset
        +fft_size: usize
        +hop_size: usize
        +nb_erb: Option~usize~
        +nb_spec: Option~usize~
        +norm_alpha: Option~f32~
        +get_sample(idx, seed)
    }
    
    class TdDataset {
        +config: HashMap
        +hdf5_handles: HashMap
        +max_samples: usize
        +sr: usize
        +sp_augmentations: Compose
        +ns_augmentations: Compose
        +reverb: RandReverbSim
        +noise_generator: NoiseGenerator
    }
    
    class DatasetBuilder {
        +new(ds_dir, sr)
        +build_td_dataset()
        +build_fft_dataset()
        +dataset(datasets)
        +max_len(max_len_s)
        +df_params(fft_size, hop_size, nb_erb, nb_spec, norm_alpha)
    }
    
    DatasetConfigJson --> Hdf5Cfg
    Hdf5Cfg --> Hdf5Keys
    DatasetBuilder --> TdDataset
    DatasetBuilder --> FftDataset
    TdDataset --> FftDataset
```

Sources: [libDF/src/dataset.rs:150-216](). [libDF/src/dataset.rs:234-276](). [libDF/src/dataset.rs:458-507](). [libDF/src/dataset.rs:846-857]()

### Dataset Types and Hierarchy

The dataset system is structured around three main classes:

1. **Dataset Interface**: Defines the common interface for all datasets through the `Dataset<T>` trait.
2. **TdDataset**: Time-domain dataset that loads raw audio samples and applies initial augmentations.
3. **FftDataset**: Frequency-domain dataset that transforms time-domain samples to the frequency domain using STFT.

Each dataset is configured through a set of HDF5 configuration objects, which specify:
- Dataset file paths
- Sampling factors (for over/under-sampling specific datasets)
- Sampling rate information
- Cached dataset keys for faster loading

### Dataset Construction Process

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Builder as "DatasetBuilder"
    participant Config as "DatasetConfigJson"
    participant TD as "TdDataset"
    participant FFT as "FftDataset"
    participant HDF5 as "HDF5 Files"

    User->>Config: open(config_path)
    Config-->>User: config
    User->>Builder: new(ds_dir, sr)
    User->>Builder: df_params(fft_size, hop_size, ...)
    User->>Builder: dataset(config.split_config(split))
    
    Builder->>HDF5: Open datasets in parallel
    HDF5-->>Builder: Dataset handles
    
    Builder->>TD: build_td_dataset()
    TD-->>Builder: time_domain_dataset
    
    Builder->>FFT: build_fft_dataset(time_domain_dataset)
    FFT-->>Builder: frequency_domain_dataset
    
    Builder-->>User: frequency_domain_dataset
```

Sources: [libDF/src/dataset.rs:458-507](). [libDF/src/dataset.rs:509-538](). [libDF/src/dataset.rs:539-764]()

### Dataset Sample Structure

The `Sample<T>` struct is the core data container used throughout the system:

```mermaid
classDiagram
    class Sample~T~ {
        +speech: ArrayD~T~
        +noisy: ArrayD~T~
        +feat_erb: Option~ArrayD~f32~~
        +feat_spec: Option~ArrayD~Complex32~~
        +max_freq: usize
        +snr: i8
        +gain: i8
        +idx: usize
        +downsample_freq: Option~usize~
    }
    
    class Complex32 {
        +re: f32
        +im: f32
    }
```

Sources: [libDF/src/dataset.rs:388-439]()

## Data Loading Pipeline

The data loading pipeline is responsible for efficiently loading and batching samples for training and evaluation. It uses a multi-threaded architecture to parallelize data loading and preprocessing.

### DataLoader Architecture

```mermaid
flowchart TD
    subgraph "Dataset Layer"
        FftDataset["FftDataset\n(Frequency-domain)"]
    end
    
    subgraph "DataLoader Core"
        DataLoader["DataLoader"]
        WorkerPool["Worker Thread Pool"]
        DataQueue["Data Queue"]
        IndexQueue["Index Queue"]
        Prefetch["Prefetch Buffer"]
    end
    
    subgraph "Batch Creation"
        Collate["Collate Function"]
        Batch["DsBatch"]
    end
    
    subgraph "PyTorch Integration"
        PyDataLoader["PytorchDataLoader"]
        PinMemory["Pin Memory Thread"]
        TorchBatch["Torch Batch"]
    end
    
    FftDataset --> DataLoader
    
    DataLoader --> IndexQueue
    IndexQueue --> WorkerPool
    WorkerPool --> FftDataset
    WorkerPool --> DataQueue
    DataQueue --> Prefetch
    Prefetch --> Collate
    
    Collate --> Batch
    Batch --> PyDataLoader
    PyDataLoader --> PinMemory
    PinMemory --> TorchBatch
```

Sources: [libDF/src/dataloader.rs:60-482](). [pyDF-data/libdfdata/torch_dataloader.py:65-154](). [pyDF-data/libdfdata/torch_dataloader.py:262-312]()

### DataLoader Components

1. **DataLoader**: Core Rust implementation that manages worker threads and sample queues.
2. **PytorchDataLoader**: Python wrapper that integrates with PyTorch's data loading ecosystem.
3. **Worker Thread Pool**: Parallel workers that load and process samples from the dataset.
4. **Pin Memory Thread**: Optional thread that pins tensor data to CPU memory for faster GPU transfer.
5. **Batch Collation**: Process that combines multiple samples into a single batch.

### Epoch Iteration Process

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PyDL as "PytorchDataLoader"
    participant DL as "DataLoader"
    participant DS as "Dataset"
    participant Worker as "Worker Threads"
    participant Pin as "Pin Memory Thread"

    User->>PyDL: iter_epoch(split, seed)
    PyDL->>DL: start_epoch(split, seed)
    DL->>DS: generate_keys(seed)
    DS-->>DL: keys generated
    
    DL->>Worker: start worker threads
    
    loop Until StopIteration
        User->>PyDL: get next batch
        PyDL->>DL: get_batch()
        DL->>Worker: request samples
        
        loop For each sample in batch
            Worker->>DS: get_sample(idx, seed)
            DS-->>Worker: sample
            Worker-->>DL: processed sample
        end
        
        DL->>DL: collate samples into batch
        DL-->>PyDL: batch
        
        alt If CUDA enabled
            PyDL->>Pin: pin batch to memory
            Pin-->>PyDL: pinned batch
        end
        
        PyDL-->>User: yield batch
    end
    
    PyDL->>DL: cleanup()
    DL->>Worker: join worker threads
    PyDL->>Pin: join pin memory thread
```

Sources: [libDF/src/dataloader.rs:237-295](). [libDF/src/dataloader.rs:363-458](). [pyDF-data/libdfdata/torch_dataloader.py:262-312]()

## Audio Augmentation System

The audio augmentation system provides a wide range of transformations to enrich the training data. Augmentations are applied differently to speech and noise samples, and with different probabilities between training and evaluation.

### Augmentation Architecture

```mermaid
flowchart LR
    subgraph "Augmentation Framework"
        Transform["Transform Trait"]
        Compose["Compose"]
        TransformInput["TransformInput\n- Audio\n- Spectrum"]
    end
    
    subgraph "Time-Domain Augmentations"
        BiquadFilter["RandBiquadFilter"]
        LFilt["RandLFilt"]
        Resample["RandResample"]
        Clipping["RandClipping"]
        Zeroing["RandZeroingTD"]
        RemoveDC["RandRemoveDc"]
    end
    
    subgraph "Advanced Audio Effects"
        Reverb["RandReverbSim"]
        NoiseGen["NoiseGenerator"]
        BWLimiter["BandwidthLimiterAugmentation"]
        AirAbsorption["AirAbsorptionAugmentation"]
    end
    
    Transform --> Compose
    TransformInput --> Transform
    
    Compose --> BiquadFilter
    Compose --> LFilt
    Compose --> Resample
    Compose --> Clipping
    Compose --> Zeroing
    Compose --> RemoveDC
    
    Compose --> Reverb
    Compose --> NoiseGen
    Compose --> BWLimiter
    Compose --> AirAbsorption
```

Sources: [libDF/src/augmentations.rs:37-65](). [libDF/src/augmentations.rs:67-131](). [libDF/src/dataset.rs:644-731]()

### Augmentation Pipeline

The dataset applies different augmentation pipelines to speech and noise:

1. **Speech Augmentations**:
   - DC removal (`RandRemoveDc`)
   - Low-frequency filtering (`RandLFilt`)
   - Biquad filtering (`RandBiquadFilter`)
   - Resampling (`RandResample`)
   - Distortions: clipping, zeroing, air absorption (training only)

2. **Noise Augmentations**:
   - Low-frequency filtering (`RandLFilt`)
   - Biquad filtering (`RandBiquadFilter`) 
   - Resampling (`RandResample`)
   - Clipping (training only)

3. **Common Augmentations**:
   - Reverberation (`RandReverbSim`) - applied to both speech and noise
   - Random noise generation (`NoiseGenerator`) - for creating synthetic noise signals
   - Bandwidth limitation (`BandwidthLimiterAugmentation`) - for bandwidth extension training

### Biquad Filter Implementation Example

The Biquad filter augmentation applies various filter types including:
- Low-pass filters
- High-pass filters
- Low-shelf filters
- High-shelf filters
- Peaking EQ filters
- Notch filters

```mermaid
flowchart TD
    subgraph "RandBiquadFilter"
        Init["Initialize with probability"]
        SelectFilters["Select random filters"]
        SelectFreq["Select random frequencies"]
        SelectGain["Select random gain"]
        SelectQ["Select random Q-factor"]
        ApplyFilter["Apply filters to signal"]
        EqualizeRMS["Equalize RMS after filtering"]
        PreventClipping["Prevent clipping"]
    end
    
    Init --> SelectFilters
    SelectFilters --> SelectFreq
    SelectFreq --> SelectGain
    SelectGain --> SelectQ
    SelectQ --> ApplyFilter
    ApplyFilter --> EqualizeRMS
    EqualizeRMS --> PreventClipping
```

Sources: [libDF/src/augmentations.rs:261-396](). [libDF/src/augmentations.rs:179-253]()

## Audio Transformation System

The audio transformation system handles conversions between time and frequency domains and implements various spectral processing operations.

### STFT/ISTFT Transformation

```mermaid
flowchart TD
    subgraph "Time-Frequency Transforms"
        Audio["Audio Signal\n(Time-domain)"]
        Window["Apply Window Function"]
        FFT["FFT Transform"]
        STFT["STFT Output\n(Frequency-domain)"]
        
        ISTFT["ISTFT Input\n(Frequency-domain)"]
        IFFT["IFFT Transform"]
        OverlapAdd["Overlap-Add"]
        AudioOut["Audio Output\n(Time-domain)"]
    end
    
    Audio --> Window
    Window --> FFT
    FFT --> STFT
    
    ISTFT --> IFFT
    IFFT --> OverlapAdd
    OverlapAdd --> AudioOut
```

Sources: [libDF/src/transforms.rs:147-189](). [libDF/src/transforms.rs:191-219]()

### ERB Feature Extraction

The Equivalent Rectangular Bandwidth (ERB) feature extraction process compresses the frequency resolution of the spectral features according to the human auditory system:

```mermaid
flowchart LR
    subgraph "ERB Processing"
        Spectrum["Complex Spectrum"]
        PowerSpec["Power Spectrum"]
        ERBFilter["ERB Filter Bank"]
        ERBFeatures["ERB Features"]
        DbConversion["Log (dB) Conversion"]
        Normalization["Mean Normalization"]
    end
    
    Spectrum --> PowerSpec
    PowerSpec --> ERBFilter
    ERBFilter --> ERBFeatures
    ERBFeatures --> DbConversion
    DbConversion --> Normalization
```

Sources: [libDF/src/transforms.rs:235-255](). [libDF/src/transforms.rs:301-330]()

### Bandwidth Extension

The system includes bandwidth estimation and extension capabilities to handle audio with limited bandwidth:

```mermaid
flowchart TD
    subgraph "Bandwidth Processing"
        Spectrum["Input Spectrum"]
        BandwidthEstimation["Estimate Bandwidth"]
        FilterbankAnalysis["Analyze Energy in Bands"]
        SpectralTranslation["Spectral Translation"]
        ExtendedSpectrum["Extended Spectrum"]
    end
    
    Spectrum --> BandwidthEstimation
    BandwidthEstimation --> FilterbankAnalysis
    FilterbankAnalysis --> SpectralTranslation
    SpectralTranslation --> ExtendedSpectrum
```

Sources: [libDF/src/transforms.rs:446-478](). [libDF/src/transforms.rs:534-577]()

## Batching and Memory Management

The system efficiently creates batches for training by collating individual samples and managing memory for optimal GPU performance.

### Batch Structure

```mermaid
classDiagram
    class DsBatch~T~ {
        +speech: ArrayD~T~
        +noisy: ArrayD~T~
        +feat_erb: Option~ArrayD~f32~~
        +feat_spec: Option~ArrayD~Complex32~~
        +lengths: Array1~usize~
        +max_freq: Array1~usize~
        +snr: Vec~i8~
        +gain: Vec~i8~
        +ids: Vec~usize~
        +timings: Vec~f32~
        +batch_size()
        +sample_len()
    }
    
    class Batch {
        +speech: torch.Tensor
        +noisy: torch.Tensor
        +feat_erb: Optional[torch.Tensor]
        +feat_spec: Optional[torch.Tensor]
        +lengths: torch.Tensor
        +max_freq: torch.Tensor
        +snr: torch.Tensor
        +gain: torch.Tensor
        +ids: torch.Tensor
        +timings: torch.Tensor
        +pin_memory()
    }
```

Sources: [libDF/src/dataloader.rs:572-611](). [pyDF-data/libdfdata/torch_dataloader.py:19-62]()

### Memory Pinning Process

For GPU acceleration, the system uses memory pinning to optimize data transfer:

```mermaid
sequenceDiagram
    participant PyDL as "PytorchDataLoader"
    participant Queue as "Worker Queue"
    participant PinThread as "Pin Memory Thread"
    participant DataQueue as "Data Queue"
    participant CUDA as "CUDA Device"
    participant User as "User Code"

    PyDL->>PinThread: Start pin_memory_thread
    
    loop For each batch
        Queue->>PinThread: Sample batch
        PinThread->>PinThread: Pin tensors to CPU memory
        PinThread->>DataQueue: Send pinned batch
        
        User->>DataQueue: Get batch
        DataQueue-->>User: Return pinned batch
        
        User->>CUDA: Transfer to GPU
        Note over User,CUDA: Fast transfer due to pinned memory
    end
    
    PyDL->>PinThread: Set done event
    PyDL->>PinThread: Join thread
```

Sources: [pyDF-data/libdfdata/torch_dataloader.py:154-198](). [pyDF-data/libdfdata/torch_dataloader.py:236-249]()

## Integration with Python and PyTorch

The DeepFilterNet data processing system seamlessly integrates with PyTorch through Python bindings to the Rust implementation.

### Python Binding Architecture

```mermaid
flowchart TD
    subgraph "Rust Components"
        LibDF["libDF"]
        Dataset["Dataset Implementation"]
        DataLoader["DataLoader Implementation"]
    end
    
    subgraph "Python Bindings"
        PyO3["PyO3 Bindings"]
        _FdDataLoader["_FdDataLoader"]
    end
    
    subgraph "Python Interface"
        PytorchDataLoader["PytorchDataLoader"]
        TorchTensors["PyTorch Tensors"]
        PythonIterators["Python Iterators"]
    end
    
    LibDF --> Dataset
    LibDF --> DataLoader
    
    Dataset --> PyO3
    DataLoader --> PyO3
    
    PyO3 --> _FdDataLoader
    _FdDataLoader --> PytorchDataLoader
    PytorchDataLoader --> TorchTensors
    PytorchDataLoader --> PythonIterators
```

Sources: [pyDF-data/src/lib.rs:18-216](). [pyDF-data/libdfdata/torch_dataloader.py:65-154]()

### Python API Features

The Python API provides several features for ease of use:

1. **Iterator-based Epoch Access**: Python-style iteration through `iter_epoch(split, seed)`.
2. **Automatic Batch Conversion**: Converts Rust `DsBatch` to PyTorch-friendly `Batch` objects.
3. **Dynamic Batch Size**: Allows changing batch size dynamically with `set_batch_size()`.
4. **Logging Integration**: Routes Rust log messages to Python's logging system.
5. **CUDA Optimization**: Handles memory pinning for efficient GPU data transfer.

Sources: [pyDF-data/libdfdata/torch_dataloader.py:262-312](). [pyDF-data/libdfdata/torch_dataloader.py:146-198](). [pyDF-data/libdfdata/torch_dataloader.py:236-249]()

## Performance Considerations

The data processing system employs several strategies to optimize performance:

### Parallel Processing

1. **Multi-threaded Data Loading**: Uses worker thread pools to load samples in parallel.
2. **Prefetching**: Loads batches ahead of time to hide I/O latency.
3. **Memory Pinning**: Optimizes CPU-to-GPU memory transfers.

### Caching Mechanisms

1. **HDF5 Key Caching**: Caches dataset keys to avoid repeated HDF5 file scanning.
2. **Normalization State**: Maintains running statistics for feature normalization.

### Memory Management

1. **Zero-copy Operations**: Where possible, avoids unnecessary data copying.
2. **Efficient Array Handling**: Uses ndarray and PyTorch's tensor views to avoid copies.
3. **Batch Padding**: Pads samples efficiently to create uniform-size batches.

Sources: [libDF/src/dataloader.rs:237-295](). [libDF/src/dataset.rs:169-213](). [libDF/src/dataloader.rs:613-640]()

## Summary

The DeepFilterNet data processing system provides a high-performance pipeline for training and evaluating speech enhancement models. Its hybrid Rust/Python architecture offers the performance benefits of Rust with the flexibility and ecosystem integration of Python and PyTorch.

Key strengths of the system include:
- Efficient parallel data loading and processing
- Extensive audio augmentation capabilities
- Seamless integration with PyTorch
- Support for various audio formats and features

This system enables DeepFilterNet to handle large datasets efficiently, apply diverse augmentations for robust training, and extract meaningful spectral features for effective speech enhancement.

---

