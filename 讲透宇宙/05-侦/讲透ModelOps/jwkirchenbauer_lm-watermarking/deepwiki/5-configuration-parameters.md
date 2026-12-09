<!-- source: DeepWiki mcp.deepwiki.com · repo jwkirchenbauer/lm-watermarking · page 5 Configuration Parameters · fetched 2026-11-28 -->

# Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [alternative_prf_schemes.py](alternative_prf_schemes.py)
- [extended_watermark_processor.py](extended_watermark_processor.py)

</details>



This page provides a detailed reference for the configuration parameters used in the LM watermarking system. These parameters control both the embedding of watermarks during text generation and their subsequent detection. For an overview of the system's architecture, see [LM Watermarking Overview](#1).

Configuration parameters are critical to balancing the trade-offs between watermark strength, text quality, and detection reliability. This document explains each parameter's purpose, recommended values, and impact on the watermarking process.

## Parameter Categories

The configuration parameters can be grouped into three main categories:

```mermaid
flowchart LR
    subgraph "Watermark Embedding Parameters"
        gamma["gamma (Green List Fraction)"]
        delta["delta (Logit Bias)"]
        seeding["seeding_scheme (PRF Selection)"]
        h["context_width (h)"]
        selfSalt["self_salt"]
    end
    
    subgraph "Watermark Detection Parameters"
        zThreshold["z_threshold"]
        norms["normalizers"]
        ignoreRep["ignore_repeated_ngrams"]
    end
    
    subgraph "Generation Parameters"
        temp["temperature"]
        beam["beam_search"]
        maxTokens["max_tokens"]
    end
    
    gamma --> quality["Text Quality"]
    delta --> quality
    gamma --> strength["Watermark Strength"]
    delta --> strength
    seeding --> robustness["Attack Robustness"]
    h --> robustness
    selfSalt --> robustness
    
    zThreshold --> sensitivity["Detection Sensitivity"]
    norms --> sensitivity
    ignoreRep --> sensitivity
    
    temp --> quality
    beam --> quality
```

Sources: [README.md:51-67](), [extended_watermark_processor.py:32-41](), [extended_watermark_processor.py:214-223]()

## Watermark Embedding Parameters

These parameters control how the watermark is embedded during text generation.

### gamma (Green List Fraction)

The `gamma` parameter determines the fraction of the vocabulary that will be in the "green list" for each token generation. Tokens in the green list receive a positive bias in their logit scores, making them more likely to be selected.

- **Valid range**: 0.0 < gamma < 1.0
- **Default value**: 0.25
- **Effect**: Lower values of gamma make it easier to achieve a statistically significant detection, as the null hypothesis (no watermark) expects only a small fraction of tokens to be in the green list.
- **Recommendation**: Values between 0.25 and 0.5 work well, with 0.25 being empirically optimal.

### delta (Logit Bias Strength)

The `delta` parameter determines the strength of the bias applied to tokens in the green list. It's added directly to the logits of green list tokens before the next token is sampled.

- **Valid range**: Any positive value, typically 0.1 to 5.0
- **Default value**: 2.0
- **Effect**: Higher values create stronger watermarks but may degrade text quality. Lower values preserve text quality but may result in less detectable watermarks.
- **Recommendation**: Start with delta=2.0 and reduce if text quality is negatively impacted. For instruction-tuned models (which tend to be more confident in their outputs), higher delta values may be needed.

The relationship between delta and watermark strength is directly proportional to exp(delta), as described in the repository documentation.

### seeding_scheme (PRF Selection)

The `seeding_scheme` parameter specifies the pseudo-random function (PRF) and related settings used to deterministically partition the vocabulary into green and red lists based on the generation context.

- **Commonly used values**:
  - `"selfhash"`: (Recommended) Equivalent to `"ff-anchored_minhash_prf-4-True-15485863"`, an anchored MinHash PRF with context width 4 and self-salting enabled
  - `"minhash"`: A MinHash PRF without self-salting
  - `"simple_1"` or `"lefthash"`: A simple additive PRF with context width 1 (used in the original paper)
  - `"skipgram"`: A skipgram-based PRF

The seeding scheme affects both the robustness of the watermark to editing attacks and the impact on text quality.

### context_width (h)

The `context_width` parameter determines how many previous tokens are used to seed the PRF for generating the green/red partition at each step. This parameter is implicitly set through the `seeding_scheme` parameter.

