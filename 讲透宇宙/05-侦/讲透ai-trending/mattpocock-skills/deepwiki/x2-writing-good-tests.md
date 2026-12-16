<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · extra page Writing Good Tests · fetched 2026-12-01 -->

# Writing Good Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/engineering/tdd/tests.md](skills/engineering/tdd/tests.md)

</details>



## Purpose and Scope

This page explains the guidance in `skills/engineering/tdd/tests.md`: prefer integration-style tests that verify observable behavior through public interfaces over tests coupled to implementation details. It also covers tautological tests and the characteristics the document identifies for good tests. For mocking guidance, see [Mocking at System Boundaries](4.2.2); for the wider TDD workflow, see [Test-Driven Development](4.2). [skills/engineering/tdd/tests.md:1-77]()

Sources: [skills/engineering/tdd/tests.md:1-77]()

---

## Core Philosophy: Behavior vs Implementation

A good test describes **what** the system does, rather than **how** it does it. The tests guidance calls for testing behavior that users or callers care about, using public APIs, and writing tests that survive internal refactors. [skills/engineering/tdd/tests.md:17-23]()

### Decision Tree: Is This a Good Test?

The decision tree summarizes the tests document’s criteria: use the public interface, verify observable behavior, and avoid deriving the expected result using the same logic as the implementation. A test should also survive refactoring without a behavior change. [skills/engineering/tdd/tests.md:17-23]()

```mermaid
flowchart TD
    Start["Test written"]
    Public{"Uses public API only"}
    Behavior{"Verifies observable behavior"}
    Independent{"Expected value is independent"}
    Refactor{"Survives internal refactoring"}
    Good["Good test"]
    Bad["Implementation-detail or tautological test"]

    Start --> Public
    Public -->|"Yes"| Behavior
    Public -->|"No"| Bad
    Behavior -->|"Yes"| Independent
    Behavior -->|"No"| Bad
    Independent -->|"Yes"| Refactor
    Independent -->|"No"| Bad
    Refactor -->|"Yes"| Good
    Refactor -->|"No"| Bad
```

Sources: [skills/engineering/tdd/tests.md:17-23](), [skills/engineering/tdd/tests.md:38-46](), [skills/engineering/tdd/tests.md:63-77]()

---

## Integration-Style Tests

The guidance describes integration-style tests as tests that exercise real interfaces rather than mocking internal parts. Its checkout example creates a cart, adds a product, calls `checkout`, and checks that the result status is `"confirmed"`. [skills/engineering/tdd/tests.md:5-14]()

### Characteristics

| Characteristic | Meaning in the guidance |
|---|---|
| Behavior-focused | Tests behavior users or callers care about. [skills/engineering/tdd/tests.md:17-20]() |
| Public-interface based | Uses the public API rather than internal parts. [skills/engineering/tdd/tests.md:5-5](), [skills/engineering/tdd/tests.md:20-20]() |
| Refactor-resistant | Survives internal refactors that do not change behavior. [skills/engineering/tdd/tests.md:21-21]() |
| Describes what, not how | Names and assertions focus on the behavior rather than implementation steps. [skills/engineering/tdd/tests.md:22-22]() |
| One logical assertion | Keeps the test focused on one logical assertion. [skills/engineering/tdd/tests.md:23-23]() |

Sources: [skills/engineering/tdd/tests.md:5-23]()

### Example: Good Integration Test

The checkout test is a good example because it drives the cart and checkout through their interfaces, then checks the externally visible status rather than asserting how checkout is implemented. [skills/engineering/tdd/tests.md:8-14]()

Sources: [skills/engineering/tdd/tests.md:8-14]()

### System Mapping: Public Interfaces

This diagram connects natural-language behavior to the function names used in the tests document. The checkout behavior is exercised through `createCart`, `cart.add`, and `checkout`; user retrieval is checked by calling `createUser` and then `getUser`. [skills/engineering/tdd/tests.md:8-14](), [skills/engineering/tdd/tests.md:55-60]()

```mermaid
flowchart LR
    CheckoutBehavior["User can check out with valid cart"]
    CreateCart["createCart"]
    AddProduct["cart.add"]
    Checkout["checkout"]
    Confirmed["result.status is confirmed"]

    RetrieveUserBehavior["Created user can be retrieved"]
    CreateUser["createUser"]
    GetUser["getUser"]
    UserName["retrieved.name is Alice"]

    CheckoutBehavior --> CreateCart
    CreateCart --> AddProduct
    AddProduct --> Checkout
    Checkout --> Confirmed

    RetrieveUserBehavior --> CreateUser
    CreateUser --> GetUser
    GetUser --> UserName
```

