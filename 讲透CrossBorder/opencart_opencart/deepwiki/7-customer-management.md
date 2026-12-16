<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 7 Customer Management · fetched 2026-11-17 -->

# Customer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/authorize.php](upload/admin/controller/common/authorize.php)
- [upload/admin/controller/common/forgotten.php](upload/admin/controller/common/forgotten.php)
- [upload/admin/controller/common/login.php](upload/admin/controller/common/login.php)
- [upload/admin/controller/common/logout.php](upload/admin/controller/common/logout.php)
- [upload/admin/controller/cron/gdpr.php](upload/admin/controller/cron/gdpr.php)
- [upload/admin/controller/customer/customer.php](upload/admin/controller/customer/customer.php)
- [upload/admin/controller/customer/customer_approval.php](upload/admin/controller/customer/customer_approval.php)
- [upload/admin/controller/customer/gdpr.php](upload/admin/controller/customer/gdpr.php)
- [upload/admin/controller/mail/authorize.php](upload/admin/controller/mail/authorize.php)
- [upload/admin/controller/mail/gdpr.php](upload/admin/controller/mail/gdpr.php)
- [upload/admin/controller/marketing/affiliate.php](upload/admin/controller/marketing/affiliate.php)
- [upload/admin/controller/marketing/contact.php](upload/admin/controller/marketing/contact.php)
- [upload/admin/controller/marketing/coupon.php](upload/admin/controller/marketing/coupon.php)
- [upload/admin/controller/marketing/marketing.php](upload/admin/controller/marketing/marketing.php)
- [upload/admin/controller/sale/returns.php](upload/admin/controller/sale/returns.php)
- [upload/admin/controller/startup/authorize.php](upload/admin/controller/startup/authorize.php)
- [upload/admin/controller/startup/login.php](upload/admin/controller/startup/login.php)
- [upload/admin/controller/startup/permission.php](upload/admin/controller/startup/permission.php)
- [upload/admin/controller/tool/upload.php](upload/admin/controller/tool/upload.php)
- [upload/admin/controller/user/api.php](upload/admin/controller/user/api.php)
- [upload/admin/controller/user/profile.php](upload/admin/controller/user/profile.php)
- [upload/admin/controller/user/user.php](upload/admin/controller/user/user.php)
- [upload/admin/controller/user/user_permission.php](upload/admin/controller/user/user_permission.php)
- [upload/admin/language/en-gb/common/authorize.php](upload/admin/language/en-gb/common/authorize.php)
- [upload/admin/language/en-gb/common/forgotten.php](upload/admin/language/en-gb/common/forgotten.php)
- [upload/admin/language/en-gb/customer/customer.php](upload/admin/language/en-gb/customer/customer.php)
- [upload/admin/language/en-gb/customer/gdpr.php](upload/admin/language/en-gb/customer/gdpr.php)
- [upload/admin/language/en-gb/mail/authorize.php](upload/admin/language/en-gb/mail/authorize.php)
- [upload/admin/language/en-gb/mail/authorize_reset.php](upload/admin/language/en-gb/mail/authorize_reset.php)
- [upload/admin/language/en-gb/mail/gdpr_approve.php](upload/admin/language/en-gb/mail/gdpr_approve.php)
- [upload/admin/language/en-gb/mail/gdpr_delete.php](upload/admin/language/en-gb/mail/gdpr_delete.php)
- [upload/admin/language/en-gb/mail/gdpr_deny.php](upload/admin/language/en-gb/mail/gdpr_deny.php)
- [upload/admin/language/en-gb/mail/gdpr_export.php](upload/admin/language/en-gb/mail/gdpr_export.php)
- [upload/admin/language/en-gb/user/profile.php](upload/admin/language/en-gb/user/profile.php)
- [upload/admin/model/customer/customer.php](upload/admin/model/customer/customer.php)
- [upload/admin/model/user/user.php](upload/admin/model/user/user.php)
- [upload/admin/view/template/catalog/attribute_form.twig](upload/admin/view/template/catalog/attribute_form.twig)
- [upload/admin/view/template/catalog/category_form.twig](upload/admin/view/template/catalog/category_form.twig)
- [upload/admin/view/template/catalog/download_form.twig](upload/admin/view/template/catalog/download_form.twig)
- [upload/admin/view/template/catalog/filter_form.twig](upload/admin/view/template/catalog/filter_form.twig)
- [upload/admin/view/template/catalog/information_form.twig](upload/admin/view/template/catalog/information_form.twig)
- [upload/admin/view/template/catalog/manufacturer_form.twig](upload/admin/view/template/catalog/manufacturer_form.twig)
- [upload/admin/view/template/catalog/option_form.twig](upload/admin/view/template/catalog/option_form.twig)
- [upload/admin/view/template/catalog/review_form.twig](upload/admin/view/template/catalog/review_form.twig)
- [upload/admin/view/template/common/authorize.twig](upload/admin/view/template/common/authorize.twig)
- [upload/admin/view/template/common/authorize_reset.twig](upload/admin/view/template/common/authorize_reset.twig)
- [upload/admin/view/template/common/authorize_unlock.twig](upload/admin/view/template/common/authorize_unlock.twig)
- [upload/admin/view/template/common/forgotten.twig](upload/admin/view/template/common/forgotten.twig)
- [upload/admin/view/template/common/forgotten_reset.twig](upload/admin/view/template/common/forgotten_reset.twig)
- [upload/admin/view/template/common/login.twig](upload/admin/view/template/common/login.twig)
- [upload/admin/view/template/customer/custom_field_form.twig](upload/admin/view/template/customer/custom_field_form.twig)
- [upload/admin/view/template/customer/customer_approval_list.twig](upload/admin/view/template/customer/customer_approval_list.twig)
- [upload/admin/view/template/customer/customer_form.twig](upload/admin/view/template/customer/customer_form.twig)
- [upload/admin/view/template/customer/customer_group_form.twig](upload/admin/view/template/customer/customer_group_form.twig)
- [upload/admin/view/template/customer/gdpr_list.twig](upload/admin/view/template/customer/gdpr_list.twig)
- [upload/admin/view/template/design/banner_form.twig](upload/admin/view/template/design/banner_form.twig)
- [upload/admin/view/template/design/layout_form.twig](upload/admin/view/template/design/layout_form.twig)
- [upload/admin/view/template/localisation/geo_zone_form.twig](upload/admin/view/template/localisation/geo_zone_form.twig)
- [upload/admin/view/template/localisation/tax_class_form.twig](upload/admin/view/template/localisation/tax_class_form.twig)
- [upload/admin/view/template/mail/authorize.twig](upload/admin/view/template/mail/authorize.twig)
- [upload/admin/view/template/mail/authorize_reset.twig](upload/admin/view/template/mail/authorize_reset.twig)
- [upload/admin/view/template/mail/gdpr_approve.twig](upload/admin/view/template/mail/gdpr_approve.twig)
- [upload/admin/view/template/mail/gdpr_delete.twig](upload/admin/view/template/mail/gdpr_delete.twig)
- [upload/admin/view/template/mail/gdpr_deny.twig](upload/admin/view/template/mail/gdpr_deny.twig)
- [upload/admin/view/template/mail/gdpr_export.twig](upload/admin/view/template/mail/gdpr_export.twig)
- [upload/admin/view/template/marketing/affiliate_form.twig](upload/admin/view/template/marketing/affiliate_form.twig)
- [upload/admin/view/template/marketing/contact.twig](upload/admin/view/template/marketing/contact.twig)
- [upload/admin/view/template/marketing/coupon_form.twig](upload/admin/view/template/marketing/coupon_form.twig)
- [upload/admin/view/template/user/api_form.twig](upload/admin/view/template/user/api_form.twig)
- [upload/catalog/controller/account/account.php](upload/catalog/controller/account/account.php)
- [upload/catalog/controller/account/authorize.php](upload/catalog/controller/account/authorize.php)
- [upload/catalog/controller/account/forgotten.php](upload/catalog/controller/account/forgotten.php)
- [upload/catalog/controller/account/login.php](upload/catalog/controller/account/login.php)
- [upload/catalog/controller/account/password.php](upload/catalog/controller/account/password.php)
- [upload/catalog/controller/information/gdpr.php](upload/catalog/controller/information/gdpr.php)
- [upload/catalog/controller/mail/authorize.php](upload/catalog/controller/mail/authorize.php)
- [upload/catalog/controller/startup/authorize.php](upload/catalog/controller/startup/authorize.php)
- [upload/catalog/language/en-gb/account/account.php](upload/catalog/language/en-gb/account/account.php)
- [upload/catalog/language/en-gb/account/authorize.php](upload/catalog/language/en-gb/account/authorize.php)
- [upload/catalog/language/en-gb/account/forgotten.php](upload/catalog/language/en-gb/account/forgotten.php)
- [upload/catalog/language/en-gb/account/password.php](upload/catalog/language/en-gb/account/password.php)
- [upload/catalog/language/en-gb/account/register.php](upload/catalog/language/en-gb/account/register.php)
- [upload/catalog/language/en-gb/checkout/register.php](upload/catalog/language/en-gb/checkout/register.php)
- [upload/catalog/language/en-gb/information/contact.php](upload/catalog/language/en-gb/information/contact.php)
- [upload/catalog/language/en-gb/information/gdpr.php](upload/catalog/language/en-gb/information/gdpr.php)
- [upload/catalog/language/en-gb/mail/gdpr.php](upload/catalog/language/en-gb/mail/gdpr.php)
- [upload/catalog/model/account/address.php](upload/catalog/model/account/address.php)
- [upload/catalog/model/account/affiliate.php](upload/catalog/model/account/affiliate.php)
- [upload/catalog/model/account/customer.php](upload/catalog/model/account/customer.php)
- [upload/catalog/model/account/gdpr.php](upload/catalog/model/account/gdpr.php)
- [upload/catalog/model/account/returns.php](upload/catalog/model/account/returns.php)
- [upload/catalog/model/account/reward.php](upload/catalog/model/account/reward.php)
- [upload/catalog/model/account/transaction.php](upload/catalog/model/account/transaction.php)
- [upload/catalog/model/account/wishlist.php](upload/catalog/model/account/wishlist.php)
- [upload/catalog/model/catalog/review.php](upload/catalog/model/catalog/review.php)

