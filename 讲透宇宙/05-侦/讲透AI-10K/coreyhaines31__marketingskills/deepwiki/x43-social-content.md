<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Social Content · fetched 2026-11-19 -->

# Social Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/competitor-profiling/SKILL.md](skills/competitor-profiling/SKILL.md)
- [skills/competitor-profiling/references/templates.md](skills/competitor-profiling/references/templates.md)
- [skills/competitor-profiling/references/tool-reference.md](skills/competitor-profiling/references/tool-reference.md)
- [skills/influencer-marketing/SKILL.md](skills/influencer-marketing/SKILL.md)
- [skills/influencer-marketing/evals/evals.json](skills/influencer-marketing/evals/evals.json)
- [skills/influencer-marketing/references/newsletter-sponsorships.md](skills/influencer-marketing/references/newsletter-sponsorships.md)
- [skills/influencer-marketing/references/paid-ads-creator-program.md](skills/influencer-marketing/references/paid-ads-creator-program.md)
- [skills/influencer-marketing/references/telegram-channels.md](skills/influencer-marketing/references/telegram-channels.md)
- [skills/influencer-marketing/references/ugc-creator-program.md](skills/influencer-marketing/references/ugc-creator-program.md)
- [skills/marketing-ideas/SKILL.md](skills/marketing-ideas/SKILL.md)
- [skills/social/SKILL.md](skills/social/SKILL.md)
- [skills/social/evals/evals.json](skills/social/evals/evals.json)
- [skills/social/references/carousel-frameworks.md](skills/social/references/carousel-frameworks.md)
- [skills/social/references/listening-sources-template.md](skills/social/references/listening-sources-template.md)
- [skills/social/references/listening.md](skills/social/references/listening.md)
- [skills/social/references/platforms.md](skills/social/references/platforms.md)
- [skills/social/references/post-templates.md](skills/social/references/post-templates.md)
- [skills/social/references/x-algorithm.md](skills/social/references/x-algorithm.md)

</details>



The `social` skill (version `2.4.1`, defined in `skills/social/SKILL.md`) provides a comprehensive framework for creating, scheduling, and optimizing social media content across major platforms including LinkedIn, Twitter/X, Instagram, TikTok, and Facebook, alongside robust modules for content repurposing, social listening, and engagement triage.

Sources: [skills/social/SKILL.md:1-6]()

## Skill Architecture and Triggers

The skill is structured as a markdown knowledge module loaded by AI agents when social media-related intents or keywords are matched.

### Natural Language to Code Entity Mapping

The following diagram bridges natural language inputs to the underlying code entities and reference files in `skills/social/`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt[""Help me write a LinkedIn post" OR "Twitter thread ideas""]
        ListeningPrompt[""Find people asking for a tool like mine" OR "Top posts to comment on""]
        CarouselPrompt[""LinkedIn carousel" OR "Instagram carousel""]
        PostTemplatesPrompt[""LinkedIn Post Templates" OR "Twitter Thread Templates""]
    end

    subgraph "CodeEntitySpace"
        Trigger[""SKILL.md YAML Trigger""]
        ContextPhase[""Context Gathering Phase""]
        PillarFramework[""Content Pillars Framework""]
        RepurposeSystem[""Repurposing System""]
        ListeningLogic[""references/listening.md""]
        CarouselFrameworks[""references/carousel-frameworks.md""]
        PostTemplates[""references/post-templates.md""]
    end

    UserPrompt -->|"Matches keywords"| Trigger
    ListeningPrompt -->|"Matches intent"| Trigger
    CarouselPrompt -->|"Matches keywords"| Trigger
    PostTemplatesPrompt -->|"Matches keywords"| Trigger

    Trigger -->|"Invokes"| ContextPhase
    ContextPhase -->|"Informs"| PillarFramework
    PillarFramework -->|"Feeds"| RepurposeSystem
    Trigger -->|"Routes to"| ListeningLogic
    Trigger -->|"Routes to"| CarouselFrameworks
    Trigger -->|"Routes to"| PostTemplates
