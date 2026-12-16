<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 8 Brand Protection & Reputation Skills · fetched 2026-11-17 -->

# Brand Protection & Reputation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brand-monitoring/SKILL.md](brand-monitoring/SKILL.md)
- [brand-monitoring/scripts/monitor.py](brand-monitoring/scripts/monitor.py)
- [brand-monitoring/scripts/scrapers.py](brand-monitoring/scripts/scrapers.py)
- [brand-protection/brand-protection-amazon/SKILL.md](brand-protection/brand-protection-amazon/SKILL.md)
- [brand-protection/brand-protection-amazon/scripts/detector.py](brand-protection/brand-protection-amazon/scripts/detector.py)

</details>



The **Brand Protection & Reputation Skills** suite provides automated tools for safeguarding intellectual property (IP), enforcing Minimum Advertised Price (MAP) policies, and monitoring public sentiment across multiple platforms. These skills bridge the gap between passive monitoring and active enforcement, offering both detection engines and legal template generators.

### System Architecture: Detection to Enforcement

The brand safety ecosystem operates by ingesting data from social media and marketplace scrapers, processing them through sentiment and risk-scoring engines, and outputting actionable reports or legal documents.

**Brand Safety Logic Flow**

```mermaid
graph TD
    subgraph "Data Ingestion"
        A["BrandSearcher (scrapers.py)"] -->|"Mentions"| B["monitor.py"]
        C["Listing Scraper"] -->|"Seller Data"| D["detector.py"]
    end

    subgraph "Analysis Engines"
        B -->|"Sentiment Score"| E["SentimentKeywordsLibrary"]
        B -->|"Alerts"| F["CRISIS_KEYWORDS Detection"]
        D -->|"Risk Score"| G["RiskLevel Matrix"]
    end

    subgraph "Actionable Outputs"
        E --> H["MonitoringReport (format_report)"]
        G --> I["Complaint Templates (templates.py)"]
        F --> J["Crisis Alerts (AlertLevel)"]
    end

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:** [brand-monitoring/scripts/monitor.py:7-13](), [brand-protection/brand-protection-amazon/scripts/detector.py:7-12](), [brand-monitoring/scripts/scrapers.py:182-191]()

---

## 8.1 Brand Protection Skills Suite

The Brand Protection suite consists of platform-specific skills designed to combat hijackers, counterfeits, and unauthorized sellers. Each skill utilizes a `detector.py` engine to evaluate marketplace data against a `BrandInfo` configuration.

### Key Capabilities
*   **Hijacker Detection**: Identifies unauthorized sellers winning the Buy Box or appearing on listings [brand-protection/brand-protection-amazon/scripts/detector.py:119-149]().
*   **MAP Enforcement**: Monitors pricing violations where sellers drop below the `min_price` threshold [brand-protection/brand-protection-amazon/scripts/detector.py:152-180]().
*   **Evidence Collection**: Guides users through "Test Buy" workflows to gather physical proof for IP complaints [brand-protection/brand-protection-amazon/SKILL.md:65-76]().

### Platform Coverage
| Skill | Primary Focus | Enforcement Tool |
|-------|---------------|-------------------|
| `brand-protection-amazon` | Hijackers & Brand Registry | `templates.py` (C&D, DMCA) |
| `brand-protection-ebay` | VeRO Program Compliance | IP Infringement Reporting |
| `brand-protection-shopify` | Counterfeit Store Takedowns | DMCA & Domain Disputes |
| `brand-protection-tiktok` | Creator IP Reporting | Content Takedown Requests |
| `brand-protection-walmart` | WFS & Pro-Seller Hijacking | Seller Performance Appeals |

For technical implementation details, risk matrices, and template generation logic, see **[Brand Protection Skills Suite](#8.1)**.

**Sources:** [brand-protection/brand-protection-amazon/SKILL.md:20-25](), [brand-protection/brand-protection-amazon/scripts/detector.py:34-42]()

---

## 8.2 Brand Monitoring & Reputation Management Skills

The reputation management suite focuses on "Natural Language Space"—analyzing what customers and competitors are saying across the open web. This is powered by the `brand-monitoring` skill and its core Python engine.

### Reputation Analysis Engine
The system uses a `SentimentKeywordsLibrary` to score mentions as `POSITIVE`, `NEGATIVE`, or `NEUTRAL` [brand-monitoring/scripts/monitor.py:34-38](). It specifically watches for `CRITICAL` alert levels triggered by keywords like "lawsuit", "recall", or "scandal" [brand-monitoring/scripts/monitor.py:90-99]().

**Code Entity Relationship: Monitoring Engine**

```mermaid
classDiagram
    class BrandSearcher {
        +search_all()
        +reddit: RedditScraper
        +google_news: GoogleNewsScraper
    }
    class Mention {
        +content: str
        +sentiment: Sentiment
        +sentiment_score: float
        +is_influential: bool
    }
    class MonitoringReport {
        +metrics: BrandMetrics
        +alerts: List~Alert~
        +summary_zh: str
    }
    BrandSearcher --> Mention : generates
    Mention --> MonitoringReport : aggregated into
    MonitoringReport --> AlertLevel : triggers
```
**Sources:** [brand-monitoring/scripts/monitor.py:107-119](), [brand-monitoring/scripts/monitor.py:156-169](), [brand-monitoring/scripts/scrapers.py:182-191]()

### Core Components
*   **Multi-Platform Scrapers**: Integrated scrapers for Reddit (Public JSON), Google News (RSS), and DuckDuckGo [brand-monitoring/scripts/scrapers.py:6-10]().
*   **Crisis Detection**: Automated triggers for negative spikes (e.g., >40% negative sentiment) [brand-monitoring/SKILL.md:131-137]().
*   **Share of Voice**: Competitive analysis comparing brand mention volume against rivals [brand-monitoring/scripts/monitor.py:148-153]().

For details on the scraper suite, bilingual report formatting, and sentiment scoring algorithms, see **[Brand Monitoring & Reputation Management Skills](#8.2)**.

**Sources:** [brand-monitoring/SKILL.md:31-36](), [brand-monitoring/scripts/monitor.py:175-205]()

---

