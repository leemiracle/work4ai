<!-- source: DeepWiki mcp.deepwiki.com · repo Plachtaa/seed-vc · page 6 Evaluation · fetched 2026-12-09 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines/dnsmos/dnsmos_computor.py](baselines/dnsmos/dnsmos_computor.py)
- [baselines/dnsmos/model_v8.onnx](baselines/dnsmos/model_v8.onnx)
- [baselines/dnsmos/sig_bak_ovr.onnx](baselines/dnsmos/sig_bak_ovr.onnx)
- [eval.py](eval.py)

</details>



This document explains the evaluation methods used in Seed-VC to assess voice conversion quality. The evaluation framework includes metrics for speaker similarity, content preservation, and audio quality. It provides technical details about how to run evaluations and interpret the results.

## Overview of the Evaluation Framework

The Seed-VC evaluation framework measures three key aspects of voice conversion:

1. **Speaker Similarity** - How closely the converted voice resembles the target speaker
2. **Content Preservation** - How well the linguistic content is preserved during conversion
3. **Audio Quality** - The overall quality and naturalness of the converted speech

These evaluations help quantify the performance of voice conversion models and allow for comparison between different approaches.

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        SourceAudio["Source Audio"]
        TargetAudio["Reference Audio"]
        ConvertedAudio["Converted Audio"]
        
        SourceAudio --> VoiceConversion["Voice Conversion"]
        TargetAudio --> VoiceConversion
        VoiceConversion --> ConvertedAudio
        
        ConvertedAudio --> SpeakerSim["Speaker Similarity Evaluation"]
        TargetAudio --> SpeakerSim
        
        ConvertedAudio --> ContentEval["Content Preservation Evaluation"]
        SourceAudio --> ContentEval
        
        ConvertedAudio --> QualityEval["Audio Quality Evaluation"]
        
        SpeakerSim --> Results["Evaluation Results"]
        ContentEval --> Results
        QualityEval --> Results
    end
```

Sources: [eval.py:43-64](). [eval.py:267-304]()

## Evaluation Components

The evaluation system consists of multiple components that work together to analyze different aspects of the converted audio:

```mermaid
flowchart LR
    subgraph "Speaker Similarity"
        XVectors["X-Vector Extractors"]
        XVectors --> WavLM["WavLM-based"]
        XVectors --> Resemblyzer["Resemblyzer"]
        XVectors --> WavLMLarge["WavLM-large"]
    end
    
    subgraph "Content Preservation"
        ASR["ASR Model\n(HuBERT-large-LS960-ft)"]
        Metrics["Error Metrics"]
        ASR --> Metrics
        Metrics --> WER["Word Error Rate"]
        Metrics --> CER["Character Error Rate"]
    end
    
    subgraph "Audio Quality"
        DNSMOS["DNSMOS Computer"]
        DNSMOS --> SIG["Signal Quality (SIG)"]
        DNSMOS --> BAK["Background Quality (BAK)"]
        DNSMOS --> OVR["Overall Quality (OVR)"]
    end
```

Sources: [eval.py:246-268](). [eval.py:385-419](). [eval.py:422-425]()

## Speaker Similarity Evaluation

Speaker similarity metrics assess how well the voice characteristics of the target speaker are captured in the converted audio. The evaluation script supports three different speaker verification models:

1. **WavLM X-Vector** - Uses the `microsoft/wavlm-base-plus-sv` model to extract speaker embeddings
2. **Resemblyzer** - Uses the VoiceEncoder from the resemblyzer library for speaker embedding extraction
3. **WavLM-large** - A fine-tuned WavLM-large model for speaker verification (default option)

The embeddings from both the reference and converted audio are extracted and compared using cosine similarity. Higher values indicate better similarity between the converted and target voices.

```python
# Example of similarity calculation using WavLM
ref_embeddings = wavlm_model(**ref_inputs).embeddings
ref_embeddings = torch.nn.functional.normalize(ref_embeddings, dim=-1).cpu()

