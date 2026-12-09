<!-- source: DeepWiki mcp.deepwiki.com · repo yl4579/StyleTTS2 · page 8 Pre-trained Models · fetched 2026-12-09 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed information about the pre-trained models available for StyleTTS 2, including utility components and complete TTS models. It covers how to obtain, load, and use these models for speech synthesis, as well as information about fine-tuning them for new speakers.

For information about training your own models from scratch, see [Training Pipeline](#4).

## Overview of Pre-trained Models

StyleTTS 2 provides several pre-trained models that can be used directly for high-quality speech synthesis. These include both utility components that support the TTS pipeline and complete end-to-end models.

```mermaid
flowchart TD
    subgraph "Complete Pre-trained Models"
        LJSpeech["LJSpeech Model\n(Single Speaker)"]
        LibriTTS["LibriTTS Model\n(Multi Speaker)"]
    end
    
    subgraph "Utility Pre-trained Components"
        ASR["Text Aligner (ASR)\nfor phoneme alignment"]
        JDC["Pitch Extractor (JDC)\nfor F0 estimation"]
        PLBERT["PL-BERT\nfor linguistic encoding"]
    end
    
    subgraph "Usage Scenarios"
        Inference["Direct Inference"]
        Finetune["Fine-tuning for new speakers"]
    end
    
    LJSpeech --> Inference
    LibriTTS --> Inference
    LibriTTS --> Finetune
    
    ASR --> LJSpeech
    ASR --> LibriTTS
    JDC --> LJSpeech
    JDC --> LibriTTS
    PLBERT --> LJSpeech
    PLBERT --> LibriTTS
```

Sources: [README.md:66-70](), [README.md:96-102]()

## Utility Pre-trained Components

StyleTTS 2 incorporates three crucial pre-trained utility models that handle specific aspects of the TTS pipeline:

```mermaid
classDiagram
    class TextAligner {
        ASR-based model
        Maps text to phoneme timings
        Pre-trained on English, Japanese, Chinese
        Located in Utils/ASR/
    }
    
    class PitchExtractor {
        JDC-based model
        Extracts F0 contours
        Pre-trained on English
        Located in Utils/JDC/
    }
    
    class PLBERTModel {
        Linguistic encoder
        Pre-trained on English Wikipedia
        Located in Utils/PLBERT/
        Alternative: multilingual-pl-bert
    }
    
    TextAligner -- PitchExtractor: used together in
    PitchExtractor -- PLBERTModel: StyleTTS2 pipeline
```

Sources: [README.md:66-70]()

### Text Aligner (ASR)

The text aligner is a pre-trained ASR model that performs phoneme-level alignment. It maps input text to time-aligned phoneme sequences.

- **Location**: `Utils/ASR/`
- **Pre-trained on**: English (LibriTTS), Japanese (JVS), and Chinese (AiShell) corpus
- **Cross-lingual capability**: Works well for most languages without fine-tuning
- **Alternative**: Train your own text aligner using [yl4579/AuxiliaryASR](https://github.com/yl4579/AuxiliaryASR)

Sources: [README.md:68]()

### Pitch Extractor (JDC)

The pitch extractor is a pre-trained model that extracts fundamental frequency (F0) contours from speech.

- **Location**: `Utils/JDC/`
- **Pre-trained on**: English (LibriTTS) corpus
- **Cross-lingual capability**: Works well for other languages as F0 is language-independent
- **Limitations**: May not work optimally for singing voices
- **Alternative**: Train your own pitch extractor using [yl4579/PitchExtractor](https://github.com/yl4579/PitchExtractor)

Sources: [README.md:69]()

### PL-BERT Model

The PL-BERT model is a linguistic feature encoder that provides rich contextual embeddings for the input text.

- **Location**: `Utils/PLBERT/`
- **Pre-trained on**: English (Wikipedia) corpus
- **Cross-lingual capability**: Limited to English
- **Alternatives**:
  - Train your own PL-BERT for different languages using [yl4579/PL-BERT](https://github.com/yl4579/PL-BERT)
  - Use [multilingual PL-BERT](https://huggingface.co/papercup-ai/multilingual-pl-bert) which supports 14 languages

Sources: [README.md:70]()

## Complete Pre-trained StyleTTS 2 Models

StyleTTS 2 provides two complete pre-trained models that can be used for immediate inference.

### LJSpeech Model (Single-speaker)

- **Type**: Single-speaker model
- **Dataset**: LJSpeech (24 kHz)
- **Download URL**: [https://huggingface.co/yl4579/StyleTTS2-LJSpeech/tree/main](https://huggingface.co/yl4579/StyleTTS2-LJSpeech/tree/main)
- **Demo notebook**: `Demo/Inference_LJSpeech.ipynb`
- **Colab demo**: Available online

Sources: [README.md:96-100]()

### LibriTTS Model (Multi-speaker)

- **Type**: Multi-speaker model
- **Dataset**: LibriTTS
- **Download URL**: [https://huggingface.co/yl4579/StyleTTS2-LibriTTS/tree/main](https://huggingface.co/yl4579/StyleTTS2-LibriTTS/tree/main)
- **Additional files needed**: `reference_audio.zip` (must be downloaded and extracted to the `demo` folder)
- **Demo notebook**: `Demo/Inference_LibriTTS.ipynb`
- **Colab demo**: Available online

Sources: [README.md:96-97](), [README.md:101-104]()

## Using Pre-trained Models for Inference

The following diagram illustrates the workflow for using the pre-trained models for inference:

```mermaid
flowchart TD
    Text["Input Text"] --> Phonemize["Phonemize Text\n(phonemizer package)"]
    
    subgraph "Load Pre-trained Components"
        LoadTextEncoder["TextEncoder module"]
        LoadPLBERT["PL-BERT module\nfrom Utils/PLBERT/"]
        LoadStyleDiffusion["Style Diffusion module"]
        LoadF0Predictor["F0Predictor module"]
        LoadDecoder["Decoder module"]
    end
    
    subgraph "Inference Process"
        Phonemize --> TextEncoder["TextEncoder\nprocesses phonemes"]
        TextEncoder --> DurationPred["Duration prediction"]
        
        Phonemize --> PLBERT["PL-BERT encoding"]
        PLBERT --> StyleDiffusion["Style Diffusion\ngenerates style embeddings"]
        
        DurationPred --> F0Predictor["F0 prediction"]
        StyleDiffusion --> Decoder["Decoder generates\nwaveform"]
        F0Predictor --> Decoder
    end
    
    subgraph "Reference Audio (for multi-speaker)"
        RefAudio["Reference Audio"]
        RefAudio -.-> StyleDiffusion
    end
    
    LoadTextEncoder --> TextEncoder
    LoadPLBERT --> PLBERT
    LoadStyleDiffusion --> StyleDiffusion
    LoadF0Predictor --> F0Predictor
    LoadDecoder --> Decoder
    
    Decoder --> Output["Generated Speech"]
```

Sources: [README.md:96-97]()

### Usage Examples

Two Jupyter notebooks are provided to demonstrate inference with the pre-trained models:

1. **Single-speaker model (LJSpeech)**:
   - Notebook: `Demo/Inference_LJSpeech.ipynb`
   - Colab: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yl4579/StyleTTS2/blob/main/Colab/StyleTTS2_Demo_LJSpeech.ipynb)

2. **Multi-speaker model (LibriTTS)**:
   - Notebook: `Demo/Inference_LibriTTS.ipynb`
   - Additional requirement: Download and extract `reference_audio.zip` to the `demo` folder
   - Colab: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yl4579/StyleTTS2/blob/main/Colab/StyleTTS2_Demo_LibriTTS.ipynb)

Sources: [README.md:96-104]()

### Common Issues

When using pre-trained models, you might encounter the following issues:

| Issue | Cause | Solution |
|-------|-------|----------|
| High-pitched background noise | Numerical float differences in older GPUs | Use more modern GPUs or perform inference on CPU |
| Non-English text processing errors | Limited language support in default PL-BERT | Use multilingual PL-BERT or train a custom PL-BERT |
| Memory issues | Large model size | Reduce batch size or sequence length |

Sources: [README.md:111-113]()

## Fine-tuning Pre-trained Models

StyleTTS 2 supports fine-tuning pre-trained models for new speakers or datasets. This is particularly useful when you want to adapt the multi-speaker LibriTTS model to a new voice with limited data.

```mermaid
flowchart TD
    subgraph "Pre-trained Model"
        LibriTTS["LibriTTS Multi-speaker Model"]
    end
    
    subgraph "Fine-tuning Setup"
        Config["config_ft.yml configuration"]
        Data["New Speaker Data\nfilename.wav|transcription|speaker"]
    end
    
    subgraph "Fine-tuning Process"
        TrainFT["train_finetune.py script"]
        FirstStage["Initial Parameter Adaptation"]
        SecondStage["SLM Adversarial Training\n(optional, needs more GPU RAM)"]
    end
    
    LibriTTS --> TrainFT
    Config --> TrainFT
    Data --> TrainFT
    
    TrainFT --> FirstStage
    FirstStage --> SecondStage
    SecondStage --> FineTuned["Fine-tuned Model\nfor New Speaker"]
```

Sources: [README.md:77-94]()

### Fine-tuning Process

To fine-tune a pre-trained model:

1. Download the LibriTTS checkpoint and unzip it.
2. Prepare your training data in the format: `filename.wav|transcription|speaker`.
3. Configure the fine-tuning parameters in `config_ft.yml`.
4. Run the fine-tuning script:

   ```bash
   python train_finetune.py --config_path ./Configs/config_ft.yml
   ```
   
   For single GPU setups with limited VRAM:
   
   ```bash
   accelerate launch --mixed_precision=fp16 --num_processes=1 train_finetune_accelerate.py --config_path ./Configs/config_ft.yml
   ```

5. An online Colab demo is available: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yl4579/StyleTTS2/blob/main/Colab/StyleTTS2_Finetune_Demo.ipynb)

Sources: [README.md:77-88]()

### Fine-tuning Recommendations

- **Data requirements**: Around 1 hour of speech data (approximately 1000 samples) is sufficient for good results.
- **Training time**: Approximately 4 hours on four NVIDIA A100 GPUs for 50 epochs.
- **Quality comparison**: Fine-tuned models may have slightly lower quality than models trained from scratch, but require significantly less training time.
- **Memory issues**: If you encounter out-of-memory errors after reaching `joint_epoch`, you can skip SLM adversarial training by setting `joint_epoch` to a value larger than `epochs`.

Sources: [README.md:82-83](), [README.md:91-93]()

## License Considerations

When using the pre-trained models, you must adhere to the following license terms:

1. **Inform listeners**: You must inform listeners that speech samples are synthesized by pre-trained models, unless you have permission to use the voice you synthesize.

2. **Permission requirement**: Only use voices whose speakers grant permission to have their voice cloned, either directly or by license before making synthesized voices public.

3. **Public disclosure**: If you don't have permission to use the voices, you must publicly announce that the voices are synthesized.

These license considerations only apply when using the pre-trained models with voices that are not in the training set (i.e., when your reference speakers are not from any open access dataset).

Sources: [README.md:109](), [README.md:121-125]()