<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Detection Snippets & GTM Recipes · fetched 2026-11-19 -->

# Detection Snippets & GTM Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-acuity-scheduling.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-acuity-scheduling.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-cal-com.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-cal-com.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-contact-form-7.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-contact-form-7.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-elementor-forms.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-elementor-forms.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-file-download.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-file-download.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-framer-forms.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-framer-forms.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-generic-ajax-form.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-generic-ajax-form.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-jotform.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-jotform.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-phone-click.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-phone-click.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-squarespace-forms.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-squarespace-forms.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-thank-you-page.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-thank-you-page.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-typeform.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-typeform.json)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-wix-forms.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-wix-forms.json)
- [skills/conversion-tracking/assets/gtm-recipes/send/ga4.json](skills/conversion-tracking/assets/gtm-recipes/send/ga4.json)
- [skills/conversion-tracking/assets/gtm-recipes/send/google-ads.json](skills/conversion-tracking/assets/gtm-recipes/send/google-ads.json)
- [skills/conversion-tracking/assets/gtm-recipes/send/linkedin.json](skills/conversion-tracking/assets/gtm-recipes/send/linkedin.json)
- [skills/conversion-tracking/assets/gtm-recipes/send/meta.json](skills/conversion-tracking/assets/gtm-recipes/send/meta.json)
- [skills/conversion-tracking/assets/gtm-recipes/send/microsoft.json](skills/conversion-tracking/assets/gtm-recipes/send/microsoft.json)
- [skills/conversion-tracking/assets/gtm-recipes/send/tiktok.json](skills/conversion-tracking/assets/gtm-recipes/send/tiktok.json)
- [skills/conversion-tracking/assets/snippets/acuity-scheduling-field.html](skills/conversion-tracking/assets/snippets/acuity-scheduling-field.html)
- [skills/conversion-tracking/assets/snippets/acuity-scheduling.js](skills/conversion-tracking/assets/snippets/acuity-scheduling.js)
- [skills/conversion-tracking/assets/snippets/cal-com.js](skills/conversion-tracking/assets/snippets/cal-com.js)
- [skills/conversion-tracking/assets/snippets/framer-forms.js](skills/conversion-tracking/assets/snippets/framer-forms.js)
- [skills/conversion-tracking/assets/snippets/jotform.js](skills/conversion-tracking/assets/snippets/jotform.js)
- [skills/conversion-tracking/assets/snippets/squarespace-forms.js](skills/conversion-tracking/assets/snippets/squarespace-forms.js)
- [skills/conversion-tracking/assets/snippets/typeform.js](skills/conversion-tracking/assets/snippets/typeform.js)
- [skills/conversion-tracking/scripts/build_recipe.py](skills/conversion-tracking/scripts/build_recipe.py)

</details>



This page details the JavaScript detection snippets, Google Tag Manager (GTM) recipe templates, and the `build_recipe.py` script used within the `conversion-tracking` skill. These components facilitate the detection of conversion events from various third-party platforms and their subsequent forwarding to marketing analytics platforms via GTM.

The core idea is to provide pre-built GTM configurations that can be easily customized and deployed. Detection snippets, written in JavaScript, are injected into the website to listen for specific events (e.g., form submissions, appointment bookings) from platforms like HubSpot, Typeform, Jotform, Framer, Wix, Elementor, Cal.com, Acuity, and Squarespace. Upon detection, these snippets push canonical events to the `dataLayer`. GTM "send" recipes then pick up these `dataLayer` events and forward them to various marketing platforms (e.g., Google Ads, GA4, Meta Pixel). The `build_recipe.py` script automates the process of combining a detection recipe with a send recipe and injecting user-specific IDs.

## Detection Snippets

The `assets/snippets/*.js` files contain JavaScript code designed to detect specific conversion events on a webpage. These snippets are platform-specific and are intended to be embedded directly into a GTM Custom HTML tag. Each snippet is self-contained and includes a guard to prevent multiple installations on the same page [skills/conversion-tracking/assets/snippets/framer-forms.js:5-6]().

