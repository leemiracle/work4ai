<!-- source: DeepWiki mcp.deepwiki.com · repo RunaCapital/awesome-oss-alternatives · page 7 Example Submissions & Reference · fetched 2026-11-17 -->

# Example Submissions & Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [submissions/CrateDB.yaml](submissions/CrateDB.yaml)
- [submissions/Documenso.yaml](submissions/Documenso.yaml)
- [submissions/Encore.yaml](submissions/Encore.yaml)
- [submissions/Gitpod.yaml](submissions/Gitpod.yaml)
- [submissions/Hanko.yaml](submissions/Hanko.yaml)
- [submissions/LibreSign.yaml](submissions/LibreSign.yaml)
- [submissions/Novu.yaml](submissions/Novu.yaml)
- [submissions/Objectiv.yaml](submissions/Objectiv.yaml)
- [submissions/Plane.yaml](submissions/Plane.yaml)
- [submissions/Tolgee.yaml](submissions/Tolgee.yaml)
- [submissions/Zitadel.yaml](submissions/Zitadel.yaml)

</details>



This page provides annotated examples of well-formed YAML submissions across multiple categories, demonstrating best practices for formatting, completeness, and competitive positioning. Each example is drawn from actual submissions in the `submissions/` directory and highlights field-by-field requirements.

