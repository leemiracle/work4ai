<!-- source: DeepWiki mcp.deepwiki.com · repo kaldi-asr/kaldi · page 5 Decoding System · fetched 2026-11-19 -->

# Decoding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TODO](src/TODO)
- [src/bin/Makefile](src/bin/Makefile)
- [src/decoder/Makefile](src/decoder/Makefile)
- [src/decoder/biglm-faster-decoder.h](src/decoder/biglm-faster-decoder.h)
- [src/decoder/decodable-matrix.cc](src/decoder/decodable-matrix.cc)
- [src/decoder/decoder-wrappers.cc](src/decoder/decoder-wrappers.cc)
- [src/decoder/decoder-wrappers.h](src/decoder/decoder-wrappers.h)
- [src/decoder/faster-decoder.cc](src/decoder/faster-decoder.cc)
- [src/decoder/faster-decoder.h](src/decoder/faster-decoder.h)
- [src/decoder/grammar-fst.cc](src/decoder/grammar-fst.cc)
- [src/decoder/grammar-fst.h](src/decoder/grammar-fst.h)
- [src/decoder/lattice-biglm-faster-decoder.h](src/decoder/lattice-biglm-faster-decoder.h)
- [src/decoder/lattice-faster-decoder.cc](src/decoder/lattice-faster-decoder.cc)
- [src/decoder/lattice-faster-decoder.h](src/decoder/lattice-faster-decoder.h)
- [src/decoder/lattice-faster-online-decoder.cc](src/decoder/lattice-faster-online-decoder.cc)
- [src/decoder/lattice-faster-online-decoder.h](src/decoder/lattice-faster-online-decoder.h)
- [src/decoder/lattice-incremental-decoder.cc](src/decoder/lattice-incremental-decoder.cc)
- [src/decoder/lattice-incremental-decoder.h](src/decoder/lattice-incremental-decoder.h)
- [src/decoder/lattice-incremental-online-decoder.cc](src/decoder/lattice-incremental-online-decoder.cc)
- [src/decoder/lattice-incremental-online-decoder.h](src/decoder/lattice-incremental-online-decoder.h)
- [src/decoder/lattice-simple-decoder.cc](src/decoder/lattice-simple-decoder.cc)
- [src/decoder/lattice-simple-decoder.h](src/decoder/lattice-simple-decoder.h)
- [src/decoder/simple-decoder.cc](src/decoder/simple-decoder.cc)
- [src/decoder/simple-decoder.h](src/decoder/simple-decoder.h)
- [src/doc/grammar.dox](src/doc/grammar.dox)
- [src/feat/Makefile](src/feat/Makefile)
- [src/featbin/Makefile](src/featbin/Makefile)
- [src/fgmmbin/Makefile](src/fgmmbin/Makefile)
- [src/fstbin/Makefile](src/fstbin/Makefile)
- [src/fstbin/make-grammar-fst.cc](src/fstbin/make-grammar-fst.cc)
- [src/fstext/Makefile](src/fstext/Makefile)
- [src/fstext/grammar-context-fst.h](src/fstext/grammar-context-fst.h)
- [src/gmm/Makefile](src/gmm/Makefile)
- [src/gmmbin/Makefile](src/gmmbin/Makefile)
- [src/gmmbin/gmm-latgen-simple.cc](src/gmmbin/gmm-latgen-simple.cc)
- [src/hmm/Makefile](src/hmm/Makefile)
- [src/lat/Makefile](src/lat/Makefile)
- [src/lat/lattice-functions.cc](src/lat/lattice-functions.cc)
- [src/lat/lattice-functions.h](src/lat/lattice-functions.h)
- [src/latbin/Makefile](src/latbin/Makefile)
- [src/latbin/nbest-to-prons.cc](src/latbin/nbest-to-prons.cc)
- [src/lm/Makefile](src/lm/Makefile)
- [src/nnet3bin/nnet3-latgen-grammar.cc](src/nnet3bin/nnet3-latgen-grammar.cc)
- [src/online2/online-nnet3-incremental-decoding.cc](src/online2/online-nnet3-incremental-decoding.cc)
- [src/transform/Makefile](src/transform/Makefile)
- [src/tree/Makefile](src/tree/Makefile)
- [src/util/Makefile](src/util/Makefile)
- [src/util/hash-list-inl.h](src/util/hash-list-inl.h)
- [src/util/hash-list.h](src/util/hash-list.h)

