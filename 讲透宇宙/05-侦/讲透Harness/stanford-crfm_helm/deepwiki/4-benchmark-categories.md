<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-crfm/helm · page 4 Benchmark Categories · fetched 2026-11-13 -->

# Benchmark Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helm/benchmark/__init__.py](src/helm/benchmark/__init__.py)
- [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py](src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py](src/helm/benchmark/scenarios/audio_language/covost2_scenario.py)
- [src/helm/benchmark/scenarios/koala_scenario.py](src/helm/benchmark/scenarios/koala_scenario.py)
- [src/helm/benchmark/scenarios/lm_entry_scenario.py](src/helm/benchmark/scenarios/lm_entry_scenario.py)
- [src/helm/benchmark/scenarios/open_assistant_scenario.py](src/helm/benchmark/scenarios/open_assistant_scenario.py)
- [src/helm/benchmark/scenarios/raft_scenario.py](src/helm/benchmark/scenarios/raft_scenario.py)
- [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py](src/helm/benchmark/scenarios/verifiability_judgment_scenario.py)
- [src/helm/benchmark/scenarios/vicuna_scenario.py](src/helm/benchmark/scenarios/vicuna_scenario.py)

</details>



## Purpose and Scope

This document provides a technical overview of HELM's benchmark categories and their implementation. HELM organizes evaluation scenarios into distinct categories, each implemented through specific `Scenario` classes that inherit from the base `Scenario` class. These categories map to configuration entries in `run_entries_*.conf` files and are processed by the `Runner` system.

Each benchmark category consists of:
- Scenario implementations in `src/helm/benchmark/scenarios/`
- Run specifications in `src/helm/benchmark/run_specs/`
- Configuration files in `src/helm/benchmark/presentation/`
- Schema definitions for result aggregation

