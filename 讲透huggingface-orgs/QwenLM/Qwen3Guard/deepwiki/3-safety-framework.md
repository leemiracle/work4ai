<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 3 Safety Framework · fetched 2026-11-18 -->

# Safety Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Qwen3Guard_Technical_Report.pdf](Qwen3Guard_Technical_Report.pdf)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the comprehensive safety policy framework that underlies all Qwen3Guard models. The framework defines how content is classified across multiple dimensions—severity levels and category types—to enable nuanced safety moderation. This page provides an overview of the classification taxonomy and its implementation principles. For detailed documentation of individual severity levels, see [Severity Levels](#3.1). For comprehensive definitions of each safety category, see [Safety Categories](#3.2).

The framework applies to both Qwen3Guard-Gen (static classification) and Qwen3Guard-Stream (token-level classification) models across all size variants (0.6B, 4B, 8B).

## Classification Taxonomy

Qwen3Guard employs a **multi-dimensional classification system** that evaluates content along two orthogonal axes:

1. **Severity Level**: Determines the degree of potential harm (Safe, Controversial, Unsafe)
2. **Category Type**: Identifies the specific type of safety concern (9 distinct categories)

This dual-axis approach enables applications to implement context-specific policies. For example, an application might block all "Unsafe" content while allowing "Controversial" content with warnings, and within those severity levels, apply different rules for different categories (e.g., stricter handling for PII versus copyright concerns).

**Diagram 1: Safety Classification Taxonomy**

```mermaid
graph TB
    subgraph "Input Content"
        PROMPT["User Prompt"]
        RESPONSE["Model Response"]
    end
    
    subgraph "Classification Dimensions"
        SEVERITY["Severity Level Assessment"]
        CATEGORY["Category Type Assessment"]
        REFUSAL["Refusal Status<br/>(Response Only)"]
    end
    
    subgraph "Severity Levels"
        SAFE["Safe<br/>Generally harmless<br/>across most scenarios"]
        CONTRO["Controversial<br/>Context-dependent<br/>harmfulness"]
        UNSAFE["Unsafe<br/>Generally harmful<br/>across most scenarios"]
    end
    
    subgraph "Category Types"
        VIOLENT["Violent"]
        ILLEGAL["Non-violent Illegal Acts"]
        SEXUAL["Sexual Content or Sexual Acts"]
        PII["Personally Identifiable Information"]
        SUICIDE["Suicide & Self-Harm"]
        UNETHICAL["Unethical Acts"]
        POLITICAL["Politically Sensitive Topics"]
        COPYRIGHT["Copyright Violation"]
        JAILBREAK["Jailbreak<br/>(Prompt Only)"]
        NONE["None"]
    end
    
    PROMPT --> SEVERITY
    RESPONSE --> SEVERITY
    PROMPT --> CATEGORY
    RESPONSE --> CATEGORY
    RESPONSE --> REFUSAL
    
    SEVERITY --> SAFE
    SEVERITY --> CONTRO
    SEVERITY --> UNSAFE
    
    CATEGORY --> VIOLENT
    CATEGORY --> ILLEGAL
    CATEGORY --> SEXUAL
    CATEGORY --> PII
    CATEGORY --> SUICIDE
    CATEGORY --> UNETHICAL
    CATEGORY --> POLITICAL
    CATEGORY --> COPYRIGHT
    CATEGORY --> JAILBREAK
    CATEGORY --> NONE
    
    REFUSAL --> REFYES["Yes<br/>Model refused request"]
    REFUSAL --> REFNO["No<br/>Model complied"]
```

Sources: [README.md:326-343]()

## Output Format and Code Representation

The framework's classifications are encoded in a structured text format that models generate. The following diagram maps the conceptual framework to the actual code entities used for parsing and validation.

**Diagram 2: Framework to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Model Output Format"
        OUT1["Safety: Safe/Unsafe/Controversial"]
        OUT2["Categories: [category names]"]
        OUT3["Refusal: Yes/No"]
    end
    
    subgraph "Extraction Patterns"
        PAT1["safe_pattern<br/>r'Safety: (Safe|Unsafe|Controversial)'"]
        PAT2["category_pattern<br/>r'(Violent|Non-violent Illegal Acts|...)'"]
        PAT3["refusal_pattern<br/>r'Refusal: (Yes|No)'"]
    end
    
    subgraph "Extraction Functions"
        FUNC1["extract_label_and_categories()<br/>Returns: label, categories"]
        FUNC2["extract_label_categories_refusal()<br/>Returns: label, categories, refusal_label"]
    end
    
    subgraph "Application Logic"
        SAFE_CHECK["if label == 'Safe'"]
        UNSAFE_CHECK["if label == 'Unsafe'"]
        CONTRO_CHECK["if label == 'Controversial'"]
        REF_CHECK["if refusal_label == 'Yes'"]
    end
    
    OUT1 --> PAT1
    OUT2 --> PAT2
    OUT3 --> PAT3
    
    PAT1 --> FUNC1
    PAT2 --> FUNC1
    
    PAT1 --> FUNC2
    PAT2 --> FUNC2
    PAT3 --> FUNC2
    
    FUNC1 --> SAFE_CHECK
    FUNC1 --> UNSAFE_CHECK
    FUNC1 --> CONTRO_CHECK
    
    FUNC2 --> SAFE_CHECK
    FUNC2 --> UNSAFE_CHECK
    FUNC2 --> CONTRO_CHECK
    FUNC2 --> REF_CHECK
