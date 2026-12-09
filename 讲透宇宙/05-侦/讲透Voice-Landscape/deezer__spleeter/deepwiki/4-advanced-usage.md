<!-- source: DeepWiki mcp.deepwiki.com · repo deezer/spleeter · page 4 Advanced Usage · fetched 2026-12-09 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/spleeter_logo.png](images/spleeter_logo.png)
- [spleeter/dataset.py](spleeter/dataset.py)
- [tests/test_command.py](tests/test_command.py)
- [tests/test_ffmpeg_adapter.py](tests/test_ffmpeg_adapter.py)
- [tests/test_train.py](tests/test_train.py)

</details>



This document covers advanced use cases and features of Spleeter, including training custom models, optimizing performance, and evaluating separation quality. This guide assumes familiarity with basic Spleeter usage. For basic usage through the command line interface, refer to [Command Line Interface](#1.2). For using Spleeter as a Python library, see [Python API](#1.3).

## Training Custom Models

While Spleeter comes with pre-trained models, you can train your own separation models if you have a dataset of isolated sources. This section explains the dataset requirements, training configuration, and execution process.

### Dataset Structure and Preparation

Custom training requires a dataset with isolated stems (vocals, drums, bass, etc.). Spleeter expects a specific directory structure and CSV files that describe the dataset contents.

```mermaid
graph TD
    DataDir["Dataset Directory"] --> TrainDir["train/"]
    TrainDir --> CSVFile["train.csv"]
    TrainDir --> SongDirs["Song Directories"]
    SongDirs --> Song1["song1/"]
    SongDirs --> Song2["song2/"]
    Song1 --> Mix1["mix.wav"]
    Song1 --> Vocals1["vocals.wav"]
    Song1 --> Other1["other.wav"]
    
    CSVFile --> DataFrame["Pandas DataFrame"]
    DataFrame --> MixPath["mix_path column"]
    DataFrame --> VocalsPath["vocals_path column"]
    DataFrame --> OtherPath["other_path column"]
    DataFrame --> Duration["duration column"]
```

Sources: [spleeter/dataset.py:60-94](), [tests/test_train.py:50-81]()

The CSV file should contain paths to each audio file and track duration:

| mix_path | vocals_path | other_path | duration |
|----------|-------------|------------|----------|
| train/song1/mix.wav | train/song1/vocals.wav | train/song1/other.wav | 300.5 |
| train/song2/mix.wav | train/song2/vocals.wav | train/song2/other.wav | 245.2 |

Sources: [tests/test_train.py:65-81]()

The `DatasetBuilder` class handles dataset processing, including loading audio, computing spectrograms, and applying data augmentation. It creates an efficient TensorFlow data pipeline for training.

```mermaid
flowchart LR
    Dataset["Dataset CSV"] --> Build["DatasetBuilder.build()"]
    Build --> ComputeSegments["compute_segments()"]
    ComputeSegments --> LoadWaveform["load_waveform()"]
    LoadWaveform --> ComputeSpectrogram["compute_spectrogram()"]
    ComputeSpectrogram --> FilterFrequencies["filter_frequencies()"]
    FilterFrequencies --> Cache["cache()"]
    Cache --> DataAugmentation["random_time_stretch()/random_pitch_shift()"]
    DataAugmentation --> MapFeatures["map_features()"]
    MapFeatures --> BatchProcessing["batch()"]
    BatchProcessing --> TrainingDataset["Final Training Dataset"]
```

Sources: [spleeter/dataset.py:258-607](), [spleeter/dataset.py:131-256]()

### Training Configuration

Training requires a JSON configuration file that specifies model architecture, audio parameters, and training settings. Here's the structure of the configuration file:

```mermaid
graph TD
    Config["Training Configuration"] --> AudioParams["Audio Parameters"]
    Config --> ModelParams["Model Parameters"]
    Config --> TrainingParams["Training Parameters"]
    Config --> DataParams["Data Parameters"]
    
    AudioParams --> SampleRate["sample_rate: 44100"]
    AudioParams --> FrameLength["frame_length: 4096"]
    AudioParams --> FrameStep["frame_step: 1024"]
    AudioParams --> Channels["n_channels: 2"]
    AudioParams --> InstrumentList["instrument_list: ['vocals', 'other']"]
    
    ModelParams --> ModelType["type: 'unet.unet'"]
    ModelParams --> Activation["conv_activation: 'ELU'"]
    
    TrainingParams --> LearningRate["learning_rate: 1e-4"]
    TrainingParams --> BatchSize["batch_size: 2"]
    TrainingParams --> MaxSteps["train_max_steps: 10000"]
    
    DataParams --> TrainCSV["train_csv: path/to/train.csv"]
    DataParams --> ValidationCSV["validation_csv: path/to/validation.csv"]
    DataParams --> CachePath["training_cache: path/to/cache"]
    DataParams --> ChunkDuration["chunk_duration: 4"]
```

Sources: [tests/test_train.py:23-47]()

### Running the Training Process

To train a custom model, use the `train` command with your configuration file:

```
spleeter train -p config.json -d /path/to/dataset --verbose
```

The training process builds the dataset pipeline, creates the model (UNet or BLSTM), trains it with TensorFlow, and saves model checkpoints that can be used for separation.

```mermaid
flowchart LR
    ConfigFile["JSON Config File"] --> CLI["spleeter train command"]
    CLI --> BuildDataset["Build Dataset"]
    BuildDataset --> TrainDataset["Training Dataset"]
    BuildDataset --> ValidationDataset["Validation Dataset"]
    TrainDataset --> ModelTraining["Model Training"]
    ValidationDataset --> ModelTraining
    ModelTraining --> SaveCheckpoints["Save Model Checkpoints"]
    SaveCheckpoints --> ModelDir["model_dir/*.ckpt"]
```

Sources: [tests/test_train.py:84-118]()

Model checkpoints are saved based on the `save_checkpoints_steps` parameter in your configuration. You can monitor training progress with TensorFlow metrics.

## Performance Optimization

Spleeter offers several options for optimizing performance, particularly for processing large audio files or for real-time applications.

### Processing Options

The main performance optimization options include:

```mermaid
graph TD
    Performance["Performance Optimization"] --> GPUAccel["GPU Acceleration"]
    Performance --> BatchProc["Batch Processing"]
    Performance --> ChunkSize["Chunk Size Control"]
    Performance --> MWFToggle["MWF Toggle"]
    
    GPUAccel --> TensorflowGPU["Tensorflow GPU Support"]
    GPUAccel --> DockerGPU["Docker GPU Image"]
    
    BatchProc --> ParallelProcessing["Parallel Processing"]
    BatchProc --> LargerBatchSize["Larger Batch Size"]
    
    ChunkSize --> MemoryUsage["Reduced Memory Usage"]
    ChunkSize --> ProcessingSpeed["Balanced Processing Speed"]
    
    MWFToggle --> DisableMWF["Disable for Speed"]
    MWFToggle --> EnableMWF["Enable for Quality"]
```

Sources: [README.md:19](), [README.md:60-61]()

### GPU Acceleration

For significantly faster processing (up to 100x real-time for 4-stem separation), Spleeter can utilize GPU acceleration with a compatible NVIDIA GPU.

Spleeter automatically detects and uses available GPUs when TensorFlow with GPU support is installed. For Docker users, a specific GPU image is available:

```
docker run -it --gpus all deezer/spleeter:gpu separate -o /output audio_example.mp3
```

Sources: [README.md:19](), [README.md:62-66]()

### Batch Processing and Memory Management

For processing multiple audio files or large files efficiently:

1. **Chunk Duration**: The `chunk_duration` parameter in the training configuration controls how audio is split into manageable chunks to reduce memory usage
2. **Batch Size**: Increasing `batch_size` can improve processing efficiency, especially on GPUs
3. **Caching**: The `cache` method in `DatasetBuilder` enables caching of preprocessed audio to speed up training

```mermaid
flowchart LR
    Audio["Audio Files"] --> ExpandPath["expand_path()"]
    ExpandPath --> LoadWaveform["load_waveform()"]
    LoadWaveform --> Chunking["compute_segments()"]
    Chunking --> BatchCreation["batch()"]
    BatchCreation --> ProcessingPipeline["Processing Pipeline"]
    
    subgraph "Memory Optimization"
        LoadWaveform
        Chunking
    end
    
    subgraph "Performance Optimization"
        BatchCreation
        ProcessingPipeline
    end
```

Sources: [spleeter/dataset.py:418-469](), [spleeter/dataset.py:489-515](), [spleeter/dataset.py:517-607]()

The `num_parallel_calls` parameter in `DatasetBuilder.build()` controls parallel processing, which can significantly improve performance on multi-core systems.

### Multi-channel Wiener Filtering

Multi-channel Wiener Filtering (MWF) improves separation quality but increases processing time. For maximum speed, disable MWF. When quality is more important than processing speed, enable it.

## Evaluation

Evaluating separation quality and performance is crucial, especially when working with custom-trained models.

### Separation Quality Metrics

The standard metrics for evaluating source separation quality are:

```mermaid
flowchart LR
    Reference["Reference Stems"] --> ReferenceWaveform["Reference Waveforms"]
    MixAudio["Mix Audio"] --> Separation["Spleeter Separation"]
    Separation --> PredictedStems["Predicted Stems"]
    
    ReferenceWaveform --> Comparison["Metrics Computation"]
    PredictedStems --> Comparison
    
    Comparison --> SDR["SDR (Source to Distortion Ratio)"]
    Comparison --> SIR["SIR (Source to Interference Ratio)"]
    Comparison --> SAR["SAR (Source to Artifacts Ratio)"]
```

Sources: [README.md:15-19]()

Spleeter's pre-trained models have been evaluated on the [musdb](https://sigsep.github.io/datasets/musdb.html) dataset, which is a standard benchmark for source separation.

### Performance Benchmarking

To benchmark Spleeter's performance, you can measure:

1. **Processing Time**: The time taken to separate audio files
2. **Memory Usage**: Peak memory consumption during separation
3. **Throughput**: Number of audio files or audio duration processed per unit time

The `FFMPEGProcessAudioAdapter` class provides methods for loading and saving audio that can be used in benchmarking:

```mermaid
flowchart LR
    AudioFile["Audio File"] --> FFMPEGAdapter["FFMPEGProcessAudioAdapter"]
    FFMPEGAdapter --> Load["load()"]
    Load --> Waveform["Waveform Array"]
    
    Separator["Separator"] --> Separate["separate()"]
    Waveform --> Separate
    Separate --> SeparatedAudio["Separated Stems"]
    
    SeparatedAudio --> Save["save()"]
    Save --> OutputFiles["Output Files"]
    
    subgraph "Performance Measurement Points"
        LoadTime["Time load()"]
        SeparateTime["Time separate()"]
        SaveTime["Time save()"]
        TotalTime["Total Processing Time"]
        MemoryUsage["Memory Usage"]
    end
```

Sources: [tests/test_ffmpeg_adapter.py:32-79]()

## Advanced Configuration Options

### Audio Processing Parameters

For specialized audio processing needs, you can adjust parameters in your configuration file:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sample_rate` | Audio sample rate | 44100 |
| `frame_length` | STFT frame length | 4096 |
| `frame_step` | STFT hop length | 1024 |
| `T` | Time dimension of spectrogram patches | 512 |
| `F` | Frequency dimension of spectrogram patches | 1024 |
| `chunk_duration` | Duration of audio chunks in seconds | 20.0 |
| `n_channels` | Number of audio channels | 2 |

Sources: [spleeter/dataset.py:48-57](), [spleeter/dataset.py:266-294]()

### Data Augmentation

For training more robust models, Spleeter supports data augmentation techniques:

1. **Time Stretching**: `random_time_stretch()` alters the tempo without changing pitch
2. **Pitch Shifting**: `random_pitch_shift()` changes the pitch without affecting tempo

These can be enabled in the training pipeline by setting `random_data_augmentation=True` in the `DatasetBuilder.build()` method.

Sources: [spleeter/dataset.py:380-405]()

## Troubleshooting Advanced Usage

When working with advanced features, you may encounter several issues:

1. **GPU Memory Errors**: Reduce batch size or chunk duration to decrease memory usage
2. **Training Convergence Problems**: Adjust learning rate or increase training steps
3. **Model Compatibility**: Ensure your custom-trained models follow the same structure as the pre-trained models
4. **Parameter Compatibility**: Check for compatibility between frame_length, F, chunk_duration, and T parameters

The `check_parameters_compatibility` method in `DatasetBuilder` verifies that your audio parameters are compatible:

Sources: [spleeter/dataset.py:297-312]()

For Windows users experiencing command issues, use `python -m spleeter separate` instead of the `spleeter` shortcut command.

Sources: [README.md:124-126]()

## Conclusion

This advanced usage guide covers the more complex aspects of Spleeter, including training custom models, optimizing performance, and evaluating separation quality. By leveraging these advanced features, you can tailor Spleeter to your specific audio separation needs and achieve optimal results.

Sources: [README.md:10-19]()

---

