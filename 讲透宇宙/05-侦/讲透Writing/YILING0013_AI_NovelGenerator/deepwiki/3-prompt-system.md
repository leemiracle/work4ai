<!-- source: DeepWiki mcp.deepwiki.com · repo YILING0013/AI_NovelGenerator · page 3 Prompt System · fetched 2026-11-12 -->

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- prompt_definitions.py

</details>



The Prompt System is the core mechanism that guides the AI Novel Generator's content creation processes. This system consists of a structured collection of carefully engineered prompts that drive each phase of novel generation, from initial concept development to chapter drafting and consistency management. For information about the overall novel generation process, see [Novel Generation Process](#4).

## System Overview

The AI Novel Generator employs a sophisticated prompt architecture designed around narrative theory principles, including the Snowflake Writing Method, character arc theory, and suspense modeling. Each prompt is crafted to elicit specific types of content from the Large Language Model (LLM), ensuring that the generated novel follows a coherent structure while maintaining narrative quality.

```mermaid
flowchart TD
    subgraph "Prompt System Overview"
        direction TB
        Novel["Novel Generation"]
        ArchPrompts["Architecture Prompts"]
        BlueprintPrompts["Blueprint Prompts"]
        ContentPrompts["Content Generation Prompts"]
        ContextPrompts["Context Management Prompts"]
        KnowledgePrompts["Knowledge Management Prompts"]
        
        Novel --> ArchPrompts
        Novel --> BlueprintPrompts
        Novel --> ContentPrompts
        Novel --> ContextPrompts
        Novel --> KnowledgePrompts
        
        ArchPrompts --> CoreSeed["Core Seed Prompt"]
        ArchPrompts --> Characters["Character Dynamics Prompt"]
        ArchPrompts --> World["World Building Prompt"]
        ArchPrompts --> Plot["Plot Architecture Prompt"]
        
        BlueprintPrompts --> ChapterBlueprint["Chapter Blueprint Prompt"]
        BlueprintPrompts --> ChunkChapterBlueprint["Chunked Chapter Blueprint Prompt"]
        
        ContentPrompts --> FirstChapter["First Chapter Draft Prompt"]
        ContentPrompts --> NextChapter["Next Chapter Draft Prompt"]
        
        ContextPrompts --> Summary["Summary Prompt"]
        ContextPrompts --> CharState["Character State Prompts"]
        
        KnowledgePrompts --> SummarizeRecent["Summarize Recent Chapters"]
        KnowledgePrompts --> KnowledgeSearch["Knowledge Search Prompt"]
        KnowledgePrompts --> KnowledgeFilter["Knowledge Filter Prompt"]
    end
```

Sources: [prompt_definitions.py:4-8](), [prompt_definitions.py:160-624]()

## Prompt Categories

The prompts are organized into five functional categories:

1. **Novel Architecture Generation Prompts** - Establish the foundational elements of the novel
2. **Chapter Blueprint Generation Prompts** - Create detailed chapter outlines
3. **Chapter Content Generation Prompts** - Generate actual chapter content
4. **Context Management Prompts** - Maintain narrative consistency
5. **Knowledge Management Prompts** - Handle retrieval and filtering of relevant knowledge

```mermaid
classDiagram
    class "PromptSystem" {
        +Set of specialized prompts
        +Process flow control
        +Template interpolation
    }
    
    class "NovelArchitecturePrompts" {
        +CoreSeedPrompt
        +CharacterDynamicsPrompt
        +WorldBuildingPrompt
        +PlotArchitecturePrompt
    }
    
    class "BlueprintPrompts" {
        +ChapterBlueprintPrompt
        +ChunkedChapterBlueprintPrompt
    }
    
    class "ContentPrompts" {
        +FirstChapterDraftPrompt
        +NextChapterDraftPrompt
        +CharacterImportPrompt
    }
    
    class "ContextPrompts" {
        +SummaryPrompt
        +CreateCharacterStatePrompt
        +UpdateCharacterStatePrompt
    }
    
    class "KnowledgePrompts" {
        +SummarizeRecentChaptersPrompt
        +KnowledgeSearchPrompt
        +KnowledgeFilterPrompt
    }
    
    "PromptSystem" --> "NovelArchitecturePrompts"
    "PromptSystem" --> "BlueprintPrompts"
    "PromptSystem" --> "ContentPrompts"
    "PromptSystem" --> "ContextPrompts"
    "PromptSystem" --> "KnowledgePrompts"
```

Sources: [prompt_definitions.py:10-665]()

## Novel Architecture Generation Prompts

