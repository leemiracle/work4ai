<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 5 Content Generation · fetched 2026-11-12 -->

# Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- hooks/useBookGenerator.ts
- utils/agentCoordinator.ts

</details>



## Purpose and Scope

This document describes the complete content generation process in NovelGenerator, covering how the system transforms a story premise and outline into polished novel chapters. The generation process involves multiple phases: chapter planning, coordinated multi-agent chapter writing, and quality refinement.

For detailed information about specific aspects of content generation:
- Chapter plan schemas and retry logic → see [Chapter Planning](#5.1)
- Multi-stage chapter generation and agent coordination → see [Chapter Generation Process](#5.2)
- Style configuration, narrative voices, and writing constraints → see [Style Configuration](#5.3)

This page focuses on the architectural patterns and data flow that orchestrate these subsystems into a cohesive generation pipeline.

## Generation Pipeline Architecture

The content generation pipeline is orchestrated by the `useBookGenerator` hook, which implements a state machine that progresses through distinct phases. Each phase produces artifacts that feed into subsequent phases, with persistent state management enabling resumability.

**Pipeline Architecture Overview**

```mermaid
graph TB
    subgraph "User Input Phase"
        Premise["User Premise\n+ Story Settings\n+ Chapter Count"]
    end
    
    subgraph "Planning Phase"
        GenerateOutline["generateOutline()\nhooks/useBookGenerator:546-557"]
        OutlineApproval["User Approval Gate\nGenerationStep.WaitingForOutlineApproval"]
        ExtractMetadata["Parallel Extraction:\n- extractCharactersFromString()\n- extractWorldNameFromString()\n- extractMotifsFromString()"]
        GeneratePlans["Chapter Plan Generation\ncreateOptimizedChapterPlanSchema()\nhooks/useBookGenerator:26-72"]
    end
    
    subgraph "Chapter Generation Phase"
        CoordGeneration["agentCoordinator.generateChapter()\nutils/agentCoordinator:75-234"]
        MultiAgent["Sequential Specialist Agents:\n- structureAgent\n- characterAgent\n- sceneAgent\n- synthesisAgent"]
        LightPolish["Light Polish Pass\nagentEditChapter()"]
        ConsistencyCheck["checkChapterConsistency()\nutils/consistencyChecker"]
    end
    
    subgraph "Refinement Phase"
        FinalEdit["performFinalEditingPass()\nutils/finalEditingPass"]
        ProfPolish["applyProfessionalPolish()\nutils/professionalPolishAgent"]
        Transitions["Transition Refinement\nPromptNames.TRANSITION_WRITING"]
    end
    
    subgraph "Compilation Phase"
        TitleGen["Title Generation\nPromptNames.TITLE_GENERATION"]
        BookCompile["Book Assembly\nFinal Metadata JSON"]
    end
    
    Premise --> GenerateOutline
    GenerateOutline --> OutlineApproval
    OutlineApproval --> ExtractMetadata
    ExtractMetadata --> GeneratePlans
    GeneratePlans --> CoordGeneration
    CoordGeneration --> MultiAgent
    MultiAgent --> LightPolish
    LightPolish --> ConsistencyCheck
    ConsistencyCheck --> FinalEdit
    FinalEdit --> ProfPolish
    ProfPolish --> Transitions
    Transitions --> TitleGen
    TitleGen --> BookCompile
```

**Sources:** [hooks/useBookGenerator.ts:1-2500](), [utils/agentCoordinator.ts:1-1064]()

## Generation State Machine

The generation process follows a strict state machine defined by the `GenerationStep` enum. Each state represents a distinct phase with specific responsibilities and outputs.

**State Transition Table**

| State | Enum Value | Primary Function | Output Artifact | Next State |
|-------|------------|------------------|-----------------|------------|
| `Idle` | `GenerationStep.Idle` | Awaiting user input | - | `GeneratingOutline` |
| `GeneratingOutline` | `GenerationStep.GeneratingOutline` | Create story structure | Outline text | `WaitingForOutlineApproval` |
| `WaitingForOutlineApproval` | `GenerationStep.WaitingForOutlineApproval` | Human review gate | User approval | `ExtractingCharacters` |
| `ExtractingCharacters` | `GenerationStep.ExtractingCharacters` | Parse story metadata | Characters, world name, motifs | `GeneratingChapterPlan` |
| `GeneratingChapterPlan` | `GenerationStep.GeneratingChapterPlan` | Create chapter blueprints | Array of `ParsedChapterPlan` | `GeneratingChapters` |
| `GeneratingChapters` | `GenerationStep.GeneratingChapters` | Multi-agent chapter writing | Array of `ChapterData` | `FinalEditingPass` |
| `FinalEditingPass` | `GenerationStep.FinalEditingPass` | Cross-chapter consistency | Edited chapters | `ProfessionalPolish` |
| `ProfessionalPolish` | `GenerationStep.ProfessionalPolish` | Publication-quality refinement | Polished chapters | `FinalizingTransitions` |
| `FinalizingTransitions` | `GenerationStep.FinalizingTransitions` | Chapter boundary smoothing | Refined transitions | `CompilingBook` |
| `CompilingBook` | `GenerationStep.CompilingBook` | Final assembly | Complete book text + metadata | `Done` |
| `Done` | `GenerationStep.Done` | Generation complete | - | - |
| `Error` | `GenerationStep.Error` | Error state | Error message | - |

**Sources:** [hooks/useBookGenerator.ts:353-544](), [types.ts]()

## Chapter Planning Schemas

Chapter planning uses JSON schemas to structure AI responses. The system provides two schema variants optimized for different needs:

### Optimized Schema (Default)

The optimized schema focuses on essential fields that directly impact generation quality while trusting specialist agents for detailed planning.

**Core Fields in Optimized Schema:**

```typescript
// Generated by createOptimizedChapterPlanSchema()
{
  title: string,                    // Chapter title
  summary: string,                  // 2-3 sentence overview
  sceneBreakdown: string,           // 2-4 main scenes
  characterDevelopmentFocus: string,// Character arcs
  plotAdvancement: string,          // Plot progression
  conflictType: string,             // external/internal/interpersonal/societal
  tensionLevel: integer,            // 1-10 scale
  rhythmPacing: string,             // fast/medium/slow
  targetWordCount: integer,         // Typically 4000-8000
  emotionalToneTension: string,     // Emotional atmosphere
  moralDilemma: string,             // Ethical question explored
  openingHook: string,              // Chapter opening
  climaxMoment: string,             // Peak moment
  chapterEnding: string,            // Chapter conclusion
  connectionToNextChapter: string   // Continuity bridge
}
```

**Sources:** [hooks/useBookGenerator.ts:26-72]()

### Expanded Schema (Fallback)

If the optimized schema fails to generate complete plans after retries, the system falls back to an expanded schema with 35+ fields including:

- **Detailed Scenes**: `detailedScenes[]` with location, participants, objective, conflict, outcome, mood
- **Chapter Events**: `chapterEvents[]` with event type, description, consequences, emotional impact
- **Dialogue Beats**: `dialogueBeats[]` with purpose, subtext, revelations, tensions
- **Character Arcs**: `characterArcs[]` with start state, key moments, end state, growth
- **Action Sequences**: `actionSequences[]` with description, stakes, outcome, pacing
- **Thematic Elements**: `symbolism[]`, `foreshadowing[]`, `callbacks[]`

**Sources:** [hooks/useBookGenerator.ts:78-340]()

### Plan Generation with Retry Logic

```mermaid
graph TB
    Start["Start Chapter Plan Generation\nhooks/useBookGenerator:626"]
    
    TryOptimized["Attempt 1-3: Optimized Schema\ncreateOptimizedChapterPlanSchema()"]
    
    ParseJSON["Parse JSON Response\nJSON.parse()"]
    
    ValidateCount["Validate Chapter Count\nparsedJson.chapters.length == numChapters"]
    
    Success["Plan Generation Success\nStore in parsedChapterPlans"]
    
    TryExpanded["Final Attempt: Expanded Schema\ncreateExpandedChapterPlanSchema()"]
    
    FillDefaults["Fill Missing Fields\nwith Safe Defaults"]
    
    Error["Throw Error:\n'Failed to generate complete plan'"]
    
    Start --> TryOptimized
    TryOptimized --> ParseJSON
    ParseJSON --> ValidateCount
    
    ValidateCount -->|"Valid"| FillDefaults
    ValidateCount -->|"Invalid + Retries Left"| TryOptimized
    ValidateCount -->|"Invalid + No Retries"| TryExpanded
    
    TryExpanded --> ParseJSON
    
    FillDefaults --> Success
    TryExpanded -->|"Still Fails"| Error
```

**Sources:** [hooks/useBookGenerator.ts:626-731]()

## Multi-Agent Chapter Generation

Chapter content is generated through a coordinated multi-agent system orchestrated by `AgentCoordinator`. This system differs from parallel generation by using **sequential coordination** where each agent builds on previous agents' outputs.

### Agent Coordination Flow

```mermaid
graph TB
    Input["ChapterGenerationInput\n- chapterNumber\n- chapterPlan: ParsedChapterPlan\n- characters: Record<string, Character>\n- previousChapterEnd: string\n- storyOutline: string\n- targetLength: number"]
    
    PrepareContext["Phase 1: prepareContext()\ncoherenceManager.prepareChapterContext()\nReturns: ChapterContext"]
    
    StructureAgent["Phase 2a: structureAgent.generate()\nCreates prose framework with slots:\n- dialogueSlots: [DIALOGUE_1, DIALOGUE_2]\n- actionSlots: [ACTION_1]\n- internalSlots: [INTERNAL_1]\n- descriptionSlots: [DESCRIPTION_1]"]
    
    StoryValidation["Story Memory Validation\nstoryContextDB.initializeChapter()\nCheck revelation timing\nValidate story facts"]
    
    CharacterAgent["Phase 2b: characterAgent.generate()\nFills dialogue and emotion slots\nInput: structureOutput.slots\nOutput: characterContent"]
    
    ContentLimits["Content Limit Checks\nstoryContextDB.checkContentLimits()\n- Internal monologue density\n- Dialogue ratio\n- Action balance"]
    
    SceneAgent["Phase 2c: sceneAgent.generate()\nFills description and atmosphere slots\nInput: structureOutput.slots\nOutput: sceneDescriptions"]
    
    ToneAwareness["Tone Coordination\nstoryContextDB.getToneGuidanceForScene()\nAdapt descriptions to character tone"]
    
    Synthesis["Phase 3: synthesisAgent.integrate()\nMerge all specialist outputs\nValidate macro balance\nReturn: integratedChapter"]
    
    LightPolish["Phase 4: applyLightPolish()\nagentEditChapter() in light mode\nMinimal refinement only"]
    
    RepetitionCheck["Phase 5: Repetition Check\ncoherenceManager.checkForRepetition()\nAuto-fix high-severity issues"]
    
    UpdateCoherence["Phase 6: Coherence Update\ncoherenceManager.updateFromGeneratedChapter()\nStore chapter in story memory"]
    
    Output["HybridGenerationResult\n- success: boolean\n- chapterData: ChapterData\n- phases: GenerationPhaseResult[]\n- metadata: quality metrics"]
    
    Input --> PrepareContext
    PrepareContext --> StructureAgent
    StructureAgent --> StoryValidation
    StoryValidation --> CharacterAgent
    CharacterAgent --> ContentLimits
    ContentLimits --> SceneAgent
    SceneAgent --> ToneAwareness
    ToneAwareness --> Synthesis
    Synthesis --> LightPolish
    LightPolish --> RepetitionCheck
    RepetitionCheck --> UpdateCoherence
    UpdateCoherence --> Output
```

**Sources:** [utils/agentCoordinator.ts:75-234](), [utils/agentCoordinator.ts:620-668]()

### Specialist Agent Responsibilities

| Agent | Input | Primary Output | Slot Types Created/Filled |
|-------|-------|----------------|---------------------------|
| **Structure Agent** | `ChapterContext`, `ParsedChapterPlan` | Prose framework with placeholder slots | Creates: `dialogueSlots[]`, `actionSlots[]`, `internalSlots[]`, `descriptionSlots[]` |
| **Character Agent** | Structure slots + `CharacterContext` | Dialogue lines, emotional beats, internal thoughts | Fills: `dialogueSlots`, `internalSlots` |
| **Scene Agent** | Structure slots + `SceneContext` | Environmental descriptions, sensory details, atmosphere | Fills: `descriptionSlots`, some `actionSlots` |
| **Synthesis Agent** | All specialist outputs | Integrated chapter with smooth transitions | Merges all filled slots into coherent prose |

**Sources:** [utils/agentCoordinator.ts:354-405](), [utils/specialistAgents.ts]()

## Content Validation and Limits

The generation system includes real-time validation to prevent common AI writing issues:

### Content Limit Checks

```typescript
// Performed during character agent generation
interface ContentLimitCheck {
  allowed: boolean;
  reason?: string;
  suggestedAction?: 'condense-internal' | 'add-micro-action' | 'balance-dialogue';
  metrics: {
    internalMonologueDensity: number;  // Percentage of content
    dialogueRatio: number;             // Percentage of content
    actionBalance: number;             // Action beats per 1000 words
  };
}

// Automatic corrections applied if limits exceeded:
// - condense-internal: Shorten internal monologue blocks > 200 words
// - add-micro-action: Insert physical beats between internal blocks
// - balance-dialogue: Adjust dialogue vs narration ratio
```

**Sources:** [utils/agentCoordinator.ts:724-806](), [utils/storyContextDatabase.ts]()

### Repetition Detection and Auto-Fix

```mermaid
graph LR
    Content["Generated Chapter Content"]
    
    Detect["coherenceManager.checkForRepetition()\nDetect repeated phrases:\n- Metaphors\n- Sensory descriptions\n- Emotional phrases"]
    
    Classify["Classify Severity:\n- high: 3+ occurrences\n- medium: 2 occurrences\n- low: 1 occurrence"]
    
    AutoFix["Auto-Fix High Severity:\ngetAlternativePhrase()\nReplace repetitions with variations"]
    
    Report["RepetitionReport:\n- totalRepetitions: number\n- severity: 'low'|'medium'|'high'\n- issues: RepetitionIssue[]"]
    
    Content --> Detect
    Detect --> Classify
    Classify --> AutoFix
    AutoFix --> Report
```

**Sources:** [utils/agentCoordinator.ts:146-185](), [utils/coherenceManager.ts]()

## Generation Parameters by Phase

Different generation phases use different AI parameters to optimize for creativity vs consistency:

**Parameter Configuration Table**

| Phase | Temperature | Top-P | Top-K | Rationale |
|-------|-------------|-------|-------|-----------|
| **Outline Generation** | `OUTLINE_PARAMS.temperature` | `OUTLINE_PARAMS.topP` | `OUTLINE_PARAMS.topK` | Higher creativity for story structure |
| **Chapter Content** | `CHAPTER_CONTENT_PARAMS.temperature` | `CHAPTER_CONTENT_PARAMS.topP` | `CHAPTER_CONTENT_PARAMS.topK` | Balanced creativity and coherence |
| **Analysis** | `ANALYSIS_PARAMS.temperature` (0.3-0.4) | `ANALYSIS_PARAMS.topP` | `ANALYSIS_PARAMS.topK` | Low temperature for factual analysis |
| **Editing** | `EDITING_PARAMS.temperature` | `EDITING_PARAMS.topP` | `EDITING_PARAMS.topK` | Moderate for refinement |
| **Extraction** | `EXTRACTION_PARAMS.temperature` | `EXTRACTION_PARAMS.topP` | `EXTRACTION_PARAMS.topK` | Precise extraction of structured data |
| **Title Generation** | `TITLE_PARAMS.temperature` | `TITLE_PARAMS.topP` | `TITLE_PARAMS.topK` | Creative but focused title generation |

**Sources:** [constants/generationParams.ts](), [hooks/useBookGenerator.ts:17]()

## Data Persistence and Resumability

The generation system implements tri-modal state persistence to enable resumability after interruptions:

### State Storage Strategy

```mermaid
graph TB
    subgraph "React State (UI Reactivity)"
        ReactState["useState Hooks:\n- generatedChapters\n- currentStep\n- currentChapterProcessing"]
    end
    
    subgraph "React Refs (High-Frequency Mutable)"
        Refs["useRef Objects:\n- charactersRef.current\n- chapterSummariesRef.current\n- timelineRef.current\n- emotionalArcRef.current\n- transitionsRef.current"]
    end
    
    subgraph "localStorage (Persistent)"
        LocalStorage["STORAGE_KEY = 'novelGeneratorState'\nSaved JSON:\n- All React state\n- All Ref data\n- Generation metadata\n- savedAt: timestamp"]
    end
    
    subgraph "Save Triggers"
        AutoSave["_saveStateToLocalStorage()\nCalled after:\n- Outline generation\n- Chapter plan creation\n- Each chapter completion\n- Final book compilation"]
        
        ChapterDraft["_saveChapterDraft()\nCalled during chapter generation:\n- FirstDraft\n- LightPolish\n- ConsistencyCheck\n- Complete"]
    end
    
    ReactState --> AutoSave
    Refs --> AutoSave
    AutoSave --> LocalStorage
    
    ChapterDraft --> ReactState
    ChapterDraft --> LocalStorage
```

**Sources:** [hooks/useBookGenerator.ts:383-471](), [hooks/useBookGenerator.ts:20]()

### Chapter Draft Versioning

Each chapter is saved multiple times during generation, creating a version history:

```typescript
interface ChapterData {
  content: string;
  generationStage: ChapterGenerationStage;
  draftVersions?: Array<{
    stage: ChapterGenerationStage;
    content: string;
    timestamp: number;
  }>;
  lastSavedAt?: number;
}

enum ChapterGenerationStage {
  NotStarted = 'not-started',
  FirstDraft = 'first-draft',           // After hybrid agent generation
  LightPolish = 'light-polish',         // After editing agent
  ConsistencyCheck = 'consistency-check', // After consistency validation
  Complete = 'complete'                 // Final version
}
```

**Sources:** [hooks/useBookGenerator.ts:412-453](), [types.ts]()

## Context Management

The generation system maintains rich contextual information that flows between agents:

### Chapter Context Structure

```mermaid
graph TB
    ChapterContext["ChapterContext\ncoherenceManager.prepareChapterContext()"]
    
    StructureContext["structure: StructureContext\n- establishedFacts: string[]\n- plotThreadsToAdvance: PlotThread[]\n- pacingRequirements\n- transitionFromPrevious: string"]
    
    CharacterContext["character: CharacterContext\n- activeCharacters: string[]\n- characterStates: Character[]\n- relationshipDynamics: Relationship[]\n- emotionalJourneys: EmotionalArc[]\n- goalsAndMotivations"]
    
    SceneContext["scene: SceneContext\n- primaryLocation: Location\n- secondaryLocations: Location[]\n- atmosphereRequirements\n- worldStateRequirements"]
    
    Constraints["constraints: RepetitionConstraints\n- mustNotContradictFacts: string[]\n- mustRespectRelationships: string[]\n- mustFollowWorldRules: string[]\n- mustAdvancePlotThreads: string[]\n- forbiddenPhrases: string[]"]
    
    ChapterContext --> StructureContext
    ChapterContext --> CharacterContext
    ChapterContext --> SceneContext
    ChapterContext --> Constraints
```

**Sources:** [utils/coherenceManager.ts](), [utils/agentCoordinator.ts:273-291]()

## Performance Metrics

The hybrid generation system tracks detailed performance and quality metrics:

```typescript
interface HybridGenerationResult {
  success: boolean;
  chapterData: ChapterData;
  phases: GenerationPhaseResult[];  // Timing for each phase
  metadata: {
    totalTime: number;  // Total generation time in ms
    agentPerformance: Record<string, {
      time: number;      // Individual agent execution time
      confidence: number; // Agent confidence score (0-100)
    }>;
    qualityMetrics: {
      coherenceScore: number;     // Story consistency (0-100)
      integrationScore: number;   // Slot filling quality (0-100)
      polishScore: number;        // Final refinement quality (0-100)
    };
  };
}
```

**Expected Performance:**
- Full chapter generation: 5-10 minutes per chapter
- Structure agent: ~30-60 seconds
- Character agent: ~60-90 seconds
- Scene agent: ~60-90 seconds
- Synthesis agent: ~30-45 seconds
- Light polish: ~45-60 seconds

**Sources:** [utils/agentCoordinator.ts:34-47](), [utils/agentCoordinator.ts:544-571]()

## Style Integration

Style configuration is integrated throughout the generation process:

```typescript
// Applied during chapter writing
const styleGuidelines = getStylePrompt(storySettings);
// Returns style rules based on:
// - narrativeVoice: 'first-person' | 'third-limited' | 'third-omniscient'
// - tone: 'dark' | 'humorous' | 'epic' | 'serious'
// - writingStyle: 'descriptive' | 'action-focused' | 'dialogue-heavy'

// Applied during all phases
const genreGuidelines = getGenreGuidelines(storySettings.genre);
// Returns genre-specific requirements for:
// - Pacing patterns
// - Descriptive focus
// - Dialogue style
// - Trope awareness

// Applied during character generation
const dialogueGuidelines = getSceneDialogueGuidelines(charactersRef.current);
// Returns character-specific dialogue rules:
// - Voice consistency
// - Speaking patterns
// - Emotional range
```

**Sources:** [hooks/useBookGenerator.ts:802-829](), [utils/styleConfig.ts](), [utils/genrePrompts.ts](), [utils/dialogueSystem.ts]()

## Error Handling and Fallbacks

The generation system includes multiple fallback mechanisms:

### Generation Retry Strategy

```mermaid
graph TB
    Start["Start Generation Phase"]
    
    TryGeneration["Execute Phase\n(max 3 attempts)"]
    
    CheckSuccess{"Success?"}
    
    ParseError{"Parse/Schema Error?"}
    
    RetrySchema["Retry with\nExpanded Schema"]
    
    ServiceError{"Service/Network Error?"}
    
    ExponentialBackoff["Wait with\nExponential Backoff\n(geminiService retry logic)"]
    
    FallbackMode{"Fallback Mode\nEnabled?"}
    
    UseFallback["Use Legacy\nGeneration System"]
    
    ThrowError["Throw Error\nSet GenerationStep.Error"]
    
    Success["Phase Complete"]
    
    Start --> TryGeneration
    TryGeneration --> CheckSuccess
    
    CheckSuccess -->|"Yes"| Success
    CheckSuccess -->|"No"| ParseError
    
    ParseError -->|"Yes"| RetrySchema
    ParseError -->|"No"| ServiceError
    
    RetrySchema --> TryGeneration
    
    ServiceError -->|"Yes"| ExponentialBackoff
    ServiceError -->|"No"| FallbackMode
    
    ExponentialBackoff --> TryGeneration
    
    FallbackMode -->|"Yes"| UseFallback
    FallbackMode -->|"No"| ThrowError
```

**Sources:** [utils/agentCoordinator.ts:215-233](), [services/geminiService.ts]()

### Graceful Degradation

If specialist agents fail, the system can gracefully degrade:

1. **Synthesis Failure**: Return best-effort integration with warnings
2. **Light Polish Failure**: Use raw generated content
3. **Consistency Check Failure**: Log warnings but continue
4. **Repetition Fix Failure**: Use original content

**Sources:** [hooks/useBookGenerator.ts:1021-1024](), [hooks/useBookGenerator.ts:1054-1056](), [utils/agentCoordinator.ts:492-496]()

---

