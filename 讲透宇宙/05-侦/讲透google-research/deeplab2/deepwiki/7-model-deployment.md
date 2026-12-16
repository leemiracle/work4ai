<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deeplab2 · page 7 Model Deployment · fetched 2026-11-24 -->

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/dataloader/input_reader.py](data/dataloader/input_reader.py)
- [data/dataset.py](data/dataset.py)
- [dataset.proto](dataset.proto)
- [export_model.py](export_model.py)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)

</details>



This page explains how to export and deploy trained DeepLab2 models for inference in production environments or demonstrations. It covers the model export process, deployment options, and usage examples. For information about training models, see [Training System](#5) and for evaluating models, see [Evaluation System](#6).

## Export Process Overview

DeepLab2 provides a streamlined process to convert trained model checkpoints into deployable TensorFlow SavedModel format. This conversion makes models ready for inference in various environments without requiring the full training framework.

```mermaid
flowchart TD
    subgraph "Export Process"
        checkpoint["Trained Model Checkpoint"]
        config["Experiment Configuration"]
        exportScript["export_model.py Script"]
        savedModel["Exported SavedModel"]
        
        checkpoint --> exportScript
        config --> exportScript
        exportScript --> savedModel
    end
    
    subgraph "Deployment Options"
        savedModel --> cpuDeployment["CPU Deployment"]
        savedModel --> gpuDeployment["GPU Deployment"]
        savedModel --> tfServing["TensorFlow Serving"]
        savedModel --> customApp["Custom Application"]
        savedModel --> colabDemo["Colab Demos"]
    end
```

Sources: [export_model.py:1-158](), [README.md:91-99]()

## Exporting Models

DeepLab2 models can be exported using the `export_model.py` script, which converts a trained checkpoint into a deployable TensorFlow SavedModel.

### Export Script Options

The export script accepts the following command-line arguments:

| Argument | Description | Required |
|----------|-------------|----------|
| `--experiment_option_path` | Path to the experiment option text proto file | Yes |
| `--checkpoint_path` | Path to the saved checkpoint to export | Yes |
| `--output_path` | Output directory for the exported SavedModel | Yes |
| `--merge_with_tf_op` | Whether to use custom TF op for merging semantic and instance predictions (default: False) | No |

### Export Command Example

```bash
python export_model.py \
  --experiment_option_path=configs/cityscapes/panoptic_deeplab/resnet50_os32_merge_with_pure_tf_func.textproto \
  --checkpoint_path=/path/to/model/checkpoint \
  --output_path=/path/to/export/model
```

**Note:** If you set `--merge_with_tf_op=True`, the exported model will require specifically compiled TensorFlow to run, but may reproduce the numbers reported in the paper more accurately.

Sources: [export_model.py:32-54](), [README.md:91-99]()

## Exported Model Architecture

The exported model is encapsulated in a `DeepLabModule` class that manages the complete inference pipeline, including preprocessing and prediction.

```mermaid
classDiagram
    class DeepLabModule {
        -_model: DeepLabModel
        -_preprocess_fn: Function
        -_input_depth: int
        -_is_motion_deeplab: bool
        -_is_vip_deeplab: bool
        +__init__(config, ckpt_path, use_tf_op)
        +get_input_spec()
        +__call__(input_tensor)
    }
    
    note for DeepLabModule "Encapsulates end-to-end\nDeepLab inference"
    
    class TFModule {
        <<tensorflow.Module>>
    }
    
    TFModule <|-- DeepLabModule
```

### Input Specifications

The exported model accepts a single uint8 input tensor with shape `[height, width, channels]`. The number of channels depends on the model architecture:
- Standard models: 3 channels (RGB)
- Motion-DeepLab/ViP-DeepLab: 6 channels (two concatenated RGB frames)

### Output Format

The model outputs a dictionary containing prediction results that vary based on the model architecture:
- Semantic segmentation: Semantic logits and predictions
- Panoptic segmentation: Semantic and instance predictions, merged panoptic segmentation
- ViP-DeepLab: Additional depth predictions

All outputs are automatically upsampled to match the input image resolution.

Sources: [export_model.py:57-137]()

## Deployment Options

DeepLab2 exported models can be deployed in various environments:

### CPU Deployment

CPU deployment is the most accessible option and is used by the provided Colab demos. This is suitable for demonstration purposes or when GPU resources are not available.

```python
# Example of loading and using an exported model in CPU mode
import tensorflow as tf

# Load the model
model = tf.saved_model.load('/path/to/exported/model')

# Prepare input image (height, width, 3) for standard models
input_tensor = tf.convert_to_tensor(image_np)

# Run inference
results = model(input_tensor)

# Access results
panoptic_prediction = results['panoptic_prediction']
```

### GPU Deployment

For higher throughput and lower latency, models can be deployed on GPU servers:

```python
# Same code as CPU deployment, but run on a machine with GPU and TensorFlow GPU support
```

### TensorFlow Serving

For production environments, TensorFlow Serving provides a scalable solution:

```bash
# Start TensorFlow Serving with the exported model
docker run -p 8501:8501 \
  --mount type=bind,source=/path/to/exported/model,target=/models/deeplab \
  -e MODEL_NAME=deeplab \
  tensorflow/serving
```

Sources: [README.md:91-99](), [export_model.py:106-137]()

## Demo Notebooks

DeepLab2 provides several Colab notebooks for demonstrating exported models:

1. **kMaX-DeepLab for COCO**: [DeepLab_COCO_Demo.ipynb](https://colab.research.google.com/github/google-research/deeplab2/blob/main/DeepLab_COCO_Demo.ipynb)

2. **Panoptic-DeepLab for Cityscapes**: [DeepLab_Cityscsapes_Demo.ipynb](https://colab.research.google.com/github/google-research/deeplab2/blob/main/DeepLab_Cityscsapes_Demo.ipynb)

3. **ViP-DeepLab for Cityscapes-DVPS**: [ViP_DeepLab_Demo.ipynb](https://colab.research.google.com/github/google-research/deeplab2/blob/main/ViP_DeepLab_Demo.ipynb)

These demos use exported models in CPU mode to facilitate running in Colab environments.

Sources: [README.md:91-99]()

## Model Export Implementation

The following diagram illustrates the key components involved in the model export process and how they interact:

```mermaid
flowchart TD
    subgraph "Export Process Components"
        config_pb["config_pb2.ExperimentOptions"]
        deeplab_model["DeepLab Model"]
        module["DeepLabModule"]
        signatures["Function Signatures"]
        
        config_pb --> |"configure"|module
        module --> |"contains"|deeplab_model
        module --> |"generates"|signatures
    end
    
    subgraph "Preprocessing Functions"
        preprocess["input_preprocessing.preprocess_image_and_label"]
        module --> |"uses"|preprocess
    end
    
    subgraph "Output Processing"
        undo_preprocess["utils.undo_preprocessing"]
        module --> |"uses"|undo_preprocess
    end
    
    checkpoint["Checkpoint"] --> |"restore weights"|deeplab_model
    signatures --> |"export"|savedModel["tf.saved_model.save"]
```

### DeepLabModule Implementation

The core of the export process is the `DeepLabModule` class, which:

1. Takes the experiment configuration and checkpoint path
2. Builds the DeepLab model according to the configuration
3. Restores weights from the checkpoint
4. Provides preprocessing and inference methods
5. Generates TensorFlow function signatures for SavedModel export

The module handles image preprocessing, model inference, and post-processing to ensure that exported models provide ready-to-use predictions.

Sources: [export_model.py:57-137](), [export_model.py:140-153]()

## Deploying to Different Platforms

### Model Input Requirements

When deploying the exported model, ensure your input matches the model's expected format:

1. Correct image dimensions (adjustable height and width)
2. Correct number of channels:
   - 3 channels for standard models
   - 6 channels for motion/video models (concatenated frames)
3. uint8 data type (standard image format)

### Performance Considerations

- **CPU vs. GPU**: Models can run on both CPU and GPU, with significant performance differences
- **Model Size**: Larger backbone networks (ResNet101 vs. ResNet50) provide better accuracy at the cost of inference speed
- **Image Resolution**: Higher resolution inputs increase computation time but may improve prediction quality

Sources: [export_model.py:101-104](), [README.md:99]()

## Troubleshooting

### Common Issues

1. **Merge with TF Op**: If you used `--merge_with_tf_op=True` during export, the model requires a specific TensorFlow build
   
2. **Memory Issues**: Large models with high-resolution inputs may exceed memory limits
   - Solution: Reduce batch size or input resolution

3. **Input Format Mismatch**: Ensure input tensor has correct shape and type
   - Solution: Check model input specifications with `model.get_input_spec()`

4. **Missing Dependencies**: Exported models might depend on specific TensorFlow operations
   - Solution: Use compatible TensorFlow version (2.6 or newer recommended)

Sources: [export_model.py:48-54](), [README.md:37-38]()