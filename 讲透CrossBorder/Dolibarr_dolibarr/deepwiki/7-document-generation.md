<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 7 Document Generation · fetched 2026-11-17 -->

# Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/pdf.php](htdocs/admin/pdf.php)
- [htdocs/admin/pdf_other.php](htdocs/admin/pdf_other.php)
- [htdocs/core/class/commondocgenerator.class.php](htdocs/core/class/commondocgenerator.class.php)
- [htdocs/core/lib/pdf.lib.php](htdocs/core/lib/pdf.lib.php)
- [htdocs/core/modules/asset/doc/doc_generic_asset_odt.modules.php](htdocs/core/modules/asset/doc/doc_generic_asset_odt.modules.php)
- [htdocs/core/modules/bom/doc/doc_generic_bom_odt.modules.php](htdocs/core/modules/bom/doc/doc_generic_bom_odt.modules.php)
- [htdocs/core/modules/cheque/doc/pdf_blochet.class.php](htdocs/core/modules/cheque/doc/pdf_blochet.class.php)
- [htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php](htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php)
- [htdocs/core/modules/commande/doc/pdf_einstein.modules.php](htdocs/core/modules/commande/doc/pdf_einstein.modules.php)
- [htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php](htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php)
- [htdocs/core/modules/contract/doc/doc_generic_contract_odt.modules.php](htdocs/core/modules/contract/doc/doc_generic_contract_odt.modules.php)
- [htdocs/core/modules/contract/doc/pdf_strato.modules.php](htdocs/core/modules/contract/doc/pdf_strato.modules.php)
- [htdocs/core/modules/expedition/doc/doc_generic_shipment_odt.modules.php](htdocs/core/modules/expedition/doc/doc_generic_shipment_odt.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_espadon.modules.php](htdocs/core/modules/expedition/doc/pdf_espadon.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_merou.modules.php](htdocs/core/modules/expedition/doc/pdf_merou.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_rouget.modules.php](htdocs/core/modules/expedition/doc/pdf_rouget.modules.php)
- [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php](htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php)
- [htdocs/core/modules/facture/doc/pdf_octopus.modules.php](htdocs/core/modules/facture/doc/pdf_octopus.modules.php)
- [htdocs/core/modules/facture/doc/pdf_sponge.modules.php](htdocs/core/modules/facture/doc/pdf_sponge.modules.php)
- [htdocs/core/modules/fichinter/doc/pdf_soleil.modules.php](htdocs/core/modules/fichinter/doc/pdf_soleil.modules.php)
- [htdocs/core/modules/mrp/doc/doc_generic_mo_odt.modules.php](htdocs/core/modules/mrp/doc/doc_generic_mo_odt.modules.php)
- [htdocs/core/modules/product/doc/doc_generic_product_odt.modules.php](htdocs/core/modules/product/doc/doc_generic_product_odt.modules.php)
- [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php](htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php)
- [htdocs/core/modules/project/doc/pdf_baleine.modules.php](htdocs/core/modules/project/doc/pdf_baleine.modules.php)
- [htdocs/core/modules/project/doc/pdf_beluga.modules.php](htdocs/core/modules/project/doc/pdf_beluga.modules.php)
- [htdocs/core/modules/project/doc/pdf_timespent.modules.php](htdocs/core/modules/project/doc/pdf_timespent.modules.php)
- [htdocs/core/modules/project/task/doc/doc_generic_task_odt.modules.php](htdocs/core/modules/project/task/doc/doc_generic_task_odt.modules.php)
- [htdocs/core/modules/propale/doc/doc_generic_proposal_odt.modules.php](htdocs/core/modules/propale/doc/doc_generic_proposal_odt.modules.php)
- [htdocs/core/modules/propale/doc/pdf_azur.modules.php](htdocs/core/modules/propale/doc/pdf_azur.modules.php)
- [htdocs/core/modules/propale/doc/pdf_cyan.modules.php](htdocs/core/modules/propale/doc/pdf_cyan.modules.php)
- [htdocs/core/modules/reception/doc/doc_generic_reception_odt.modules.php](htdocs/core/modules/reception/doc/doc_generic_reception_odt.modules.php)
- [htdocs/core/modules/reception/doc/pdf_squille.modules.php](htdocs/core/modules/reception/doc/pdf_squille.modules.php)
- [htdocs/core/modules/societe/doc/doc_generic_odt.modules.php](htdocs/core/modules/societe/doc/doc_generic_odt.modules.php)
- [htdocs/core/modules/stock/doc/doc_generic_stock_odt.modules.php](htdocs/core/modules/stock/doc/doc_generic_stock_odt.modules.php)
- [htdocs/core/modules/supplier_invoice/doc/doc_generic_supplier_invoice_odt.modules.php](htdocs/core/modules/supplier_invoice/doc/doc_generic_supplier_invoice_odt.modules.php)
- [htdocs/core/modules/supplier_invoice/doc/pdf_canelle.modules.php](htdocs/core/modules/supplier_invoice/doc/pdf_canelle.modules.php)
- [htdocs/core/modules/supplier_order/doc/doc_generic_supplier_order_odt.modules.php](htdocs/core/modules/supplier_order/doc/doc_generic_supplier_order_odt.modules.php)
- [htdocs/core/modules/supplier_order/doc/pdf_cornas.modules.php](htdocs/core/modules/supplier_order/doc/pdf_cornas.modules.php)
- [htdocs/core/modules/supplier_order/doc/pdf_muscadet.modules.php](htdocs/core/modules/supplier_order/doc/pdf_muscadet.modules.php)
- [htdocs/core/modules/supplier_proposal/doc/doc_generic_supplier_proposal_odt.modules.php](htdocs/core/modules/supplier_proposal/doc/doc_generic_supplier_proposal_odt.modules.php)
- [htdocs/core/modules/supplier_proposal/doc/pdf_aurore.modules.php](htdocs/core/modules/supplier_proposal/doc/pdf_aurore.modules.php)
- [htdocs/core/modules/user/doc/doc_generic_user_odt.modules.php](htdocs/core/modules/user/doc/doc_generic_user_odt.modules.php)
- [htdocs/core/modules/usergroup/doc/doc_generic_usergroup_odt.modules.php](htdocs/core/modules/usergroup/doc/doc_generic_usergroup_odt.modules.php)
- [htdocs/includes/odtphp/Segment.php](htdocs/includes/odtphp/Segment.php)
- [htdocs/includes/odtphp/SegmentIterator.php](htdocs/includes/odtphp/SegmentIterator.php)
- [htdocs/includes/odtphp/odf.php](htdocs/includes/odtphp/odf.php)
- [htdocs/includes/odtphp/zip/PclZipProxy.php](htdocs/includes/odtphp/zip/PclZipProxy.php)
- [htdocs/includes/odtphp/zip/PhpZipProxy.php](htdocs/includes/odtphp/zip/PhpZipProxy.php)
- [htdocs/modulebuilder/template/core/modules/mymodule/doc/doc_generic_myobject_odt.modules.php](htdocs/modulebuilder/template/core/modules/mymodule/doc/doc_generic_myobject_odt.modules.php)
- [htdocs/recruitment/core/modules/recruitment/doc/doc_generic_recruitmentjobposition_odt.modules.php](htdocs/recruitment/core/modules/recruitment/doc/doc_generic_recruitmentjobposition_odt.modules.php)
- [htdocs/societe/admin/societe.php](htdocs/societe/admin/societe.php)
- [scripts/odt2pdf/odt2pdf.sh](scripts/odt2pdf/odt2pdf.sh)
- [test/phpunit/ODFTest.php](test/phpunit/ODFTest.php)

