<!-- source: DeepWiki mcp.deepwiki.com · repo clovaai/aasist · page 6 Evaluation Methodology · fetched 2026-12-09 -->

# Evaluation Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation.py](evaluation.py)

</details>



## Purpose and Scope

This document describes the methodology used to evaluate audio anti-spoofing models in the AASIST framework. It covers the evaluation metrics, datasets, procedures, and interpretation of results. The evaluation methodology follows standards established in the ASVspoof 2019 challenge for detecting spoofed speech.

For detailed benchmark results of the provided model architectures, see [Benchmark Results](#6.2).

## Evaluation Dataset

AASIST models are evaluated using the ASVspoof 2019 Logical Access (LA) dataset, which contains:
- Bona fide (genuine human) speech recordings
- Spoofed speech generated using various Text-to-Speech (TTS) and Voice Conversion (VC) techniques
- Attack types labeled from A07 to A19, representing different spoofing algorithms

The evaluation partition of the dataset is used for final performance assessment after model training and development are complete.

Sources: [README.md:17-21]()

## Evaluation Metrics

The AASIST framework employs two primary metrics for evaluating anti-spoofing performance:

### Equal Error Rate (EER)

Equal Error Rate represents the operating point where the false acceptance rate (FAR) equals the false rejection rate (FRR). In the context of anti-spoofing:
- False acceptance: System incorrectly accepts a spoofed audio as genuine
- False rejection: System incorrectly rejects a genuine audio as spoofed

Lower EER values indicate better discrimination between genuine and spoofed audio. The EER is typically reported as a percentage.

### Tandem Detection Cost Function (t-DCF)

The t-DCF is a more comprehensive metric designed specifically for evaluating spoofing countermeasures in the context of speaker verification systems. It evaluates the performance of a cascaded system where the countermeasure (CM) acts as a gate before automatic speaker verification (ASV):

```
Speech waveform → [CM] → [ASV] → decision
```

The minimum t-DCF (min t-DCF) represents the optimal operating point of the system and is the primary metric for comparing different models. Lower min t-DCF values indicate better performance.

## Evaluation Process

The evaluation flow in AASIST follows a structured process:

### Evaluation Process Flow

```mermaid
graph TD
    AudioSample["Raw Audio Sample"] --> Model["Anti-spoofing Model"]
    Model --> CMScores["CM Scores"]
    CMScores --> calculate_tDCF_EER["calculate_tDCF_EER Function"]
    ASVScores["ASV System Scores"] --> calculate_tDCF_EER
    calculate_tDCF_EER --> EER["Equal Error Rate"]
    calculate_tDCF_EER --> mintDCF["min t-DCF"]
    EER --> Results["Performance Metrics"]
    mintDCF --> Results
```

Sources: [evaluation.py:7-108]()

## EER Calculation

The EER calculation in AASIST is implemented in the `compute_eer` function, which:

1. Takes bona fide and spoof scores as input
2. Computes the detection error tradeoff curve using `compute_det_curve`
3. Finds the threshold where FAR≈FRR
4. Returns the error rate at this threshold

```mermaid
graph LR
    BonafideScores["Bona fide Scores"] --> compute_det_curve["compute_det_curve Function"]
    SpoofScores["Spoof Scores"] --> compute_det_curve
    compute_det_curve --> FRR["False Rejection Rates"]
    compute_det_curve --> FAR["False Acceptance Rates"]
    compute_det_curve --> Thresholds["Score Thresholds"]
    FRR --> compute_eer["compute_eer Function"]
    FAR --> compute_eer
    Thresholds --> compute_eer
    compute_eer --> EER["Equal Error Rate"]
    compute_eer --> EERThreshold["EER Threshold"]
```

Sources: [evaluation.py:154-160](), [evaluation.py:126-151]()

## t-DCF Calculation

The t-DCF calculation is implemented in the `compute_tDCF` function and requires multiple parameters:

```mermaid
graph TD
    BonafideScores["Bona fide CM Scores"] --> compute_tDCF["compute_tDCF Function"]
    SpoofScores["Spoof CM Scores"] --> compute_tDCF
    Pfa_asv["ASV False Accept Rate"] --> compute_tDCF
    Pmiss_asv["ASV Miss Rate"] --> compute_tDCF
    Pmiss_spoof_asv["ASV Spoof Miss Rate"] --> compute_tDCF
    CostModel["Cost Model Parameters"] --> compute_tDCF
    compute_tDCF --> tDCF_curve["t-DCF Curve"]
    compute_tDCF --> CM_thresholds["CM Thresholds"]
    tDCF_curve --> FindMinimum["Find Minimum t-DCF"]
    FindMinimum --> min_tDCF["min t-DCF"]
```

The cost model parameters used in the t-DCF calculation include:
- Prior probabilities: target (0.9405), non-target (0.0095), and spoof (0.05)
- Cost parameters for different error types in both CM and ASV systems

Sources: [evaluation.py:163-335](), [evaluation.py:20-31]()

## Attack-specific Evaluation

The AASIST evaluation provides a breakdown of performance against each attack type (A07-A19). This is implemented in the `calculate_tDCF_EER` function:

```mermaid
graph TD
    CMData["CM Scores & Keys"] --> SeparateScores["Separate Bona fide & Spoof Scores"]
    SeparateScores --> BonaCM["Bona fide CM Scores"]
    SeparateScores --> SpoofCM["Spoof CM Scores"]
    CMSources["CM Sources"] --> FilterByAttack["Filter Scores by Attack Type"]
    SpoofCM --> FilterByAttack
    FilterByAttack --> A07["A07 Scores"]
    FilterByAttack --> A08["A08 Scores"]
    FilterByAttack --> Dots["..."]
    FilterByAttack --> A19["A19 Scores"]
    BonaCM --> compute_eer1["compute_eer for A07"]
    A07 --> compute_eer1
    BonaCM --> compute_eer2["compute_eer for A08"]
    A08 --> compute_eer2
    BonaCM --> compute_eerDots["..."]
    Dots --> compute_eerDots
    BonaCM --> compute_eer13["compute_eer for A19"]
    A19 --> compute_eer13
    compute_eer1 --> eer_cm_breakdown["EER Breakdown by Attack Type"]
    compute_eer2 --> eer_cm_breakdown
    compute_eerDots --> eer_cm_breakdown
    compute_eer13 --> eer_cm_breakdown
```

This breakdown helps identify which types of spoofing attacks are more challenging for the system to detect.

Sources: [evaluation.py:60-71](), [evaluation.py:100-105]()

## Running Evaluation

To evaluate a model, use the main script with the `--eval` flag:

```
python main.py --eval --config ./config/AASIST.conf
```

The evaluation process:
1. Loads the pre-trained model specified in the configuration file
2. Processes the evaluation dataset to generate CM scores
3. Calculates EER and min t-DCF using `calculate_tDCF_EER`
4. Outputs the results to console and a text file

Sources: [README.md:56-66]()

## Output Format

The evaluation outputs the following metrics to a text file:

1. CM system EER (percentage)
2. Minimum t-DCF value
3. Attack-specific EER breakdown for each attack type (A07-A19)

Example output format:

```
CM SYSTEM
    EER             = 0.830000000 % (Equal error rate for countermeasure)

TANDEM
    min-tDCF        = 0.027500000

BREAKDOWN CM SYSTEM
    EER A07         = 0.000000000 % (Equal error rate for A07
    EER A08         = 0.380000000 % (Equal error rate for A08
    ...
    EER A19         = 1.240000000 % (Equal error rate for A19
```

The function that generates this output is `calculate_tDCF_EER`, which writes the results to a file and displays them.

Sources: [evaluation.py:91-106]()

## Cost Model Parameters

The t-DCF calculation uses a fixed cost model with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Pspoof | 0.05 | Prior probability of a spoofing attack |
| Ptar | 0.9405 | Prior probability of target speaker |
| Pnon | 0.0095 | Prior probability of nontarget speaker |
| Cmiss | 1 | Cost of falsely rejecting target speaker |
| Cfa | 10 | Cost of falsely accepting nontarget/spoof |

These parameters define the operating context for the anti-spoofing system and influence the t-DCF calculation.

Sources: [evaluation.py:19-31]()

## Benchmark Results

Performance of the provided pre-trained models:

| Model | EER (%) | min t-DCF | Parameters |
|-------|---------|-----------|------------|
| AASIST | 0.83 | 0.0275 | Not specified |
| AASIST-L | 0.99 | 0.0309 | 85,306 |

These results represent state-of-the-art performance on the ASVspoof 2019 LA evaluation set.

Sources: [README.md:57-66]()

---

