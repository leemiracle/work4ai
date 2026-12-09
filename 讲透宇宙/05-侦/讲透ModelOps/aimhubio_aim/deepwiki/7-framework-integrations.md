<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 7 Framework Integrations · fetched 2026-11-28 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/fastai.py](aim/fastai.py)
- [aim/keras.py](aim/keras.py)
- [aim/mxnet.py](aim/mxnet.py)
- [aim/pytorch_lightning.py](aim/pytorch_lightning.py)
- [aim/sdk/adapters/__init__.py](aim/sdk/adapters/__init__.py)
- [aim/sdk/adapters/fastai.py](aim/sdk/adapters/fastai.py)
- [aim/sdk/adapters/hugging_face.py](aim/sdk/adapters/hugging_face.py)
- [aim/sdk/adapters/keras.py](aim/sdk/adapters/keras.py)
- [aim/sdk/adapters/keras_mixins.py](aim/sdk/adapters/keras_mixins.py)
- [aim/sdk/adapters/lightgbm.py](aim/sdk/adapters/lightgbm.py)
- [aim/sdk/adapters/mxnet.py](aim/sdk/adapters/mxnet.py)
- [aim/sdk/adapters/pytorch_ignite.py](aim/sdk/adapters/pytorch_ignite.py)
- [aim/sdk/adapters/pytorch_lightning.py](aim/sdk/adapters/pytorch_lightning.py)
- [aim/sdk/adapters/tensorflow.py](aim/sdk/adapters/tensorflow.py)
- [aim/sdk/adapters/xgboost.py](aim/sdk/adapters/xgboost.py)
- [aim/sdk/objects/artifact.py](aim/sdk/objects/artifact.py)
- [aim/storage/artifacts/__init__.py](aim/storage/artifacts/__init__.py)
- [aim/storage/artifacts/artifact_registry.py](aim/storage/artifacts/artifact_registry.py)
- [aim/storage/artifacts/filesystem_storage.py](aim/storage/artifacts/filesystem_storage.py)
- [aim/storage/artifacts/s3_storage.py](aim/storage/artifacts/s3_storage.py)
- [aim/tensorflow.py](aim/tensorflow.py)
- [examples/keras_track.py](examples/keras_track.py)
- [examples/mxnet_track.py](examples/mxnet_track.py)
- [examples/pytorch_lightning_track.py](examples/pytorch_lightning_track.py)
- [examples/tensorflow_keras_track.py](examples/tensorflow_keras_track.py)

</details>



## Overview

Aim provides adapter classes for a range of ML frameworks. These adapters wrap Aim's `Run` class and hook into framework-specific training lifecycle events to automatically track metrics, hyperparameters, and system resources. All adapters live under `aim/sdk/adapters/` and are re-exported from top-level `aim.*` modules for convenience.

For detailed documentation on each adapter's hooks and behavior, see page 7.1 (Adapter Pattern). For information about artifact storage backends, see page 7.2 (Artifact Storage).

## Integration Architecture

**Adapter files in `aim/sdk/adapters/` and their relationship to `aim/sdk/run.py`**

```mermaid
flowchart TD
    subgraph adapters["aim/sdk/adapters/"]
        PTL["pytorch_lightning.py\nAimLogger"]
        HF["hugging_face.py\nAimCallback"]
        TFK["tensorflow.py\nAimCallback"]
        K["keras.py\nAimCallback"]
        XI["pytorch_ignite.py\nAimLogger"]
        XGB["xgboost.py\nAimCallback"]
        LGB["lightgbm.py\nAimCallback"]
        FAI["fastai.py\nAimCallback"]
        MX["mxnet.py\nAimLoggingHandler"]
    end

    subgraph core["aim SDK Core"]
        Run["aim/sdk/run.py\nRun"]
        Storage["aim/storage/\nRocksDB + SQLite"]
    end

    PTL --> |"track()/set()"| Run
    HF --> |"track()/set()"| Run
    TFK --> |"track()/set()"| Run
    K --> |"track()/set()"| Run
    XI --> |"track()/set()"| Run
    XGB --> |"track()/set()"| Run
    LGB --> |"track()/set()"| Run
    FAI --> |"track()/set()"| Run
    MX --> |"track()/set()"| Run
    Run --> Storage
```

Sources: [aim/sdk/adapters/pytorch_lightning.py](), [aim/sdk/adapters/hugging_face.py](), [aim/sdk/adapters/keras.py](), [aim/sdk/adapters/tensorflow.py](), [aim/sdk/adapters/pytorch_ignite.py](), [aim/sdk/adapters/xgboost.py](), [aim/sdk/adapters/lightgbm.py](), [aim/sdk/adapters/fastai.py](), [aim/sdk/adapters/mxnet.py]()

## Naming Pattern

