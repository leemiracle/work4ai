<!-- source: DeepWiki mcp.deepwiki.com · repo yizhongw/self-instruct · page 5 Evaluation Framework · fetched 2026-11-28 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_eval/README.md](human_eval/README.md)
- [human_eval/user_oriented_instructions.jsonl](human_eval/user_oriented_instructions.jsonl)

</details>



The Evaluation Framework in Self-Instruct provides a methodical approach for assessing how well language models follow natural language instructions. Unlike traditional NLP benchmarks that focus on well-studied tasks, this framework evaluates models on practical, user-oriented tasks that better reflect real-world applications.

Sources: [README.md:32-33](), [human_eval/README.md:1-7]()

## Purpose and Components

The Self-Instruct Evaluation Framework consists of:

1. A curated dataset of 252 expert-written user-oriented tasks
2. A methodology for evaluating model responses to these tasks
3. Prediction files from various models for comparative analysis

This framework allows researchers to measure improvements in instruction-following capabilities after fine-tuning with Self-Instruct, providing a means to quantify the effectiveness of the approach.

Sources: [human_eval/README.md:3-7]()

## Integration with Self-Instruct System

The Evaluation Framework serves as the final stage in the Self-Instruct pipeline, assessing whether the generated instructions and fine-tuning process actually improve the model's instruction-following capabilities.

**Diagram: Evaluation Framework in Self-Instruct Pipeline**

```mermaid
flowchart TD
    A["data/seed_tasks.jsonl"] --> B["Instruction Generation"]
    B --> C["Classification Detection"]
    C --> D["Instance Generation"]
    D --> E["Data Preparation"]
    E --> F["Fine-tuning"]
    F --> G["Fine-tuned Model"]
    G --> H["Evaluation Framework"]
    H --> I["human_eval/user_oriented_instructions.jsonl"]
    I --> J["Model Predictions"]
    J --> K["human_eval/predictions/*.jsonl"]
    K --> L["Performance Assessment"]
```

Sources: [README.md:15-19](), [README.md:32-33]()

## Evaluation Dataset Structure

The evaluation dataset is stored in `human_eval/user_oriented_instructions.jsonl` and contains 252 instructions designed to test a wide range of instruction-following capabilities. Each entry in the dataset follows a consistent structure.

**Diagram: Evaluation Data Structure**

```mermaid
flowchart TD
    A["Task Entry in JSONL"] --> B["id: unique identifier"]
    A --> C["motivation_app: application context"]
    A --> D["instruction: task description"]
    A --> E["instances: array of examples"]
    E --> F["input: task input"]
    E --> G["output: expected output"]
```

**Sample task from the dataset:**

```json
{
  "id": "user_oriented_task_0",
  "motivation_app": "Grammarly",
  "instruction": "The sentence you are given might be too wordy, complicated, or unclear. Rewrite the sentence and make your writing clearer by keeping it concise. Whenever possible, break complex sentences into multiple sentences and eliminate unnecessary words.",
  "instances": [
    {
      "input": "If you have any questions about my rate or if you find it necessary to increase or decrease the scope for this project, please let me know.",
      "output": "If you have any questions about my rate or find it necessary to increase or decrease this project's scope, please let me know."
    }
  ]
}
```

Sources: [human_eval/user_oriented_instructions.jsonl:1-7]()

## Task Diversity

The tasks in the evaluation dataset cover a diverse range of applications and scenarios, including:

| Application Type | Examples | Task Count |
|-----------------|----------|------------|
| Writing assistance | Grammarly, editing, proofreading | 26 |
| Email & communication | Gmail, message composition | 18 |
| Social media | Twitter, LinkedIn, Reddit | 22 |
| Programming & technical | StackOverflow, GitHub, coding assistance | 23 |
| E-commerce | Amazon, product descriptions | 12 |
| Media & content | Netflix, Spotify recommendations | 19 |
| Educational | Coursera, learning assistance | 14 |
| Productivity | MS Office, Notion, calendars | 20 |
| Reference | Wikipedia, dictionaries | 18 |
| Other applications | Travel, weather, specialized tools | 80 |

