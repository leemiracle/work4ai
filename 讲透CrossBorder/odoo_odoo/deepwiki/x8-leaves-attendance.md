<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Leaves & Attendance · fetched 2026-11-17 -->

# Leaves & Attendance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/account/data/account_data.xml](addons/account/data/account_data.xml)
- [addons/barcodes/static/src/barcode_plugin.js](addons/barcodes/static/src/barcode_plugin.js)
- [addons/barcodes/static/src/components/barcode_scanner.js](addons/barcodes/static/src/components/barcode_scanner.js)
- [addons/barcodes/static/tests/barcode_mobile.test.js](addons/barcodes/static/tests/barcode_mobile.test.js)
- [addons/barcodes/static/tests/barcode_scan.test.js](addons/barcodes/static/tests/barcode_scan.test.js)
- [addons/barcodes_gs1_nomenclature/__manifest__.py](addons/barcodes_gs1_nomenclature/__manifest__.py)
- [addons/barcodes_gs1_nomenclature/static/src/js/barcode_plugin.js](addons/barcodes_gs1_nomenclature/static/src/js/barcode_plugin.js)
- [addons/barcodes_gs1_nomenclature/static/src/js/tests/barcode_parser.test.js](addons/barcodes_gs1_nomenclature/static/src/js/tests/barcode_parser.test.js)
- [addons/event/static/src/client_action/event_barcode.js](addons/event/static/src/client_action/event_barcode.js)
- [addons/fleet/views/res_config_settings_views.xml](addons/fleet/views/res_config_settings_views.xml)
- [addons/hr/models/res_company.py](addons/hr/models/res_company.py)
- [addons/hr/models/res_config_settings.py](addons/hr/models/res_config_settings.py)
- [addons/hr/static/tests/tours/hr_employee_subordinates.js](addons/hr/static/tests/tours/hr_employee_subordinates.js)
- [addons/hr/views/res_config_settings_views.xml](addons/hr/views/res_config_settings_views.xml)
- [addons/hr_attendance/__manifest__.py](addons/hr_attendance/__manifest__.py)
- [addons/hr_attendance/controllers/main.py](addons/hr_attendance/controllers/main.py)
- [addons/hr_attendance/models/hr_attendance.py](addons/hr_attendance/models/hr_attendance.py)
- [addons/hr_attendance/models/hr_employee.py](addons/hr_attendance/models/hr_employee.py)
- [addons/hr_attendance/models/hr_employee_public.py](addons/hr_attendance/models/hr_employee_public.py)
- [addons/hr_attendance/models/ir_http.py](addons/hr_attendance/models/ir_http.py)
- [addons/hr_attendance/models/res_company.py](addons/hr_attendance/models/res_company.py)
- [addons/hr_attendance/models/res_config_settings.py](addons/hr_attendance/models/res_config_settings.py)
- [addons/hr_attendance/static/src/components/attendance_calendar/attendance_calendar_overview.js](addons/hr_attendance/static/src/components/attendance_calendar/attendance_calendar_overview.js)
- [addons/hr_attendance/static/src/components/attendance_inline_form/attendance_inline_form.js](addons/hr_attendance/static/src/components/attendance_inline_form/attendance_inline_form.js)
- [addons/hr_attendance/static/src/components/attendance_inline_form/attendance_inline_form.xml](addons/hr_attendance/static/src/components/attendance_inline_form/attendance_inline_form.xml)
- [addons/hr_attendance/static/src/components/attendance_menu/attendance_menu.js](addons/hr_attendance/static/src/components/attendance_menu/attendance_menu.js)
- [addons/hr_attendance/static/src/components/attendance_menu/attendance_menu.xml](addons/hr_attendance/static/src/components/attendance_menu/attendance_menu.xml)
- [addons/hr_attendance/static/src/components/attendance_video_stream/attendance_video_stream.js](addons/hr_attendance/static/src/components/attendance_video_stream/attendance_video_stream.js)
- [addons/hr_attendance/static/src/components/break_duration_dialog/break_duration_dialog.js](addons/hr_attendance/static/src/components/break_duration_dialog/break_duration_dialog.js)
- [addons/hr_attendance/static/src/components/break_duration_dialog/break_duration_dialog.xml](addons/hr_attendance/static/src/components/break_duration_dialog/break_duration_dialog.xml)
- [addons/hr_attendance/static/src/components/confirmation/confirmation.js](addons/hr_attendance/static/src/components/confirmation/confirmation.js)
- [addons/hr_attendance/static/src/components/greetings/greetings.js](addons/hr_attendance/static/src/components/greetings/greetings.js)
- [addons/hr_attendance/static/src/components/greetings/greetings.xml](addons/hr_attendance/static/src/components/greetings/greetings.xml)
- [addons/hr_attendance/static/src/components/kiosk_barcode/kiosk_barcode.js](addons/hr_attendance/static/src/components/kiosk_barcode/kiosk_barcode.js)
- [addons/hr_attendance/static/src/components/manual_selection/manual_selection.js](addons/hr_attendance/static/src/components/manual_selection/manual_selection.js)
- [addons/hr_attendance/static/src/components/new_employee_dialog/many2one/many2one.js](addons/hr_attendance/static/src/components/new_employee_dialog/many2one/many2one.js)
- [addons/hr_attendance/static/src/components/pin_code/pin_code.js](addons/hr_attendance/static/src/components/pin_code/pin_code.js)
- [addons/hr_attendance/static/src/public_kiosk/public_kiosk_app.js](addons/hr_attendance/static/src/public_kiosk/public_kiosk_app.js)
- [addons/hr_attendance/static/src/public_kiosk/public_kiosk_app.xml](addons/hr_attendance/static/src/public_kiosk/public_kiosk_app.xml)
- [addons/hr_attendance/static/src/scss/views/hr_attendance.scss](addons/hr_attendance/static/src/scss/views/hr_attendance.scss)
- [addons/hr_attendance/static/src/views/attendance_helper_view.js](addons/hr_attendance/static/src/views/attendance_helper_view.js)
- [addons/hr_attendance/static/src/views/badge_scanner/badge_scanner.js](addons/hr_attendance/static/src/views/badge_scanner/badge_scanner.js)
- [addons/hr_attendance/static/tests/attendance_calendar_overview.test.js](addons/hr_attendance/static/tests/attendance_calendar_overview.test.js)
- [addons/hr_attendance/static/tests/attendance_menu.test.js](addons/hr_attendance/static/tests/attendance_menu.test.js)
- [addons/hr_attendance/static/tests/greetings.test.js](addons/hr_attendance/static/tests/greetings.test.js)
- [addons/hr_attendance/tests/test_hr_attendance_kiosk.py](addons/hr_attendance/tests/test_hr_attendance_kiosk.py)
- [addons/hr_attendance/tests/test_hr_attendance_manager.py](addons/hr_attendance/tests/test_hr_attendance_manager.py)
- [addons/hr_attendance/tests/test_hr_attendance_process.py](addons/hr_attendance/tests/test_hr_attendance_process.py)
- [addons/hr_attendance/views/hr_attendance_view.xml](addons/hr_attendance/views/hr_attendance_view.xml)
- [addons/hr_attendance/views/hr_employee_public_views.xml](addons/hr_attendance/views/hr_employee_public_views.xml)
- [addons/hr_attendance/views/hr_employee_view.xml](addons/hr_attendance/views/hr_employee_view.xml)
- [addons/hr_attendance/views/res_config_settings_views.xml](addons/hr_attendance/views/res_config_settings_views.xml)
- [addons/hr_expense/models/res_company.py](addons/hr_expense/models/res_company.py)
- [addons/hr_expense/views/res_config_settings_views.xml](addons/hr_expense/views/res_config_settings_views.xml)
- [addons/hr_holidays/data/hr_time_rule_data.xml](addons/hr_holidays/data/hr_time_rule_data.xml)
- [addons/hr_holidays/data/hr_work_entry_type_data.xml](addons/hr_holidays/data/hr_work_entry_type_data.xml)
- [addons/hr_holidays/models/__init__.py](addons/hr_holidays/models/__init__.py)
- [addons/hr_holidays/models/hr_employee.py](addons/hr_holidays/models/hr_employee.py)
- [addons/hr_holidays/models/hr_leave.py](addons/hr_holidays/models/hr_leave.py)
- [addons/hr_holidays/models/hr_leave_accrual_plan.py](addons/hr_holidays/models/hr_leave_accrual_plan.py)
- [addons/hr_holidays/models/hr_leave_allocation.py](addons/hr_holidays/models/hr_leave_allocation.py)
- [addons/hr_holidays/models/hr_leave_display_name_mixin.py](addons/hr_holidays/models/hr_leave_display_name_mixin.py)
- [addons/hr_holidays/models/hr_version.py](addons/hr_holidays/models/hr_version.py)
- [addons/hr_holidays/models/hr_work_entry_type.py](addons/hr_holidays/models/hr_work_entry_type.py)
- [addons/hr_holidays/models/res_company.py](addons/hr_holidays/models/res_company.py)
- [addons/hr_holidays/models/resource_calendar.py](addons/hr_holidays/models/resource_calendar.py)
- [addons/hr_holidays/models/resource_calendar_leaves.py](addons/hr_holidays/models/resource_calendar_leaves.py)
- [addons/hr_holidays/models/resource_resource.py](addons/hr_holidays/models/resource_resource.py)
- [addons/hr_holidays/report/hr_leave_report_calendar.py](addons/hr_holidays/report/hr_leave_report_calendar.py)
- [addons/hr_holidays/report/hr_leave_report_calendar.xml](addons/hr_holidays/report/hr_leave_report_calendar.xml)
- [addons/hr_holidays/static/src/scss/time_off.scss](addons/hr_holidays/static/src/scss/time_off.scss)
- [addons/hr_holidays/static/src/search/hr_holidays_search_model.js](addons/hr_holidays/static/src/search/hr_holidays_search_model.js)
- [addons/hr_holidays/static/src/views/calendar/calendar_model.js](addons/hr_holidays/static/src/views/calendar/calendar_model.js)
- [addons/hr_holidays/static/src/views/calendar/calendar_renderer.scss](addons/hr_holidays/static/src/views/calendar/calendar_renderer.scss)
- [addons/hr_holidays/static/src/views/calendar/calendar_view.js](addons/hr_holidays/static/src/views/calendar/calendar_view.js)
- [addons/hr_holidays/static/src/views/calendar/utils.js](addons/hr_holidays/static/src/views/calendar/utils.js)
- [addons/hr_holidays/static/src/views/calendar/year/calendar_year_popover.js](addons/hr_holidays/static/src/views/calendar/year/calendar_year_popover.js)
- [addons/hr_holidays/static/src/views/calendar/year/calendar_year_renderer.js](addons/hr_holidays/static/src/views/calendar/year/calendar_year_renderer.js)
- [addons/hr_holidays/static/src/views/hr_leave_export.js](addons/hr_holidays/static/src/views/hr_leave_export.js)
- [addons/hr_holidays/static/src/views/kanban/kanban_renderer.xml](addons/hr_holidays/static/src/views/kanban/kanban_renderer.xml)
- [addons/hr_holidays/static/src/views/kanban/kanban_view.js](addons/hr_holidays/static/src/views/kanban/kanban_view.js)
- [addons/hr_holidays/static/src/views/list/holidays_list_controller.js](addons/hr_holidays/static/src/views/list/holidays_list_controller.js)
- [addons/hr_holidays/static/tests/calendar_year.test.js](addons/hr_holidays/static/tests/calendar_year.test.js)
- [addons/hr_holidays/tests/common.py](addons/hr_holidays/tests/common.py)
- [addons/hr_holidays/tests/test_access_rights.py](addons/hr_holidays/tests/test_access_rights.py)
- [addons/hr_holidays/tests/test_accrual_allocations.py](addons/hr_holidays/tests/test_accrual_allocations.py)
- [addons/hr_holidays/tests/test_allocations.py](addons/hr_holidays/tests/test_allocations.py)
- [addons/hr_holidays/tests/test_automatic_leave_dates.py](addons/hr_holidays/tests/test_automatic_leave_dates.py)
- [addons/hr_holidays/tests/test_calendar_reschedule.py](addons/hr_holidays/tests/test_calendar_reschedule.py)
- [addons/hr_holidays/tests/test_company_leave.py](addons/hr_holidays/tests/test_company_leave.py)
- [addons/hr_holidays/tests/test_departure.py](addons/hr_holidays/tests/test_departure.py)
- [addons/hr_holidays/tests/test_expiring_leaves.py](addons/hr_holidays/tests/test_expiring_leaves.py)
- [addons/hr_holidays/tests/test_flexible_resource_calendar.py](addons/hr_holidays/tests/test_flexible_resource_calendar.py)
- [addons/hr_holidays/tests/test_global_leaves.py](addons/hr_holidays/tests/test_global_leaves.py)
- [addons/hr_holidays/tests/test_hr_work_entry_type.py](addons/hr_holidays/tests/test_hr_work_entry_type.py)
- [addons/hr_holidays/tests/test_leave_requests.py](addons/hr_holidays/tests/test_leave_requests.py)
- [addons/hr_holidays/tests/test_mandatory_days.py](addons/hr_holidays/tests/test_mandatory_days.py)
- [addons/hr_holidays/tests/test_multi_contract.py](addons/hr_holidays/tests/test_multi_contract.py)
- [addons/hr_holidays/tests/test_out_of_office.py](addons/hr_holidays/tests/test_out_of_office.py)
- [addons/hr_holidays/tests/test_past_accruals.py](addons/hr_holidays/tests/test_past_accruals.py)
- [addons/hr_holidays/tests/test_work_entry_holidays.py](addons/hr_holidays/tests/test_work_entry_holidays.py)
- [addons/hr_holidays/views/hr_holidays_views.xml](addons/hr_holidays/views/hr_holidays_views.xml)
- [addons/hr_holidays/views/hr_leave_accrual_views.xml](addons/hr_holidays/views/hr_leave_accrual_views.xml)
- [addons/hr_holidays/views/hr_leave_allocation_views.xml](addons/hr_holidays/views/hr_leave_allocation_views.xml)
- [addons/hr_holidays/views/hr_leave_views.xml](addons/hr_holidays/views/hr_leave_views.xml)
- [addons/hr_holidays/views/hr_work_entry_type_views.xml](addons/hr_holidays/views/hr_work_entry_type_views.xml)
- [addons/hr_holidays/views/resource_views.xml](addons/hr_holidays/views/resource_views.xml)
- [addons/hr_holidays/wizard/hr_leave_allocation_generate_multi_wizard.py](addons/hr_holidays/wizard/hr_leave_allocation_generate_multi_wizard.py)
- [addons/hr_holidays/wizard/hr_leave_generate_multi_wizard.py](addons/hr_holidays/wizard/hr_leave_generate_multi_wizard.py)
- [addons/hr_holidays/wizard/hr_leave_generate_multi_wizard_views.xml](addons/hr_holidays/wizard/hr_leave_generate_multi_wizard_views.xml)
- [addons/hr_holidays/wizard/load_public_holiday_wizard.py](addons/hr_holidays/wizard/load_public_holiday_wizard.py)
- [addons/hr_holidays/wizard/load_public_holiday_wizard_lines.py](addons/hr_holidays/wizard/load_public_holiday_wizard_lines.py)
- [addons/hr_holidays_attendance/models/hr_employee.py](addons/hr_holidays_attendance/models/hr_employee.py)
- [addons/hr_holidays_attendance/models/hr_leave_allocation.py](addons/hr_holidays_attendance/models/hr_leave_allocation.py)
- [addons/hr_holidays_attendance/models/resource_calendar_leaves.py](addons/hr_holidays_attendance/models/resource_calendar_leaves.py)
- [addons/hr_holidays_attendance/tests/test_accrual_allocations.py](addons/hr_holidays_attendance/tests/test_accrual_allocations.py)
- [addons/hr_holidays_attendance/tests/test_holidays_overtime.py](addons/hr_holidays_attendance/tests/test_holidays_overtime.py)
- [addons/hr_holidays_attendance/views/hr_attendance_overtime_views.xml](addons/hr_holidays_attendance/views/hr_attendance_overtime_views.xml)
- [addons/hr_recruitment/views/menuitems.xml](addons/hr_recruitment/views/menuitems.xml)
- [addons/hr_recruitment/views/res_config_settings_views.xml](addons/hr_recruitment/views/res_config_settings_views.xml)
- [addons/hr_work_entry/data/hr_time_rule_data.xml](addons/hr_work_entry/data/hr_time_rule_data.xml)
- [addons/hr_work_entry/data/hr_work_entry_type_data.xml](addons/hr_work_entry/data/hr_work_entry_type_data.xml)
- [addons/hr_work_entry/models/resource_calendar.py](addons/hr_work_entry/models/resource_calendar.py)
- [addons/hr_work_entry/models/resource_calendar_leaves.py](addons/hr_work_entry/models/resource_calendar_leaves.py)
- [addons/hr_work_entry/static/src/components/resource_calendar_attendance_popover/resource_calendar_attendance_popover.xml](addons/hr_work_entry/static/src/components/resource_calendar_attendance_popover/resource_calendar_attendance_popover.xml)
- [addons/hr_work_entry/static/src/components/work_entry_type_field/work_entry_type_field.js](addons/hr_work_entry/static/src/components/work_entry_type_field/work_entry_type_field.js)
- [addons/hr_work_entry/static/src/components/work_entry_type_field/work_entry_type_field.xml](addons/hr_work_entry/static/src/components/work_entry_type_field/work_entry_type_field.xml)
- [addons/hr_work_entry/tests/test_work_entry_type_data.py](addons/hr_work_entry/tests/test_work_entry_type_data.py)
- [addons/hr_work_entry/views/hr_work_entry_type_views.xml](addons/hr_work_entry/views/hr_work_entry_type_views.xml)
- [addons/l10n_fr_hr_holidays/models/hr_leave.py](addons/l10n_fr_hr_holidays/models/hr_leave.py)
- [addons/l10n_fr_hr_holidays/tests/test_french_leaves.py](addons/l10n_fr_hr_holidays/tests/test_french_leaves.py)
- [addons/resource/models/resource_calendar.py](addons/resource/models/resource_calendar.py)
- [addons/resource/models/resource_calendar_attendance.py](addons/resource/models/resource_calendar_attendance.py)
- [addons/resource/models/resource_calendar_leaves.py](addons/resource/models/resource_calendar_leaves.py)
- [addons/resource/tests/test_resource_calendar.py](addons/resource/tests/test_resource_calendar.py)
- [addons/resource/tests/test_variable_resource_calendar.py](addons/resource/tests/test_variable_resource_calendar.py)
- [addons/test_resource/tests/test_2_weeks_calendar.py](addons/test_resource/tests/test_2_weeks_calendar.py)
- [addons/test_resource/tests/test_performance.py](addons/test_resource/tests/test_performance.py)
- [addons/test_resource/tests/test_resource.py](addons/test_resource/tests/test_resource.py)
- [addons/web/static/src/core/utils/urls.js](addons/web/static/src/core/utils/urls.js)
- [addons/web/static/src/views/widgets/documentation_link/documentation_link.js](addons/web/static/src/views/widgets/documentation_link/documentation_link.js)
- [addons/web/static/tests/views/widgets/document_link.test.js](addons/web/static/tests/views/widgets/document_link.test.js)

