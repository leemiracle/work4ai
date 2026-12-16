<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 10 Tutorials and Examples · fetched 2026-11-19 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial/1.1_mixed_template.py](tutorial/1.1_mixed_template.py)
- [tutorial/2.1_conditional_generation.py](tutorial/2.1_conditional_generation.py)

</details>



This page provides a practical guide to OpenPrompt's tutorial scripts and example implementations. It serves as a starting point for users who want to learn how to implement prompt-based learning approaches using the OpenPrompt framework. For detailed explanations of core concepts, see [Core Concepts](#2), and for specific component implementations, refer to pages on [Templates](#3) and [Verbalizers](#4).

## Tutorial Structure and Workflow

OpenPrompt tutorials follow a consistent pattern that reflects the typical workflow when using the framework. This pattern is illustrated below:

```mermaid
flowchart LR
    subgraph "Tutorial Workflow"
        direction LR
        DataLoad["1. Load Dataset"] --> PLMLoad["2. Load PLM"]
        PLMLoad --> TemplateInit["3. Initialize Template"]
        TemplateInit --> VerbInit["4. Initialize Verbalizer\n(Classification only)"]
        VerbInit --> DataLdr["5. Create PromptDataLoader"]
        DataLdr --> ModelInit["6. Initialize PromptModel"]
        ModelInit --> Training["7. Train Model"]
        Training --> Eval["8. Evaluate Results"]
    end
```

Sources: [tutorial/1.1_mixed_template.py:1-126](), [tutorial/2.1_conditional_generation.py:1-156]()

## Available Tutorials

OpenPrompt includes several tutorial examples demonstrating different use cases and techniques:

```mermaid
graph TD
    subgraph "OpenPrompt Tutorials"
        direction TB
        Root["Tutorial Examples"] --> Class["Classification Tutorials"]
        Root --> Gen["Generation Tutorials"]
        Root --> Adv["Advanced Techniques"]
        
        Class --> MixedTemp["Mixed Template Classification\n(1.1_mixed_template.py)"]
        Class --> ManualTemp["Manual Template Classification"]
        Class --> SoftTemp["Soft Template Classification"]
        
        Gen --> CondGen["Conditional Generation\n(2.1_conditional_generation.py)"]
        Gen --> PrefixTune["Prefix Tuning Generation"]
        
        Adv --> LMBFF["LM-BFF Prompt Search"]
        Adv --> ProtoVerb["Prototypical Verbalizer"]
        Adv --> AutoPrompt["Automatic Prompt Generation"]
    end
```

Sources: [tutorial/1.1_mixed_template.py:1-126](), [tutorial/2.1_conditional_generation.py:1-156]()

## Classification Examples

### Mixed Template Classification Example

The mixed template classification tutorial demonstrates how to use a combination of fixed text and soft (learnable) tokens in a template for a classification task.

```mermaid
graph TD
    subgraph "Classification Example Components"
        direction TB
        Dataset["SuperGLUE CB Dataset"] --> InputEx["InputExample Objects"]
        InputEx --> MixedTemp["MixedTemplate"]
        MixedTemp --> PromptDL["PromptDataLoader"]
        
        ManualVerb["ManualVerbalizer\n(yes, no, maybe)"] --> PromptClass["PromptForClassification"]
        MixedTemp --> PromptClass
        PLM["T5-base PLM"] --> PromptClass
        
        PromptDL --> Train["Training Loop"]
        PromptClass --> Train
        Train --> Eval["Accuracy Evaluation"]
    end
```

Key components in the classification example:
- `MixedTemplate`: Combines fixed text with learnable soft tokens
- `ManualVerbalizer`: Maps model outputs to class labels
- Separate optimization strategy for PLM parameters and template parameters

Sources: [tutorial/1.1_mixed_template.py:22-30](), [tutorial/1.1_mixed_template.py:48-58](), [tutorial/1.1_mixed_template.py:60-66]()

### Sample Classification Code Structure