This diversity ensures that the evaluation framework tests a model's ability to handle various types of instructions across different domains and contexts.

Sources: [human_eval/user_oriented_instructions.jsonl]()

## Evaluation Process

The evaluation process follows a structured workflow from task selection to performance assessment.

**Diagram: Evaluation Framework Workflow**

```mermaid
flowchart TD
    A["human_eval/user_oriented_instructions.jsonl"] --> B["Model Inference"]
    B --> C["Generate Predictions"]
    C --> D["Store in human_eval/predictions/*.jsonl"]
    D --> E["Human Evaluation"]
    E --> F["Quantitative & Qualitative Assessment"]
```

The evaluation process follows these steps:

1. **Task Selection**: Each task from `human_eval/user_oriented_instructions.jsonl` provides an instruction, input, and expected output
2. **Model Inference**: The instruction and input are fed to the model being evaluated
3. **Response Generation**: The model generates responses based on the instructions
4. **Response Storage**: Responses are saved in prediction files in the `human_eval/predictions/` directory
5. **Human Evaluation**: Human evaluators assess the model's performance by comparing its outputs with expected results
6. **Performance Analysis**: Results are analyzed to measure the model's instruction-following capability

Sources: [human_eval/README.md:5-7]()

## Available Model Predictions

The repository includes prediction files from several models for comparison:

| Model | Prediction File | Description |
|-------|----------------|-------------|
| Base davinci | `human_eval/predictions/davinci_predictions.jsonl` | Original GPT-3 model without instruction tuning |
| text-davinci variants | `human_eval/predictions/text-davinci-00*_predictions.jsonl` | Different versions of OpenAI's text-davinci models |
| Self-Instruct tuned | `human_eval/predictions/davinci-self-instruct_predictions.jsonl` | davinci fine-tuned with Self-Instruct data |
| SuperNI tuned | `human_eval/predictions/davinci-superni-ft_predictions.jsonl` | davinci fine-tuned on SuperNatural Instructions |

These prediction files allow researchers to compare the performance of different models on identical tasks, providing a basis for evaluating the effectiveness of Self-Instruct fine-tuning.

Sources: [human_eval/README.md:7]()

## Using the Evaluation Framework

To evaluate a new model using this framework:

1. **Prepare the tasks**: Load the 252 tasks from `human_eval/user_oriented_instructions.jsonl`
2. **Generate responses**: For each task:
   - Extract the instruction and input
   - Feed them to your model
   - Collect the model's generated output
3. **Store predictions**: Save the outputs in a structured format similar to the existing prediction files
4. **Conduct evaluation**: Compare your model's responses with:
   - Expected outputs in the original dataset
   - Outputs from other models in the prediction files
5. **Assess performance**: Evaluate the quality of responses based on:
   - Accuracy (correctness of the response)
   - Adherence to instructions
   - Completeness of the response
   - Relevance to the task

**Diagram: Model Evaluation Process**

```mermaid
sequenceDiagram
    participant T as Task Entry
    participant M as Model
    participant P as Predictions
    participant E as Evaluation
    
    T->>M: instruction + input
    M->>P: generate response
    P->>E: compare with expected output
    E->>E: assess instruction-following quality
```

Sources: [human_eval/README.md:5-7]()

## Conclusion

The Evaluation Framework provides a robust methodology for assessing a language model's instruction-following capabilities in practical, user-oriented scenarios. By using this framework, researchers can quantitatively measure the improvements gained through Self-Instruct fine-tuning compared to baseline models, demonstrating the effectiveness of the approach for aligning language models with human instructions.

Sources: [README.md:32-33](), [human_eval/README.md:1-7]()

---

