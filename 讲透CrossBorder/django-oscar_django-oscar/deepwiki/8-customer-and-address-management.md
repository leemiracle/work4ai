<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 8 Customer and Address Management · fetched 2026-11-17 -->

# Customer and Address Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/oscar/apps/analytics/abstract_models.py](src/oscar/apps/analytics/abstract_models.py)
- [src/oscar/apps/catalogue/reviews/__init__.py](src/oscar/apps/catalogue/reviews/__init__.py)
- [src/oscar/apps/catalogue/reviews/abstract_models.py](src/oscar/apps/catalogue/reviews/abstract_models.py)
- [src/oscar/apps/catalogue/reviews/admin.py](src/oscar/apps/catalogue/reviews/admin.py)
- [src/oscar/apps/catalogue/reviews/migrations/0005_productreview_code.py](src/oscar/apps/catalogue/reviews/migrations/0005_productreview_code.py)
- [src/oscar/apps/customer/abstract_models.py](src/oscar/apps/customer/abstract_models.py)
- [src/oscar/apps/customer/apps.py](src/oscar/apps/customer/apps.py)
- [src/oscar/apps/customer/forms.py](src/oscar/apps/customer/forms.py)
- [src/oscar/apps/customer/mixins.py](src/oscar/apps/customer/mixins.py)
- [src/oscar/apps/customer/views.py](src/oscar/apps/customer/views.py)
- [src/oscar/apps/payment/abstract_models.py](src/oscar/apps/payment/abstract_models.py)
- [src/oscar/apps/voucher/abstract_models.py](src/oscar/apps/voucher/abstract_models.py)
- [src/oscar/apps/wishlists/abstract_models.py](src/oscar/apps/wishlists/abstract_models.py)
- [src/oscar/templates/oscar/customer/anon_order_form.html](src/oscar/templates/oscar/customer/anon_order_form.html)
- [tests/functional/customer/test_order_status.py](tests/functional/customer/test_order_status.py)

</details>



## Purpose and Scope

This document describes Django Oscar's Customer and Address Management system, which handles user accounts, stores and validates customer shipping and billing addresses, and manages customer-related features like wishlists and browsing history. This system provides the foundation for personalized e-commerce experiences in Django Oscar.

