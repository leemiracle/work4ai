<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 7 Schema Markup Management · fetched 2026-11-22 -->

# Schema Markup Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/seo-agentic.md](agents/seo-agentic.md)
- [scripts/schema_ecommerce_validate.py](scripts/schema_ecommerce_validate.py)
- [scripts/schema_generate.py](scripts/schema_generate.py)
- [skills/seo-google/SKILL.md](skills/seo-google/SKILL.md)
- [skills/seo-images/SKILL.md](skills/seo-images/SKILL.md)
- [skills/seo-maps/SKILL.md](skills/seo-maps/SKILL.md)
- [skills/seo-page/SKILL.md](skills/seo-page/SKILL.md)
- [skills/seo-programmatic/SKILL.md](skills/seo-programmatic/SKILL.md)
- [skills/seo-schema/SKILL.md](skills/seo-schema/SKILL.md)
- [skills/seo-schema/references/deprecated-types-2024-2026.md](skills/seo-schema/references/deprecated-types-2024-2026.md)
- [tests/test_phase_j_executable.py](tests/test_phase_j_executable.py)
- [tests/test_schema_v2.py](tests/test_schema_v2.py)

</details>



This document provides a comprehensive guide to the schema markup system in `claude-seo`, covering detection, validation, and generation of Schema.org structured data. The system prioritizes JSON-LD format and enforces strict quality gates to prevent deprecated schema types and common implementation errors.

