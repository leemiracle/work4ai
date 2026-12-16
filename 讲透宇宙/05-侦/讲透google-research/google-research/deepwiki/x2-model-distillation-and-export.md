<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · extra page Model Distillation and Export · fetched 2026-11-24 -->

# Model Distillation and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cache_replacement/environment/traces/champsim.patch](cache_replacement/environment/traces/champsim.patch)
- [cache_replacement/environment/traces/miss_tracer.diff](cache_replacement/environment/traces/miss_tracer.diff)
- [cache_replacement/environment/traces/sample_trace.csv](cache_replacement/environment/traces/sample_trace.csv)
- [cache_replacement/environment/traces/train_test_split.py](cache_replacement/environment/traces/train_test_split.py)
- [cochlear_implant/sample_audio/enhanced_vocoded.wav](cochlear_implant/sample_audio/enhanced_vocoded.wav)
- [cochlear_implant/sample_audio/enhanced_vocoded_fine_time.wav](cochlear_implant/sample_audio/enhanced_vocoded_fine_time.wav)
- [invariant_explanations/README.md](invariant_explanations/README.md)
- [invariant_explanations/config.py](invariant_explanations/config.py)
- [invariant_explanations/explanation_utils.py](invariant_explanations/explanation_utils.py)
- [invariant_explanations/main.py](invariant_explanations/main.py)
- [invariant_explanations/other.py](invariant_explanations/other.py)
- [invariant_explanations/plotting.py](invariant_explanations/plotting.py)
- [invariant_explanations/requirements.txt](invariant_explanations/requirements.txt)
- [invariant_explanations/run.sh](invariant_explanations/run.sh)
- [invariant_explanations/test_data/metrics.csv](invariant_explanations/test_data/metrics.csv)
- [invariant_explanations/test_data/weights.npy](invariant_explanations/test_data/weights.npy)
- [invariant_explanations/utils.py](invariant_explanations/utils.py)
- [invariant_explanations/utils_test.py](invariant_explanations/utils_test.py)
- [non_semantic_speech_benchmark/data_prep/splitter.py](non_semantic_speech_benchmark/data_prep/splitter.py)
- [non_semantic_speech_benchmark/data_prep/splitter_test.py](non_semantic_speech_benchmark/data_prep/splitter_test.py)
- [non_semantic_speech_benchmark/distillation/README.md](non_semantic_speech_benchmark/distillation/README.md)
- [non_semantic_speech_benchmark/distillation/eval_keras.py](non_semantic_speech_benchmark/distillation/eval_keras.py)
- [non_semantic_speech_benchmark/distillation/eval_keras_test.py](non_semantic_speech_benchmark/distillation/eval_keras_test.py)
- [non_semantic_speech_benchmark/distillation/frontend_lib.py](non_semantic_speech_benchmark/distillation/frontend_lib.py)
- [non_semantic_speech_benchmark/distillation/frontend_lib_test.py](non_semantic_speech_benchmark/distillation/frontend_lib_test.py)
- [non_semantic_speech_benchmark/distillation/get_data.py](non_semantic_speech_benchmark/distillation/get_data.py)
- [non_semantic_speech_benchmark/distillation/get_data_test.py](non_semantic_speech_benchmark/distillation/get_data_test.py)
- [non_semantic_speech_benchmark/distillation/models.py](non_semantic_speech_benchmark/distillation/models.py)
- [non_semantic_speech_benchmark/distillation/models_test.py](non_semantic_speech_benchmark/distillation/models_test.py)
- [non_semantic_speech_benchmark/distillation/train_keras.py](non_semantic_speech_benchmark/distillation/train_keras.py)
- [non_semantic_speech_benchmark/distillation/train_keras_test.py](non_semantic_speech_benchmark/distillation/train_keras_test.py)
- [non_semantic_speech_benchmark/eval_embedding/autopool.py](non_semantic_speech_benchmark/eval_embedding/autopool.py)
- [non_semantic_speech_benchmark/eval_embedding/autopool_test.py](non_semantic_speech_benchmark/eval_embedding/autopool_test.py)
- [non_semantic_speech_benchmark/eval_embedding/finetune/eval_keras.py](non_semantic_speech_benchmark/eval_embedding/finetune/eval_keras.py)
- [non_semantic_speech_benchmark/eval_embedding/finetune/eval_keras_test.py](non_semantic_speech_benchmark/eval_embedding/finetune/eval_keras_test.py)
- [non_semantic_speech_benchmark/eval_embedding/finetune/get_data.py](non_semantic_speech_benchmark/eval_embedding/finetune/get_data.py)
- [non_semantic_speech_benchmark/eval_embedding/finetune/get_data_test.py](non_semantic_speech_benchmark/eval_embedding/finetune/get_data_test.py)
- [non_semantic_speech_benchmark/eval_embedding/finetune/models.py](non_semantic_speech_benchmark/eval_embedding/finetune/models.py)
- [non_semantic_speech_benchmark/eval_embedding/finetune/models_test.py](non_semantic_speech_benchmark/eval_embedding/finetune/models_test.py)
- [non_semantic_speech_benchmark/eval_embedding/finetune/train_keras.py](non_semantic_speech_benchmark/eval_embedding/finetune/train_keras.py)
- [non_semantic_speech_benchmark/eval_embedding/finetune/train_keras_test.py](non_semantic_speech_benchmark/eval_embedding/finetune/train_keras_test.py)
- [non_semantic_speech_benchmark/eval_embedding/keras/eval_keras.py](non_semantic_speech_benchmark/eval_embedding/keras/eval_keras.py)
- [non_semantic_speech_benchmark/eval_embedding/keras/eval_keras_test.py](non_semantic_speech_benchmark/eval_embedding/keras/eval_keras_test.py)
- [non_semantic_speech_benchmark/eval_embedding/keras/get_data.py](non_semantic_speech_benchmark/eval_embedding/keras/get_data.py)
- [non_semantic_speech_benchmark/eval_embedding/keras/models.py](non_semantic_speech_benchmark/eval_embedding/keras/models.py)
- [non_semantic_speech_benchmark/eval_embedding/keras/train_keras.py](non_semantic_speech_benchmark/eval_embedding/keras/train_keras.py)
- [non_semantic_speech_benchmark/eval_embedding/keras/train_keras_test.py](non_semantic_speech_benchmark/eval_embedding/keras/train_keras_test.py)
- [non_semantic_speech_benchmark/eval_embedding/metrics.py](non_semantic_speech_benchmark/eval_embedding/metrics.py)
- [non_semantic_speech_benchmark/eval_embedding/metrics_test.py](non_semantic_speech_benchmark/eval_embedding/metrics_test.py)
- [non_semantic_speech_benchmark/eval_embedding/sklearn/models_test.py](non_semantic_speech_benchmark/eval_embedding/sklearn/models_test.py)
- [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py](non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py)
- [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn_beam.py](non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn_beam.py)
- [non_semantic_speech_benchmark/export_model/README.md](non_semantic_speech_benchmark/export_model/README.md)
- [non_semantic_speech_benchmark/export_model/model_conversion_beam_main.py](non_semantic_speech_benchmark/export_model/model_conversion_beam_main.py)
- [non_semantic_speech_benchmark/export_model/model_conversion_beam_main_test.py](non_semantic_speech_benchmark/export_model/model_conversion_beam_main_test.py)
- [non_semantic_speech_benchmark/export_model/model_conversion_beam_utils.py](non_semantic_speech_benchmark/export_model/model_conversion_beam_utils.py)
- [non_semantic_speech_benchmark/export_model/model_conversion_beam_utils_test.py](non_semantic_speech_benchmark/export_model/model_conversion_beam_utils_test.py)
- [non_semantic_speech_benchmark/export_model/model_export_utils.py](non_semantic_speech_benchmark/export_model/model_export_utils.py)
- [non_semantic_speech_benchmark/export_model/model_export_utils_test.py](non_semantic_speech_benchmark/export_model/model_export_utils_test.py)
- [non_semantic_speech_benchmark/export_model/save_trill_and_keras_as_one_savedmodel.py](non_semantic_speech_benchmark/export_model/save_trill_and_keras_as_one_savedmodel.py)
- [non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/checkpoint](non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/checkpoint)
- [non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/ckpt-1000.data-00000-of-00001](non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/ckpt-1000.data-00000-of-00001)
- [non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/ckpt-1000.index](non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/ckpt-1000.index)
- [non_semantic_speech_benchmark/export_model/testdata/12321/dummy_file.txt](non_semantic_speech_benchmark/export_model/testdata/12321/dummy_file.txt)
- [non_semantic_speech_benchmark/export_model/tf_pad.py](non_semantic_speech_benchmark/export_model/tf_pad.py)
- [non_semantic_speech_benchmark/export_model/tf_pad_test.py](non_semantic_speech_benchmark/export_model/tf_pad_test.py)
- [non_semantic_speech_benchmark/export_model/tflite_conversion.py](non_semantic_speech_benchmark/export_model/tflite_conversion.py)
- [non_semantic_speech_benchmark/export_model/tflite_conversion_test.py](non_semantic_speech_benchmark/export_model/tflite_conversion_test.py)
- [non_semantic_speech_benchmark/export_model/trill_and_sklearn_to_one_savedmodel.py](non_semantic_speech_benchmark/export_model/trill_and_sklearn_to_one_savedmodel.py)
- [non_semantic_speech_benchmark/export_model/trill_and_sklearn_to_one_savedmodel_test.py](non_semantic_speech_benchmark/export_model/trill_and_sklearn_to_one_savedmodel_test.py)
- [policy_eval/create_dataset.py](policy_eval/create_dataset.py)
- [policy_eval/train_eval.py](policy_eval/train_eval.py)
- [pruning_identified_exemplars/README.md](pruning_identified_exemplars/README.md)
- [pruning_identified_exemplars/__init__.py](pruning_identified_exemplars/__init__.py)
- [pruning_identified_exemplars/per_class_accuracy/aggregate_ckpt_metrics.py](pruning_identified_exemplars/per_class_accuracy/aggregate_ckpt_metrics.py)
- [pruning_identified_exemplars/per_class_accuracy/gen_tstatistic.py](pruning_identified_exemplars/per_class_accuracy/gen_tstatistic.py)
- [pruning_identified_exemplars/pie_dataset_gen/aggregate_predictions.py](pruning_identified_exemplars/pie_dataset_gen/aggregate_predictions.py)
- [pruning_identified_exemplars/pie_dataset_gen/generate_pie_dataset.py](pruning_identified_exemplars/pie_dataset_gen/generate_pie_dataset.py)
- [pruning_identified_exemplars/pie_dataset_gen/imagenet_predictions.py](pruning_identified_exemplars/pie_dataset_gen/imagenet_predictions.py)
- [pruning_identified_exemplars/requirements.txt](pruning_identified_exemplars/requirements.txt)
- [pruning_identified_exemplars/robustness_tests/imagenet_corruptions.py](pruning_identified_exemplars/robustness_tests/imagenet_corruptions.py)
- [pruning_identified_exemplars/run.sh](pruning_identified_exemplars/run.sh)
- [pruning_identified_exemplars/save_checkpoint/imagenet_train_eval.py](pruning_identified_exemplars/save_checkpoint/imagenet_train_eval.py)
- [pruning_identified_exemplars/utils/class_level_metrics.py](pruning_identified_exemplars/utils/class_level_metrics.py)
- [pruning_identified_exemplars/utils/data_input.py](pruning_identified_exemplars/utils/data_input.py)
- [pruning_identified_exemplars/utils/model_utils.py](pruning_identified_exemplars/utils/model_utils.py)
- [pruning_identified_exemplars/utils/preprocessing_helper.py](pruning_identified_exemplars/utils/preprocessing_helper.py)
- [pruning_identified_exemplars/utils/resnet_model.py](pruning_identified_exemplars/utils/resnet_model.py)
- [ptopk_patch_selection/image_classification.py](ptopk_patch_selection/image_classification.py)
- [ptopk_patch_selection/lib/data.py](ptopk_patch_selection/lib/data.py)
- [ptopk_patch_selection/lib/preprocess/preprocess_spec.py](ptopk_patch_selection/lib/preprocess/preprocess_spec.py)
- [ptopk_patch_selection/ntsnet.py](ptopk_patch_selection/ntsnet.py)
- [rembert/README.md](rembert/README.md)
- [social_rl/adversarial_env/utils.py](social_rl/adversarial_env/utils.py)

