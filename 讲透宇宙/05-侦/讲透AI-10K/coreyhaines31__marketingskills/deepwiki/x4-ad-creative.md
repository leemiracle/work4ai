<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Ad Creative · fetched 2026-11-19 -->

# Ad Creative

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/regression-tests.yml](.github/workflows/regression-tests.yml)
- [skills/ad-creative/SKILL.md](skills/ad-creative/SKILL.md)
- [skills/ad-creative/assets/creative-review-template.html](skills/ad-creative/assets/creative-review-template.html)
- [skills/ad-creative/evals/evals.json](skills/ad-creative/evals/evals.json)
- [skills/ad-creative/references/creative-review-page.md](skills/ad-creative/references/creative-review-page.md)
- [skills/ad-creative/references/creative-roadmap.md](skills/ad-creative/references/creative-roadmap.md)
- [skills/ad-creative/references/generative-tools.md](skills/ad-creative/references/generative-tools.md)
- [skills/ad-creative/references/hook-system.md](skills/ad-creative/references/hook-system.md)
- [skills/ad-creative/references/imessage-video-ads.md](skills/ad-creative/references/imessage-video-ads.md)
- [skills/ad-creative/references/short-form-video-specs.md](skills/ad-creative/references/short-form-video-specs.md)
- [skills/ad-creative/references/static-ad-templates.md](skills/ad-creative/references/static-ad-templates.md)
- [skills/ads/references/meta-andromeda-playbook.md](skills/ads/references/meta-andromeda-playbook.md)
- [skills/ai-seo/references/agent-defaults.md](skills/ai-seo/references/agent-defaults.md)
- [skills/marketing-psychology/evals/evals.json](skills/marketing-psychology/evals/evals.json)
- [tests/assets/creative-review-images.test.cjs](tests/assets/creative-review-images.test.cjs)

</details>



## Purpose and Scope

The `ad-creative` skill provides knowledge and frameworks for generating, iterating, and scaling ad creative (headlines, descriptions, primary text, images, and videos) for paid advertising platforms. This skill covers **ad copy generation** with platform-specific character limits, **ad visual production** using generative AI tools (image, video, voice), and **advanced video formats** like iOS-native reveals and code-based rendering with Remotion.

For overall campaign strategy, audience targeting, and budget allocation, see [Paid Ads Strategy](4.6.1). For landing page copy where ad traffic converts, see [Copywriting](4.4.1). For tracking ad performance, see [Analytics Tracking](4.7.1).

**Sources:** [skills/ad-creative/SKILL.md:1-6](), [skills/ad-creative/SKILL.md:10-10]()

---

## Skill Structure and Operational Modes

The `ad-creative` skill is organized into four distinct operational modes that transition from initial concepting to scaled, data-driven production.

**Operational Modes Diagram**
```mermaid
graph TD
    MODE1["Mode 1: Generate from Scratch<br/>SKILL.md:51-53"]
    MODE2["Mode 2: Iterate from Data<br/>SKILL.md:54-62"]
    MODE3["Mode 3: Scaled Static Batches<br/>SKILL.md:63-65"]
    MODE4["Mode 4: Strategy Loop<br/>SKILL.md:66-68"]

    MODE1 -->|Performance Data| MODE2
    MODE2 -->|Winning Patterns| MODE3
    MODE3 -->|Account Scaling| MODE4
    MODE4 -->|Roadmap Briefs| MODE1
```

### The Four Operational Modes

| Mode | Purpose | Key Artifacts |
| :--- | :--- | :--- |
| **Mode 1: Generate from Scratch** | Creating initial ad creative without prior performance data. | Platform-specific RSA/Feed copy sets. |
| **Mode 2: Iterate from Data** | Analyzing winners/losers (CTR, CVR, ROAS) to generate variations of winning themes. | Iteration reports, "Double-down" copy sets. |
| **Mode 3: Scaled Batches** | High-volume production (e.g., 50 concepts) using a **Grounded Inputs** corpus. | [creative-review-page.md](), [static-ad-templates.md]() |
| **Mode 4: Strategy Loop** | Deciding *which* ads to make before making them using the [creative-roadmap.md](). | `roadmap.md`, `retros/YYYY-MM.md`, hook matrix. |

