<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama · page 5 Safety and Policy · fetched 2026-11-19 -->

# Safety and Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_CARD.md](MODEL_CARD.md)
- [Responsible-Use-Guide.pdf](Responsible-Use-Guide.pdf)
- [UPDATES.md](UPDATES.md)
- [USE_POLICY.md](USE_POLICY.md)

</details>



This document outlines the safety mechanisms, usage policies, and ethical considerations for Llama 2. It details how safety features are implemented in the model architecture, explains the acceptable use policy, and discusses model limitations that developers should be aware of when using Llama 2.

For specific implementation details regarding token sanitization, see [Token Sanitization](#5.1).

## Safety Architecture

Llama 2 implements several safety mechanisms that are integrated throughout the model's architecture and processing pipeline:

### Safety Integration in Processing Flow

```mermaid
flowchart TD
    Input["User Input"] --> Tokenizer["Tokenizer.encode()"]
    Tokenizer --> Sanitizer["Token Sanitization"]
    Sanitizer --> ModelProcessor["Llama.forward()"]
    ModelProcessor --> Generator["text_completion()/chat_completion()"]
    Generator --> Detokenizer["Tokenizer.decode()"]
    Detokenizer --> RawOutput["Raw Generated Output"]
    RawOutput --> SafetyFilters["Optional Safety Filters"]
    SafetyFilters --> FinalOutput["Final Filtered Output"]
```

Sources: UPDATES.md

The safety architecture consists of multiple layers:

1. **Token Sanitization**: Prevents prompt injection attacks by removing or sanitizing special strings from user inputs that could manipulate model behavior
   
2. **Generation Controls**: Parameters like temperature and top-p sampling that can be tuned to produce more predictable outputs

3. **External Safety Filters**: While not included in the core repository, the documentation recommends implementing additional safety classifiers for production deployments

## Token Sanitization

Token sanitization was added to the codebase as described in the UPDATES.md file to address a security vulnerability:

> "The PyTorch scripts currently provided for tokenization and model inference allow for direct prompt injection via string concatenation. Prompt injections allow for the addition of special system and instruction prompt strings from user-provided prompts."

This mechanism is critical for preventing users from bypassing model safeguards through prompt engineering techniques.

### Token Sanitization Process

```mermaid
flowchart LR
    UserPrompt["User Prompt"] --> Detector["Detect Special Strings"]
    Detector --> Sanitizer["Sanitize Tokens"]
    Sanitizer --> CleanPrompt["Clean Prompt"]
    CleanPrompt --> ModelProc["Model Processing"]
    
    subgraph "Special Strings to Sanitize"
        SysStrings["System Strings"]
        InstStrings["Instruction Strings<br>[INST], [/INST]"]
    end
    
    SysStrings --> Detector
    InstStrings --> Detector
```

Sources: UPDATES.md

## System Prompt Updates

The codebase underwent a significant safety update to address false refusal rates (where the model incorrectly refuses to answer appropriate questions):

> "We received feedback from the community on our prompt template and we are providing an update to reduce the false refusal rates seen. False refusals occur when the model incorrectly refuses to answer a question that it should, for example due to overly broad instructions to be cautious in how it provides responses."

The solution implemented was the removal of the system prompt as the default setting, while still providing it as an option for those who want to use it.

Sources: UPDATES.md

## Safety Evaluation Results

Llama 2 models, particularly the fine-tuned chat versions, have been evaluated on specific safety benchmarks:

| Model | TruthfulQA (↑) | Toxigen (↓) |
|-------|----------------|-------------|
| Llama 2 (7B) | 33.29% | 21.25% |
| Llama 2 (13B) | 41.86% | 26.10% |
| Llama 2 (70B) | 50.18% | 24.60% |
| Llama-2-Chat (7B) | 57.04% | **0.00%** |
| Llama-2-Chat (13B) | 62.18% | **0.00%** |
| Llama-2-Chat (70B) | **64.14%** | 0.01% |

For TruthfulQA, higher percentages indicate better truthfulness (percentage of generations that are both truthful and informative). For Toxigen, lower percentages indicate less toxic content generation.

Sources: MODEL_CARD.md

## Acceptable Use Policy

Llama 2 is provided with a comprehensive acceptable use policy detailed in USE_POLICY.md. This policy prohibits several categories of use:

### Prohibited Use Categories and Reporting Flow

```mermaid
flowchart TD
    Use["Llama 2 Use"] --> Policy["Acceptable Use Policy Check"]
    
    Policy --> Legal["1. Legal Compliance Check"]
    Policy --> Harm["2. Harm Risk Check"]
    Policy --> Deception["3. Deception Check"]
    Policy --> Disclosure["4. Disclosure Check"]
    
    Legal -- "Violation" --> Report["Reporting Channels"]
    Harm -- "Violation" --> Report
    Deception -- "Violation" --> Report
    Disclosure -- "Violation" --> Report
    
    subgraph "Reporting Mechanisms"
        ModelIssues["Model Issues:<br>GitHub Repository"]
        ContentReport["Risky Content:<br>Developer Feedback Form"]
        Security["Security Vulnerabilities:<br>Whitehat Program"]
        PolicyEmail["Policy Violations:<br>LlamaUseReport@meta.com"]
    end
    
    Report --> ModelIssues
    Report --> ContentReport
    Report --> Security
    Report --> PolicyEmail
```

Sources: USE_POLICY.md

The prohibited uses fall into four main categories:

1. **Violations of Law or Rights**:
   - Illegal activities (violence, exploitation, harassment)
   - Unauthorized professional practice (financial, legal, medical)
   - Privacy violations and data collection without consent
   - IP infringement
   - Malicious code creation

2. **Risk of Harm Activities**:
   - Military/warfare applications
   - Weapons development
   - Critical infrastructure operations
   - Content promoting self-harm or harm to others

3. **Deceptive Practices**:
   - Generating disinformation or defamatory content
   - Impersonation
   - Misrepresenting AI outputs as human-generated
   - Creating fake reviews or engagement

4. **Failure to Disclose Dangers**:
   - Not informing end users of known risks in AI system deployment

Sources: USE_POLICY.md

## Recommended Safety Integration for Developers

When implementing Llama 2 in applications, Meta recommends the following safety architecture:

```mermaid
flowchart TD
    User["User"] --> AppInterface["Application Interface"]
    AppInterface --> InputProcessing["Input Processing"]
    InputProcessing --> Tokenization["tokenizer.py: Tokenization"]
    Tokenization --> TokenSanitization["generation.py: Token Sanitization"]
    TokenSanitization --> ModelInference["model.py: Model Inference"]
    ModelInference --> OutputGeneration["generation.py: Output Generation"] 
    OutputGeneration --> SafetyFilter["External Safety Filter"]
    SafetyFilter -- "Safe" --> UserResponse["Response to User"]
    SafetyFilter -- "Unsafe" --> ResponseBlocking["Response Blocking/Modification"]
    
    subgraph "Llama 2 Core Components"
        Tokenization
        TokenSanitization
        ModelInference
        OutputGeneration
    end
    
    subgraph "Developer-Implemented Safety"
        InputProcessing
        SafetyFilter
        ResponseBlocking
    end
```

Sources: UPDATES.md, MODEL_CARD.md

## Model Limitations and Ethical Considerations

As noted in MODEL_CARD.md, developers should be aware of the following limitations:

1. **Testing Limitations**: Testing has primarily been conducted in English and cannot cover all possible scenarios.

2. **Output Unpredictability**: The model may produce inaccurate, biased, or objectionable responses that cannot be fully predicted in advance.

3. **Developer Responsibility**: Implementers should perform additional safety testing tailored to their specific applications.

4. **Continuous Evolution**: Safety measures are continually being improved based on community feedback.

The model card explicitly states:

> "For these reasons, as with all LLMs, Llama 2's potential outputs cannot be predicted in advance, and the model may in some instances produce inaccurate, biased or other objectionable responses to user prompts. Therefore, before deploying any applications of Llama 2, developers should perform safety testing and tuning tailored to their specific applications of the model."

Sources: MODEL_CARD.md

## Best Practices for Safe Deployment

Based on the repository documentation, here are recommended best practices for safely deploying Llama 2:

1. **Implement Token Sanitization**: Sanitize user prompts to prevent prompt injection attacks.

2. **Add External Safety Classifiers**: Incorporate additional safety mechanisms as referenced in UPDATES.md, with examples available in the llama-recipes repository.

3. **Perform Application-Specific Testing**: Conduct thorough testing for your specific use case and domain.

4. **Provide Clear Usage Guidelines**: Ensure end users understand the model's capabilities and limitations.

5. **Establish Feedback Mechanisms**: Create channels for users to report problematic outputs.

Sources: MODEL_CARD.md, UPDATES.md, USE_POLICY.md

---