```
Sources: [skills/social/SKILL.md:1-175](), [skills/social/references/listening.md:1-25](), [skills/social/references/carousel-frameworks.md:1-102](), [skills/social/references/post-templates.md:1-179]()

### Trigger Keywords
The skill activates on phrases such as:
*   "LinkedIn post", "Twitter thread", "social media", "content calendar"
*   "viral content", "grow my following", "repurpose this content"
*   "LinkedIn carousel", "tweet ideas", "social listening", "brand mentions"
*   "TikTok video", "Reels", "Shorts", "video script", "short-form video"

Sources: [skills/social/SKILL.md:3-3]()

## Context Gathering Implementation

The skill enforces a context-first validation check, reading `.agents/product-marketing.md` (or legacy paths like `.claude/product-marketing.md`) before prompting the user for missing variables [skills/social/SKILL.md:16-17]().

| Category | Key Data Points Required | Line Reference |
| :--- | :--- | :--- |
| **Goals** | Primary objective, desired actions, personal vs company brand | [skills/social/SKILL.md:21-24]() |
| **Audience** | Target persona, active platforms, engagement preferences | [skills/social/SKILL.md:26-29]() |
| **Brand Voice** | Tone, topics to avoid, terminology guidelines | [skills/social/SKILL.md:31-34]() |
| **Resources** | Time commitment, repurposing assets, video capabilities | [skills/social/SKILL.md:36-39]() |

Sources: [skills/social/SKILL.md:14-40]()

## Platform Technical Constraints & Algorithm References

Platform mechanics and posting frequencies are standardized in `references/platforms.md`, character limits in `references/platform-limits.md`, and X ranking signals in `references/x-algorithm.md` [skills/social/SKILL.md:43-58]().

| Platform | Best For | Frequency | Key Format |
| :--- | :--- | :--- | :--- |
| **LinkedIn** | B2B, thought leadership | 3-5x/week | Carousels, stories |
| **Twitter/X** | Tech, real-time, community | 3-10x/day | Threads, hot takes |
| **Instagram** | Visual brands, lifestyle | 1-2 posts + Stories daily | Reels, carousels |
| **TikTok** | Brand awareness, younger audiences | 1-4x/day | Short-form video |
| **Facebook** | Communities, local businesses | 1-2x/day | Groups, native video |

Sources: [skills/social/SKILL.md:43-52]()

## Core Frameworks & Anti-AI Tells

### Content Pillars
Content allocation relies on a percentage-based distribution model (e.g., Industry insights 30%, Behind-the-scenes 25%, Educational 25%, Personal 15%, Promotional 5%) [skills/social/SKILL.md:61-74]().

### The Hook System
Four primary hook archetypes are defined to optimize scroll retention: Curiosity, Story, Value, and Contrarian hooks [skills/social/SKILL.md:86-109]().

### Anti-AI Tells Blacklist
To preserve authenticity, posts prohibit generative patterns and social media tropes [skills/social/SKILL.md:112-130]():
*   **Contrast reveals**: "It's not X, it's Y."
*   **Negation lists**: "No X, no Y, no Z."
*   **Trailing pile-ons** and **Self-answered questions / colon reveals**.
*   **Stock phrases**: "Say goodbye to," "Unlock the power of," "Take it to the next level."
*   **Em dashes** in posts (use periods or line breaks).
*   **Social-specific tells**: Broetry (one short sentence per line), engagement bait ("Agree?", "Let that sink in"), manufactured vulnerability, and emoji bullets (`🚀`, `✅`, `💡`) on every line [skills/social/SKILL.md:124-129]().

Sources: [skills/social/SKILL.md:61-130]()

### Carousel Frameworks & Post Templates
Multi-slide content structures are governed by five architectures in `references/carousel-frameworks.md`: *Value-Stack*, *Problem-Proof*, *Hack List*, *Rant Callout*, and *Demo Walkthrough* [skills/social/SKILL.md:108](). Ready-to-use structural templates reside in `references/post-templates.md` [skills/social/SKILL.md:110]().

Sources: [skills/social/SKILL.md:108-110](), [skills/social/references/carousel-frameworks.md:1-102](), [skills/social/references/post-templates.md:1-144]()

## Data Flow: Content Repurposing

The repurposing module transforms long-form pillar assets into platform-specific micro-content atoms.

```mermaid
graph LR
    subgraph "InputSpace"
        Blog[""Blog Post""]
        Video[""Podcast/Video""]
        Webinar[""Webinar/Event""]
    end

    subgraph "ProcessSpace"
        Extract[""Extract Content Atoms""]
        Workflow[""Repurposing Workflow""]
        OutputFormats[""Platform-Specific Formats""]
    end

    subgraph "OutputSpace"
        LI_Post[""LinkedIn Post""]
        LI_Carousel[""LinkedIn Carousel""]
        X_Thread[""Twitter/X Thread""]
        IG_Carousel[""Instagram Carousel""]
        IG_Reel[""Instagram Reel""]
        Shorts[""YouTube Shorts""]
        TikTok[""TikTok""]
    end

    Blog --> Extract
    Video --> Extract
    Webinar --> Extract
    Extract --> Workflow
    Workflow --> OutputFormats
    OutputFormats --> LI_Post
    OutputFormats --> LI_Carousel
    OutputFormats --> X_Thread
    OutputFormats --> IG_Carousel
    OutputFormats --> IG_Reel
    OutputFormats --> Shorts
    OutputFormats --> TikTok
