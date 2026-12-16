<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 11 Localization and Internationalization · fetched 2026-11-17 -->

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/locale/ar.po](erpnext/locale/ar.po)
- [erpnext/locale/bs.po](erpnext/locale/bs.po)
- [erpnext/locale/de.po](erpnext/locale/de.po)
- [erpnext/locale/eo.po](erpnext/locale/eo.po)
- [erpnext/locale/es.po](erpnext/locale/es.po)
- [erpnext/locale/fa.po](erpnext/locale/fa.po)
- [erpnext/locale/fr.po](erpnext/locale/fr.po)
- [erpnext/locale/hr.po](erpnext/locale/hr.po)
- [erpnext/locale/hu.po](erpnext/locale/hu.po)
- [erpnext/locale/pl.po](erpnext/locale/pl.po)
- [erpnext/locale/ru.po](erpnext/locale/ru.po)
- [erpnext/locale/sv.po](erpnext/locale/sv.po)
- [erpnext/locale/th.po](erpnext/locale/th.po)
- [erpnext/locale/tr.po](erpnext/locale/tr.po)
- [erpnext/locale/zh.po](erpnext/locale/zh.po)
- [erpnext/patches/v11_0/make_italian_localization_fields.py](erpnext/patches/v11_0/make_italian_localization_fields.py)
- [erpnext/patches/v16_0/remove_invalid_fetch_from_italy_payment_schedule_swift_number.py](erpnext/patches/v16_0/remove_invalid_fetch_from_italy_payment_schedule_swift_number.py)
- [erpnext/patches/v16_0/rename_italy_customer_name_fields.py](erpnext/patches/v16_0/rename_italy_customer_name_fields.py)
- [erpnext/regional/italy/__init__.py](erpnext/regional/italy/__init__.py)
- [erpnext/regional/italy/e-invoice.xml](erpnext/regional/italy/e-invoice.xml)
- [erpnext/regional/italy/setup.py](erpnext/regional/italy/setup.py)
- [erpnext/regional/italy/test_utils.py](erpnext/regional/italy/test_utils.py)
- [erpnext/regional/italy/utils.py](erpnext/regional/italy/utils.py)
- [erpnext/regional/report/electronic_invoice_register/__init__.py](erpnext/regional/report/electronic_invoice_register/__init__.py)
- [erpnext/regional/report/electronic_invoice_register/electronic_invoice_register.js](erpnext/regional/report/electronic_invoice_register/electronic_invoice_register.js)
- [erpnext/regional/report/electronic_invoice_register/electronic_invoice_register.py](erpnext/regional/report/electronic_invoice_register/electronic_invoice_register.py)
- [erpnext/regional/report/electronic_invoice_register/test_electronic_invoice_register.py](erpnext/regional/report/electronic_invoice_register/test_electronic_invoice_register.py)

</details>



## Purpose and Scope

This page gives a high-level view of ERPNext’s multi-language support and regional features. Translation catalogs map English source strings to localized text; country-specific functionality addresses local tax, accounting, and reporting needs. For implementation details, see [Translation System](#11.1) and [Regional Tax and Accounting Features](#11.2). [erpnext/locale/sv.po:1-19]()

Sources: [erpnext/locale/sv.po:1-19]()

## Translation System

ERPNext’s locale directory contains gettext `.po` catalogs. Each catalog pairs a source `msgid` with a translated `msgstr`, and entries can include references to the source file and line. Catalog metadata identifies the language and refers to `erpnext/locale/main.pot`; the catalogs also contain Babel and Crowdin metadata. [erpnext/locale/sv.po:1-19]()

The catalogs cover strings from different parts of the application, including DocType labels, validation messages, and report or interface text. For details on catalog structure, extraction, template generation, Crowdin, and the translation workflow, see [Translation System](#11.1). [erpnext/locale/sv.po:21-37]()

### Translation Catalog Mapping

This diagram connects a source-code reference recorded in a translation catalog to its English source message and Swedish translation.

```mermaid
flowchart LR
    Code["erpnext/selling/doctype/quotation/quotation.js:83"]
    Message["msgid: Address"]
    Catalog["erpnext/locale/sv.po"]
    Translation["msgstr: Adress"]

    Code -->|"catalog reference"| Catalog
    Catalog -->|"identifies source string"| Message
    Catalog -->|"provides localized text"| Translation
```

Sources: [erpnext/locale/sv.po:26-28]()

### Shared Source Strings Across Application Areas

A catalog entry can associate one message with references from multiple code entities. Here, the same `msgid` is referenced from a report and a sales analytics report, with localized text supplied by the Swedish catalog. [erpnext/locale/sv.po:44-47]()

```mermaid
flowchart LR
    LedgerReport["erpnext/accounts/report/customer_ledger_summary/customer_ledger_summary.py:151"]
    SalesAnalytics["erpnext/selling/report/sales_analytics/sales_analytics.py:129"]
    Message["msgid: Name"]
    Catalog["erpnext/locale/sv.po"]
    Translation["msgstr: Namn"]

    LedgerReport -->|"catalog reference"| Catalog
    SalesAnalytics -->|"catalog reference"| Catalog
    Catalog -->|"maps source message"| Message
    Catalog -->|"provides localized text"| Translation
```

Sources: [erpnext/locale/sv.po:44-47]()

## Regional Tax and Accounting Features

Language translation and regional business behavior are separate concerns: `.po` catalogs provide localized text, while country-specific implementations support local business requirements. This page does not detail those implementations. For the `regional_overrides` mechanism, country-specific tax and accounting features, and regional reports, see [Regional Tax and Accounting Features](#11.2). [erpnext/locale/sv.po:1-19]()

Sources: [erpnext/locale/sv.po:1-19]()

---