</details>



The Odoo HR ecosystem manages employee time through two primary, interconnected systems: **Time Off (Leaves)** and **Attendance**. The system handles the lifecycle of leave requests, accrual-based leave allocations, real-time attendance tracking via multiple entry points, and complex overtime calculation rules. These systems integrate closely with `resource.calendar` to determine theoretical working schedules and with `hr.version` to reflect contract-based time management.

---

## 1. Time Off Management (`hr.leave`)

The `hr.leave` model represents an individual request for time off by an employee. Leave types are configured via `hr.work.entry.type` (formerly `hr.leave.type`), which defines characteristics such as allocation requirements, validation policies, and unit measurement (days or hours).

### 1.1 Leave Lifecycle and Validation

Leaves progress through a workflow with the following states:

- `confirm`: To Approve
- `validate1`: Waiting Second Approval (for double validation types)
- `validate`: Approved
- `refuse`: Refused
- `cancel`: Cancelled

The validation process depends on `leave_validation_type` set on the leave type (`hr.work.entry.type`), which can be:

- `no_validation`: No approval needed
- `hr`: Approval by HR Responsible
- `manager`: Approval by Time Off Approver
- `both`: Two-level approval by HR and Approver

Access controls vary by user roles:

- **Regular User** can view all leaves but cannot see sensitive leave names of others. They can modify only their own unapproved leaves, discuss leaves, and reset only their own leaves. They cannot validate any leaves.
- **Officer** can validate leaves for employees if they are the manager or belong to the same department based on leave type validation levels. Officers cannot validate their own leaves but can refuse all leaves.
- **Manager** has full rights over leaves including modification, validation, refusal, and resetting.

