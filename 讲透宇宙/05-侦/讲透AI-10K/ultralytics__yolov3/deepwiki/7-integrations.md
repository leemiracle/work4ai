<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/yolov3 · page 7 Integrations · fetched 2026-11-19 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [utils/dataloaders.py](utils/dataloaders.py)
- [utils/downloads.py](utils/downloads.py)
- [utils/flask_rest_api/README.md](utils/flask_rest_api/README.md)
- [utils/loggers/__init__.py](utils/loggers/__init__.py)
- [utils/loggers/clearml/README.md](utils/loggers/clearml/README.md)
- [utils/loggers/comet/README.md](utils/loggers/comet/README.md)
- [utils/loggers/comet/__init__.py](utils/loggers/comet/__init__.py)
- [utils/segment/metrics.py](utils/segment/metrics.py)

</details>



This page documents how YOLOv3 integrates with external systems and platforms to enhance experiment tracking, dataset management, remote execution, hyperparameter optimization, and deployment. These integrations enable more efficient workflow management, collaboration, and model deployment in real-world applications.

For information about the training system, see [Training System](#2). For model export options, see [Model Export](#4.2).

## Overview of YOLOv3 Integration Systems

YOLOv3 offers several key integration points with external tools and platforms, allowing you to extend its capabilities beyond basic training and inference.

```mermaid
flowchart TB
    subgraph "YOLOv3 Core"
        train["Training System"]
        detect["Detection System"]
        val["Validation System"]
    end

    subgraph "Integration Layers"
        loggers["Experiment Tracking\n(utils/loggers)"]
        datasets["Dataset Integration"]
        deployment["Deployment Tools"]
        remote["Remote Execution"]
        hpo["Hyperparameter\nOptimization"]
    end

    subgraph "External Systems"
        direction LR
        tensorboard["TensorBoard"]
        wandb["Weights & Biases"]
        clearml["ClearML"]
        comet["Comet ML"]
        flask["Flask REST API"]
    end

    train --> loggers
    loggers --> tensorboard & wandb & clearml & comet
    
    datasets --> clearml & comet
    
    hpo --> clearml & comet
    
    remote --> clearml
    
    deployment --> flask
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef integration fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef external fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class train,detect,val core;
    class loggers,datasets,deployment,remote,hpo integration;
    class tensorboard,wandb,clearml,comet,flask external;
```

Sources: [utils/loggers/__init__.py:17-22](), [utils/loggers/clearml/README.md:3-19](), [utils/loggers/comet/README.md:5-18](), [utils/flask_rest_api/README.md:3-7]()

## Experiment Tracking Integrations

YOLOv3 supports multiple experiment tracking platforms that help you monitor training progress, visualize results, and compare experiments.

### Logger Architecture

The following diagram illustrates how various logging systems are initialized and integrated into the YOLOv3 training pipeline:

```mermaid
graph TD
    subgraph "Logger Initialization"
        loggers_init["Loggers.__init__()"]
        check_wandb["Check wandb availability"]
        check_clearml["Check clearml availability"]
        check_comet["Check comet_ml availability"]
        init_csv["Initialize CSV logging"]
        init_tb["Initialize TensorBoard"]
        init_wandb["Initialize WandbLogger"]
        init_clearml["Initialize ClearmlLogger"]
        init_comet["Initialize CometLogger"]
    end

    subgraph "Training Loop"
        on_train_batch_end["on_train_batch_end()"]
        on_val_end["on_val_end()"]
        on_fit_epoch_end["on_fit_epoch_end()"]
        on_train_end["on_train_end()"]
    end

    loggers_init --> check_wandb
    loggers_init --> check_clearml
    loggers_init --> check_comet
    loggers_init --> init_csv
    
    check_wandb --> |"if wandb available\nand 'wandb' in include"| init_wandb
    check_clearml --> |"if clearml available\nand 'clearml' in include"| init_clearml
    check_comet --> |"if comet_ml available\nand 'comet' in include"| init_comet
    loggers_init --> |"if 'tb' in include\nand not opt.evolve"| init_tb
    
    on_train_batch_end --> |"Log batch metrics"| log_batch["Log to active loggers"]
    on_val_end --> |"Log validation results"| log_val["Log to active loggers"]
    on_fit_epoch_end --> |"Log epoch results"| log_epoch["Log to active loggers"]
    on_train_end --> |"Log final model\nand results"| log_end["Log to active loggers"]
```

Sources: [utils/loggers/__init__.py:65-144](), [utils/loggers/__init__.py:158-331]()

### Supported Platforms

YOLOv3 integrates with the following experiment tracking platforms:

| Platform | Purpose | Key Features | Environment Variables |
|----------|---------|--------------|----------------------|
| **CSV** (default) | Basic metric logging | Stores metrics in results.csv | Always enabled |
| **TensorBoard** | Local visualization | Real-time metric graphs, model architecture visualization | N/A |
| **Weights & Biases** | Cloud-based experiment tracking | Project management, experiment comparison, artifact storage | `WANDB_API_KEY`, `WANDB_PROJECT` |
| **ClearML** | MLOps platform | Experiment tracking, dataset versioning, remote execution | N/A |
| **Comet ML** | Experiment management | Hyperparameter tracking, model comparison, dataset versioning | `COMET_API_KEY`, `COMET_PROJECT_NAME` |

Sources: [utils/loggers/__init__.py:17-18](), [utils/loggers/__init__.py:96-143]()

### Setting Up Experiment Tracking

The logger system in YOLOv3 is designed to be modular, allowing you to use multiple logging platforms simultaneously. Loggers are initialized in the `Loggers` class in [utils/loggers/__init__.py:65-143]().

To enable or disable specific loggers, use the `--include` command-line argument, which accepts a comma-separated list of logger names:

```bash
python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --include tb,wandb
```

#### Tracked Information

YOLOv3 automatically logs the following information to enabled platforms:

- **Hyperparameters**: Model configuration, batch size, image size, learning rates, etc.
- **Training Metrics**: Box loss, object loss, classification loss
- **Validation Metrics**: Precision, recall, mAP@0.5, mAP@0.5:0.95
- **Performance Visualizations**: Confusion matrix, PR curves, F1 curves
- **Sample Predictions**: Example detections on validation images
- **Model Checkpoints**: Saved model weights (configurable)

Sources: [utils/loggers/__init__.py:79-93](), [utils/loggers/__init__.py:184-246](), [utils/loggers/clearml/README.md:74-85](), [utils/loggers/comet/README.md:74-81]()

## ClearML Integration

ClearML is an open-source MLOps platform that provides experiment tracking, dataset management, and remote execution capabilities.

### Setup and Configuration

1. Install the ClearML package:
   ```bash
   pip install clearml>=1.2.0
   ```

2. Connect to ClearML server (hosted service or self-hosted):
   ```bash
   clearml-init
   ```

3. ClearML integration is automatically enabled when the package is installed. If needed, you can explicitly include it:
   ```bash
   python train.py --img 640 --batch 16 --epochs 3 --data coco128.yaml --weights yolov3.pt --include clearml
   ```

Sources: [utils/loggers/clearml/README.md:22-46](), [utils/loggers/clearml/README.md:48-57]()

### Dataset Management with ClearML

ClearML allows versioning and sharing datasets between team members and across environments.

To upload a dataset to ClearML:

1. Ensure your dataset follows the standard YOLO structure with a YAML configuration file
2. Use the `clearml-data` command:
   ```bash
   cd ../datasets/coco128
   clearml-data sync --project "YOLO Datasets" --name coco128 --folder .
   ```

To use a ClearML dataset in training:

```bash
python train.py --img 640 --batch 16 --epochs 3 --data clearml://<your_dataset_id> --weights yolov3.pt
```

Sources: [utils/loggers/clearml/README.md:90-150]()

### Remote Execution with ClearML

ClearML Agent allows executing YOLOv3 training jobs on remote machines:

1. Set up ClearML Agent on a remote machine:
   ```bash
   clearml-agent daemon --queue <queue_name>
   ```

2. Modify your script to enqueue tasks for remote execution:
   ```python
   # Add to train.py after logger initialization
   if loggers.clearml:
       loggers.clearml.task.execute_remotely(queue_name="my_queue")
   ```

Sources: [utils/loggers/clearml/README.md:171-224]()

## Comet ML Integration

Comet ML is an experiment tracking platform that helps track, compare, explain, and optimize experiments and models.

### Setup and Configuration

1. Install Comet ML:
   ```bash
   pip install comet_ml
   ```

2. Configure Comet ML credentials using either:
   - Environment variables:
     ```bash
     export COMET_API_KEY=YOUR_API_KEY
     export COMET_PROJECT_NAME=YOUR_PROJECT_NAME
     ```
   - `.comet.config` file:
     ```
     [comet]
     api_key=YOUR_API_KEY
     project_name=YOUR_PROJECT_NAME
     ```

3. Run training normally - Comet ML logging will be active if properly configured:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt
   ```

Sources: [utils/loggers/comet/README.md:20-58](), [utils/loggers/comet/__init__.py:18-26](), [utils/loggers/comet/__init__.py:36-58]()

### Customizing Comet ML Logging

Comet ML logging can be customized using environment variables:

```bash
# Set offline mode (no internet connection required)
export COMET_MODE=offline

# Log model predictions with bounding boxes (enabled by default)
export COMET_LOG_PREDICTIONS=true

# Set the maximum number of prediction images to log
export COMET_MAX_IMAGE_UPLOADS=100

# Log per-class metrics
export COMET_LOG_PER_CLASS_METRICS=true
```

To log model predictions during validation, use the `--bbox_interval` argument:

```bash
python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --bbox_interval 2
```

Sources: [utils/loggers/comet/README.md:93-153](), [utils/loggers/comet/__init__.py:38-58]()

### Dataset Management with Comet ML

Upload your dataset to Comet ML as an artifact:

```bash
python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --upload_dataset
```

To use a dataset stored in Comet ML:

```yaml
# In your dataset YAML file
path: "comet://<workspace name>/<artifact name>:<version>"
train: images/train
val: images/val
```

Sources: [utils/loggers/comet/README.md:168-215](), [utils/loggers/comet/__init__.py:249-261](), [utils/loggers/comet/__init__.py:351-406]()

## Weights & Biases (W&B) Integration

Weights & Biases is a machine learning experiment tracking platform that helps track experiments, visualize results, and collaborate with team members.

### Setup and Configuration

1. W&B integration is automatically initialized if the package is installed and credentials are set up:
   ```bash
   pip install wandb
   wandb login
   ```

2. Run training with W&B enabled:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --include wandb
   ```

Sources: [utils/loggers/__init__.py:30-43](), [utils/loggers/__init__.py:111-116]()

## TensorBoard Integration

TensorBoard provides local visualization of training metrics and model architecture.

### Setup and Configuration

1. TensorBoard integration is automatically initialized if the package is installed:
   ```bash
   pip install tensorboard
   ```

2. Run training with TensorBoard enabled (enabled by default):
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --include tb
   ```

3. Start TensorBoard to view the results:
   ```bash
   tensorboard --logdir runs/train
   ```

Sources: [utils/loggers/__init__.py:20-29](), [utils/loggers/__init__.py:104-109]()

## Flask REST API Integration

YOLOv3 includes a Flask-based REST API for serving predictions over HTTP.

```mermaid
sequenceDiagram
    participant Client
    participant FlaskAPI as "Flask REST API"
    participant YOLOv3 as "YOLOv3 Model"
    
    Client->>FlaskAPI: POST /v1/object-detection/yolov3<br>(with image)
    FlaskAPI->>YOLOv3: Load model (if first request)
    FlaskAPI->>YOLOv3: Preprocess image
    YOLOv3->>FlaskAPI: Prediction results
    FlaskAPI->>FlaskAPI: Format JSON response
    FlaskAPI->>Client: JSON response with detections
```

### Setup and Configuration

1. Install required packages:
   ```bash
   pip install Flask torch torchvision
   ```

2. Start the API server:
   ```bash
   python utils/flask_rest_api/restapi.py --port 5000
   ```

3. Send prediction requests:
   ```bash
   curl -X POST -F image=@path/to/image.jpg 'http://localhost:5000/v1/object-detection/yolov3'
   ```

4. The API returns detection results in JSON format:
   ```json
   [
     {
       "class": 0,
       "confidence": 0.8900438547,
       "height": 0.9318675399,
       "name": "person",
       "width": 0.3264600933,
       "xcenter": 0.7438579798,
       "ycenter": 0.5207948685
     }
   ]
   ```

Sources: [utils/flask_rest_api/README.md:3-96]()

## Integration Architecture

The following diagram shows how the integration systems are initialized and used within the YOLOv3 codebase:

```mermaid
graph TD
    subgraph "Training Entry Point"
        train_main["train.py:main()"]
        train_init["Initialize training"]
        loggers_init["Loggers.__init__()\nutils/loggers/__init__.py"]
    end
    
    subgraph "Logger Components"
        csv_log["CSV Logger"]
        tb_log["TensorBoard\nSummaryWriter"]
        wandb_log["WandbLogger\nwandb_utils.py"]
        clearml_log["ClearmlLogger\nclearml_utils.py"]
        comet_log["CometLogger\ncomet/__init__.py"]
    end
    
    subgraph "Callback Methods"
        on_pretrain["on_pretrain_routine_end()"]
        on_batch["on_train_batch_end()"]
        on_val["on_val_end()"]
        on_epoch["on_fit_epoch_end()"]
        on_train_end["on_train_end()"]
    end
    
    train_main --> train_init
    train_init --> loggers_init
    
    loggers_init --> csv_log
    loggers_init --> |"if 'tb' in include"| tb_log
    loggers_init --> |"if wandb and 'wandb' in include"| wandb_log
    loggers_init --> |"if clearml and 'clearml' in include"| clearml_log
    loggers_init --> |"if comet_ml and 'comet' in include"| comet_log
    
    train_init --> on_pretrain
    train_init --> on_batch
    train_init --> on_val
    train_init --> on_epoch
    train_init --> on_train_end
    
    on_pretrain --> dataset_upload["Upload dataset artifacts\n(if enabled)"]
    on_batch --> log_metrics["Log batch metrics\n(if enabled)"]
    on_val --> log_val["Log validation metrics\nConfusion matrix\nPrediction examples"]
    on_epoch --> log_epoch["Log epoch metrics\nUpdate best results"]
    on_train_end --> log_final["Log final model\nand results"]
    
    dataset_upload --> |"ClearML/Comet"| remote_datasets["Remote dataset storage"]
    log_metrics --> |"All enabled loggers"| metrics_db["Metrics storage"]
    log_val --> |"All enabled loggers"| val_viz["Validation visualizations"]
    log_epoch --> |"All enabled loggers"| epoch_metrics["Epoch metrics storage"]
    log_final --> |"All enabled loggers"| model_registry["Model registry"]
```

Sources: [utils/loggers/__init__.py:65-143](), [utils/loggers/__init__.py:158-331](), [utils/loggers/comet/__init__.py:66-556]()

## Hyperparameter Optimization

Both ClearML and Comet ML provide hyperparameter optimization (HPO) capabilities that integrate with YOLOv3.

### ClearML Hyperparameter Optimization

1. Edit the HPO script at `utils/loggers/clearml/hpo.py` with your template task ID
2. Run the script:
   ```bash
   python utils/loggers/clearml/hpo.py
   ```

Sources: [utils/loggers/clearml/README.md:152-170]()

### Comet ML Hyperparameter Optimization

1. Create a JSON configuration file for your sweep:
   ```json
   {
     "spec": {
       "maxCombo": 10,
       "objective": "minimize",
       "metric": "metrics/mAP_0.5",
       "algorithm": "bayes",
       "parameters": {
         "lr0": { "type": "float", "min": 0.001, "max": 0.01 },
         "momentum": { "type": "float", "min": 0.85, "max": 0.95 }
       }
     },
     "name": "YOLOv3 Hyperparameter Sweep",
     "trials": 1
   }
   ```

2. Run the sweep:
   ```bash
   python utils/loggers/comet/hpo.py --comet_optimizer_config config.json
   ```

Sources: [utils/loggers/comet/README.md:226-267]()

## Summary of Integration Capabilities

The following table summarizes the key capabilities of each integration platform:

| Feature | TensorBoard | W&B | ClearML | Comet ML | Flask API |
|---------|------------|------|---------|----------|-----------|
| Experiment Tracking | ✓ | ✓ | ✓ | ✓ | - |
| Metric Visualization | ✓ | ✓ | ✓ | ✓ | - |
| Model Registry | - | ✓ | ✓ | ✓ | - |
| Dataset Versioning | - | ✓ | ✓ | ✓ | - |
| Remote Execution | - | - | ✓ | - | - |
| Hyperparameter Optimization | - | - | ✓ | ✓ | - |
| Collaboration | - | ✓ | ✓ | ✓ | - |
| Model Deployment | - | - | - | - | ✓ |

Sources: [utils/loggers/__init__.py:17-22](), [utils/loggers/clearml/README.md:11-19](), [utils/loggers/comet/README.md:11-18](), [utils/flask_rest_api/README.md:3-7]()

---

