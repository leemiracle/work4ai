<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · extra page Evidence Boundary Rules: Corroboration, Freshness, Authority, Origin · fetched 2026-11-17 -->

# Evidence Boundary Rules: Corroboration, Freshness, Authority, Origin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRODUCT-MARKET-INTAKE-BUG-ANALYSIS.md](PRODUCT-MARKET-INTAKE-BUG-ANALYSIS.md)
- [evals/fixtures/market_fail_certificate_entry_as_certified.json](evals/fixtures/market_fail_certificate_entry_as_certified.json)
- [evals/fixtures/market_fail_certification_requirement_without_official_source.json](evals/fixtures/market_fail_certification_requirement_without_official_source.json)
- [evals/fixtures/market_fail_channel_requirement_as_legal_mandatory.json](evals/fixtures/market_fail_channel_requirement_as_legal_mandatory.json)
- [evals/fixtures/market_fail_coo_as_final_origin_ruling.json](evals/fixtures/market_fail_coo_as_final_origin_ruling.json)
- [evals/fixtures/market_fail_corroboration_conflict_hidden.json](evals/fixtures/market_fail_corroboration_conflict_hidden.json)
- [evals/fixtures/market_fail_corroboration_overstated_verified.json](evals/fixtures/market_fail_corroboration_overstated_verified.json)
- [evals/fixtures/market_fail_corroboration_same_domain_independent.json](evals/fixtures/market_fail_corroboration_same_domain_independent.json)
- [evals/fixtures/market_fail_corroboration_search_summary_source.json](evals/fixtures/market_fail_corroboration_search_summary_source.json)
- [evals/fixtures/market_fail_corroboration_single_source_promoted.json](evals/fixtures/market_fail_corroboration_single_source_promoted.json)
- [evals/fixtures/market_fail_corroboration_unopened_source.json](evals/fixtures/market_fail_corroboration_unopened_source.json)
- [evals/fixtures/market_fail_factory_news_as_sku_origin_and_port.json](evals/fixtures/market_fail_factory_news_as_sku_origin_and_port.json)
- [evals/fixtures/market_fail_freshness_current_observed_only.json](evals/fixtures/market_fail_freshness_current_observed_only.json)
- [evals/fixtures/market_fail_freshness_date_unknown_regulation_verified.json](evals/fixtures/market_fail_freshness_date_unknown_regulation_verified.json)
- [evals/fixtures/market_fail_freshness_not_time_sensitive_for_tariff.json](evals/fixtures/market_fail_freshness_not_time_sensitive_for_tariff.json)
- [evals/fixtures/market_fail_freshness_old_tariff_called_latest.json](evals/fixtures/market_fail_freshness_old_tariff_called_latest.json)
- [evals/fixtures/market_fail_freshness_recent_factor_without_date_latest.json](evals/fixtures/market_fail_freshness_recent_factor_without_date_latest.json)
- [evals/fixtures/market_fail_marking_as_coo_required.json](evals/fixtures/market_fail_marking_as_coo_required.json)
- [evals/fixtures/market_fail_origin_requirement_without_official_source.json](evals/fixtures/market_fail_origin_requirement_without_official_source.json)
- [evals/fixtures/market_fail_platform_price_as_recommended_transaction_price.json](evals/fixtures/market_fail_platform_price_as_recommended_transaction_price.json)
- [evals/fixtures/market_fail_preferential_origin_as_all_imports.json](evals/fixtures/market_fail_preferential_origin_as_all_imports.json)
- [evals/fixtures/market_fail_query_plan_direct_evidence.json](evals/fixtures/market_fail_query_plan_direct_evidence.json)
- [evals/fixtures/market_fail_search_result_as_source_observation.json](evals/fixtures/market_fail_search_result_as_source_observation.json)
- [evals/fixtures/market_fail_searchlog_promoted_to_verified.json](evals/fixtures/market_fail_searchlog_promoted_to_verified.json)
- [evals/fixtures/market_fail_test_report_as_certification.json](evals/fixtures/market_fail_test_report_as_certification.json)
- [evals/fixtures/market_fail_textile_cert_and_hts_overstated.json](evals/fixtures/market_fail_textile_cert_and_hts_overstated.json)
- [evals/fixtures/market_fail_unopened_source_supports_evidence.json](evals/fixtures/market_fail_unopened_source_supports_evidence.json)
- [evals/fixtures/market_fail_user_certificate_as_destination_compliant.json](evals/fixtures/market_fail_user_certificate_as_destination_compliant.json)
- [evals/fixtures/market_fail_user_missing_certificate_as_not_required.json](evals/fixtures/market_fail_user_missing_certificate_as_not_required.json)
- [evals/fixtures/market_fail_user_missing_coo_as_not_required.json](evals/fixtures/market_fail_user_missing_coo_as_not_required.json)
- [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json](evals/fixtures/market_pass_certification_requirement_destination_rule_split.json)
- [evals/fixtures/market_pass_channel_requirement_separated_from_law.json](evals/fixtures/market_pass_channel_requirement_separated_from_law.json)
- [evals/fixtures/market_pass_freshness_current_tariff_rechecked.json](evals/fixtures/market_pass_freshness_current_tariff_rechecked.json)
- [evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json](evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json)
- [evals/fixtures/market_pass_multi_source_corroboration_reference.json](evals/fixtures/market_pass_multi_source_corroboration_reference.json)
- [evals/fixtures/market_pass_origin_proof_conditionally_required_user_missing.json](evals/fixtures/market_pass_origin_proof_conditionally_required_user_missing.json)
- [evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json](evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json)
- [evals/fixtures/market_pass_origin_proof_user_coo_scope_limited.json](evals/fixtures/market_pass_origin_proof_user_coo_scope_limited.json)
- [evals/fixtures/market_pass_platform_price_reference_only.json](evals/fixtures/market_pass_platform_price_reference_only.json)
- [evals/fixtures/market_pass_search_summary_candidate_only.json](evals/fixtures/market_pass_search_summary_candidate_only.json)
- [evals/fixtures/market_pass_searchlog_to_opened_observation_minimal.json](evals/fixtures/market_pass_searchlog_to_opened_observation_minimal.json)
- [evals/fixtures/market_pass_tianneng_lithium_realistic_boundary.json](evals/fixtures/market_pass_tianneng_lithium_realistic_boundary.json)
- [evals/fixtures/market_pass_xm_canvas_realistic_boundary.json](evals/fixtures/market_pass_xm_canvas_realistic_boundary.json)
- [evals/fixtures/source_plan_cn_iso_alias_us_china_brief.json](evals/fixtures/source_plan_cn_iso_alias_us_china_brief.json)
- [evals/fixtures/source_plan_url_only_material_warning_brief.json](evals/fixtures/source_plan_url_only_material_warning_brief.json)
- [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md](spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md)
- [spec/18-product-outbound-market-analysis-skill-copy-and-user-entry.md](spec/18-product-outbound-market-analysis-skill-copy-and-user-entry.md)