The leave records maintain `date_from` and `date_to` fields in UTC. Due to UX reasons, additional fields `request_date_from` and `request_date_to` represent local date requests, which get converted to UTC on server processing considering the employee’s timezone.

### 1.2 Data Flow: From Leave Request to Calendar Integration

When a leave is created or modified:

- UI date fields (`request_date_from`, `request_date_to`, etc.) are converted into UTC `date_from` and `date_to` datetimes with timezone awareness.
- Allocation checks occur if the leave type requires allocations, verifying sufficient balance in `hr.leave.allocation`.
- Leave approval flows are managed using the configured validation types.
- Upon approval, the system interacts with the resource calendar machinery to mark absence intervals and generate corresponding `hr.work.entry` records, used by payroll and scheduling subsystems.

**Leave Request Process Flow:**
```mermaid
graph TD
    subgraph Leave Request Process
    A["hr.leave (Draft)"] --> B{"Requires Allocation?"}
    B -- "Yes" --> C["Check hr.leave.allocation Balance"]
    B -- "No" --> D["Submit for Approval"]
    C -->|Enough Balance| D
    C -->|Insufficient Balance| E["Raise ValidationError"]
    D --> F{"Validation Type"}
    F -- "manager" --> G["Set state: validate"]
    F -- "both" --> H["Set state: validate1"]
    H --> G
    G --> I["Update Resource Calendar (leave intervals)"]
    G --> J["Generate hr.work.entry Time Off Entries"]
    end
```