</details>



## Purpose and Scope

The Model Distillation system trains compact student models to reproduce embeddings from larger teacher models, enabling on-device deployment of speech embeddings with reduced computational cost and memory footprint. This system specifically focuses on distilling non-semantic speech representations into lightweight architectures like MobileNetV3 and EfficientNet.

For information about preparing the input data (converting audio to embeddings), see [Data Preparation Pipeline](3.1.1).

**Sources:** [non_semantic_speech_benchmark/distillation/models.py:1-18](), [non_semantic_speech_benchmark/distillation/train_keras.py:1-17]()

## System Architecture

The distillation system follows a knowledge distillation paradigm where a large pre-trained teacher model (loaded from TensorFlow Hub) generates target embeddings, and a compact student model learns to reproduce these embeddings through supervised regression.

### Logic Flow: From Audio to Distilled Embedding

The following diagram maps the logical flow of the distillation process to the specific code entities responsible for each stage.

```mermaid
graph TB
    subgraph Input["Input Data"]
        A1["Raw Audio Samples<br/>(batch_size, 16000+)"]
        A2["Log-Mel Spectrogram<br/>(batch_size, T, 64, 1)"]
    end
    
    subgraph Frontend["Frontend Processing (frontend_lib.py)"]
        B["SamplesToFeats Layer"]
        B2["augmentation.SpecAugment"]
    end
    
    subgraph Backbone["Student Backbone (models.py)"]
        C1["tf.keras.applications.MobileNetV3Small/Large"]
        C2["tf.keras.applications.EfficientNetB0-B7"]
        C3["tf.keras.applications.efficientnet_v2.EfficientNetV2*"]
    end
    
    subgraph Output["Output Mapping (get_keras_model)"]
        D1["'embedding' key"]
        D2["'embedding_to_target' key"]
    end
    
    subgraph Teacher["Teacher System (get_data.py)"]
        E["hub.load(teacher_model_hub)"]
        F["savedmodel_to_func()"]
    end
    
    A1 -->|"frontend=True"| B
    A2 -->|"frontend=False"| B2
    B --> B2
    B2 -->|"build_main_net()"| C1
    B2 -->|"build_main_net()"| C2
    B2 -->|"build_main_net()"| C3
    C1 --> D1
    C2 --> D1
    C3 --> D1
    D1 -->|"truncate_output logic"| D2
    
    A1 -.->|"get_data()"| F
    F -.->|"teacher_fn()"| E
    E -.->|"MSE Loss"| D2
```

