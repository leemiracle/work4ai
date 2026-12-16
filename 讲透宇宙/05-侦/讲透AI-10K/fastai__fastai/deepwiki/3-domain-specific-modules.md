<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · page 3 Domain-Specific Modules · fetched 2026-11-19 -->

# Domain-Specific Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/tabular/core.py](fastai/tabular/core.py)
- [fastai/text/data.py](fastai/text/data.py)
- [fastai/vision/data.py](fastai/vision/data.py)
- [nbs/08_vision.data.ipynb](nbs/08_vision.data.ipynb)
- [nbs/31_text.data.ipynb](nbs/31_text.data.ipynb)
- [nbs/40_tabular.core.ipynb](nbs/40_tabular.core.ipynb)

</details>



This page provides a high-level overview of fastai's specialized domain modules, which extend the library's core architecture [1.1]() to support specific data modalities including computer vision, natural language processing, tabular data, collaborative filtering, and medical imaging. Because this is a parent page, deep technical explanations are delegated to dedicated child pages.

```mermaid
graph TD
    subgraph "Core Systems"
        DataBlock["DataBlock API"]
        Learner["Learner & Training Loop"]
    end

    subgraph "Domain-Specific Modules"
        Vision["3.1 Computer Vision"]
        Text["3.2 Natural Language Processing"]
        Tabular["3.3 Tabular Data"]
        CollabMedical["3.4 Collaborative Filtering & Medical"]
    end

    DataBlock --> Vision
    DataBlock --> Text
    DataBlock --> Tabular
    DataBlock --> CollabMedical

    Learner --> Vision
    Learner --> Text
    Learner --> Tabular
    Learner --> CollabMedical
```
Sources: [fastai/vision/data.py:1-125](), [fastai/text/data.py:1-149](), [fastai/tabular/core.py:1-139]()

---

## 3.1. Computer Vision

The computer vision module supplies specialized classes, transformation blocks, and dataloaders to handle image classification, object detection, segmentation, and keypoint regression tasks [fastai/vision/data.py:82-111](). It integrates tightly with Pillow (`PILImage`, `PILMask`) and PyTorch tensors (`TensorImage`, `TensorBBox`, `TensorPoint`), managing coordinate scaling, padding via `bb_pad`, and empty bounding box cleanup via `clip_remove_empty` [fastai/vision/data.py:45-66, 82-100](). 

For complete documentation on vision data pipelines, augmentations (`aug_transforms`), transfer learning architectures (`xresnet`, `unet`, `timm`), and GAN infrastructure (`GANLearner`), see [Computer Vision](#3.1).

```mermaid
graph LR
    subgraph "Vision Core"
        PIL["PILImage / PILMask"]
        Tensors["TensorImage / TensorBBox"]
    end

    subgraph "Blocks & Dls"
        Blocks["ImageBlock / BBoxBlock"]
        DLs["ImageDataLoaders"]
    end

    PIL --> Blocks
    Tensors --> Blocks
    Blocks --> DLs
```
Sources: [fastai/vision/data.py:82-125]()

---

## 3.2. Natural Language Processing

The natural language processing (NLP) module offers robust tools for text preprocessing, tokenization, numericalization, and language modeling [fastai/text/data.py:1-149](). Raw text is processed through rule-based tokenizers and converted to tensor representations (`TensorText`, `LMTensorText`) via the `Numericalize` transform, which constructs vocabularies aligned with mixed-precision requirements (sizes padded to multiples of 8) [nbs/31_text.data.ipynb:116-200]().

For detailed guides on tokenization rules, `LMDataLoader`, `SortedDL`, AWD-LSTM models, and the ULMFiT transfer learning workflow, see [Natural Language Processing](#3.2).

```mermaid
graph TD
    Text["Raw Text"] --> Tokenizer["TokenizeWithRules"]
    Tokenizer --> Numericalize["Numericalize & Vocab"]
    Numericalize --> TextTensor["TensorText / LMTensorText"]
    TextTensor --> LMDL["LMDataLoader / SortedDL"]
```
Sources: [fastai/text/data.py:30-111](), [nbs/31_text.data.ipynb:116-200]()

---

## 3.3. Tabular Data

The tabular module handles structured data frames, enabling automated feature engineering, categorical embedding configuration, and memory optimization [fastai/tabular/core.py:1-139](). Utilities like `make_date`, `add_datepart`, and `add_elapsed_times` extract rich temporal features, while `cont_cat_split` automatically separates continuous and categorical columns based on cardinality [fastai/tabular/core.py:20-94](). Memory usage is minimized using `df_shrink` and `df_shrink_dtypes` [fastai/tabular/core.py:97-129]().

For full documentation on `TabularPandas`, preprocessing pipelines (`TabularProc`), and tabular neural network architectures, see [Tabular Data](#3.3).

```mermaid
graph TD
    Raw["Pandas DataFrame"] --> Date["add_datepart & add_elapsed_times"]
    Date --> Split["cont_cat_split"]
    Split --> Shrink["df_shrink"]
    Shrink --> TabularObj["TabularPandas Dataset"]
```
Sources: [fastai/tabular/core.py:20-129]()

---

## 3.4. Collaborative Filtering and Medical

The collaborative filtering module implements matrix factorization and embedding dot-product models for recommendation systems. Additionally, the medical imaging and text submodules provide specialized support for handling DICOM files, windowing pixel intensities, and processing clinical text data within fastai's `DataBlock` paradigm.

For detailed workflows on recommendation architectures and DICOM medical data pipelines, see [Collaborative Filtering and Medical](#3.4).

```mermaid
graph LR
    Collab["Collab Filtering Models"] --> DotProd["Embedding Dot Product"]
    Medical["Medical Imaging"] --> DICOM["DICOM Handling & Windowing"]
```
Sources: [fastai/vision/data.py:82-106](), [fastai/tabular/core.py:1-30]()

---

