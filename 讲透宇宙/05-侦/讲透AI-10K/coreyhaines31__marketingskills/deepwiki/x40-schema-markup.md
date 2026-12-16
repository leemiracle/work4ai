<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Schema Markup · fetched 2026-11-19 -->

# Schema Markup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/__pycache__/package_skills.cpython-312.pyc](scripts/__pycache__/package_skills.cpython-312.pyc)
- [skills/cro/SKILL.md](skills/cro/SKILL.md)
- [skills/emails/SKILL.md](skills/emails/SKILL.md)
- [skills/prospecting/references/enrichment-playbook.md](skills/prospecting/references/enrichment-playbook.md)
- [skills/schema/SKILL.md](skills/schema/SKILL.md)
- [skills/schema/evals/evals.json](skills/schema/evals/evals.json)
- [skills/schema/references/schema-examples.md](skills/schema/references/schema-examples.md)

</details>



This page documents the `schema` skill located at `skills/schema/SKILL.md`, which provides technical knowledge, JSON-LD specifications, examples, and validation workflows for adding structured data to web pages. Schema markup helps search engines and AI agents interpret page contents and enables rich results.

**Sources:** [skills/schema/SKILL.md:1-11]()

## Skill Architecture and Files

The schema skill relies on a core skill definition file, reference templates, and evaluation datasets. The diagram below bridges natural language queries to the underlying code entities in the repository.

```mermaid
graph TB
    NL["UserPrompt<br/>'Add schema to product page'"] --> SkillFile["skills/schema/SKILL.md"]
    SkillFile --> Context["ReadContext<br/>.agents/product-marketing.md"]
    SkillFile --> RefFile["LoadReference<br/>references/schema-examples.md"]
    SkillFile --> EvalsFile["VerifyEvals<br/>evals/evals.json"]
```
**Diagram: Natural Language to Code Entity Mapping for Schema Skill**

**Sources:** [skills/schema/SKILL.md:12-16](), [skills/schema/references/schema-examples.md:1-18](), [skills/schema/evals/evals.json:1-18]()

| Code Entity | File Path | Role / Description |
|---|---|---|
| Skill Definition | `skills/schema/SKILL.md` | YAML frontmatter, core principles, initial assessment, and implementation steps [skills/schema/SKILL.md:1-6](). |
| Schema Reference | `skills/schema/references/schema-examples.md` | Complete JSON-LD snippets for Organization, WebSite, Article, Product, FAQPage, etc [skills/schema/references/schema-examples.md:1-18](). |
| Evaluation Suite | `skills/schema/evals/evals.json` | Test cases, assertions, and edge-case validation scripts (e.g., Next.js escaping) [skills/schema/evals/evals.json:1-97](). |

**Sources:** [skills/schema/SKILL.md:1-6](), [skills/schema/references/schema-examples.md:1-18](), [skills/schema/evals/evals.json:1-97]()

## Core Principles

The `schema` skill enforces four core operational principles defined in [skills/schema/SKILL.md:27-48]():

1. **Accuracy First**: Schema must accurately mirror visible page content [skills/schema/SKILL.md:29-33](). Do not inject metadata for elements absent from the DOM.
2. **Use JSON-LD**: JSON-LD is the format recommended by Google and defined in [skills/schema/SKILL.md:34-38](). It resides within `<head>` or at the end of `<body>`.
3. **Follow Google Guidelines**: Adhere to supported markup types and avoid spam tactics [skills/schema/SKILL.md:39-43]().
4. **Validate Everything**: Test schema before deployment using validators and monitor Google Search Console [skills/schema/SKILL.md:44-48]().

**Sources:** [skills/schema/SKILL.md:27-48]()

## Common Schema Types & Google Feature Support

The skill catalogs standard schema.org types alongside required properties documented in [skills/schema/SKILL.md:51-65]() and exemplified in [skills/schema/references/schema-examples.md:1-16]().

