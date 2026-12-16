<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/TinyChatEngine · page 5 Chat Applications · fetched 2026-11-22 -->

# Chat Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/figures/chat_demo_gpu.gif](assets/figures/chat_demo_gpu.gif)
- [assets/figures/chat_demo_m1.gif](assets/figures/chat_demo_m1.gif)
- [assets/figures/coding_demo_gpu.gif](assets/figures/coding_demo_gpu.gif)
- [assets/figures/coding_demo_m1.gif](assets/figures/coding_demo_m1.gif)
- [llm/application/chat.cc](llm/application/chat.cc)

</details>



This page provides an overview of the different chat interfaces available in TinyChatEngine. It covers text chat, voice chat, and vision-language chat capabilities, explaining how they work and how to use them. For detailed information about model-specific generation mechanisms, see [Generation Mechanism](#6) and [Sampling Strategies](#6.2).

## Overview of Chat Applications

TinyChatEngine provides several interactive chat interfaces to enable users to interact with various language and vision-language models. The chat applications serve as the entry point for end users to interact with the underlying models.

The main chat application (`chat.cc`) supports:

1. **Text Chat**: Standard text-based conversation with language models
2. **Voice Chat**: Chat using speech-to-text for input and optional text-to-speech for output
3. **Vision-Language Chat**: Chat that accepts both text and image inputs for multimodal models

```mermaid
graph TD
    User(["User"]) <-->|"Text/Voice/Image"| Chat["Chat Application"]
    Chat <-->|"Prompts & Responses"| Generation["Generation Layer"]
    Generation <-->|"Token Processing"| Model["Model Layer"]
    
    subgraph "Chat Interfaces"
        TextChat["Text Chat Interface"]
        VoiceChat["Voice Chat Interface"]
        VisionChat["Vision-Language Chat"]
    end
    
    Chat --> TextChat
    Chat --> VoiceChat
    Chat --> VisionChat
    
    TextChat --> |"User Input"| TextProcess["Text Processing"]
    VoiceChat --> |"Voice Input"| STT["Speech-to-Text"]
    VisionChat --> |"Image Input"| ImageProcess["Image Processing"]
    
    STT --> TextProcess
    TextProcess --> Generation
    ImageProcess --> Generation
```

Sources: [llm/application/chat.cc:1-147](llm/application/chat.cc:1-147)

## Chat Application Command-Line Interface

The chat application is accessed through the command line and supports various parameters to configure the chat experience:

```
./chat [model_name] [precision_format] [num_threads] [additional_parameters]
```

### Common Parameters

- **model_name**: Specifies which model to use (e.g., "LLaMA_7B", "LLaMA_3_8B_Instruct", "VILA_7B")
- **precision_format**: Specifies the precision format ("FP32" or "INT4")
- **num_threads**: Number of threads to use for inference (default is 5)
- **-v**: Optional flag to enable voice chat mode

For vision-language models, an additional parameter specifies the image path:
```
./chat VILA_7B INT4 5 images/your_image.jpg
```

Sources: [llm/application/chat.cc:124-225](llm/application/chat.cc:124-225)

## Chat Workflow

The general workflow of the chat application follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant ChatApp as "Chat Application"
    participant Model as "Model Interface"
    participant Generator as "Text Generator"
    
    User->>ChatApp: Launch with model parameters
    ChatApp->>Model: Load model
    
    loop Chat Session
        ChatApp->>User: Display "USER:" prompt
        User->>ChatApp: Enter text/voice input
        alt Voice Chat Mode
            ChatApp->>ChatApp: Convert speech to text
        end
        
        alt Vision-Language Model
            ChatApp->>ChatApp: Process image input
        end
        
        ChatApp->>ChatApp: Format prompt based on model
        ChatApp->>Generator: Send formatted prompt
        Generator->>Model: Generate tokens
        Model->>Generator: Return token stream
        Generator->>ChatApp: Stream tokens as they're generated
        ChatApp->>User: Display "ASSISTANT:" response
        
        alt User types "quit"
            ChatApp->>User: End session
        end
    end
```

Sources: [llm/application/chat.cc:259-346](llm/application/chat.cc:259-346), [llm/application/chat.cc:389-446](llm/application/chat.cc:389-446)

## Text Chat

The text chat interface is the simplest and default mode of interaction with TinyChatEngine. It provides a command-line interface where users can type messages and receive responses from the model.

### Text Chat Features

- Interactive command-line interface with colored prompts
- Support for a variety of models with different capabilities
- Consistent chat history formatting for continued conversation
- Streaming output displaying tokens as they're generated
- System prompt templates tailored to different model families

### Example Text Chat Session

```
USER: What is the capital of France?
ASSISTANT: The capital of France is Paris. Paris is located in the north-central part of the country on the Seine River...
```

The text chat includes special formatting for different model families, ensuring proper prompting for optimal results:

| Model Family | Prompt Format |
|--------------|---------------|
| LLaMA 3 | `"Human: {user_input}\nAssistant: "` |
| LLaMA 2 | `"### Human: {user_input}\n### Assistant: "` |
| CodeLLaMA | `"<s>[INST] {user_input} [/INST] "` |
| LLaVA/VILA | `"### USER: {user_input}\n### ASSISTANT: "` |

Sources: [llm/application/chat.cc:259-283](llm/application/chat.cc:259-283), [llm/application/chat.cc:406-414](llm/application/chat.cc:406-414), [llm/application/chat.cc:435-442](llm/application/chat.cc:435-442)

## Voice Chat

TinyChatEngine supports voice chat functionality, allowing users to speak to the model and receive text responses. This feature is enabled with the `-v` flag when launching the chat application.

### Voice Chat Workflow

```mermaid
graph LR
    User(["User"]) -->|"Speaks"| Mic["Microphone Input"]
    Mic -->|"Audio Data"| STT["Speech-to-Text"]
    STT -->|"Transcribed Text"| Prompt["Prompt Formatter"]
    Prompt -->|"Formatted Prompt"| Model["LLM/VLM Model"]
    Model -->|"Generated Text"| Response["Text Response"]
    Response -->|"Displayed"| User
    
    subgraph "Voice Chat Components"
        Mic
        STT
        Prompt
    end
```

### Voice Chat Implementation

The voice chat functionality relies on external tools in the `application/sts_utils/` directory:
- The `listen` utility captures audio from the microphone
- Captured audio is processed into text
- Text is then passed to the standard chat pipeline

When voice chat is enabled, the application provides instructions to the user:

```
You are using the TinyVoiceChat.
*Usage instructions*
- Please use this mode in a quiet environment to have a better user experience and avoid speech misdetection.
- Please start speaking after "USER: [Start speaking]" shows up.
- Please press `Ctrl+C` multiple times to exit the program.
```

Sources: [llm/application/chat.cc:356-360](llm/application/chat.cc:356-360), [llm/application/chat.cc:392-404](llm/application/chat.cc:392-404), [llm/application/chat.cc:455-467](llm/application/chat.cc:455-467)

## Vision-Language Chat

For multimodal models like LLaVA and VILA, TinyChatEngine provides a vision-language chat interface that can process both text and images.

### Vision-Language Chat Workflow

```mermaid
graph TD
    User(["User"]) -->|"Image + Text"| Input["Input Processing"]
    Input -->|"Image Path"| ImgProc["Image Processing"]
    Input -->|"Text Query"| TextProc["Text Processing"]
    
    ImgProc -->|"Image Features"| CLIP["CLIP Vision Transformer"]
    CLIP -->|"Visual Embeddings"| Combine["Feature Combination"]
    TextProc -->|"Text Tokens"| Combine
    
    Combine -->|"Multimodal Input"| VLModel["Vision-Language Model"]
    VLModel -->|"Generated Response"| Response["Text Response"]
    Response -->|"Displayed"| User
    
    subgraph "Vision-Language Components"
        ImgProc
        CLIP
        Combine
    end
```

### Vision-Language Model Support

TinyChatEngine supports the following vision-language models:

| Model | Description | Image Processor |
|-------|-------------|-----------------|
| LLaVA_7B | 7B parameter LLaVA model | CLIP ViT Large |
| LLaVA_13B | 13B parameter LLaVA model | CLIP ViT Large |
| VILA_2.7B | 2.7B parameter VILA model | CLIP ViT Large |
| VILA_7B | 7B parameter VILA model | CLIP ViT Large |
| VILA_13B | 13B parameter VILA model | CLIP ViT Large |
| VILA1.5_8B | 8B parameter VILA 1.5 model | CLIP ViT Large |

### Using Vision-Language Chat

Vision-language models require an image path to be provided:

```
./chat VILA_7B INT4 5 images/my_image.jpg
```

The application processes both the image and the user's text query, allowing for questions about the image content:

```
USER: What do you see in this image?
ASSISTANT: In this image, I can see a beautiful landscape photograph of...
```

Sources: [llm/application/chat.cc:575-725](llm/application/chat.cc:575-725), [llm/application/chat.cc:726-872](llm/application/chat.cc:726-872)

## Model Compatibility and Chat Interfaces

TinyChatEngine's chat application supports multiple model architectures, each with different capabilities and prompt formats. The application detects the model type and applies the appropriate processing.

```mermaid
graph TD
    Chat["Chat Application"] --> ModelDetect["Model Type Detection"]
    
    ModelDetect -->|"LLaMA/LLaMA2"| LLaMA["LLaMAGenerate()"]
    ModelDetect -->|"LLaMA3"| LLaMA3["LLaMA3Generate()"]
    ModelDetect -->|"StarCoder"| StarCoder["GPTBigCodeGenerate()"]
    ModelDetect -->|"LLaVA/VILA"| VLM["LLaVAGenerate()"]
    
    subgraph "Model-Specific Processing"
        LLaMA
        LLaMA3
        StarCoder
        VLM
    end
    
    LLaMA -->|"Formats Prompt"| LLaMAFormat["LLaMA Format:
    ### Human: {input}
    ### Assistant: "]
    
    LLaMA3 -->|"Formats Prompt"| LLaMA3Format["LLaMA3 Format:
    Human: {input}
    Assistant: "]
    
    StarCoder -->|"Formats Prompt"| StarCoderFormat["StarCoder Format:
    {direct input}"]
    
    VLM -->|"Formats Prompt"| VLMFormat["VLM Format:
    ### USER: {input}
    ### ASSISTANT: "]
    
    LLaMAFormat --> Generation["Text Generation"]
    LLaMA3Format --> Generation
    StarCoderFormat --> Generation
    VLMFormat --> Generation
```

The application defines helper functions to determine the model type:

- `isLLaMA3(std::string s)`: Checks if the model is a LLaMA 3 model
- `isLLaMA(std::string s)`: Checks if the model is a LLaMA or CodeLLaMA model
- `isCodeLLaMA(std::string s)`: Checks if the model is a CodeLLaMA model
- `isStarCoder(std::string s)`: Checks if the model is a StarCoder model
- `isLLaVA(std::string s)`: Checks if the model is a LLaVA model
- `isVILA(std::string s)`: Checks if the model is a VILA model
- `isVILA1_5(std::string s)`: Checks if the model is a VILA 1.5 model
- `isMistral(std::string s)`: Checks if the model is a Mistral model

Sources: [llm/application/chat.cc:45-108](llm/application/chat.cc:45-108), [llm/application/chat.cc:224-350](llm/application/chat.cc:224-350), [llm/application/chat.cc:513-574](llm/application/chat.cc:513-574)

## Generation Configuration

The chat application configures the text generation parameters based on the model type. These parameters control aspects like maximum token length, temperature, and repetition penalty.

### Common Generation Parameters

```cpp
struct opt_params generation_config;
generation_config.n_predict = 512;        // Maximum number of tokens to generate
generation_config.repeat_penalty = 1.1f;  // Penalty for repeating tokens
generation_config.temp = 0.2f;            // Temperature for sampling
generation_config.n_vocab = 32000;        // Vocabulary size
```

Different models have slightly different default configurations:

| Model | n_predict | temp | n_vocab | Additional Parameters |
|-------|-----------|------|---------|----------------------|
| LLaMA 3 | 2048 | 0.7 | 128256 | top_p = 0.9 |
| LLaMA/LLaMA 2 | 512 | 0.2 | 32000 | - |
| CodeLLaMA | 512 | 0.2 | 32016 | - |
| StarCoder | 128 | 0.2 | 49152 | top_k = 0 |
| LLaVA/VILA | 512 | 0.2 | 32000 | - |

These parameters affect the quality and diversity of the generated responses. For more details on how these parameters influence text generation, see [Sampling Strategies](#6.2).

Sources: [llm/application/chat.cc:372-381](llm/application/chat.cc:372-381), [llm/application/chat.cc:525-530](llm/application/chat.cc:525-530), [llm/application/chat.cc:245-250](llm/application/chat.cc:245-250)

## Implementation Architecture

Under the hood, the chat application interfaces with different model implementations based on the selected model and precision format. The application follows this general pattern for instantiating and using models:

```mermaid
graph TD
    Main["main()"] -->|"Parse Arguments"| ModelConfig["Model Configuration"]
    ModelConfig -->|"LLaMA Model"| LoadLLaMA["Load LLaMA Model"]
    ModelConfig -->|"StarCoder Model"| LoadSC["Load StarCoder Model"]
    ModelConfig -->|"LLaVA/VILA Model"| LoadVLM["Load Vision+Language Model"]
    
    subgraph "Model Instantiation"
        LoadLLaMA -->|"FP32"| FP32LLaMA["Fp32LlamaForCausalLM"]
        LoadLLaMA -->|"INT4"| INT4LLaMA["Int4LlamaForCausalLM"]
        
        LoadSC -->|"FP32"| FP32SC["Fp32GPTBigCodeForCausalLM"]
        LoadSC -->|"INT4"| INT4SC["Int4GPTBigCodeForCausalLM"]
        
        LoadVLM -->|"Load Vision Model"| CLIPModel["Fp32CLIPVisionTransformer"]
        LoadVLM -->|"Load Language Model"| LLaMAModel["LlamaForCausalLM"]
    end
    
    FP32LLaMA -->|"Generate"| LLaMAGen["LLaMAGenerate()"]
    INT4LLaMA -->|"Generate"| LLaMAGen
    
    FP32SC -->|"Generate"| SCGen["GPTBigCodeGenerate()"]
    INT4SC -->|"Generate"| SCGen
    
    CLIPModel -->|"Process Image"| VLMProc["Vision Processing"]
    LLaMAModel -->|"Generate Text"| VLMGen["LLaVAGenerate()"]
    VLMProc --> VLMGen
```

The application creates instances of the appropriate model classes based on the selected model type and precision format, then calls the corresponding generation functions to produce responses.

Sources: [llm/application/chat.cc:386-447](llm/application/chat.cc:386-447), [llm/application/chat.cc:533-570](llm/application/chat.cc:533-570), [llm/application/chat.cc:609-662](llm/application/chat.cc:609-662)

## Handling Special Cases and Commands

The chat application includes special handling for certain user inputs:

1. **Quit Command**: When the user types "quit", "Quit", "quit.", or "Quit.", the application exits the chat loop.

2. **First Prompt Formatting**: The first prompt in a conversation often includes a system prompt to set the behavior of the model, with different formats for different model families.

3. **Continued Conversation**: After the first prompt, the application formats subsequent prompts to maintain conversation history.

4. **Model-Specific Formatting**: Each model type (LLaMA, LLaMA3, CodeLLaMA, etc.) has specific prompt formatting requirements that are applied.

Sources: [llm/application/chat.cc:284-306](llm/application/chat.cc:284-306), [llm/application/chat.cc:436-442](llm/application/chat.cc:436-442), [llm/application/chat.cc:499-505](llm/application/chat.cc:499-505)

## Summary

The chat application in TinyChatEngine provides a flexible interface for interacting with various language and vision-language models. It supports text, voice, and image inputs, and handles the complexities of prompt formatting and model-specific configurations automatically.

Key features include:
- Support for multiple model architectures (LLaMA, StarCoder, LLaVA, VILA, etc.)
- Different precision formats (FP32, INT4)
- Voice input capability
- Vision-language model support with image input
- Interactive chat experience with history management
- Streaming token output

For users who want to implement their own chat applications using TinyChatEngine, the chat.cc file provides a reference implementation that can be adapted for different use cases.

Sources: [llm/application/chat.cc:1-147](llm/application/chat.cc:1-147), [llm/application/chat.cc:224-350](llm/application/chat.cc:224-350)

---