These prompts establish the foundational elements of the novel through a progressive, layered approach inspired by the Snowflake Writing Method.

### Core Seed Prompt

The Core Seed Prompt generates the fundamental concept for the novel, establishing its essence in a concise format.

**Purpose**: Create a single-sentence formula that captures the story's core conflict and stakes.

**Variables**: `topic`, `genre`, `number_of_chapters`, `word_number`

```
"When [protagonist] encounters [core event], they must [critical action], or else [disastrous consequence]; meanwhile, [hidden larger crisis] is developing."
```

Sources: [prompt_definitions.py:160-177]()

### Character Dynamics Prompt

Creates the character system with detailed attributes and relationships based on character arc theory.

**Purpose**: Design 3-6 core characters with dynamic growth potential and interconnected relationships.

**Variables**: `user_guidance`, `core_seed`

**Key Components**:
- Character traits (background, appearance, profession)
- Core driving force triangle (surface pursuit, deep desire, soul need)
- Character arc design (initial state → trigger event → cognitive dissonance → transformation point → final state)
- Relationship conflict web (relationships, value conflicts, cooperation points, betrayal possibilities)

Sources: [prompt_definitions.py:179-206]()

### World Building Prompt

Creates the novel's setting through a three-dimensional interwoven approach.

**Purpose**: Build a comprehensive world that supports the narrative's central conflicts.

**Variables**: `user_guidance`, `core_seed`

**Dimensions**:
- Physical dimension (spatial structure, timeline, rule systems)
- Social dimension (power structures, cultural taboos, economic lifelines)
- Metaphorical dimension (visual symbol systems, environmental reflections, architectural implications)

Sources: [prompt_definitions.py:208-234]()

### Plot Architecture Prompt

Designs the overall plot structure using a three-act suspense model.

**Purpose**: Create a coherent plot structure with escalating tension and strategic turning points.

**Variables**: `user_guidance`, `core_seed`, `character_dynamics`, `world_building`

**Structure**:
- Act One (Trigger): Normal state anomalies, story introduction, catalyst event, misguided reaction
- Act Two (Confrontation): Plot escalation, dual pressures, false victory, soul dark night
- Act Three (Resolution): Cost manifestation, nested twists, aftermath

Sources: [prompt_definitions.py:236-264]()

## Chapter Blueprint Generation Prompts

These prompts create detailed chapter outlines that guide the actual content generation.

```mermaid
graph TD
    subgraph "Chapter Blueprint Generation"
        ChapterBlueprint["Chapter Blueprint Prompt"] -->|Full Generation| CompleteOutline["Complete Chapter Outline"]
        ChunkBlueprint["Chunked Chapter Blueprint"] -->|Partial Generation| PartialOutline["Partial Chapter Outline"]
        PartialOutline -->|Iterative Process| CompleteOutline
    end
    
    CompleteOutline --> ChapterMetadata["Chapter Metadata"]
    ChapterMetadata -->|Contains| Role["Chapter Role"]
    ChapterMetadata -->|Contains| Purpose["Core Purpose"]
    ChapterMetadata -->|Contains| SuspenseLevel["Suspense Density"]
    ChapterMetadata -->|Contains| Foreshadowing["Foreshadowing Operations"]
    ChapterMetadata -->|Contains| TwistLevel["Cognitive Twist Level"]
    ChapterMetadata -->|Contains| Summary["Chapter Summary"]
```

Sources: [prompt_definitions.py:266-358]()

### Chapter Blueprint Prompt

Creates detailed chapter outlines for the entire novel or a significant portion of it.

**Purpose**: Design chapter-by-chapter structures with specific narrative goals, suspense elements, and transitions.

**Variables**: `user_guidance`, `novel_architecture`, `number_of_chapters`

**Output Format** (for each chapter):
- Chapter number and title
- Chapter positioning (character/event/theme focus)
- Core function (progression/turning point/revelation)
- Suspense density (compact/gradual/explosive)
- Foreshadowing operations (planting/reinforcing/payoff)
- Cognitive twist level (1-5 scale)
- Chapter summary (one-sentence concept)

Sources: [prompt_definitions.py:266-309]()

### Chunked Chapter Blueprint Prompt

A variant of the chapter blueprint prompt designed for generating chapter outlines in smaller batches.

**Purpose**: Create chapter outlines for a specific range when generating the full outline at once is impractical.

**Additional Variables**: `chapter_list` (existing chapters), `n` (start chapter), `m` (end chapter)

Sources: [prompt_definitions.py:311-358]()