### Framer Forms Detection

The `framer-forms.js` snippet [skills/conversion-tracking/assets/snippets/framer-forms.js:1-94]() detects form submissions on Framer websites. It identifies Framer forms by checking for `data-framer-name` attributes or specific class names [skills/conversion-tracking/assets/snippets/framer-forms.js:13-18](). It intercepts `fetch` requests [skills/conversion-tracking/assets/snippets/framer-forms.js:55-81]() to the Framer forms API and listens for `submit` and `keydown` events [skills/conversion-tracking/assets/snippets/framer-forms.js:83-93](). Upon a successful submission, it pushes a `framer_form_submitted` event to the `dataLayer` with an optional `form_name` [skills/conversion-tracking/assets/snippets/framer-forms.js:52-53]().

Sources:
- [skills/conversion-tracking/assets/snippets/framer-forms.js]()

### Jotform Detection

The `jotform.js` snippet [skills/conversion-tracking/assets/snippets/jotform.js:1-30]() detects form submissions from embedded Jotform iframes. It listens for `message` events from the Jotform origin (`form.jotform.com` or `submit.jotform.com`) [skills/conversion-tracking/assets/snippets/jotform.js:12-14]() and specifically looks for a `submission-completed` action [skills/conversion-tracking/assets/snippets/jotform.js:15-16](). Once detected, it pushes a `jotform_form_submitted` event to the `dataLayer` including the `form_id` [skills/conversion-tracking/assets/snippets/jotform.js:25-26]().

Sources:
- [skills/conversion-tracking/assets/snippets/jotform.js]()

### Typeform Detection

The `typeform.js` snippet [skills/conversion-tracking/assets/snippets/typeform.js:1-145]() detects form submissions from embedded Typeform iframes. It listens for `message` events [skills/conversion-tracking/assets/snippets/typeform.js:90-116]() from Typeform origins (`typeform.com`) and specifically looks for a `form-submit` message type [skills/conversion-tracking/assets/snippets/typeform.js:102](). It tracks embedded Typeform iframes using `MutationObserver` [skills/conversion-tracking/assets/snippets/typeform.js:119-142]() to handle dynamically added iframes. Upon successful submission, it pushes a `typeform_form_submitted` event to the `dataLayer` with `form_id` and `response_id` [skills/conversion-tracking/assets/snippets/typeform.js:111-115]().

Sources:
- [skills/conversion-tracking/assets/snippets/typeform.js]()

### Acuity Scheduling Detection

The `acuity-scheduling.js` snippet [skills/conversion-tracking/assets/snippets/acuity-scheduling.js:1-73]() detects successful appointment bookings from Acuity Scheduling. It works by listening for `message` events [skills/conversion-tracking/assets/snippets/acuity-scheduling.js:47-72]() from the `acuityinnovation.com` origin, which are sent by a companion snippet placed in Acuity's custom conversion tracking field [skills/conversion-tracking/assets/snippets/acuity-scheduling.js:10-19](). It pushes an `acuity_appointment_scheduled` event to the `dataLayer` with `appointment_id`, `acuity_type`, `appointment_type`, and `price` [skills/conversion-tracking/assets/snippets/acuity-scheduling.js:54-59]().

Sources:
- [skills/conversion-tracking/assets/snippets/acuity-scheduling.js]()
- [skills/conversion-tracking/assets/snippets/acuity-scheduling-field.html]()

### Cal.com Detection

The `cal-com.js` snippet detects successful bookings from Cal.com. It listens for `message` events from Cal.com iframes (from `app.cal.com` or `cal.com` origins) [skills/conversion-tracking/assets/snippets/cal-com.js:10-15, 90-91](). It specifically looks for `bookingSuccessfulV2` events [skills/conversion-tracking/assets/snippets/cal-com.js:100](). Upon detection, it pushes a `calcom_booking_successful` event to the `dataLayer` with `booking_uid`, `event_type_id`, and `booking_status` [skills/conversion-tracking/assets/snippets/cal-com.js:106-107]().