</details>



## Purpose and Scope

This document describes Dolibarr's document generation system, which transforms business objects (invoices, orders, proposals, contracts, shipments) into formatted PDF or ODT documents. The system handles model selection, template rendering via the `CommonDocGenerator` base class, multi-language output, and file storage.

This is a **PARENT** page. For deep technical details, see:
- [PDF Generation](#7.1) — Covers `pdf.lib.php` helper functions, `CommonDocGenerator` base class, specific PDF models (crabe, sponge, cyan, azur, eratosthene), and TCPDF integration.
- [ODT and Other Document Formats](#7.2) — Covers ODT template generation using the `odtphp` library and `doc_generic_*_odt` modules.

---

## System Architecture

The document generation system bridges business logic with rendering engines. Most generation logic resides in `htdocs/core/modules/{module}/doc/`.

### Logic to Code Mapping

The following diagram maps high-level generation concepts to specific code entities within the Dolibarr codebase.

**Document Generation Pipeline**
```mermaid
graph TB
    subgraph "Natural Language Space"
        PDF_REQ["Request PDF Generation"]
        ODT_REQ["Request ODT Generation"]
        TPL_VARS["Substitution Variables"]
    end

    subgraph "Code Entity Space"
        CDG["CommonDocGenerator<br/>(core/class/commondocgenerator.class.php)"]
        PDF_LIB["pdf.lib.php<br/>(core/lib/pdf.lib.php)"]
        ODF_CLASS["Odf<br/>(includes/odtphp/odf.php)"]
        
        subgraph "PDF Models"
            SPONGE["pdf_sponge<br/>(facture/doc/pdf_sponge.modules.php)"]
            CYAN["pdf_cyan<br/>(propale/doc/pdf_cyan.modules.php)"]
            AZUR["pdf_azur<br/>(propale/doc/pdf_azur.modules.php)"]
        end

        subgraph "ODT Modules"
            GEN_INV["doc_generic_invoice_odt<br/>(facture/doc/doc_generic_invoice_odt.modules.php)"]
        end
    end

    PDF_REQ --> CDG
    ODT_REQ --> CDG
    CDG --> PDF_LIB
    CDG --> ODF_CLASS
    PDF_LIB --> SPONGE
    PDF_LIB --> CYAN
    ODF_CLASS --> GEN_INV
```

**Sources:**
- [htdocs/core/class/commondocgenerator.class.php:39-40]()
- [htdocs/core/lib/pdf.lib.php:35-37]()
- [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:48-49]()
- [htdocs/includes/odtphp/odf.php:31-32]()

---

## Core Infrastructure

### CommonDocGenerator Base Class
The `CommonDocGenerator` abstract class serves as the parent for all document generators (PDF, ODT, etc.). It defines the standard metadata and properties required for a document model, such as page dimensions, margins, and rendering options (e.g., logo, VAT, multi-language). [htdocs/core/class/commondocgenerator.class.php:39-100]()

### PDF Generation Helpers
The `pdf.lib.php` library provides global utility functions for the PDF system:
- `pdf_getFormat()`: Retrieves paper format (A4, US Letter) from setup or autodetection. [htdocs/core/lib/pdf.lib.php:87-119]()
- `pdf_getInstance()`: Initializes the `TCPDF` or `TCPDI` instance with standard Dolibarr margins and constants. [htdocs/core/lib/pdf.lib.php:129-173]()
- `pdf_admin_prepare_head()`: Prepares the administration tabs for PDF configuration. [htdocs/core/lib/pdf.lib.php:49-77]()

---

## PDF Generation (Models and TCPDF)

Dolibarr uses **TCPDF** as the primary engine for PDF generation. Each business module includes one or more "models" (named after aquatic life or scientists) that define the layout.

### Common PDF Models
| Model Name | Module | Class Name | File Path |
|:---|:---|:---|:---|
| **Sponge** | Invoices | `pdf_sponge` | [htdocs/core/modules/facture/doc/pdf_sponge.modules.php]() |
| **Cyan** | Proposals | `pdf_cyan` | [htdocs/core/modules/propale/doc/pdf_cyan.modules.php]() |
| **Azur** | Proposals | `pdf_azur` | [htdocs/core/modules/propale/doc/pdf_azur.modules.php]() |
| **Eratosthene** | Orders | `pdf_eratosthene` | [htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php]() |
| **Einstein** | Orders | `pdf_einstein` | [htdocs/core/modules/commande/doc/pdf_einstein.modules.php]() |
| **Espadon** | Shipments | `pdf_espadon` | [htdocs/core/modules/expedition/doc/pdf_espadon.modules.php]() |
| **Aurore** | Supplier Proposals | `pdf_aurore` | [htdocs/core/modules/supplier_proposal/doc/pdf_aurore.modules.php]() |

### Rendering Pipeline
The typical flow involves the business object calling the `write_file()` method of a model. The model then:
1. Sets up the PDF instance via `pdf_getInstance()`. [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:203-220]()
2. Renders headers, addresses, and logos.
3. Loops through lines (products/services) to render the main table.
4. Adds totals, VAT summaries, and footers.

For details, see [PDF Generation](#7.1).

**Sources:**
- [htdocs/core/lib/pdf.lib.php:129-173]()
- [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:136-159]()
- [htdocs/core/modules/propale/doc/pdf_cyan.modules.php:96-120]()

---

## ODT and Other Document Formats

For users requiring high levels of visual customization without editing PHP code, Dolibarr supports **OpenDocument (ODT)** templates.

### The ODT Engine
The system uses the `odtphp` library (specifically the `Odf` class) to load `.odt` files, substitute variables (e.g., `{object_ref}`, `{company_name}`), and save the result. [htdocs/includes/odtphp/odf.php:31-180]()

### Generic ODT Modules
Most modules include a `doc_generic_*_odt.modules.php` file which acts as the bridge between the Dolibarr object and the `Odf` substitution engine.
- **Invoices:** `doc_generic_invoice_odt` [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php]()
- **Orders:** `doc_generic_order_odt` [htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php]()
- **Projects:** `doc_generic_project_odt` [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php]()

For details, see [ODT and Other Document Formats](#7.2).

---

## Administration and Configuration

The global PDF configuration is managed via `htdocs/admin/pdf.php`. This page allows administrators to set:
- Default paper format (`MAIN_PDF_FORMAT`). [htdocs/admin/pdf.php:70-72]()
- Global margins (Left, Right, Top, Bottom). [htdocs/admin/pdf.php:74-85]()
- Professional ID visibility in addresses (ProfId1 to ProfId6). [htdocs/admin/pdf.php:87-104]()
- Hide details/descriptions/references globally. [htdocs/admin/pdf.php:138-146]()

**Sources:**
- [htdocs/admin/pdf.php:1-160]()
- [htdocs/core/lib/pdf.lib.php:49-77]()

---