## Chapter Content Generation Prompts

These prompts handle the actual generation of chapter content based on outlines and context.

```mermaid
flowchart TD
    subgraph "Chapter Generation Process"
        direction TB
        FirstChapter["First Chapter Prompt"] -->|Initial Chapter| Ch1["Chapter 1"]
        Ch1 -->|Context for| NextChapter["Next Chapter Prompt"]
        NextChapter -->|Subsequent Chapters| ChN["Chapter N"]
        
        subgraph "Chapter Prompt Inputs"
            direction TB
            Blueprint["Chapter Blueprint"]
            UserGuidance["User Guidance"]
            PreviousContext["Previous Context"]
            Characters["Character States"]
            Knowledge["Filtered Knowledge"]
            
            Blueprint --> NextChapter
            UserGuidance --> NextChapter
            PreviousContext --> NextChapter
            Characters --> NextChapter
            Knowledge --> NextChapter
        end
    end
```

Sources: [prompt_definitions.py:493-624]()

### First Chapter Draft Prompt

Special prompt designed specifically for generating the first chapter.

**Purpose**: Create the opening chapter with minimal context but strong establishment of key elements.

**Variables**: `novel_number`, `chapter_title`, `chapter_role`, `chapter_purpose`, `suspense_level`, `foreshadowing`, `plot_twist_level`, `chapter_summary`, `characters_involved`, `key_items`, `scene_location`, `time_constraint`, `novel_setting`, `word_number`, `user_guidance`

**Scene Requirements**:
- Dialog scenes with subtext conflicts
- Action scenes with sensory details
- Psychological scenes showing cognitive dissonance
- Environmental scenes with perspective shifts

Sources: [prompt_definitions.py:493-538]()

### Next Chapter Draft Prompt

Generates content for subsequent chapters with full context from previous chapters.

**Purpose**: Create chapter content that maintains consistency with the developing narrative.

**Additional Variables**: `global_summary`, `previous_chapter_excerpt`, `character_state`, `short_summary`, `filtered_context`, and next chapter information

**Knowledge Application Rules**:
- Content prioritization (writing techniques, setting materials, prohibited items)
- Usage limitations (no direct copying, narrative rhythm reference, character reaction continuity)
- Conflict detection (similarity thresholds and required adjustments)

Sources: [prompt_definitions.py:540-624]()

## Context Management Prompts

These prompts maintain narrative context and character states throughout the novel generation process.

```mermaid
graph TD
    subgraph "Context Management System"
        NewChapter["New Chapter Content"]
        
        NewChapter -->|Updates| SummaryPrompt["Summary Prompt"]
        NewChapter -->|Updates| CharacterPrompt["Character State Prompt"]
        
        SummaryPrompt -->|Generates| GlobalSummary["Global Summary"]
        CharacterPrompt -->|Initial Creation| CreateState["Create Character State"]
        CharacterPrompt -->|Ongoing Updates| UpdateState["Update Character State"]
        
        GlobalSummary -->|Input for| NextGeneration["Next Chapter Generation"]
        CreateState --> CharacterStates["Character States Document"]
        UpdateState -->|Modifies| CharacterStates
        CharacterStates -->|Input for| NextGeneration
    end
```

Sources: [prompt_definitions.py:360-488]()

### Summary Prompt

Updates the global novel summary after each new chapter is generated.

**Purpose**: Maintain an up-to-date summary of the entire novel for context in future chapter generation.

**Variables**: `chapter_text`, `global_summary`

**Requirements**:
- Retain important existing information
- Integrate new plot points
- Maintain objectivity and coherence
- Control word count (≤2000 words)

Sources: [prompt_definitions.py:360-376]()

### Character State Prompts

Two related prompts that create and update character information:

#### Create Character State Prompt
Generates initial character state documentation.

**Purpose**: Establish baseline character tracking.

**Variables**: `character_dynamics`

#### Update Character State Prompt
Updates character states after each chapter.

**Purpose**: Keep character information current as the story progresses.

**Variables**: `chapter_text`, `old_state`

**Structure** (for both):
- Items (possessions with descriptions)
- Abilities (skills and capabilities)
- Status (physical and psychological conditions)
- Relationship network (connections to other characters)
- Triggered events (significant events affecting the character)

Sources: [prompt_definitions.py:379-488]()

## Knowledge Management Prompts

These prompts handle the retrieval, summarization, and filtering of knowledge for maintaining consistency and enriching content.

