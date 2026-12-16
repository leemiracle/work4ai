<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 7 AI Service Integration · fetched 2026-11-12 -->

# AI Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- services/geminiService.ts

</details>



## Purpose and Scope

This document covers the NovelGenerator system's integration with the Google Gemini API, including the service architecture, resilience mechanisms, retry logic, and error handling strategies. The `geminiService` module acts as the central gateway between the application and Google's generative AI service, implementing robust patterns to handle API failures, rate limits, and service overload.

For information about how generation parameters are configured, see [Generation Parameters](#9.2). For details on the multi-agent system that uses this service, see [Multi-Agent System](#4).

---

## System Architecture

The AI service layer implements a multi-layered architecture with resilience at its core. The system separates API client initialization, request handling, error management, and queue-based rate limiting into distinct components.

### Service Layer Components

```mermaid
graph TB
    subgraph "Application Layer"
        BookGen["useBookGenerator<br/>hooks/useBookGenerator.ts"]
        Agents["Agent Systems<br/>utils/agentCoordinator.ts<br/>utils/editingAgent.ts<br/>utils/finalEditingPass.ts"]
    end
    
    subgraph "Service Abstraction"
        GeminiService["geminiService<br/>services/geminiService.ts"]
        
        GenText["generateGeminiText()"]
        GenStream["generateGeminiTextStream()"]
        GenQueued["generateGeminiTextQueued()"]
    end
    
    subgraph "Resilience Layer"
        Retry["retryWithBackoff()<br/>lines 46-96"]
        Tracking["withResilienceTracking()<br/>utils/apiResilienceUtils.ts"]
        Queue["APIRequestQueue<br/>lines 208-293"]
    end
    
    subgraph "Error Management"
        ErrorHandler["handleApiError()<br/>lines 17-41"]
        ErrorCategories["Error Classification:<br/>- Permanent (API key, quota)<br/>- Transient (overload, timeout)<br/>- Content (blocked, RECITATION)"]
    end
    
    subgraph "External Service"
        GeminiAPI["Google Gemini API<br/>gemini-2.0-flash-exp"]
        SDK["@google/generative-ai<br/>GoogleGenerativeAI"]
    end
    
    BookGen --> GenText
    BookGen --> GenStream
    Agents --> GenText
    
    GenText --> Retry
    GenStream --> Retry
    GenQueued --> Queue
    
    Queue --> GenText
    
    Retry --> Tracking
    Retry --> ErrorHandler
    
    GenText --> SDK
    GenStream --> SDK
    
    SDK --> GeminiAPI
    
    ErrorHandler --> ErrorCategories
    ErrorCategories -.->|"Retry decision"| Retry
```

**Service Architecture Diagram**

Sources: [services/geminiService.ts:1-324](), [hooks/useBookGenerator.ts:1-16](), [utils/apiResilienceUtils.ts]()

### API Client Initialization

The service initializes a single `GoogleGenerativeAI` client instance at module load time. The API key is loaded from environment variables and validated immediately.

```typescript
// API key configuration
const API_KEY = process.env.API_KEY;
let ai: GoogleGenerativeAI | null = null;

if (API_KEY) {
  ai = new GoogleGenerativeAI(API_KEY);
} else {
  console.error("CRITICAL: API_KEY environment variable is not set.");
}
```

**Key Implementation Details:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `API_KEY` | [services/geminiService.ts:7]() | Environment variable for Gemini API authentication |
| `ai` | [services/geminiService.ts:9]() | Global `GoogleGenerativeAI` client instance |
| `GEMINI_MODEL_NAME` | [constants.ts]() | Model identifier (gemini-2.0-flash-exp) |

Sources: [services/geminiService.ts:7-15](), [constants.ts]()

---

## Core Service Functions

The service exposes three primary functions for interacting with the Gemini API, each optimized for different use cases.

### Function Overview

```mermaid
graph LR
    subgraph "Public API"
        GenText["generateGeminiText()<br/>Standard generation<br/>lines 99-148"]
        GenStream["generateGeminiTextStream()<br/>Streaming chunks<br/>lines 150-196"]
        GenQueued["generateGeminiTextQueued()<br/>Priority queuing<br/>lines 301-314"]
    end
    
    subgraph "Configuration"
        Params["Generation Config:<br/>- temperature<br/>- topP<br/>- topK<br/>- responseSchema"]
        System["System Instruction:<br/>Optional context"]
    end
    
    subgraph "Response Handling"
        Text["text: string"]
        Chunks["onChunk callback"]
    end
    
    GenText --> Params
    GenStream --> Params
    GenQueued --> GenText
    
    GenText --> System
    GenStream --> System
    
    GenText --> Text
    GenStream --> Chunks
    GenQueued --> Text
```

**Service Function Architecture**

Sources: [services/geminiService.ts:99-196](), [services/geminiService.ts:301-314]()

### generateGeminiText()

The primary generation function implements comprehensive retry logic and resilience tracking. It accepts optional generation parameters and response schemas for structured output.

**Function Signature:**
```typescript
generateGeminiText(
  prompt: string,
  systemInstruction?: string,
  responseSchema?: object,
  temperature?: number,
  topP?: number,
  topK?: number
): Promise<string>
```

**Key Features:**

| Feature | Implementation | Location |
|---------|---------------|----------|
| Retry Logic | Up to 7 retries for schema requests, 5 for standard | [services/geminiService.ts:112-113]() |
| Resilience Tracking | Wrapped with `withResilienceTracking()` | [services/geminiService.ts:115]() |
| Schema Support | JSON schema for structured responses | [services/geminiService.ts:127-130]() |
| Error Handling | Categorized error processing | [services/geminiService.ts:144-146]() |

**Usage Pattern:**
```typescript
const response = await generateGeminiText(
  userPrompt,
  systemPrompt,
  chapterPlanSchema,
  OUTLINE_PARAMS.temperature,
  OUTLINE_PARAMS.topP,
  OUTLINE_PARAMS.topK
);
```

Sources: [services/geminiService.ts:99-148](), [hooks/useBookGenerator.ts:552](), [hooks/useBookGenerator.ts:647]()

### generateGeminiTextStream()

Provides streaming responses with chunk-by-chunk callback execution. Used when real-time UI updates are required during generation.

**Function Signature:**
```typescript
generateGeminiTextStream(
  prompt: string,
  onChunk: (chunk: string) => void,
  systemInstruction?: string,
  temperature?: number,
  topP?: number,
  topK?: number
): Promise<string>
```

**Stream Processing:**
```typescript
for await (const chunk of result.stream) {
  const chunkText = chunk.text();
  if (chunkText) {
    fullText += chunkText;
    onChunk(chunkText);
  }
}
```

Sources: [services/geminiService.ts:150-196](), [hooks/useBookGenerator.ts:800]()

---

## Retry Logic and Exponential Backoff

The system implements sophisticated retry logic with exponential backoff, smart delay calculation, and jitter to prevent thundering herd problems.

### Retry Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> Attempt
    
    Attempt --> CheckError: Request fails
    Attempt --> Success: Request succeeds
    
    CheckError --> PermanentError: API key invalid<br/>OR quota exceeded
    CheckError --> CalculateDelay: Transient error
    
    PermanentError --> [*]: Throw immediately
    
    CalculateDelay --> CheckAttempts: Delay = baseDelay * 2^attempt
    
    CheckAttempts --> FinalAttempt: attempt == maxRetries
    CheckAttempts --> ApplyJitter: attempt < maxRetries
    
    ApplyJitter --> Wait: Add random jitter
    Wait --> Attempt: Retry request
    
    FinalAttempt --> [*]: Throw error
    Success --> [*]: Return result
    
    note right of CalculateDelay
        Smart delay by error type:
        - Overload: 5s + 3s/attempt
        - Rate limit: 10s + 5s/attempt
        - Standard: baseDelay * 2^attempt
    end note
```

**Retry Strategy State Machine**

Sources: [services/geminiService.ts:46-96]()

### Retry Configuration

```typescript
async function retryWithBackoff<T>(
  fn: () => Promise<T>,
  maxRetries: number = 5,
  baseDelay: number = 2000
): Promise<T>
```

**Retry Parameters:**

| Parameter | Default | Schema Requests | Purpose |
|-----------|---------|-----------------|---------|
| `maxRetries` | 5 | 7 | Maximum retry attempts |
| `baseDelay` | 2000ms | 3000ms | Initial backoff delay |
| Jitter | ±1000ms | ±1000ms | Random delay variation |

**Error-Specific Delays:**

```typescript
// Overload errors
if (error.includes("UNAVAILABLE") || error.includes("overloaded")) {
  delay = Math.max(delay, 5000 + (attempt * 3000)); // 5s, 8s, 11s...
}

// Rate limit errors  
if (error.includes("RESOURCE_EXHAUSTED") || error.includes("429")) {
  delay = Math.max(delay, 10000 + (attempt * 5000)); // 10s, 15s, 20s...
}

// Add jitter
delay += Math.random() * 1000;
```

Sources: [services/geminiService.ts:46-96](), [services/geminiService.ts:72-86]()

### Permanent vs Transient Errors

The system categorizes errors to determine retry eligibility:

**Permanent Errors (No Retry):**
- API key not valid ([services/geminiService.ts:60-61]())
- Quota exceeded ([services/geminiService.ts:61-62]())

**Transient Errors (Retry Eligible):**
- Service overload (UNAVAILABLE, 503) ([services/geminiService.ts:75-78]())
- Rate limiting (RESOURCE_EXHAUSTED, 429) ([services/geminiService.ts:79-82]())
- Timeouts (DEADLINE_EXCEEDED) ([services/geminiService.ts:32-33]())
- Schema validation failures ([services/geminiService.ts:34-36]())

Sources: [services/geminiService.ts:59-82]()

---

## Error Handling System

The error handling system provides comprehensive error categorization, user-friendly messages, and appropriate retry decisions.

### Error Classification

```mermaid
graph TD
    Error["API Error"] --> Handler["handleApiError()<br/>lines 17-41"]
    
    Handler --> Category1["API Key Invalid<br/>line 21-22"]
    Handler --> Category2["Quota Exceeded<br/>line 23-24"]
    Handler --> Category3["Service Overload<br/>line 25-26"]
    Handler --> Category4["Rate Limit<br/>line 27-28"]
    Handler --> Category5["Content Blocked<br/>line 29-31"]
    Handler --> Category6["Timeout<br/>line 32-33"]
    Handler --> Category7["Schema Invalid<br/>line 34-36"]
    Handler --> Category8["Unknown<br/>line 40"]
    
    Category1 --> Action1["❌ Fail immediately<br/>No retry"]
    Category2 --> Action1
    
    Category3 --> Action2["🔄 Retry with<br/>long delay"]
    Category4 --> Action2
    Category6 --> Action2
    
    Category5 --> Action3["⚠️ Log warning<br/>Retry possible"]
    Category7 --> Action3
    
    Category8 --> Action4["❓ Generic retry"]
```

**Error Handling Decision Tree**

Sources: [services/geminiService.ts:17-41]()

### Error Messages

The `handleApiError()` function transforms raw API errors into actionable user messages:

| Error Pattern | User Message | Action |
|--------------|--------------|--------|
| "API key not valid" | "The provided API key is not valid. Please check your configuration." | Fail fast |
| "quota" | "You have exceeded your API quota. Please check your Google AI Studio account." | Fail fast |
| "UNAVAILABLE", "503", "overloaded" | "Service is temporarily overloaded. Retrying..." | Retry with 5s+ delay |
| "RESOURCE_EXHAUSTED", "429" | "Rate limit exceeded. Waiting before retry..." | Retry with 10s+ delay |
| "RECITATION", "blocked" | "Content was blocked due to safety filters or copyright concerns." | Log warning, retry |
| "timeout", "DEADLINE_EXCEEDED" | "Request timed out. The generation may be too complex. Retrying..." | Retry with standard delay |
| "invalid schema" | "The response schema is invalid or too complex. Simplifying request..." | Retry, consider schema simplification |

Sources: [services/geminiService.ts:17-41]()

---

## Request Queue System

The `APIRequestQueue` class provides priority-based request queuing and rate limiting for high-load scenarios.

### Queue Architecture

```mermaid
graph TB
    subgraph "Request Submission"
        High["High Priority<br/>Critical operations"]
        Medium["Medium Priority<br/>Standard generation"]
        Low["Low Priority<br/>Analysis tasks"]
    end
    
    subgraph "APIRequestQueue"
        Enqueue["enqueue()<br/>lines 213-243"]
        Queue["Sorted Queue<br/>By priority"]
        Process["processQueue()<br/>lines 245-273"]
    end
    
    subgraph "Processing"
        RateLimit["Rate Limiting<br/>adjustRateLimit()<br/>lines 284-292"]
        Execute["Execute Request"]
        Delay["Delay Between<br/>Requests"]
    end
    
    subgraph "Completion"
        Success["Resolve Promise"]
        Failure["Reject Promise"]
    end
    
    High --> Enqueue
    Medium --> Enqueue
    Low --> Enqueue
    
    Enqueue --> Queue
    Queue --> Process
    
    Process --> Execute
    Execute --> RateLimit
    RateLimit --> Delay
    Delay --> Process
    
    Execute --> Success
    Execute --> Failure
```

**Queue Processing Flow**

Sources: [services/geminiService.ts:208-293]()

### Queue Implementation

**Data Structure:**
```typescript
interface QueuedRequest {
  id: string;                    // Unique identifier
  fn: () => Promise<any>;        // Request function
  resolve: (value: any) => void; // Promise resolver
  reject: (error: any) => void;  // Promise rejector
  priority: 'high' | 'medium' | 'low';
  timestamp: number;             // Enqueue time
}
```

**Priority Insertion:**
```typescript
const priorityOrder = { high: 0, medium: 1, low: 2 };
let insertIndex = this.queue.length;

for (let i = 0; i < this.queue.length; i++) {
  if (priorityOrder[request.priority] < priorityOrder[this.queue[i].priority]) {
    insertIndex = i;
    break;
  }
}

this.queue.splice(insertIndex, 0, request);
```

**Rate Limiting:**

The queue adjusts its rate limit dynamically based on API responses:

| Action | Condition | Effect |
|--------|-----------|--------|
| Increase delay | API errors increase | `delay = min(delay * 1.5, 10000)` |
| Decrease delay | Successful requests | `delay = max(delay * 0.8, 500)` |

Sources: [services/geminiService.ts:199-293](), [services/geminiService.ts:284-292]()

### Using the Queue

```typescript
export async function generateGeminiTextQueued(
  prompt: string,
  systemInstruction?: string,
  responseSchema?: object,
  temperature?: number,
  topP?: number,
  topK?: number,
  priority: 'high' | 'medium' | 'low' = 'medium'
): Promise<string> {
  return requestQueue.enqueue(
    () => generateGeminiText(prompt, systemInstruction, responseSchema, temperature, topP, topK),
    priority
  );
}
```

**Queue Status:**
```typescript
export function getQueueStatus() {
  return {
    size: requestQueue.getQueueSize(),
    processing: requestQueue.isProcessing()
  };
}
```

Sources: [services/geminiService.ts:301-324]()

---

## Integration with Generation System

The service layer integrates with all major generation components through consistent patterns.

### Integration Points

```mermaid
graph TB
    subgraph "Generation Components"
        Outline["Outline Generation<br/>useBookGenerator.ts:546-557"]
        ChapterPlan["Chapter Planning<br/>useBookGenerator.ts:627-730"]
        Agents["Multi-Agent Generation<br/>agentCoordinator.ts"]
        Editing["Editing Agent<br/>editingAgent.ts"]
        Final["Final Editing Pass<br/>finalEditingPass.ts"]
        Polish["Professional Polish<br/>professionalPolishAgent.ts"]
    end
    
    subgraph "Service Layer"
        GenText["generateGeminiText()"]
        Params["Generation Parameters:<br/>OUTLINE_PARAMS<br/>CHAPTER_CONTENT_PARAMS<br/>ANALYSIS_PARAMS<br/>EDITING_PARAMS"]
    end
    
    subgraph "API"
        Gemini["Google Gemini API<br/>gemini-2.0-flash-exp"]
    end
    
    Outline --> GenText
    ChapterPlan --> GenText
    Agents --> GenText
    Editing --> GenText
    Final --> GenText
    Polish --> GenText
    
    GenText --> Params
    GenText --> Gemini
```

**Service Integration Across Generation Pipeline**

Sources: [hooks/useBookGenerator.ts:546-1230](), [services/geminiService.ts:99-148]()

### Parameter Configuration

Different generation phases use different parameter sets to optimize for quality vs creativity:

| Phase | Temperature | TopP | TopK | Purpose |
|-------|------------|------|------|---------|
| Outline | `OUTLINE_PARAMS` | Variable | Variable | Story structure planning |
| Chapter Content | `CHAPTER_CONTENT_PARAMS` | Variable | Variable | Prose generation |
| Analysis | `ANALYSIS_PARAMS` | Low | Low | Factual extraction |
| Editing | `EDITING_PARAMS` | Low | Low | Precise refinement |
| Extraction | `EXTRACTION_PARAMS` | Low | Low | Data parsing |
| Title | `TITLE_PARAMS` | Medium | Medium | Creative naming |

**Example Usage:**
```typescript
const outlineText = await generateGeminiText(
  userPrompt,
  systemPrompt,
  undefined,
  OUTLINE_PARAMS.temperature,
  OUTLINE_PARAMS.topP,
  OUTLINE_PARAMS.topK
);
```

Sources: [hooks/useBookGenerator.ts:552](), [constants/generationParams.ts]()

### Schema-Based Generation

The service supports JSON schema-constrained responses for structured data:

**Chapter Plan Schema Example:**
```typescript
const chapterPlanSchema = {
  type: SchemaType.OBJECT,
  properties: {
    chapters: {
      type: SchemaType.ARRAY,
      items: {
        type: SchemaType.OBJECT,
        properties: {
          title: { type: SchemaType.STRING },
          summary: { type: SchemaType.STRING },
          // ... additional properties
        }
      }
    }
  }
};

const jsonResponse = await generateGeminiText(
  prompt,
  systemPrompt,
  chapterPlanSchema,
  temperature,
  topP,
  topK
);

const parsed = JSON.parse(jsonResponse);
```

Sources: [hooks/useBookGenerator.ts:26-72](), [hooks/useBookGenerator.ts:646-648](), [services/geminiService.ts:127-130]()

---

## Resilience Tracking

The system tracks API resilience metrics to monitor service health and inform debugging.

### Resilience Manager

```typescript
// From utils/apiResilienceUtils.ts
withResilienceTracking(() => retryWithBackoff(async () => {
  // API call implementation
}, maxRetries, baseDelay));
```

**Tracked Metrics:**
- Total API calls
- Success rate
- Failure rate
- Average retry count
- Error categories

Sources: [services/geminiService.ts:115](), [utils/apiResilienceUtils.ts]()

---

## Configuration Reference

### Environment Variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `API_KEY` | Yes | Google Gemini API authentication key |
| `GEMINI_API_KEY` | Alternative | Alternative name for API key |

**Configuration Check:**
```typescript
if (!ai) {
  throw new Error("Gemini API client is not initialized. API_KEY might be missing.");
}
```

Sources: [services/geminiService.ts:7](), [services/geminiService.ts:107-109]()

### Model Configuration

| Setting | Value | Location |
|---------|-------|----------|
| Model Name | `gemini-2.0-flash-exp` | [constants.ts]() |
| Default Max Retries | 5 (standard), 7 (schema) | [services/geminiService.ts:112-113]() |
| Default Base Delay | 2000ms (standard), 3000ms (schema) | [services/geminiService.ts:113]() |
| Queue Rate Limit | 1000ms (adaptive) | [services/geminiService.ts:211]() |

Sources: [constants.ts](), [services/geminiService.ts:112-113](), [services/geminiService.ts:211]()

---

## Summary

The AI service integration layer provides:

1. **Robust Error Handling**: Categorized errors with appropriate retry strategies
2. **Exponential Backoff**: Smart delays based on error type
3. **Queue-Based Rate Limiting**: Priority-based request management for high load
4. **Resilience Tracking**: Metrics for monitoring API health
5. **Schema Support**: Structured JSON responses for complex data
6. **Streaming Capability**: Real-time chunk-based generation

The service acts as a reliable abstraction over the Google Gemini API, ensuring that transient failures don't interrupt the generation pipeline while permanent errors are surfaced immediately to the user.

For more details on specific subsystems:
- **Gemini Service Implementation**: See [Gemini Service](#7.1)
- **Error Handling and Resilience**: See [Error Handling and Resilience](#7.2)
- **Generation Parameters**: See [Generation Parameters](#9.2)

Sources: [services/geminiService.ts:1-324](), [hooks/useBookGenerator.ts:1-1329]()

---

