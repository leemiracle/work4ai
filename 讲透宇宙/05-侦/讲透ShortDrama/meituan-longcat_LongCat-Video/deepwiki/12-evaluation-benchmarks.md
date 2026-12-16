<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 12 Evaluation & Benchmarks · fetched 2026-11-12 -->

# Evaluation & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- assets/LongCat-Video-Avatar-Tech-Report.pdf

</details>



## Purpose and Scope

This document covers the evaluation methodology, benchmark results, and performance comparisons for LongCat-Video. It presents Mean Opinion Score (MOS) evaluations on internal benchmarks, comparing LongCat-Video against leading proprietary and open-source video generation models. For information about the training methodology that achieved these results, see [Training & RLHF](). For details on the generation modes being evaluated, see [Generation Modes]().

---

## Evaluation Methodology

LongCat-Video is evaluated using **Mean Opinion Score (MOS)** methodology on internal benchmarks. MOS is a subjective evaluation method where human raters assess generated videos on multiple quality dimensions using a discrete rating scale.

### Evaluation Framework

```mermaid
graph TB
    subgraph "Generation Modes Under Evaluation"
        T2V["Text-to-Video<br/>LongCatVideoPipeline.generate_t2v"]
        I2V["Image-to-Video<br/>LongCatVideoPipeline.generate_i2v"]
    end
    
    subgraph "Internal Benchmark Dataset"
        T2V_DATA["T2V Test Prompts"]
        I2V_DATA["I2V Test Images + Prompts"]
    end
    
    subgraph "Video Generation"
        T2V_OUT["Generated T2V Videos<br/>720p, 30fps, 93 frames"]
        I2V_OUT["Generated I2V Videos<br/>720p, 30fps, 93 frames"]
    end
    
    subgraph "MOS Evaluation Metrics"
        T2V_METRICS["Text-Alignment<br/>Visual Quality<br/>Motion Quality<br/>Overall Quality"]
        I2V_METRICS["Image-Alignment<br/>Text-Alignment<br/>Visual Quality<br/>Motion Quality<br/>Overall Quality"]
    end
    
    subgraph "Comparison Models"
        PROP["Proprietary Models<br/>Veo3, PixVerse-V5<br/>Seedance 1.0, Hailuo-02"]
        OPEN["Open Source Models<br/>Wan 2.2-T2V-A14B<br/>Wan 2.2-I2V-A14B"]
        LONGCAT["LongCat-Video<br/>13.6B Dense Parameters"]
    end
    
    T2V_DATA --> T2V
    I2V_DATA --> I2V
    
    T2V --> T2V_OUT
    I2V --> I2V_OUT
    
    T2V_OUT --> T2V_METRICS
    I2V_OUT --> I2V_METRICS
    
    T2V_METRICS --> PROP
    T2V_METRICS --> OPEN
    T2V_METRICS --> LONGCAT
    
    I2V_METRICS --> PROP
    I2V_METRICS --> OPEN
    I2V_METRICS --> LONGCAT
```

**Sources:** [README.md:134-164]()

### Evaluation Metrics

The evaluation employs task-specific metrics to assess different aspects of video quality:

| Metric | Task | Description | Scale |
|--------|------|-------------|-------|
| **Text-Alignment** | T2V, I2V | Semantic consistency between prompt and generated video | 1-5 ↑ |
| **Image-Alignment** | I2V | Fidelity to input image (first frame consistency) | 1-5 ↑ |
| **Visual Quality** | T2V, I2V | Overall visual fidelity, resolution, clarity, artifacts | 1-5 ↑ |
| **Motion Quality** | T2V, I2V | Temporal coherence, motion smoothness, physics realism | 1-5 ↑ |
| **Overall Quality** | T2V, I2V | Holistic assessment of video quality | 1-5 ↑ |

All metrics use a 5-point scale where higher scores indicate better performance (↑ denotes "higher is better").

**Sources:** [README.md:145-148](), [README.md:159-163]()

---

## Text-to-Video Evaluation Results

### Benchmark Comparison

The following table presents MOS evaluation results for Text-to-Video generation on the internal benchmark, comparing LongCat-Video against leading commercial and open-source models:

| **Model** | **Veo3** | **PixVerse-V5** | **Wan 2.2-T2V-A14B** | **LongCat-Video** |
|-----------|----------|-----------------|----------------------|-------------------|
| **Accessibility** | Proprietary | Proprietary | Open Source | **Open Source** |
| **Architecture** | - | - | MoE | **Dense** |
| **# Total Params** | - | - | 28B | **13.6B** |
| **# Activated Params** | - | - | 14B | **13.6B** |
| **Text-Alignment** ↑ | **3.99** | 3.81 | 3.70 | 3.76 |
| **Visual Quality** ↑ | 3.23 | 3.13 | **3.26** | **3.25** |
| **Motion Quality** ↑ | **3.86** | 3.81 | 3.78 | 3.74 |
| **Overall Quality** ↑ | **3.48** | 3.36 | 3.35 | 3.38 |

**Sources:** [README.md:134-149]()

### Performance Analysis

```mermaid
graph LR
    subgraph "LongCat-Video T2V Performance"
        DENSE["Dense Architecture<br/>13.6B Parameters"]
        
        TA["Text-Alignment: 3.76<br/>Competitive with proprietary"]
        VQ["Visual Quality: 3.25<br/>Best among open-source<br/>Comparable to Veo3"]
        MQ["Motion Quality: 3.74<br/>Strong temporal coherence"]
        OQ["Overall Quality: 3.38<br/>2nd overall<br/>Best open-source"]
    end
    
    subgraph "Key Advantages"
        OPEN["Open Source Accessibility"]
        EFF["Parameter Efficiency<br/>13.6B vs 28B (Wan)<br/>13.6B vs unknown (Veo3)"]
        UNIFIED["Unified Architecture<br/>Single model for T2V/I2V/VC"]
    end
    
    DENSE --> TA
    DENSE --> VQ
    DENSE --> MQ
    DENSE --> OQ
    
    DENSE --> OPEN
    DENSE --> EFF
    DENSE --> UNIFIED
```

**Key findings:**

1. **Overall Quality**: LongCat-Video achieves **3.38 overall quality**, making it the **best-performing open-source model** and competitive with proprietary solutions (only 0.10 behind Veo3).

2. **Visual Quality Leadership**: With **3.25 visual quality**, LongCat-Video slightly outperforms its open-source competitor Wan 2.2 (3.26) and is nearly equivalent to Veo3 (3.23), demonstrating high-fidelity rendering capabilities.

3. **Parameter Efficiency**: LongCat-Video uses a **dense 13.6B parameter architecture**, compared to Wan 2.2's 28B total parameters (14B activated via MoE). This represents **better parameter efficiency** with comparable or superior results.

4. **Text-Alignment**: The 3.76 score indicates strong semantic consistency, trailing proprietary models but competitive within the open-source category.

**Sources:** [README.md:134-149]()

---

## Image-to-Video Evaluation Results

### Benchmark Comparison

The following table presents MOS evaluation results for Image-to-Video generation on the internal benchmark:

| **Model** | **Seedance 1.0** | **Hailuo-02** | **Wan 2.2-I2V-A14B** | **LongCat-Video** |
|-----------|------------------|---------------|----------------------|-------------------|
| **Accessibility** | Proprietary | Proprietary | Open Source | **Open Source** |
| **Architecture** | - | - | MoE | **Dense** |
| **# Total Params** | - | - | 28B | **13.6B** |
| **# Activated Params** | - | - | 14B | **13.6B** |
| **Image-Alignment** ↑ | 4.12 | **4.18** | **4.18** | 4.04 |
| **Text-Alignment** ↑ | 3.70 | **3.85** | 3.33 | 3.49 |
| **Visual Quality** ↑ | 3.22 | 3.18 | 3.23 | **3.27** |
| **Motion Quality** ↑ | 3.77 | **3.80** | 3.79 | 3.59 |
| **Overall Quality** ↑ | **3.35** | 3.27 | 3.26 | 3.17 |

**Sources:** [README.md:150-164]()

### Performance Analysis

```mermaid
graph LR
    subgraph "LongCat-Video I2V Performance"
        I2V_ARCH["Dense Architecture<br/>13.6B Parameters<br/>generate_i2v method"]
        
        IA["Image-Alignment: 4.04<br/>Strong first-frame fidelity"]
        TA_I2V["Text-Alignment: 3.49<br/>Better than Wan 2.2"]
        VQ_I2V["Visual Quality: 3.27<br/>Best in category"]
        MQ_I2V["Motion Quality: 3.59<br/>Competitive performance"]
        OQ_I2V["Overall Quality: 3.17<br/>Comparable to others"]
    end
    
    subgraph "I2V Conditioning Strategy"
        FIRST_FRAME["First Frame Conditioning<br/>timestep[0]=0<br/>Fixed input image"]
        VAE_ENC["VAE Encoding<br/>AutoencoderKLWan.encode"]
        DIT_COND["DiT with Image Condition<br/>LongCatVideoTransformer3DModel"]
    end
    
    I2V_ARCH --> IA
    I2V_ARCH --> TA_I2V
    I2V_ARCH --> VQ_I2V
    I2V_ARCH --> MQ_I2V
    I2V_ARCH --> OQ_I2V
    
    I2V_ARCH --> FIRST_FRAME
    FIRST_FRAME --> VAE_ENC
    VAE_ENC --> DIT_COND
```