</details>



The Customer Management system in OpenCart handles all aspects of customer data, including registration, account management, authentication, and administrative functions. This document details the technical architecture and key components of customer-related functionality in OpenCart.

## Purpose and Scope

This documentation covers the following aspects of the Customer Management system:

- Customer data structure and storage.
- Customer registration and account creation.
- Admin panel customer management capabilities.
- Customer account functionality (Wishlist, Rewards, Returns).
- Integration with checkout process.
- Customer authentication and security.
- GDPR and compliance tools.

## Customer Data Architecture

The Customer Management system is distributed across both admin and catalog (frontend) components, with models that handle the underlying data operations.

```mermaid
flowchart TB
    subgraph "Admin Interface"
        AdminCustomerController["CustomerController\nadmin/controller/customer/customer.php"]
        AdminCustomerModel["CustomerModel\nadmin/model/customer/customer.php"]
    end
    
    subgraph "Catalog Interface"
        AccountRegister["RegisterController\ncatalog/controller/account/register.php"]
        AccountLogin["LoginController\ncatalog/controller/account/login.php"]
        AccountAddress["AddressController\ncatalog/controller/account/address.php"]
        CatalogCustomerModel["CustomerModel\ncatalog/model/account/customer.php"]
    end
    
    subgraph "Database Tables"
        CustomerTable[("oc_customer")]
        AddressTable[("oc_address")]
        CustomerGroupTable[("oc_customer_group")]
        CustomerHistoryTable[("oc_customer_history")]
        CustomerIPTable[("oc_customer_ip")]
        CustomerRewardTable[("oc_customer_reward")]
        CustomerTransactionTable[("oc_customer_transaction")]
        CustomerWishlistTable[("oc_customer_wishlist")]
        CustomerLoginTable[("oc_customer_login")]
    end
    
    AdminCustomerController --> AdminCustomerModel
    AccountRegister --> CatalogCustomerModel
    AccountLogin --> CatalogCustomerModel
    AccountAddress --> CatalogCustomerModel
    
    AdminCustomerModel --> CustomerTable
    AdminCustomerModel --> AddressTable
    AdminCustomerModel --> CustomerHistoryTable
    AdminCustomerModel --> CustomerIPTable
    AdminCustomerModel --> CustomerRewardTable
    AdminCustomerModel --> CustomerTransactionTable
    
    CatalogCustomerModel --> CustomerTable
    CatalogCustomerModel --> AddressTable
    CatalogCustomerModel --> CustomerLoginTable
    CatalogCustomerModel --> CustomerIPTable
    CatalogCustomerModel --> CustomerWishlistTable
    
    CustomerTable --> CustomerGroupTable
```

