<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Backend Architecture · fetched 2026-11-17 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/attachment_indexation/tests/test_indexation.py](addons/attachment_indexation/tests/test_indexation.py)
- [addons/bus/__init__.py](addons/bus/__init__.py)
- [addons/bus/bus_dispatcher.py](addons/bus/bus_dispatcher.py)
- [addons/bus/controllers/main.py](addons/bus/controllers/main.py)
- [addons/bus/controllers/websocket.py](addons/bus/controllers/websocket.py)
- [addons/bus/models/bus.py](addons/bus/models/bus.py)
- [addons/bus/models/ir_websocket.py](addons/bus/models/ir_websocket.py)
- [addons/bus/session_helpers.py](addons/bus/session_helpers.py)
- [addons/bus/static/src/workers/bus_worker_utils.js](addons/bus/static/src/workers/bus_worker_utils.js)
- [addons/bus/static/src/workers/websocket_worker.js](addons/bus/static/src/workers/websocket_worker.js)
- [addons/bus/static/tests/mock_server/mock_models/bus_bus.js](addons/bus/static/tests/mock_server/mock_models/bus_bus.js)
- [addons/bus/static/tests/mock_websocket.js](addons/bus/static/tests/mock_websocket.js)
- [addons/bus/static/tests/websocket_worker.test.js](addons/bus/static/tests/websocket_worker.test.js)
- [addons/bus/tests/__init__.py](addons/bus/tests/__init__.py)
- [addons/bus/tests/common.py](addons/bus/tests/common.py)
- [addons/bus/tests/test_assetsbundle.py](addons/bus/tests/test_assetsbundle.py)
- [addons/bus/tests/test_close_websocket_after_tour.py](addons/bus/tests/test_close_websocket_after_tour.py)
- [addons/bus/tests/test_notify.py](addons/bus/tests/test_notify.py)
- [addons/bus/tests/test_websocket_caryall.py](addons/bus/tests/test_websocket_caryall.py)
- [addons/bus/tests/test_websocket_check_session.py](addons/bus/tests/test_websocket_check_session.py)
- [addons/bus/tests/test_websocket_controller.py](addons/bus/tests/test_websocket_controller.py)
- [addons/bus/tests/test_websocket_dispatching.py](addons/bus/tests/test_websocket_dispatching.py)
- [addons/bus/tests/test_websocket_rate_limiting.py](addons/bus/tests/test_websocket_rate_limiting.py)
- [addons/bus/tests/test_websocket_timeouts.py](addons/bus/tests/test_websocket_timeouts.py)
- [addons/bus/tools/__init__.py](addons/bus/tools/__init__.py)
- [addons/bus/tools/misc.py](addons/bus/tools/misc.py)
- [addons/bus/websocket.py](addons/bus/websocket.py)
- [addons/calendar/static/src/core/common/calendar_event_model.js](addons/calendar/static/src/core/common/calendar_event_model.js)
- [addons/calendar/static/src/core/web/activity_list_popover_item_patch.js](addons/calendar/static/src/core/web/activity_list_popover_item_patch.js)
- [addons/calendar/static/src/core/web/activity_list_popover_item_patch.xml](addons/calendar/static/src/core/web/activity_list_popover_item_patch.xml)
- [addons/calendar/static/src/core/web/activity_patch.js](addons/calendar/static/src/core/web/activity_patch.js)
- [addons/calendar/static/src/core/web/activity_patch.xml](addons/calendar/static/src/core/web/activity_patch.xml)
- [addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_common_renderer.js](addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_common_renderer.js)
- [addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_common_renderer.xml](addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_common_renderer.xml)
- [addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_list_popover.xml](addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_list_popover.xml)
- [addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_list_popover_item.js](addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_list_popover_item.js)
- [addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_list_popover_item.xml](addons/calendar/static/src/views/attendee_calendar/activity/attendee_calendar_activity_list_popover_item.xml)
- [addons/calendar/views/mail_activity_views.xml](addons/calendar/views/mail_activity_views.xml)
- [addons/calendar/wizard/mail_activity_schedule_views.xml](addons/calendar/wizard/mail_activity_schedule_views.xml)
- [addons/crm/tests/test_crm_lead_convert_mass.py](addons/crm/tests/test_crm_lead_convert_mass.py)
- [addons/crm/tests/test_performances.py](addons/crm/tests/test_performances.py)
- [addons/hr/models/res_users.py](addons/hr/models/res_users.py)
- [addons/hr/static/src/core/common/res_partner_model_patch.js](addons/hr/static/src/core/common/res_partner_model_patch.js)
- [addons/hr/static/src/core/common/res_users_model_patch.js](addons/hr/static/src/core/common/res_users_model_patch.js)
- [addons/hr/static/tests/mock_server/mock_models/res_users.js](addons/hr/static/tests/mock_server/mock_models/res_users.js)
- [addons/hr_holidays/models/res_users.py](addons/hr_holidays/models/res_users.py)
- [addons/hr_holidays/static/tests/mock_server/mock_models/res_partner.js](addons/hr_holidays/static/tests/mock_server/mock_models/res_partner.js)
- [addons/im_livechat/models/chatbot_script_step.py](addons/im_livechat/models/chatbot_script_step.py)
- [addons/im_livechat/models/discuss_channel.py](addons/im_livechat/models/discuss_channel.py)
- [addons/im_livechat/models/im_livechat_channel.py](addons/im_livechat/models/im_livechat_channel.py)
- [addons/im_livechat/models/im_livechat_channel_member_history.py](addons/im_livechat/models/im_livechat_channel_member_history.py)
- [addons/im_livechat/models/res_users.py](addons/im_livechat/models/res_users.py)
- [addons/im_livechat/static/src/core/common/channel_member_list_patch.js](addons/im_livechat/static/src/core/common/channel_member_list_patch.js)
- [addons/im_livechat/static/tests/mock_server/mock_models/res_partner.js](addons/im_livechat/static/tests/mock_server/mock_models/res_partner.js)
- [addons/im_livechat/tests/test_chatbot_form_ui.py](addons/im_livechat/tests/test_chatbot_form_ui.py)
- [addons/im_livechat/tests/test_chatbot_internals.py](addons/im_livechat/tests/test_chatbot_internals.py)
- [addons/im_livechat/tests/test_discuss_channel.py](addons/im_livechat/tests/test_discuss_channel.py)
- [addons/im_livechat/tests/test_get_discuss_channel.py](addons/im_livechat/tests/test_get_discuss_channel.py)
- [addons/im_livechat/tests/test_res_users.py](addons/im_livechat/tests/test_res_users.py)
- [addons/im_livechat/tests/test_transcript.py](addons/im_livechat/tests/test_transcript.py)
- [addons/l10n_it/migrations/0.7/post-map_carryover_to_new_report.py](addons/l10n_it/migrations/0.7/post-map_carryover_to_new_report.py)
- [addons/mail/controllers/discuss/channel.py](addons/mail/controllers/discuss/channel.py)
- [addons/mail/controllers/home.py](addons/mail/controllers/home.py)
- [addons/mail/controllers/thread.py](addons/mail/controllers/thread.py)
- [addons/mail/controllers/webclient.py](addons/mail/controllers/webclient.py)
- [addons/mail/controllers/websocket.py](addons/mail/controllers/websocket.py)
- [addons/mail/data/ir_cron_data.xml](addons/mail/data/ir_cron_data.xml)
- [addons/mail/data/mail_activity_type_data.xml](addons/mail/data/mail_activity_type_data.xml)
- [addons/mail/models/discuss/__init__.py](addons/mail/models/discuss/__init__.py)
- [addons/mail/models/discuss/discuss_channel.py](addons/mail/models/discuss/discuss_channel.py)
- [addons/mail/models/discuss/discuss_channel_last_interest_update.py](addons/mail/models/discuss/discuss_channel_last_interest_update.py)
- [addons/mail/models/discuss/discuss_channel_member.py](addons/mail/models/discuss/discuss_channel_member.py)
- [addons/mail/models/discuss/ir_websocket.py](addons/mail/models/discuss/ir_websocket.py)
- [addons/mail/models/ir_websocket.py](addons/mail/models/ir_websocket.py)
- [addons/mail/models/mail_activity.py](addons/mail/models/mail_activity.py)
- [addons/mail/models/mail_activity_plan.py](addons/mail/models/mail_activity_plan.py)
- [addons/mail/models/mail_message.py](addons/mail/models/mail_message.py)
- [addons/mail/models/mail_presence.py](addons/mail/models/mail_presence.py)
- [addons/mail/models/mail_thread.py](addons/mail/models/mail_thread.py)
- [addons/mail/models/mail_track_mixin.py](addons/mail/models/mail_track_mixin.py)
- [addons/mail/models/models.py](addons/mail/models/models.py)
- [addons/mail/models/res_partner.py](addons/mail/models/res_partner.py)
- [addons/mail/models/res_users.py](addons/mail/models/res_users.py)
- [addons/mail/security/ir.access.csv](addons/mail/security/ir.access.csv)
- [addons/mail/static/src/core/common/res_partner_model.js](addons/mail/static/src/core/common/res_partner_model.js)
- [addons/mail/static/src/core/web/activity.js](addons/mail/static/src/core/web/activity.js)
- [addons/mail/static/src/core/web/activity.scss](addons/mail/static/src/core/web/activity.scss)
- [addons/mail/static/src/core/web/activity.xml](addons/mail/static/src/core/web/activity.xml)
- [addons/mail/static/src/core/web/activity_list_popover_item.js](addons/mail/static/src/core/web/activity_list_popover_item.js)
- [addons/mail/static/src/core/web/activity_list_popover_item.xml](addons/mail/static/src/core/web/activity_list_popover_item.xml)
- [addons/mail/static/src/core/web/activity_menu.xml](addons/mail/static/src/core/web/activity_menu.xml)
- [addons/mail/static/src/core/web/thread_model_patch.js](addons/mail/static/src/core/web/thread_model_patch.js)
- [addons/mail/static/src/discuss/core/common/discuss_core_common_service.js](addons/mail/static/src/discuss/core/common/discuss_core_common_service.js)
- [addons/mail/static/src/discuss/core/web/discuss_core_web_service.js](addons/mail/static/src/discuss/core/web/discuss_core_web_service.js)
- [addons/mail/static/src/discuss/core/web/store_service_patch.js](addons/mail/static/src/discuss/core/web/store_service_patch.js)
- [addons/mail/static/src/scss/mail_activity.scss](addons/mail/static/src/scss/mail_activity.scss)
- [addons/mail/static/src/utils/common/dates.js](addons/mail/static/src/utils/common/dates.js)
- [addons/mail/static/src/views/web/calendar/activity_calendar_renderer.js](addons/mail/static/src/views/web/calendar/activity_calendar_renderer.js)
- [addons/mail/static/src/views/web/calendar/calendar_common/activity_calendar_common_renderer.js](addons/mail/static/src/views/web/calendar/calendar_common/activity_calendar_common_renderer.js)
- [addons/mail/static/src/views/web/fields/html_mail_field/html_mail_field.js](addons/mail/static/src/views/web/fields/html_mail_field/html_mail_field.js)
- [addons/mail/static/tests/activity/activity.test.js](addons/mail/static/tests/activity/activity.test.js)
- [addons/mail/static/tests/crosstab/crosstab.test.js](addons/mail/static/tests/crosstab/crosstab.test.js)
- [addons/mail/static/tests/discuss/core/public_web/discuss.test.js](addons/mail/static/tests/discuss/core/public_web/discuss.test.js)
- [addons/mail/static/tests/mock_server/controllers/discuss/channel.js](addons/mail/static/tests/mock_server/controllers/discuss/channel.js)
- [addons/mail/static/tests/mock_server/mail_mock_server.js](addons/mail/static/tests/mock_server/mail_mock_server.js)
- [addons/mail/static/tests/mock_server/mock_models/res_partner.js](addons/mail/static/tests/mock_server/mock_models/res_partner.js)
- [addons/mail/static/tests/mock_server/mock_models/res_users.js](addons/mail/static/tests/mock_server/mock_models/res_users.js)
- [addons/mail/static/tests/thread/unread_messages_banner.test.js](addons/mail/static/tests/thread/unread_messages_banner.test.js)
- [addons/mail/tests/common.py](addons/mail/tests/common.py)
- [addons/mail/tests/discuss/__init__.py](addons/mail/tests/discuss/__init__.py)
- [addons/mail/tests/discuss/test_discuss_channel.py](addons/mail/tests/discuss/test_discuss_channel.py)
- [addons/mail/tests/discuss/test_discuss_channel_last_interest.py](addons/mail/tests/discuss/test_discuss_channel_last_interest.py)
- [addons/mail/tests/discuss/test_discuss_mail_presence.py](addons/mail/tests/discuss/test_discuss_mail_presence.py)
- [addons/mail/tests/discuss/test_guest_feature.py](addons/mail/tests/discuss/test_guest_feature.py)
- [addons/mail/tests/discuss/test_load_messages.py](addons/mail/tests/discuss/test_load_messages.py)
- [addons/mail/tests/discuss/test_rtc.py](addons/mail/tests/discuss/test_rtc.py)
- [addons/mail/tests/test_discuss_tools.py](addons/mail/tests/test_discuss_tools.py)
- [addons/mail/tests/test_ir_websocket.py](addons/mail/tests/test_ir_websocket.py)
- [addons/mail/tests/test_mail_activity.py](addons/mail/tests/test_mail_activity.py)
- [addons/mail/tests/test_mail_message.py](addons/mail/tests/test_mail_message.py)
- [addons/mail/tests/test_mail_message_translate.py](addons/mail/tests/test_mail_message_translate.py)
- [addons/mail/tests/test_mail_presence.py](addons/mail/tests/test_mail_presence.py)
- [addons/mail/tests/test_res_partner.py](addons/mail/tests/test_res_partner.py)
- [addons/mail/tests/test_websocket_controller.py](addons/mail/tests/test_websocket_controller.py)
- [addons/mail/tools/discuss.py](addons/mail/tools/discuss.py)
- [addons/mail/views/mail_activity_plan_template_views.xml](addons/mail/views/mail_activity_plan_template_views.xml)
- [addons/mail/views/mail_activity_plan_views.xml](addons/mail/views/mail_activity_plan_views.xml)
- [addons/mail/views/mail_activity_views.xml](addons/mail/views/mail_activity_views.xml)
- [addons/mail/wizard/mail_activity_schedule_views.xml](addons/mail/wizard/mail_activity_schedule_views.xml)
- [addons/mail/wizard/mail_compose_message.py](addons/mail/wizard/mail_compose_message.py)
- [addons/mail/wizard/mail_compose_message_views.xml](addons/mail/wizard/mail_compose_message_views.xml)
- [addons/mail_tracking/tests/test_mail_tracking.py](addons/mail_tracking/tests/test_mail_tracking.py)
- [addons/mass_mailing/tests/test_mailing_controllers.py](addons/mass_mailing/tests/test_mailing_controllers.py)
- [addons/phone_validation/models/mail_activity_mixin.py](addons/phone_validation/models/mail_activity_mixin.py)
- [addons/portal/controllers/thread.py](addons/portal/controllers/thread.py)
- [addons/portal/models/mail_message.py](addons/portal/models/mail_message.py)
- [addons/portal/static/src/chatter/portal/composer_model_patch.js](addons/portal/static/src/chatter/portal/composer_model_patch.js)
- [addons/portal/tests/test_message_format_portal.py](addons/portal/tests/test_message_format_portal.py)
- [addons/portal/tests/test_tours.py](addons/portal/tests/test_tours.py)
- [addons/portal_rating/controllers/thread.py](addons/portal_rating/controllers/thread.py)
- [addons/portal_rating/models/mail_message.py](addons/portal_rating/models/mail_message.py)
- [addons/pos_stock/models/pos_session.py](addons/pos_stock/models/pos_session.py)
- [addons/rating/models/mail_message.py](addons/rating/models/mail_message.py)
- [addons/sale_timesheet/tests/test_performance.py](addons/sale_timesheet/tests/test_performance.py)
- [addons/test_discuss_full/tests/test_performance.py](addons/test_discuss_full/tests/test_performance.py)
- [addons/test_discuss_full/tests/test_performance_inbox.py](addons/test_discuss_full/tests/test_performance_inbox.py)
- [addons/test_mail/data/test_mail_data.py](addons/test_mail/data/test_mail_data.py)
- [addons/test_mail/static/tests/tours/access_inbox_records_tour.js](addons/test_mail/static/tests/tours/access_inbox_records_tour.js)
- [addons/test_mail/tests/test_mail_composer.py](addons/test_mail/tests/test_mail_composer.py)
- [addons/test_mail/tests/test_mail_followers.py](addons/test_mail/tests/test_mail_followers.py)
- [addons/test_mail/tests/test_mail_gateway.py](addons/test_mail/tests/test_mail_gateway.py)
- [addons/test_mail/tests/test_mail_message.py](addons/test_mail/tests/test_mail_message.py)
- [addons/test_mail/tests/test_mail_message_security.py](addons/test_mail/tests/test_mail_message_security.py)
- [addons/test_mail/tests/test_mail_multicompany.py](addons/test_mail/tests/test_mail_multicompany.py)
- [addons/test_mail/tests/test_mail_push.py](addons/test_mail/tests/test_mail_push.py)
- [addons/test_mail/tests/test_mail_thread_internals.py](addons/test_mail/tests/test_mail_thread_internals.py)
- [addons/test_mail/tests/test_message_post.py](addons/test_mail/tests/test_message_post.py)
- [addons/test_mail/tests/test_message_track.py](addons/test_mail/tests/test_message_track.py)
- [addons/test_mail/tests/test_performance.py](addons/test_mail/tests/test_performance.py)
- [addons/test_mail_full/models/test_mail_models_mail.py](addons/test_mail_full/models/test_mail_models_mail.py)
- [addons/test_mail_full/tests/test_controller_thread.py](addons/test_mail_full/tests/test_controller_thread.py)
- [addons/test_mail_full/tests/test_mail_performance.py](addons/test_mail_full/tests/test_mail_performance.py)
- [addons/test_mail_full/tests/test_mail_thread_internals.py](addons/test_mail_full/tests/test_mail_thread_internals.py)
- [addons/test_mail_full/tests/test_portal.py](addons/test_mail_full/tests/test_portal.py)
- [addons/test_mail_full/tests/test_rating.py](addons/test_mail_full/tests/test_rating.py)
- [addons/web/controllers/binary.py](addons/web/controllers/binary.py)
- [addons/web/static/src/libs/materialsymbols/material_symbols_outlined.css](addons/web/static/src/libs/materialsymbols/material_symbols_outlined.css)
- [addons/web/static/src/libs/materialsymbols/material_symbols_sharp.css](addons/web/static/src/libs/materialsymbols/material_symbols_sharp.css)
- [addons/web/tests/test_assets.py](addons/web/tests/test_assets.py)
- [addons/website/tests/test_assets.py](addons/website/tests/test_assets.py)
- [addons/website_crm_partner_assign/models/crm_lead.py](addons/website_crm_partner_assign/models/crm_lead.py)
- [addons/website_crm_partner_assign/tests/test_partner_assign.py](addons/website_crm_partner_assign/tests/test_partner_assign.py)
- [addons/website_livechat/controllers/website.py](addons/website_livechat/controllers/website.py)
- [addons/website_livechat/models/website_visitor.py](addons/website_livechat/models/website_visitor.py)
- [addons/website_livechat/tests/test_chatbot_ui.py](addons/website_livechat/tests/test_chatbot_ui.py)
- [addons/website_livechat/tests/test_livechat_basic_flow.py](addons/website_livechat/tests/test_livechat_basic_flow.py)
- [addons/website_livechat/tests/test_livechat_request.py](addons/website_livechat/tests/test_livechat_request.py)
- [addons/website_livechat/tests/test_website_visitor.py](addons/website_livechat/tests/test_website_visitor.py)
- [addons/website_livechat/views/website_visitor_views.xml](addons/website_livechat/views/website_visitor_views.xml)
- [odoo/addons/base/models/assetsbundle.py](odoo/addons/base/models/assetsbundle.py)
- [odoo/addons/base/models/ir_attachment.py](odoo/addons/base/models/ir_attachment.py)
- [odoo/addons/base/models/ir_binary.py](odoo/addons/base/models/ir_binary.py)
- [odoo/addons/base/tests/test_ir_attachment.py](odoo/addons/base/tests/test_ir_attachment.py)
- [odoo/addons/test_lint/tests/test_docstring.py](odoo/addons/test_lint/tests/test_docstring.py)
- [odoo/http/response.py](odoo/http/response.py)
- [odoo/http/routing_map.py](odoo/http/routing_map.py)
- [odoo/http/stream.py](odoo/http/stream.py)