**Sources:** [non_semantic_speech_benchmark/distillation/models.py:49-106](), [non_semantic_speech_benchmark/distillation/get_data.py:249-262](), [non_semantic_speech_benchmark/distillation/train_keras.py:116-127]()

## Student Model Construction

The `get_keras_model` function in `models.py` constructs student models with configurable architectures and frontend options.

### Model Types and Architectures

The system supports a wide range of architectures defined in `build_main_net`.

| Architecture Family | `model_type` Prefix | Implementation Source |
|:---|:---|:---|
| **MobileNetV3** | `mobilenet_` | `_map_mobilenet_func` [non_semantic_speech_benchmark/distillation/models.py:30-35]() |
| **EfficientNet (V1)** | `efficientnetb` | `tf.keras.applications.EfficientNetB0-7` [non_semantic_speech_benchmark/distillation/models.py:170-177]() |
| **EfficientNet (V2)** | `efficientnetv2b` | `tf.keras.applications.efficientnet_v2.EfficientNetV2*` [non_semantic_speech_benchmark/distillation/models.py:179-183]() |

**MobileNet Configuration:** The format is `"mobilenet_{size}_{alpha}_{avg_pool}"`.
- `size`: `small` or `large`.
- `alpha`: Float width multiplier.
- `avg_pool`: Boolean for global average pooling.

