<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/instagram-agent-skill · page 2 Content Creation Skills · fetched 2026-12-01 -->

# Content Creation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-carousel/SKILL.md](skills/ig-carousel/SKILL.md)
- [skills/ig-reel/SKILL.md](skills/ig-reel/SKILL.md)

</details>



## Overview and Scope

The generation-side skills within the `instagram-agent-skill` pack convert raw ideas into structured, platform-optimized publishing assets (reels, carousels, stories, captions, and repurposed derivatives) without executing direct posting APIs. These skills operate as structured prompting and local utility pipelines that govern hook formulation, typographic pacing, slide topology, and formatting constraints. 

For comprehensive technical specifications, child pages provide deep dives into individual skill mechanisms:
- Reel scripting workflows, hook formulas, and beat sheets: [ig-reel: Hooks and Beat Sheets](#2.1)
- Caption structure, linting rules, and visible window mechanics: [ig-caption: Drafting and Linting](#2.2)
- Slide sequence topology, grid cropping, and HTML generation: [ig-carousel and ig-story](#2.3)
- Media repurposing pipelines: [ig-repurpose](#2.4)

```mermaid
graph TD
    UserPrompt[""NaturalLanguage: User Prompt""] --> SlashRoute[""Slash Command Router""]
    SlashRoute --> ReelSkill[""Skill: /ig-reel""]
    SlashRoute --> CarouselSkill[""Skill: /ig-carousel""]
    ReelSkill --> HookScore[""Python Utility: hookscore.py""]
    ReelSkill --> BeatSheet[""Python Utility: beats.py""]
    CarouselSkill --> HtmlPipeline[""HTML Slide Engine: 1080x1350""]
    HookScore --> OutputBlock[""Structured Asset Output""]
    BeatSheet --> OutputBlock
    HtmlPipeline --> OutputBlock

    style UserPrompt fill:none,stroke:#000,stroke-width:1px
    style SlashRoute fill:none,stroke:#000,stroke-width:1px
    style ReelSkill fill:none,stroke:#000,stroke-width:1px
    style CarouselSkill fill:none,stroke:#000,stroke-width:1px
    style HookScore fill:none,stroke:#000,stroke-width:1px
    style BeatSheet fill:none,stroke:#000,stroke-width:1px
    style HtmlPipeline fill:none,stroke:#000,stroke-width:1px
    style OutputBlock fill:none,stroke:#000,stroke-width:1px
```

Sources: `skills/ig-reel/SKILL.md:19-24`, `skills/ig-carousel/SKILL.md:65-76`

---

## 2.1 ig-reel: Hooks and Beat Sheets

The `/ig-reel` skill transforms a raw concept into a validated short-form video script [skills/ig-reel/SKILL.md:14-24] by matching against 26 categorized hook formulas (`hooks.json`) [skills/ig-reel/SKILL.md:32-35] and executing local Python verification utilities [skills/ig-reel/SKILL.md:19-24]. Voice profiles loaded from `~/.claude/instagram/voice.md` ensure script syntax aligns with the speaker's natural cadence [skills/ig-reel/SKILL.md:27-31].

For detailed hook scoring mechanics, 26 formula categories, and beat sheet timecoding rules, see [ig-reel: Hooks and Beat Sheets](#2.1).

Sources: `skills/ig-reel/SKILL.md:12-42`

---

## 2.2 ig-caption: Drafting and Linting

Captions within the creation pipeline follow specific structural templates known as Job A (for reels and direct claims) and Job B (for carousels and supporting contexts) [skills/ig-carousel/SKILL.md:81-83]. Because Instagram truncates text past the 125-character visible window in the feed, hook positioning and line pacing are critical to earning engagement before truncation.

For complete coverage of regex linter checks, verdict states (`PASS`/`WARN`/`FAIL`), and hashtag caps, see [ig-caption: Drafting and Linting](#2.2).

Sources: `skills/ig-carousel/SKILL.md:81-83`, `skills/ig-reel/SKILL.md:90-90`

---

## 2.3 ig-carousel and ig-story

Carousels represent high-dwell interactive assets designed around step-by-step logic, framework breakdowns, or list formats [skills/ig-carousel/SKILL.md:12-23]. The architecture enforces a strict slide topology: a high-impact cover (6 words max), a stake-setting second slide, single-idea body cards, a recap slide optimized for screenshotting, and a terminal call-to-action (CTA) [skills/ig-carousel/SKILL.md:34-43]. 

To prevent clipping from profile grid cropping, files are structured at a `1080x1350` (4:5) aspect ratio [skills/ig-carousel/SKILL.md:49-65]. The build pipeline generates semantic HTML sections with `page-break-after: always` and processes them via headless renderers into exportable JPEGs or PNGs [skills/ig-carousel/SKILL.md:65-76].

```mermaid
graph LR
    CarouselInput[""Raw List/Steps Idea""] --> SlideTopo[""Slide Topology: Cover to CTA""]
    SlideTopo --> GridNorm[""Grid Constraint: 1080x1350 px""]
    GridNorm --> HtmlBuild[""HTML Render Pipeline""]
    HtmlBuild --> HumanGate[""Gate: /ig-human Verification""]
    HumanGate --> FinalFiles[""Exported Slide Deck""]

    style CarouselInput fill:none,stroke:#000,stroke-width:1px
    style SlideTopo fill:none,stroke:#000,stroke-width:1px
    style GridNorm fill:none,stroke:#000,stroke-width:1px
    style HtmlBuild fill:none,stroke:#000,stroke-width:1px
    style HumanGate fill:none,stroke:#000,stroke-width:1px
    style FinalFiles fill:none,stroke:#000,stroke-width:1px
```

For detailed slide topologies, grid safe zones, HTML templates, daily story sequencing, and DM funnel configuration, see [ig-carousel and ig-story](#2.3).

Sources: `skills/ig-carousel/SKILL.md:12-104`

---

## 2.4 ig-repurpose

The `/ig-repurpose` skill ingests long-form assets—such as podcast transcripts, long video files, or written case studies—and extracts standalone short-form building blocks. It isolates high-performing segments that can be reconfigured into standalone Reels or multi-slide carousels without diluting the core narrative.

For workflows governing transcript ingestion, extraction rules, and asset transformation matrices, see [ig-repurpose](#2.4).

Sources: None (Inferred from scoping and TOC definitions)

---

