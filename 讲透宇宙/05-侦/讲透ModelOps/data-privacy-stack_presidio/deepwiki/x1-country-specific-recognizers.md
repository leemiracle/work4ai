<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · extra page Country-Specific Recognizers · fetched 2026-11-28 -->

# Country-Specific Recognizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/recipes/german-language-support/README.md](docs/recipes/german-language-support/README.md)
- [docs/supported_entities.md](docs/supported_entities.md)
- [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml](presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_abn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_abn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_acn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_acn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_medicare_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_medicare_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_tfn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_tfn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/ca_postal_code_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/ca_postal_code_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/ca_sin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/ca_sin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/finland/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/finland/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_bsnr_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_bsnr_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_health_insurance_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_health_insurance_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_id_card_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_id_card_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_lanr_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_lanr_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_social_security_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_social_security_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_tax_id_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_tax_id_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_vat_id_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_vat_id_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_aadhaar_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_aadhaar_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_gstin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_gstin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_pan_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_pan_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_vehicle_registration_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_vehicle_registration_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_voter_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_voter_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/italy/it_identity_card_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/italy/it_identity_card_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/italy/it_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/italy/it_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_frn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_frn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/ng_nin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/ng_nin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/ng_vehicle_registration_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/ng_vehicle_registration_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_tin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_tin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_umid_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_umid_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/poland/pl_pesel_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/poland/pl_pesel_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_company_registration_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_company_registration_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_driver_license_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_driver_license_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_id_number_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_id_number_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_income_tax_number_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_income_tax_number_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_license_plate_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_license_plate_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_phone_number_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_phone_number_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nif_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nif_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/se_organisationsnummer_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/se_organisationsnummer_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/se_personnummer_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/se_personnummer_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/thai/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/thai/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/thai/th_tnin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/thai/th_tnin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/tr_license_plate_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/tr_license_plate_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/tr_national_id_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/tr_national_id_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_driving_licence_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_driving_licence_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_vehicle_registration_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_vehicle_registration_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/aba_routing_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/aba_routing_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/medical_license_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/medical_license_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_driver_license_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_driver_license_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_itin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_itin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_ssn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_ssn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/ip_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/ip_recognizer.py)
- [presidio-analyzer/tests/test_ca_postal_code_recognizer.py](presidio-analyzer/tests/test_ca_postal_code_recognizer.py)
- [presidio-analyzer/tests/test_ca_sin_recognizer.py](presidio-analyzer/tests/test_ca_sin_recognizer.py)
- [presidio-analyzer/tests/test_es_nie_recognizer.py](presidio-analyzer/tests/test_es_nie_recognizer.py)
- [presidio-analyzer/tests/test_es_nif_recognizer.py](presidio-analyzer/tests/test_es_nif_recognizer.py)
- [presidio-analyzer/tests/test_in_aadhaar_recognizer.py](presidio-analyzer/tests/test_in_aadhaar_recognizer.py)
- [presidio-analyzer/tests/test_in_gstin_recognizer.py](presidio-analyzer/tests/test_in_gstin_recognizer.py)
- [presidio-analyzer/tests/test_in_vehicle_registration_recognizer.py](presidio-analyzer/tests/test_in_vehicle_registration_recognizer.py)
- [presidio-analyzer/tests/test_ip_recognizer.py](presidio-analyzer/tests/test_ip_recognizer.py)
- [presidio-analyzer/tests/test_kr_brn_recognizer.py](presidio-analyzer/tests/test_kr_brn_recognizer.py)
- [presidio-analyzer/tests/test_kr_driver_license_recognizer.py](presidio-analyzer/tests/test_kr_driver_license_recognizer.py)
- [presidio-analyzer/tests/test_kr_frn_recognizer.py](presidio-analyzer/tests/test_kr_frn_recognizer.py)
- [presidio-analyzer/tests/test_kr_rrn_recognizer.py](presidio-analyzer/tests/test_kr_rrn_recognizer.py)
- [presidio-analyzer/tests/test_ng_nin_recognizer.py](presidio-analyzer/tests/test_ng_nin_recognizer.py)
- [presidio-analyzer/tests/test_ng_vehicle_registration_recognizer.py](presidio-analyzer/tests/test_ng_vehicle_registration_recognizer.py)
- [presidio-analyzer/tests/test_ph_passport_recognizer.py](presidio-analyzer/tests/test_ph_passport_recognizer.py)
- [presidio-analyzer/tests/test_ph_umid_recognizer.py](presidio-analyzer/tests/test_ph_umid_recognizer.py)
- [presidio-analyzer/tests/test_pl_pesel_recognizer.py](presidio-analyzer/tests/test_pl_pesel_recognizer.py)
- [presidio-analyzer/tests/test_se_organisationsnummer_recognizer.py](presidio-analyzer/tests/test_se_organisationsnummer_recognizer.py)
- [presidio-analyzer/tests/test_se_personnummer_recognizer.py](presidio-analyzer/tests/test_se_personnummer_recognizer.py)
- [presidio-analyzer/tests/test_th_tnin_recognizer.py](presidio-analyzer/tests/test_th_tnin_recognizer.py)
- [presidio-analyzer/tests/test_tr_license_plate_recognizer.py](presidio-analyzer/tests/test_tr_license_plate_recognizer.py)
- [presidio-analyzer/tests/test_tr_national_id_recognizer.py](presidio-analyzer/tests/test_tr_national_id_recognizer.py)
- [presidio-analyzer/tests/test_uk_driving_licence_recognizer.py](presidio-analyzer/tests/test_uk_driving_licence_recognizer.py)
- [presidio-analyzer/tests/test_uk_passport_recognizer.py](presidio-analyzer/tests/test_uk_passport_recognizer.py)
- [presidio-analyzer/tests/test_uk_vehicle_registration_recognizer.py](presidio-analyzer/tests/test_uk_vehicle_registration_recognizer.py)
- [presidio-analyzer/tests/test_us_bank_recognizer.py](presidio-analyzer/tests/test_us_bank_recognizer.py)
- [presidio-analyzer/tests/test_us_driver_license_recognizer.py](presidio-analyzer/tests/test_us_driver_license_recognizer.py)
- [presidio-analyzer/tests/test_us_itin_recognizer.py](presidio-analyzer/tests/test_us_itin_recognizer.py)
- [presidio-analyzer/tests/test_us_passport_recognizer.py](presidio-analyzer/tests/test_us_passport_recognizer.py)
- [presidio-analyzer/tests/test_us_ssn_recognizer.py](presidio-analyzer/tests/test_us_ssn_recognizer.py)
- [presidio-analyzer/tests/test_za_id_number_recognizer.py](presidio-analyzer/tests/test_za_id_number_recognizer.py)

