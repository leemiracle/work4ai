<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Employee & Contract Management · fetched 2026-11-17 -->

# Employee & Contract Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/barcodes/__manifest__.py](addons/barcodes/__manifest__.py)
- [addons/barcodes/views/res_partner_views.xml](addons/barcodes/views/res_partner_views.xml)
- [addons/crm/static/tests/crm_rainbowman.test.js](addons/crm/static/tests/crm_rainbowman.test.js)
- [addons/crm/static/tests/tours/crm_rainbowman.js](addons/crm/static/tests/tours/crm_rainbowman.js)
- [addons/crm/wizard/crm_lead_lost_views.xml](addons/crm/wizard/crm_lead_lost_views.xml)
- [addons/hr/models/hr_employee.py](addons/hr/models/hr_employee.py)
- [addons/hr/models/hr_employee_public.py](addons/hr/models/hr_employee_public.py)
- [addons/hr/models/hr_job.py](addons/hr/models/hr_job.py)
- [addons/hr/models/hr_version.py](addons/hr/models/hr_version.py)
- [addons/hr/static/src/scss/hr.scss](addons/hr/static/src/scss/hr.scss)
- [addons/hr/tests/__init__.py](addons/hr/tests/__init__.py)
- [addons/hr/tests/common.py](addons/hr/tests/common.py)
- [addons/hr/tests/test_get_employee_working_periods.py](addons/hr/tests/test_get_employee_working_periods.py)
- [addons/hr/tests/test_hr_employee.py](addons/hr/tests/test_hr_employee.py)
- [addons/hr/tests/test_hr_employee_rights.py](addons/hr/tests/test_hr_employee_rights.py)
- [addons/hr/tests/test_hr_version.py](addons/hr/tests/test_hr_version.py)
- [addons/hr/tests/test_hr_version_contract_overlap.py](addons/hr/tests/test_hr_version_contract_overlap.py)
- [addons/hr/views/hr_employee_public_views.xml](addons/hr/views/hr_employee_public_views.xml)
- [addons/hr/views/hr_employee_views.xml](addons/hr/views/hr_employee_views.xml)
- [addons/hr/views/hr_job_views.xml](addons/hr/views/hr_job_views.xml)
- [addons/hr/views/res_users.xml](addons/hr/views/res_users.xml)
- [addons/hr_attendance/models/hr_version.py](addons/hr_attendance/models/hr_version.py)
- [addons/hr_attendance/security/ir.access.csv](addons/hr_attendance/security/ir.access.csv)
- [addons/hr_holidays/tests/test_res_partner.py](addons/hr_holidays/tests/test_res_partner.py)
- [addons/hr_recruitment/data/hr_recruitment_data.xml](addons/hr_recruitment/data/hr_recruitment_data.xml)
- [addons/hr_recruitment/models/hr_applicant.py](addons/hr_recruitment/models/hr_applicant.py)
- [addons/hr_recruitment/models/hr_job.py](addons/hr_recruitment/models/hr_job.py)
- [addons/hr_recruitment/models/hr_recruitment_source.py](addons/hr_recruitment/models/hr_recruitment_source.py)
- [addons/hr_recruitment/security/ir.access.csv](addons/hr_recruitment/security/ir.access.csv)
- [addons/hr_recruitment/static/src/js/tours/hr_recruitment.js](addons/hr_recruitment/static/src/js/tours/hr_recruitment.js)
- [addons/hr_recruitment/static/src/scss/job_add_applicants.scss](addons/hr_recruitment/static/src/scss/job_add_applicants.scss)
- [addons/hr_recruitment/tests/test_recruitment.py](addons/hr_recruitment/tests/test_recruitment.py)
- [addons/hr_recruitment/tests/test_recruitment_allowed_user_ids.py](addons/hr_recruitment/tests/test_recruitment_allowed_user_ids.py)
- [addons/hr_recruitment/tests/test_recruitment_talent_pools.py](addons/hr_recruitment/tests/test_recruitment_talent_pools.py)
- [addons/hr_recruitment/views/hr_applicant_views.xml](addons/hr_recruitment/views/hr_applicant_views.xml)
- [addons/hr_recruitment/views/hr_job_views.xml](addons/hr_recruitment/views/hr_job_views.xml)
- [addons/hr_recruitment/wizard/__init__.py](addons/hr_recruitment/wizard/__init__.py)
- [addons/hr_recruitment/wizard/applicant_refuse_reason.py](addons/hr_recruitment/wizard/applicant_refuse_reason.py)
- [addons/hr_recruitment/wizard/applicant_refuse_reason_views.xml](addons/hr_recruitment/wizard/applicant_refuse_reason_views.xml)
- [addons/hr_recruitment/wizard/job_add_applicants_views.xml](addons/hr_recruitment/wizard/job_add_applicants_views.xml)
- [addons/hr_recruitment_skills/models/hr_applicant.py](addons/hr_recruitment_skills/models/hr_applicant.py)
- [addons/hr_recruitment_skills/models/hr_job.py](addons/hr_recruitment_skills/models/hr_job.py)
- [addons/hr_recruitment_skills/tests/test_applicant_skills.py](addons/hr_recruitment_skills/tests/test_applicant_skills.py)
- [addons/hr_recruitment_skills/views/hr_applicant_views.xml](addons/hr_recruitment_skills/views/hr_applicant_views.xml)
- [addons/hr_recruitment_skills/views/hr_job_views.xml](addons/hr_recruitment_skills/views/hr_job_views.xml)
- [addons/hr_recruitment_survey/models/hr_applicant.py](addons/hr_recruitment_survey/models/hr_applicant.py)
- [addons/hr_recruitment_survey/tests/__init__.py](addons/hr_recruitment_survey/tests/__init__.py)
- [addons/hr_recruitment_survey/tests/recruitment_survey_common.py](addons/hr_recruitment_survey/tests/recruitment_survey_common.py)
- [addons/hr_recruitment_survey/tests/test_recruitment_survey_link_expiration.py](addons/hr_recruitment_survey/tests/test_recruitment_survey_link_expiration.py)
- [addons/hr_recruitment_survey/tests/test_recruitment_survey_link_permissions.py](addons/hr_recruitment_survey/tests/test_recruitment_survey_link_permissions.py)
- [addons/hr_recruitment_survey/wizard/hr_recruitment_survey_invite.py](addons/hr_recruitment_survey/wizard/hr_recruitment_survey_invite.py)
- [addons/hr_recruitment_survey/wizard/survey_invite_views.xml](addons/hr_recruitment_survey/wizard/survey_invite_views.xml)
- [addons/hr_skills/static/src/fields/boolean_toggle_load/boolean_toggle_load.js](addons/hr_skills/static/src/fields/boolean_toggle_load/boolean_toggle_load.js)
- [addons/mail/models/mail_scheduled_message.py](addons/mail/models/mail_scheduled_message.py)
- [addons/mail/static/src/core/web/dialog_patch.js](addons/mail/static/src/core/web/dialog_patch.js)
- [addons/mail/static/src/core/web/mail_composer_attachment_selector.js](addons/mail/static/src/core/web/mail_composer_attachment_selector.js)
- [addons/mail/views/mail_scheduled_message_views.xml](addons/mail/views/mail_scheduled_message_views.xml)
- [addons/point_of_sale/views/res_partner_view.xml](addons/point_of_sale/views/res_partner_view.xml)
- [addons/project/static/tests/project_task_calendar.test.js](addons/project/static/tests/project_task_calendar.test.js)
- [addons/sale/static/tests/tours/mail_attachment_removal_test_tour.js](addons/sale/static/tests/tours/mail_attachment_removal_test_tour.js)
- [addons/sales_team/views/crm_team_member_views.xml](addons/sales_team/views/crm_team_member_views.xml)
- [addons/sales_team/views/crm_team_views.xml](addons/sales_team/views/crm_team_views.xml)
- [addons/survey/controllers/main.py](addons/survey/controllers/main.py)
- [addons/survey/models/survey_survey.py](addons/survey/models/survey_survey.py)
- [addons/survey/static/src/views/form/survey_invite_form_controller.js](addons/survey/static/src/views/form/survey_invite_form_controller.js)
- [addons/survey/tests/test_survey_invite.py](addons/survey/tests/test_survey_invite.py)
- [addons/survey/wizard/survey_invite.py](addons/survey/wizard/survey_invite.py)
- [addons/survey/wizard/survey_invite_views.xml](addons/survey/wizard/survey_invite_views.xml)
- [addons/web/static/src/views/fields/contact_image/contact_image_field.xml](addons/web/static/src/views/fields/contact_image/contact_image_field.xml)
- [odoo/addons/base/views/res_partner_views.xml](odoo/addons/base/views/res_partner_views.xml)
- [odoo/addons/base/views/res_users_views.xml](odoo/addons/base/views/res_users_views.xml)

