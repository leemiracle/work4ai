<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 11 Troubleshooting · fetched 2026-11-12 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- hooks/useBookGenerator.ts
- services/geminiService.ts

</details>



This document provides solutions to common issues, error diagnosis procedures, and recovery strategies for the NovelGenerator system. It covers API configuration problems, generation failures, state recovery, and system resilience mechanisms.

For configuration details, see [Configuration Reference](#9). For development setup issues, see [Getting Started](#2).

---

## Common Issues and Solutions

### API Configuration Errors

#### Issue: "API_KEY environment variable is not set"

**Symptoms:**
- Application fails to start
- Console shows: `CRITICAL: API_KEY environment variable is not set`
- Error message: "Gemini API client is not initialized"

**Root Cause:**
The `API_KEY` environment variable is not configured. The system checks for this at initialization in [services/geminiService.ts:7-15]().

**Solution:**
1. Create a `.env` file in project root
2. Add: `API_KEY=your_gemini_api_key_here`
3. Restart the application
4. Verify the key is loaded by checking browser console for initialization messages

**Verification:**
```bash
# Check .env file exists and contains API_KEY
cat .env | grep API_KEY
```

**Code Reference:**
The API client initialization occurs at [services/geminiService.ts:11-15](). If `API_KEY` is missing, `ai` remains `null` and all subsequent calls fail.

Sources: [services/geminiService.ts:7-15]()

---

#### Issue: "API key not valid"

**Symptoms:**
- Error message: "The provided API key is not valid"
- Generation stops immediately after starting
- No retry attempts are made

**Root Cause:**
Invalid or expired Gemini API key. The error handler categorizes this as a permanent error at [services/geminiService.ts:21-23]().

**Solution:**
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Generate a new API key
3. Update `.env` file with new key
4. Clear localStorage: `localStorage.clear()`
5. Restart application

**Prevention:**
API key validation errors are classified as non-retryable at [services/geminiService.ts:60-62](), so the system fails fast rather than wasting retry attempts.

Sources: [services/geminiService.ts:17-41]()

---

### API Quota and Rate Limiting

#### Issue: "You have exceeded your API quota"

**Symptoms:**
- Error message: "Gemini API Error: You have exceeded your API quota"
- Generation fails mid-process
- No automatic recovery

**Root Cause:**
Google Gemini API free tier quota exceeded. Detected at [services/geminiService.ts:23-24]().

**Solution:**
1. Check quota usage in Google AI Studio
2. Wait for quota reset (daily/monthly depending on tier)
3. Consider upgrading to paid tier
4. Resume generation after quota reset using the "Resume Generation" button

**Recovery:**
The system saves state to localStorage before quota errors occur, enabling resumption. Check [hooks/useBookGenerator.ts:383-410]() for state persistence logic.

Sources: [services/geminiService.ts:23-24](), [hooks/useBookGenerator.ts:383-410]()

---

#### Issue: "Service is temporarily overloaded"

**Symptoms:**
- Error message: "Service is temporarily overloaded. Retrying..."
- Multiple retry attempts with increasing delays
- Eventually succeeds or fails after max retries

**Root Cause:**
Google's Gemini API servers are experiencing high load. Detected at [services/geminiService.ts:25-26]().

**Solution:**
The system automatically handles this with smart retry logic:

1. **Automatic Retry**: Up to 5-7 attempts with exponential backoff
2. **Smart Delays**: Minimum 5 seconds, increasing by 3 seconds per attempt
3. **Jitter**: Random delay added to prevent thundering herd

**Retry Logic Diagram**

```mermaid
flowchart TD
    Start["API Request"] --> Try["Attempt API Call"]
    Try --> Success{Success?}
    Success -->|Yes| Return["Return Result"]
    Success -->|No| CheckError{Error Type?}
    
    CheckError -->|"Permanent<br/>(API Key, Quota)"| Fail["Fail Immediately"]
    CheckError -->|"Overload/503"| CalcDelay1["delay = max(baseDelay * 2^attempt, 5000 + attempt * 3000)"]
    CheckError -->|"Rate Limit/429"| CalcDelay2["delay = max(baseDelay * 2^attempt, 10000 + attempt * 5000)"]
    CheckError -->|"Other Transient"| CalcDelay3["delay = baseDelay * 2^attempt"]
    
    CalcDelay1 --> AddJitter["Add Random Jitter<br/>(0-1000ms)"]
    CalcDelay2 --> AddJitter
    CalcDelay3 --> AddJitter
    
    AddJitter --> CheckAttempts{Attempts < Max?}
    CheckAttempts -->|Yes| Wait["Wait delay ms"]
    CheckAttempts -->|No| Fail
    
    Wait --> Try
```

**Manual Intervention:**
If retries fail, the error is logged and generation pauses. Check browser console for detailed error messages. The state is saved, so you can resume after the API recovers.

**Configuration:**
Retry parameters are defined at [services/geminiService.ts:46-96](). Overload delays are calculated at [services/geminiService.ts:75-78]().

Sources: [services/geminiService.ts:46-96]()

---

### Generation Failures

#### Issue: Chapter Planning Generates Incomplete Plans

**Symptoms:**
- Error: "AI generated only X chapters instead of Y"
- Generation stops at planning phase
- Console shows retry attempts

**Root Cause:**
The AI sometimes generates fewer chapters than requested. The system validates chapter count at [hooks/useBookGenerator.ts:659-667]().

**Solution:**
The system automatically retries with two strategies:

1. **Optimized Schema (Attempts 1-2)**: Faster, essential fields only
2. **Expanded Schema (Attempt 3)**: Full 35+ field schema as fallback

**Recovery Process:**
```mermaid
flowchart LR
    Start["Generate Plan"] --> Try1["Attempt 1:<br/>Optimized Schema"]
    Try1 --> Validate1{Valid?}
    Validate1 -->|Yes| Success["Use Plan"]
    Validate1 -->|No| Wait1["Wait 2s"]
    Wait1 --> Try2["Attempt 2:<br/>Optimized Schema"]
    Try2 --> Validate2{Valid?}
    Validate2 -->|Yes| Success
    Validate2 -->|No| Try3["Attempt 3:<br/>Expanded Schema"]
    Try3 --> Validate3{Valid?}
    Validate3 -->|Yes| Success
    Validate3 -->|No| Fail["Fail with Error"]
```

**Manual Workaround:**
If all attempts fail:
1. Reduce number of chapters (try 3-5 instead of 10+)
2. Regenerate the outline with simpler premise
3. Check API quota/rate limits

**Implementation:**
- Optimized schema: [hooks/useBookGenerator.ts:26-72]()
- Expanded schema: [hooks/useBookGenerator.ts:78-340]()
- Retry logic: [hooks/useBookGenerator.ts:640-695]()

Sources: [hooks/useBookGenerator.ts:26-340](), [hooks/useBookGenerator.ts:640-695]()

---

#### Issue: Chapter Content Generation Fails

**Symptoms:**
- Error: "Failed to generate content for Chapter X"
- Chapter shows in progress but no content appears
- Generation stops mid-chapter

**Root Cause:**
The hybrid agent coordination system failed. This can happen due to:
- API timeout during multi-agent coordination
- Content safety filter blocking generation
- Invalid chapter plan format

**Diagnostic Steps:**

1. **Check Agent Logs**: Review `AgentActivityLog` component for failure point
2. **Verify Chapter Plan**: Ensure plan has required fields (title, summary, etc.)
3. **Check Console**: Look for detailed error messages from agent coordinator

**Error Flow Diagram**

```mermaid
flowchart TB
    subgraph "Chapter Generation Pipeline"
        Start["agentCoordinator.generateChapter()"] --> Structure["Structure Agent"]
        Structure --> Character["Character Agent"]
        Character --> Scene["Scene Agent"]
        Scene --> Synthesis["Synthesis Agent"]
        Synthesis --> Polish["Light Polish"]
        Polish --> Consistency["Consistency Check"]
        Consistency --> Complete["Chapter Complete"]
    end
    
    subgraph "Error Handling"
        Structure -.->|Fails| SaveDraft1["Save Draft:<br/>ChapterGenerationStage.FirstDraft"]
        Character -.->|Fails| SaveDraft1
        Scene -.->|Fails| SaveDraft1
        Synthesis -.->|Fails| SaveDraft1
        Polish -.->|Fails| SaveDraft2["Save Draft:<br/>ChapterGenerationStage.LightPolish"]
        Consistency -.->|Fails| SaveDraft3["Save Draft:<br/>ChapterGenerationStage.ConsistencyCheck"]
    end
    
    SaveDraft1 --> Recovery["Recovery from localStorage"]
    SaveDraft2 --> Recovery
    SaveDraft3 --> Recovery
```

**Recovery:**
The system saves drafts at multiple stages:
- `FirstDraft`: After hybrid generation [hooks/useBookGenerator.ts:922-926]()
- `LightPolish`: After editing pass [hooks/useBookGenerator.ts:1003-1006]()
- `ConsistencyCheck`: After validation [hooks/useBookGenerator.ts:1041-1044]()

You can resume from the last saved stage.

**Manual Recovery:**
```javascript
// Check saved state in browser console
const savedState = JSON.parse(localStorage.getItem('novelGeneratorState'));
console.log('Generated chapters:', savedState.generatedChapters);
console.log('Last chapter stage:', savedState.generatedChapters[savedState.generatedChapters.length - 1].generationStage);
```

Sources: [hooks/useBookGenerator.ts:889-1120]()

---

### State Persistence Issues

#### Issue: Generation State Lost After Browser Refresh

**Symptoms:**
- Progress resets after refreshing page
- "Resume Generation" button doesn't appear
- localStorage shows no saved state

**Root Cause:**
State save failed or localStorage was cleared. The save mechanism is at [hooks/useBookGenerator.ts:383-410]().

**Diagnostic Table:**

| Symptom | Likely Cause | Solution |
|---------|-------------|----------|
| `localStorage.getItem('novelGeneratorState')` returns `null` | Never saved or manually cleared | Cannot recover, start new generation |
| State exists but old timestamp | Auto-save failed during generation | Check last saved stage, may need to regenerate some chapters |
| State exists but invalid JSON | Corruption during save | Clear localStorage, start fresh |
| State exists but `currentStep === 'Idle'` | Generation completed or reset | Check for `finalBookContent` in state |

**State Save Points:**

The system saves state at these critical points:

```mermaid
flowchart LR
    subgraph "State Save Checkpoints"
        S1["After Outline"] --> S2["After Character<br/>Extraction"]
        S2 --> S3["After Chapter<br/>Plan"]
        S3 --> S4["After Each<br/>Chapter Draft"]
        S4 --> S5["After Light<br/>Polish"]
        S5 --> S6["After Consistency<br/>Check"]
        S6 --> S7["After Final<br/>Edit Pass"]
        S7 --> S8["After Professional<br/>Polish"]
        S8 --> S9["After Book<br/>Compilation"]
    end
    
    S1 -.->|"_saveStateToLocalStorage()"| LS[("localStorage<br/>'novelGeneratorState'")]
    S2 -.-> LS
    S3 -.-> LS
    S4 -.-> LS
    S5 -.-> LS
    S6 -.-> LS
    S7 -.-> LS
    S8 -.-> LS
    S9 -.-> LS
```

**Recovery Commands:**

```javascript
// View saved state
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
console.table({
    'Story Premise': state.storyPremise,
    'Chapters': state.numChapters,
    'Current Step': state.currentStep,
    'Chapters Generated': state.generatedChapters?.length || 0,
    'Saved At': new Date(state.savedAt).toLocaleString()
});

// Force state recovery (if app doesn't auto-detect)
// Refresh the page after running this
localStorage.setItem('novelGeneratorState', JSON.stringify({
    ...state,
    currentStep: 'generatingChapters' // or appropriate step
}));
```

**State Structure Reference:**

Key state fields saved to localStorage [hooks/useBookGenerator.ts:384-402]():
- `storyPremise`: User's story idea
- `numChapters`: Target chapter count
- `currentStep`: Current `GenerationStep` enum value
- `parsedChapterPlans`: Array of `ParsedChapterPlan` objects
- `generatedChapters`: Array of `ChapterData` with content and metadata
- `characters`: Character state dictionary (also in `charactersRef.current`)
- `timeline`, `emotionalArc`, `transitions`: Story continuity data

Sources: [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:474-514]()

---

#### Issue: Resume Generation Fails

**Symptoms:**
- "Resume Generation" button appears but doesn't work
- Clicking resume shows error immediately
- State seems valid but generation won't continue

**Root Cause:**
Inconsistent state between localStorage and React component state. Common scenarios:

1. **Mismatched Step**: `currentStep` doesn't align with actual progress
2. **Missing Data**: Required data (outline, plans) missing despite step indicating they should exist
3. **Corrupted Chapter Data**: Generated chapters array has invalid entries

**Diagnostic Process:**

```mermaid
flowchart TD
    Start["Resume Button Clicked"] --> LoadState["Load State from<br/>localStorage"]
    LoadState --> CheckOutline{Has Outline?}
    CheckOutline -->|No| Error1["Error:<br/>Cannot continue<br/>without outline"]
    CheckOutline -->|Yes| CheckPlans{Has Chapter<br/>Plans?}
    
    CheckPlans -->|No| Error2["Error:<br/>Cannot generate<br/>chapters without plans"]
    CheckPlans -->|Yes| CheckChapters{"Generated Chapters<br/>< Total Chapters?"}
    
    CheckChapters -->|No| CheckFinal{Has Final<br/>Content?}
    CheckChapters -->|Yes| ResumeGen["Resume Chapter<br/>Generation"]
    
    CheckFinal -->|Yes| ShowBook["Show Final Book"]
    CheckFinal -->|No| ResumeFinalize["Resume Final<br/>Processing"]
```

**Solution:**

1. **Check State Validity:**
```javascript
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));

// Validate outline exists
if (!state.currentStoryOutline && state.currentStep !== 'idle') {
    console.error('Missing outline - state corrupted');
}

// Validate plans
if (state.currentStep === 'generatingChapters' && (!state.parsedChapterPlans || state.parsedChapterPlans.length === 0)) {
    console.error('Missing chapter plans - state corrupted');
}

// Validate chapter count
if (state.generatedChapters && state.generatedChapters.length > state.numChapters) {
    console.error('Chapter count mismatch');
}
```

2. **Manual State Repair:**
If state is salvageable, you can manually fix it:

```javascript
// Example: Reset to outline approval if plans are missing
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
state.currentStep = 'waitingForOutlineApproval';
state.parsedChapterPlans = [];
state.generatedChapters = [];
localStorage.setItem('novelGeneratorState', JSON.stringify(state));
// Refresh page
```

3. **Nuclear Option - Partial Reset:**
If only some chapters are corrupted, you can salvage completed ones:

```javascript
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
// Keep only complete chapters
state.generatedChapters = state.generatedChapters.filter(ch => 
    ch.content && ch.content.length > 1000
);
// Resume from this point
state.currentStep = 'generatingChapters';
localStorage.setItem('novelGeneratorState', JSON.stringify(state));
```

**Implementation Reference:**

Resume logic is handled at [hooks/useBookGenerator.ts:559-623](). The system checks:
- Outline exists [hooks/useBookGenerator.ts:569]()
- Character extraction needed [hooks/useBookGenerator.ts:574-622]()
- Chapter plans exist [hooks/useBookGenerator.ts:624-731]()
- Resume from correct chapter [hooks/useBookGenerator.ts:734]()

Sources: [hooks/useBookGenerator.ts:559-731]()

---

### Content Safety and Filtering

#### Issue: "Content was blocked due to safety filters"

**Symptoms:**
- Error message: "Content was blocked due to safety filters or copyright concerns"
- Generation stops mid-chapter
- No content returned from API

**Root Cause:**
Google Gemini's safety filters blocked the generated content. This happens when:
- Content contains violence, adult themes, or harmful content
- Content resembles copyrighted material (RECITATION error)
- Prompt triggers safety classifiers

Detection occurs at [services/geminiService.ts:29-31]().

**Solutions:**

| Strategy | Implementation | When to Use |
|----------|---------------|-------------|
| **Adjust Story Premise** | Modify premise to be less explicit | First attempt |
| **Change Genre/Tone** | Use lighter tone in `storySettings` | Recurring blocks |
| **Modify Style Guidelines** | Adjust forbidden words, writing rules | Specific content triggers |
| **Use Euphemisms** | Indirect language in outline | Sensitive topics |

**Prevention:**

The system includes content guidelines in [utils/styleConfig.ts](). Review and adjust:
- `FORBIDDEN_WORDS`: Words to avoid
- Core writing rules: Violence, mature content handling
- Tone configurations: Adjust intensity

**Recovery:**

When blocked:
1. Check which chapter/phase blocked (visible in console)
2. Review the chapter plan for that chapter
3. Regenerate outline with adjusted premise
4. If in mid-generation, reset and restart with changes

**Technical Note:**

Safety blocks are categorized as permanent errors and don't retry [services/geminiService.ts:29-31](). This prevents wasting API calls on content that will consistently fail.

Sources: [services/geminiService.ts:17-41]()

---

### Network and Timeout Issues

#### Issue: "Request timed out"

**Symptoms:**
- Error: "Request timed out. The generation may be too complex."
- Long wait before error appears
- Subsequent retry attempts

**Root Cause:**
Request exceeded Gemini API timeout limits. Common causes:
- Chapter plan too complex (35+ planning fields)
- Very long context (previous chapter + summaries)
- API server under load

Detected at [services/geminiService.ts:32-33]().

**Solutions:**

1. **Automatic Retry**: System retries with exponential backoff
2. **Schema Simplification**: Falls back to optimized schema if expanded schema times out
3. **Context Reduction**: System limits previous chapter context to 3000 chars [hooks/useBookGenerator.ts:840]()

**Timeout Handling Flow:**

```mermaid
flowchart TD
    Request["API Request"] --> Wait["Wait for Response"]
    Wait --> Timeout{Timeout?}
    Timeout -->|Yes| Log["Log: DEADLINE_EXCEEDED"]
    Log --> Retry["Retry with<br/>Exponential Backoff"]
    Retry --> Request
    Timeout -->|No| Success["Response Received"]
```

**Configuration:**

The system uses different retry counts for complex operations:
- Standard requests: 5 retries [services/geminiService.ts:48]()
- Schema-based requests: 7 retries [services/geminiService.ts:112]()
- Base delay: 2-3 seconds, increases exponentially

**Manual Intervention:**

If timeouts persist:
1. Reduce chapter count (fewer chapters = simpler plans)
2. Simplify outline (less complex plot = faster generation)
3. Check network connection
4. Wait and retry during off-peak hours

Sources: [services/geminiService.ts:32-33](), [services/geminiService.ts:46-96](), [hooks/useBookGenerator.ts:836-842]()

---

## System Health Monitoring

### Resilience Tracking

The system includes built-in resilience monitoring via `apiResilienceManager` [services/geminiService.ts:5]().

**Tracked Metrics:**

```mermaid
flowchart LR
    subgraph "API Resilience Manager"
        Track["withResilienceTracking()"] --> Metrics["Metrics Collection"]
        Metrics --> Success["Success Count"]
        Metrics --> Failure["Failure Count"]
        Metrics --> Retry["Retry Count"]
        Metrics --> AvgTime["Average Response Time"]
    end
    
    Success --> Report["Resilience Report"]
    Failure --> Report
    Retry --> Report
    AvgTime --> Report
```

**Accessing Metrics:**

```javascript
// In browser console
import { apiResilienceManager } from './utils/apiResilienceUtils';

// View current stats
const stats = apiResilienceManager.getStats();
console.table(stats);

// Expected output:
// {
//   totalRequests: 150,
//   successfulRequests: 145,
//   failedRequests: 5,
//   retryCount: 12,
//   averageResponseTime: 2340
// }
```

**Interpreting Results:**

| Metric | Healthy Range | Action if Outside Range |
|--------|--------------|------------------------|
| Success Rate | > 95% | Check API key, quota |
| Retry Count | < 10% of total | API may be unstable |
| Avg Response Time | < 5000ms | Possible network issues |
| Failed Requests | < 5% | Check error logs for pattern |

Sources: [services/geminiService.ts:5](), [services/geminiService.ts:115-147]()

---

### Queue Status Monitoring

For high-load scenarios, the request queue provides status information.

**Queue System Architecture:**

```mermaid
flowchart TB
    subgraph "APIRequestQueue"
        Enqueue["enqueue()"] --> Priority{"Priority<br/>Sorting"}
        Priority -->|High| QueueHigh["High Priority<br/>Queue Position"]
        Priority -->|Medium| QueueMed["Medium Priority<br/>Queue Position"]
        Priority -->|Low| QueueLow["Low Priority<br/>Queue Position"]
        
        QueueHigh --> Process["processQueue()"]
        QueueMed --> Process
        QueueLow --> Process
        
        Process --> RateLimit["Rate Limit<br/>Delay"]
        RateLimit --> Execute["Execute Request"]
        Execute --> Process
    end
```

**Checking Queue Status:**

```javascript
import { getQueueStatus } from './services/geminiService';

const status = getQueueStatus();
console.log(`Queue size: ${status.size}`);
console.log(`Processing: ${status.processing}`);

// If queue is backing up (size > 10), API may be slow
if (status.size > 10) {
    console.warn('API request queue is backing up - expect delays');
}
```

**Queue Behavior:**

Defined at [services/geminiService.ts:198-293]():
- Priority ordering: high > medium > low
- Rate limiting: 1000ms base delay between requests
- Adaptive delays: Increases to 10s max if needed [services/geminiService.ts:284-292]()

Sources: [services/geminiService.ts:198-324]()

---

## Debugging Techniques

### Enabling Verbose Logging

The system logs extensively to console. Key log prefixes:

| Prefix | Component | Example |
|--------|-----------|---------|
| `🚀` | Generation start | `Starting hybrid generation for Chapter 1` |
| `✅` | Success | `Received response from Gemini API` |
| `❌` | Error | `Failed after 5 attempts` |
| `🔄` | Retry | `Attempt 2/5 failed` |
| `⏳` | Wait | `Waiting 5s before retry` |
| `💾` | State save | `State saved to localStorage` |
| `🎨` | Polish/Edit | `Starting light polish for Chapter 1` |
| `📋` | Queue | `Queued API request (high priority)` |

**Filtering Logs:**

```javascript
// In browser console, filter by operation type
// View only API calls
console.log = (function(originalLog) {
    return function(...args) {
        if (args[0] && (args[0].includes('API') || args[0].includes('Gemini'))) {
            originalLog.apply(console, args);
        }
    };
})(console.log);
```

### Agent Activity Logs

The `AgentActivityLog` component displays real-time agent decisions [App.tsx:225-227]().

**Agent Log Structure:**

```typescript
interface AgentLogEntry {
    timestamp: number;
    phase: string;          // e.g., "editing", "polish", "final_pass"
    agent: string;          // Agent name
    decision: string;       // Decision made
    confidence: number;     // 0-100
    changes: string[];      // Changes applied
}
```

**Accessing Logs:**

Logs are stored in React state and visible in UI. To access programmatically:

```javascript
// In component using useBookGenerator
const { agentLogs } = useBookGenerator();

// Filter by phase
const editingLogs = agentLogs.filter(log => log.phase === 'editing');

// Find low-confidence decisions
const uncertainDecisions = agentLogs.filter(log => log.confidence < 60);
```

### State Inspection

**Complete State Dump:**

```javascript
// Get all state including refs
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));

// Pretty print structure
console.log('=== GENERATION STATE ===');
console.log('Premise:', state.storyPremise);
console.log('Progress:', state.currentStep);
console.log('Chapters Generated:', state.generatedChapters?.length || 0);
console.log('\n=== CHARACTERS ===');
console.table(state.characters);
console.log('\n=== CHAPTER SUMMARIES ===');
console.table(state.chapterSummaries);
console.log('\n=== TIMELINE ===');
console.table(state.timeline);
console.log('\n=== EMOTIONAL ARC ===');
console.table(state.emotionalArc);
```

**Chapter Generation Stages:**

```mermaid
flowchart LR
    NS["NotStarted"] --> FD["FirstDraft"]
    FD --> LP["LightPolish"]
    LP --> CC["ConsistencyCheck"]
    CC --> C["Complete"]
    
    FD -.->|"Save Point"| LS1[("localStorage")]
    LP -.->|"Save Point"| LS2[("localStorage")]
    CC -.->|"Save Point"| LS3[("localStorage")]
    C -.->|"Save Point"| LS4[("localStorage")]
```

Each stage is defined in the `ChapterGenerationStage` enum and saved to [hooks/useBookGenerator.ts:413-453]().

Sources: [App.tsx:225-227](), [hooks/useBookGenerator.ts:413-453]()

---

## Recovery Procedures

### Complete State Recovery

**Scenario**: Browser crashed mid-generation, need to recover everything.

**Procedure:**

```javascript
// 1. Check if state exists
const hasState = localStorage.getItem('novelGeneratorState') !== null;
console.log('State exists:', hasState);

if (hasState) {
    // 2. Load and validate state
    const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
    
    // 3. Validate critical fields
    const isValid = 
        state.storyPremise &&
        state.numChapters &&
        state.currentStep &&
        state.currentStoryOutline;
    
    console.log('State valid:', isValid);
    
    // 4. Check what's recoverable
    console.log('Recovery points:');
    console.log('- Outline:', !!state.currentStoryOutline);
    console.log('- Plans:', state.parsedChapterPlans?.length || 0);
    console.log('- Chapters:', state.generatedChapters?.length || 0);
    console.log('- Final book:', !!state.finalBookContent);
    
    // 5. Determine resume point
    if (state.finalBookContent) {
        console.log('✅ Book is complete! Just reload the page.');
    } else if (state.generatedChapters?.length > 0) {
        console.log(`✅ Can resume from chapter ${state.generatedChapters.length + 1}`);
    } else if (state.parsedChapterPlans?.length > 0) {
        console.log('✅ Can resume chapter generation');
    } else if (state.currentStoryOutline) {
        console.log('✅ Can resume from chapter planning');
    } else {
        console.log('❌ Minimal recovery - will need to regenerate outline');
    }
}
```

### Partial Generation Recovery

**Scenario**: Want to salvage completed chapters and restart from a specific point.

**Procedure:**

1. **Export Completed Chapters:**

```javascript
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));

// Get all complete chapters
const completeChapters = state.generatedChapters.filter(ch => 
    ch.generationStage === 'complete' && ch.content && ch.content.length > 1000
);

// Export as markdown
const partialBook = completeChapters.map((ch, idx) => 
    `## Chapter ${idx + 1}: ${ch.title}\n\n${ch.content}`
).join('\n\n---\n\n');