Aim adapters use three class names depending on how the framework expects the integration to behave:

| Class Name | Usage | Frameworks |
|---|---|---|
| `AimCallback` | Implements a framework `Callback` interface | Hugging Face, Keras, TF Keras, XGBoost, LightGBM, fastai |
| `AimLogger` | Implements a framework `Logger` interface | PyTorch Lightning, PyTorch Ignite |
| `AimLoggingHandler` | Implements a framework event handler interface | MXNet Gluon |

Each adapter exposes an `experiment` property that returns the underlying `Run` instance. The `Run` is typically created lazily on first access or on the first relevant lifecycle hook. Adapters also maintain `_run_hash` to support resuming an existing run.

Sources: [aim/sdk/adapters/pytorch_lightning.py:46-149](), [aim/sdk/adapters/hugging_face.py:22-45](), [aim/sdk/adapters/keras.py:16-58](), [aim/sdk/adapters/tensorflow.py:17-59](), [aim/sdk/adapters/pytorch_ignite.py:27-88](), [aim/sdk/adapters/xgboost.py:15-57](), [aim/sdk/adapters/lightgbm.py:15-66](), [aim/sdk/adapters/fastai.py:20-62](), [aim/sdk/adapters/mxnet.py:21-196]()

## Common Constructor Parameters

Every adapter accepts the same core set of constructor parameters, which map directly to parameters of the underlying `Run` constructor in `aim/sdk/run.py`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `repo` | `str \| None` | `None` | Path to the Aim repository. Uses the current directory if `None`. |
| `experiment` | `str \| None` | `None` | Experiment name to assign to the run. |
| `system_tracking_interval` | `int \| None` | `DEFAULT_SYSTEM_TRACKING_INT` | Interval in seconds for logging system metrics (CPU, RAM, GPU). `None` disables system tracking. |
| `log_system_params` | `bool` | `True` | Whether to log system parameters (OS, Python version, etc.) at run start. |
| `capture_terminal_logs` | `bool` | `True` | Whether to capture and track terminal (stdout/stderr) output. |

`DEFAULT_SYSTEM_TRACKING_INT` is defined in `aim/ext/resource/configs.py`.

Sources: [aim/sdk/adapters/hugging_face.py:23-35](), [aim/sdk/adapters/pytorch_lightning.py:47-61](), [aim/sdk/adapters/xgboost.py:16-30](), [aim/sdk/adapters/keras.py:17-30](), [aim/sdk/adapters/tensorflow.py:18-30](), [aim/sdk/adapters/lightgbm.py:22-35](), [aim/sdk/adapters/fastai.py:22-34](), [aim/sdk/adapters/mxnet.py:39-50](), [aim/sdk/adapters/pytorch_ignite.py:43-53]()

## Supported Frameworks

**Top-level alias modules and the adapter files they re-export**

```mermaid
flowchart LR
    subgraph aliases["aim/ top-level aliases"]
        A1["aim/pytorch_lightning.py"]
        A2["aim/keras.py"]
        A3["aim/tensorflow.py"]
        A4["aim/fastai.py"]
        A5["aim/mxnet.py"]
    end
    subgraph adapters["aim/sdk/adapters/"]
        B1["pytorch_lightning.py\nAimLogger"]
        B2["keras.py\nAimCallback\nAimTracker"]
        B3["tensorflow.py\nAimCallback\nAimTracker"]
        B4["fastai.py\nAimCallback"]
        B5["mxnet.py\nAimLoggingHandler"]
        B6["hugging_face.py\nAimCallback"]
        B7["xgboost.py\nAimCallback"]
        B8["lightgbm.py\nAimCallback"]
        B9["pytorch_ignite.py\nAimLogger\nOutputHandler\nOptimizerParamsHandler"]
    end
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
```

Sources: [aim/pytorch_lightning.py](), [aim/keras.py](), [aim/tensorflow.py](), [aim/fastai.py](), [aim/mxnet.py]()

| Framework | Adapter Class | Import | Source File |
|---|---|---|---|
| PyTorch Lightning | `AimLogger` | `aim.pytorch_lightning` | `aim/sdk/adapters/pytorch_lightning.py` |
| Hugging Face Transformers | `AimCallback` | `aim.hugging_face` | `aim/sdk/adapters/hugging_face.py` |
| Keras (standalone) | `AimCallback` | `aim.keras` | `aim/sdk/adapters/keras.py` |
| TensorFlow Keras | `AimCallback` | `aim.tensorflow` | `aim/sdk/adapters/tensorflow.py` |
| PyTorch Ignite | `AimLogger` | `aim.pytorch_ignite` | `aim/sdk/adapters/pytorch_ignite.py` |
| XGBoost | `AimCallback` | `aim.xgboost` | `aim/sdk/adapters/xgboost.py` |
| LightGBM | `AimCallback` | `aim.lightgbm` | `aim/sdk/adapters/lightgbm.py` |
| fastai | `AimCallback` | `aim.fastai` | `aim/sdk/adapters/fastai.py` |
| MXNet Gluon | `AimLoggingHandler` | `aim.mxnet` | `aim/sdk/adapters/mxnet.py` |

