<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 6 Quality and Refinement · fetched 2026-11-12 -->

# Quality and Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- utils/editingAgent.ts
- utils/finalEditingPass.ts
- utils/professionalPolishAgent.ts

</details>



## Purpose and Scope

This page documents the quality and refinement system that transforms draft chapter content into publication-ready prose. The system applies three sequential passes: intelligent chapter-level editing, cross-chapter consistency validation, and professional polish. Each pass addresses specific quality concerns through structured AI-based analysis and refinement.

For information about the initial chapter generation process, see [Content Generation](#5). For configuration of writing style rules, see [Style Configuration](#5.3).

---

## Overview

The quality and refinement system operates after all chapter drafts are generated. It applies three distinct passes, each with specialized focus:

| Pass | Module | Primary Focus | Execution Context |
|------|--------|---------------|-------------------|
| Chapter Editing | `editingAgent` | Individual chapter quality, plan adherence | Per-chapter with iterative refinement |
| Final Editing | `finalEditingPass` | Cross-chapter continuity, forbidden words | Full book context with chapter sequencing |
| Professional Polish | `professionalPolishAgent` | Rhythm, subtext, emotional depth | Full book pass with publication standards |

Sources: [utils/editingAgent.ts:1-427](), [utils/finalEditingPass.ts:1-219](), [utils/professionalPolishAgent.ts:1-211]()

---

## Three-Pass Refinement Architecture

### Refinement Pipeline Flow

```mermaid
flowchart TD
    Input["Draft Chapters<br/>(from chapter generation)"]
    
    subgraph "Pass 1: Chapter Editing"
        EA1["editingAgent.agentEditChapter()"]
        EA2["analyzeAndDecide()"]
        EA3["executeStrategy()"]
        EA4["evaluateResult()"]
        EA2 --> EA3
        EA3 --> EA4
        EA4 -->|"quality < 70"| EA2
        EA4 -->|"quality >= 70 or max iterations"| EA5["Refined Chapter"]
    end
    
    subgraph "Pass 2: Final Editing"
        FE1["finalEditingPass.performFinalEditingPass()"]
        FE2["generateFinalCritique()"]
        FE3["agentEditChapter()<br/>(with cross-chapter context)"]
        FE1 --> FE2
        FE2 --> FE3
        FE3 --> FE4["Continuity-Validated Chapters"]
    end
    
    subgraph "Pass 3: Professional Polish"
        PP1["professionalPolishAgent.applyProfessionalPolish()"]
        PP2["polishChapterProfessionally()"]
        PP1 --> PP2
        PP2 --> PP3["Publication-Ready Chapters"]
    end
    
    Input --> EA1
    EA1 --> EA2
    EA5 --> FE1
    FE4 --> PP1
    PP3 --> Output["Final Book Content"]
    
    style EA1 fill:#f9f9f9
    style FE1 fill:#f9f9f9
    style PP1 fill:#f9f9f9
```

**Refinement Pipeline Execution Flow**

This diagram shows the sequential execution of the three refinement passes. The editing agent operates with iterative refinement until quality thresholds are met. The final editing pass applies cross-chapter context. The professional polish pass focuses on stylistic refinement.

Sources: [utils/editingAgent.ts:342-427](), [utils/finalEditingPass.ts:20-90](), [utils/professionalPolishAgent.ts:18-95]()

---

## Pass 1: Intelligent Chapter Editing

### Agent Architecture

The `editingAgent` implements a three-step agent workflow for each chapter:

1. **Analysis and Decision** - Evaluates chapter content and critique notes to determine editing strategy
2. **Strategy Execution** - Applies the chosen editing approach
3. **Result Evaluation** - Scores quality and determines if iteration is needed

```mermaid
stateDiagram-v2
    [*] --> Analyze
    
    state "analyzeAndDecide()" as Analyze {
        [*] --> ParseCritique
        ParseCritique --> DetermineStrategy
        DetermineStrategy --> AssessConfidence
        AssessConfidence --> [*]
    }
    
    state "executeStrategy()" as Execute {
        [*] --> StrategyRouter
        StrategyRouter --> Skip: "strategy='skip'"
        StrategyRouter --> TargetedEdit: "strategy='targeted-edit'"
        StrategyRouter --> Regenerate: "strategy='regenerate'"
        StrategyRouter --> Polish: "strategy='polish'"
        Skip --> [*]
        TargetedEdit --> [*]
        Regenerate --> [*]
        Polish --> [*]
    }
    
    state "evaluateResult()" as Evaluate {
        [*] --> CompareContent
        CompareContent --> ScoreQuality
        ScoreQuality --> CheckPlanElements
        CheckPlanElements --> [*]
    }
    
    Analyze --> Execute: "AgentDecision"
    Execute --> Evaluate: "refined content"
    Evaluate --> Analyze: "if quality < 70 and iteration < 2"
    Evaluate --> [*]: "if quality >= 70 or max iterations"
```

**Agent Workflow State Machine**

The editing agent cycles through analysis, execution, and evaluation up to 2 iterations per chapter. Quality scores below 70 trigger additional refinement attempts.

Sources: [utils/editingAgent.ts:69-111](), [utils/editingAgent.ts:162-205](), [utils/editingAgent.ts:289-337]()

### Strategy Types

The agent selects from four editing strategies based on critique analysis:

| Strategy | Code Symbol | Trigger Conditions | Temperature | Expected Change |
|----------|-------------|-------------------|-------------|-----------------|
| Skip | `'skip'` | No issues identified, chapter marked strong | N/A | 0% |
| Targeted Edit | `'targeted-edit'` | Language-level issues (metaphors, adjectives) | 0.5 | 10-20% |
| Polish | `'polish'` | Minor improvements needed | 0.4 | 5-10% |
| Regenerate | `'regenerate'` | Structural issues, plan non-adherence | 0.7 | 40-60% |

The strategy selection logic is implemented in [utils/editingAgent.ts:69-111]() for AI-based decisions and [utils/editingAgent.ts:117-157]() for heuristic fallback.

Sources: [utils/editingAgent.ts:20-26](), [utils/editingAgent.ts:162-205]()

### Data Structures

**EditingContext Interface**

The `EditingContext` interface encapsulates all information needed for editing decisions:

```typescript
// Defined in utils/editingAgent.ts:11-18
interface EditingContext {
  chapterContent: string;           // Current chapter text
  chapterPlan: ParsedChapterPlan;   // Structured plan data
  chapterPlanText: string;          // Human-readable plan
  critiqueNotes: string;            // Issues identified
  chapterNumber: number;            // Chapter index
  onLog?: (entry: AgentLogEntry) => void;  // Logging callback
}
```

**AgentDecision Interface**

The `AgentDecision` interface structures the agent's strategic choice:

```typescript
// Defined in utils/editingAgent.ts:20-26
interface AgentDecision {
  strategy: 'targeted-edit' | 'regenerate' | 'polish' | 'skip';
  reasoning: string;           // Explanation of choice
  priority: 'high' | 'medium' | 'low';
  estimatedChanges: string;    // Expected modification scope
  confidence: number;          // 0-100 confidence score
}
```

Confidence scores below 60 trigger warnings and may influence iteration strategy.

Sources: [utils/editingAgent.ts:11-26]()

### Iterative Refinement Loop

The main agent workflow [utils/editingAgent.ts:342-427]() implements iterative refinement:

```mermaid
graph TD
    Start["agentEditChapter()"]
    Init["iteration = 1<br/>currentContent = original"]
    
    Loop{{"iteration <= MAX_ITERATIONS (2)"}}
    Analyze["analyzeAndDecide(currentContent)"]
    CheckSkip{"decision.strategy<br/>== 'skip'?"}
    Execute["executeStrategy(decision)"]
    Evaluate["evaluateResult(original, refined)"]
    
    CheckQuality{"qualityScore >= 70?"}
    CheckMaxIter{"iteration >= 2?"}
    UpdateCritique["Append iteration notes to critiqueNotes"]
    Increment["iteration++<br/>currentContent = refined"]
    
    Done["Return EditingResult"]
    
    Start --> Init
    Init --> Loop
    Loop -->|"Yes"| Analyze
    Analyze --> CheckSkip
    CheckSkip -->|"Yes"| Done
    CheckSkip -->|"No"| Execute
    Execute --> Evaluate
    Evaluate --> CheckQuality
    CheckQuality -->|"Yes"| Done
    CheckQuality -->|"No"| CheckMaxIter
    CheckMaxIter -->|"Yes"| Done
    CheckMaxIter -->|"No"| UpdateCritique
    UpdateCritique --> Increment
    Increment --> Loop
    Loop -->|"No"| Done
```

**Iterative Refinement Control Flow**

The editing agent performs up to 2 iterations per chapter. It exits early if the strategy is 'skip' or quality score reaches 70+. Between iterations, it updates critique notes to inform the next attempt.

Sources: [utils/editingAgent.ts:342-427]()

### Logging and Observability

The agent emits structured log entries via the `onLog` callback [utils/editingAgent.ts:39-64](). Log types include:

- `decision` - Strategy selection and reasoning
- `execution` - Strategy execution progress
- `evaluation` - Quality scores and assessment
- `iteration` - Iteration boundaries and decisions
- `warning` - Low confidence or issues
- `success` - Completion events
- `diff` - Text changes with before/after content

Log entries include timestamps, chapter numbers, and structured details for UI rendering and debugging.

Sources: [utils/editingAgent.ts:39-64](), [utils/editingAgent.ts:210-227]()

---

## Pass 2: Cross-Chapter Final Editing

### Purpose and Context

The `finalEditingPass` module [utils/finalEditingPass.ts:1-219]() performs a second editing pass with full book context. This pass addresses issues that require knowledge of adjacent chapters:

- Continuity between chapters
- Character state consistency
- Plot thread tracking
- Forbidden word enforcement
- Overall pacing and flow

Unlike the first pass which operates on isolated chapters, this pass provides previous and next chapter context to the critique generator.

Sources: [utils/finalEditingPass.ts:1-25]()

### Cross-Chapter Context Building

```mermaid
flowchart LR
    subgraph "Chapter N-1"
        Prev["Previous Chapter<br/>(last 1000 chars)"]
    end
    
    subgraph "Chapter N (Current)"
        Current["Current Chapter<br/>(full content)"]
        Plan["ParsedChapterPlan"]
    end
    
    subgraph "Chapter N+1"
        Next["Next Chapter<br/>(first 1000 chars)"]
    end
    
    subgraph "Critique Generation"
        Prev --> Critique["generateFinalCritique()"]
        Current --> Critique
        Plan --> Critique
        Next --> Critique
        Critique --> Notes["Critique Notes"]
    end
    
    subgraph "Agent Editing"
        Notes --> Agent["agentEditChapter()"]
        Current --> Agent
        Plan --> Agent
        Agent --> Refined["Refined Chapter"]
    end
```

**Cross-Chapter Context Flow**

The final editing pass provides trailing context from the previous chapter and leading context from the next chapter to ensure smooth transitions and continuity.

Sources: [utils/finalEditingPass.ts:44-54](), [utils/finalEditingPass.ts:96-111]()

### Final Critique Focus Areas

The `generateFinalCritique()` function [utils/finalEditingPass.ts:96-182]() applies seven focus areas:

| Priority | Focus Area | Description |
|----------|-----------|-------------|
| 0 | Forbidden Words | Absolute ban on "obsidian", "thorn", "thorne" and derivatives |
| 1 | Continuity Issues | Flow from previous chapter, character state consistency |
| 2 | Overwriting | Stacked metaphors, excessive adjectives, purple prose |
| 3 | Show vs Tell | Emotion showing vs telling, sensory presentation |
| 4 | Plan Adherence | Moral dilemma presence, character complexity, consequences |
| 5 | Pacing | Slow spots, info dumps, momentum maintenance |
| 6 | Dialogue | Natural speech, distinct voices, exposition removal |
| 7 | Chapter Ending | Forward momentum, hook for next chapter |

Priority 0 (forbidden words) is marked as "ABSOLUTE PRIORITY" and "CRITICAL" in the prompt [utils/finalEditingPass.ts:125-130]().

Sources: [utils/finalEditingPass.ts:123-171]()

### Execution Loop

The `performFinalEditingPass()` function [utils/finalEditingPass.ts:20-90]() processes chapters sequentially:

```mermaid
sequenceDiagram
    participant Caller
    participant FEP as "performFinalEditingPass()"
    participant GFC as "generateFinalCritique()"
    participant EA as "agentEditChapter()"
    participant GS as "geminiService"
    
    Caller->>FEP: chapters, plans, callbacks
    
    loop For each chapter
        FEP->>FEP: Build chapter context
        FEP->>GFC: content, plan, prev/next chapters
        GFC->>GS: Generate critique prompt
        GS-->>GFC: Critique notes
        GFC-->>FEP: Critique string
        
        FEP->>FEP: Build EditingContext
        FEP->>EA: context, generateText
        
        EA->>EA: Agent workflow (analyze, execute, evaluate)
        EA-->>FEP: EditingResult
        
        FEP->>FEP: Update chapter with refined content
        FEP->>Caller: onProgress(current, total)
    end
    
    FEP-->>Caller: FinalPassResult
```

**Final Editing Pass Execution Sequence**

Each chapter receives a fresh critique generated with adjacent chapter context, then undergoes agent-based editing. Progress callbacks enable UI updates.

Sources: [utils/finalEditingPass.ts:20-90]()

---

## Pass 3: Professional Polish

### Polish Focus Areas

The `professionalPolishAgent` [utils/professionalPolishAgent.ts:1-211]() applies seven professional polish techniques:

```mermaid
graph TD
    Input["Chapter Content"]
    
    subgraph "Polish Dimensions"
        P1["1. Pace and Rhythm<br/>- Break long paragraphs<br/>- Vary sentence length<br/>- Short paragraphs for tension"]
        P2["2. Dialogue with Subtext<br/>- Eliminate direct explanations<br/>- Add pauses, gestures<br/>- Non-verbal cues"]
        P3["3. Motivation and Doubt<br/>- Internal struggle<br/>- Pre-decision reflection<br/>- Cost visibility"]
        P4["4. Anti-Repetition<br/>- Remove adjacent duplicates<br/>- Vary metaphors<br/>- Synonym rotation"]
        P5["5. Emotional Anchors<br/>- Human moments<br/>- Sensory details<br/>- Concrete images"]
        P6["6. Layers of Perception<br/>- Character interpretation<br/>- Self-deception<br/>- Subjective viewpoint"]
        P7["7. Final Polish<br/>- Rich vocabulary<br/>- Cliché removal<br/>- Smooth transitions"]
    end
    
    Input --> P1
    Input --> P2
    Input --> P3
    Input --> P4
    Input --> P5
    Input --> P6
    Input --> P7
    
    P1 --> Merge["Integrated Polish"]
    P2 --> Merge
    P3 --> Merge
    P4 --> Merge
    P5 --> Merge
    P6 --> Merge
    P7 --> Merge
    
    Merge --> Validate["Length Validation<br/>(0.6x - 1.4x)"]
    Validate --> Output["Polished Chapter"]
```

**Professional Polish Dimensions**

The polish pass applies seven distinct refinement dimensions simultaneously. Each dimension addresses specific aspects of professional prose quality.

Sources: [utils/professionalPolishAgent.ts:106-183]()

### Critical Enforcement Rules

The professional polish prompt [utils/professionalPolishAgent.ts:106-184]() includes critical enforcement sections:

**Forbidden Word Bans** [utils/professionalPolishAgent.ts:160-165]():
- Absolute ban on "obsidian" and derivatives
- Absolute ban on "thorn"/"thorne" and derivatives
- Specific replacement guidance provided
- Marked as "ABSOLUTE" priority

**Unfilled Slot Cleanup** [utils/professionalPolishAgent.ts:167-174]():
- Detection of bracket markers like `[SLOT_NAME]`, `[DESCRIPTION_X]`
- Mandatory removal or replacement
- Identified as generation errors from slot-based system

These rules ensure artifacts from earlier generation phases are cleaned up.

Sources: [utils/professionalPolishAgent.ts:160-174]()

### Generation Parameters

The polish pass uses distinct generation parameters [utils/professionalPolishAgent.ts:189-196]():

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Temperature | 0.7 | Higher creativity for stylistic variation |
| TopP | 0.9 | Broader token sampling for vocabulary richness |
| TopK | 40 | Moderate constraint for quality control |

This contrasts with the editing agent's more conservative parameters (temperature 0.3-0.5).

Sources: [utils/professionalPolishAgent.ts:189-196]()

### Length Validation

After polishing, the system validates output length [utils/professionalPolishAgent.ts:199-203]():

```
lengthRatio = polished.length / original.length

if lengthRatio < 0.6 or lengthRatio > 1.4:
    return original  // Reject polish
else:
    return polished
```

This prevents the AI from significantly expanding or contracting content, which would indicate prompt misinterpretation.

Sources: [utils/professionalPolishAgent.ts:199-203]()

---

## System Integration

### Integration with Generation Pipeline

```mermaid
flowchart TD
    CG["Chapter Generation<br/>(agentCoordinator)"]
    
    subgraph "Quality and Refinement Layer"
        direction TB
        
        subgraph "Individual Chapter Quality"
            EA["editingAgent<br/>agentEditChapter()"]
            EAD["Decision:<br/>skip | targeted-edit<br/>regenerate | polish"]
        end
        
        subgraph "Cross-Chapter Consistency"
            FEP["finalEditingPass<br/>performFinalEditingPass()"]
            FEC["Context:<br/>prev + current + next<br/>chapters"]
        end
        
        subgraph "Professional Standards"
            PPA["professionalPolishAgent<br/>applyProfessionalPolish()"]
            PPD["Dimensions:<br/>rhythm | subtext<br/>anchors | perception"]
        end
        
        EA --> EAD
        EAD --> FEP
        FEP --> FEC
        FEC --> PPA
        PPA --> PPD
    end
    
    CG --> EA
    PPD --> Compile["Compilation<br/>(book assembly)"]
```

**Refinement Layer Integration**

The quality and refinement layer sits between chapter generation and final compilation. It applies three sequential passes with increasing context scope.

Sources: [utils/editingAgent.ts:342-427](), [utils/finalEditingPass.ts:20-90](), [utils/professionalPolishAgent.ts:18-95]()

### Callback Architecture

All three refinement passes support optional callbacks for progress tracking and logging:

```typescript
// Progress callback signature
onProgress?: (current: number, total: number) => void

// Log callback signature
onLog?: (entry: AgentLogEntry) => void
```

The `AgentLogEntry` type [types.ts] includes:
- `timestamp: number` - Unix timestamp
- `chapterNumber: number` - Chapter being processed
- `type: string` - Log entry type (decision, execution, evaluation, etc.)
- `message: string` - Human-readable message
- `details?: any` - Structured additional data
- `beforeText?: string` - Original text for diffs
- `afterText?: string` - Modified text for diffs
- `strategy?: string` - Editing strategy applied

These callbacks enable real-time UI updates during the multi-pass refinement process.

Sources: [utils/editingAgent.ts:11-18](), [utils/finalEditingPass.ts:20-25](), [utils/professionalPolishAgent.ts:18-22]()

---

## Error Handling and Fallbacks

### Agent Decision Fallbacks

If the AI-based decision analysis fails [utils/editingAgent.ts:108-111](), the system falls back to heuristic decision logic [utils/editingAgent.ts:117-157]():

```mermaid
graph TD
    Start["analyzeAndDecide() fails"]
    
    Check1{"critiqueNotes empty<br/>or 'CHAPTER IS STRONG'?"}
    Check2{"critique contains<br/>'moral simplicity'<br/>or 'flat'<br/>or 'archetypal'?"}
    Check3{"critique contains<br/>'metaphor'<br/>or 'adjective'<br/>or 'adverb'?"}
    
    Skip["Return 'skip'<br/>confidence: 90"]
    Regen["Return 'regenerate'<br/>confidence: 75"]
    Target["Return 'targeted-edit'<br/>confidence: 70"]
    Polish["Return 'polish'<br/>confidence: 65"]
    
    Start --> Check1
    Check1 -->|"Yes"| Skip
    Check1 -->|"No"| Check2
    Check2 -->|"Yes"| Regen
    Check2 -->|"No"| Check3
    Check3 -->|"Yes"| Target
    Check3 -->|"No"| Polish
```

**Fallback Decision Logic**

The fallback system uses keyword detection in critique notes to determine appropriate strategy. Confidence scores are lower than AI-based decisions to signal uncertainty.

Sources: [utils/editingAgent.ts:117-157]()

### Strategy Execution Safeguards

Each strategy execution includes error handling [utils/editingAgent.ts:232-283]():

```typescript
try {
    const result = await generateText(prompt, systemPrompt, schema, temp, topP, topK);
    return result;
} catch (e) {
    console.warn('Strategy execution failed:', e);
    return originalContent;  // Fallback to original
}
```

If any strategy fails, the original content is preserved rather than failing the entire refinement process.

Sources: [utils/editingAgent.ts:232-283]()

### Evaluation Failures

If result evaluation fails [utils/editingAgent.ts:330-336](), the system returns default values:

```typescript
catch (e) {
    return {
        qualityScore: 75,  // Conservative default
        changesApplied: ['Edits applied']
    };
}
```

This ensures the refinement pipeline continues even if quality assessment fails.

Sources: [utils/editingAgent.ts:330-336]()

### Polish Pass Safeguards

The professional polish pass includes length validation [utils/professionalPolishAgent.ts:199-203]() and error recovery [utils/professionalPolishAgent.ts:206-209]():

```typescript
try {
    const polished = await generateGeminiText(...);
    
    // Validate length
    const lengthRatio = polished.length / content.length;
    if (lengthRatio < 0.6 || lengthRatio > 1.4) {
        console.warn('Length change too significant');
        return content;  // Reject polish
    }
    
    return polished;
} catch (e) {
    console.warn('Polish failed:', e);
    return content;  // Fallback to original
}
```

This ensures malformed polish attempts do not corrupt chapter content.

Sources: [utils/professionalPolishAgent.ts:199-209]()

---

## Performance Characteristics

### Time Complexity

Per-chapter processing times (approximate):

| Pass | Function | Iterations | AI Calls | Est. Time |
|------|----------|-----------|----------|-----------|
| Editing | `agentEditChapter()` | 1-2 | 3-6 per iteration | 30-120s |
| Final Edit | `performFinalEditingPass()` | 1 | 3-6 per chapter | 30-120s |
| Polish | `applyProfessionalPolish()` | 1 | 1 per chapter | 15-45s |

Total refinement time for a 10-chapter book: approximately 12-45 minutes, depending on quality scores and iteration triggers.

Sources: [utils/editingAgent.ts:342-427](), [utils/finalEditingPass.ts:20-90](), [utils/professionalPolishAgent.ts:18-95]()

### AI Call Patterns

```mermaid
sequenceDiagram
    participant Pipeline
    participant EA as "editingAgent"
    participant FEP as "finalEditingPass"
    participant PPA as "professionalPolishAgent"
    participant GS as "geminiService"
    
    Note over Pipeline: Per Chapter
    
    Pipeline->>EA: Chapter content + critique
    EA->>GS: Decision analysis (schema, temp=0.3)
    GS-->>EA: AgentDecision JSON
    EA->>GS: Strategy execution (temp=0.4-0.7)
    GS-->>EA: Refined content
    EA->>GS: Result evaluation (schema, temp=0.3)
    GS-->>EA: Quality score + changes
    
    alt Quality < 70 and iteration < 2
        EA->>GS: Iterate (up to 2 times)
    end
    
    EA-->>Pipeline: Edited chapter
    
    Pipeline->>FEP: All chapters + plans
    FEP->>GS: Final critique (temp=0.4)
    GS-->>FEP: Critique notes
    FEP->>EA: Re-edit with cross-chapter context
    FEP-->>Pipeline: Final edited chapters
    
    Pipeline->>PPA: All chapters
    PPA->>GS: Professional polish (temp=0.7)
    GS-->>PPA: Polished content
    PPA-->>Pipeline: Publication-ready chapters
```

**AI Service Call Pattern**

The refinement layer makes 4-13 AI calls per chapter depending on iteration triggers and pass requirements. Calls use varying temperatures based on task type (analysis vs creative refinement).

Sources: [utils/editingAgent.ts:342-427](), [utils/finalEditingPass.ts:20-90](), [utils/professionalPolishAgent.ts:100-210]()

---

## Configuration and Customization

### Maximum Iterations

The editing agent's iteration limit is hardcoded [utils/editingAgent.ts:349]():

```typescript
const MAX_ITERATIONS = 2;
```

This prevents infinite loops while allowing meaningful refinement.

### Quality Thresholds

Quality score thresholds [utils/editingAgent.ts:385-392]():

- **70/100** - Minimum acceptable quality, exits iteration loop
- **60/100 confidence** - Minimum confidence threshold, below triggers warnings

### Temperature Settings

Generation parameters by pass:

```mermaid
graph LR
    subgraph "editingAgent"
        D1["Decision Analysis<br/>temp: 0.3<br/>topP: 0.7"]
        D2["Targeted Edit<br/>temp: 0.5<br/>topP: 0.8"]
        D3["Regenerate<br/>temp: 0.7<br/>topP: 0.9"]
        D4["Polish<br/>temp: 0.4<br/>topP: 0.8"]
        D5["Evaluation<br/>temp: 0.3<br/>topP: 0.7"]
    end
    
    subgraph "finalEditingPass"
        F1["Critique Generation<br/>temp: 0.4<br/>topP: 0.7"]
        F2["Agent Editing<br/>(uses editingAgent params)"]
    end
    
    subgraph "professionalPolishAgent"
        P1["Professional Polish<br/>temp: 0.7<br/>topP: 0.9"]
    end
```

**Temperature Configuration Across Passes**

Lower temperatures (0.3-0.4) are used for analytical tasks (decisions, evaluations, critiques). Higher temperatures (0.7) enable creative refinement in polish and regeneration strategies.

Sources: [utils/editingAgent.ts:90](), [utils/editingAgent.ts:242](), [utils/editingAgent.ts:264](), [utils/editingAgent.ts:283](), [utils/editingAgent.ts:316](), [utils/finalEditingPass.ts:176](), [utils/professionalPolishAgent.ts:189-196]()

---

## Summary

The quality and refinement system implements a three-pass architecture:

1. **Chapter Editing** (`editingAgent`) - Agent-based decision making with iterative refinement, supporting four strategies (skip, targeted-edit, regenerate, polish) based on critique analysis
2. **Final Editing** (`finalEditingPass`) - Cross-chapter consistency validation with previous/next chapter context, forbidden word enforcement, and continuity checks
3. **Professional Polish** (`professionalPolishAgent`) - Seven-dimensional polish (rhythm, subtext, motivation, anti-repetition, emotional anchors, perception layers, final polish) with slot cleanup

Each pass builds on the previous, increasing context scope from individual chapters to full-book analysis. The system uses structured AI responses with JSON schemas, implements fallback logic for resilience, and provides detailed logging for observability.

For details on specific passes, see [Editing Agent](#6.1), [Final Editing Pass](#6.2), and [Professional Polish](#6.3).

---