**Sources:** [skills/ad-creative/SKILL.md:49-68](), [skills/ad-creative/references/creative-roadmap.md:1-7]()

---

## Grounded Inputs System

A core requirement for scaled production (Mode 3) is the maintenance of a **Grounded Inputs** corpus. This prevents ungrounded "hallucinated" generation by forcing the AI to trace every concept to real source material.

**Grounded Data Flow**
```mermaid
graph LR
    subgraph "Input Corpus (.agents/ad-creative/inputs/)"
        WIN["winning-ads/<br/>Top 10-20 screenshots"]
        REV["reviews/<br/>G2, Trustpilot, App Store .md"]
        COM["comments/<br/>Ad campaign objections/praise"]
        BRAND["brand/<br/>Voice doc, hex, logo"]
    end

    subgraph "Mode 3 Logic"
        GROUND["Grounding Rules<br/>SKILL.md:89-94"]
        TEMPLATES["Static Templates<br/>static-ad-templates.md"]
    end

    WIN --> GROUND
    REV --> GROUND
    COM --> GROUND
    GROUND --> TEMPLATES
    TEMPLATES --> BATCH["Output: Scaled Batch<br/>(Every concept cites its source)"]
```

**Grounding Rules:**
* Every concept must cite its source (which specific review or comment it traces to) [[skills/ad-creative/SKILL.md:90-90]]().
* No invented claims, stats, or testimonials are permitted [[skills/ad-creative/SKILL.md:91-91]]().
* Inputs must decay: `winning-ads` are refreshed as new ads scale, and `reviews` are refreshed monthly [[skills/ad-creative/SKILL.md:93-93]]().

**Sources:** [skills/ad-creative/SKILL.md:71-95](), [skills/ad-creative/references/static-ad-templates.md:9-21]()

---

## iOS-Native Reveal Video Ads

The skill documents a family of 9:16 social-native video formats that recreate iOS surfaces (iMessage, ChatGPT, Notes, AirDrop) to reveal a brand or promo code conversationally.

### Reveal Formats Catalog

| Format | The Hook | The Reveal | File Reference |
| :--- | :--- | :--- | :--- |
| **iMessage Reveal** | A screenshot of a result (e.g., sleep score) sent to a friend. | Friend asks "what app is that?"; brand revealed in reply. | [skills/ad-creative/references/imessage-video-ads.md:43-51]() |
| **ChatGPT Reveal** | A prompt asking for a solution to a specific pain point. | ChatGPT suggests the product/tool as the answer. | [skills/ad-creative/references/imessage-video-ads.md:118-121]() |
| **Apple Notes Reveal** | A "checklist" or "brain dump" note showing a transformation. | A cursor highlights the brand as the key to the list. | [skills/ad-creative/references/imessage-video-ads.md:122-125]() |
| **AirDrop Reveal** | **New (v2.8.0)**: An incoming AirDrop request notification. | User taps "Accept" to reveal the brand/offer asset. | [skills/ad-creative/references/imessage-video-ads.md:126-129]() |

**Reveal Ad Anatomy**
```mermaid
sequenceDiagram
    participant UI as "iOS Surface (HTML/CSS)"
    participant SFX as "Audio (SFX + VO)"
    participant User as "Viewer"

    Note over UI, SFX: 0:00 - Hook attachment lands
    UI->>User: Renders screenshot/notification
    SFX->>User: Play "Message Sent" SFX (450ms)
    
    Note over UI, SFX: 0:06 - The Reveal Question
    UI->>User: "what app is that??"
    UI->>User: Typing indicator...
    
    Note over UI, SFX: 0:12 - The Brand Pitch
    UI->>User: Brand name bubble + Promo Code
    SFX->>User: Play "Message Received" SFX
    
    Note over UI, SFX: 0:18 - End Card
    UI->>User: 300ms crossfade to static logo/CTA
```

