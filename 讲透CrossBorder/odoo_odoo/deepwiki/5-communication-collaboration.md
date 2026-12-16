<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · page 5 Communication & Collaboration · fetched 2026-11-17 -->

# Communication & Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/crm/tests/test_crm_lead_convert_mass.py](addons/crm/tests/test_crm_lead_convert_mass.py)
- [addons/crm/tests/test_performances.py](addons/crm/tests/test_performances.py)
- [addons/mail/controllers/thread.py](addons/mail/controllers/thread.py)
- [addons/mail/controllers/webclient.py](addons/mail/controllers/webclient.py)
- [addons/mail/models/mail_thread.py](addons/mail/models/mail_thread.py)
- [addons/mail/models/mail_track_mixin.py](addons/mail/models/mail_track_mixin.py)
- [addons/mail/models/models.py](addons/mail/models/models.py)
- [addons/mail/models/res_partner.py](addons/mail/models/res_partner.py)
- [addons/mail/static/src/core/web/thread_model_patch.js](addons/mail/static/src/core/web/thread_model_patch.js)
- [addons/mail/tests/common.py](addons/mail/tests/common.py)
- [addons/mail/tests/test_res_partner.py](addons/mail/tests/test_res_partner.py)
- [addons/mail/wizard/mail_compose_message.py](addons/mail/wizard/mail_compose_message.py)
- [addons/mail/wizard/mail_compose_message_views.xml](addons/mail/wizard/mail_compose_message_views.xml)
- [addons/mail_tracking/tests/test_mail_tracking.py](addons/mail_tracking/tests/test_mail_tracking.py)
- [addons/mass_mailing/tests/test_mailing_controllers.py](addons/mass_mailing/tests/test_mailing_controllers.py)
- [addons/portal/controllers/thread.py](addons/portal/controllers/thread.py)
- [addons/portal/models/mail_message.py](addons/portal/models/mail_message.py)
- [addons/portal/tests/test_message_format_portal.py](addons/portal/tests/test_message_format_portal.py)
- [addons/portal_rating/controllers/thread.py](addons/portal_rating/controllers/thread.py)
- [addons/portal_rating/models/mail_message.py](addons/portal_rating/models/mail_message.py)
- [addons/rating/models/mail_message.py](addons/rating/models/mail_message.py)
- [addons/sale_timesheet/tests/test_performance.py](addons/sale_timesheet/tests/test_performance.py)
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
- [addons/website_crm_partner_assign/models/crm_lead.py](addons/website_crm_partner_assign/models/crm_lead.py)
- [addons/website_crm_partner_assign/tests/test_partner_assign.py](addons/website_crm_partner_assign/tests/test_partner_assign.py)

</details>



This page provides a high-level overview of Odoo's communication and collaboration infrastructure. The system is designed to provide a unified experience across all business applications, from real-time chat and document-based discussions to scheduled activities and mass communication campaigns.

## Mail & Messaging System

The core of Odoo's communication capabilities is the Mail & Messaging System. It enables record-level discussions and global communication, powering the "Chatter" widget seen on most business documents and the standalone "Discuss" messaging app.

- **Backend Architecture**: Centered on the `mail.thread` abstract model mixin implemented in the `mail` addon [addons/mail/models/mail_thread.py:63-154](). Models such as `mail.message` store messages, and follower management is handled through corresponding models. The `mail.thread` mixin equips models to support messaging by providing key methods like `message_post`.
  
- **Frontend Components**: Built on the Owl framework, the frontend provides components like `Composer` for message creation and `Message` for displaying communication. It also features a `Store` service for state management and real-time updates, facilitating a responsive and synchronized experience [odoo/addons/mail/tools/discuss.py:31]().

- **Real-time Synchronization**: Uses Odoo's `bus.bus` to push and receive real-time notifications about new messages, typing indicators, and activities. This system enables instant message delivery and updates across browser sessions [addons/mail/models/mail_thread.py:63-154]().