</details>



The HR system manages employee records, contract information, and associated historical data with a versioning mechanism. This page documents the core `hr.employee` and `hr.version` models, the work entry generation pipeline, employee public views, presence status, skills, and recruitment integration (including `hr.job` and `hr_recruitment`).

---

## Core Architecture

Odoo's HR system uses a dual-model architecture that leverages the ORM's `_inherits` mechanism to connect the stable employee record to versioned employee data capturing historical contract details.

### Model Relationship and Versioning

The main employee record is represented by the model `hr.employee`. It delegates versioned fields and contract information to the model `hr.version` which stores snapshots of the employee record over time (including contract dates, job title, department, wage, and so on).

**Diagram: Model Relationships for Employee & Versioning**

```mermaid
graph TB
    Employee["hr.employee<br/>(Main Employee Record)"]
    Version["hr.version<br/>(Employee Record Versions)"]
    CurrentVersion["current_version_id<br/>(Computed Current Version)"]
    VersionsList["version_ids<br/>(All Versions)"]
    Resource["resource.resource<br/>(Resource Scheduling Entity)"]
    User["res.users<br/>(User Account)"]

    Employee -->|"_inherits (version_id)"| Version
    Employee -->|holds pointer| CurrentVersion
    Employee -->|has many| VersionsList
    Employee -->|linked to| Resource
    Employee -->|optional linked to| User

    CurrentVersion -.->|active version| Version
    VersionsList -.->|all versions| Version

    Version -->|"date_version (effective date)"| DateField["date_version<br/>(Effective Date)"]
    Version -->|"contract period"| ContractPeriod["contract_date_start & contract_date_end"]
```