Sources: 
- [upload/admin/controller/customer/customer.php:10-119]()
- [upload/catalog/model/account/customer.php:10-64]()

## Customer Data Structure

The main customer entity contains personal information, authentication details, and preferences. Password security is handled via `password_hash()` with the `PASSWORD_DEFAULT` algorithm.

```mermaid
classDiagram
    class Customer {
        customer_id: int
        customer_group_id: int
        store_id: int
        language_id: int
        firstname: string
        lastname: string
        email: string
        telephone: string
        password: string (Hashed)
        newsletter: bool
        status: bool
        safe: bool
        custom_field: json
        ip: string
        date_added: datetime
    }
    
    class Address {
        address_id: int
        customer_id: int
        firstname: string
        lastname: string
        company: string
        address_1: string
        address_2: string
        city: string
        postcode: string
        country_id: int
        zone_id: int
        custom_field: json
        default: bool
    }
    
    Customer "1" --> "*" Address: has
```

Sources:
- [upload/catalog/model/account/customer.php:40-54]()
- [upload/catalog/model/account/customer.php:90-92]()

## Customer Registration and Approval

The registration flow involves validation, persistence, and an optional approval step managed via the `oc_customer_approval` table.

### Registration Logic
When a customer registers, the system checks the `approval` flag of the assigned `customer_group_id`. If enabled, the customer's status is set to `0` and an entry is created in the approval model.