The classification example follows this general structure:

1. **Load and process dataset**:
```python
dataset = {}
for split in ['train', 'validation', 'test']:
    dataset[split] = []
    for data in raw_dataset[split]:
        input_example = InputExample(text_a=data['premise'], 
                                    text_b=data['hypothesis'], 
                                    label=int(data['label']))
        dataset[split].append(input_example)
```

2. **Define template and verbalizer**:
```python
mytemplate = MixedTemplate(model=plm, tokenizer=tokenizer, 
                          text='{"placeholder":"text_a"} {"soft"} {"soft"} {"placeholder":"text_b"} {"soft"} {"mask"}.')
                          
myverbalizer = ManualVerbalizer(tokenizer, num_classes=3,
                               label_words=[["yes"], ["no"], ["maybe"]])
```

3. **Initialize model and train**:
```python
prompt_model = PromptForClassification(plm=plm, template=mytemplate, verbalizer=myverbalizer)
# Training loop and evaluation code
```

Sources: [tutorial/1.1_mixed_template.py:8-14](), [tutorial/1.1_mixed_template.py:25-29](), [tutorial/1.1_mixed_template.py:48-53](), [tutorial/1.1_mixed_template.py:62-65]()

## Generation Examples

### Conditional Generation Example

The conditional generation tutorial demonstrates how to use prefix tuning for text generation tasks, using the WebNLG dataset for data-to-text generation.

```mermaid
graph TD
    subgraph "Generation Example Components"
        direction TB
        Dataset["WebNLG Dataset"] --> InputEx["InputExample Objects"]
        InputEx --> PrefixTemp["PrefixTuningTemplate"]
        PrefixTemp --> PromptDL["PromptDataLoader"]
        
        PLM["T5 or GPT-2 Model"] --> PromptGen["PromptForGeneration"]
        PrefixTemp --> PromptGen
        GenArgs["Generation Arguments\n(beam size, temperature, etc.)"] --> GenFunc["Generation Function"]
        
        PromptDL --> Train["Training Loop"]
        PromptGen --> Train
        Train --> GenFunc
        GenFunc --> Metrics["BLEU Evaluation"]
    end
```

Key components in the generation example:
- `PrefixTuningTemplate`: Implements prefix tuning for generation
- `PromptForGeneration`: Model for text generation with prompts
- Generation arguments controlling output (beam search, temperature, etc.)
- Training with teacher forcing and freezing PLM parameters

Sources: [tutorial/2.1_conditional_generation.py:32-38](), [tutorial/2.1_conditional_generation.py:65-70](), [tutorial/2.1_conditional_generation.py:118-129]()

### Sample Generation Code Structure

The generation example follows this structure:

1. **Define PrefixTuningTemplate**:
```python
mytemplate = PrefixTuningTemplate(model=plm, tokenizer=tokenizer, 
                                 text=' {"placeholder":"text_a"} {"special": "<eos>"} {"mask"} ', 
                                 using_decoder_past_key_values=False)
```

2. **Initialize PromptForGeneration**:
```python
prompt_model = PromptForGeneration(plm=plm, template=mytemplate, 
                                   freeze_plm=True, tokenizer=tokenizer)
```

3. **Define generation arguments**:
```python
generation_arguments = {
    "max_length": 512,
    "min_length": 5,
    "temperature": 1.0,
    "do_sample": False,
    "top_k": 0,
    "top_p": 0.9,
    "num_beams": 5,
    # Additional parameters
}
```

4. **Train and generate**:
```python
# Training loop
# Evaluation function that generates text and calculates metrics
```

Sources: [tutorial/2.1_conditional_generation.py:32-38](), [tutorial/2.1_conditional_generation.py:65-70](), [tutorial/2.1_conditional_generation.py:118-129](), [tutorial/2.1_conditional_generation.py:131-156]()

## Component Relationships in Tutorials