For details on customer data and authentication, see [Customer Models](#8.1).
For details on address structures and validation, see [Address Models](#8.2).
For details on tracking customer behavior and wishlists, see [Customer History and Wishlists](#8.3).

## System Architecture

Django Oscar's customer system extends Django's built-in authentication framework while maintaining modularity through abstract models.

### Core Components

```mermaid
graph TD
    subgraph "Customer and Address Management"
        UserModel["User Model (AbstractUser)"]
        AddressModel["AbstractAddress"]
        UserAddressModel["UserAddress"]
        ProductAlert["ProductAlert"]
        WishlistModel["AbstractWishList"]
        ProductHistory["AbstractUserProductView"]
        
        UserModel --- ProductAlert
        UserModel --- UserAddressModel
        UserAddressModel --- AddressModel
        UserModel --- WishlistModel
        UserModel --- ProductHistory
    end
    
    subgraph "Integration Points"
        Checkout["Checkout (CheckoutSessionMixin)"]
        Order["Order (AbstractOrder)"]
        Basket["Basket (AbstractBasket)"]
        
        UserModel --- Checkout
        AddressModel --- Order
        UserModel --- Basket
    end
```

Sources: [src/oscar/apps/customer/abstract_models.py:45-51](), [src/oscar/apps/wishlists/abstract_models.py:10-23](), [src/oscar/apps/analytics/abstract_models.py:78-81]()

## Customer Models

The customer model architecture is built around extending Django's authentication system via `AbstractUser`. Oscar provides a default implementation that uses the email address as the primary identifier instead of a username.

### Customer Model Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAccount["Customer Account"]
        AuthBackend["Login Mechanism"]
        Alert["Stock Notification"]
    end

    subgraph "Code Entity Space"
        AbstractUser["AbstractUser (customer.abstract_models)"]
        EmailBackend["EmailBackend (customer.auth_backends)"]
        ProductAlert["AbstractProductAlert (customer.abstract_models)"]
        CustomerDispatcher["CustomerDispatcher (customer.utils)"]
        
        UserAccount <--> AbstractUser
        AuthBackend <--> EmailBackend
        Alert <--> ProductAlert
        AbstractUser -- "notifies via" --> CustomerDispatcher
    end
```

### Key Features
- **Authentication**: Oscar defaults to email-based authentication using `EmailBackend`. [src/oscar/apps/customer/abstract_models.py:73-73]()
- **Registration**: Managed via `AccountRegistrationView` and `RegisterUserMixin`, which handles user creation and optional registration emails. [src/oscar/apps/customer/views.py:65-69](), [src/oscar/apps/customer/mixins.py:41-47]()
- **Communication**: The `CustomerDispatcher` handles sending emails for registration, password resets, and notifications. [src/oscar/apps/customer/utils.py:28-28]()
- **Stock Alerts**: Customers (and anonymous users via email) can subscribe to `ProductAlert` instances to be notified when products return to stock. [src/oscar/apps/customer/abstract_models.py:124-142]()

For details, see [Customer Models](#8.1).

Sources: [src/oscar/apps/customer/abstract_models.py:45-73](), [src/oscar/apps/customer/views.py:65-96](), [src/oscar/apps/customer/mixins.py:41-55]()

## Address Models

Oscar provides a robust address management system that separates saved user addresses from the static addresses captured on orders.

### Address Hierarchy

| Model | Purpose | Source File |
| :--- | :--- | :--- |
| `AbstractAddress` | Base fields (name, lines, city, postcode) | `address.abstract_models` |
| `UserAddress` | A saved address in a customer's address book | `address.abstract_models` |
| `ShippingAddress` | The address used for a specific order's delivery | `order.abstract_models` |
| `BillingAddress` | The address used for a specific order's payment | `order.abstract_models` |
| `PartnerAddress` | The physical location of a partner/vendor | `partner.abstract_models` |

### Address Management Features
1. **Address Book**: Customers manage their saved addresses via `AddressListView` and `AddressCreateView`. [src/oscar/apps/customer/apps.py:33-36]()
2. **Verification**: Order addresses often include a verification hash to allow guest users to view order status securely. [src/oscar/apps/customer/mixins.py:106-107]()

For details, see [Address Models](#8.2).

Sources: [src/oscar/apps/customer/views.py:36-38](), [src/oscar/apps/customer/apps.py:159-178]()

## Customer History and Wishlists

Oscar tracks customer engagement through browsing history and explicit wishlists.

### History and Wishlist Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        History["Recently Viewed"]
        Wishlist["Shopping List"]
        Review["Product Feedback"]
    end

    subgraph "Code Entity Space"
        UserProductView["AbstractUserProductView (analytics.abstract_models)"]
        WishListModel["AbstractWishList (wishlists.abstract_models)"]
        ProductReview["AbstractProductReview (catalogue.reviews.abstract_models)"]
        
        History <--> UserProductView
        Wishlist <--> WishListModel
        Review <--> ProductReview
    end
```

### Key Features
- **Browsing History**: Tracked via `AbstractUserProductView` in the analytics app. [src/oscar/apps/analytics/abstract_models.py:78-85]()
- **Wishlists**: Supports multiple lists per user with visibility settings (Private, Shared, Public). [src/oscar/apps/wishlists/abstract_models.py:10-50]()
- **Product Reviews**: Allows both registered and anonymous users to leave scores and feedback. [src/oscar/apps/catalogue/reviews/abstract_models.py:17-54]()

For details, see [Customer History and Wishlists](#8.3).

Sources: [src/oscar/apps/analytics/abstract_models.py:78-85](), [src/oscar/apps/wishlists/abstract_models.py:10-50](), [src/oscar/apps/catalogue/reviews/abstract_models.py:17-54]()

## Common Workflows

### Anonymous Order Status Check
Guest users can view their order status by providing their email and order number. Oscar validates this using a hash in the URL and the email stored in the session.
- **Form**: `AnonymousOrderForm` [src/oscar/apps/customer/forms.py:22-22]()
- **Validation**: `AnonymousOrderMixin.get_object` checks the verification hash. [src/oscar/apps/customer/mixins.py:104-111]()

### User Registration
1. User submits `EmailUserCreationForm`. [src/oscar/apps/customer/forms.py:107-111]()
2. `RegisterUserMixin` saves the user and triggers the `user_registered` signal. [src/oscar/apps/customer/mixins.py:42-51]()
3. `AbstractUser.save()` migrates any existing anonymous stock alerts to the new account. [src/oscar/apps/customer/abstract_models.py:115-121]()

Sources: [src/oscar/apps/customer/mixins.py:41-55](), [src/oscar/apps/customer/abstract_models.py:103-121](), [tests/functional/customer/test_order_status.py:18-29]()

---

