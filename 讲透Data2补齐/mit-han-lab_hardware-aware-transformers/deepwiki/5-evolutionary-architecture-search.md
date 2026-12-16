<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hardware-aware-transformers · page 5 Evolutionary Architecture Search · fetched 2026-11-22 -->

# Evolutionary Architecture Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml](configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml](configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml](configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml)

</details>



The Evolutionary Architecture Search (EAS) is the second stage of the HAT pipeline. After training a `SuperTransformer`, the search process identifies specialized `SubTransformer` architectures that maximize performance (BLEU) while satisfying strict hardware latency constraints [README.md:19-21](). This approach reduces search costs by over 10,000x compared to traditional methods because it evaluates candidate architectures using the pre-trained weights of the supernet instead of training each candidate from scratch [README.md:20-20]().

### Evolutionary Search Workflow
The search process is driven by an evolution algorithm that operates on a population of architecture configurations. Each configuration is represented as a "gene" that encodes specific architectural choices like embedding dimensions, number of heads, and layer depths.

Architecture Search Pipeline:
```mermaid
graph TD
    subgraph "Evolutionary Loop"
        Init["Population Initialization"] --> Eval["Fitness Evaluation (BLEU Proxy)"]
        Eval --> Select["Selection (Parent Pool)"]
        Select --> Mutate["Mutation & Crossover"]
        Mutate --> Filter["Latency Constraint Filter"]
        Filter --> Eval
    end

    subgraph "Code Entities"
        Predictor["LatencyPredictor"]
        SuperNet["TransformerSuperModel"]
        Conv["Converter"]
    end

    Filter -- "Predict Latency" --> Predictor
    Eval -- "Sample Weights" --> SuperNet
    Mutate -- "Gene <-> Config" --> Conv
```
**Sources:** [README.md:19-24](), [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:1-22]()

---

### Hardware-Aware Fitness Evaluation
The search is "hardware-aware" because it utilizes a pre-trained `LatencyPredictor` to estimate the execution time of every candidate architecture on the target device (e.g., Raspberry Pi, Intel Xeon, or NVIDIA Titan Xp) [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:9-10](). 

Candidates that exceed the `latency-constraint` defined in the search configuration are discarded before evaluation [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:21-22](). For the remaining candidates, the `SuperTransformer` serves as a performance proxy; weights are sampled according to the candidate's architecture, and a validation BLEU score is calculated to determine its fitness.

| Hardware Target | Example Latency Constraint | Config File |
| :--- | :--- | :--- |
| Raspberry Pi (ARM) | 6000ms | `configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml` |
| Intel Xeon (CPU) | 200ms | `configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml` |
| NVIDIA Titan Xp (GPU) | 200ms | `configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml` |

**Sources:** [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:10-22](), [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:10-22](), [configs/wmt14.en-de/evo_search/wmt14ende_xeon.yml:10-22]()

---

### Child Pages

#### [evo_search.py and the Evolution Algorithm](#5.1)
This page provides a deep dive into the implementation of the search logic found in `evo_search.py` and the `Evolution` class. It covers:
*   **Gene Encoding:** How the `Converter` translates YAML configurations into genetic representations.
*   **Population Dynamics:** Mechanics of `mutation-size`, `crossover-size`, and `mutation-prob` [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:4-6]().
*   **Predictor Integration:** How the `LatencyPredictor` and `feature-norm` vectors are used to filter the population [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:10-12]().
*   **Search Output:** The process of writing the final Pareto-optimal architecture to `write-config-path` [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:20-20]().

#### [Pre-Searched SubTransformer Configurations](#5.2)
This page catalogs the results of the evolutionary search across various datasets and hardware targets. It includes:
*   **Configuration Library:** An overview of YAML files in `configs/*/subtransformer/` that define specific architectures like `wmt14ende_raspberrypi@6s.yml` [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:20-20]().
*   **Architecture Specs:** Explanation of the parameters encoded in these files, including elastic encoder/decoder layers, varying attention heads, and arbitrary encoder-decoder attention.
*   **Deployment:** How to use these pre-searched configurations for from-scratch training or direct inference using `train.py`.

**Sources:** [README.md:62-69](), [configs/wmt14.en-de/evo_search/wmt14ende_raspberrypi.yml:1-22]()

---