## Framework-Specific Notes

### PyTorch Lightning

`AimLogger` [aim/sdk/adapters/pytorch_lightning.py:46-221]() implements Lightning's `Logger` interface. It supports distributed training through `@rank_zero_experiment` and `@rank_zero_only` decorators, ensuring only the rank-0 process logs.

Metric names are parsed by `parse_context()` [aim/sdk/adapters/pytorch_lightning.py:179-196]() using configurable `context_prefixes` and `context_postfixes` dicts. By default, metric names starting with `train_`, `val_`, or `test_` are stripped of their prefix and recorded with a `subset` context key. The deprecated `train_metric_prefix`, `val_metric_prefix`, `test_metric_prefix` constructor arguments perform the same function.

- `log_hyperparams()` stores hyperparameters under the `hparams` key on the run.
- `log_metrics()` calls `run.track()` with parsed name and context.
- An existing run can be resumed by passing `run_hash` to the constructor.

**`AimLogger` call flow**

```mermaid
flowchart LR
    PLTrainer["pl.Trainer(logger=AimLogger)"]
    PLTrainer --> |"log_hyperparams(params)"| logHP["log_hyperparams()\nrun.set(('hparams', key), value)"]
    PLTrainer --> |"log_metrics(metrics, step)"| logM["log_metrics()\nparse_context(k)"]
    logM --> |"run.track(v, name, step, epoch, context)"| Run["aim/sdk/run.py\nRun"]
```

Sources: [aim/sdk/adapters/pytorch_lightning.py:46-221](), [examples/pytorch_lightning_track.py]()

### Hugging Face Transformers

`AimCallback` [aim/sdk/adapters/hugging_face.py:22-155]() implements `transformers.trainer_callback.TrainerCallback`.

| Hook | Action |
|---|---|
| `on_init_end` | Initializes the Aim run |
| `on_train_begin` | Records training arguments under `hparams` and model config under `model` |
| `on_log` | Strips `train_`/`eval_`/`test_` prefixes, assigns `subset` context, calls `run.track()` |
| `on_train_end` | Calls `close()` |

Only the world-process-zero rank logs; others return early via `state.is_world_process_zero` check. Non-numeric log values are skipped with a warning (see `_log_value_warned` flag).

Sources: [aim/sdk/adapters/hugging_face.py:22-155]()

### Keras / TF Keras

Both `aim/sdk/adapters/keras.py` and `aim/sdk/adapters/tensorflow.py` define an `AimCallback` that multiple-inherits from `TrackerKerasCallbackMetricsEpochEndMixin` and the framework's native `Callback` class.

**Keras adapter inheritance**

```mermaid
classDiagram
    class TrackerKerasCallbackMetricsEpochEndMixin {
        +on_epoch_end(epoch, logs)
        +_log_epoch_metrics(epoch, logs)
        +_get_learning_rate()
    }
    class NativeCallback["keras.callbacks.Callback\nor tf.keras.callbacks.Callback"]
    class AimCallback {
        -_run: Run
        -_run_hash: str
        +experiment: Run
        +close()
    }
    AimCallback --|> TrackerKerasCallbackMetricsEpochEndMixin
    AimCallback --|> NativeCallback
```

The mixin's `_log_epoch_metrics()` [aim/sdk/adapters/keras_mixins.py:13-29]() separates the `logs` dict: keys starting with `val_` go to `subset=val`, all others to `subset=train`. It also tracks the learning rate via `_get_learning_rate()`.

Unlike most adapters, Keras adapters create the `Run` at construction time, not lazily. `AimTracker` is a backward-compatible alias for `AimCallback` in both modules.

Sources: [aim/sdk/adapters/keras.py](), [aim/sdk/adapters/tensorflow.py](), [aim/sdk/adapters/keras_mixins.py]()

### XGBoost

`AimCallback` [aim/sdk/adapters/xgboost.py:15-93]() implements `xgboost.callback.TrainingCallback`.

| Hook | Action |
|---|---|
| `before_training` | Calls `setup()` to create the run |
| `after_iteration` | Iterates `evals_log`; tracks score with `context={'stdv': False}` and optionally stdv with `context={'stdv': True}` |
| `after_training` | Calls `close()` |

Sources: [aim/sdk/adapters/xgboost.py:15-93]()

### LightGBM

