<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Coder · page 4 Examples and Applications · fetched 2026-11-18 -->

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/artifacts/app.css](demo/artifacts/app.css)
- [demo/artifacts/app.py](demo/artifacts/app.py)
- [demo/artifacts/config.py](demo/artifacts/config.py)
- [demo/artifacts/requirements.txt](demo/artifacts/requirements.txt)
- [demo/chatbot/app.py](demo/chatbot/app.py)
- [examples/Qwen2.5-Coder-Instruct-stream.py](examples/Qwen2.5-Coder-Instruct-stream.py)
- [examples/Qwen2.5-Coder-Instruct.md](examples/Qwen2.5-Coder-Instruct.md)
- [examples/Qwen2.5-Coder-Instruct.py](examples/Qwen2.5-Coder-Instruct.py)
- [examples/Qwen2.5-Coder-fim.py](examples/Qwen2.5-Coder-fim.py)
- [examples/Qwen2.5-Coder-repolevel-fim.py](examples/Qwen2.5-Coder-repolevel-fim.py)
- [examples/Qwen2.5-Coder-repolevel.py](examples/Qwen2.5-Coder-repolevel.py)
- [examples/Qwen2.5-Coder.md](examples/Qwen2.5-Coder.md)
- [examples/Qwen2.5-Coder.py](examples/Qwen2.5-Coder.py)

</details>



