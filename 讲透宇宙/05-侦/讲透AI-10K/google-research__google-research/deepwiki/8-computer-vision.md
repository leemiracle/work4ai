<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 8 Computer Vision · fetched 2026-11-19 -->

# Computer Vision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cold_posterior_flax/cifar10/input_pipeline.py](cold_posterior_flax/cifar10/input_pipeline.py)
- [dreamfields/Dockerfile](dreamfields/Dockerfile)
- [dreamfields/dreamfields/__init__.py](dreamfields/dreamfields/__init__.py)
- [dreamfields/dreamfields/config/__init__.py](dreamfields/dreamfields/config/__init__.py)
- [dreamfields/dreamfields/config/coco_queries_val.py](dreamfields/dreamfields/config/coco_queries_val.py)
- [dreamfields/dreamfields/config/config_base.py](dreamfields/dreamfields/config/config_base.py)
- [dreamfields/dreamfields/config/config_hq.py](dreamfields/dreamfields/config/config_hq.py)
- [dreamfields/dreamfields/config/config_lq.py](dreamfields/dreamfields/config/config_lq.py)
- [dreamfields/dreamfields/config/config_mq.py](dreamfields/dreamfields/config/config_mq.py)
- [dreamfields/dreamfields/helpers.py](dreamfields/dreamfields/helpers.py)
- [dreamfields/dreamfields/lib.py](dreamfields/dreamfields/lib.py)
- [ev3/utils/data_util.py](ev3/utils/data_util.py)
- [ev3/utils/eval_util.py](ev3/utils/eval_util.py)
- [fvlm/data/dataloader/anchor.py](fvlm/data/dataloader/anchor.py)
- [fvlm/data/dataloader/object_detection/faster_rcnn_box_coder.py](fvlm/data/dataloader/object_detection/faster_rcnn_box_coder.py)
- [fvlm/data/dataloader/object_detection/target_assigner.py](fvlm/data/dataloader/object_detection/target_assigner.py)
- [fvlm/dito/README.md](fvlm/dito/README.md)
- [fvlm/dito/configs/dito_train_and_eval.gin](fvlm/dito/configs/dito_train_and_eval.gin)
- [fvlm/dito/train_and_eval.sh](fvlm/dito/train_and_eval.sh)
- [fvlm/modeling/clip_models.py](fvlm/modeling/clip_models.py)
- [fvlm/modeling/multitask_model.py](fvlm/modeling/multitask_model.py)
- [fvlm/modeling/task_heads.py](fvlm/modeling/task_heads.py)
- [fvlm/utils/trainer_utils.py](fvlm/utils/trainer_utils.py)
- [invariant_slot_attention/lib/preprocessing.py](invariant_slot_attention/lib/preprocessing.py)
- [jaxnerf/README.md](jaxnerf/README.md)
- [jaxnerf/__init__.py](jaxnerf/__init__.py)
- [jaxnerf/configs/blender.yaml](jaxnerf/configs/blender.yaml)
- [jaxnerf/configs/demo.yaml](jaxnerf/configs/demo.yaml)
- [jaxnerf/configs/llff.yaml](jaxnerf/configs/llff.yaml)
- [jaxnerf/configs/llff_360.yaml](jaxnerf/configs/llff_360.yaml)
- [jaxnerf/eval.py](jaxnerf/eval.py)
- [jaxnerf/eval.sh](jaxnerf/eval.sh)
- [jaxnerf/example_data/imgs/r_0.png](jaxnerf/example_data/imgs/r_0.png)
- [jaxnerf/example_data/transforms_test.json](jaxnerf/example_data/transforms_test.json)
- [jaxnerf/example_data/transforms_train.json](jaxnerf/example_data/transforms_train.json)
- [jaxnerf/nerf/__init__.py](jaxnerf/nerf/__init__.py)
- [jaxnerf/nerf/datasets.py](jaxnerf/nerf/datasets.py)
- [jaxnerf/nerf/model_utils.py](jaxnerf/nerf/model_utils.py)
- [jaxnerf/nerf/models.py](jaxnerf/nerf/models.py)
- [jaxnerf/nerf/utils.py](jaxnerf/nerf/utils.py)
- [jaxnerf/requirements.txt](jaxnerf/requirements.txt)
- [jaxnerf/train.py](jaxnerf/train.py)
- [smurf/README.md](smurf/README.md)
- [smurf/apply_smurf.py](smurf/apply_smurf.py)
- [smurf/data/data_utils.py](smurf/data/data_utils.py)
- [smurf/data/dataset_locations.py](smurf/data/dataset_locations.py)
- [smurf/data/dataset_size_test.py](smurf/data/dataset_size_test.py)
- [smurf/data/flow_data_test.py](smurf/data/flow_data_test.py)
- [smurf/data/generic_flow_dataset.py](smurf/data/generic_flow_dataset.py)
- [smurf/data/kitti.py](smurf/data/kitti.py)
- [smurf/data/simple_dataset.py](smurf/data/simple_dataset.py)
- [smurf/data/sintel.py](smurf/data/sintel.py)
- [smurf/data/smurf_multiframe_dataset.py](smurf/data/smurf_multiframe_dataset.py)
- [smurf/data/spoof_dataset.py](smurf/data/spoof_dataset.py)
- [smurf/data_conversion_scripts/convert_flying_chairs_to_tf_records.py](smurf/data_conversion_scripts/convert_flying_chairs_to_tf_records.py)
- [smurf/data_conversion_scripts/convert_kitti_multiview_to_tf_records.py](smurf/data_conversion_scripts/convert_kitti_multiview_to_tf_records.py)
- [smurf/data_conversion_scripts/convert_sintel_to_tf_records.py](smurf/data_conversion_scripts/convert_sintel_to_tf_records.py)
- [smurf/smurf_evaluator.py](smurf/smurf_evaluator.py)
- [smurf/smurf_flags.py](smurf/smurf_flags.py)
- [smurf/smurf_plotting.py](smurf/smurf_plotting.py)
- [spin_spherical_cnns/README.md](spin_spherical_cnns/README.md)
- [tf3d/README.md](tf3d/README.md)
- [tf3d/base_ap_metric.py](tf3d/base_ap_metric.py)
- [tf3d/datasets/labelmaps/scannet20_instances_labelmap.pbtxt](tf3d/datasets/labelmaps/scannet20_instances_labelmap.pbtxt)
- [tf3d/datasets/labelmaps/scannet20_labelmap.pbtxt](tf3d/datasets/labelmaps/scannet20_labelmap.pbtxt)
- [tf3d/datasets/labelmaps/waymo_open_labelmap.pbtxt](tf3d/datasets/labelmaps/waymo_open_labelmap.pbtxt)
- [tf3d/doc/img/tf3d.png](tf3d/doc/img/tf3d.png)
- [tf3d/doc/img/tf3d_icon.png](tf3d/doc/img/tf3d_icon.png)
- [tf3d/doc/img/unet.png](tf3d/doc/img/unet.png)
- [tf3d/doc/models.md](tf3d/doc/models.md)
- [tf3d/doc/rio_dataset.md](tf3d/doc/rio_dataset.md)
- [tf3d/doc/scannet_dataset.md](tf3d/doc/scannet_dataset.md)
- [tf3d/doc/setup.md](tf3d/doc/setup.md)
- [tf3d/doc/tf3d_datasets.md](tf3d/doc/tf3d_datasets.md)
- [tf3d/doc/usage.md](tf3d/doc/usage.md)
- [tf3d/doc/waymo_open_dataset.md](tf3d/doc/waymo_open_dataset.md)
- [tf3d/instance_segmentation/metric.py](tf3d/instance_segmentation/metric.py)
- [tf3d/instance_segmentation/metric_test.py](tf3d/instance_segmentation/metric_test.py)
- [tf3d/instance_segmentation/postprocessor.py](tf3d/instance_segmentation/postprocessor.py)
- [tf3d/instance_segmentation/postprocessor_test.py](tf3d/instance_segmentation/postprocessor_test.py)
- [tf3d/layers/sparse_voxel_hourglass_test.py](tf3d/layers/sparse_voxel_hourglass_test.py)
- [tf3d/layers/sparse_voxel_net_utils_test.py](tf3d/layers/sparse_voxel_net_utils_test.py)
- [tf3d/layers/sparse_voxel_unet_test.py](tf3d/layers/sparse_voxel_unet_test.py)
- [tf3d/losses/box_prediction_losses_test.py](tf3d/losses/box_prediction_losses_test.py)
- [tf3d/losses/classification_losses_test.py](tf3d/losses/classification_losses_test.py)
- [tf3d/losses/metric_learning_losses_test.py](tf3d/losses/metric_learning_losses_test.py)
- [tf3d/losses/utils_test.py](tf3d/losses/utils_test.py)
- [tf3d/object_detection/metric.py](tf3d/object_detection/metric.py)
- [tf3d/object_detection/metric_test.py](tf3d/object_detection/metric_test.py)
- [tf3d/object_detection/postprocessor.py](tf3d/object_detection/postprocessor.py)
- [tf3d/object_detection/postprocessor_test.py](tf3d/object_detection/postprocessor_test.py)
- [tf3d/semantic_segmentation/metric_test.py](tf3d/semantic_segmentation/metric_test.py)
- [tf3d/utils/label_map_util.py](tf3d/utils/label_map_util.py)
- [tf3d/utils/label_map_util_test.py](tf3d/utils/label_map_util_test.py)
- [tf3d/utils/protos/string_int_label_map.proto](tf3d/utils/protos/string_int_label_map.proto)
- [uflow/uflow_plotting.py](uflow/uflow_plotting.py)
- [yobo/internal/ref_utils.py](yobo/internal/ref_utils.py)

