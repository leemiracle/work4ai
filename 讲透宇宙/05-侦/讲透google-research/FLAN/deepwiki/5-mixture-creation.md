<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/FLAN · page 5 Mixture Creation · fetched 2026-11-24 -->

# Mixture Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flan/v2/README.md](flan/v2/README.md)
- [flan/v2/mixtures.py](flan/v2/mixtures.py)
- [flan/v2/mixtures_utils.py](flan/v2/mixtures_utils.py)
- [flan/v2/run_example.py](flan/v2/run_example.py)
- [flan/v2/setup.sh](flan/v2/setup.sh)

</details>



## Purpose and Scope

This document describes the mixture creation system in FLAN v2, which is responsible for combining tasks, templates, and datasets into training mixtures for instruction tuning. The mixture creation process defines what data is used for training and in what proportions, enabling the construction of diverse instruction datasets that can be used to train language models.

For information about task registration, see [Task Configuration and Registration](#3). For template-based formatting, see [Template-Based Formatting](#4.2).

## Mixture Architecture Overview

In FLAN, a "mixture" refers to a collection of tasks that have been formatted with specific templates and combined in certain proportions. The system uses a hierarchical approach:

1. **Tasks**: Individual datasets registered in the task registry
2. **Sub-mixtures**: Groups of related tasks combined with specific templates
3. **Final mixture**: Combination of sub-mixtures at specified rates

```mermaid
flowchart TD
    Tasks["Task Registry"] --> |combine with templates| SubMix["Sub-mixtures"]
    Templates["Templates"] --> |format tasks| SubMix
    
    subgraph "Sub-mixture Creation"
        F2021["flan2021_submix"]
        T0["t0_submix"]
        NIV2["niv2_submix"]
        COT["cot_submix"]
        DIAL["dialog_submix"]
    end
    
    SubMix --> F2021 & T0 & NIV2 & COT & DIAL
    
    F2021 & T0 & NIV2 & COT & DIAL --> |combined with rates| Final["flan2022_submix\n(Final Mixture)"]
```

Sources: [flan/v2/run_example.py:25-73](), [flan/v2/README.md:7-9]()

## Template Variations

Each sub-mixture can be created with different template formats based on two key dimensions:

1. **Shot Type**: Zero-shot vs. Few-shot
   - Zero-shot: No examples are provided in the prompt
   - Few-shot: Examples are included in the prompt before the test question

2. **Options Type**: With options vs. Without options
   - With options: For multiple-choice tasks, the answer options are included in the prompt
   - Without options: Answer options are not included

```mermaid
flowchart TD
    subgraph "Template Variants"
        ZSOPT["Zero-shot with options\n(zsopt)"]
        FSOPT["Few-shot with options\n(fsopt)"]
        ZSNOOPT["Zero-shot without options\n(zsnoopt)"]
        FSNOOPT["Few-shot without options\n(fsnoopt)"]
    end
    
    Task["Task"] --> ZSOPT & FSOPT & ZSNOOPT & FSNOOPT
    ZSOPT & FSOPT & ZSNOOPT & FSNOOPT --> |combined in ratio| SubMix["Sub-mixture"]
```

Sources: [flan/v2/README.md:9-10](), [flan/v2/mixtures_utils.py:61-74]()

## Sub-mixtures

FLAN v2 defines five main sub-mixtures, each representing a group of related tasks:

| Sub-mixture | Description | Template Variations | Max Examples |
|-------------|-------------|---------------------|--------------|
| flan2021_submix | Original FLAN datasets | zsopt, fsopt, zsnoopt, fsnoopt | 30,000 |
| t0_submix | P3 datasets excluding FLAN 2021 | zsopt, fsopt, zsnoopt, fsnoopt | 20,000 |
| niv2_submix | Super-Natural Instructions | zsopt, fsopt | 5,000 |
| cot_submix | Chain-of-Thought datasets | zsopt, fsopt | 100,000 |
| dialog_submix | Dialog datasets | zsopt, fsopt | 200,000 |

Each sub-mixture is registered with SeqIO, specifying the tasks to include and their mixing weights.

```mermaid
flowchart LR
    subgraph "flan2021_submix Creation"
        FLAN["FLAN Tasks"] --> |format with templates| F_ZSOPT["flan_zsopt"]
        FLAN --> |format with templates| F_FSOPT["flan_fsopt"]
        FLAN --> |format with templates| F_ZSNOOPT["flan_zsnoopt"]
        FLAN --> |format with templates| F_FSNOOPT["flan_fsnoopt"]
        
        F_ZSOPT & F_FSOPT & F_ZSNOOPT & F_FSNOOPT --> |equal 25% weights| FM["flan2021_submix"]
    end
```

Sources: [flan/v2/run_example.py:25-62](), [flan/v2/mixtures.py:27-36]()

## Creating Sub-mixtures

Sub-mixtures are created by combining tasks with templates and registering them with SeqIO. The process involves several key steps:

1. Define which tasks to include in the sub-mixture
2. Apply template variations (zsopt, fsopt, zsnoopt, fsnoopt) to the tasks
3. Set maximum examples per task
4. Register the sub-mixture with SeqIO

The code to register a sub-mixture looks like:

```mermaid
flowchart TD
    TaskList["Task List"] --> |filtered by| Filter["Task Filter Function"]
    Filter --> |formatted with| Templates["Template Patterns"]
    Templates --> |example capped| RegMix["register_mixture()"]
    RegMix --> |registered with SeqIO| SubMix["Sub-mixture"]
```

The main function for creating sub-mixtures is `register_submixture_variants` in [flan/v2/mixtures_utils.py:170-257](), which creates the specified permutations of mixtures for different template variations.

Sources: [flan/v2/mixtures_utils.py:77-141](), [flan/v2/mixtures_utils.py:170-257]()

## Final Mixture Creation

The final FLAN 2022 mixture is created by combining the sub-mixtures at specified mixing rates:

```mermaid
flowchart TD
    F["flan2021_submix\n(40%)"] --> Final["flan2022_submix"]
    T["t0_submix\n(32%)"] --> Final
    N["niv2_submix\n(20%)"] --> Final
    C["cot_submix\n(5%)"] --> Final
    D["dialog_submix\n(3%)"] --> Final
```

The mixing rates are specified in [flan/v2/run_example.py:65-73]():

```
seqio.MixtureRegistry.add(
    'flan2022_submix',
    tasks=[
        ('flan2021_submix', 0.4),  # mixing weight = 40%
        ('t0_submix', 0.32),       # mixing weight = 32%
        ('niv2_submix', 0.2),      # mixing weight = 20%
        ('cot_submix', 0.05),      # mixing weight = 5%
        ('dialog_submix', 0.03),   # mixing weight = 3%
    ])
```

This final mixture combines all the sub-mixtures, with their template variations, into a single training mixture for instruction tuning.

Sources: [flan/v2/run_example.py:65-73](), [flan/v2/mixtures_utils.py:143-162]()

## Mixture Utility Functions

The mixture creation system is built on several key utility functions in `mixtures_utils.py`:

| Function | Purpose |
|----------|---------|
| `register_mixture` | Creates a mixture from task-template IDs |
| `register_mixture_of_mixtures` | Combines multiple mixtures at specified rates |
| `register_submixture_variants` | Creates template variations (ZS/FS, Opt/NoOpt) |
| `generate_mixture_suites` | Creates a top-level mixture from submixtures |

```mermaid
flowchart TD
    genMix["generate_mixture_suites()"] --> |for each template variation| regSubMix["register_submixture_variants()"]
    regSubMix --> |for each template| regMix["register_mixture()"]
    regMix --> |registers tasks| SeqIO["SeqIO MixtureRegistry"]
    regSubMix --> |combines templates| regMixMix["register_mixture_of_mixtures()"]
    regMixMix --> |registers mixtures| SeqIO
```

These utility functions handle the complex process of creating and combining mixtures, handling template variations, and registering everything with SeqIO.

Sources: [flan/v2/mixtures_utils.py:77-342]()

## Example Caps and Mixing Rates

Each sub-mixture has a maximum number of examples per task and a mixing rate in the final mixture. These are defined in `mixtures.py`:

```mermaid
flowchart LR
    subgraph "DEFAULT_MIXTURE_MAX_EXAMPLES"
        ME_FLAN["FLAN: 30,000"]
        ME_T0["T0: 20,000"]
        ME_COT["CoT: 100,000"]
        ME_NIV2["NIv2: 5,000"]
        ME_DIAL["Dialog: 200,000"]
    end
    
    subgraph "DEFAULT_MIXTURE_RATES"
        MR_FLAN["FLAN: 4"]
        MR_T0["T0: 3"]
        MR_COT["CoT: 1"]
        MR_NIV2["NIv2: 1"]
        MR_DIAL["Dialog: 1"]
    end
```

These settings control how many examples are taken from each task and how they're weighted in the final mixture.

Sources: [flan/v2/mixtures.py:27-46]()

## Creating Custom Mixtures

You can create custom mixtures by:

1. Defining which sub-mixtures to include
2. Setting example caps for each sub-mixture
3. Specifying mixing rates for the sub-mixtures
4. Setting the ratio of zero-shot to few-shot examples
5. Setting the ratio of with-options to without-options examples

The process uses the `generate_mixture_suites` function in [flan/v2/mixtures_utils.py:261-341]():

```mermaid
flowchart TD
    InputParams["Mixture Parameters:
    - submixtures
    - example_caps
    - mixing_rates
    - ratio_zero_shot
    - ratio_answer_opts"] 
    --> GenMix["generate_mixture_suites()"]
    
    GenMix --> |for each submixture| SubMixCreation["Create Submixture Variants"]
    SubMixCreation --> |combine at specified rates| FinalMix["Final Custom Mixture"]
```

Sources: [flan/v2/mixtures_utils.py:261-341](), [flan/v2/mixtures.py:70-94]()

## Usage Examples

To use the mixture creation system, you can:

1. Import the mixtures module:
   ```python
   import flan.v2.mixtures
   ```

2. Get a specific mixture:
   ```python
   import seqio
   selected_mixture = seqio.get_mixture_or_task('flan2022_submix')
   ```

3. Create a dataset from the mixture:
   ```python
   dataset = selected_mixture.get_dataset(
       sequence_length={"inputs": 2056, "targets": 512},
       num_epochs=1,
       shuffle=True,
       copy_pretokenized=True,
       passthrough_features=["_template_idx", "_task_source", "_task_name", "_template", "_template_type"]
   )
   ```

You can also create custom mixtures by defining your own sub-mixtures and combining them at specified rates, as shown in [flan/v2/run_example.py:79-89]().

Sources: [flan/v2/run_example.py:79-119](), [flan/v2/README.md:21-31]()

---