```mermaid
sequenceDiagram
    participant User
    participant RegisterController as catalog/controller/account/register
    participant CustomerModel as catalog/model/account/customer
    participant ApprovalModel as catalog/model/account/approval
    
    User->>RegisterController: Submit Form
    RegisterController->>CustomerModel: addCustomer(data)
    Note over CustomerModel: Hash Password
    CustomerModel->>CustomerModel: Check Customer Group Approval
    alt Approval Required
        CustomerModel->>ApprovalModel: addApproval(customer_id, 'customer')
        CustomerModel-->>RegisterController: customer_id (status=0)
    else No Approval
        CustomerModel-->>RegisterController: customer_id (status=1)
    end
```

Sources:
- [upload/catalog/model/account/customer.php:40-64]()
- [upload/admin/controller/customer/customer_approval.php:16-118]()

## Admin Customer Management

The Admin interface provides tools for manual overrides, credit management, and GDPR compliance.

### Customer Management Tools
| Tool | Implementation | File Reference |
| :--- | :--- | :--- |
| **Customer List** | `getList()` with filters for IP, email, and status. | [upload/admin/controller/customer/customer.php:137-241]() |
| **GDPR Requests** | Management of data deletion and export requests. | [upload/admin/controller/mail/gdpr.php]() |
| **Custom Fields** | JSON-encoded dynamic fields stored in `custom_field`. | [upload/catalog/model/account/customer.php:52-52]() |
| **Reward Points** | Management of `oc_customer_reward` entries. | [upload/catalog/model/account/customer.php:171-173]() |