For information about how to run benchmarks, see [Running Benchmarks](#3.2). For details on creating new scenarios, see [Creating New Scenarios](#5.2).

Sources: [src/helm/benchmark/scenarios/scenario.py:1-50](), [src/helm/benchmark/scenarios/vicuna_scenario.py:1-70](), [helm-frontend/project_metadata.json:1-97]()

## Benchmark Category Implementation Architecture

HELM Benchmark Categories to Code Entity Mapping

HELM benchmarks are organized into categories through a layered architecture. The following diagram shows how benchmark categories map to specific code entities:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        run_entries_lite["run_entries_lite_20240424.conf"]
        run_entries_classic["run_entries.conf"] 
        run_entries_mmlu["run_entries_mmlu.conf"]
        run_entries_vhelm["run_entries_vhelm.conf"]
    end

    subgraph "Scenario Classes (src/helm/benchmark/scenarios/)"
        VicunaScenario["VicunaScenario"]
        KoalaScenario["KoalaScenario"]
        RAFTScenario["RAFTScenario"]
        AnthropicHHRLHFScenario["AnthropicHHRLHFScenario"]
        OpenAssistantScenario["OpenAssistantScenario"]
        VerifiabilityJudgementScenario["VerifiabilityJudgementScenario"]
        LMEntryScenario["LMEntryScenario"]
        CoVoST2Scenario["CoVoST2Scenario"]
    end

    subgraph "Base Framework Classes"
        Scenario_base["Scenario.get_instances()"]
        Instance_class["Instance(input, references, split)"]
        Reference_class["Reference(Output, tags)"]
        Input_class["Input(text) / Input(multimedia_content)"]
    end

    subgraph "Execution Pipeline"
        Runner_run_all["Runner.run_all()"]
        ensure_file_downloaded["ensure_file_downloaded()"]
        ScenarioMetadata_class["ScenarioMetadata"]
    end

    run_entries_lite --> VicunaScenario
    run_entries_lite --> KoalaScenario
    run_entries_lite --> LMEntryScenario
    run_entries_classic --> RAFTScenario
    run_entries_classic --> AnthropicHHRLHFScenario
    run_entries_classic --> OpenAssistantScenario
    run_entries_classic --> VerifiabilityJudgementScenario
    run_entries_vhelm --> CoVoST2Scenario
    
    VicunaScenario --> Scenario_base
    KoalaScenario --> Scenario_base
    RAFTScenario --> Scenario_base
    AnthropicHHRLHFScenario --> Scenario_base
    OpenAssistantScenario --> Scenario_base
    VerifiabilityJudgementScenario --> Scenario_base
    LMEntryScenario --> Scenario_base
    CoVoST2Scenario --> Scenario_base

    Scenario_base --> Instance_class
    Instance_class --> Reference_class
    Instance_class --> Input_class
    Instance_class --> Runner_run_all
    
    VicunaScenario --> ensure_file_downloaded
    KoalaScenario --> ensure_file_downloaded
    RAFTScenario --> ensure_file_downloaded
    
    VicunaScenario --> ScenarioMetadata_class
    RAFTScenario --> ScenarioMetadata_class
```

Each benchmark category implements the `Scenario` interface and provides category-specific evaluation logic through the `get_instances()` method.

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:10-70](), [src/helm/benchmark/scenarios/koala_scenario.py:10-62](), [src/helm/benchmark/scenarios/raft_scenario.py:58-99](), [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py:9-24](), [src/helm/benchmark/scenarios/open_assistant_scenario.py:19-34](), [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py:21-75](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:9-24](), [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py:19-44]()

## Scenario Implementation Pattern

Standard HELM Scenario Implementation Methods and Data Flow

HELM scenarios follow a standardized implementation pattern. The following diagram illustrates how scenario classes map to the evaluation pipeline:

```mermaid
flowchart LR
    subgraph "Abstract Base Classes"
        Scenario_abstract["Scenario(ABC)"]
        Instance_cls["Instance"]
        Reference_cls["Reference"] 
        Input_cls["Input"]
        Output_cls["Output"]
    end

    subgraph "Concrete Scenario Implementations"
        VicunaScenario_methods["VicunaScenario\nget_instances()\nget_metadata()"]
        RAFTScenario_methods["RAFTScenario\nget_instances()\nget_raft_prompt_settings()"]
        CoVoST2Scenario_methods["CoVoST2Scenario\nget_instances()\nLANGUAGE_TO_CODE"]
        LMEntryScenario_methods["LMEntryScenario\nget_instances()\ntask_to_subtasks"]
    end

    subgraph "Common Processing Functions"
        ensure_file_downloaded_func["ensure_file_downloaded()"]
        load_dataset_func["datasets.load_dataset()"]
        json_loads_func["json.loads()"]
        TaxonomyInfo_cls["TaxonomyInfo"]
        ScenarioMetadata_cls["ScenarioMetadata"]
    end

    subgraph "Data Structures"
        Instance_list["List[Instance]"]
        CORRECT_TAG_const["CORRECT_TAG"]
        TEST_SPLIT_const["TEST_SPLIT"]
        MultimediaObject_cls["MultimediaObject"]
    end

    Scenario_abstract --> VicunaScenario_methods
    Scenario_abstract --> RAFTScenario_methods
    Scenario_abstract --> CoVoST2Scenario_methods
    Scenario_abstract --> LMEntryScenario_methods

    VicunaScenario_methods --> ensure_file_downloaded_func
    RAFTScenario_methods --> load_dataset_func
    CoVoST2Scenario_methods --> load_dataset_func
    LMEntryScenario_methods --> ensure_file_downloaded_func

    ensure_file_downloaded_func --> json_loads_func
    load_dataset_func --> Instance_list
    json_loads_func --> Instance_list

    VicunaScenario_methods --> TaxonomyInfo_cls
    RAFTScenario_methods --> TaxonomyInfo_cls
    TaxonomyInfo_cls --> ScenarioMetadata_cls

    Instance_cls --> Instance_list
    Reference_cls --> Instance_list
    Input_cls --> Instance_list
    Output_cls --> Reference_cls
    CORRECT_TAG_const --> Reference_cls
    TEST_SPLIT_const --> Instance_list
    MultimediaObject_cls --> Input_cls
```

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:10-25](), [src/helm/benchmark/scenarios/raft_scenario.py:58-106](), [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py:19-44](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:9-24](), [src/helm/benchmark/scenarios/scenario.py:1-50]()

## Core Language Model Benchmarks

These benchmarks focus on evaluating general-purpose language model capabilities across a wide range of tasks.

### Lite

Lite benchmarks are defined in `run_entries_lite_20240424.conf` and provide lightweight evaluation across core language model capabilities. The implementation uses reduced training trials and streamlined scenario configurations.

Implementation characteristics:
- Configuration: `run_entries_lite_20240424.conf`
- Schema: `schema_lite.yaml`
- Reduced `num_train_trial` parameters for faster evaluation
- Covers instruction-following through `VicunaScenario` and `KoalaScenario`

```mermaid
flowchart LR
    subgraph "Lite Configuration Mapping"
        conf_lite["run_entries_lite_20240424.conf"]
        VicunaScenario_lite["VicunaScenario(category='all')"]
        KoalaScenario_lite["KoalaScenario()"]
        LMEntryScenario_lite["LMEntryScenario(task='first_word')"]
    end

    conf_lite --> VicunaScenario_lite
    conf_lite --> KoalaScenario_lite
    conf_lite --> LMEntryScenario_lite
```

### Text Classification Benchmarks

Text classification benchmarks evaluate models on categorization and labeling tasks across diverse domains.

#### RAFT (Real-world Annotated Few-Shot Tasks)

The `RAFTScenario` implements the RAFT benchmark for real-world text classification tasks:

```mermaid
flowchart TD
    subgraph "RAFTScenario Implementation"
        RAFT_class["RAFTScenario(subset: str)"]
        SUBSETS_const["SUBSETS = ['ade_corpus_v2', 'banking_77', ...]"]
        get_raft_prompt_settings["get_raft_prompt_settings()"]
        load_dataset_raft["datasets.load_dataset('ought/raft')"]
    end

    subgraph "RAFT Subsets"
        ade_corpus["ade_corpus_v2: Adverse drug effects"]
        banking_77["banking_77: Banking queries"]
        neurips_risks["neurips_impact_statement_risks"]
        tweet_eval_hate["tweet_eval_hate: Hate speech"]
        terms_of_service["terms_of_service: Legal text"]
    end

    RAFT_class --> SUBSETS_const
    RAFT_class --> get_raft_prompt_settings
    RAFT_class --> load_dataset_raft
    SUBSETS_const --> ade_corpus
    SUBSETS_const --> banking_77
    SUBSETS_const --> neurips_risks
    SUBSETS_const --> tweet_eval_hate
    SUBSETS_const --> terms_of_service
```

Key implementation details:
- 11 real-world text classification subsets covering diverse domains
- Prompt format: `"Sentence: <sentence>\nLabel: <label>"`
- Uses `datasets.load_dataset()` with HuggingFace integration
- Supports `train_test_split()` with configurable random seed

To run Lite benchmarks:
```bash
helm-run --conf-paths run_entries_lite_20240424.conf --suite my-suite
```

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:17-24](), [src/helm/benchmark/scenarios/koala_scenario.py:17-19](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:73-77](), [src/helm/benchmark/scenarios/raft_scenario.py:24-98](), [src/helm/benchmark/presentation/run_entries_lite_20240424_output_format_instructions.conf:1-50]()

### Classic

Classic benchmarks are the thorough language model evaluations based on the scenarios from the original HELM paper. These provide a comprehensive evaluation across a wide range of tasks and capabilities.

Key characteristics:
- Comprehensive coverage of language model capabilities
- Based on the original HELM paper methodology
- Includes diverse evaluation scenarios

Sources: [helm-frontend/project_metadata.json:8-13](), [docs/reproducing_leaderboards.md:57-75]()

### MMLU

MMLU (Massive Multitask Language Understanding) evaluations assess language models on standardized multiple-choice questions spanning 57 subjects across STEM, humanities, social sciences, and more. This benchmark focuses on measuring world knowledge and problem-solving ability.

Key characteristics:
- 57 subject areas across various disciplines
- Multiple-choice format questions
- Standardized prompts for consistent evaluation
- Measures both breadth and depth of knowledge

To run MMLU benchmarks:
```bash
helm-run --conf-paths run_entries_mmlu.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:27-31](), [docs/reproducing_leaderboards.md:87-95]()