This architecture enables maintaining a stable `hr.employee` record while tracking changes in contracts and other employment attributes over time.

| Model          | Role / Description                                 |
|----------------|---------------------------------------------------|
| `hr.employee`  | Main employee entity. Links to active `hr.version` and user/resource. |
| `hr.version`   | Historical employee record snapshot with contract and work info.    |
| `res.users`    | User account for system login, linked to employee.                   |
| `resource.resource` | Scheduling resource related to the employee.                       |

Sources: [addons/hr/models/hr_employee.py:29-73](), [addons/hr/models/hr_version.py:34-176]()

---

### Field Delegation Using _inherits

The `hr.employee` model uses `_inherits = {'hr.version': 'version_id'}` to delegate key employee fields related to contracts and job information. This pattern means all fields defined in `hr.version` are accessible transparently on `hr.employee`.

| Field on hr.employee   | Delegation / Description                          | Access Control (Groups)               |
|-----------------------|-------------------------------------------------|-------------------------------------|
| `version_id`          | Computed from `current_version_id`               | `hr.group_hr_user`                   |
| `current_version_id`  | Stored relation to active version                | No group restriction                 |
| `version_ids`         | One2many list of all versions                     | `hr.group_hr_user`                   |
| `contract_date_start` | Related to `version_id.contract_date_start`       | `hr.group_hr_manager`                |
| `department_id`       | Inherited field from `hr.version`                 | No restriction                      |
| `job_id`              | Inherited field from `hr.version`                 | No restriction                      |

Legacy and additional fields such as `resource_id` (resource scheduling entity) and `user_id` (login) are related fields on `hr.employee`.

Sources: [addons/hr/models/hr_employee.py:43-73](), [addons/hr/models/hr_version.py:127-143]()