**Sources:** [skills/ad-creative/references/imessage-video-ads.md:1-129]()

---

## The Creative Strategy Loop (Mode 4)

Mode 4 implements the **Creative Strategy Loop**, which uses account performance, customer language, and external organic signals to maintain a prioritized roadmap.

### The Roadmap Artifact (`roadmap.md`)
The roadmap categorizes concepts into three horizons:
1. **Icebox**: Every concept with evidence tier and source attached.
2. **This Quarter**: 2-4 strategic themes ("bets").
3. **This Month**: The active slate with assigned **Production Tiers** (T1 Iteration, T2 Remix, T3 Production).

**Strategy Branching Logic**
```mermaid
graph TD
    STATE{Account State?}
    STATE -->|Exploration| WIDE["Go WIDE, not deep<br/>Net-new concepts<br/>creative-roadmap.md:50-55"]
    STATE -->|Scaling| DEEP["Go DEEP on winners<br/>Visual variations of hits<br/>creative-roadmap.md:56-60"]
    
    WIDE --> ROADMAP["Roadmap: Evidence-Ranked<br/>(Tiers 1-6)"]
    DEEP --> ROADMAP
```

**Sources:** [skills/ad-creative/references/creative-roadmap.md:1-82]()

---

## Creative Review Page (v2.8.8)

The Creative Review Page is a self-contained HTML artifact (`assets/creative-review-template.html`) used to present generated concepts for stakeholder approval. It renders mockups from a JSON data block.

### Key Features
*   **In-Feed Previews**: Shows how ads look on Instagram/Facebook feeds.
*   **Frame-by-Frame Storyboard**: Breaks carousels into narrative arcs (Hook, Problem, Mechanism, Results, Ask).
*   **Grounding Disclosure**: A required block stating exactly which assets are real vs. illustrative.
*   **Concept Tabs**: Allows stakeholders to toggle between strategic angles.

**Data Flow: JSON to Mockup**
```mermaid
graph LR
    JSON["JSON Data Block<br/>(id='review-data')"] --> RENDER["Review Template Engine<br/>(assets/creative-review-template.html)"]
    RENDER --> TABS["Concept Tabs<br/>(Angle + Tagline)"]
    RENDER --> MOCKUP["In-Feed Mockup<br/>(Platform + Handle toggle)"]
    RENDER --> STORY["Storyboard<br/>(Frame labels + Prompts)"]
```

**Sources:** [skills/ad-creative/references/creative-review-page.md:1-83](), [skills/ad-creative/assets/creative-review-template.html:1-108]()

---

## Platform Specifications

The skill enforces strict character limits across five major platforms to prevent truncation.

| Platform | Headline | Description | Primary/Intro Text |
| :--- | :--- | :--- | :--- |
| **Google RSA** | 30 chars (up to 15) | 90 chars (up to 4) | N/A |
| **Meta** | 40 chars (rec) | 30 chars (rec) | 125 chars (visible) |
| **LinkedIn** | 70 chars (rec) | 100 chars (rec) | 150 chars (rec) |
| **TikTok** | 40 chars (name) | N/A | 80-100 chars |
| **Twitter/X** | 70 chars (card) | N/A | 280 chars |

**Sources:** [skills/ad-creative/SKILL.md:97-137](), [skills/ad-creative/evals/evals.json:25-27]()

---

## Generative Tools and Remotion

The skill provides a selection matrix for AI tools and code-based video frameworks.

