<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 8 AIGC Detection & Style · fetched 2026-11-12 -->

# AIGC Detection & Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/detect.ts
- packages/core/src/__tests__/ai-tells.test.ts
- packages/core/src/__tests__/detection-insights.test.ts
- packages/core/src/__tests__/detector.test.ts
- packages/core/src/__tests__/sensitive-words.test.ts
- packages/core/src/__tests__/style-analyzer.test.ts
- packages/core/src/__tests__/webhook.test.ts
- packages/core/src/agents/ai-tells.ts
- packages/core/src/agents/sensitive-words.ts
- packages/core/src/agents/style-analyzer.ts

</details>



This page documents the InkOS systems for identifying AI-generated content (AIGC) markers and mimicking human writing styles. The system operates through two complementary mechanisms: **AIGC detection** (identifying AI writing characteristics) and **style profiling** (extracting and applying reference text patterns).

These systems implement a detect-and-mitigate cycle that reduces AI text fingerprints through rule-based heuristics, external API verification, and statistical style targets.

For detailed technical implementation, see the following child pages:
- **[AIGC Detection System](#8.1)** — Detailed documentation on rule-based heuristics (`ai-tells.ts`), external API integration (GPTZero/Originality), and the detection-runner pipeline.
- **[Style Profile System](#8.2)** — Detailed documentation on style analysis (`analyzeStyle`), rhetorical pattern extraction, and applying profiles to the Writer agent.

---

## System Overview

The AIGC detection and style systems bridge the gap between raw LLM output and human-like prose by analyzing structural patterns and linguistic fingerprints.

### Component Architecture

The following diagram illustrates how the detection and style components interact with the core writing pipeline and external services.

```mermaid
graph TB
    subgraph "CLI & Commands"
        DetectCmd["detect command<br/>packages/cli/src/commands/detect.ts"]
        StyleCmd["style-analyzer tests<br/>packages/core/src/__tests__/style-analyzer.test.ts"]
    end
    
    subgraph "Core Detection Logic"
        AITells["analyzeAITells()<br/>packages/core/src/agents/ai-tells.ts"]
        SensitiveWords["analyzeSensitiveWords()<br/>packages/core/src/agents/sensitive-words.ts"]
        DetectorAgent["detectAIContent()<br/>packages/core/src/__tests__/detector.test.ts"]
    end
    
    subgraph "Style & Analytics"
        StyleAnalyzer["analyzeStyle()<br/>packages/core/src/agents/style-analyzer.ts"]
        Insights["analyzeDetectionInsights()<br/>packages/core/src/__tests__/detection-insights.test.ts"]
    end
    
    subgraph "Data & State"
        History["detection_history.json"]
        StyleProfile["StyleProfile Object"]
        ProjectConfig["DetectionConfig"]
    end

    DetectCmd --> DetectorAgent
    DetectCmd --> Insights
    
    DetectorAgent --> AITells
    DetectorAgent --> SensitiveWords
    
    StyleCmd --> StyleAnalyzer
    StyleAnalyzer --> StyleProfile
    
    Insights --> History
    ProjectConfig --> DetectorAgent
```

**Sources:** [packages/cli/src/commands/detect.ts:13-18](), [packages/core/src/agents/ai-tells.ts:38-39](), [packages/core/src/agents/sensitive-words.ts:69-73](), [packages/core/src/__tests__/detection-insights.test.ts:5-12]()

---

## AIGC Detection System

The detection system uses a multi-layered approach to evaluate content quality and AI probability. For details, see [AIGC Detection System](#8.1).

### Rule-Based Heuristics (AI-Tells)
The system identifies structural "tells" common in AI-generated text without requiring an LLM call. This includes:
*   **Paragraph Uniformity**: Detecting unnaturally consistent paragraph lengths via coefficient of variation [packages/core/src/agents/ai-tells.ts:49-69]().
*   **Hedge Word Density**: Monitoring "filler" words like "似乎" (seems) or "maybe" that make prose sound tentative [packages/core/src/agents/ai-tells.ts:71-93]().
*   **Formulaic Transitions**: Flagging repetitive use of transition words like "然而" (however) or "nevertheless" [packages/core/src/agents/ai-tells.ts:95-121]().
*   **List-Like Structure**: Identifying consecutive sentences with identical opening patterns (e.g., multiple sentences starting with "He...") [packages/core/src/agents/ai-tells.ts:123-158]().

### Sensitive Word Filtering
A dedicated module scans for prohibited or restricted terms in Chinese web novel contexts, categorizing them into political (block), sexual (warn), and extreme violence (warn) [packages/core/src/agents/sensitive-words.ts:23-63](). It returns `AuditIssue` objects that are merged into the main audit pipeline [packages/core/src/agents/sensitive-words.ts:69-75]().

### External API Integration
InkOS supports integration with professional detection services including GPTZero, Originality.ai, and custom API endpoints [packages/core/src/__tests__/detector.test.ts:47-75]().

**Sources:** [packages/core/src/agents/ai-tells.ts:1-9](), [packages/core/src/agents/sensitive-words.ts:1-6](), [packages/core/src/__tests__/detector.test.ts:13-21]()

---

## Style Profile System

Style profiles allow the system to mimic specific authors or genres by extracting a "fingerprint" from reference text. For details, see [Style Profile System](#8.2).

### Style Analysis
The `analyzeStyle` function processes reference text to calculate statistical markers:
*   **Sentence & Paragraph Statistics**: Average lengths and standard deviations to capture rhythm [packages/core/src/__tests__/style-analyzer.test.ts:13-24]().
*   **Vocabulary Diversity**: Type-token ratios (TTR) to measure lexical richness [packages/core/src/__tests__/style-analyzer.test.ts:26-30]().
*   **Top Patterns**: Repeated sentence openings and rhetorical structures like similes or rhetorical questions [packages/core/src/agents/style-analyzer.ts:81-103]().

### Application in Writing
The extracted `StyleProfile` includes `avgSentenceLength`, `vocabularyDiversity`, and `rhetoricalFeatures` [packages/core/src/agents/style-analyzer.ts:105-116](). Once a profile is generated, it is used to constrain the Writer agent, ensuring the output matches the target pacing and vocabulary complexity of the reference text.

**Sources:** [packages/core/src/agents/style-analyzer.ts:2-3](), [packages/core/src/__tests__/style-analyzer.test.ts:4-11]()

---

## Detection Insights & Analytics

InkOS tracks the evolution of a book's "AI score" over time. The `analyzeDetectionInsights` utility processes `DetectionHistoryEntry` objects to provide project-wide quality metrics.

### Key Metrics
*   **Score Trends**: Calculates average original vs. final scores after rewrites [packages/core/src/__tests__/detection-insights.test.ts:48-58]().
*   **Rewrite Effectiveness**: Tracks how many rewrite attempts were required to reach the passing threshold [packages/core/src/__tests__/detection-insights.test.ts:27-46]().
*   **Pass Rates**: Aggregates the percentage of chapters that successfully passed detection [packages/cli/src/commands/detect.ts:50-56]().

### Detection History Flow

```mermaid
graph LR
    subgraph "Content Generation"
        Writer["Writer Agent"] --> Chapter["Chapter Content"]
    end

    subgraph "Detection Pipeline"
        Chapter --> Detect["detectChapter()"]
        Detect --> Provider["GPTZero / Custom / Rules"]
        Provider --> Result["Detection Result"]
    end

    subgraph "Persistence & Analytics"
        Result --> History["detection_history.json"]
        History --> Stats["analyzeDetectionInsights()"]
        Stats --> CLI["inkos detect --stats"]
    end
```

**Sources:** [packages/cli/src/commands/detect.ts:44-64](), [packages/core/src/__tests__/detection-insights.test.ts:14-25]()

---