- **Valid range**: Positive integers, typically 1-10
- **Default value**: 4 (when using "selfhash")
- **Effect**: 
  - Higher values make the watermark less detectable by third parties (more "private")
  - Lower values make the watermark more robust against editing attacks
  - In the extreme case of h=0, the watermark becomes context-independent and maximally robust against edits

### self_salt (Self-Hashing)

The `self_salt` parameter enables "self-hashing," which extends the context width to include the candidate token itself. This effectively increases the context width by one without additional context requirements.

- **Valid values**: True/False
- **Default value**: True (when using "selfhash")
- **Effect**: Improves watermark robustness while maintaining undetectability to humans

Sources: [README.md:51-67](), [extended_watermark_processor.py:32-41](), [alternative_prf_schemes.py:28-33](), [alternative_prf_schemes.py:36-74]()

## Seeding Scheme Detailed Structure

The following diagram shows the relationship between the `seeding_scheme` parameter and its components:

```mermaid
flowchart TD
    seeding["seeding_scheme (String)"] --> parser["seeding_scheme_lookup()"]
    parser --> components["Component Parameters"]
    
    subgraph "Component Parameters"
        prf["prf_type: PRF Function Name"]
        ctx["context_width: Context Window Size"]
        salt["self_salt: Use Self-Salting"]
        key["hash_key: Integer Salt"]
    end
    
    subgraph "Available PRF Types"
        add["additive_prf"]
        mult["multiplicative_prf"]
        minhash["minhash_prf"]
        aminhash["anchored_minhash_prf"]
        skipgram["skipgram_prf"]
    end
    
    prf --> add
    prf --> mult
    prf --> minhash
    prf --> aminhash
    prf --> skipgram
    
    subgraph "Preset Schemes"
        selfhash["selfhash:
        anchored_minhash_prf
        context_width=4
        self_salt=True
        hash_key=15485863"]
        
        minhashPreset["minhash:
        minhash_prf
        context_width=4
        self_salt=False
        hash_key=15485863"]
        
        simple["simple_1/lefthash:
        additive_prf
        context_width=1
        self_salt=False
        hash_key=15485863"]
    end
    
    seeding --> selfhash
    seeding --> minhashPreset
    seeding --> simple
```

Sources: [alternative_prf_schemes.py:36-74](), [alternative_prf_schemes.py:133-145]()

## Watermark Detection Parameters

These parameters control the detection of watermarks in generated text.

### z_threshold (Detection Threshold)

The `z_threshold` parameter sets the statistical threshold for watermark detection. A higher z-score indicates stronger evidence of a watermark.

- **Valid range**: Typically 0.0 to 10.0, with 4.0 being a common choice
- **Default value**: 4.0
- **Effect**: 
  - Higher values decrease false positives but may increase false negatives
  - Lower values increase sensitivity but may lead to more false positives
- **Interpretation**: The z-score represents the number of standard deviations above the expected proportion of green tokens under the null hypothesis (no watermark)

### normalizers (Text Preprocessing)

The `normalizers` parameter specifies text preprocessing operations applied before watermark detection to mitigate potential text modifications.

- **Valid values**: List containing any of `"unicode"`, `"homoglyphs"`, `"truecase"`
- **Default value**: `["unicode"]`
- **Effect**: Makes detection more robust against attempts to evade watermark detection through text modifications

Each normalizer addresses different types of text modifications:
- `"unicode"`: Handles Unicode normalization issues
- `"homoglyphs"`: Replaces visually similar characters with canonical equivalents
- `"truecase"`: Normalizes text casing

### ignore_repeated_ngrams (Repeated N-gram Handling)

The `ignore_repeated_ngrams` parameter controls whether repeated n-grams are counted once or multiple times during watermark detection.

- **Valid values**: True/False
- **Default value**: True (recommended)
- **Effect**: When True, each unique n-gram is counted only once, preventing bias from repetitive text patterns
- **Recommendation**: Always use `ignore_repeated_ngrams=True` for detection, as it provides more accurate p-values when text contains repetitions

Sources: [README.md:61-63](), [extended_watermark_processor.py:214-223](), [extended_watermark_processor.py:298-304]()

## Parameter Configuration in Code

The following diagram illustrates how parameters are configured when instantiating the watermarking components:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant WLP as "WatermarkLogitsProcessor"
    participant WD as "WatermarkDetector"
    participant PRF as "PRF Functions"
    
    App->>WLP: Create with gamma=0.25, delta=2.0, seeding_scheme="selfhash"
    App->>WD: Create with gamma=0.25, seeding_scheme="selfhash", z_threshold=4.0
    
    WLP->>PRF: seeding_scheme_lookup("selfhash")
    PRF-->>WLP: prf_type="anchored_minhash_prf", context_width=4, self_salt=True, hash_key=15485863
    
    WD->>PRF: seeding_scheme_lookup("selfhash")
    PRF-->>WD: prf_type="anchored_minhash_prf", context_width=4, self_salt=True, hash_key=15485863
    
    Note over WLP,WD: Parameters must match between processor and detector