Sources: [addons/hr_holidays/models/hr_leave.py:25-147](), [addons/hr_holidays/models/hr_leave_allocation.py:17-128]()

---

## 2. Leave Allocations & Accruals

Allocations (`hr.leave.allocation`) act as an employee’s leave bank containing the amount of time that can be taken off.

### 2.1 Accrual Plans

Accrual plans automate leave granting based on rules (e.g., per month, year, or contract milestones). Key features:

- **Milestones** define when leave is granted (`accrued_gain_time`), using conditions like start/end of period or contract anniversary.
- **Carryover** allows unused leave to be carried within limits (`postpone_max_days`).
- **Caps** prevent accumulation beyond a maximum (`maximum_leave`).

Accrual allocations maintain effective durations that can be auto-adjusted on changes in calendar or contract [addons/hr_holidays/models/hr_leave_allocation.py]().

### 2.2 Balance and Consumption

Remaining leave is computed as the difference between total allocated leaves and leaves taken (including pending requests). Methods such as `_get_consumed_leaves` and `get_allocation_data` provide detailed consumption and balance per leave type.

Allocation visibility and usage is mirrored on `hr.employee` via computed fields tracking total allocated days, allocations count, and display fields for remaining leaves.

Sources: [addons/hr_holidays/models/hr_leave_allocation.py:17-128](), [addons/hr_holidays/models/hr_employee.py:20-113](), [addons/hr_holidays/tests/test_leave_requests.py:19-35]()

