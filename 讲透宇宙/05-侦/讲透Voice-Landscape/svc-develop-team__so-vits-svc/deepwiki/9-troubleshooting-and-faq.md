<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 9 Troubleshooting and FAQ · fetched 2026-12-09 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)

</details>



This document provides solutions to common issues that users encounter when working with so-vits-svc, along with answers to frequently asked questions. For specific information about installation procedures, see [Installation](#2), data preparation guidelines, see [Data Preparation](#3), or for inference usage, see [Inference](#5).

## Common Installation Issues

### Environment Setup Problems

```mermaid
flowchart TD
    Start["Installation Start"] --> PythonCheck["Check Python Version"]
    PythonCheck --> |"Not 3.8.9"| PythonIssue["Python Version Issue"]
    PythonIssue --> PythonInstall["Install Python 3.8.9"]
    PythonCheck --> |"3.8.9"| Dependencies["Install Dependencies"]
    Dependencies --> |"Error"| DependencyIssue["Dependency Issue"]
    DependencyIssue --> CheckGPU["Check GPU/CUDA Compatibility"]
    CheckGPU --> |"Incompatible"| FixCUDA["Install Correct CUDA Version"]
    CheckGPU --> |"Compatible"| TryRequirements["Try manual pip install"]
    Dependencies --> |"Success"| PretrainedModels["Download Pretrained Models"]
    PretrainedModels --> |"Error"| ModelDownloadIssue["Model Download Issue"]
    ModelDownloadIssue --> ManualDownload["Manual Download and Placement"]
    PretrainedModels --> |"Success"| Complete["Installation Complete"]
    TryRequirements --> Dependencies
    ManualDownload --> PretrainedModels
    PythonInstall --> PythonCheck
    FixCUDA --> Dependencies
```

Sources: [README.md:75-76](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:80-141](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### CUDA Out of Memory Errors

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA out of memory during preprocessing | Audio files too large | Slice audio files to 5-15s segments |
| CUDA out of memory during training | Batch size too large | Reduce batch size in config.json |
| CUDA out of memory during inference | Audio too long | Use `--clip` parameter to force shorter segments |

Sources: [README.md:219-232](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:284-300](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Missing Pretrained Models

If you encounter errors related to missing pretrained models, ensure you've downloaded all required models based on your configuration:

```mermaid
flowchart TD
    Start["Error: Missing Model"] --> CheckEncoder["Check Speech Encoder Type"]
    
    CheckEncoder --> |"ContentVec"| DownloadContentVec["Download ContentVec"]
    DownloadContentVec --> PlaceContentVec["Place in pretrain/"]

    CheckEncoder --> |"HubertSoft"| DownloadHubert["Download HubertSoft"]
    DownloadHubert --> PlaceHubert["Place in pretrain/"]

    CheckEncoder --> |"Whisper-PPG"| DownloadWhisper["Download Whisper model"]
    DownloadWhisper --> PlaceWhisper["Place in pretrain/"]

    CheckEncoder --> |"CNHubert/DPHubert"| DownloadCN["Download CN/DP Hubert"]
    DownloadCN --> PlaceCN["Place in pretrain/"]

    CheckEncoder --> |"WavLM"| DownloadWavLM["Download WavLM"]
    DownloadWavLM --> PlaceWavLM["Place in pretrain/"]

    CheckF0Predictor["Check F0 Predictor"] --> |"RMVPE"| DownloadRMVPE["Download RMVPE model"]
    DownloadRMVPE --> PlaceRMVPE["Place in pretrain/"]

    CheckF0Predictor --> |"FCPE"| DownloadFCPE["Download FCPE model"]
    DownloadFCPE --> PlaceFCPE["Place in pretrain/"]

    CheckNSF["Using NSF-HIFIGAN?"] --> |"Yes"| DownloadNSF["Download NSF-HIFIGAN"]
    DownloadNSF --> PlaceNSF["Place in pretrain/nsf_hifigan/"]

    PlaceContentVec & PlaceHubert & PlaceWhisper & PlaceCN & PlaceWavLM & PlaceRMVPE & PlaceFCPE & PlaceNSF --> Complete["Retry Operation"]
```

Sources: [README.md:80-194](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Data Preparation Issues

### Dataset Structure Problems

If your data preparation fails, check that your dataset follows the required structure:

```
dataset_raw
├───speaker0
│   ├───audio1.wav
│   ├───...
│   └───audioN.wav
└───speaker1
    ├───audio1.wav
    ├───...
    └───audioN.wav
```

All files must be in WAV format. Speaker folder names can be customized.

Sources: [README.md:195-221](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Audio Processing Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Poor quality results | Audio files too long/short | Slice to 5-15s segments |
| Silent spots in output | Pauses in training data | Remove long silences from training data |
| Out of memory during processing | Trying to process all files at once | Increase `--num_processes` parameter |
| Audio quality degradation | Loudness normalization issues | Use `--skip_loudnorm` and process with professional audio software |

Sources: [README.md:219-232](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:237-249](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Training Issues

### Training Process Diagram

```mermaid
flowchart TD
    Start["Training Start"] --> ConfigCheck["Check config.json parameters"]
    ConfigCheck --> |"Incorrect"| FixConfig["Adjust batch_size, keep_ckpts, etc."]
    FixConfig --> ConfigCheck
    
    ConfigCheck --> |"Correct"| TrainingStart["Start Training"]
    TrainingStart --> |"CUDA OOM"| ReduceBatch["Reduce batch_size"]
    ReduceBatch --> TrainingStart
    
    TrainingStart --> |"No Error"| MonitorLoss["Monitor Loss Values"]
    MonitorLoss --> |"Unstable/High Loss"| CheckLR["Check Learning Rate"]
    CheckLR --> AdjustLR["Adjust Learning Rate"]
    AdjustLR --> TrainingStart
    
    MonitorLoss --> |"Loss Decreasing"| MonitorSteps["Monitor Training Steps"]
    MonitorSteps --> |"Enough Steps"| ModelQuality["Evaluate Model Quality"]
    ModelQuality --> |"Poor Quality"| MoreTraining["Continue Training"]
    MoreTraining --> MonitorSteps
    
    ModelQuality --> |"Good Quality"| Complete["Training Complete"]
```

Sources: [README.md:284-300](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:348-365](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Common Training Problems

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA out of memory | Batch size too large | Reduce `batch_size` in config.json |
| Poor convergence | Learning rate issues | Adjust learning rate |
| Electrical artifacts in audio | Training instability | Try shallow diffusion or continue training |
| Training stopped unexpectedly | Hardware limitations | Reduce batch size, ensure proper cooling |
| Diffusion model training issues | Duration parameter too long | Make sure `duration` in diffusion.yaml is smaller than the shortest audio in your dataset |

Sources: [README.md:284-300](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md), [README.md:348-365](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Inference Issues

### Inference Pipeline and Common Issues

```mermaid
flowchart TD
    Start["Inference Start"] --> ModelLoad["Load Model"]
    ModelLoad --> |"Error"| ModelError["Model Path/Format Issue"]
    ModelError --> CheckModel["Check Model Path/Format"]
    CheckModel --> ModelLoad
    
    ModelLoad --> |"Success"| InputProcess["Process Input Audio"]
    InputProcess --> |"Error"| InputError["Input Audio Issue"]
    InputError --> CheckInput["Check Input Format/Length"]
    CheckInput --> InputProcess
    
    InputProcess --> |"Success"| F0Extract["F0 Extraction"]
    F0Extract --> |"Poor F0"| F0Issue["F0 Extraction Issue"]
    F0Issue --> ChangeF0["Change F0 Predictor"]
    ChangeF0 --> F0Extract
    
    F0Extract --> |"Success"| ContentExtract["Content Extraction"]
    ContentExtract --> |"Error"| ContentIssue["Encoder Issue"]
    ContentIssue --> CheckEncoder["Check Encoder Model"]
    CheckEncoder --> ContentExtract
    
    ContentExtract --> |"Success"| Conversion["Voice Conversion"]
    Conversion --> |"Poor Quality"| QualityIssue["Conversion Quality Issue"]
    QualityIssue --> TryEnhance["Try NSF-HIFIGAN or Shallow Diffusion"]
    TryEnhance --> Conversion
    
    Conversion --> |"Success"| Complete["Inference Complete"]
```

Sources: [README.md:366-401](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Audio Quality Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Electrical/robotic sounds | Model insufficiently trained | Use shallow diffusion with `-shd` flag |
| Pitch issues in singing | Auto-predict f0 enabled | Disable `-a` flag for singing conversion |
| Audio cuts or gaps | Processing issues at segment boundaries | Increase `-lg` parameter (linear gradient) |
| Mispronunciations | Excessive cluster ratio | Reduce cluster_infer_ratio to balance pronunciation and timbre |
| Overall poor quality | Insufficient model training | Try NSF-HIFIGAN enhancer with `-eh` flag |

Sources: [README.md:376-401](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Whisper-PPG Specific Issues

When using Whisper-PPG as speech encoder, always set `--clip` to 25 and `-lg` to 1, otherwise inference will fail.

Sources: [README.md:403-404](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Feature-Specific Issues

### Cluster-Based Timbre Leakage Control Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Unclear pronunciation | Cluster ratio too high | Reduce `cluster_infer_ratio` (try 0.3 instead of 0.5) |
| Too much source timbre leakage | Cluster ratio too low | Increase `cluster_infer_ratio` (try 0.7 instead of 0.5) |
| Cluster model errors | Incorrect model path | Check path in `cluster_model_path` |

Sources: [README.md:415-427](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Feature Retrieval Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Slow inference | Feature retrieval overhead | Decrease `cluster_infer_ratio` or disable feature retrieval |
| Feature retrieval errors | Missing index | Run `train_index.py` to generate feature index |
| Poor retrieval quality | Insufficient training data | Add more training data and regenerate index |

Sources: [README.md:429-445](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Shallow Diffusion Issues

```mermaid
flowchart TD
    Start["Shallow Diffusion Issues"] --> ModelCheck["Check Diffusion Model"]
    ModelCheck --> |"Missing"| DownloadModel["Download/Train Diffusion Model"]
    DownloadModel --> ModelCheck
    
    ModelCheck --> |"Present"| ConfigCheck["Check Diffusion Config"]
    ConfigCheck --> |"Invalid"| FixConfig["Correct Config Path"]
    FixConfig --> ConfigCheck
    
    ConfigCheck --> |"Valid"| StepCheck["Check k_step Parameter"]
    StepCheck --> |"Too Low"| IncreaseStep["Increase k_step (closer to diffusion result)"]
    IncreaseStep --> Retry["Retry Inference"]
    
    StepCheck --> |"Too High"| DecreaseStep["Decrease k_step (closer to sovits result)"]
    DecreaseStep --> Retry
    
    StepCheck --> |"Optimal"| EncodingCheck["Try Adjusting second_encoding"]
    EncodingCheck --> |"Enabled"| DisableEncoding["Try Disabling second_encoding"]
    DisableEncoding --> Retry
    
    EncodingCheck --> |"Disabled"| EnableEncoding["Try Enabling second_encoding"]
    EnableEncoding --> Retry
    
    Retry --> EvaluateResults["Evaluate Results"]
    EvaluateResults --> |"Poor Quality"| AdjustParameters["Adjust Parameters Again"]
    AdjustParameters --> Retry
    
    EvaluateResults --> |"Good Quality"| Complete["Issue Resolved"]
```

Sources: [README.md:392-401](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

## Frequently Asked Questions

### General Questions

#### What is the difference between so-vits-svc and VITS?
so-vits-svc is specifically designed for Singing Voice Conversion (SVC), while VITS is for Text-to-Speech (TTS). They use similar architectures but serve different purposes. so-vits-svc preserves the pitch and intonations of the original audio, which is crucial for singing conversion.

Sources: [README.md:20-22](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### What Python version should I use?
Python 3.8.9 is recommended for stable operation of this project.

Sources: [README.md:75-76](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### How much training data do I need?
There's no strict requirement, but generally:
- 10-20 minutes: Minimum for basic voice characteristics
- 30-60 minutes: Good for stable results
- 1+ hour: Better for high-quality conversions

#### How long should I train the model?
Training duration depends on your dataset size and quality. Monitor the loss values and validation samples. Training typically requires 30k-100k steps for good results, but this varies based on dataset size and complexity.

### Speech Encoders

#### Which speech encoder should I use?
The default `vec768l12` (ContentVec) is recommended for most cases. Other options include:
- `hubertsoft`: Alternative with different characteristics
- `whisper-ppg`: Good for multilingual support
- `cnhubertlarge`: Optimized for Chinese language
- `wavlmbase+`: Another alternative with unique characteristics

Sources: [README.md:127-141](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### Why does inference fail with Whisper-PPG encoder?
When using Whisper-PPG, you must set `--clip` to 25 and `-lg` to 1. This is because Whisper-PPG has different constraints on input sequence length.

Sources: [README.md:403-404](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### F0 (Pitch) Predictors

#### Which F0 predictor should I use?
- `rmvpe`: Recommended for general use (default)
- `crepe`: Best for noisy datasets but slower
- `dio` or `harvest`: Faster but less accurate
- `pm`: Fast with decent quality
- `fcpe`: Fast, designed for real-time conversion

Sources: [README.md:313-326](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### Why is the pitch wrong in my converted singing?
If you enabled auto pitch prediction (`-a` flag), disable it for singing conversion as it often causes serious pitch issues in singing. This feature is only useful for speech conversion.

Sources: [README.md:410-413](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Quality Enhancement

#### How can I improve the quality of the converted voice?
Several options:
1. Use shallow diffusion (`-shd` flag)
2. Try NSF-HIFIGAN enhancer (`-eh` flag, not recommended with well-trained models)
3. Adjust cluster inference ratio for better timbre vs. pronunciation balance
4. Use feature retrieval instead of clustering
5. Try different F0 predictors

Sources: [README.md:386-401](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### What causes "electrical" sounds in the output?
Electrical or robotic artifacts can be caused by:
1. Insufficient model training
2. Issues with the dataset quality
3. Inadequate preprocessing
Solutions:
1. Train the model longer
2. Use shallow diffusion
3. Improve dataset quality and preprocessing

Sources: [README.md:392-393](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Model and Deployment

#### How do I reduce the size of my trained model?
Use the model compression script to remove training data from the model:
```
python compress_model.py -c="configs/config.json" -i="logs/44k/G_30400.pth" -o="logs/44k/release.pth"
```
This reduces model size by approximately 2/3.

Sources: [README.md:446-457](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### How can I deploy the model for faster inference?
Export the model to ONNX format using `onnx_export.py`. ONNX format allows for faster inference and easier deployment:
1. Create a folder structure as described in the README
2. Rename your model to `model.pth` and config to `config.json`
3. Update the project path in the script
4. Run the export script

Sources: [README.md:492-505](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

### Legal and Usage Questions

#### Can I use this for commercial purposes?
The project is licensed under AGPL 3.0, which requires derivative works to be open-sourced. For commercial use, please review the license carefully and ensure you understand its implications. Additionally, consider the legal issues regarding voice rights and permissions.

Sources: [README.md:35-44](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### Can I use copyrighted songs or voices for training?
The project maintainers explicitly warn against using unauthorized datasets. You are responsible for ensuring you have the right to use any training data. Using copyrighted material without permission may lead to legal issues.

Sources: [README.md:37-38](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)

#### How should I credit the original audio when sharing?
Any content created using this model should clearly specify the input source in its description. If you use someone else's audio, provide a clear link to the original. If you use your own vocals or those generated by another voice synthesis engine, state this in your introduction.

Sources: [README.md:42](https://github.com/svc-develop-team/so-vits-svc/blob/main/README.md)