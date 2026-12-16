<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 8 Development and Build System · fetched 2026-11-13 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



## Introduction

This document provides detailed technical information about the utility components within the Deep Research system. These utilities serve as essential supporting modules that enable the core functionality of the research engine. They handle text processing, content chunking, and user interaction tasks that are needed across different parts of the application.

The utilities documented here focus on specialized helper functions and classes that perform discrete technical tasks rather than implementing the main business logic of the research process. For information about the core research engine, see [Deep Research Engine](#2.1).

## Text Processing Utilities

The Deep Research system requires efficient handling of potentially large text documents obtained from search results. The text processing utilities help manage, split, and process this content within the constraints of AI model context windows.

### Text Splitter

The `RecursiveCharacterTextSplitter` is a utility class designed to break down large text documents into smaller, manageable chunks that can be processed by AI models with limited context windows.

```mermaid
classDiagram
    class TextSplitter {
        <<abstract>>
        +number chunkSize
        +number chunkOverlap
        +constructor(fields?: Partial~TextSplitterParams~)
        +abstract splitText(text: string): string[]
        +createDocuments(texts: string[]): string[]
        +splitDocuments(documents: string[]): string[]
        -joinDocs(docs: string[], separator: string): string|null
        +mergeSplits(splits: string[], separator: string): string[]
    }
    
    class RecursiveCharacterTextSplitter {
        +string[] separators
        +constructor(fields?: Partial~RecursiveCharacterTextSplitterParams~)
        +splitText(text: string): string[]
    }
    
    TextSplitter <|-- RecursiveCharacterTextSplitter
```

The text splitter works by:

1. Intelligently selecting the most appropriate separator from a configurable list (newlines, periods, commas, etc.)
2. Splitting the text along these separators
3. Recursively processing chunks that are still too large
4. Maintaining overlap between chunks to preserve context

#### Configuration Options

The text splitter can be configured with the following parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `chunkSize` | 1000 | Maximum size of each text chunk |
| `chunkOverlap` | 200 | Number of characters to overlap between chunks |
| `separators` | `['\n\n', '\n', '.', ',', '>', '<', ' ', '']` | Ordered list of separators to try when splitting text |

#### Usage Example

The text splitter is used internally when processing search results that need to be analyzed by AI models:

```typescript
// Example initialization
const splitter = new RecursiveCharacterTextSplitter({
  chunkSize: 4000,
  chunkOverlap: 200,
});

// Split a long text into manageable chunks
const chunks = splitter.splitText(longSearchResult);

// Process each chunk with an AI model
for (const chunk of chunks) {
  // Send to AI model for processing
}
```

Sources: [src/ai/text-splitter.ts:1-143]()

## User Interaction Utilities

### Feedback Generator

The Feedback Generator utility improves research quality by generating relevant follow-up questions based on the user's initial query. These questions help refine and clarify the research direction before the main research process begins.

```mermaid
sequenceDiagram
    participant User
    participant FeedbackGenerator as "generateFeedback()"
    participant AIProvider as "getModel()"
    participant LLM as "AI Model"
    
    User->>FeedbackGenerator: query, numQuestions
    FeedbackGenerator->>AIProvider: Request AI model
    AIProvider-->>FeedbackGenerator: Return configured model
    FeedbackGenerator->>LLM: Generate follow-up questions
    LLM-->>FeedbackGenerator: Return questions array
    FeedbackGenerator-->>User: Filtered questions
```

The feedback generator:

1. Takes a user query and an optional parameter for the number of questions to generate
2. Uses the configured AI model to generate clarifying questions
3. Validates the response using Zod schema validation
4. Returns a filtered list of questions that can be presented to the user

#### Implementation Details

The `generateFeedback` function leverages the `generateObject` utility from the AI library to create structured output with proper typing:

```typescript
export async function generateFeedback({
  query,
  numQuestions = 3,
}: {
  query: string;
  numQuestions?: number;
}) {
  const userFeedback = await generateObject({
    model: getModel(),
    system: systemPrompt(),
    prompt: `Given the following query from the user, ask some follow up questions to clarify the research direction...`,
    schema: z.object({
      questions: z.array(z.string())
    }),
  });

  return userFeedback.object.questions.slice(0, numQuestions);
}
```

This function is typically called early in the research process to help refine the user's query through an interactive dialogue before the main research begins.

Sources: [src/feedback.ts:1-28]()

## Utility Integration in the Research Process

The utilities described in this document play critical roles at different stages of the Deep Research process:

```mermaid
flowchart TD
    subgraph "Research Process"
        Query["User Query"] --> Feedback["Feedback Generator"]
        Feedback --> RefinedQuery["Refined Query"]
        RefinedQuery --> Search["Search Process"]
        Search --> Results["Search Results"]
        Results --> TextSplitter["Text Splitter"]
        TextSplitter --> ProcessableChunks["Processable Chunks"]
        ProcessableChunks --> Analysis["AI Analysis"]
        Analysis --> Report["Final Report"]
    end
```

1. **Initial Query Phase**:
   - The Feedback Generator utility creates follow-up questions to refine the user's research query
   
2. **Results Processing Phase**:
   - The Text Splitter utility breaks down large search results into manageable chunks that can be processed by AI models with context window constraints

These utilities ensure that the research process is both user-friendly at the beginning and technically efficient during execution.

Sources: [src/ai/text-splitter.ts:1-143](), [src/feedback.ts:1-28]()

## Testing and Validation

The utilities are comprehensively tested to ensure reliability. For example, the Text Splitter has specific tests that verify:

- Correct splitting based on different separators
- Handling of empty strings
- Processing of large texts and special characters
- Error handling for invalid configurations

This testing ensures that the utilities perform consistently and reliably in all parts of the system.

Sources: [src/ai/text-splitter.test.ts:1-77]()

## Summary

The utility components in the Deep Research system provide essential supporting functionality that enables the core research engine to operate efficiently. By managing text processing and user interaction tasks, these utilities abstract away common technical challenges and allow the main system components to focus on their primary research responsibilities.

---

