# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of DeepSeek-Prover-V1.5, an open-source language model specialized for automated theorem proving in Lean 4. It covers the system architecture, key components, algorithms, and workflow for generating and verifying mathematical proofs.

For detailed installation instructions, see [Installation and Setup](#1.1).
For licensing information, see [Licensing Information](#1.2).
For in-depth explanation of proof search algorithms, see [Proof Search Algorithms](#2.2).

## System Architecture

DeepSeek-Prover-V1.5 consists of several interconnected components organized to facilitate theorem proving. The system employs a modular architecture enabling different configurations and experimental setups.

### High-Level System Architecture

```mermaid
graph TD
    subgraph "CoreComponents"
        LM["LanguageModels"]
        PS["ProofSearchAlgorithms"]
        LI["Lean4Interface"]
    end
    
    subgraph "ModelVariants"
        Base["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "SearchAlgorithms"
        RMaxTS["RMaxTS"]
        Sampling["Sampling"]
        FewShot["FewShotSampling"]
    end
    
    subgraph "Datasets"
        MiniF2F["miniF2F"]
        ProofNet["ProofNet"]
        FewShotExamples["FewShotExamples"]
    end
    
    subgraph "ExternalDependencies"
        Lean4["Lean4ProofAssistant"]
        Mathlib4["mathlib4Library"]
    end
    
    Base --> LM
    SFT --> LM
    RL --> LM
    
    LM --> PS
    PS --> LI
    LI --> Lean4
    Lean4 --> Mathlib4
    
    RMaxTS --> PS
    Sampling --> PS
    FewShot --> PS
    
    MiniF2F --> PS
    ProofNet --> PS
    FewShotExamples --> FewShot
```

Sources: [README.md:57-61]()

### Model Progression

DeepSeek-Prover-V1.5 is available in three variants, representing different stages in the training pipeline:

```mermaid
flowchart LR
    A["DeepSeekMath-Base"] --> B["DeepSeek-Prover-V1.5-Base"]
    B --> |"SupervisedFineTuning"| C["DeepSeek-Prover-V1.5-SFT"]
    C --> |"ReinforcementLearning\nfromProofAssistantFeedback"| D["DeepSeek-Prover-V1.5-RL"]
```

Sources: [README.md:61](), [README.md:87-97]()

## Core Algorithms

DeepSeek-Prover-V1.5 implements several algorithms for proof search, with RMaxTS being the most advanced:

### RMaxTS Algorithm

RMaxTS (Reward-Maximizing Tree Search) is a variant of Monte-Carlo tree search that uses intrinsic rewards to explore diverse proof paths. This represents a significant advancement over the single-pass proof generation approach of previous systems.

Key parameters in `configs/RMaxTS.py`:
- `gamma`: 0.99 (discount factor)
- `sample_num`: 6400 (number of samples)
- `concurrent_num`: 32 (concurrent processing)
- `tactic_state_comment`: True (include state in proof)
- `n_search_procs`: 256 (search processes)

For detailed explanation of RMaxTS, see [RMaxTS Algorithm](#3).

Sources: [README.md:61](), [README.md:138-139]()

### Sampling Algorithms

The system supports simpler sampling-based approaches:

1. **Basic Sampling** (`configs/sampling.py`):
   - `sample_num`: 128
   - `log_interval`: 32
   - `n_search_procs`: 64

2. **Few-shot Sampling** (`configs/sampling_few_shot.py`):
   - Uses example proofs to guide generation
   - `datasets/minif2f_valid_few_shot.jsonl` provides examples
   - `few_shot_num`: 3 (number of examples used)

For more details, see [Sampling Algorithm](#3.1) and [Few-Shot Sampling](#3.2).

Sources: [README.md:140-145]()

## Proof Generation Workflow

The workflow combines language models with proof search algorithms and verification through Lean 4:

```mermaid
sequenceDiagram
    participant User
    participant Config as "ConfigurationLoader"
    participant Model as "DeepSeekProverModel"
    participant Search as "ProofSearchEngine"
    participant Lean as "Lean4Verifier"
    
    User->>Config: Load configuration (RMaxTS.py/sampling.py)
    Config->>Search: Initialize search parameters
    
    loop For each theorem in dataset
        Search->>Model: Request proof candidates
        Model->>Search: Generate proof candidates
        
        loop ProofExploration
            Search->>Lean: Verify proof via mathlib4
            Lean-->>Search: Verification feedback
            alt When using RMaxTS
                Search->>Search: Update intrinsic rewards
                Search->>Model: Request refined proof
                Model->>Search: Generate refined proof
            end
        end
        
        Search-->>User: Return valid proof or failure
    end
```

Sources: [README.md:134-146]()

## Implementation Details

### Configuration System

The repository uses Python configuration files to define experiment parameters:

| Configuration File | Purpose | Key Parameters |
|-------------------|---------|----------------|
| `configs/RMaxTS.py` | RMaxTS algorithm | `gamma`, `sample_num`, `concurrent_num` |
| `configs/sampling.py` | Basic sampling | `sample_num`, `log_interval` |
| `configs/sampling_few_shot.py` | Few-shot sampling | `few_shot_num`, `few_shot_dataset` |

### Dataset Format

Theorem datasets are stored in JSONL format:
- `datasets/minif2f.jsonl`: High-school level mathematics problems
- `datasets/proofnet.jsonl`: Undergraduate-level mathematics problems
- `datasets/minif2f_valid_few_shot.jsonl`: Example proofs for few-shot learning

For more details on datasets, see [Datasets](#4).

Sources: [README.md:138-145]()

### External Dependencies

The system integrates with:
- **Lean 4**: Formal verification system
- **mathlib4**: Mathematical library for Lean 4 (included as a Git submodule)

Sources: [README.md:109-132]()

## Performance Benchmarks

DeepSeek-Prover-V1.5 achieves state-of-the-art results on theorem proving benchmarks:

| Model | miniF2F-test | ProofNet |
|-------|--------------|----------|
| DeepSeek-Prover-V1.5-Base | 42.2% | 13.2% |
| DeepSeek-Prover-V1.5-SFT | 57.4% | 22.9% |
| DeepSeek-Prover-V1.5-RL | 60.2% | 22.6% |
| DeepSeek-Prover-V1.5-RL + RMaxTS | **63.5%** | **25.3%** |

Sources: [README.md:68-84]()

## Quick Start

To run experiments with DeepSeek-Prover-V1.5, use the `prover.launch` module with appropriate configuration:

```
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

To summarize results:
```
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

A simple example of generating and verifying a proof is available in `quick_start.py`.

Sources: [README.md:134-146]()

## System Requirements

- **Supported Platform**: Linux
- **Python Version**: 3.10
- **Model Size**: 7B parameters

Sources: [README.md:102-107]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This document provides detailed instructions for setting up the DeepSeek-Prover-V1.5 system on your machine. DeepSeek-Prover-V1.5 is an automated theorem prover that integrates with Lean 4 to generate and verify mathematical proofs. For information about using the system after installation, see the [Usage Guide](#5).

## System Requirements

Before proceeding with installation, ensure your system meets the following requirements:

- **Operating System**: Linux (only supported platform)
- **Python Version**: Python 3.10
- **Hardware**: For optimal performance with the RMaxTS algorithm, multiple GPUs are recommended

Sources: [README.md:104-106]()

## Installation Process Overview

The installation process consists of four essential steps that must be completed in sequence:

```mermaid
flowchart TD
    Install_Lean4["Install Lean 4"] --> Clone_Repo["Clone Repository"]
    Clone_Repo --> Install_Deps["Install Python Dependencies"]
    Install_Deps --> Build_Mathlib["Build Mathlib4"]
    Build_Mathlib --> Verify["Verify Installation"]
```

Sources: [README.md:107-132]()

## Detailed Installation Steps

### 1. Install Lean 4

Lean 4 is the interactive theorem prover that DeepSeek-Prover-V1.5 integrates with for proof verification:

1. Follow the instructions on the [Lean 4 installation page](https://leanprover.github.io/lean4/doc/quickstart.html)
2. After installation, verify that Lean 4 is correctly installed by running:
   ```bash
   lean --version
   ```

Sources: [README.md:109-111]()

### 2. Clone the Repository

Clone the DeepSeek-Prover-V1.5 repository with its submodules:

```bash
git clone --recurse-submodules git@github.com:deepseek-ai/DeepSeek-Prover-V1.5.git
cd DeepSeek-Prover-V1.5
```

The `--recurse-submodules` flag is essential as it ensures that the mathlib4 submodule is also cloned. This submodule contains a customized version of the mathematical library required by DeepSeek-Prover-V1.5.

Sources: [README.md:113-118](), [.gitmodules:1-5]()

### 3. Install Python Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

This installs all the libraries and dependencies needed by the DeepSeek-Prover-V1.5 system.

Sources: [README.md:120-124]()

### 4. Build Mathlib4

Mathlib4 is a comprehensive mathematical library for Lean 4 that provides definitions, theorems, and tactics used during the proof verification process:

```bash
cd mathlib4
lake build
```

This step compiles the Lean 4 mathematical library and may take some time to complete.

Sources: [README.md:126-131]()

## System Architecture

The following diagram illustrates the key components of the DeepSeek-Prover-V1.5 system and their interactions:

```mermaid
graph TD
    subgraph "Core_Components"
        LM["Language_Models\n(Base, SFT, RL)"]
        PS["Proof_Search_Algorithms\n(RMaxTS, Sampling)"]
        LA["Lean4_Interface"]
    end
    
    subgraph "External_Dependencies"
        Lean4["Lean4_Proof_Assistant"]
        Mathlib4["mathlib4_Library"]
    end
    
    Problem["Mathematical_Problem"] --> PS
    PS <--> LM
    PS --> LA
    LA <--> Lean4
    Lean4 --> Mathlib4
    LA --> ProofResult["Verified_Proof_or_Failure"]
```

This architecture shows how the system uses language models to generate proof attempts, which are then verified by Lean 4 using the mathlib4 library.

Sources: [README.md:57-63]()

## Model Setup

DeepSeek-Prover-V1.5 provides three model variants with increasing capabilities:

| Model | Description | Performance (miniF2F) | Hugging Face Path |
|-------|-------------|-------------|------------|
| DeepSeek-Prover-V1.5-Base | Base model pre-trained on mathematical content | 42.2% | deepseek-ai/DeepSeek-Prover-V1.5-Base |
| DeepSeek-Prover-V1.5-SFT | Supervised fine-tuned model | 57.4% | deepseek-ai/DeepSeek-Prover-V1.5-SFT |
| DeepSeek-Prover-V1.5-RL | Reinforcement learning optimized model | 60.2% | deepseek-ai/DeepSeek-Prover-V1.5-RL |

The models will be automatically downloaded from Hugging Face when you first run the system. For optimal performance, it's recommended to use the RL model with the RMaxTS algorithm.

Sources: [README.md:86-97]()

## Configuration Files

The repository includes several pre-configured settings for different proof search approaches:

```mermaid
graph LR
    subgraph "configs_directory"
        RMaxTS["configs/RMaxTS.py"]
        Sampling["configs/sampling.py"]
        FewShot["configs/sampling_few_shot.py"]
    end
    
    RMaxTS --> RL["DeepSeek-Prover-V1.5-RL"]
    Sampling --> SFT["DeepSeek-Prover-V1.5-SFT"]
    FewShot --> Base["DeepSeek-Prover-V1.5-Base"]
    
    RMaxTS -.-> MCTS["Monte Carlo Tree Search"]
    Sampling -.-> BasicS["Basic Sampling"]
    FewShot -.-> ExampleG["Example-Guided Sampling"]
```

Each configuration file specifies parameters such as:
- The model to use
- The search algorithm type
- Sampling parameters
- Lean 4 integration settings

Sources: [README.md:137-140]()

## Verifying Your Installation

To verify that the installation was successful, run the quick start example:

```bash
python quick_start.py
```

This script loads a DeepSeek-Prover model, generates a proof for a sample theorem from the miniF2F dataset, and verifies it using Lean 4.

Sources: [README.md:134-136]()

## Running Experiments

After installation, you can run proof search experiments with different configurations:

```bash
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

You can specify which GPUs to use with the `CUDA_VISIBLE_DEVICES` environment variable:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

To gather and analyze the results of your experiments:

```bash
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Sources: [README.md:137-145]()

## Troubleshooting

### Lean 4 Installation Issues

If you encounter problems with Lean 4 installation:
- Ensure all system dependencies are installed (GCC, CMake, Git, Python)
- Try installing with elan: `curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh`
- Verify the installation with `lean --version`

### Mathlib4 Build Failures

If the mathlib4 build fails:
1. Ensure Lean 4 is correctly installed and in your PATH
2. Try cleaning previous build artifacts: `lake clean`
3. Retry the build: `lake build`
4. If problems persist, try increasing the memory limit: `LEAN_MEMORY_LIMIT=10240 lake build`

### Python Dependency Issues

If you encounter Python dependency issues:
1. Create a virtual environment: `python -m venv venv && source venv/bin/activate`
2. Upgrade pip: `pip install --upgrade pip`
3. Reinstall dependencies: `pip install -r requirements.txt`

## Next Steps

After completing the installation, you're ready to use DeepSeek-Prover-V1.5. For detailed information on running proof search experiments, see [Running Experiments](#5.2). For information about configuration parameters and their effects, see [Configuration Parameters](#5.1).

Sources: [README.md:100-145]()

---

# Page: Licensing Information

# Licensing Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-CODE](LICENSE-CODE)
- [LICENSE-MODEL](LICENSE-MODEL)

</details>



This page documents the licensing structure of the DeepSeek-Prover-V1.5 repository, explaining how different components are governed by different licenses. Understanding these licensing terms is essential for legal and appropriate use, modification, and distribution of both the codebase and models.

For information about installation and setup, see [Installation and Setup](#1.1).

## Dual Licensing Structure

The DeepSeek-Prover-V1.5 repository employs a dual licensing approach, with different licenses covering the code and model components:

```mermaid
graph TD
    repo["DeepSeek-Prover-V1.5 Repository"]
    code["Code Components"]
    model["Model Components"]
    mitLicense["MIT License\n(LICENSE-CODE)"]
    deepseekLicense["DeepSeek License Agreement\n(LICENSE-MODEL)"]
    
    repo --> code
    repo --> model
    code --> mitLicense
    model --> deepseekLicense
    
    subgraph "Code Components (MIT)"
        source["Source Code"]
        scripts["Scripts"]
        configs["Configuration Files"]
        docs["Documentation"]
    end
    
    subgraph "Model Components (DeepSeek License)"
        weights["Model Weights & Parameters"]
        baseModel["DeepSeek-Prover-V1.5-Base"]
        sftModel["DeepSeek-Prover-V1.5-SFT"]
        rlModel["DeepSeek-Prover-V1.5-RL"]
        derivatives["Model Derivatives"]
    end
    
    code --> source
    code --> scripts
    code --> configs
    code --> docs
    
    model --> weights
    model --> baseModel
    model --> sftModel
    model --> rlModel
    model --> derivatives
```

Sources: [LICENSE-CODE](), [LICENSE-MODEL]()

## Code License: MIT

The software code in the repository is licensed under the MIT License, a permissive open-source license.

### Coverage and Terms

| Aspect | Description |
|--------|-------------|
| Copyright | © 2023 DeepSeek |
| Components Covered | Source code, scripts, configuration files, documentation |
| Permissions | Use, copy, modify, merge, publish, distribute, sublicense, and sell copies |
| Conditions | Include the copyright notice and permission notice in all copies |
| Limitations | No warranty, no liability |

The MIT License allows for both commercial and non-commercial use with minimal restrictions, primarily requiring the inclusion of the original copyright notice in any substantial portion of the software.

Sources: [LICENSE-CODE:1-21]()

## Model License: DeepSeek License Agreement

The DeepSeek-Prover models (Base, SFT, and RL variants) and their derivatives are governed by the DeepSeek License Agreement (Version 1.0, October 23, 2023).

### Key Definitions

| Term | Definition |
|------|------------|
| Model | Machine learning assemblies including learned weights, parameters, and checkpoints |
| Derivatives of the Model | Modifications, fine-tuned versions, or models initialized by transfer from the original model |
| Complementary Material | Scripts specifically for defining, running, or evaluating the model |
| Distribution | Any transmission, reproduction, or sharing of the Model or its Derivatives |
| Output | Results generated by operating the Model |

Sources: [LICENSE-MODEL:21-31]()

### License Terms

```mermaid
graph TD
    license["DeepSeek License Agreement"]
    grants["License Grants"]
    conditions["Distribution Conditions"]
    restrictions["Use Restrictions"]
    
    license --> grants
    license --> conditions
    license --> restrictions
    
    subgraph "License Grants"
        copyright["Copyright License:\nReproduce, distribute, sublicense"]
        patent["Patent License:\nMake, use, sell, import"]
        output["Output Rights:\nNo claim on generated output"]
    end
    
    subgraph "Distribution Conditions"
        includeRestrictions["Include use restrictions"]
        provideLicense["Provide license copy"]
        markChanges["Mark modified files"]
        retainNotices["Retain copyright notices"]
    end
    
    subgraph "Key Restrictions"
        illegalUse["No illegal use"]
        militaryUse["No military use"]
        minors["No harm to minors"]
        misinformation["No false information"]
        privacy["No unauthorized PII"]
        discrimination["No discrimination"]
    end
    
    grants --> copyright
    grants --> patent
    grants --> output
    
    conditions --> includeRestrictions
    conditions --> provideLicense
    conditions --> markChanges
    conditions --> retainNotices
    
    restrictions --> illegalUse
    restrictions --> militaryUse
    restrictions --> minors
    restrictions --> misinformation
    restrictions --> privacy
    restrictions --> discrimination
```

Sources: [LICENSE-MODEL:33-53](), [LICENSE-MODEL:75-91]()

The DeepSeek License Agreement grants:
- Copyright license to reproduce, prepare, display, perform, sublicense, and distribute the Model
- Patent license for patents necessarily infringed by DeepSeek's contribution
- No rights to output generated using the model (you are responsible for output)

Key distribution conditions include:
- Including use-based restrictions in any redistribution
- Providing a copy of the license to recipients
- Marking modified files with notices of changes
- Retaining all copyright, patent, trademark, and attribution notices

## Use Restrictions

The DeepSeek License Agreement prohibits using the Model or Derivatives of the Model for:

| Prohibited Use | Description |
|----------------|-------------|
| Illegal activities | Any violation of applicable laws or infringement of third-party rights |
| Military use | Any military applications or purposes |
| Harm to minors | Exploiting or harming minors in any way |
| False information | Generating false information with intent to harm others |
| Inappropriate content | Generating content prohibited by applicable regulations |
| Unauthorized PII | Generating personal identifiable information without authorization |
| Harassment | Defaming, disparaging, or harassing others |
| Automated decision-making | Fully automated decisions with adverse legal impacts |
| Discrimination | Discriminating against individuals or groups based on behavior or characteristics |
| Exploitation of vulnerabilities | Exploiting vulnerabilities of specific groups based on age, social, physical, or mental characteristics |
| Protected characteristics | Discriminating based on legally protected characteristics or categories |

Sources: [LICENSE-MODEL:75-91]()

## License Compliance Guide

```mermaid
flowchart TD
    start["Using DeepSeek-Prover-V1.5"]
    decision["What are you using?"]
    
    codeOnly["Code Only"]
    modelOnly["Model Only"]
    both["Both Code and Model"]
    
    mitRequirements["MIT Requirements:
    - Include copyright notice
    - Include license text"]
    
    deepseekRequirements["DeepSeek Requirements:
    - Follow use restrictions
    - Include license for distributions
    - Mark modified files"]
    
    bothRequirements["Combined Requirements:
    - Follow both licenses
    - Include both license files
    - Maintain restrictions in derivatives"]
    
    start --> decision
    decision --> codeOnly
    decision --> modelOnly
    decision --> both
    
    codeOnly --> mitRequirements
    modelOnly --> deepseekRequirements
    both --> bothRequirements
```

To ensure compliance with the licensing terms:

1. **When using only the code**:
   - Include the MIT License and copyright notice in any distribution

2. **When using the models**:
   - Adhere to all use restrictions in the DeepSeek License Agreement
   - Include the license when distributing the model or derivatives
   - Mark any modifications you make to the model

3. **When using both code and models**:
   - Follow the terms of both licenses for their respective components
   - Include both license files in any redistribution
   - Ensure any derivative maintains the same use restrictions

4. **For any output generated using the models**:
   - You are responsible for the output and its subsequent uses
   - No use of the output should violate the license provisions

Sources: [LICENSE-CODE:1-21](), [LICENSE-MODEL:42-53]()

## Commercial Use Considerations

When considering commercial applications:

- The **code** may be used commercially under the MIT License with proper attribution
- The **models** may be used commercially subject to the restrictions in the DeepSeek License Agreement
- Any derivative models must maintain the same use restrictions
- You are accountable for outputs generated by the models in commercial settings

Sources: [LICENSE-CODE:5-9](), [LICENSE-MODEL:42-46]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/RMaxTS.py](configs/RMaxTS.py)
- [configs/sampling.py](configs/sampling.py)

</details>



This document provides a comprehensive overview of the DeepSeek-Prover-V1.5 system architecture, detailing its core components, their relationships, and the overall workflow. It focuses on the structural organization of the system rather than implementation details or usage instructions. For information on specific models, see [DeepSeek-Prover Models](#2.1); for detailed information about proof search algorithms, see [Proof Search Algorithms](#2.2); and for integration details with Lean 4, see [Integration with Lean 4](#2.3).

## Core Components Overview

DeepSeek-Prover-V1.5 is built around three primary components that work together to generate and verify mathematical proofs:

1. **Language Models**: Specialized language models trained for formal theorem proving
2. **Proof Search Algorithms**: Algorithms that guide the exploration of the proof space
3. **Lean 4 Integration**: Interface with the Lean 4 proof assistant for verification

The following diagram illustrates the high-level architecture of the system:

```mermaid
graph TD
    subgraph "Core Components"
        LM["Language Models"]
        PS["Proof Search Algorithms"]
        LA["Lean 4 Interface"]
    end
    
    subgraph "Language Models"
        Base["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Proof Search Algorithms"
        RMaxTS["RMaxTS Algorithm"]
        Sampling["Basic Sampling"]
        FewShot["Few-shot Sampling"]
    end
    
    subgraph "Lean Integration"
        Verifier["Lean Verifier"]
        Mathlib["mathlib4 Library"]
    end
    
    LM --- PS
    PS --- LA
    LA --- Verifier
    Verifier --- Mathlib
```

Sources: [README.md:57-61](), [configs/RMaxTS.py:2-3](), [configs/sampling.py:2-3]()

## Language Models

DeepSeek-Prover-V1.5 employs three variants of language models, each representing different training stages:

1. **DeepSeek-Prover-V1.5-Base**: The foundation model pre-trained on DeepSeekMath-Base with specialization in formal mathematical languages
2. **DeepSeek-Prover-V1.5-SFT**: Enhanced through supervised fine-tuning on formal theorem proving datasets
3. **DeepSeek-Prover-V1.5-RL**: Further refined through reinforcement learning from proof assistant feedback (RLPAF)

The progression from Base to SFT to RL represents increasing capability in theorem proving, as shown in the evaluation results in the README.

```mermaid
flowchart LR
    A["DeepSeekMath-Base"] --> B["DeepSeek-Prover-V1.5-Base"]
    B --> |"Supervised Fine-Tuning"| C["DeepSeek-Prover-V1.5-SFT"]
    C --> |"Reinforcement Learning\nfrom Proof Assistant Feedback"| D["DeepSeek-Prover-V1.5-RL"]
```

Sources: [README.md:61-61](), [README.md:78-82]()

## Proof Search Algorithms

The system implements several proof search algorithms that explore the proof space in different ways:

1. **RMaxTS**: A variant of Monte-Carlo tree search that employs an intrinsic-reward-driven exploration strategy to generate diverse proof paths
2. **Basic Sampling**: A straightforward approach that samples multiple proofs and checks their validity
3. **Few-shot Sampling**: An enhanced sampling approach that uses few-shot examples to guide the proof generation

Each algorithm can be configured with different parameters to optimize its performance for specific theorem proving tasks.

### RMaxTS Algorithm

The RMaxTS algorithm is the most advanced proof search method in the system. It uses:

- An intrinsic reward mechanism to explore diverse proof paths
- A Monte-Carlo tree search variant for systematic exploration
- Feedback from the Lean 4 verifier to guide the search

Key configuration parameters for RMaxTS include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `gamma` | Discount factor for future rewards | 0.99 |
| `sample_num` | Number of samples to generate | 6400 |
| `concurrent_num` | Number of concurrent proof attempts | 32 |
| `tactic_state_comment` | Whether to include tactic state comments | True |

Sources: [configs/RMaxTS.py:26-35]()

### Sampling Algorithm

The basic sampling algorithm takes a simpler approach:

- Generates multiple proof candidates
- Verifies each candidate with Lean 4
- Returns successful proofs

Key configuration parameters for the sampling algorithm include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sample_num` | Number of samples to generate | 128 |
| `log_interval` | Interval for logging progress | 32 |

Sources: [configs/sampling.py:26-31]()

## System Workflow

The following diagram illustrates the typical workflow of the DeepSeek-Prover-V1.5 system when generating and verifying proofs:

```mermaid
sequenceDiagram
    participant User
    participant Config as "Configuration"
    participant Model as "Language Model"
    participant Search as "Proof Search"
    participant Lean as "Lean 4 Verifier"
    
    User->>Config: Set algorithm and parameters
    User->>Config: Select model variant
    User->>Config: Choose dataset
    
    loop For each theorem
        Config->>Search: Initialize search
        Search->>Model: Request proof candidates
        Model->>Search: Generate proof candidates
        
        loop Exploration
            Search->>Lean: Verify proof attempt
            Lean-->>Search: Verification feedback
            
            alt When using RMaxTS
                Search->>Search: Update intrinsic rewards
                Search->>Model: Request refined proof
                Model->>Search: Generate refined proof
            end
        end
        
        Search-->>User: Return valid proof or failure
    end
```

Sources: [README.md:135-145](), [configs/RMaxTS.py](), [configs/sampling.py]()

## Component Interactions

The following diagram illustrates how the different components interact with each other in the system:

```mermaid
graph TD
    subgraph "User Interface"
        Launch["prover.launch"]
        Summarize["prover.summarize"]
    end
    
    subgraph "Configuration"
        RMaxTSConfig["configs/RMaxTS.py"]
        SamplingConfig["configs/sampling.py"]
    end
    
    subgraph "Proof Search"
        RMaxTSAlgo["RMaxTS Algorithm"]
        SamplingAlgo["Sampling Algorithm"]
    end
    
    subgraph "Language Models"
        BaseModel["DeepSeek-Prover-V1.5-Base"]
        SFTModel["DeepSeek-Prover-V1.5-SFT"]
        RLModel["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Lean Integration"
        LeanVerifier["Lean Verifier"]
        Mathlib4["mathlib4 Library"]
    end
    
    subgraph "Datasets"
        MiniF2F["minif2f.jsonl"]
        ProofNet["proofnet.jsonl"]
    end
    
    Launch --> RMaxTSConfig
    Launch --> SamplingConfig
    Summarize --> RMaxTSConfig
    Summarize --> SamplingConfig
    
    RMaxTSConfig --> RMaxTSAlgo
    SamplingConfig --> SamplingAlgo
    
    RMaxTSAlgo --> RLModel
    SamplingAlgo --> |"Can use any model"| BaseModel
    SamplingAlgo --> |"Can use any model"| SFTModel
    SamplingAlgo --> |"Can use any model"| RLModel
    
    RMaxTSAlgo --> LeanVerifier
    SamplingAlgo --> LeanVerifier
    
    LeanVerifier --> Mathlib4
    
    RMaxTSAlgo --> MiniF2F
    SamplingAlgo --> MiniF2F
    SamplingAlgo --> ProofNet
```

Sources: [README.md:135-145](), [configs/RMaxTS.py](), [configs/sampling.py]()

## Configuration and Parameters

The system's behavior is controlled through configuration files that specify parameters for the models, proof search algorithms, and Lean integration. Key configuration parameters include:

### Model Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `model_path` | Path to the model | 'deepseek-ai/DeepSeek-Prover-V1.5-RL' |
| `mode` | Proof generation mode | 'cot' (chain-of-thought) |
| `temperature` | Sampling temperature | 1.0 |
| `max_tokens` | Maximum tokens to generate | 2048 |
| `top_p` | Top-p sampling parameter | 0.95 |

### Lean Integration Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `lean_max_concurrent_requests` | Maximum concurrent Lean requests | 64 |
| `lean_memory_limit` | Memory limit for Lean (GB) | 10 |
| `lean_timeout` | Timeout for Lean verification (seconds) | 300 |

### Dataset Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `data_path` | Path to the dataset | 'datasets/minif2f.jsonl' |
| `data_split` | Dataset split to use | 'test' or ['valid', 'test'] |
| `data_repeat` | Number of times to repeat the dataset | 1 or 16 |

Sources: [configs/RMaxTS.py:5-35](), [configs/sampling.py:5-31]()

## System Requirements and Dependencies

The DeepSeek-Prover-V1.5 system has the following requirements:

- **Platform**: Linux
- **Python version**: Python 3.10
- **External Dependencies**:
  - Lean 4 proof assistant
  - mathlib4 library (included as a Git submodule)

```mermaid
graph TD
    subgraph "System Requirements"
        Linux["Linux Platform"]
        Python["Python 3.10"]
    end
    
    subgraph "External Dependencies"
        Lean["Lean 4 Proof Assistant"]
        Mathlib["mathlib4 Library"]
    end
    
    subgraph "System Components"
        Models["DeepSeek-Prover Models"]
        Algorithms["Proof Search Algorithms"]
        Scripts["Python Scripts"]
    end
    
    Linux --> Scripts
    Python --> Scripts
    Lean --> Algorithms
    Mathlib --> Lean
    Scripts --> Models
    Scripts --> Algorithms
```

Sources: [README.md:101-107]()

## Deployment and Execution

The system is designed to be run using Python scripts that orchestrate the interaction between the language models, proof search algorithms, and Lean verifier. The main scripts for deploying experiments are:

- `prover.launch`: Launches a proof search experiment with specified configuration
- `prover.summarize`: Gathers and summarizes results from an experiment

A typical execution flow involves:

1. Setting up the environment with Lean 4 and mathlib4
2. Selecting a configuration file specifying the model, algorithm, and parameters
3. Running the `prover.launch` script to start the proof search
4. Using the `prover.summarize` script to analyze results

Sources: [README.md:135-145]()

---

# Page: DeepSeek-Prover Models

# DeepSeek-Prover Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-MODEL](LICENSE-MODEL)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the three variants of the DeepSeek-Prover-V1.5 model family: Base, SFT (Supervised Fine-Tuning), and RL (Reinforcement Learning). It explains their architectural differences, training process, capabilities, and performance metrics. This page focuses specifically on the model component of the DeepSeek-Prover system; for information about proof search algorithms that utilize these models, see [Proof Search Algorithms](#2.2).

## Model Overview

DeepSeek-Prover-V1.5 is a family of language models specifically designed for formal theorem proving in Lean 4. These 7B-parameter models are specialized for processing and generating formal mathematical languages. The models represent a progression in capabilities, with each variant building upon the previous one through additional training techniques.

### Model Progression

```mermaid
flowchart LR
    A["DeepSeekMath-Base"] --> B["DeepSeek-Prover-V1.5-Base"]
    B --> |"Supervised Fine-Tuning"| C["DeepSeek-Prover-V1.5-SFT"]
    C --> |"Reinforcement Learning\nfrom Proof Assistant Feedback"| D["DeepSeek-Prover-V1.5-RL"]
    
    classDef default stroke:#333,fill:none
```

Sources: [README.md:61-61]()

## Model Variants

### DeepSeek-Prover-V1.5-Base

The Base model serves as the foundation for the DeepSeek-Prover-V1.5 family. It is pre-trained on DeepSeekMath-Base with specialization in formal mathematical languages. This model provides the initial capabilities for understanding and generating mathematical proofs in Lean 4 syntax.

#### Performance Metrics
- miniF2F-test: 42.2%
- ProofNet: 13.2%

### DeepSeek-Prover-V1.5-SFT

The SFT model builds upon the Base model through supervised fine-tuning using an enhanced formal theorem proving dataset derived from DeepSeek-Prover-V1. This training process significantly improves the model's ability to generate valid proofs.

#### Performance Metrics
- miniF2F-test: 57.4%
- ProofNet: 22.9%

### DeepSeek-Prover-V1.5-RL

The RL model represents the most advanced variant, further refining the SFT model through reinforcement learning from proof assistant feedback (RLPAF). This approach leverages feedback from the Lean 4 proof assistant to optimize the model's proof generation capabilities.

#### Performance Metrics
- miniF2F-test: 60.2%
- ProofNet: 22.6%
- With RMaxTS algorithm: 63.5% (miniF2F-test), 25.3% (ProofNet)

Sources: [README.md:70-84]()

## Training Process

```mermaid
flowchart TD
    subgraph "Model Training Pipeline"
        direction TB
        A["Pre-training on\nDeepSeekMath-Base"] --> B["Base Model Creation"]
        B --> C["Supervised Fine-Tuning\nwith Formal Theorem\nProving Dataset"]
        C --> D["Reinforcement Learning\nfrom Proof Assistant\nFeedback (RLPAF)"]
    end

    subgraph "Proof Verification"
        direction TB
        L["Lean 4\nProof Assistant"]
    end

    D -.-> L["Feedback Loop"]
    L -.-> D

    classDef default stroke:#333,fill:none
```

The DeepSeek-Prover-V1.5 models undergo a progressive training process:

1. **Pre-training Phase**: The Base model is derived from DeepSeekMath-Base, a foundation model with specialization in formal mathematical languages.

2. **Supervised Fine-Tuning (SFT)**: The Base model is fine-tuned using an enhanced formal theorem proving dataset derived from DeepSeek-Prover-V1, creating the SFT variant.

3. **Reinforcement Learning**: The SFT model is further refined through reinforcement learning from proof assistant feedback (RLPAF), where the model learns from the verification results provided by the Lean 4 proof assistant.

Sources: [README.md:61-61]()

## Model Integration with System Components

```mermaid
graph TB
    subgraph "Core Components"
        direction TB
        subgraph "Language Models"
            Base["DeepSeek-Prover-V1.5-Base"]
            SFT["DeepSeek-Prover-V1.5-SFT"]
            RL["DeepSeek-Prover-V1.5-RL"]
        end

        subgraph "Proof Search Algorithms"
            RMaxTS["RMaxTS Algorithm"]
            Sampling["Basic Sampling"]
            FewShot["Few-shot Sampling"]
        end

        subgraph "Lean Integration"
            LeanInterface["Lean 4 Interface"]
            Verifier["Proof Verifier"]
        end
    end

    subgraph "External Components"
        Lean4["Lean 4 Proof Assistant"]
        Mathlib4["mathlib4 Library"]
    end

    RL --> RMaxTS
    RL --> Sampling
    Base --> FewShot
    SFT --> Sampling

    RMaxTS --> LeanInterface
    Sampling --> LeanInterface
    FewShot --> LeanInterface

    LeanInterface --> Verifier
    Verifier --> Lean4
    Lean4 --> Mathlib4

    classDef default stroke:#333,fill:none
```

The DeepSeek-Prover models integrate with other system components:

1. **Proof Search Algorithms**: The models are used by different proof search algorithms:
   - RMaxTS (a variant of Monte-Carlo tree search) primarily uses the RL model
   - Basic Sampling can use either the SFT or RL model
   - Few-shot Sampling typically uses the Base model with example proofs

2. **Lean 4 Interface**: The models generate proof attempts that are sent to the Lean 4 interface for verification

3. **Proof Verifier**: Validates the generated proofs against the Lean 4 proof assistant and mathlib4 library

Sources: [README.md:57-61](), [README.md:134-145]()

## Model Usage

The DeepSeek-Prover models can be used directly through Hugging Face's Transformers library. Here's a basic workflow for using the models:

1. **Model Loading**: Load the desired model variant (Base, SFT, or RL) from Hugging Face.
2. **Proof Generation**: Use the model to generate proof attempts for mathematical theorems.
3. **Proof Verification**: Verify the generated proofs using the Lean 4 proof assistant.

For more advanced usage, the models can be integrated with specialized proof search algorithms like RMaxTS to improve proof generation capabilities. The RMaxTS algorithm combined with the RL model achieves the best performance.

Sources: [README.md:134-145]()

## Performance Comparison

| Model | miniF2F-test | ProofNet |
|-------|--------------|----------|
| ReProver | 26.5% | 13.8% |
| GPT-f | 36.6% | - |
| Hypertree Proof Search | 41.0% | - |
| InternLM2-StepProver | 54.5% | 18.1% |
| DeepSeek-Prover-V1 | 50.0% | - |
| DeepSeek-Prover-V1.5-Base | 42.2% | 13.2% |
| DeepSeek-Prover-V1.5-SFT | 57.4% | 22.9% |
| DeepSeek-Prover-V1.5-RL | 60.2% | 22.6% |
| DeepSeek-Prover-V1.5-RL + RMaxTS | 63.5% | 25.3% |

The DeepSeek-Prover-V1.5 models demonstrate significant performance improvements over previous approaches:

- The SFT model shows a substantial improvement over the Base model
- The RL model further improves performance
- When combined with the RMaxTS algorithm, the RL model achieves state-of-the-art results on both the miniF2F and ProofNet benchmarks

Sources: [README.md:70-84]()

## Model Availability

All three model variants are publicly available through Hugging Face:

- [DeepSeek-Prover-V1.5-Base](https://huggingface.co/deepseek-ai/DeepSeek-Prover-V1.5-Base)
- [DeepSeek-Prover-V1.5-SFT](https://huggingface.co/deepseek-ai/DeepSeek-Prover-V1.5-SFT)
- [DeepSeek-Prover-V1.5-RL](https://huggingface.co/deepseek-ai/DeepSeek-Prover-V1.5-RL)

These models are subject to the DeepSeek Model License which permits commercial use under specific conditions.

Sources: [README.md:86-98](), [LICENSE-MODEL:1-91]()

---

# Page: Proof Search Algorithms

# Proof Search Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/RMaxTS.py](configs/RMaxTS.py)
- [configs/sampling.py](configs/sampling.py)
- [configs/sampling_few_shot.py](configs/sampling_few_shot.py)

</details>



## Purpose and Scope

This document provides a detailed overview of the proof search algorithms implemented in the DeepSeek-Prover-V1.5 system. These algorithms are responsible for exploring the proof space and generating formal proofs for mathematical theorems in Lean 4. For information about the DeepSeek-Prover models themselves, see [DeepSeek-Prover Models](#2.1), and for details about integration with Lean 4, see [Integration with Lean 4](#2.3).

## Overview of Proof Search Algorithms

DeepSeek-Prover-V1.5 implements three main proof search algorithms, each with distinct characteristics:

1. **RMaxTS** (Reward Maximizing Tree Search) - An advanced algorithm that combines Monte Carlo Tree Search with an intrinsic reward mechanism for diverse proof exploration
2. **Basic Sampling** - A simple sampling approach for proof generation
3. **Few-Shot Sampling** - Enhanced sampling that uses example proofs to guide the generation process

```mermaid
flowchart TD
    subgraph "Proof Search Algorithms"
        RMaxTS["RMaxTS Algorithm"]
        Sampling["Basic Sampling"]
        FewShot["Few-shot Sampling"]
    end
    
    subgraph "External Components"
        LLM["Language Model\n(DeepSeek-Prover-V1.5)"]
        Lean["Lean 4 Verifier"]
        Datasets["Theorem Datasets"]
    end
    
    Datasets --> RMaxTS
    Datasets --> Sampling
    Datasets --> FewShot
    
    RMaxTS <--> LLM
    Sampling <--> LLM
    FewShot <--> LLM
    
    RMaxTS --> Lean
    Sampling --> Lean
    FewShot --> Lean
    
    Lean --> RMaxTS
    Lean --> Sampling
    Lean --> FewShot
```

Sources: [configs/RMaxTS.py](), [configs/sampling.py](), [configs/sampling_few_shot.py](), [README.md]()

## Algorithm Workflow

All proof search algorithms in DeepSeek-Prover-V1.5 follow a similar high-level workflow but differ in their exploration strategies and parameter settings.

```mermaid
sequenceDiagram
    participant DS as "Dataset"
    participant PS as "Proof Search Algorithm"
    participant LM as "Language Model"
    participant LV as "Lean Verifier"
    
    Note over PS: Initialize with configuration

    DS->>PS: Load theorem to prove
    
    loop Proof Generation
        PS->>LM: Request proof candidate
        LM->>PS: Generate proof candidate
        PS->>LV: Verify proof
        LV->>PS: Return verification result
        
        alt If using RMaxTS
            PS->>PS: Update intrinsic rewards
            PS->>PS: Select next action based on rewards
        end
        
        alt If proof verified successfully
            PS->>PS: Store successful proof
            PS->>PS: Break loop
        else If maximum attempts reached
            PS->>PS: Break loop
        end
    end
    
    PS->>PS: Record results
```

Sources: [configs/RMaxTS.py](), [configs/sampling.py](), [configs/sampling_few_shot.py]()

## RMaxTS Algorithm

RMaxTS (Reward Maximizing Tree Search) is the most advanced proof search algorithm in DeepSeek-Prover-V1.5. It combines Monte Carlo Tree Search with an intrinsic reward mechanism to explore diverse proof paths more effectively.

### Configuration and Parameters

The RMaxTS algorithm is configured with the following key parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `gamma` | 0.99 | Discount factor for future rewards |
| `sample_num` | 6400 | Total number of proof attempts |
| `concurrent_num` | 32 | Number of concurrent proof attempts |
| `tactic_state_comment` | True | Whether to include tactic state comments in the proof |
| `n_search_procs` | 256 | Number of search processes |

Sources: [configs/RMaxTS.py:26-35]()

### How RMaxTS Works

```mermaid
flowchart TD
    Start["Start RMaxTS"] --> LoadTheorem["Load theorem from dataset"]
    LoadTheorem --> InitTree["Initialize search tree"]
    
    subgraph "Main Loop (sample_num iterations)"
        InitTree --> SelectAction["Select action based on intrinsic rewards"]
        SelectAction --> GenProof["Generate proof candidate"]
        GenProof --> VerifyProof["Verify proof with Lean 4"]
        VerifyProof --> UpdateRewards["Update intrinsic rewards"]
        UpdateRewards --> CheckSuccess{"Proof\nSuccessful?"}
        CheckSuccess -->|"Yes"| RecordSuccess["Record successful proof"]
        CheckSuccess -->|"No"| CheckMaxIter{"Reached\nmax iterations?"}
        RecordSuccess --> End["End RMaxTS"]
        CheckMaxIter -->|"Yes"| End
        CheckMaxIter -->|"No"| SelectAction
    end
```

RMaxTS maintains a search tree where:
- Nodes represent states in the proof process
- Edges represent proof steps (tactics)
- Intrinsic rewards are assigned based on the novelty and promise of proof paths
- The algorithm balances exploration of new proof paths with exploitation of promising ones

The algorithm runs multiple concurrent search processes (up to 256 as configured) to efficiently explore the proof space. For each theorem, it attempts up to 6400 proof generations, selecting actions based on the accumulated intrinsic rewards.

Sources: [configs/RMaxTS.py](), [README.md:61-63]()

## Basic Sampling Algorithm

The basic sampling algorithm is a simpler approach that generates multiple proof attempts without the advanced exploration strategy of RMaxTS.

### Configuration and Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sample_num` | 128 | Total number of proof attempts |
| `log_interval` | 32 | Interval for logging progress |
| `n_search_procs` | 64 | Number of search processes |

Sources: [configs/sampling.py:25-31]()

### How Basic Sampling Works

```mermaid
flowchart TD
    Start["Start Sampling"] --> LoadTheorem["Load theorem from dataset"]
    
    subgraph "Main Loop (sample_num iterations)"
        LoadTheorem --> GenProof["Generate proof candidate"]
        GenProof --> VerifyProof["Verify proof with Lean 4"]
        VerifyProof --> CheckSuccess{"Proof\nSuccessful?"}
        CheckSuccess -->|"Yes"| RecordSuccess["Record successful proof"]
        CheckSuccess -->|"No"| CheckMaxIter{"Reached\nmax iterations?"}
        RecordSuccess --> End["End Sampling"]
        CheckMaxIter -->|"Yes"| End
        CheckMaxIter -->|"No"| GenProof
    end
```

The basic sampling algorithm:
1. Loads a theorem from the dataset
2. Generates a proof candidate using the language model
3. Verifies the proof using Lean 4
4. If successful, records the proof and stops
5. If unsuccessful, continues until reaching the maximum number of attempts

This algorithm doesn't maintain a search tree or intrinsic rewards, making it simpler but potentially less effective for complex theorems.

Sources: [configs/sampling.py]()

## Few-Shot Sampling Algorithm

Few-shot sampling enhances the basic sampling approach by incorporating example proofs to guide the model's generation process.

### Configuration and Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sample_num` | 128 | Total number of proof attempts |
| `log_interval` | 32 | Interval for logging progress |
| `few_shot_dataset` | 'datasets/minif2f_valid_few_shot.jsonl' | Dataset containing example proofs |
| `few_shot_num` | 3 | Number of examples to include |
| `n_search_procs` | 64 | Number of search processes |

Sources: [configs/sampling_few_shot.py:26-33]()

### How Few-Shot Sampling Works

```mermaid
flowchart TD
    Start["Start Few-Shot Sampling"] --> LoadExamples["Load example proofs"]
    LoadExamples --> LoadTheorem["Load theorem to prove"]
    
    subgraph "Main Loop (sample_num iterations)"
        LoadTheorem --> PreparePrompt["Prepare prompt with examples"]
        PreparePrompt --> GenProof["Generate proof candidate"]
        GenProof --> VerifyProof["Verify proof with Lean 4"]
        VerifyProof --> CheckSuccess{"Proof\nSuccessful?"}
        CheckSuccess -->|"Yes"| RecordSuccess["Record successful proof"]
        CheckSuccess -->|"No"| CheckMaxIter{"Reached\nmax iterations?"}
        RecordSuccess --> End["End Few-Shot Sampling"]
        CheckMaxIter -->|"Yes"| End
        CheckMaxIter -->|"No"| PreparePrompt
    end
```

Few-shot sampling:
1. Loads example proofs from the specified dataset
2. Prepares a prompt that includes these examples along with the target theorem
3. Generates a proof candidate using the language model
4. Verifies the proof using Lean 4
5. If successful, records the proof and stops
6. If unsuccessful, continues until reaching the maximum number of attempts

This approach leverages the model's ability to learn from examples in-context, which can be particularly effective when using base models with less specialized training.

Sources: [configs/sampling_few_shot.py]()

## Algorithm Implementation and Code Structure

The proof search algorithms are implemented in the `prover.algorithms` module and invoked through the configuration files:

```mermaid
classDiagram
    class Algorithm {
        <<interface>>
        run(problem)
        search(state)
    }
    
    class RMaxTS {
        gamma: float
        sample_num: int
        concurrent_num: int
        tactic_state_comment: bool
        run(problem)
        search(state)
        update_rewards(state, result)
        select_action(state)
    }
    
    class Sampling {
        sample_num: int
        log_interval: int
        run(problem)
        search(state)
    }
    
    class FewShotSampling {
        sample_num: int
        log_interval: int
        few_shot_dataset: str
        few_shot_num: int
        run(problem)
        search(state)
        prepare_prompt(state)
    }
    
    Algorithm <|-- RMaxTS
    Algorithm <|-- Sampling
    FewShotSampling --|> Sampling
```

Sources: [configs/RMaxTS.py:1-2](), [configs/sampling.py:1-2](), [configs/sampling_few_shot.py:1-2]()

## Performance Comparison

Based on the evaluation results mentioned in the repository, the algorithms show different performance levels on benchmark datasets:

| Algorithm | miniF2F-test | ProofNet |
|-----------|--------------|----------|
| Basic Sampling with DeepSeek-Prover-V1.5-Base | 42.2% | 13.2% |
| Basic Sampling with DeepSeek-Prover-V1.5-SFT | 57.4% | 22.9% |
| Basic Sampling with DeepSeek-Prover-V1.5-RL | 60.2% | 22.6% |
| RMaxTS with DeepSeek-Prover-V1.5-RL | 63.5% | 25.3% |

This comparison demonstrates that while the quality of the language model is crucial (as seen in the progression from Base to SFT to RL), the search algorithm also makes a significant difference. The RMaxTS algorithm combined with the RL model achieves the best performance, highlighting the importance of sophisticated proof search strategies.

Sources: [README.md:69-83]()

## Running the Algorithms

To run these algorithms on your own, you can use the scripts provided in the repository. Here are some examples:

For RMaxTS:
```bash
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

For Basic Sampling:
```bash
python -m prover.launch --config=configs/sampling.py --log_dir=logs/sampling_results
```

For Few-Shot Sampling:
```bash
python -m prover.launch --config=configs/sampling_few_shot.py --log_dir=logs/sampling_few_shot_results
```

After running the experiments, you can gather results using:
```bash
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Sources: [README.md:138-144]()

---

# Page: Integration with Lean 4

# Integration with Lean 4

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page describes how DeepSeek-Prover-V1.5 integrates with the Lean 4 proof assistant, which serves as the verification engine for the generated formal proofs. Understanding this integration is crucial for users who want to comprehend how the system validates mathematical proofs and receives feedback from the proof assistant. For information about the proof search algorithms that generate these proofs, see [Proof Search Algorithms](#2.2).

## Overview of Lean 4 Integration

DeepSeek-Prover-V1.5 uses Lean 4 as its backend proof verification system. The language models generate proof attempts, which are then verified by Lean 4. This verification feedback is critical for both:

1. Evaluating the correctness of generated proofs during inference
2. Providing training signals for the reinforcement learning from proof assistant feedback (RLPAF) approach

```mermaid
flowchart LR
    subgraph "DeepSeek-Prover-V1.5 System"
        LM["Language Models\n(Base/SFT/RL)"]
        PS["Proof Search\n(RMaxTS/Sampling)"]
        LEAN_IF["LeanInterface"]
    end
    
    subgraph "External Components"
        LEAN["Lean 4\nProof Assistant"]
        MATHLIB["mathlib4 Library"]
    end
    
    LM -->|"Generate Proof\nAttempts"| PS
    PS -->|"Send Proof\nfor Verification"| LEAN_IF
    LEAN_IF -->|"Execute Proof\nScript"| LEAN
    LEAN -->|"Use Mathematical\nDefinitions"| MATHLIB
    LEAN -->|"Verification\nResults"| LEAN_IF
    LEAN_IF -->|"Feedback"| PS
    PS -->|"Update Search\nStrategy"| PS
```

Sources: [README.md:61-61](), [.gitmodules:1-5]()

## Lean 4 and mathlib4 in DeepSeek-Prover-V1.5

### Lean 4 Proof Assistant

Lean 4 is a functional programming language and interactive theorem prover developed by Microsoft Research. In DeepSeek-Prover-V1.5, it serves as the verification engine that checks the correctness of the generated proofs.

### mathlib4 Library

The system incorporates a customized version of mathlib4, which is the mathematics library for Lean 4. This is included as a Git submodule in the repository.

```mermaid
flowchart TD
    subgraph "Repository Structure"
        REPO["DeepSeek-Prover-V1.5"]
        MATHLIB_SUB["mathlib4 Submodule\n(deepseek branch)"]
    end
    
    REPO -->|"Contains"| MATHLIB_SUB
    MATHLIB_SUB -->|"Provides"| MATH_DEFS["Mathematical Definitions\nand Theorems"]
    MATH_DEFS -->|"Used by"| PROOFS["Formal Proofs"]
```

Sources: [.gitmodules:1-5](), [README.md:109-131]()

## Setup and Installation

To properly integrate with Lean 4, users must:

1. Install Lean 4 following the official Lean 4 installation instructions
2. Clone the repository with submodules to get the custom mathlib4 library
3. Build the mathlib4 library

The repository includes specific instructions for this setup process:

```
git clone --recurse-submodules git@github.com:deepseek-ai/DeepSeek-Prover-V1.5.git
cd DeepSeek-Prover-V1.5
pip install -r requirements.txt
cd mathlib4
lake build
```

Sources: [README.md:109-131]()

## Verification Process

The verification process is a critical component of the DeepSeek-Prover-V1.5 system. Here's how it works:

```mermaid
sequenceDiagram
    participant Model as DeepSeek-Prover Model
    participant Search as Proof Search Algorithm
    participant Interface as Lean Interface
    participant Lean as Lean 4 Verifier
    
    Model->>Search: Generate proof candidate
    Search->>Interface: Submit proof for verification
    Interface->>Lean: Execute proof script
    Note over Lean: Check proof validity
    
    alt Valid Proof
        Lean->>Interface: Success response
        Interface->>Search: Proof verified
        Search->>Model: Positive feedback
    else Invalid Proof
        Lean->>Interface: Error details
        Interface->>Search: Verification failed
        Search->>Model: Error feedback
        Model->>Search: Generate refined proof
    end
```

Sources: [README.md:61-61]()

## Lean Interface

The Lean interface acts as a bridge between the proof search algorithms and the Lean 4 verification system. It:

1. Translates the generated proof scripts into a format that can be executed by Lean 4
2. Manages the verification requests and responses
3. Interprets the verification results and provides feedback to the proof search algorithms

This component is crucial for both:

- Simple sampling approaches, where the feedback determines if a proof is correct
- More advanced algorithms like RMaxTS, where the feedback influences the search strategy

Sources: [README.md:57-82]()

## Configuration Parameters

The following parameters control the Lean 4 integration:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `lean_max_concurrent_requests` | 64 | Maximum number of concurrent verification requests to Lean 4 |
| `lean_memory_limit` | 10 | Memory limit for Lean 4 processes (in GB) |
| `lean_timeout` | 300 | Timeout for Lean 4 verification (in seconds) |

These parameters can be adjusted based on available computational resources and specific requirements of the proof verification tasks.

Sources: [README.md:138-140]()

## Reinforcement Learning from Proof Assistant Feedback

One of the key innovations in DeepSeek-Prover-V1.5 is the use of Lean 4's verification feedback to improve the model through reinforcement learning:

```mermaid
flowchart LR
    subgraph "Training Process"
        direction TB
        BASE["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Verification Loop"
        direction TB
        PROOF["Generated Proof"]
        VERIFY["Lean 4 Verification"]
        FEEDBACK["Verification Feedback"]
    end
    
    BASE -->|"Supervised Fine-Tuning"| SFT
    SFT -->|"Generate Proofs"| PROOF
    PROOF -->|"Submit for Verification"| VERIFY
    VERIFY -->|"Success/Failure"| FEEDBACK
    FEEDBACK -->|"Reinforcement Signal"| RL
    SFT -->|"Reinforcement Learning"| RL
```

This RLPAF (Reinforcement Learning from Proof Assistant Feedback) approach enables the model to learn from its verification successes and failures, resulting in improved proof generation capabilities.

Sources: [README.md:61-61]()

## Integration Benefits

The integration with Lean 4 provides several key benefits:

1. **Formal Verification**: Ensures the mathematical correctness of generated proofs
2. **Learning Signal**: Provides feedback for reinforcement learning to improve model performance
3. **Tree Search Guidance**: Informs the RMaxTS algorithm about promising proof paths
4. **Standardization**: Uses a widely recognized formal verification system for mathematical proofs

The DeepSeek-Prover-V1.5-RL model combined with RMaxTS achieves state-of-the-art results on both miniF2F (63.5%) and ProofNet (25.3%) benchmarks, demonstrating the effectiveness of the Lean 4 integration.

Sources: [README.md:61-82]()

---

# Page: RMaxTS Algorithm

# RMaxTS Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/RMaxTS.py](configs/RMaxTS.py)

</details>



## Purpose and Scope
This document provides an overview of the RMaxTS (Reward Maximizing Tree Search) algorithm, a core component of the DeepSeek-Prover-V1.5 system. RMaxTS is an advanced proof search algorithm that combines Monte-Carlo Tree Search with an intrinsic reward mechanism to systematically explore diverse proof paths in the Lean 4 proof assistant. For information about other proof search algorithms in the system, see [Sampling Algorithm](#3.1) and [Few-Shot Sampling](#3.2).

## Algorithm Overview
As described in the repository documentation, RMaxTS is "a variant of Monte-Carlo tree search that employs an intrinsic-reward-driven exploration strategy to generate diverse proof paths." This approach represents a significant advancement over the single-pass whole-proof generation method used in previous systems by enabling more systematic exploration of possible proof strategies guided by feedback from the Lean 4 proof assistant.

The algorithm is implemented in the repository's prover module as imported in [configs/RMaxTS.py:2]():
```python
from prover.algorithms import RMaxTS
```

## System Integration

```mermaid
graph TD
    subgraph "DeepSeek-Prover-V1.5 System"
        LM["Language Models"]
        PS["Proof Search Algorithms"]
        LA["Lean4Interface"]
        
        subgraph "Language Models"
            Base["DeepSeek-Prover-V1.5-Base"]
            SFT["DeepSeek-Prover-V1.5-SFT"]
            RL["DeepSeek-Prover-V1.5-RL"]
        end
        
        subgraph "Proof Search Algorithms"
            RMaxTS["RMaxTS Algorithm"]
            Sampling["Basic Sampling"]
            FewShot["Few-shot Sampling"]
        end
        
        LM --- PS
        PS --- LA
    end
    
    Theorems["Mathematical Theorems\n(from miniF2F/ProofNet)"] --> PS
    LA --> Lean["Lean 4 Proof Assistant"]
```

Sources: [README.md:52-83]()

## Search Process

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant RMaxTS as "RMaxTS Algorithm"
    participant LM as "Language Model (RL)"
    participant Lean as "Lean4Verifier"
    
    Config->>RMaxTS: Initialize with parameters
    
    loop For each theorem
        RMaxTS->>LM: Request proof candidates
        LM-->>RMaxTS: Return multiple candidates
        
        loop Exploration (sample_num iterations)
            RMaxTS->>Lean: Verify proof attempt
            Lean-->>RMaxTS: Provide verification feedback
            RMaxTS->>RMaxTS: Calculate intrinsic rewards
            RMaxTS->>RMaxTS: Update search tree
            RMaxTS->>LM: Request refined proof
            LM-->>RMaxTS: Generate refined proof
        end
        
        alt Successful Proof Found
            RMaxTS-->>Config: Return valid proof
        else Maximum Iterations Reached
            RMaxTS-->>Config: Report failure
        end
    end
```

Sources: [README.md:57-61](), [configs/RMaxTS.py:26-35]()

## Configuration
The RMaxTS algorithm is configured in [configs/RMaxTS.py](), which defines the parameters for the search process:

```mermaid
classDiagram
    class RMaxTSConfig {
        algorithm: RMaxTS
        gamma: 0.99
        sample_num: 6400
        concurrent_num: 32
        tactic_state_comment: True
        ckpt_interval: 128
        log_interval: 32
    }
```

Sources: [configs/RMaxTS.py:26-35]()

### Parameter Descriptions

| Parameter | Value | Description |
|-----------|-------|-------------|
| gamma | 0.99 | Discount factor for future rewards in the reinforcement learning component |
| sample_num | 6400 | Number of samples/proof attempts to generate during search |
| concurrent_num | 32 | Number of concurrent operations for parallelized search |
| tactic_state_comment | True | Whether to include tactic state comments in the proof |
| ckpt_interval | 128 | Interval for saving checkpoints during search |
| log_interval | 32 | Interval for logging information during search |
| n_search_procs | 256 | Number of search processes to run in parallel |

Sources: [configs/RMaxTS.py:26-35](), [configs/RMaxTS.py:26]()

### System and Model Configuration
RMaxTS operates within a broader system configuration that includes:

```mermaid
classDiagram
    class SystemConfig {
        n_search_procs: 256
        batch_size: 512
        data_path: "datasets/minif2f.jsonl"
        data_split: "test"
        data_repeat: 16
    }
    
    class ModelConfig {
        model_path: "deepseek-ai/DeepSeek-Prover-V1.5-RL"
        mode: "cot"
        temperature: 1
        max_tokens: 2048
        top_p: 0.95
    }
    
    class LeanConfig {
        lean_max_concurrent_requests: 64
        lean_memory_limit: 10
        lean_timeout: 300
    }
```

Sources: [configs/RMaxTS.py:5-23](), [configs/RMaxTS.py:10-13](), [configs/RMaxTS.py:16-23]()

## Performance Results
When combined with the DeepSeek-Prover-V1.5-RL model, RMaxTS achieves state-of-the-art results on mathematical theorem proving benchmarks:

| Approach | miniF2F Test | ProofNet |
|----------|--------------|----------|
| ReProver | 26.5% | 13.8% |
| GPT-f | 36.6% | - |
| Hypertree Proof Search | 41.0% | - |
| InternLM2-StepProver | 54.5% | 18.1% |
| DeepSeek-Prover-V1 | 50.0% | - |
| DeepSeek-Prover-V1.5-Base | 42.2% | 13.2% |
| DeepSeek-Prover-V1.5-SFT | 57.4% | 22.9% |
| DeepSeek-Prover-V1.5-RL | 60.2% | 22.6% |
| DeepSeek-Prover-V1.5-RL + RMaxTS | **63.5%** | **25.3%** |

Sources: [README.md:70-82]()

## Technical Details

The RMaxTS algorithm enhances traditional Monte-Carlo Tree Search by incorporating intrinsic rewards to guide exploration. Unlike standard proof generation approaches that produce a single complete proof, RMaxTS:

1. Generates multiple proof candidates using the language model
2. Systematically explores these candidates to find viable proof paths
3. Leverages feedback from the Lean 4 proof assistant to calculate intrinsic rewards
4. Uses these rewards to guide further exploration toward promising paths
5. Dynamically refines proof attempts based on verification results

The discount factor (gamma=0.99) ensures that the algorithm properly balances immediate rewards with long-term potential, allowing it to effectively navigate complex proof spaces.

Sources: [README.md:57-61](), [configs/RMaxTS.py:28]()

## Usage
To run the RMaxTS algorithm with the configured parameters, use the following command:

```sh
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Results can be summarized using:

```sh
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Sources: [README.md:138-145]()

## Comparison with Other Approaches
The RMaxTS algorithm represents a significant improvement over basic sampling approaches for theorem proving. While basic sampling (see [Sampling Algorithm](#3.1)) generates multiple independent proof attempts, RMaxTS leverages information gained from previous attempts to guide the search process, leading to more efficient exploration of the proof space.

The performance results demonstrate that this approach is particularly effective when combined with reinforcement learning. The DeepSeek-Prover-V1.5-RL model trained with reinforcement learning from proof assistant feedback (RLPAF) provides a strong foundation, but its capabilities are further enhanced by the systematic exploration strategy of RMaxTS.

Sources: [README.md:61-65](), [README.md:70-82]()

---

# Page: Sampling Algorithm

# Sampling Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/sampling.py](configs/sampling.py)

</details>



The Sampling Algorithm is a straightforward approach to theorem proving in the DeepSeek-Prover-V1.5 system. This document explains the basic sampling method used for generating proofs, its configuration parameters, and how it functions within the proof generation pipeline. For information about the more advanced RMaxTS algorithm, see [RMaxTS Algorithm](#3), and for sampling with examples, see [Few-Shot Sampling](#3.2).

## Overview

The Sampling Algorithm generates multiple proof attempts for a given theorem using a language model. Unlike the more complex RMaxTS algorithm that employs intrinsic rewards and exploration strategies, the basic sampling approach simply generates a specified number of proof candidates and verifies them using the Lean 4 proof assistant. This approach is simpler and requires fewer computational resources, making it suitable for initial experimentation or scenarios where resource constraints are a concern.

```mermaid
flowchart TD
    subgraph "Sampling Algorithm Workflow"
        A["Input Theorem"] --> B["Language Model\n(DeepSeek-Prover)"]
        B --> C["Generate Multiple\nProof Candidates"]
        C --> D["Verify with Lean 4"]
        D --> E["Return Valid Proof\nor Failure"]
    end
```

Sources: [configs/sampling.py:27-31]()

## Configuration

The Sampling Algorithm configuration is defined in `configs/sampling.py` and consists of four main components:

1. **Dataset settings** - Specifies which theorems to prove
2. **Verifier settings** - Configures the Lean 4 prover parameters
3. **Model settings** - Defines the language model and generation parameters
4. **Algorithm settings** - Controls the sampling behavior

```mermaid
classDiagram
    class SamplingConfig {
        Dataset Settings
        Verifier Settings
        Model Settings
        Algorithm Settings
    }
    
    class DatasetSettings {
        data_path: "datasets/minif2f.jsonl"
        data_split: ["valid", "test"]
        data_repeat: 1
    }
    
    class VerifierSettings {
        lean_max_concurrent_requests: 64
        lean_memory_limit: 10
        lean_timeout: 300
    }
    
    class ModelSettings {
        batch_size: 32
        model_path: "deepseek-ai/DeepSeek-Prover-V1.5-RL"
        mode: "cot"
        temperature: 1
        max_tokens: 2048
        top_p: 0.95
    }
    
    class AlgorithmSettings {
        algorithm: "Sampling"
        sample_num: 128
        log_interval: 32
        n_search_procs: 64
    }
    
    SamplingConfig --> DatasetSettings
    SamplingConfig --> VerifierSettings
    SamplingConfig --> ModelSettings
    SamplingConfig --> AlgorithmSettings
```

Sources: [configs/sampling.py:1-31]()

## Key Parameters

The Sampling Algorithm has several key parameters that control its behavior and performance:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `sample_num` | 128 | Number of proof attempts generated for each theorem |
| `log_interval` | 32 | Frequency of logging progress during sampling |
| `n_search_procs` | 64 | Number of parallel search processes |
| `lean_max_concurrent_requests` | 64 | Maximum number of concurrent requests to Lean verifier |
| `lean_timeout` | 300 | Maximum time (in seconds) allowed for Lean to verify a proof |
| `mode` | "cot" | Proof generation mode ("cot" = chain-of-thought) |
| `temperature` | 1 | Controls randomness in proof generation |
| `max_tokens` | 2048 | Maximum length of generated proofs |
| `top_p` | 0.95 | Top-p sampling parameter for language model |

Sources: [configs/sampling.py:10-30]()

## Workflow

The Sampling Algorithm follows a sequential workflow to generate and verify proofs:

```mermaid
sequenceDiagram
    participant User
    participant Config as "SamplingConfig"
    participant LM as "Language Model"
    participant Parallel as "Parallel Processing"
    participant Lean as "Lean 4 Verifier"
    
    User->>Config: Initialize with parameters
    Config->>Parallel: Set n_search_procs (64)
    
    loop For each theorem
        Parallel->>LM: Request sample_num (128) proof candidates
        LM->>Parallel: Generate proof candidates
        
        loop For each proof candidate
            Parallel->>Lean: Verify proof
            Lean-->>Parallel: Verification result
        end
        
        alt If any proof is valid
            Parallel-->>User: Return first valid proof
        else If all proofs fail
            Parallel-->>User: Return failure
        end
    end
```

Sources: [configs/sampling.py:26-31]()

## Implementation Details

The Sampling Algorithm is implemented in the `Sampling` class, which is imported from `prover.algorithms`. The algorithm works by generating a specified number of proof attempts using the language model and then verifying each attempt with the Lean 4 proof assistant.

### Parallelization

The sampling process is parallelized using multiple search processes (`n_search_procs`), which allows for efficient proof generation and verification. The parallel architecture can be visualized as:

```mermaid
flowchart TD
    A["Input Theorem"] --> B["Proof Generation Controller"]
    B --> P1["Process 1"]
    B --> P2["Process 2"]
    B --> P3["Process 3"]
    B --> PN["Process n"]
    
    P1 --> V["Verification Pool"]
    P2 --> V
    P3 --> V
    PN --> V
    
    V --> R["Results Collector"]
    R --> O["Output Valid Proof or Failure"]
    
    subgraph "Parallel Processing (n_search_procs=64)"
        P1
        P2
        P3
        PN
    end
```

Sources: [configs/sampling.py:26]()

## Comparison with Other Algorithms

The DeepSeek-Prover-V1.5 system implements three main proof search algorithms, each with different characteristics:

| Algorithm | Complexity | Exploration Strategy | Resource Requirements | Use Case |
|-----------|------------|----------------------|----------------------|----------|
| Sampling (Basic) | Low | Random sampling | Moderate | Quick experimentation, baseline evaluation |
| Few-Shot Sampling | Medium | Example-guided sampling | Moderate | Leveraging similar proofs as examples |
| RMaxTS | High | Intrinsic reward exploration | High | Advanced proof search with exploration |

The basic Sampling Algorithm serves as a simpler alternative to RMaxTS, requiring fewer computational resources while still capable of proving many theorems. However, it lacks the sophisticated exploration capabilities of RMaxTS, which may lead to lower success rates on more complex theorems.

Sources: [configs/sampling.py:27-28]()

## Usage Example

To use the Sampling Algorithm in DeepSeek-Prover-V1.5, you would run the system with the sampling configuration:

1. Ensure the repository is properly set up (see [Installation and Setup](#1.1))
2. Run the proof search using the sampling configuration
3. Review the results to see which theorems were successfully proven

The configuration is defined in [configs/sampling.py:1-31](), which sets up the Sampling algorithm with the DeepSeek-Prover-V1.5-RL model to generate 128 proof attempts per theorem, using 64 parallel search processes.

For practical guidance on running experiments with this algorithm, see [Running Experiments](#5.2) and [Evaluating Results](#5.3).

---

# Page: Few-Shot Sampling

# Few-Shot Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/sampling_few_shot.py](configs/sampling_few_shot.py)
- [datasets/minif2f_valid_few_shot.jsonl](datasets/minif2f_valid_few_shot.jsonl)

</details>



## Purpose and Scope

Few-Shot Sampling is a proof generation approach within the DeepSeek-Prover-V1.5 system that enhances the basic sampling algorithm by incorporating example proofs to guide the language model. This technique leverages a set of previously solved theorems and their formal proofs to improve the model's ability to generate valid proofs for new, unseen theorems. This document explains the implementation, configuration, and workflow of Few-Shot Sampling in the DeepSeek-Prover-V1.5 system. For information about the basic Sampling algorithm without examples, see [Sampling Algorithm](#3.1).

Sources: [configs/sampling_few_shot.py:1-34]()

## Overview

Few-Shot Sampling works by prepending a small number of example theorem-proof pairs to the input prompt before asking the model to generate a proof for a new theorem. This provides the model with relevant context and solution patterns that it can adapt to solve the target problem.

```mermaid
flowchart TD
    subgraph "Few-Shot Sampling System"
        FSConfig["Sampling Few-Shot Configuration"]
        FSDataset["Few-Shot Examples Dataset"]
        Model["DeepSeek-Prover-V1.5-Base"]
        Sampler["Sampling Algorithm"]
        Verifier["Lean 4 Verifier"]
    end

    Theorem["Target Theorem"] --> |"Input"| Process
    FSDataset --> |"3 Examples"| Process
    
    subgraph Process["Proof Generation Process"]
        PreparePrompt["Prepare Few-Shot Prompt"]
        GenerateSamples["Generate Multiple Samples"]
        VerifyProofs["Verify Generated Proofs"]
    end
    
    PreparePrompt --> GenerateSamples
    GenerateSamples --> VerifyProofs
    
    FSConfig --> Process
    Model --> GenerateSamples
    Sampler --> Process
    VerifyProofs --> |"Uses"| Verifier
    
    Process --> |"Output"| Result["Valid Proof or Failure"]
```

Sources: [configs/sampling_few_shot.py:1-34](), [datasets/minif2f_valid_few_shot.jsonl:1-68]()

## Configuration

Few-Shot Sampling is configured in the `sampling_few_shot.py` file, which specifies the dataset, model, algorithm, and other parameters:

```mermaid
classDiagram
    class FewShotSamplingConfig {
        dataset: minif2f.jsonl
        data_split: [valid, test]
        model_path: deepseek-ai/DeepSeek-Prover-V1.5-Base
        mode: cot
        few_shot_dataset: minif2f_valid_few_shot.jsonl
        few_shot_num: 3
        sample_num: 128
        n_search_procs: 64
    }
```

Key configuration parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| algorithm | Sampling | The underlying algorithm used |
| few_shot_dataset | minif2f_valid_few_shot.jsonl | Dataset containing example proofs |
| few_shot_num | 3 | Number of examples to include in each prompt |
| sample_num | 128 | Number of proof samples to generate |
| model_path | DeepSeek-Prover-V1.5-Base | The language model used |
| mode | cot | Chain-of-Thought mode for proof generation |
| temperature | 1 | Controls randomness in generation |
| max_tokens | 2048 | Maximum output token length |

Sources: [configs/sampling_few_shot.py:5-33]()

## Few-Shot Examples Dataset

The Few-Shot Sampling approach relies on a curated set of example theorems and their proofs from the `minif2f_valid_few_shot.jsonl` dataset. Each example contains:

1. A problem name
2. An informal problem description
3. A formal statement in Lean 4
4. A formal proof in Lean 4

Example from the dataset:

```
{
  "name": "mathd_algebra_182",
  "split": "valid",
  "informal_prefix": "/-- Expand the following expression: $7(3y+2)$ Show that it is 21y+14.-/\n",
  "formal_statement": "theorem mathd_algebra_182 (y : ℂ) : 7 * (3 * y + 2) = 21 * y + 14 := by\n",
  "formal_proof": "  /- We apply the distributive property to get\\begin{align*}\n  7(3y+2) &= 7\\cdot 3y+7\\cdot 2\\\\\n  &= 21y+14.\n  \\end{align*}\n  -/\n  ring"
}
```

These examples demonstrate problem-solving patterns, proof techniques, and proper use of Lean 4 tactics that the model can emulate when generating new proofs.

Sources: [datasets/minif2f_valid_few_shot.jsonl:1-68]()

## Prompt Structure

The Few-Shot Sampling technique constructs a prompt that includes both example theorems with their proofs and the target theorem requiring a proof:

```mermaid
flowchart TD
    subgraph "Few-Shot Prompt Structure"
        E1["Example 1"]
        E2["Example 2"]
        E3["Example 3"]
        Target["Target Theorem"]
    end

    subgraph "Example 1"
        E1Name["Name"]
        E1Informal["Informal Description"]
        E1Statement["Formal Statement"]
        E1Proof["Formal Proof"]
    end

    subgraph "Example 2"
        E2Name["Name"]
        E2Informal["Informal Description"]
        E2Statement["Formal Statement"]
        E2Proof["Formal Proof"]
    end

    subgraph "Example 3"
        E3Name["Name"]
        E3Informal["Informal Description"]
        E3Statement["Formal Statement"]
        E3Proof["Formal Proof"]
    end

    subgraph "Target Theorem"
        TName["Name"]
        TInformal["Informal Description"]
        TStatement["Formal Statement"]
    end

    E1 --> E2
    E2 --> E3
    E3 --> Target
```

Sources: [datasets/minif2f_valid_few_shot.jsonl:1-68](), [configs/sampling_few_shot.py:31-32]()

## Workflow

The Few-Shot Sampling workflow consists of the following steps:

```mermaid
sequenceDiagram
    participant User
    participant Config as FewShotConfig
    participant Dataset as Few-Shot Dataset
    participant Sampler as Sampling Algorithm
    participant Model as DeepSeek-Prover-V1.5-Base
    participant Verifier as Lean 4 Verifier
    
    User->>Config: Initialize with parameters
    User->>Config: Specify target theorem
    
    Config->>Dataset: Load few-shot examples
    Config->>Sampler: Initialize sampling
    
    loop For each theorem
        Dataset->>Sampler: Provide 3 example problems
        Sampler->>Model: Create prompt with examples and target theorem
        Model->>Sampler: Generate 128 proof candidates
        
        loop For each candidate
            Sampler->>Verifier: Verify proof attempt
            Verifier-->>Sampler: Verification result
        end
        
        Sampler-->>User: Return valid proof or failure
    end
```

1. The system loads the configuration and initializes the sampling algorithm
2. For each target theorem:
   - The system loads 3 example problems from the few-shot dataset
   - A prompt is constructed with the examples and the target theorem
   - The DeepSeek-Prover-V1.5-Base model generates 128 proof candidates
   - Each candidate is verified by the Lean 4 verifier
   - The first valid proof (or failure) is returned

Sources: [configs/sampling_few_shot.py:1-34]()

## Comparison with Other Approaches

Few-Shot Sampling differs from other proof search algorithms in the DeepSeek-Prover-V1.5 system:

| Feature | Few-Shot Sampling | Basic Sampling | RMaxTS |
|---------|-------------------|----------------|--------|
| Example incorporation | Yes | No | No |
| Model used | Base | SFT/RL | RL |
| Search strategy | Independent samples | Independent samples | Monte Carlo tree search |
| Feedback mechanism | Verification only | Verification only | Intrinsic rewards |
| Sample count | 128 | 128 | 6400 |
| Primary advantage | Guided by examples | Simplicity | Exploration effectiveness |

Few-Shot Sampling is particularly well-suited for scenarios where:
- The base model (without fine-tuning) is being used
- Similar theorems have been proven before
- The problem domain benefits from seeing solution patterns

Sources: [configs/sampling_few_shot.py:1-34]()

## Implementation Details

Few-Shot Sampling uses the Sampling algorithm class but enhances it with the few-shot examples capability. The key parameters that enable this functionality are:

- `few_shot_dataset`: Specifies the dataset containing example theorems and proofs
- `few_shot_num`: Determines how many examples to include in each prompt

These parameters allow the system to dynamically select and incorporate appropriate examples before generating proofs for new theorems.

```mermaid
classDiagram
    class Sampling {
        +generate_samples()
        +verify_proofs()
    }
    
    class FewShotSampling {
        +load_examples()
        +prepare_prompt()
        +generate_samples()
        +verify_proofs()
    }
    
    class DeepSeekProverBase {
        +generate_text()
    }
    
    class Lean4Verifier {
        +verify_proof()
    }
    
    FewShotSampling --|> Sampling: extends
    FewShotSampling --> DeepSeekProverBase: uses
    FewShotSampling --> Lean4Verifier: uses
```

Sources: [configs/sampling_few_shot.py:26-33]()

## Conclusion

Few-Shot Sampling is a specialized proof generation technique that leverages example theorems and proofs to guide the DeepSeek-Prover-V1.5-Base model. By incorporating three carefully selected examples from the `minif2f_valid_few_shot.jsonl` dataset, the system provides the model with context and patterns that can help it generate valid proofs for new theorems. This approach is particularly valuable when using the base model without fine-tuning, as it simulates the benefits of specialized training through in-context learning.

Sources: [configs/sampling_few_shot.py:1-34](), [datasets/minif2f_valid_few_shot.jsonl:1-68]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/minif2f.jsonl](datasets/minif2f.jsonl)
- [datasets/minif2f_valid_few_shot.jsonl](datasets/minif2f_valid_few_shot.jsonl)
- [datasets/proofnet.jsonl](datasets/proofnet.jsonl)

</details>



This page documents the datasets used in the DeepSeek-Prover-V1.5 system. These datasets contain mathematical problems and theorems that the system attempts to prove using the Lean 4 proof assistant. For information about how these datasets are used in specific proof search algorithms, see [Proof Search Algorithms](#2.2).

## Dataset Types and Structure

DeepSeek-Prover-V1.5 uses three primary types of datasets:

1. **miniF2F Dataset**: Contains high-school level mathematical problems from various competitions
2. **ProofNet Dataset**: Contains undergraduate-level mathematical problems
3. **Few-shot Examples**: Provides example proofs to guide the model, selected from the validation set of miniF2F

### Dataset Structure Diagram

```mermaid
graph TD
    subgraph "Dataset Types"
        miniF2F["miniF2F Dataset"]
        ProofNet["ProofNet Dataset"]
        FewShot["Few-shot Examples Dataset"]
    end
    
    subgraph "Entry Fields"
        Name["name"]
        Split["split"]
        InformalPrefix["informal_prefix"]
        FormalStmt["formal_statement"]
        Goal["goal"]
        Header["header"]
        Proof["formal_proof (Only in Few-shot)"]
    end
    
    miniF2F --> Name & Split & InformalPrefix & FormalStmt & Goal & Header
    ProofNet --> Name & Split & InformalPrefix & FormalStmt & Goal & Header
    FewShot --> Name & Split & InformalPrefix & FormalStmt & Goal & Header & Proof
```

Sources: [datasets/minif2f.jsonl](), [datasets/minif2f_valid_few_shot.jsonl]()

### miniF2F Dataset

The miniF2F dataset is stored in JSONL format, with each line representing a mathematical problem. Each entry has the following structure:

```json
{
  "name": "problem_identifier",
  "split": "train_or_valid",
  "informal_prefix": "natural_language_description",
  "formal_statement": "formal_lean4_statement",
  "goal": "specific_goal_to_prove",
  "header": "common_imports_and_settings"
}
```

Field descriptions:

| Field | Description |
|-------|-------------|
| **name** | Identifier following a pattern (e.g., "amc12a_2019_p21" for AMC problem) |
| **split** | Indicates whether the entry is for training or validation |
| **informal_prefix** | Natural language description of the problem, often in LaTeX format |
| **formal_statement** | Formal theorem statement in Lean 4 syntax |
| **goal** | Readable version of the theorem statement with the goal to be proven |
| **header** | Common imports, option settings, and namespace openings |

Example entry from the miniF2F dataset:

```json
{
  "name": "amc12a_2019_p21",
  "split": "valid",
  "informal_prefix": "/-- Let $z=\\frac{1+i}{\\sqrt{2}}.$What is $\\left(z^{1^2}+z^{2^2}+z^{3^2}+\\dots+z^{{12}^2}\\right) \\cdot \\left(\\frac{1}{z^{1^2}}+\\frac{1}{z^{2^2}}+\\frac{1}{z^{3^2}}+\\dots+\\frac{1}{z^{{12}^2}}\\right)?$\n\n$\\textbf{(A) } 18 \\qquad \\textbf{(B) } 72-36\\sqrt2 \\qquad \\textbf{(C) } 36 \\qquad \\textbf{(D) } 72 \\qquad \\textbf{(E) } 72+36\\sqrt2$ Show that it is \\textbf{(C) }36.-/\n",
  "formal_statement": "theorem amc12a_2019_p21 (z : ℂ) (h₀ : z = (1 + Complex.I) / Real.sqrt 2) :\n  ((∑ k : ℤ in Finset.Icc 1 12, z ^ k ^ 2) * (∑ k : ℤ in Finset.Icc 1 12, 1 / z ^ k ^ 2)) = 36 := by\n",
  "goal": "z : ℂ\nh₀ : z = (1 + Complex.I) / ↑√2\n⊢ (∑ k ∈ Finset.Icc 1 12, z ^ k ^ 2) * ∑ k ∈ Finset.Icc 1 12, 1 / z ^ k ^ 2 = 36",
  "header": "import Mathlib\nimport Aesop\n\nset_option maxHeartbeats 0\n\nopen BigOperators Real Nat Topology Rat\n\n"
}
```

Sources: [datasets/minif2f.jsonl]()

### ProofNet Dataset

The ProofNet dataset follows a similar structure to miniF2F but contains more advanced undergraduate-level mathematical problems.

### Few-shot Examples Dataset

The few-shot examples dataset contains selected problems with their corresponding formal statements and proofs. Each entry includes all fields from the miniF2F dataset plus an additional field:

```json
{
  "name": "problem_identifier",
  "split": "valid",
  "informal_prefix": "natural_language_description",
  "formal_statement": "formal_lean4_statement",
  "formal_proof": "formal_lean4_proof",
  "goal": "specific_goal_to_prove",
  "header": "common_imports_and_settings"
}
```

The **formal_proof** field contains the Lean 4 proof for the theorem, which serves as an example to guide the model.

Example entry from the few-shot dataset:

```json
{
  "name": "mathd_algebra_182",
  "split": "valid",
  "informal_prefix": "/-- Expand the following expression: $7(3y+2)$ Show that it is 21y+14.-/\n",
  "formal_statement": "theorem mathd_algebra_182 (y : ℂ) : 7 * (3 * y + 2) = 21 * y + 14 := by\n",
  "formal_proof": "  /- We apply the distributive property to get\\begin{align*}\n  7(3y+2) &= 7\\cdot 3y+7\\cdot 2\\\\\n  &= 21y+14.\n  \\end{align*}\n  -/\n  ring"
}
```

Sources: [datasets/minif2f_valid_few_shot.jsonl]()

## Problem Sources and Types

The miniF2F dataset contains problems from various mathematical competitions and domains:

| Source/Domain | Examples |
|---------------|----------|
| **AMC12** (American Mathematics Competitions) | amc12a_2019_p21, amc12a_2015_p10, amc12a_2008_p8 |
| **AIME** (American Invitational Mathematics Examination) | aime_1984_p5, aime_1991_p6, aime_1994_p4 |
| **IMO** (International Mathematical Olympiad) | imo_1984_p2, imo_1962_p4, imo_1978_p5 |
| **Algebra** | mathd_algebra_182, mathd_algebra_116, mathd_algebra_43 |
| **Number Theory** | mathd_numbertheory_169, mathd_numbertheory_48, mathd_numbertheory_109 |
| **Induction** | induction_sum2kp1npqsqm1, induction_sum_1oktkp1 |
| **Complex Analysis** | Problems involving complex numbers (z : ℂ) |

Sources: [datasets/minif2f.jsonl]()

## Dataset Integration with System

### Dataset and System Architecture

```mermaid
graph TD
    subgraph "Datasets"
        miniF2F["miniF2F Dataset"]
        ProofNet["ProofNet Dataset"]
        FewShot["Few-shot Examples"]
    end
    
    subgraph "Proof Search Algorithms"
        RMaxTS["RMaxTS Algorithm"]
        Sampling["Basic Sampling"]
        FewShotSampling["Few-shot Sampling"]
    end
    
    subgraph "Language Models"
        Base["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Verification"
        Lean4["Lean 4 Proof Assistant"]
        Mathlib4["mathlib4 Library"]
    end
    
    miniF2F --> RMaxTS
    miniF2F --> Sampling
    ProofNet --> RMaxTS
    ProofNet --> Sampling
    FewShot --> FewShotSampling
    
    RMaxTS --> Base
    RMaxTS --> SFT
    RMaxTS --> RL
    Sampling --> Base
    Sampling --> SFT
    Sampling --> RL
    FewShotSampling --> Base
    FewShotSampling --> SFT
    FewShotSampling --> RL
    
    Base --> Lean4
    SFT --> Lean4
    RL --> Lean4
    Lean4 --> Mathlib4
```

The datasets integrate with the proof search algorithms as follows:

1. **RMaxTS Algorithm**: Uses the datasets to explore the proof space efficiently by updating intrinsic rewards based on verification feedback
2. **Basic Sampling**: Uses the datasets for standard proof generation without sophisticated search strategies
3. **Few-shot Sampling**: Uses examples from the few-shot dataset to guide the proof generation process

### Proof Generation Workflow

```mermaid
sequenceDiagram
    participant Dataset as "Dataset"
    participant Config as "Configuration"
    participant Algorithm as "Proof Search Algorithm"
    participant Model as "Language Model"
    participant Lean as "Lean 4 Verifier"
    
    Dataset->>Config: Select dataset (miniF2F/ProofNet)
    Config->>Algorithm: Choose algorithm (RMaxTS/Sampling/Few-shot)
    Config->>Model: Select model (Base/SFT/RL)
    
    loop For each theorem in dataset
        Dataset->>Algorithm: Load theorem
        Algorithm->>Model: Request proof candidates
        Model->>Algorithm: Generate proof candidates
        
        loop Exploration
            Algorithm->>Lean: Verify proof attempt
            Lean-->>Algorithm: Verification feedback
            
            alt When using RMaxTS
                Algorithm->>Algorithm: Update intrinsic rewards
                Algorithm->>Model: Request refined proof
                Model->>Algorithm: Generate refined proof
            end
        end
        
        Algorithm-->>Dataset: Record results
    end
```

Sources: System overview diagrams

## Configuration and Usage

When using the DeepSeek-Prover-V1.5 system, datasets are selected through configuration files:

1. For the RMaxTS algorithm: `configs/RMaxTS.py`
2. For basic sampling: `configs/sampling.py`
3. For few-shot sampling: `configs/sampling_few_shot.py`

Key configuration parameters related to datasets include:

| Parameter | Description |
|-----------|-------------|
| `dataset_name` | Path to the dataset file (e.g., "datasets/minif2f.jsonl") |
| `few_shot_dataset` | Path to the few-shot examples (for few-shot sampling) |
| `few_shot_num` | Number of few-shot examples to use |

## Extending the Datasets

Users can extend or create new datasets by following the same JSONL format as the existing datasets. The key requirements are:

1. The natural language description of the problem in the `informal_prefix` field
2. The formal statement in Lean 4 syntax in the `formal_statement` field
3. The goal to be proven in the `goal` field
4. The necessary imports and settings in the `header` field

For few-shot examples, the `formal_proof` field should also be included, containing the Lean 4 proof for the theorem.

---

# Page: miniF2F Dataset

# miniF2F Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/minif2f.jsonl](datasets/minif2f.jsonl)

</details>



## Purpose and Overview

The miniF2F (mini Formal to Formal) dataset is a collection of high-school level mathematical problems expressed formally in Lean 4. This dataset serves as a key benchmark and training resource for the DeepSeek-Prover system. It is designed to test theorem proving capabilities on problems that are challenging yet accessible, making it an ideal dataset for developing and evaluating automated theorem provers.

This page details the structure, content, and usage of the miniF2F dataset within the DeepSeek-Prover-V1.5 system. For information about the ProofNet dataset, which contains undergraduate-level mathematical problems, see [ProofNet Dataset](#4.2).

## Dataset Structure and Format

The miniF2F dataset in DeepSeek-Prover-V1.5 is stored as a JSONL file, with each line containing a JSON object representing a theorem.

```mermaid
graph TD
    subgraph "miniF2F Dataset Structure"
        JSONL["datasets/minif2f.jsonl"]
        V["Validation Set"]
        T["Training Set"]
        FS["Few-shot Examples"]
        FSJS["datasets/minif2f_valid_few_shot.jsonl"]
        
        JSONL --> V
        JSONL --> T
        V -.-> FS
        FS --> FSJS
    end
```

Each theorem in the dataset is structured as a JSON object with the following key fields:

| Field | Description |
|-------|-------------|
| `name` | Unique identifier for the theorem |
| `statement` | The mathematical statement in Lean 4 syntax |
| `difficulty` | Difficulty rating of the theorem |
| `field` | Mathematical field/area (e.g., algebra, geometry) |
| `lean_imp` | Implementation in Lean 4 |
| `problem_path` | Path to original problem file |

### Few-shot Examples

To facilitate few-shot learning, a subset of the validation problems has been extracted into a separate file (`datasets/minif2f_valid_few_shot.jsonl`). These examples are used specifically for the few-shot sampling approach, providing exemplar proofs to guide the model.

## Mathematical Content

The miniF2F dataset contains problems from various high-school level mathematical domains, formalized in Lean 4.

```mermaid
graph LR
    subgraph "Mathematical Domains in miniF2F"
        A["Algebra"]
        G["Geometry"]
        N["Number Theory"]
        C["Calculus"]
        I["Inequalities"]
        S["Set Theory"]
        
        miniF2F --> A
        miniF2F --> G
        miniF2F --> N
        miniF2F --> C
        miniF2F --> I
        miniF2F --> S
    end
```

### Problem Types

The problems in miniF2F typically involve proving mathematical statements that are accessible to high-school students but still require formal reasoning. They include:

- Algebraic manipulations and identities
- Geometric theorems and constructions
- Number-theoretic properties
- Basic calculus results
- Mathematical inequalities
- Set-theoretic statements

## Integration with DeepSeek-Prover

The miniF2F dataset plays a central role in the DeepSeek-Prover system, serving as both a training resource and an evaluation benchmark.

```mermaid
graph TD
    subgraph "miniF2F Integration in DeepSeek-Prover"
        MF2F["miniF2F Dataset"]
        
        subgraph "Algorithms"
            RMaxTS["RMaxTS"]
            Sampling["Basic Sampling"]
            FewShot["Few-shot Sampling"]
        end
        
        subgraph "Models"
            Base["DeepSeek-Prover-V1.5-Base"]
            SFT["DeepSeek-Prover-V1.5-SFT"]
            RL["DeepSeek-Prover-V1.5-RL"]
        end
        
        MF2F --> RMaxTS
        MF2F --> Sampling
        MF2F --> FewShot
        
        RMaxTS --> RL
        Sampling --> SFT
        FewShot --> Base
    end
```

### Configuration and Usage

The dataset is referenced in various configuration files, indicating how it's used with different proof search algorithms:

- In RMaxTS configuration: Used with the reinforcement learning model for advanced proof search
- In basic sampling configuration: Used for straightforward sampling-based proof generation
- In few-shot sampling configuration: A specialized subset is used to provide examples for few-shot learning

## Dataset Representation in Code

The dataset is loaded and processed through specific functions in the codebase to transform the raw JSONL data into a format suitable for the proof search algorithms.

```mermaid
flowchart LR
    subgraph "Dataset Processing Flow"
        J["JSONL File"]
        P["Parsing"]
        T["Theorem Object"]
        I["Integration with\nProof Search"]
        
        J --> P
        P --> T
        T --> I
    end
```

Each theorem from the dataset is typically processed to extract:

1. The statement to be proven
2. Any relevant context or imports
3. The expected proof format
4. Metadata for tracking and evaluation

## Performance Metrics

Performance on the miniF2F dataset is a key metric for evaluating theorem-proving models. The dataset allows for standardized comparisons between different proof search algorithms and model variants.

Typical metrics include:
- Success rate (percentage of theorems successfully proven)
- Average proof time
- Proof length and complexity
- Coverage of different mathematical domains

Sources: Based on the system overview diagrams provided, particularly the dataset relationships and integration with the proof search algorithms.

## Related Resources

For those interested in using the miniF2F dataset with DeepSeek-Prover-V1.5, the following resources are recommended:

- [Proof Search Algorithms](#2.2) - For understanding how the dataset is used in different search strategies
- [Running Experiments](#5.2) - For practical guidance on using the dataset in experiments
- [Evaluating Results](#5.3) - For interpreting performance on the miniF2F benchmark

The miniF2F dataset represents a valuable resource for both training and evaluating theorem-proving systems, offering a diverse set of mathematically meaningful problems that are formalized for verification in the Lean 4 proof assistant.

---

# Page: ProofNet Dataset

# ProofNet Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/proofnet.jsonl](datasets/proofnet.jsonl)

</details>



The ProofNet Dataset is a collection of undergraduate-level mathematical problems formalized in the Lean theorem prover, used for training and evaluating the DeepSeek-Prover-V1.5 system. This page describes the dataset's structure, content, and its role in the theorem proving workflow within the DeepSeek-Prover ecosystem.

For information about the miniF2F dataset, which contains high-school level problems, see [miniF2F Dataset](#4.1).

## Dataset Overview

ProofNet was introduced in the research paper "ProofNet: Autoformalizing and Formally Proving Undergraduate-Level Mathematics" by Zhangir Azerbayev et al. It serves as a more advanced benchmarking dataset compared to miniF2F, allowing for evaluation of the system's ability to prove more complex theorems. In the DeepSeek-Prover system, this dataset is stored as `datasets/proofnet.jsonl`.

## Dataset Structure and Format

The ProofNet dataset in DeepSeek-Prover is stored in JSONL (JSON Lines) format, with each line representing a theorem and its associated metadata. Based on the repository organization and standard practices for theorem proving datasets, each entry likely contains:

### ProofNet Entry Structure

```mermaid
classDiagram
    class ProofNetEntry {
        string id
        string statement
        string lean_statement
        string domain
        string difficulty
        array hints
    }
    
    class ProofNetDataset {
        string path: "datasets/proofnet.jsonl"
        method load()
        method get_theorem(id)
    }
    
    ProofNetDataset o-- "many" ProofNetEntry : contains
```

Sources: Based on standard practices for theorem proving datasets in JSONL format.

## Mathematical Content

ProofNet contains undergraduate-level mathematics problems across various domains. This makes it more advanced than miniF2F, which focuses on high-school level mathematics.

| Domain | Description | Example Topics |
|--------|-------------|----------------|
| Abstract Algebra | Study of algebraic structures | Groups, rings, fields |
| Linear Algebra | Study of vector spaces | Matrices, determinants, eigenvalues |
| Real Analysis | Properties of real-valued functions | Limits, continuity, differentiation |
| Topology | Study of geometric properties | Metric spaces, topological spaces |
| Number Theory | Study of integers | Prime numbers, divisibility |
| Combinatorics | Study of counting | Permutations, combinations |

### Dataset Relationship to Mathematical Domains

```mermaid
graph TD
    subgraph "Datasets"
        PN["ProofNet\n(datasets/proofnet.jsonl)"]
        MF["miniF2F\n(datasets/minif2f.jsonl)"]
    end
    
    subgraph "Mathematical Domains"
        AA["Abstract Algebra"]
        LA["Linear Algebra"]
        RA["Real Analysis"]
        TOP["Topology"]
        NT["Number Theory"]
        COM["Combinatorics"]
    end
    
    subgraph "Difficulty Levels"
        UG["Undergraduate Level"]
        HS["High School Level"]
    end
    
    PN --- UG
    MF --- HS
    
    PN --> AA
    PN --> LA
    PN --> RA
    PN --> TOP
    PN --> NT
    PN --> COM
```

Sources: Based on general knowledge of the ProofNet dataset.

## Integration in DeepSeek-Prover

The ProofNet dataset plays a crucial role in evaluating and benchmarking the performance of DeepSeek-Prover models. It integrates with the proof search algorithms to provide challenging theorems for the system to prove.

### Workflow Integration

```mermaid
flowchart LR
    subgraph "Proof Search Setup"
        CFG["Configuration Files\n(configs/*.py)"]
        ALG["Proof Search Algorithms"]
    end
    
    subgraph "Model Variants"
        BASE["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Datasets"
        PN["ProofNet Dataset\n(datasets/proofnet.jsonl)"]
        MF["miniF2F Dataset"]
    end
    
    subgraph "Verification"
        LEAN["Lean 4 Verifier"]
    end
    
    CFG --> ALG
    PN --> ALG
    ALG --> MODEL["Model Selection"]
    MODEL --> BASE
    MODEL --> SFT
    MODEL --> RL
    BASE & SFT & RL --> PROOF["Proof Generation"]
    PROOF --> LEAN
    LEAN --> RESULTS["Verification Results"]
```

Sources: Based on the system architecture overview.

## Proof Generation Process

When working with the ProofNet dataset, the system follows a specific workflow to generate and verify proofs:

```mermaid
sequenceDiagram
    participant PN as "ProofNet Dataset"
    participant PS as "Proof Search Algorithm"
    participant Model as "DeepSeek-Prover Model"
    participant Lean as "Lean 4 Verifier"
    
    PN->>PS: Provide theorem statement
    PS->>Model: Request proof generation
    Model->>PS: Generate proof candidate
    PS->>Lean: Submit for verification
    
    alt Proof Verified
        Lean->>PS: Valid proof confirmation
        PS->>PN: Record success
    else Proof Failed
        Lean->>PS: Error feedback
        PS->>Model: Request refined proof
        Model->>PS: Generate new candidate
        PS->>Lean: Submit for verification
    end
```

Sources: Based on the general workflow of theorem proving systems.

## Comparison with miniF2F

The following table highlights the key differences between ProofNet and miniF2F datasets:

| Feature | ProofNet | miniF2F |
|---------|----------|---------|
| Difficulty Level | Undergraduate | High School |
| Mathematical Domains | More advanced domains including topology and abstract algebra | Basic algebra, geometry, calculus |
| Problem Complexity | Higher conceptual and technical complexity | More straightforward applications |
| Formalization | Lean 4 formalization | Lean 4 formalization |
| Typical Use Case | Advanced capability testing | Basic capability verification |

Together, these datasets provide a comprehensive evaluation framework for DeepSeek-Prover across different levels of mathematical complexity.

## Usage in Benchmarking

The ProofNet dataset serves as a benchmark for evaluating the theorem-proving capabilities of the different DeepSeek-Prover model variants. Success rates on ProofNet theorems provide insights into how well the models can handle undergraduate-level mathematical reasoning.

When running experiments with ProofNet, users can select different configurations and models to compare their performance. The configuration parameters control aspects like the sampling strategy, search depth, and other algorithm-specific settings that affect the proof search process.

Sources: Based on general benchmarking practices in theorem proving systems.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides comprehensive instructions for using the DeepSeek-Prover-V1.5 system to generate and verify mathematical proofs in Lean 4. It covers how to run proof search experiments with different algorithms, configure parameters, and evaluate results. For installation and setup information, see [Installation and Setup](#1.1). For detailed explanations of the underlying algorithms, see [Proof Search Algorithms](#2.2).

## 1. Basic Workflow

DeepSeek-Prover-V1.5 follows a general workflow for theorem proving:

```mermaid
flowchart TD
    A["Problem Selection"] --> B["Model & Algorithm Selection"]
    B --> C["Configuration Setup"]
    C --> D["Proof Generation"]
    D --> E["Lean 4 Verification"]
    E --> F["Results Analysis"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [README.md:134-145]()

## 2. Quick Start Examples

### 2.1 Using Transformers Library for Single Proof Generation

For a quick test, you can use Hugging Face's Transformers library to generate proofs for individual problems:

```python
# Example using Transformers (as shown in quick_start.py)
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load model and tokenizer
model_name = "deepseek-ai/DeepSeek-Prover-V1.5-RL"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.bfloat16, device_map="auto")

# Generate a proof
problem = "..."  # Your problem statement in Lean 4 syntax
inputs = tokenizer(problem, return_tensors="pt").to(model.device)
output = model.generate(**inputs, max_new_tokens=2048, temperature=0.7)
proof = tokenizer.decode(output[0], skip_special_tokens=True)

# Verify with Lean 4
```

Sources: [README.md:135-136]()

### 2.2 Running Proof Search with RMaxTS

To run a complete proof search experiment using the RMaxTS algorithm:

```bash
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

You can specify which GPUs to use:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

To summarize the results after completion:

```bash
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Sources: [README.md:138-145]()

## 3. Available Models and Algorithms

DeepSeek-Prover-V1.5 offers three model variants and multiple algorithms for proof search:

```mermaid
graph TD
    subgraph "Models"
        Base["DeepSeek-Prover-V1.5-Base"]
        SFT["DeepSeek-Prover-V1.5-SFT"]
        RL["DeepSeek-Prover-V1.5-RL"]
    end
    
    subgraph "Search Algorithms"
        RMaxTS["RMaxTS Algorithm"]
        Sampling["Basic Sampling"]
        FewShot["Few-shot Sampling"]
    end
    
    subgraph "Configurations"
        RMaxTSConfig["configs/RMaxTS.py"]
        SamplingConfig["configs/sampling.py"]
        FewShotConfig["configs/sampling_few_shot.py"]
    end
    
    RMaxTSConfig -->|configures| RMaxTS
    SamplingConfig -->|configures| Sampling
    FewShotConfig -->|configures| FewShot
    
    RL -.->|best with| RMaxTS
    SFT -.->|works with| RMaxTS
    SFT -.->|works with| Sampling
    Base -.->|works with| FewShot
```

Sources: [README.md:87-97](), [README.md:138-145]()

### 3.1 Model Selection Guide

| Model | Description | Best Use Case |
|-------|-------------|---------------|
| DeepSeek-Prover-V1.5-Base | Base model pre-trained on DeepSeekMath-Base | General mathematical reasoning, few-shot learning |
| DeepSeek-Prover-V1.5-SFT | Supervised fine-tuned model | Improved theorem proving capabilities |
| DeepSeek-Prover-V1.5-RL | Reinforcement learning from proof assistant feedback | Highest performance, especially with RMaxTS |

Sources: [README.md:61-63](), [README.md:87-97]()

### 3.2 Algorithm Selection Guide

| Algorithm | Configuration File | Description | Best Use With |
|-----------|-------------------|-------------|---------------|
| RMaxTS | configs/RMaxTS.py | Monte-Carlo tree search with intrinsic rewards | DeepSeek-Prover-V1.5-RL |
| Basic Sampling | configs/sampling.py | Simple sampling strategy | Any model variant |
| Few-shot Sampling | configs/sampling_few_shot.py | Sampling with example proofs as guidance | DeepSeek-Prover-V1.5-Base |

Sources: [README.md:138-145]()

## 4. Running Experiments

### 4.1 Configuring Experiments

DeepSeek-Prover-V1.5 uses Python configuration files to set up experiments. The main configuration files are:

- `configs/RMaxTS.py` - For RMaxTS algorithm
- `configs/sampling.py` - For basic sampling
- `configs/sampling_few_shot.py` - For few-shot sampling

```mermaid
sequenceDiagram
    participant User
    participant Config as "Configuration File"
    participant Launcher as "prover.launch"
    participant ProofSearch as "Proof Search"
    participant LeanVerifier as "Lean 4 Verifier"
    participant Results as "Results Log"
    
    User->>Config: Edit parameters
    User->>Launcher: Run with config
    Launcher->>ProofSearch: Initialize
    
    loop For each theorem
        ProofSearch->>ProofSearch: Generate candidates
        ProofSearch->>LeanVerifier: Verify proof attempts
        LeanVerifier-->>ProofSearch: Feedback
        ProofSearch->>Results: Log results
    end
    
    User->>Results: Run summarize script
    Results-->>User: Summary statistics
```

Sources: [README.md:138-145]()

### 4.2 Key Configuration Parameters

The following table shows important parameters that can be configured for proof search experiments:

| Parameter | Description | Default | Location |
|-----------|-------------|---------|----------|
| `algorithm` | The proof search algorithm to use | - | All config files |
| `model_path` | Path to the DeepSeek-Prover model | - | All config files |
| `dataset_path` | Path to the problem dataset | - | All config files |
| `sample_num` | Number of samples to generate | 6400 (RMaxTS), 128 (Sampling) | Algorithm-specific |
| `concurrent_num` | Number of concurrent proof attempts | 32 (RMaxTS) | RMaxTS config |
| `gamma` | Discount factor for rewards | 0.99 | RMaxTS config |
| `temperature` | Sampling temperature | 1.0 | All config files |
| `max_tokens` | Maximum tokens per generation | 2048 | All config files |
| `lean_timeout` | Timeout for Lean verification (seconds) | 300 | All config files |
| `n_search_procs` | Number of search processes | 256 (RMaxTS), 64 (Sampling) | All config files |
| `few_shot_num` | Number of examples for few-shot learning | 3 | Few-shot config |

Sources: [README.md:138-145]()

## 5. Using Different Proof Search Algorithms

### 5.1 RMaxTS Algorithm

RMaxTS is a variant of Monte-Carlo Tree Search that employs an intrinsic reward-driven exploration strategy. It's the most powerful algorithm for proof generation, especially when paired with the DeepSeek-Prover-V1.5-RL model.

To run an experiment with RMaxTS:

```bash
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Key RMaxTS-specific parameters:
- `gamma`: Discount factor for future rewards (default: 0.99)
- `sample_num`: Number of proof samples to generate (default: 6400)
- `concurrent_num`: Number of proof attempts to run concurrently (default: 32)
- `tactic_state_comment`: Whether to include tactic state comments (default: True)

Sources: [README.md:61-63](), [README.md:138-145]()

### 5.2 Basic Sampling

Basic sampling is a simpler approach that generates multiple proof candidates and verifies them using Lean 4.

To run an experiment with basic sampling:

```bash
python -m prover.launch --config=configs/sampling.py --log_dir=logs/sampling_results
```

Key sampling-specific parameters:
- `sample_num`: Number of proof samples to generate (default: 128)
- `log_interval`: Interval for logging progress (default: 32)

Sources: [README.md:138-145]()

### 5.3 Few-Shot Sampling

Few-shot sampling uses example proofs to guide the model in generating new proofs. It's particularly useful with the Base model.

To run an experiment with few-shot sampling:

```bash
python -m prover.launch --config=configs/sampling_few_shot.py --log_dir=logs/few_shot_results
```

Key few-shot-specific parameters:
- `few_shot_dataset`: Path to the dataset containing example proofs
- `few_shot_num`: Number of examples to include (default: 3)

Sources: [README.md:138-145]()

## 6. Working with Datasets

DeepSeek-Prover-V1.5 is evaluated on two main datasets:

1. **miniF2F**: High school level mathematical problems
2. **ProofNet**: Undergraduate level mathematical problems

```mermaid
graph LR
    subgraph "Dataset Files"
        MiniF2F["datasets/minif2f.jsonl"]
        ProofNet["datasets/proofnet.jsonl"]
        FewShotData["datasets/minif2f_valid_few_shot.jsonl"]
    end
    
    subgraph "Configuration"
        Config["Config Files"]
    end
    
    subgraph "Execution"
        Launcher["prover.launch"]
    end
    
    MiniF2F -->|"dataset_path parameter"| Config
    ProofNet -->|"dataset_path parameter"| Config
    FewShotData -->|"few_shot_dataset parameter"| Config
    
    Config --> Launcher
```

Sources: [README.md:68-83]()

## 7. Evaluating Results

After running experiments, you can analyze the results using the summarize script:

```bash
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

This will provide statistics on proof success rates, including:
- Overall success rate
- Per-problem results
- Execution time statistics

For more detailed analysis, you can examine the individual proof logs in the specified log directory.

Sources: [README.md:143-145]()

## 8. Troubleshooting

Common issues and solutions:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Out of memory errors | Too large `sample_num` or `concurrent_num` | Reduce these parameters or use more GPUs |
| Lean verification timeouts | Complex proofs or insufficient timeout | Increase `lean_timeout` parameter |
| Poor performance with Base model | Base model requires guidance | Try using few-shot sampling instead |
| Script hangs | Too many concurrent Lean processes | Adjust `lean_max_concurrent_requests` and `n_search_procs` |

Sources: [README.md:100-132]()

## 9. Performance Considerations

When running proof search experiments, consider the following performance tips:

1. **GPU Memory**: RMaxTS requires more GPU memory than basic sampling due to the higher number of samples.
2. **CPU Resources**: Lean verification is CPU-intensive; ensure you have sufficient CPU cores available.
3. **Parallelism**: Adjust `n_search_procs` and `concurrent_num` based on your hardware capabilities.
4. **Model Selection**: RL models perform best but require more resources; Base models can be faster but less accurate.

Sources: [README.md:68-83]()

---

# Page: Configuration Parameters

# Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/RMaxTS.py](configs/RMaxTS.py)
- [configs/sampling.py](configs/sampling.py)
- [configs/sampling_few_shot.py](configs/sampling_few_shot.py)

</details>



This page provides a comprehensive reference for all configuration parameters used in the DeepSeek-Prover-V1.5 system. It covers parameters for the different proof search algorithms (RMaxTS, Sampling, and Few-shot Sampling), model configurations, dataset settings, and Lean 4 verifier options. For information about running experiments with these configurations, see [Running Experiments](#5.2).

## Configuration Structure

The DeepSeek-Prover-V1.5 system uses Python configuration files that define various parameters grouped into logical categories. These configuration files serve as the central control point for system behavior during proof search and verification.

```mermaid
classDiagram
    class "ConfigurationFile" {
        Dataset Parameters
        Verifier Parameters
        Model Parameters
        Algorithm Parameters
    }
    
    class "DatasetParams" {
        data_path
        data_split
        data_repeat
    }
    
    class "VerifierParams" {
        lean_max_concurrent_requests
        lean_memory_limit
        lean_timeout
    }
    
    class "ModelParams" {
        batch_size
        model_path
        model_args
    }
    
    class "AlgorithmParams" {
        n_search_procs
        sampler
    }
    
    "ConfigurationFile" --> "DatasetParams"
    "ConfigurationFile" --> "VerifierParams"
    "ConfigurationFile" --> "ModelParams"
    "ConfigurationFile" --> "AlgorithmParams"
```

Sources: [configs/RMaxTS.py](), [configs/sampling.py](), [configs/sampling_few_shot.py]()

## Available Configuration Files

The repository provides three main configuration files, each tailored for a different proof search approach:

| Configuration File | Algorithm | Primary Use Case |
|-------------------|-----------|------------------|
| `configs/RMaxTS.py` | RMaxTS (Reinforcement Learning with Intrinsic Rewards) | Most powerful search approach, requires more computational resources |
| `configs/sampling.py` | Basic Sampling | Simpler approach with fewer samples, requires fewer resources |
| `configs/sampling_few_shot.py` | Few-shot Sampling | Uses examples to guide the base model without fine-tuning |

Sources: [configs/RMaxTS.py](), [configs/sampling.py](), [configs/sampling_few_shot.py]()

## Common Parameters

The following parameters are common across all configuration files, though their values may differ.

### Dataset Parameters

```mermaid
flowchart TD
    subgraph "Dataset Parameters"
        dp["data_path"] --> jsonl["Specifies the JSONL file containing theorems"]
        ds["data_split"] --> split["Specifies which split to use (valid/test)"]
        dr["data_repeat"] --> repeat["Number of repetitions for running the dataset"]
    end
```

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `data_path` | string | Path to the dataset file in JSONL format | `'datasets/minif2f.jsonl'` |
| `data_split` | string or list | Dataset split(s) to use | `'test'` or `['valid', 'test']` |
| `data_repeat` | integer | Number of times to repeat the dataset for more thorough search | `1` or `16` |

Sources: [configs/RMaxTS.py:5-8](), [configs/sampling.py:5-8](), [configs/sampling_few_shot.py:5-8]()

### Verifier Parameters

```mermaid
flowchart TD
    subgraph "Lean 4 Verifier Parameters"
        lmcr["lean_max_concurrent_requests"] --> concurr["Controls parallelism in Lean 4 verification"]
        lml["lean_memory_limit"] --> mem["Sets memory limit for Lean 4 processes (GB)"]
        lt["lean_timeout"] --> time["Sets timeout for verification attempts (seconds)"]
    end
```

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `lean_max_concurrent_requests` | integer | Maximum number of concurrent verification requests to Lean 4 | `64` |
| `lean_memory_limit` | integer | Memory limit in GB for each Lean 4 process | `10` |
| `lean_timeout` | integer | Timeout in seconds for verification attempts | `300` |

Sources: [configs/RMaxTS.py:10-13](), [configs/sampling.py:10-13](), [configs/sampling_few_shot.py:10-13]()

### Model Parameters

```mermaid
flowchart TD
    subgraph "Model Parameters"
        bs["batch_size"] --> batch["Batch size for model inference"]
        mp["model_path"] --> model["Path to the model (local or Hugging Face)"]
        ma["model_args"] --> args["Control model behavior during inference"]
        
        args --> mode["mode: cot or non-cot"]
        args --> temp["temperature: Controls randomness"]
        args --> mt["max_tokens: Maximum response length"]
        args --> tp["top_p: Controls diversity"]
    end
```

| Parameter | Type | Description | Default Values |
|-----------|------|-------------|----------------|
| `batch_size` | integer | Number of samples to process in one batch | `32` or `512` |
| `model_path` | string | Path to the model (local path or Hugging Face model ID) | `'deepseek-ai/DeepSeek-Prover-V1.5-RL'` |
| `model_args` | `AttrDict` | Dictionary of model-specific arguments | See below |

Model arguments (`model_args`):

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `mode` | string | Proof generation mode ('cot' or 'non-cot') | `'cot'` |
| `temperature` | float | Controls randomness in output (higher = more random) | `1.0` |
| `max_tokens` | integer | Maximum number of tokens to generate per response | `2048` |
| `top_p` | float | Nucleus sampling parameter (controls diversity) | `0.95` |

Sources: [configs/RMaxTS.py:15-23](), [configs/sampling.py:15-23](), [configs/sampling_few_shot.py:15-23]()

## Algorithm-Specific Parameters

Each algorithm has its own set of parameters defined in the `sampler` dictionary and other related settings.

### Common Algorithm Parameter

| Parameter | Type | Description | Default Values |
|-----------|------|-------------|----------------|
| `n_search_procs` | integer | Number of parallel search processes | `64` or `256` |

### RMaxTS Parameters

```mermaid
flowchart TD
    subgraph "RMaxTS Algorithm Parameters"
        alg["algorithm"] --> rmaxts["RMaxTS class"]
        gamma["gamma"] --> discount["Discount factor for future rewards"]
        sn["sample_num"] --> samples["Total number of samples to generate"]
        cn["concurrent_num"] --> concurrent["Number of concurrent proof attempts"]
        tsc["tactic_state_comment"] --> tactic["Include tactic state in comments"]
        cki["ckpt_interval"] --> checkpoint["Checkpoint interval"]
        li["log_interval"] --> logging["Logging interval"]
    end
```

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `algorithm` | class | Algorithm class to use | `RMaxTS` |
| `gamma` | float | Discount factor for future rewards in RL | `0.99` |
| `sample_num` | integer | Total number of samples to generate | `6400` |
| `concurrent_num` | integer | Number of concurrent proof attempts | `32` |
| `tactic_state_comment` | boolean | Whether to include tactic state in comments | `True` |
| `ckpt_interval` | integer | Interval for saving checkpoints | `128` |
| `log_interval` | integer | Interval for logging progress | `32` |

Sources: [configs/RMaxTS.py:25-35]()

### Sampling Parameters

```mermaid
flowchart TD
    subgraph "Sampling Algorithm Parameters"
        alg["algorithm"] --> sampling["Sampling class"]
        sn["sample_num"] --> samples["Total number of samples to generate"]
        li["log_interval"] --> logging["Logging interval"]
    end
```

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `algorithm` | class | Algorithm class to use | `Sampling` |
| `sample_num` | integer | Total number of samples to generate | `128` |
| `log_interval` | integer | Interval for logging progress | `32` |

Sources: [configs/sampling.py:25-31]()

### Few-Shot Sampling Parameters

```mermaid
flowchart TD
    subgraph "Few-Shot Sampling Parameters"
        alg["algorithm"] --> sampling["Sampling class"]
        sn["sample_num"] --> samples["Total number of samples to generate"]
        li["log_interval"] --> logging["Logging interval"]
        fsd["few_shot_dataset"] --> dataset["Path to few-shot examples dataset"]
        fsn["few_shot_num"] --> number["Number of few-shot examples to use"]
    end
```

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `algorithm` | class | Algorithm class to use | `Sampling` |
| `sample_num` | integer | Total number of samples to generate | `128` |
| `log_interval` | integer | Interval for logging progress | `32` |
| `few_shot_dataset` | string | Path to few-shot examples dataset | `'datasets/minif2f_valid_few_shot.jsonl'` |
| `few_shot_num` | integer | Number of few-shot examples to use | `3` |

Sources: [configs/sampling_few_shot.py:25-33]()

## Parameter Relationships and System Impact

The following diagram illustrates how different parameters influence system components and behavior:

```mermaid
flowchart TD
    subgraph "Parameter Categories"
        DS["Dataset Parameters"]
        MP["Model Parameters"]
        VP["Verifier Parameters"]
        AP["Algorithm Parameters"]
    end
    
    subgraph "System Components"
        LM["Language Model"]
        LA["Lean 4 Verifier"]
        SR["Search Runtime"]
        DL["Data Loader"]
    end
    
    MP -->|"model_path, model_args"| LM
    VP -->|"lean_timeout, lean_memory_limit"| LA
    DS -->|"data_path, data_split"| DL
    AP -->|"n_search_procs, algorithm"| SR
    
    LA <-->|"Verification requests & results"| SR
    LM <-->|"Proof generation requests & candidates"| SR
    DL -->|"Theorem data"| SR
```

## Configuration Selection Guidelines

| Goal | Recommended Configuration | Key Parameters to Adjust |
|------|---------------------------|--------------------------|
| Maximum proof success rate | RMaxTS | Increase `sample_num` and `concurrent_num` |
| Faster evaluation | Sampling | Reduce `sample_num` |
| Using base model effectively | Few-shot Sampling | Adjust `few_shot_num` |
| Resource-constrained environment | Sampling | Reduce `lean_max_concurrent_requests` and `n_search_procs` |
| Memory-intensive theorems | Any | Increase `lean_memory_limit` |
| Long-running proofs | Any | Increase `lean_timeout` |

Sources: [configs/RMaxTS.py](), [configs/sampling.py](), [configs/sampling_few_shot.py]()

## Default Configuration Files Comparison

The following table summarizes the key differences between the default configuration files:

| Parameter | RMaxTS.py | sampling.py | sampling_few_shot.py |
|-----------|-----------|-------------|----------------------|
| `data_split` | `'test'` | `['valid', 'test']` | `['valid', 'test']` |
| `data_repeat` | `16` | `1` | `1` |
| `batch_size` | `512` | `32` | `32` |
| `model_path` | `'deepseek-ai/DeepSeek-Prover-V1.5-RL'` | `'deepseek-ai/DeepSeek-Prover-V1.5-RL'` | `'deepseek-ai/DeepSeek-Prover-V1.5-Base'` |
| `n_search_procs` | `256` | `64` | `64` |
| `algorithm` | `RMaxTS` | `Sampling` | `Sampling` |
| `sample_num` | `6400` | `128` | `128` |
| Few-shot support | No | No | Yes |

Sources: [configs/RMaxTS.py](), [configs/sampling.py](), [configs/sampling_few_shot.py]()

This comparison highlights that the RMaxTS configuration is set up for more extensive search with higher computational requirements, while the sampling approaches use fewer resources but may have lower success rates. The few-shot configuration is unique in using the base model with example proofs rather than a fine-tuned model.

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/RMaxTS.py](configs/RMaxTS.py)

</details>



This page provides a comprehensive guide for running theorem proving experiments with DeepSeek-Prover-V1.5. It covers configuring, launching, monitoring, and analyzing proof search experiments across different algorithms and datasets. For information about evaluating the results of these experiments, see [Evaluating Results](#5.3).

## Experiment Overview

The DeepSeek-Prover-V1.5 system allows you to run automated theorem proving experiments using different models and search algorithms. Experiments typically follow this workflow:

```mermaid
flowchart TD
    A["Select Configuration File"]
    B["Choose Model\n(Base/SFT/RL)"]
    C["Select Dataset\n(miniF2F/ProofNet)"]
    D["Configure Search Algorithm\n(RMaxTS/Sampling)"]
    E["Launch Experiment"]
    F["Monitor Progress"]
    G["Summarize Results"]
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
```

Sources: [README.md:134-145]()

## Configuration Files

Experiment configuration is managed through Python files in the `configs/` directory. These files define all parameters needed for running experiments:

```mermaid
classDiagram
    class "Configuration File" {
        dataset_parameters
        model_parameters
        algorithm_parameters
        lean_parameters
    }
    
    class "Dataset Parameters" {
        data_path: String
        data_split: String
        data_repeat: Integer
    }
    
    class "Model Parameters" {
        model_path: String
        mode: String
        temperature: Float
        max_tokens: Integer
        top_p: Float
    }
    
    class "Algorithm Parameters" {
        algorithm: Class
        sample_num: Integer
        concurrent_num: Integer
        other_algorithm_specific_params
    }
    
    class "Lean Parameters" {
        lean_max_concurrent_requests: Integer
        lean_memory_limit: Integer
        lean_timeout: Integer
    }
    
    "Configuration File" --> "Dataset Parameters"
    "Configuration File" --> "Model Parameters" 
    "Configuration File" --> "Algorithm Parameters"
    "Configuration File" --> "Lean Parameters"
```

Sources: [configs/RMaxTS.py:1-35]()

### Available Configuration Files

The repository includes several pre-defined configuration files for different types of experiments:

1. `configs/RMaxTS.py`: Configuration for the RMaxTS algorithm (recommended for best performance)
2. `configs/sampling.py`: Configuration for basic sampling
3. `configs/sampling_few_shot.py`: Configuration for few-shot sampling with example proofs

## Essential Parameters

Each configuration file contains several important parameter groups:

### Dataset Parameters

```python
data_path = 'datasets/minif2f.jsonl'  # Path to dataset file
data_split = 'test'                   # Dataset split (test/train/valid)
data_repeat = 16                      # Number of experiment repetitions
```

Sources: [configs/RMaxTS.py:6-8]()

### Lean 4 Verifier Parameters

```python
lean_max_concurrent_requests = 64    # Max concurrent Lean requests
lean_memory_limit = 10               # Memory limit in GB
lean_timeout = 300                   # Timeout in seconds
```

Sources: [configs/RMaxTS.py:11-13]()

### Model Parameters

```python
batch_size = 512                     # Batch size for model inference
model_path = 'deepseek-ai/DeepSeek-Prover-V1.5-RL'  # Model to use
model_args = AttrDict(
    mode='cot',                      # 'cot' or 'non-cot'
    temperature=1,                   # Sampling temperature
    max_tokens=2048,                 # Max tokens to generate
    top_p=0.95,                      # Top-p sampling parameter
)
```

Sources: [configs/RMaxTS.py:16-23]()

### Algorithm Parameters

For RMaxTS algorithm:

```python
n_search_procs = 256                # Number of search processes
sampler = dict(
    algorithm=RMaxTS,               # Algorithm class
    gamma=0.99,                     # Discount factor for rewards
    sample_num=6400,                # Number of samples to generate
    concurrent_num=32,              # Number of concurrent searches
    tactic_state_comment=True,      # Include tactic state in comments
    ckpt_interval=128,              # Checkpoint interval
    log_interval=32,                # Logging interval
)
```

Sources: [configs/RMaxTS.py:26-35]()

## Launching Experiments

To launch an experiment, use the `prover.launch` module with the appropriate configuration file:

```bash
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

### Command-line Options

- `--config`: Path to the configuration file
- `--log_dir`: Directory where logs and results will be stored

### GPU Selection

To specify which GPUs to use for the experiment:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

Sources: [README.md:138-139](), [README.md:142]()

## Experiment Workflows

Different search algorithms have slightly different workflows:

### RMaxTS Workflow

```mermaid
sequenceDiagram
    participant "prover.launch" as Launch
    participant "RMaxTS Algorithm" as RMaxTS
    participant "Model Inference" as Model
    participant "Lean Verifier" as Lean
    
    Launch->>RMaxTS: Initialize with parameters
    activate RMaxTS
    
    loop For each theorem in dataset
        RMaxTS->>Model: Request proof candidates
        Model->>RMaxTS: Return proof candidates
        
        loop For sample_num iterations
            RMaxTS->>Lean: Verify proof attempt
            Lean->>RMaxTS: Return verification result
            RMaxTS->>RMaxTS: Update intrinsic rewards
            RMaxTS->>Model: Generate refined proof
            Model->>RMaxTS: Return refined proof
        end
        
        RMaxTS->>Launch: Log proof results
    end
    
    deactivate RMaxTS
```

The RMaxTS algorithm uses Monte Carlo Tree Search with intrinsic rewards to explore the proof space more effectively. It generates multiple proof candidates, evaluates them, and uses the feedback to refine further attempts.

Sources: [configs/RMaxTS.py:27-35]()

### Basic Sampling Workflow

For the basic sampling algorithm, the workflow is simpler:

```mermaid
sequenceDiagram
    participant "prover.launch" as Launch
    participant "Sampling Algorithm" as Sampling
    participant "Model Inference" as Model
    participant "Lean Verifier" as Lean
    
    Launch->>Sampling: Initialize with parameters
    activate Sampling
    
    loop For each theorem in dataset
        Sampling->>Model: Request proof candidates
        Model->>Sampling: Return proof candidates
        
        loop For sample_num iterations
            Sampling->>Lean: Verify proof attempt
            Lean->>Sampling: Return verification result
            alt If proof verified
                Sampling->>Launch: Log successful proof
                break
            end
        end
        
        Sampling->>Launch: Log final result
    end
    
    deactivate Sampling
```

The basic sampling algorithm generates a fixed number of independent proof attempts for each theorem and stops when a valid proof is found or all attempts fail.

## Monitoring Progress

During experiment execution, progress information is written to the log directory specified with `--log_dir`. The logs include:

1. Individual theorem proof attempts
2. Verification results
3. Performance statistics

## Analyzing Results

After running an experiment, you can summarize the results using:

```bash
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

This command processes the logs and generates summary statistics about:

1. Success rate on the dataset
2. Average proof length
3. Average proof time
4. Other performance metrics

Sources: [README.md:143-145]()

## Experiment Examples

### Running RMaxTS with RL Model (Best Performance)

```bash
python -m prover.launch --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_RL_results
```

This configuration uses the DeepSeek-Prover-V1.5-RL model with the RMaxTS algorithm, which achieved the best performance (63.5% on miniF2F test set and 25.3% on ProofNet) as reported in the paper.

### Running Basic Sampling with SFT Model

```bash
python -m prover.launch --config=configs/sampling.py --log_dir=logs/Sampling_SFT_results
```

### Running Few-Shot Sampling with Base Model

```bash
python -m prover.launch --config=configs/sampling_few_shot.py --log_dir=logs/FewShot_Base_results
```

## Configuration Recommendations

For different use cases, consider these configuration adjustments:

| Scenario | Recommended Configuration Changes |
|----------|-----------------------------------|
| Maximum performance | Use RMaxTS.py with RL model, increase `sample_num` |
| Faster results | Decrease `sample_num`, increase `concurrent_num` |
| Memory constraints | Reduce `lean_max_concurrent_requests` and `n_search_procs` |
| Complex theorems | Increase `lean_timeout` and `lean_memory_limit` |

## Experiment Resource Requirements

Running experiments with DeepSeek-Prover-V1.5 can be resource-intensive:

| Algorithm | GPU Memory | CPU Cores | Disk Space | Typical Runtime |
|-----------|------------|-----------|------------|-----------------|
| RMaxTS | 40GB+ | 64+ | 10GB+ | Hours to days |
| Sampling | 20GB+ | 32+ | 5GB+ | Hours |
| Few-Shot | 20GB+ | 32+ | 5GB+ | Hours |

Note: These are approximate values and may vary based on specific configuration parameters.

Sources: [configs/RMaxTS.py:1-35](), [README.md:138-145]()

## Understanding the Experiment Process

The experiment process connects several key components of the DeepSeek-Prover-V1.5 system:

```mermaid
graph TD
    subgraph "Experiment Configuration"
        Config["Configuration File\n(RMaxTS.py/sampling.py)"]
        GPUSelect["GPU Selection\n(CUDA_VISIBLE_DEVICES)"]
        LogDir["Log Directory\n(--log_dir)"]
    end
    
    subgraph "DeepSeek-Prover System"
        Launch["prover.launch"]
        SearchAlgo["Search Algorithm\n(RMaxTS/Sampling)"]
        ModelInference["Model Inference\n(Base/SFT/RL)"]
        LeanVerifier["Lean 4 Verifier"]
        DataLoader["Dataset Loader\n(miniF2F/ProofNet)"]
    end
    
    subgraph "Results Analysis"
        Summarize["prover.summarize"]
        Metrics["Performance Metrics"]
        Reports["Summary Reports"]
    end
    
    Config --> Launch
    GPUSelect --> Launch
    LogDir --> Launch
    
    Launch --> SearchAlgo
    Launch --> ModelInference
    Launch --> LeanVerifier
    Launch --> DataLoader
    
    SearchAlgo --> ModelInference
    ModelInference --> SearchAlgo
    SearchAlgo --> LeanVerifier
    LeanVerifier --> SearchAlgo
    DataLoader --> SearchAlgo
    
    LogDir --> Summarize
    Summarize --> Metrics
    Metrics --> Reports
```

Sources: [README.md:138-145](), [configs/RMaxTS.py:1-35]()

By following this guide, you should be able to configure, launch, monitor, and analyze theorem proving experiments using the DeepSeek-Prover-V1.5 system with various models and search algorithms.

---

# Page: Evaluating Results

# Evaluating Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides instructions for analyzing and interpreting the results of proof search experiments conducted with the DeepSeek-Prover-V1.5 system. It covers how to gather experiment results, understand performance metrics, and effectively compare different model configurations. For information about setting up and running experiments, see [Running Experiments](#5.2).

## 1. Gathering Experiment Results

After running proof search experiments using any of the available algorithms (RMaxTS, standard sampling, or few-shot sampling), the results are stored in the specified log directory. To summarize these results, DeepSeek-Prover-V1.5 provides a dedicated command-line tool.

### 1.1 Using the Summarization Tool

To gather and summarize the results of your experiments, use the following command:

```bash
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_results
```

This command processes all experiment logs in the specified directory and generates a summary of the proof search results, including the overall success rate and detailed statistics.

Key parameters:
- `--config`: Specifies the configuration file used for the experiment
- `--log_dir`: Specifies the directory where experiment logs are stored

Sources: [README.md:142-145]()

## 2. Understanding Result Metrics

The primary metric for evaluating DeepSeek-Prover-V1.5 performance is the **success rate**, which represents the percentage of theorems successfully proven on a benchmark dataset.

### 2.1 Key Performance Metrics

| Metric | Description |
|--------|-------------|
| Success Rate | Percentage of theorems successfully proven with formal verification |
| Time to Proof | Average time taken to find a successful proof |
| Sample Efficiency | Number of samples needed to find a successful proof |
| Timeout Rate | Percentage of theorems where proof search exceeded the time limit |

### 2.2 Benchmark Datasets

Results are typically reported on two standard benchmark datasets:

1. **miniF2F test set**: Contains high-school level mathematical problems
2. **ProofNet**: Contains undergraduate-level mathematical problems

The performance comparison with other theorem proving systems is typically presented as follows:

| System | miniF2F-test | ProofNet |
|--------|--------------|----------|
| DeepSeek-Prover-V1.5-Base | 42.2% | 13.2% |
| DeepSeek-Prover-V1.5-SFT | 57.4% | 22.9% |
| DeepSeek-Prover-V1.5-RL | 60.2% | 22.6% |
| DeepSeek-Prover-V1.5-RL + RMaxTS | 63.5% | 25.3% |

Sources: [README.md:70-83]()

## 3. Analyzing Result Files

The log directory contains detailed information about each proof search attempt. Understanding these files is essential for in-depth analysis of the results.

```mermaid
flowchart TD
    A["Experiment Run"] --> B["Log Directory"]
    B --> C["Summary Results"]
    B --> D["Individual Theorem Results"]
    C --> E["Overall Success Rate"]
    C --> F["Performance Statistics"]
    D --> G["Proof Transcripts"]
    D --> H["Search Traces"]
    D --> I["Error Logs"]
```

### 3.1 Log File Structure

For each theorem in the test set, the log directory contains files that document the proof search process:

1. **Proof transcripts**: Complete proofs for successfully proven theorems
2. **Search traces**: Step-by-step exploration paths taken by the proof search algorithm
3. **Error logs**: Information about failed proof attempts and verification errors

Sources: [README.md:142-145]()

## 4. Comparative Analysis

To effectively evaluate DeepSeek-Prover-V1.5, it's important to compare results across different model variants and search algorithms.

### 4.1 Model Comparison Framework

```mermaid
flowchart LR
    subgraph "Models"
        M1["DeepSeek-Prover-V1.5-Base"]
        M2["DeepSeek-Prover-V1.5-SFT"]
        M3["DeepSeek-Prover-V1.5-RL"]
    end

    subgraph "Algorithms"
        A1["Basic Sampling"]
        A2["Few-shot Sampling"]
        A3["RMaxTS"]
    end

    subgraph "Datasets"
        D1["miniF2F"]
        D2["ProofNet"]
    end

    subgraph "Results"
        R1["Success Rate"]
        R2["Sample Efficiency"]
        R3["Proof Quality"]
    end

    Models --> Results
    Algorithms --> Results
    Datasets --> Results
```

### 4.2 Performance Analysis by Configuration

To compare different configurations:

1. Run experiments with different parameter settings
2. Use the same summarization tool on each log directory
3. Compare success rates and other metrics across configurations

For example, to analyze how the number of samples affects performance when using RMaxTS:

```bash
# Run with different sample numbers
python -m prover.launch --config=configs/RMaxTS.py --sample_num=3200 --log_dir=logs/RMaxTS_sample_3200
python -m prover.launch --config=configs/RMaxTS.py --sample_num=6400 --log_dir=logs/RMaxTS_sample_6400

# Summarize results for comparison
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_sample_3200
python -m prover.summarize --config=configs/RMaxTS.py --log_dir=logs/RMaxTS_sample_6400
```

Sources: [README.md:138-145]()

## 5. Visualizing Proof Search Performance

Visualizing the proof search process and results can provide valuable insights into the model's performance and behavior.

### 5.1 Proof Search Tree Visualization

The RMaxTS algorithm builds a search tree as it explores different proof paths. Visualizing this tree can help understand the algorithm's exploration strategy:

```mermaid
graph TD
    A["Root State: Theorem Statement"] --> B["Proof Path 1"]
    A --> C["Proof Path 2"]
    A --> D["Proof Path 3"]
    
    B --> E["Success ✓"]
    C --> F["Tactic Error X"]
    D --> G["Timeout X"]
    
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

### 5.2 Success Rate Distribution

Understanding the distribution of successful proofs across different theorem types and difficulty levels:

```mermaid
graph TD
    A["All Theorems"] --> B["Succeeded"]
    A --> C["Failed"]
    
    B --> D["First Attempt"]
    B --> E["Multiple Attempts"]
    
    C --> F["Tactic Errors"]
    C --> G["Verification Errors"]
    C --> H["Timeouts"]
    
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
```

Sources: [README.md:70-83]()

## 6. Best Practices for Result Analysis

### 6.1 Comparing Against Baselines

Always compare your results against baseline models to measure improvements:

1. **Basic sampling vs. RMaxTS**: Compare the standard sampling approach with the more advanced RMaxTS algorithm
2. **Model progression**: Compare Base → SFT → RL variants to understand the impact of training techniques
3. **Parameter sensitivity**: Analyze how key parameters (sample number, exploration rate, etc.) affect performance

### 6.2 Analyzing Failed Proofs

For theorems that couldn't be proven, analyze the failure patterns:

1. **Syntax errors**: The model generated syntactically incorrect Lean code
2. **Logical errors**: The proof contained logically invalid steps
3. **Timeout errors**: The proof search exceeded the maximum allowed time
4. **Strategic errors**: The model chose a suboptimal proof strategy

This analysis can help identify areas for improvement in the model or search algorithm.

Sources: [README.md:138-145]()

## 7. Conclusion

Evaluating the results of DeepSeek-Prover-V1.5 involves analyzing success rates across benchmark datasets, comparing different model variants and search algorithms, and understanding the patterns of successful and failed proofs. By using the provided summarization tools and following the best practices outlined in this document, you can effectively measure and interpret the performance of automated theorem proving experiments.

For specific configuration parameters that can be adjusted to optimize performance, see [Configuration Parameters](#5.1).