The following diagram illustrates how natural language space concepts map to code entities in OpenPrompt tutorials:

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawInput["Raw Input Text"] --> PromptedText["Prompted Text with Mask Token"]
        PromptedText --> TokenLogits["Token Logits at Mask Position"]
        TokenLogits --> ClassLabels["Classification Labels\nor Generated Text"]
    end
    
    subgraph "Code Entity Space"
        InputExample["InputExample Class"] --> Template["Template Classes\n(ManualTemplate, MixedTemplate,\nPrefixTuningTemplate, etc.)"]
        Template --> PromptDataLoader["PromptDataLoader Class"]
        PromptDataLoader --> PromptModel["PromptModel Classes\n(PromptForClassification,\nPromptForGeneration)"]
        Verbalizer["Verbalizer Classes\n(ManualVerbalizer, etc.)"] --> PromptModel
        PromptModel --> Output["Model Output\n(Classification or Generation)"]
    end
    
    RawInput -.-> InputExample
    PromptedText -.-> Template
    TokenLogits -.-> Verbalizer
    ClassLabels -.-> Output
```

Sources: [tutorial/1.1_mixed_template.py:1-126](), [tutorial/2.1_conditional_generation.py:1-156]()

## Data Flow in Tutorials

The following diagram shows the typical data flow in OpenPrompt tutorials:

```mermaid
flowchart LR
    subgraph "Data Flow Through System"
        direction LR
        NLData["Natural Language Data"] --> DataProcessor["Dataset Processor\n(e.g., WebNLGProcessor)"]
        DataProcessor --> InputExample["InputExample Objects"]
        InputExample --> Template["Template.wrap_one_example()"]
        Template --> TokenizerWrapper["TokenizerWrapper.tokenize()"]
        TokenizerWrapper --> InputFeatures["InputFeatures"]
        InputFeatures --> PromptDataLoader["PromptDataLoader Batching"]
        PromptDataLoader --> PromptModel["PromptModel Forward Pass"]
        PromptModel --> |"For Classification"| Verbalizer["Verbalizer Processing"]
        PromptModel --> |"For Generation"| Generator["Text Generation"]
        Verbalizer --> Output["Classification Output"]
        Generator --> GeneratedText["Generated Text"]
    end
```

Sources: [tutorial/1.1_mixed_template.py:6-14](), [tutorial/1.1_mixed_template.py:38-42](), [tutorial/2.1_conditional_generation.py:20-24](), [tutorial/2.1_conditional_generation.py:49-63]()

## Running Tutorials

To run the tutorial examples:

1. Clone the OpenPrompt repository
2. Install the required dependencies
3. Download or prepare the required datasets
4. Run the tutorial scripts, for example:
   ```bash
   python tutorial/1.1_mixed_template.py
   python tutorial/2.1_conditional_generation.py --model t5 --model_name_or_path t5-base
   ```

Each tutorial can be modified to experiment with different:
- Pre-trained language models
- Template designs
- Verbalizer configurations (for classification)
- Training hyperparameters
- Generation parameters (for generation tasks)

Sources: [tutorial/1.1_mixed_template.py:1-126](), [tutorial/2.1_conditional_generation.py:9-18]()

## Common Patterns in Tutorials

When using the tutorials as reference, note these common patterns:

1. **Component Initialization**: All tutorials follow a standard order of component initialization (dataset → PLM → template → [verbalizer] → model)

2. **Optimization Strategies**: 
   - Classification examples often use different optimizers for PLM and prompt parameters
   - Generation examples typically freeze the PLM and only update template parameters

3. **Evaluation**: 
   - Classification uses accuracy or other classification metrics
   - Generation uses BLEU or other text generation metrics

4. **Training Loop Structure**: Standard PyTorch training loop with forward pass, loss calculation, backward pass, and optimization step

Sources: [tutorial/1.1_mixed_template.py:73-102](), [tutorial/2.1_conditional_generation.py:74-91](), [tutorial/2.1_conditional_generation.py:99-113]()

---

