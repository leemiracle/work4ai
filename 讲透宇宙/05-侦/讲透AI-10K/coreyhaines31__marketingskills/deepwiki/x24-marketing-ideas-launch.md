<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Marketing Ideas & Launch · fetched 2026-11-19 -->

# Marketing Ideas & Launch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cold-email/evals/evals.json](skills/cold-email/evals/evals.json)
- [skills/competitor-profiling/SKILL.md](skills/competitor-profiling/SKILL.md)
- [skills/competitor-profiling/references/templates.md](skills/competitor-profiling/references/templates.md)
- [skills/competitor-profiling/references/tool-reference.md](skills/competitor-profiling/references/tool-reference.md)
- [skills/launch/SKILL.md](skills/launch/SKILL.md)
- [skills/launch/evals/evals.json](skills/launch/evals/evals.json)
- [skills/launch/references/shipped-changes.md](skills/launch/references/shipped-changes.md)
- [skills/marketing-ideas/SKILL.md](skills/marketing-ideas/SKILL.md)
- [skills/marketing-loops/evals/evals.json](skills/marketing-loops/evals/evals.json)
- [skills/prospecting/evals/evals.json](skills/prospecting/evals/evals.json)
- [skills/sales-enablement/evals/evals.json](skills/sales-enablement/evals/evals.json)
- [skills/social/SKILL.md](skills/social/SKILL.md)
- [skills/social/references/listening-sources-template.md](skills/social/references/listening-sources-template.md)
- [skills/social/references/listening.md](skills/social/references/listening.md)

</details>



This page documents the `marketing-ideas` and `launch` skills, which provide frameworks for generating marketing tactics and planning product releases. The `marketing-ideas` skill offers a library of 139 marketing tactics, categorized by stage, budget, and timeline, while the `launch` skill guides users through planning product launches, feature announcements, and release strategies using the ORB (Owned, Rented, Borrowed) framework and a phased approach.

## Marketing Ideas (Skill: `marketing-ideas`)

The `marketing-ideas` skill serves as a comprehensive library of marketing tactics for SaaS and software products. It helps users brainstorm and select relevant strategies based on their product, audience, stage, and resources.

### Skill Metadata and Trigger Patterns

The `marketing-ideas` skill is defined by its `SKILL.md` file, which includes metadata for identification and a `description` field for trigger matching.

```yaml
---
name: marketing-ideas
description: "When the user needs marketing ideas, inspiration, or strategies for their SaaS or software product. Also use when the user asks for 'marketing ideas,' 'growth ideas,' 'how to market,' 'marketing strategies,' 'marketing tactics,' 'ways to promote,' 'ideas to grow,' 'what else can I try,' 'I don't know how to market this,' 'brainstorm marketing,' or 'what marketing should I do.' Use this as a starting point whenever someone is stuck or looking for inspiration on how to grow. For specific channel execution, see the relevant skill (ads, social, emails, etc.)."
metadata:
  version: 2.0.2
---
```
Sources: [skills/marketing-ideas/SKILL.md:1-6]()

### Core Functionality and Data Flow

The skill's primary function is to provide tailored marketing ideas. It first checks for existing product marketing context and then asks clarifying questions if needed.

```mermaid
graph TD
    A[User asks for marketing ideas] --> B{Check for .agents/product-marketing.md};
    B -- Yes --> C[Read product marketing context];
    B -- No --> D[Ask clarifying questions: product, audience, stage, goals, budget, team, past efforts, competitor tactics];
    C --> E[Suggest 3-5 relevant ideas based on context];
    D --> E;
    E --> F[Provide implementation details for chosen ideas];
    F --> G[Output: Idea name, Why it fits, How to start, Expected outcome, Resources needed];
```
Sources: [skills/marketing-ideas/SKILL.md:14-16](), [skills/marketing-ideas/SKILL.md:17-22](), [skills/marketing-ideas/SKILL.md:143-152]()

### Idea Categorization and Implementation Tips

The skill organizes its 139 ideas into categories and provides guidance based on the product's stage, budget, and timeline.

**Ideas by Category (Quick Reference):**