For details, see [Mail & Messaging System](#5.1).

### Message Flow Architecture

This diagram relates user actions and business concepts to key backend and frontend code entities involved in messaging:

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User / Sender"]
        Record["Business Record (e.g. Sale Order)"]
        Notif["Notification"]
    end

    subgraph "Code Entity Space"
        MT["mail.thread (Mixin)"]
        MM["mail.message (Model)"]
        MC["Composer (JS Component)"]
        MS["Store (JS Service)"]
        BUS["bus.bus (Real-time)"]
    end

    User --> MC
    MC -- "rpc: message_post" --> MT
    MT -- "creates" --> MM
    MM -- "broadcast" --> BUS
    BUS -- "update" --> MS
    MS -- "renders" --> Record
```

Sources: [addons/mail/models/mail_thread.py:63-154](), [addons/mail/models/mail_message.py:71-100](), [odoo/addons/mail/tools/discuss.py:25-70]()

## Mass Mailing

The Mass Mailing system enables organizations to send bulk communication through email or SMS campaigns.

- **Mailing Editor**: A powerful iframe-based HTML builder allows users to create visually rich, responsive email templates using drag-and-drop snippets.
  
- **Pipeline Features**: Email content goes through an inline CSS conversion pipeline ensuring compatibility across diverse email clients. The system also supports tracking mechanisms for opens, clicks, and bounces to help measure campaign effectiveness.
  
- **SMS Integration**: Besides emails, the mass mailing system supports SMS sending, enhancing outreach capabilities.

For details, see [Mass Mailing](#5.2).

## Calendar & Scheduling

Odoo’s Calendar system facilitates appointment and event scheduling integrated tightly with messaging.

- **Events**: Managed by the `calendar.event` model, events inherit from `mail.thread` to incorporate discussion and notification features.
  
- **Recurrence and Alarms**: Supports complex recurrence rules and alarm triggers prior to event start, built around `calendar.alarm` and leveraging mail activities for notifications.
  
- **Synchronization**: Bi-directional syncing with external calendar services such as Google Calendar and Microsoft Outlook is supported.

For details, see [Calendar & Scheduling](#5.3).

## Communication Data Relationships

This table presents the core communication-related models and their roles in the system:

| Feature               | Primary Model               | JS Record Model | Storage / Type                          |
|-----------------------|-----------------------------|-----------------|---------------------------------------|
| **Discuss (Messaging)**| `discuss.channel`           | `Thread`        | channel_type: 'chat', 'channel', 'group' |
| **Chatter**           | `mail.thread` (mixin)       | `Thread`        | Mixin inherited by business models    |
| **RTC Sessions**      | `discuss.channel.rtc.session` | `RtcSession`    | Tracks active call participants       |
| **Messages**          | `mail.message`              | `mail.message`  | Core storage for all thread contents   |

Sources: [addons/mail/models/mail_thread.py:63-154](), [addons/mail/models/mail_message.py:71-100](), [odoo/addons/mail/tools/discuss.py:31-70]()

### RTC Call Lifecycle

The Real-Time Communication (RTC) subsystem manages voice and video calls inside channels. This diagram links natural language concepts to code entities involving RTC calls:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Call["Voice/Video Call"]
        Mic["Microphone/Camera"]
    end

    subgraph "Code Entity Space"
        RTC["RTC Service (JS)"]
        Session["discuss.channel.rtc.session (Model)"]
        Net["Network (JS Class)"]
        P2P["PeerToPeer (JS Class)"]
    end

    Call --> RTC
    RTC -- "toggleMicrophone()" --> Net
    Net -- "updateUpload()" --> P2P
    RTC -- "RPC" --> Session
    Session -- "Notify via Bus" --> RTC
```

Sources: [addons/mail/models/res_users.py:35-60]()

## Real-time Communication (RTC)

Odoo supports real-time voice and video communication in the `discuss.channel` context. A dedicated RTC service manages signaling, media streams, and user presence. Connection signaling occurs via the Odoo Bus (`bus.bus`) for synchronization. The RTC JS service controls microphone/camera status and network peer-to-peer behavior for calls.

User presence and availability are tracked via the `im_status` field on the `res.users` model, allowing manual or automatic indication of user status during communication sessions [addons/mail/models/res_users.py:30-80]().

Sources: [addons/mail/models/res_users.py:30-80]()

---

By integrating messaging with scheduling and mass communication, Odoo delivers a cohesive communication and collaboration experience directly inside business workflows. For deep technical details, please refer to the child wiki pages:
- [Mail & Messaging System](#5.1)
- [Mass Mailing](#5.2)
- [Calendar & Scheduling](#5.3)

---