```mermaid
flowchart TD
    subgraph "Knowledge Management System"
        direction TB
        ChapterGeneration["Chapter Generation Requirement"] --> SummarizePrompt["Summarize Recent Chapters Prompt"]
        ChapterGeneration --> SearchPrompt["Knowledge Search Prompt"]
        
        SummarizePrompt --> CurrentSummary["Current Chapter Summary"]
        SearchPrompt --> SearchKeywords["Search Keywords"]
        
        SearchKeywords --> KnowledgeRetrieval["Vector Store Retrieval"]
        KnowledgeRetrieval --> RawKnowledge["Raw Knowledge Results"]
        
        RawKnowledge --> FilterPrompt["Knowledge Filter Prompt"]
        FilterPrompt --> FilteredKnowledge["Filtered Knowledge"]
        
        CurrentSummary --> ChapterPrompt["Chapter Draft Prompt"]
        FilteredKnowledge --> ChapterPrompt
    end
```

Sources: [prompt_definitions.py:10-158]()

### Summarize Recent Chapters Prompt

Creates a focused summary of recent content to provide immediate context.

**Purpose**: Generate a concise summary of recent chapters for integration into the writing process.

**Variables**: Various chapter information including `combined_text` (previous chapters), current chapter details, and next chapter information

**Process**:
1. Context analysis of previous chapters
2. Extraction of continuity elements
3. Current chapter summary generation following specific rules

Sources: [prompt_definitions.py:10-58]()

### Knowledge Search Prompt

Generates relevant search keywords for retrieving contextual information.

**Purpose**: Create optimized query terms for the vector database.

**Variables**: Chapter metadata including `chapter_number`, `chapter_title`, `characters_involved`, `key_items`, `scene_location`, etc.

**Keyword Generation Rules**:
- Combination logic (entity+attribute, event+consequence, location+feature)
- Prioritization (user guidance, core chapter elements, extended concepts)
- Filtering mechanisms (abstraction level, repetition avoidance)

Sources: [prompt_definitions.py:60-109]()

### Knowledge Filter Prompt

Filters and organizes retrieved knowledge for relevance and usability.

**Purpose**: Refine raw search results into actionable writing content.

**Variables**: `retrieved_texts`, `chapter_info`

**Filtering Process**:
1. Conflict detection (duplication and contradiction identification)
2. Value assessment (marking key and secondary value points)
3. Structural reorganization (categorizing by content type and use case)

Sources: [prompt_definitions.py:111-158]()

## Prompt Workflow Integration

The prompt system integrates with the larger novel generation process through a sequential workflow:

```mermaid
flowchart TD
    Start["Start Novel Generation"] --> CoreSeed["Core Seed Prompt"]
    CoreSeed --> Characters["Character Dynamics Prompt"]
    Characters --> World["World Building Prompt"]
    World --> Plot["Plot Architecture Prompt"]
    Plot --> ChapterBlueprint["Chapter Blueprint Prompt"]
    
    ChapterBlueprint --> FirstChapter["First Chapter Draft Prompt"]
    FirstChapter --> ChapterLoop
    
    subgraph ChapterLoop["Chapter Generation Loop"]
        direction TB
        Summary["Update Summary Prompt"] --> CharState["Update Character State Prompt"]
        CharState --> RecentSummary["Summarize Recent Chapters"]
        RecentSummary --> Search["Knowledge Search Prompt"]
        Search --> Filter["Knowledge Filter Prompt"]
        Filter --> NextChapter["Next Chapter Draft Prompt"]
        NextChapter --> Summary
    end
    
    ChapterLoop --> End["Complete Novel"]
```

Sources: [prompt_definitions.py:4-8](), [prompt_definitions.py:160-624]()

## Technical Implementation

Within the codebase, the prompt system is implemented as string templates in `prompt_definitions.py`. Each prompt is defined as a multiline string with placeholders that are populated with relevant data during the novel generation process.

### Prompt Variable Interpolation

The system uses Python's string formatting to insert variables into prompts:

```python
formatted_prompt = core_seed_prompt.format(
    topic=user_topic,
    genre=user_genre,
    number_of_chapters=chapter_count,
    word_number=words_per_chapter
)
```

Variables are denoted by curly braces (`{variable_name}`) in the prompt templates and are replaced with actual values during runtime.

Sources: [prompt_definitions.py:160-177]() (example template structure)

## Conclusion

The Prompt System is the foundation of the AI Novel Generator, providing structured guidance to the LLM at each stage of the novel creation process. By carefully designing prompts that incorporate narrative theory and writing techniques, the system achieves coherent, engaging, and consistent novel generation that maintains quality across chapters.

---