vc_embeddings = wavlm_model(**vc_inputs).embeddings
vc_embeddings = torch.nn.functional.normalize(vc_embeddings, dim=-1).cpu()

similarity = torch.nn.functional.cosine_similarity(ref_embeddings, vc_embeddings, dim=-1)
```

Sources: [eval.py:246-266](). [eval.py:352-380]()

## Content Preservation Evaluation

Content preservation is evaluated using Automatic Speech Recognition (ASR) to transcribe both the source and converted audio, then calculating error rates between the transcriptions:

1. **Word Error Rate (WER)** - The percentage of words that are incorrectly recognized
2. **Character Error Rate (CER)** - The percentage of characters that are incorrectly recognized

Lower WER and CER values indicate better preservation of the linguistic content. The evaluation also calculates these metrics for the original source audio against its ground truth transcript to establish a baseline.

```mermaid
flowchart TD
    SourceAudio["Source Audio"] --> SourceASR["ASR Model\n(HuBERT-large)"]
    SourceASR --> SourceTranscription["Source Transcription"]
    
    ConvertedAudio["Converted Audio"] --> ConvertedASR["ASR Model\n(HuBERT-large)"]
    ConvertedASR --> ConvertedTranscription["Converted Transcription"]
    
    GroundTruth["Ground Truth Transcript"] --> WER_CER_GT["WER/CER Calculation\n(GT vs Source)"]
    SourceTranscription --> WER_CER_GT
    
    GroundTruth --> WER_CER_VC["WER/CER Calculation\n(GT vs Converted)"]
    ConvertedTranscription --> WER_CER_VC
    
    WER_CER_GT --> Results["Evaluation Results"]
    WER_CER_VC --> Results
```

Sources: [eval.py:267-269](). [eval.py:386-420]()

## Audio Quality Evaluation

Audio quality is assessed using DNSMOS (Deep Noise Suppression Mean Opinion Score), a model-based approach to predict subjective quality ratings. The DNSMOS Computer provides three key metrics:

1. **SIG** - Signal quality, measuring speech distortion (higher is better)
2. **BAK** - Background quality, measuring the level of background noise (higher is better)
3. **OVR** - Overall quality, a combined measure of speech quality (higher is better)

These scores are on a scale from 1 to 5, with higher values indicating better quality.

```mermaid
flowchart LR
    ConvertedAudio["Converted Audio"] --> Preprocessing["Audio Preprocessing\n(16kHz Resampling)"]
    Preprocessing --> SegmentExtraction["Audio Segmentation\n(9.01s segments)"]
    SegmentExtraction --> MelSpec["Mel-Spectrogram\nExtraction"]
    
    MelSpec --> DNSMOSModel["DNSMOS Models\n(ONNX)"]
    DNSMOSModel --> RawScores["Raw Scores"]
    RawScores --> PolyFit["Polynomial\nCalibration"]
    
    PolyFit --> FinalScores["Final DNSMOS Scores"]
    FinalScores --> SIG["Signal Quality (SIG)"]
    FinalScores --> BAK["Background Quality (BAK)"]
    FinalScores --> OVR["Overall Quality (OVR)"]
```

Sources: [eval.py:42-61](). [baselines/dnsmos/dnsmos_computor.py:26-130]()

## Running Evaluations

The evaluation script (`eval.py`) can be run with various parameters to configure the evaluation process. Here's the basic usage:

```
python eval.py --source <source_dir> --target <target_dir> --output <output_dir>
```

Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--source` | Directory containing source audio files | `./examples/libritts-test-clean/` |
| `--target` | Directory containing target audio files | `./examples/reference/` |
| `--output` | Directory for saving converted audio and results | `./examples/eval/converted/` |
| `--diffusion-steps` | Number of diffusion steps for inference | 30 |
| `--length-adjust` | Length adjustment factor | 1.0 |
| `--inference-cfg-rate` | Classifier-free guidance rate | 0.7 |
| `--xvector-extractor` | Speaker embedding extractor to use | `wavlm-large` |
| `--baseline` | Baseline method to compare with | `""` (Seed-VC) |
| `--max-samples` | Maximum number of samples to process | 20 |
| `--remove-prompt` | Whether to remove the prompt | `False` |