Sources:
- [skills/conversion-tracking/assets/snippets/cal-com.js]()

### Other Detection Snippets

The repository includes detection snippets for other platforms as well, following similar patterns:
- **HubSpot**: `hubspot-forms.js`
- **Wix**: `wix-forms.js`
- **Elementor**: `elementor-forms.js`
- **Squarespace**: `squarespace-forms.js`
- **Contact Form 7**: `contact-form-7.js`
- **Generic AJAX Form**: `generic-ajax-form.js`
- **Thank You Page**: `thank-you-page.js`
- **Phone Click**: `phone-click.js`
- **File Download**: `file-download.js`

Sources:
- [skills/conversion-tracking/assets/snippets/squarespace-forms.js]()
- [skills/conversion-tracking/assets/snippets/wix-forms.js]()
- [skills/conversion-tracking/assets/snippets/elementor-forms.js]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-contact-form-7.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-generic-ajax-form.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-thank-you-page.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-phone-click.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-file-download.json]()

## Canonical DataLayer Events

The `event-map.json` file [skills/conversion-tracking/assets/gtm-recipes/event-map.json]() defines the canonical `dataLayer` events that the detection snippets push. This standardization ensures consistency across different platforms and simplifies the configuration of GTM "send" tags. Each entry in `event-map.json` maps a tool name to its corresponding `dataLayer` event name.

## GTM Recipe Templates

GTM recipe templates are JSON files that represent partial GTM container exports. They are categorized into `detect/` and `send/` directories.

### `detect/` Templates

These templates, located in `assets/gtm-recipes/detect/`, contain the GTM configuration for injecting the detection snippets and setting up corresponding Custom Event triggers and Data Layer Variables.

For example, `detect-framer-forms.json` [skills/conversion-tracking/assets/gtm-recipes/detect/detect-framer-forms.json]() includes:
- A Custom HTML tag named "Conversion Detection - Framer Forms Submission Listener" [skills/conversion-tracking/assets/gtm-recipes/detect/detect-framer-forms.json:26-32]() that contains the `framer-forms.js` snippet.
- A Custom Event trigger named "CE - Framer Form Submitted" [skills/conversion-tracking/assets/gtm-recipes/detect/detect-framer-forms.json:57-77]() that fires when the `framer_form_submitted` event is pushed to the `dataLayer`.
- A Data Layer Variable named "DLV - Framer Form Name" [skills/conversion-tracking/assets/gtm-recipes/detect/detect-framer-forms.json:80-98]() to capture the `form_name` from the `dataLayer`.

Similarly, `detect-jotform.json` [skills/conversion-tracking/assets/gtm-recipes/detect/detect-jotform.json]() and `detect-typeform.json` [skills/conversion-tracking/assets/gtm-recipes/detect/detect-typeform.json]() provide analogous configurations for Jotform and Typeform, respectively.

Sources:
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-framer-forms.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-jotform.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-typeform.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-acuity-scheduling.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-cal-com.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-squarespace-forms.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-wix-forms.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-elementor-forms.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-contact-form-7.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-thank-you-page.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-phone-click.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-file-download.json]()
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-generic-ajax-form.json]()

### `send/` Templates

These templates, located in `assets/gtm-recipes/send/`, contain the GTM configuration for sending detected events to various marketing platforms. They include placeholders (e.g., `__GOOGLE_ADS_CONVERSION_ID__`, `__GA4_MEASUREMENT_ID__`) that are replaced by `build_recipe.py` with user-provided IDs.