| Category          | Ideas | Examples                                    |
| :---------------- | :---- | :------------------------------------------ |
| Content & SEO     | 1-10  | Programmatic SEO, Glossary marketing        |
| Competitor        | 11-13 | Comparison pages, Marketing jiu-jitsu       |
| Free Tools        | 14-22 | Calculators, Generators, Chrome extensions  |
| Paid Ads          | 23-34 | LinkedIn, Google, Retargeting, Podcast ads  |
| Social & Community| 35-44 | LinkedIn audience, Reddit marketing         |
| Email             | 45-53 | Founder emails, Onboarding sequences        |
| Partnerships      | 54-64 | Affiliate programs, Integration marketing   |
| Events            | 65-72 | Webinars, Conference speaking               |
| PR & Media        | 73-76 | Press coverage, Documentaries               |
| Launches          | 77-86 | Product Hunt, Lifetime deals, Giveaways     |
| Product-Led       | 87-96 | Viral loops, Powered-by marketing           |
| Content Formats   | 97-109| Podcasts, Courses, Annual reports           |
| Unconventional    | 110-122| Awards, Challenges, Guerrilla marketing     |
| Platforms         | 123-130| App marketplaces, Review sites, YouTube     |
| International     | 131-132| Expansion, Price localization               |
| Developer         | 133-136| DevRel, Certifications                      |
| Audience-Specific | 137-139| Referrals, Podcast tours, Customer language |

Sources: [skills/marketing-ideas/SKILL.md:26-46]()

**Implementation Tips:**

*   **By Stage**: Pre-launch, Early stage, Growth stage, Scale.
*   **By Budget**: Free, Low budget, Medium budget, High budget.
*   **By Timeline**: Quick wins, Medium-term, Long-term.

Sources: [skills/marketing-ideas/SKILL.md:56-111]()

### Related Skills

The `marketing-ideas` skill frequently cross-references other skills for detailed execution.

*   `marketing-plan`: For comprehensive plans instead of standalone ideas.
*   `programmatic-seo`: For scaling SEO content.
*   `competitors`: For comparison pages.
*   `reverse-engineer-marketing`: For ideas drawn from competitor growth.
*   `emails`: For email marketing tactics.
*   `free-tools`: For engineering as marketing.
*   `referrals`: For viral growth.

Sources: [skills/marketing-ideas/SKILL.md:166-172]()

## Launch Strategy (Skill: `launch`)

The `launch` skill provides expert guidance for planning and executing product launches, feature announcements, and release strategies. It emphasizes building momentum and converting interest into users.

### Skill Metadata and Trigger Patterns

The `launch` skill is defined by its `SKILL.md` file, including metadata and a `description` field for trigger matching.

```yaml
---
name: launch
description: "When the user wants to plan a product launch, feature announcement, or release strategy. Also use when the user mentions 'launch,' 'Product Hunt,' 'feature release,' 'announcement,' 'go-to-market,' 'beta launch,' 'early access,' 'waitlist,' 'product update,' 'how do I launch this,' 'site launch,' 'go live,' 'pre-launch QA,' 'launch checklist,' 'GTM plan,' 'we're about to ship,' 'changelog,' 'release notes,' or 'what did we ship this week.' Use this whenever someone is preparing to release something publicly. For ongoing marketing after launch, see marketing-ideas. For the offer being launched (bonuses, guarantees, scarcity, naming), see offers."
metadata:
  version: 2.2.0
---
```
Sources: [skills/launch/SKILL.md:1-6]()

### Core Philosophy and Readiness Gate

The skill promotes a philosophy of continuous launching and introduces the "SLC — Simple, Lovable, Complete" framework as a readiness gate before proceeding with launch phases.

**Core Philosophy:** Launches are continuous opportunities to capture attention and engage the audience, focusing on early user engagement, feedback, and compounding momentum.
Sources: [skills/launch/SKILL.md:19-28]()

**Readiness Gate (SLC):** Before any launch, the product must be:
*   **Simple**: Does one thing well.
*   **Lovable**: Users *want* to use it.
*   **Complete**: A whole experience for its chosen scope.
This gate prevents "Stealth Mode" (launching too late) and "Just One More Feature" (never launching).
Sources: [skills/launch/SKILL.md:105-120]()

### The ORB Framework

The ORB framework categorizes marketing channels into three types to structure launch efforts:

1.  **Owned Channels**: Direct access channels controlled by the company (e.g., email list, blog, website). These build direct relationships and compound value over time.
    Sources: [skills/launch/SKILL.md:35-58]()
2.  **Rented Channels**: Platforms providing visibility but not control (e.g., social media, app stores). Used to drive traffic to owned channels.
    Sources: [skills/launch/SKILL.md:59-82]()
3.  **Borrowed Channels**: Leveraging other audiences (e.g., guest content, collaborations, influencer partnerships). Provides instant credibility but requires converting borrowed attention into owned relationships.
    Sources: [skills/launch/SKILL.md:83-101]()

### Launch Planning and Shipped Changes

