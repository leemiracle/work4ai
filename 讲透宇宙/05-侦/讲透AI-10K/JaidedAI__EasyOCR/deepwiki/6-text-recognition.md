<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 6 Text Recognition · fetched 2026-11-19 -->

# Text Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/model/modules.py](easyocr/model/modules.py)
- [easyocr/model/vgg_model.py](easyocr/model/vgg_model.py)
- [easyocr/recognition.py](easyocr/recognition.py)
- [easyocr/utils.py](easyocr/utils.py)
- [trainer/craft/model/vgg16_bn.py](trainer/craft/model/vgg16_bn.py)

</details>



This document describes the text recognition system within EasyOCR, which is responsible for converting detected text regions into readable text. Text recognition is the second major stage in the OCR process, following [Text Detection](#5).

## Overview of EasyOCR's Text Recognition System

EasyOCR's text recognition component analyzes image regions containing text (identified by the detection stage) and converts them into machine-readable characters. The system employs a combination of deep learning models based on CNN-RNN-CTC architecture with various decoding strategies.

```mermaid
flowchart TD
    subgraph "Text Recognition System"
        A["Image Regions"] --> B["Feature Extraction\n(CNN)"]
        B --> C["Sequence Modeling\n(Bidirectional LSTM)"]
        C --> D["Character Prediction"]
        D --> E["CTC Decoding"]
        E --> F["Post-Processing"]
        F --> G["Recognized Text"]

        B1["VGG Feature Extractor"] --> B
        E1["Greedy Decoding"] --> E
        E2["Beam Search"] --> E
        E3["Word Beam Search"] --> E
        F1["Dictionary Correction"] --> F
        F2["Confidence Scoring"] --> F
    end
```

Sources: [easyocr/recognition.py:186-233](), [easyocr/easyocr.py:353-438]()

## Recognition Process

The text recognition process in EasyOCR follows these steps:

1. **Input Preparation**: Image regions identified by the text detection module are extracted, resized, and normalized
2. **Feature Extraction**: Preprocessed images are passed through a CNN to extract visual features
3. **Sequence Modeling**: Features are processed by bidirectional LSTMs to capture contextual information
4. **Character Prediction**: A linear layer predicts character probabilities for each position
5. **Decoding**: CTC (Connectionist Temporal Classification) decoding converts predictions into text
6. **Post-Processing**: Optional dictionary-based correction and confidence scoring

### Image Processing and Batching

Before recognition, image regions are processed using the following steps:

1. Regions are resized while maintaining aspect ratio
2. Optional contrast adjustment for low-confidence results
3. Images are normalized and batched for efficient processing

```mermaid
sequenceDiagram
    participant I as "Image Regions"
    participant P as "Preprocessor"
    participant R as "Recognizer"
    participant D as "Decoder"
    participant O as "Output"
    
    I->>P: Text region images
    P->>P: Resize & normalize
    P->>R: Processed batch
    R->>R: Extract features
    R->>R: LSTM sequence modeling
    R->>D: Character probabilities
    D->>D: Apply decoding strategy
    D->>O: Recognized text with confidence
    
    Note over P,R: First recognition pass
    
    R->>P: Low confidence results
    P->>P: Apply contrast adjustment
    P->>R: Reprocess with adjusted contrast
    R->>D: New character probabilities
    D->>O: Select best result
```

Sources: [easyocr/recognition.py:63-97](), [easyocr/recognition.py:186-233]()

## Recognition Models

EasyOCR's text recognition uses two generations of models with different architectures. The model choice depends on the language being recognized.

### Model Architecture

Both generation models follow a CNN-RNN-CTC architecture but with different configurations:

```mermaid
flowchart TD
    subgraph "Recognition Model Architecture"
        direction LR
        Input["Input Image"] --> FeatureExtractor["Feature Extractor (CNN)"]
        FeatureExtractor --> AdaptivePool["Adaptive Avg Pool"]
        AdaptivePool --> SeqModel["Sequence Modeling (Bi-LSTM)"]
        SeqModel --> Prediction["Prediction Layer"]
        Prediction --> Output["Character Probabilities"]
        
        subgraph "Generation 1"
            direction LR
            G1_Input["Input"] --> G1_CNN["Model.FeatureExtraction"]
            G1_CNN --> G1_LSTM["Model.SequenceModeling"]
            G1_LSTM --> G1_Linear["Model.Prediction"]
            G1_Linear --> G1_Output["Output"]
        end
        
        subgraph "Generation 2"
            direction LR
            G2_Input["Input"] --> G2_VGG["VGG_FeatureExtractor"]
            G2_VGG --> G2_LSTM["BidirectionalLSTM x2"]
            G2_LSTM --> G2_Linear["Linear Layer"]
            G2_Linear --> G2_Output["Output"]
        end
    end
```

Sources: [easyocr/model/vgg_model.py:1-36](), [easyocr/model/modules.py:82-101](), [easyocr/model/modules.py:102-124]()

### Generation 1 vs Generation 2 Models

| Aspect | Generation 1 | Generation 2 |
|--------|--------------|--------------|
| Architecture | CNN-RNN-CTC | VGG-based CNN with LSTM |
| Input Channel | 1 (grayscale) | 1 (grayscale) |
| Output Channel | 512 | 256 |
| Hidden Size | 512 | 256 |
| Languages | Thai, Chinese Traditional, Tamil, Bengali, Arabic, Devanagari | English, Chinese Simplified, Japanese, Korean, Telugu, Kannada, Cyrillic |
| Model Path | `model_storage_directory/[lang]_g1.pth` | `model_storage_directory/[lang]_g2.pth` |

Sources: [easyocr/easyocr.py:97-167](), [easyocr/recognition.py:153-184]()

### Feature Extractors

EasyOCR uses different types of feature extractors depending on the model:

1. **VGG Feature Extractor**: A convolutional network based on VGG architecture
2. **ResNet Feature Extractor**: Used in some custom models (though not as common)

The VGG feature extractor consists of convolutional blocks with max pooling layers to extract hierarchical features from the input image.

Sources: [easyocr/model/modules.py:102-124](), [easyocr/model/modules.py:126-264]()

## Decoding Methods

EasyOCR supports three decoding strategies to convert model predictions into text:

### 1. Greedy Decoding

The simplest approach that selects the most probable character at each position. This method is:
- Fast and efficient
- Default for Chinese models
- Used in cases where computational resources are limited

```python
# Simplified representation of greedy decoding logic
_, preds_index = preds_prob.max(2)  # Select highest probability characters
preds_str = converter.decode_greedy(preds_index.data)
```

Sources: [easyocr/recognition.py:124-129](), [easyocr/utils.py:327-343]()

### 2. Beam Search Decoding

A more sophisticated approach that explores multiple possible character sequences:
- Keeps track of multiple candidate sequences (beams)
- Balances between speed and accuracy
- Better handles ambiguous characters
- Can be controlled with the `beamWidth` parameter

Sources: [easyocr/recognition.py:130-132](), [easyocr/utils.py:181-270]()

### 3. Word Beam Search Decoding

An extension of beam search that incorporates dictionary knowledge:
- Utilizes language dictionaries to improve recognition
- Especially useful for known languages with available dictionaries
- Performs word-level matching
- Best results but more computationally intensive

Sources: [easyocr/recognition.py:133-134](), [easyocr/utils.py:345-384]()

```mermaid
flowchart LR
    subgraph "Decoding Process"
        I["Model Output\n(Character Probabilities)"] --> D{"Decoding Strategy"}
        D -->|"Greedy"| G["Select highest probability\ncharacters"]
        D -->|"Beam Search"| B["Explore multiple\npossible sequences"]
        D -->|"Word Beam Search"| W["Use dictionary to\nconstrain beam search"]
        
        G --> R["Recognized Text"]
        B --> R
        W --> R
    end
```

Sources: [easyocr/recognition.py:99-151](), [easyocr/utils.py:181-384]()

## Language Support and Model Selection

EasyOCR automatically selects the appropriate recognition model based on the specified languages. The selection process is handled in the `Reader` class initialization:

```mermaid
flowchart TD
    LangList["Requested Languages"] --> ModelSelector["Model Selector"]
    
    ModelSelector -->|"en"| EnglishModel["english_g2 (Generation 2)"]
    ModelSelector -->|"th"| ThaiModel["thai_g1 (Generation 1)"]
    ModelSelector -->|"ch_tra"| ChTraModel["zh_tra_g1 (Generation 1)"]
    ModelSelector -->|"ch_sim"| ChSimModel["zh_sim_g2 (Generation 2)"]
    ModelSelector -->|"ja"| JapaneseModel["japanese_g2 (Generation 2)"]
    ModelSelector -->|"ko"| KoreanModel["korean_g2 (Generation 2)"]
    ModelSelector -->|"Arabic languages"| ArabicModel["arabic_g1 (Generation 1)"]
    ModelSelector -->|"Cyrillic languages"| CyrillicModel["cyrillic_g2 (Generation 2)"]
    ModelSelector -->|"Other Latin"| LatinModel["latin_g2 (Generation 2)"]
    
    EnglishModel --> CharSets["Character Sets"]
    ThaiModel --> CharSets
    ChTraModel --> CharSets
    ChSimModel --> CharSets
    JapaneseModel --> CharSets
    KoreanModel --> CharSets
    ArabicModel --> CharSets
    CyrillicModel --> CharSets
    LatinModel --> CharSets
    
    CharSets --> RecogModel["Recognition Model"]
    Dictionaries --> RecogModel
    
    subgraph "Language Resources"
        CharSets
        Dictionaries["Language Dictionaries"]
    end
```

Sources: [easyocr/easyocr.py:110-167](), [easyocr/easyocr.py:281-309]()

### Character Sets and Dictionaries

For each supported language, EasyOCR loads:

1. Character sets defining the recognizable characters for that language
2. Optional dictionaries for post-processing and correction

The character sets are used to:
- Define the model's output classes (characters it can recognize)
- Filter irrelevant characters for specific languages
- Support multi-language recognition

Dictionaries are used for:
- Word beam search decoding
- Post-recognition correction
- Improving accuracy for known languages

Sources: [easyocr/easyocr.py:288-309](), [easyocr/utils.py:273-310]()

## Integration with OCR Pipeline

The recognition system is integrated with the overall OCR pipeline through the `Reader` class, which coordinates the detection and recognition processes:

```mermaid
flowchart TD
    subgraph "OCR Pipeline"
        Image["Input Image"] --> Detection["Text Detection\n(CRAFT/DBNet)"]
        Detection --> TextRegions["Text Regions"]
        TextRegions --> Recognition["Text Recognition\n(CNN-RNN-CTC)"]
        Recognition --> RawText["Raw Text"]
        RawText --> PostProcess["Post-Processing"]
        PostProcess --> FinalOutput["Final Output"]
    end
    
    subgraph "recognize() Method Flow"
        Input["Image & Regions"] --> PrepareImages["Prepare Image List"]
        PrepareImages --> RecogPass1["First Recognition Pass"]
        RecogPass1 --> CheckConfidence{"Confidence\n> Threshold?"}
        CheckConfidence -->|"Yes"| CombineResults["Combine Results"]
        CheckConfidence -->|"No"| AdjustContrast["Adjust Contrast"]
        AdjustContrast --> RecogPass2["Second Recognition Pass"]
        RecogPass2 --> SelectBest["Select Best Result"]
        SelectBest --> CombineResults
        CombineResults --> Output["Return Results"]
    end
```

Sources: [easyocr/easyocr.py:353-438](), [easyocr/recognition.py:186-233]()

### Recognition Interface

The `Reader` class provides two main methods for recognition:

1. `recognize()`: Processes already detected text regions
   - Takes preprocessed image and text box coordinates
   - Returns recognized text with confidence scores

2. `readtext()`: Performs full OCR (detection + recognition)
   - Takes an input image
   - Returns detected and recognized text

Sources: [easyocr/easyocr.py:353-438](), [easyocr/easyocr.py:440-473]()

## Performance Considerations

### Two-Pass Recognition

EasyOCR uses a two-pass recognition approach for better accuracy:

1. First pass: Standard recognition on all regions
2. Second pass: For low-confidence results, adjust contrast and re-recognize
3. Final result: Choose the highest confidence prediction

This approach helps with difficult text regions that may have poor contrast or lighting issues.

Sources: [easyocr/recognition.py:205-232]()

### Batch Processing

The recognition system supports batch processing to improve throughput:

- Multiple text regions can be processed in parallel
- Configurable batch size via the `batch_size` parameter
- Parallelization with multiple workers (`workers` parameter)
- GPU acceleration when available

Sources: [easyocr/easyocr.py:377-407](), [easyocr/recognition.py:201-206]()

### Quantization

For CPU-based deployments, the recognition model supports quantization:

- Reduces model size and memory footprint
- Speeds up inference on CPU
- Controlled by the `quantize` parameter in the `Reader` initialization
- Converts model weights to 8-bit integers (INT8)

Sources: [easyocr/recognition.py:175-179](), [easyocr/easyocr.py:32-90]()

---