// Download
const blob = new Blob([partialBook], { type: 'text/markdown' });
const url = URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'partial-book.md';
a.click();
```

2. **Reset to Specific Chapter:**

```javascript
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));

// Keep chapters 1-5, regenerate rest
state.generatedChapters = state.generatedChapters.slice(0, 5);
state.currentStep = 'generatingChapters';

// Update chapter summaries
const newSummaries = {};
for (let i = 1; i <= 5; i++) {
    if (state.chapterSummaries[i]) {
        newSummaries[i] = state.chapterSummaries[i];
    }
}
state.chapterSummaries = newSummaries;

// Save and reload
localStorage.setItem('novelGeneratorState', JSON.stringify(state));
location.reload();
```

### Emergency Reset

**Scenario**: State corrupted beyond repair, need fresh start.

**Procedure:**

```javascript
// 1. Backup current state (just in case)
const backup = localStorage.getItem('novelGeneratorState');
console.log('Backup created. To restore: localStorage.setItem("novelGeneratorState", backup)');

// 2. Clear all state
localStorage.removeItem('novelGeneratorState');

// 3. Clear React state (if app is running)
// Click "Try Again" button or refresh page

// 4. Verify clean state
console.log('State cleared:', localStorage.getItem('novelGeneratorState') === null);
```

**Implementation Reference:**

Reset functionality is at [hooks/useBookGenerator.ts:517-544](), accessible via the `resetGenerator()` callback used in [App.tsx:69-71]().

Sources: [hooks/useBookGenerator.ts:517-544](), [App.tsx:69-71]()

---

## Error Reference Table

| Error Message | Component | Severity | Auto-Retry | Action |
|---------------|-----------|----------|------------|--------|
| API key not valid | `geminiService` | Critical | No | Update API key |
| Quota exceeded | `geminiService` | Critical | No | Wait or upgrade |
| Service overloaded | `geminiService` | Transient | Yes (5x) | Wait for retry |
| Rate limit exceeded | `geminiService` | Transient | Yes (5x) | Wait for retry |
| Content blocked | `geminiService` | Permanent | No | Adjust premise |
| Request timeout | `geminiService` | Transient | Yes (7x) | Simplify or wait |
| Invalid schema | `geminiService` | Permanent | No | Bug - report |
| Missing outline | `useBookGenerator` | Critical | No | Regenerate |
| Incomplete chapter plan | `useBookGenerator` | Transient | Yes (3x) | Reduce chapters |
| Chapter generation failed | `useBookGenerator` | Critical | No | Check logs, resume |
| State parse error | `useBookGenerator` | Critical | No | Reset state |
| Consistency check failed | `useBookGenerator` | Warning | No | Continues anyway |

Sources: [services/geminiService.ts:17-196](), [hooks/useBookGenerator.ts:546-1243]()

---

## Performance Troubleshooting

### Slow Generation

**Symptoms:**
- Chapter generation takes > 10 minutes per chapter
- Frequent pauses between operations
- High retry counts

**Diagnostic Steps:**

1. **Check API Response Times:**
```javascript
// Monitor in console - look for "Received response" logs
// Healthy: < 5 seconds per request
// Slow: > 10 seconds per request
// Critical: > 30 seconds per request
```

2. **Check Retry Frequency:**
```javascript
// Count retry messages in console
// Healthy: < 10% of requests retry
// Problem: > 30% of requests retry
```

3. **Check Network:**
```javascript
// In browser DevTools > Network tab
// Filter by "generativelanguage.googleapis.com"
// Check timing breakdown
```

**Solutions:**

| Issue | Solution | Impact |
|-------|----------|--------|
| High API latency | Use off-peak hours | Moderate |
| Frequent retries | Check internet connection | High |
| Large context | System auto-limits to 3000 chars | Low |
| Complex schema | System auto-falls back | Low |

### Memory Issues

**Symptoms:**
- Browser tab becomes unresponsive
- Page reloads unexpectedly
- "Out of memory" errors

**Root Causes:**

1. **Large localStorage**: State can grow to several MB
2. **Many chapters**: 20+ chapters = large React state
3. **Agent logs**: Hundreds of log entries

**Solutions:**

```javascript
// Check state size
const stateSize = new Blob([localStorage.getItem('novelGeneratorState')]).size;
console.log('State size:', (stateSize / 1024 / 1024).toFixed(2), 'MB');

