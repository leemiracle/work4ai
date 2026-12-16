<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 5 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/training/classifier_tester.cpp](src/training/classifier_tester.cpp)
- [src/training/cntraining.cpp](src/training/cntraining.cpp)
- [src/training/common/commontraining.cpp](src/training/common/commontraining.cpp)
- [src/training/common/commontraining.h](src/training/common/commontraining.h)
- [src/training/lstmeval.cpp](src/training/lstmeval.cpp)
- [src/training/mftraining.cpp](src/training/mftraining.cpp)
- [src/training/set_unicharset_properties.cpp](src/training/set_unicharset_properties.cpp)
- [src/training/shapeclustering.cpp](src/training/shapeclustering.cpp)
- [src/wordrec/associate.h](src/wordrec/associate.h)

</details>



## Purpose and Scope

The Training System encompasses all components and tools required to create trained language models for Tesseract OCR. This includes synthetic data generation, training data management, neural network training for LSTM models, legacy classifier training, and packaging of trained components into `.traineddata` files.

This parent page provides a high-level overview of the training pipeline. For detailed technical information, refer to the child pages:
- [Training Data Management](#5.1) —ImageData, DocumentData, DocumentCache, and dataset caching strategies
- [LSTM Training](#5.2) — LSTMTrainer, lstmtraining, combine_lang_model, and network architecture
- [Legacy Training Tools](#5.3) — clustering, mftraining, cntraining, shapeclustering, and MasterTrainer
- [Training Tools and Utilities](#5.4) — text2image, Pango rendering, unicharset_extractor, dawg2wordlist/wordlist2dawg, and combine_tessdata
- [Traineddata File Format](#5.5) — traineddata file structure, TessdataManager, and unicharcompress recoder

## Training Pipeline Architecture

The training system follows a multi-stage pipeline from raw data to deployed models, bridging natural language concepts to concrete code implementations across the training binaries and libraries.

Title: Training Pipeline Code Mapping
```mermaid
flowchart TD
    RawData["RawTrainingData"] --> Text2Image["text2image\n(text2image.cpp)"]
    RawData --> UnicharExtract["unicharset_extractor\n(unicharset_extractor.cpp)"]
    Text2Image --> ImageDataStruct["ImageData / DocumentData\n([src/ccstruct/imagedata.h]())"]
    UnicharExtract --> MasterTr["MasterTrainer\n([src/training/common/commontraining.h]())"]
    ImageDataStruct --> MasterTr
    
    MasterTr --> Branch{TrainingMode}
    
    Branch -->|LSTM Mode| LSTMBuild["lstmtrainer\n(LSTMTrainer)"]
    Branch -->|Legacy Mode| LegacyBuild["mftraining / cntraining / shapeclustering\n([src/training/mftraining.cpp](), [src/training/cntraining.cpp](), [src/training/shapeclustering.cpp]())"]
    
    LSTMBuild --> Combine["combine_tessdata\n(TessdataManager)"]
    LegacyBuild --> Combine
    
    Combine --> TraineddataFile["lang.traineddata"]
```
Sources: [src/training/common/commontraining.h:130-131](), [src/training/shapeclustering.cpp:50-67](), [src/training/mftraining.cpp:90-110](), [src/training/cntraining.cpp:122-133]()

## Training Data Management

Training data management revolves around efficiently loading, caching, and serializing training samples and documents. The core classes include `ImageData`, `DocumentData`, and `DocumentCache`, backed by the platform-independent serialization utility `TFile`.

For complete details on sample sets, caching strategies (`CS_SEQUENTIAL` and `CS_ROUND_ROBIN`), and memory management, see [Training Data Management](#5.1).

Sources: [src/ccstruct/imagedata.h:42-143](), [src/ccstruct/imagedata.cpp:46-532]()

## LSTM Training

LSTM neural network training utilizes connectionist temporal classification (CTC) loss, beam search decoders, and specialized evaluation tools. The training is driven by binaries like `lstmtraining` and evaluated using `lstmeval`.

Title: LSTM Training Code Mapping
```mermaid
flowchart TD
    EvalInput["eval_listfile"] --> LstmMgr["TessdataManager\n([src/training/lstmeval.cpp]())"]
    ModelFile["--model / --traineddata"] --> LstmMgr
    LstmMgr --> LstTester["LSTMTester\n([src/training/lstmeval.cpp]())"]
    LstTester --> EvalResult["RunEvalSync()\n(Accuracy Metrics)"]
    
    Checkpoint["Training Checkpoint"] --> LstmTrain["lstmtrainer\n(LSTMTrainer / CTC)"]
    LstmTrain --> LangModel["combine_lang_model"]
    LangModel --> RecodeBeam["RecodeBeamSearch"]
```
Sources: [src/training/lstmeval.cpp:43-68]()

For detailed documentation on the network builder, `LSTMTrainer`, and evaluation utilities, see [LSTM Training](#5.2).

## Legacy Training Tools

The legacy training pipeline relies on feature extraction, prototype clustering, and shape analysis to generate classifiers for the legacy engine mode. 

Title: Legacy Training Code Mapping
```mermaid
flowchart TD
    TrFiles[".tr Files"] --> LoadTr["LoadTrainingData()\n([src/training/common/commontraining.cpp]())"]
    LoadTr --> MasterTrObj["MasterTrainer\n([src/training/common/commontraining.h]())"]
    
    MasterTrObj --> ShapeClust["shapeclustering\n([src/training/shapeclustering.cpp]())"]
    MasterTrObj --> MfTrain["mftraining\n([src/training/mftraining.cpp]())"]
    MasterTrObj --> CnTrain["cntraining\n([src/training/cntraining.cpp]())"]
    
    ShapeClust --> ShapeTableObj["ShapeTable\n([src/training/common/commontraining.cpp]())"]
    MfTrain --> ClusterObj["CLUSTERER / ClusterSamples()\n([src/training/mftraining.cpp]())"]
    CnTrain --> NormProto["WriteNormProtos()\n([src/training/cntraining.cpp]())"]
    
    ShapeTableObj --> OutFiles["inttemp, normproto, pffmtable, shapetable"]
    ClusterObj --> OutFiles
    NormProto --> OutFiles
```
Sources: [src/training/common/commontraining.cpp:130-131](), [src/training/common/commontraining.h:111-131](), [src/training/shapeclustering.cpp:50-67](), [src/training/mftraining.cpp:90-110](), [src/training/cntraining.cpp:122-138]()

For comprehensive coverage of clustering configurations (`CLUSTERCONFIG`), `MasterTrainer`, and output file generation, see [Legacy Training Tools](#5.3).

## Training Tools and Utilities

The Tesseract training suite includes numerous standalone helper binaries and utilities for dataset preparation, string normalization, and component assembly:
- `text2image`: Synthetic image generation using Pango and Cairo.
- `unicharset_extractor`: Character set discovery and ICU property extraction.
- `set_unicharset_properties`: Unicode property management for unicharsets ([src/training/set_unicharset_properties.cpp:39-40]()).
- `wordlist2dawg` / `dawg2wordlist`: DAWG compilation and extraction.
- `combine_tessdata`: Assembly tool for `.traineddata` files.
- `classifier_tester`: Test harness for evaluating shape classifiers (`TessClassifier`) against training data ([src/training/classifier_tester.cpp:119-122]()).

For further details on these utilities and rendering libraries, see [Training Tools and Utilities](#5.4).

Sources: [src/training/set_unicharset_properties.cpp:39-40](), [src/training/classifier_tester.cpp:119-122]()

## Traineddata File Format

The final artifact of the training pipeline is a single `.traineddata` file, which bundles all language-specific components (unicharset, LSTM model, legacy tables, language models, and ambiguities). Components are managed and accessed via `TessdataManager`.

For deep-dive documentation on file structure, compression, and component organization, see [Traineddata File Format](#5.5).

Sources: [src/training/lstmeval.cpp:43-44]()

---

