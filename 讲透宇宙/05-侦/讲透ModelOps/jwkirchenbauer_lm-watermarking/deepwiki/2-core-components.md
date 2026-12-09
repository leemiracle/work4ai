<!-- source: DeepWiki mcp.deepwiki.com · repo jwkirchenbauer/lm-watermarking · page 2 Core Components · fetched 2026-11-28 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [alternative_prf_schemes.py](alternative_prf_schemes.py)
- [extended_watermark_processor.py](extended_watermark_processor.py)

</details>



The Core Components page explains the fundamental classes and structures that power the LM Watermarking system. These components form the backbone of both watermark embedding during text generation and watermark detection in generated content.

For implementation details of specific components, see [WatermarkLogitsProcessor](#2.1) and [WatermarkDetector](#2.2). For information about the technical concepts underpinning these components, see [Technical Concepts](#3).

## Overview of Core Architecture

The LM Watermarking system is built around three primary classes that work together to implement watermarking functionality:

```mermaid
classDiagram
    class WatermarkBase {
        +vocab: list[int]
        +vocab_size: int
        +gamma: float
        +delta: float
        +rng: torch.Generator
        +prf_type: str
        +context_width: int
        +self_salt: bool
        +hash_key: int
        +_initialize_seeding_scheme()
        +_seed_rng()
        +_get_greenlist_ids()
    }
    
    class WatermarkLogitsProcessor {
        +__call__(input_ids, scores)
        +_calc_greenlist_mask()
        +_bias_greenlist_logits()
        +_score_rejection_sampling()
    }
    
    class WatermarkDetector {
        +z_threshold: float
        +normalizers: list
        +ignore_repeated_ngrams: bool
        +detect()
        +_compute_z_score()
        +_score_ngrams_in_passage()
        +_score_sequence()
    }
    
    WatermarkBase <|-- WatermarkLogitsProcessor
    WatermarkBase <|-- WatermarkDetector
```

Sources: [extended_watermark_processor.py:32-81](), [extended_watermark_processor.py:84-197](), [extended_watermark_processor.py:200-599]()

## WatermarkBase

`WatermarkBase` serves as the foundation class that provides common functionality for both watermark embedding and detection. It manages vocabulary, implements seeding schemes, and provides methods for generating the "green lists" that form the basis of the watermarking algorithm.

### Key Properties

- **vocab**: List of token IDs in the vocabulary
- **gamma**: Fraction of vocabulary that will be included in the "green list" (default: 0.25)
- **delta**: Logit bias strength applied to green list tokens (default: 2.0)
- **prf_type**: Type of pseudo-random function used for generating hash values
- **context_width**: Number of previous tokens to consider when seeding the RNG (h in the paper)
- **self_salt**: Whether to use the "self-hashing" method for robust watermarking
- **hash_key**: Base key for salting the hash function (default: 15485863)

### Key Methods

- **_initialize_seeding_scheme**: Sets up PRF parameters based on the seeding scheme name
- **_seed_rng**: Seeds the random number generator based on context tokens
- **_get_greenlist_ids**: Generates the list of token IDs that should be biased

Sources: [extended_watermark_processor.py:32-81](), [alternative_prf_schemes.py:36-74]()

## WatermarkLogitsProcessor

`WatermarkLogitsProcessor` inherits from `WatermarkBase` and implements the Hugging Face `LogitsProcessor` interface. It modifies token probabilities during text generation to embed a watermark.

```mermaid
flowchart TD
    subgraph "Watermark Embedding Process"
        A["Input context tokens"] --> B["Seed RNG with context"]
        B --> C["Generate green list tokens"]
        C --> D["Create green token mask"]
        D --> E["Apply delta bias to green tokens"]
        E --> F["Return modified logits"]
    end
```

### Key Methods

- **__call__**: The main method that modifies model logits. It takes the input context and current logits, then returns modified logits with the bias applied to green list tokens.
- **_calc_greenlist_mask**: Creates a boolean mask identifying which tokens are in the green list
- **_bias_greenlist_logits**: Applies the bias delta to the tokens in the green list
- **_score_rejection_sampling**: Implements the Algorithm 3 from the paper for self-hashing

The watermarking process works by:
1. Using the context (previous tokens) to seed a pseudo-random function
2. Using the PRF to deterministically partition the vocabulary into "green list" and "red list" tokens
3. Boosting the probability of green list tokens by adding a constant delta to their logits
4. When using self-hashing (selfhash), testing candidate tokens to see if they would place themselves on their own green list

Sources: [extended_watermark_processor.py:84-197](), [README.md:76-100]()

## WatermarkDetector

`WatermarkDetector` also inherits from `WatermarkBase` and implements the watermark detection algorithm. It analyzes text to determine whether it contains a watermark.

```mermaid
flowchart TD
    subgraph "Watermark Detection Process"
        A["Input text"] --> B["Apply normalizers"]
        B --> C["Tokenize text"]
        C --> D["For each n-gram position"]
        D --> E["Calculate green list for context"]
        E --> F["Check if token is in green list"]
        F --> G["Count green token occurrences"]
        G --> H["Calculate statistical z-score"]
        H --> I{"z-score > threshold?"}
        I -->|Yes| J["Watermark detected"]
        I -->|No| K["No watermark detected"]
    end
```

### Key Methods

- **detect**: Main method for detecting watermarks in text
- **_compute_z_score**: Calculates the z-score for statistical significance testing
- **_compute_p_value**: Computes the p-value associated with the z-score
- **_score_ngrams_in_passage**: Processes all n-grams to check for watermark
- **_score_sequence**: Performs the core watermark detection analysis
- **_score_sequence_window**: Uses sliding windows for improved detection

The detection process works by:
1. Tokenizing the input text and applying any normalizers to handle potential modifications
2. For each token position, regenerating the same green list that would have been used during text generation
3. Counting how many tokens fall in their respective green lists
4. Calculating a statistical z-score to determine if the number of green tokens is significantly higher than expected by chance
5. Comparing the z-score to a threshold (default: 4.0) to determine if a watermark is present

Sources: [extended_watermark_processor.py:200-599](), [README.md:104-117]()

## Seeding Schemes

The behavior of the watermarking system is significantly affected by the choice of seeding scheme. The seeding scheme determines how the context tokens are used to seed the random number generator, which in turn affects the composition of the green list.

```mermaid
flowchart LR
    subgraph "Seeding Schemes"
        simple["simple_1 / lefthash
        (Default in original paper)"]
        
        selfhash["selfhash
        (Recommended scheme)"]
        
        minhash["minhash
        (Alternative to selfhash)"]
    end
    
    subgraph "Key Properties"
        simple --> A["Context width: 1
        Self-salt: False
        PRF: Additive"]
        
        selfhash --> B["Context width: 4
        Self-salt: True
        PRF: Anchored MinHash"]
        
        minhash --> C["Context width: 4
        Self-salt: False
        PRF: MinHash"]
    end
```

The recommended seeding scheme is `selfhash`, which extends the context width by using the current token to seed itself. This provides greater robustness against paraphrasing while maintaining statistical undetectability.

Sources: [alternative_prf_schemes.py:36-74](), [README.md:51-70]()

## System Integration

The watermarking system seamlessly integrates with Hugging Face's transformers library, working with any model that supports the `generate` API.

```mermaid
sequenceDiagram
    participant User
    participant Model as HuggingFace Model
    participant WLP as WatermarkLogitsProcessor
    participant WD as WatermarkDetector
    
    User->>Model: Input prompt
    
    loop For each token generation
        Model->>Model: Compute logits
        Model->>WLP: Pass logits and context
        WLP->>WLP: Generate green list with PRF
        WLP->>Model: Return modified logits
        Model->>Model: Sample token (biased toward green list)
    end
    
    Model->>User: Return generated text
    
    User->>WD: Submit text for detection
    WD->>WD: Process tokens with same PRF parameters
    WD->>User: Detection result
```

### Implementation Examples

Embedding a watermark:
```python
from extended_watermark_processor import WatermarkLogitsProcessor
from transformers import LogitsProcessorList

watermark_processor = WatermarkLogitsProcessor(
    vocab=list(tokenizer.get_vocab().values()),
    gamma=0.25,
    delta=2.0,
    seeding_scheme="selfhash"
)

output_tokens = model.generate(
    **tokenized_input,
    logits_processor=LogitsProcessorList([watermark_processor])
)
```

Detecting a watermark:
```python
from extended_watermark_processor import WatermarkDetector

watermark_detector = WatermarkDetector(
    vocab=list(tokenizer.get_vocab().values()),
    gamma=0.25,  # must match embedding setting
    seeding_scheme="selfhash",  # must match embedding setting
    device=model.device,
    tokenizer=tokenizer,
    z_threshold=4.0,
    normalizers=["unicode"],
    ignore_repeated_ngrams=True
)

score_dict = watermark_detector.detect(generated_text)
```

Sources: [README.md:71-117]()

## Parameter Recommendations

For optimal watermark performance, the authors recommend these settings:

| Parameter | Recommended Value | Notes |
|-----------|-------------------|-------|
| gamma | 0.25 | Fraction of vocabulary in green list |
| delta | 2.0 | Bias strength; reduce if text quality is affected |
| seeding_scheme | "selfhash" | Uses PRF with context width h=4 |
| z_threshold | 4.0 | For detection sensitivity |
| ignore_repeated_ngrams | True | Important for accurate statistics |

The choice of parameters involves trade-offs between:
- Watermark robustness vs. text quality
- Detection sensitivity vs. false positives
- Resistance to paraphrasing vs. resistance to editing

Sources: [README.md:51-70]()

## Extensions and Variations

The system supports various PRF schemes through the `alternative_prf_schemes.py` module:

- **Additive PRF**: Simple summation of token IDs
- **Multiplicative PRF**: Product of token IDs
- **MinHash PRF**: Minimum hash of token IDs
- **Anchored MinHash PRF**: MinHash anchored to specific token
- **Self-Hashing**: Extension of the context to include current token

These variations allow for fine-tuning the watermarking system to specific requirements and use cases.

Sources: [alternative_prf_schemes.py:77-182]()

---

