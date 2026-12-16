<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/DeepSeek-Prover-V1.5 · page 4 Datasets · fetched 2026-11-22 -->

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