</details>



This page documents the jurisdiction-scoped recognizers in Presidio for the US, UK, DE, IN, IT, KR, SG, AU, CA, PL, FI, ES, SE, TR, PH, NG, ZA, and TH. These recognizers detect PII entities unique to specific countries using the `COUNTRY_CODE` filtering mechanism, regex patterns, context words, and algorithmic checksum validation.

## Overview and Filtering Mechanism

Country-specific recognizers extend the `PatternRecognizer` class and reside within `presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/` [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:8-161]().

### The `COUNTRY_CODE` Attribute
Each country-specific recognizer class defines a `COUNTRY_CODE` attribute (e.g., `COUNTRY_CODE = "kr"` in [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:35](), or `COUNTRY_CODE = "es"` in [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:24]()). The `RecognizerRegistry` uses this attribute to filter recognizers against configured jurisdictions in `default_recognizers.yaml` [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:22-24]().

### Validation Strategies and Sanitization
To prevent false positives, recognizers override `validate_result(pattern_text)` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:75-85]() and sanitize inputs using `EntityRecognizer.sanitize_value()` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:61-63]() to strip delimiters like hyphens or spaces before applying checksums (Modulo 11, Verhoeff, Luhn, Modulo 23, Modulo 31) or birth-date constraints.

### Data Flow: Recognition to Validation

