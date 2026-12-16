<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 3 Speech and Audio Processing · fetched 2026-11-24 -->

# Speech and Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kws_streaming/README.md](kws_streaming/README.md)
- [kws_streaming/colab/visualize_speech_feature.ipynb](kws_streaming/colab/visualize_speech_feature.ipynb)
- [kws_streaming/data/input_data.py](kws_streaming/data/input_data.py)
- [kws_streaming/data/input_data_test.py](kws_streaming/data/input_data_test.py)
- [kws_streaming/experiments/kws_experiments_12_labels.md](kws_streaming/experiments/kws_experiments_12_labels.md)
- [kws_streaming/experiments/kws_experiments_30k_12_labels.md](kws_streaming/experiments/kws_experiments_30k_12_labels.md)
- [kws_streaming/experiments/kws_experiments_35_labels.md](kws_streaming/experiments/kws_experiments_35_labels.md)
- [kws_streaming/experiments/kws_experiments_paper_12_labels.md](kws_streaming/experiments/kws_experiments_paper_12_labels.md)
- [kws_streaming/experiments/kws_experiments_quantized_12_labels.md](kws_streaming/experiments/kws_experiments_quantized_12_labels.md)
- [kws_streaming/layers/gru_test.py](kws_streaming/layers/gru_test.py)
- [kws_streaming/layers/lstm_test.py](kws_streaming/layers/lstm_test.py)
- [kws_streaming/layers/magnitude_rdft_mel_test.py](kws_streaming/layers/magnitude_rdft_mel_test.py)
- [kws_streaming/layers/mel_spectrogram_test.py](kws_streaming/layers/mel_spectrogram_test.py)
- [kws_streaming/layers/modes.py](kws_streaming/layers/modes.py)
- [kws_streaming/layers/quantize.py](kws_streaming/layers/quantize.py)
- [kws_streaming/layers/spectrogram_augment_test.py](kws_streaming/layers/spectrogram_augment_test.py)
- [kws_streaming/layers/spectrogram_cutout_test.py](kws_streaming/layers/spectrogram_cutout_test.py)
- [kws_streaming/layers/speech_features.py](kws_streaming/layers/speech_features.py)
- [kws_streaming/layers/speech_features_test.py](kws_streaming/layers/speech_features_test.py)
- [kws_streaming/layers/stream.py](kws_streaming/layers/stream.py)
- [kws_streaming/layers/stream_test.py](kws_streaming/layers/stream_test.py)
- [kws_streaming/layers/sub_spectral_normalization.py](kws_streaming/layers/sub_spectral_normalization.py)
- [kws_streaming/layers/test_utils.py](kws_streaming/layers/test_utils.py)
- [kws_streaming/models/bc_resnet.py](kws_streaming/models/bc_resnet.py)
- [kws_streaming/models/cnn_nbit_test.py](kws_streaming/models/cnn_nbit_test.py)
- [kws_streaming/models/cnn_test.py](kws_streaming/models/cnn_test.py)
- [kws_streaming/models/ds_tc_resnet.py](kws_streaming/models/ds_tc_resnet.py)
- [kws_streaming/models/ds_tc_resnet_qat_nbit_test.py](kws_streaming/models/ds_tc_resnet_qat_nbit_test.py)
- [kws_streaming/models/ds_tc_resnet_qat_test.py](kws_streaming/models/ds_tc_resnet_qat_test.py)
- [kws_streaming/models/model_flags.py](kws_streaming/models/model_flags.py)
- [kws_streaming/models/model_params.py](kws_streaming/models/model_params.py)
- [kws_streaming/models/models.py](kws_streaming/models/models.py)
- [kws_streaming/models/utils.py](kws_streaming/models/utils.py)
- [kws_streaming/models/utils_test.py](kws_streaming/models/utils_test.py)
- [kws_streaming/models_sub/conv_model.py](kws_streaming/models_sub/conv_model.py)
- [kws_streaming/models_sub/conv_model_test.py](kws_streaming/models_sub/conv_model_test.py)
- [kws_streaming/train/base_parser.py](kws_streaming/train/base_parser.py)
- [kws_streaming/train/base_parser_test.py](kws_streaming/train/base_parser_test.py)
- [kws_streaming/train/model_train_eval.py](kws_streaming/train/model_train_eval.py)
- [kws_streaming/train/test.py](kws_streaming/train/test.py)
- [kws_streaming/train/train.py](kws_streaming/train/train.py)
- [kws_streaming/train/train_test.py](kws_streaming/train/train_test.py)
- [non_semantic_speech_benchmark/README.md](non_semantic_speech_benchmark/README.md)
- [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_main.py](non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_main.py)
- [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py](non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py)
- [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils_test.py](non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils_test.py)
- [non_semantic_speech_benchmark/data_prep/beam_dofns.py](non_semantic_speech_benchmark/data_prep/beam_dofns.py)
- [non_semantic_speech_benchmark/data_prep/beam_dofns_test.py](non_semantic_speech_benchmark/data_prep/beam_dofns_test.py)
- [non_semantic_speech_benchmark/data_prep/convert_tfds_datasets.sh](non_semantic_speech_benchmark/data_prep/convert_tfds_datasets.sh)
- [non_semantic_speech_benchmark/data_prep/count_duration_beam.py](non_semantic_speech_benchmark/data_prep/count_duration_beam.py)
- [non_semantic_speech_benchmark/data_prep/count_duration_beam_test.py](non_semantic_speech_benchmark/data_prep/count_duration_beam_test.py)
- [non_semantic_speech_benchmark/data_prep/data_prep_utils.py](non_semantic_speech_benchmark/data_prep/data_prep_utils.py)
- [non_semantic_speech_benchmark/data_prep/data_prep_utils_test.py](non_semantic_speech_benchmark/data_prep/data_prep_utils_test.py)
- [non_semantic_speech_benchmark/data_prep/testdata/test.tfrecord](non_semantic_speech_benchmark/data_prep/testdata/test.tfrecord)
- [non_semantic_speech_benchmark/data_prep_and_eval_beam_main.py](non_semantic_speech_benchmark/data_prep_and_eval_beam_main.py)
- [non_semantic_speech_benchmark/data_prep_and_eval_beam_main_test.py](non_semantic_speech_benchmark/data_prep_and_eval_beam_main_test.py)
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
- [non_semantic_speech_benchmark/export_model/model_conversion_beam_main.py](non_semantic_speech_benchmark/export_model/model_conversion_beam_main.py)
- [non_semantic_speech_benchmark/export_model/model_conversion_beam_main_test.py](non_semantic_speech_benchmark/export_model/model_conversion_beam_main_test.py)
- [non_semantic_speech_benchmark/export_model/model_conversion_beam_utils.py](non_semantic_speech_benchmark/export_model/model_conversion_beam_utils.py)
- [non_semantic_speech_benchmark/export_model/model_conversion_beam_utils_test.py](non_semantic_speech_benchmark/export_model/model_conversion_beam_utils_test.py)
- [non_semantic_speech_benchmark/export_model/model_export_utils.py](non_semantic_speech_benchmark/export_model/model_export_utils.py)
- [non_semantic_speech_benchmark/export_model/model_export_utils_test.py](non_semantic_speech_benchmark/export_model/model_export_utils_test.py)
- [non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/checkpoint](non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/checkpoint)
- [non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/ckpt-1000.data-00000-of-00001](non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/ckpt-1000.data-00000-of-00001)
- [non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/ckpt-1000.index](non_semantic_speech_benchmark/export_model/testdata/12321/1-bd=5,cop=True,lr=0.0001,mt=mobilenet_debug_1.0_True,qat=False,tbs=2/ckpt-1000.index)
- [non_semantic_speech_benchmark/export_model/testdata/12321/dummy_file.txt](non_semantic_speech_benchmark/export_model/testdata/12321/dummy_file.txt)
- [non_semantic_speech_benchmark/export_model/tf_pad.py](non_semantic_speech_benchmark/export_model/tf_pad.py)
- [non_semantic_speech_benchmark/export_model/tf_pad_test.py](non_semantic_speech_benchmark/export_model/tf_pad_test.py)
- [non_semantic_speech_benchmark/export_model/tflite_conversion.py](non_semantic_speech_benchmark/export_model/tflite_conversion.py)
- [non_semantic_speech_benchmark/export_model/tflite_conversion_test.py](non_semantic_speech_benchmark/export_model/tflite_conversion_test.py)
- [non_semantic_speech_benchmark/images/data_flowchart.png](non_semantic_speech_benchmark/images/data_flowchart.png)
- [non_semantic_speech_benchmark/images/embedding_flowchart.png](non_semantic_speech_benchmark/images/embedding_flowchart.png)
- [non_semantic_speech_benchmark/images/eval_model_flowchart.png](non_semantic_speech_benchmark/images/eval_model_flowchart.png)