</details>



The Kaldi Decoding System is responsible for transforming acoustic scores (from acoustic models) combined with language model information (encoded in finite-state transducers) into word sequences or word lattices. This page explains the architecture, components, and operation of Kaldi's decoding system, which implements various search strategies based on weighted finite-state transducers (WFSTs).

For information about acoustic models, see the appropriate documentation in the Neural Network Framework (#3). For information about lattice processing after decoding, see the Lattice Generation page (#5.1).

## Core Architecture

The Kaldi decoding system is built on a token-passing algorithm with beam search that efficiently explores a weighted finite-state transducer (FST) representation of the search space. The system provides various decoder implementations with different trade-offs between speed, memory usage, and output richness.

```mermaid
flowchart TB
    subgraph "Decoder Input"
        AM["Acoustic Model"]
        FST["HCLG.fst"]
        Grammar["Optional Grammar FST"]
        Features["Feature Vectors"]
    end
    
    subgraph "Decoding System"
        direction LR
        DecoderClass["Decoder Class\n(LatticeFasterDecoder, etc.)"]
        TokenManagement["Token Management"]
        Pruning["Beam Pruning"]
        LatticeGeneration["Lattice Construction"]
    end
    
    subgraph "Decoder Output"
        BestPath["Best Path"]
        Lattice["Word Lattice"]
    end
    
    Features --> DecoderClass
    AM --> DecoderClass
    FST --> DecoderClass
    Grammar --> DecoderClass
    
    DecoderClass --> TokenManagement
    TokenManagement --> Pruning
    Pruning --> LatticeGeneration
    
    DecoderClass --> BestPath
    DecoderClass --> Lattice
```

Sources: [src/decoder/lattice-faster-decoder.h:226-241](), [src/decoder/lattice-faster-decoder.cc:86-98](), [src/decoder/grammar-fst.h:76-99]()

## Token Passing Algorithm

The decoder works by propagating "tokens" through the FST states. Each token represents a partial hypothesis and carries accumulated cost information. As the decoder processes each frame of input, tokens are extended, pruned, and merged to efficiently explore the search space.

```mermaid
flowchart LR
    subgraph "Token Structure"
        direction TB
        Tot["tot_cost: Total Cost"]
        Extra["extra_cost: Pruning Information"]
        Links["links: Forward Links"]
        Next["next: Next Token in List"]
        BP["backpointer: Previous Token"]
    end
    
    subgraph "Token Processing"
        direction TB
        Init["Initialize Tokens"]
        Emit["Process Emitting States\n(frame by frame)"]
        NonEmit["Process Nonemitting States\n(epsilon transitions)"]
        Prune["Prune Active Tokens"]
    end
    
    Init --> Emit
    Emit --> NonEmit
    NonEmit --> Prune
    Prune --> |"Next Frame"| Emit
```

Sources: [src/decoder/lattice-faster-decoder.h:142-176](), [src/decoder/lattice-faster-decoder.cc:623-628](), [src/decoder/lattice-faster-decoder.cc:722-748]()

## Main Decoder Implementations

Kaldi provides several decoder implementations, each suited for different use cases:

| Decoder Type | Class Name | Description | Key Features |
|--------------|------------|-------------|-------------|
| Simple | SimpleDecoder | Basic Viterbi decoder | Minimal memory usage, useful for debugging |
| Faster | FasterDecoder | Optimized Viterbi decoder | Better performance than SimpleDecoder |
| Lattice Simple | LatticeSimpleDecoder | Generates lattice output | Creates state-level lattices |
| Lattice Faster | LatticeFasterDecoder | Optimized lattice decoder | Main lattice-generating decoder |
| Lattice Faster Online | LatticeFasterOnlineDecoder | For streaming decoding | Produces lattices during streaming |
| Biglm Faster | BiglmFasterDecoder | Supports large LMs | On-the-fly LM composition |
| Lattice Biglm Faster | LatticeBiglmFasterDecoder | Combines lattice and large LM | Lattice output with dynamic LM |
| Lattice Incremental | LatticeIncrementalDecoder | For incremental decoding | Optimized for partial input updates |

Sources: [src/decoder/simple-decoder.h:36-37](), [src/decoder/faster-decoder.h:62-63](), [src/decoder/lattice-simple-decoder.h:72-76](), [src/decoder/lattice-faster-decoder.h:227-241](), [src/decoder/lattice-faster-online-decoder.h:43-46](), [src/decoder/biglm-faster-decoder.h:39-51](), [src/decoder/lattice-biglm-faster-decoder.h:39-48](), [src/decoder/lattice-incremental-decoder.h:20-23]()

## Decoding Process

The core decoding process follows this sequence of operations:

```mermaid
sequenceDiagram
    participant App as Application
    participant Decoder as LatticeFasterDecoder
    participant Decodable as DecodableInterface
    participant FST as HCLG.fst
    
    App->>Decoder: InitDecoding()
    Decoder->>FST: Access Start State
    Note over Decoder: Create initial token
    
    loop For each frame
        App->>Decoder: AdvanceDecoding(decodable)
        Decoder->>Decodable: Get acoustic scores
        Note over Decoder: ProcessEmitting()
        Decoder->>FST: Access arcs for each state
        Note over Decoder: Extend tokens with acoustic costs
        Note over Decoder: Prune tokens above beam
        Note over Decoder: ProcessNonemitting()
        Decoder->>FST: Follow epsilon transitions
        Note over Decoder: Prune tokens again
    end
    
    App->>Decoder: FinalizeDecoding()
    Note over Decoder: Final pruning
    
    App->>Decoder: GetBestPath() or GetRawLattice()
    Decoder-->>App: Return best path or lattice
```

Sources: [src/decoder/lattice-faster-decoder.cc:86-98](), [src/decoder/lattice-faster-decoder.cc:590-628](), [src/decoder/lattice-faster-decoder.cc:722-748](), [src/decoder/lattice-faster-decoder.cc:633-649]()

## Lattice Generation

Lattices are compact representations of multiple hypothesis paths. The decoder can output:

1. **Best Path** - The single most likely hypothesis
2. **Raw Lattice** - A state-level lattice representing the explored search space
3. **Compact Lattice** - A word-level determinized lattice (after post-processing)

```mermaid
flowchart LR
    subgraph "Lattice Generation"
        direction TB
        RawLattice["GetRawLattice()\nState-level lattice"]
        BestPath["GetBestPath()\nBest hypothesis"]
        DeterminizedLattice["GetLattice()\nCompact, determinized lattice"]
    end
    
    Tokens["Active Tokens"] --> RawLattice
    RawLattice --> BestPath
    RawLattice --> DeterminizedLattice
```

Sources: [src/decoder/lattice-faster-decoder.cc:102-109](), [src/decoder/lattice-faster-decoder.cc:114-197](), [src/decoder/lattice-faster-decoder.cc:203-224]()

## Token Management and Pruning

Token management is crucial for efficient decoding, as the number of active tokens directly impacts memory usage and computation time. Kaldi uses several pruning strategies:

```mermaid
flowchart TB
    subgraph "Pruning Strategies"
        direction LR
        Beam["Beam Pruning\nBasic threshold pruning"]
        Adaptive["Adaptive Beam\nAdjusts beam based on token distribution"]
        MaxActive["Max Active States\nLimits total number of active tokens"]
        MinActive["Min Active States\nEnsures minimum number of active tokens"]
    end
    
    subgraph "Token Structure"
        direction TB
        ActiveTokens["active_toks_\nFrame-indexed list of tokens"]
        HashList["toks_\nHash table for state lookup"]
    end
    
    Acoustic["Acoustic Scores"] --> |"Add to existing costs"| ActiveTokens
    ActiveTokens --> Beam
    ActiveTokens --> Adaptive
    ActiveTokens --> MaxActive
    ActiveTokens --> MinActive
    
    Beam --> |"Tokens within beam"| PrunedTokens["Pruned Token List"]
    Adaptive --> |"Dynamic threshold"| PrunedTokens
    MaxActive --> |"Limit number of tokens"| PrunedTokens
    MinActive --> |"Don't prune below minimum"| PrunedTokens
    
    PrunedTokens --> |"Store for next frame"| ActiveTokens
    PrunedTokens --> |"Update"| HashList
```

Sources: [src/decoder/lattice-faster-decoder.cc:514-542](), [src/decoder/lattice-faster-decoder.cc:652-719](), [src/decoder/lattice-faster-decoder.h:365-372]()

## Configuration Parameters

The decoder's behavior can be customized through several configuration parameters:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `beam` | Main beam width | Controls trade-off between speed and accuracy |
| `max_active` | Maximum active tokens | Limits memory usage |
| `min_active` | Minimum active tokens | Ensures search breadth |
| `lattice_beam` | Lattice generation beam | Controls lattice density |
| `determinize_lattice` | Whether to determinize | Produces cleaner output lattices |
| `beam_delta` | Pruning adjustment | Fine-tunes adaptive beam |
| `hash_ratio` | Hash table sizing | Memory vs. speed trade-off |
| `prune_interval` | Frames between pruning | Balances pruning overhead |

Sources: [src/decoder/lattice-faster-decoder.h:38-63](), [src/decoder/lattice-faster-decoder.h:74-104]()

## Grammar Integration

Kaldi supports integration with dynamic grammars through the `GrammarFst` class, allowing efficient composition of FSTs at decode time.

```mermaid
flowchart TB
    subgraph "Grammar FST Architecture"
        TopFst["Top-level FST"]
        UserFsts["User-defined FSTs"]
        GrammarFst["GrammarFst\nComposed representation"]
        
        TopFst --> GrammarFst
        UserFsts --> GrammarFst
        
        subgraph "FST Instance Management"
            Instances["FST Instances\nDynamically created"]
            ExpandedStates["Expanded States\nOn-demand"]
            
            GrammarFst --> Instances
            Instances --> ExpandedStates
        end
    end
    
    GrammarFst --> Decoder["Decoder"]
    Decoder --> Search["Token-based Search"]
```

Sources: [src/decoder/grammar-fst.h:76-99](), [src/decoder/grammar-fst.h:147-152](), [src/decoder/grammar-fst.cc:149-193]()

## Decodable Interface

Decoders access acoustic scores through the `DecodableInterface`, which abstracts away the details of acoustic model scoring:

```mermaid
classDiagram
    class DecodableInterface {
        <<interface>>
        +LogLikelihood(frame_idx, index) float
        +IsLastFrame(frame_idx) bool
        +NumFramesReady() int
        +NumIndices() int
    }
    
    class DecodableAmDiagGmm {
        +am_gmm
        +features
        +trans_model
    }
    
    class DecodableAmNnet {
        +am_nnet
        +trans_model
        +features
    }
    
    DecodableInterface <|-- DecodableAmDiagGmm
    DecodableInterface <|-- DecodableAmNnet
    
    DecodableInterface -- LatticeFasterDecoder : uses
```

Sources: [src/itf/decodable-itf.h](), [src/decoder/lattice-faster-decoder.cc:276](), [src/decoder/lattice-faster-decoder.cc:590-628]()

## Use in Kaldi Binaries

The decoding system is used in several Kaldi command-line tools:

| Binary | Main Decoder Used | Purpose |
|--------|-------------------|---------|
| `decode-faster` | FasterDecoder | Basic decoding |
| `gmm-decode-faster` | FasterDecoder | GMM-based decoding |
| `gmm-latgen-faster` | LatticeFasterDecoder | GMM-based lattice generation |
| `latgen-faster-mapped` | LatticeFasterDecoder | Language model rescoring with lattices |
| `gmm-decode-biglm-faster` | BiglmFasterDecoder | Decoding with large language models |
| `gmm-latgen-biglm-faster` | LatticeBiglmFasterDecoder | Large LM lattice generation |

Sources: [src/bin/Makefile:7-26](), [src/gmmbin/Makefile:7-29](), [src/latbin/Makefile:10-29]()

## Performance Considerations

For optimal decoding performance:

1. **Beam Size**: The `beam` parameter has the largest impact on the speed/accuracy trade-off
2. **Max Active Tokens**: Limiting `max_active` can prevent memory issues on large vocabularies
3. **Pruning Interval**: Adjusting `prune_interval` can reduce overhead on long utterances
4. **Hash Ratio**: Increasing `hash_ratio` may improve speed at the cost of memory

The optimal configuration depends on the specific task, vocabulary size, acoustic model complexity, and available hardware resources.

Sources: [src/decoder/lattice-faster-decoder.h:38-63](), [src/decoder/lattice-faster-decoder.cc:652-719]()

---

