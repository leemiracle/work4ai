<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 4 Commercial Workflow · fetched 2026-11-17 -->

# Commercial Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/comm/propal/list.php](htdocs/comm/propal/list.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/commande/list.php](htdocs/commande/list.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/compta/facture/list.php](htdocs/compta/facture/list.php)
- [htdocs/contact/list.php](htdocs/contact/list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/contrat/list.php](htdocs/contrat/list.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/list.php](htdocs/expedition/list.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fichinter/list.php](htdocs/fichinter/list.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/commande/list.php](htdocs/fourn/commande/list.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/fourn/facture/list.php](htdocs/fourn/facture/list.php)
- [htdocs/product/list.php](htdocs/product/list.php)
- [htdocs/projet/list.php](htdocs/projet/list.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/societe/list.php](htdocs/societe/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)
- [htdocs/supplier_proposal/list.php](htdocs/supplier_proposal/list.php)

</details>



The Commercial Workflow in Dolibarr represents the end-to-end process for managing business transactions from initial customer/supplier contact through proposal, order, delivery, invoicing, and payment. This document outlines the structure, core classes, and interactions within this workflow.

For information about business object fundamentals, see [CommonObject Architecture](#3.1).

## Overview of the Commercial Document Flow

The commercial workflow in Dolibarr centers around document transformations using `createFrom*()` methods that copy data from source documents. Each document stores its origin via `origin` and `origin_id` properties.

**Sales Workflow (Main Path)**

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> PropalDraft: Propal::create
    PropalDraft --> PropalValidated: valid
    PropalValidated --> PropalSigned: closeProposal
    PropalSigned --> OrderDraft: Commande::createFromProposal
    OrderDraft --> OrderValidated: valid
    OrderValidated --> ShipmentDraft: Expedition::create
    OrderValidated --> InvoiceDraft: Facture::createFromOrder
    ShipmentDraft --> ShipmentValidated: valid
    ShipmentValidated --> InvoiceDraft: Facture::createFromExpedition
    InvoiceDraft --> InvoiceValidated: validate
    InvoiceValidated --> Paid: setPaid
    Paid --> [*]
```

**Purchase Workflow (Supplier Path)**

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> SupplierPropalDraft: SupplierProposal::create
    SupplierPropalDraft --> SupplierPropalValidated: validate
    SupplierPropalValidated --> SupplierOrderDraft: CommandeFournisseur::create
    SupplierOrderDraft --> SupplierOrderValidated: valid
    SupplierOrderValidated --> SupplierOrderApproved: approve
    SupplierOrderApproved --> ReceptionDraft: Reception::create
    SupplierOrderApproved --> SupplierInvoiceDraft: FactureFournisseur::create
    ReceptionDraft --> ReceptionValidated: valid
    SupplierInvoiceDraft --> SupplierInvoiceValidated: validate
    SupplierInvoiceValidated --> SupplierPaid: setPaid
    SupplierPaid --> [*]
```

Documents are linked through the `CommonObject::add_object_linked()` method and retrieved via `CommonObject::fetchObjectLinked()`.

Sources: [htdocs/compta/facture/class/facture.class.php:1268-1546](), [htdocs/commande/class/commande.class.php:528-786](), [htdocs/comm/propal/class/propal.class.php:950-1186](), [htdocs/fourn/class/fournisseur.commande.class.php:1020-1285](), [htdocs/core/class/commonobject.class.php:43-55]()

## Document Types and Object Classes

All commercial documents extend `CommonObject` and follow standardized patterns for lifecycle management. Documents store `element`, `table_element`, `fk_element`, and `ref` for identification.

| Document Type | Main Class | Table | Status Constants (value) | Key Methods |
|---------------|------------|-------|--------------------------|-------------|
| Commercial Proposal | `Propal` | `propal` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_SIGNED (2)`, `STATUS_NOTSIGNED (3)`, `STATUS_BILLED (4)` | `valid()`, `closeProposal()`, `reopen()` |
| Customer Order | `Commande` | `commande` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_SHIPMENTONPROCESS (2)`, `STATUS_CLOSED (3)`, `STATUS_CANCELED (-1)` | `valid()`, `cloture()`, `cancel()`, `setDraft()` |
| Supplier Order | `CommandeFournisseur` | `commande_fournisseur` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_ACCEPTED (2)`, `STATUS_ORDERED (3)`, `STATUS_RECEIVED_PARTIALLY (4)`, `STATUS_RECEIVED_COMPLETELY (5)` | `valid()`, `approve()`, `commande()`, `refuse()` |
| Customer Invoice | `Facture` | `facture` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_CLOSED (2)`, `STATUS_ABANDONED (3)` | `validate()`, `setPaid()`, `setUnpaid()` |
| Supplier Invoice | `FactureFournisseur` | `facture_fourn` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_PAID (2)`, `STATUS_ABANDONED (3)` | `validate()`, `setPaid()`, `setAbandoned()` |
| Shipment | `Expedition` | `expedition` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_CLOSED (2)`, `STATUS_CANCELED (-1)` | `valid()`, `setStatut()`, `setClosed()` |
| Contract | `Contrat` | `contrat` | Line-level: `STATUS_INITIAL (0)`, `STATUS_OPEN (4)`, `STATUS_CLOSED (5)` | `active_line()`, `close_line()` |

All status changes trigger events via `call_trigger()` with context strings like `ORDER_VALIDATE`, `BILL_VALIDATE`, etc.

Sources: [htdocs/compta/facture/class/facture.class.php:66-98](), [htdocs/commande/class/commande.class.php:51-100](), [htdocs/fourn/class/fournisseur.commande.class.php:54-98](), [htdocs/comm/propal/class/propal.class.php:55-110](), [htdocs/fourn/class/fournisseur.facture.class.php:54-85](), [htdocs/core/class/commonobject.class.php:124-138]()

## Customer Workflow

### Commercial Proposals
The workflow typically begins with a proposal (`Propal` class). It tracks the negotiation phase before a formal commitment is made. For implementation details, see [Proposals](#4.1).

```mermaid
stateDiagram-v2
    [*] --> "Draft (0)" : create()
    "Draft (0)" --> "Validated (1)" : validate()
    "Validated (1)" --> "Signed (2)" : closeAsAccepted()
    "Validated (1)" --> "Not Signed (3)" : closeAsRefused()
    "Validated (1)" --> "Billed (4)" : closeAsBilled()
    "Signed (2)" --> "Billed (4)" : closeAsBilled()
```
Sources: [htdocs/comm/propal/class/propal.class.php:134-147](), [htdocs/comm/propal/card.php:111-130]()

### Customer Orders
After a proposal is accepted, a customer order (`Commande` class) is created. This represents the internal commitment to provide goods or services. For implementation details, see [Orders](#4.2).

```mermaid
stateDiagram-v2
    [*] --> "Draft (0)" : create()
    "Draft (0)" --> "Validated (1)" : valid()
    "Validated (1)" --> "Shipment in Process (2)" : setInProcess()
    "Shipment in Process (2)" --> "Closed/Delivered (3)" : cloture()
    "Validated (1)" --> "Canceled (-1)" : cancel()
```
Sources: [htdocs/commande/class/commande.class.php:128-145](), [htdocs/commande/card.php:143-165]()

### Customer Invoices
Customer invoices (`Facture` class) are financial documents extending `CommonInvoice`. They handle standard, replacement, and credit note types. For implementation details, see [Invoices](#4.4).

```mermaid
stateDiagram-v2
    [*] --> Draft0: create
    Draft0 --> Validated1: validate
    Validated1 --> Closed2: setPaid
    Validated1 --> Abandoned3: setAbandoned
```
Sources: [htdocs/compta/facture/class/facture.class.php:66-88](), [htdocs/compta/facture/card.php:122-152]()

## Supplier Workflow

### Supplier Orders
Supplier orders (`CommandeFournisseur` class) manage the procurement process, including multi-step approval if configured. For implementation details, see [Orders](#4.2).

```mermaid
stateDiagram-v2
    [*] --> "Draft (0)" : create()
    "Draft (0)" --> "Validated (1)" : valid()
    "Validated (1)" --> "Approved (2)" : approve()
    "Approved (2)" --> "Ordered (3)" : commande()
    "Ordered (3)" --> "Received (5)" : dispatch()
```
Sources: [htdocs/fourn/class/fournisseur.commande.class.php:122-131](), [htdocs/fourn/commande/card.php:105-135]()

### Supplier Invoices
Supplier invoices (`FactureFournisseur` class) record financial obligations to vendors. For implementation details, see [Invoices](#4.4).

Sources: [htdocs/fourn/class/fournisseur.facture.class.php:54-75](), [htdocs/fourn/facture/card.php:105-121]()

## Document Creation and Transformation Methods

Documents are created from other documents using specialized `createFrom*()` methods that copy line items, customer info, and other properties while maintaining traceability via the `llx_element_element` table.

| Source → Target | Method | Notes |
|-----------------|--------|-------|
| `Propal` → `Commande` | `Commande::createFromProposal()` | Copies lines, dates, and contacts. |
| `Commande` → `Expedition` | `Expedition::create()` | Ships ordered quantities; tracks `fk_origin_line`. |
| `Commande` → `Facture` | `Facture::createFromOrder()` | Sets invoice date; `origin='commande'`. |
| `Expedition` → `Facture` | `Facture::createFromExpedition()` | Invoices shipped quantities only. |

Sources: [htdocs/commande/class/commande.class.php:528-786](), [htdocs/compta/facture/class/facture.class.php:1268-1546](), [htdocs/expedition/class/expedition.class.php:222-445]()

## Contract and Intervention Management

Contracts (`Contrat` class) manage recurring service agreements, while interventions (`Fichinter` class) track on-site technical work. For implementation details, see [Contracts](#4.5).

```mermaid
flowchart TD
    Contract["Contract\nContrat Class"] -->|"manages"| ContractLine["Contract Line\nContratLigne Class"]
    ContractLine -->|"tracks"| Service["Service\nProduct Class"]
    Intervention["Intervention\nFichinter Class"] -->|"bills to"| CustomerInvoice["Customer Invoice\nFacture Class"]
```
Sources: [htdocs/contrat/class/contrat.class.php:41-60](), [htdocs/fichinter/class/fichinter.class.php:41-60]()

## Product and Stock Impact

The commercial workflow triggers stock movements based on module configuration (e.g., `STOCK_CALCULATE_ON_SHIPMENT`).

```mermaid
flowchart TD
    Shipment["Shipment\nExpedition Class"] -->|"decrease stock"| Warehouse["Warehouse\nEntrepot Class"]
    Reception["Reception\nReception Class"] -->|"increase stock"| Warehouse
```
Sources: [htdocs/expedition/class/expedition.class.php:48-60](), [htdocs/reception/class/reception.class.php:41-60]()

## Common Base Classes

The commercial document objects inherit from common base classes providing shared logic for lines, totals, and document generation.

```mermaid
classDiagram
    CommonObject <|-- CommonInvoice
    CommonObject <|-- CommonOrder
    CommonInvoice <|-- Facture
    CommonInvoice <|-- FactureFournisseur
    CommonOrder <|-- Commande
    CommonOrder <|-- CommandeFournisseur
    
    class CommonObject {
        +id: int
        +element: string
        +table_element: string
        +fetch()
        +create()
    }
```
Sources: [htdocs/core/class/commonobject.class.php:54-138](), [htdocs/compta/facture/class/facture.class.php:66-78](), [htdocs/commande/class/commande.class.php:51-75]()

---

