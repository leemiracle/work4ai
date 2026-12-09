<!-- source: DeepWiki mcp.deepwiki.com · repo zou-group/textgrad · page 4 Multimodal Capabilities · fetched 2026-11-28 -->

# Multimodal Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/tasks/multimodal/__init__.py](textgrad/tasks/multimodal/__init__.py)
- [textgrad/tasks/multimodal/mathvista.py](textgrad/tasks/multimodal/mathvista.py)
- [textgrad/tasks/multimodal/scienceqa.py](textgrad/tasks/multimodal/scienceqa.py)

</details>



## Purpose and Scope

TextGrad's multimodal capabilities enable gradient-based optimization of text responses to visual question answering tasks. This system combines image inputs with text prompts, allowing optimization of language model responses using visual context. The multimodal framework supports datasets like MathVista for mathematical reasoning with images and ScienceQA for scientific question answering.

For core optimization concepts, see [Core Components](#2). For engine configuration with multimodal models, see [Engine System](#3). For practical multimodal optimization examples, see [Multimodal Optimization](#5.4).

## Task Loading System

The multimodal system uses a factory pattern to instantiate different multimodal datasets through a single entry point.

```mermaid
graph TB
    subgraph "Factory System"
        LoadTask["load_multimodal_instance_task()"]
        TaskName["task_name: str"]
        EvalAPI["evaluation_api: EngineLM"]
    end
    
    subgraph "Dataset Implementations"
        MathVista["MathVistaDataset"]
        ScienceQA["ScienceQADataset"]
    end
    
    subgraph "Core Integration"
        Dataset["Dataset (ABC)"]
        ImageQALoss["ImageQALoss"]
        Variable["Variable"]
    end
    
    TaskName --> LoadTask
    EvalAPI --> LoadTask
    
    LoadTask --> MathVista
    LoadTask --> ScienceQA
    
    Dataset <|-- MathVista
    Dataset <|-- ScienceQA
    
    MathVista --> ImageQALoss
    ScienceQA --> ImageQALoss
    
    ImageQALoss --> Variable
    
    style LoadTask fill:#e1f5fe
    style MathVista fill:#fff3e0
    style ScienceQA fill:#fff3e0
```

**Factory Function Usage**

The `load_multimodal_instance_task` function in [textgrad/tasks/multimodal/__init__.py:4-16]() serves as the main entry point:

| Task Name | Dataset Class | Split | Purpose |
|-----------|---------------|-------|---------|
| "mathvista" | `MathVistaDataset` | "testmini" | Visual math problem solving |
| "scienceqa" | `ScienceQADataset` | "test" | Science Q&A with images |

Sources: [textgrad/tasks/multimodal/__init__.py:4-16]()

## Dataset Architecture

Both multimodal datasets follow a consistent architecture pattern that integrates with TextGrad's core optimization framework.

```mermaid
graph TB
    subgraph "Dataset Instance"
        GetItem["__getitem__(index)"]
        ImageBytes["image_bytes"]
        Query["query: str"]
        Answer["answer"]
        QuesData["ques_data: dict"]
        TestObjective["test_time_objective"]
        EvalFn["instance_eval_fn"]
    end
    
    subgraph "Core Components"
        Variable["Variable"]
        ImageQALoss["ImageQALoss"]
        Engine["evaluation_api: EngineLM"]
    end
    
    subgraph "Processing Pipeline"
        ImageCompress["compress_image()"]
        TaskInstruction["task_instruction"]
        EvalInstruction["evaluation_instruction"]
    end
    
    GetItem --> ImageBytes
    GetItem --> Query
    GetItem --> Answer
    GetItem --> QuesData
    GetItem --> TestObjective
    GetItem --> EvalFn
    
    ImageCompress --> ImageBytes
    TaskInstruction --> Query
    
    TestObjective --> ImageQALoss
    ImageQALoss --> Variable
    Engine --> ImageQALoss
    
    EvalInstruction --> ImageQALoss
    
    style GetItem fill:#e1f5fe
    style TestObjective fill:#fff3e0
    style ImageQALoss fill:#f3e5f5
```

**Dataset Return Format**

Each dataset returns a tuple: `(image_bytes, query, answer, ques_data, test_time_objective, instance_eval_fn)`

Sources: [textgrad/tasks/multimodal/mathvista.py:277](), [textgrad/tasks/multimodal/scienceqa.py:154]()

## MathVista Integration

The `MathVistaDataset` handles visual mathematical reasoning problems from the AI4Math/MathVista dataset.

**Key Features:**
- Multiple question types: integer, float, list, multiple choice
- Precision handling for numerical answers
- Demo-based answer extraction using GPT-3.5-turbo
- Image compression for Claude models

```mermaid
graph TB
    subgraph "MathVistaDataset"
        Init["__init__(evaluation_api, root, split)"]
        GetItem["__getitem__(index)"]
        TaskInstr["get_default_task_instruction()"]
        EvalInstr["get_default_evaluation_instruction()"]
    end
    
    subgraph "Answer Processing"
        ExtractAnswer["extract_answer(response, problem)"]
        NormalizeAnswer["normalize_extracted_answer()"]
        DemoPrompt["demo_prompt (lines 46-83)"]
        CreateTest["create_test_prompt()"]
    end
    
    subgraph "Question Types"
        Integer["answer_type: integer"]
        Float["answer_type: float"]  
        List["answer_type: list"]
        MultiChoice["question_type: multi_choice"]
    end
    
    subgraph "Image Handling"
        CompressImage["compress_image()"]
        ClaudeFormat["Claude: JPEG compression"]
        DefaultFormat["Others: PNG format"]
    end
    
    Init --> GetItem
    GetItem --> CompressImage
    GetItem --> TaskInstr
    GetItem --> EvalInstr
    
    ExtractAnswer --> DemoPrompt
    ExtractAnswer --> CreateTest
    ExtractAnswer --> NormalizeAnswer
    
    NormalizeAnswer --> Integer
    NormalizeAnswer --> Float
    NormalizeAnswer --> List
    NormalizeAnswer --> MultiChoice
    
    CompressImage --> ClaudeFormat
    CompressImage --> DefaultFormat
    
    style MathVistaDataset fill:#e1f5fe
    style ExtractAnswer fill:#fff3e0
    style CompressImage fill:#f3e5f5
```

**Default Task Instruction:**
"You will answer a mathematical reasoning question based on an image. Please ensure you accurately interpret the image and think step by step."

**Answer Extraction Pipeline:**
1. Quick extraction attempts for direct formats
2. Falls back to GPT-3.5-turbo with demo prompt [textgrad/tasks/multimodal/mathvista.py:46-83]()
3. Normalizes based on question type and precision requirements

Sources: [textgrad/tasks/multimodal/mathvista.py:225-343]()

## ScienceQA Integration  

The `ScienceQADataset` handles scientific question answering with visual context from the derek-thomas/ScienceQA dataset.

**Key Features:**
- Multiple choice format with A-J options
- Context hints integration
- Choice similarity matching for answer normalization
- PNG image format preservation

```mermaid
graph TB
    subgraph "ScienceQADataset"
        Init["__init__(evaluation_api, root, split)"]
        LoadData["load_scienceqa_data()"]
        GetItem["__getitem__(index)"]
        Options["options: [A, B, C, ...]"]
    end
    
    subgraph "Data Loading"
        CacheCheck["Try load from disk cache"]
        HFLoad["load_dataset('derek-thomas/ScienceQA')"]
        FilterImg["filter(image is not None)"]
        AddPID["map: add pid index"]
    end
    
    subgraph "Query Construction"
        TaskInstr["task_instruction"]
        Hint["hint (optional)"]
        Question["question"]
        Choices["choices with (A), (B), ..."]
    end
    
    subgraph "Answer Processing"
        ExtractAnswer["extract_answer(response_text)"]
        FindSimilar["find_most_similar_choice()"]
        NormalizeAnswer["normalize_extracted_answer()"]
        PreprocessText["preprocess_text()"]
    end
    
    Init --> LoadData
    LoadData --> CacheCheck
    CacheCheck --> HFLoad
    HFLoad --> FilterImg
    FilterImg --> AddPID
    
    GetItem --> TaskInstr
    GetItem --> Hint
    GetItem --> Question
    GetItem --> Choices
    
    ExtractAnswer --> FindSimilar
    FindSimilar --> PreprocessText
    FindSimilar --> NormalizeAnswer
    
    style ScienceQADataset fill:#e1f5fe
    style LoadData fill:#fff3e0
    style ExtractAnswer fill:#f3e5f5
```

**Answer Extraction Process:**
1. Pattern matching for "Answer: (A)" format [textgrad/tasks/multimodal/scienceqa.py:67-69]()
2. Fallback to text after "Answer: " [textgrad/tasks/multimodal/scienceqa.py:72-74]()
3. Similarity matching using word overlap [textgrad/tasks/multimodal/scienceqa.py:47-58]()

Sources: [textgrad/tasks/multimodal/scienceqa.py:101-227]()

## Image Processing

Both datasets implement image compression to handle size constraints for different LLM providers.

**Compression Strategies:**

| Provider Type | Format | Compression | Max Size |
|---------------|--------|-------------|----------|
| Claude models | JPEG | Iterative resize (90% scale) | 3.6MB |
| Other models | PNG | Original format | No limit |

```mermaid
graph TB
    subgraph "Image Compression Pipeline"
        Input["decoded_image: PIL.Image"]
        CheckProvider["Check provider type"]
        ClaudeFlow["'claude' in model_string"]
        OtherFlow["Other providers"]
    end
    
    subgraph "Claude Compression"
        ConvertRGB["Convert to RGB if needed"]
        SaveJPEG["Save as JPEG"]
        CheckSize["size <= 3.6MB?"]
        Resize["Resize by 90%"]
        Buffer1["BytesIO buffer"]
    end
    
    subgraph "Standard Processing"
        SavePNG["Save as PNG"]
        Buffer2["BytesIO buffer"]
        Return["Return bytes"]
    end
    
    Input --> CheckProvider
    CheckProvider --> ClaudeFlow
    CheckProvider --> OtherFlow
    
    ClaudeFlow --> ConvertRGB
    ConvertRGB --> SaveJPEG
    SaveJPEG --> CheckSize
    CheckSize -->|No| Resize
    Resize --> SaveJPEG
    CheckSize -->|Yes| Buffer1
    Buffer1 --> Return
    
    OtherFlow --> SavePNG
    SavePNG --> Buffer2
    Buffer2 --> Return
    
    style Input fill:#e1f5fe
    style CheckProvider fill:#fff3e0
    style ConvertRGB fill:#f3e5f5
```

Sources: [textgrad/tasks/multimodal/mathvista.py:15-42](), [textgrad/tasks/multimodal/scienceqa.py:13-40]()

## Integration with Core Framework

Multimodal datasets integrate with TextGrad's core components through the `ImageQALoss` function and `Variable` system.

```mermaid
graph TB
    subgraph "Optimization Pipeline"
        Instance["instance: Variable"]
        TestObjective["test_time_objective()"]
        ImageQALoss["ImageQALoss"]
        Engine["evaluation_api: EngineLM"]
    end
    
    subgraph "Variable Creation"
        VarImage["Variable(image_bytes)"]
        VarQuestion["Variable(question)"]
        VarResponse["Variable(response)"]
        RequiresGrad["requires_grad: bool"]
    end
    
    subgraph "Loss Computation"
        EvalInstruction["evaluation_instruction"]
        LossCall["eval_fn(question, image, response)"]
        Gradient["Gradient computation"]
    end
    
    Instance --> TestObjective
    TestObjective --> VarImage
    TestObjective --> VarQuestion
    TestObjective --> ImageQALoss
    
    VarImage --> RequiresGrad
    VarQuestion --> RequiresGrad
    VarResponse --> RequiresGrad
    
    ImageQALoss --> EvalInstruction
    ImageQALoss --> LossCall
    ImageQALoss --> Engine
    
    LossCall --> Gradient
    
    style TestObjective fill:#e1f5fe
    style ImageQALoss fill:#fff3e0
    style Gradient fill:#f3e5f5
```

**Test-Time Objective Pattern:**
```python
def test_time_objective(instance: Variable):
    var_image = Variable(image, role_description="image input", requires_grad=False)
    var_question = Variable(question, role_description="question input", requires_grad=False)
    return eval_fn(question=var_question, image=var_image, response=instance)
```

**Evaluation Function Pattern:**
Both datasets provide instance-specific evaluation functions that extract and normalize answers, then compare with ground truth for scoring.

Sources: [textgrad/tasks/multimodal/mathvista.py:304-313](), [textgrad/tasks/multimodal/scienceqa.py:191-198](), [textgrad/tasks/multimodal/mathvista.py:335-342](), [textgrad/tasks/multimodal/scienceqa.py:220-227]()

---