---

## Version Lifecycle & Selection

### Current Version Computation

The field `current_version_id` in `hr.employee` denotes the active contractual version of the employee. It is computed by selecting the latest `hr.version` record where the `date_version` is less than or equal to the current date.

```python
@api.depends('version_ids.date_version', 'version_ids.active', 'active')
def _compute_current_version_id(self):
    for employee in self:
        version = self.env['hr.version'].search(
            [('employee_id', 'in', employee.ids), ('date_version', '<=', fields.Date.today()), ('active', '=', True)],
            order='date_version desc',
            limit=1,
        )
        employee.current_version_id = version or employee.version_ids[:1]
```

A daily scheduled action (`ir_cron_data_employee_update_current_version`) ensures `current_version_id` remains consistent with contract changes.

### Contract Overlap Prevention

`hr.version` has constraints to prevent overlapping effective periods (contracts) for the same employee. The `_check_contracts` method enforces that no two active versions overlap in their contract date ranges.

Conceptually:

- Each version has a `date_version` indicating its effective start.
- Contract start and end dates must not overlap with any other existing version for the same employee.

Violation raises `ValidationError`.

Sources: [addons/hr/models/hr_employee.py:523-541](), [addons/hr/models/hr_version.py:22-25](), [addons/hr/tests/test_hr_version.py:58-86]()

---

## Work Entry Generation (hr.work.entry)

Work entries represent periods of work, leaves, or absences. These are generated for employees based on their work calendars, attendances, or planning (depending on configuration).

### Work Entry Generation Pipeline

```mermaid
graph TD
    Trigger["Manual or Cron Trigger"]
    HrVersion["hr.version._generate_work_entries()"]
    SourceSelector{"work_entry_source"}
    CalendarSource["resource.calendar (Work Schedule)"]
    AttendanceSource["Attendance App Data"]
    PlanningSource["Planning Module Data"]

    Trigger --> HrVersion
    HrVersion --> SourceSelector
    SourceSelector -->|calendar| CalendarSource
    SourceSelector -->|attendance| AttendanceSource
    SourceSelector -->|planning| PlanningSource
    CalendarSource --> CreateEntries["Create hr.work.entry Records"]
```

- `hr.version` has a `work_entry_source` field defining the source of work entries (`calendar`, `attendance`, `planning`).
- When generating entries, the system collects intervals from the source and creates corresponding `hr.work.entry` records.
- Leaves (`hr.leave`) confirmed for employees automatically generate corresponding absence-type work entries for the leave period and type.

### Implementation Details

- The default `work_entry_source` is `'calendar'`.
- For `calendar` source:
  - Working intervals are retrieved via `_get_attendance_intervals`, which queries the linked `resource.calendar`.
  - Intervals are localized according to employee timezone.
- Conflicts (over 24h work in a day) are detected with `_mark_conflicting_work_entries`, updating the work entry state to `'conflict'`.
- Leaves generate work entries via `_work_entry_from_leave` [addons/hr_work_entry/models/hr_version.py:27-119](), [addons/hr_work_entry/models/hr_work_entry.py:18-165]().

Sources: [addons/hr_work_entry/models/hr_version.py:27-119](), [addons/hr_work_entry/models/hr_work_entry.py:18-165]()

---

### Work Entry Management UI

The `hr_work_entry` module provides a calendar interface to manage work entries.

```mermaid
graph TD
    User["User"]
    CalendarView["hr.work.entry Calendar View"]
    Controller["WorkEntryCalendarController"]
    Model["WorkEntryCalendarModel"]
    ORM["ORM Service (RPC)"]
    Backend["hr.work.entry Backend"]

    User -->|Interacts| CalendarView
    CalendarView -->|Calls| Controller
    Controller -->|Uses state| Model
    Model -->|RPC calls| ORM
    ORM -->|CRUD| Backend

    Controller -->|action_split(record)| Backend
    Controller -->|onMultiDelete(selectedCells)| Backend
    Controller -->|onMultiReplace(values, selectedCells)| Backend
    Controller -->|onResetWorkEntries(selectedCells)| Backend

    Model -->|updateData(), multiReplaceRecords(), resetWorkEntries()| Backend
```

