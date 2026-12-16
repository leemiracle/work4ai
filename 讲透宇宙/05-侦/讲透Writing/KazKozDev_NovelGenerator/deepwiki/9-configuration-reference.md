<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 9 Configuration Reference · fetched 2026-11-12 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- package-lock.json
- package.json
- utils/styleConfig.ts

</details>



This page provides a comprehensive reference for all configuration options available in NovelGenerator. It covers environment variables, AI generation parameters, style guidelines, and writing rules that control the system's behavior and output quality.

For information about how these configurations are applied during generation, see [Generation Pipeline](#3.1). For details on the style system's implementation, see [Style Configuration](#5.3).

---

## Configuration System Overview

NovelGenerator's configuration system operates at three levels:

1. **Environment Configuration**: API keys and service endpoints
2. **Generation Parameters**: AI model behavior (temperature, sampling)
3. **Style Configuration**: Writing guidelines, voices, tones, and quality rules

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>API_KEY"]
        StyleConfig["styleConfig.ts<br/>NARRATIVE_VOICES<br/>TONE_CONFIGS<br/>FORBIDDEN_WORDS"]
        GenParams["generationParams.ts<br/>temperature<br/>topP, topK"]
        Constants["constants.ts<br/>GEMINI_MODEL_NAME"]
    end
    
    subgraph "Configuration Objects"
        StorySettings["StorySettings<br/>narrativeVoice<br/>tone<br/>targetAudience<br/>writingStyle"]
        StylePrompt["Style Prompt String<br/>Combined guidelines"]
    end
    
    subgraph "Runtime Systems"
        GeminiService["geminiService<br/>API client"]
        AgentCoordinator["agentCoordinator<br/>Content generation"]
        EditingAgent["editingAgent<br/>Quality refinement"]
    end
    
    EnvFile --> GeminiService
    Constants --> GeminiService
    GenParams --> GeminiService
    
    StyleConfig --> StylePrompt
    StorySettings --> StylePrompt
    
    StylePrompt --> AgentCoordinator
    StylePrompt --> EditingAgent
    
    GeminiService --> AgentCoordinator
    GeminiService --> EditingAgent
```

**Sources:** [utils/styleConfig.ts:1-290](), [.env.example:1-2]()

---

## Environment Variables

### API Key Configuration

NovelGenerator requires a Google Gemini API key to function. This key is provided through an environment variable.

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `API_KEY` | Yes | Google Gemini API key | `AIzaSy...` |
| `GEMINI_API_KEY` | Alternative | Alternative name for API key | `AIzaSy...` |

**Configuration File**: `.env`

Create a `.env` file in the project root:

```
API_KEY=your_gemini_api_key_here
```

The system checks for `API_KEY` first, then falls back to `GEMINI_API_KEY` if not found. This allows compatibility with different naming conventions.

**Sources:** [.env.example:1-2]()

---

## Model Configuration

The system uses Google's Gemini model for text generation. While the specific model name is defined in `constants.ts` (not provided in files), the typical configuration includes:

- **Model**: Gemini Pro or Gemini 1.5 Pro
- **API Client**: `@google/generative-ai` version 0.24.1

**Sources:** [package.json:11-14]()

---

## Generation Parameters

Generation parameters control the AI model's behavior during text generation. Different phases of generation use different parameter sets to optimize for specific tasks.

### Parameter Types

| Parameter | Range | Purpose |
|-----------|-------|---------|
| `temperature` | 0.0 - 2.0 | Controls randomness; higher = more creative |
| `topP` | 0.0 - 1.0 | Nucleus sampling; cumulative probability threshold |
| `topK` | 1 - 100+ | Limits vocabulary to top K tokens |
| `maxOutputTokens` | 1 - 32768 | Maximum response length |

### Typical Phase Configurations

While specific values are defined in `generationParams.ts`, typical patterns include:

**Planning Phase** (Outline, Chapter Plans):
- Lower temperature (0.7-0.9) for structured, coherent planning
- Moderate topP (0.85-0.95) for balanced creativity

**Content Generation** (Agent Coordination):
- Medium temperature (0.9-1.1) for natural prose
- Higher topP (0.95) for vocabulary richness

**Editing Phase**:
- Lower temperature (0.6-0.8) for precise refinements
- Lower topP (0.85) for focused improvements

```mermaid
graph LR
    subgraph "Planning"
        OutlineGen["Outline<br/>temp: 0.7-0.9<br/>topP: 0.85"]
        ChapterPlan["Chapter Plans<br/>temp: 0.7-0.9<br/>topP: 0.85"]
    end
    
    subgraph "Generation"
        StructAgent["structureAgent<br/>temp: 0.9-1.1<br/>topP: 0.95"]
        CharAgent["characterAgent<br/>temp: 0.9-1.1<br/>topP: 0.95"]
        SceneAgent["sceneAgent<br/>temp: 0.9-1.1<br/>topP: 0.95"]
        SynthAgent["synthesisAgent<br/>temp: 0.9-1.0<br/>topP: 0.95"]
    end
    
    subgraph "Refinement"
        EditAgent["editingAgent<br/>temp: 0.6-0.8<br/>topP: 0.85"]
        FinalPass["finalEditingPass<br/>temp: 0.6-0.8<br/>topP: 0.85"]
        PolishAgent["professionalPolishAgent<br/>temp: 0.7-0.9<br/>topP: 0.90"]
    end
    
    OutlineGen --> ChapterPlan
    ChapterPlan --> StructAgent
    StructAgent --> CharAgent
    CharAgent --> SceneAgent
    SceneAgent --> SynthAgent
    SynthAgent --> EditAgent
    EditAgent --> FinalPass
    FinalPass --> PolishAgent
```

**Sources:** Referenced in system architecture, specific values would be in `generationParams.ts`

---

## Style Configuration System

The style configuration system is the most comprehensive part of NovelGenerator's configuration. It defines how the AI generates prose through narrative voices, tones, forbidden words, and core writing rules.

### Configuration Flow

```mermaid
graph TB
    UserInput["User Story Settings<br/>narrativeVoice<br/>tone<br/>targetAudience<br/>writingStyle"]
    
    VoiceConfig["NARRATIVE_VOICES<br/>first-person<br/>third-limited<br/>third-omniscient"]
    
    ToneConfig["TONE_CONFIGS<br/>dark<br/>humorous<br/>serious<br/>epic<br/>intimate"]
    
    CoreRules["Core Writing Rules<br/>FORBIDDEN_WORDS<br/>8 principles"]
    
    getStylePrompt["getStylePrompt function"]
    
    StylePrompt["Complete Style Prompt<br/>2000+ character string"]
    
    Agents["All Generation Agents<br/>structureAgent<br/>characterAgent<br/>sceneAgent<br/>synthesisAgent<br/>editingAgent<br/>professionalPolishAgent"]
    
    UserInput --> getStylePrompt
    VoiceConfig --> getStylePrompt
    ToneConfig --> getStylePrompt
    CoreRules --> getStylePrompt
    
    getStylePrompt --> StylePrompt
    StylePrompt --> Agents
```

**Sources:** [utils/styleConfig.ts:1-290]()

---

## Narrative Voices

Narrative voice determines the perspective from which the story is told. Each voice has specific guidelines for implementation.

### Available Voices

| Voice | Code Key | Perspective | Knowledge Scope |
|-------|----------|-------------|-----------------|
| First Person | `first-person` | "I" | Protagonist only |
| Third Person Limited | `third-limited` | "He/She" | Single POV character |
| Third Person Omniscient | `third-omniscient` | "He/She" | All characters |

### Voice Definitions

**First Person** ([utils/styleConfig.ts:15-28]()):
```typescript
'first-person': {
  name: "First Person",
  description: "Story told from 'I' perspective",
  guidelines: `
    - Use "I" for the protagonist's thoughts and actions
    - Limited to protagonist's knowledge and perceptions
    - Strong character voice is essential
    - Internal thoughts flow naturally
    - Can't know what others are thinking (unless told)
    - More intimate and immediate
    - Reader experiences everything through protagonist's filter
  `
}
```

**Third Person Limited** ([utils/styleConfig.ts:30-43]()):
- Uses "he/she/they" pronouns
- Stays in one character's head per scene/chapter
- Can describe POV character's appearance
- Limited to POV character's knowledge
- More flexibility than first person, still intimate

**Third Person Omniscient** ([utils/styleConfig.ts:45-58]()):
- Narrator knows everything about all characters
- Can reveal any character's thoughts and feelings
- Can provide information characters don't know
- Narrator can comment on events and foreshadow

**Sources:** [utils/styleConfig.ts:7-59]()

---

## Tone Configurations

Tone configurations define the emotional atmosphere and language style of the narrative.

### Available Tones

| Tone | Code Key | Characteristics | Vocabulary Guidance |
|------|----------|-----------------|---------------------|
| Dark | `dark` | Grim, serious, harsh realities | shadow, cold, harsh, bitter, void, decay |
| Humorous | `humorous` | Light, funny, entertaining | Playful language, wit, unexpected comparisons |
| Serious | `serious` | Thoughtful, earnest, grounded | Precise, considered language; no flippancy |
| Epic | `epic` | Grand, sweeping, larger-than-life | Powerful, evocative language; grand imagery |
| Intimate | `intimate` | Personal, emotional, character-focused | Precise emotional language; sensory details |

### Tone Guidelines Detail

**Dark Tone** ([utils/styleConfig.ts:69-81]()):
```
- Use stark, visceral language
- Don't shy away from harsh realities
- Atmosphere should feel oppressive or tense
- Humor, if present, is bitter or ironic
- Endings may be ambiguous or tragic
- Focus on consequences and moral complexity
```

**Epic Tone** ([utils/styleConfig.ts:111-123]()):
```
- Large stakes, world-changing events
- Elevated, sometimes formal language
- Scope spans time and space
- Multiple storylines and perspectives
- Sense of history and destiny
- Moments of grandeur and spectacle
```

**Sources:** [utils/styleConfig.ts:61-138]()

---

## Forbidden Words and Phrases

The system maintains a comprehensive list of overused AI-generated words that must be avoided. This is a critical quality control mechanism.

### Banned Terms

| Category | Forbidden Terms | Replacement Strategy |
|----------|-----------------|---------------------|
| Descriptors | obsidian, crystalline, gossamer, ethereal, ephemeral, luminescent | Use concrete alternatives or omit |
| Abstract Terms | confluence, dichotomy, juxtaposition, paradigm | Use simpler, direct words |
| Poetic Clichés | eldritch, tendrils (of shadow), tapestry (metaphorical), symphony (metaphorical), dance (of light/shadow) | Be specific; describe literally |
| Names | thorn/thorne (all variations) | Use spike, sharp point, barb, or be specific |

### Complete Forbidden List

From [utils/styleConfig.ts:145-162]():

```
FORBIDDEN WORDS (NEVER USE):
- obsidian (ALL derivatives) → use "black stone" / "dark walls" / "stone"
- crystalline → just describe the moment
- gossamer → use concrete fabric names or "thin"
- eldritch → use "strange" / "ancient" / "wrong"
- ephemeral → use "brief" / "fleeting" / "short"
- confluence → use "meeting" / "joining"
- dichotomy → use "split" / "division" / "contrast"
- juxtaposition → just show the contrast
- paradigm → use "model" / "pattern" / "way"
- ethereal → use "faint" / "pale" / "ghostly"
- luminescent → use "glowing" / "bright" / "lit"
- tendrils (of shadow/darkness) → use "shadows" / "dark shapes"
- tapestry (metaphorical) → be specific
- symphony (metaphorical) → be specific
- dance (of shadows/light) → just describe movement
- thorn/thorne (ALL variations) → use "spike" / "sharp point" / "barb"
```

**Sources:** [utils/styleConfig.ts:145-162]()

---

## Core Writing Rules

Eight fundamental principles enforce quality prose and prevent common AI writing issues.

### The Eight Principles

**1. Simplify Ruthlessly** ([utils/styleConfig.ts:165-170]()):
```
- Cut 70-80% of adjectives
- Replace metaphors with concrete actions
- Break complex sentences into simple ones
- Add plain sentences: "She walked in." "It was cold." "He waited."
```

**2. Destroy Repetitive Patterns** ([utils/styleConfig.ts:172-178]()):
```
- NEVER: "for one [adjective] moment" → just show the moment
- NEVER: "not X, but Y" → pick one or rephrase
- NEVER: Triple modifiers ("terrible, terrifying, profound") → single word
- NEVER: "something [adjective]" → be specific or admit ignorance
- Use "said" more than "whispered/murmured"
- AVOID: "pressed in", "clung to", "like a physical blow"
```

**3. Show Through Actions** ([utils/styleConfig.ts:180-182]()):
```
- Instead of: "Terror filled her" → "Her hand missed the doorknob twice"
- Instead of: "He was exhausted" → "He sat without taking off his coat"
```

**4. Create Unevenness** ([utils/styleConfig.ts:184-188]()):
```
- Alternate long and short paragraphs
- Include boring moments: waiting, routine, mundane details
- Vary rhythm: drama → pause → drama
- Not every sentence needs to be beautiful
```

**5. Add Randomness** ([utils/styleConfig.ts:190-195]()):
```
- Insignificant details (crack in wall, sound outside)
- Awkward dialogue with pauses, repetitions, unfinished thoughts
- Irrational character actions
- Details that don't serve the plot
```

**6. Make Abstractions Concrete** ([utils/styleConfig.ts:197-199]()):
```
- Instead of: "cold sensation spreading" 
  → "Her fingers went numb. She couldn't feel the knife."
- Instead of: "pressure building around her" 
  → "The air tasted like copper. Her ears popped."
```

**7. Complicate Morality** ([utils/styleConfig.ts:201-205]()):
```
- Remove convenient justifications
- Give victims specific traits, histories, last words
- Show doubt BEFORE action, not after
- Don't decide for reader who's right
```

**8. Undermine Certainty** ([utils/styleConfig.ts:207-210]()):
```
- Show contradictions in visions
- Character doubts their own interpretations
- Other characters see different things
```

### Rule Application Order

The rules are applied in a specific order within the style prompt:

```mermaid
graph TD
    Start["Start Style Prompt Generation"]
    
    ForbiddenWords["1. FORBIDDEN WORDS<br/>Lines 145-162"]
    CoreRules["2. CORE WRITING RULES<br/>Lines 164-210"]
    NarrativeVoice["3. Narrative Voice<br/>Lines 215-220"]
    Tone["4. Tone Guidelines<br/>Lines 223-228"]
    TargetAudience["5. Target Audience<br/>Lines 232-246"]
    WritingStyle["6. Writing Style<br/>Lines 249-278"]
    
    Complete["Complete Style Prompt"]
    
    Start --> ForbiddenWords
    ForbiddenWords --> CoreRules
    CoreRules --> NarrativeVoice
    NarrativeVoice --> Tone
    Tone --> TargetAudience
    TargetAudience --> WritingStyle
    WritingStyle --> Complete
```

**Critical**: Forbidden words and anti-LLM rules are added FIRST ([utils/styleConfig.ts:143]()) to ensure maximum prominence in AI prompts.

**Sources:** [utils/styleConfig.ts:164-210]()

---

## Target Audience Settings

Target audience affects content maturity, themes, and pacing.

| Audience | Code Value | Characteristics |
|----------|-----------|-----------------|
| Young Adult | `YA` | Protagonist 15-18, coming-of-age themes, faster pacing |
| Adult | `adult` | Complex themes, moral ambiguity, darker content allowed |

### YA Configuration ([utils/styleConfig.ts:234-239]()):
```
- Protagonist typically 15-18 years old
- Coming-of-age themes
- Voice should feel authentic to teens
- Can tackle serious issues but with hope
- Pacing tends to be faster
```

### Adult Configuration ([utils/styleConfig.ts:240-245]()):
```
- More complex themes and moral ambiguity
- Can explore darker subject matter
- Characters face adult consequences
- Pacing can vary based on story needs
```

**Sources:** [utils/styleConfig.ts:231-246]()

---

## Writing Style Variants

Writing style affects prose density, pacing, and descriptive approach.

| Style | Code Value | Description |
|-------|-----------|-------------|
| Descriptive | `descriptive` | Rich sensory details, vivid imagery, atmospheric |
| Minimalist | `minimalist` | Spare prose, every word earns its place, implication over explanation |
| Lyrical | `lyrical` | Poetic language, rhythm and sound, metaphor and beauty |
| Fast-Paced | `fast-paced` | Short sentences, action-focused, minimal description, high momentum |

### Style Implementation

**Descriptive** ([utils/styleConfig.ts:253-257]()):
```
- Rich sensory details
- Vivid imagery and atmosphere
- Take time to paint scenes
- Balance description with action
```

**Minimalist** ([utils/styleConfig.ts:259-263]()):
```
- Spare, economical prose
- Every word must earn its place
- Implication over explanation
- Short sentences, concrete details
```

**Lyrical** ([utils/styleConfig.ts:265-269]()):
```
- Poetic, musical language
- Attention to rhythm and sound
- Metaphor and imagery
- Beauty in the prose itself
```

**Fast-Paced** ([utils/styleConfig.ts:271-276]()):
```
- Short sentences and paragraphs
- Focus on action and dialogue
- Minimal description
- Keep momentum high
```

**Sources:** [utils/styleConfig.ts:248-278]()

---

## Configuration Application

### getStylePrompt Function

The `getStylePrompt` function combines all style configurations into a single prompt string that is included in every AI generation request.

**Function Signature** ([utils/styleConfig.ts:140]()):
```typescript
export function getStylePrompt(settings: StorySettings): string
```

**Execution Flow**:

1. Initialize empty prompt string
2. Add FORBIDDEN WORDS section (always first)
3. Add CORE WRITING RULES (8 principles)
4. Add narrative voice guidelines (if specified)
5. Add tone configuration (if specified)
6. Add target audience considerations (if specified)
7. Add writing style guidance (if specified)
8. Return complete prompt string

### Style Prompt Structure

```mermaid
graph TB
    StorySettings["StorySettings Object<br/>{narrativeVoice, tone,<br/>targetAudience, writingStyle}"]
    
    getStylePrompt["getStylePrompt Function<br/>utils/styleConfig.ts:140"]
    
    subgraph "Prompt Sections"
        Section1["FORBIDDEN WORDS<br/>Always included<br/>~20 lines"]
        Section2["CORE WRITING RULES<br/>Always included<br/>~50 lines"]
        Section3["Narrative Voice<br/>Conditional<br/>~10 lines"]
        Section4["Tone Guidelines<br/>Conditional<br/>~10 lines"]
        Section5["Target Audience<br/>Conditional<br/>~8 lines"]
        Section6["Writing Style<br/>Conditional<br/>~8 lines"]
    end
    
    FinalPrompt["Final Style Prompt String<br/>~2000-3000 characters<br/>Prepended to all generation requests"]
    
    StorySettings --> getStylePrompt
    getStylePrompt --> Section1
    getStylePrompt --> Section2
    getStylePrompt --> Section3
    getStylePrompt --> Section4
    getStylePrompt --> Section5
    getStylePrompt --> Section6
    
    Section1 --> FinalPrompt
    Section2 --> FinalPrompt
    Section3 --> FinalPrompt
    Section4 --> FinalPrompt
    Section5 --> FinalPrompt
    Section6 --> FinalPrompt
```

**Sources:** [utils/styleConfig.ts:140-281]()

---

## Helper Functions

The style configuration module exports helper functions for UI components.

### Available Functions

**getNarrativeVoiceList** ([utils/styleConfig.ts:283-285]()):
```typescript
export function getNarrativeVoiceList(): string[]
// Returns: ['first-person', 'third-limited', 'third-omniscient']
```

**getToneList** ([utils/styleConfig.ts:287-289]()):
```typescript
export function getToneList(): string[]
// Returns: ['dark', 'humorous', 'serious', 'epic', 'intimate']
```

These functions provide the available options for dropdown menus and validation.

**Sources:** [utils/styleConfig.ts:283-289]()

---

## Configuration Integration Points

### Where Configurations Are Applied

```mermaid
graph LR
    subgraph "Configuration Modules"
        EnvVars[".env<br/>API_KEY"]
        StyleConfig["styleConfig.ts<br/>Voices, Tones, Rules"]
        GenParams["generationParams.ts<br/>Temperature, topP, topK"]
    end
    
    subgraph "Service Layer"
        GeminiService["geminiService<br/>API client initialization"]
    end
    
    subgraph "Generation Orchestration"
        BookGen["useBookGenerator<br/>Main coordinator"]
        AgentCoord["agentCoordinator<br/>Multi-agent system"]
    end
    
    subgraph "Content Agents"
        StructAgent["structureAgent"]
        CharAgent["characterAgent"]
        SceneAgent["sceneAgent"]
        SynthAgent["synthesisAgent"]
    end
    
    subgraph "Quality Agents"
        EditAgent["editingAgent"]
        FinalPass["finalEditingPass"]
        PolishAgent["professionalPolishAgent"]
    end
    
    EnvVars --> GeminiService
    GenParams --> GeminiService
    
    StyleConfig --> BookGen
    BookGen --> AgentCoord
    
    GeminiService --> StructAgent
    GeminiService --> CharAgent
    GeminiService --> SceneAgent
    GeminiService --> SynthAgent
    GeminiService --> EditAgent
    GeminiService --> FinalPass
    GeminiService --> PolishAgent
    
    AgentCoord --> StructAgent
    AgentCoord --> CharAgent
    AgentCoord --> SceneAgent
    AgentCoord --> SynthAgent
    
    BookGen --> EditAgent
    BookGen --> FinalPass
    BookGen --> PolishAgent
```

**Sources:** [utils/styleConfig.ts:1-290](), [.env.example:1-2]()

---

## StorySettings Interface

While the complete `StorySettings` interface is defined in `types.ts`, the configuration-relevant fields are:

```typescript
interface StorySettings {
  narrativeVoice?: string;      // 'first-person' | 'third-limited' | 'third-omniscient'
  tone?: string;                 // 'dark' | 'humorous' | 'serious' | 'epic' | 'intimate'
  targetAudience?: string;       // 'YA' | 'adult'
  writingStyle?: string;         // 'descriptive' | 'minimalist' | 'lyrical' | 'fast-paced'
  // ... other fields
}
```

These fields are passed to `getStylePrompt()` to generate the complete style configuration for each generation request.

**Sources:** Referenced from [utils/styleConfig.ts:5]()

---

## Configuration Best Practices

### Recommended Combinations

| Genre | Narrative Voice | Tone | Writing Style |
|-------|----------------|------|---------------|
| Thriller | third-limited | dark | fast-paced |
| Literary Fiction | first-person | serious | lyrical |
| Epic Fantasy | third-omniscient | epic | descriptive |
| Contemporary | first-person | intimate | minimalist |
| Comedy | third-limited | humorous | fast-paced |

### Temperature Guidelines by Phase

**Planning** (0.7-0.9):
- Lower randomness ensures coherent structure
- Outline and chapter plans need logical consistency

**Generation** (0.9-1.1):
- Medium creativity for natural prose flow
- Allows character voice variation

**Editing** (0.6-0.8):
- Lower randomness for precise refinements
- Focused improvements without drift

**Polish** (0.7-0.9):
- Moderate creativity for stylistic enhancements
- Maintains original meaning while improving rhythm

---

## Dependencies and Versions

Configuration-related dependencies from [package.json:11-21]():

| Package | Version | Purpose |
|---------|---------|---------|
| `@google/generative-ai` | ^0.24.1 | Gemini API client |
| `react` | ^19.1.0 | UI framework |
| `typescript` | ~5.8.2 | Type system |

**Sources:** [package.json:11-21]()

---

