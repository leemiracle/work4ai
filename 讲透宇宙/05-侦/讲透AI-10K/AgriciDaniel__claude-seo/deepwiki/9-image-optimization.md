<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 9 Image Optimization · fetched 2026-11-19 -->

# Image Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/seo-google/SKILL.md](skills/seo-google/SKILL.md)
- [skills/seo-images/SKILL.md](skills/seo-images/SKILL.md)
- [skills/seo-maps/SKILL.md](skills/seo-maps/SKILL.md)
- [skills/seo-page/SKILL.md](skills/seo-page/SKILL.md)
- [skills/seo-programmatic/SKILL.md](skills/seo-programmatic/SKILL.md)
- [skills/seo-schema/SKILL.md](skills/seo-schema/SKILL.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the image optimization and generation architecture within `claude-seo`, accessible primarily through the `/seo images <url>` command and the `seo-images` sub-skill. The system analyzes images for on-page SEO, file performance, responsive attributes, modern formatting, and metadata compliance, while coordinating with specialized capabilities like format conversion and AI asset generation.

Image optimization directly intersects with performance analysis and Core Web Vitals. For detailed coverage of specific sub-topics, refer to the child pages:
- For WebP/AVIF selection, picture elements, and ImageObject schema, see [Image Format Strategy](#9.1).
- For lazy loading, `fetchpriority`, LCP hero optimization, and IPTC AI labeling, see [Image Loading and Performance](#9.2).
- For Gemini MCP tools, prompt engineering, and the banana extension, see [AI Image Generation (seo-image-gen)](#9.3).

Sources: [skills/seo-images/SKILL.md:1-17]()

---

## Image Optimization Architecture

The image optimization system spans crawling, heuristic checks, format evaluation, and integration with generation extensions.

### High-Level Image Processing Flow

```mermaid
graph TB
    CLI["Claude Code CLI<br/>/seo images &lt;url&gt;"]
    MainSkill["Main SEO Skill<br/>seo-images"]
    
    subgraph "Core Analysis Modules"
        FormatCheck["Format & Size Evaluation<br/>skills/seo-images/SKILL.md"]
        LoadingCheck["Loading Strategy & CLS<br/>skills/seo-images/SKILL.md"]
    end
    
    subgraph "Child Subsystems"
        FormatStrategy["9.1 Image Format Strategy"]
        LoadingPerf["9.2 Image Loading & Performance"]
        GenAgent["9.3 AI Image Generation"]
    end
    
    CLI --> MainSkill
    MainSkill --> FormatCheck
    MainSkill --> LoadingCheck
    
    FormatCheck -.-> FormatStrategy
    LoadingCheck -.-> LoadingPerf
    MainSkill -.-> GenAgent
```

**Analysis:** The `seo-images` skill coordinates core checks on alt text, file sizes, and responsive attributes, delegating specialized technical recipes and generation workflows to its designated child modules.

Sources: [skills/seo-images/SKILL.md:1-17](), [skills/seo-images/SKILL.md:21-167]()

---

## Analysis Categories and Summary

The system evaluates images across several foundational categories to ensure accessibility, search ranking potential, and minimal layout shift.

### Core Analysis Checks

| Category | Key Metrics / Rules | Target Thresholds |
|----------|-------------------|-------------------|
| **Alt Text** | Presence, length, descriptiveness | 10-125 characters, no keyword stuffing |
| **File Size** | Categorized payload checks | Thumbnails <50KB, Content <100KB, Hero <200KB |
| **Format** | Modern codecs vs legacy fallbacks | WebP/AVIF preferred over JPEG/PNG |
| **Loading** | Native vs JS lazy-loaders | `loading="lazy"` below fold, eager above fold |
| **CLS Prevention** | Explicit sizing or aspect ratios | `width`/`height` or `aspect-ratio` CSS |

**Analysis:** Images are audited against tiered size limits and best-practice attributes to prevent performance degradation and maximize image SERP visibility.

Sources: [skills/seo-images/SKILL.md:21-167]()

---

## Image Format Strategy

The system evaluates image formats to balance visual fidelity with modern compression standards, favoring WebP and AVIF over legacy JPEG and PNG formats. It verifies the presence of responsive `<picture>` element fallbacks and structured data markup.

For comprehensive details on WebP/AVIF selection, picture element implementations, ImageMagick conversion recipes, and ImageObject schema integration, see [Image Format Strategy](#9.1).

Sources: [skills/seo-images/SKILL.md:51-79]()

---

## Image Loading and Performance

Loading strategy directly dictates Core Web Vitals performance, particularly Largest Contentful Paint (LCP) and Cumulative Layout Shift (CLS). The analyzer detects native attributes (`loading="lazy"`, `fetchpriority="high"`, `decoding="async"`) alongside complex JavaScript-driven lazy loaders.

For detailed guidelines on LCP hero optimization, decoding priorities, and IPTC TrainedAlgorithmicMedia labeling via `iptc_ai_label.py`, see [Image Loading and Performance](#9.2).

Sources: [skills/seo-images/SKILL.md:94-141](), [skills/seo-images/SKILL.md:107-123]()

---

## AI Image Generation (seo-image-gen)

When creating or supplementing visual assets for SEO campaigns, the system integrates with the `seo-image-gen` skill and banana extension. This subsystem leverages Gemini MCP tools, safety filters, prompt templates, and cost tracking to produce production-ready visual assets.

For complete documentation on prompt engineering, cost guardrails, and post-processing workflows, see [AI Image Generation (seo-image-gen)](#9.3).

Sources: [skills/seo-images/SKILL.md:1-17]()

---