</details>



The `google-research` repository contains a diverse collection of computer vision systems ranging from 3D scene understanding and neural rendering to advanced vision-language detection models. These systems leverage modern deep learning frameworks, primarily **TensorFlow 2** and **JAX/Flax**, to solve tasks like sparse 3D convolution, optical flow estimation, and open-vocabulary object detection.

## 3D Scene Understanding (TF3D)

**TF3D** is a specialized framework built on TensorFlow 2 and Keras for 3D perception tasks. It provides highly optimized kernels for **3D submanifold sparse convolutions**, which are essential for processing large-scale point clouds efficiently by only performing computations on non-empty voxels [tf3d/README.md:24-25]().

The framework supports three primary 3D tasks:
*   **3D Object Detection:** Localizing and identifying 3D bounding boxes in scenes [tf3d/README.md:8-9]().
*   **3D Semantic Segmentation:** Assigning semantic labels to individual points or voxels [tf3d/README.md:26-27]().
*   **3D Instance Segmentation:** Distinguishing between different object instances within the same semantic class [tf3d/README.md:26-27]().

TF3D includes a configurable **3D Sparse Voxel UNet** [tf3d/README.md:25-25]() as a backbone and provides data pipelines for major 3D datasets such as **Waymo Open Dataset**, **ScanNet**, and **Rio** [tf3d/README.md:27-28]().