For procedural guidance on creating submissions, see [YAML Submission Method](#4.2). For schema field definitions, see [YAML Submission Schema](#2.2). For inclusion requirements, see [Inclusion Criteria](#4.1).

---

## YAML Schema Structure

All submissions follow a seven-field schema that captures company metadata, project links, and competitive alternatives. The following diagram maps the schema fields to their purposes:

```mermaid
graph TB
    Submission["YAML Submission File<br/>submissions/*.yaml"]
    
    Submission --> company_name["company_name<br/>String: Project identifier"]
    Submission --> description["description<br/>String: Brief functionality summary"]
    Submission --> category["category<br/>String: Taxonomy classification"]
    Submission --> link["link<br/>URL: Official website"]
    Submission --> gh_link["gh_link<br/>URL: GitHub repository"]
    Submission --> alts_names["alts_names<br/>List: Competitor names"]
    Submission --> alts_links["alts_links<br/>List: Competitor URLs"]
    
    alts_names -.-> alts_links
    
    note1["Required Fields<br/>All seven fields must be present"]
    note2["Competitive Context<br/>alts_names and alts_links<br/>must have matching length"]
    
    company_name -.-> note1
    alts_names -.-> note2
```

**Sources:** [submissions/LibreSign.yaml:1-9](), [submissions/Documenso.yaml:1-9](), [submissions/Zitadel.yaml:1-11]()

---

## Field Population Patterns

Different submissions exhibit distinct patterns based on the number of alternatives and category characteristics. The table below compares three representative examples:

| Field | LibreSign (Digital Signature) | Plane (Project Management) | Objectiv (Product Analytics) |
|-------|-------------------------------|----------------------------|------------------------------|
| `company_name` | LibreSign | Plane | Objectiv |
| `description` | Digital document signer | Alternative to Linear, JIRA, Trello and Height | Product analytics infrastructure |
| `category` | Digital Signature | Project Management | Product Analytics |
| `link` | https://libresign.coop/ | https://plane.so/ | https://objectiv.io/ |
| `gh_link` | https://github.com/LibreSign/libresign | https://github.com/makeplane/plane | https://github.com/objectiv/objectiv-analytics |
| `alts_names` | 1 entry (DocuSign) | 4 entries (Linear, JIRA, Trello, Height) | 3 entries (Google Analytics, Amplitude, Mixpanel) |
| `alts_links` | 1 URL | 4 URLs | 3 URLs |

**Patterns identified:**
- **Single-competitor markets** (LibreSign): One dominant SaaS provider
- **Fragmented markets** (Plane): Multiple established competitors with different positioning
- **Consolidated markets** (Objectiv): Few major players dominating the space

**Sources:** [submissions/LibreSign.yaml:1-9](), [submissions/Plane.yaml:1-15](), [submissions/Objectiv.yaml:1-13]()

---

## Single-Alternative Example: Digital Signature

The Digital Signature category demonstrates the minimal viable submission format with one alternative:

```mermaid
graph LR
    subgraph "LibreSign Submission"
        LF["submissions/LibreSign.yaml"]
        
        LF --> F1["company_name: LibreSign"]
        LF --> F2["description: Digital document signer"]
        LF --> F3["category: Digital Signature"]
        LF --> F4["link: https://libresign.coop/"]
        LF --> F5["gh_link: .../LibreSign/libresign"]
        LF --> F6["alts_names:<br/>- DocuSign"]
        LF --> F7["alts_links:<br/>- https://www.docusign.com/"]
    end
    
    F6 -.->|"1:1 mapping"| F7
```

**Field-by-field breakdown:**

| Line | Field | Value | Best Practice Note |
|------|-------|-------|-------------------|
| 6 | `company_name` | LibreSign | Exact capitalization as shown on official website |
| 7 | `description` | Digital document signer | Concise functional description, 2-5 words ideal |
| 5 | `category` | Digital Signature | Must match existing taxonomy or propose new category |
| 9 | `link` | https://libresign.coop/ | Root domain, includes trailing slash for consistency |
| 8 | `gh_link` | https://github.com/LibreSign/libresign | Full GitHub URL, not shortened |
| 3-4 | `alts_names` | - DocuSign | YAML list format, one entry per line with hyphen prefix |
| 1-2 | `alts_links` | - https://www.docusign.com/ | Corresponds 1:1 with `alts_names`, same order |

**Sources:** [submissions/LibreSign.yaml:1-9](), [submissions/Documenso.yaml:1-9]()

---

## Multi-Alternative Example: Auth & SSO

The Auth & SSO category shows a competitive landscape with two major incumbents. Both Zitadel and Hanko submissions demonstrate identical competitive positioning:

```mermaid
graph TB
    subgraph "Auth & SSO Competitive Landscape"
        Z["Zitadel<br/>submissions/Zitadel.yaml"]
        H["Hanko<br/>submissions/Hanko.yaml"]
        
        Z --> Alt1["Okta"]
        Z --> Alt2["Auth0"]
        
        H --> Alt3["Okta"]
        H --> Alt4["Auth0"]
        
        Alt1 -.->|"Same alternatives"| Alt3
        Alt2 -.->|"Different positioning"| Alt4
    end
    
    Z_desc["User authentication and<br/>session management framework"]
    H_desc["Passkey-first<br/>authentication framework"]
    
    Z -.-> Z_desc
    H -.-> H_desc
    
    note["Both compete with same SaaS vendors<br/>but differentiate via description"]
```

**Zitadel submission** ([submissions/Zitadel.yaml:1-11]()):
```yaml
alts_links:
- https://okta.com/
- https://auth0.com/
alts_names:
- Okta
- Auth0
category: Auth & SSO
company_name: Zitadel
description: User authentication and session management framework
gh_link: https://github.com/zitadel/zitadel
link: https://zitadel.com/
```

**Hanko submission** ([submissions/Hanko.yaml:1-11]()):
```yaml
alts_links:
- https://okta.com/
- https://auth0.com/
alts_names:
- Okta
- Auth0
category: Auth & SSO
company_name: Hanko
description: Passkey-first authentication framework
gh_link: https://github.com/teamhanko/hanko
link: https://www.hanko.io
```

**Key observations:**
- **Identical competitors**: Both list Okta and Auth0, reflecting market reality
- **Differentiated descriptions**: Zitadel emphasizes "session management", Hanko highlights "passkey-first"
- **URL formatting**: Both use `https://` protocol, trailing slashes inconsistent but acceptable
- **List ordering**: Alphabetical ordering of alternatives (Auth0, Okta) not enforced

**Sources:** [submissions/Zitadel.yaml:1-11](), [submissions/Hanko.yaml:1-11]()

---

## Four-Alternative Example: Project Management

The Plane submission demonstrates maximum alternative density with four competitors, showcasing market fragmentation:

```mermaid
graph LR
    Plane["Plane<br/>submissions/Plane.yaml"]
    
    Plane --> Linear["Alternative 1<br/>Linear<br/>linear.app"]
    Plane --> JIRA["Alternative 2<br/>JIRA<br/>atlassian.com/software/jira"]
    Plane --> Trello["Alternative 3<br/>Trello<br/>trello.com"]
    Plane --> Height["Alternative 4<br/>Height<br/>height.app"]
    
    Linear -.->|"Modern PM tools"| Height
    JIRA -.->|"Enterprise tools"| Trello
```

**Detailed breakdown** ([submissions/Plane.yaml:1-15]()):

| Lines | Field | Content | Notes |
|-------|-------|---------|-------|
| 1-5 | `alts_links` | 4 URLs across 4 lines | Each URL on separate line, hyphen-prefixed |
| 6-10 | `alts_names` | Linear, JIRA, Trello, Height | Order matches `alts_links` exactly |
| 11 | `category` | Project Management | Broad category encompassing multiple tool types |
| 12 | `company_name` | Plane | Single-word name, no special characters |
| 13 | `description` | Alternative to Linear, JIRA, Trello and Height | Lists all competitors, implies feature parity |
| 14 | `gh_link` | https://github.com/makeplane/plane | Organization name `makeplane` differs from product name `Plane` |
| 15 | `link` | https://plane.so/ | Uses `.so` TLD, common for modern SaaS |

**Best practice**: When listing 3+ alternatives, the `description` field can explicitly enumerate them (as Plane does) or use generic phrasing like "Product analytics infrastructure" (as Objectiv does). Both approaches are acceptable.

**Sources:** [submissions/Plane.yaml:1-15]()

---

## Category-Specific Patterns

Different categories exhibit distinct schema population patterns based on market structure:

```mermaid
graph TB
    subgraph "Category Patterns"
        DS["Digital Signature<br/>LibreSign, Documenso"]
        Auth["Auth & SSO<br/>Zitadel, Hanko"]
        PM["Project Management<br/>Plane"]
        Loc["Localization (i18n)<br/>Tolgee"]
        Comm["Communication<br/>Novu"]
        
        DS --> Pattern1["1 dominant alternative<br/>DocuSign monopoly"]
        Auth --> Pattern2["2 major alternatives<br/>Okta + Auth0 duopoly"]
        PM --> Pattern3["4+ fragmented alternatives<br/>No clear leader"]
        Loc --> Pattern4["4 established players<br/>Lokalise, Transifex, Crowdin, POEditor"]
        Comm --> Pattern5["3 emerging alternatives<br/>Courier, MagicBell, Knock"]
    end
```

### Localization Market Example

Tolgee demonstrates a mature market with four established SaaS providers:

**Submission structure** ([submissions/Tolgee.yaml:1-15]()):
```yaml
alts_links:
- https://www.lokalise.com/
- https://www.transifex.com/
- https://crowdin.com/
- https://poeditor.com/
alts_names:
- Lokalise
- Transifex
- Crowdin
- POEditor
category: Localization (i18n)
company_name: Tolgee
description: Developer & translator friendly web-based localization platform
gh_link: https://github.com/tolgee/tolgee-platform
link: https://tolgee.io
```

**Notable features:**
- **Category naming**: Uses `(i18n)` abbreviation for internationalization
- **Description specificity**: Highlights dual audience (developers AND translators)
- **Capitalization variance**: POEditor uses camelCase, others use standard capitalization
- **Repository naming**: GitHub repo is `tolgee-platform`, not just `tolgee`

**Sources:** [submissions/Tolgee.yaml:1-15]()

---

## Backend Infrastructure Examples

Specialized infrastructure categories (Backend as a Service, Cloud Development Environment) show different patterns:

| Submission | Category | Alternatives Count | Primary Competitor |
|------------|----------|-------------------|-------------------|
| Encore | Backend as a service | 1 | Firebase (Google) |
| Gitpod | Cloud Development Environment | 1 | Codespaces (GitHub) |
| CrateDB | Timeseries database | 1 | Kdb+ |

### Single Dominant Platform Pattern

All three infrastructure examples compete against single dominant players owned by tech giants:

**Encore vs Firebase** ([submissions/Encore.yaml:1-10]()):
```yaml
alts_links:
- https://firebase.google.com/
alts_names:
- Firebase
category: Backend as a service
company_name: Encore
description: Backend Development Engine for cloud-based apps, APIs, and distributed systems
gh_link: https://github.com/encoredev/encore
link: https://encore.dev/
```

**Gitpod vs Codespaces** ([submissions/Gitpod.yaml:1-10]()):
```yaml
alts_links:
- https://github.com/features/codespaces
alts_names:
- Codespaces
category: Cloud Development Environment
company_name: Gitpod
description: Automated provisioning of cloud development environments with multiple git providers & IDEs
gh_link: https://github.com/gitpod-io/gitpod
link: https://gitpod.io
```

**Pattern analysis:**
- **Infrastructure categories** tend to have single dominant alternatives
- **Descriptions are longer** (13-16 words vs. 3-5 words for simple tools)
- **Technical specificity** increases with category complexity

**Sources:** [submissions/Encore.yaml:1-10](), [submissions/Gitpod.yaml:1-10](), [submissions/CrateDB.yaml:1-9]()

---

## Communication & Analytics Categories

### Communication Infrastructure

Novu demonstrates a newer market segment with three emerging alternatives:

**Submission** ([submissions/Novu.yaml:1-13]()):
```yaml
alts_links:
- https://www.courier.com/
- https://www.magicbell.com/
- https://knock.app/
alts_names:
- Courier
- MagicBell
- Knock
category: Communication
company_name: Novu
description: Components and APIs for email, sms, direct and push
gh_link: https://github.com/novuhq/novu
link: https://novu.co/
```

### Product Analytics

Objectiv competes in a mature analytics market with three major players:

**Submission** ([submissions/Objectiv.yaml:1-13]()):
```yaml
alts_links:
- https://analytics.google.com/analytics/web/
- https://amplitude.com/
- https://mixpanel.com/
alts_names:
- Google Analytics
- Amplitude
- Mixpanel
category: Product Analytics
company_name: Objectiv
description: Product analytics infrastructure
gh_link: https://github.com/objectiv/objectiv-analytics
link: https://objectiv.io/
```

**Distinguishing characteristics:**
- **Novu**: Lists communication channels in description (email, sms, direct, push)
- **Objectiv**: Uses "infrastructure" terminology, signaling developer focus
- **Alternative ordering**: Google Analytics listed first (market leader), followed by specialized tools

**Sources:** [submissions/Novu.yaml:1-13](), [submissions/Objectiv.yaml:1-13]()

---

## Common Pitfalls and Corrections

Based on the example submissions, several patterns should be avoided:

| Pitfall | Incorrect Example | Correct Example | Reference |
|---------|------------------|-----------------|-----------|
| Quote wrapping URLs | `gh_link: '"https://..."'` | `gh_link: https://...` | [submissions/CrateDB.yaml:8]() |
| Mismatched list lengths | 3 names, 2 links | Equal length lists | All valid examples |
| Missing trailing newline | File ends at line 9 without blank line | Add blank line 10 | [submissions/LibreSign.yaml:10]() |
| Category invention | `category: Custom New Category` | Use existing or propose in PR | See [Category Taxonomy](#2.3) |
| Description verbosity | 20+ word descriptions | 5-15 words typical | Compare examples above |

**Note on CrateDB**: The submission at [submissions/CrateDB.yaml:8]() contains unnecessary double-quote wrapping: `'"https://github.com/crate/crate"'`. While YAML parsers typically handle this, the canonical format omits inner quotes: `gh_link: https://github.com/crate/crate`.

**Sources:** [submissions/CrateDB.yaml:1-9]()

---

## Submission Checklist

Before submitting, verify your YAML file against these criteria using the examples above as reference:

- [ ] **File naming**: `submissions/<CompanyName>.yaml` with exact capitalization match to `company_name` field
- [ ] **Field presence**: All seven fields present (`alts_links`, `alts_names`, `category`, `company_name`, `description`, `gh_link`, `link`)
- [ ] **List alignment**: `alts_names` and `alts_links` have identical length, corresponding entries match 1:1
- [ ] **URL formatting**: All links use `https://` protocol, GitHub links are full paths (not git@... or shortened)
- [ ] **Category validity**: Category exists in taxonomy (see [Category Taxonomy](#2.3)) or is justified in PR description
- [ ] **Description brevity**: 3-15 words, focuses on functionality not marketing
- [ ] **Trailing newline**: File ends with blank line after last field
- [ ] **YAML syntax**: No quote wrapping unless value contains special characters requiring escaping

**Testing**: After creation, your file should be parseable by `build_readme.py` (see [Python Build Scripts](#3.3)) without errors.

---

## Template Comparison Table

The following table shows how the three most common submission patterns differ:

| Element | Minimal (1 alt) | Standard (2-3 alts) | Comprehensive (4+ alts) |
|---------|----------------|---------------------|-------------------------|
| Example | LibreSign, Documenso | Zitadel, Hanko, Objectiv | Plane, Tolgee |
| Lines count | 9-10 | 11-13 | 15-16 |
| Market structure | Monopoly | Duopoly/Oligopoly | Fragmented |
| Description style | Generic functional | Technical specificity | Feature enumeration |
| Category maturity | Emerging or consolidated | Established | Mature competitive |
| Use case | Clear market leader exists | 2-3 major alternatives | No dominant player |

**Recommendation**: Choose the pattern that reflects actual market reality, not aspirational positioning. If only one major SaaS alternative exists, list only that alternative. Do not artificially inflate the list to appear more competitive.

**Sources:** All submission files referenced above

---