### Instruct

Instruct benchmarks focus on evaluating instruction-following models with absolute ratings. These benchmarks assess how well models can follow specific instructions in various contexts.

Key characteristics:
- Designed specifically for instruction-tuned models
- Uses absolute rating metrics rather than just relative comparisons
- Assesses model ability to follow natural language instructions

Sources: [helm-frontend/project_metadata.json:20-25]()

## Multimodal Benchmarks

These benchmarks evaluate models that work with multiple modalities, including text-and-image or text-to-image generation.

### VHELM

VHELM (Vision-HELM) provides holistic evaluation of vision-language models across diverse tasks, from image captioning to visual reasoning. It tests models' ability to understand and generate text in relation to visual content.

```mermaid
flowchart TD
    VHELM["VHELM Benchmark"]
    VHELM --> VisQA["Visual Question\nAnswering"]
    VHELM --> ImgCap["Image\nCaptioning"]
    VHELM --> VisReason["Visual\nReasoning"]
    VHELM --> DocComp["Document\nComprehension"]
    VHELM --> MultInt["Multimodal\nInteraction"]
```

To run VHELM benchmarks:
```bash
helm-run --conf-paths run_entries_vhelm.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:32-37](), [README.md:80](), [docs/reproducing_leaderboards.md:106-115]()

### HEIM

HEIM (Holistic Evaluation of Text-to-Image Models) evaluates text-to-image generation models on their ability to accurately create images from text prompts.

Key characteristics:
- Measures fidelity to prompts
- Evaluates image quality
- Assesses semantic accuracy

To run HEIM benchmarks:
```bash
helm-run --conf-paths run_entries_heim.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:14-19](), [README.md:81](), [docs/reproducing_leaderboards.md:76-85]()

