<!-- source: DeepWiki mcp.deepwiki.com · repo WangJingyao07/Awesome-GRPO · page 7 Research Papers and Theory · fetched 2026-12-07 -->

# Research Papers and Theory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/infer.py](CODE/infer.py)
- [Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf](Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf)
- [Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf](Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf)
- [Papers and Summary/Flow-GRPO.pdf](Papers and Summary/Flow-GRPO.pdf)
- [Papers and Summary/GPO.pdf](Papers and Summary/GPO.pdf)
- [Papers and Summary/GiGPO.pdf](Papers and Summary/GiGPO.pdf)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [Papers and Summary/TreePO.pdf](Papers and Summary/TreePO.pdf)
- [README.md](README.md)

</details>



This page provides summaries of the research papers that underpin GRPO and its variants, documenting their theoretical foundations, key innovations, and mathematical formulations. This serves as a bridge between the academic literature and the practical implementations in the codebase.

**For implementation details and usage of specific algorithms**, see the Algorithm Variants section ([4](#4)) and its subsections. **For training procedures and configuration parameters**, see the Usage Guide ([6](#6)).

---

## Overview and Paper Organization

The research papers are organized in the [`Papers and Summary/`]() directory, with each PDF corresponding to an algorithm variant. The [`Papers and Summary/README.md:1-225`]() file contains detailed technical summaries with objectives, training procedures, and mathematical formulations.

### Algorithm Status and Paper Availability

| Algorithm | Paper Available | Code Implementation | Summary Documentation | Key Innovation |
|-----------|----------------|---------------------|----------------------|----------------|
| **GRPO** | ✅ | ✅ [`algorithms/grpo.py`]() | ✅ | Group-average baseline, value-function-free |
| **DAPO** | ✅ | ✅ [`algorithms/dapo.py`]() | ✅ | Decoupled clip, dynamic sampling, token-level averaging |
| **Dr.GRPO** | ✅ | ✅ [`algorithms/drgrpo.py`]() | ✅ | Unbiased normalization, removes length/difficulty bias |
| **2-GRPO** | ❌ | ✅ [`algorithms/2grpo.py`]() | ✅ | Two-stage optimization |
| **GTPO** | ❌ | ✅ [`algorithms/gtpo.py`]() | ✅ | Token-level entropy shaping |
| **GSPO/GRPO-S** | ✅ | ✅ [`algorithms/gspo.py`]() | ✅ | Sequence-level entropy shaping |
| **GMPO** | ❌ | ✅ [`algorithms/gmpo.py`]() | ✅ | Geometric mean baseline |
| **GEPO** | ✅ | ✅ [`algorithms/gepo.py`]() | ✅ | Group-level entropy bonus |
| **Pref-GRPO** | ❌ | ☐ | ✅ | Preference-based learning |
| **L2T-GRPO** | ❌ | ☐ | ✅ | Learn-to-teach framework |
| **TreePO** | ✅ | ☐ | ✅ | Tree-structured policy optimization |
| **GPO** | ✅ | ☐ | ✅ | Information gain from critical steps |
| **GiGPO** | ✅ | ☐ | ✅ | Group-in-group hierarchical optimization |
| **Flow-GRPO** | ✅ | ☐ | ✅ | Flow matching integration |
| **GRPO-SCS** | ❌ | ☐ | ✅ | Self-consistency sampling |
| **SGPO** | ❌ | ☐ | ✅ | Advanced sampling strategies |

**Sources:**
- [`README.md:59-85`]()
- [`Papers and Summary/README.md:13-36`]()

---

## Theoretical Foundations: GRPO Base Algorithm

GRPO (Group Relative Policy Optimization) represents a **value-function-free** reinforcement learning paradigm that eliminates the need for a separate critic network, significantly simplifying the PPO pipeline while maintaining stable optimization.

### Core Mathematical Framework

#### Group-Average Baseline

For each prompt $q$, GRPO samples $G$ response sequences $\{o_1, \ldots, o_G\}$ from policy $\pi_\theta$. The relative advantage for sequence $i$ is computed as:

$$\hat{A}_i = \frac{r_i - \bar{r}}{\text{std}(\{r_1, \ldots, r_G\})}$$

where $\bar{r} = \frac{1}{G}\sum_{j=1}^G r_j$ is the group-average reward serving as the baseline.

#### PPO-Style Clipped Objective

The policy update uses a clipped surrogate objective:

$$L_{\text{GRPO}}(\theta) = \mathbb{E}_{(q,o_i) \sim \mathcal{D}} \left[ \min\left(\rho_i \hat{A}_i, \text{clip}(\rho_i, 1-\epsilon, 1+\epsilon) \hat{A}_i\right) - \beta \cdot \text{KL}(\pi_\theta || \pi_{\text{ref}})\right]$$

where $\rho_i = \frac{\pi_\theta(o_i|q)}{\pi_{\text{ref}}(o_i|q)}$ is the probability ratio and $\beta$ controls KL regularization.

#### Sequence-Level Normalization

GRPO applies normalization at the sequence level:

$$L_{\text{token}} = -\frac{1}{|o_i|} \sum_{t=1}^{|o_i|} \min\left(\rho_t \hat{A}_i, \text{clip}(\rho_t, 1-\epsilon, 1+\epsilon) \hat{A}_i\right)$$

This gives equal weight to all sequences regardless of length, which introduces the length bias that Dr.GRPO later addresses.

### Implementation Mapping

```mermaid
graph TB
    subgraph "Paper Concepts"
        GroupAvg["Group-Average<br/>Baseline r̄"]
        Advantage["Relative Advantage<br/>Âᵢ = (rᵢ - r̄)/std"]
        ClipObj["Clipped Objective<br/>min(ρÂ, clip(ρ)Â)"]
        KLTerm["KL Regularization<br/>β·KL(π||πᵣₑf)"]
    end
    
    subgraph "Code Implementation"
        GenWorker["gen_worker()<br/>algorithms/grpo.py:32-102"]
        CalcAdvantage["Advantage Calculation<br/>algorithms/grpo.py:78-84"]
        StepMethod["step() Method<br/>algorithms/grpo.py:134-164"]
        RefServer["ref_client.py<br/>Reference log probs"]
    end
    
    subgraph "Configuration"
        ConfigGRPO["configs/config_grpo.py"]
        BetaParam["beta=0.08<br/>KL coefficient"]
        ClipParam["clip_param=0.2<br/>ε for clipping"]
        NumPreQ["num_pre_Q=8<br/>Group size G"]
    end
    
    GroupAvg --> GenWorker
    Advantage --> CalcAdvantage
    ClipObj --> StepMethod
    KLTerm --> RefServer
    
    ConfigGRPO --> BetaParam
    ConfigGRPO --> ClipParam
    ConfigGRPO --> NumPreQ
    
    BetaParam --> StepMethod
    ClipParam --> StepMethod
    NumPreQ --> GenWorker
```

**Sources:**
- [`Papers and Summary/README.md:44-78`]()
- [`CODE/algorithms/grpo.py:1-164`]()
- [`CODE/configs/config_grpo.py`]()

---

## DAPO: Dynamic Sampling Policy Optimization

**Paper:** "DAPO: An Open-Source LLM Reinforcement Learning System at Scale"

DAPO addresses three critical issues in large-scale GRPO training: entropy collapse, gradient degeneration, and gradient variance.

### Key Theoretical Innovations

#### 1. Decoupled Clip (Asymmetric Bounds)

**Problem:** Symmetric clipping in GRPO causes reward skewness issues:
- High-reward samples ($\rho > 1 + \epsilon$) are prematurely truncated
- Low-reward samples ($\rho < 1 - \epsilon$) are insufficiently penalized
- This leads to gradient imbalance and entropy collapse

**Solution:** Use separate upper and lower bounds:

$$L_{\text{DAPO}} = \mathbb{E} \left[ \min\left(\rho_i A_i, \text{clip}(\rho_i, 1-\epsilon_{\text{down}}, 1+\epsilon_{\text{up}}) A_i\right) \right]$$

where typically $\epsilon_{\text{up}} > \epsilon_{\text{down}}$ (e.g., 10.0 vs 0.2).

#### 2. Dynamic Sampling

**Problem:** When all responses for a prompt are correct (accuracy = 1), all advantages become zero, leading to gradient degeneration:

$$\text{If } r_1 = r_2 = \cdots = r_G \implies \hat{A}_i = \frac{r_i - \bar{r}}{\text{std}} = \frac{0}{0} \implies \nabla_\theta L = 0$$

**Solution:** Skip prompts where all responses are fully correct or fully incorrect, maximizing the effective gradient ratio.

#### 3. Token-Level Averaging

**Problem:** GRPO's sequence-level averaging dilutes gradients from long sequences:
- Short and long sequences receive equal weight
- Long sequences accumulate more token-level noise
- Global gradient direction is biased toward short sequences

**Solution:** Average directly over all tokens in the batch:

$$L_{\text{DAPO}} = -\frac{1}{\sum_i |o_i|} \sum_{i=1}^N \sum_{t=1}^{|o_i|} \min\left(\rho_{i,t} A_i, \text{clip}(\rho_{i,t}, 1-\epsilon_{\text{down}}, 1+\epsilon_{\text{up}}) A_i\right)$$

#### 4. No Explicit KL Term

DAPO omits the explicit KL regularization term, relying on implicit distributional regularity from dynamic sampling.

### Implementation Architecture

```mermaid
graph TB
    subgraph "DAPO Paper Concepts"
        DecoupledClip["Decoupled Clip<br/>εᵤₚ=10.0, εₐₒᵥᵥₙ=0.2"]
        DynSample["Dynamic Sampling<br/>Skip acc=0 or acc=1"]
        TokenAvg["Token-Level Averaging<br/>1/Σ|oᵢ| Σ loss"]
        NoKL["No KL Term<br/>Implicit regularization"]
    end
    
    subgraph "DAPO Implementation"
        DAPOClass["Algorithm<br/>algorithms/dapo.py"]
        DAPOConfig["Config<br/>configs/config_dapo.py"]
        
        GenWorkerDAPO["gen_worker()<br/>dapo.py:34-118"]
        StepDAPO["step()<br/>dapo.py:120-159"]
        
        SkipLogic["Dynamic Skip Logic<br/>dapo.py:82-96"]
        ClipBounds["eps_up, eps_down<br/>config_dapo.py:17-18"]
        TokenMean["masked_mean(axis=-1)<br/>dapo.py:143-148"]
    end
    
    subgraph "Configuration Values"
        EpsUp["eps_up=10.0"]
        EpsDown["eps_down=0.2"]
        Beta["beta=0.0<br/>(no KL)"]
    end
    
    DecoupledClip --> ClipBounds
    DynSample --> SkipLogic
    TokenAvg --> TokenMean
    NoKL --> Beta
    
    DAPOConfig --> EpsUp
    DAPOConfig --> EpsDown
    DAPOConfig --> Beta
    
    EpsUp --> StepDAPO
    EpsDown --> StepDAPO
```

**Sources:**
- [`Papers and Summary/README.md:81-165`]()
- [`CODE/algorithms/dapo.py:1-159`]()
- [`CODE/configs/config_dapo.py:1-27`]()

---

## Dr.GRPO: Debiased Relative GRPO

**Paper:** "Understanding R1-Zero-Like Training: A Critical Perspective"

Dr.GRPO identifies and corrects systematic biases in GRPO's normalization strategy.

### Identified Biases and Solutions

#### 1. Response-Length Bias

**Problem:** GRPO divides by sequence length $|o_i|$, overemphasizing short responses:

$$L_{\text{GRPO}} = -\frac{1}{|o_i|} \sum_{t=1}^{|o_i|} (\cdots)$$

A short correct response receives disproportionately high gradient updates compared to a long correct response with identical reward.

**Solution:** Use fixed constant averaging instead of `mask.sum(axis=dim)`:

$$L_{\text{Dr.GRPO}} = -\frac{1}{C} \sum_{t=1}^{|o_i|} (\cdots)$$

where $C$ is a fixed constant (e.g., generation budget).

#### 2. Question-Difficulty Bias

**Problem:** GRPO divides by group-level standard deviation:

$$\hat{A}_i = \frac{r_i - \bar{r}}{\text{std}(\{r_1, \ldots, r_G\})}$$

Easy questions (low variance in rewards) get disproportionately higher advantage magnitudes, leading to over-optimization on easy samples.

**Solution:** Remove std normalization entirely:

$$\hat{A}_i = r_i - \bar{r}$$

#### Unbiased PPO Objective

The final Dr.GRPO objective is a pure PPO-style formulation:

$$L_{\text{Dr.GRPO}}(\theta) = \mathbb{E}\left[\min\left(\rho_i (r_i - \bar{r}), \text{clip}(\rho_i, 1-\epsilon, 1+\epsilon) (r_i - \bar{r})\right)\right]$$

This recovers an unbiased Monte Carlo advantage estimator using the group-average as baseline.

### Implementation Comparison

```mermaid
graph TB
    subgraph "GRPO Normalization (Biased)"
        GRPOSeqLen["Sequence-level:<br/>1/|oᵢ| Σ loss"]
        GRPOStd["Std normalization:<br/>(rᵢ - r̄)/std"]
        GRPOBias1["→ Length Bias"]
        GRPOBias2["→ Difficulty Bias"]
    end
    
    subgraph "Dr.GRPO Normalization (Unbiased)"
        DrFixed["Fixed constant:<br/>1/C Σ loss"]
        DrNoStd["No std norm:<br/>rᵢ - r̄"]
        DrUnbiased["→ Unbiased<br/>Advantage"]
    end
    
    subgraph "Code Implementations"
        GRPOImpl["algorithms/grpo.py:149-151<br/>masked_mean(axis=1)"]
        DrImpl["algorithms/drgrpo.py:150-152<br/>sum() / constant"]
        
        GRPOAdv["grpo.py:78-84<br/>(rewards - mean)/std"]
        DrAdv["drgrpo.py:79-83<br/>rewards - mean"]
    end
    
    GRPOSeqLen --> GRPOBias1
    GRPOStd --> GRPOBias2
    
    DrFixed --> DrUnbiased
    DrNoStd --> DrUnbiased
    
    GRPOSeqLen --> GRPOImpl
    DrFixed --> DrImpl
    GRPOStd --> GRPOAdv
    DrNoStd --> DrAdv
```

**Sources:**
- [`Papers and Summary/README.md:169-222`]()
- [`CODE/algorithms/drgrpo.py:1-156`]()
- [`CODE/algorithms/grpo.py:78-84`]() (comparison)

---

## Entropy-Shaping Variants: GTPO and GSPO

### GTPO: Token-Level Entropy Shaping

GTPO adds token-level entropy regularization to encourage exploration during reasoning:

$$L_{\text{GTPO}} = L_{\text{base}} + \alpha_1 \cdot H_{\text{token}}^{\text{pos}} + \alpha_2 \cdot H_{\text{token}}^{\text{neg}}$$

where:
- $H_{\text{token}}^{\text{pos}}$ is entropy for positive-advantage tokens
- $H_{\text{token}}^{\text{neg}}$ is entropy for negative-advantage tokens
- $\alpha_1, \alpha_2$ are entropy coefficients (typically 0.1, 0.2)

**Implementation:** [`algorithms/gtpo.py:119-133`]() computes per-token entropy and applies differential weighting based on advantage sign.

### GSPO: Sequence-Level Entropy Shaping

GSPO operates at the sequence level with separate rewards for positive/negative samples:

$$L_{\text{GSPO}} = \beta_1 \cdot L_{\text{positive}} + \beta_2 \cdot L_{\text{negative}} + \gamma \cdot H_{\text{sequence}}$$

**Key Innovation:** Split reward processing:
- Positive rewards ($r > 0$): Encourage with $\beta_1$
- Negative rewards ($r \leq 0$): Suppress with $\beta_2$
- Sequence entropy: Global exploration bonus with $\gamma$

**Implementation:** [`algorithms/gspo.py:60-80`]() separates rewards by sign and [`gspo.py:119-133`]() applies differential optimization.

**Sources:**
- [`CODE/algorithms/gtpo.py:1-139`]()
- [`CODE/algorithms/gspo.py:1-139`]()
- [`Papers and Summary/README.md`]() (algorithm descriptions)

---

## Additional Variants: Specialized Approaches

### TreePO: Tree-Structured Policy Optimization

**Key Concept:** Optimize over tree-structured reasoning trajectories rather than linear sequences. Each node in the tree represents a reasoning step with multiple possible branches.

**Paper:** [`Papers and Summary/TreePO.pdf`]()

### GPO: Learning from Critical Steps

**Key Concept:** Identify and prioritize critical reasoning steps using information gain metrics. Focuses optimization on steps that have the highest impact on final answer correctness.

**Paper:** [`Papers and Summary/GPO.pdf`]()

### GiGPO: Group-in-Group Policy Optimization

**Key Concept:** Hierarchical grouping where responses are first grouped by question difficulty, then by reward within groups. Addresses both inter-question and intra-question variance.

**Paper:** [`Papers and Summary/GiGPO.pdf`]()

### Flow-GRPO: Flow Matching Integration

**Key Concept:** Combines GRPO with flow matching models for improved generation quality in continuous domains (e.g., image generation, video generation).

**Paper:** [`Papers and Summary/Flow-GRPO.pdf`]()

### GMPO: Geometric Mean Policy Optimization

**Key Concept:** Uses geometric mean instead of arithmetic mean for baseline computation:

$$\bar{r}_{\text{geometric}} = \left(\prod_{i=1}^G r_i\right)^{1/G}$$

This provides more robust baseline estimation when reward distributions are skewed.

**Implementation:** [`algorithms/gmpo.py`]()

### GEPO: Group Entropy Policy Optimization

**Key Concept:** Adds group-level entropy bonus to encourage diversity across all responses in a group:

$$L_{\text{GEPO}} = L_{\text{GRPO}} + \lambda \cdot H_{\text{group}}(\{o_1, \ldots, o_G\})$$

**Implementation:** [`algorithms/gepo.py`]()

**Sources:**
- [`Papers and Summary/TreePO.pdf`]()
- [`Papers and Summary/GPO.pdf`]()
- [`Papers and Summary/GiGPO.pdf`]()
- [`Papers and Summary/Flow-GRPO.pdf`]()
- [`README.md:59-81`]()

---

## Theoretical Comparison Matrix

### Normalization Strategies

| Algorithm | Sequence-Level | Std Normalization | Averaging Strategy |
|-----------|---------------|-------------------|-------------------|
| **GRPO** | ✓ (1/\|oᵢ\|) | ✓ (r-μ)/σ | Sequence then batch |
| **DAPO** | ✗ | ✓ (r-μ)/σ | Direct token averaging |
| **Dr.GRPO** | ✗ (1/C) | ✗ (r-μ only) | Fixed constant |
| **GTPO** | ✓ | ✓ | Sequence then batch |
| **GSPO** | ✓ | ✓ | Split by reward sign |

### Clipping and Regularization

| Algorithm | Clipping Strategy | KL Regularization | Entropy Bonus |
|-----------|------------------|-------------------|---------------|
| **GRPO** | Symmetric (ε=0.2) | ✓ (β=0.08) | ✗ |
| **DAPO** | Asymmetric (εᵤₚ=10.0, εₐₒᵥᵥₙ=0.2) | ✗ | ✗ |
| **Dr.GRPO** | Symmetric (ε=0.2) | ✓ (β=0.08) | ✗ |
| **GTPO** | Symmetric | ✓ | ✓ Token-level |
| **GSPO** | Symmetric | ✓ | ✓ Sequence-level |
| **GEPO** | Symmetric | ✓ | ✓ Group-level |

### Sampling Strategies

| Algorithm | Dynamic Sampling | Group Size | Special Handling |
|-----------|-----------------|------------|------------------|
| **GRPO** | ✗ | Fixed (G=8) | None |
| **DAPO** | ✓ (skip acc=0,1) | Fixed (G=8) | Gradient degeneration prevention |
| **Dr.GRPO** | ✗ | Fixed (G=8) | None |
| **TreePO** | N/A | Variable | Tree-structured |
| **GPO** | ✓ (critical steps) | Fixed | Information gain weighting |

**Sources:**
- [`Papers and Summary/README.md:39-222`]()
- [`CODE/algorithms/`]() (all algorithm implementations)

---

## Mathematical Formulation Summary

### Base GRPO Objective

$$\mathcal{L}_{\text{GRPO}}(\theta) = \mathbb{E}_{q \sim \mathcal{D}, \{o_i\}_{i=1}^G \sim \pi_\theta(\cdot|q)} \left[ -\frac{1}{G} \sum_{i=1}^G \frac{1}{|o_i|} \sum_{t=1}^{|o_i|} \min\left(\rho_{i,t} \hat{A}_i, \text{clip}(\rho_{i,t}, 1-\epsilon, 1+\epsilon) \hat{A}_i\right) + \beta \cdot \text{KL}(\pi_\theta || \pi_{\text{ref}}) \right]$$

Where:
- $\rho_{i,t} = \frac{\pi_\theta(o_{i,t}|q, o_{i,<t})}{\pi_{\text{ref}}(o_{i,t}|q, o_{i,<t})}$ is the per-token probability ratio
- $\hat{A}_i = \frac{r_i - \frac{1}{G}\sum_{j=1}^G r_j}{\text{std}(\{r_1, \ldots, r_G\})}$ is the standardized advantage
- $\epsilon$ is the clip parameter (default 0.2)
- $\beta$ is the KL coefficient (default 0.08)

### DAPO Objective

$$\mathcal{L}_{\text{DAPO}}(\theta) = \mathbb{E}_{\text{dynamic}} \left[ -\frac{1}{\sum_i |o_i|} \sum_{i=1}^N \sum_{t=1}^{|o_i|} \min\left(\rho_{i,t} \hat{A}_i, \text{clip}(\rho_{i,t}, 1-\epsilon_{\text{down}}, 1+\epsilon_{\text{up}}) \hat{A}_i\right) \right]$$

Where:
- $\mathbb{E}_{\text{dynamic}}$ denotes expectation over dynamically filtered samples (excluding acc=0,1 groups)
- $\epsilon_{\text{up}} = 10.0$, $\epsilon_{\text{down}} = 0.2$
- No explicit KL term

### Dr.GRPO Objective

$$\mathcal{L}_{\text{Dr.GRPO}}(\theta) = \mathbb{E} \left[ -\frac{1}{C} \sum_{i=1}^G \sum_{t=1}^{|o_i|} \min\left(\rho_{i,t} (r_i - \bar{r}), \text{clip}(\rho_{i,t}, 1-\epsilon, 1+\epsilon) (r_i - \bar{r})\right) + \beta \cdot \text{KL}(\pi_\theta || \pi_{\text{ref}}) \right]$$

Where:
- $C$ is a fixed constant (not sequence-dependent)
- No std normalization: advantage is simply $r_i - \bar{r}$

### Entropy-Shaped Variants

**GTPO:**
$$\mathcal{L}_{\text{GTPO}}(\theta) = \mathcal{L}_{\text{GRPO}}(\theta) + \alpha_1 \sum_{A_i > 0} H(\pi_\theta(\cdot|q, o_{<t})) + \alpha_2 \sum_{A_i \leq 0} H(\pi_\theta(\cdot|q, o_{<t}))$$

**GSPO:**
$$\mathcal{L}_{\text{GSPO}}(\theta) = \beta_1 \mathcal{L}^{+}(\theta) + \beta_2 \mathcal{L}^{-}(\theta) + \gamma H_{\text{seq}}(\pi_\theta)$$

Where $\mathcal{L}^{+}$ operates on positive-reward samples and $\mathcal{L}^{-}$ on negative-reward samples.

**Sources:**
- [`Papers and Summary/README.md:64-67`]() (GRPO objective)
- [`Papers and Summary/README.md:150-152`]() (DAPO objective)
- [`Papers and Summary/README.md:208-211`]() (Dr.GRPO objective)

---

## Evolution Timeline and Research Trajectory

```mermaid
graph LR
    subgraph "2024 Q1-Q2: Foundation"
        GRPO["GRPO<br/>DeepSeekMath<br/>━━━━━━━━━<br/>Value-free RL<br/>Group baseline"]
    end
    
    subgraph "2024 Q3: Optimization"
        DAPO["DAPO<br/>━━━━━━━━━<br/>Decoupled clip<br/>Dynamic sampling<br/>Token averaging"]
        DrGRPO["Dr.GRPO<br/>━━━━━━━━━<br/>Remove biases<br/>Unbiased PPO"]
    end
    
    subgraph "2024 Q4: Exploration"
        GTPO["GTPO<br/>━━━━━━━━━<br/>Token entropy"]
        GSPO["GSPO<br/>━━━━━━━━━<br/>Sequence entropy"]
        GMPO["GMPO<br/>━━━━━━━━━<br/>Geometric mean"]
        GEPO["GEPO<br/>━━━━━━━━━<br/>Group entropy"]
    end
    
    subgraph "2025: Specialization"
        TreePO["TreePO<br/>━━━━━━━━━<br/>Tree structure"]
        GPO["GPO<br/>━━━━━━━━━<br/>Critical steps"]
        GiGPO["GiGPO<br/>━━━━━━━━━<br/>Hierarchical"]
        FlowGRPO["Flow-GRPO<br/>━━━━━━━━━<br/>Flow matching"]
    end
    
    GRPO --> DAPO
    GRPO --> DrGRPO
    GRPO --> GTPO
    GRPO --> GSPO
    GRPO --> GMPO
    GRPO --> GEPO
    
    DAPO -.->|Inspires| TreePO
    DrGRPO -.->|Inspires| GPO
    GSPO -.->|Inspires| GiGPO
    GMPO -.->|Inspires| FlowGRPO
```

### Research Motivation Chain

1. **GRPO (Base)** → Established value-free RL for LLMs using group baselines
2. **DAPO** → Addressed large-scale training issues: entropy collapse, gradient degeneration
3. **Dr.GRPO** → Identified and corrected systematic normalization biases
4. **Entropy Variants (GTPO/GSPO/GEPO)** → Added exploration mechanisms for complex reasoning
5. **Specialized Extensions** → Adapted core concepts to specific domains (tree search, critical steps, hierarchical groups, flow models)

**Sources:**
- [`Papers and Summary/README.md:1-225`]()
- [`README.md:10-26`]() (update timeline)

---

## Relationship to Code Implementation

### Algorithm Class Hierarchy

```mermaid
graph TB
    subgraph "Paper Concepts"
        PaperGRPO["GRPO Paper<br/>Group baseline + PPO"]
        PaperDAPO["DAPO Paper<br/>Decoupled + dynamic"]
        PaperDr["Dr.GRPO Paper<br/>Unbiased normalization"]
    end
    
    subgraph "Algorithm Classes"
        AlgoGRPO["Algorithm<br/>algorithms/grpo.py"]
        AlgoDAPO["Algorithm<br/>algorithms/dapo.py"]
        AlgoDr["Algorithm<br/>algorithms/drgrpo.py"]
        
        InitGRPO["__init__()<br/>grpo.py:17-30"]
        GenGRPO["gen_worker()<br/>grpo.py:32-102"]
        StepGRPO["step()<br/>grpo.py:134-164"]
        
        InitDAPO["__init__()<br/>dapo.py:17-32"]
        GenDAPO["gen_worker()<br/>dapo.py:34-118"]
        StepDAPO["step()<br/>dapo.py:120-159"]
    end
    
    subgraph "Configuration"
        ConfigBase["configs/config_grpo.py<br/>configs/config_dapo.py<br/>configs/config_drgrpo.py"]
        
        ConfigClass["Config dataclass"]
        MakeDSConfig["make_ds_config()"]
    end
    
    subgraph "Training Integration"
        TrainPy["train.py:41-51<br/>Dynamic import"]
        ImportLib["importlib.import_module"]
    end
    
    PaperGRPO -.->|Implements| AlgoGRPO
    PaperDAPO -.->|Implements| AlgoDAPO
    PaperDr -.->|Implements| AlgoDr
    
    AlgoGRPO --> InitGRPO
    AlgoGRPO --> GenGRPO
    AlgoGRPO --> StepGRPO
    
    AlgoDAPO --> InitDAPO
    AlgoDAPO --> GenDAPO
    AlgoDAPO --> StepDAPO
    
    ConfigBase --> ConfigClass
    ConfigBase --> MakeDSConfig
    
    TrainPy --> ImportLib
    ImportLib -.->|Loads| AlgoGRPO
    ImportLib -.->|Loads| AlgoDAPO
    ImportLib -.->|Loads| ConfigBase
```

### Paper-to-Code Mapping Table

| Paper Concept | Mathematical Symbol | Code Location | Configuration Parameter |
|--------------|-------------------|---------------|------------------------|
| Group size | $G$ | `gen_worker()` loop | `config.num_pre_Q` (default: 8) |
| Clip parameter | $\epsilon$ | `step()` clipping | `config.clip_param` (default: 0.2) |
| KL coefficient | $\beta$ | KL penalty term | `config.beta` (default: 0.08) |
| Probability ratio | $\rho_t$ | `per_token_logps` | Computed in `step()` |
| Advantage | $\hat{A}_i$ | `advantages` | Computed in `gen_worker()` |
| Decoupled upper bound | $\epsilon_{\text{up}}$ | `step()` clipping | `config.eps_up` (DAPO: 10.0) |
| Decoupled lower bound | $\epsilon_{\text{down}}$ | `step()` clipping | `config.eps_down` (DAPO: 0.2) |
| Token entropy | $H_{\text{token}}$ | `step()` computation | `config.alpha1`, `config.alpha2` (GTPO) |
| Sequence entropy | $H_{\text{seq}}$ | `step()` computation | `config.beta1`, `config.beta2` (GSPO) |

**Sources:**
- [`CODE/train.py:41-51`]()
- [`CODE/algorithms/grpo.py:1-164`]()
- [`CODE/algorithms/dapo.py:1-159`]()
- [`CODE/configs/config_grpo.py`]()
- [`CODE/configs/config_dapo.py`]()

---

## Further Reading and Resources

### Primary Papers

1. **GRPO**: "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models" - [`Papers and Summary/GRPO.pdf`]()
2. **DAPO**: "DAPO: An Open-Source LLM Reinforcement Learning System at Scale" - [`Papers and Summary/DAPO.pdf`]()
3. **Dr.GRPO**: "Understanding R1-Zero-Like Training: A Critical Perspective" - [`Papers and Summary/DrGRPO.pdf`]()

### Extended Variants

4. **TreePO**: [`Papers and Summary/TreePO.pdf`]()
5. **GPO**: [`Papers and Summary/GPO.pdf`]()
6. **GiGPO**: [`Papers and Summary/GiGPO.pdf`]()
7. **Flow-GRPO**: [`Papers and Summary/Flow-GRPO.pdf`]()
8. **GSPO/GRPO-S**: [`Papers and Summary/GRPO-S.pdf`]()

### Detailed Summaries

For detailed mathematical derivations, training procedures, and experimental results, see:
- [`Papers and Summary/README.md:44-225`]() - Comprehensive summaries of GRPO, DAPO, and Dr.GRPO with equations, training procedures, and run commands

**Sources:**
- [`Papers and Summary/`]() (directory)
- [`Papers and Summary/README.md:1-225`]()
- [`README.md:123-130`]()

---

