<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/mcunet · page 3 Evaluation Tools · fetched 2026-11-22 -->

# Evaluation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_det.py](eval_det.py)
- [eval_tflite.py](eval_tflite.py)
- [eval_torch.py](eval_torch.py)

</details>



The MCUNet framework provides a comprehensive set of tools for evaluating the performance of neural network models on microcontroller targets. This page documents the evaluation tools available in the codebase, their purpose, and usage instructions. These tools enable users to measure model accuracy across different model formats and visualize detection results.

For information about available pre-trained models, see [Model Zoo](#2). For detailed instructions on deploying models to microcontrollers, see the TinyEngine documentation.

## Overview of Evaluation Tools

MCUNet provides three main evaluation tools, each designed for a specific evaluation purpose:

1. **PyTorch Model Evaluation** ([eval_torch.py]()) - Evaluates the accuracy of floating-point (fp32) PyTorch models
2. **TFLite Model Evaluation** ([eval_tflite.py]()) - Evaluates the accuracy of quantized integer (int8) TFLite models
3. **Person Detection Demo** ([eval_det.py]()) - Demonstrates and visualizes person detection capability

The evaluation tools interface with the Model Zoo to access pre-trained models and produce various metrics and visualizations.

```mermaid
graph TD
    ModelZoo["ModelZoo\n(model_zoo.py)"]
    
    eval_torch["eval_torch.py\n(PyTorch fp32 evaluation)"]
    eval_tflite["eval_tflite.py\n(TFLite int8 evaluation)"]
    eval_det["eval_det.py\n(Person detection demo)"]
    
    PyTorchModel["PyTorch fp32 models"]
    TFLiteModel["TFLite int8 models"]
    DetectionModel["Person detection model"]
    
    Dataset["Validation Dataset\n(ImageNet/VWW)"]
    SampleImage["Sample Image\n(person_det.jpg)"]
    
    AccuracyTorch["PyTorch Accuracy\n(Top-1, Top-5)"]
    AccuracyTFLite["TFLite Accuracy\n(Top-1)"]
    DetectionVis["Detection Visualization\n(person_det_vis.jpg)"]
    
    ModelZoo -- "build_model()" --> PyTorchModel
    ModelZoo -- "download_tflite()" --> TFLiteModel
    ModelZoo -- "download_tflite('person-det')" --> DetectionModel
    
    PyTorchModel --> eval_torch
    TFLiteModel --> eval_tflite
    DetectionModel --> eval_det
    
    Dataset --> eval_torch
    Dataset --> eval_tflite
    SampleImage --> eval_det
    
    eval_torch --> AccuracyTorch
    eval_tflite --> AccuracyTFLite
    eval_det --> DetectionVis
```

**Evaluation Tools Workflow Diagram**

Sources: [README.md:67-79](), [eval_torch.py](), [eval_tflite.py](), [eval_det.py]()

## Common Command Line Arguments

The evaluation tools share several common command-line arguments:

| Argument | Description | Default Value | Used In |
|----------|-------------|---------------|---------|
| `--net_id` | Model identifier from the Model Zoo | (Required) | All tools |
| `--dataset` | Dataset to evaluate on (imagenet/vww) | imagenet | eval_torch.py, eval_tflite.py |
| `--data-dir` | Path to validation data | /dataset/imagenet/val | eval_torch.py, eval_tflite.py |
| `--batch-size` | Input batch size | 128 (torch), 256 (tflite) | eval_torch.py, eval_tflite.py |
| `--workers` | Number of data loading workers | 8 (torch), 16 (tflite) | eval_torch.py, eval_tflite.py |
| `--image_path` | Path to sample input image | assets/sample_images/person_det.jpg | eval_det.py |

Sources: [eval_torch.py:16-26](), [eval_tflite.py:17-26](), [eval_det.py:16-20]()

## PyTorch Model Evaluation

The PyTorch evaluation script ([eval_torch.py]()) provides a way to evaluate the floating-point (fp32) versions of models. It measures both top-1 and top-5 accuracy on the specified dataset.

### Usage Example

```bash
python eval_torch.py --net_id mcunet-in2 --dataset imagenet --data-dir PATH/TO/DATA/val
```

### PyTorch Evaluation Process

```mermaid
flowchart TD
    Start["Start eval_torch.py"] --> ParseArgs["Parse arguments\n--net_id, --dataset, etc."]
    ParseArgs --> BuildModel["build_model(net_id, pretrained=True)\nFrom model_zoo.py"]
    BuildModel --> MoveToDevice["Move model to device\nmodel.to(device)"]
    MoveToDevice --> LoadData["Load validation data\nbuild_val_data_loader(resolution)"]
    LoadData --> ProfileModel["Profile model\ncount_net_flops()\ncount_parameters()"]
    ProfileModel --> RunValidation["Run validation\nvalidate(model, val_loader)"]
    
    subgraph ValidationProcess["validate() function"]
        InitMetrics["Initialize metrics\nAverageMeter()"] --> LoadBatch["Load next batch"]
        LoadBatch --> MoveDataToDevice["Move data to device\ndata.to(device)"]
        MoveDataToDevice --> ForwardPass["Forward pass\nmodel(data)"]
        ForwardPass --> CalcMetrics["Calculate metrics\naccuracy(output, target, topk=(1,))"]
        CalcMetrics --> UpdateMetrics["Update metrics"]
        UpdateMetrics --> CheckDone{"All batches\nprocessed?"}
        CheckDone -- "No" --> LoadBatch
        CheckDone -- "Yes" --> ReturnAcc["Return accuracy"]
    end
    
    RunValidation --> ValidationProcess
    ValidationProcess --> PrintResults["Print results\n'Accuracy: {:.2f}%'"]
    PrintResults --> End["End"]
```

**PyTorch Evaluation Workflow Diagram**

Sources: [eval_torch.py:58-76](), [eval_torch.py:79-92]()

## TFLite Model Evaluation

The TFLite evaluation script ([eval_tflite.py]()) is used to evaluate the quantized integer (int8) models. This evaluation is important because quantized models may have slight accuracy degradation compared to their floating-point counterparts, but they are what will actually run on microcontrollers.

### Performance Optimization

The TFLite evaluator uses two key optimizations to speed up the evaluation process:
1. It caches the entire validation dataset in memory to reduce data loading time
2. It leverages multiprocessing for parallel inference across multiple CPU cores

### Usage Example

```bash
python eval_tflite.py --net_id mcunet-in2 --dataset imagenet --data-dir PATH/TO/DATA/val
```

### TFLite Evaluation Process

```mermaid
flowchart TD
    Start["Start eval_tflite.py"] --> ParseArgs["Parse arguments\n--net_id, --dataset, etc."]
    ParseArgs --> DownloadModel["Download TFLite model\ndownload_tflite(net_id)"]
    DownloadModel --> InitInterpreter["Initialize TFLite interpreter\ntf.lite.Interpreter()"]
    InitInterpreter --> GetDetails["Get input & output details"]
    GetDetails --> GetRes["Get input resolution\ninput_shape[1]"]
    GetRes --> PrepareDataset["Prepare validation dataset\nget_val_dataset(resolution)"]
    PrepareDataset --> CacheDataset["Cache dataset in memory\nval_loader_cache = [v for v in val_loader]"]
    
    CacheDataset --> CreatePool["Create worker pool\nPool(n_thread=32)"]
    CreatePool --> ParallelEval["Parallel evaluation\nimap_unordered(eval_image, val_loader_cache)"]
    
    subgraph EvalImageFunc["eval_image() function"]
        GetData["Get image and target"] --> Preprocess["Preprocess image\n(image_np*255-128).astype(np.int8)"]
        Preprocess --> SetInput["Set input tensor\ninterpreter.set_tensor()"]
        SetInput --> Invoke["Invoke interpreter\ninterpreter.invoke()"]
        Invoke --> GetOutput["Get output tensor\ninterpreter.get_tensor()"]
        GetOutput --> CheckCorrect["Check prediction\ntorch.argmax(output) == target"]
        CheckCorrect --> ReturnCorrect["Return is_correct"]
    end
    
    ParallelEval --> EvalImageFunc
    EvalImageFunc --> CollectResults["Collect results\ncorrectness.append(correct)"]
    CollectResults --> CalcAccuracy["Calculate top-1 accuracy\nsum(correctness)/len(correctness)*100"]
    CalcAccuracy --> PrintResults["Print results\n'top1: {:.2f}%'"]
    PrintResults --> End["End"]
```

**TFLite Evaluation Workflow Diagram**

Sources: [eval_tflite.py:54-68](), [eval_tflite.py:71-110]()

## Person Detection Demo

The person detection demo ([eval_det.py]()) provides a way to visualize object detection capabilities of MCUNet models. It uses a pre-trained person detection model to identify people in images.

### Usage Example

```bash
python eval_det.py
```

By default, it runs on a sample image located at `assets/sample_images/person_det.jpg` and produces visualization output at `assets/sample_images/person_det_vis.jpg`.

### Detection Components

The detection system utilizes two main components for post-processing:

1. **YOLO Output Processing** - Implemented in `Yolo3Output` class, processes raw model outputs at multiple scales
2. **Non-Maximum Suppression** - Implemented in `MergeNMS` class, filters redundant detections

```mermaid
flowchart TD
    Start["Start eval_det.py"] --> ParseArgs["Parse arguments\n--image_path"]
    ParseArgs --> DownloadModel["Download TFLite model\ndownload_tflite('person-det')"]
    DownloadModel --> InitInterpreter["Initialize TFLite interpreter"]
    
    InitInterpreter --> BuildHelper["Build detection helper\nbuild_det_helper()"]
    
    subgraph BuildHelperFunc["build_det_helper() function"]
        BuildNMS["Build NMS layer\nMergeNMS.build_from_config()"] --> BuildYOLO["Build YOLO output layers\nYolo3Output()"]
        BuildYOLO --> ReturnHelpers["Return nms_layer, output_layers"]
    end
    
    BuildHelper --> GetDetails["Get input & output details"]
    GetDetails --> GetRes["Get input resolution\ninput_shape[1:3]"]
    GetRes --> LoadImage["Load sample image\nload_example_image()"]
    LoadImage --> PreprocessImage["Preprocess image\n(image_np/255)*2-1"]
    PreprocessImage --> RunInference["Run inference\neval_image(image)"]
    
    subgraph EvalImageFunc["eval_image() function"]
        SetTensor["Set input tensor"] --> Invoke["Invoke interpreter\ninterpreter.invoke()"]
        Invoke --> GetOutputs["Get output tensors"]
        GetOutputs --> ProcessYOLO["Process with YOLO layers\noutput_layer(output)"]
        ProcessYOLO --> ApplyNMS["Apply NMS\nnms_layer(outputs)"]
        ApplyNMS --> FilterBoxes["Filter boxes by threshold\nscores > 0.3"]
        FilterBoxes --> DrawBoxes["Draw bounding boxes\nimage_draw.rectangle()"]
        DrawBoxes --> SaveImage["Save visualization"]
    end
    
    RunInference --> EvalImageFunc
    EvalImageFunc --> End["End"]
```

**Person Detection Workflow Diagram**

Sources: [eval_det.py:25-60](), [eval_det.py:63-80](), [eval_det.py:83-100]()

## Model Evaluation Process

The three evaluation tools provide a complete pipeline for assessing model performance at different stages:

1. **PyTorch Evaluation** - Provides the baseline floating-point accuracy
2. **TFLite Evaluation** - Measures the impact of quantization on accuracy
3. **Detection Demo** - Visually demonstrates the model's performance on real images

This workflow allows researchers and developers to understand the trade-offs between model size, computational requirements, and accuracy in the context of microcontroller deployment.

```mermaid
flowchart LR
    PyTorchModel["PyTorch fp32 Model"] --> EvalTorch["eval_torch.py"]
    EvalTorch --> PyTorchAccuracy["fp32 Accuracy"]
    
    PyTorchModel --> Quantization["Quantization\nProcess"]
    Quantization --> TFLiteModel["TFLite int8 Model"]
    TFLiteModel --> EvalTFLite["eval_tflite.py"]
    EvalTFLite --> TFLiteAccuracy["int8 Accuracy"]
    
    TFLiteModel --> MCUDeployment["MCU Deployment\n(TinyEngine)"]
    
    TFLiteDetModel["Person Detection\nTFLite Model"] --> EvalDet["eval_det.py"]
    EvalDet --> VisualResults["Visual Detection\nResults"]
    
    CompareAccuracy["Compare Accuracies\nQuantization Impact"] --- PyTorchAccuracy
    CompareAccuracy --- TFLiteAccuracy
```

**Overall Model Evaluation Process**

Sources: [README.md:67-79](), [README.md:86-109]()

## Adding Custom Evaluation Scripts

If you need to evaluate models on custom datasets or with specialized metrics, you can create new evaluation scripts following the patterns established in the existing tools:

1. Import necessary models from the Model Zoo
2. Load or prepare your evaluation dataset
3. Run inference on the dataset
4. Calculate and report your metrics

The key interfaces to use from the Model Zoo are:
- `build_model(net_id, pretrained=True)` - For PyTorch models
- `download_tflite(net_id)` - For TFLite models

Sources: [README.md:55-64]()

---