```

Sources: [README.md:76-117](), [extended_watermark_processor.py:32-41](), [extended_watermark_processor.py:214-223]()

## Parameter Examples and Usage

### Example: Watermark Embedding

```python
from extended_watermark_processor import WatermarkLogitsProcessor

watermark_processor = WatermarkLogitsProcessor(
    vocab=list(tokenizer.get_vocab().values()),
    gamma=0.25,
    delta=2.0,
    seeding_scheme="selfhash"  # equivalent to `ff-anchored_minhash_prf-4-True-15485863`
)
```

### Example: Watermark Detection

```python
from extended_watermark_processor import WatermarkDetector

watermark_detector = WatermarkDetector(
    vocab=list(tokenizer.get_vocab().values()),
    gamma=0.25,  # should match original setting
    seeding_scheme="selfhash",  # should match original setting
    device=model.device,  # must match the original rng device type
    tokenizer=tokenizer,
    z_threshold=4.0,
    normalizers=["unicode"],
    ignore_repeated_ngrams=True
)
```

Sources: [README.md:76-117]()

## Parameter Influences on Watermarking Process

The following table summarizes how key parameters influence different aspects of the watermarking system:

| Parameter | Text Quality | Watermark Strength | Detection Reliability | Robustness to Edits |
|-----------|--------------|-------------------|----------------------|---------------------|
| **gamma** (↓) | Minimal effect | Increases | Increases | Minimal effect |
| **delta** (↑) | Decreases | Increases | Increases | Minimal effect |
| **context_width** (↑) | Improves | Minimal effect | Minimal effect | Decreases |
| **self_salt** (True) | Minimal effect | Increases | Increases | Increases |
| **z_threshold** (↑) | N/A | N/A | Fewer false positives, more false negatives | N/A |
| **normalizers** (more) | N/A | N/A | Increases | Increases |
| **ignore_repeated_ngrams** (True) | N/A | N/A | Increases | N/A |

Sources: [README.md:51-67]()

## Advanced Freeform Configuration

For advanced users, the `seeding_scheme` parameter can be set using a freeform format to customize the PRF behavior:

```
ff-<prf_type>-<context_width>-<self_salt>-<hash_key>
```

For example:
- `ff-additive_prf-4-True-15485863`: Additive PRF with context width 4, self-salting enabled, and hash key 15485863
- `ff-anchored_minhash_prf-2-False-987654321`: Anchored MinHash PRF with context width 2, self-salting disabled, and custom hash key

This format allows for fine-grained control over the watermarking behavior beyond the preset configurations.

Sources: [alternative_prf_schemes.py:60-69]()

## Recommended Configurations

Based on the repository documentation, the following configurations are recommended for different use cases:

### General Purpose (Balanced)
- gamma=0.25
- delta=2.0
- seeding_scheme="selfhash"
- z_threshold=4.0
- ignore_repeated_ngrams=True

### Text Quality Focused
- gamma=0.25
- delta=0.5-1.0 (reduced)
- seeding_scheme="selfhash"
- z_threshold=4.0
- ignore_repeated_ngrams=True

### Robustness to Editing Focused
- gamma=0.25
- delta=2.0
- seeding_scheme="minhash" or custom with lower context_width
- z_threshold=4.0
- normalizers=["unicode", "homoglyphs", "truecase"]
- ignore_repeated_ngrams=True

### Development/Testing (Original Paper Settings)
- gamma=0.25
- delta=2.0
- seeding_scheme="simple_1"
- z_threshold=4.0
- ignore_repeated_ngrams=False

Sources: [README.md:51-71]()

## Important Implementation Details

1. The `WatermarkLogitsProcessor` and `WatermarkDetector` must be configured with matching parameters (gamma, seeding_scheme) to successfully detect watermarks.

2. If deploying the watermark, it's advised to use a different hash_key than the default 15485863 (the millionth prime).

3. The watermark is only applied to newly generated tokens, not to the input/prompt text.

4. When using the watermark in a cuda environment, the random number generator is cuda-based, which is different from the CPU-based RNG in PyTorch.

Sources: [README.md:69-70](), [README.md:76-117]()

---