**Pattern Matching and Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText[""My RRN is 900101-1234567""]
    end

    subgraph "Code Entity Space: PatternRecognizer"
        PR_Analyze["PatternRecognizer.analyze()"]
        Regex["PATTERNS (Regex)"]
        Validate["validate_result()"]
        Sanitize["EntityRecognizer.sanitize_value()"]
        Checksum["_validate_checksum()"]
    end

    InputText --> PR_Analyze
    PR_Analyze --> Regex
    Regex -->|Match Found| Validate
    Validate --> Sanitize
    Sanitize --> Checksum
    Checksum -->|True| Result["RecognizerResult (Score 1.0)"]
    Checksum -->|False| Drop["Discard Result"]
```
**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:37-43](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:75-106](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:61-63]()

---

## Supported Countries and Recognizers

### South Korea (KR)
Recognizers for Korean identifiers are located in `presidio_analyzer/predefined_recognizers/country_specific/korea/`. Note that the deprecated `kr` language code is accepted as a backward-compatibility alias, while modern configurations use ISO 639-1 code `ko` [CHANGELOG.md:17-17].

| Entity | Class Name | Validation Logic |
| :--- | :--- | :--- |
| `KR_RRN` | `KrRrnRecognizer` | Birthdate format, region code [0-95], and Modulo 10/11 checksum [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:131-143](). |
| `KR_BRN` | `KrBrnRecognizer` | Business Registration Number validation. |
| `KR_DRIVER_LICENSE` | `KrDriverLicenseRecognizer` | Regional format and serial validation. |
| `KR_PASSPORT` | `KrPassportRecognizer` | Korean Passport number recognition. |

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:6-143](), [CHANGELOG.md:17-17]()

### Finland (FI)
*   **FI_PERSONAL_IDENTITY_CODE:** The `FiPersonalIdentityCodeRecognizer` detects Finnish Personal Identity Codes (HETU). It normalizes check characters to uppercase [CHANGELOG.md:24-24], extracts century information via separator symbols (`+`, `-`, `A`) [CHANGELOG.md:32-32], and computes a Modulo 31 checksum remainder.

**Sources:** [CHANGELOG.md:24-24](), [CHANGELOG.md:32-32]()

### Philippines (PH)
Recognizers for the Philippines are exported via `presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py:1-12]().

| Entity | Class Name | Validation Logic |
| :--- | :--- | :--- |
| `PH_TIN` | `PhTinRecognizer` | Weighted modulo 11 algorithm on the first 8 digits to verify the 9th check digit. |
| `PH_PASSPORT` | `PhPassportRecognizer` | Pattern-based recognition for Philippine Passports [CHANGELOG.md:39-39]. |
| `PH_UMID` | `PhUmidRecognizer` | Philippine Unified Multi-Purpose ID (UMID/CRN) in dashed and plain 12-digit formats [CHANGELOG.md:14-14]. |

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py:1-12](), [CHANGELOG.md:14-14](), [CHANGELOG.md:39-39]()

### Spain (ES)
Spanish recognizers handle national identity numbers [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:6-8]().

*   **ES_NIE:** The `EsNieRecognizer` detects Foreigner Identity Numbers. It upper-cases input, replaces leading `X`, `Y`, `Z` with `0`, `1`, `2`, and performs modulo 23 checksum calculation against `TRWAGMYFPDXBNJZSQVHLCKE` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:61-77]().
*   **ES_NIF:** The `EsNifRecognizer` handles standard Spanish personal tax IDs with uppercase check-letter mod-23 validation [CHANGELOG.md:28-28].

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:1-77](), [CHANGELOG.md:28-28]()

### Singapore (SG)
*   **SG_UEN:** The `SgUenRecognizer` detects Unique Entity Numbers with case normalization of check characters [CHANGELOG.md:24-24] across three distinct formats (9 digits, 10-digit year prefix, and entity type codes).
*   **SG_NRIC_FIN:** Detects National Registration Identification Cards [docs/supported_entities.md:87-87].

**Sources:** [CHANGELOG.md:24-24](), [docs/supported_entities.md:87-88]()

---

## Implementation Detail: Checksum Validation Architecture