The skill provides guidance on planning launches and translating shipped code into marketing announcements.

#### Launch Planning Phases

The skill outlines a phased approach to launching, building momentum incrementally:

*   **Internal Launch**: Initial feedback from free early users.
*   **Alpha Launch**: First external validation with a landing page and individual invites.
*   **Beta Launch**: Scaling early access while generating external buzz.
*   **Early Access Launch**: Controlled expansion and quantitative data gathering.
*   **Full Launch**: Opening self-serve signups and general availability.

Sources: [skills/launch/SKILL.md:109-179]()

#### From Shipped Code to Marketing

This section details how to translate engineering changes into customer-facing marketing messages.

**Inputs for Shipped Changes:**
*   Merged PRs (titles, descriptions, linked issues)
*   Commit log (`git log --since="1 week ago"`)
*   Changed files
*   Release notes or tags
*   Feature flags (only market what's live for customers)
Sources: [skills/launch/references/shipped-changes.md:6-13]()

**Translation Process:**
1.  **Translate before writing**: Convert engineering changes into customer benefits ("You can now \_\_\_").
2.  **Group by Tier**: Categorize changes as Major, Medium, or Minor based on impact, determining the marketing output.
    *   **Major**: New capability, new plan, big workflow change. Output: Changelog + blog post + email + social + in-app.
    *   **Medium**: New integration, notable UX improvement, performance gain. Output: Changelog + targeted email or in-app + one social post.
    *   **Minor**: Fixes, polish, small additions. Output: Changelog only, batched.
3.  **Ground every claim**: Base statements on actual changes, avoid inventing customer results.
4.  **Watch for marketing that just became wrong**: Identify existing claims (on site, docs, ads) that are contradicted by new changes.
5.  **New content opportunities**: Identify new search demand or comparison opportunities created by new features.
Sources: [skills/launch/references/shipped-changes.md:17-42]()

**Weekly Digest Format:**
The skill suggests a structured markdown output for weekly shipped changes, including customer-facing descriptions, changelog entries, draft marketing materials (blog, email, social, in-app), pages to update, and new content opportunities.
Sources: [skills/launch/references/shipped-changes.md:45-73]()

**Writing the Drafts:**
*   **Changelog**: Concise, customer-facing, past/present tense.
*   **Blog post (major only)**: Problem, change, how to use, target audience. References `copywriting` skill.
*   **Email**: Lead with change, one CTA. References `emails` skill.
*   **Social**: Concrete detail, screenshot/clip. References `social` skill.
Sources: [skills/launch/references/shipped-changes.md:77-83]()

### Site Launch QA

While not explicitly detailed in the provided `SKILL.md` for `launch`, the concept of "pre-launch QA" is mentioned as a trigger. This implies a component or a workflow within the skill that addresses quality assurance before a site goes live.

Sources: [skills/launch/SKILL.md:3]()

### Related Skills and Dependencies

The `launch` skill integrates with or defers to several other skills for specialized tasks.

| Skill / Asset | Purpose | File Reference |
| :--- | :--- | :--- |
| `product-marketing.md` | Provides foundational product and market context | [skills/launch/SKILL.md:15]() |
| `offers` | Used for designing the actual "thing" being sold (bonuses, guarantees) | [skills/launch/SKILL.md:3]() |
| `marketing-ideas` | Provides tactical ideas for ongoing marketing post-launch | [skills/launch/SKILL.md:3]() |
| `copywriting` | Referenced for writing blog posts and other marketing copy | [skills/launch/references/shipped-changes.md:80]() |
| `emails` | Referenced for drafting email announcements | [skills/launch/references/shipped-changes.md:81]() |
| `social` | Referenced for drafting social media posts | [skills/launch/references/shipped-changes.md:82]() |
| `introw` (Tool) | Integrated for managing deal registration and commissions for borrowed channels | [skills/launch/SKILL.md:96]() |
| `marketing-loops` | Referenced for claim-drift loop (watching for outdated marketing claims) | [skills/launch/references/shipped-changes.md:39]() |
| `content-strategy` | Referenced for adding new content opportunities to the backlog | [skills/launch/references/shipped-changes.md:42]() |
| `competitors` | Referenced for adding new comparison page opportunities to the backlog | [skills/launch/references/shipped-changes.md:42]() |

Sources: [skills/launch/SKILL.md:1-6](), [skills/launch/SKILL.md:96](), [skills/launch/references/shipped-changes.md:39](), [skills/launch/references/shipped-changes.md:42](), [skills/launch/references/shipped-changes.md:80-82]()

---