### Administrative Configuration
Store-wide customer settings are managed in the main settings controller:
- **Login Display Prices**: `config_customer_price` determines if prices are visible to guests.
- **Max Login Attempts**: `config_login_attempts` controls brute-force protection.
- **Account Terms**: `config_account_id` links to an Information page for registration terms.

Sources:
- [upload/admin/controller/customer/customer.php:10-119]()
- [upload/admin/model/customer/customer.php:11-45]()
- [upload/admin/view/template/customer/customer_form.twig:1-1000]()

## Authentication and Security

### Frontend Login Flow
The `Login::login()` method performs several security checks before establishing a session:
1. **Brute Force**: Checks `getLoginAttempts()` against `config_login_attempts`.
2. **Approval**: Verifies the customer's `status` is active.
3. **Session Token**: Generates a `customer_token` for URL-based session persistence.

```mermaid
flowchart TD
    LoginReq["Login Request"] --> BruteCheck{"Brute Force Check\n(config_login_attempts)"}
    BruteCheck -->|Exceeded| ErrorAttempts["Error: Too many attempts"]
    BruteCheck -->|OK| Auth{"Verify Password\n(password_verify)"}
    Auth -->|Fail| LogAttempt["addLoginAttempt()"]
    Auth -->|Success| StatusCheck{"Customer Status == 1?"}
    StatusCheck -->|No| ErrorApproved["Error: Account needs approval"]
    StatusCheck -->|Yes| SessionStart["Create customer_token\nSet session->data['customer']"]
```

Sources:
- [upload/catalog/controller/account/login.php:108-150]()
- [upload/catalog/controller/account/login.php:157-168]()

### Security Features
- **Password Requirements**: Admin can configure minimum length and character complexity (uppercase, numbers, symbols).
- **Authorized Devices**: Tracks `oc_customer_authorize` to detect logins from new browsers/IPs.
- **IP Logging**: Every login records the IP via `addLogin()`.

Sources:
- [upload/catalog/controller/account/login.php:188-188]()
- [upload/admin/controller/common/authorize.php]()
- [upload/catalog/controller/account/authorize.php]()

## Account Functionality

### Address Book
Managed via `Opencart\Catalog\Model\Account\Address`. Customers can have multiple addresses, with one designated as `default`.
- [upload/catalog/model/account/address.php]()

### Wishlist
Authenticated customers have their wishlist persisted in the database (`oc_customer_wishlist`). If a guest adds items to a wishlist and then logs in, the session-based wishlist is migrated to the database.
- [upload/catalog/controller/account/login.php:177-185]()

### Returns
Returns are handled by `Opencart\Admin\Controller\Sale\Returns`. Administrators can define custom `return_status`, `return_action`, and `return_reason`.
- [upload/admin/controller/sale/returns.php:16-120]()

## Marketing and Affiliates
Customers can also act as affiliates. This is handled via the `oc_customer_affiliate` table.
- **Tracking**: Affiliates use a unique `tracking` code to identify referrals.
- **Payment**: Supports Cheque, PayPal, and Bank Transfer.

Sources:
- [upload/admin/controller/marketing/affiliate.php:102-118]()
- [upload/catalog/model/account/affiliate.php]()
- [upload/admin/view/template/marketing/affiliate_form.twig:1-1000]()

## GDPR and Privacy
OpenCart includes a GDPR toolset for handling data requests.
- **Policy Link**: `config_gdpr_id` defines the privacy policy page.
- **Request Management**: Admin can view and process requests for data export or account deletion.

Sources:
- [upload/admin/controller/mail/gdpr.php]()
- [upload/catalog/controller/information/gdpr.php]()

---