For detailed information on specific subsystems, see:
- [Schema Detection and Validation](#7.1) — Detecting JSON-LD/Microdata/RDFa, validation rules, `schema_ecommerce_validate.py` Product policy, and the post-edit validation hook.
- [Schema Generation and Templates](#7.2) — `schema_generate.py` subcommands and `schema/templates.json` built-in templates.
- [Schema Type Status Reference](#7.3) — Active, Restricted, and Deprecated schema types with 2024-2026 timelines, plus local schema types reference.

---

## System Architecture

The schema markup system operates as a specialized sub-skill within the `claude-seo` ecosystem. It leverages Python scripts for generation and validation, referencing authoritative status lists to ensure compliance with the latest search engine policies.

### Schema Processing Pipeline

```mermaid
flowchart TB
    subgraph "Entry Points"
        CLI_Schema["CLI: /seo schema"]
        CLI_Page["CLI: /seo page"]
    end
    
    subgraph "Orchestration Layer"
        Router["Command Router"]
        SchemaSkill["seo-schema skill<br/>skills/seo-schema/SKILL.md"]
        PageSkill["seo-page skill<br/>skills/seo-page/SKILL.md"]
    end
    
    subgraph "Execution Layer"
        Detect["Detection Engine<br/>parse_html.py"]
        ValidateScript["Validation Engine<br/>schema_ecommerce_validate.py"]
        GenerateScript["Generation Engine<br/>schema_generate.py"]
    end
    
    subgraph "Reference Data"
        SchemaStatus["deprecated-types-2024-2026.md<br/>Status: ACTIVE, RESTRICTED, DEPRECATED"]
        Templates["schema/templates.json<br/>Organization, LocalBusiness, Article, etc."]
    end
    
    subgraph "Output"
        Report["SCHEMA-REPORT.md"]
        Generated["generated-schema.json"]
    end
    
    CLI_Schema --> Router
    CLI_Page --> Router
    Router --> SchemaSkill
    Router --> PageSkill
    
    SchemaSkill --> Detect
    PageSkill --> Detect
    Detect --> ValidateScript
    ValidateScript -.->|Check Status| SchemaStatus
    
    SchemaSkill --> GenerateScript
    GenerateScript -.->|Read| Templates
    GenerateScript --> Generated
    ValidateScript --> Report
```

**Sources:** [skills/seo-schema/SKILL.md:1-177](), [skills/seo-page/SKILL.md:49-53](), [scripts/schema_ecommerce_validate.py:1-309](), [scripts/schema_generate.py:1-349]()

---

## Detection Mechanisms

The system detects schema markup using three parallel detection methods, prioritizing JSON-LD as the recommended format per Google's explicit guidance [skills/seo-schema/SKILL.md:23](). The `parse_html.py` script is used to extract JSON-LD blocks [skills/seo-schema/SKILL.md:19]().

### Detection Methods

| Format | Detection Pattern | Priority | Notes |
|--------|------------------|----------|-------|
| JSON-LD | `<script type="application/ld+json">` | 1 (Recommended) | Google's stated preference [skills/seo-schema/SKILL.md:23]() |
| Microdata | `itemscope`, `itemprop` attributes | 2 | Legacy format [skills/seo-schema/SKILL.md:21]() |
| RDFa | `typeof`, `property` attributes | 3 | Legacy format [skills/seo-schema/SKILL.md:22]() |

**Sources:** [skills/seo-schema/SKILL.md:19-23]()

---

## Validation and Policy Enforcement

The system uses `scripts/schema_ecommerce_validate.py` to catch "policy errors"—fields that parse correctly but disqualify a product from rich features [scripts/schema_ecommerce_validate.py:18-20](). This goes beyond structural JSON validation to enforce Google's 2025 Merchant Listing requirements and flag deprecated types [scripts/schema_ecommerce_validate.py:20-22]().

### E-commerce Policy Checklist
- **Merchant Return Policy**: `hasMerchantReturnPolicy` is recommended or conditional [scripts/schema_ecommerce_validate.py:11]().
- **Shipping Details**: `shippingDetails` is recommended or conditional [scripts/schema_ecommerce_validate.py:12]().
- **EU Energy Compliance**: `energyEfficiencyClass` is required in the EU for in-scope categories [scripts/schema_ecommerce_validate.py:14-16]().
- **Product Variants**: Checks for `ProductGroup` usage for size/color variants [scripts/schema_ecommerce_validate.py:17]().
- **Adult Products**: `hasAdultConsideration` (value `https://schema.org/SexualContentConsideration`) is required for adult products as of May 2026 [skills/seo-schema/SKILL.md:69]().

### Validation Severity Matrix

| Severity | Meaning | Example |
|----------|---------|---------|
| **Critical** | Blocks rich results or uses deprecated types | `@type="HowTo"` [skills/seo-schema/SKILL.md:56]() |
| **High** | Missing required Google merchant fields | Missing `offers` in Product [scripts/schema_ecommerce_validate.py:135-140]() |
| **Medium** | Missing sub-properties of required fields | Relative URLs instead of absolute [skills/seo-schema/SKILL.md:34]() |
| **Info** | Optimization suggestions | Existing `FAQPage` (retired for rich results May 2026) [skills/seo-schema/SKILL.md:53]() |

For details, see [Schema Detection and Validation](#7.1).

**Sources:** [skills/seo-schema/SKILL.md:29-38](), [skills/seo-schema/SKILL.md:53-64](), [skills/seo-schema/SKILL.md:69](), [scripts/schema_ecommerce_validate.py:1-309]()

---

## Schema Type Status Reference

The system maintains a temporal awareness of schema deprecations. Using types retired in 2025 or 2026 is flagged as a policy violation [skills/seo-schema/SKILL.md:36](). The `skills/seo-schema/references/deprecated-types-2024-2026.md` file provides an authoritative list [skills/seo-schema/SKILL.md:40]().

### Deprecation Timeline (2024–2026)

| Type | Status | Retirement Date | Replacement / Notes |
|------|--------|-----------------|---------------------|
| **VehicleListing** | Deprecated | June 2025 | No replacement. Google no longer renders dealer inventory rich cards [skills/seo-schema/references/deprecated-types-2024-2026.md:15]() |
| **SpecialAnnouncement**| Deprecated | July 2025 | COVID-era emergency-info card deprecated. No replacement [skills/seo-schema/references/deprecated-types-2024-2026.md:26]() |
| **Practice Problem** | Deprecated | Jan 2026 | Tooling support removed starting January 2026 [skills/seo-schema/SKILL.md:61]() |
| **FAQPage** | Restricted | May 7, 2026 | Rich results fully retired for ALL sites; use `QAPage` for genuine user Q&A [skills/seo-schema/references/deprecated-types-2024-2026.md:35]() |
| **HowTo** | Deprecated | Sept 2023 | Rich result removed from desktop and mobile [skills/seo-schema/references/deprecated-types-2024-2026.md:34]() |

For a complete list and detailed notes, see [Schema Type Status Reference](#7.3).

**Sources:** [skills/seo-schema/SKILL.md:40-64](), [skills/seo-schema/references/deprecated-types-2024-2026.md:1-75]()

---

## Schema Generation Workflow

Generation is handled via the `seo-schema` skill, utilizing `scripts/schema_generate.py` for specific high-leverage types and `schema/templates.json` for standardized JSON-LD output [skills/seo-schema/SKILL.md:48](). The system focuses on types that drive AI citations and specialized SERP features.

### High-Leverage Generation Functions (`schema_generate.py`)

The `scripts/schema_generate.py` script provides functions for four key types:
- `reservation()`: Generates `FoodEstablishmentReservation` or `LodgingReservation` [scripts/schema_generate.py:55-93]().
- `order_action()`: Creates `OrderAction` for "Order this" potential actions [scripts/schema_generate.py:96-142]().
- `discussion()`: Builds `DiscussionForumPosting` for community content [scripts/schema_generate.py:145-181]().
- `profile()`: Generates `ProfilePage` with `sameAs` and `knowsAbout` for entity graphs [scripts/schema_generate.py:184-198]().

### Generation Quality Rules
1. **Absolute URLs**: All generated URLs must be absolute [skills/seo-schema/SKILL.md:34]().
2. **Truthful Data**: Only truthful, verifiable data should be included; placeholders must be clearly marked [skills/seo-schema/SKILL.md:83]().
3. **Entity Disambiguation**: The `ProfilePage` template uses `sameAs` to correlate entities across social and professional graphs [scripts/schema_generate.py:189]().

For details, see [Schema Generation and Templates](#7.2).

**Sources:** [skills/seo-schema/SKILL.md:75-85](), [scripts/schema_generate.py:1-349]()

---

## Integration and Reporting

The schema system outputs two primary artifacts to the user after analysis or generation.

### System Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Skill["seo-schema skill"]
        Validate["Validation Engine"]
    end
    
    subgraph "Code Entity Space"
        SR["SCHEMA-REPORT.md"]
        GS["generated-schema.json"]
        SchemaGeneratePy["scripts/schema_generate.py"]
        SchemaEcommerceValidatePy["scripts/schema_ecommerce_validate.py"]
    end
    
    Skill -->|"Calls"| SchemaGeneratePy
    SchemaGeneratePy -->|"Emits JSON-LD"| GS
    GS -->|"Input to"| SchemaEcommerceValidatePy
    SchemaEcommerceValidatePy -->|"Findings & Severity"| SR
```

- **SCHEMA-REPORT.md**: Contains detection results, validation findings (✅/⚠️/❌), and missing opportunities [skills/seo-schema/SKILL.md:159-165]().
- **generated-schema.json**: Ready-to-use JSON-LD snippets with clearly marked placeholders for user review [skills/seo-schema/SKILL.md:160]()

**Sources:** [skills/seo-schema/SKILL.md:151-165]()

---