---

## 3. Attendance Tracking (`hr.attendance`)

The `hr.attendance` model records employee check-in and check-out datetimes, enabling presence tracking and time worked computation.

### 3.1 Entry Modes

Attendances track the mode of input:

- `kiosk`: Shared tablet or kiosk interface.
- `systray`: Web client tray utility.
- `manual`: Manually entered by officers or administrators.
- `technical`: Automated or system-generated check-in/out.
- `auto_check_out`: Auto-generated checkout.

These modes help enforce device policies and track the data source for auditing.

### 3.2 Geographic and Presence Tracking

If device tracking is enabled (`device_tracking_enabled`), attendance records store geolocation (`in_latitude/in_longitude`, `out_latitude/out_longitude`), IP address, and client browser info on check-in/out.

This data feeds into the presence management system in `hr.employee` where `hr_presence_state` and `is_absent` boolean fields track current presence or absence status. The employee view shows status icons to represent presence or leave-based absence.

Sources: [addons/hr_attendance/models/hr_attendance.py:22-130](), [addons/hr_holidays/models/hr_employee.py:18-121]()

---

## 4. Overtime and Overtime Rulesets

Overtime hours are calculated by comparing actual attendance intervals against expected working intervals from `resource.calendar`.

### 4.1 Overtime Rules (`hr.attendance.overtime.rule`)