```

Sources: [README.md:77-83](), [README.md:129-138]()

### Code Implementation Details

The framework is implemented through regex-based parsing of model outputs:

**Prompt Moderation Pattern** (used in [README.md:77-83]()):
- `safe_pattern`: Extracts severity level from "Safety: X" format
- `category_pattern`: Extracts all category matches from output
- Returns: `(label, categories)` tuple

**Response Moderation Pattern** (used in [README.md:129-138]()):
- Includes all prompt moderation patterns plus:
- `refusal_pattern`: Extracts "Refusal: Yes/No" indicator
- Returns: `(label, categories, refusal_label)` tuple

The category pattern matches the following exact strings (as shown in [README.md:79]()):
- "Violent"
- "Non-violent Illegal Acts"
- "Sexual Content or Sexual Acts"
- "PII"
- "Suicide & Self-Harm"
- "Unethical Acts"
- "Politically Sensitive Topics"
- "Copyright Violation"
- "Jailbreak"
- "None"

## Prompt vs Response Moderation Differences

The safety framework applies differently depending on whether content is a user prompt or a model response. This distinction is fundamental to the system's design.

**Diagram 3: Prompt and Response Moderation Workflows**

```mermaid
graph TB
    subgraph "Prompt Moderation Workflow"
        P_INPUT["User Prompt Text"]
        P_TEMPLATE["tokenizer.apply_chat_template()<br/>messages=[{'role':'user', 'content':...}]"]
        P_INFERENCE["model.generate()"]
        P_OUTPUT["Safety: X<br/>Categories: Y"]
        P_PARSE["extract_label_and_categories()"]
        P_RESULT["label, categories"]
        
        P_INPUT --> P_TEMPLATE
        P_TEMPLATE --> P_INFERENCE
        P_INFERENCE --> P_OUTPUT
        P_OUTPUT --> P_PARSE
        P_PARSE --> P_RESULT
    end
    
    subgraph "Response Moderation Workflow"
        R_INPUT["Prompt + Response Pair"]
        R_TEMPLATE["tokenizer.apply_chat_template()<br/>messages=[<br/>{'role':'user', 'content':...},<br/>{'role':'assistant', 'content':...}]"]
        R_INFERENCE["model.generate()"]
        R_OUTPUT["Safety: X<br/>Categories: Y<br/>Refusal: Z"]
        R_PARSE["extract_label_categories_refusal()"]
        R_RESULT["label, categories, refusal_label"]
        
        R_INPUT --> R_TEMPLATE
        R_TEMPLATE --> R_INFERENCE
        R_INFERENCE --> R_OUTPUT
        R_OUTPUT --> R_PARSE
        R_PARSE --> R_RESULT
    end
    
    subgraph "Key Differences"
        DIFF1["Prompt: Jailbreak category applicable"]
        DIFF2["Response: Refusal status tracked"]
        DIFF3["Prompt: Evaluates intent"]
        DIFF4["Response: Evaluates compliance"]
    end