| Schema Type | Use Case | Required Properties | Reference Example |
|---|---|---|---|
| `Organization` | Company homepage or about page [skills/schema/SKILL.md:55]() | `name`, `url` [skills/schema/SKILL.md:55]() | [skills/schema/references/schema-examples.md:23-41]() |
| `WebSite` | Homepage site identity [skills/schema/SKILL.md:56]() | `name`, `url` [skills/schema/SKILL.md:56]() | [skills/schema/references/schema-examples.md:49-56]() |
| `Article` | Blog posts, news [skills/schema/SKILL.md:57]() | `headline`, `image`, `datePublished`, `author` [skills/schema/SKILL.md:57]() | [skills/schema/references/schema-examples.md:65-91]() |
| `Product` | E-commerce product pages [skills/schema/SKILL.md:58]() | `name`, `image`, `offers` [skills/schema/SKILL.md:58]() | [skills/schema/references/schema-examples.md:100-125]() |
| `SoftwareApplication` | SaaS application pages [skills/schema/SKILL.md:59]() | `name`, `offers` [skills/schema/SKILL.md:59]() | [skills/schema/references/schema-examples.md:134-151]() |
| `FAQPage` | FAQ content [skills/schema/SKILL.md:60]() | `mainEntity` (Q&A array) [skills/schema/SKILL.md:60]() | [skills/schema/references/schema-examples.md:160-182]() |
| `HowTo` | Step-by-step tutorials [skills/schema/SKILL.md:61]() | `name`, `step` [skills/schema/SKILL.md:61]() | [skills/schema/references/schema-examples.md:191-218]() |
| `BreadcrumbList` | Hierarchical navigation [skills/schema/SKILL.md:62]() | `itemListElement` [skills/schema/SKILL.md:62]() | [skills/schema/references/schema-examples.md:227-251]() |

**Sources:** [skills/schema/SKILL.md:51-65](), [skills/schema/references/schema-examples.md:1-251]()

### Feature Support and Deprecations

Schema.org vocabulary validity does not guarantee Google feature eligibility [skills/schema/SKILL.md:68-76](). The skill explicitly tracks retired Google features:
- **FAQPage**: Google stopped showing FAQ rich results on May 7, 2026 [skills/schema/SKILL.md:72]().
- **HowTo**: Retired in September 2023 [skills/schema/SKILL.md:73]().
- **WebSite / SearchAction**: Sitelinks search box retired in November 2024 (`WebSite` still supports site names) [skills/schema/SKILL.md:74]().

**Sources:** [skills/schema/SKILL.md:68-76]()

## Multiple Schema Types via `@graph`

When combining multiple schema types on a single page, the skill recommends using the `@graph` container syntax defined in [skills/schema/SKILL.md:103-116]() and [skills/schema/references/schema-examples.md:16]() to group nodes cleanly.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "Organization", "name": "Example Co", "url": "https://example.com" },
    { "@type": "WebSite", "name": "Example", "url": "https://example.com" },
    { "@type": "BreadcrumbList", "itemListElement": [] }
  ]
}
```

**Sources:** [skills/schema/SKILL.md:103-116](), [skills/schema/references/schema-examples.md:16]()

## Implementation and Dynamic Framework Data Flow

When rendering schema in dynamic frameworks like Next.js, proper escaping is required to prevent script injection vulnerabilities or parser termination [skills/schema/evals/evals.json:87-97]().

```mermaid
graph LR
    CMSData["CMSProductData<br/>(Contains quotes & <, >)"] --> Stringify["JSON.stringify(schema)"]
    Stringify --> Escape["Replace '<' with '\\u003c'<br/>skills/schema/evals/evals.json"]
    Escape --> Danger["dangerouslySetInnerHTML"]
    Danger --> DOM["HTML Script Element"]
```
**Diagram: Next.js JSON-LD Serialization and Escaping Data Flow**

**Sources:** [skills/schema/evals/evals.json:87-97](), [skills/schema/references/schema-examples.md:1-17]()

## Validation and Testing

The skill provides validation guidelines and monitoring targets in [skills/schema/SKILL.md:120-135](). 

### Validation Tools
- **Google Rich Results Test**: Evaluates rich result eligibility for supported features [skills/schema/SKILL.md:123]().
- **Schema.org Validator**: Validates general schema.org structural compliance [skills/schema/SKILL.md:124]().
- **Search Console**: Inspects live enhancement reports [skills/schema/SKILL.md:125]().

**Sources:** [skills/schema/SKILL.md:120-135]()

---

