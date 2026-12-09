<!-- source: DeepWiki mcp.deepwiki.com · repo keirp/automatic_prompt_engineer · page 2 Web Interface · fetched 2026-11-28 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automatic_prompt_engineer/ape.py](automatic_prompt_engineer/ape.py)
- [demo.py](demo.py)

</details>



The Automatic Prompt Engineer (APE) web interface provides a user-friendly way to access and utilize the APE system for prompt optimization. This page documents the Gradio-based web interface, its features, and usage instructions. For information about the underlying APE logic, see [Core APE Logic](#3).

The web interface serves as the primary user-facing component of the APE system, allowing users to configure parameters, load example tasks, generate optimized prompts, and deploy them for testing - all through an intuitive graphical interface.

```mermaid
flowchart TD
    User["User"] --> WebUI["Web Interface\ndemo.py"]
    WebUI --> BasicMode["Basic Mode\nSimplified Options"]
    WebUI --> AdvancedMode["Advanced Mode\nCustom Templates"]
    WebUI --> DatasetTab["Dataset Tab\nLoad Example Tasks"]
    WebUI --> ResultsDisplay["Results Display\nPrompt Rankings"]
    
    BasicMode --> RunAPE["Run APE\nbasic_ape()"]
    AdvancedMode --> RunAPE
    DatasetTab --> InputData["Input Data\nparse_data()"]
    
    RunAPE --> CoreAPE["Core APE System\nape.find_prompts()"]
    InputData --> RunAPE
    
    CoreAPE --> ResultsDisplay
    ResultsDisplay --> PromptDeployment["Prompt Deployment\nrun_prompt()"]
    
    subgraph "Web Components"
        WebUI
        BasicMode
        AdvancedMode
        DatasetTab
        ResultsDisplay
        PromptDeployment
    end
    
    subgraph "Backend Functions"
        RunAPE
        InputData
        CoreAPE
    end
```

Sources: [demo.py:328-501]()

## Interface Overview

The web interface is implemented using Gradio, a Python library for creating web interfaces. The interface is divided into three main sections:

1. **APE Configuration**: Contains Basic, Advanced, and Dataset tabs for configuring the prompt optimization process
2. **Configuration Options**: Technical settings for the APE process, including model selection and parameters
3. **Results**: Displays the generated prompts, allows for prompt evaluation and deployment

The web interface is created and launched in the `get_demo()` function in `demo.py`, which defines the structure, components, and callback connections.

```mermaid
classDiagram
    class "Web Interface" {
        get_demo()
        APE Section
        Configuration Section
        Results Section
    }
    
    class "APE Section" {
        Basic Tab
        Advanced Tab
        Dataset Tab
    }
    
    class "Basic Tab" {
        prompt_gen_mode
        eval_template
        basic_cost
        basic_ape_button
    }
    
    class "Advanced Tab" {
        prompt_gen_template
        demos_template
        cost
        ape_button
    }
    
    class "Dataset Tab" {
        prompt_gen_data
        eval_data
        task
    }
    
    class "Configuration Section" {
        Basic Tab
        Advanced Tab
    }
    
    class "Results Section" {
        APE Results Tab
        Prompt Overview Tab
        Prompt Deployment Tab
        Prompt Score Tab
    }
    
    "Web Interface" *-- "APE Section"
    "Web Interface" *-- "Configuration Section"
    "Web Interface" *-- "Results Section"
    
    "APE Section" *-- "Basic Tab"
    "APE Section" *-- "Advanced Tab"
    "APE Section" *-- "Dataset Tab"
```

Sources: [demo.py:328-413]()

## Basic Mode

The Basic Mode provides a simplified interface for users who want a streamlined APE experience. It requires minimal configuration while still providing access to the core APE functionality.

### Components

- **Prompt Generation Mode**: A dropdown menu to select between 'forward' and 'insert' modes for prompt generation
- **Evaluation Template**: A text area for specifying the template used to evaluate prompts
- **Cost Estimation**: A button to estimate the cost of running APE with the current settings
- **APE Button**: Initiates the prompt optimization process with the specified settings

### Implementation

The Basic Mode uses the `basic_ape()` function, which is a wrapper around the `run_ape()` function with simpler parameters. When the APE button is clicked, it calls:

```python
basic_ape_button.click(basic_ape,
                       inputs=[prompt_gen_data, eval_data,  # Data
                               eval_template,  # Templates
                               eval_model, prompt_gen_model, prompt_gen_mode, 
                               num_prompts, eval_rounds,
                               prompt_gen_batch_size, eval_batch_size],
                       outputs=[output_df, generation_prompt_sample, 
                                evaluation_prompt_sample,
                                test_prompt, score_prompt, test_score])
```

Sources: [demo.py:142-151](), [demo.py:344-355](), [demo.py:451-458]()

## Advanced Mode

The Advanced Mode provides more customization options for expert users who need fine-grained control over the APE process.

### Components

- **Prompt Generation Template**: A text area for defining custom templates for generating prompts
- **Demos Template**: A text area for defining how example demonstrations are formatted
- **Additional Configuration**: Options for subsampling, demo counts, and more

### Implementation

The Advanced Mode uses the `advance_ape()` function, which provides additional parameters for customization:

```python
ape_button.click(advance_ape,
                 inputs=[prompt_gen_data, eval_data,  # Data
                         eval_template, prompt_gen_template, demos_template,  # Templates
                         eval_model, prompt_gen_model, prompt_gen_mode, 
                         num_prompts, eval_rounds,
                         prompt_gen_batch_size, eval_batch_size,  # Basic
                         num_subsamples, num_demos, num_samples, num_few_shot],  # Advanced
                 outputs=[output_df, generation_prompt_sample, evaluation_prompt_sample,
                          test_prompt, score_prompt, test_score])
```

Sources: [demo.py:154-171](), [demo.py:356-367](), [demo.py:459-467]()

## Dataset Management

The Dataset tab allows users to specify the data used for prompt generation and evaluation.

### Components

- **Data for Prompt Generation**: Input-output pairs used to generate candidate prompts
- **Data for Scoring**: Input-output pairs used to evaluate the generated prompts
- **Task Selection**: A dropdown menu to select from predefined benchmark tasks
- **Load Task Button**: Loads example data for the selected task

### Implementation

The data is loaded and parsed using these functions:

- `load_task()`: Loads predefined datasets for specific tasks
- `parse_data()`: Processes the data into the required format for APE

```mermaid
flowchart LR
    TaskSelect["Task Selection\ntask_types"] --> LoadTaskButton["Load Task Button"]
    LoadTaskButton --> LoadTaskFunction["load_task()\nLoads example data"]
    LoadTaskFunction --> DataFormatting["parse_data()\nFormat conversion"]
    DataFormatting --> |"prompt_gen_data"| APEFunction["run_ape()\nPrompt generation"]
    DataFormatting --> |"eval_data"| APEFunction
    APEFunction --> Results["Results Display"]
```

Sources: [demo.py:21-38](), [demo.py:369-377](), [demo.py:450]()

## Configuration Options

The Configuration section provides technical settings for fine-tuning the APE process.

### Basic Configuration Tab

- **Model Selection**: Dropdowns for selecting the prompt generation and evaluation models
- **Process Parameters**: Sliders for adjusting the number of prompts, evaluation rounds, and batch sizes

### Advanced Configuration Tab

- **Subsample Settings**: Controls for the number of subsamples and demos for instruction generation
- **Evaluation Settings**: Controls for the number of evaluation samples and few-shot examples

Sources: [demo.py:380-411]()

## Cost Estimation

The Cost Estimation feature allows users to estimate the API costs before running the APE process, which can be expensive for large datasets or many evaluation rounds.

### Implementation

Cost estimation is implemented through these functions:

- `basic_estimate_cost()`: For Basic Mode
- `advance_estimate_cost()`: For Advanced Mode

Both functions call the underlying `estimate_cost()` function, which calculates:

1. The cost of prompt generation based on the number of API calls required
2. The cost of prompt evaluation based on the evaluation method and number of samples

The estimated cost is displayed to the user, along with sample generation and evaluation queries.

```mermaid
flowchart TD
    CostButton["Cost Estimation Button"] --> EstimateFunction["estimate_cost()"]
    EstimateFunction --> GetGenQuery["get_generation_query()\nSample generation queries"]
    EstimateFunction --> GetEvalQuery["get_evaluation_query()\nSample evaluation queries"]
    GetGenQuery --> CalcGenCost["Calculate generation cost"]
    GetEvalQuery --> CalcEvalCost["Calculate evaluation cost"]
    CalcGenCost --> TotalCost["Total estimated cost"]
    CalcEvalCost --> TotalCost
    TotalCost --> DisplayCost["Display cost to user"]
```

Sources: [demo.py:174-248](), [demo.py:251-281](), [demo.py:469-484](), [automatic_prompt_engineer/ape.py:193-249]()

## Results Display

The Results section displays the output of the APE process and provides tools for working with the generated prompts.

### APE Results Tab

- Displays a ranked list of generated prompts and their scores in a dataframe
- Shows the top 15 prompts sorted by likelihood score

### Prompt Overview Tab

- Shows examples of the instruction generation and evaluation prompts
- Helps users understand how the system generates and evaluates prompts

### Prompt Deployment Tab

- Allows users to test a selected prompt with new inputs
- Uses the `run_prompt()` function to execute the prompt with the specified input

### Prompt Score Tab

- Enables scoring of custom prompts against the evaluation dataset
- Uses the `compute_score()` function to calculate the log likelihood score

Sources: [demo.py:413-446](), [demo.py:41-48](), [demo.py:284-325](), [demo.py:486-499]()

## Data Flow

The following diagram illustrates the complete data flow through the web interface, from user input to displayed results:

```mermaid
flowchart TD
    User["User"] --> |"Selects task"| TaskData["Task data loading\nload_task()"]
    User --> |"Configures parameters"| ConfigParams["Configuration parameters"]
    
    TaskData --> |"Parse data\nparse_data()"| InputData["Input-output pairs"]
    ConfigParams --> RunButton["Run APE button"]
    
    InputData --> RunButton
    RunButton --> |"Basic mode"| BasicAPE["basic_ape()"]
    RunButton --> |"Advanced mode"| AdvancedAPE["advance_ape()"]
    
    BasicAPE --> RunAPE["run_ape()"]
    AdvancedAPE --> RunAPE
    
    RunAPE --> CoreAPE["ape.find_prompts()"]
    CoreAPE --> |"prompts, scores"| ProcessResults["Process results\nprompts_to_df()"]
    
    ProcessResults --> DisplayResults["Display results\noutput_df"]
    DisplayResults --> SelectPrompt["Select best prompt"]
    SelectPrompt --> DeployPrompt["Deploy prompt\nrun_prompt()"]
    
    User --> |"Input for testing"| TestInput["Test input"]
    TestInput --> DeployPrompt
    DeployPrompt --> ModelOutput["Model output\ntest_output"]
```

Sources: [demo.py:58-139](), [demo.py:328-501]()

## Interface to Core APE Integration

The web interface integrates with the core APE system through several wrapper functions that simplify the usage of APE's underlying functionality.

The main integration points are:

1. `run_ape()`: The central function that connects the web interface to the core APE logic
2. `find_prompts()`: The core APE function that generates and evaluates prompts
3. `estimate_cost()`: Calculates the estimated cost of running APE
4. `run_prompt()`: Executes a prompt with a specific input

```mermaid
flowchart LR
    WebUI["Web Interface\ndemo.py"] --> WrapperFuncs["APE Wrapper Functions"]
    
    subgraph "Wrapper Functions"
        basic_ape["basic_ape()\nSimplified interface"]
        advance_ape["advance_ape()\nAdvanced interface"]
        run_ape["run_ape()\nMain wrapper function"]
        basic_estimate_cost["basic_estimate_cost()\nCost estimation"]
        advance_estimate_cost["advance_estimate_cost()\nAdvanced cost estimation"]
    end
    
    subgraph "Core APE Functions"
        find_prompts["ape.find_prompts()\nGenerate and evaluate prompts"]
        estimate_cost["ape.estimate_cost()\nCalculate API costs"]
        get_generation_query["ape.get_generation_query()\nGeneration sample"]
        get_evaluation_query["ape.get_evaluation_query()\nEvaluation sample"]
    end
    
    basic_ape --> run_ape
    advance_ape --> run_ape
    run_ape --> find_prompts
    run_ape --> get_generation_query
    run_ape --> get_evaluation_query
    
    basic_estimate_cost --> estimate_cost
    advance_estimate_cost --> estimate_cost
    estimate_cost --> get_generation_query
    estimate_cost --> get_evaluation_query
```

Sources: [demo.py:58-139](), [demo.py:142-171](), [demo.py:174-248](), [automatic_prompt_engineer/ape.py:105-160](), [automatic_prompt_engineer/ape.py:193-249]()

## Usage Example

To use the APE web interface:

1. Start the application by running `python demo.py`
2. Select a task from the dropdown or input your own dataset
3. Configure the parameters in the Basic or Advanced tab
4. Optionally, estimate the cost by clicking the "Estimate Cost" button
5. Click the "APE" button to start the prompt optimization process
6. Review the ranked list of generated prompts in the Results tab
7. Test the top-ranked prompt with new inputs in the Prompt Deployment tab

Sources: [demo.py:328-507]()

---

