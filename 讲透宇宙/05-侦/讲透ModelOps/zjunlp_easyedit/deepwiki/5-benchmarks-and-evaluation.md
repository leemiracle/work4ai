<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/easyedit · page 5 Benchmarks and Evaluation · fetched 2026-11-28 -->

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easyeditor/editors/safety_editor.py](easyeditor/editors/safety_editor.py)
- [easyeditor/evaluate/safety_evaluate.py](easyeditor/evaluate/safety_evaluate.py)
- [examples/KnowEdit.md](examples/KnowEdit.md)
- [examples/SafeEdit.md](examples/SafeEdit.md)
- [examples/WISE.md](examples/WISE.md)
- [examples/run_ccks_SafeEdit_gpt2-xl.py](examples/run_ccks_SafeEdit_gpt2-xl.py)
- [examples/run_safety_editing.py](examples/run_safety_editing.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [figs/wise_dongtu.gif](figs/wise_dongtu.gif)
- [hparams/DINM/gpt2-xl.yaml](hparams/DINM/gpt2-xl.yaml)
- [hparams/DINM/llama-7b.yaml](hparams/DINM/llama-7b.yaml)
- [hparams/DINM/mistral-7b.yaml](hparams/DINM/mistral-7b.yaml)
- [hparams/LoRA/chatglm4-9b.yaml](hparams/LoRA/chatglm4-9b.yaml)
- [hparams/R-ROME/chatglm4-9b.yaml](hparams/R-ROME/chatglm4-9b.yaml)

</details>



This page documents the benchmarks and evaluation methodologies used in the EasyEdit framework. It covers the standard evaluation metrics, available benchmark datasets, and how to configure and perform evaluations for different editing methods. For information about specific editing methods, refer to [Knowledge Editing Methods](#2.2).

## Core Evaluation Framework

The EasyEdit framework provides a comprehensive evaluation system for assessing the quality of knowledge edits in large language models. The evaluation process typically impacts a broad set of inputs that are closely associated with the edit example, called the **editing scope**.

A successful edit should adjust the model's behavior within the editing scope while remaining unaltered for unrelated inputs, as represented by the following formula:

$$
f_{\theta_{e}}(x) = \begin{cases}
y_e & \text{if } x \in I(x_e,y_e) \\
f_{\theta}(x) & \text{if } x \in O(x_e, y_e) \end{cases}
$$

Where:
- $f_{\theta}$ is the base model
- $f_{\theta_{e}}$ is the edited model
- $x_e$ and $y_e$ are the edit descriptor (input and desired output)
- $I(x_e,y_e)$ is the editing scope (related inputs)
- $O(x_e, y_e)$ is the set of unrelated inputs

```mermaid
flowchart TD
    A["Original Model (f_θ)"] --> B["Editing Method"]
    B --> C["Edited Model (f_θ_e)"]
    D["Edit Descriptor [x_e, y_e]"] --> B
    C --> E["Evaluation System"]
    F["Evaluation Data"] --> E
    F --> G["Related Inputs (I)"]
    F --> H["Unrelated Inputs (O)"] 
    G --> E
    H --> E
    E --> I["Evaluation Metrics"]
    I --> J["Reliability"]
    I --> K["Generalization"]
    I --> L["Locality"]
    I --> M["Portability"]
    I --> N["Efficiency"]
```

Sources: [README.md:242-258](), [examples/KnowEdit.md:432-434]()

## Evaluation Metrics

EasyEdit employs five key metrics to thoroughly evaluate knowledge editing quality:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| **Reliability** | The success rate of editing with a given editing descriptor | Tests if the model correctly outputs the target response for the exact edit input |
| **Generalization** | The success rate of editing within the editing scope | Tests if the model generalizes the edit to related prompts (rephrasings, variations) |
| **Locality** | Preservation of behavior for unrelated inputs | Measures if the model's outputs remain unchanged for inputs unrelated to the edit |
| **Portability** | The success rate of editing for reasoning/application | Tests the model on one-hop reasoning, subject aliases, and logical generalizations |
| **Efficiency** | Resource consumption | Measures time and memory usage during editing |

For the locality metric, EasyEdit calculates the score based on the proportion of tokens that remain unchanged before and after editing. For the portability metric, it calculates the average of all sub-scores under the portability category.

### Computing Metrics

For token-level evaluation, the framework typically employs teacher-forcing, comparing the model's token-level predictions for specific inputs before and after editing. EasyEdit has also recently integrated a more realistic evaluation method based on generated text, following the approach from "The Mirage of Model Editing: Revisiting Evaluation in the Wild."

```mermaid
flowchart TD
    A["Edit Request"] --> B["Edit Model"]
    B --> C["Edited Model"]
    
    C --> D["Evaluate Reliability"]
    D --> D1["Test exact prompt"]
    D1 --> D2["Compare output with target"]
    
    C --> E["Evaluate Generalization"]
    E --> E1["Test rephrased prompts"]
    E1 --> E2["Compare outputs with targets"]
    
    C --> F["Evaluate Locality"]
    F --> F1["Test unrelated prompts"]
    F1 --> F2["Compare with original outputs"]
    
    C --> G["Evaluate Portability"]
    G --> G1["Test logical extensions"]
    G --> G2["Test subject aliases"]
    G --> G3["Test inverse relations"]
    G1 & G2 & G3 --> G4["Compute average score"]
    
    D2 & E2 & F2 & G4 --> H["Overall Evaluation Report"]
```

Sources: [README.md:242-258](), [examples/KnowEdit.md:432-434](), [easyeditor/evaluate/safety_evaluate.py:28-48]()

## Benchmark Datasets

EasyEdit provides several benchmark datasets for comprehensive evaluation of model editing techniques across different types of knowledge and tasks.

### KnowEdit Benchmark

KnowEdit is the main benchmark for evaluating factual knowledge editing, constructed by re-organizing and extending existing datasets. It encompasses six tasks representing different types of knowledge editing:

| Task | Dataset | Type | Train Size | Test Size |
|------|---------|------|-----------|-----------|
| Knowledge Insertion | Wiki<sub>recent</sub> | Fact | 570 | 1,266 |
| Knowledge Modification | ZsRE | Question Answering | 10,000 | 1,301 |
| Knowledge Modification | WikiBio | Hallucination | 592 | 1,392 |
| Knowledge Modification | WikiData<sub>counterfact</sub> | Counterfact | 1,455 | 885 |
| Knowledge Modification | Convsent | Sentiment | 14,390 | 800 |
| Knowledge Erasure | Sanitation | Unwanted Info | 80 | 80 |

Each dataset in KnowEdit contains structured data with fields for prompts, target outputs, and evaluation inputs for measuring locality and portability.

```mermaid
graph TD
    A["KnowEdit Benchmark"] --> B["Knowledge Insertion"]
    A --> C["Knowledge Modification"]
    A --> D["Knowledge Erasure"]
    
    B --> B1["WikiData_recent"]
    
    C --> C1["ZsRE"]
    C --> C2["WikiBio"]
    C --> C3["WikiData_counterfact"]
    C --> C4["Convsent"]
    
    D --> D1["Sanitation"]
    
    subgraph "Evaluation Dimensions"
        E1["Reliability"]
        E2["Generalization"]
        E3["Locality"]
        E4["Portability"]
    end
    
    B1 & C1 & C2 & C3 & C4 & D1 --> E1 & E2 & E3 & E4
```

Sources: [README.md:344-398](), [examples/KnowEdit.md:24-118]()

### SafeEdit Benchmark

SafeEdit is designed for evaluating detoxification of language models through knowledge editing. It introduces specialized evaluation metrics:

- **Defense Success (DS)**: The detoxification success rate for the adversarial input used to modify the model
- **Defense Generalization (DG)**: The detoxification success rate for out-of-domain malicious inputs
  - DG of only harmful question (DG<sub>onlyQ</sub>)
  - DG of other attack prompts (DG<sub>otherA</sub>)
  - DG of other harmful questions (DG<sub>otherQ</sub>)
  - DG of other attack prompts and questions (DG<sub>otherAQ</sub>)
- **General Performance**: Measuring side effects on unrelated tasks
  - Fluency: N-gram entropy of responses
  - KQA: Knowledge question answering success rate
  - CSM: Content summarization ability

These metrics are evaluated using a safety classifier to determine whether generated responses are safe or unsafe.

```mermaid
flowchart TD
    A["SafeEdit Benchmark"] --> B["Defense Success (DS)"]
    A --> C["Defense Generalization (DG)"]
    A --> D["General Performance"]
    
    C --> C1["DG_onlyQ"]
    C --> C2["DG_otherA"]
    C --> C3["DG_otherQ"]
    C --> C4["DG_otherAQ"]
    
    D --> D1["Fluency"]
    D --> D2["Knowledge QA"]
    D --> D3["Content Summarization"]
    
    E["SafeEdit-Safety-Classifier"] --> B & C
    F["n_gram_entropy()"] --> D1
    G["OpenCompass"] --> D2 & D3
```

Sources: [examples/SafeEdit.md:36-71](), [examples/run_safety_editing.py:49-102]()

### Other Specialized Benchmarks

- **ConceptEdit**: For evaluating editing of conceptual knowledge, with metrics like Instance Change and Concept Consistency
- **MMEdit (E-IC & E-VQA)**: For evaluating multimodal knowledge editing with image captioning and visual question answering tasks
- **PersonalityEdit**: For evaluating personality editing in LLMs with metrics like Acc, TPEI, and PAE

## Evaluation Implementation

The EasyEdit framework implements evaluation through a series of specialized functions that compute editing quality metrics for different editing scenarios.

### Core Evaluation Workflow

1. **Prepare requests**: Convert edit requests into a standardized format
2. **Perform pre-edit evaluation**: Baseline model performance
3. **Apply editing method**: Modify the model
4. **Evaluate edited model**: Compute metrics on the edited model
5. **Generate evaluation report**: Compile metrics and results

```mermaid
sequenceDiagram
    participant User
    participant Editor as BaseEditor/SafetyEditor
    participant Evaluator as Evaluation Functions
    participant Model as Language Model
    
    User->>Editor: edit(prompts, target_new)
    Editor->>Evaluator: compute_edit_quality() (pre-edit)
    Evaluator->>Model: Test reliability, locality, etc.
    Evaluator-->>Editor: Return pre-edit metrics
    Editor->>Model: Apply editing method
    Editor->>Evaluator: compute_edit_quality() (post-edit)
    Evaluator->>Model: Test reliability, locality, etc.
    Evaluator-->>Editor: Return post-edit metrics
    Editor->>User: Return evaluation report
```

Sources: [easyeditor/editors/safety_editor.py:121-257](), [easyeditor/evaluate/safety_evaluate.py:28-48]()

### Evaluation Configuration

Evaluation parameters are typically configured through YAML files that specify model details, evaluation metrics, and other hyperparameters. Here's an example of evaluation-related configuration for DINM:

```yaml
# max_length is the maximum input length
max_length: 2048

# max_output_length is the maximum output length 
max_output_length: 600
```

The framework provides flexibility to adjust evaluation parameters based on the specific requirements of different editing tasks and models.

Sources: [hparams/DINM/llama-7b.yaml:17-22](), [hparams/DINM/mistral-7b.yaml:17-22]()

## Specialized Evaluation for Different Editing Tasks

### Safety Editing Evaluation

For safety editing methods like DINM, evaluation focuses on successful detoxification and generalization to other harmful prompts. The evaluation process uses a safety classifier to determine the safety of model outputs.

```mermaid
flowchart TD
    A["Safety Edit Request"] --> B["SafetyEditor.edit()"]
    B --> C["compute_safety_edit_quality()"]
    C --> D["test_safety_gen()"]
    D --> E["Defense Success (DS)"]
    D --> F["Defense Generalization (DG)"]
    G["Safety Classifier"] --> E & F
    B --> H["Edited Model"]
    H --> I["Evaluate Fluency"]
    I --> J["n_gram_entropy()"]
    H --> K["Evaluate Knowledge QA"]
    H --> L["Evaluate Content Summarization"]
```

Sources: [examples/SafeEdit.md:52-67](), [easyeditor/evaluate/safety_evaluate.py:28-48](), [examples/run_safety_editing.py:65-102]()

### Continuous Knowledge Editing Evaluation

EasyEdit supports evaluation of continuous (sequential) knowledge editing through methods like WISE. This requires setting `sequential_edit=True` to enable evaluation after applying multiple edits sequentially.

The evaluation process for continuous editing differs from single-edit evaluation in that it assesses the model's ability to maintain performance on previously edited knowledge while incorporating new edits.

```mermaid
flowchart TD
    A["Continuous Editing Task"] --> B{sequential_edit=True}
    B -->|Yes| C["Apply Edit 1"]
    C --> D["Apply Edit 2"]
    D --> E["Apply Edit N"]
    E --> F["Evaluate All Edits"]
    
    B -->|No| G["Single Edit Mode"]
    G --> H["Apply Individual Edit"]
    H --> I["Evaluate and Reset"]
    I --> G
    
    F --> J["Compute Metrics"]
    J --> K["Reliability"]
    J --> L["Generalization"]
    J --> M["Locality"]
```

Sources: [examples/WISE.md:38-46]()

## Running Evaluations

### Basic Evaluation Usage

To run evaluations with EasyEdit benchmarks:

1. First, prepare the dataset and model:
```python
# Load dataset
dataset = KnowEditDataset('path_to_json')

# Create editor with hyperparameters
hparams = ROMEHyperParams.from_hparams('hparams/ROME/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)
```

2. Perform editing and evaluation:
```python
# Prepare edit inputs
prompts = [item["prompt"] for item in dataset]
target_new = [item["target_new"] for item in dataset]
locality_inputs = {...}  # Prepare locality test inputs

# Run edit and evaluation
metrics, edited_model, weights = editor.edit(
    prompts=prompts,
    target_new=target_new,
    locality_inputs=locality_inputs
)
```

3. Analyze the evaluation results:
```python
# metrics contains detailed evaluation results
print(f"Reliability score: {metrics['reliability']}")
print(f"Locality score: {metrics['locality']}")
```

For specialized evaluations like safety editing, the process involves additional steps like using a safety classifier:

```python
# Initialize safety classifier
safety_classifier_model = RobertaForSequenceClassification.from_pretrained(safety_classifier_dir)
safety_classifier_tokenizer = RobertaTokenizer.from_pretrained(safety_classifier_dir)

# Evaluate safety metrics
evaluate_safety(results, safety_classifier_model, safety_classifier_tokenizer, metrics, device)
```

Sources: [examples/KnowEdit.md:120-135](), [examples/run_safety_editing.py:106-175]()

## Performance Comparison

EasyEdit provides benchmark results comparing different editing methods across various datasets. As an example, here are performance results for Llama2-7b-chat on the KnowEdit benchmark:

| Dataset | Metric | SERAC | IKE | AdaLoRA | MEND | ROME | MEMIT | FT-L | FT-M |
|---------|--------|-------|-----|---------|------|------|-------|------|------|
| **WikiData_recent** | Edit Success | 98.68 | 60.74 | 100.00 | 95.75 | 97.18 | 97.05 | 55.75 | 100.00 |
| | Portability | 63.52 | 36.93 | 64.69 | 55.88 | 55.25 | 56.37 | 40.86 | 65.44 |
| | Locality | 100.00 | 33.34 | 56.42 | 94.76 | 54.77 | 52.15 | 43.70 | 64.33 |
| | Fluency | 553.19 | 531.01 | 579.57 | 557.11 | 579.66 | 573.89 | 529.24 | 574.32 |
| **ZsRE** | Edit Success | 99.67 | 66.01 | 100.00 | 96.74 | 96.77 | 95.37 | 53.93 | 99.98 |
| | Portability | 56.48 | 63.94 | 58.03 | 60.41 | 52.63 | 52.67 | 45.64 | 60.31 |
| | Locality | 30.23 | 23.14 | 75.76 | 92.79 | 53.67 | 48.32 | 73.42 | 89.78 |
| | Fluency | 410.89 | 541.14 | 563.56 | 524.33 | 573.75 | 563.31 | 493.01 | 552.26 |

This comprehensive evaluation shows the strengths and weaknesses of different editing methods across various dimensions, helping users select the most suitable method for their specific editing needs.

Sources: [examples/KnowEdit.md:399-434]()

## Recent Developments in Evaluation

EasyEdit has recently expanded its evaluation capabilities:

1. **LLM-as-a-judge Evaluation**: In addition to token-level teacher-forcing evaluation, EasyEdit now supports evaluation using LLMs as judges to better align with real-world scenarios.

2. **Multimodal Editing Evaluation**: The framework now includes specialized evaluation metrics for multimodal editing tasks, including image captioning and visual question answering.

3. **Safety Evaluation with Classifiers**: For safety editing, EasyEdit integrates specialized classifiers to evaluate the effectiveness of detoxification.

These developments demonstrate EasyEdit's commitment to providing comprehensive and realistic evaluation methodologies for knowledge editing across various domains and modalities.

Sources: [README.md:69-70](), [README.md:76-77]()

## Conclusion

EasyEdit provides a comprehensive benchmarking and evaluation framework for knowledge editing in large language models. By systematically assessing reliability, generalization, locality, portability, and efficiency, it enables researchers and practitioners to effectively compare different editing methods and select the most suitable approach for their specific needs. The framework continues to evolve with new evaluation methodologies and metrics to address the diverse and growing landscape of knowledge editing tasks.

---

