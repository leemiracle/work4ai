<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 4 Multi-Agent System · fetched 2026-11-12 -->

# Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- hooks/useBookGenerator.ts
- utils/agentCoordinator.ts

</details>



## Purpose and Scope

The Multi-Agent System is the core content generation engine of NovelGenerator, responsible for transforming chapter plans into coherent, high-quality prose through specialized agent coordination. Unlike traditional single-model approaches or parallel multi-agent systems, this architecture uses **coordinated sequential generation** where specialist agents build incrementally on each other's outputs through a slot-based framework.

This document covers the multi-agent architecture, coordination strategies, and quality control mechanisms. For details on specific components:
- Agent orchestration logic: see [Agent Coordinator](#4.1)
- Individual specialist agent implementations: see [Specialist Agents](#4.2)
- Story consistency and context tracking: see [Context Management](#4.3)
- Complete chapter generation workflow: see [Chapter Generation Process](#5.2)

**Sources:** [utils/agentCoordinator.ts:1-60](), [hooks/useBookGenerator.ts:889-933]()

---

## System Architecture

The multi-agent system consists of four specialist agents orchestrated by a central coordinator, supported by comprehensive context management and quality control systems.

### Component Overview

```mermaid
graph TB
    subgraph "Orchestration Layer"
        AC[AgentCoordinator]
        CO[ChapterContext]
    end
    
    subgraph "Context & Memory"
        CM[coherenceManager]
        SCDB[storyContextDB]
        REP[RepetitionConstraints]
    end
    
    subgraph "Specialist Agents - Sequential Pipeline"
        SA[structureAgent]
        CA[characterAgent]
        SCA[sceneAgent]
        SYN[synthesisAgent]
    end
    
    subgraph "Quality Control"
        EDIT[editingAgent]
        VAL[Content Validation]
        BAL[Balance Checks]
    end
    
    subgraph "AI Service"
        GEM[geminiService]
    end
    
    AC -->|"prepareContext"| CM
    AC -->|"initializeChapter"| SCDB
    AC -->|"Phase 1"| SA
    SA -->|"slots + framework"| CA
    CA -->|"dialogue + emotions"| SCA
    SCA -->|"descriptions"| SYN
    
    SA --> GEM
    CA --> GEM
    SCA --> GEM
    SYN --> GEM
    
    CM -->|"constraints"| SA
    SCDB -->|"content limits"| CA
    SCDB -->|"tone guidance"| SCA
    
    SYN --> VAL
    VAL --> BAL
    BAL --> EDIT
    
    CM -->|"repetition check"| REP
    REP --> AC
    
    EDIT --> GEM
```

**Sources:** [utils/agentCoordinator.ts:59-234](), [utils/coherenceManager.ts](), [utils/storyContextDatabase.ts]()

### Agent Roles

| Agent | Primary Responsibility | Input Dependencies | Output Type |
|-------|----------------------|-------------------|-------------|
| **structureAgent** | Creates prose framework with placeholder slots | Chapter plan, context, constraints | Structured prose with `[SLOT_ID]` markers |
| **characterAgent** | Fills dialogue and emotion slots | Structure + slots, character states | Dialogue, internal monologue, emotional beats |
| **sceneAgent** | Fills description and atmosphere slots | Structure + slots, character output | Scene descriptions, sensory details, atmosphere |
| **synthesisAgent** | Integrates all outputs into coherent chapter | All agent outputs | Final integrated prose |

**Sources:** [utils/specialistAgents.ts](), [utils/synthesisAgent.ts](), [utils/agentCoordinator.ts:293-405]()

---

## Sequential Coordination Strategy

The system's defining characteristic is **coordinated sequential generation** rather than parallel execution. Each agent receives the full outputs of all previous agents, enabling them to build coherently on established content.

### Why Sequential Coordination?

```mermaid
graph LR
    subgraph "Traditional Parallel Approach"
        P1[All agents<br/>run simultaneously]
        P2[Integration<br/>phase merges]
        P3[Result: conflicts,<br/>inconsistencies]
        P1 --> P2 --> P3
    end
    
    subgraph "NovelGenerator Sequential Approach"
        S1[Structure creates<br/>framework + slots]
        S2[Character fills<br/>dialogue slots]
        S3[Scene fills<br/>description slots]
        S4[Synthesis integrates<br/>seamlessly]
        S1 --> S2 --> S3 --> S4
    end
```

**Key advantages:**
- **No conflicting content**: Each agent sees what previous agents produced
- **Context-aware generation**: Dialogue can reference earlier descriptions, descriptions can complement dialogue
- **Reduced integration complexity**: Less correction needed since agents coordinate in real-time
- **Better tone consistency**: Later agents adapt to the tone established by earlier agents

**Sources:** [utils/agentCoordinator.ts:620-668](), [README.md:18-19]()

### Slot-Based Framework

The structure agent creates prose with placeholder slots that subsequent agents fill:

```
Example structure agent output:

The door creaked open. [DIALOGUE_ENTRANCE] John stepped into the dim room.
[DESCRIPTION_ROOM] His heart pounded. [INTERNAL_ANXIETY] [ACTION_MOVEMENT]
```

Character agent fills:
```
[DIALOGUE_ENTRANCE] → "Hello?" he called, voice tight with apprehension.
[INTERNAL_ANXIETY] → He couldn't shake the feeling that something was watching him.
```

Scene agent fills:
```
[DESCRIPTION_ROOM] → Dust motes swirled in the shaft of light from the hallway, 
                      revealing peeling wallpaper and moth-eaten curtains.
[ACTION_MOVEMENT] → He edged toward the shuttered window, floorboards groaning beneath his feet.
```

**Sources:** [utils/agentCoordinator.ts:370-376](), [utils/specialistAgents.ts]()

---

## Generation Pipeline

### Phase Execution Flow

```mermaid
sequenceDiagram
    participant Hook as useBookGenerator
    participant AC as AgentCoordinator
    participant CM as coherenceManager
    participant SCDB as storyContextDB
    participant SA as structureAgent
    participant CA as characterAgent
    participant ScA as sceneAgent
    participant Syn as synthesisAgent
    
    Hook->>AC: generateChapter(input)
    
    AC->>CM: prepareChapterContext()
    CM-->>AC: ChapterContext
    
    AC->>SCDB: initializeChapter()
    
    AC->>SA: generate(with context)
    SA-->>AC: framework + slots
    
    AC->>SCDB: checkContentLimits()
    AC->>CA: generate(with structure slots)
    CA-->>AC: dialogue + emotions
    
    AC->>SCDB: registerCharacterOutput()
    AC->>SCDB: getToneGuidance()
    AC->>ScA: generate(with tone awareness)
    ScA-->>AC: descriptions
    
    AC->>Syn: integrate(all outputs)
    Syn-->>AC: integrated chapter
    
    AC->>CM: checkForRepetition()
    AC->>SCDB: validateChapterBalance()
    
    AC-->>Hook: HybridGenerationResult
```

**Sources:** [utils/agentCoordinator.ts:75-234](), [hooks/useBookGenerator.ts:890-933]()

### Phase Implementation

Each phase is executed through the `executePhase` wrapper that provides error handling, timing, and logging:

```typescript
// From agentCoordinator.ts:236-269
private async executePhase<T>(
    phaseName: string,
    phaseFunction: () => Promise<T>
): Promise<GenerationPhaseResult>
```

This returns a `GenerationPhaseResult` containing:
- Phase name
- Duration in milliseconds
- Success status
- Output data or error messages

**Sources:** [utils/agentCoordinator.ts:236-269]()

---

## Integration with Main Pipeline

### Invocation from useBookGenerator

The multi-agent system is invoked during chapter generation:

```mermaid
graph TB
    subgraph "useBookGenerator Hook"
        CG[Chapter Generation Loop]
        HI[Create HybridInput]
        AC_CALL[agentCoordinator.generateChapter]
        SAVE[Save Chapter Draft]
    end
    
    subgraph "Agent Coordinator"
        PREP[Context Preparation]
        GEN[Sequential Specialist Generation]
        SYN[Synthesis]
        POL[Light Polish]
        REP[Repetition Check]
    end
    
    CG --> HI
    HI --> AC_CALL
    AC_CALL --> PREP
    PREP --> GEN
    GEN --> SYN
    SYN --> POL
    POL --> REP
    REP --> SAVE
    SAVE --> CG
```

**Integration points:**

1. **Input preparation** [useBookGenerator.ts:890-899]():
   - Chapter number, plan, characters
   - Previous chapter ending for continuity
   - Target length and genre settings

2. **Result handling** [useBookGenerator.ts:913-933]():
   - Success validation
   - Content extraction
   - Metadata logging (timing, quality scores)

3. **Fallback strategy** [useBookGenerator.ts:915-917]():
   - If hybrid generation fails, system can fall back
   - Currently, fallback is disabled to force coordinated approach

**Sources:** [hooks/useBookGenerator.ts:889-933](), [utils/agentCoordinator.ts:75-234]()

---

## Quality Control Mechanisms

The multi-agent system incorporates multiple layers of quality control throughout the generation process.

### Real-Time Validation

```mermaid
graph TD
    subgraph "Story Memory Validation"
        REV[Check Revelation Timing]
        CTX[Validate Context Prerequisites]
    end
    
    subgraph "Content Limit Checks"
        INT[Internal Monologue Limits]
        DESC[Description Density Checks]
        ACT[Action Balance]
    end
    
    subgraph "Tone Coordination"
        DET[Detect Character Tone]
        ADP[Adapt Scene Descriptions]
    end
    
    subgraph "Macro Balance"
        BAL[Chapter Balance Report]
        COR[Automatic Corrections]
    end
    
    REV --> CTX
    INT --> DESC
    DESC --> ACT
    DET --> ADP
    BAL --> COR
    
    CTX -.->|"Phase 1"| INT
    ACT -.->|"Phase 2"| DET
    ADP -.->|"Phase 3"| BAL
```

### Content Limit System

The `storyContextDB` enforces content limits to prevent common AI generation issues:

| Limit Type | Threshold | Action |
|-----------|-----------|--------|
| **Internal Monologue** | >40% of section | Condense, add micro-actions |
| **Description Blocks** | >3 consecutive paragraphs | Insert action beats |
| **Dialogue Density** | <20% of chapter | Flag for review |
| **Action Balance** | <15% movement | Suggest action additions |

**Implementation:** [utils/agentCoordinator.ts:723-807]()

### Repetition Detection

The `coherenceManager` tracks repeated phrases across chapters:

```typescript
// From agentCoordinator.ts:146-185
const repetitionReport = coherenceManager.checkForRepetition(
    finalContent, 
    chapterNumber
);

if (repetitionReport.severity === 'high') {
    // Apply automatic phrase variation
    fixedContent = this.applyRepetitionFixes(content, repetitionReport);
}
```

Categories tracked:
- Metaphors ("metallic taste of fear")
- Sensory descriptions ("cold sweat")
- Emotional phrases ("heart pounded")
- Character actions ("clenched fist")

**Sources:** [utils/agentCoordinator.ts:146-185](), [utils/coherenceManager.ts]()

### Balance Validation

After synthesis, the system validates chapter balance:

```typescript
// From agentCoordinator.ts:936-961
const balanceReport = storyContextDB.validateChapterBalance();

for (const issue of balanceReport.issues) {
    switch (issue.type) {
        case 'description-overload':
            content = reduceDescriptionDensity(content);
        case 'internal-overload':
            content = breakUpInternalMonologue(content);
        case 'consecutive-description':
            content = insertActionBeats(content);
    }
}
```

**Sources:** [utils/agentCoordinator.ts:868-972](), [utils/storyContextDatabase.ts]()

---

## Coordinated Sequential Generation

### Implementation Details

The `coordinatedSequentialGeneration` method implements the core generation strategy:

```mermaid
stateDiagram-v2
    [*] --> InitChapter
    InitChapter --> StructurePhase: sceneType determined
    
    state StructurePhase {
        [*] --> CreateFramework
        CreateFramework --> DefineSlots
        DefineSlots --> ValidateStory
        ValidateStory --> [*]: slots ready
    }
    
    state CharacterPhase {
        [*] --> ReceiveSlots
        ReceiveSlots --> GenerateDialogue
        GenerateDialogue --> CheckLimits
        CheckLimits --> ApplyCorrections
        ApplyCorrections --> [*]: character content
    }
    
    state ScenePhase {
        [*] --> DetectTone
        DetectTone --> AdaptDescriptions
        AdaptDescriptions --> FillSlots
        FillSlots --> [*]: scene content
    }
    
    StructurePhase --> CharacterPhase
    CharacterPhase --> ScenePhase
    ScenePhase --> [*]
```

### Scene Type Detection

The coordinator determines scene type to guide generation:

```typescript
// From agentCoordinator.ts:976-993
private determineSceneType(chapterPlan): 'action' | 'revelation' | 'emotional' | 'climax' | 'setup' {
    const summary = chapterPlan.summary.toLowerCase();
    
    if (summary.includes('fight') || summary.includes('battle')) return 'action';
    if (summary.includes('reveal') || summary.includes('truth')) return 'revelation';
    if (summary.includes('emotion') || summary.includes('feel')) return 'emotional';
    if (summary.includes('final') || summary.includes('climax')) return 'climax';
    
    return 'setup';
}
```

This scene type influences:
- Content limit thresholds
- Description density targets
- Pacing expectations
- Tone guidance

**Sources:** [utils/agentCoordinator.ts:620-668](), [utils/agentCoordinator.ts:976-993]()

---

## Result Structure

### HybridGenerationResult

The coordinator returns a comprehensive result object:

```typescript
interface HybridGenerationResult {
    success: boolean;
    chapterData: ChapterData;
    phases: GenerationPhaseResult[];
    metadata: {
        totalTime: number;
        agentPerformance: Record<string, { time: number; confidence: number }>;
        qualityMetrics: {
            coherenceScore: number;
            integrationScore: number;
            polishScore: number;
        };
    };
}
```

**Metadata calculation** [agentCoordinator.ts:544-571]():
- Total generation time across all phases
- Per-agent performance metrics (timing and confidence)
- Quality scores based on phase success rates

**Phase results** [agentCoordinator.ts:236-269]():
- Each phase records duration, success status, output
- Failed phases include error messages
- Warnings for non-critical issues

**Sources:** [utils/agentCoordinator.ts:34-47](), [utils/agentCoordinator.ts:544-571]()

---

## Configuration Options

The `AgentCoordinator` accepts configuration through `GenerationOptions`:

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `enableLightPolish` | boolean | `true` | Apply post-generation polish |
| `enableConsistencyCheck` | boolean | `true` | Validate consistency with earlier chapters |
| `enableFallbackToOldSystem` | boolean | `false` | Fall back if coordination fails |
| `parallelProcessing` | boolean | `false` | Use parallel vs sequential (deprecated) |
| `maxRetries` | number | `2` | Max retry attempts per phase |

Configuration can be updated at runtime:

```typescript
agentCoordinator.updateOptions({
    enableLightPolish: false,
    maxRetries: 3
});
```

**Sources:** [utils/agentCoordinator.ts:49-70](), [utils/agentCoordinator.ts:1052-1059]()

---

## Error Handling and Resilience

### Phase-Level Error Handling

Each generation phase is wrapped in error handling:

```mermaid
graph TD
    START[Start Phase] --> TRY[Execute phaseFunction]
    TRY -->|Success| LOG_SUCCESS[Log completion + duration]
    TRY -->|Error| CATCH[Catch error]
    CATCH --> LOG_ERROR[Log error + duration]
    LOG_SUCCESS --> RETURN_SUCCESS[Return success result]
    LOG_ERROR --> RETURN_FAILURE[Return failure result]
    RETURN_SUCCESS --> END[End]
    RETURN_FAILURE --> CHECK_FALLBACK{Fallback enabled?}
    CHECK_FALLBACK -->|Yes| FALLBACK[Attempt fallback]
    CHECK_FALLBACK -->|No| FAIL[Fail generation]
    FALLBACK --> END
    FAIL --> END
```

### Graceful Degradation

When phases fail, the system provides graceful degradation:

1. **Phase failure logged** with detailed error information
2. **Subsequent phases may continue** if they don't depend on failed output
3. **Fallback system available** (when enabled) for complete failures
4. **Partial results returned** with clear indication of what failed

**Sources:** [utils/agentCoordinator.ts:236-269](), [utils/agentCoordinator.ts:215-234]()

---

## Performance Characteristics

### Typical Timing

Based on system design and logging:

| Phase | Typical Duration | Primary Factor |
|-------|-----------------|----------------|
| Context Preparation | <500ms | Coherence manager operations |
| Structure Agent | 30-60s | AI generation + validation |
| Character Agent | 30-60s | AI generation + content limits |
| Scene Agent | 30-60s | AI generation + tone adaptation |
| Synthesis | 20-40s | Integration + validation |
| Light Polish | 20-40s | Editing agent |
| Repetition Check | <1s | Pattern matching |

**Total per chapter**: ~5-10 minutes for coordinated multi-agent generation

### Optimization Strategies

The system includes several optimizations:

1. **Parallel extraction** [useBookGenerator.ts:571-622]():
   - Character extraction, world name, motifs run in parallel
   
2. **Smart caching** in coherence manager:
   - Previous chapter context cached
   - Character states maintained in memory
   
3. **Selective validation**:
   - Only validate major revelations, not all content
   - Balance checks only apply corrections when needed

**Sources:** [hooks/useBookGenerator.ts:571-622](), [utils/agentCoordinator.ts:544-571]()

---

## Key Design Decisions

### Sequential Over Parallel

**Decision**: Use sequential coordinated generation instead of parallel execution

**Rationale**:
- Reduces integration conflicts
- Enables context-aware generation
- Produces more coherent output
- Simplifies error handling

**Trade-off**: Slightly longer generation time (~30% more) for significantly higher quality

**Sources:** [utils/agentCoordinator.ts:293-405](), [utils/agentCoordinator.ts:620-668]()

### Slot-Based Integration

**Decision**: Use placeholder slots rather than free-form integration

**Rationale**:
- Clear contract between agents
- Prevents overlapping content
- Enables targeted generation
- Simplifies synthesis phase

**Implementation**: Structure agent creates framework with `[SLOT_ID]` markers, subsequent agents fill specific slots

**Sources:** [utils/specialistAgents.ts](), [utils/agentCoordinator.ts:370-376]()

### Real-Time Validation

**Decision**: Validate and correct during generation rather than only at the end

**Rationale**:
- Earlier error detection
- Reduces regeneration needs
- Enables adaptive generation
- Better resource efficiency

**Components**:
- Story memory validation (Phase 1)
- Content limit checks (Phase 2)
- Tone coordination (Phase 3)
- Macro balance validation (Post-synthesis)

**Sources:** [utils/agentCoordinator.ts:670-722](), [utils/agentCoordinator.ts:868-972]()

---

## Future Enhancements

The multi-agent system is designed for extensibility:

1. **Additional specialist agents**: Could add agents for specific genres or narrative techniques
2. **Dynamic agent selection**: Choose agents based on chapter requirements
3. **Learning from edits**: Track which corrections are most common and prevent them proactively
4. **Parallel synthesis**: Run multiple synthesis strategies and select best result
5. **Agent confidence feedback**: Let agents report confidence and trigger regeneration automatically

**Sources:** [utils/agentCoordinator.ts:1-60]()

---