`AimCallback` [aim/sdk/adapters/lightgbm.py:15-103]() is a callable (not inheriting from LightGBM's callback base). LightGBM calls it with a `CallbackEnv` at each iteration. It reads `env.evaluation_result_list` and calls `run.track()` with a `data_name` context key for each item.

Sources: [aim/sdk/adapters/lightgbm.py:15-103]()

### PyTorch Ignite

`AimLogger` [aim/sdk/adapters/pytorch_ignite.py:27-138]() extends Ignite's `BaseLogger`. Two additional handler classes are provided:

- `OutputHandler` [aim/sdk/adapters/pytorch_ignite.py:147-196](): logs engine output metrics and state attributes per event.
- `OptimizerParamsHandler` [aim/sdk/adapters/pytorch_ignite.py:199-223](): logs optimizer parameter group values (e.g., learning rate) per event.

Sources: [aim/sdk/adapters/pytorch_ignite.py]()

### fastai

`AimCallback` [aim/sdk/adapters/fastai.py:20-148]() extends fastai's `Callback`. `before_fit` calls `gather_args()` to collect learner and dataloader configuration and logs it as hyperparameters. `after_batch` tracks batch loss and optimizer hyperparameters. `after_epoch` tracks epoch-level metrics.

Sources: [aim/sdk/adapters/fastai.py]()

### MXNet Gluon

`AimLoggingHandler` [aim/sdk/adapters/mxnet.py:21-200]() extends multiple Gluon `Estimator` event handler interfaces: `TrainBegin`, `TrainEnd`, `EpochBegin`, `EpochEnd`, `BatchBegin`, `BatchEnd`. It logs training parameters at `train_begin` and tracks metrics at `epoch_end` or at `batch_end` depending on the `log_interval` constructor argument.

Sources: [aim/sdk/adapters/mxnet.py:21-200]()

## Distributed Training Support

Several adapters guard against duplicate logging in multi-process training:

- PyTorch Lightning decorates `log_hyperparams` and `log_metrics` with `@rank_zero_only` and the `experiment` property with `@rank_zero_experiment` [aim/sdk/adapters/pytorch_lightning.py:127-178](). These decorators are imported from `lightning.pytorch.utilities` or `pytorch_lightning.utilities` depending on which package is installed.
- Hugging Face `AimCallback` checks `state.is_world_process_zero` at the top of each hook [aim/sdk/adapters/hugging_face.py:46-95]().

For multi-host scenarios, any adapter can point to a remote Aim server by setting `repo` to a remote URI (e.g., `aim://host:port`). See page 9 (Remote Tracking) for details.

Sources: [aim/sdk/adapters/pytorch_lightning.py:127-178](), [aim/sdk/adapters/hugging_face.py:46-95]()

## Extending Framework Integrations

All adapters expose an `experiment` property that returns the underlying `Run` instance. This allows custom tracking beyond what the adapter hooks provide — such as logging images, audio, or text — by calling `run.track()`, `run.set()`, or `run.log_artifact()` directly on the object returned by `adapter.experiment`.

Custom adapters can subclass existing ones and override specific lifecycle hooks to add or modify tracking behavior. See page 7.1 (Adapter Pattern) for full details on each adapter's hook methods.

Sources: [aim/sdk/adapters/pytorch_lightning.py:126-149](), [aim/sdk/adapters/hugging_face.py:40-45](), [aim/sdk/adapters/xgboost.py:34-38]()

## Artifact Storage

Aim supports storing artifacts (files, models, etc.) in various backends through its storage system:

```mermaid
flowchart LR
    Run --> |"Creates"| Artifact["Artifact Object"]
    Artifact --> |"upload()"| StorageRegistry["Storage Registry"]
    StorageRegistry --> FSStorage["Filesystem Storage"]
    StorageRegistry --> S3Storage["S3 Storage"]
    
    subgraph "Storage Types" 
        FSStorage
        S3Storage
    end
```

Sources: [aim/storage/artifacts/artifact_registry.py](), [aim/storage/artifacts/s3_storage.py](), [aim/storage/artifacts/filesystem_storage.py]()

Framework adapters can leverage this storage capability to save model checkpoints, outputs, or other large artifacts. The system supports:

1. Local filesystem storage (`file://` scheme)
2. Amazon S3 compatible storage (`s3://` scheme)

## Best Practices

When using Aim's framework integrations:

1. **Context Organization**: Use contexts to organize metrics by training phase (train/val/test)
2. **Run Naming**: Set meaningful experiment and run names for better organization
3. **Custom Tracking**: Use the `experiment` property for custom tracking needs
4. **Resource Monitoring**: Enable system tracking for resource usage monitoring
5. **Cleanup**: Ensure runs are properly closed after training

For framework-specific guidance, refer to the [Integration Guides](#7.1).

Sources: [docs/source/using/integration_guides.md](), [docs/source/quick_start/integrations.md]()

---

