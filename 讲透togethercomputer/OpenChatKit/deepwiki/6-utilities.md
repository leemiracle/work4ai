<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenChatKit · page 6 Utilities · fetched 2026-12-02 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/README.md](tools/README.md)
- [tools/benchmark_input.json](tools/benchmark_input.json)
- [tools/model_load_benchmark.py](tools/model_load_benchmark.py)
- [training/utils/dist_checkpoint_utils.py](training/utils/dist_checkpoint_utils.py)
- [training/utils/upload_manager.py](training/utils/upload_manager.py)

</details>



## Purpose and Scope

This page documents the supporting utilities and tools in OpenChatKit that facilitate the training, checkpointing, and benchmark processes. These utilities provide essential functionality for managing model checkpoints, uploading trained models to cloud storage, and evaluating model performance. For information about the training system itself, see [Training System](#2), and for information about data preparation, see [Data Preparation](#6.2).

## Checkpoint Management Utilities

OpenChatKit includes utilities for managing model checkpoints in distributed training environments and handling the upload of these checkpoints to cloud storage.

### Distributed Checkpoint Utilities

The distributed checkpoint utilities provide functions for saving and loading model checkpoints in a distributed training environment. These utilities handle the serialization of model parameters, optimizer states, and scheduler states across multiple nodes.

```mermaid
flowchart TD
    subgraph "Distributed Training Pipeline"
        DistTrain["dist_clm_train.py"]
    end

    subgraph "Checkpoint Utilities"
        SaveCP["save_checkpoint()"]
        LoadCP["load_checkpoint()"]
        SaveDL["save_stream_dataloader_state_dict()"]
        LoadDL["load_stream_dataloader_state_dict()"]
    end

    subgraph "Checkpoint Files"
        ModelState["Model State Dict\n(prank_{rank}_checkpoint.pt)"]
        OptState["Optimizer State Dict\n(prank_{rank}_optimizer.pt)"]
        SchState["Scheduler State Dict\n(prank_{rank}_scheduler.pt)"]
        DLState["Dataloader State Dict\n(dataset_state_dict.pt)"]
        Meta["Metadata\n(meta.json)"]
        Latest["Latest Step\n(latest)"]
    end

    DistTrain --> SaveCP
    DistTrain --> LoadCP
    DistTrain --> SaveDL
    DistTrain --> LoadDL

    SaveCP --> ModelState
    SaveCP --> OptState
    SaveCP --> SchState
    SaveCP --> Meta
    SaveCP --> Latest

    LoadCP --> DistTrain
    ModelState --> LoadCP
    OptState --> LoadCP
    SchState --> LoadCP
    Meta --> LoadCP
    Latest --> LoadCP

    SaveDL --> DLState
    DLState --> LoadDL
    LoadDL --> DistTrain
```

The `save_checkpoint()` function ([training/utils/dist_checkpoint_utils.py:64-104]()) saves the model state, optimizer state, and scheduler state to separate files in a directory named by the current training step. It also saves a metadata file and updates a 'latest' file to point to the most recent checkpoint.

The `load_checkpoint()` function ([training/utils/dist_checkpoint_utils.py:11-62]()) loads the most recent checkpoint by reading the 'latest' file and loading the corresponding model, optimizer, and scheduler states.

Additional functions are provided for saving and loading the state of the data loader, which is especially important for resuming training from a checkpoint.

Sources: [training/utils/dist_checkpoint_utils.py]()

### Upload Manager

The Upload Manager is a utility for uploading model checkpoints to an S3-compatible storage service. It provides a thread-based approach to upload checkpoints in the background while training continues.

```mermaid
flowchart TD
    subgraph "Upload Manager System"
        UM["UploadManager Class"]
        EventReporter["EventReporter"]
        ThreadExec["ThreadPoolExecutor"]
    end

    subgraph "AWS S3 Client"
        S3Client["boto3 S3 Client"]
        S3Upload["upload_file()"]
    end

    subgraph "Checkpoint Directory"
        CheckpointDir["Local Checkpoint Files"]
        TarArchive["Compressed .tar.zst Archive"]
    end

    subgraph "S3 Storage"
        S3Bucket["S3 Bucket"]
        S3Prefix["Key Prefix"]
    end

    UM --> ThreadExec
    UM --> EventReporter
    UM --> |"add_task()"| CheckpointDir
    CheckpointDir --> |"tar + zstd compression"| TarArchive
    TarArchive --> S3Upload
    S3Client --> S3Upload
    S3Upload --> S3Bucket
    S3Bucket --> S3Prefix
    EventReporter --> |"Report upload completion"| EventReporting["Event Reporting System"]
```

The `UploadManager` class ([training/utils/upload_manager.py:11-183]()) is initialized with AWS credentials and configuration. It provides methods to:

- `add_task()` ([training/utils/upload_manager.py:43-56]()): Schedule a checkpoint directory to be uploaded to S3
- `wait()` ([training/utils/upload_manager.py:58-61]()): Wait for all upload tasks to complete
- `_execute_task()` ([training/utils/upload_manager.py:81-182]()): Internal method that compresses the checkpoint directory and uploads it to S3

The Upload Manager also integrates with the Event Reporting system to report upload completion events.

Helper functions `add_aws_arguments()` ([training/utils/upload_manager.py:184-189]()) and `aws_process_args()` ([training/utils/upload_manager.py:191-206]()) are provided to simplify command-line argument handling for AWS credentials.

Sources: [training/utils/upload_manager.py]()

## Model Benchmarking Tools

OpenChatKit includes a model load benchmark tool for evaluating the performance characteristics of loading and running inference with different models.

### Model Load Benchmark Tool

The Model Load Benchmark Tool measures various performance metrics related to model loading and inference. It provides valuable information for understanding the resource requirements and performance characteristics of different models.

```mermaid
flowchart TD
    subgraph "Input"
        InputJSON["Model Paths JSON"]
    end

    subgraph "Model Load Benchmark"
        Benchmark["benchmark() Function"]
        TimeMeasurement["Time Measurement"]
        MemoryMeasurement["Memory Measurement"]
    end

    subgraph "Benchmark Stages"
        TokenizerDownload["Tokenizer Download"]
        TokenizerLoad["Tokenizer Load"]
        ModelDownload["Model Download"]
        ModelLoadRAM["Model Load to RAM"]
        ModelLoadGPU["Model Transfer to GPU"]
        ColdInference["Cold Inference"]
        WarmInference["Warm Inference"]
    end

    subgraph "Output"
        ResultsJSON["Benchmark Results JSON"]
        Metrics["Performance Metrics"]
    end

    InputJSON --> Benchmark
    Benchmark --> TimeMeasurement
    Benchmark --> MemoryMeasurement
    
    TimeMeasurement --> TokenizerDownload
    TimeMeasurement --> TokenizerLoad
    TimeMeasurement --> ModelDownload
    TimeMeasurement --> ModelLoadRAM
    TimeMeasurement --> ModelLoadGPU
    TimeMeasurement --> ColdInference
    TimeMeasurement --> WarmInference
    
    MemoryMeasurement --> |"RAM Usage"| ModelLoadRAM
    MemoryMeasurement --> |"GPU Memory"| ModelLoadGPU
    
    TokenizerDownload --> Metrics
    TokenizerLoad --> Metrics
    ModelDownload --> Metrics
    ModelLoadRAM --> Metrics
    ModelLoadGPU --> Metrics
    ColdInference --> Metrics
    WarmInference --> Metrics
    
    Metrics --> ResultsJSON
```

The benchmark tool ([tools/model_load_benchmark.py]()) measures:

1. Tokenizer download and load time
2. Model download and load time
3. Memory usage in RAM and GPU
4. Cold-start inference time
5. Warm-start inference time (average of multiple runs)

The tool takes a JSON input file ([tools/benchmark_input.json]()) specifying the models to benchmark and produces a JSON output file with detailed performance metrics.

Example usage:
```
python3 model_load_benchmark.py -i benchmark_input.json -o benchmark_results.json -d cuda:0
```

Key performance metrics captured:
- `tokenizer_download_sec`: Time to download tokenizer data
- `tokenizer_load_sec`: Time to load tokenizer
- `model_download_sec`: Time to download model
- `model_load_to_ram_sec`: Time to load model into RAM
- `model_main_memory_MB`: RAM memory usage
- `model_transfer_to_gpu_sec`: Time to transfer model to GPU
- `model_gpu_memory_MB`: GPU memory usage
- `inference_sec`: Cold-start inference time
- `inference_warm_sec`: Warm-start inference time
- `total_sec`: Total time for all operations

Sources: [tools/model_load_benchmark.py](), [tools/benchmark_input.json](), [tools/README.md]()

## Integration with Training and Inference Systems

The utility systems are integral to the overall operation of OpenChatKit, supporting both the training and inference workflows.

```mermaid
flowchart LR
    subgraph "Training System"
        Training["dist_clm_train.py"]
        DataPipeline["Data Pipeline"]
    end

    subgraph "Utilities"
        CheckpointUtils["Checkpoint Utilities"]
        UploadUtils["Upload Manager"]
        BenchmarkUtils["Model Benchmark"]
    end

    subgraph "Inference System"
        Inference["Inference System"]
        ModelLoading["Model Loading"]
    end

    subgraph "Storage"
        LocalFS["Local File System"]
        S3Storage["S3 Storage"]
    end

    Training --> |"Save checkpoints"| CheckpointUtils
    CheckpointUtils --> |"Store locally"| LocalFS
    CheckpointUtils --> |"Upload to S3"| UploadUtils
    UploadUtils --> S3Storage
    
    S3Storage --> |"Download models"| ModelLoading
    LocalFS --> |"Load checkpoints"| Training
    
    BenchmarkUtils --> |"Evaluate performance"| ModelLoading
    ModelLoading --> Inference
```

The utilities provide the following key integrations:

1. Checkpoint utilities integrate with the training system to save and load model states
2. Upload Manager integrates with cloud storage to store trained models
3. Benchmark tools help evaluate model loading and inference performance

Sources: [training/utils/dist_checkpoint_utils.py](), [training/utils/upload_manager.py](), [tools/model_load_benchmark.py]()

---

