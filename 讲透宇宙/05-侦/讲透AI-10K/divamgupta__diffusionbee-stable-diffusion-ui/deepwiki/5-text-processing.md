<!-- source: DeepWiki mcp.deepwiki.com · repo divamgupta/diffusionbee-stable-diffusion-ui · page 5 Text Processing · fetched 2026-11-19 -->

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/stable_diffusion_tf_models/autoencoder_kl.py](backends/stable_diffusion_tf_models/autoencoder_kl.py)
- [backends/stable_diffusion_tf_models/clip_encoder.py](backends/stable_diffusion_tf_models/clip_encoder.py)
- [electron_app/src/clip_tokeniser/bpe_simple_vocab_16e6.mjs](electron_app/src/clip_tokeniser/bpe_simple_vocab_16e6.mjs)
- [electron_app/src/clip_tokeniser/clip_encoder.js](electron_app/src/clip_tokeniser/clip_encoder.js)
- [electron_app/src/clip_tokeniser/html_entities.js](electron_app/src/clip_tokeniser/html_entities.js)

</details>



The Text Processing system in DiffusionBee converts natural language prompts into numerical representations that Stable Diffusion models can use for image generation. It handles text cleaning, tokenization, and encoding through the CLIP (Contrastive Language-Image Pre-training) text encoder.