</details>



## Purpose and Scope

This document covers the **backend architecture** of Odoo's mail and messaging system, encompassing core backend models like `mail.thread` (mixin), `mail.message` (message storage), `discuss.channel` (conversations), the email gateway, mail activities, real-time synchronization via bus/websocket, and multi-company mail handling.

It focuses on Python server-side implementation, data flow, and APIs involved in messaging. For frontend UI components such as Message, Composer, and Thread widgets, see [Frontend Components](#5.1.2).

---

## Core Model Hierarchy

The backend mail system is designed around fundamental abstractions that enable messaging, notifications, synchronization, and email integration:

- **`mail.thread`**: An abstract mixin that enables models to have communication threads (discussions).
- **`mail.message`**: Model storing messages related to threads.
- **`discuss.channel`**: Represents conversation channels supporting multiple participants.
- **`discuss.channel.member`**: Tracks membership and roles in channels.
- **`mail.followers`**: Tracks partners following threads.
- **`mail.activity`**: Reminders and scheduled activities linked to records.
- **`mail.notification`**: Tracks notifications recipients receive per message.

### Code Entity Relationship Map

```mermaid
graph TB
    subgraph "Abstract Models (Mixins)"
        MailThread["mail.thread<br/>(models.AbstractModel)"]
        ActivityMixin["mail.activity.mixin<br/>(models.AbstractModel)"]
    end
    
    subgraph "Core Data Models"
        Message["mail.message<br/>(models.Model)"]
        Channel["discuss.channel<br/>(models.Model)"]
        Member["discuss.channel.member<br/>(models.Model)"]
        Follower["mail.followers<br/>(models.Model)"]
        Activity["mail.activity<br/>(models.Model)"]
        Notification["mail.notification<br/>(models.Model)"]
    end
    
    subgraph "Inheriting Business Models"
        Ticket["mail.test.ticket"]
        AccMove["account.move"]
        Any["Any record..."]
    end
    
    MailThread -->|"inherited by"| Channel
    MailThread -->|"mixed into"| Ticket
    MailThread -->|"mixed into"| AccMove
    MailThread -->|"mixed into"| Any
    
    MailThread -->|"creates"| Message
    MailThread -->|"manages"| Follower
    ActivityMixin -->|"creates"| Activity
    
    Channel -->|"has many"| Member
    Channel -->|"has many"| Message
    
    Message -->|"creates"| Notification
    Member -->|"tracks"| Message
```

**Sources:** [addons/mail/models/mail_thread.py:63-127](), [addons/mail/models/mail_message.py:23-76](), [addons/mail/models/discuss/discuss_channel.py:50-56](), [addons/mail/models/mail_activity.py:20-26]()

---

## mail.thread Mixin

The `mail.thread` abstract model provides the messaging behavior to any model that inherits from it. It enables message posting, follower management, message tracking, and notification sending tied to the record.

### Class Configuration and Options

| Attribute | Default | Description |
| --------- | ------- | ----------- |
| `_mail_flat_thread` | `True` | If True, all messages without a parent message are attached to the first message posted on the record, enforcing a flat thread view. |
| `_mail_post_access` | `'write'` | Access right needed on records to post messages (e.g., 'write' means user must have write rights). |
| `_mail_thread_customer` | `False` | When True, the model ties strongly with customers and auto-subscribes them from message recipients. |
| `_primary_email` | `'email'` | Email field used for models that are created from email aliases. |

Context keys can modify message posting behavior, e.g.:
- `mail_create_nosubscribe`: Skip auto-subscribing the posting user.
- `mail_notrack`: Disable tracking of values.
- `mail_notify_force_send`: Force immediate notifications instead of queueing.
- `mail_post_autofollow`: Automatically subscribe recipients during post.

### Key Fields on mail.thread inheriting models

| Field | Type | Description |
| -- | --- | ----------- |
| `message_ids` | `One2many(mail.message)` | All messages attached to the thread. |
| `message_follower_ids` | `One2many(mail.followers)` | Followers of the thread. |
| `message_partner_ids` | `Many2many(res.partner)` (computed) | Partners following the thread. |
| `message_is_follower` | `Boolean` (computed) | Whether current user is a follower of the thread. |

### Message Posting Pipeline

The main entry for adding messages is the `message_post()` method:

- Computes the author with `_message_compute_author()`.
- Prepares message values including attachments and recipients.
- Creates a `mail.message` record.
- Calls `_message_post_after_hook()` for post-processing customizations.
- Sends notifications to followers with `_notify_thread()`.
- Broadcasts using the bus for real-time updates.

```mermaid
sequenceDiagram
    participant App as Business Logic
    participant Thread as mail.thread
    participant MsgModel as mail.message
    participant Notify as _notify_thread
    participant Bus as bus.bus
    
    App->>Thread: message_post(body, partner_ids, ...)
    Thread->>Thread: _message_compute_author()
    Thread->>MsgModel: create(message_values)
    MsgModel-->>Thread: message record
    Thread->>Thread: _message_post_after_hook()
    Thread->>Notify: _notify_thread(message, values)
    Notify->>Notify: _notify_get_recipients()
    Notify->>Bus: _bus_send(notifications)
    Thread-->>App: message record
```

This mechanism allows inheriting models to easily gain full messaging features and is extensible to support email gateway integration, tracking, and notifications.

**Sources:** [addons/mail/models/mail_thread.py:75-154](), [addons/mail/models/mail_thread.py:1340-1612]()

---

## mail.message Model

`mail.message` is the central model to store all messages in the Odoo system for threads, notifications, emails, and comments.

### Message Type Classification

The `message_type` field classifies messages:

- `email`: Incoming email messages via mail gateway.
- `comment`: Manual user input messages.
- `email_outgoing`: Outgoing campaign mailing messages.
- `notification`: System-generated tracking or info messages.
- `auto_comment`: Automated notifications like acknowledgments.
- `out_of_office`: Out-of-office status messages.
- `user_notification`: Specific user notifications.

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `model` | `Char` | Name of document model the message relates to. |
| `res_id` | Record reference | ID of the related document record. |
| `body` | `Html` | HTML content of the message (sanitized). |
| `attachment_ids` | `Many2many` | Attachments linked to the message (via `ir.attachment`). |
| `parent_id` | `Many2one(mail.message)` | Message threading, parent message. |
| `author_id` | `Many2one(res.partner)` | Author partner (user) of the message. |
| `email_from` | `Char` | Email address of sender if no matching author partner found. |

This model also manages access rights and message visibility via document-level permissions and follower/partner restrictions.

**Sources:** [addons/mail/models/mail_message.py:100-187]()

---

## discuss.channel Model

`discuss.channel` represents a conversation channel, such as a chat, group, or public channel. It inherits from `mail.thread` and `bus.sync.mixin` for messaging and real-time synchronization.

### Channel Types

- `chat`: Private 1-to-1 chat channels.
- `group`: Private group channels (invited participants).
- `channel`: Public or joinable channels.

### Important Features

- Channels have members tracked through `discuss.channel.member`.
- Manages role, invitation, join/leave logic, and message posting.
- Supports specialized views and video call meetings (`is_videocall`).
- Channel attributes like `name`, `channel_type`, and `active` allow fine-grained configuration.

### Real-Time Synchronization Using bus

Communication state changes in channels are broadcasted to connected users using the `bus.bus` mechanism:

```mermaid
graph TD
    subgraph "Odoo Server"
        PythonBackend[Python Backend]
        BusSend[bus.bus.sendone()]
        Database[PostgreSQL DB]
        PythonBackend --> BusSend
        BusSend --> Database
    end

    subgraph "Odoo Client (Browser)"
        LongPoll[Long Polling Request]
        PollEndpoint[/longpolling/poll]
        JSFrontend[JavaScript Frontend]

        LongPoll --> PollEndpoint
        PollEndpoint --> JSFrontend
    end

    Database -- "Notifications" --> BusSend
    BusSend -- "JSON Payload" --> PollEndpoint
    PollEndpoint -- "Updates" --> JSFrontend
```

The `Store` class prepares the payloads and state updates for clients. The `bus.bus` is the backbone enabling near real-time updates.

**Sources:** [addons/mail/models/discuss/discuss_channel.py:70-107](), [addons/mail/tools/discuss.py:10-34](), [addons/mail/models/mail_thread.py:40-60]()

---

## Email Gateway

The email gateway converts inbound SMTP emails into Odoo messages and routes them to the correct threads or models.

### Processing Incoming Emails

1. **Parsing**: The raw email text is parsed by `message_parse()`:
   - Handles character sets including aliases like `cp-850`.
   - Normalizes and sanitizes headers and body.
   - Replaces unsupported content types with `application/octet-stream` to prevent blocking.

2. **Routing**: `message_route()` inspects headers (e.g. `In-Reply-To`, `References`) and email aliases configured in Odoo, to find the record or model matching the email.

3. **Message Handling**:
   - If a thread is found, the message is added with `message_post()` on the record.
   - If no thread but alias matches, `message_new()` is invoked to create a new record.

### Bounce and NDR Handling

Special handling exists for bounce messages (non-delivery reports):

- `_message_receive_bounce()` detects bounces.
- Tracks bounce count per partner/email.
- On reaching `MAX_BOUNCE_LIMIT`, the partner or email can be blacklisted ensuring no further notifications to problematic addresses.

**Sources:** [addons/mail/models/mail_thread.py:50-90](), [addons/mail/models/mail_thread.py:770-820](), [addons/mail/models/discuss/discuss_channel.py:90-100](), [addons/test_mail/tests/test_mail_gateway.py:20-46]()

---

## mail.activity System

Activities are scheduled tasks or reminders linked to records:

1. **Creation**: Activities are created with a type, deadline (`date_deadline`), and assigned user.

2. **State Computation**:
   - `state` computed as `planned`, `today`, `overdue`, or `done`.
   - Computation depends on current date and the activity deadline.

3. **Completion**:
   - When an activity is archived (done), a corresponding `mail.message` is posted to the thread to log the done state.
   - Completed activities can be cleaned automatically.

**Sources:** [addons/mail/models/mail_activity.py:10-25](), [addons/mail/models/mail_activity.py:90-110](), [addons/mail/models/mail_activity.py:130-145]()

---

## Real-Time Synchronization via Bus/Websocket

Odoo uses the `bus.bus` subsystem for real-time updates over polling or WebSocket transport:

- Backend publishes message notifications and state changes on `bus.bus`.
- The long polling endpoint `/longpolling/poll` or WebSocket clients listen for notifications.
- Notifications are pushed as JSON containing updated message/channel data.
- Rate-limiting and batching ensure efficient synchronization across many clients.

The `mail.thread` and `discuss.channel` models integrate tightly with `bus.bus` for instant UI updates and collaboration.

**Sources:** [addons/mail/models/mail_thread.py:30-35](), [addons/bus/websocket.py:150-210](), [addons/mail/tools/discuss.py:5-35]()

---

## Multi-Company Mail Handling

The mail system supports multi-company isolation to prevent data leakage:

- `mail.message` records store the `record_company_id` which reflects the company of the referenced document.
- Access rules filter messages and notifications based on the environment's allowed companies.
- Email aliases can be defined per company via `mail.alias.domain`.
- The system ensures followers and notification recipients are filtered correctly by company to maintain proper segregation.

This mechanism supports organizations with multiple companies having isolated communication threads and related data.

**Sources:** [addons/mail/models/mail_message.py:110-120](), [addons/mail/models/mail_thread.py:150-170](), [addons/test_mail/tests/test_mail_multicompany.py]()

---

# Summary

Odoo's backend mail architecture is architected around a powerful abstract mixin `mail.thread` enabling messaging capabilities on arbitrary models. The `mail.message` model stores the message content, while `discuss.channel` models provide conversation contexts with membership and roles.

Incoming emails are ingested through a gateway that parses and routes messages to threads or creates new records. Mail activities manage scheduled reminders and task tracking.

Real-time collaborator synchronization is achieved with `bus.bus` and WebSocket, providing immediate updates to all connected clients.

The system supports multi-company data isolation via company-aware filtering and alias domain configuration.

This architecture provides a flexible, extensible, and scalable backend for chat, mail, notifications, and collaboration in Odoo.

---

**Sources:**

- addons/mail/models/mail_thread.py:1-154,1320-1612
- addons/mail/models/mail_message.py:1-187
- addons/mail/models/discuss/discuss_channel.py:1-107
- addons/mail/models/mail_activity.py:1-150
- addons/mail/tools/discuss.py:1-34
- addons/bus/websocket.py:1-212
- addons/test_mail/tests/test_mail_gateway.py:20-46

---