### Tool Selection Matrix
*   **Image Generation**: **Ideogram** (90% text accuracy), **Flux** (8-image reference for product consistency), **Nano Banana Pro** (native editing).
*   **Video Generation**: **Veo 3.1** (native audio/vertical), **Kling** (3-minute cinematic), **Runway Gen-4** (character consistency).
*   **Code-Based Video**: **Remotion** for templated, data-driven video ads at scale.

**Motion Video Ad Pipeline**
```mermaid
graph LR
    CONCEPT["Concept Beat Sheet"] --> STILLS["Poster Stills<br/>(Nano Banana / Flux)"]
    STILLS --> MOTION["Animate Stills<br/>(Veo / Kling / Runway)"]
    MOTION --> AUDIO["VO + Captions<br/>(ElevenLabs + Whisper)"]
    AUDIO --> ASSEMBLE["Final Assemble<br/>(ffmpeg / Remotion)"]
```

**Sources:** [skills/ad-creative/references/generative-tools.md:7-22](), [skills/ad-creative/references/motion-video-ads.md:22-44]()

---

## Static Ad Templates (Unicorn Scaler Tiering)

The `static-ad-templates.md` reference provides structural templates for static (image) ad creative, categorized by a **Unicorn Scaler Tiering** system (S-F). This system, derived from Dara Denney's ranking of Meta creative formats, helps prioritize templates based on their ability to scale into net-new cold audiences versus converting mid-funnel traffic.

### Tiering System
*   **Unicorn Scalers (S/A)**: Reliably scale into cold, net-new audiences. These are prioritized for fresh reach.
*   **Supporting Cast (B/C)**: Primarily convert mid-funnel audiences. These are valuable for warm traffic and retargeting.
*   **Decayed (D-F)**: Formats that have fatigued, carry compliance risks, or no longer convert effectively.

**Static Ad Template Examples**

| Template Name | Tier | Role | Structure | Copy Slot | Source From |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Headline Statement** | B | Mid-funnel supporting cast | Bold one-line claim, product hero shot, minimal background. | One specific claim to stop scroll. | Strongest winning-ad hook or repeated benefit in reviews. |
| **Us vs. Them** | B | Mid-funnel supporting cast | Two columns, check/cross marks, your side visually alive. | Comparison rows with real differentiators. | Reviews mentioning switching, or competitor comments. |
| **Stat Callout** | C | Situational supporting cast | Giant stat, one line of context, product/logo anchor. | A real, defensible number. | Case studies, product analytics, survey data. |
| **Review Card** | E | Decayed | Looks like a native review UI (G2, Trustpilot, Amazon). | A real review, verbatim. | `inputs/reviews/` verbatim (with permission). |
| **Testimonial Stack** | E | Decayed | Three short rows: photo + name + one-line quote each. | Three quotes covering *different* objections/benefits. | `inputs/reviews/` verbatim. |

**Sources:** [skills/ad-creative/references/static-ad-templates.md:1-92]()

---

## Short-Form Video Specs and Safe Zones

The `short-form-video-specs.md` reference outlines the technical specifications and creative formats for vertical video content on platforms like TikTok, Reels, and Shorts. This ensures creative survives contact with the feed by adhering to platform UI constraints.

### Vertical Video Specification
*   **Canvas**: `1080x1920 (9:16)`, `30fps`, `MP4`. Footage is center-cropped to fill.
*   **Safe Zones**: Critical for ensuring text and key visuals are not covered by platform UI elements.
    *   **Top**: 220px clear (TikTok tabs + IG account row)
    *   **Bottom**: 500px clear (Caption / music / CTA stack)
    *   **Left/Right**: 180px clear (Symmetry, action rail)
    *   **Result**: A `720x1200` centered text band, from `y=220` to `y=1420`.
