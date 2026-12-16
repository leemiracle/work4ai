<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/smart-turn · page 3 Training Pipeline · fetched 2026-11-25 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logger.py](logger.py)
- [train.py](train.py)

</details>



This document describes the comprehensive training pipeline for the Smart Turn v3 model. The pipeline implements Quantization Aware Training (QAT) on a Whisper Tiny backbone with a custom linear classifier for turn detection in conversational speech. For information about the model architecture itself, see [Model Architecture](#2), and for details on using the trained model for inference, see [Inference Systems](#4).

The training pipeline runs exclusively on Modal cloud infrastructure with experiment tracking through Weights & Biases, and produces both PyTorch and ONNX quantized models for deployment.

## Pipeline Overview

Smart Turn v3 Training Pipeline Architecture:

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        HF_TRAIN["smart-turn-data-v3-train"] --> LOAD_TRAIN["load_dataset_at()"]
        HF_TEST["smart-turn-data-v3-test"] --> LOAD_TEST["load_dataset_at()"]
        LOAD_TRAIN --> SPLIT["train_test_split()"]
        SPLIT --> TRAIN_DS["OnDemandWhisperDataset"]
        SPLIT --> EVAL_DS["OnDemandWhisperDataset"]
        LOAD_TEST --> TEST_DS["Test Datasets"]
    end
    
    subgraph "Model Architecture"
        WHISPER["openai/whisper-tiny"] --> SMART_TURN["SmartTurnV3Model"]
        SMART_TURN --> ENCODER["WhisperEncoder"]
        SMART_TURN --> POOL_ATT["pool_attention"]
        SMART_TURN --> CLASSIFIER["classifier"]
    end
    
    subgraph "Training Process"
        TRAIN_DS --> QAT_TRAINER["QuantizationAwareTrainer"]
        EVAL_DS --> QAT_TRAINER
        SMART_TURN --> QAT_TRAINER
        QAT_TRAINER --> QAT_PREP["_prepare_model_for_qat()"]
        QAT_TRAINER --> TRAIN_LOOP["training_step()"]
        EXT_EVAL["ExternalEvaluationCallback"] --> QAT_TRAINER
        TEST_DS --> EXT_EVAL
    end
    
    subgraph "Export Pipeline"
        QAT_TRAINER --> PYTORCH_MODEL["quantized_model.pth"]
        QAT_TRAINER --> ONNX_FP32["export_to_onnx_fp32()"]
        ONNX_FP32 --> CALIB_DS["CalibrationDataset"]
        CALIB_DS --> ONNX_INT8["quantize_onnx_model()"]
        ONNX_INT8 --> FINAL_ONNX["smart-turn-v3.0.onnx"]
    end
    
    subgraph "Infrastructure"
        MODAL["Modal Cloud L4 GPU"]
        WANDB["Weights & Biases"]
        VOLUME["Modal Volume /data"]
    end
    
    MODAL --> QAT_TRAINER
    QAT_TRAINER --> WANDB
    VOLUME --> LOAD_TRAIN
    VOLUME --> LOAD_TEST
    PYTORCH_MODEL --> VOLUME
    FINAL_ONNX --> VOLUME
```

Sources: [train.py:789-941](), [train.py:435-484](), [train.py:77-151]()

## Configuration Parameters

The Smart Turn v3 training pipeline is configured through the `CONFIG` dictionary that controls model architecture, training hyperparameters, and quantization settings:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_name` | Whisper backbone model | `openai/whisper-tiny` |
| `datasets_training` | Training dataset paths | `["/data/datasets/smart-turn-data-v3-train"]` |
| `datasets_test` | Test dataset paths | `["/data/datasets/smart-turn-data-v3-test"]` |
| `learning_rate` | Learning rate for optimizer | `5e-5` |
| `num_epochs` | Number of training epochs (overfitting beyond 4) | `4` |
| `train_batch_size` | Training batch size | `384` |
| `eval_batch_size` | Evaluation batch size | `128` |
| `warmup_ratio` | Learning rate warmup ratio | `0.2` |
| `weight_decay` | Weight decay for regularization | `0.01` |
| `qat_start_epoch` | Epoch to start quantization aware training | `1` |
| `quantization_backend` | Quantization backend | `fbgemm` |
| `onnx_opset_version` | ONNX export opset version | `20` |
| `calibration_dataset_size` | Samples for quantization calibration | `256` |

Sources: [train.py:53-75]()

## Dataset Management

The Smart Turn v3 pipeline uses `prepare_datasets_ondemand()` to load and process datasets with lazy audio preprocessing through `OnDemandWhisperDataset`:

```mermaid
flowchart TD
    subgraph "Dataset Loading"
        TRAIN_PATHS["/data/datasets/smart-turn-data-v3-train"] --> LOAD_TRAIN["load_dataset_at()"]
        TEST_PATHS["/data/datasets/smart-turn-data-v3-test"] --> LOAD_TEST["load_dataset_at()"]
    end
    
    subgraph "Training Split"
        LOAD_TRAIN --> SPLIT["train_test_split(test_size=0.1)"]
        SPLIT --> TRAIN_90["training_splits (90%)"]
        SPLIT --> EVAL_10["eval_splits (10%)"]
        TRAIN_90 --> MERGE_TRAIN["concatenate_datasets()"]
        EVAL_10 --> MERGE_EVAL["concatenate_datasets()"]
    end
    
    subgraph "Dataset Wrapping"
        MERGE_TRAIN --> WRAP_TRAIN["OnDemandWhisperDataset"]
        MERGE_EVAL --> WRAP_EVAL["OnDemandWhisperDataset"]
        LOAD_TEST --> WRAP_TEST["OnDemandWhisperDataset"]
        WHISPER_FE["WhisperFeatureExtractor"] --> WRAP_TRAIN
        WHISPER_FE --> WRAP_EVAL
        WHISPER_FE --> WRAP_TEST
    end
    
    subgraph "Audio Processing"
        WRAP_TRAIN --> TRUNCATE["truncate_audio_to_last_n_seconds(8)"]
        TRUNCATE --> FEATURE_EXTRACT["feature_extractor()"]
        FEATURE_EXTRACT --> INPUT_FEATURES["input_features (1,80,800)"]
        ENDPOINT_BOOL["endpoint_bool"] --> LABELS["labels (0|1)"]
    end
    
    subgraph "Data Collation"
        INPUT_FEATURES --> COLLATOR["WhisperDataCollator"]
        LABELS --> COLLATOR
        COLLATOR --> BATCH["Batched Training Data"]
    end
```

The `OnDemandWhisperDataset` processes audio on-demand during training, converting raw audio arrays to Whisper log-mel spectrogram features with 8-second truncation. Each sample includes language and filler metadata for evaluation callbacks.

Sources: [train.py:435-484](), [train.py:378-412](), [train.py:414-432](), [train.py:371-375]()

## Model Architecture and Initialization

The `SmartTurnV3Model` extends `WhisperPreTrainedModel` with a custom classification head and attention pooling mechanism:

```mermaid
flowchart TD
    subgraph "SmartTurnV3Model Architecture"
        WHISPER_CONFIG["WhisperConfig"] --> ENCODER["WhisperEncoder"]
        ENCODER --> HIDDEN_STATES["last_hidden_state (batch, seq, 384)"]
        
        HIDDEN_STATES --> POOL_ATT["pool_attention"]
        POOL_ATT --> LINEAR1["Linear(384 -> 256)"]
        LINEAR1 --> TANH["Tanh()"]
        TANH --> LINEAR2["Linear(256 -> 1)"]
        LINEAR2 --> ATT_WEIGHTS["attention_weights"]
        
        HIDDEN_STATES --> WEIGHTED_SUM["torch.sum(hidden * attention)"]
        ATT_WEIGHTS --> WEIGHTED_SUM
        WEIGHTED_SUM --> POOLED["pooled (batch, 384)"]
        
        POOLED --> CLASSIFIER["classifier"]
        CLASSIFIER --> CLASS_LINEAR1["Linear(384 -> 256)"]
        CLASS_LINEAR1 --> LAYERNORM["LayerNorm(256)"]
        LAYERNORM --> GELU1["GELU()"]
        GELU1 --> DROPOUT["Dropout(0.1)"]
        DROPOUT --> CLASS_LINEAR2["Linear(256 -> 64)"]
        CLASS_LINEAR2 --> GELU2["GELU()"]
        GELU2 --> CLASS_LINEAR3["Linear(64 -> 1)"]
        CLASS_LINEAR3 --> LOGITS["logits"]
        LOGITS --> SIGMOID["torch.sigmoid()"]
        SIGMOID --> PROBS["probabilities"]
    end
    
    subgraph "Loss Computation"
        PROBS --> BCE["BCEWithLogitsLoss"]
        LABELS["labels (0|1)"] --> POS_WEIGHT["dynamic pos_weight"]
        POS_WEIGHT --> BCE
        BCE --> LOSS["loss"]
    end
```

The model uses attention pooling to aggregate sequence representations and dynamic positive class weighting based on batch statistics to handle class imbalance.

Sources: [train.py:77-151]()

## Quantization Aware Training (QAT)

The `QuantizationAwareTrainer` extends HuggingFace's `Trainer` to implement quantization aware training, which prepares the model for efficient INT8 deployment:

```mermaid
flowchart TD
    subgraph "QAT Preparation Flow"
        TRAINING_STEP["training_step()"] --> QAT_CHECK["epoch >= qat_start_epoch?"]
        QAT_CHECK -->|Yes| PREPARE_QAT["_prepare_model_for_qat()"]
        QAT_CHECK -->|No| NORMAL_TRAINING["Regular Training"]
        
        PREPARE_QAT --> SET_BACKEND["torch.backends.quantized.engine = 'fbgemm'"]
        SET_BACKEND --> GET_QCONFIG["torch.quantization.get_default_qat_qconfig()"]
        GET_QCONFIG --> APPLY_QCONFIG["model.qconfig = qconfig"]
        
        APPLY_QCONFIG --> EXCLUDE_LAYERS["Exclude Embedding & Normalization"]
        EXCLUDE_LAYERS --> EMBEDDING["torch.nn.Embedding.qconfig = None"]
        EXCLUDE_LAYERS --> LAYERNORM["torch.nn.LayerNorm.qconfig = None"]
        
        EMBEDDING --> PREPARE["torch.quantization.prepare_qat()"]
        LAYERNORM --> PREPARE
        PREPARE --> QAT_ENABLED["qat_enabled = True"]
    end
    
    subgraph "Training Types"
        QAT_ENABLED --> FAKE_QUANT["Fake Quantization Training"]
        NORMAL_TRAINING --> REGULAR["FP32 Training"]
        FAKE_QUANT --> QUANT_NODES["Quantization Observer Nodes"]
        REGULAR --> FP32_NODES["Regular FP32 Operations"]
    end
```

QAT starts at epoch 1 (after initial warm-up) and excludes embedding and normalization layers from quantization to maintain model accuracy.

Sources: [train.py:219-264]()

## Training Process and Callbacks

The training process uses `QuantizationAwareTrainer` with specialized callbacks for comprehensive evaluation and monitoring:

```mermaid
flowchart TD
    subgraph "Training Configuration"
        TRAINING_ARGS["TrainingArguments"] --> OUTPUT_DIR["/data/output/run_name"]
        TRAINING_ARGS --> BATCH_SIZES["train:384, eval:128"]
        TRAINING_ARGS --> EPOCHS["num_epochs: 4"]
        TRAINING_ARGS --> LR_SCHEDULE["cosine scheduler"]
        TRAINING_ARGS --> EVAL_STRATEGY["eval every 500 steps"]
    end
    
    subgraph "Trainer Setup"
        QAT_TRAINER["QuantizationAwareTrainer"] --> TRAIN_DS["OnDemandWhisperDataset"]
        QAT_TRAINER --> EVAL_DS["OnDemandWhisperDataset"]
        QAT_TRAINER --> COMPUTE_METRICS["compute_metrics()"]
        QAT_TRAINER --> DATA_COLLATOR["WhisperDataCollator"]
        QAT_TRAINER --> QAT_CONFIG["qat_config"]
    end
    
    subgraph "Callback System"
        EARLY_STOP["EarlyStoppingCallback(patience=5)"] --> QAT_TRAINER
        PROGRESS_LOG["ProgressLoggerCallback"] --> QAT_TRAINER
        EXT_EVAL["ExternalEvaluationCallback"] --> QAT_TRAINER
        
        EXT_EVAL --> TEST_DATASETS["test_datasets"]
        EXT_EVAL --> LANG_METRICS["Language-specific metrics"]
        EXT_EVAL --> FILLER_METRICS["Midfiller analysis"]
        EXT_EVAL --> WANDB_LOG["wandb.log()"]
    end
    
    subgraph "Metrics Computation"
        PREDICTIONS["trainer.predict()"] --> PROCESS_PRED["process_predictions()"]
        PROCESS_PRED --> PROBS["probs = logits.squeeze()"]
        PROCESS_PRED --> BINARY["preds = (probs > 0.5)"]
        BINARY --> CONFUSION["confusion_matrix()"]
        PROBS --> HIST["wandb.Histogram()"]
    end
```

The `ExternalEvaluationCallback` evaluates on all test datasets at each evaluation step, computing detailed metrics by language and filler types, and logging comprehensive statistics to Weights & Biases.

Sources: [train.py:850-872](), [train.py:541-697](), [train.py:699-717]()

## Evaluation and Metrics

The Smart Turn v3 pipeline implements comprehensive evaluation through `compute_metrics()` and specialized visualization functions:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Accuracy | Ratio of correct predictions | `accuracy_score(labels, preds)` |
| Precision | True positives / (True positives + False positives) | `precision_score(labels, preds)` |
| Recall | True positives / (True positives + False negatives) | `recall_score(labels, preds)` |
| F1 Score | Harmonic mean of precision and recall | `f1_score(labels, preds)` |
| Confusion Matrix | Detailed breakdown of predictions | `confusion_matrix(labels, preds)` |

```mermaid
flowchart TD
    subgraph "Metrics Pipeline"
        EVAL_PRED["(logits, labels)"] --> PROCESS["process_predictions()"]
        PROCESS --> PROBS["probs = logits.squeeze()"]
        PROCESS --> PREDS["preds = (probs > 0.5)"]
        
        PREDS --> CONFUSION["confusion_matrix()"]
        CONFUSION --> TN_FP_FN_TP["tn, fp, fn, tp"]
        
        PREDS --> SKLEARN_METRICS["sklearn metrics"]
        SKLEARN_METRICS --> ACCURACY["accuracy_score()"]
        SKLEARN_METRICS --> PRECISION["precision_score()"]
        SKLEARN_METRICS --> RECALL["recall_score()"]
        SKLEARN_METRICS --> F1["f1_score()"]
    end
    
    subgraph "Visualization"
        EVALUATE_PLOT["evaluate_and_plot()"] --> CM_PLOT["Confusion Matrix Plot"]
        EVALUATE_PLOT --> PROB_DIST["Probability Distribution"]
        CM_PLOT --> SEABORN["sns.heatmap()"]
        PROB_DIST --> MATPLOTLIB["plt.hist()"]
        SEABORN --> WANDB_IMG["wandb.Image()"]
        MATPLOTLIB --> WANDB_IMG
    end
    
    subgraph "External Evaluation"
        EXT_EVAL_CB["ExternalEvaluationCallback"] --> LANG_BREAKDOWN["Language-specific metrics"]
        EXT_EVAL_CB --> FILLER_BREAKDOWN["Midfiller analysis"]
        LANG_BREAKDOWN --> CATEGORY_METRICS["_process_category_metrics()"]
        FILLER_BREAKDOWN --> CATEGORY_METRICS
        CATEGORY_METRICS --> WANDB_LOG["wandb.log()"]
    end
```

The evaluation system provides detailed breakdowns by language and midfiller categories, tracking performance variance across different linguistic contexts and speech patterns.

Sources: [train.py:699-717](), [train.py:720-777](), [train.py:601-697]()

## Modal Cloud Execution

The Smart Turn v3 training pipeline runs exclusively on Modal cloud infrastructure with dedicated GPU resources and persistent storage:

```mermaid
flowchart TD
    subgraph "Modal Application Setup"
        APP["modal.App('endpointing-training')"] --> VOLUME["modal.Volume('endpointing')"]
        APP --> IMAGE["debian_slim + PyTorch stack"]
        IMAGE --> DEPS["transformers, datasets, wandb, onnx"]
    end
    
    subgraph "Function Configuration"
        TRAINING_RUN["@app.function()"] --> GPU["gpu='L4'"]
        TRAINING_RUN --> MEMORY["memory=8192"]
        TRAINING_RUN --> CPU["cpu=6.0"]
        TRAINING_RUN --> TIMEOUT["timeout=86400"]
        TRAINING_RUN --> SECRETS["wandb-secret"]
        TRAINING_RUN --> VOLUME_MOUNT["/data"]
    end
    
    subgraph "Execution Flow"
        LOCAL_ENTRY["@app.local_entrypoint()"] --> MAIN["main(run_number)"]
        MAIN --> REMOTE["training_run.remote()"]
        REMOTE --> MODAL_WORKER["Modal Worker (L4 GPU)"]
        MODAL_WORKER --> TRAINING_LOGIC["training_run()"]
    end
    
    subgraph "Data Persistence"
        VOLUME_MOUNT --> DATASETS["/data/datasets/"]
        VOLUME_MOUNT --> OUTPUTS["/data/output/"]
        OUTPUTS --> MODEL_SAVE["final_model/"]
        OUTPUTS --> EXPORTS["exports/"]
        EXPORTS --> ONNX_MODELS["model_fp32.onnx, model_int8.onnx"]
    end
```

The training runs on L4 GPUs with 8GB memory, 6 CPU cores, and 24-hour timeout. All datasets and model outputs persist in Modal volumes for subsequent use.

**Execution Command:**
```bash
modal run train.py --run-number 01
```

Sources: [train.py:34-51](), [train.py:780-788](), [train.py:943-945]()

## Experiment Tracking with Weights & Biases

The pipeline provides comprehensive experiment tracking through Weights & Biases integration with detailed metrics and visualization:

```mermaid
flowchart TD
    subgraph "Wandb Initialization"
        WANDB_INIT["wandb.init()"] --> PROJECT["project='speech-endpointing'"]
        WANDB_INIT --> RUN_NAME["name=f'v3-{timestamp}_run{num}'"]
        WANDB_INIT --> CONFIG_LOG["config=CONFIG"]
        WANDB_INIT --> METRIC_DEF["define_metric('exttest/*')"]
    end
    
    subgraph "Training Metrics"
        TRAINER["QuantizationAwareTrainer"] --> TRAIN_LOSS["train/loss"]
        TRAINER --> EVAL_METRICS["eval/accuracy, eval/f1"]
        TRAINER --> LR_SCHEDULE["train/learning_rate"]
        TRAINER --> GLOBAL_STEP["train/global_step"]
    end
    
    subgraph "External Evaluation Metrics"
        EXT_EVAL["ExternalEvaluationCallback"] --> DATASET_METRICS["exttest/{dataset_name}_accuracy"]
        EXT_EVAL --> PROB_HIST["exttest/{dataset_name}_prob_dist"]
        EXT_EVAL --> LANG_METRICS["exttest/lang_{language}_accuracy"]
        EXT_EVAL --> FILLER_METRICS["exttest/midfiller_{type}_f1"]
        EXT_EVAL --> SUMMARY_STATS["exttest/mean_accuracy"]
    end
    
    subgraph "Final Evaluation"
        EVAL_PLOT["evaluate_and_plot()"] --> CONFUSION_IMG["final/confusion_matrix_{split}"]
        EVAL_PLOT --> PROB_DIST_IMG["final/probability_distribution_{split}"]
        EVAL_PLOT --> FINAL_METRICS["final/{split}_accuracy"]
    end
    
    subgraph "Export Tracking"
        EXPORT_SUCCESS["export/onnx_fp32_success"] --> WANDB_LOG["wandb.log()"]
        QUANTIZE_SUCCESS["export/onnx_int8_success"] --> WANDB_LOG
        TEST_SUCCESS["export/onnx_test_success"] --> WANDB_LOG
    end
```

Each run tracks configuration parameters, training progress, detailed test performance across languages and filler types, export success status, and visual artifacts including confusion matrices and probability distributions.

Sources: [train.py:801-807](), [train.py:571](), [train.py:770-775](), [train.py:896-926]()

## Model Export Pipeline

The Smart Turn v3 training pipeline exports models in multiple formats for different deployment scenarios:

```mermaid
flowchart TD
    subgraph "PyTorch Model Export"
        QAT_MODEL["trainer.model (QAT)"] --> EVAL_CPU["model.eval().cpu()"]
        EVAL_CPU --> QUANTIZED_CONVERT["torch.quantization.convert()"]
        QUANTIZED_CONVERT --> SAVE_PYTORCH["quantized_model.pth"]
        FEATURE_EXT["WhisperFeatureExtractor"] --> SAVE_PRETRAINED["feature_extractor.save_pretrained()"]
    end
    
    subgraph "ONNX Export Pipeline"
        QAT_MODEL --> ONNX_WRAPPER["ONNXExportWrapper"]
        ONNX_WRAPPER --> STRIP_QAT["_strip_qat()"]
        STRIP_QAT --> DISABLE_OBSERVERS["disable_fake_quant()"]
        DISABLE_OBSERVERS --> TORCH_ONNX["torch.onnx.export()"]
        TORCH_ONNX --> ONNX_FP32["model_fp32.onnx"]
        
        ONNX_FP32 --> QUANT_PREPROCESS["quant_pre_process()"]
        QUANT_PREPROCESS --> CALIBRATION["CalibrationDataset"]
        CALIBRATION --> QUANTIZE_STATIC["quantize_static()"]
        QUANTIZE_STATIC --> ONNX_INT8["model_int8.onnx"]
    end
    
    subgraph "Calibration Process"
        TRAIN_DATASET["training dataset"] --> STRATIFIED["Stratified sampling"]
        STRATIFIED --> POS_SAMPLES["256 positive samples"]
        STRATIFIED --> NEG_SAMPLES["256 negative samples"]
        POS_SAMPLES --> CALIB_READER["ONNXCalibrationDataReader"]
        NEG_SAMPLES --> CALIB_READER
        CALIB_READER --> CALIBRATION
    end
    
    subgraph "Export Verification"
        ONNX_INT8 --> LOAD_CHECK["onnx.load()"]
        LOAD_CHECK --> CHECKER["onnx.checker.check_model()"]
        ONNX_INT8 --> ORT_SESSION["ort.InferenceSession()"]
        ORT_SESSION --> TEST_INPUT["test inference"]
        TEST_INPUT --> VERIFY_OUTPUT["verify output shape"]
    end
```

**Export Specifications:**
- **PyTorch Model**: Quantized INT8 model with calibrated weights for CPU inference
- **ONNX FP32**: Full precision model for maximum compatibility
- **ONNX INT8**: Quantized model using QDQ format with MinMax calibration, targeting Conv/MatMul/Gemm operations
- **Calibration**: Balanced sampling of 256 positive + 256 negative examples for quantization calibration

The ONNX INT8 model achieves significant size reduction (~4x) while maintaining inference accuracy, making it suitable for edge deployment scenarios.

Sources: [train.py:266-324](), [train.py:326-361](), [train.py:153-217](), [train.py:877-926]()

## Conclusion

The training pipeline provides a complete solution for fine-tuning the Wav2Vec2BERT model for turn detection. By following the steps outlined in this document, you can:

1. Configure the training process
2. Prepare and process datasets
3. Train the model locally or in the cloud
4. Monitor training progress and metrics
5. Export the model for inference

The pipeline is designed to be flexible and extensible, allowing for experimentation with different datasets, model configurations, and training strategies.

---

