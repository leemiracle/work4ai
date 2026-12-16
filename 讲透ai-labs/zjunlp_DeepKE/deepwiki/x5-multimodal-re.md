<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · extra page Multimodal RE · fetched 2026-11-19 -->

# Multimodal RE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ner/multimodal/README.md](example/ner/multimodal/README.md)
- [example/ner/multimodal/README_CN.md](example/ner/multimodal/README_CN.md)
- [example/ner/multimodal/mner_model.png](example/ner/multimodal/mner_model.png)
- [example/re/multimodal/README.md](example/re/multimodal/README.md)
- [example/re/multimodal/README_CN.md](example/re/multimodal/README_CN.md)
- [example/re/multimodal/mre_model.png](example/re/multimodal/mre_model.png)

</details>



## Purpose and Scope

This document covers the Multimodal Relation Extraction (Multimodal RE) component of DeepKE, which extracts relationships between entities using both text and image data. Multimodal RE extends traditional text-based relation extraction by incorporating visual information, enhancing extraction accuracy, especially for visually-related entities and relationships.

For information about other relation extraction approaches in DeepKE, see:
- Standard RE for text-only supervised relation extraction [(5.2.1)](#5.2.1)
- Few-Shot RE for low-resource scenarios [(5.2.2)](#5.2.2)
- Document-level RE for capturing relationships across longer texts [(5.2.3)](#5.2.3)

Sources: [example/re/multimodal/README.md:1-9]()

## Model Architecture: IFAformer

IFAformer (Implicit Feature Alignment Transformer) is the core model for the Multimodal RE component in DeepKE. It features a dual-encoder architecture with implicit feature alignment, using unified Transformer structures for both visual and textual processing without explicitly designing modal alignment modules.

```mermaid
flowchart TD
    subgraph "IFAformer Architecture"
        Input["Input: Text + Image"]
        TextEncoder["Text Encoder (BERT)"]
        VisualEncoder["Visual Encoder (CLIP-ViT)"]
        LocalVisual["Local Visual Features\n(Visual Objects)"]
        CrossModal["Cross-Modal Feature Processing"]
        Classifier["Relation Classifier"]
        Output["Relation Prediction"]
        
        Input --> TextEncoder
        Input --> VisualEncoder
        Input --> LocalVisual
        TextEncoder --> CrossModal
        VisualEncoder --> CrossModal
        LocalVisual --> CrossModal
        CrossModal --> Classifier
        Classifier --> Output
    end
```

The architecture has the following key components:

1. **Text Encoder**: Processes the textual input using a pre-trained BERT model to extract contextual embeddings.

2. **Visual Encoder**: Uses CLIP-ViT (Vision Transformer from CLIP) to extract global visual features from the entire image.

3. **Local Visual Features**: Incorporates visual objects detected using:
   - RCNN (Region-based Convolutional Neural Network)
   - Visual grounding techniques

4. **Cross-Modal Processing**: Implements implicit feature alignment between text and visual modalities without explicit alignment structures.

5. **Relation Classifier**: A classification layer that predicts relationship types based on the fused multimodal features.

Sources: [example/re/multimodal/README.md:7-13](), [example/re/multimodal/README_CN.md:7-14]()

## Implementation Structure

The Multimodal RE component is organized as follows in the DeepKE codebase:

```mermaid
graph TD
    subgraph "Multimodal RE Directory Structure"
        root["example/re/multimodal/"]
        conf["conf/ (Configuration Files)"]
        train_yaml["conf/train.yaml"]
        predict_yaml["conf/predict.yaml"]
        model_yaml["conf/model/*.yaml"]
        
        data["data/ (MNRE Dataset)"]
        img_detect["data/img_detect/ (RCNN Detected Objects)"]
        img_vg["data/img_vg/ (Visual Grounding Objects)"]
        img_org["data/img_org/ (Original Images)"]
        txt["data/txt/ (Text Data)"]
        rel2id["data/ours_rel2id.json (Relation Set)"]
        
        code["Code Files"]
        run["run.py (Training Entry)"]
        predict["predict.py (Prediction Entry)"]
        
        checkpoint["checkpoint/ (Saved Models)"]
        
        root --> conf
        root --> data
        root --> code
        root --> checkpoint
        
        conf --> train_yaml
        conf --> predict_yaml
        conf --> model_yaml
        
        data --> img_detect
        data --> img_vg
        data --> img_org
        data --> txt
        data --> rel2id
        
        code --> run
        code --> predict
    end
```

The implementation integrates with the broader DeepKE framework while maintaining a modular structure specific to multimodal relation extraction tasks.

Sources: [example/re/multimodal/README.md:114-166](), [example/re/multimodal/README_CN.md:113-145]()

## Dataset: MNRE

The Multimodal RE component uses the MNRE (Multimodal Named Relation Extraction) dataset, which contains:

1. Text data with annotated entity pairs and their relations
2. Corresponding images related to the text
3. Detected visual objects to enhance relational understanding

The dataset is organized as follows:

| Component | Description |
|-----------|-------------|
| `img_detect` | Objects detected using RCNN |
| `img_vg` | Objects detected using visual grounding |
| `img_org` | Original images |
| `txt` | Text data with relation annotations |
| `vg_data` | Binding between original images and visual grounding data |
| `ours_rel2id.json` | Relation set mapping |

Visual objects are detected using two complementary approaches:
- **RCNN (Faster R-CNN)**: Region-based object detection
- **Visual Grounding**: Alignment of textual entities with image regions

Sources: [example/re/multimodal/README.md:126-137](), [example/re/multimodal/README_CN.md:126-137]()

## Usage Workflow

```mermaid
flowchart LR
    subgraph "Multimodal RE Workflow"
        download["Download Code & Data"]
        install["Install Dependencies"]
        configure["Configure Parameters"]
        train["Train Model (run.py)"]
        checkpoint["Save Checkpoint"]
        predict["Predict Relations (predict.py)"]
        
        download --> install
        install --> configure
        configure --> train
        train --> checkpoint
        checkpoint --> predict
    end
```

### Installation and Setup

1. Clone the DeepKE repository:
   ```bash
   git clone https://github.com/zjunlp/DeepKE.git
   cd DeepKE/example/re/multimodal
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download the MNRE dataset:
   ```bash
   wget 120.27.214.45/Data/re/multimodal/data.tar.gz
   tar -xzvf data.tar.gz
   ```

> **Note:** There is a compatibility issue with transformers versions. While DeepKE generally requires `transformers==3.4.0`, the CLIP-ViT model needs `transformers==4.11.3`. Consider downloading the pre-trained model from Hugging Face and using the local path to load it.

Sources: [example/re/multimodal/README.md:100-137](), [example/re/multimodal/README_CN.md:101-128]()

### Training and Evaluation

1. **Configuration**: 
   - Parameters, model paths, and other configurations are stored in `.yaml` files in the `conf` directory.
   - Key configuration files:
     - `train.yaml`: Training parameters
     - `predict.yaml`: Prediction parameters

2. **Training**:
   ```bash
   python run.py
   ```
   - Trained models are saved in the `checkpoint` directory by default.
   - To continue training from a previous checkpoint, modify `load_path` in `train.yaml`.

3. **Prediction**:
   ```bash
   python predict.py
   ```
   - Set the trained model path in `predict.yaml` before prediction.
   - Pre-trained models for MNRE are available for direct use.

Sources: [example/re/multimodal/README.md:147-166](), [example/re/multimodal/README_CN.md:138-145]()

## Experimental Results

IFAformer achieves state-of-the-art performance on the MNRE dataset, significantly outperforming both text-only and other multimodal approaches.

### Performance Comparison

| Methods | Acc | Precision | Recall | F1 |
|---------|-----|-----------|--------|------|
| **Text-Only** |
| PCNN* | 73.36 | 69.14 | 43.75 | 53.59 |
| BERT* | 71.13 | 58.51 | 60.16 | 59.32 |
| MTB* | 75.34 | 63.28 | 65.16 | 64.20 |
| **Text+Image** |
| BERT+SG+Att | 74.59 | 60.97 | 66.56 | 63.64 |
| ViLBERT | 74.89 | 64.50 | 61.86 | 63.61 |
| MEGA | 76.15 | 64.51 | 68.44 | 66.41 |
| **IFAformer (Ours)** |
| Vanilla IFAformer | 87.75 | 69.90 | 68.11 | 68.99 |
| w/o Text Attn. | 76.21 | 66.95 | 61.72 | 64.23 |
| w/ Visual Objects | **92.38** | **82.59** | **80.78** | **81.67** |

### Key Findings

1. **Visual Objects Impact**: The most significant improvement comes from incorporating visual objects (RCNN + visual grounding), achieving 81.67% F1 score.

2. **Text Attention Importance**: Removing text attention mechanisms reduces performance significantly, highlighting the importance of textual context.

3. **Multimodal Superiority**: All multimodal approaches outperform text-only methods, demonstrating the value of visual information for relation extraction.

Sources: [example/re/multimodal/README.md:15-98](), [example/re/multimodal/README_CN.md:16-99]()

## Integration with DeepKE Framework

```mermaid
flowchart TD
    subgraph "DeepKE Framework Integration"
        Core["DeepKE Core"]
        
        subgraph "Relation Extraction"
            RE_Standard["Standard RE"]
            RE_FewShot["Few-Shot RE"]
            RE_Document["Document-level RE"]
            RE_Multimodal["Multimodal RE (IFAformer)"]
        end
        
        subgraph "Other Tasks"
            NER["Named Entity Recognition"]
            AE["Attribute Extraction"]
            Triple["Triple Extraction"]
            LLM["LLM-based Extraction"]
        end
        
        Core --> RE_Standard & RE_FewShot & RE_Document & RE_Multimodal
        Core --> NER & AE & Triple & LLM
        
        subgraph "Multimodal RE Components"
            IFAformer["IFAformer Model"]
            TextEnc["Text Encoder"]
            VisualEnc["Visual Encoder"]
            ObjDetection["Object Detection"]
            DataProc["Data Processing"]
        end
        
        RE_Multimodal --> IFAformer
        IFAformer --> TextEnc & VisualEnc & ObjDetection & DataProc
    end
```

The Multimodal RE component fits into the broader DeepKE framework as one of the specialized relation extraction modules. It shares the core infrastructure with other components while implementing its unique multimodal architecture.

Key integration points:

1. **Configuration System**: Uses the same Hydra-based configuration system as other DeepKE components.

2. **Entry Points**: Shares common entry point patterns with `run.py` for training and `predict.py` for inference.

3. **Extension of RE**: Extends the standard relation extraction capabilities with multimodal features.

4. **Model Architecture**: Contributes the IFAformer architecture for multimodal processing.

Sources: [example/re/multimodal/README.md:7-13](), [example/re/multimodal/README_CN.md:7-14]()

## Requirements and Dependencies

The Multimodal RE component has the following dependencies:

- Python 3.8
- torch 1.5
- transformers 3.4.0 (but CLIP-ViT requires transformers 4.11.3)
- hydra-core 1.0.6
- deepke

Handling the transformers version conflict:
1. Download the pre-trained CLIP-ViT model from Hugging Face: `openai/clip-vit-base-patch32`
2. Use the local path to load the model instead of downloading it at runtime

Sources: [example/re/multimodal/README.md:100-110](), [example/re/multimodal/README_CN.md:101-109]()

## References

The IFAformer model is described in detail in the following paper:

```
Li, L., Chen, X., Qiao, S., Xiong, F., Chen, H., & Zhang, N. (2022). 
On Analyzing the Role of Image for Visual-enhanced Relation Extraction. 
AAAI Student Abstract and Poster Program (AAAI SA'23).
```

The original paper provides detailed technical explanations and analysis of visual information's role in relation extraction.

Sources: [example/re/multimodal/README.md:168-191](), [example/re/multimodal/README_CN.md:147-170]()

---