*   **Caption Style**: White fill, black outline, no background pill (classic TikTok look). Captions are static and auto-size to fit the safe band.
*   **Audio Defaults**: Mute clip audio by default, use one music track. Fade music out over final ~0.8s. Decision to bake in music vs. use in-app trending sounds depends on organic vs. paid strategy.
*   **Determinism**: For programmatic generation (e.g., Remotion, HyperFrames), renders must be reproducible (no `Date.now()`, `Math.random()`, or network fetches at render time).

### Creator Format Library
The library categorizes UGC- and creator-driven short-form formats by their **Unicorn Scaler Tier** (S-F) and provides structural guidance.

| Format | Tier | Shape | When to Use | Key Mechanic |
| :--- | :--- | :--- | :--- | :--- |
| **Reaction + Demo (hard cut)** | A | Creator reaction clip with hook caption → hard cut to app/product demo. | Genuine creator reaction + crisp demo. Workhorse UGC for apps. | Hard cut delivers payoff. |
| **"No Yapping" Split-Screen Tutorial** | B | Silent, fast tutorial. Fullscreen intro → 50/50 split (typing/action \| live result). | How-to where *showing* beats *narrating*. High-intent audience. | Silence is selling point; captions carry steps. |
| **Greenscreen Reaction** | A | Fullscreen video + creator cutout overlay reacting/narrating. | Reacting to underlying content (screen recording, another post). | Creator cutout composited on top. |

**Sources:** [skills/ad-creative/references/short-form-video-specs.md:1-86]()

---

## Hook System and Creative Roadmap

The `hook-system.md` reference provides a complete system for generating, diagnosing, and iterating hooks, which are the highest-leverage unit of paid creative work. This system is integrated into all four operational modes of the `ad-creative` skill.

### Hook Components
In video, a hook is the simultaneous combination of:
*   **Visual action**: What is literally happening on screen in seconds 0-3.
*   **Spoken line**: The first words of voiceover or dialogue.
*   **Caption text**: On-screen header/overlay text.
The "no-duplication rule" states that these three components must complement, never repeat [[skills/ad-creative/references/hook-system.md:19-20]]().

### Generation Pipeline
Hooks are generated top-down through a structured pipeline:
1.  **Segment**: Specific buyer slice with a shared situation.
2.  **Motivation**: Single pain, desire, or objection in *their* words (from Grounded Inputs).
3.  **Format**: Delivery vehicle (e.g., street interview, screen recording).
4.  **Hook**: Write the three components for the segment × motivation × format cell.

This pipeline produces a **hook matrix** to ensure coverage and diversity across segments and motivations [[skills/ad-creative/references/hook-system.md:39-45]]().

### Hook Opening Moves
A menu of proven opening structures to cycle through, such as:
*   **Curiosity gap**: Withhold the noun.
*   **Bold claim**: A specific, falsifiable statement.
*   **First-person confession**: "I was doing [common thing] completely wrong."
*   **Contrast / before-after**: Two states shown or named.
*   **Relatability / POV**: Mirror a hyper-specific situation.
*   **Question**: Ask the exact question the buyer types into search.
*   **Proof-first**: Lead with the receipt (result screenshot, stat).

### Diagnostic Funnel
The diagnostic funnel helps identify which part of an ad is underperforming:

| Stage | Metric | Problem Area | Fix |
| :--- | :--- | :--- | :--- |
| **Stop** | Thumbstop / 3-sec view rate | **Visual action** (and caption) | New visual opening. |
| **Stay** | Hold rate (3s → 15s / 50% view) | **The on-ramp** (what follows the hook) | Rework seconds 3-15. |
| **Click** | CTR | Desire/offer clarity mid-ad | Sharpen promise, CTA, or proof. |
| **Convert** | CVR post-click | Congruence (page doesn't continue ad) | Fix landing page or claim (per `cro` skill). |

This funnel enforces two rules: a great thumbstop is not a great ad, and only one component should be changed per iteration [[skills/ad-creative/references/hook-system.md:84-87]]().

**Sources:** [skills/ad-creative/references/hook-system.md:1-91]()

---

