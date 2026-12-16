<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 9 Human Resources · fetched 2026-11-17 -->

# Human Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/setup/doctype/branch/branch.json](erpnext/setup/doctype/branch/branch.json)
- [erpnext/setup/doctype/department/department.json](erpnext/setup/doctype/department/department.json)
- [erpnext/setup/doctype/employee/employee.js](erpnext/setup/doctype/employee/employee.js)
- [erpnext/setup/doctype/employee/employee.json](erpnext/setup/doctype/employee/employee.json)
- [erpnext/setup/doctype/employee/employee.py](erpnext/setup/doctype/employee/employee.py)
- [erpnext/setup/doctype/employee/employee_list.js](erpnext/setup/doctype/employee/employee_list.js)
- [erpnext/setup/doctype/employee/test_employee.py](erpnext/setup/doctype/employee/test_employee.py)
- [erpnext/utilities/__init__.py](erpnext/utilities/__init__.py)
- [erpnext/utilities/activation.py](erpnext/utilities/activation.py)

</details>



## Purpose and Scope

ERPNext’s HR-related functionality in this scope centers on the `Employee` master and organizational data such as departments, designations, and reporting relationships. The `Employee` DocType also stores lifecycle, contact, and profile information. [erpnext/setup/doctype/employee/employee.json:13-122]()

Full payroll and leave management reside in the separate `frappe/hrms` app. This parent page provides an overview and links to [Employee Master Data](#9.1) and [Maintenance and Scheduling](#9.2) for details.

Sources: [erpnext/setup/doctype/employee/employee.json:13-122]()

## Employee Master Data

`Employee` is the central personnel record. Its fields include company, department, designation, `reports_to`, status, dates of employment, contact details, and work-history tables. [erpnext/setup/doctype/employee/employee.py:46-115]() The DocType uses a naming series, and its controller derives `employee_name` from the employee’s name fields during validation. [erpnext/setup/doctype/employee/employee.json:13-42]() [erpnext/setup/doctype/employee/employee.py:120-135]()

The reporting relationship is hierarchical: the `Employee` controller inherits from `NestedSet` and sets `reports_to` as its parent field. Departments are also configured as a tree, using `parent_department` as their parent field. [erpnext/setup/doctype/employee/employee.py:29-29]() [erpnext/setup/doctype/employee/employee.py:118-118]() [erpnext/setup/doctype/department/department.json:91-101]() For field definitions, organizational hierarchy, user permissions, and lifecycle details, see [Employee Master Data](#9.1).

Sources: [erpnext/setup/doctype/employee/employee.py:29-29](), [erpnext/setup/doctype/employee/employee.py:46-135](), [erpnext/setup/doctype/employee/employee.json:13-42](), [erpnext/setup/doctype/department/department.json:91-101]()

### Employee and Organization Entities

This diagram connects the HR terms used in ERPNext to their DocTypes, controller, and relationship fields.

```mermaid
flowchart TD
    Employee["Employee DocType"]
    EmployeeController["Employee class"]
    NestedSet["NestedSet"]
    ReportsTo["reports_to"]
    Department["Department DocType"]
    ParentDepartment["parent_department"]
    Designation["Designation Link"]
    Company["Company Link"]

    Employee --> EmployeeController
    EmployeeController --> NestedSet
    Employee --> ReportsTo
    ReportsTo --> Employee
    Employee --> Department
    Employee --> Designation
    Employee --> Company
    Department --> ParentDepartment
    ParentDepartment --> Department
```

Sources: [erpnext/setup/doctype/employee/employee.py:29-29](), [erpnext/setup/doctype/employee/employee.py:118-118](), [erpnext/setup/doctype/employee/employee.json:35-42](), [erpnext/setup/doctype/department/department.json:33-47](), [erpnext/setup/doctype/department/department.json:91-101]()

### Employee Form and Controller

The Employee form exposes company, department, designation, reporting, and user-link fields. Its client controller filters the department selection by the Employee’s company and provides a “Create User” action that calls `erpnext.setup.doctype.employee.employee.create_user`. [erpnext/setup/doctype/employee/employee.json:35-42]() [erpnext/setup/doctype/employee/employee.js:29-44]() [erpnext/setup/doctype/employee/employee.js:46-96]()

```mermaid
flowchart LR
    EmployeeForm["Employee form"]
    EmployeeJSON["employee.json"]
    EmployeeJS["employee.js"]
    DepartmentQuery["department query filtered by company"]
    CreateUserAction["Create User action"]
    CreateUserMethod["employee.create_user"]

    EmployeeForm --> EmployeeJSON
    EmployeeForm --> EmployeeJS
    EmployeeJS --> DepartmentQuery
    EmployeeJS --> CreateUserAction
    CreateUserAction --> CreateUserMethod
```

Sources: [erpnext/setup/doctype/employee/employee.json:35-42](), [erpnext/setup/doctype/employee/employee.js:29-44](), [erpnext/setup/doctype/employee/employee.js:46-96]()

## Maintenance and Scheduling

Maintenance Schedule and Maintenance Visit are covered by the child page [Maintenance and Scheduling](#9.2), which documents their DocTypes, scheduling logic, and relationships to warranty claims and assets. This parent page does not detail those workflows.

Sources: [erpnext/setup/doctype/employee/employee.json:13-122]()

## Child Pages

- **[Employee Master Data](#9.1)** — Employee DocType fields, organizational hierarchy, department and designation management, user permissions, and lifecycle fields.
- **[Maintenance and Scheduling](#9.2)** — Maintenance Schedule and Maintenance Visit DocTypes, scheduling logic, and integration with warranty claims and assets.

Sources: [erpnext/setup/doctype/employee/employee.json:13-122]()

---