This page describes the text processing pipeline. For information about how these text encodings interact with the diffusion process itself, see [System Architecture](#2).

## Text Processing Pipeline

```mermaid
graph LR
    UserPrompt["User Prompt"] --> TextCleaning["Text Cleaning"]
    TextCleaning --> Tokenization["BPE Tokenization"]
    Tokenization --> TokenFormatting["Token Formatting"]
    TokenFormatting --> CLIPEncoding["CLIP Text Encoding"]
    CLIPEncoding --> EncodedText["Encoded Text Embeddings"]
    EncodedText --> StableDiffusion["Stable Diffusion Model"]
```

Sources:
- `electron_app/src/clip_tokeniser/clip_encoder.js`
- `backends/stable_diffusion_tf_models/clip_encoder.py`

## Text Cleaning and Normalization

Before tokenization, raw user input undergoes cleaning to standardize the text for consistent processing:

1. HTML entity decoding (performed twice to handle nested entities)
2. Whitespace normalization (replacing multiple spaces with a single space)
3. Trimming leading and trailing whitespace
4. Converting to lowercase

```mermaid
graph LR
    RawInput["Raw Input"] 
    --> HTMLDecode["HTML Entity Decoding"]
    --> WhitespaceNorm["Whitespace Normalization"]
    --> Trim["Trim"]
    --> Lowercase["Lowercase"]
    --> CleanedText["Cleaned Text"]
```

Implementation:
```javascript
function basicClean(text) {
  text = htmlEntitiesdecode(htmlEntitiesdecode(text));
  return text.trim();
}

function whitespaceClean(text) {
  return text.replace(/\s+/g, " ").trim();
}
```

Sources:
- `electron_app/src/clip_tokeniser/clip_encoder.js:58-65`
- `electron_app/src/clip_tokeniser/html_entities.js`

## Tokenization

The tokenization process uses Byte-Pair Encoding (BPE), a compression algorithm that iteratively merges the most frequent pairs of adjacent bytes or characters:

1. Text is split into initial tokens using a regex pattern
2. Characters are converted to byte representation
3. BPE merges are applied according to a pre-trained vocabulary
4. Resulting tokens are mapped to integer IDs

```mermaid
graph TD
    CleanText["Cleaned Text"] --> RegexSplit["Regex Pattern Matching"]
    RegexSplit --> ByteEncoding["Byte Encoding"]
    ByteEncoding --> BPEMerge["BPE Merging"]
    BPEMerge --> TokenIDMapping["Token ID Mapping"]
    TokenIDMapping --> TokenizedSequence["Tokenized Sequence"]
```

Sources:
- `electron_app/src/clip_tokeniser/clip_encoder.js:69-164`

### BPE Algorithm Implementation

The BPE algorithm implemented in the `bpe` method merges adjacent byte pairs based on a predefined vocabulary:

1. Initialize with characters as individual tokens
2. Find the most frequent pair of adjacent tokens
3. Replace all occurrences of this pair with a new merged token
4. Repeat until no more merges are possible or a stopping condition is met

```mermaid
graph TD
    Word["Word as Individual Characters"] --> GetPairs["Get All Adjacent Pairs"]
    GetPairs --> FindBestMerge["Find Pair with Lowest Rank"]
    FindBestMerge --> MergePair["Merge Selected Pair"]
    MergePair --> CheckComplete{"Merging Complete?"}
    CheckComplete -->|"No"| GetPairs
    CheckComplete -->|"Yes"| Result["Final BPE Tokens"]
```

Sources:
- `electron_app/src/clip_tokeniser/clip_encoder.js:90-154`

## CLIP Token Formatting

After basic tokenization, tokens require special formatting for use with the CLIP model:

1. Add a start token (ID: 49406) at the beginning
2. Truncate to a maximum of 76 tokens (if needed)
3. Add an end token (ID: 49407)
4. Pad with zeros to ensure a fixed length of 77 tokens

```mermaid
graph TD
    TokenIDs["Token IDs"] --> AddStart["Add Start Token (49406)"]
    AddStart --> Truncate["Truncate to Max 76 Tokens"]
    Truncate --> AddEnd["Add End Token (49407)"]
    AddEnd --> ZeroPad["Zero-Pad to 77 Tokens"]
    ZeroPad --> FormattedTokens["CLIP-Formatted Tokens"]
```

Implementation:
```javascript
encodeForCLIP(text) {
  let tokens = this.encode(text);
  tokens.unshift(49406); // start token
  tokens = tokens.slice(0, 76);
  tokens.push(49407); // end token
  while(tokens.length < 77) tokens.push(0);
  return tokens;
}
```

Sources:
- `electron_app/src/clip_tokeniser/clip_encoder.js:166-173`

## CLIP Text Encoder Architecture

The CLIP Text Encoder is implemented as a transformer-based model in TensorFlow that converts token IDs into contextual embeddings:

```mermaid
graph TD
    TokenIDs["Token IDs"] --> CLIPTextEmbeddings["CLIPTextEmbeddings"]
    CLIPTextEmbeddings --> TokenEmbedding["Token Embedding Layer"]
    CLIPTextEmbeddings --> PositionEmbedding["Position Embedding Layer"]
    TokenEmbedding --> CombinedEmbeddings["+ Combined Embeddings"]
    PositionEmbedding --> CombinedEmbeddings
    CombinedEmbeddings --> CLIPEncoder["CLIPEncoder (12 Layers)"]
    CLIPEncoder --> CLIPEncoderLayer["CLIPEncoderLayer x12"]
    CLIPEncoderLayer --> LayerNorm1["Layer Normalization"]
    LayerNorm1 --> SelfAttention["CLIPAttention"]
    SelfAttention --> ResConn1["+ Residual Connection"]
    ResConn1 --> LayerNorm2["Layer Normalization"]
    LayerNorm2 --> FeedForward["Feed Forward Network"]
    FeedForward --> ResConn2["+ Residual Connection"]
    ResConn2 --> EncoderOutput["Encoder Output"]
    EncoderOutput --> FinalLayerNorm["Final Layer Normalization"]
    FinalLayerNorm --> TextEmbeddings["Text Embeddings"]
```

Sources:
- `backends/stable_diffusion_tf_models/clip_encoder.py:7-125`

### CLIP Attention Mechanism

The attention mechanism in the CLIP model follows the standard transformer architecture with multi-head attention:

```mermaid
graph TD
    Input["Hidden States + Attention Mask"] --> ProjectQ["Q Projection"]
    Input --> ProjectK["K Projection"]
    Input --> ProjectV["V Projection"]
    ProjectQ --> ReshapeQ["Reshape for Multi-head"]
    ProjectK --> ReshapeK["Reshape for Multi-head"]
    ProjectV --> ReshapeV["Reshape for Multi-head"]
    ReshapeQ --> AttentionScores["Compute Attention Scores"]
    ReshapeK --> AttentionScores
    AttentionScores --> ScaleScores["Scale by sqrt(head_dim)"]
    ScaleScores --> AddMask["Add Causal Attention Mask"]
    AddMask --> Softmax["Softmax"]
    Softmax --> AttendValues["Attend to Values"]
    ReshapeV --> AttendValues
    AttendValues --> ReshapeOutput["Reshape Output"]
    ReshapeOutput --> OutputProjection["Output Projection"]
    OutputProjection --> AttentionOutput["Attention Output"]
```

Sources:
- `backends/stable_diffusion_tf_models/clip_encoder.py:7-52`

## Integration with Stable Diffusion Process

The text embeddings produced by the CLIP Text Encoder are used to condition the Stable Diffusion process:

```mermaid
graph LR
    subgraph "Text Processing Pipeline"
        UserPrompt["User Prompt"] --> CLIPTokenizer["CLIP Tokenizer"]
        CLIPTokenizer --> CLIPTextEncoder["CLIP Text Encoder"]
        CLIPTextEncoder --> TextEmbeddings["Text Embeddings"]
    end
    
    subgraph "Stable Diffusion Pipeline"
        RandomNoise["Random Noise"] --> UNetDiffusionModel["UNet Diffusion Model"]
        TextEmbeddings --> UNetDiffusionModel
        UNetDiffusionModel --> LatentRepresentation["Latent Representation"]
        LatentRepresentation --> VAEDecoder["VAE Decoder"]
        VAEDecoder --> GeneratedImage["Generated Image"]
    end
```

Sources:
- Inferred from overall system architecture and the files provided

## HTML Entity Handling

HTML entity decoding is an important part of text cleaning:

```mermaid
graph TD
    Input["Text with HTML Entities"] --> EntityRegex["Match Entity Patterns"]
    EntityRegex --> EntityType{"Entity Type?"}
    EntityType -->|"Named Entity (&amp;)"| NamedLookup["Look up in Entity Table"]
    EntityType -->|"Decimal (&#123;)"| DecimalConvert["Convert from Decimal"]
    EntityType -->|"Hex (&#x7B;)"| HexConvert["Convert from Hexadecimal"]
    NamedLookup --> ReplaceChar["Replace with Character"]
    DecimalConvert --> ReplaceChar
    HexConvert --> ReplaceChar
    ReplaceChar --> OutputText["Cleaned Text"]
```

Sources:
- `electron_app/src/clip_tokeniser/html_entities.js:2170-2189`

## Text Processing Flow in DiffusionBee

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Vue.js Frontend
    participant Tokenizer as CLIP Tokenizer
    participant TextEncoder as CLIP Text Encoder
    participant DiffusionModel as Stable Diffusion Model
    
    User->>Frontend: Enter text prompt
    Frontend->>Tokenizer: Pass raw text
    Tokenizer->>Tokenizer: Clean text (basicClean, whitespaceClean)
    Tokenizer->>Tokenizer: Tokenize with BPE
    Tokenizer->>Tokenizer: Format for CLIP (77 tokens)
    Tokenizer->>TextEncoder: Send token IDs
    TextEncoder->>TextEncoder: Apply token embeddings
    TextEncoder->>TextEncoder: Apply position embeddings
    TextEncoder->>TextEncoder: Process through transformer layers
    TextEncoder->>DiffusionModel: Send text embeddings
    DiffusionModel->>DiffusionModel: Generate image with text conditioning
    DiffusionModel->>Frontend: Return generated image
    Frontend->>User: Display generated image
```

Sources:
- `electron_app/src/clip_tokeniser/clip_encoder.js`
- `backends/stable_diffusion_tf_models/clip_encoder.py`

## Technical Details and Limitations

| Aspect | Details |
|--------|---------|
| Token Limit | 77 tokens (75 content tokens + start/end tokens) |
| Vocabulary Size | Approximately 49,408 tokens |
| Model Dimensions | 768-dimensional embeddings |
| Attention Heads | 12 attention heads |
| Encoder Layers | 12 transformer layers |
| Text Cleaning | HTML entity decoding, whitespace normalization |
| Case Sensitivity | Processes lowercase text only |
| Special Tokens | Start token (49406), End token (49407), Padding token (0) |

The 77-token limit restricts prompt length, which may truncate longer text. The model also has limited knowledge of specific domains or recent concepts since it's trained on a fixed dataset.

Sources:
- `electron_app/src/clip_tokeniser/clip_encoder.js`
- `backends/stable_diffusion_tf_models/clip_encoder.py`

---

