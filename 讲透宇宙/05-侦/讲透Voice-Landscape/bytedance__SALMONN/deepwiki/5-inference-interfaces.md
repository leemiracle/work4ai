<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/SALMONN · page 5 Inference Interfaces · fetched 2026-12-09 -->

# Inference Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_inference.py](cli_inference.py)
- [index.html](index.html)
- [web_demo.py](web_demo.py)

</details>



This page provides an overview of the interfaces available for running inference with the SALMONN (Speech Audio Language Music Open Neural Network) model. SALMONN offers two primary interfaces for inference: a web-based demonstration built with Gradio and a command-line interface for direct interaction. For details on the specific interfaces, see [Web Demo](#5.1) and [CLI Inference](#5.2).

## Common Architecture

Both inference interfaces share the same underlying architecture for loading the model and processing inputs. The following diagram illustrates the shared components and data flow:

```mermaid
flowchart TD
    subgraph "Model Initialization"
        Config["Config Class"] -->|"loads"| ModelConfig["Model Configuration"]
        ModelConfig -->|"initializes"| SALMONN["SALMONN Class"]
        WhisperFeatureExtractor["WhisperFeatureExtractor"] -->|"processes"| AudioInput["Audio Input"]
    end

    subgraph "Inference Process"
        AudioInput -->|"prepare_one_sample()"| ProcessedAudio["Processed Audio Features"]
        UserPrompt["User Prompt"] -->|"format with template"| FormattedPrompt["Formatted Prompt"]
        
        ProcessedAudio --> ModelGenerate["model.generate()"]
        FormattedPrompt --> ModelGenerate
        ModelGenerate -->|"returns"| Response["Generated Text Response"]
    end
```

Sources: [cli_inference.py:37-43](), [web_demo.py:39-45](), [utils.py]()

Both interfaces rely on the following core components:

1. **Configuration Loading**: Using the `Config` class to parse configuration files
2. **Model Initialization**: Creating a `SALMONN` instance using the loaded configuration
3. **Audio Processing**: Using `WhisperFeatureExtractor` to extract features from audio input
4. **Response Generation**: Using the model's `generate()` method with processed audio and formatted prompts

## Web Demo Interface

The web demo provides an interactive user interface built with Gradio, allowing users to upload audio files and chat with the SALMONN model.

```mermaid
flowchart TD
    subgraph "User Interface Components"
        AudioUpload["Audio Upload (gr.Audio)"] -->|"captured in"| Speech["speech variable"]
        TextPrompt["Text Input (gr.Textbox)"] -->|"captured in"| TextInput["text_input variable"]
        GenParams["Generation Parameters\n(Beam Search, Top-p, Temperature)"] -->|"control"| Generation["Generation Process"]
    end

    subgraph "Event Handlers"
        UploadButton["upload_button.click()"] -->|"calls"| UploadSpeech["upload_speech()"]
        TextSubmit["text_input.submit()"] -->|"calls"| GradioAsk["gradio_ask()"]
        GradioAsk -->|"then calls"| GradioAnswer["gradio_answer()"]
    end

    Speech -->|"stored in"| ChatState["chat_state"]
    TextInput -->|"stored in"| ChatState
    
    ChatState -->|"accessed by"| GradioAnswer
    GradioAnswer -->|"calls"| PrepareOneSample["prepare_one_sample()"]
    GradioAnswer -->|"calls"| ModelGenerate["model.generate()"]
    
    ModelGenerate -->|"updates"| Chatbot["Chatbot Interface"]
```

Sources: [web_demo.py:47-167]()

The web demo features:
- Audio upload capability via Gradio's audio component
- Text-based prompting with a chat interface
- Example prompts and audio samples
- Generation parameter controls
- Dynamic UI state management

## CLI Interface

The command-line interface provides a simple text-based interaction for running inference with the SALMONN model.

```mermaid
flowchart TD
    subgraph "CLI Input Capture"
        WavPathInput["input('Your Wav Path:')"] -->|"stores"| WavPath["wav_path variable"]
        PromptInput["input('Your Prompt:')"] -->|"stores"| Prompt["prompt variable"]
    end

    subgraph "Processing Pipeline"
        WavPath -->|"passed to"| PrepareOneSample["prepare_one_sample()"]
        PrepareOneSample -->|"returns"| ProcessedSamples["samples variable"]
        
        Prompt -->|"formatted with"| PromptTemplate["cfg.config.model.prompt_template"]
        PromptTemplate -->|"creates"| FormattedPrompt["formatted prompt list"]
    end

    subgraph "Inference"
        ProcessedSamples -->|"passed to"| ModelGenerate["model.generate()"]
        FormattedPrompt -->|"passed to"| ModelGenerate
        ModelGenerate -->|"returns"| Response["text response"]
    end

    Response -->|"printed to"| Console["Console Output"]
```

Sources: [cli_inference.py:44-61]()

The CLI interface:
- Runs in a continuous loop
- Prompts for audio file paths and text prompts
- Processes inputs and generates responses
- Displays responses directly in the terminal

## Interface Comparison

The following table compares the features and characteristics of both inference interfaces:

| Feature | Web Demo | CLI Interface |
|---------|----------|---------------|
| User Interface | Interactive web GUI | Text-based terminal |
| Audio Input | Upload button with preview | File path input |
| Text Input | Textbox with examples | Plain text input |
| Generation Parameters | Interactive sliders | Fixed in config file |
| Workflow | Chat-like interaction | Single Q&A style |
| Example Content | Included (14 examples) | None provided |
| Error Handling | Graceful UI updates | Debug mode (pdb) |
| Deployment | Served via Gradio | Local execution only |
| Use Case | User-friendly demonstrations | Scripting and testing |

Sources: [web_demo.py](), [cli_inference.py]()

## Running the Inference Interfaces

### Web Demo Startup

To run the web demo:

```bash
python web_demo.py --cfg-path /path/to/config.yaml --device cuda:0 --port 9527
```

This command initializes the model according to the specified configuration and launches a Gradio interface accessible at `http://localhost:9527`. The interface is also shared publicly through Gradio's temporary URL service.

Sources: [web_demo.py:168]()

### CLI Interface Startup

To run the command-line interface:

```bash
python cli_inference.py --cfg-path /path/to/config.yaml --device cuda:0
```

This command initializes the model and starts an interactive loop in the terminal where users can input audio paths and prompts.

Sources: [cli_inference.py:45-61]()

## Implementation Details

Both interfaces follow a similar pattern for model initialization and inference:

1. Parse command-line arguments
2. Load configuration from the specified YAML file
3. Initialize the SALMONN model
4. Load the WhisperFeatureExtractor for audio processing
5. Process user inputs (audio and text)
6. Generate responses using the model
7. Display results to the user

The key difference is in how user inputs are collected and how responses are presented, with the web demo offering a richer, more interactive experience compared to the streamlined CLI approach.

Sources: [web_demo.py:15-45](), [cli_inference.py:15-43]()

---