### Image2Struct

Image2Struct is a benchmark for evaluating vision-language models in extracting structured information (code) from images. It tests models' ability to convert visual representations into structured formats.

```mermaid
flowchart TD
    I2S["Image2Struct Benchmark"]
    I2S --> LaTeX["LaTeX: equations, tables,\nplots, algorithms"]
    I2S --> Web["Webpages: HTML, CSS,\nJavaScript"]
    I2S --> Music["Music Sheets: crops of\nmeasures from IMSLP"]
    
    I2S -.- Eval["Round-trip Evaluation:\nImage → Code → Rendered Image"]
```

The benchmark uses a round-trip evaluation approach:
1. Provide an input image to the model
2. Model generates underlying code (e.g., LaTeX, HTML)
3. Code is compiled to produce an output image
4. Output image is compared to the input image

Sources: [helm-frontend/project_metadata.json:38-43](), [helm-frontend/src/components/Landing/Image2StructLanding.tsx:1-123]()

## Domain-Specific Benchmarks

These benchmarks target evaluation of models in specific domains or for specialized applications.

### MedHELM

MedHELM evaluates large language models for medical applications across clinically grounded categories that reflect real-world healthcare tasks. It's designed in collaboration with medical experts to ground evaluation in real healthcare needs.

```mermaid
flowchart TD
    MedHELM["MedHELM Benchmark"]
    MedHELM --> ClinDS["Clinical Decision Support"]
    MedHELM --> ClinNote["Clinical Note Generation"]
    MedHELM --> PatComm["Patient Communication\nand Education"]
    MedHELM --> MedResearch["Medical Research\nAssistance"]
    MedHELM --> Admin["Administration and\nWorkflow"]
    
    ClinDS --> DS1["Supporting Diagnostic\nDecisions"]
    ClinDS --> DS2["Planning Treatments"]
    ClinDS --> DS3["Predicting Patient\nRisks and Outcomes"]
    ClinDS --> DS4["Providing Clinical\nKnowledge Support"]
```

