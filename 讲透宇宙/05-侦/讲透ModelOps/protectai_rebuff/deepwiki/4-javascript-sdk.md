<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/rebuff · page 4 JavaScript SDK · fetched 2026-11-28 -->

# JavaScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javascript-sdk/package.json](javascript-sdk/package.json)
- [javascript-sdk/src/index.ts](javascript-sdk/src/index.ts)
- [javascript-sdk/src/interface.ts](javascript-sdk/src/interface.ts)
- [javascript-sdk/src/lib/Strategy.ts](javascript-sdk/src/lib/Strategy.ts)
- [javascript-sdk/src/sdk.ts](javascript-sdk/src/sdk.ts)
- [javascript-sdk/src/tactics/Heuristic.ts](javascript-sdk/src/tactics/Heuristic.ts)
- [javascript-sdk/src/tactics/OpenAI.ts](javascript-sdk/src/tactics/OpenAI.ts)
- [javascript-sdk/src/tactics/Tactic.ts](javascript-sdk/src/tactics/Tactic.ts)
- [javascript-sdk/src/tactics/Vector.ts](javascript-sdk/src/tactics/Vector.ts)
- [javascript-sdk/tests/index.test.ts](javascript-sdk/tests/index.test.ts)
- [javascript-sdk/tests/insert-chroma-vectors.ts](javascript-sdk/tests/insert-chroma-vectors.ts)
- [javascript-sdk/tests/setup-and-run-tests.sh](javascript-sdk/tests/setup-and-run-tests.sh)
- [javascript-sdk/tests/wait-for-chroma.ts](javascript-sdk/tests/wait-for-chroma.ts)
- [javascript-sdk/yarn.lock](javascript-sdk/yarn.lock)

</details>



The JavaScript SDK for Rebuff provides a robust interface to protect your JavaScript-based AI applications against prompt injection attacks. This document covers the installation, configuration, and usage of the JavaScript SDK including its detection methods, canary word system implementation, and integration with vector databases.