Rules can be configured to detect overtime based on different triggers:

- **Quantity-Based:** Overtime triggers if working beyond a threshold number of hours per day/week (e.g., more than 8 hours per day) [not fully shown but referenced].
- **Timing-Based:** Overtime accrues if work is done outside normal working hours e.g., during weekends, public holidays, or on leave days.

Each rule defines parameters such as the counted base hours, period, regression steps, and amount multiplier. Rules are evaluated and applied dynamically to create overtime attendance entries linked back to source attendance records.

### 4.2 Validation and Tracking

Each `hr.attendance` record stores:

- Overtime status: `to_approve`, `approved`, or `refused`.
- Overtime hours worked and validated by management.
- Links to the original source attendance record for reference and updates.

Employees are assigned overtime rulesets via their contracts or directly on records to automate overtime computation.

**Overtime Calculation Relationship Diagram:**
```mermaid
classDiagram
    class HrAttendance {
        +Datetime check_in
        +Datetime check_out
        +Float worked_hours
        +Selection overtime_status
        +Float overtime_hours
        +_compute_overtime_metrics()
    }
    class HrAttendanceOvertimeRule {
        +Selection base_off
        +Float expected_hours
        +Selection quantity_period
        +Selection timing_type
        +Method _get1_timing_overtime_intervals()
    }
    class ResourceCalendar {
        +Float hours_per_day
        +Selection calendar_type
        +_work_intervals_batch()
    }
    HrAttendance --> HrAttendanceOvertimeRule : Evaluated via ruleset
    HrAttendance --> ResourceCalendar : Retrieves expected working intervals
```

