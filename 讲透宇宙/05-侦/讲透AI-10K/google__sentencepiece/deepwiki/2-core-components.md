<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model_interface.cc](src/model_interface.cc)
- [src/model_interface.h](src/model_interface.h)
- [src/sentencepiece_processor.cc](src/sentencepiece_processor.cc)
- [src/sentencepiece_processor.h](src/sentencepiece_processor.h)
- [src/sentencepiece_processor_test.cc](src/sentencepiece_processor_test.cc)

</details>



This page provides a high-level overview of the main functional components in SentencePiece, explaining how they work together to enable tokenization and model training. For information about using these components through programming interfaces, see [Programming Interfaces](#3).

SentencePiece is built around three core functional areas:
1. **Tokenization Engine**: Responsible for converting raw text into token sequences (encoding) and converting token sequences back to text (decoding) via `SentencePieceProcessor` [src/sentencepiece_processor.h:140]() and `ModelInterface` [src/model_interface.h:54]().
2. **Training System**: Handles the process of learning tokenization models from raw text data using `TrainerInterface`.
3. **Model Types**: Different tokenization algorithms supported by SentencePiece (Unigram, BPE, Character, Word) sharing the `ModelInterface` abstraction [src/model_interface.h:54]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        RawText["RawText (absl::string_view)"]
    end

    subgraph "CodeEntitySpace"
        SPP["SentencePieceProcessor\n[src/sentencepiece_processor.h:140]"]
        Norm["normalizer::Normalizer\n[src/sentencepiece_processor.cc:139]"]
        Model["ModelInterface\n[src/model_interface.h:54]"]
        Trainer["SentencePieceTrainer\n[src/sentencepiece_trainer.h]"]
    end

    subgraph "ModelStorage"
        Proto["ModelProto\n[src/sentencepiece_model.proto]"]
    end

    RawText --> SPP
    SPP --> Norm
    Norm --> Model
    Trainer --> Proto
    Proto --> Model
    Model --> SPP
```
Sources:
- [src/sentencepiece_processor.h:140-193]()
- [src/sentencepiece_processor.cc:138-140]()
- [src/model_interface.h:54-85]()

---

## 2.1 Tokenization Engine

The Tokenization Engine handles the conversion between text and token IDs. It coordinates text normalization, segmentation via loaded models, and denormalization. The primary class for this functionality is `SentencePieceProcessor` [src/sentencepiece_processor.h:140](), which loads a `ModelProto` [src/sentencepiece_processor.cc:118]() and initializes a `ModelInterface` [src/sentencepiece_processor.cc:138]() and `normalizer::Normalizer` [src/sentencepiece_processor.cc:139](). It provides `Encode` and `Decode` methods for converting between raw text and token sequences.

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        Input["absl::string_view input"]
        Processor["SentencePieceProcessor::Encode()\n[src/sentencepiece_processor.h:178]"]
        Normalizer["normalizer::Normalizer\n[src/sentencepiece_processor.cc:139]"]
        ModelEnc["ModelInterface::Encode()\n[src/model_interface.h:84]"]
        Output["std::vector<int> ids"]
    end

    Input --> Processor
    Processor --> Normalizer
    Normalizer --> ModelEnc
    ModelEnc --> Output
```

For detailed explanation of the tokenization and detokenization process in `SentencePieceProcessor`, extra options, byte fallback, offset mapping, and parallel encode, see [Tokenization Engine](#2.1).

Sources:
- [src/sentencepiece_processor.cc:118-139]()
- [src/sentencepiece_processor.h:140-193]()
- [src/model_interface.h:84-85]()

---

## 2.2 Training System

The Training System learns tokenization models from raw text corpora. It manages sentence loading, normalizer specification, vocabulary extraction, and model serialization into protocol buffers. The `SentencePieceTrainer` class orchestrates the training process, which internally uses a `TrainerInterface` [src/trainer_interface.cc:15]() to implement the specific training algorithm.

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        CLI["spm_train_main.cc"]
        Trainer["SentencePieceTrainer\n[src/sentencepiece_trainer.h]"]
        TrainerInt["TrainerInterface\n[src/trainer_interface.cc:15]"]
        ModelProto["ModelProto\n[src/sentencepiece_model.proto]"]
    end

    CLI --> Trainer
    Trainer --> TrainerInt
    TrainerInt --> ModelProto
```

For details on the `TrainerInterface` pipeline, sentence loading, meta-pieces, serialization, and trainer factory, see [Training System](#2.2).

### 2.2.1 Unigram Model Training
For details on Unigram trainer internals, seed piece mining via suffix arrays, EM steps, and discrete and sparse pruning, see [Unigram Model Training](#2.2.1).

### 2.2.2 BPE, Word and Char Trainers
For details on BPE merge-based training plus the simpler word and character trainers and their unit tests, see [BPE, Word and Char Trainers](#2.2.2).

Sources:
- [src/trainer_interface.cc:15-165]()

---

## 2.3 Model Types

SentencePiece supports multiple tokenization model types under a shared model abstraction (`ModelInterface` [src/model_interface.h:54]()). Each model implements algorithm-specific segmentation logic while exposing a uniform API for encoding (`Encode`, `NBestEncode`, `SampleEncode`) and providing access to piece information (`PieceToId`, `IdToPiece`, `GetPieceSize`, `GetScore`) [src/model_interface.h:73-140](). The `ModelFactory::Create` [src/sentencepiece_processor.cc:138]() method is responsible for instantiating the correct model type based on the `ModelProto`.

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        Base["ModelInterface\n[src/model_interface.h:54]"]
        Unigram["UnigramModel"]
        BPE["BPEModel"]
        Char["CharModel"]
        Word["WordModel"]
    end

    Base --> Unigram
    Base --> BPE
    Base --> Char
    Base --> Word
```

For details on the shared `ModelInterface` abstraction, see [Model Types](#2.3).

### 2.3.1 Unigram Lattice and Sampling
For details on the lattice structure, Viterbi decoding, N-best A* search, Gumbel sampling, and the optimized streaming encoder, see [Unigram Lattice and Sampling](#2.3.1).

### 2.3.2 Model Protos and Specifications
For details on `sentencepiece_model.proto`, `sentencepiece.proto`, `TrainerSpec`, `NormalizerSpec`, and spec parsing, see [Model Protos and Specifications](#2.3.2).

Sources:
- [src/sentencepiece_processor.cc:138-138]()
- [src/model_interface.h:54-140]()

---