Sources: [skills/engineering/tdd/tests.md:8-14](), [skills/engineering/tdd/tests.md:55-60]()

---

## Anti-Patterns

### 1. Implementation-Detail Tests

Implementation-detail tests are coupled to internal structure. The document’s checkout example mocks `paymentService` and checks whether `process` was called with the cart total. Its red flags include mocking internal collaborators, testing private methods, asserting on call counts or order, and tests that break after refactoring without a behavior change. [skills/engineering/tdd/tests.md:25-45]()

Sources: [skills/engineering/tdd/tests.md:25-45]()

### 2. External Verification (Bypassing Interface)

The tests guidance flags verification through external means instead of through the interface. Its example contrasts checking a database row directly after `createUser` with checking that the created user can be retrieved by calling `getUser`. [skills/engineering/tdd/tests.md:45-61]()

Sources: [skills/engineering/tdd/tests.md:45-61]()

### 3. Tautological Tests

A tautological test derives its expected value by repeating the implementation’s logic, so the test can pass by construction. The document contrasts recomputing a total by reducing the input items with asserting against the independent literal `15`. [skills/engineering/tdd/tests.md:63-77]()

Sources: [skills/engineering/tdd/tests.md:63-77]()

---

## Regression Guards and Test Longevity

The guidance describes good tests as behavior-focused, based on public APIs, and able to survive internal refactors. It also calls for an independent expected value and one logical assertion per test. Together, these criteria make a test useful as a regression guard: it checks a behavior contract without binding the test to internal structure or reproducing the implementation’s calculation. [skills/engineering/tdd/tests.md:17-23](), [skills/engineering/tdd/tests.md:63-77]()

### Characteristics of a Reliable Regression Guard

- **Survives refactoring:** A test should remain valid through internal changes that do not change behavior. [skills/engineering/tdd/tests.md:21-21]()
- **Checks behavior:** It verifies behavior users or callers care about through a public API. [skills/engineering/tdd/tests.md:19-20]()
- **Uses an independent expected value:** The expected result should not be recomputed using the same logic as the implementation. [skills/engineering/tdd/tests.md:63-77]()
- **Has a focused assertion:** The guidance recommends one logical assertion per test. [skills/engineering/tdd/tests.md:23-23]()

Sources: [skills/engineering/tdd/tests.md:17-23](), [skills/engineering/tdd/tests.md:63-77]()

---

## Code Comparison: Good vs. Bad

The diagram pairs the examples in `tests.md`: assert checkout’s confirmed status rather than a payment-service call; verify a created user through `getUser` rather than a database query; and compare a calculated total with an independent literal rather than a recomputed sum. [skills/engineering/tdd/tests.md:8-14](), [skills/engineering/tdd/tests.md:29-36](), [skills/engineering/tdd/tests.md:47-77]()

```mermaid
flowchart TB
    BadCheckout["checkout calls paymentService.process"]
    GoodCheckout["user can checkout with valid cart"]

    BadUser["createUser saves to database"]
    GoodUser["createUser makes user retrievable"]

    BadTotal["Expected total recomputed from items"]
    GoodTotal["Expected total is independent literal"]

    BadCheckout -->|"Prefer behavior assertion"| GoodCheckout
    BadUser -->|"Prefer public retrieval interface"| GoodUser
    BadTotal -->|"Prefer independent expected value"| GoodTotal
```

Sources: [skills/engineering/tdd/tests.md:8-14](), [skills/engineering/tdd/tests.md:29-36](), [skills/engineering/tdd/tests.md:47-77]()

---

## Summary of Guidelines

| Principle | Guideline |
|---|---|
| **Behavior over implementation** | Test what the system does, not how it does it. [skills/engineering/tdd/tests.md:22-22]() |
| **Public interfaces** | Exercise real interfaces rather than mocking internal parts. [skills/engineering/tdd/tests.md:5-5]() |
| **Observable behavior** | Verify behavior users or callers care about. [skills/engineering/tdd/tests.md:19-20]() |
| **Refactor resistance** | Prefer tests that survive internal refactors. [skills/engineering/tdd/tests.md:21-21]() |
| **Independent expected values** | Do not derive the expected value by repeating the implementation’s calculation. [skills/engineering/tdd/tests.md:63-77]() |
| **Focused tests** | Keep each test to one logical assertion. [skills/engineering/tdd/tests.md:23-23]() |

Sources: [skills/engineering/tdd/tests.md:1-77]()

---

