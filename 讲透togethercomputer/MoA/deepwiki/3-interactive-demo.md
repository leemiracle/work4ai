<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/MoA · page 3 Interactive Demo · fetched 2026-12-02 -->

# Interactive Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bot.py](bot.py)
- [requirements.txt](requirements.txt)

</details>



The Interactive Demo is a command-line interface (CLI) application that allows users to directly interact with the MoA (Mixture-of-Agents) system. This page documents how to use the interactive demo, its available configuration options, and explains how it supports multi-turn conversations with the MoA architecture.

For information about the core MoA architecture, see [Core Architecture](#2). For details on the evaluation framework, see [Evaluation Framework](#4).

## Overview

The Interactive Demo (`bot.py`) provides a user-friendly way to experience MoA's capabilities through a text-based interface. It demonstrates how MoA leverages multiple reference models to generate a high-quality aggregated response, allowing users to engage in either single-turn or multi-turn conversations.

```mermaid
graph TD
    User["User Input"] --> CLI["CLI Interface (bot.py)"]
    CLI --> RefModels["Reference Models"]
    RefModels --> Aggregation["Aggregation Process"]
    Aggregation --> FinalResponse["Final Response"]
    FinalResponse --> CLI
    CLI --> User

    subgraph "MoA Process"
        RefModels
        Aggregation
    end
```

Sources: [bot.py:85-215]()

## Getting Started

To run the interactive demo, you need to have the required dependencies installed and then execute the `bot.py` script:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the interactive demo
python bot.py
```

When launched, the demo displays a welcome message explaining the MoA concept and lists the default reference models used in the demo. It then prompts you to configure your session before starting the conversation.

Sources: [bot.py:21-32](), [requirements.txt:1-6]()

## User Interface Components

The interactive demo uses the `rich` library to provide an enhanced command-line interface with formatting, colors, and markdown support.

```mermaid
flowchart TD
    subgraph "UI Components"
        Console["Console\n(rich.console.Console)"]
        Markdown["Markdown Renderer\n(rich.markdown.Markdown)"]
        Prompt["Interactive Prompt\n(rich.prompt.Prompt)"]
        Status["Status Indicator\n(console.status)"]
    end

    subgraph "User Interaction Flow"
        Welcome["Welcome Message"]
        Config["Configuration Prompts"]
        UserInput["User Prompt Input"]
        ProcessingStatus["Model Query Status"]
        OutputDisplay["Response Display"]
    end

    Console --> Welcome
    Console --> OutputDisplay
    Markdown --> Welcome
    Prompt --> Config
    Prompt --> UserInput
    Status --> ProcessingStatus
```

Sources: [bot.py:9-14](), [bot.py:19-32](), [bot.py:104-139](), [bot.py:169-170](), [bot.py:185-204]()

## Configuration Options

The interactive demo provides several configuration options that can be set at startup:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model` | The primary model used as the aggregator | "Qwen/Qwen2-72B-Instruct" |
| `reference_models` | List of models to use as references | Qwen2-72B, Qwen1.5-72B, Mixtral-8x22B, DBRX |
| `temperature` | Controls randomness in generation (0-1) | 0.7 |
| `max_tokens` | Maximum response length | 512 |
| `rounds` | Number of refinement rounds | 1 |
| `multi_turn` | Enable conversation context | True |

Users can configure these options when starting the demo through the CLI prompts or by passing arguments when running `bot.py`.

Sources: [bot.py:85-103](), [bot.py:119-139]()

## Conversation Flow

The interactive demo supports both single-turn interactions and multi-turn conversations where context is maintained between turns.

```mermaid
sequenceDiagram
    participant User
    participant CLI as bot.py CLI
    participant RefModels as Reference Models
    participant Aggregator as Aggregator Model
    
    User->>CLI: Enter prompt
    CLI->>RefModels: Query with prompt
    Note over RefModels: Process in parallel
    RefModels-->>CLI: Reference responses
    CLI->>Aggregator: Query with prompt + references
    Aggregator-->>CLI: Stream final response
    CLI-->>User: Display response
    
    Note over CLI,Aggregator: If multi_turn=True
    CLI->>CLI: Store conversation history
    
    User->>CLI: Enter next prompt
    CLI->>RefModels: Query with context + new prompt
    Note over RefModels: Process with conversation history
```

Sources: [bot.py:141-215]()

## Implementation Details

### Data Structure

The interactive demo maintains conversation state in a dictionary structure that is converted to a dataset for processing:

```mermaid
classDiagram
    class ConversationData {
        instruction: List[List[Dict]]
        references: List[String]
        model: List[String]
    }
    
    class InstructionTurn {
        role: String
        content: String
    }
    
    ConversationData "1" -- "*" InstructionTurn : contains
```

For multi-turn conversations, the system appends both user inputs and assistant responses to the conversation history, allowing context to be maintained across turns.

Sources: [bot.py:111-115](), [bot.py:155-165](), [bot.py:210-214]()

### Processing Pipeline

The interactive demo follows a processing pipeline for each user input:

1. Collect user input through the CLI prompt
2. Prepare data structure with the prompt for each reference model
3. Query all reference models in parallel using `process_fn`
4. Collect all reference model outputs
5. Query the aggregator model with the original prompt and reference outputs
6. Stream and display the final response to the user
7. If in multi-turn mode, update the conversation history

Sources: [bot.py:141-215](), [bot.py:42-82]()

## Code Architecture

The following diagram maps the main components of the interactive demo to their corresponding code entities:

```mermaid
graph TD
    subgraph "Core Functions"
        process_fn["process_fn\n(bot.py:42-82)"]
        main["main\n(bot.py:85-215)"]
    end
    
    subgraph "External Utilities"
        generate_with_references["generate_with_references\n(utils.py)"]
        generate_together_stream["generate_together_stream\n(utils.py)"]
    end
    
    subgraph "Data Handling"
        Dataset["datasets.Dataset"]
        map_function["Dataset.map()"]
    end
    
    main --> process_fn
    process_fn --> generate_with_references
    main --> generate_with_references
    main --> generate_together_stream
    main --> Dataset
    Dataset --> map_function
    map_function --> process_fn
```

Sources: [bot.py:1-8](), [bot.py:42-82](), [bot.py:85-215](), [bot.py:171-182]()

## Usage Example

Here's a typical usage example of the interactive demo:

1. Launch the demo with `python bot.py`
2. The welcome message appears with information about MoA
3. Configure session parameters (or accept defaults):
   - Main model: "Qwen/Qwen2-72B-Instruct"
   - Temperature: 0.7
   - Max tokens: 512
4. Enter your first prompt (e.g., "Top things to do in NYC")
5. The system shows a status message while querying reference models
6. Once all reference models have responded, the system aggregates their outputs
7. The final answer is streamed to the console
8. Enter your next prompt to continue the conversation

To exit the demo, type "exit" or "quit" at the prompt, or use the keyboard interrupt (Ctrl+C).

Sources: [bot.py:104-154](), [bot.py:169-215]()

## Key Features

1. **Parallel Model Querying**: The demo queries all reference models simultaneously using parallel processing
2. **Streaming Response**: The final response is streamed in real-time as it's generated
3. **Rich Text Formatting**: Markdown support for better readability
4. **Multi-turn Conversations**: Maintains context across conversation turns
5. **Configurable Parameters**: Allows customization of model, temperature, and token limits

Sources: [bot.py:171-182](), [bot.py:186-204](), [bot.py:155-165]()

## Command-Line Arguments

When running `bot.py`, you can also pass command-line arguments to configure the session without interactive prompts:

```bash
python bot.py --model "Qwen/Qwen2-72B-Instruct" --temperature 0.5 --max-tokens 1024 --multi-turn False
```

All parameters defined in the `main` function can be passed as command-line arguments using the `typer` library's automatic CLI generation.

Sources: [bot.py:85-103](), [bot.py:217-218]()

---

