<!-- source: DeepWiki mcp.deepwiki.com · repo espnet/espnet · page 2 ESPnet2 Core Architecture · fetched 2026-11-19 -->

# ESPnet2 Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [egs2/an4/asr1/README.md](egs2/an4/asr1/README.md)
- [egs2/an4/asr1/conf/decode_asr.yaml](egs2/an4/asr1/conf/decode_asr.yaml)
- [egs2/an4/asr1/conf/train_asr_transformer.yaml](egs2/an4/asr1/conf/train_asr_transformer.yaml)
- [egs2/an4/asr1/run.sh](egs2/an4/asr1/run.sh)
- [egs2/mini_an4/asr1/asr.sh](egs2/mini_an4/asr1/asr.sh)
- [egs2/mini_an4/asr1/scripts/audio/format_wav_scp.sh](egs2/mini_an4/asr1/scripts/audio/format_wav_scp.sh)
- [egs2/mini_an4/tts1/tts.sh](egs2/mini_an4/tts1/tts.sh)
- [egs2/wsj0_2mix/enh1/conf/tuning/train_enh_rnn_tf.yaml](egs2/wsj0_2mix/enh1/conf/tuning/train_enh_rnn_tf.yaml)
- [espnet2/asr/espnet_model.py](espnet2/asr/espnet_model.py)
- [espnet2/bin/aggregate_stats_dirs.py](espnet2/bin/aggregate_stats_dirs.py)
- [espnet2/bin/asr_inference.py](espnet2/bin/asr_inference.py)
- [espnet2/bin/enh_inference.py](espnet2/bin/enh_inference.py)
- [espnet2/bin/enh_scoring.py](espnet2/bin/enh_scoring.py)
- [espnet2/bin/lm_calc_perplexity.py](espnet2/bin/lm_calc_perplexity.py)
- [espnet2/bin/tokenize_text.py](espnet2/bin/tokenize_text.py)
- [espnet2/enh/espnet_model.py](espnet2/enh/espnet_model.py)
- [espnet2/enh/loss/criterions/abs_loss.py](espnet2/enh/loss/criterions/abs_loss.py)
- [espnet2/enh/loss/criterions/tf_domain.py](espnet2/enh/loss/criterions/tf_domain.py)
- [espnet2/enh/loss/criterions/time_domain.py](espnet2/enh/loss/criterions/time_domain.py)
- [espnet2/enh/loss/wrappers/abs_wrapper.py](espnet2/enh/loss/wrappers/abs_wrapper.py)
- [espnet2/enh/loss/wrappers/pit_solver.py](espnet2/enh/loss/wrappers/pit_solver.py)
- [espnet2/layers/global_mvn.py](espnet2/layers/global_mvn.py)
- [espnet2/tasks/abs_task.py](espnet2/tasks/abs_task.py)
- [espnet2/tasks/asr.py](espnet2/tasks/asr.py)
- [espnet2/tasks/enh.py](espnet2/tasks/enh.py)
- [espnet2/tasks/lm.py](espnet2/tasks/lm.py)
- [espnet2/tasks/tts.py](espnet2/tasks/tts.py)
- [espnet2/text/sentencepiece_tokenizer.py](espnet2/text/sentencepiece_tokenizer.py)
- [espnet2/torch_utils/recursive_op.py](espnet2/torch_utils/recursive_op.py)
- [espnet2/train/dataset.py](espnet2/train/dataset.py)
- [espnet2/train/preprocessor.py](espnet2/train/preprocessor.py)
- [espnet2/train/reporter.py](espnet2/train/reporter.py)
- [espnet2/train/trainer.py](espnet2/train/trainer.py)
- [espnet2/utils/types.py](espnet2/utils/types.py)
- [test/espnet2/bin/test_enh_inference.py](test/espnet2/bin/test_enh_inference.py)
- [test/espnet2/enh/loss/criterions/test_tf_domain.py](test/espnet2/enh/loss/criterions/test_tf_domain.py)
- [test/espnet2/enh/loss/criterions/test_time_domain.py](test/espnet2/enh/loss/criterions/test_time_domain.py)
- [test/espnet2/enh/loss/wrappers/test_dpcl_solver.py](test/espnet2/enh/loss/wrappers/test_dpcl_solver.py)
- [test/espnet2/enh/separator/test_dan_separator.py](test/espnet2/enh/separator/test_dan_separator.py)
- [test/espnet2/enh/separator/test_dpcl_separator.py](test/espnet2/enh/separator/test_dpcl_separator.py)
- [test/espnet2/enh/test_espnet_model.py](test/espnet2/enh/test_espnet_model.py)
- [test/espnet2/schedulers/test_noam_lr.py](test/espnet2/schedulers/test_noam_lr.py)
- [test/espnet2/train/test_collate_fn.py](test/espnet2/train/test_collate_fn.py)
- [test/espnet2/train/test_reporter.py](test/espnet2/train/test_reporter.py)
- [test/espnet2/utils/test_get_default_kwargs.py](test/espnet2/utils/test_get_default_kwargs.py)
- [test/espnet2/utils/test_nested_dict_action.py](test/espnet2/utils/test_nested_dict_action.py)
- [test/espnet2/utils/test_types.py](test/espnet2/utils/test_types.py)
- [test/espnet2/utils/test_yaml_no_alias_safe_dump.py](test/espnet2/utils/test_yaml_no_alias_safe_dump.py)

