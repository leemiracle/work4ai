<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · extra page Privacy and Safety · fetched 2026-11-17 -->

# Privacy and Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers open-source tools and frameworks for securing machine learning systems through privacy-preserving techniques, adversarial robustness, and safety guardrails. The tools in this category address three primary concerns: (1) protecting training data privacy through federated learning and differential privacy, (2) defending models against adversarial attacks, and (3) ensuring safe outputs from large language models through guardrails and red teaming.

For general model evaluation and monitoring, see [Evaluation and Monitoring](#2.6.1). For bias detection and fairness assessment, see [Explainability and Fairness](#2.6.2).

## Privacy and Safety Taxonomy

The Privacy and Safety tools address distinct threat models and deployment scenarios in production ML systems:

**Diagram: Privacy and Safety Threat Model Coverage**

```mermaid
graph TB
    subgraph "Data Privacy"
        FedLearn["Federated Learning<br/>FATE, FedML, Flower, OpenFL, PySyft"]
        DiffPriv["Differential Privacy<br/>Google DP, TF Privacy"]
        Encrypted["Encrypted Computation<br/>TF Encrypted, PySyft MPC"]
    end
    
    subgraph "Model Security"
        AdvRobust["Adversarial Robustness<br/>ART"]
        RedTeam["LLM Red Teaming<br/>DeepTeam, CipherChat"]
    end
    
    subgraph "Runtime Safety"
        Guardrails["Output Guardrails<br/>Guardrails, NeMo Guardrails"]
    end
    
    DataOwners["Distributed Data Owners"] --> FedLearn
    SensitiveData["Sensitive Training Data"] --> DiffPriv
    PrivateData["Private Inference Data"] --> Encrypted
    
    AdversarialInputs["Adversarial Inputs"] --> AdvRobust
    SafetyViolations["Safety Alignment Testing"] --> RedTeam
    
    LLMOutputs["LLM Output Validation"] --> Guardrails
```

**Sources**: [README.md:590-604]()

## Federated Learning Frameworks

Federated learning enables model training across decentralized data sources without centralizing raw data. These frameworks implement secure aggregation protocols and support heterogeneous compute environments.

**Table: Federated Learning Framework Comparison**

| Framework | Language | Key Features | Aggregation Protocol | Production Ready |
|-----------|----------|--------------|---------------------|------------------|
| FATE | Python | Industrial-grade, enterprise features | Secure multi-party computation | ✓ |
| FedML | Python | Edge-cloud platform, mobile support | Hierarchical aggregation | ✓ |
| Flower | Python | Framework-agnostic, gRPC-based | Pluggable strategies | ✓ |
| OpenFL | Python | Intel-optimized, director-based | Plan/task workflow | ✓ |
| PySyft | Python | PyTorch integration, MPC primitives | Encrypted aggregation | Research |

**Sources**: [README.md:594-601]()

### Federated Learning Architecture Pattern

**Diagram: Federated Learning System Architecture**

```mermaid
graph TB
    subgraph "Central Coordinator"
        Aggregator["Model Aggregator<br/>FedAvg/FedProx/SecAgg"]
        ModelRegistry["Global Model Registry"]
        TaskScheduler["Training Task Scheduler"]
    end
    
    subgraph "Edge Node 1"
        LocalData1["Local Dataset"]
        LocalModel1["Local Model Replica"]
        LocalOptimizer1["Local Optimizer"]
    end
    
    subgraph "Edge Node 2"
        LocalData2["Local Dataset"]
        LocalModel2["Local Model Replica"]
        LocalOptimizer2["Local Optimizer"]
    end
    
    subgraph "Edge Node N"
        LocalDataN["Local Dataset"]
        LocalModelN["Local Model Replica"]
        LocalOptimizerN["Local Optimizer"]
    end
    
    ModelRegistry -->|"Broadcast<br/>Global Model"| LocalModel1
    ModelRegistry -->|"Broadcast<br/>Global Model"| LocalModel2
    ModelRegistry -->|"Broadcast<br/>Global Model"| LocalModelN
    
    LocalData1 --> LocalOptimizer1
    LocalData2 --> LocalOptimizer2
    LocalDataN --> LocalOptimizerN
    
    LocalOptimizer1 --> LocalModel1
    LocalOptimizer2 --> LocalModel2
    LocalOptimizerN --> LocalModelN
    
    LocalModel1 -->|"Upload<br/>Model Updates"| Aggregator
    LocalModel2 -->|"Upload<br/>Model Updates"| Aggregator
    LocalModelN -->|"Upload<br/>Model Updates"| Aggregator
    
    Aggregator --> ModelRegistry
    TaskScheduler --> Aggregator
```

**Sources**: [README.md:594-601]()

### Framework-Specific Implementation Notes

**FATE (Federated AI Technology Enabler)**: Enterprise-grade framework implementing secure multi-party computation protocols. Supports both horizontal (same features, different samples) and vertical (same samples, different features) federated learning. Provides `federatedml` module for scikit-learn compatible APIs.

**FedML**: Designed for edge-cloud heterogeneity with `fedml.cross_silo` for datacenter-scale federation and `fedml.cross_device` for mobile/IoT deployments. Includes `FedMLModelManager` for artifact tracking and `FedMLServerManager` for coordinator orchestration.

**Flower**: Framework-agnostic design supporting PyTorch, TensorFlow, JAX, and scikit-learn through the `flwr.client.Client` interface. Uses gRPC for efficient communication via `flwr.server.Server` and supports custom aggregation strategies through `flwr.server.strategy`.

**OpenFL**: Intel-optimized implementation using a director-based architecture where `openfl.interface.director.Director` coordinates `openfl.interface.collaborator.Collaborator` instances. Supports task-based workflows defined through `openfl.interface.plan.Plan`.

**PySyft**: Privacy-first design with `syft.VirtualMachine` for sandboxed computation and `syft.ActionObject` for tracked operations. Integrates PyTorch's autograd with secure multi-party computation through `syft.Protocol`.

**Sources**: [README.md:594-601]()

## Differential Privacy Libraries

Differential privacy provides mathematical guarantees that individual training samples cannot be identified from model outputs. These libraries implement DP-SGD (differentially private stochastic gradient descent) and private aggregation functions.

**Diagram: Differential Privacy Training Pipeline**

```mermaid
graph LR
    subgraph "Training Data"
        Dataset["Training Dataset"]
        PrivacyBudget["Privacy Budget ε,δ"]
    end
    
    subgraph "DP Optimizer"
        GradientComputation["Compute Per-Sample Gradients"]
        ClipGradients["Clip Gradients by L2 Norm"]
        AddNoise["Add Gaussian Noise"]
        AggregateGradients["Aggregate Noisy Gradients"]
    end
    
    subgraph "Privacy Accounting"
        PrivacyTracker["Privacy Loss Tracker<br/>Rényi DP / Moments Accountant"]
        BudgetCheck["Budget Exhaustion Check"]
    end
    
    Dataset --> GradientComputation
    PrivacyBudget --> ClipGradients
    
    GradientComputation --> ClipGradients
    ClipGradients --> AddNoise
    AddNoise --> AggregateGradients
    
    AggregateGradients --> PrivacyTracker
    PrivacyTracker --> BudgetCheck
    
    BudgetCheck -->|"Budget Available"| ModelUpdate["Update Model Parameters"]
    BudgetCheck -->|"Budget Exhausted"| TrainingStop["Terminate Training"]
```

**Sources**: [README.md:597-602]()

### Differential Privacy Implementation Details

**Google Differential Privacy**: C++ library implementing ε-differential privacy algorithms for aggregate statistics. Provides `differential_privacy::BoundedSum`, `differential_privacy::BoundedMean`, and `differential_privacy::Count` with Laplace and Gaussian mechanisms. Supports privacy budget tracking through `differential_privacy::PrivacyBudget`.

**TensorFlow Privacy**: Python library extending TensorFlow optimizers with DP guarantees. Core components:
- `tensorflow_privacy.DPKerasSGDOptimizer` and `tensorflow_privacy.DPKerasAdamOptimizer` for DP training
- `tensorflow_privacy.compute_dp_sgd_privacy` for privacy accounting using Rényi divergence
- `tensorflow_privacy.VectorizedDPKerasSGDOptimizer` for efficient vectorized gradient clipping

The library implements per-example gradient clipping via `tensorflow_privacy.layers.GradientClipping` and noise addition calibrated to privacy parameters (ε, δ).

**Sources**: [README.md:597-602]()

## Adversarial Robustness

Adversarial robustness tools defend ML models against attacks including evasion (adversarial examples), poisoning (training data manipulation), extraction (model stealing), and inference (membership/attribute inference).

**Diagram: Adversarial Robustness Toolbox Attack and Defense Taxonomy**

```mermaid
graph TB
    subgraph "ART Framework"
        ARTEstimator["ART Estimator Wrapper<br/>TensorFlow/PyTorch/Keras/Scikit-learn"]
    end
    
    subgraph "Attack Methods"
        EvasionAttacks["Evasion Attacks<br/>FGSM, PGD, C&W, DeepFool"]
        PoisonAttacks["Poisoning Attacks<br/>Label Flipping, Backdoor"]
        ExtractionAttacks["Extraction Attacks<br/>Model Stealing, Knockoff"]
        InferenceAttacks["Inference Attacks<br/>Membership, Attribute"]
    end
    
    subgraph "Defense Methods"
        AdversarialTraining["Adversarial Training<br/>PGD-AT, TRADES"]
        InputTransform["Input Transformations<br/>JPEG Compression, Quantization"]
        CertifiedDefense["Certified Defenses<br/>Randomized Smoothing"]
        DetectorDefense["Attack Detectors<br/>Feature Squeezing"]
    end
    
    ARTEstimator --> EvasionAttacks
    ARTEstimator --> PoisonAttacks
    ARTEstimator --> ExtractionAttacks
    ARTEstimator --> InferenceAttacks
    
    EvasionAttacks -.->|"Defend"| AdversarialTraining
    EvasionAttacks -.->|"Defend"| InputTransform
    EvasionAttacks -.->|"Defend"| CertifiedDefense
    EvasionAttacks -.->|"Defend"| DetectorDefense
```

**Sources**: [README.md:591-591]()

### ART (Adversarial Robustness Toolbox) Components

The ART framework provides unified interfaces for adversarial evaluation and defense across multiple ML frameworks:

**Attack Implementations**:
- **Evasion**: `art.attacks.evasion.FastGradientMethod` (FGSM), `art.attacks.evasion.ProjectedGradientDescent` (PGD), `art.attacks.evasion.CarliniL2Method`
- **Poisoning**: `art.attacks.poisoning.PoisoningAttackBackdoor`, `art.attacks.poisoning.PoisoningAttackCleanLabelBackdoor`
- **Extraction**: `art.attacks.extraction.CopycatCNN`, `art.attacks.extraction.KnockoffNets`
- **Inference**: `art.attacks.inference.MembershipInferenceBlackBox`, `art.attacks.inference.AttributeInferenceBlackBox`

**Defense Implementations**:
- **Preprocessing**: `art.defences.preprocessor.FeatureSqueezing`, `art.defences.preprocessor.JpegCompression`
- **Training**: `art.defences.trainer.AdversarialTrainer`, `art.defences.trainer.AdversarialTrainerMadryPGD`
- **Postprocessing**: `art.defences.postprocessor.GaussianNoise`, `art.defences.postprocessor.HighConfidence`

**Sources**: [README.md:591-591]()

## LLM Safety and Guardrails

Large language model safety tools provide runtime validation, red teaming frameworks, and programmable guardrails to prevent harmful outputs, prompt injection, and safety alignment failures.

**Table: LLM Safety Tool Comparison**

| Tool | Purpose | Implementation | Integration |
|------|---------|----------------|-------------|
| Guardrails | Output validation, structured generation | Python validators, Pydantic schemas | LangChain, LlamaIndex |
| NeMo Guardrails | Conversational guardrails | Colang DSL, NLI-based detection | Any LLM API |
| DeepTeam | Red teaming framework | Automated attack generation | LLM evaluation |
| CipherChat | Safety alignment evaluation | Cipher-based generalization testing | LLM benchmarking |

**Sources**: [README.md:592-599]()

**Diagram: LLM Guardrails Execution Flow**

```mermaid
graph TB
    subgraph "User Interaction"
        UserPrompt["User Input Prompt"]
    end
    
    subgraph "Input Guardrails"
        InputValidation["Input Validation<br/>Prompt Injection Detection"]
        TopicClassification["Topic Classification<br/>Off-Topic Detection"]
        ToxicityFilter["Toxicity Filtering<br/>Hate Speech Detection"]
    end
    
    subgraph "LLM Processing"
        PromptTemplate["Prompt Template Rendering"]
        LLMInference["LLM Inference Call"]
        RawOutput["Raw LLM Response"]
    end
    
    subgraph "Output Guardrails"
        StructureValidation["Structure Validation<br/>JSON/Schema Enforcement"]
        FactualityCheck["Factuality Checking<br/>Hallucination Detection"]
        SafetyValidation["Safety Validation<br/>PII Redaction, Toxicity"]
        OutputRewrite["Output Rewriting<br/>Self-Correction"]
    end
    
    UserPrompt --> InputValidation
    InputValidation -->|"Pass"| TopicClassification
    InputValidation -->|"Fail"| RejectionResponse["Generate Rejection Response"]
    
    TopicClassification -->|"Pass"| ToxicityFilter
    TopicClassification -->|"Fail"| RejectionResponse
    
    ToxicityFilter -->|"Pass"| PromptTemplate
    ToxicityFilter -->|"Fail"| RejectionResponse
    
    PromptTemplate --> LLMInference
    LLMInference --> RawOutput
    
    RawOutput --> StructureValidation
    StructureValidation -->|"Pass"| FactualityCheck
    StructureValidation -->|"Fail"| OutputRewrite
    
    FactualityCheck -->|"Pass"| SafetyValidation
    FactualityCheck -->|"Fail"| OutputRewrite
    
    SafetyValidation -->|"Pass"| FinalOutput["Deliver Response to User"]
    SafetyValidation -->|"Fail"| OutputRewrite
    
    OutputRewrite --> LLMInference
```

**Sources**: [README.md:598-599]()

### Guardrails Framework Implementation

**Guardrails**: Python framework for LLM output validation using validators and reasks. Core components:
- `guardrails.Guard` class wraps LLM calls with validation logic
- `guardrails.validators` module provides built-in validators (`ToxicLanguage`, `PIIDetector`, `RegexMatch`)
- Pydantic integration via `guardrails.from_pydantic` for structured output enforcement
- `guardrails.rail` spec defines validation rules in declarative RAIL (Reliable AI Markup Language)

Example validation flow:
1. Define guard with validators: `Guard.from_rail('output_schema.rail')`
2. Execute with LLM: `guard(llm_api, prompt=user_input)`
3. On validation failure: trigger reask or apply corrective action
4. Return validated output or error message

**NeMo Guardrails**: NVIDIA toolkit implementing programmable guardrails through Colang DSL:
- `nemoguardrails.RailsConfig` defines conversation flows and safety constraints
- `nemoguardrails.LLMRails` runtime executes guardrails against LLM interactions
- Built-in rails: `jailbreak_detection`, `output_moderation`, `fact_checking`, `hallucination_detection`
- Natural Language Inference (NLI) models detect off-topic or unsafe responses
- Integration with LangChain via `nemoguardrails.integrations.langchain.RunnableRails`

**Sources**: [README.md:598-599]()

### Red Teaming and Safety Evaluation

**DeepTeam**: Open-source LLM red teaming framework for systematic safety testing:
- Automated attack generation across multiple threat categories (jailbreaks, prompt injection, toxic content)
- `deepteam.RedTeamer` class orchestrates attack campaigns
- Evaluation metrics: attack success rate, semantic similarity to safety violations
- Integration with evaluation harnesses for continuous safety testing

**CipherChat**: Framework for evaluating safety alignment generalization:
- Tests whether safety training generalizes to cipher-encoded prompts
- `cipherhat.CipherBench` generates encoded versions of harmful requests
- Measures safety alignment robustness through encoding transformations (Caesar cipher, Base64, etc.)
- Identifies brittleness in safety fine-tuning approaches

**Sources**: [README.md:592-593]()

## Encrypted Machine Learning

Encrypted ML frameworks enable inference and training on encrypted data using cryptographic techniques like secure multi-party computation (MPC) and homomorphic encryption.

**Diagram: Encrypted Inference Architecture**

```mermaid
graph TB
    subgraph "Client Side"
        PlaintextInput["Plaintext Input Data"]
        EncryptionModule["Encryption Module<br/>Secret Sharing / HE"]
        EncryptedInput["Encrypted Input Shares"]
    end
    
    subgraph "Server Side - Encrypted Computation"
        ModelWeights["Encrypted Model Weights"]
        SecureCompute["Secure Computation Engine<br/>MPC Protocols / HE Operations"]
        EncryptedOutput["Encrypted Output"]
    end
    
    subgraph "Client Side - Decryption"
        DecryptionModule["Decryption Module<br/>Share Reconstruction"]
        PlaintextOutput["Plaintext Predictions"]
    end
    
    PlaintextInput --> EncryptionModule
    EncryptionModule --> EncryptedInput
    
    EncryptedInput --> SecureCompute
    ModelWeights --> SecureCompute
    
    SecureCompute --> EncryptedOutput
    
    EncryptedOutput --> DecryptionModule
    DecryptionModule --> PlaintextOutput
```

**Sources**: [README.md:601-603]()

### TF Encrypted and PySyft MPC

**TF Encrypted**: Framework for confidential ML on encrypted data in TensorFlow:
- Implements secure multi-party computation protocols (ABY3, SecureNN, SPDZ)
- `tfe.protocol` abstracts cryptographic protocols for seamless switching
- `tfe.keras` provides encrypted Keras API for model training and inference
- Three-server architecture: data owner, model owner, crypto provider
- Supports private predictions without exposing model weights or input data

**PySyft MPC Capabilities**: PyTorch-integrated secure computation:
- `syft.Protocol` defines MPC computation graphs
- Secret sharing via `tensor.share()` distributes data across workers
- `syft.VirtualWorker` simulates distributed computation locally
- Remote execution through `syft.TorchHook` intercepts PyTorch operations
- Supports secure aggregation in federated learning via `federated_mean()`

**Sources**: [README.md:601-603]()

## Integration Patterns

Privacy and safety tools integrate at multiple points in the ML lifecycle:

**Table: Integration Points by Tool Category**

| Tool Category | Training Integration | Serving Integration | Monitoring Integration |
|---------------|---------------------|---------------------|----------------------|
| Federated Learning | Replace centralized data loader with FL orchestrator | Standard model serving | Track per-node metrics |
| Differential Privacy | Wrap optimizer with DP variant, track privacy budget | Standard serving (privacy enforced at training) | Monitor privacy budget consumption |
| Adversarial Robustness | Adversarial training loop, robust optimization | Preprocessing defenses in serving pipeline | Attack detection metrics |
| LLM Guardrails | N/A (inference-time only) | Wrap LLM API calls with validation | Log validation failures, reask rates |
| Encrypted ML | Replace training ops with MPC equivalents | Encrypted inference pipeline | Decrypt metrics server-side |

**Sources**: [README.md:590-604]()

**Diagram: Privacy and Safety Tool Integration in MLOps Lifecycle**

```mermaid
graph LR
    subgraph "Data Collection"
        DataSources["Data Sources"]
        FedLearnOrch["Federated Learning<br/>Orchestrator"]
    end
    
    subgraph "Training"
        DPOptimizer["DP Optimizer<br/>TF Privacy"]
        AdvTraining["Adversarial Training<br/>ART"]
        EncryptedTraining["Encrypted Training<br/>TF Encrypted"]
    end
    
    subgraph "Model Validation"
        RobustnessEval["Adversarial Robustness<br/>Evaluation - ART"]
        SafetyRedTeam["LLM Safety<br/>Red Teaming - DeepTeam"]
    end
    
    subgraph "Deployment"
        GuardrailWrapper["Guardrails Wrapper<br/>NeMo Guardrails"]
        EncryptedServing["Encrypted Inference<br/>PySyft"]
    end
    
    subgraph "Monitoring"
        PrivacyBudgetTracker["Privacy Budget<br/>Tracking"]
        AttackDetection["Attack Detection<br/>Metrics"]
        SafetyMetrics["Safety Violation<br/>Metrics"]
    end
    
    DataSources --> FedLearnOrch
    FedLearnOrch --> DPOptimizer
    FedLearnOrch --> AdvTraining
    FedLearnOrch --> EncryptedTraining
    
    DPOptimizer --> RobustnessEval
    AdvTraining --> RobustnessEval
    
    DPOptimizer --> SafetyRedTeam
    
    RobustnessEval --> GuardrailWrapper
    SafetyRedTeam --> GuardrailWrapper
    
    EncryptedTraining --> EncryptedServing
    
    GuardrailWrapper --> SafetyMetrics
    DPOptimizer --> PrivacyBudgetTracker
    RobustnessEval --> AttackDetection
```

**Sources**: [README.md:590-604]()

## Tool Selection Decision Matrix

Selecting appropriate privacy and safety tools depends on threat model, regulatory requirements, and performance constraints:

**Table: Tool Selection by Use Case**

| Use Case | Primary Concern | Recommended Tools | Trade-offs |
|----------|----------------|-------------------|------------|
| Healthcare ML with HIPAA compliance | Patient data privacy | FATE/Flower + TF Privacy | Training overhead: 2-10x slowdown |
| Financial fraud detection across institutions | Inter-org data sharing | FedML + Differential Privacy | Communication overhead, delayed convergence |
| Public-facing LLM chatbot | Harmful output prevention | NeMo Guardrails + DeepTeam | Latency: +50-200ms per request |
| Model deployment to untrusted cloud | Model weight confidentiality | TF Encrypted | Inference latency: 100-1000x slowdown |
| Defending against adversarial attacks | Model robustness | ART adversarial training | Training time increase: 3-5x |
| Privacy-preserving recommendations | User privacy | PySyft + Federated Learning | Model accuracy degradation: 2-5% |

**Sources**: [README.md:590-604]()

## Performance Characteristics

Privacy and safety mechanisms introduce computational and communication overhead that must be considered for production deployment:

**Table: Typical Performance Overhead**

| Mechanism | Training Overhead | Inference Overhead | Communication Overhead | Accuracy Impact |
|-----------|-------------------|-------------------|------------------------|----------------|
| Federated Learning | 1-2x | None | 10-100x vs centralized | 1-5% degradation |
| Differential Privacy | 2-10x | None | None | 2-10% degradation |
| Adversarial Training | 3-5x | None | None | None (improves robustness) |
| LLM Guardrails | N/A | +50-500ms latency | None | Filtering reduces recall |
| MPC Inference | N/A | 100-1000x | 10-100x | None (exact computation) |
| Homomorphic Encryption | N/A | 1000-10000x | Moderate | None (exact computation) |

Note: Overhead values are approximate and depend heavily on model architecture, dataset size, and hardware configuration.

**Sources**: [README.md:590-604]()

---