For example, `google-ads.json` [skills/conversion-tracking/assets/gtm-recipes/send/google-ads.json]() includes:
- A "Conversion Linker" tag [skills/conversion-tracking/assets/gtm-recipes/send/google-ads.json:19-34]().
- A "Google Ads Conversion" tag [skills/conversion-tracking/assets/gtm-recipes/send/google-ads.json:35-52]() that uses `__GOOGLE_ADS_CONVERSION_ID__` and `__GOOGLE_ADS_CONVERSION_LABEL__` placeholders.
- A Custom Event trigger named "CE - `__RECIPE_LABEL__`" [skills/conversion-tracking/assets/gtm-recipes/send/google-ads.json:54-71]() that fires on a `__DETECTION_EVENT__` placeholder.

Other send templates include:
- `ga4.json` [skills/conversion-tracking/assets/gtm-recipes/send/ga4.json]() for Google Analytics 4.
- `meta.json` [skills/conversion-tracking/assets/gtm-recipes/send/meta.json]() for Meta Pixel.
- `tiktok.json` [skills/conversion-tracking/assets/gtm-recipes/send/tiktok.json]() for TikTok Pixel.
- `linkedin.json` [skills/conversion-tracking/assets/gtm-recipes/send/linkedin.json]() for LinkedIn Insight Tag.
- `microsoft.json` [skills/conversion-tracking/assets/gtm-recipes/send/microsoft.json]() for Microsoft UET.

Sources:
- [skills/conversion-tracking/assets/gtm-recipes/send/google-ads.json]()
- [skills/conversion-tracking/assets/gtm-recipes/send/ga4.json]()
- [skills/conversion-tracking/assets/gtm-recipes/send/meta.json]()
- [skills/conversion-tracking/assets/gtm-recipes/send/tiktok.json]()
- [skills/conversion-tracking/assets/gtm-recipes/send/linkedin.json]()
- [skills/conversion-tracking/assets/gtm-recipes/send/microsoft.json]()

## `build_recipe.py` Script

The `build_recipe.py` script [skills/conversion-tracking/scripts/build_recipe.py:1-223]() is a Python utility that combines a detection recipe and a send recipe into a single, importable GTM container JSON file. It allows users to inject their specific marketing platform IDs (e.g., Google Ads Conversion ID, GA4 Measurement ID) into the generated GTM container.

### Usage

The script is executed from the command line and takes several arguments:
- `--tool`: Specifies the detection tool (e.g., `typeform`, `framer-forms`). This corresponds to the detection recipe file name.
- `--send`: Specifies the destination marketing platform (e.g., `google-ads`, `ga4`). This corresponds to the send recipe file name.
- `--conversion-id`, `--conversion-label`, `--measurement-id`, `--pixel-id`, `--partner-id`, `--uet-tag-id`: These arguments are used to provide the specific IDs for the chosen `--send` destination.
- `--event-name`: Allows overriding the default event name for the destination.
- `-o`, `--out`: Specifies the output file name for the generated GTM container JSON.

Example usage:
```bash
python3 scripts/build_recipe.py --tool typeform --send ga4 \
    --measurement-id G-ABC123XYZ --event-name generate_lead -o import-me.json
```
[skills/conversion-tracking/scripts/build_recipe.py:10-13]()

### Implementation Details

The script performs the following key steps:

