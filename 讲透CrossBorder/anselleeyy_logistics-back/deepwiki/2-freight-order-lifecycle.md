<!-- source: DeepWiki mcp.deepwiki.com · repo anselleeyy/logistics-back · page 2 Freight Order Lifecycle · fetched 2026-11-17 -->

# Freight Order Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the complete lifecycle of freight orders in the logistics management system, from creation to settlement. It covers the key document types, their states, and how they transition through the system.

For information about settlement processing specifically, see [Settlement and Clearing](#2.3).

## Overview

The freight order lifecycle represents the end-to-end process of managing cargo shipments in the logistics system. It begins with order creation and ends with financial settlement after successful delivery.

```mermaid
flowchart LR
    Create["Order Creation\n(填写接货单)"] -->|generates| GoodsBill["Goods Bill\n(HY-prefix)"]
    GoodsBill -->|assigned to driver| Distribution["Ticket Distribution\n(票据分发)"]
    Distribution -->|creates| Contract["Transportation Contract\n(HZ-prefix)"]
    Contract -->|driver completes delivery| DriverArrival["Driver Arrival\n(司机到货回执)"]
    
    DriverArrival -->|if needed| Transit["Transit Information\n(中转信息)"]
    Transit -->|notification| TransitCallback["Transit Callback\n(中转回告)"]
    
    DriverArrival -->|direct delivery| CustomerReceipt["Customer Arrival Receipt\n(客户到货回执)"]
    TransitCallback -->|completes transit| CustomerReceipt
    
    CustomerReceipt -->|notification| PickupCallback["Pickup Callback\n(提货回告)"]
    PickupCallback -->|complete| Settlement["Settlement Processing\n(结算管理)"]
```

Sources:
- [README.md:88-89]()
- [README.md:120-147]()
- [README.md:267-282]()

## Key Document Types

The freight order lifecycle centers around two primary document types:

1. **Goods Bill (货运单)** - Prefix: `HY`
   - Created when a customer requests a shipment
   - Contains shipment details, payment terms, and customer information
   
2. **Transportation Contract (运输合同/货运回执单)** - Prefix: `HZ`
   - Created when a driver is assigned to transport the goods
   - Contains transportation details, driver information, and delivery terms

Each document has a unique identifier generated with its respective prefix followed by a random code.

Sources:
- [README.md:152-160]()
- [README.md:184-189]()

## Document Status Transitions

Both document types go through several status transitions throughout the lifecycle:

| Status | Chinese Term | Description |
|--------|-------------|-------------|
| Created | 已填 | Document has been created but not yet processed |
| Waiting | 待发 | Ready to be assigned/dispatched |
| In Progress | 未到 | Assigned but not yet completed |
| Unresolved | 未结 | Delivered but not yet settled |
| Completed | 已结 | Fully processed and settled |
| Void | 作废 | Cancelled or deleted |

Sources:
- [README.md:166-178]()
- [README.md:210-222]()
- [README.md:258-262]()

## Detailed Lifecycle Phases

### 1. Order Creation (接货管理)

The lifecycle begins when a staff member creates a Goods Bill contract:

```mermaid
flowchart TD
    Start(["Start"]) -->|Staff creates| GoodsBill["Goods Bill (HY-prefix)"]
    GoodsBill -->|Auto-generate| GoodsBillCode["Goods Bill Code\nFormat: HY + random numbers"]
    GoodsBillCode -->|Set initial state| InitialState["Status: 已填 (Created)\nValidity: 无效 (Invalid)\nAudit: 未审核 (Not audited)\nSettlement: 未结账 (Not settled)"]
    InitialState -->|Create event| GoodsBillEvent["GoodsBillEvent\nEvent name: 待发 (Waiting)\nRemark: 单据已填 (Document created)"]
    GoodsBillEvent -->|Create bill info| BillInfo["BillInfo\nType: 货运单 (Goods Bill)\nState: 已填 (Created)"]
    BillInfo -->|Add goods| AddGoods["Add Goods Information"]
    AddGoods -->|Generate receipt| RevertBill["Generate Goods Revert Bill\nID: HZ + random numbers"]
    RevertBill -->|Update status| UpdateBill["Update Goods Bill\nValidity: 有效 (Valid)\nAudit: 审核 (Audited)"]
    UpdateBill --> End(["End"])
```

Sources:
- [README.md:143-146]()
- [README.md:152-193]()

### 2. Ticket Distribution (票据分发)

After order creation, the system assigns drivers to goods bills:

```mermaid
flowchart LR
    Start(["Start"]) -->|Select goods bill| Selection["Select Goods Bill for Distribution"]
    Selection -->|Assign driver| Assignment["Assign Driver to Goods Bill"]
    Assignment -->|Update status| StatusUpdate["Update Bill Status:\n- 未到运单 (Order Not Arrived)\n- 未到车辆 (Vehicle Not Arrived)"]
    StatusUpdate -->|Update shipping time| ShippingTime["Update Shipping Time"]
    ShippingTime --> End(["End"])
```

Sources:
- [README.md:128-130]()

### 3. Transportation Contract (配车管理)

After ticket distribution, the transportation contract is created:

```mermaid
flowchart TD
    Start(["Start"]) -->|Select unassigned bills| Selection["Select Unassigned Goods Bills"]
    Selection -->|Create contract| CreateContract["Create Transportation Contract (HZ-prefix)"]
    CreateContract -->|Set contract status| StatusSet["Set Status: 未出合同 (Contract Not Issued)"]
    StatusSet -->|Create bill info| BillInfo["Create BillInfo\nType: 货运回执单\nState: 已填"]
    BillInfo --> End(["End"])
```

Sources:
- [README.md:233-245]()

### 4. Arrival Management (到货管理)

When goods arrive at the destination:

```mermaid
flowchart TD
    Start(["Start"]) -->|Driver delivers| DriverArrival["Driver Fills Arrival Receipt"]
    DriverArrival -->|Update status| StatusUpdate["Update Goods Bill and Receipt\nStatus: 未结 (Unresolved)"]
    StatusUpdate -->|Customer notification| Notification["Customer Service: Arrival Notification"]
    
    Notification -->|Check if transit needed| Decision{"Transit\nRequired?"}
    Decision -->|Yes| Transit["Create Transit Information"]
    Decision -->|No| CustomerReceipt["Customer Fills Arrival Receipt"]
    
    Transit -->|Update transit info| TransitCallback["Transit Callback Notification"]
    TransitCallback --> CustomerReceipt
    
    CustomerReceipt -->|Update status| FinalStatus["Customer Receipt Complete"]
    FinalStatus -->|Pickup notification| PickupCallback["Pickup Callback Notification"]
    PickupCallback --> End(["End"])
```

Sources:
- [README.md:267-282]()
- [README.md:284-307]()

### 5. Settlement Processing (结算管理)

The final phase is settlement, which occurs after successful delivery:

```mermaid
flowchart LR
    Start(["Start"]) -->|Check settlement type| SettlementType{"Settlement\nType"}
    
    SettlementType -->|Goods Bill| GBSettlement["Goods Bill Settlement\n(货运单结算)"]
    SettlementType -->|Transportation| TransportSettlement["Transportation Settlement\n(运输结算)"]
    SettlementType -->|COD| CODSettlement["Cash on Delivery Settlement\n(代收货款结算)"]
    SettlementType -->|Miscellaneous| MiscSettlement["Miscellaneous Fees Settlement\n(其他杂费结算)"]
    
    GBSettlement -->|Update status| GBComplete["Update to: 已结运单\n(Settled Order)"]
    TransportSettlement -->|Update status| TransComplete["Update to: 已结合同\n(Settled Contract)"]
    CODSettlement -->|Update status| CODComplete["Update to: 已结代收货款\n(Settled COD)"]
    MiscSettlement -->|Create record| MiscComplete["Create Settlement Record"]
    
    GBComplete --> End(["End"])
    TransComplete --> End
    CODComplete --> End
    MiscComplete --> End
```

Sources:
- [README.md:316-351]()

## Business Rules and Edge Cases

### Document Deletion/Cancellation

When a document needs to be deleted or canceled:

1. For Goods Bills:
   - Cannot be physically deleted from the database
   - Status is updated to "作废" (Void)
   - A new event is created with event name "删除货运单"

2. For Transportation Contracts:
   - Similar to goods bills, they cannot be physically deleted
   - Status is updated to "作废" (Void)
   - Bill information state is set to "作废"

Sources:
- [README.md:210-222]()
- [README.md:258-263]()

### Settlement Conditions

1. **Goods Bill Settlement:**
   - Settled when: Amount + Insurance - Deductions = Received Amount
   - Otherwise remains in "未结运单" (Unresolved) status

2. **Transportation Settlement:**
   - Settled when: Transportation Fee + Loading Fee + Additional Fee = Paid Amount
   - Otherwise remains in "未结合同" (Unresolved Contract) status

3. **COD Settlement:**
   - Settled when: Commission Rate * Actual Received Payment = Received Commission
   - Special cases: If Commission Rate > 0 and Actual Received = 0, or if Expected Commission ≠ 0
   - Otherwise remains in "未结代收货款" (Unresolved COD) status

Sources:
- [README.md:316-347]()

## Code Implementation Details

The Freight Order Lifecycle is implemented through several controllers and service classes that manage the different stages of the process:

- **Order Creation:** Handled by creating `GoodsBill` entities with auto-generated `HY`-prefixed codes
- **Ticket Distribution:** Updates the status of existing orders and assigns drivers
- **Transportation Contract:** Creates `CargoReceipt` entities with auto-generated `HZ`-prefixed codes
- **Arrival Management:** Updates status through `GoodsBillEvent` entries
- **Settlement:** Managed by the `ClearController` which handles different types of settlements

Status tracking is maintained through the `BillInfo` and `GoodsBillEvent` entities which track the state changes of documents throughout their lifecycle.

Sources:
- [README.md:151-178]()
- [README.md:183-193]()
- [README.md:214-222]()
- [README.md:240-245]()
- [README.md:324-347]()

## Entity Relationships

The following diagram shows the key entities involved in the freight order lifecycle and their relationships:

```mermaid
erDiagram
    GoodsBill ||--o{ GoodsBillEvent : "tracked by"
    GoodsBill ||--|| BillInfo : "has status"
    GoodsBill ||--o{ CargoReceipt : "assigned to"
    CargoReceipt ||--|| BillInfo : "has status"
    
    GoodsBill {
        string goodsBillCode "HY-prefixed"
        string validity
        string ifAudit
        string ifSettleAccounts
    }
    
    CargoReceipt {
        string goodsRevertBillCode "HZ-prefixed"
        string carriage
        string insurance
        date signTime
    }
    
    GoodsBillEvent {
        string goodsBillId
        string eventName
        string remark
        date occurTime
    }
    
    BillInfo {
        string billType
        string billCode
        string billState
        date writeDate
    }
    
    CustomerBillClear {
        string goodsBillCode
        double balance
        date balanceDate
    }
    
    DriverClear {
        string goodsRevertBillId
        double balance
        date balanceDate
    }
```

Sources:
- [README.md:152-178]()
- [README.md:184-193]()
- [README.md:324-347]()

---

