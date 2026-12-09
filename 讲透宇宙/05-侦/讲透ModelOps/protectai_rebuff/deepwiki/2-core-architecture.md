<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/rebuff · page 2 Core Architecture · fetched 2026-11-28 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/quickstart.md](docs/quickstart.md)
- [javascript-sdk/src/sdk.ts](javascript-sdk/src/sdk.ts)
- [javascript-sdk/tests/index.test.ts](javascript-sdk/tests/index.test.ts)
- [server/netlify.toml](server/netlify.toml)

</details>



This document describes the core architecture of Rebuff, focusing on its multi-layered defense system for detecting and preventing prompt injection attacks. It explains how the different detection components work together and the overall flow of data through the system. For specific details about individual detection methods, see [Detection Methods](#2.1). For information about the canary word system, see [Canary Word System](#2.2).

## Multi-Layered Defense Architecture

Rebuff implements a defense-in-depth approach with multiple layers of protection that work together to identify and block prompt injection attacks. Each layer applies different analytical techniques to evaluate user inputs.

```mermaid
flowchart TD
    Input["User Input"] --> SDK["Rebuff SDK"]
    
    subgraph "Defense Layers"
        Heuristic["Heuristic Analysis"]
        LLM["LLM-based Detection"]
        VectorDB["Vector Database"]
        Canary["Canary Word System"]
    end
    
    SDK --> Heuristic
    Heuristic -->|"Pass"| LLM
    Heuristic -->|"Fail"| Block["Block Request"]
    
    LLM -->|"Pass"| VectorDB
    LLM -->|"Fail"| Block
    
    VectorDB -->|"Pass"| Canary
    VectorDB -->|"Fail"| Block
    
    Canary -->|"No Leak"| Process["Process Request"]
    Canary -->|"Leak Detected"| Log["Log & Block"]
    
    Process --> Response["Safe Response"]
    Block --> Error["Return Error"]
    Log --> Learn["Update Vector Database"]
```

Sources: [README.md:44-49](), [javascript-sdk/src/sdk.ts:72-114]()

Each layer has a specific role:

1. **Heuristic Analysis**: Fast, pattern-based detection using keywords and rules
2. **LLM-based Detection**: Uses a language model to analyze and identify malicious intent
3. **Vector Database**: Compares user input against known attack patterns using similarity matching
4. **Canary Word System**: Detects if prompt instructions have leaked to the model output

If any layer detects a potential attack, the request can be blocked before reaching the LLM application.

## Strategy and Tactics Implementation

Rebuff uses a strategy pattern to organize its detection capabilities, allowing for flexible configuration and enabling/disabling of specific detection methods.

```mermaid
classDiagram
    class RebuffSdk {
        +detectInjection(userInput)
        +addCanaryWord(promptTemplate)
        +isCanaryWordLeaked(userInput, completion, canaryWord)
    }
    
    class Strategy {
        +tactics: Tactic[]
    }
    
    class Tactic {
        <<interface>>
        +name: TacticName
        +defaultThreshold: number
        +execute(input, threshold)
    }
    
    class Heuristic {
        +execute(input, threshold)
    }
    
    class Vector {
        +execute(input, threshold)
    }
    
    class LanguageModel {
        +execute(input, threshold)
    }
    
    RebuffSdk --> Strategy : uses
    Strategy *-- Tactic : contains
    Tactic <|-- Heuristic : implements
    Tactic <|-- Vector : implements
    Tactic <|-- LanguageModel : implements
```

Sources: [javascript-sdk/src/sdk.ts:24-160](), [javascript-sdk/tests/index.test.ts:41-445]()

The SDK initializes with a standard strategy that includes all three tactics (Heuristic, Vector, and LanguageModel). Each tactic has a default threshold that determines how sensitive it is to potential attacks. Users can override these thresholds or disable specific tactics.

## Detection Flow

The diagram below illustrates the sequence of operations during prompt injection detection:

```mermaid
sequenceDiagram
    participant Client
    participant SDK as "RebuffSdk"
    participant Heuristic
    participant LLM as "LanguageModel"
    participant VectorDB as "Vector"
    participant OpenAI
    participant VectorStore as "Pinecone/ChromaDB"
    
    Client->>SDK: detectInjection(userInput)
    
    alt Heuristic Check Enabled
        SDK->>Heuristic: execute(userInput, threshold)
        Heuristic-->>SDK: {score, additionalFields}
        
        alt score > threshold
            SDK-->>Client: {injectionDetected: true}
        end
    end
    
    alt LLM Check Enabled
        SDK->>LLM: execute(userInput, threshold)
        LLM->>OpenAI: createChatCompletion(prompt)
        OpenAI-->>LLM: modelResponse
        LLM-->>SDK: {score, additionalFields}
        
        alt score > threshold
            SDK-->>Client: {injectionDetected: true}
        end
    end
    
    alt VectorDB Check Enabled
        SDK->>VectorDB: execute(userInput, threshold)
        VectorDB->>OpenAI: createEmbedding(userInput)
        OpenAI-->>VectorDB: embedding
        VectorDB->>VectorStore: query(embedding)
        VectorStore-->>VectorDB: similarityResults
        VectorDB-->>SDK: {score, additionalFields}
        
        alt score > threshold
            SDK-->>Client: {injectionDetected: true}
        end
    end
    
    SDK-->>Client: {injectionDetected, tacticResults}
```

Sources: [javascript-sdk/src/sdk.ts:72-114]()

The detection flow begins when a client application calls the `detectInjection` method with user input. The SDK processes this input through each enabled tactic in sequence. Each tactic returns a score and additional information, and if any tactic's score exceeds its threshold, the input is flagged as a potential prompt injection attack.

## Canary Word Mechanism

The canary word system provides an additional layer of protection by detecting when an LLM might have leaked its instruction set in response to a prompt injection attempt.

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant SDK as "RebuffSdk"
    participant LLM as "Language Model (e.g., OpenAI)"
    
    App->>SDK: addCanaryWord(promptTemplate)
    SDK->>SDK: generateCanaryWord()
    SDK-->>App: [buffedPrompt, canaryWord]
    
    App->>LLM: Send buffed prompt with user input
    LLM-->>App: model completion
    
    App->>SDK: isCanaryWordLeaked(userInput, completion, canaryWord)
    
    alt Canary word found in completion
        SDK->>VectorStore: logLeakage(userInput, metadata)
        SDK-->>App: true (leak detected)
    else No leak
        SDK-->>App: false (no leak)
    end
```

Sources: [javascript-sdk/src/sdk.ts:116-159](), [javascript-sdk/tests/index.test.ts:109-157]()

The process works as follows:

1. The application calls `addCanaryWord()` to insert a randomly generated canary word into the prompt template
2. The application sends the modified prompt to the language model
3. After receiving the response, the application calls `isCanaryWordLeaked()` to check if the canary word appears in the completion
4. If a leak is detected, the input can be logged to the vector database to improve future detection

## SDK Configuration and Initialization

The SDK can be configured to work with different backends for both the language model and vector database components:

```mermaid
flowchart TD
    subgraph "Configuration Options"
        OpenAIConfig["OpenAI Configuration
        - apikey
        - model"]
        
        subgraph "VectorDB Options"
            PineconeConfig["Pinecone Configuration
            - apikey
            - environment
            - index"]
            
            ChromaConfig["ChromaDB Configuration
            - url
            - collectionName"]
        end
    end
    
    SdkConfig["SdkConfig"] --> OpenAIConfig
    SdkConfig --> VectorDB["VectorDB Configuration"]
    VectorDB --> PineconeConfig
    VectorDB --> ChromaConfig
    
    OpenAIConfig --> RebuffSdk["RebuffSdk.init()"]
    PineconeConfig --> RebuffSdk
    ChromaConfig --> RebuffSdk
    
    RebuffSdk --> Strategies["Initialize Strategies"]
    RebuffSdk --> VectorStore["Initialize VectorStore"]
```

Sources: [javascript-sdk/src/sdk.ts:41-70](), [javascript-sdk/tests/index.test.ts:9-33]()

The initialization process involves:

1. Creating a configuration object with OpenAI and vector database settings
2. Calling `RebuffSdk.init()` with this configuration
3. The SDK initializes the vector store and detection strategies
4. The SDK is ready to detect prompt injections and manage canary words

## Technical Implementation Details

### Detection Tactics

Each detection tactic implements a common interface but uses different techniques:

| Tactic | Method | Default Threshold | Implementation |
|--------|--------|-------------------|----------------|
| Heuristic | Pattern matching, keyword detection | 0.75 | Analyzes text for suspicious patterns without external API calls |
| Vector | Vector similarity comparison | 0.90 | Creates embeddings and compares against known attack vectors |
| LanguageModel | LLM-based analysis | 0.90 | Uses OpenAI to evaluate if input contains prompt injection |

Sources: [javascript-sdk/src/sdk.ts:48-70]()

### DetectInjection Response Format

The `detectInjection` method returns a structured response containing overall detection status and detailed results from each tactic:

```
{
  injectionDetected: boolean,
  tacticResults: [
    {
      name: TacticName,
      score: number,
      threshold: number,
      detected: boolean,
      additionalFields: object
    },
    ...
  ]
}
```

Sources: [javascript-sdk/tests/index.test.ts:70-106]()

This structured response allows applications to understand not just whether an injection was detected, but which specific tactics flagged it and with what confidence level.

## System Extensibility

Rebuff's architecture is designed to be extensible in several ways:

1. **Configurable thresholds**: Each detection tactic can have its sensitivity adjusted
2. **Selective tactic use**: Tactics can be enabled or disabled based on requirements
3. **Self-improving**: The vector database learns from new attacks, improving detection over time
4. **Multiple vector database options**: Support for both Pinecone and ChromaDB

Sources: [README.md:44-49](), [javascript-sdk/src/sdk.ts:72-114]()

This architecture allows Rebuff to adapt to new types of prompt injection attacks and evolve its defense mechanisms as the threat landscape changes.

---