1.  **Argument Parsing**: It uses `argparse` [skills/conversion-tracking/scripts/build_recipe.py:105]() to parse command-line arguments, including validation of `--tool` and `--send` choices against available recipe files [skills/conversion-tracking/scripts/build_recipe.py:106-107]().
2.  **ID Validation**: It defines regular expressions for various marketing platform IDs in the `FORMATS` dictionary [skills/conversion-tracking/scripts/build_recipe.py:34-48]() and validates user-provided IDs against these patterns using the `validated` function [skills/conversion-tracking/scripts/build_recipe.py:57-61](). This ensures that only correctly formatted IDs are injected.
3.  **Recipe Loading**: It loads the specified detection recipe JSON from `DETECT_DIR` and the send recipe JSON from `SEND_DIR` [skills/conversion-tracking/scripts/build_recipe.py:160-161](). It also loads the `event-map.json` [skills/conversion-tracking/scripts/build_recipe.py:102]() to determine the canonical `dataLayer` event name for the chosen `--tool`.
4.  **Token Substitution**: The `substitute` function [skills/conversion-tracking/scripts/build_recipe.py:72-84]() recursively traverses the parsed JSON structure of the GTM container and replaces placeholders (e.g., `__GOOGLE_ADS_CONVERSION_ID__`, `__DETECTION_EVENT__`) with the user-provided IDs and the canonical event name. It also handles JavaScript escaping for values injected into Custom HTML tags using `js_escape` [skills/conversion-tracking/scripts/build_recipe.py:64-70]().
5.  **Container Merging**: It merges the tags, triggers, and variables from the detection and send recipes into a single GTM container structure [skills/conversion-tracking/scripts/build_recipe.py:170-180](). It re-indexes GTM component IDs to avoid conflicts [skills/conversion-tracking/scripts/build_recipe.py:182-200]().
6.  **Output Generation**: The final merged and substituted GTM container JSON is written to the specified output file [skills/conversion-tracking/scripts/build_recipe.py:219]().

### Data Flow

The following diagram illustrates the data flow within the `build_recipe.py` script:

```mermaid
graph TD
    A[User Input: CLI Arguments] --> B{build_recipe.py}
    B --> C[Load event-map.json]
    B --> D[Load detect/*.json template]
    B --> E[Load send/*.json template]
    C --> F{Determine Canonical Event Name}
    D --> G[Parse Detection Recipe JSON]
    E --> H[Parse Send Recipe JSON]
    B --> I{Validate User IDs}
    I --> J[Create Token Map]
    J --> K{Substitute Placeholders in Recipes}
    G --> K
    H --> K
    K --> L[Merge GTM Components]
    L --> M[Re-index GTM Component IDs]
    M --> N[Output Combined GTM JSON]
```

Sources:
- [skills/conversion-tracking/scripts/build_recipe.py]()

### GTM Container Structure

The GTM container JSON files (both input templates and output) adhere to a specific structure. The `containerVersion` object contains arrays for `tag`, `trigger`, and `variable` components.

```mermaid
graph TD
    A[GTM Container JSON] --> B[exportFormatVersion]
    A --> C[exportTime]
    A --> D[containerVersion]
    D --> D1[path]
    D --> D2[accountId]
    D --> D3[containerId]
    D --> D4[containerVersionId]
    D --> D5[container]
    D --> D6[tag (Array)]
    D --> D7[trigger (Array)]
    D --> D8[variable (Array)]
    D --> D9[fingerprint]
    D --> D10[tagManagerUrl]

    D6 --> T1[Tag Object]
    T1 --> T1a[accountId]
    T1 --> T1b[containerId]
    T1 --> T1c[tagId]
    T1 --> T1d[name]
    T1 --> T1e[type]
    T1 --> T1f[parameter (Array)]
    T1 --> T1g[firingTriggerId (Array)]

    D7 --> TR1[Trigger Object]
    TR1 --> TR1a[accountId]
    TR1 --> TR1b[containerId]
    TR1 --> TR1c[triggerId]
    TR1 --> TR1d[name]
    TR1 --> TR1e[type]
    TR1 --> TR1f[customEventFilter (Array)]

    D8 --> V1[Variable Object]
    V1 --> V1a[accountId]
    V1 --> V1b[containerId]
    V1 --> V1c[variableId]
    V1 --> V1d[name]
    V1 --> V1e[type]
    V1 --> V1f[parameter (Array)]
```

Sources:
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-framer-forms.json]()
- [skills/conversion-tracking/assets/gtm-recipes/send/google-ads.json]()

---