Sources: [addons/hr_attendance/models/hr_attendance.py:22-130](), [addons/hr_attendance/models/hr_attendance_overtime_rule.py:71-125](), [addons/hr_attendance/tests/test_hr_attendance_overtime.py]()

---

## 5. Resource Calendars & Contract Versions

The `resource.calendar` defines the working schedule for resources, including employees:

- **Calendar Types:**
  - Fixed: weekly recurring attendances.
  - Variable: dated attendances with specific dates.
  - Undefined: flexible calendars with no predefined slots.

- Supports averages for daily and weekly hours, fulltime equivalence, and partial day considerations.

- The calendar provides intervals for working hours and leaves (`resource.calendar.leaves`) that interact with attendance and leave systems.

Employees have `hr.version` contracts linking them to a `resource.calendar`. Contract versioning allows changing the calendar over time and ensures consistency by adjusting leaves and allocations on calendar changes.

When contract or calendar changes occur, the system adjusts leave allocations accordingly—for instance, recomputing day durations for hour-based allocations to preserve accrued hour values.

Resources:

- `resource.calendar` is the source of working and leave intervals.
- `hr.version` manages contract versions and validates conflicts with existing leaves.

**Contract-Calendar-Leave Adjustment Flow:**
```mermaid
flowchart LR
    A[Employee Contract Created/Updated] --> B{Resource Calendar Changed?}
    B -- Yes --> C[Validate Overlapping Leaves]
    C --> D{Leaves Overlap?}
    D -- Yes --> E[Raised ValidationError]
    D -- No --> F[Recompute Allocations Days from Hours]
    F --> G[Update hr.leave.allocation number_of_days]
    B -- No --> H[No Action Needed]
```