#### Key Frontend Components

- **`WorkEntryCalendarController`**: Extends core `CalendarController` to provide work entry features like splitting work entries into segments, multi-deletion, multi-replacement, and reset operations.
- **`WorkEntryCalendarModel`**: Extends core `CalendarModel` for logic including fetching user's favorite work entry types and bulk updates.
- Actions and UI flow allow advanced batch modifications of work time entries.

This tight integration between frontend JS and backend ORM enables interactive and granular management of employee working time and absence periods.

Sources: [addons/hr_work_entry/static/src/views/work_entry_calendar/work_entry_calendar_controller.js:9-143](), [addons/hr_work_entry/static/src/views/work_entry_calendar/work_entry_calendar_model.js:8-117](), [addons/hr_work_entry/models/hr_work_entry.py:122-137](), [addons/hr_work_entry/views/hr_work_entry_views.xml:53-74]()

---

## Presence & Status Tracking

Presence status of employees is aggregated to reflect whether they are currently present, absent, or out of working hours.

| Status               | Description                               | Code Symbol                |
|----------------------|-------------------------------------------|----------------------------|
| Present              | Employee is active/present                  | `present`                  |
| Absent               | Employee is absent or on leave              | `absent`                   |
| Out of Working Hours | Employee is outside scheduled work hours   | `out_of_working_hour`      |

This is stored in fields on `hr.employee`:

- `hr_presence_state`: a computed selection field representing the presence status.
- `hr_icon_display`: decides the UI icon for presence shown in views.
- `show_hr_icon_display`: boolean controlling icon visibility.

The presence status computation considers:

- Attendance states and check-ins.
- Leave records.
- Electronic activity/presence information from linked user accounts.

These fields participate in a dynamic display in employee forms and kanban views, both in internal HR and public views.

Sources: [addons/hr/models/hr_employee.py:129-142](), [addons/hr_holidays/models/hr_employee.py:62-66]()

---

## Employee Public View (hr.employee.public)

To protect sensitive employee data, Odoo provides the model `hr.employee.public`, a SQL-backed read-only view exposing a restricted subset of employee fields suitable for portals or general user access.

### Public View Characteristics

- Defined as an automatic SQL view (`_auto = False`).
- Contains only non-sensitive fields like name, job title, department, company, and public phone/email.
- Includes computed fields related to presence and activity.
- Restricts editable fields and hides tabs holding private information like home address or bank details.
- Access rights are relaxed for `hr.employee.public` to provide broad read access.

### Data Flow: Employee to Public View

```mermaid
graph LR
    Employee["hr.employee (Private Data)"]
    PublicView["hr.employee.public (SQL View)"]
    UIWidget["hr_presence_status Widget"]

    Employee -->|Filtered relevant fields| PublicView
    PublicView -->|Rendered in UI| UIWidget
```

The public view applies security via group decorators on original `hr.employee` fields, ensuring private fields have `groups="hr.group_hr_user"` so only HR users see them.

Sources: [addons/hr/models/hr_employee.py:29-36](), [addons/hr/models/hr_employee_public.py:10-114](), [addons/hr/views/hr_employee_public_views.xml:5-105]()

---

## Skills and Competency Tracking

Odoo's HR recruitment skill tracking system integrates with both `hr.employee` and `hr.applicant` models to allow tagging and evaluation of skills.

- Skills are managed as many2many tags linked to employees.
- They assist recruiters in ordering and filtering candidates and employees.
- Rating and proficiency levels can be tracked within recruitment and skill assessment workflows.

This system leverages models in the `hr_recruitment_skills` addon (not detailed here) and integrates with the recruitment and applicant processes.

Sources: (based on common practice, not explicitly visible in current files)

---

## Recruitment Management (hr.job & hr.applicant)

The recruitment subsystem manages job positions and applicants.

### Job Position (hr.job)

- Tracks job title, requirement details, target employee count (`expected_employees`).
- Computes number of hired employees (`no_of_hired_employee`) linked through `hr.applicant` hires.
- Supports email alias integration where incoming mails create applicants automatically.

