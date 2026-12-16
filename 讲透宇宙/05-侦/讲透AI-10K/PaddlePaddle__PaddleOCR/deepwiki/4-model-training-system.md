<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 4 Model Training System · fetched 2026-11-19 -->

# Model Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/data/imaug/__init__.py](ppocr/data/imaug/__init__.py)
- [ppocr/data/imaug/label_ops.py](ppocr/data/imaug/label_ops.py)
- [ppocr/data/imaug/rec_img_aug.py](ppocr/data/imaug/rec_img_aug.py)
- [ppocr/losses/__init__.py](ppocr/losses/__init__.py)
- [ppocr/modeling/backbones/__init__.py](ppocr/modeling/backbones/__init__.py)
- [ppocr/modeling/heads/__init__.py](ppocr/modeling/heads/__init__.py)
- [ppocr/postprocess/__init__.py](ppocr/postprocess/__init__.py)
- [ppocr/postprocess/rec_postprocess.py](ppocr/postprocess/rec_postprocess.py)
- [ppocr/utils/save_load.py](ppocr/utils/save_load.py)
- [tools/eval.py](tools/eval.py)
- [tools/export_model.py](tools/export_model.py)
- [tools/infer_det.py](tools/infer_det.py)
- [tools/infer_rec.py](tools/infer_rec.py)
- [tools/program.py](tools/program.py)
- [tools/train.py](tools/train.py)

</details>



The Model Training System provides the complete infrastructure for training, evaluating, and exporting OCR and document AI models within PaddleOCR. It orchestrates the end-to-end training lifecycle across diverse hardware devices, managing data loading, model architecture construction, multi-task loss calculation, optimizer scheduling, mixed precision training (AMP), and knowledge distillation.