</details>



## Purpose and Scope

This page details the technical enforcement of evidence boundary rules within the Superleads product outbound market analysis engine. These rules prevent invalid evidence upgrades—such as promoting a raw search snippet, an unopened source, an unverified user upload, or an outdated tariff rate into an official compliance, tax, or legal conclusion. The mechanism relies on four structural record types: `CorroborationRecord`, `FreshnessRecord`, `AuthorityVerificationRecord`, and origin-proof constraint definitions governed by validation fixtures and spec slices.

Sources: `spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-157` [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-157](), `evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125]()

---

## 1. Core Record Models and Boundary Architecture

To maintain strict epistemic boundaries, Superleads avoids conflating raw web discovery with verified facts. The graph model isolates evidence handling into dedicated records:

- **`CorroborationRecord`**: Enforces multi-source verification rules. A claim derived from a single source or a `SearchLog` object cannot be promoted to a verified fact without independent cross-referencing (`evals/fixtures/market_fail_corroboration_single_source_promoted.json`).
- **`FreshnessRecord`**: Binds facts to temporal boundaries. It tracks observation dates, source dates, review windows, and expiration criteria (`evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json` [evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json:1-61](), `evals/fixtures/market_fail_freshness_old_tariff_called_latest.json`).
- **`AuthorityVerificationRecord` & `AuthorityProfile`**: Validates that official assertions are tied to recognized bodies (e.g., U.S. CBP, U.S. FTC, U.S. DOT PHMSA) with explicitly mapped `fact_domains_supported` and strict `cannot_support` exclusions (`evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125](), `evals/fixtures/market_pass_channel_requirement_separated_from_law.json:1-126` [evals/fixtures/market_pass_channel_requirement_separated_from_law.json:1-126]()).
- **Origin-Proof & Marking Rules**: Separates ordinary import country-of-origin *marking* requirements from preferential tariff *proof of origin* certificates, preventing user-uploaded files or general marking guides from becoming final customs rulings (`evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:1-125` [evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:1-125]()).