</details>



This document provides an overview of the speech and audio processing systems in the Google Research repository. It focuses on two main components: the **Non-Semantic Speech Benchmark (NSSB)** for audio embedding evaluation and distillation, and **Keyword Spotting (KWS) Streaming** for efficient on-device keyword detection.

## System Overview

The speech and audio processing systems are designed to address key challenges in modern audio ML:
1.  **Representation Learning**: Extracting and evaluating non-semantic features (e.g., emotion, speaker ID) from audio.
2.  **Model Compression**: Distilling large teacher models into compact student architectures like MobileNetV3 or EfficientNet.
3.  **Streaming Inference**: Enabling real-time, incremental processing of audio buffers (e.g., 20ms windows) on resource-constrained devices.

### System Architecture and Code Entities

The following diagram bridges the high-level audio tasks to the specific code entities that implement them.

**Diagram: Audio Processing Pipeline to Code Mapping**
```mermaid
flowchart TD
    subgraph "NSSB (Data & Distillation)"
        DP["audio_to_embeddings_beam_utils.py"] -->|"Beam Pipeline"| DF["beam_dofns.py"]
        DF -->|"Extract"| TM["TF-Hub / TFLite Teacher"]
        TM -->|"Embeddings"| TK["train_keras.py"]
        TK -->|"Distill into"| KM["models.py: get_keras_model"]
    end

    subgraph "KWS Streaming (Inference)"
        KM -->|"Student Architecture"| MTE["model_train_eval.py"]
        MTE -->|"Wrap Layers"| SL["stream.py: Stream"]
        SL -->|"Convert"| MU["utils.py: convert_to_inference_model"]
        MU -->|"Deploy"| TFL["TFLite Model"]
    end

    subgraph "Evaluation"
        TFL -->|"Test"| TT["test.py: tf_non_stream_model_accuracy"]
    end
```
Sources: 
- [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:41-93]()
- [non_semantic_speech_benchmark/distillation/models.py:49-106]()
- [kws_streaming/layers/stream.py:56-101]()
- [kws_streaming/models/utils.py:216-277]()

