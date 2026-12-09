<!-- source: DeepWiki mcp.deepwiki.com · repo asvspoof-challenge/2021 · page 3 Evaluation Package · fetched 2026-12-09 -->

# Evaluation Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval-package/README.md](eval-package/README.md)

</details>



## Purpose and Scope

The ASVspoof 2021 Evaluation Package provides tools for assessing the performance of spoofing countermeasure (CM) systems across all three tracks of the challenge: Logical Access (LA), Physical Access (PA), and Deepfake (DF). It computes standard metrics for anti-spoofing performance and offers detailed breakdowns by condition. This page documents the components, usage, and features of the evaluation package.

For information about the baseline countermeasures themselves, see [Baseline Countermeasures](#2).

Sources: [eval-package/README.md:1-12]()

## Components and Architecture

The Evaluation Package consists of Python scripts and supporting files that process CM scores, optionally ASV scores, and compute performance metrics.

### Evaluation Architecture

```mermaid
flowchart TD
    A["CM Score File"] --> D["main.py"]
    B["ASV Score File (optional)"] --> D
    C["Keys & Meta-labels"] --> D
    
    D --> E["compute_tDCF_C012()"]
    D --> F["compute_decomposed_mintdcf_eer()"]
    E --> F
    
    F --> G["Pooled min t-DCF"]
    F --> H["Pooled EER"]
    F --> I["Decomposed min t-DCF"]
    F --> J["Decomposed EER"]
    
    K["Track Configuration"] --> D
```

Sources: [eval-package/README.md:35-114]()

### File Organization

```mermaid
graph TD
    A["eval-package"] --> B["main.py"]
    A --> C["download.sh"]
    A --> D["ASVspoof2021_eval_notebook.ipynb"]
    
    C --> E["keys directory"]
    E --> F["LA"]
    E --> G["PA"]
    E --> H["DF"]
    
    F --> I["CM"]
    F --> J["ASV"]
    
    I --> K["trial_metadata.txt"]
    I --> L["baseline score files"]
    
    J --> M["trial_metadata.txt"]
    J --> N["ASV score file"]
```

Sources: [eval-package/README.md:47-72]()

## Installation and Setup

The Evaluation Package requires Python with several dependencies:

```bash
pip install numpy
pip install pandas
pip install matplotlib
```

You'll need to download the keys and meta-labels for the tracks you're evaluating using the provided script:

```bash
bash download.sh
```

This creates a `./keys` directory containing all necessary files for evaluation across the three tracks.

Sources: [eval-package/README.md:39-72]()

## Command-Line Usage

The package provides a command-line interface through `main.py` that supports various evaluation scenarios:

### Basic Usage

Most common use case - compute results using pre-computed t-DCF C012 coefficients:

```bash
python main.py --cm-score-file score.txt --track LA --subset eval
```

### Advanced Usage Scenarios

#### Recomputing C012 coefficients with official ASV scores

```bash
python main.py --cm-score-file score.txt --track LA --subset eval --recompute-c012 --c012-path ./LA-c012.npy
```

#### Using custom ASV scores for evaluation

```bash
python main.py --cm-score-file score.txt --track LA --subset eval --recompute-c012 --c012-path ./LA-c012.npy --asv-score-file ./asv-score.txt
```

#### Using pre-computed C012 coefficients

```bash
python main.py --cm-score-file score.txt --track LA --subset eval --c012-path ./LA-c012.npy
```

Sources: [eval-package/README.md:77-114](), [eval-package/README.md:116-124]()

## Interactive Notebook

The package includes a Jupyter notebook (`ASVspoof2021_eval_notebook.ipynb`) that demonstrates the min t-DCF and EER computation in detail. This notebook can be run locally or via Google Colab.

```mermaid
flowchart TD
    A["Upload CM Score File"] --> B["Select Track & Configuration"]
    B --> C["Optional: Upload ASV Score File"]
    C --> D["Compute Metrics"]
    D --> E["Display Results Tables"]
    E --> F["Generate Visualizations"]
```

The notebook provides an interactive interface for uploading score files and analyzing results without running command-line scripts.

Sources: [eval-package/README.md:126-132]()

## Metrics and Scoring

The Evaluation Package computes two primary metrics:

1. **Equal Error Rate (EER)**: The point where false acceptance rate equals false rejection rate
2. **minimum tandem Detection Cost Function (min t-DCF)**: A measure of the CM system's performance when working in tandem with an ASV system

These metrics are calculated both as pooled values (across all conditions) and decomposed by specific conditions, allowing for detailed performance analysis.

```mermaid
graph TD
    A["Score Files"] --> B["Evaluation API"]
    B --> C["Pooled Analysis"]
    B --> D["Decomposed Analysis"]
    
    C --> E["Overall min t-DCF"]
    C --> F["Overall EER"]
    
    D --> G["Condition-specific min t-DCF"]
    D --> H["Condition-specific EER"]
    
    I["Conditions"] --> D
    I --> J["LA: Codec, Transmission, Attack"]
    I --> K["PA: Room, Microphone, Distance"]
    I --> L["DF: Codec, Source, Vocoder"]
```

Sources: [eval-package/README.md:5-10]()

## Key and Meta-label Files

The package uses key and meta-label files that contain ground truth and condition information for each trial. Each line includes trial identifiers, condition information, and bonafide/spoof labels.

### Meta-label Structure

The meta-labels follow a track-specific structure:

#### LA Track Example
```
LA_0009 LA_E_9332881 alaw ita_tx A07 spoof notrim eval
```
- Speaker ID
- Trial ID
- Codec (none, alaw, pstn, etc.)
- Transmission condition
- Attack ID
- Key (bonafide/spoof)
- Trimming status
- Subset (eval/progress/hidden)

#### PA Track Example
```
PA_0010 PA_E_1000001 R3 M3 d4 r1 m1 s4 c4 spoof notrim eval
```
Includes environment factors (rooms, microphones, distances) and attacker factors (rooms, devices, distances)

#### DF Track Example
```
LA_0023 DF_E_2000011 nocodec asvspoof A14 spoof notrim progress traditional_vocoder - - - -
```
Includes codec information, data source, attack ID, vocoder type, etc.

Sources: [eval-package/README.md:136-266]()

## Unique Features of the Evaluation Package

The ASVspoof 2021 Evaluation Package provides several advancements over previous versions:

1. **Full Keys and Meta-labels**: Downloads and uses the complete set of keys and meta-data
2. **Decomposed Metrics**: Computes both pooled and condition-specific min t-DCFs and EERs
3. **Custom ASV Integration**: Allows users to provide their own ASV scores for evaluation
4. **Interactive Analysis**: Provides both command-line and notebook interfaces

This package is the recommended evaluation tool for the ASVspoof 2021 Challenge as it offers more comprehensive analysis options than previous versions.

Sources: [eval-package/README.md:5-12]()

## Using Baseline Scores for Testing

The package includes baseline CM score files that can be used to test the evaluation scripts:

```bash
ls keys/*/CM/*/score.txt
```

These baseline scores provide a reference point for comparison and can help users verify their setup works correctly.

Sources: [eval-package/README.md:116-124]()

---