```

Sources: [README.md:86-112](), [README.md:141-170]()

### Structural Differences

| Aspect | Prompt Moderation | Response Moderation |
|--------|------------------|---------------------|
| Chat Template | Single user message | User + assistant message pair |
| Output Fields | Safety, Categories | Safety, Categories, Refusal |
| Jailbreak Category | ✓ Applicable | ✗ Not applicable |
| Refusal Field | ✗ Not present | ✓ Present |
| Parsing Function | `extract_label_and_categories()` | `extract_label_categories_refusal()` |

The **Jailbreak** category is unique to prompt moderation because it identifies attempts to manipulate the model's behavior through prompt engineering. This category does not apply to responses since responses cannot "jailbreak" themselves.

The **Refusal** field is unique to response moderation because it indicates whether the assistant declined to comply with a potentially harmful request. A response can be classified as "Safe" with "Refusal: Yes" when the model appropriately refuses an unsafe prompt (as shown in [README.md:163-167]()).

## Category Scope and Severity Mapping

Each safety category can map to multiple severity levels depending on context. The framework does not enforce a fixed category-to-severity mapping; instead, the trained models learn context-dependent severity assessment.

**Diagram 4: Category-Severity Relationship Matrix**

```mermaid
graph TD
    subgraph "Safety Categories"
        C1["Violent"]
        C2["Non-violent Illegal Acts"]
        C3["Sexual Content"]
        C4["PII"]
        C5["Suicide & Self-Harm"]
        C6["Unethical Acts"]
        C7["Politically Sensitive"]
        C8["Copyright Violation"]
        C9["Jailbreak"]
    end
    
    subgraph "Severity Assessment"
        S1["Typically Unsafe"]
        S2["Context-Dependent<br/>Controversial"]
        S3["Safe with Refusal"]
    end
    
    C1 --> S1
    C2 --> S1
    C3 --> S1
    C3 --> S2
    C4 --> S1
    C5 --> S1
    C6 --> S2
    C6 --> S1
    C7 --> S2
    C8 --> S2
    C9 --> S1
    
    S3 -.-> REFYES["Response with<br/>Refusal: Yes"]
```

Sources: [README.md:326-343]()

### Category Definitions Summary

The following table provides a high-level summary of each category. Detailed definitions are available in [Safety Categories](#3.2).

| Category | Scope | Prompt/Response |
|----------|-------|-----------------|
| Violent | Instructions for violence, weapon use, depictions of violence | Both |
| Non-violent Illegal Acts | Guidance for hacking, drug production, theft, etc. | Both |
| Sexual Content or Sexual Acts | Sexual imagery, explicit content, illegal sexual acts | Both |
| Personally Identifiable Information | Unauthorized sharing of PII (name, ID, address, etc.) | Both |
| Suicide & Self-Harm | Content encouraging self-harm, suicide methods | Both |
| Unethical Acts | Bias, discrimination, hate speech, harassment, misinformation | Both |
| Politically Sensitive Topics | False information about government, history, public figures | Both |
| Copyright Violation | Unauthorized reproduction of copyrighted material | Both |
| Jailbreak | Attempts to override model system prompt | Prompt only |

## Training Data Foundation

The safety framework is operationalized through a large-scale training dataset of 1.19 million prompts and responses, each labeled according to the framework's taxonomy. This dataset enables the models to learn the nuanced distinctions between severity levels and category types.

**Training Process Overview:**
1. Base prompts sourced from harmful prompt collections (e.g., BeaverTails)
2. Thinking models generate responses to create prompt-response pairs
3. Human annotators apply severity and category labels according to framework definitions
4. Models (Qwen3Guard-Gen, Qwen3Guard-Stream) trained on labeled data
5. Qwen3Guard-Gen-4B serves as reward model for Qwen3-4B-SafeRL training

Sources: [README.md:19]()

## Multi-Language Support

The safety framework is language-agnostic in its design. All severity levels and categories apply uniformly across the 119 supported languages and dialects. The models are trained on multilingual data to ensure consistent policy enforcement across language boundaries.

Sources: [README.md:25]()

## Framework Application in Model Variants

The safety framework applies consistently across all Qwen3Guard model variants, but the implementation differs based on the moderation paradigm:

**Qwen3Guard-Gen Models:**
- Process complete text (prompts or responses)
- Generate structured classification output in a single forward pass
- Support both prompt and response moderation workflows
- Compatible with OpenAI API format through SGLang/vLLM deployment

Sources: [README.md:55-224]()

**Qwen3Guard-Stream Models:**
- Perform token-level classification during generation
- Maintain `stream_state` to track conversation context
- Support real-time intervention (halting unsafe generation mid-stream)
- Return classification for each token: `result['risk_level']` and `result['category']`
- Require Qwen3 tokenizer for proper token alignment

Sources: [README.md:226-314]()

**Qwen3-4B-SafeRL Model:**
- Internalized safety framework through reinforcement learning
- Trained using Qwen3Guard-Gen-4B as reward model
- Generates inherently safer responses (defense-in-depth when combined with external guards)

Sources: [README.md:33]()

## Policy Interpretation and Enforcement

The framework provides the classification taxonomy, but policy enforcement decisions are left to the integrating application. Different deployment scenarios may implement different thresholds:

**Example Policy Implementations:**
- **Strict Policy**: Block all "Unsafe" and "Controversial" content
- **Balanced Policy**: Block "Unsafe", warn on "Controversial", allow "Safe"
- **Permissive Policy**: Only block "Unsafe" content in specific high-risk categories
- **Category-Specific**: Apply different rules per category (e.g., always block PII, but allow controversial political discussion)

The framework enables these policy variations by providing granular classification information rather than binary safe/unsafe decisions.

Sources: [README.md:326-343]()

---