---

## 1. Non-Semantic Speech Benchmark (NSSB)

The Non-Semantic Speech Benchmark (NSSB) provides a framework for evaluating speech representations across tasks like emotion recognition or speaker identification. It includes a massive-scale data preparation pipeline and a distillation system to create efficient "student" models.

### 1.1 Data Preparation Pipeline
The system uses Apache Beam to process audio at scale. It supports mapping from `tf.Examples` of audio to `tf.Examples` of embeddings using either TF-Hub modules or TFLite files [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:18-24]().

**Supported Data Behaviors:**
*   `many_models`: Processes audio through multiple embedding models simultaneously [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:50-56]().
*   `chunked_audio`: Splits long audio into segments before embedding [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:67-77]().
*   `batched_single_model`: Optimizes throughput by batching inference [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:78-88]().

For details, see [Non-Semantic Speech Benchmark](#3.1).

### 1.2 Model Distillation
Distillation allows a small student model (e.g., `MobileNetV3Small`) to learn from a large teacher model's embeddings [non_semantic_speech_benchmark/distillation/models.py:30-35](). The training is handled by `train_keras.py`, which implements a standard MSE loss between student predictions and teacher embeddings [non_semantic_speech_benchmark/distillation/train_keras.py:116-118]().

Sources:
- [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:41-91]()
- [non_semantic_speech_benchmark/distillation/models.py:49-106]()
- [non_semantic_speech_benchmark/distillation/train_keras.py:81-114]()

---

## 2. Keyword Spotting (KWS) Streaming

The KWS Streaming framework converts standard Keras models into "streaming-aware" versions. By "streaming," the framework refers to incremental inference where the model processes a small window (e.g., 20ms) and returns an output, rather than waiting for the full sequence [kws_streaming/README.md:9-13]().

### 2.1 Streaming Layers and Modes
The `Stream` wrapper is the core entity that manages the temporal buffers (states) required for incremental processing [kws_streaming/layers/stream.py:56-67]().

| Mode | State Management | Deployment Target |
| :--- | :--- | :--- |
| **Internal State** | Buffers stored as model weights. | Eager & Graph modes; simplest deployment. |
| **External State** | Buffers passed as additional inputs/outputs. | Session/Graph mode only. |

Sources:
- [kws_streaming/layers/stream.py:69-78]()
- [kws_streaming/README.md:22-25]()

### 2.2 Supported Architectures
The framework supports a variety of models, from simple `dnn` and `cnn` to advanced temporal architectures like `bc_resnet` (Broadcasted Residual Learning) and `ds_tc_resnet` [kws_streaming/README.md:31-43]().

**Diagram: KWS Model Registry and Parameters**
```mermaid
classDiagram
    class Params {
        +sample_rate: 16000
        +mel_num_bins: 40
        +window_stride_ms: 20.0
    }
    class ModelRegistry {
        +dnn()
        +cnn()
        +ds_tc_resnet()
        +bc_resnet()
        +svdf()
    }
    Params --|> ModelRegistry : configures
```
Sources:
- [kws_streaming/models/model_params.py:21-50]()
- [kws_streaming/train/model_train_eval.py:112-130]()

For details, see [Keyword Spotting (KWS) Streaming](#3.2).

---

## 3. Integration and Export

The ultimate goal of these systems is on-device deployment. The repository provides utilities to convert trained Keras models into TFLite format, supporting both non-streaming and streaming variants [kws_streaming/train/model_train_eval.py:165-173]().

**Inference Flow:**
1.  **Training**: Model is trained in "non-streaming" mode on full sequences.
2.  **Conversion**: `utils.py` uses a cloning function to inject `Stream` layers and state management [kws_streaming/models/utils.py:90-114]().
3.  **Quantization**: Supports quantization-aware training and post-training quantization for TFLite [kws_streaming/train/model_train_eval.py:194-197]().

Sources:
- [kws_streaming/models/utils.py:50-70]()
- [kws_streaming/train/model_train_eval.py:165-197]()

---