For details, see [3D Scene Understanding (TF3D)](#8.1).

### System Architecture: TF3D Components
The following diagram illustrates the relationship between the core TF3D components and the dataset utilities.

```mermaid
graph TD
    subgraph "TF3D Framework"
        [SparseConvOp] --> [SparseVoxelNet]
        [SparseVoxelNet] --> [SparseVoxelUNet]
        [SparseVoxelUNet] --> [ObjectDetection]
        [SparseVoxelUNet] --> [SemanticSegmentation]
        [SparseVoxelUNet] --> [InstanceSegmentation]
    end

    subgraph "Data & Metrics"
        [DatasetUtils] --> [WaymoOpenDataset]
        [DatasetUtils] --> [ScanNetDataset]
        [LabelMapUtil] --> [MetricEvaluation]
    end

    [ObjectDetection] -.-> [BaseAPMetric]
    [InstanceSegmentation] -.-> [InstanceMetric]
```
Sources: [tf3d/README.md:24-28](), [tf3d/utils/label_map_util.py:1-20](), [tf3d/base_ap_metric.py:1-10]()

---

## Neural Radiance Fields and Rendering

Research in neural rendering focuses on representing 3D scenes as continuous functions, often optimized via differentiable rendering.

*   **JaxNeRF:** A high-performance implementation of Neural Radiance Fields (NeRF) using JAX and Flax. It utilizes a `NerfModel` consisting of coarse and fine MLPs [jaxnerf/nerf/models.py:34-37]() to perform volumetric rendering [jaxnerf/nerf/model_utils.py:165-180]().
*   **Dream Fields:** An extension that combines NeRF with CLIP to generate 3D objects from textual prompts [dreamfields/dreamfields/lib.py:16-17](). It uses an `EMA` (Exponential Moving Average) to track the scene origin [dreamfields/dreamfields/lib.py:95-95]() and optimizes a `total_loss` derived from CLIP image-text embeddings [dreamfields/dreamfields/lib.py:155-156]().
*   **SMURF:** A library for unsupervised optical flow estimation. It implements "Self-Teaching Multi-Frame Unsupervised RAFT" to learn motion between frames without ground-truth labels [smurf/README.md:1-3]().

For details, see [Neural Radiance Fields and Rendering](#8.2).

### Code Mapping: JaxNeRF Pipeline
This diagram maps the logical NeRF rendering steps to specific classes and functions in the `jaxnerf` package.

```mermaid
graph LR
    [InputRays] --> [sample_along_rays]
    [sample_along_rays] --> [posenc]
    [posenc] --> [MLP_Class]
    [MLP_Class] --> [volumetric_rendering]
    
    subgraph "jaxnerf/nerf/model_utils.py"
        [sample_along_rays]
        [posenc]
        [volumetric_rendering]
    end
    
    subgraph "jaxnerf/nerf/models.py"
        [NerfModel] -- "calls" --> [MLP_Class]
    end
```
Sources: [jaxnerf/nerf/models.py:34-187](), [jaxnerf/nerf/model_utils.py:28-180]()

---

## Vision-Language and Detection Models

The repository contains advanced research into "Open-Vocabulary" detection, where models can detect objects beyond the specific categories seen during training.

*   **DITO:** A region-centric image-language pretraining framework [fvlm/dito/README.md:1-3](). It is designed for open-vocabulary detection by aligning image regions with text embeddings.
*   **F-VLM:** A simplified approach for open-vocabulary detection using frozen CLIP models, allowing for zero-shot detection capabilities.
*   **Spin Spherical CNNs:** Research into rotation-equivariant vision models that can process spherical data or images with rotational invariance.

For details, see [Vision-Language and Detection Models](#8.3).

### Key Training Utilities
Vision-language models in this repository share common training infrastructure:

| Utility Function | File Path | Description |
| :--- | :--- | :--- |
| `TrainState` | [fvlm/utils/trainer_utils.py:56-56]() | Dataclass holding the optimizer and model state. |
| `maybe_log_progress` | [fvlm/utils/trainer_utils.py:64-90]() | Logs loss, learning rate, and gradient norms to TensorBoard. |
| `log_model_flops` | [fvlm/utils/trainer_utils.py:178-180]() | Computes and logs GFLOPs for the model architecture. |
| `Dataset` | [jaxnerf/nerf/datasets.py:60-65]() | Abstract base class for threaded dataset loading and ray generation. |

Sources: [fvlm/utils/trainer_utils.py:1-180](), [jaxnerf/nerf/datasets.py:60-90]()

---