For information on downstream model deployment, see [Deployment and Inference](#6). For specific algorithmic details and child topics, refer to the respective child pages linked below.

---

## 4.1 Training Infrastructure and Orchestration

Training execution is centrally orchestrated via `tools/program.py` and `tools/train.py`. The infrastructure handles device capability validation, distributed parallel environment initialization (`paddle.distributed`), automatic mixed precision (AMP) state tracking, and signal handling for graceful interruption.

```mermaid
graph TB
    subgraph "Natural Language Space"
        [TrainingOrchestration]["Training Orchestration"]
        [DeviceSetup]["Device Configuration"]
        [DistributedEnv]["Distributed Setup"]
    end
    
    subgraph "Code Entity Space"
        [TrainScript]["tools/train.py:main()"]
        [ProgramModule]["tools/program.py"]
        [CheckDeviceFunc]["tools/program.py:check_device()"]
        [DistInit]["paddle.distributed.init_parallel_env()"]
    end
    
    [TrainingOrchestration] --> [TrainScript]
    [TrainingOrchestration] --> [ProgramModule]
    [DeviceSetup] --> [CheckDeviceFunc]
    [DistributedEnv] --> [DistInit]
```

Sources: `tools/train.py:46-51]`, `tools/program.py:44-115]`, `tools/program.py:118-178]`

For details, see [Training Infrastructure and Orchestration](#4.1).

---

## 4.2 Model Architecture Building

Models are dynamically constructed through `ppocr.modeling.architectures.build_model()`. The system decomposes vision and text architectures into interchangeable components: backbones, necks, and heads. Backbone instantiation is managed by `build_backbone()` supporting variants like MobileNet, ResNet, PPLCNet, and SVTR [ppocr/modeling/backbones/__init__.py:18-156](). Recognition models dynamically scale output channels according to character dictionary sizes defined in post-processing configurations [tools/train.py:76-140]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        [ModelBuilding]["Model Architecture Building"]
        [BackboneSelection]["Backbone Selection"]
        [HeadConfiguration]["Dynamic Head Channels"]
    end
    
    subgraph "Code Entity Space"
        [BuildModelFunc]["ppocr.modeling.architectures.build_model()"]
        [BuildBackboneFunc]["ppocr.modeling.backbones.build_backbone()"]
        [TrainScriptMain]["tools/train.py:main()"]
    end
    
    [ModelBuilding] --> [BuildModelFunc]
    [BackboneSelection] --> [BuildBackboneFunc]
    [HeadConfiguration] --> [TrainScriptMain]
```

Sources: `tools/train.py:76-140]`, `ppocr/modeling/backbones/__init__.py:18-156]`

For details, see [Model Architecture Building](#4.2).

---

## 4.3 Data Processing Pipeline

The data processing pipeline manages dataset reading, operator chaining, and stochastic augmentation. Datasets such as `SimpleDataSet` and `LMDBDataSet` feed raw samples into transformation workflows built via `create_operators()` [ppocr/data/imaug/__init__.py:79-96](). Augmentation strategies include spatial distortions (`RecAug`), color jittering, and text-line composition (`RecConAug`) [ppocr/data/imaug/rec_img_aug.py:35-146]().

Sources: `ppocr/data/imaug/__init__.py:68-96]`, `ppocr/data/imaug/rec_img_aug.py:35-193]`, `ppocr/data/imaug/label_ops.py:36-80]`

For details, see [Data Processing Pipeline](#4.3).

---

## 4.4 Training Loop and Optimization

The core optimization workflow iterates through dataloader batches, computes forward losses, performs backward propagation, and updates weights using configured optimizers and learning rate schedulers. Gradient scaling (`paddle.amp.GradScaler`) stabilizes mixed precision training, while model parameters are periodically checkpointed and evaluated [tools/eval.py:131-152]().

Sources: `tools/train.py:161-164]`, `tools/eval.py:131-152]`, `tools/program.py:180-193]`

For details, see [Training Loop and Optimization](#4.4).

---

## 4.5 Loss Functions and Metrics

Model training utilizes task-specific loss functions instantiated via `build_loss()` (e.g., CTCLoss, DBLoss, and multi-head distillation losses) [tools/train.py:159-159](). Evaluation metrics are constructed via `build_metric()` to compute accuracy, edit distance, mean average precision, or Tree-Edit-Distance-based Similarity (TEDS) for table structures.

Sources: `tools/train.py:159-160]`, `tools/eval.py:128-129]`

For details, see [Loss Functions and Metrics](#4.5).

---

## 4.6 Model Configuration Files

All training runs are parameterized by YAML configuration files. The configuration system utilizes `ArgsParser` and `merge_config()` to parse files and override parameters dynamically via command-line `-o` flags [tools/program.py:44-115](). These files define global variables, network architectures, loss parameters, optimizers, and dataset paths.

Sources: `tools/program.py:44-115]`

For details, see [Model Configuration Files](#4.6).

---

## 4.7 Model Checkpointing and Export

Model persistence is handled by `ppocr.utils.save_load.load_model()` and `save_model()`, which manage checkpoints, optimizer states, and exponential moving average (EMA) weights [ppocr/utils/save_load.py:66-174](). Trained models can be exported into optimized inference models via `tools/export_model.py` and `export()` [tools/export_model.py:28-34]().

Sources: `tools/export_model.py:28-34]`, `ppocr/utils/save_load.py:66-174]`, `tools/program.py:35-41]`

For details, see [Model Checkpointing and Export](#4.7).

---

## 4.8 Knowledge Distillation

PaddleOCR supports knowledge distillation training modes where the architecture is configured as `Distillation`. In this mode, teacher and student networks are trained simultaneously, coordinating multi-head output decoders and specialized distillation loss functions (e.g., `DistillationSARLoss`) [tools/train.py:82-112]().

Sources: `tools/train.py:82-112]`, `tools/eval.py:48-69]`

For details, see [Knowledge Distillation](#4.8).

---

## 4.9 Specialized Task Training (KIE, E2E, Table)

Specialized domains require custom training pipelines. Key Information Extraction (KIE) supports LayoutXLM (SER/RE) and SDMGR; end-to-end text spotting utilizes algorithms like PGNet; table recognition relies on specialized structure models and post-processing decoders [ppocr/postprocess/__init__.py:51-64]().

Sources: `ppocr/postprocess/__init__.py:51-64]`, `ppocr/modeling/backbones/__init__.py:122-145]`

For details, see [Specialized Task Training (KIE, E2E, Table)](#4.9).

---