### Applicant Management (hr.applicant)

- Represents a candidate applying for a job.
- Tracks contact info, application stage, priority, proposed/expected salaries.
- Links to employee record once hired.
- Supports recruiter assignment and departmental tagging.
  
**Diagram: Recruitment Entities**

```mermaid
graph LR
    Job["hr.job<br/>(Job Position)"]
    Applicant["hr.applicant<br/>(Candidate Application)"]
    Employee["hr.employee<br/>(Employee)"]

    Job -->|"has many"| Applicant
    Applicant -->|"linked to"| Employee
```

Odoo provides kanban and form views for managing jobs and applicants with detailed filtering and grouping capabilities applying company and department domains.

Sources: [addons/hr_recruitment/models/hr_job.py:30-101](), [addons/hr_recruitment/models/hr_applicant.py:20-125](), [addons/hr_recruitment/views/hr_job_views.xml:10-54]()

---

## User Preferences & Synchronization

Employees (`hr.employee`) are closely linked to user accounts (`res.users`).

- User preferences such as timezone, phone numbers, and email are synchronized with employee records.
- `res.users` forms are extended in `addons/hr/views/res_users.xml` to include HR-specific contact fields and relations.
- This ensures user-facing preference changes automatically reflect on employee contact info, improving consistency.

Sources: [addons/hr/views/res_users.xml:30-105](), [addons/hr/models/hr_employee.py:103-128]()

---

# Summary

This section detailed the implementation and data flow of Odoo's Employee & Contract Management subsystem:

- The combination of `hr.employee` and versioned `hr.version` records supports historical contract and job data maintenance.
- Automatic and manual management of work entries integrates with work schedules, attendance, and leaves.
- Employee presence status is computed and displayed in real-time.
- A public, secure employee view exposes essential information safely to non-HR users.
- Recruitment models (`hr.job` and `hr.applicant`) integrate applicant tracking and hiring workflows.
- Synchronization between users and employees maintains consistent user profiles and preferences.

This system is foundational to Odoo's HR application functionality, supporting workforce administration and recruitment processes.

---

# Appendix: Key Class & Method Mappings

```mermaid
graph LR
    HrEmployee["hr.employee (models/hr_employee.py)"]
    HrVersion["hr.version (models/hr_version.py)"]
    HrWorkEntry["hr.work.entry (models/hr_work_entry.py)"]
    WorkEntryController["WorkEntryCalendarController.js"]
    WorkEntryModel["WorkEntryCalendarModel.js"]
    HrApplicant["hr.applicant (hr_recruitment/models/hr_applicant.py)"]
    HrJob["hr.job (hr_recruitment/models/hr_job.py)"]

    HrEmployee --0..1--> HrVersion
    HrVersion --0..n--> HrWorkEntry
    WorkEntryController --calls--> HrWorkEntry
    WorkEntryModel --calls--> HrWorkEntry
    HrJob --0..n--> HrApplicant
    HrApplicant --0..1--> HrEmployee
```

---

## Sources

- addons/hr/models/hr_employee.py:29-152, 523-541  
- addons/hr/models/hr_version.py:1-176  
- addons/hr_recruitment/models/hr_applicant.py:1-126  
- addons/hr_recruitment/models/hr_job.py:1-101  
- addons/hr_employee_public.py:1-122  
- addons/hr/views/hr_employee_public_views.xml:1-105  
- addons/hr/views/hr_employee_views.xml:1-110  
- addons/hr_recruitment/views/hr_job_views.xml:1-54  
- addons/hr_work_entry/models/hr_version.py:27-119  
- addons/hr_work_entry/models/hr_work_entry.py:18-165  
- addons/hr_work_entry/static/src/views/work_entry_calendar/work_entry_calendar_controller.js:9-143  
- addons/hr_work_entry/static/src/views/work_entry_calendar/work_entry_calendar_model.js:8-117  
- addons/hr_work_entry/views/hr_work_entry_views.xml:53-74  
- addons/hr/views/res_users.xml:30-105  
- addons/hr/tests/test_hr_version.py:58-86, 376-395

---

