<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/courses · page 4 Prompt Evaluations · fetched 2026-11-19 -->

# Prompt Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb](prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb)
- [prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb](prompt_evaluations/02_workbench_evals/02_workbench_evals.ipynb)
- [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb](prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb)
- [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb](prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb)
- [prompt_evaluations/README.md](prompt_evaluations/README.md)

</details>



This page provides a comprehensive guide to evaluating prompts for large language models (LLMs). Prompt evaluations (or "evals") are systematic approaches for measuring the quality and effectiveness of prompts when interacting with LLMs like Claude. Proper evaluation methods help ensure that your prompts produce the desired outputs consistently and reliably across different scenarios.

The content covers different evaluation approaches, including human-graded, code-graded, and model-graded evaluations, with particular focus on practical implementation techniques. This wiki explains how to create, structure, and analyze evaluation results to optimize prompt performance.

## Why Evaluations Matter

Evaluations are critical for developing robust AI applications for two key reasons:

1. They transform prompting from an art into a science, establishing objective metrics for success
2. While they require upfront investment, evaluations ultimately save time and improve product quality

As noted by Anthropic's Solutions Architects:

> "The (in)ability for teams to measure the performance of their models is the biggest blocker of production use cases for LLMs and also makes prompting an art instead of a science"

> "Even though evals take a lot of time, doing them up front will save developer time in the long run and result in better products getting out much sooner"

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27]()

## Evaluation Approaches Overview

There are three primary approaches to evaluating prompts, each with different tradeoffs in terms of cost, scale, and objectivity:

```mermaid
flowchart TB
    A["Prompt Evaluations"] --> B["Human-graded"]
    A --> C["Code-graded"]
    A --> D["Model-graded"]
    
    B --> B1["Anthropic Workbench"]
    
    C --> C1["Basic Code Graders"]
    C --> C2["Classification Evals"]
    C --> C3["Promptfoo Code Graders"]
    
    D --> D1["Promptfoo Model Graders"]
    D --> D2["Custom Model Graders"]
    
    subgraph "Promptfoo Integration"
        C3
        D1
        D2
    end
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Prompt Evaluation Methods Overview**

Sources: [README.md:1-15](), [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27]()

### Comparison of Evaluation Approaches

| Approach | Pros | Cons | Best For |
|----------|------|------|----------|
| Human-graded | High quality, nuanced feedback | Expensive, slow, harder to scale | Complex tasks, subjective judgments |
| Code-graded | Objective, reproducible, scalable | Limited to quantifiable outcomes | Structured outputs, factual accuracy |
| Model-graded | Balance of flexibility and scale | Potential for evaluation biases | Subjective assessments that need scale |

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27]()

## Evaluation Process Workflow

The typical evaluation workflow follows these steps, regardless of which evaluation approach you choose:

```mermaid
flowchart LR
    A["Define Test Cases"] --> B["Design Prompts"]
    B --> C["Execute Tests"]
    C --> D["Evaluate Results"]
    D --> E["Analyze Failures"]
    E --> F["Refine Prompts"]
    F -->|"Iterate"| C
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Evaluation Process Workflow**

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-30]()

## Human-Graded Evaluations

Human-graded evaluations involve manual assessment of model outputs against defined criteria. This approach leverages human judgment to evaluate nuanced aspects of responses.

### Anthropic Workbench

The Anthropic Workbench provides a structured environment for human evaluations, allowing for:

- Consistent evaluation frameworks
- Collaborative assessment
- Tracking of evaluator agreement
- Evaluation history and trend analysis

Human evaluations are particularly valuable for:
- Subjective qualities (tone, style, helpfulness)
- Complex reasoning tasks
- Creative outputs
- Sensitive content assessment

Sources: [prompt_evaluations/README.md:7]()

## Code-Graded Evaluations

Code-graded evaluations use programmatic methods to assess model outputs. These evaluations are objective, reproducible, and can be automated at scale.

### Types of Code-Graded Evaluations

```mermaid
flowchart TB
    A["Code-Graded Evaluations"] --> B["Basic Code Graders"]
    A --> C["Classification Evaluations"]
    A --> D["Promptfoo Integrations"]
    
    B --> B1["Regex Matching"]
    B --> B2["String Comparisons"]
    B --> B3["JSON Structure Validation"]
    
    C --> C1["Multi-class Classification"]
    C --> C2["Binary Classification"]
    
    D --> D1["Custom Test Cases"]
    D --> D2["Reusable Evaluation Components"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Code-Graded Evaluation Types**

Sources: [prompt_evaluations/README.md:8-9](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-30](), [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb]()

### Basic Code Graders

Basic code graders use simple programmatic checks to evaluate model outputs:

- String matching/comparison
- Regular expressions
- JSON structure validation
- Statistical measures

These are best for scenarios where the expected output has a clear, definable structure.

Example implementation approach:

```python
def evaluate_response(model_output, expected_output):
    # Basic string matching
    if model_output.strip() == expected_output.strip():
        return True, "Perfect match"
    
    # Check if expected content is present
    if expected_output in model_output:
        return True, "Contains expected output"
    
    # More complex evaluation logic can be added here
    
    return False, "Did not meet expected criteria"