Sources: [eval.py:540-554]()

## Evaluation Process Details

The evaluation process follows these steps:

1. **Model Loading**: Load all necessary models for voice conversion and evaluation
2. **Audio Conversion**: For each source-target pair, perform voice conversion
3. **Speaker Similarity**: Calculate cosine similarity between converted and target speaker embeddings
4. **Content Preservation**: Compare transcriptions using WER and CER metrics
5. **Audio Quality**: Compute DNSMOS scores for the converted audio
6. **Results Collection**: Average metrics and save detailed results

```mermaid
sequenceDiagram
    participant S as Source Audio
    participant T as Target Audio
    participant VC as Voice Conversion
    participant SV as Speaker Verification
    participant ASR as ASR System
    participant DNSMOS as DNSMOS Computer
    participant R as Results

    S->>VC: Source Content
    T->>VC: Target Voice
    VC->>+SV: Converted Audio
    T->>SV: Reference Audio
    SV-->>-R: Speaker Similarity

    S->>ASR: Ground Truth
    VC->>+ASR: Converted Audio
    ASR-->>-R: WER/CER

    VC->>+DNSMOS: Converted Audio
    DNSMOS-->>-R: Quality Scores (SIG/BAK/OVR)
```

Sources: [eval.py:244-462]()

## Interpreting Evaluation Results

The evaluation script outputs several metrics that should be interpreted as follows:

### Speaker Similarity

- **Cosine Similarity**: Values range from -1 to 1, with higher values indicating better similarity
- **Typical range**: 0.5 to 0.9 for successful voice conversion
- **Target**: As close to 1.0 as possible

### Content Preservation (WER/CER)

- **WER/CER**: Values range from 0 to 1 (or 0% to 100%), with lower values indicating better content preservation
- **Baseline**: Compare against the WER/CER of the original source audio (GT WER/CER)
- **Target**: As close to the GT WER/CER as possible

### Audio Quality (DNSMOS)

- **SIG/BAK/OVR**: Values range from 1 to 5, with higher values indicating better quality
- **Typical ranges**:
  - SIG: 3.0-4.5 (good signal quality)
  - BAK: 3.0-4.5 (low background noise)
  - OVR: 3.0-4.5 (good overall quality)
- **Target**: As high as possible

The evaluation script saves detailed results in the output directory, including:
- Converted audio files
- Individual similarity scores
- Per-file and average WER/CER results
- DNSMOS quality scores

Sources: [eval.py:426-461]()

## Comparing with Baseline Methods

The evaluation script supports comparing Seed-VC with other baseline methods (such as OpenVoice and CosyVoice). When a baseline is specified, the same evaluation metrics are computed for the baseline method, allowing for direct comparison.

```python
# Example of baseline conversion
if baseline == "openvoice":
    from baselines.openvoice import convert as openvoice_convert
    ref_waves_16k, vc_wave_16k = openvoice_convert(source_path, target_path, "temp.wav")
elif baseline == "cosyvoice":
    from baselines.cosyvoice import convert as cosyvoice_convert
    ref_waves_16k, vc_wave_16k = cosyvoice_convert(source_path, target_path, "temp.wav")
```

To evaluate against a baseline, use the `--baseline` parameter:

```
python eval.py --source <source_dir> --target <target_dir> --output <output_dir> --baseline <baseline_name>
```

Sources: [eval.py:323-329]()

## Summary

The evaluation framework in Seed-VC provides a comprehensive assessment of voice conversion quality by measuring:

1. **Speaker Similarity** - How well the target speaker's voice characteristics are captured
2. **Content Preservation** - How accurately the linguistic content is preserved
3. **Audio Quality** - The overall naturalness and quality of the converted speech

These metrics together provide a thorough understanding of the performance of the voice conversion system and enable comparison with other approaches.

Sources: [eval.py]()

---

