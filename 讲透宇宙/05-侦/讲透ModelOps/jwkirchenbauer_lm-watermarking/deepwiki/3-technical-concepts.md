<!-- source: DeepWiki mcp.deepwiki.com · repo jwkirchenbauer/lm-watermarking · page 3 Technical Concepts · fetched 2026-11-28 -->

# Technical Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [alternative_prf_schemes.py](alternative_prf_schemes.py)
- [extended_watermark_processor.py](extended_watermark_processor.py)

</details>



## Purpose and Scope

This document explores the core technical concepts that underpin the language model watermarking system. We focus on the fundamental mechanisms that enable embedding and detecting statistical watermarks in language model outputs, including the mathematical foundations, token partitioning methods, pseudo-random functions, and statistical detection techniques. For specific implementation details of the watermark processor and detector components, see [Core Components](#2), and for configuration parameters see [Configuration Parameters](#5).

## Watermarking Fundamentals

The watermarking system works by subtly biasing a language model's token selection during generation, creating a statistical pattern that can later be detected. This pattern is imperceptible to human readers but can be verified through statistical analysis.

### Green/Red List Partitioning

```mermaid
flowchart TD
    subgraph "Token Partitioning Process"
        A["Previous Tokens<br>(Context)"] --> B["Pseudo-Random<br>Function (PRF)"]
        B --> C["Random Seed"]
        C --> D["Token Vocabulary<br>Partitioning"]
        D --> E["Green List<br>(γ fraction of vocab)"]
        D --> F["Red List<br>(1-γ fraction of vocab)"]
    end
    G["Gamma Parameter (γ)"] --> D
```

The core mechanism of the watermarking system is partitioning the vocabulary into two lists:

1. **Green List**: Contains approximately γ (gamma) fraction of the vocabulary tokens
2. **Red List**: Contains the remaining (1-γ) fraction of the vocabulary tokens

This partitioning is determined dynamically for each position in the generated text using a pseudo-random function (PRF) seeded by the preceding tokens (context). The green list will receive a positive bias during generation, making tokens in this list more likely to be selected.

Sources: [extended_watermark_processor.py:32-81](), [README.md:51-71]()

### Watermark Embedding Process

```mermaid
sequenceDiagram
    participant Model as "Language Model"
    participant WLP as "WatermarkLogitsProcessor"
    participant PRF as "Pseudo-Random Function"
    
    Note over Model: Computing logits for next token
    Model->>WLP: Pass logits and input_ids
    WLP->>PRF: Seed RNG using context
    PRF->>WLP: Return hash value
    WLP->>WLP: Partition vocabulary into green/red lists
    Note over WLP: Green list size = vocab_size * gamma
    WLP->>WLP: Add delta bias to green list tokens
    WLP->>Model: Return modified logits
    Model->>Model: Sample next token (biased toward green list)
```

During text generation, the watermark is embedded by the following process:

1. For each token position, the language model computes the initial logits (unnormalized probabilities)
2. The `WatermarkLogitsProcessor` intercepts these logits
3. The processor uses a PRF to hash the context (previous tokens) and generate a seed
4. This seed is used to deterministically partition the vocabulary into green and red lists
5. Tokens in the green list receive a positive bias (delta) to their logits
6. The model then samples the next token using these biased logits, making green list tokens more likely

The key parameters controlling this process are:
- **gamma (γ)**: Fraction of tokens placed in the green list (typically 0.25)
- **delta (δ)**: The magnitude of the logit bias applied to green list tokens (typically 2.0)

Sources: [extended_watermark_processor.py:84-197](), [README.md:51-71]()

### Watermark Detection Process

```mermaid
flowchart TD
    A["Input Text"] --> B["Apply Normalizers"]
    B --> C["Tokenize Text"]
    C --> D["Process Tokens"]
    D --> E["Compute Green List<br>for Each Context"]
    E --> F["Count Green Token<br>Occurrences"]
    F --> G["Calculate Z-score"]
    G --> H{"Z-score > Threshold?"}
    H -- Yes --> I["Watermark Detected"]
    H -- No --> J["No Watermark Detected"]
    
    K["Ignore Repeated<br>N-grams"] -- Optional --> F
    L["Z-threshold<br>Parameter"] --> H
```

The watermark detection process analyzes text to determine if it contains the statistical pattern introduced during generation:

1. The text is first normalized (optional) and tokenized
2. For each token position with sufficient context, the detector:
   - Reconstructs the green list using the same PRF and context
   - Checks if the actual token falls in the green list
3. The detector counts the fraction of tokens that appear in their respective green lists
4. It calculates a statistical score (z-score) based on the observed vs. expected frequencies
5. If the z-score exceeds a predefined threshold, the text is considered watermarked

Sources: [extended_watermark_processor.py:200-599](), [README.md:51-71]()

## Pseudo-Random Functions (PRFs)

The Pseudo-Random Function (PRF) is a critical component that determines how the token vocabulary is partitioned into green and red lists. It maps the context (previous tokens) to a random seed, creating a deterministic but seemingly random partitioning.

### Seeding Schemes and PRF Types

```mermaid
classDiagram
    class SeededRNG {
        +initialize(context_tokens)
        +partition_vocabulary()
    }
    
    class PRFSchemes {
        +additive_prf()
        +multiplicative_prf()
        +minhash_prf()
        +anchored_minhash_prf()
        +skipgram_prf()
    }
    
    class SeededSchemes {
        +simple_1/lefthash
        +selfhash
        +minhash
        +skipgram
        +ff-custom
    }
    
    SeededRNG --> PRFSchemes : uses
    SeededSchemes --> PRFSchemes : configures
```

The system supports multiple PRF types, each with different properties:

| PRF Type | Description | Use Case |
|----------|-------------|----------|
| `additive_prf` | Sums the token IDs with a salt key | Simple contexts, basic watermarking |
| `multiplicative_prf` | Multiplies the token IDs with a salt key | Alternative to additive |
| `minhash_prf` | Takes minimum hash of tokens | Better robustness to edits |
| `anchored_minhash_prf` | Min hash anchored to specific token | Improved robustness, recommended |
| `skipgram_prf` | Uses skipgrams within context | Alternative pattern detection |

These PRF types are packaged into convenient seeding schemes:

| Seeding Scheme | PRF Type | Context Width | Self-Salt | Description |
|----------------|----------|---------------|-----------|-------------|
| `simple_1`/`lefthash` | `additive_prf` | 1 | False | Original simple scheme from the paper |
| `selfhash` | `anchored_minhash_prf` | 4 | True | Recommended scheme for best robustness |
| `minhash` | `minhash_prf` | 4 | False | Good balance without self-salting |
| `skipgram` | `skipgram_prf` | 5 | False | Alternative using skipgrams |

Sources: [alternative_prf_schemes.py:1-185](), [extended_watermark_processor.py:57-69]()

### Context Width and Self-Salting

Two important PRF configuration aspects are:

1. **Context Width (h)**: The number of previous tokens used to seed the PRF
   - Larger values (e.g., h=4) make the watermark harder to detect through brute force
   - Smaller values (e.g., h=1) make the watermark more robust against edits and paraphrasing
   
2. **Self-Salting**: A technique that includes the current candidate token in the PRF calculation
   - When enabled, the PRF checks if including a token in the context would place it in its own green list
   - Effectively extends context width by one "for free"
   - Used in the recommended `selfhash` scheme

```mermaid
flowchart TD
    subgraph "Standard PRF (self_salt=False)"
        A1["Context Tokens<br>[t-h, ..., t-1]"] --> B1["PRF"]
        B1 --> C1["Seed"]
        C1 --> D1["Partition"]
        D1 --> E1["Bias Token t"]
    end
    
    subgraph "Self-Salting PRF (self_salt=True)"
        A2["Context Tokens<br>[t-h, ..., t-1]"] --> B2["For each candidate token t"]
        B2 --> C2["PRF with [t-h, ..., t-1, t]"]
        C2 --> D2["Check if t is in its own green list"]
        D2 --> E2["Only bias tokens that pass check"]
    end
```

The self-salting approach is more computationally intensive as it requires checking each possible next token, but provides superior watermark robustness.

Sources: [alternative_prf_schemes.py:35-74](), [extended_watermark_processor.py:141-168](), [README.md:51-71]()

## Statistical Detection

The watermark detection relies on statistical hypothesis testing to determine if a text is watermarked.

### Z-Score Calculation

For a given text, the detection process computes:

1. The number of tokens that fall in their respective green lists
2. The total number of tokens scored
3. The z-score, which measures how many standard deviations the observed green token count deviates from the expected count

The z-score is calculated as:

```
z = (observed_count - expected_count * T) / sqrt(T * expected_count * (1 - expected_count))
```

Where:
- `observed_count` is the number of tokens in their green lists
- `expected_count` is gamma (γ), the expected fraction without watermarking
- `T` is the total number of tokens scored

Sources: [extended_watermark_processor.py:286-292]()

### Hypothesis Testing

```mermaid
flowchart LR
    A["Calculate Z-score"] --> B{"Z > Threshold?"}
    B -- Yes --> C["Reject Null Hypothesis:<br>Text is Watermarked"]
    B -- No --> D["Accept Null Hypothesis:<br>Text is Not Watermarked"]
    E["Z-threshold<br>(typically 4.0)"] --> B
```

The watermark detection performs a statistical hypothesis test:

- **Null hypothesis (H₀)**: The text was not watermarked (tokens appear in green lists at rate γ by chance)
- **Alternative hypothesis (H₁)**: The text was watermarked (tokens appear in green lists at higher rate than γ)

If the z-score exceeds the predefined threshold (typically 4.0), the null hypothesis is rejected, indicating the presence of a watermark.

The p-value associated with the z-score represents the probability of observing such a high green token count by chance if the text were not watermarked.

Sources: [extended_watermark_processor.py:293-296](), [extended_watermark_processor.py:571-592]()

## Robustness Mechanisms

The watermarking system incorporates several mechanisms to make detection robust against modifications to the watermarked text.

### Text Normalization

```mermaid
flowchart TD
    A["Input Text"] --> B["UnicodeSanitizer"]
    B --> C["HomoglyphCanonizer"]
    C --> D["TrueCaser"]
    D --> E["Normalized Text"]
    E --> F["Tokenization"]
    F --> G["Watermark Detection"]
```

The detector can apply several normalizers to make detection resistant to text modifications:

1. **Unicode Sanitization**: Normalizes Unicode characters to standard forms
2. **Homoglyph Canonization**: Converts visually similar characters to canonical forms (e.g., converting "𝓗𝓮𝓵𝓵𝓸" to "Hello")
3. **True Casing**: Normalizes text case (e.g., handling capitalization variations)

These normalizers help the detector recognize watermarked text even when characters have been substituted or modified.

Sources: [extended_watermark_processor.py:220-236](), [README.md:51-71]()

### Handling Repeated N-grams

An important consideration in watermark detection is how to handle repeated n-grams. When the same sequence of tokens appears multiple times in a text, counting each occurrence independently can lead to biased statistical results.

The `ignore_repeated_ngrams` option addresses this issue:

- When `True` (recommended): Each unique n-gram is counted only once
- When `False`: Every occurrence of each n-gram is counted

```mermaid
flowchart TD
    A["Token Sequence"] --> B{"ignore_repeated_ngrams?"}
    B -- True --> C["Count Each Unique<br>N-gram Once"]
    B -- False --> D["Count Every<br>N-gram Occurrence"]
    C --> E["Calculate Z-score"]
    D --> E
```

Using `ignore_repeated_ngrams=True` makes the detection more robust against texts with repetitive patterns and provides more accurate statistical significance calculations.

Sources: [extended_watermark_processor.py:322-346](), [README.md:51-71]()

### Window-based Detection

For longer texts, the detector can also analyze text in windows rather than as a whole:

1. It can calculate z-scores for sliding windows of various sizes
2. It can identify the optimal window size with the strongest signal
3. This helps detect partially watermarked texts or locate watermarked sections within larger documents

This window-based approach provides more flexibility and can improve detection in mixed or edited content.

Sources: [extended_watermark_processor.py:412-480]()

## Watermark Detection Challenges

Several factors can affect watermark detection:

1. **Text Modifications**: Edits, paraphrasing, or character substitutions may weaken the watermark
2. **Text Length**: Shorter texts provide less statistical power for detection
3. **Model Parameters**: Generation parameters like temperature affect watermark strength
4. **Repeated Content**: Repetitive text patterns require special handling

The watermarking system addresses these challenges through:
- Robust PRF schemes (like `selfhash`)
- Text normalization techniques
- Special handling of repeated n-grams
- Window-based detection for localized analysis

Sources: [README.md:51-71](), [extended_watermark_processor.py:200-599]()

---