**Comparison of Checksum Implementations**
```mermaid
classDiagram
    class PatternRecognizer {
        +analyze()
        +validate_result()
    }
    class KrRrnRecognizer {
        +COUNTRY_CODE: "kr"
        +_validate_checksum(rrn)
        +_validate_region_code(code)
    }
    class SgUenRecognizer {
        +COUNTRY_CODE: "sg"
        +validate_uen_format_a(uen)
        +validate_uen_format_b(uen)
        +validate_uen_format_c(uen)
    }
    class FiPersonalIdentityCodeRecognizer {
        +COUNTRY_CODE: "fi"
        +validate_result(text)
    }

    PatternRecognizer <|-- KrRrnRecognizer
    PatternRecognizer <|-- SgUenRecognizer
    PatternRecognizer <|-- FiPersonalIdentityCodeRecognizer

    note for KrRrnRecognizer "Weights: [2,3,4,5,6,7,8,9,2,3,4,5]"
    note for SgUenRecognizer "Format-specific weights and alphabets"
    note for FiPersonalIdentityCodeRecognizer "Modulo 31 on date + individual number"
```
**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:128-129](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/singapore/sg_uen_recognizer.py:33-40]()

---

## Other Notable Jurisdictions

### Australia (AU)
*   **AU_ABN:** Australian Business Number, validated via a weighted sum where the first digit has 1 subtracted per official ABR rules [CHANGELOG.md:29-29].
*   **AU_ACN:** Australian Company Number, validated via Modulo 10.
*   **AU_TFN, AU_MEDICARE:** Tax File Number and Medicare recognizers [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:8-11]().

**Sources:** [CHANGELOG.md:29-29](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:8-11]()

### Poland (PL)
*   **PL_PESEL:** The `PlPeselRecognizer` validates Polish PESEL national identification numbers using birth-date encoding checks and check-digit weighting `check = (10 - weighted_sum % 10) % 10` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/poland/pl_pesel_recognizer.py:1-60]().

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/poland/pl_pesel_recognizer.py:1-60]()

### United Kingdom (UK)
*   **UK_NINO:** National Insurance Number with strict regex grouping to prevent trailing numeric false positives [CHANGELOG.md:34-34].
*   **NHS, UK_DRIVING_LICENCE, UK_PASSPORT, UK_POSTCODE, UK_VEHICLE_REGISTRATION:** Additional UK recognizers [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:144-153]().

**Sources:** [CHANGELOG.md:34-34](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:144-153]()

### United States (US)
*   **US_SSN:** Social Security Number validation with explicit sample denylists [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_ssn_recognizer.py:1-61]().
*   **US_BANK_NUMBER, US_DRIVER_LICENSE, US_ITIN, US_PASSPORT, US_MBI, US_NPI, ABA_ROUTING:** US financial and administrative identifiers [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:156-162]().

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_ssn_recognizer.py:1-61](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:156-162]()

### Nigeria (NG)
*   **NG_NIN:** National Identification Number using Verhoeff algorithm validation, supporting leading-zero NIIN preservation [CHANGELOG.md:30-30].
*   **NG_VEHICLE_REGISTRATION:** Nigerian vehicle registration plates [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:75-76]().

**Sources:** [CHANGELOG.md:30-30](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:75-76]()

### India (IN)
*   **IN_PAN, IN_AADHAAR, IN_PASSPORT, IN_VOTER:** Indian identity numbers [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:48-53]().
*   **IN_VEHICLE_REGISTRATION:** Vehicle registration normalization with zero-padded district codes [CHANGELOG.md:33-33].

**Sources:** [CHANGELOG.md:33-33](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:48-53]()

### South Africa (ZA)
*   **ZA_ID_NUMBER:** 13-digit national identity number utilizing birth-date checks and Luhn checksum validation [CHANGELOG.md:10-10].
*   **ZA_PASSPORT, ZA_INCOME_TAX_NUMBER, ZA_DRIVER_LICENSE, ZA_VAT_NUMBER, ZA_COMPANY_REGISTRATION, ZA_TRAFFIC_REGISTER_NUMBER, ZA_LICENSE_PLATE, ZA_MOBILE_NUMBER, ZA_TELEPHONE_NUMBER:** Comprehensive South African identifiers disabled by default [CHANGELOG.md:11-11].

**Sources:** [CHANGELOG.md:10-11]()

### Thailand (TH)
*   **TH_TNIN:** Thai National ID Number with expanded province code ranges [CHANGELOG.md:31-31].

**Sources:** [CHANGELOG.md:31-31]()

---