</details>



This document explains the fundamental design principles and architecture of ESPnet2, a toolkit for end-to-end speech processing tasks. It covers the key components and their relationships that form the backbone of the framework. For specific details about task abstractions, see [Task Abstraction System](#2.1), and for training implementation, see [Training and Inference Pipeline](#2.2).

## Overview of ESPnet2 Design Philosophy

ESPnet2 implements a modular, task-based architecture that greatly improves upon ESPnet1 by:

1. Removing dependencies on Chainer and Kaldi (though Kaldi format is still supported)
2. Supporting on-the-fly feature extraction and text preprocessing
3. Implementing a unified task-based structure across different speech tasks
4. Providing distributed training support with PyTorch DDP and fairscale
5. Using a more efficient data processing pipeline with dynamic batching

The core philosophy is to maintain flexibility while providing consistent interfaces across different speech processing tasks (ASR, TTS, Speech Enhancement, Speaker Diarization, etc.). The architecture separates concerns into three main layers:

1. **Task Layer**: Factory classes that configure and build components
2. **Model Layer**: Neural network implementations inheriting from `AbsESPnetModel`
3. **Training Infrastructure**: Shared `Trainer`, `Reporter`, and data loading components

Sources: [espnet2/tasks/abs_task.py:214-224](), [espnet2/train/abs_espnet_model.py:1-20]()

## Task-Based Architecture

### Task Abstraction

ESPnet2 is built around the concept of **tasks**. A task represents a specific speech processing problem (ASR, TTS, etc.) and is implemented as a Python class that inherits from `AbsTask`. The `AbsTask` class provides a factory pattern for building all components needed for training and inference.

**Task Class Hierarchy**

```mermaid
classDiagram
    class AbsTask {
        <<abstract>>
        +num_optimizers: int
        +trainer: Trainer
        +class_choices_list: List[ClassChoices]
        +add_task_arguments(parser)*
        +build_collate_fn(args, train)*
        +build_preprocess_fn(args, train)*
        +required_data_names(train, inference)*
        +optional_data_names(train, inference)*
        +build_model(args)*
        +get_parser()
        +build_optimizers(args, model)
        +build_streaming_iterator()
    }
    
    AbsTask <|-- ASRTask
    AbsTask <|-- TTSTask
    AbsTask <|-- EnhancementTask
    AbsTask <|-- LMTask
    AbsTask <|-- DIARTask
    AbsTask <|-- STTask
    
    ASRTask --> ESPnetASRModel : "build_model()"
    TTSTask --> ESPnetTTSModel : "build_model()"
    EnhancementTask --> ESPnetEnhancementModel : "build_model()"
    LMTask --> ESPnetLanguageModel : "build_model()"
    
    class ASRTask {
        +class_choices_list
        +num_optimizers = 1
        +trainer = Trainer
    }
    
    class TTSTask {
        +class_choices_list
        +num_optimizers = 1
        +trainer = Trainer
    }
    
    class EnhancementTask {
        +class_choices_list
        +num_optimizers = 1
        +trainer = Trainer
    }
```

**Key Responsibilities of AbsTask**

Each task class is responsible for:

1. **Component Registration**: Define available choices for each component via `class_choices_list` (see Component Selection section below)
2. **Argument Parsing**: Register command-line arguments through `add_task_arguments()` and `get_parser()`
3. **Model Building**: Construct the complete model from configuration via `build_model()`
4. **Data Pipeline**: Build preprocessors and collate functions for data loading
5. **Optimizer Construction**: Create optimizers and learning rate schedulers
6. **Data Validation**: Specify required and optional data fields via `required_data_names()` and `optional_data_names()`

**Example: ASRTask Implementation**

The `ASRTask` defines choices for all ASR components:
- `frontend_choices`: DefaultFrontend, S3prlFrontend, WhisperFrontend, etc.
- `encoder_choices`: Conformer, Transformer, RNN, HuBERT, Wav2Vec2, etc.
- `decoder_choices`: TransformerDecoder, RNNDecoder, TransducerDecoder, etc.
- `specaug_choices`, `normalize_choices`, `preencoder_choices`, etc.

Sources: [espnet2/tasks/abs_task.py:214-298](), [espnet2/tasks/asr.py:218-243](), [espnet2/tasks/tts.py:106-141](), [espnet2/tasks/enh.py:228-290]()

### Model Structure

The models in ESPnet2 inherit from `AbsESPnetModel` and implement specific speech processing tasks. Each model encapsulates a complete speech processing pipeline with modular components.

**Model Class Hierarchy**

```mermaid
classDiagram
    class AbsESPnetModel {
        <<abstract>>
        +forward(...)*
        +collect_feats(...)*
    }
    
    AbsESPnetModel <|-- ESPnetASRModel
    AbsESPnetModel <|-- ESPnetTTSModel
    AbsESPnetModel <|-- ESPnetEnhancementModel
    AbsESPnetModel <|-- ESPnetLanguageModel
    
    class ESPnetASRModel {
        -frontend: AbsFrontend
        -specaug: AbsSpecAug
        -normalize: AbsNormalize
        -preencoder: AbsPreEncoder
        -encoder: AbsEncoder
        -postencoder: AbsPostEncoder
        -decoder: AbsDecoder
        -ctc: CTC
        -joint_network: JointNetwork
        +forward(speech, speech_lengths, text, text_lengths)
        +encode(speech, speech_lengths)
        +_extract_feats(speech, speech_lengths)
        +nll(encoder_out, text)
    }
    
    ESPnetASRModel --> AbsFrontend : "frontend"
    ESPnetASRModel --> AbsSpecAug : "specaug"
    ESPnetASRModel --> AbsNormalize : "normalize"
    ESPnetASRModel --> AbsPreEncoder : "preencoder"
    ESPnetASRModel --> AbsEncoder : "encoder"
    ESPnetASRModel --> AbsPostEncoder : "postencoder"
    ESPnetASRModel --> AbsDecoder : "decoder"
    ESPnetASRModel --> CTC : "ctc"
    ESPnetASRModel --> JointNetwork : "joint_network"
    
    class ESPnetEnhancementModel {
        -encoder: AbsEncoder
        -separator: AbsSeparator
        -decoder: AbsDecoder
        -mask_module: AbsMask
        -loss_wrappers: List[AbsLossWrapper]
        +forward(speech_mix, speech_mix_lengths, speech_ref, ...)
        +forward_enhance(speech_mix, speech_mix_lengths)
    }
    
    ESPnetEnhancementModel --> AbsEncoder : "encoder"
    ESPnetEnhancementModel --> AbsSeparator : "separator"
    ESPnetEnhancementModel --> AbsDecoder : "decoder"
    ESPnetEnhancementModel --> AbsLossWrapper : "loss_wrappers"
```

**ESPnetASRModel Pipeline**

The `ESPnetASRModel` implements a multi-stage processing pipeline:

1. **Feature Extraction** (`frontend`): Convert raw audio to time-frequency representations
   - STFTEncoder, S3PRL models, Whisper frontend, etc.
2. **Feature Augmentation** (`specaug`): Apply SpecAugment during training
3. **Feature Normalization** (`normalize`): GlobalMVN or UtteranceMVN
4. **Pre-encoding** (`preencoder`): Optional dimension projection
5. **Encoding** (`encoder`): Extract high-level representations
   - Conformer, Transformer, RNN, self-supervised models, etc.
6. **Post-encoding** (`postencoder`): Optional length adaptation
7. **Decoding** (`decoder`): Generate token predictions
   - Transformer, RNN, Transducer decoders
8. **Loss Computation**: Multi-task learning with CTC and attention losses
   - Hybrid CTC/Attention: `loss = ctc_weight * ctc_loss + (1 - ctc_weight) * att_loss`
   - Intermediate CTC losses for better convergence

**ESPnetEnhancementModel Pipeline**

The `ESPnetEnhancementModel` implements speech enhancement/separation:

1. **Encoding** (`encoder`): STFTEncoder or ConvEncoder converts waveform to latent space
2. **Separation** (`separator`): Estimate speech sources
   - DPRNN, TF-GridNet, ConvTasNet, BSRNN, etc.
3. **Decoding** (`decoder`): Convert back to waveform domain
4. **Loss Computation**: PIT (Permutation Invariant Training) with SI-SNR, SDR, or other criteria

Sources: [espnet2/asr/espnet_model.py:46-223](), [espnet2/enh/espnet_model.py:31-153](), [espnet2/train/abs_espnet_model.py:1-35]()

## Data Processing Pipeline

ESPnet2 implements a sophisticated data processing pipeline that handles various data formats and enables on-the-fly preprocessing.

**Data Flow Architecture**

```mermaid
flowchart TD
    subgraph "Data Sources"
        SCP["SCP Files<br/>(wav.scp, text, etc.)"]
        Ark["Kaldi Archives"]
        JSON["JSON Manifests"]
        Lhotse["Lhotse Cuts"]
    end
    
    subgraph "Dataset Layer"
        ESPnetDataset["ESPnetDataset<br/>(espnet2/train/dataset.py)"]
        AdapterSound["AdapterForSoundScpReader"]
        DataTypes["DATA_TYPES registry<br/>(sound, kaldi_ark, npy, etc.)"]
        
        SCP --> AdapterSound
        Ark --> ESPnetDataset
        JSON --> ESPnetDataset
        AdapterSound --> ESPnetDataset
        DataTypes --> ESPnetDataset
    end
    
    subgraph "Preprocessing Layer"
        Preprocessor["CommonPreprocessor<br/>(__call__)"]
        SpeechProc["_speech_process()<br/>(RIR, noise, augmentation)"]
        TextProc["_text_process()<br/>(tokenization)"]
        
        ESPnetDataset --> Preprocessor
        Preprocessor --> SpeechProc
        Preprocessor --> TextProc
    end
    
    subgraph "Batching Layer"
        CollateFn["CommonCollateFn<br/>(padding & stacking)"]
        BatchSampler["BatchSampler<br/>(length-based, folded, sorted)"]
        IterFactory["AbsIterFactory<br/>(SequenceIterFactory,<br/>ChunkIterFactory, etc.)"]
        
        SpeechProc --> CollateFn
        TextProc --> CollateFn
        CollateFn --> IterFactory
        BatchSampler --> IterFactory
    end
    
    IterFactory --> Model["AbsESPnetModel.forward()"]
```

**Key Components**

### 1. ESPnetDataset

The `ESPnetDataset` class loads data from various sources and formats:

- **Supported Formats**: sound files (wav, flac), Kaldi archives, NumPy files, HDF5, random generation
- **Data Types**: Registered in `DATA_TYPES` dictionary with loaders for each format
- **Caching**: Optional in-memory caching with `max_cache_size` and LRU eviction

Key methods:
- `__getitem__(uid)`: Load data for a given utterance ID
- `has_name(name)`: Check if a data field exists
- `names()`: Return all available data field names

### 2. CommonPreprocessor

The `CommonPreprocessor` class applies transformations before model input:

**Speech Processing** (`_speech_process`):
- **RIR Convolution**: Room impulse response simulation with `rir_scp` and `rir_apply_prob`
- **Noise Addition**: Dynamic noise mixing with `noise_scp`, `noise_db_range`, `noise_apply_prob`
- **Data Augmentation**: Effects via sox/ffmpeg (pitch shift, tempo, etc.) with `data_aug_effects`
- **Volume Normalization**: Scale audio to target volume with `speech_volume_normalize`
- **Channel Selection**: Force single channel with `force_single_channel`

**Text Processing** (`_text_process`):
- **Text Cleaning**: Apply cleaners (tacotron, jaconv, whisper, etc.)
- **Tokenization**: Convert text to tokens (char, BPE, phoneme, Whisper, HuggingFace)
- **Token ID Conversion**: Map tokens to integer IDs using `TokenIDConverter`
- **Auxiliary Tasks**: Process multiple text fields for multi-task learning

### 3. CommonCollateFn

The `CommonCollateFn` class batches samples:
- **Padding**: Pad sequences to max length in batch
- **Stacking**: Stack samples into tensors
- **Float Conversion**: Convert data types as needed

### 4. Batch Samplers

Multiple batch sampling strategies:
- `unsorted`: Random batching by count
- `sorted`: Sort by length, batch sequentially
- `folded`: Fold long sequences into chunks
- `length`: Batch by total sequence length (frames/tokens)
- `numel`: Batch by total number of elements

Sources: [espnet2/train/dataset.py:180-450](), [espnet2/train/preprocessor.py:138-549](), [espnet2/train/collate_fn.py:1-200](), [espnet2/samplers/build_batch_sampler.py:37-90]()

## Training Infrastructure

The training system in ESPnet2 is centered around the `Trainer` class, which manages the complete training loop.

**Trainer Architecture**

```mermaid
classDiagram
    class Trainer {
        +run(model, optimizers, schedulers, train_iter_factory, valid_iter_factory, plot_attention_iter_factory, trainer_options, distributed_option)
        +train_one_epoch(model, iterator, optimizers, schedulers, reporter, summary_writer, options, distributed_option)
        +validate_one_epoch(model, iterator, reporter, options, distributed_option)
        +plot_attention(model, output_dir, summary_writer, iterator, reporter, options)
        +resume(checkpoint, model, reporter, optimizers, schedulers, scaler, ngpu)
    }
    
    Trainer --> AbsESPnetModel : "trains"
    Trainer --> Reporter : "logs metrics"
    Trainer --> AbsScheduler : "updates LR"
    Trainer --> AbsIterFactory : "iterates data"
    Trainer --> GradScaler : "AMP scaling"
    
    class Reporter {
        -stats: Dict
        +set_epoch(epoch)
        +get_epoch()
        +observe(mode): SubReporter
        +register(key, value, weight)
        +get_value(phase, key)
        +log_message()
        +matplotlib_plot(output_dir)
        +tensorboard_add_scalar(summary_writer)
    }
    
    class SubReporter {
        +register(key, value, weight)
        +__enter__()
        +__exit__()
    }
    
    Reporter --> SubReporter : "creates"
    
    class TrainerOptions {
        +ngpu: int
        +resume: bool
        +use_amp: bool
        +train_dtype: str
        +grad_noise: bool
        +accum_grad: int
        +grad_clip: float
        +grad_clip_type: float
        +log_interval: Optional[int]
        +no_forward_run: bool
        +use_matplotlib: bool
        +use_tensorboard: bool
        +use_wandb: bool
        +max_epoch: int
        +patience: Optional[int]
        +keep_nbest_models: List[int]
        +nbest_averaging_interval: int
        +early_stopping_criterion: Sequence[str]
        +best_model_criterion: Sequence[Sequence[str]]
        +val_scheduler_criterion: Sequence[str]
        +sharded_ddp: bool
        +unused_parameters: bool
        +gradient_as_bucket_view: bool
        +ddp_comm_hook: Optional[str]
    }
    
    Trainer ..> TrainerOptions : "configures"
```

**Training Loop Flow**

```mermaid
flowchart TD
    Start["Trainer.run()"] --> Resume{Resume from<br/>checkpoint?}
    Resume -->|Yes| LoadCkpt["Load checkpoint.pth<br/>(model, optimizer, scheduler states)"]
    Resume -->|No| Init["Initialize from scratch"]
    
    LoadCkpt --> SetupDDP
    Init --> SetupDDP["Setup Distributed Training<br/>(DDP, ShardedDDP, or DataParallel)"]
    
    SetupDDP --> EpochLoop["For epoch in range(start_epoch, max_epoch)"]
    
    EpochLoop --> TrainPhase["Train Phase: train_one_epoch()"]
    
    TrainPhase --> TrainIter["For batch in train_iterator"]
    TrainIter --> Forward["model.forward(batch)<br/>→ loss, stats, weight"]
    Forward --> CheckNaN{Loss is NaN?}
    CheckNaN -->|Yes| SkipBatch["Skip batch & log warning"]
    CheckNaN -->|No| Backward
    
    SkipBatch --> TrainIter
    
    Backward["loss.backward()<br/>(with AMP if enabled)"] --> AccumCheck{accum_grad<br/>steps reached?}
    AccumCheck -->|No| TrainIter
    AccumCheck -->|Yes| GradClip["Gradient Clipping<br/>(grad_clip, grad_clip_type)"]
    
    GradClip --> OptStep["optimizer.step()<br/>optimizer.zero_grad()"]
    OptStep --> BatchSched{Batch-level<br/>scheduler?}
    BatchSched -->|Yes| SchedStep["scheduler.step()"]
    BatchSched -->|No| ReportTrain
    SchedStep --> ReportTrain["reporter.register(loss, acc, ...)"]
    
    ReportTrain --> TrainIter
    TrainIter --> ValidPhase["Validation Phase: validate_one_epoch()"]
    
    ValidPhase --> ValidIter["For batch in valid_iterator"]
    ValidIter --> ValidForward["with torch.no_grad():<br/>  loss, stats, weight = model(**batch)"]
    ValidForward --> ReportValid["reporter.register(loss, acc, ...)"]
    ReportValid --> ValidIter
    
    ValidIter --> AttPlot["Plot Attention (if enabled)"]
    AttPlot --> EpochSched{Epoch-level<br/>scheduler?}
    
    EpochSched -->|Yes| EpochSchedStep["scheduler.step(valid_loss)"]
    EpochSched -->|No| SaveCkpt
    EpochSchedStep --> SaveCkpt["Save checkpoint.pth<br/>(every epoch)"]
    
    SaveCkpt --> BestModel{Is best model<br/>by criterion?}
    BestModel -->|Yes| SaveBest["Save as best model<br/>(e.g., valid.loss.best.pth)"]
    BestModel -->|No| KeepNBest
    SaveBest --> KeepNBest["Keep N-best models<br/>(keep_nbest_models)"]
    
    KeepNBest --> EarlyStop{Early stopping<br/>criterion met?}
    EarlyStop -->|Yes| Average["Average N-best models<br/>(average_nbest_models)"]
    EarlyStop -->|No| NextEpoch
    
    Average --> End["Training Complete"]
    NextEpoch["reporter.log_message()"] --> EpochLoop
```

**Key Training Features**

### Distributed Training Support

- **DistributedDataParallel (DDP)**: Standard PyTorch multi-GPU training
  - Set via `--ngpu` and `--distributed` flags
  - Automatic process group initialization with `dist_init_method`
  - Configurable communication hooks (fp16/bf16 compression)
- **ShardedDataParallel**: Memory-efficient training via fairscale
  - Enabled with `--sharded_ddp true`
  - Optimizer states sharded across GPUs
- **DataParallel**: Fallback for single-node multi-GPU

### Optimization Features

- **Gradient Accumulation**: Accumulate over `accum_grad` steps for larger effective batch size
- **Gradient Clipping**: Clip by norm (L2) or value with `grad_clip` and `grad_clip_type`
- **Gradient Noise**: Add noise to gradients with `grad_noise` for regularization
- **AMP (Automatic Mixed Precision)**: Train with fp16/bf16 with `use_amp`
- **Multiple Optimizers**: Support for multiple optimizers (e.g., GAN training)

### Checkpointing and Model Selection

- **Checkpoint Saving**: Save every epoch + best models based on criteria
- **Resume Training**: Automatic resumption from `checkpoint.pth` if it exists
- **N-best Averaging**: Average top N models by validation metric
- **Multiple Criteria**: Track multiple metrics (loss, acc, CER, WER, etc.)
- **Early Stopping**: Stop training if no improvement for `patience` epochs

### Learning Rate Scheduling

Supported schedulers:
- `NoamLR`: Transformer-style warmup + decay
- `WarmupLR`: Linear warmup
- `ReduceLROnPlateau`: Reduce on validation metric plateau
- `CosineAnnealingLR`, `ExponentialLR`, `StepLR`, etc.

Scheduler types:
- **Batch-level** (`AbsBatchStepScheduler`): Update every batch
- **Epoch-level** (`AbsEpochStepScheduler`): Update every epoch
- **Validation-based** (`AbsValEpochStepScheduler`): Update based on validation metric

Sources: [espnet2/train/trainer.py:111-546](), [espnet2/train/reporter.py:84-280](), [espnet2/train/distributed_utils.py:1-200]()

## Component Selection with ClassChoices

ESPnet2 uses the `ClassChoices` pattern to enable flexible component selection via configuration. This is a key architectural feature that allows users to easily swap different implementations without changing code.

**ClassChoices Architecture**

```mermaid
classDiagram
    class ClassChoices {
        -name: str
        -classes: Dict[str, type]
        -type_check: type
        -default: Optional[str]
        -optional: bool
        +get_class(key: str)
        +add_arguments(parser)
    }
    
    class AbsTask {
        +class_choices_list: List[ClassChoices]
    }
    
    AbsTask --> ClassChoices : "defines choices"
    
    class ASRTask {
        +class_choices_list = [<br/>  frontend_choices,<br/>  encoder_choices,<br/>  decoder_choices,<br/>  ...]
    }
    
    ASRTask --|> AbsTask
```

**Example: ASR Encoder Selection**

```python
# In espnet2/tasks/asr.py
encoder_choices = ClassChoices(
    "encoder",
    classes=dict(
        conformer=ConformerEncoder,
        transformer=TransformerEncoder,
        rnn=RNNEncoder,
        wav2vec2=FairSeqWav2Vec2Encoder,
        hubert=FairseqHubertEncoder,
        whisper=OpenAIWhisperEncoder,
        e_branchformer=EBranchformerEncoder,
        # ... more encoders
    ),
    type_check=AbsEncoder,
    default="rnn",
)
```

**How It Works**

1. **Registration**: Each task defines `class_choices_list` with available components
2. **CLI Generation**: `ClassChoices.add_arguments()` automatically generates CLI arguments:
   - `--encoder conformer` to select encoder type
   - `--encoder_conf '{...}'` to configure encoder parameters
3. **Type Checking**: Ensures selected class inherits from abstract base (e.g., `AbsEncoder`)
4. **Model Building**: Task's `build_model()` retrieves selected classes and instantiates them

**Benefits**

- **Modularity**: Easy to add new implementations
- **Configuration-Driven**: Switch components without code changes
- **Type Safety**: Enforces interface contracts
- **Documentation**: Self-documenting available choices

Sources: [espnet2/train/class_choices.py:1-150](), [espnet2/tasks/asr.py:96-206]()

## Inference System

ESPnet2 provides task-specific inference modules that load trained models and perform inference.

**ASR Inference Architecture**

```mermaid
flowchart TD
    subgraph "Speech2Text Class"
        Init["__init__()<br/>(load model, LM, tokenizer)"]
        Call["__call__(speech)<br/>(perform inference)"]
    end
    
    Init --> LoadASR["Load ASR Model<br/>(ASRTask.build_model_from_file)"]
    LoadASR --> LoadLM["Load LM (optional)<br/>(LMTask.build_model_from_file)"]
    LoadLM --> BuildBeamSearch["Build BeamSearch<br/>(combine scorers: CTC, LM, decoder)"]
    BuildBeamSearch --> LoadTokenizer["Load Tokenizer<br/>(build_tokenizer)"]
    
    Call --> Preprocess["Preprocess Speech<br/>(to device, padding)"]
    Preprocess --> Encode["model.encode(speech)<br/>→ encoder_out"]
    Encode --> BeamSearch["beam_search(encoder_out)<br/>→ nbest_hyps"]
    BeamSearch --> Detokenize["Convert tokens to text<br/>(tokenizer.tokens2text)"]
    Detokenize --> Return["Return List[(text, tokens, token_ids, hyp)]"]
    
    subgraph "BeamSearch Scoring"
        CTCScorer["CTCPrefixScorer"]
        LMScorer["LM Scorer"]
        DecoderScorer["Decoder Scorer"]
        LengthBonus["LengthBonus"]
        
        CTCScorer --> CombineScores["Weighted Sum<br/>Σ weight_i × score_i"]
        LMScorer --> CombineScores
        DecoderScorer --> CombineScores
        LengthBonus --> CombineScores
    end
    
    BeamSearch --> CTCScorer
    BeamSearch --> LMScorer
    BeamSearch --> DecoderScorer
    BeamSearch --> LengthBonus
```

**Key Inference Classes**

- **Speech2Text** ([espnet2/bin/asr_inference.py:75-450]()): Main ASR inference class
  - Loads model, LM, tokenizer from checkpoint
  - Supports batch processing
  - Quantization support for faster inference
  - Streaming inference support

- **Text2Speech** ([espnet2/bin/tts_inference.py]()): TTS inference class
  - Loads acoustic model and vocoder
  - Generates mel-spectrogram from text
  - Converts mel-spectrogram to waveform

- **SeparateSpeech** ([espnet2/bin/enh_inference.py]()): Speech enhancement/separation inference
  - Loads enhancement model
  - Separates mixed speech into individual sources
  - Supports various output formats

Sources: [espnet2/bin/asr_inference.py:75-597](), [espnet2/bin/tts_inference.py:1-300](), [espnet2/bin/enh_inference.py:1-400]()

## Integration with Recipe System

ESPnet2 recipes tie all these components together through shell scripts that orchestrate the complete training and inference pipeline.

**Recipe Architecture**

```mermaid
flowchart TD
    Start(["run.sh<br/>(e.g., asr.sh, tts.sh)"])
    
    Start --> Stage1["Stage 1: Data Preparation<br/>(local/data.sh)"]
    Stage1 --> DataOutput["Output: data/\{train,valid,test\}/<br/>(wav.scp, text, utt2spk, etc.)"]
    
    DataOutput --> Stage2["Stage 2: Format Audio<br/>(scripts/audio/format_wav_scp.sh)"]
    Stage2 --> DumpDir["Output: dump/raw/"]
    
    DumpDir --> Stage3["Stage 3: Token List<br/>(espnet2/bin/tokenize_text.py)"]
    Stage3 --> TokenList["Output: data/token_list/tokens.txt"]
    
    TokenList --> Stage4["Stage 4: LM Training (optional)<br/>(espnet2/bin/lm_train.py)"]
    Stage4 --> LMModel["Output: exp/lm_*/valid.loss.best.pth"]
    
    LMModel --> Stage5["Stage 5: Collect Stats<br/>(espnet2/bin/*_train.py --collect_stats true)"]
    Stage5 --> StatsDir["Output: exp/*_stats_*/"]
    
    StatsDir --> Stage6["Stage 6: Model Training<br/>(espnet2/bin/*_train.py)"]
    
    subgraph "Training Stage Details"
        TrainScript["espnet2/bin/*_train.py"]
        TaskClass["ASRTask.main()"]
        BuildModel["task.build_model()"]
        BuildIter["task.build_iterator_factory()"]
        TrainRun["Trainer.run()"]
        
        TrainScript --> TaskClass
        TaskClass --> BuildModel
        TaskClass --> BuildIter
        BuildModel --> TrainRun
        BuildIter --> TrainRun
    end
    
    Stage6 --> TrainScript
    TrainRun --> ModelOutput["Output: exp/*_*/\{valid.loss.best.pth,<br/>config.yaml, etc.\}"]
    
    ModelOutput --> Stage7["Stage 7: Model Averaging<br/>(scripts/utils/average_checkpoints.py)"]
    Stage7 --> AvgModel["Output: exp/*_*/*.ave.pth"]
    
    AvgModel --> Stage8["Stage 8: Inference<br/>(espnet2/bin/*_inference.py)"]
    
    subgraph "Inference Stage Details"
        InferScript["espnet2/bin/*_inference.py"]
        LoadModel["Task.build_model_from_file()"]
        InferLoop["For each utterance:<br/>  results = inference_class(audio)"]
        
        InferScript --> LoadModel
        LoadModel --> InferLoop
    end
    
    Stage8 --> InferScript
    InferLoop --> InferOutput["Output: exp/*/decode_*/1best_recog/"]
    
    InferOutput --> Stage9["Stage 9: Scoring<br/>(local/score.sh)"]
    Stage9 --> Results["Output: RESULTS.md<br/>(WER, CER, etc.)"]
```

**Key Recipe Components**

### Configuration Files

- **Training Config** (`conf/train_*.yaml`): Model architecture, training hyperparameters
  - Specifies component choices (encoder, decoder, etc.)
  - Sets training options (max_epoch, batch_size, etc.)
  - Defines optimizer and scheduler settings

- **Inference Config** (`conf/decode_*.yaml`): Decoding parameters
  - Beam search settings (beam_size, lm_weight, etc.)
  - Batch processing options
  - Output formats

### Training Entry Points

All training scripts follow the same pattern:
- `espnet2/bin/asr_train.py` → calls `ASRTask.main()`
- `espnet2/bin/tts_train.py` → calls `TTSTask.main()`
- `espnet2/bin/enh_train.py` → calls `EnhancementTask.main()`

The `main()` method:
1. Parses arguments (CLI + YAML config)
2. Builds model, preprocessor, datasets
3. Creates iterators and trainer
4. Calls `Trainer.run()` to start training

### Stage-Based Execution

Recipes use `--stage` and `--stop_stage` to control execution:
```bash
# Run only data preparation
./asr.sh --stage 1 --stop_stage 2

# Resume training from stage 6
./asr.sh --stage 6 --skip_data_prep true
```

This allows:
- Resuming from any point
- Debugging individual stages
- Parallel execution of independent stages

Sources: [egs2/TEMPLATE/asr1/asr.sh:1-100](), [egs2/TEMPLATE/tts1/tts.sh:1-100](), [egs2/TEMPLATE/enh1/enh.sh:1-100]()

## Conclusion

ESPnet2 implements a flexible, modular architecture centered around the concept of tasks. The key components are:

1. **Tasks** (`AbsTask` and its implementations): Define the speech processing problem and build required components
2. **Models** (`AbsESPnetModel` and its implementations): Implement specific speech processing pipelines
3. **Preprocessors**: Handle data loading and preprocessing
4. **Trainer**: Manages the training loop and related functionality
5. **Inference Modules**: Perform inference with trained models

This architecture provides a unified framework for various speech processing tasks while allowing task-specific customizations.

---