This document showcases practical applications and real-world usage patterns of Qwen3-Coder models, demonstrating the various ways developers can leverage these models for code generation, completion, and interactive applications. For detailed information about model loading and configuration, see [Core Model Interface](#3). For training custom models on specific tasks, see [Fine-tuning and Training](#5).

## Code Generation Examples

The repository provides comprehensive examples demonstrating different code generation capabilities through the `examples/` directory. These examples showcase four primary usage modes: basic code completion, conversational instruction following, fill-in-the-middle completion, and repository-level understanding.

### Usage Pattern Architecture

```mermaid
flowchart TD
    subgraph "Input Types"
        A["Code Prompts"]
        B["Chat Messages"]  
        C["FIM Templates"]
        D["Repository Context"]
    end
    
    subgraph "Example Scripts"
        E["Qwen2.5-Coder.py<br/>Basic Completion"]
        F["Qwen2.5-Coder-Instruct.py<br/>Chat Mode"]
        G["Qwen2.5-Coder-Instruct-stream.py<br/>Streaming Chat"]
        H["Qwen2.5-Coder-fim.py<br/>Fill-in-Middle"]
        I["Qwen2.5-Coder-repolevel.py<br/>Repository Context"]
        J["Qwen2.5-Coder-repolevel-fim.py<br/>Repo + FIM"]
    end
    
    subgraph "Core Components"
        K["AutoTokenizer"]
        L["AutoModelForCausalLM"]
        M["apply_chat_template"]
        N["TextIteratorStreamer"]
    end
    
    A --> E
    B --> F
    B --> G
    C --> H
    D --> I
    D --> J
    
    E --> K
    E --> L
    F --> K
    F --> L
    F --> M
    G --> K
    G --> L
    G --> M
    G --> N
    H --> K
    H --> L
    I --> K
    I --> L
    J --> K
    J --> L
    
    style E fill:#e1f5fe
    style F fill:#e1f5fe
    style G fill:#e1f5fe
    style H fill:#f3e5f5
    style I fill:#fff3e0
    style J fill:#e8f5e8
```

**Sources:** [examples/Qwen2.5-Coder.py:1-19](), [examples/Qwen2.5-Coder-Instruct.py:1-37](), [examples/Qwen2.5-Coder-Instruct-stream.py:1-36](), [examples/Qwen2.5-Coder-fim.py:1-26](), [examples/Qwen2.5-Coder-repolevel.py:1-108](), [examples/Qwen2.5-Coder-repolevel-fim.py:1-108]()

### Basic Code Completion

The simplest usage pattern involves direct code completion where the model continues from a given prompt. The `Qwen2.5-Coder.py` example demonstrates this with a comment-based prompt that generates a quicksort algorithm implementation. This mode uses specific EOS token IDs to control generation termination.

### Conversational Code Generation

The instruction-following examples show how to use `apply_chat_template()` to format conversational exchanges with the model. The `Qwen2.5-Coder-Instruct.py` example formats messages with system and user roles, while `Qwen2.5-Coder-Instruct-stream.py` adds real-time streaming capabilities using `TextIteratorStreamer` for responsive user interactions.

### Fill-in-the-Middle Capabilities

The FIM examples demonstrate code insertion within existing contexts using special tokens `<|fim_prefix|>`, `<|fim_suffix|>`, and `<|fim_middle|>`. The `Qwen2.5-Coder-fim.py` example shows how to structure prompts for completing missing code segments within a quicksort function implementation.

### Repository-Level Understanding  

The repository-level examples showcase multi-file context understanding using `<|repo_name|>` and `<|file_sep|>` tokens. The `Qwen2.5-Coder-repolevel.py` example demonstrates a library management system spanning multiple Python files, while `Qwen2.5-Coder-repolevel-fim.py` combines repository context with FIM capabilities for targeted code insertion.

| Example Script | Primary Capability | Special Tokens | Output Control |
|---------------|-------------------|----------------|---------------|
| `Qwen2.5-Coder.py` | Basic completion | None | EOS token IDs |
| `Qwen2.5-Coder-Instruct.py` | Chat mode | ChatML template | `max_new_tokens` |
| `Qwen2.5-Coder-Instruct-stream.py` | Streaming chat | ChatML template | `TextIteratorStreamer` |
| `Qwen2.5-Coder-fim.py` | Fill-in-middle | `<|fim_prefix|>`, `<|fim_suffix|>`, `<|fim_middle|>` | EOS token IDs |
| `Qwen2.5-Coder-repolevel.py` | Repository context | `<|repo_name|>`, `<|file_sep|>` | EOS token IDs |
| `Qwen2.5-Coder-repolevel-fim.py` | Repository + FIM | All above tokens | EOS token IDs |

**Sources:** [examples/Qwen2.5-Coder.py:10-18](), [examples/Qwen2.5-Coder-Instruct.py:13-36](), [examples/Qwen2.5-Coder-fim.py:8-25](), [examples/Qwen2.5-Coder-repolevel.py:9-82]()

## Interactive Demo Applications

The repository includes several interactive applications that demonstrate Qwen3-Coder's capabilities in real-world scenarios, ranging from simple web development to complex 3D simulations and games.

### Web Development Demonstrations

The README showcases multiple web development examples that highlight the model's ability to generate complete, functional web applications. These demonstrations span from physics simulations to interactive games, showing the model's versatility in creating browser-based applications.

```mermaid
flowchart LR
    subgraph "User Prompts"
        A["Physics Simulation Request"]
        B["Animation Requirements"]
        C["3D Graphics Specification"]
        D["Game Design Brief"]
    end
    
    subgraph "Generated Applications"
        E["Chimney Demolition Simulation<br/>three.js + cannon-es.js"]
        F["p5.js Interactive Animation<br/>Multicolor Effects"]
        G["3D Google Earth<br/>Terrain Mapping"]
        H["Typing Game<br/>WPM Testing"]
        I["Hypercube Animation<br/>Bouncing Ball Physics"]
        J["Solar System Simulation<br/>Orbital Mechanics"]
        K["DUET Game<br/>Neon Visual Effects"]
    end
    
    subgraph "Technologies Generated"
        L["HTML5 + CSS3"]
        M["JavaScript ES6+"]
        N["Three.js"]
        O["p5.js"]
        P["Canvas API"]
        Q["Physics Engines"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    D --> I
    D --> J
    D --> K
    
    E --> N
    E --> Q
    F --> O
    G --> N
    H --> L
    H --> M
    I --> P
    J --> N
    K --> L
    K --> M
    
    style E fill:#e1f5fe
    style F fill:#f3e5f5
    style G fill:#fff3e0
    style H fill:#e8f5e8
```

**Sources:** [README.md:164-337]()

### Gradio-Based Interactive Interfaces

The repository mentions integration with platforms like "Qwen Chat Web Dev" and support for interactive development environments. These interfaces provide real-time code generation and modification capabilities, allowing users to iteratively develop applications through natural language instructions.

### Platform Integration Examples

The examples demonstrate integration with various development platforms:

- **Qwen Chat Web Dev**: Used for complex 3D simulations and web application generation
- **Cline [act mode]**: Employed for interactive animations and game development  
- **Qwen-Code CLI**: Utilized for creative coding challenges and typing games

Each platform showcases different aspects of the model's capabilities, from physics-based simulations requiring detailed mathematical modeling to creative coding projects emphasizing visual design and user interaction.

**Sources:** [README.md:167-168](), [README.md:222-223](), [README.md:258-259]()

## Visual Documentation Assets

The repository includes comprehensive visual documentation through screenshots and video demonstrations that showcase the generated applications in action. These assets serve as proof-of-concept materials demonstrating the quality and functionality of code generated by Qwen3-Coder.

### Application Screenshots

The `assets/` directory contains demonstration images for each major use case:

- `usage_demo_example1.png`: Physics-based chimney demolition with particle effects
- `usage_demo_example2.png`: Multicolor interactive animation with dynamic visuals
- `usage_demo_example3.png`: 3D terrain mapping and navigation interface
- `usage_demo_example4.png`: Typing game with modern macaron-inspired design
- `usage_demo_example5.png`: Hypercube visualization with bouncing ball physics
- `usage_demo_example6.png`: Solar system simulation with orbital mechanics
- `usage_demo_example7.png`: DUET game with neon glow effects

Each screenshot demonstrates both the visual quality and functional complexity achievable through natural language prompts to the model.

### Video Demonstrations

The documentation references video files that show the applications in motion, providing dynamic proof of the generated code's functionality. These videos demonstrate real-time physics, user interactions, and animation smoothness.

| Application Type | Visual Assets | Key Features Demonstrated |
|-----------------|---------------|---------------------------|
| Physics Simulation | `usage_demo_example1.png` | Particle systems, collision detection, structural dynamics |
| Interactive Animation | `usage_demo_example2.png` | Color transitions, user input handling, visual effects |
| 3D Graphics | `usage_demo_example3.png` + `usage_demo_example5.png` | WebGL rendering, 3D transformations, camera controls |
| Game Development | `usage_demo_example4.png` + `usage_demo_example7.png` | Game mechanics, UI design, real-time feedback |
| Scientific Simulation | `usage_demo_example6.png` | Mathematical modeling, orbital mechanics, educational visualization |

**Sources:** [README.md:213-337](), [assets/usage_demo_example1.png](), [assets/usage_demo_example2.png](), [assets/usage_demo_example3.png](), [assets/usage_demo_example4.png](), [assets/usage_demo_example5.png](), [assets/usage_demo_example6.png](), [assets/usage_demo_example7.png]()

---