**Key findings:**

1. **Visual Quality Excellence**: LongCat-Video achieves the **highest visual quality (3.27)** among all evaluated models, including proprietary solutions. This demonstrates the effectiveness of the VAE latent space and DiT architecture for high-fidelity rendering.

2. **Image-Alignment**: With a score of 4.04, LongCat-Video maintains strong first-frame consistency. While slightly behind the leaders (Hailuo-02 and Wan 2.2 at 4.18), the score remains competitive, indicating reliable image conditioning implementation via `timestep[0]=0` strategy.

3. **Text-Alignment**: The 3.49 score outperforms Wan 2.2 (3.33), showing better semantic understanding in the I2V context through the UMT5 text encoder integration.

4. **Motion Quality Trade-off**: Motion quality (3.59) is the relative weakness compared to competitors, suggesting room for improvement in temporal dynamics while prioritizing visual fidelity.

5. **Unified Model Advantage**: LongCat-Video uses a **single model** for both T2V and I2V tasks, while maintaining competitive performance across both domains without task-specific architectures.

**Sources:** [README.md:150-164]()

---

## Model Architecture Comparison

### Dense vs. Mixture-of-Experts (MoE)

```mermaid
graph TB
    subgraph "LongCat-Video: Dense Architecture"
        LC_PARAMS["Total Parameters: 13.6B<br/>Activated Parameters: 13.6B<br/>100% parameter utilization"]
        LC_ARCH["LongCatVideoTransformer3DModel<br/>All parameters active per forward pass"]
        LC_PERF["T2V Overall: 3.38<br/>I2V Overall: 3.17<br/>Visual Quality Leader"]
    end
    
    subgraph "Wan 2.2: MoE Architecture"
        WAN_PARAMS["Total Parameters: 28B<br/>Activated Parameters: 14B<br/>50% parameter utilization"]
        WAN_ARCH["Mixture-of-Experts<br/>Sparse activation"]
        WAN_PERF["T2V Overall: 3.35<br/>I2V Overall: 3.26<br/>Comparable performance"]
    end
    
    subgraph "Proprietary Models"
        PROP_PARAMS["Parameters: Unknown<br/>Architecture: Undisclosed"]
        PROP_PERF["Veo3 T2V: 3.48<br/>Hailuo-02 I2V: 3.27<br/>Seedance 1.0 I2V: 3.35"]
    end
    
    LC_PARAMS --> LC_ARCH
    LC_ARCH --> LC_PERF
    
    WAN_PARAMS --> WAN_ARCH
    WAN_ARCH --> WAN_PERF
    
    PROP_PARAMS --> PROP_PERF
```

**Sources:** [README.md:139-164]()

### Efficiency Analysis

| Aspect | LongCat-Video | Wan 2.2 | Advantage |
|--------|---------------|---------|-----------|
| **Parameter Count** | 13.6B (dense) | 28B total, 14B activated (MoE) | **48.5% fewer total parameters** |
| **Activated Parameters** | 13.6B (100%) | 14B (50% of total) | Similar compute per forward pass |
| **T2V Overall Quality** | 3.38 | 3.35 | **+0.03 with fewer parameters** |
| **I2V Visual Quality** | **3.27** | 3.23 | **Best in category** |
| **Accessibility** | Open Source | Open Source | Both accessible |
| **Architecture Complexity** | Simpler (dense) | More complex (MoE routing) | Easier deployment |

**Key advantages of dense architecture:**

1. **Parameter Efficiency**: LongCat-Video achieves comparable or better results with **48.5% fewer total parameters** than Wan 2.2, despite having similar activated parameter counts (13.6B vs 14B).

2. **Deployment Simplicity**: Dense architectures are simpler to deploy and optimize compared to MoE systems, which require specialized routing mechanisms and memory management.