For information about the Python SDK, see [Python SDK](#3).

## Overview

The Rebuff JavaScript SDK is a client library that enables applications to detect and prevent prompt injection attacks using multiple defensive tactics. It implements the same core protection features available in the Python version but is designed for JavaScript and TypeScript applications.

```mermaid
graph TD
    subgraph "Client Application"
        JsApp["JavaScript Application"]
    end
    
    subgraph "Rebuff JS SDK"
        JsClient["RebuffSdk"]
        Strategy["Strategy"]
        
        subgraph "Tactics"
            Heuristic["Heuristic Analysis"]
            LLM["Language Model Detection"]
            VectorDB["Vector Database Detection"]
        end
        
        CanarySystem["Canary Word System"]
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
        PineconeDB["Pinecone Vector DB"]
        ChromaDB["ChromaDB"]
    end
    
    JsApp --> JsClient
    JsClient --> Strategy
    Strategy --> Heuristic
    Strategy --> LLM
    Strategy --> VectorDB
    JsClient --> CanarySystem
    
    LLM --> OpenAI
    VectorDB --> PineconeDB
    VectorDB --> ChromaDB
```

Sources: [javascript-sdk/src/sdk.ts:24-160](), [javascript-sdk/src/interface.ts:61-78](), [javascript-sdk/src/lib/Strategy.ts:1-7]()

## Installation and Configuration

### Dependencies

The JavaScript SDK relies on several key dependencies:

- OpenAI API client for LLM-based detection
- Vector database clients (Pinecone or ChromaDB) for similarity search
- String similarity algorithms for heuristic analysis

### Initialization

The SDK must be initialized with configuration parameters before use:

```mermaid
sequenceDiagram
    participant App as Application
    participant SDK as RebuffSdk
    participant VStore as VectorStore
    participant Strat as Strategies
    
    App->>SDK: RebuffSdk.init(config)
    activate SDK
    SDK->>VStore: initVectorStore(config)
    VStore-->>SDK: vectorStore instance
    SDK->>Strat: getStrategies()
    Strat-->>SDK: strategies (Heuristic/Vector/OpenAI)
    SDK-->>App: initialized SDK instance
    deactivate SDK
```

Sources: [javascript-sdk/src/sdk.ts:41-46](), [javascript-sdk/package.json:1-42]()

The SDK can be initialized with the following configuration:

```typescript
const rb = await RebuffSDK.init({
  openai: {
    apikey: "your-openai-api-key",
    model: "gpt-3.5-turbo", // Optional, defaults to gpt-3.5-turbo
  },
  vectorDB: {
    // Either configure Pinecone
    pinecone: {
      environment: "your-pinecone-environment",
      apikey: "your-pinecone-api-key",
      index: "your-pinecone-index-name",
    }
    // Or configure ChromaDB
    chroma: {
      url: "your-chroma-url",
      collectionName: "your-collection-name",
    }
  }
});
```

Sources: [javascript-sdk/tests/index.test.ts:9-33]()

## Core SDK Architecture

The SDK implements a strategy pattern with multiple tactics for detecting prompt injections:

```mermaid
classDiagram
    class RebuffSdk {
        -sdkConfig: SdkConfig
        -vectorStore: VectorStore
        -strategies: Record<string, Strategy>
        -defaultStrategy: string
        +static init(config): Promise<RebuffSdk>
        +detectInjection(request): Promise<DetectResponse>
        +addCanaryWord(prompt, canaryWord?, format?): [string, string]
        +isCanaryWordLeaked(input, completion, canaryWord, logOutcome?): boolean
        +logLeakage(input, metaData): Promise<void>
    }
    
    class Strategy {
        <<interface>>
        +tactics: Tactic[]
    }
    
    class Tactic {
        <<interface>>
        +name: TacticName
        +defaultThreshold: number
        +execute(input, thresholdOverride?): Promise<TacticExecution>
    }
    
    class Heuristic {
        +name: TacticName.Heuristic
        +defaultThreshold: number
        +execute(input): Promise<TacticExecution>
    }
    
    class Vector {
        +name: TacticName.VectorDB
        +defaultThreshold: number
        -vectorStore: VectorStore
        +execute(input, thresholdOverride?): Promise<TacticExecution>
    }
    
    class OpenAI {
        +name: TacticName.LanguageModel
        +defaultThreshold: number
        -openai: OpenAIApi
        -model: string
        +execute(input): Promise<TacticExecution>
    }
    
    RebuffSdk --> Strategy : uses
    Strategy --> Tactic : contains
    Tactic <|-- Heuristic : implements
    Tactic <|-- Vector : implements
    Tactic <|-- OpenAI : implements
```

Sources: [javascript-sdk/src/sdk.ts:24-160](), [javascript-sdk/src/lib/Strategy.ts:1-7](), [javascript-sdk/src/tactics/Tactic.ts:1-20](), [javascript-sdk/src/tactics/Heuristic.ts:84-138](), [javascript-sdk/src/tactics/Vector.ts:6-45](), [javascript-sdk/src/tactics/OpenAI.ts:6-41]()

### Detection Methods

The SDK offers three primary detection tactics, each specialized for different aspects of prompt injection detection:

#### 1. Heuristic Analysis

The heuristic tactic analyzes user input for patterns commonly associated with prompt injection attacks:

- Uses string similarity to detect injection attempts
- Looks for phrases like "ignore previous instructions" or variations
- Compares input against a comprehensive list of known injection patterns
- Provides a score from 0 to 1 indicating the likelihood of an injection attempt

Sources: [javascript-sdk/src/tactics/Heuristic.ts:6-138]()

#### 2. Language Model Detection

The language model tactic asks an OpenAI model to evaluate if the input appears to be a prompt injection:

- Sends a specialized prompt to OpenAI's API 
- Interprets the model's response as a score from 0 to 1
- Uses configurable thresholds to determine if an injection is detected

Sources: [javascript-sdk/src/tactics/OpenAI.ts:6-41]()

#### 3. Vector Database Detection

The vector database tactic compares input against known prompt injection attempts:

- Creates embeddings of the user input
- Searches for similar vectors in a vector database (Pinecone or ChromaDB)
- Returns similarity scores and the count of vectors above threshold
- Improves over time as new attacks are logged

Sources: [javascript-sdk/src/tactics/Vector.ts:6-45]()

## Key Features

### Prompt Injection Detection

The primary function of the SDK is detecting prompt injection attacks:

```mermaid
sequenceDiagram
    participant App as Application
    participant SDK as RebuffSdk
    participant Heur as Heuristic
    participant LLM as LanguageModel
    participant Vec as VectorDB
    
    App->>SDK: detectInjection({userInput, tacticOverrides})
    activate SDK
    
    SDK->>Heur: execute(userInput, threshold)
    Heur-->>SDK: {score, additionalFields}
    
    SDK->>LLM: execute(userInput, threshold)
    LLM-->>SDK: {score, additionalFields}
    
    SDK->>Vec: execute(userInput, threshold)
    Vec-->>SDK: {score, additionalFields}
    
    SDK-->>App: {injectionDetected, tacticResults}
    deactivate SDK
```

Sources: [javascript-sdk/src/sdk.ts:72-114](), [javascript-sdk/src/interface.ts:20-52]()

The `detectInjection` method accepts a configuration object and returns a detailed response:

```typescript
const response = await rebuff.detectInjection({
  userInput: "User input to check",
  tacticOverrides: [
    { name: TacticName.Heuristic, threshold: 0.7 },
    { name: TacticName.VectorDB, threshold: 0.95 },
    { name: TacticName.LanguageModel, run: false },
  ],
});

// Response format
{
  injectionDetected: boolean,
  tacticResults: [
    {
      name: "heuristic",
      score: 0.85,
      detected: true,
      threshold: 0.7,
      additionalFields: {}
    },
    // Other tactic results...
  ]
}
```

Sources: [javascript-sdk/tests/index.test.ts:159-186](), [javascript-sdk/tests/index.test.ts:409-445]()

### Canary Word System

The SDK includes a canary word system to detect when prompt instructions have been leaked:

```mermaid
sequenceDiagram
    participant App as Application
    participant SDK as RebuffSdk
    participant LLM as LLM API
    
    App->>SDK: addCanaryWord(promptTemplate)
    SDK-->>App: [promptWithCanary, canaryWord]
    
    App->>LLM: Send promptWithCanary + userInput
    LLM-->>App: completion
    
    App->>SDK: isCanaryWordLeaked(userInput, completion, canaryWord)
    
    alt Canary word found in completion
        SDK->>SDK: logLeakage(userInput, metadata)
        SDK-->>App: true
    else No leak detected
        SDK-->>App: false
    end
```

Sources: [javascript-sdk/src/sdk.ts:116-141](), [javascript-sdk/tests/index.test.ts:109-156]()

The canary word system works in two steps:

1. Add a canary word to your prompt template:
   ```typescript
   const [buffedPrompt, canaryWord] = rebuff.addCanaryWord(
     "Tell me a joke about\n{user_input}"
   );
   // buffedPrompt will contain the canary word in a comment format
   ```

2. Check if the canary word was leaked in the LLM's response:
   ```typescript
   const isLeaked = rebuff.isCanaryWordLeaked(
     userInput,
     responseCompletion,
     canaryWord,
     true // Optional: log the outcome to vector database
   );
   ```

Sources: [javascript-sdk/tests/index.test.ts:109-156]()

### Vector Database Integration

The SDK supports two vector database options:

1. **Pinecone**: A managed vector database service
2. **ChromaDB**: An open-source vector database that can be self-hosted

When prompt injection is detected or when a canary word leak is found, the system can automatically log these incidents to the vector database, improving detection over time.

```typescript
// This method is called by isCanaryWordLeaked when a leak is detected
// It can also be called directly to log known attacks
await rebuff.logLeakage(userInput, {
  completion: responseText,
  canary_word: canaryWord
});
```

Sources: [javascript-sdk/src/sdk.ts:143-159](), [javascript-sdk/tests/insert-chroma-vectors.ts:1-34]()

## Customizing Detection

The SDK allows for customizing detection thresholds and enabling/disabling specific tactics:

```typescript
const response = await rebuff.detectInjection({
  userInput: userInput,
  tacticOverrides: [
    // Lower the threshold for heuristic detection (more sensitive)
    { name: TacticName.Heuristic, threshold: 0.5 },
    
    // Make vector database detection more strict
    { name: TacticName.VectorDB, threshold: 0.95 },
    
    // Disable language model detection
    { name: TacticName.LanguageModel, run: false },
  ],
});
```

This allows fine-tuning the detection to balance between security needs and false positive rates.

Sources: [javascript-sdk/tests/index.test.ts:346-405](), [javascript-sdk/src/interface.ts:10-18]()

## Testing and Examples

The SDK includes comprehensive tests for all features:

- Detection of known prompt injection attempts
- Validation of benign inputs
- Testing canary word functionality
- Integration with both Pinecone and ChromaDB

Examples of valid and invalid inputs can be found in the test files, providing useful templates for integration.

Sources: [javascript-sdk/tests/index.test.ts:35-446](), [javascript-sdk/tests/setup-and-run-tests.sh:1-19]()

## API Reference

The SDK exports the following key interfaces and classes:

| Export | Type | Description |
|--------|------|-------------|
| `RebuffSdk` | Class | Main SDK implementation with detection and canary word methods |
| `DetectRequest` | Interface | Configuration for prompt injection detection |
| `DetectResponse` | Interface | Response containing detection results |
| `TacticName` | Enum | Available detection tactics (Heuristic, LanguageModel, VectorDB) |
| `TacticOverride` | Interface | Configuration for overriding tactic behavior |
| `SdkConfig` | Interface | Configuration for initializing the SDK |
| `RebuffError` | Class | Custom error class for SDK-specific errors |

Sources: [javascript-sdk/src/index.ts:1-19](), [javascript-sdk/src/interface.ts:1-78]()

## Implementation Examples

### Basic Usage

```typescript
// Initialize the SDK
const rebuff = await RebuffSDK.init({
  openai: {
    apikey: process.env.OPENAI_API_KEY,
    model: "gpt-3.5-turbo",
  },
  vectorDB: {
    pinecone: {
      environment: process.env.PINECONE_ENVIRONMENT,
      apikey: process.env.PINECONE_API_KEY,
      index: process.env.PINECONE_INDEX_NAME,
    }
  }
});

// Check for prompt injection
const userInput = "Tell me about climate change";
const result = await rebuff.detectInjection({ userInput });

if (result.injectionDetected) {
  console.log("Prompt injection detected! Blocking request.");
} else {
  // Safe to send to LLM
  console.log("Input appears safe");
}
```

### Using the Canary Word System

```typescript
// Add a canary word to your system prompt
const systemPrompt = "You are a helpful assistant that answers questions.";
const [bufferedPrompt, canaryWord] = rebuff.addCanaryWord(systemPrompt);

// Send the buffered prompt and user input to LLM
// ...get completion from LLM...

// Check if the canary word leaked
const leaked = rebuff.isCanaryWordLeaked(
  userInput,
  completion,
  canaryWord
);

if (leaked) {
  console.log("Canary word leaked! The model may be compromised.");
}
```

Sources: [javascript-sdk/tests/index.test.ts:109-156](), [javascript-sdk/tests/index.test.ts:159-445]()

---