```

Sources: [prompt_evaluations/README.md:8](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-30]()

### Classification Evaluations

Classification evaluations assess whether model outputs fall into predefined categories:

- Binary classifications (yes/no, correct/incorrect)
- Multi-class classifications (categories, topics, sentiment)
- Error type classifications

These evaluations are particularly useful for:
- Sentiment analysis
- Topic classification
- Intent recognition
- Error analysis

Sources: [prompt_evaluations/README.md:9](), [prompt_evaluations/04_code_graded_classification_evals/04_code_graded_classification_evals.ipynb]()

## Promptfoo Framework

Promptfoo is a central tool in the evaluation ecosystem that supports multiple evaluation methodologies. It provides a unified framework for creating, running, and analyzing evaluations.

```mermaid
flowchart TB
    A["Promptfoo Framework"] --> B["Test Configuration"]
    A --> C["Execution Engine"]
    A --> D["Evaluation Methods"]
    A --> E["Results Analysis"]
    
    B --> B1["Test Cases"]
    B --> B2["Expected Outputs"]
    B --> B3["Prompt Templates"]
    
    C --> C1["Model Integration"]
    C --> C2["Batch Processing"]
    
    D --> D1["Code Graders"]
    D --> D2["Model Graders"]
    D --> D3["Custom Graders"]
    
    E --> E1["Success Metrics"]
    E --> E2["Failure Analysis"]
    E --> E3["Visualization"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Promptfoo Framework Components**

### Promptfoo Integration With Different Evaluation Methods

Promptfoo supports integrating various evaluation approaches within a unified framework:

```mermaid
flowchart TB
    A["Promptfoo"] --> B["Code-Graded"]
    A --> C["Model-Graded"]
    A --> D["Custom Grading"]
    
    B --> B1["Code Evaluations"]
    B --> B2["Classification Evals"]
    
    C --> C1["LLM as Judge"]
    C --> C2["Comparative Evals"]
    
    D --> D1["Domain-Specific Evaluators"]
    D --> D2["Hybrid Approaches"]
    
    B1 --> E["Evaluation Results"]
    B2 --> E
    C1 --> E
    C2 --> E
    D1 --> E
    D2 --> E
    
    E --> F["Analysis & Improvement"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Promptfoo Integration with Evaluation Methods**

Sources: [prompt_evaluations/README.md:10-14](), [prompt_evaluations/05_prompt_foo_code_graded_animals/lesson.ipynb](), [prompt_evaluations/06_prompt_foo_code_graded_classification/lesson.ipynb](), [prompt_evaluations/07_prompt_foo_custom_graders/lesson.ipynb](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb]()

## Model-Graded Evaluations

Model-graded evaluations use LLMs themselves to evaluate outputs, creating a balance between the flexibility of human evaluation and the scalability of code-based approaches.

### Key Approaches to Model-Graded Evaluations

1. **Standard Promptfoo Model Graders**
   - Using predefined evaluation prompts
   - Configurable criteria and scoring

2. **Custom Model Graders**
   - Domain-specific evaluation criteria
   - Specialized evaluation prompts for specific use cases
   - Fine-tuned evaluation logic

### Benefits of Model-Graded Evaluations

- Can evaluate subjective qualities (helpfulness, creativity, relevance)
- More scalable than human evaluation
- More flexible than rigid code-based evaluation
- Suitable for evaluating reasoning, explanation quality, and nuanced responses

Sources: [prompt_evaluations/README.md:13-14](), [prompt_evaluations/08_prompt_foo_model_graded/lesson.ipynb](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb]()

## Building Custom Evaluation Systems

For specialized use cases, custom evaluation systems can be developed to address specific requirements:

### Components of Custom Evaluation Systems

```mermaid
flowchart TB
    A["Custom Evaluation System"] --> B["Domain-Specific Test Cases"]
    A --> C["Specialized Grading Logic"]
    A --> D["Analysis Pipeline"]
    
    B --> B1["Representative Examples"]
    B --> B2["Edge Cases"]
    
    C --> C1["Custom Metrics"]
    C --> C2["Industry-Specific Criteria"]
    
    D --> D1["Error Categorization"]
    D --> D2["Improvement Recommendations"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

**Diagram: Custom Evaluation System Components**

Custom evaluations are particularly valuable for:
- Industry-specific applications (healthcare, legal, finance)
- Compliance requirements
- Specialized content requirements
- Proprietary knowledge domains

Sources: [prompt_evaluations/README.md:14](), [prompt_evaluations/09_custom_model_graded_prompt_foo/lesson.ipynb]()

## Evaluation Implementation Best Practices

When implementing evaluations, consider these best practices:

1. **Mix evaluation approaches** - Use human, code, and model evaluations in combination
2. **Start with clear criteria** - Define what constitutes success before designing evaluations
3. **Prioritize evaluation quality** - Poor evaluations lead to poor optimization
4. **Test diverse scenarios** - Include edge cases and failure modes
5. **Iterate evaluation methods** - Refine your evaluation approach alongside your prompts
6. **Document evaluation criteria** - Make evaluation decisions transparent and reproducible

Sources: [prompt_evaluations/01_intro_to_evals/01_intro_to_evals.ipynb:7-27](), [prompt_evaluations/03_code_graded_evals/03_code_graded.ipynb:1-30]()

## Course Structure

The Anthropic courses repository provides a structured learning path through evaluations with nine lessons:

1. Evaluations 101
2. Writing human-graded evals with Anthropic's Workbench
3. Writing simple code-graded evals
4. Writing a classification eval
5. Promptfoo for evals: an introduction
6. Writing classification evals with promptfoo
7. Custom graders with promptfoo
8. Model-graded evals with promptfoo
9. Custom model-graded evals with promptfoo

This structure progresses from basic concepts to advanced implementation techniques, with a focus on practical application.

Sources: [prompt_evaluations/README.md:5-14]()

## Conclusion

Effective prompt evaluation is essential for developing reliable LLM applications. By implementing structured evaluations, developers can:

- Quantify prompt performance objectively
- Identify and address failure cases systematically
- Build confidence in LLM application behavior
- Transition from trial-and-error to data-driven prompt engineering

The tools, frameworks, and methodologies covered in this wiki provide a comprehensive foundation for implementing effective evaluation systems in production LLM applications.

---