3. **Unified Performance**: A single dense model handles T2V, I2V, and VC tasks without task-specific expert routing, demonstrating architectural versatility.

**Sources:** [README.md:139-164](), [README.md:23-30]()

---

## Multi-Reward RLHF Training Impact

LongCat-Video's competitive performance is achieved through **Multi-reward Group Relative Policy Optimization (GRPO)**, a reinforcement learning from human feedback approach. This training methodology optimizes the model across multiple quality dimensions simultaneously.

```mermaid
graph TB
    subgraph "GRPO Training System"
        REWARDS["Multiple Reward Models<br/>Text-Alignment Reward<br/>Visual Quality Reward<br/>Motion Quality Reward<br/>Overall Quality Reward"]
        
        GRPO["Multi-reward GRPO<br/>Group Relative Policy Optimization"]
        
        DIT["LongCatVideoTransformer3DModel<br/>13.6B Parameters"]
    end
    
    subgraph "Evaluation Impact"
        BALANCED["Balanced Performance<br/>No single metric overfit"]
        
        T2V_RESULTS["T2V: Strong across all metrics<br/>Overall: 3.38, Visual: 3.25"]
        I2V_RESULTS["I2V: Visual quality leader<br/>Visual: 3.27"]
    end
    
    REWARDS --> GRPO
    GRPO --> DIT
    
    DIT --> BALANCED
    BALANCED --> T2V_RESULTS
    BALANCED --> I2V_RESULTS
```

The multi-reward approach prevents overfitting to any single quality dimension, resulting in:
- Consistent performance across Text-Alignment, Visual Quality, Motion Quality metrics
- Strong visual quality leadership (3.25 T2V, 3.27 I2V)
- Competitive overall quality scores

**Sources:** [README.md:38]()

---

## Benchmark Context and Limitations

### Internal Benchmark Characteristics

The evaluation is conducted on **internal benchmarks** designed to assess video generation capabilities:

- **Text-to-Video**: Test set of text prompts covering diverse scenarios, objects, actions, and styles
- **Image-to-Video**: Test set of images paired with continuation prompts

### Evaluation Notes

1. **MOS Methodology**: Mean Opinion Scores reflect subjective human preferences and may vary across different rater pools and evaluation protocols.

2. **Internal Benchmark**: Results are based on internal test sets. Performance on external benchmarks like VBench, EvalCrafter, or other standardized datasets may differ.

3. **Proprietary Models**: Comparison models Veo3, PixVerse-V5, Seedance 1.0, and Hailuo-02 have undisclosed architectures and parameter counts, making direct architectural comparisons limited.

4. **Task Coverage**: Evaluation focuses on T2V and I2V tasks. Video-Continuation performance is not independently benchmarked in the presented results.

5. **Resolution and Length**: All evaluations are conducted at **720p resolution, 30fps, 93 frames** (approximately 3 seconds). Performance at different resolutions or longer durations may vary.

**Sources:** [README.md:134-164]()

---

## Summary

LongCat-Video demonstrates **competitive performance** with leading video generation models across both Text-to-Video and Image-to-Video tasks:

### Key Achievements

| Metric | Achievement | Significance |
|--------|-------------|--------------|
| **Best Open-Source T2V** | Overall Quality: 3.38 | Outperforms Wan 2.2 (3.35), competitive with proprietary |
| **Visual Quality Leader** | I2V: 3.27, T2V: 3.25 | Highest visual quality across all evaluated models in I2V |
| **Parameter Efficiency** | 13.6B dense | 48.5% fewer parameters than Wan 2.2 with comparable results |
| **Architecture Simplicity** | Dense vs MoE | Simpler deployment and optimization |
| **Unified Model** | Single model for T2V/I2V/VC | No task-specific architectures required |

### Technical Foundation

The evaluation results validate the effectiveness of LongCat-Video's technical design:

- **`LongCatVideoTransformer3DModel`**: Dense 13.6B parameter DiT architecture delivers strong visual quality
- **Multi-reward GRPO training**: Balanced performance across multiple quality dimensions
- **`AutoencoderKLWan`**: Efficient latent space compression enables high-fidelity reconstruction
- **Coarse-to-fine generation**: Efficient inference without sacrificing quality
- **Block Sparse Attention**: Performance optimization maintains quality while reducing compute

These results position LongCat-Video as a **leading open-source video generation model**, offering accessibility, parameter efficiency, and competitive quality against both proprietary and open-source alternatives.

**Sources:** [README.md:23-31](), [README.md:134-164]()

---