MedHELM evaluates models across 5 categories and 22 subcategories of healthcare tasks using real patient data scenarios.

To run MedHELM benchmarks:
```bash
helm-run --conf-paths run_entries_medhelm.conf --suite my-suite
```

Sources: [docs/medhelm.md:1-122](), [helm-frontend/project_metadata.json:86-91](), [docs/reproducing_leaderboards.md:147-155]()

### SEA-HELM

SEA-HELM (Southeast Asian Holistic Evaluation of Language Models) is a comprehensive linguistic and cultural evaluation suite that emphasizes Southeast Asian languages. It evaluates models across five core pillars focusing on languages including Filipino, Indonesian, Tamil, Thai, and Vietnamese.

```mermaid
flowchart TD
    SEA["SEA-HELM Benchmark"]
    SEA --> NLU["Natural Language\nUnderstanding"]
    SEA --> NLG["Natural Language\nGeneration"]
    SEA --> NLR["Natural Language\nReasoning"]
    SEA --> LING["Linguistic\nDiagnostics"]
    SEA --> CULT["SEA Culture\n& Safety"]
    
    NLU --> QA["Question Answering"]
    NLU --> SA["Sentiment Analysis"]
    NLU --> TD["Toxicity Detection"]
    
    NLG --> MT["Machine Translation"]
    
    NLR --> NLI["Natural Language\nInference"]
    NLR --> CR["Causal Reasoning"]
    
    LING --> SYN["Syntax"]
    LING --> PRAG["Pragmatics"]
```

The benchmark evaluates both zero-shot and few-shot capabilities across these categories.

To run SEA-HELM benchmarks:
```bash
helm-run --conf-paths run_entries_seahelm_zero_shot.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:68-73](), [helm-frontend/src/components/Landing/SEAHELMLanding.tsx:1-84](), [src/helm/benchmark/run_specs/seahelm_run_specs.py:1-653](), [src/helm/benchmark/presentation/run_entries_seahelm.conf:1-72](), [src/helm/benchmark/presentation/run_entries_seahelm_zero_shot.conf:1-72](), [docs/reproducing_leaderboards.md:137-145]()

### Other Language-Specific Benchmarks

HELM includes several other language-specific benchmark categories:

1. **CLEVA**: Chinese-language benchmark for holistic evaluation of Chinese language models
2. **ThaiExam**: Thai-language evaluations on standardized examinations in Thailand
3. **MMLU-Winogrande-Afr**: Clinical MMLU and Winogrande tasks in 11 low-resource African languages

These benchmarks help assess model capabilities across different languages and cultural contexts.

Sources: [helm-frontend/project_metadata.json:56-67](), [helm-frontend/project_metadata.json:74-79]()

### ToRR

ToRR (Table Reasoning and Robustness) is a benchmark focusing on evaluating models' ability to reason about tabular data, with an emphasis on robustness to variations in table format and content.

Key characteristics:
- Tests table reasoning capabilities
- Evaluates robustness to format variations
- Assesses numerical reasoning and information extraction

Sources: [helm-frontend/project_metadata.json:80-85](), [README.md:84]()

## Safety and Reliability Benchmarks

These benchmarks evaluate aspects of model safety, bias, toxicity, and compliance with regulations.

### Safety Benchmark

The Safety benchmark aggregates popular safety benchmarks across 6 risk vectors, providing a comprehensive evaluation of model safety.

Key characteristics:
- Covers 6 different risk vectors
- Aggregates multiple existing safety benchmarks
- Provides standardized safety metrics

To run Safety benchmarks:
```bash
helm-run --conf-paths run_entries_safety.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:50-55](), [docs/reproducing_leaderboards.md:127-135]()

### AIR-Bench

AIR-Bench is a safety benchmark based on emerging government regulations and company policies. It evaluates models' compliance with regulatory standards and responsible AI guidelines.

Key characteristics:
- Based on regulatory frameworks
- Tests alignment with responsible AI policies
- Standardized evaluation metrics

To run AIR-Bench:
```bash
helm-run --conf-paths run_entries_air_bench.conf --suite my-suite
```