**Sources:** [non_semantic_speech_benchmark/distillation/models.py:150-183]()

### Frontend Integration

The function `frontend_keras` manages the model input layer. If `frontend=True`, it prepends a `SamplesToFeats` layer to the model, allowing it to accept raw audio.

```python
# From models.py:109-128
def frontend_keras(frontend, tflite):
  num_batches = 1 if tflite else None
  frontend_args = frontend_lib.frontend_args_from_flags()
  if frontend:
    model_in = tf.keras.Input((None,), name='audio_samples', batch_size=num_batches)
    feats = frontend_lib.SamplesToFeats(tflite, frontend_args)(model_in)
  else:
    model_in = tf.keras.Input(..., name='log_mel_spectrogram')
    feats = model_in
  return (model_in, feats)
```

**Sources:** [non_semantic_speech_benchmark/distillation/models.py:109-142]()

### Output Dimension Handling

The student model provides two output keys to handle target dimension matching:

1.  **`embedding`**: The raw output from the backbone (after pooling).
2.  **`embedding_to_target`**: The output matched to the teacher's dimension.

If `truncate_output=True`, the system slices or pads the backbone output to reach `output_dimension`. If `False`, it adds a `tf.keras.layers.Dense` layer named `embedding_to_target` to learn the projection.

**Sources:** [non_semantic_speech_benchmark/distillation/models.py:87-103]()

