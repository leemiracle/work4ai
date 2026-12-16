<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 3 Business Objects · fetched 2026-11-17 -->

# Business Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)

</details>



## Purpose and Scope

This page documents Dolibarr's **Business Objects** architecture—the foundational layer of classes representing business entities such as customers, products, invoices, orders, and contracts. All business objects inherit from the `CommonObject` base class, which provides standardized CRUD operations, metadata management, trigger integration, and UI generation capabilities.

For detailed information about specific business object types, see:
- Third parties (customers, prospects, suppliers): [Third Parties](#3.2)
- Products and services: [Products and Services](#3.3)
- Contacts: [Contacts](#3.4)
- Users and membership: [Users and Members](#3.5)

For information about document-specific objects (invoices, orders, proposals), see [Commercial Workflow](#4).

---

## CommonObject Base Class

The `CommonObject` class ([htdocs/core/class/commonobject.class.php:54]()) serves as the abstract parent class for all business entities. It provides a consistent interface and common functionality across all business objects in Dolibarr.

### Core Responsibilities

**CommonObject Class Structure**

```mermaid
classDiagram
    class CommonObject {
        +DoliDB db
        +int id
        +int entity
        +string element
        +string table_element
        +array fields
        +string error
        +array errors
        +array array_options
        +int create(User user)
        +int fetch(int id, string ref)
        +int update(User user, int notrigger)
        +int delete(User user)
        +int call_trigger(string triggerName, User user)
        +int fetchObjectLinked()
        +int setStatut(int status)
        +string getLibStatut(int mode)
        +int insertExtraFields()
        +int updateExtraFields()
    }
    
    class DolDeprecationHandler {
        <<trait>>
    }
    
    class CommonTrigger {
        <<trait>>
        +string TRIGGER_PREFIX
        +int call_trigger(string triggerName, User user)
    }
    
    CommonObject --|> DolDeprecationHandler : uses
    CommonObject --|> CommonTrigger : uses
```

**Sources:** [htdocs/core/class/commonobject.class.php:54-152]()

### Essential Properties

| Property | Type | Description |
|----------|------|-------------|
| `$db` | `DoliDB` | Database handler instance [htdocs/core/class/commonobject.class.php:67]() |
| `$id` | `int` | Primary key identifier [htdocs/core/class/commonobject.class.php:72]() |
| `$element` | `string` | Element type identifier (e.g., 'product', 'societe', 'facture') [htdocs/core/class/commonobject.class.php:108]() |
| `$table_element` | `string` | Database table name without prefix [htdocs/core/class/commonobject.class.php:126]() |
| `$fields` | `array` | Metadata array defining structure, validation, and UI rendering [htdocs/core/class/commonobject.class.php:156]() |
| `$entity` | `int` | Multi-company entity ID [htdocs/core/class/commonobject.class.php:77]() |
| `$array_options` | `array` | Extrafields key-value storage [htdocs/core/class/commonobject.class.php:152]() |

**Sources:** [htdocs/core/class/commonobject.class.php:59-156]()

---

## The $fields Metadata Array

The `$fields` property is a powerful metadata array that serves as a **single source of truth** for both database schema definition and UI generation. Each business object class defines this array to describe its table structure and presentation requirements.

### Structure and Format

```mermaid
graph LR
    FIELDS["$fields array"] --> FIELDNAME1["'fieldname1'"]
    FIELDS --> FIELDNAME2["'fieldname2'"]
    
    FIELDNAME1 --> TYPE["type: 'varchar(100)'<br/>'integer'<br/>'double(24,8)'<br/>'date'<br/>'text'<br/>'select'<br/>etc."]
    FIELDNAME1 --> LABEL["label: translation key"]
    FIELDNAME1 --> VISIBLE["visible: -6 to 6<br/>controls list/form display"]
    FIELDNAME1 --> ENABLED["enabled: condition<br/>when field is active"]
    FIELDNAME1 --> NOTNULL["notnull: 1/0<br/>database constraint"]
```

### Field Definition Options

| Option | Type | Description |
|--------|------|-------------|
| `type` | string | Data type: `varchar(x)`, `integer`, `price`, `date`, `boolean`, etc. [htdocs/core/class/commonobject.class.php:158-168]() |
| `label` | string | Translation key for field label [htdocs/core/class/commonobject.class.php:171]() |
| `enabled` | string\|int | Condition for field management (e.g. `isModEnabled("multicurrency")`) [htdocs/core/class/commonobject.class.php:175]() |
| `visible` | int | Visibility: `-6` to `6` controlling display in lists and forms [htdocs/core/class/commonobject.class.php:156]() |
| `notnull` | int | Database constraint: `1`=Required, `0`=Optional [htdocs/core/class/commonobject.class.php:156]() |
| `searchall` | int | Include in quick search: `1`=Yes [htdocs/core/class/commonobject.class.php:156]() |

**Sources:** [htdocs/core/class/commonobject.class.php:156-175]()

---

## Business Object Inheritance Hierarchy

Dolibarr organizes business objects into a hierarchy with `CommonObject` at the root. Specialized intermediate classes like `CommonInvoice` and `CommonOrder` provide shared functionality for commercial documents.

**Complete Business Object Hierarchy**

```mermaid
classDiagram
    class CommonObject {
        <<abstract>>
        +create()
        +fetch()
        +update()
        +delete()
    }
    
    class CommonInvoice {
        <<abstract>>
    }
    
    class CommonOrder {
        <<abstract>>
    }
    
    class Facture {
        +ref
        +total_ttc
    }
    
    class FactureFournisseur {
        +ref
        +total_ttc
    }
    
    class Commande {
        +ref
        +billed
    }
    
    class CommandeFournisseur {
        +ref
        +billed
    }
    
    class Propal {
        +ref
        +price
    }
    
    CommonObject <|-- CommonInvoice
    CommonObject <|-- CommonOrder
    CommonObject <|-- Propal
    
    CommonInvoice <|-- Facture
    CommonInvoice <|-- FactureFournisseur
    
    CommonOrder <|-- Commande
    CommonOrder <|-- CommandeFournisseur
```

**Sources:** [htdocs/compta/facture/class/facture.class.php:66](), [htdocs/fourn/class/fournisseur.facture.class.php:54](), [htdocs/commande/class/commande.class.php:51](), [htdocs/fourn/class/fournisseur.commande.class.php:54](), [htdocs/comm/propal/class/propal.class.php:55]()

### Key Classes and Elements

| Class | Element | Table Element | Description |
|-------|---------|---------------|-------------|
| `Facture` | `facture` | `facture` | Customer Invoice [htdocs/compta/facture/class/facture.class.php:73-78]() |
| `FactureFournisseur` | `invoice_supplier` | `facture_fourn` | Supplier Invoice [htdocs/fourn/class/fournisseur.facture.class.php:61-66]() |
| `Commande` | `commande` | `commande` | Sales Order [htdocs/commande/class/commande.class.php:58-69]() |
| `CommandeFournisseur` | `order_supplier` | `commande_fournisseur` | Purchase Order [htdocs/fourn/class/fournisseur.commande.class.php:61-66]() |
| `Propal` | `propal` | `propal` | Commercial Proposal [htdocs/comm/propal/class/propal.class.php:68-73]() |
| `Expedition` | `shipping` | `expedition` | Shipment [htdocs/expedition/card.php:117]() |

---

## Document Workflow and Conversion

Business objects facilitate the commercial workflow through conversion methods. Objects track their origin using `origin` and `origin_id` properties to maintain the link to the preceding document in the chain.

**Code Entity Space Workflow**

```mermaid
graph LR
    PROPAL["class Propal<br/>(htdocs/comm/propal/class/propal.class.php)"] -->|"createFromProposal()"| ORDER["class Commande<br/>(htdocs/commande/class/commande.class.php)"]
    ORDER -->|"createFromOrder()"| INVOICE["class Facture<br/>(htdocs/compta/facture/class/facture.class.php)"]
    ORDER -->|"createFromOrder()"| SHIPMENT["class Expedition<br/>(htdocs/expedition/class/expedition.class.php)"]
    
    subgraph "Origin Tracking"
        ORIGIN["$object->origin"]
        ORIGINID["$object->origin_id"]
    end
```

### Conversion Examples

*   **Proposal to Order**: `Commande` can be created from a `Propal` [htdocs/commande/card.php:151]().
*   **Order to Invoice**: `Facture` can be created from a `Commande` [htdocs/compta/facture/card.php:122]().
*   **Order to Shipment**: `Expedition` is generated from a `Commande` origin [htdocs/expedition/card.php:118]().

**Sources:** [htdocs/compta/facture/card.php:104-122](), [htdocs/commande/card.php:105-143](), [htdocs/expedition/card.php:88-118]()

---

## CRUD Operations and UI Pattern

Dolibarr uses a standardized pattern for object management pages (cards). These pages load the business object and use its properties to render the UI.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    UI_VIEW["'View Object Card'"] --> CODE_CARD["htdocs/{module}/card.php"]
    CODE_CARD --> FETCH["$object->fetch($id)"]
    CODE_CARD --> HOOKS["$hookmanager->initHooks(array('globalcard', ...))"]
    CODE_CARD --> EXTRA["$extrafields->fetch_name_optionals_label()"]
    
    subgraph "Standard CRUD Actions"
        ACT_ADD["action == 'add'"]
        ACT_UPDATE["action == 'update'"]
        ACT_DELETE["action == 'delete'"]
    end
    
    CODE_CARD --> ACT_ADD
    CODE_CARD --> ACT_UPDATE
    CODE_CARD --> ACT_DELETE
```

### Common Card Pattern
1.  **Environment Load**: `main.inc.php` is included to initialize `$db`, `$user`, `$conf`, and `$langs`.
2.  **Object Initialization**: The specific class (e.g., `Facture`) is instantiated [htdocs/compta/facture/card.php:122]().
3.  **Fetch**: Data is loaded from the database via `$object->fetch($id)` [htdocs/compta/facture/card.php:144]().
4.  **Extrafields**: Custom attributes are loaded via the `ExtraFields` class [htdocs/compta/facture/card.php:126]().
5.  **Hooks**: UI extension points are initialized via `$hookmanager->initHooks()` [htdocs/compta/facture/card.php:152]().

**Sources:** [htdocs/compta/facture/card.php:45-152](), [htdocs/commande/card.php:42-151](), [htdocs/fourn/facture/card.php:39-121]()

---