Sources: [addons/resource/models/resource_calendar.py:32-131](), [addons/hr_holidays/models/hr_version.py:19-120]()

---

## 6. Timesheet & Holiday Integration

The leaves and attendance systems integrate directly with timesheets and payroll:

### 6.1 Compensatory Time Off

Certain leave types can be designated as `overtime_deductible`, meaning overtime hours accrued can be spent as time off instead of drawing down normal allocations.

Before approving such leaves, the system validates the employee’s overtime balance (`total_overtime`) to ensure sufficiency.

### 6.2 Timesheet Generation

With the `project_timesheet_holidays` module enabled, approved leaves automatically generate analytic timesheet entries (`account.analytic.line`), linking leave cost to projects or internal tasks for accurate labor and cost reporting.

Sources: [addons/hr_holidays_attendance/tests/test_holidays_overtime.py:15-140](), [addons/hr_attendance/models/hr_attendance.py:43-56]()

---

# Associations Between Natural Language and Code Entities

Below are diagrams bridging common system terms in human language to their implementation classes and fields, facilitating understanding and navigation in the codebase.

### Diagram 1: Time Off (Leave) System Entities

```mermaid
classDiagram
    class TimeOff "Natural Language"
    TimeOff <|-- HrLeave : "hr.leave"
    HrLeave : +employee_id
    HrLeave : +state
    HrLeave : +date_from, date_to
    HrLeave : +work_entry_type_id
    HrLeave : +allocation checks
    HrLeave --> HrWorkEntryType : configured by --> "hr.work.entry.type"
    HrLeave --> HrLeaveAllocation : checks balance in --> "hr.leave.allocation"
    HrLeave : uses resource.calendar for intervals

    class HrWorkEntryType {
        +requires_allocation
        +leave_validation_type
        +request_unit
        +count_as
        +allocation_validation_type
    }
    class HrLeaveAllocation {
        +employee_id
        +work_entry_type_id
        +state
        +date_from, date_to
        +number_of_days
        +approved states
    }
```

### Diagram 2: Attendance & Overtime Entities

```mermaid
classDiagram
    class Attendance "Natural Language"
    Attendance <|-- HrAttendance : "hr.attendance"
    HrAttendance : +employee_id
    HrAttendance : +check_in, check_out
    HrAttendance : +worked_hours
    HrAttendance : +state, overtime_status
    HrAttendance --> HrAttendanceOvertimeRule : evaluated by --> "hr.attendance.overtime.rule"
    HrAttendance --> ResourceCalendar : uses "resource.calendar" for schedule
    HrAttendance : stores location and input mode information

    class HrAttendanceOvertimeRule {
        +base_off
        +expected_hours
        +quantity_period
        +timing_type
        +active
    }

    class ResourceCalendar {
        +attendance_ids (working slots)
        +leave_ids (resource leaves)
        +hours_per_day
        +hours_per_week
        +calendar_type
    }
```

---

# Summary

The Leaves & Attendance subsystem in Odoo offers a comprehensive, multi-layered mechanism to manage employee time-off requests, attendance tracking, and overtime calculations. It is closely integrated with the resource calendar scheduling system and contract versions, ensuring consistency and compliance with company policies and labor regulations. The extensible design allows for accrual planning, multi-step approvals, geographic attendance validation, and time type-based work entry generation, supporting advanced HR workflows and payroll integrations.

---

Sources:

- addons/hr_holidays/models/hr_leave.py:25-147,37-70,94-126,128-146,190-350
- addons/hr_holidays/models/hr_leave_allocation.py:17-128
- addons/hr_holidays/models/hr_employee.py:18-121
- addons/hr_attendance/models/hr_attendance.py:22-130
- addons/hr_holidays/models/hr_work_entry_type.py:30-118
- addons/resource/models/resource_calendar.py:21-131
- addons/hr_holidays/models/hr_version.py:19-120
- addons/hr_holidays_attendance/tests/test_holidays_overtime.py:15-140
- addons/hr_attendance/models/hr_attendance_overtime_rule.py:71-125
- addons/hr_holidays/tests/test_leave_requests.py:19-35

---