## Training Mechanics

Training is implemented in `train_keras.py` using a custom loop with `tf.GradientTape`.

### Distillation Data Flow

The training process bridges the "Natural Language Space" of research goals with the "Code Entity Space" of TensorFlow operations.

```mermaid
graph LR
    subgraph Data["Data Loading (get_data.py)"]
        G1["get_data()"]
        G2["_audio_to_embeddings_fn()"]
    end

    subgraph Train["Training Loop (train_keras.py)"]
        T1["get_train_step()"]
        T2["tf.GradientTape()"]
        T3["tf.keras.losses.MeanSquaredError"]
        T4["tf.keras.optimizers.Adam"]
    end

    subgraph Export["Export (model_export_utils.py)"]
        E1["get_model()"]
        E2["convert_tflite_model()"]
    end

    G1 -->|"yields (inputs, targets)"| T1
    T1 --> T2
    T2 -->|"calculates loss"| T3
    T3 -->|"updates weights"| T4
    T4 -->|"checkpoints"| E1
    E1 --> E2
```

**Sources:** [non_semantic_speech_benchmark/distillation/train_keras.py:116-133](), [non_semantic_speech_benchmark/distillation/get_data.py:217-230]()

### Key Training Components

- **Loss Function**: Distillation uses `MeanSquaredError` [non_semantic_speech_benchmark/distillation/train_keras.py:116]().
- **Optimizer**: `Adam` with a default learning rate of 0.001 [non_semantic_speech_benchmark/distillation/train_keras.py:117-118]().
- **Teacher Inference**: If targets are not precomputed, `savedmodel_to_func` wraps a Hub model to generate targets on-the-fly [non_semantic_speech_benchmark/distillation/get_data.py:249-262]().

## Model Export and TFLite Conversion

The export workflow converts Keras training checkpoints into optimized TFLite models.

### Conversion Process

The `convert_tflite_model` function in `model_export_utils.py` handles the transformation.

1.  **Ops Selection**: It enables `SELECT_TF_OPS` to support the `GatherV2` operation used in the frontend [non_semantic_speech_benchmark/export_model/model_export_utils.py:120-130]().
2.  **Quantization**: Supports post-training dynamic range quantization via `tf.lite.Optimize.DEFAULT` [non_semantic_speech_benchmark/export_model/model_export_utils.py:132-133]().
3.  **Sanity Check**: The `sanity_check` function verifies the exported model by running a dummy inference and asserting the output shape [non_semantic_speech_benchmark/export_model/model_export_utils.py:141-178]().

### Export Workflow Summary

| Step | Function | File |
|:---|:---|:---|
| Load Model | `get_model` | `model_export_utils.py` [non_semantic_speech_benchmark/export_model/model_export_utils.py:77]() |
| Convert | `convert_tflite_model` | `model_export_utils.py` [non_semantic_speech_benchmark/export_model/model_export_utils.py:109]() |
| Validate | `sanity_check` | `model_export_utils.py` [non_semantic_speech_benchmark/export_model/model_export_utils.py:141]() |

**Sources:** [non_semantic_speech_benchmark/export_model/model_export_utils.py:77-179]()

## Embedding Evaluation (Sklearn)

For rapid iteration, the system includes a Beam pipeline to evaluate embeddings using `scikit-learn` models.

- **Pipeline**: `train_and_eval_sklearn_beam.py` creates a collection of experiment parameters and maps them to the `train_and_get_score` function [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn_beam.py:80-88]().
- **Metrics**: Supports `accuracy`, `balanced_accuracy`, `equal_error_rate` (EER), and `auc` [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py:161-192]().
- **Data Conversion**: `tfexamples_to_nps` utility converts TFRecord data into NumPy arrays for Sklearn consumption [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py:76-79]().

**Sources:** [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py:33-153](), [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn_beam.py:57-88]()

---