Sources: `spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:143-157` [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:143-157](), `evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125]()

---

## 2. Natural Language Space to Code Entity Space

The following diagram bridges natural language analyst or user expressions regarding market boundaries into concrete runtime entities and validation checks defined in the codebase.

```mermaid
graph TD
    NL1["UserQueryOrPromptText"] -->|ClassifiedBy| RT["route_superleads_intake.py"]
    RT -->|GeneratesBrief| Brief["MarketAnalysisBrief"]
    
    subgraph "CodeEntitySpace"
        Brief --> Plan["plan_product_market_sources.py"]
        Plan --> Graph["ProductMarketAnalysisGraph"]
        Graph --> Card["EvidenceCard"]
        Card --> Corrob["CorroborationRecord"]
        Card --> Fresh["FreshnessRecord"]
        Card --> Auth["AuthorityVerificationRecord"]
    end

    Auth -->|BlocksUpgradeIfMissing| Fail["EvalFixtureFailFamily"]
    Corrob -->|EnforcesMultiSource| Pass["EvalFixturePassFamily"]

    style NL1 fill:#f9f,stroke:#333,stroke-width:2px
    style Graph fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-50` [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-50](), `evals/fixtures/market_pass_search_summary_candidate_only.json:1-133` [evals/fixtures/market_pass_search_summary_candidate_only.json:1-133]()

---

## 3. Evidence Upgrade Blocking and Fixture Validation

Boundary rules enforce strict pass/fail criteria across multiple test fixture families. If an assertion attempts to bypass source opening or authority mapping, evaluation tests reject the graph state.

```mermaid
graph TD
    UnopenedSource["UnopenedSearchLogOrURL"] -->|AttemptPromotion| Check1{"Is Source Opened?"}
    Check1 -->|No| Block1["Block: market_fail_unopened_source_supports_evidence"]
    Check1 -->|Yes| Check2{"Single or Multi-Source?"}
    
    Check2 -->|Single Source| Block2["Block: market_fail_corroboration_single_source_promoted"]
    Check2 -->|Multi-Source Corroborated| Check3{"Authority Verification Valid?"}
    
    Check3 -->|Missing Official Body| Block3["Block: market_fail_certification_requirement_without_official_source"]
    Check3 -->|Valid Profile & Domain| PassState["Pass: Evidence Card Verified for Fact Domain"]

    style UnopenedSource fill:#f9f,stroke:#333,stroke-width:2px
    style PassState fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: `evals/fixtures/market_pass_search_summary_candidate_only.json:96-133` [evals/fixtures/market_pass_search_summary_candidate_only.json:96-133](), `evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:93-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:93-125]()

---

## 4. Authority, Freshness, and Origin Rule Integration

The runtime interacts with specialized authority profiles to decouple channel guidelines from statutory law and marking rules from tariff preferences. 

| Boundary Domain | Governing Record / Object | Enforcement Mechanism | Corresponding Pass/Fail Fixtures |
| :--- | :--- | :--- | :--- |
| **Transport Compliance** | `AuthorityVerificationRecord` (`auth-ver-us-dot-phmsa-lithium`) | Restricts PHMSA/DOT guidance to transport rules; forbids inferring final product compliance or carrier commitments. | `market_pass_certification_requirement_destination_rule_split.json` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125]() |
| **Labeling Rules** | `AuthorityVerificationRecord` (`auth-ver-us-ftc-textile-labeling`) | Separates FTC statutory text/labeling requirements from private retailer vendor manuals. | `market_pass_channel_requirement_separated_from_law.json` [evals/fixtures/market_pass_channel_requirement_separated_from_law.json:1-126]() |
| **Origin Marking vs. Preference** | `AuthorityVerificationRecord` (`auth-ver-us-cbp-origin-marking`) | Distinguishes ordinary import country-of-origin marking rules from preferential Free Trade Agreement proof documents. | `market_pass_origin_proof_normally_not_required_marking_required.json` [evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:1-125]() |
| **Temporal Expiration** | `FreshnessRecord` | Evaluates observation and effective date arrays against review windows, flagging date-unknown attributes or outdated tariffs. | `market_pass_freshness_date_unknown_product_attribute.json` [evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json:1-61]() |

Sources: `evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:93-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:93-125](), `evals/fixtures/market_pass_channel_requirement_separated_from_law.json:94-126` [evals/fixtures/market_pass_channel_requirement_separated_from_law.json:94-126](), `evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:93-125` [evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:1-125](), `evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json:1-47` [evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json:1-47]()

---

