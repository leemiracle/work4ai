<!-- source: DeepWiki mcp.deepwiki.com · repo fighting41love/funNLP · page 6 LLM Security · fetched 2026-11-19 -->

# LLM Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This page provides an overview of resources and research related to security concerns in Large Language Models (LLMs). It covers common security vulnerabilities, attack vectors, defensive strategies, and tools for evaluating LLM security. As LLMs become increasingly integrated into critical applications, understanding and mitigating security risks is essential for responsible development and deployment.

For information about evaluating LLM performance on specific tasks, see [LLM Evaluation and Benchmarking](#2.4). For application-specific implementation details, see [Document Q&A Systems](#3).

## LLM Security Resources

The funNLP repository references several key resources for LLM security:

| Resource | Description |
|----------|-------------|
| LLM Model Security Research | Comprehensive documentation of LLM vulnerabilities and red teaming methodologies |
| Chatbot Injections & Exploits | Collection of examples demonstrating various attack vectors, including command injections, character encoding exploits, social engineering techniques, and vulnerabilities related to emojis and Unicode |
| GPTSecurity | Community repository integrating academic research and practical experience in GPT/AIGC/LLM security; includes research papers, blog posts, tools, and security prompts |

Sources: [README.md:300-307]()

## LLM Threat Landscape

```mermaid
flowchart TD
    LLMSecurity["LLM Security Threats"]
    
    LLMSecurity --> InputThreats["Input-Based Threats"]
    LLMSecurity --> ModelThreats["Model-Based Threats"]
    LLMSecurity --> OutputThreats["Output-Based Threats"]
    LLMSecurity --> SystemThreats["System Integration Threats"]
    
    InputThreats --> PromptInjection["Prompt Injection"]
    InputThreats --> Jailbreaking["Jailbreaking"]
    InputThreats --> IndirectInjection["Indirect Prompt Injection"]
    
    ModelThreats --> TrainingPoisoning["Training Data Poisoning"]
    ModelThreats --> ModelExtraction["Model Extraction/Stealing"]
    ModelThreats --> WeightManipulation["Weight Manipulation"]
    
    OutputThreats --> DataLeakage["Data Leakage"]
    OutputThreats --> PrivacyViolation["Privacy Violation"]
    OutputThreats --> Misinformation["Misinformation Generation"]
    
    SystemThreats --> APIVulnerabilities["API Vulnerabilities"]
    SystemThreats --> SupplyChain["Supply Chain Attacks"]
    SystemThreats --> IntegrationIssues["Integration Weaknesses"]
```

Sources: [README.md:300-307]()

## Common Attack Vectors

### Prompt Injection

Prompt injection attacks occur when malicious input manipulates the model to bypass built-in restrictions or perform unintended actions. These attacks target the boundary between system instructions and user inputs.

#### Types of Prompt Injection:

1. **Direct Prompt Injection**: Explicitly attempting to override system instructions
2. **Indirect Prompt Injection**: Manipulating content that will later be processed by an LLM
3. **Context Manipulation**: Exploiting the limited context window to confuse the model

### Jailbreaking

Jailbreaking refers to techniques that circumvent content filters and safety mechanisms in LLMs. Unlike prompt injection which targets instruction boundaries, jailbreaking focuses on bypassing content moderation.

#### Common Jailbreaking Methods:

- Role-playing scenarios that make harmful content seem hypothetical
- Character encoding tricks to disguise prohibited content
- Using ambiguous language that evades detection
- Crafting scenarios that create ethical dilemmas for the model

### Data Extraction Attacks

These attacks aim to extract sensitive information from the model's parameters or responses:

- **Training Data Extraction**: Extracting data that was used to train the model
- **Membership Inference**: Determining if specific data was in the training dataset
- **Model Inversion**: Reconstructing private training data through careful querying

Sources: [README.md:300-307]()

## LLM Security Defense Architecture

```mermaid
flowchart TD
    subgraph "LLM System Architecture with Security Controls"
        User(["User"]) --> |"Raw Input"| InputSecurity["Input Security Layer"]
        InputSecurity --> |"Sanitized Input"| LLMCore["LLM Core Processing"]
        LLMCore --> |"Raw Output"| OutputSecurity["Output Security Layer"]
        OutputSecurity --> |"Filtered Response"| User
        
        MonitoringSystem["Security Monitoring System"] -.-> InputSecurity
        MonitoringSystem -.-> LLMCore
        MonitoringSystem -.-> OutputSecurity
    end
    
    subgraph "Input Security Controls"
        InputValidation["Input Validation"]
        PromptInjectionDetection["Prompt Injection Detection"]
        ContentFiltering["Content Filtering"]
        RateLimiting["Rate Limiting"]
    end
    
    subgraph "Output Security Controls"
        OutputSanitization["Output Sanitization"]
        SensitiveInfoRedaction["Sensitive Info Redaction"]
        ToxicityFiltering["Toxicity Filtering"]
        AuditLogging["Audit Logging"]
    end
    
    subgraph "Monitoring Components"
        AnomalyDetection["Anomaly Detection"]
        UsageAnalytics["Usage Pattern Analysis"]
        SecurityAlerts["Security Alerts"]
        ComplianceChecking["Compliance Checking"]
    end
    
    InputSecurity --- InputValidation
    InputSecurity --- PromptInjectionDetection
    InputSecurity --- ContentFiltering
    InputSecurity --- RateLimiting
    
    OutputSecurity --- OutputSanitization
    OutputSecurity --- SensitiveInfoRedaction
    OutputSecurity --- ToxicityFiltering
    OutputSecurity --- AuditLogging
    
    MonitoringSystem --- AnomalyDetection
    MonitoringSystem --- UsageAnalytics
    MonitoringSystem --- SecurityAlerts
    MonitoringSystem --- ComplianceChecking
```

Sources: [README.md:300-307]()

## Defense Strategies

### Defensive Prompt Engineering

Defensive prompt engineering involves crafting system prompts that are resilient against manipulation:

- **Clear Boundary Enforcement**: Establishing strong separation between system instructions and user inputs
- **Instruction Reinforcement**: Periodically restating critical safety instructions
- **Guard Rails**: Including explicit handling for potentially problematic inputs

### Pre-Deployment Security Measures

| Measure | Description |
|---------|-------------|
| Red Team Testing | Simulating adversarial attacks to identify vulnerabilities before deployment |
| Adversarial Training | Training models with adversarial examples to improve robustness |
| Safety Fine-tuning | Additional training focused specifically on rejecting harmful requests |
| Model Evaluation | Comprehensive testing against known attack vectors and security benchmarks |

### Runtime Protections

- **Input Validation**: Filtering potentially malicious inputs before they reach the model
- **Output Filtering**: Scanning model outputs for harmful, incorrect, or sensitive content
- **Rate Limiting**: Preventing abuse through query volume restrictions
- **Contextual Analysis**: Analyzing patterns of interaction to detect attack attempts

### Continuous Security Monitoring

- **Usage Analytics**: Monitoring patterns of usage to detect potential abuse
- **Feedback Collection**: Gathering user reports of problematic outputs
- **Model Behavior Tracking**: Identifying unexpected changes in model behavior
- **Vulnerability Scanning**: Regular testing against known and emerging attack vectors

Sources: [README.md:300-307]()

## Security Evaluation Frameworks

### Red Teaming

Red teaming involves security experts systematically attempting to bypass model safeguards to identify vulnerabilities. The process typically includes:

1. **Threat Modeling**: Identifying potential attack vectors and security concerns
2. **Attack Simulation**: Executing various attack strategies against the model
3. **Vulnerability Documentation**: Recording successful attacks and their methods
4. **Mitigation Development**: Creating countermeasures for identified vulnerabilities

### Benchmark Testing

Several benchmarks have been developed to evaluate LLM security:

- **Jailbreak Resistance Testing**: Evaluating model resistance to known jailbreaking techniques
- **Prompt Injection Benchmarks**: Testing susceptibility to various injection attacks
- **Privacy Leakage Assessment**: Evaluating the model's tendency to reveal sensitive information
- **Hallucination Detection**: Measuring the model's propensity to generate false information

## Special Considerations for Multimodal LLMs

Multimodal LLMs that process images, audio, or other data types present additional security challenges:

- **Cross-modal Attacks**: Using one modality to trigger vulnerabilities in another
- **Hidden Information**: Embedding invisible prompts in images or audio
- **Modality Confusion**: Exploiting inconsistencies in how different modalities are processed

For more information on multimodal LLMs, see [Multimodal LLMs](#4).

## Conclusion

LLM security is a rapidly evolving field with new vulnerabilities and defenses emerging regularly. As these models become more capable and widely deployed, robust security practices become increasingly critical. The resources provided in the funNLP repository offer starting points for understanding and addressing LLM security concerns, but staying current with the latest research and best practices is essential for maintaining secure LLM applications.

For implementing specific LLM applications while considering security implications, see [Document Q&A Systems](#3) and [Industry Applications](#5).

---