// If > 5MB, consider:
// 1. Reduce chapter count for next generation
// 2. Clear old generations
// 3. Export and reset

// Clear agent logs
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
// Agent logs aren't persisted, so refresh page to clear them
```

**Prevention:**
- Keep chapter count reasonable (3-15 chapters)
- Export completed books and reset
- Clear localStorage periodically

Sources: [hooks/useBookGenerator.ts:383-410]()

---

## Getting Help

### Information to Gather Before Reporting Issues

1. **Browser Console Logs**: Copy last 50-100 lines
2. **State Dump**: Run state inspection commands above
3. **Error Messages**: Full text of error messages
4. **Steps to Reproduce**: Exact steps that led to error
5. **Environment**: Browser, OS, API tier (free/paid)
6. **Generation Settings**: Chapter count, genre, premise

### Known Limitations

- **Maximum Context**: Previous chapter limited to 3000 characters [hooks/useBookGenerator.ts:840]()
- **Chapter Plan Retries**: Maximum 3 attempts [hooks/useBookGenerator.ts:641]()
- **API Retries**: Maximum 5-7 attempts depending on request type [services/geminiService.ts:48,112]()
- **localStorage Size**: Browser-dependent, typically 5-10MB limit

### Common Workarounds

| Limitation | Workaround |
|------------|------------|
| API quota exceeded | Split generation into multiple sessions |
| Browser memory issues | Generate fewer chapters at once |
| Slow generation | Use during off-peak hours |
| Content blocking | Adjust tone to "lighthearted" or "humorous" |
| State corruption | Export chapters incrementally, reset often |

Sources: [services/geminiService.ts:46-148](), [hooks/useBookGenerator.ts:640-731]()

---

