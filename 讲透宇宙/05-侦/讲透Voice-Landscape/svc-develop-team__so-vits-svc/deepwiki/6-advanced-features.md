<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 6 Advanced Features · fetched 2026-12-09 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This page documents the advanced capabilities of the so-vits-svc system that can significantly enhance voice conversion quality and flexibility. These features go beyond the basic conversion functionality and provide tools for addressing common issues in voice conversion, such as electrical artifacts, timbre leakage, and enabling creative voice modeling techniques.

For basic inference usage, see [Inference](#5). For model architecture details, see [Model Components](#7).

## Shallow Diffusion

Shallow diffusion is a post-processing technique that can significantly improve the quality of synthesized audio by reducing electrical artifacts often found in neural voice conversion.

### Overview

Shallow diffusion uses an additional diffusion model to refine the output from the main SVC model. Unlike a complete diffusion process that would start from pure noise, shallow diffusion begins from an initial prediction (from the SoVITS model) and applies only a partial diffusion process to refine it.

```mermaid
flowchart LR
    subgraph "Shallow Diffusion Process"
        direction LR
        input["Input Audio"] --> feat["Feature Extraction"]
        feat --> sovits["SoVITS Model"]
        sovits --> initial["Initial Prediction"]
        initial --> diffusion["Diffusion Refinement"]
        diffusion --> output["Refined Output"]
    end
    
    subgraph "Diffusion Components"
        direction TB
        noise["Noise Schedule"] --> diffModel["Diffusion Model"]
        ksteps["k-step Process"] --> diffModel
    end
    
    diffusion -.-> diffModel
```

Sources: [README.md:72-73]()

### Training the Diffusion Model

To enable shallow diffusion, you need to train a separate diffusion model alongside your main SVC model.

1. Add the `--use_diff` flag during feature preprocessing:
   ```
   python preprocess_hubert_f0.py --f0_predictor dio --use_diff
   ```

2. Train the diffusion model after training your main model:
   ```
   python train_diff.py -c configs/diffusion.yaml
   ```

The trained diffusion model will be saved to `logs/44k/diffusion/`.

### Key Configuration Parameters

In `diffusion.yaml`:

| Parameter | Description | Recommended Setting |
|-----------|-------------|---------------------|
| `cache_all_data` | Load entire dataset to RAM | Enable if memory >> dataset size |
| `duration` | Audio slice duration for training | Must be < shortest audio in training set |
| `batch_size` | Batch size for training | Adjust based on GPU memory |
| `timesteps` | Total diffusion steps | Default: 1000 |
| `k_step_max` | Maximum diffusion steps to train | 0 for full model, <1000 for partial |

Sources: [README.md:292-303]()

### Using Shallow Diffusion During Inference

To enable shallow diffusion during inference, use the following parameters with `inference_main.py`:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -shd --shallow_diffusion \
    -dm "logs/44k/diffusion/model_0.pt" \
    -dc "configs/diffusion.yaml" \
    -ks 100
```

Key parameters:
- `-shd` or `--shallow_diffusion`: Enable shallow diffusion
- `-dm` or `--diffusion_model_path`: Path to diffusion model
- `-dc` or `--diffusion_config_path`: Path to diffusion config
- `-ks` or `--k_step`: Diffusion steps (higher = closer to diffusion model result)
- `-od` or `--only_diffusion`: Optional, use only diffusion model without SoVITS
- `-se` or `--second_encoding`: Optional, apply additional encoding before diffusion

**Note:** When using shallow diffusion, the NSF_HIFIGAN enhancer will be automatically disabled.

Sources: [README.md:386-400]()

## Timbre Leakage Control

Timbre leakage occurs when characteristics of the source voice remain in the converted output. So-vits-svc provides two methods to reduce this: cluster-based control and feature retrieval.

### Cluster-based Timbre Control

This approach uses K-means clustering to group similar acoustic features, helping to maintain the target speaker's timbre characteristics while reducing source voice leakage.

```mermaid
flowchart TD
    subgraph "Cluster Training"
        direction TB
        trainData["Training Data"] --> extractFeatures["Extract Features"]
        extractFeatures --> kmeans["K-means Clustering"]
        kmeans --> clusterModel["Cluster Model"]
    end
    
    subgraph "Inference with Clustering"
        direction TB
        inputAudio["Input Audio"] --> sourceFeatures["Source Features"]
        sourceFeatures --> featureMapping["Feature Mapping"]
        clusterModel -.-> featureMapping
        featureMapping --> mixRatio["Apply Cluster Ratio"]
        mixRatio --> enhancedOutput["Enhanced Output"]
    end
```

#### Training a Cluster Model

```
python cluster/train_cluster.py [--gpu]
```

The trained model will be saved as `logs/44k/kmeans_10000.pt`.

#### Using Clustering During Inference

Add these parameters to `inference_main.py`:
- `-cm` or `--cluster_model_path`: Path to cluster model (default: `logs/44k/kmeans_10000.pt`)
- `-cr` or `--cluster_infer_ratio`: Mixing ratio between clustering and non-clustering (0-1)
  - `0`: No clustering
  - `1`: Full clustering
  - `0.5`: Equal mix (recommended starting point)

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -cm "logs/44k/kmeans_10000.pt" -cr 0.5
```

Sources: [README.md:413-426](), [cluster/train_cluster.py]()

### Feature Retrieval

Feature retrieval is an alternative to clustering that typically produces clearer enunciation while still reducing timbre leakage, though at the cost of slower inference.

```mermaid
flowchart TD
    subgraph "Feature Index Creation"
        direction TB
        trainData["Training Data"] --> createIndex["Create Feature Index"]
        createIndex --> featureIndex["Feature and Index File"]
    end
    
    subgraph "Inference with Feature Retrieval"
        direction TB
        inputAudio["Input Audio"] --> sourceFeatures["Source Features"]
        sourceFeatures --> retrieveFeatures["Retrieve Similar Features"]
        featureIndex -.-> retrieveFeatures
        retrieveFeatures --> mixRatio["Apply Retrieval Ratio"]
        mixRatio --> enhancedOutput["Enhanced Output"]
    end
```

#### Building a Feature Index

Run the following command after generating hubert and f0 features:

```
python train_index.py -c configs/config.json
```

The feature index will be saved as `logs/44k/feature_and_index.pkl`.

#### Using Feature Retrieval During Inference

Add these parameters to `inference_main.py`:
- `-fr` or `--feature_retrieval`: Enable feature retrieval
- `-cm` or `--cluster_model_path`: Path to feature index (default: `logs/44k/feature_and_index.pkl`)
- `-cr` or `--cluster_infer_ratio`: Mixing ratio (0-1)

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -fr --feature_retrieval \
    -cm "logs/44k/feature_and_index.pkl" -cr 0.5
```

**Note:** When feature retrieval is enabled, clustering will be automatically disabled.

Sources: [README.md:428-445](), [train_index.py]()

### Comparing Timbre Leakage Control Methods

| Method | Timbre Accuracy | Enunciation | Inference Speed | Memory Usage |
|--------|----------------|-------------|----------------|--------------|
| No Control | Low | High | Fast | Low |
| Clustering | Medium | Medium | Fast | Low |
| Feature Retrieval | High | Medium-High | Slower | Higher |

## Speaker Mixing

Speaker mixing allows for combining multiple voice models to create new, hybrid voices. So-vits-svc supports both static (fixed) and dynamic (time-varying) voice mixing.

### Static Speaker Mixing

Static mixing combines multiple models into a single model with fixed mixing ratios, creating a consistent hybrid voice that doesn't exist in reality.

```mermaid
flowchart LR
    subgraph "Static Speaker Mixing"
        direction LR
        model1["Model 1 Parameters"] --> weightedSum["Weighted Sum\nof Parameters"]
        model2["Model 2 Parameters"] --> weightedSum
        model3["Model 3 Parameters"] --> weightedSum
        weightedSum --> hybridModel["Hybrid Model"]
        mixMethod["Mixing Method\n(Convex/Linear)"] -.-> weightedSum
        ratios["Mixing Ratios"] -.-> weightedSum
    end
```

#### Limitations and Requirements

- Only supports single-speaker models (or multi-speaker models with identical speaker counts)
- All models must have the same architecture (same `model` field in config.json)
- Clustering models won't work after mixing

#### Using Static Speaker Mixing

The WebUI provides this functionality under the "Lab Features" section, where you can:
1. Upload multiple models
2. Adjust mixing ratios (typically 0-100)
3. Choose between convex combination (normalized to sum to 1) or linear combination
4. Generate and save the mixed model as `output.pth`

Sources: [README.md:454-487](), [webUI.py]()

### Dynamic Speaker Mixing

Dynamic mixing allows the blend between different speakers to change over time during conversion, creating transitions or evolving voice characteristics.

```mermaid
flowchart TD
    subgraph "Dynamic Speaker Mixing Setup"
        direction TB
        timeline["Speaker Mix Timeline"] --> timeSegments["Time Segments with\nTransition Values"]
        timeSegments --> mixingEngine["Mixing Engine"]
    end
    
    subgraph "Inference with Dynamic Mixing"
        direction TB
        inputAudio["Input Audio"] --> features["Extract Features"]
        features --> dynamicMix["Apply Dynamic Mix\nBased on Timeline"]
        mixingEngine -.-> dynamicMix
        dynamicMix --> output["Mixed Output"]
    end
```

#### Timeline Format

The mixing timeline is defined as a mapping of speaker IDs to time segments and values:

```
Speaker ID: [[start_time1, end_time1, start_value1, end_value1], [start_time2, end_time2, start_value2, end_value2], ...]
```

Rules:
- First start time must be 0
- Last end time must be 1 (times are normalized 0-1)
- Each segment's start time must equal the previous segment's end time
- All speakers must be defined (unused speakers: `[[0., 1., 0., 0.]]`)
- Values linearly transition from start to end within each segment
- System ensures values sum to 1 (convex combination)

#### Using Dynamic Speaker Mixing

Enable with the `-usm` or `--use_spk_mix` parameter during inference:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    --use_spk_mix
```

The mixing timeline must be configured in the `spkmix.py` file.

Sources: [README.md:488-491](), [spkmix.py]()

## Loudness Envelope Adjustment

So-vits-svc can control how the loudness patterns of the source audio affect the converted output.

### Overview

This feature allows you to control whether the converted voice follows:
- The source audio's loudness patterns
- The target speaker's typical loudness patterns
- A blend of both

```mermaid
flowchart LR
    subgraph "Loudness Envelope Adjustment"
        direction LR
        sourceAudio["Source Audio"] --> sourceEnvelope["Source Loudness\nEnvelope"]
        targetModel["Target Speaker\nModel"] --> targetEnvelope["Target Loudness\nCharacteristics"]
        sourceEnvelope --> mixer["Envelope Mixer"]
        targetEnvelope --> mixer
        mixer --> output["Adjusted Output"]
        adjustRatio["Adjustment Ratio"] -.-> mixer
    end
```

### Enabling Loudness Embedding

To enable this feature, add the `--vol_aug` flag during preprocessing:

```
python preprocess_flist_config.py --speech_encoder vec768l12 --vol_aug
```

### Controlling Loudness During Inference

Use the `-lea` or `--loudness_envelope_adjustment` parameter during inference:
- `0`: Use source loudness patterns
- `1`: Use target speaker's typical loudness patterns
- Values between 0-1: Blend the two

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -lea 0.5
```

Sources: [README.md:269-279](), [README.md:392]()

## Automatic F0 Prediction

The SoVITS model can predict pitch (F0) automatically instead of transferring it directly from the source audio.

### Overview

During training, SoVITS learns an F0 prediction model that can generate appropriate pitch contours for the target speaker. This can be useful for spoken voice conversion but is not recommended for singing conversion.

```mermaid
flowchart LR
    subgraph "F0 Prediction Options"
        direction LR
        sourceAudio["Source Audio"] --> sourceF0["Source F0"]
        sourceAudio --> contentFeatures["Content Features"]
        contentFeatures --> f0Predictor["F0 Predictor"]
        f0Predictor --> predictedF0["Predicted F0"]
        
        subgraph "Inference Selection"
            direction TB
            sourceF0 --> f0Selector["F0 Selector"]
            predictedF0 --> f0Selector
            autoMode["Auto Predict Flag"] -.-> f0Selector
            f0Selector --> selectedF0["Selected F0"]
        end
    end
```

### Using Automatic F0 Prediction

Enable with the `-a` or `--auto_predict_f0` parameter during inference:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -a --auto_predict_f0
```

**Warning:** Do not use this feature for singing voice conversion as it will cause serious pitch issues. It is best suited for spoken voice conversion.

Sources: [README.md:407-413](), [README.md:385]()

## NSF-HIFIGAN Enhancer

The NSF-HIFIGAN enhancer can improve the audio quality for some models, particularly those trained on limited datasets.

### Overview

NSF-HIFIGAN is a neural source-filter based vocoder that can enhance the harmonics and overall clarity of the synthesized audio.

```mermaid
flowchart LR
    subgraph "NSF-HIFIGAN Enhancement"
        direction LR
        sourceAudio["Converted Audio"] --> melSpectrogram["Extract Mel-Spectrogram"]
        melSpectrogram --> nsfHifiGan["NSF-HIFIGAN\nVocoder"]
        nsfHifiGan --> enhancedAudio["Enhanced Audio"]
    end
```

### Using the NSF-HIFIGAN Enhancer

1. Download the pre-trained NSF-HIFIGAN model files to `pretrain/nsf_hifigan/`
2. Enable with the `-eh` or `--enhance` parameter during inference:

```
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" \
    -n "source.wav" -t 0 -s "speaker_name" \
    -eh --enhance
```

**Note:** This feature will be automatically disabled if shallow diffusion is enabled.

Sources: [README.md:159-171](), [README.md:386]()

## Model Compression

After completing training, you can compress the model to approximately 1/3 of its original size by removing training-related information.

### Overview

Trained models contain extra parameters needed for continued training. If you're sure you won't need to train the model further, you can compress it to reduce file size.

```mermaid
flowchart LR
    subgraph "Model Compression"
        direction LR
        fullModel["Full Model\n(with training data)"] --> compression["Compression Process"]
        compression --> deploymentModel["Deployment Model\n(~1/3 original size)"]
    end
```

### Compressing a Model

Use the `compress_model.py` script:

```
python compress_model.py -c="configs/config.json" -i="logs/44k/G_30400.pth" -o="logs/44k/release.pth"
```

Parameters:
- `-c` or `--config`: Path to config file
- `-i` or `--input_model`: Path to original model
- `-o` or `--output_model`: Output compressed model path

Sources: [README.md:447-457]()

## ONNX Export

For deployment in production environments or applications requiring faster inference, models can be exported to the ONNX format.

### Overview

ONNX (Open Neural Network Exchange) is a format designed for model interoperability and optimized inference across different frameworks and platforms.

```mermaid
flowchart LR
    subgraph "ONNX Export Process"
        direction LR
        pythModel["PyTorch Model\n(.pth)"] --> export["ONNX Export"]
        config["config.json"] --> export
        export --> onnxModel["ONNX Model\n(.onnx)"]
    end
    
    subgraph "Deployment"
        direction TB
        onnxModel -.-> deployment["Deployment\nEnvironments"]
        deployment --> apps["Applications\n(Lower Latency)"]
    end
```

### Exporting to ONNX

1. Create a `checkpoints` folder with a subfolder for your project (e.g., `checkpoints/my_model`)
2. Rename your model to `model.pth` and config to `config.json` and place them in the project folder
3. Modify the `path` variable in `onnx_export.py` to match your project folder name
4. Run the export script:

```
python onnx_export.py
```

This will generate `model.onnx` in your project folder.

For speaker mixing support, use `onnx_export_speaker_mix.py` instead.

**Note:** For Hubert encoders, use pre-converted ONNX models from MoeSS as they cannot be directly exported due to unsupported operators.

Sources: [README.md:493-502](), [onnx_export.py]()

---