```
Sources: [skills/social/SKILL.md:110-162]()

## Social Listening & Engagement Triage

Defined in `references/listening.md`, the daily triage loop processes public APIs via zero-dependency `curl` execution models to surface top engagement opportunities [skills/social/references/listening.md:1-171]().

### Scoring Rubric & Comment Tiers
Posts are scored 1–10 across five metrics: **ICP fit (2x)**, **Intent signal (2x)**, **Reach potential (1x)**, **Comment opportunity (2x)**, and **Recency (1x)** [skills/social/references/listening.md:56-67](). Comments are categorized into three quality tiers ranging from relationship builders (Tier 1) to light touches (Tier 3) [skills/social/references/listening.md:84-103]().

Sources: [skills/social/references/listening.md:1-171]()

## Skill Evals

The evaluation harness in `skills/social/evals/evals.json` validates agent behavior across content strategies, platform thread generation, repurposing tasks, and engagement diagnostics.

```mermaid
graph TD
    subgraph "EvalScenarios"
        E1[""Eval 1: LinkedIn Strategy""]
        E2[""Eval 2: Twitter Thread""]
        E3[""Eval 3: Blog Repurposing""]
        E4[""Eval 4: Low Engagement Diagnosis""]
        E5[""Eval 5: Reverse-Engineering""]
        E6[""Eval 6: Email Sequence Cross-Check""]
        E7[""Eval 7: LinkedIn Carousel""]
    end

    subgraph "AgentExpectations"
        CheckProductMarketing[""Check product-marketing.md""]
        ContentPillars[""Establish Content Pillars""]
        PlatformGuidance[""Apply Platform Guidance""]
        HookFormulas[""Provide Hook Formulas""]
        RepurposingSystem[""Apply Repurposing System""]
        EngagementStrategy[""Include Engagement Routine""]
        CrossReferenceEmails[""Defer to Emails Skill""]
        CarouselFrameworks[""Apply Carousel Frameworks""]
    end

    E1 --> CheckProductMarketing
    E1 --> ContentPillars
    E1 --> PlatformGuidance
    E1 --> HookFormulas
    E1 --> EngagementStrategy

    E2 --> HookFormulas
    E2 --> PlatformGuidance

    E3 --> RepurposingSystem

    E4 --> EngagementStrategy
    E4 --> HookFormulas

    E5 --> RepurposingSystem

    E6 --> CrossReferenceEmails

    E7 --> CarouselFrameworks
    E7 --> PlatformGuidance
```
Sources: [skills/social/evals/evals.json:1-98]()

## Related Skills
*   **content-strategy**: For overarching topical planning. [skills/social/SKILL.md:3]()
*   **ad-creative**: For paid social asset production. [skills/social/SKILL.md:3]()
*   **public-relations**: For earned media strategies. [skills/social/SKILL.md:3]()
*   **copywriting**: For long-form editorial rules and AI-tells blacklist. [skills/social/SKILL.md:130]()
*   **emails**: For lifecycle email sequencing tasks. [skills/social/evals/evals.json:81-86]()

Sources: [skills/social/SKILL.md:3](), [skills/social/SKILL.md:130](), [skills/social/evals/evals.json:81-86]()

---