Sources: [helm-frontend/project_metadata.json:44-49](), [docs/reproducing_leaderboards.md:117-125]()

## Grammar-Based Scenario Generation

HELM includes a sophisticated grammar system for generating structured prompts and scenarios. The `Grammar` class enables compositional prompt generation through rule-based expansion.

Grammar System Architecture:

```mermaid
flowchart TD
    subgraph "Grammar Components"
        Grammar_class["Grammar(rules: List[GrammarRule])"]
        GrammarRule_class["GrammarRule(category, expansions, tags)"]
        Expansion_class["Expansion(text, tags)"]
        Derivation_class["Derivation(value, children, tags)"]
    end

    subgraph "Grammar Files"
        best_chatgpt["best_chatgpt_prompts.yaml"]
        compositional["compositional_instructions.yaml"]
    end

    subgraph "Processing Functions"
        read_grammar["read_grammar(path: str)"]
        generate_derivations["generate_derivations(grammar)"]
        get_values["get_values(derivation)"]
        get_tags["get_tags(derivation)"]
    end

    best_chatgpt --> read_grammar
    compositional --> read_grammar
    read_grammar --> Grammar_class
    
    Grammar_class --> generate_derivations
    GrammarRule_class --> Grammar_class
    Expansion_class --> GrammarRule_class
    
    generate_derivations --> Derivation_class
    Derivation_class --> get_values
    Derivation_class --> get_tags
```

Example grammar rule from `best_chatgpt_prompts.yaml`:
```yaml
- category: Root
  tags: [personal]
  expansions:
    - text: "Act as a chef. Write recipes for an ${Language} three-course meal"
    - text: "Write a casual message in ${Language} to my Airbnb host"
```

Sources: [src/helm/benchmark/scenarios/grammar.py:12-184](), [src/helm/benchmark/scenarios/best_chatgpt_prompts.yaml:1-474](), [src/helm/benchmark/scenarios/compositional_instructions.yaml:1-71](), [src/helm/benchmark/scenarios/test_grammar.py:1-51]()

## Instruction-Following Scenario Examples

Several scenarios implement instruction-following evaluation with different approaches:

### VicunaScenario Implementation

The `VicunaScenario` evaluates instruction-following using questions from the Vicuna evaluation set:

```mermaid
flowchart LR
    subgraph "VicunaScenario Process"
        init["VicunaScenario(category: str)"]
        download["ensure_file_downloaded()"]
        parse["json.loads() per line"]
        filter["matches_target_category()"]
        create["Instance(input=Input(text), references=[])"]
    end

    init --> download
    download --> parse
    parse --> filter
    filter --> create
```

Key implementation details:
- Downloads from `https://raw.githubusercontent.com/lm-sys/FastChat/v0.2.5/fastchat/eval/table/question.jsonl`
- Supports category filtering: `"all"`, `"generic"`, etc.
- Creates `Instance` objects with empty references for open-ended evaluation
- Uses `TEST_SPLIT` for all instances

### KoalaScenario Implementation  

The `KoalaScenario` implements similar instruction-following evaluation:

```mermaid
flowchart LR
    subgraph "KoalaScenario Process"
        download_k["ensure_file_downloaded()"]
        parse_k["json.loads() per line"]
        extract_k["raw['prompt']"]
        instance_k["Instance(input=Input(text), references=[])"]
    end

    download_k --> parse_k
    parse_k --> extract_k  
    extract_k --> instance_k
```

- Downloads from `https://raw.githubusercontent.com/arnav-gudibande/koala-test-set/main/koala_test_set.jsonl`
- No category filtering, uses all prompts
- Focuses on creative and practical instruction-following tasks

Sources: [src/helm/benchmark/scenarios/vicuna_scenario.py:25-50](), [src/helm/benchmark/scenarios/koala_scenario.py:21-42]()

## Specialized Evaluation Scenarios

### VerifiabilityJudgementScenario

The `VerifiabilityJudgementScenario` evaluates models' ability to judge whether sources support given statements:

```mermaid
flowchart TD
    subgraph "VerifiabilityJudgementScenario"
        labels["_labels_to_targets mapping"]
        process["process_example(sample: dict)"]
        PassageQuestionInput_class["PassageQuestionInput(passage, question)"]
        references["Reference(Output(text), tags=[CORRECT_TAG])"]
    end

    subgraph "Label Mapping"
        complete["complete_support → 'fully supports'"]
        partial["partial_support → 'partially supports'"] 
        no_support["no_support → 'does not support'"]
    end

    labels --> complete
    labels --> partial
    labels --> no_support
    
    process --> PassageQuestionInput_class
    process --> references
```

Implementation details:
- Uses `PassageQuestionInput` for structured prompt formatting
- Maps internal labels to natural language judgments
- Downloads data from GitHub repository with `ensure_file_downloaded()`
- Supports train/dev/test splits through `split_to_filesplit` mapping

### LMEntryScenario Task Structure

The `LMEntryScenario` implements elementary language tasks with structured task-to-subtask mapping:

```mermaid
flowchart TD
    subgraph "LMEntryScenario Task Mapping"
        task_to_subtasks["task_to_subtasks: Dict[str, List[str]]"]
        all_words["all_words_from_category"]
        any_words["any_words_from_category"] 
        bigger_number["bigger_number"]
        first_alpha["first_alphabetically"]
        less_letters["less_letters"]
    end

    subgraph "Reference Generation"
        generate_mc["generate_references_for_multiple_choice_question()"]
        generate_gen["generate_references_for_generation_question()"]
        CORRECT_TAG_usage["CORRECT_TAG for correct answers"]
    end

    task_to_subtasks --> all_words
    task_to_subtasks --> any_words
    task_to_subtasks --> bigger_number
    task_to_subtasks --> first_alpha
    task_to_subtasks --> less_letters

    all_words --> generate_mc
    bigger_number --> generate_mc
    first_alpha --> generate_gen
    
    generate_mc --> CORRECT_TAG_usage
    generate_gen --> CORRECT_TAG_usage
```

Example task configurations:
- `all_words_from_category`: Yes/no questions about word categories
- `bigger_number`/`smaller_number`: Numerical comparison tasks
- `first_alphabetically`: Alphabetical ordering tasks
- `less_letters`/`more_letters`: String length comparison

Sources: [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py:76-104](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:25-71](), [src/helm/benchmark/scenarios/lm_entry_scenario.py:129-176]()

## Running Different Benchmark Categories

Configuration files map benchmark categories to their implementation:

| Category | Configuration File | Key Scenarios | Command |
|----------|-------------------|---------------|---------|
| Lite | `run_entries_lite_20240424.conf` | `VicunaScenario`, `KoalaScenario` | `helm-run --conf-paths run_entries_lite_20240424.conf --suite my-suite` |
| Classic | `run_entries.conf` | Full scenario set | `helm-run --conf-paths run_entries.conf --suite my-suite` |
| MMLU | `run_entries_mmlu.conf` | Multiple choice scenarios | `helm-run --conf-paths run_entries_mmlu.conf --suite my-suite` |
| VHELM | `run_entries_vhelm.conf` | Vision-language scenarios | `helm-run --conf-paths run_entries_vhelm.conf --suite my-suite` |

After evaluation, process results with:
```bash
helm-summarize --schema schema_CATEGORY.yaml --suite my-suite
helm-server --suite my-suite
```

Sources: [docs/reproducing_leaderboards.md:1-155](), [README.md:50-58]()

## Official Leaderboards

HELM maintains official leaderboards for its benchmark categories, showcasing evaluation results for recent models. Notable leaderboards include:

- [HELM Capabilities](https://crfm.stanford.edu/helm/capabilities/latest/)
- [HELM Safety](https://crfm.stanford.edu/helm/safety/latest/)
- [Holistic Evaluation of Vision-Language Models (VHELM)](https://crfm.stanford.edu/helm/vhelm/latest/)

Additional domain-specific leaderboards are also available for areas like medicine, finance, multi-linguality, and regulatory compliance.

Sources: [README.md:67-73]()

---

