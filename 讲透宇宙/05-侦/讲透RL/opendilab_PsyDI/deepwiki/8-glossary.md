<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PsyDI · page 8 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [app/api/music_search/route.ts](app/api/music_search/route.ts)
- [app/mbti-explanation.ts](app/mbti-explanation.ts)
- [app/psydi.ts](app/psydi.ts)
- [assets/banner.png](assets/banner.png)
- [backend/psydi_mini_agent.py](backend/psydi_mini_agent.py)
- [backend/reward_model_inference.py](backend/reward_model_inference.py)
- [components/chat-list.tsx](components/chat-list.tsx)
- [components/chat-panel.tsx](components/chat-panel.tsx)
- [components/footer.tsx](components/footer.tsx)
- [lib/neteasecloud.ts](lib/neteasecloud.ts)

</details>



This glossary defines the core domain concepts, technical jargon, and codebase-specific terms used throughout the PsyDI project. It serves as a reference for onboarding engineers to understand the mathematical models, psychological frameworks, and architectural components.

## 1. Core Psychological & Domain Concepts

### MBTI (Myers-Briggs Type Indicator)
A personality framework used as the primary output of the system. The codebase tracks 16 personality types (e.g., `INTJ`, `ENFP`) by calculating probabilities for four dichotomies: Extraversion/Introversion (E/I), Sensing/Intuition (S/N), Thinking/Feeling (T/F), and Judging/Perceiving (J/P) [backend/reward_model_inference.py:33-41]().

### Score Model (Reward Model)
A specialized LLM (based on Llama) fine-tuned for sequence classification. Instead of generating text, it outputs numerical values (logits) representing the likelihood of a text snippet belonging to specific MBTI dimensions [backend/reward_model_inference.py:65-74](). It is used to evaluate user inputs and update the `type_table`.

### MBTI Type Table (`type_table`)
A dictionary mapping each of the 16 MBTI types to a probability score (0-100).
- **Initialization**: Scores are initialized between 20 and 50 based on the first multimodal inputs [backend/reward_model_inference.py:105-108]().
- **Update Loop**: As the conversation progresses, scores are iteratively updated using a weighted function [backend/reward_model_inference.py:131-135]().

### Blob Tree Test
A projective psychological tool used in Phase 2. Users select a figure ("blob") from a tree image, and the system maps the selected ID (1-21) to specific personality traits [components/chat-list.tsx:112-134]().

### Trolley Problem (Philosophy Response)
A moral dilemma presented in Phase 2 to capture the user's Thinking (T) vs. Feeling (F) preference. The system records choices (A, B, C, D) or free-text justifications [app/psydi.ts:37-38]().

## 2. Technical Terms & Architecture

### Phase Transitions
The assessment is orchestrated through a turn-based state machine defined in the `PsyDI` class:
- **Phase 1 (Start)**: Turns 0-1. Music and social post collection [app/psydi.ts:109]().
- **Phase 2 (Exploration)**: Turns 2-6. Visual arts, Trolley problem, and Blob Tree test [app/psydi.ts:110]().
- **Phase 3 (Discovery)**: Turns 7+. Dynamic Q&A based on the current highest MBTI tendencies [app/psydi.ts:111]().

### Dynamic Selection (`select_post`)
The algorithm used to choose which of the user's previous "posts" (thoughts) should be discussed next. It identifies the two highest-scoring MBTI types in the `type_table` and finds the input text where the model's confidence is most ambiguous or conflicting between those types [backend/reward_model_inference.py:150-159]().

### Mini-Agent
A standalone Python implementation (`PsyDIMiniAgent`) used for local testing and research. It simulates the core logic of the TypeScript backend without the Next.js overhead [backend/psydi_mini_agent.py:10-24]().

### Sources:
- [app/psydi.ts:108-123]()
- [backend/reward_model_inference.py:30-160]()
- [components/chat-list.tsx:91-142]()
- [backend/psydi_mini_agent.py:10-33]()

## 3. Natural Language Space to Code Entity Space

The following diagrams bridge the gap between user-facing concepts and the internal code identifiers.

### Diagram: Assessment Orchestration Mapping
This diagram maps the logical phases of the personality test to the specific variables and methods in `app/psydi.ts` and `components/chat-panel.tsx`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Phase 1: Music & Posts"]
        B["Phase 2: Projective Tests"]
        C["Phase 3: Interactive Q&A"]
        D["Final Result"]
    end

    subgraph "Code Entity Space (TypeScript)"
        A1["postTurnCount"]
        A2["texts.userMusicResponse"]
        B1["phase2StartTurnCount"]
        B2["texts.mbtiOptionResponse"]
        C1["phase3StartTurnCount"]
        C2["get_question()"]
        D1["FinalResult Component"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
```
**Sources:** [app/psydi.ts:10-58](), [app/psydi.ts:109-111](), [components/chat-panel.tsx:66-112]().

### Diagram: Reward Model Data Flow
This diagram shows how user text is converted into MBTI probability scores within the Python backend.

```mermaid
graph LR
    subgraph "Input Space"
        UserText["'I love exploring new ideas'"]
    end

    subgraph "RewardModel (backend/reward_model_inference.py)"
        Tokenizer["LlamaTokenizer"]
        Model["LlamaForSequenceClassification"]
        Table["type_table (Dict[str, float])"]
        UpdateFn["update_function()"]
    end

    subgraph "Mathematical Space"
        Logits["Raw Reward (Tensor)"]
        CDF["norm.cdf (Probability)"]
    end

    UserText --> Tokenizer
    Tokenizer --> Model
    Model --> Logits
    Logits --> CDF
    CDF --> UpdateFn
    UpdateFn --> Table
```
**Sources:** [backend/reward_model_inference.py:62-76](), [backend/reward_model_inference.py:80-108](), [backend/reward_model_inference.py:110-148]().

## 4. Key Abbreviations

| Abbreviation | Full Name | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **RM** | Reward Model | The `LlamaForSequenceClassification` model used for MBTI scoring. | [backend/reward_model_inference.py:30]() |
| **Ne** | Extraverted Intuition | One of the 8 Cognitive Functions analyzed in the explanation. | [app/mbti-explanation.ts:16]() |
| **Fi** | Introverted Feeling | One of the 8 Cognitive Functions analyzed in the explanation. | [app/mbti-explanation.ts:29]() |
| **KV** | Key-Value Store | Vercel KV (Redis) used for session and music cache. | [app/psydi.ts:1]() |
| **BPM** | Beats Per Minute | Metadata retrieved from NeteaseCloud for music analysis. | [lib/neteasecloud.ts:108]() |

### Sources:
- [backend/reward_model_inference.py:30-74]()
- [app/mbti-explanation.ts:1-32]()
- [lib/neteasecloud.ts:100-112]()