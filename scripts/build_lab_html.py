#!/usr/bin/env python3
"""Build src/server/lab/lab.html in WDF dual-flavour style (Build Agent + VS Code Lux Lab)."""
import base64
import json
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB_HTML = os.path.join(BASE_DIR, "src", "server", "lab", "lab.html")
SHOTS_DIR = os.path.join(BASE_DIR, "scripts", "lab-shots")

SHOT_KEYS = [
    "sc_01_nav_update_sets",
    "sc_02_import_update_set",
    "sc_03_incident_import_xml",
    "sc_04_seeded_incidents",
    "sc_05_nav_studio",
    "sc_06_studio_build_agent",
    "sc_07_flight_deck_list",
    "sc_08_flight_deck_home",
    "sc_09_flight_deck_record",
    "sc_10_deployment_channels",
    "sc_11_cleanup_delete",
    "sc_vs_01_extensions",
    "sc_vs_02_connect_url",
    "sc_vs_03_oauth_allow",
    "sc_vs_04_luxlab_home",
    "sc_vs_05_claude_code",
    "sc_vs_06_script_runner",
]

shots_map = {}
for key in SHOT_KEYS:
    p = os.path.join(SHOTS_DIR, f"{key}.webp")
    with open(p, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    shots_map[key] = "data:image/webp;base64," + b64

with open(LAB_HTML, "r", encoding="utf-8") as f:
    original = f.read()

# Extract the preserved tail scripts: demo-data generator, flux downloader, banner generator
m_tail = re.search(r"(<script>\s*// Demo data generator\.[\s\S]*)$", original)
if not m_tail:
    raise RuntimeError("Could not locate tail scripts in lab.html")
tail_scripts = m_tail.group(1)

# Extract the preserved head + CSS up to </style>
m_head = re.search(r"^([\s\S]*?)</style>", original)
if not m_head:
    raise RuntimeError("Could not locate head/style in lab.html")
head_css = m_head.group(1)
head_css = re.sub(r"\n\.step-mark\{[\s\S]*$", "", head_css)

extra_css = """
.step-mark{display:inline-block;background:#e6f6e2;color:#1b6e12;font-weight:700;padding:0 5px;border-radius:4px;font-size:.92em;}
.step-warn{display:inline-block;background:#fdeaea;color:#b42318;font-weight:700;padding:0 5px;border-radius:4px;font-size:.92em;}
.lab-body .note{background:var(--card);border-left:4px solid #16191c;border-radius:0 8px 8px 0;padding:12px 16px;margin:16px 0;}
.lab-body .note p:first-child{margin-top:0;}
.lab-body .note p:last-child{margin-bottom:0;}
.lab-body .warn{background:#fff7ed;border-left:4px solid #c2410c;border-radius:0 8px 8px 0;padding:12px 16px;margin:16px 0;}
.lab-body .warn p:first-child{margin-top:0;}
.lab-body .warn p:last-child{margin-bottom:0;}
.lab-body figure.shot{margin:14px 0 22px;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;min-height:60px;box-shadow:0 1px 3px rgba(11,20,23,.06);}
.lab-body figure.shot.shot-sm{max-width:360px;}
.lab-body figure.shot.shot-md{max-width:680px;}
.lab-body figure.shot figcaption{padding:8px 14px;font-size:13px;color:var(--ink2);background:#f7f7f5;border-top:1px solid var(--line);}
.lab-body .pre-wrap{position:relative;margin:14px 0;}
.lab-body .pre-wrap pre{margin:0;padding-top:38px;}
.lab-body .copy-btn{position:absolute;top:8px;right:10px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.1);color:#e8eef0;font:inherit;font-size:12px;font-weight:600;padding:4px 10px;border-radius:6px;cursor:pointer;}
.lab-body .copy-btn:hover{background:rgba(255,255,255,.2);}
.lab-body .who-badge{display:inline-block;font-size:12px;font-weight:600;padding:2px 8px;border-radius:999px;background:#e8e7e3;color:var(--ink);}
.lab-body .who-badge.fac{background:#e6f6e2;color:#1b6e12;}
.lab-approach{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:0 0 26px;}
.lab-approach-title{font-size:15px;font-weight:700;margin:0 0 10px;}
.lab-approach-options{display:grid;grid-template-columns:1fr 1fr;gap:12px;}
.lab-approach-option{display:flex;flex-direction:column;gap:4px;text-align:left;padding:12px 14px;border:1.5px solid var(--line);border-radius:10px;background:#f7f7f5;color:var(--ink);font:inherit;cursor:pointer;transition:border-color .15s,background .15s;}
.lab-approach-option:hover{background:#efeeeb;}
.lab-approach-option.is-selected{border-color:#2e7d32;background:#eef8ec;box-shadow:0 0 0 1px #2e7d32;}
.lab-approach-label{font-size:15px;font-weight:700;display:flex;align-items:center;gap:8px;}
.lab-approach-option.is-selected .lab-approach-label::before{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;background:#2e7d32;}
.lab-approach-blurb{font-size:13px;color:var(--ink2);line-height:1.4;}
.lab-approach-hint{margin:10px 0 0;font-size:12.5px;color:var(--ink3);}
@media (max-width:640px){.lab-approach-options{grid-template-columns:1fr;}}
"""

# Shared sections used by both flavours
shared_seed = [
    '<h2 id="seed-the-demo-data">Step 3: Seed the demo data</h2>',
    '<p>Load a small set of sample incidents first so your dashboard shows real numbers and chart trends right away.</p>',
    '<h3 id="seed-import">Import the sample incidents</h3>',
    '<ol>',
    '  <li>Click below to generate a fresh XML file dated relative to today:',
    '    <p style="margin:10px 0 8px"><button type="button" class="dl" id="dlXml">Download flight-deck-demo-data.xml</button></p>',
    '    <p class="hint" id="dlHint">Creates 19 sample incidents (11 open, 8 closed) dated within the last 14 days.</p>',
    '  </li>',
    '  <li>Open <code>incident_list.do</code> (or go to <strong>All &gt; Incident &gt; All</strong>).</li>',
    '  <li><span class="step-mark">a.)</span> Right-click the <strong>Number</strong> column header and click <span class="step-mark">b.)</span> <strong>Import XML</strong>.',
    '    <figure class="shot shot-md"><img data-shot="sc_03_incident_import_xml" alt="Incident list context menu showing Number header (a) and Import XML (b)"/><figcaption>Right-click a column header (a) and choose Import XML (b).</figcaption></figure>',
    '  </li>',
    '  <li>Choose <code>flight-deck-demo-data.xml</code> and click <strong>Upload</strong>.</li>',
    '</ol>',
    '<div class="note"><p><strong>Tip:</strong> All 19 rows are tagged <code>correlation_id = itsm_flight_deck_demo</code> and assigned to <code>admin</code>. If you are logged in as a different user, update <strong>Assigned to</strong> to yourself. If older demo rows from more than 14 days ago already exist on the instance, delete them first and re-import so the 14-day trend has fresh dates.</p></div>',
    '<h3 id="seed-verify">Verify the imported rows</h3>',
    '<ol>',
    '  <li>Filter <code>incident_list.do</code> on <code>correlation_id = itsm_flight_deck_demo</code>.</li>',
    '  <li>Check that <span class="step-mark">a.)</span> the filter shows <code>Correlation ID = itsm_flight_deck_demo</code> and <span class="step-mark">b.)</span> the footer shows <strong>1 to 19 of 19</strong>.',
    '    <figure class="shot"><img data-shot="sc_04_seeded_incidents" alt="Filtered Incident list showing correlation_id breadcrumb (a) and 1 to 19 of 19 count (b)"/><figcaption>Confirm the filter (a) and 19 imported rows (b).</figcaption></figure>',
    '  </li>',
    '</ol>',
]

shared_e2_prompt = [
    '<div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>Build the first version of an ITSM flight deck as a standalone Lux',
    '(AIUX) app in this scope. Tables and counts only - no charts, no',
    'animation, no record route.',
    '',
    'aiux.json: set projectId to this scope (e.g. x_snc_fd_xx), plus a',
    'unique basename (do not reuse itsm-flight-deck), landing /home and',
    'srcDir matching the folder layout. Remove unused starter files like',
    'pages/incidents and widgets/hello-world.',
    '',
    'application.js: applicationLayout \'aiux-nav-layout\' and four sidebar',
    'items: Flight deck /home (icon: home), Incidents /list/incident',
    '(icon: list), Changes /list/change_request (icon: document),',
    'Problems /list/problem (icon: alert-circle). Highlight the active',
    'route.',
    '',
    '/home: summary tiles with plain counts of my open incidents, my open',
    'changes, my open problems, and incidents closed in the last 14 days,',
    'plus a plain HTML table of my open incidents by state.',
    '',
    '/list/&lt;table&gt;: one parameterised route serving incident,',
    'change_request and problem with aiux-list-connected and',
    'ListDataManager. Use :host { display: contents } on the list page.',
    'Bind @aiux-list-connected:reference-link-clicked (use listTable when',
    'the row number is clicked so extended tables like sn_ot_incident',
    'still work). Open the platform record for now.',
    '',
    'Use Lit + @servicenow/aiux (AIUXElement), guard browser globals with',
    'isServer, import i18n from @servicenow/aiux/aiux-services/src/i18n.js,',
    'and fetch /home data client-side in firstUpdated() with aiuxFetch',
    'using assigned_to=javascript:gs.getUserID(). Only import',
    '@servicenow/aiux/aiux-components-* packages that exist in',
    'node_modules/@servicenow/aiux/components/.',
    '',
    'Build, install, and verify /home and the three list routes.</code></pre></div>',
]

shared_e2_verify = [
    '<h3 id="e2-verify">Check your list route</h3>',
    '<p>Open <code>/aiux/&lt;your-basename&gt;/list/incident</code> in your browser and verify:</p>',
    '<ol>',
    '  <li><span class="step-mark">a.)</span> The sidebar highlights <strong>Incidents</strong>.</li>',
    '  <li><span class="step-mark">b.)</span> The list header and rows fill the page cleanly.</li>',
    '  <li><span class="step-mark">c.)</span> Incident numbers appear as clickable links.</li>',
    '</ol>',
    '<figure class="shot"><img data-shot="sc_07_flight_deck_list" alt="Flight Deck Incidents list route showing active sidebar item (a), list header (b), and clickable incident number (c)"/><figcaption>Verify active sidebar highlight (a), full-width list (b), and clickable links (c).</figcaption></figure>',
    '<h3 id="e2-pass">Done when</h3>',
    '<ul>',
    '  <li><code>/home</code> shows your live counts and state table.</li>',
    '  <li>All three list routes (<code>incident</code>, <code>change_request</code>, <code>problem</code>) load rows cleanly.</li>',
    '</ul>',
]

shared_e3_prompt = [
    '<div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>Add animated charts and a record route to this existing flight deck',
    'app (do not rebuild from scratch):',
    '',
    '1. Add d3 pinned to 7.9.0 and import it statically (import * as d3',
    '   from \'d3\'). Draw charts only in firstUpdated/updated behind',
    '   if (isServer) return; and clean up transitions/observers in',
    '   disconnectedCallback.',
    '2. Animate the four summary tile numbers on load.',
    '3. Add radial priority gauges (P1, P2, P3+) for my open incidents.',
    '4. Add a horizontal bar chart of my open incidents by state, keeping',
    '   a collapsible data table underneath.',
    '5. Add a 14-day trend chart of incidents assigned vs closed.',
    '6. Make chart elements link to the matching filtered list.',
    '7. Add /record/&lt;table&gt;/&lt;id&gt; using aiux-record-provider with the',
    '   record form, attachments, activity stream, and related lists.',
    '   Dot-bind .onOpenRecord=${fn} (receives table, sysId). In',
    '   /list/&lt;table&gt;, route row-number clicks using listTable (or allow',
    '   extended tables like sn_ot_incident) so OTINC/OTCHG rows open',
    '   cleanly. Keep the owning list highlighted in the sidebar.',
    '',
    'Build, install, and verify /home, /list/incident, and a record page.</code></pre></div>',
]

shared_e3_verify = [
    '<h3 id="e3-verify">Check the dashboard and record page</h3>',
    '<ol>',
    '  <li>Open <code>/aiux/&lt;your-basename&gt;/home</code> and confirm all four sections render:',
    '    <ul>',
    '      <li><span class="step-mark">a.)</span> Animated summary count tiles.</li>',
    '      <li><span class="step-mark">b.)</span> Three radial priority gauges (P1, P2, P3+).</li>',
    '      <li><span class="step-mark">c.)</span> Horizontal state bar chart with a <strong>Show data table</strong> toggle.</li>',
    '      <li><span class="step-mark">d.)</span> 14-day assigned vs. closed trend chart.</li>',
    '    </ul>',
    '    <figure class="shot"><img data-shot="sc_08_flight_deck_home" alt="Flight Deck home dashboard with count tiles (a), priority gauges (b), state bar chart (c), and 14-day trend (d)"/><figcaption>Flight Deck /home: count tiles (a), priority gauges (b), state bars (c), and 14-day trend (d).</figcaption></figure>',
    '  </li>',
    '  <li>Click an incident from <code>/list/incident</code> and check:',
    '    <ul>',
    '      <li><span class="step-mark">a.)</span> <strong>Back to incidents</strong> returns to the list.</li>',
    '      <li><span class="step-mark">b.)</span> The record form tabs and fields load cleanly.</li>',
    '      <li><span class="step-mark">c.)</span> The <strong>Activities</strong> stream appears below the form.</li>',
    '    </ul>',
    '    <figure class="shot"><img data-shot="sc_09_flight_deck_record" alt="Flight Deck record page showing Back to incidents (a), record form (b), and Activities stream (c)"/><figcaption>Record page: Back link (a), form (b), and Activities stream (c).</figcaption></figure>',
    '  </li>',
    '</ol>',
    '<h3 id="e3-pass">Done when</h3>',
    '<ul>',
    '  <li>All four visuals animate on load and link to filtered lists.</li>',
    '  <li>Clicking a row in <code>/list/incident</code> opens the native Lux record page with no app errors in the console (you can ignore platform <code>aiux-devtools-bootstrap</code> warnings).</li>',
    '</ul>',
]

shared_e4_body = [
    '<h2 id="exercise-4">Exercise 4: Add Otto (Now Assist) to your app</h2>',
    '<h3 id="e4-goal">Goal</h3>',
    '<p>Connect <strong>Otto (Now Assist)</strong> so users can ask questions right inside your Flight Deck app.</p>',
    '<h3 id="e4-inspect">Look at existing AIUX chat channels</h3>',
    '<ol>',
    '  <li>Open <code>sys_now_assist_deployment_channel_list.do?sysparm_query=document_table=sys_aix_experience</code>.</li>',
    '  <li>Notice how existing apps are wired: <span class="step-mark">a.)</span> filtered on <code>Document Table = sys_aix_experience</code>, <span class="step-mark">b.)</span> <code>Experience = AI native chat</code>, and <span class="step-mark">c.)</span> linked to a <strong>Now Assist Deployment</strong>. Your app will declare its own channel row in Fluent.</li>',
    '    <figure class="shot"><img data-shot="sc_10_deployment_channels" alt="Now Assist Deployment Channels table showing filter (a), Document Table and Experience columns (b), and Now Assist Deployment column (c)"/><figcaption>Example AIUX chat channels: filter (a), chat fields (b), and deployment target (c).</figcaption></figure>',
    '</ol>',
    '<h3 id="e4-prompt">The prompt</h3>',
    '<div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>Add Otto (Now Assist) chat to this flight deck app.',
    '',
    'App changes:',
    '- Add chatDeploymentChannelSysId to aiux.json',
    '- Pass ctx.chat?.enabled === true to features.chat on',
    '  navLayoutContext in application.js',
    '',
    'Platform binding (in Fluent, not a script):',
    'Query sys_now_assist_deployment_channel for active rows where',
    'document_table is sys_aix_experience and reuse an existing active',
    'now_assist_deployment sys_id (such as Employee Slate Assistant).',
    'Declare a Fluent Record in a *.now.ts file with:',
    '- document_table: sys_aix_experience',
    '- document_id: this app\'s sys_aix_experience sys_id from',
    '  src/fluent/generated/keys.ts',
    '- experience: ai_native_chat',
    '- active: true',
    '',
    'Build once to get the new channel record\'s sys_id from keys.ts, put',
    'that sys_id into aiux.json as chatDeploymentChannelSysId, then',
    'rebuild and install. Verify on /list/incident and a record page that',
    'the floating Otto chat bar appears and opens the Otto side panel.</code></pre></div>',
    '<h3 id="e4-pass">Done when</h3>',
    '<ul>',
    '  <li>The floating Otto chat bar appears on <code>/list/incident</code> and <code>/record/&lt;table&gt;/&lt;id&gt;</code> (Karuna hides the floating bar on <code>/home</code> by default, so always check a list or record page).</li>',
    '  <li>Clicking <strong>Open chat panel</strong> opens the Otto side panel.</li>',
    '</ul>',
]

shared_tail = [
    '<h2 id="if-you-get-stuck">If you get stuck</h2>',
    '<p>Two password-gated companion pages are available for facilitators and recovery (ask your lab host for the password):</p>',
    '<ul>',
    '  <li><a href="x_snc_itsm_flightd_lab_build.do">Catch-up prompts</a>: one from-scratch prompt per exercise to rebuild cleanly up to that stage.</li>',
    '  <li><a href="x_snc_itsm_flightd_lab_answers.do">Answer key</a>: expected answers and notes for facilitators.</li>',
    '</ul>',
    '<h2 id="clean-up">Step 8: Clean up</h2>',
    '<ol>',
    '  <li>Open <code>incident_list.do?sysparm_query=correlation_id=itsm_flight_deck_demo</code>.</li>',
    '  <li><span class="step-mark">a.)</span> Check <strong>Select All</strong> at the top-left, then open <span class="step-mark">b.)</span> <strong>Actions on selected rows...</strong> and click <strong>Delete</strong>.',
    '    <figure class="shot"><img data-shot="sc_11_cleanup_delete" alt="Filtered demo incidents with Select All checkbox (a) and Actions on selected rows dropdown (b)"/><figcaption>Select all demo rows (a) and choose Delete (b).</figcaption></figure>',
    '  </li>',
    '  <li>Deactivate any <code>sys_now_assist_deployment_channel</code> row you created in Exercise 4.</li>',
    '  <li>Uninstall <strong>your test app scope</strong> when done (leave <code>x_snc_itsm_flightd</code> installed on shared instances).</li>',
    '</ol>',
]

# --- FLAVOUR 1: BUILD AGENT (ON INSTANCE) ---
body_ba = [
    '<p>In this lab you will use <strong>Build Agent</strong> in ServiceNow Studio to build an <strong>ITSM Flight Deck</strong> app with <strong>Lux (AIUX)</strong>. You start from an empty app, stand up summary counts and lists, add interactive charts and a record view, and finish by enabling <strong>Otto (Now Assist)</strong> inside the app.</p>',
    '<p>Each exercise builds on the previous one. Copy the prompt, paste it into Build Agent, and check the result in your browser. Click any screenshot to zoom in.</p>',

    '<h2 id="lab-sections">Lab Sections and Objectives</h2>',
    '<div class="tablewrap"><table>',
    '  <thead><tr><th style="width:68px">Step</th><th style="width:110px">Who</th><th>Description</th></tr></thead>',
    '  <tbody>',
    '    <tr><td><a href="#setup-step">1</a></td><td><span class="who-badge">Student</span></td><td><strong>Install Flux Skills:</strong> Import and commit <code>flux-lux-skills-1.0.0.xml</code> so Build Agent knows how to build Lux apps.</td></tr>',
    '    <tr><td><a href="#before-you-start">2</a></td><td><span class="who-badge">Student</span></td><td><strong>Prerequisites:</strong> Check your instance setup and pick your own scope name.</td></tr>',
    '    <tr><td><a href="#seed-the-demo-data">3</a></td><td><span class="who-badge">Student</span></td><td><strong>Seed Demo Data:</strong> Download and import 19 sample incidents so your dashboard has live numbers.</td></tr>',
    '    <tr><td><a href="#exercise-1">4</a></td><td><span class="who-badge">Student</span></td><td><strong>Exercise 1 (Explore AIUX):</strong> Open ServiceNow Studio and ask Build Agent what AIUX provides out of the box.</td></tr>',
    '    <tr><td><a href="#exercise-2">5</a></td><td><span class="who-badge">Student</span></td><td><strong>Exercise 2 (First Lux App):</strong> Create a standalone app with summary counts, a state table, and list pages.</td></tr>',
    '    <tr><td><a href="#exercise-3">6</a></td><td><span class="who-badge">Student</span></td><td><strong>Exercise 3 (Charts and Record Page):</strong> Add animated charts and a record detail page.</td></tr>',
    '    <tr><td><a href="#exercise-4">7</a></td><td><span class="who-badge">Student</span></td><td><strong>Exercise 4 (Add Otto):</strong> Connect Now Assist so users can open Otto right inside your app.</td></tr>',
    '    <tr><td><a href="#clean-up">8</a></td><td><span class="who-badge">Student</span></td><td><strong>Clean Up:</strong> Remove the demo incidents and your test app when finished.</td></tr>',
    '  </tbody>',
    '</table></div>',

    '<h2 id="setup-step">Step 1: Install the Flux skills</h2>',
    '<p>Install the <strong>Flux</strong> skills update set first. It gives Build Agent the Lux patterns it needs so your app builds and renders cleanly.</p>',
    '<ol>',
    '  <li>Download the update set below (or grab it from <a href="https://github.com/leojacinto/flux" target="_blank" rel="noopener noreferrer">github.com/leojacinto/flux</a>):',
    '    <p style="margin:10px 0 8px"><button type="button" class="dl" id="dlFlux">Download flux-lux-skills-1.0.0.xml</button></p>',
    '    <p class="hint" id="dlFluxHint">Downloaded from GitHub (~210 KB).</p>',
    '  </li>',
    '  <li>Navigate to <strong>All</strong> &gt; <span class="step-mark">a.)</span> type <strong>Retrieved Update Sets</strong> &gt; <span class="step-mark">b.)</span> click <strong>System Update Sets &gt; Retrieved Update Sets</strong>.',
    '    <figure class="shot shot-sm"><img data-shot="sc_01_nav_update_sets" alt="All menu filtered for Retrieved Update Sets with callouts a and b"/><figcaption>All menu: type Retrieved Update Sets (a) and click Retrieved Update Sets (b).</figcaption></figure>',
    '  </li>',
    '  <li>Scroll to the bottom under <strong>Related Links</strong> and click <span class="step-mark">a.)</span> <strong>Import Update Set from XML</strong>.',
    '    <figure class="shot"><img data-shot="sc_02_import_update_set" alt="Retrieved Update Sets list showing Import Update Set from XML link with callout a"/><figcaption>Click Import Update Set from XML (a).</figcaption></figure>',
    '  </li>',
    '  <li>Select <code>flux-lux-skills-1.0.0.xml</code> and click <strong>Upload</strong>.</li>',
    '  <li>Open the imported update set, click <strong>Preview Update Set</strong>, then click <strong>Commit Update Set</strong>.</li>',
    '</ol>',

    '<h2 id="before-you-start">Step 2: Prerequisites</h2>',
    '<div class="tablewrap"><table>',
    '  <thead><tr><th>What you need</th><th>Why</th></tr></thead>',
    '  <tbody>',
    '    <tr><td>An instance with AIUX (Lux) enabled</td><td>Exercises 2 and 3 build a Lux app</td></tr>',
    '    <tr><td>ServiceNow Studio with Build Agent</td><td>All exercises are prompt-driven</td></tr>',
    '    <tr><td>An admin user with access to <code>incident</code>, <code>change_request</code>, and <code>problem</code></td><td>The dashboard shows items assigned to you</td></tr>',
    '    <tr><td>Now Assist installed (<code>sn_ia_now_assist</code>, <code>sn_ia</code>, <code>sn_aia</code>)</td><td>Needed for Exercise 4</td></tr>',
    '  </tbody>',
    '</table></div>',
    '<div class="warn"><p><strong>Use your own scope name.</strong> This guide lives in <code>x_snc_itsm_flightd</code> (URL path <code>itsm-flight-deck</code>). When you create your app in Exercise 2, pick a new scope and URL path with your initials (for example <code>x_snc_fd_lf</code> and <code>itsm-flight-deck-lf</code>) so you do not overwrite this guide.</p></div>',
] + shared_seed + [
    '<h2 id="exercise-1">Exercise 1: See what AIUX provides out of the box</h2>',
    '<h3 id="e1-goal">Goal</h3>',
    '<p>Ask Build Agent to inspect your instance and confirm what AIUX gives you as building blocks before you build your own app.</p>',
    '<h3 id="e1-open">Open ServiceNow Studio and Build Agent</h3>',
    '<ol>',
    '  <li>Navigate to <strong>All</strong> &gt; <span class="step-mark">a.)</span> type <strong>ServiceNow Studio</strong> &gt; <span class="step-mark">b.)</span> click <strong>ServiceNow Studio</strong>.',
    '    <figure class="shot shot-sm"><img data-shot="sc_05_nav_studio" alt="All menu filtered for ServiceNow Studio with callouts a and b"/><figcaption>Open ServiceNow Studio from the All menu (a, b).</figcaption></figure>',
    '  </li>',
    '  <li>In ServiceNow Studio, <span class="step-mark">a.)</span> click the <strong>Build Agent</strong> icon on the left, <span class="step-mark">b.)</span> click <strong>+ New conversation</strong>, and <span class="step-mark">c.)</span> paste the prompt below.',
    '    <figure class="shot"><img data-shot="sc_06_studio_build_agent" alt="ServiceNow Studio with Build Agent icon (a), New conversation (b), and prompt box (c)"/><figcaption>Open Build Agent (a), start a new conversation (b), and paste the prompt (c).</figcaption></figure>',
    '  </li>',
    '</ol>',
    '<h3 id="e1-prompt">The prompt</h3>',
    '<div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>What out-of-box ITSM dashboard or experience does AIUX (Lux) ship',
    'that I could use or extend for a "my open work" view? Check the',
    'instance rather than answering from memory. Ignore custom x_snc_*',
    'lab/demo apps and check only out-of-box ServiceNow (sn_* / global)',
    'experiences.</code></pre></div>',
    '<h3 id="e1-pass">What to look for</h3>',
    '<ul>',
    '  <li>Build Agent checks <code>sys_aix_experience</code> on your instance and confirms there is no out-of-box ITSM dashboard.</li>',
    '  <li>Instead, AIUX gives you reusable building blocks: connected lists (<code>aiux-list-connected</code>), record pages (<code>aiux-record-provider</code>), and shared components.</li>',
    '</ul>',

    '<h2 id="exercise-2">Exercise 2: Build your first Lux app (counts and lists)</h2>',
    '<h3 id="e2-goal">Goal</h3>',
    '<p>Stand up a working standalone Lux app with a home page of summary counts, a state table, and list views for incidents, changes, and problems.</p>',
    '<h3 id="e2-scaffold">Start a new standalone app</h3>',
    '<ol>',
    '  <li>Create a <strong>new standalone AIUX app</strong> in your own scope (for example <code>x_snc_fd_&lt;initials&gt;</code>) and URL path (<code>itsm-flight-deck-&lt;initials&gt;</code>). If creating from the CLI, run:',
    '    <div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>npx @servicenow/sdk@latest init --template javascript.aiux</code></pre></div>',
    '  </li>',
    '  <li>Open your new app in ServiceNow Studio, start a Build Agent conversation in that scope, and paste the prompt below.</li>',
    '</ol>',
    '<h3 id="e2-prompt">The prompt</h3>',
] + shared_e2_prompt + shared_e2_verify + [
    '<h2 id="exercise-3">Exercise 3: Add animated charts and a record page</h2>',
    '<h3 id="e3-goal">Goal</h3>',
    '<p>Upgrade the home page with animated D3 charts that link into filtered lists, and add a native Lux record view so clicking an incident stays inside your app.</p>',
    '<h3 id="e3-prompt">The prompt</h3>',
    '<p>Stay in the same scope from Exercise 2 and paste this prompt to add the charts and record route:</p>',
] + shared_e3_prompt + shared_e3_verify + shared_e4_body + shared_tail

# --- FLAVOUR 2: VS CODE + LUX LAB (LOCAL) ---
body_luxlab = [
    '<p>In this flavour you build the exact same <strong>ITSM Flight Deck</strong> app locally on your computer using <strong>VS Code</strong>, the <strong>ServiceNow Lux Lab</strong> extension, and a local AI coding assistant (such as <strong>Claude Code</strong>). Inspired by <a href="https://www.servicenow.com/community/servicenow-otto-for-creator/servicenow-lux-made-simple-build-your-first-app-in-5-steps-setup/ta-p/3618638" target="_blank" rel="noopener noreferrer">ServiceNow Lux Made Simple: Build Your First App in 5 Steps</a> by SylvainHauserN2.</p>',
    '<div class="note"><p><strong>No Flux skills update set needed here.</strong> Because Lux Lab scaffolds the project locally with <code>@servicenow/aiux</code> and the ServiceNow agent skills right in your folder, your local coding assistant reads them directly.</p></div>',

    '<h2 id="lab-sections">Lab Sections and Objectives</h2>',
    '<div class="tablewrap"><table>',
    '  <thead><tr><th style="width:68px">Step</th><th style="width:110px">Who</th><th>Description</th></tr></thead>',
    '  <tbody>',
    '    <tr><td><a href="#setup-step">1</a></td><td><span class="who-badge">Student</span></td><td><strong>Install VS Code and Lux Lab:</strong> Download VS Code, install the Lux Lab extension (and Claude Code), and connect to your instance via OAuth.</td></tr>',
    '    <tr><td><a href="#before-you-start">2</a></td><td><span class="who-badge">Student</span></td><td><strong>Prerequisites:</strong> Confirm Node.js, package manager, and choose your own scope name.</td></tr>',
    '    <tr><td><a href="#seed-the-demo-data">3</a></td><td><span class="who-badge">Student</span></td><td><strong>Seed Demo Data:</strong> Download and import 19 sample incidents so your dashboard has live numbers.</td></tr>',
    '    <tr><td><a href="#exercise-1">4</a></td><td><span class="who-badge">Student</span></td><td><strong>Exercise 1 (Explore AIUX):</strong> Browse live Experiences in Lux Lab\'s Instance Explorer and confirm what AIUX ships out of the box.</td></tr>',
    '    <tr><td><a href="#exercise-2">5</a></td><td><span class="who-badge">Student</span></td><td><strong>Exercise 2 (First Lux App):</strong> Scaffold a new standalone project in Lux Lab, prompt Claude Code, preview locally, and deploy from Script Runner.</td></tr>',
    '    <tr><td><a href="#exercise-3">6</a></td><td><span class="who-badge">Student</span></td><td><strong>Exercise 3 (Charts and Record Page):</strong> Add animated charts and a record detail page, then redeploy via Script Runner.</td></tr>',
    '    <tr><td><a href="#exercise-4">7</a></td><td><span class="who-badge">Student</span></td><td><strong>Exercise 4 (Add Otto):</strong> Connect Now Assist in Fluent and deploy so users can open Otto right inside your app.</td></tr>',
    '    <tr><td><a href="#clean-up">8</a></td><td><span class="who-badge">Student</span></td><td><strong>Clean Up:</strong> Remove the demo incidents and your test app when finished.</td></tr>',
    '  </tbody>',
    '</table></div>',

    '<h2 id="setup-step">Step 1: Install VS Code, Lux Lab, and connect</h2>',
    '<h3 id="vs-install">Download VS Code and install the extensions</h3>',
    '<ol>',
    '  <li>Download and install <strong>Visual Studio Code</strong> from <a href="https://code.visualstudio.com/download" target="_blank" rel="noopener noreferrer">code.visualstudio.com/download</a> (macOS or Windows). If you prefer the standalone desktop app instead of VS Code, see <a href="https://www.servicenow.com/docs/r/application-development/installing-lux-lab.html" target="_blank" rel="noopener noreferrer">Installing Lux Lab</a>.</li>',
    '  <li>Install <strong>Node.js 24+</strong> from <a href="https://nodejs.org/" target="_blank" rel="noopener noreferrer">nodejs.org</a> (and <code>pnpm</code> if you prefer it: <code>npm install -g pnpm</code>).</li>',
    '  <li>Open VS Code, click <span class="step-mark">a.)</span> <strong>Extensions</strong> in the left activity bar, search for <span class="step-mark">b.)</span> <code>ServiceNow.now-vscode-extension-ainpx-lab</code> (or open it on the <a href="https://marketplace.visualstudio.com/items?itemName=ServiceNow.now-vscode-extension-ainpx-lab" target="_blank" rel="noopener noreferrer">Visual Studio Marketplace</a>), and click <strong>Install</strong> on <span class="step-mark">c.)</span> <strong>ServiceNow Lux Lab for VS Code</strong>.',
    '    <figure class="shot"><img data-shot="sc_vs_01_extensions" alt="VS Code Extensions view showing Extensions icon (a), search input (b), and ServiceNow Lux Lab for VS Code (c)"/><figcaption>Open Extensions (a), search ServiceNow.now-vscode-extension-ainpx-lab (b), and install Lux Lab (c).</figcaption></figure>',
    '  </li>',
    '  <li>In the same Extensions view, install your preferred AI coding assistant extension, such as <strong>Claude Code</strong> (<code>anthropic.claude-code</code>), and sign in to it.</li>',
    '</ol>',

    '<h3 id="vs-connect">Connect Lux Lab to your ServiceNow instance</h3>',
    '<ol>',
    '  <li>Click the <span class="step-mark">a.)</span> <strong>Lux Lab</strong> icon in the left activity bar, then click <span class="step-mark">b.)</span> <strong>Connect to ServiceNow</strong> and choose <strong>Add New Instance</strong>.</li>',
    '  <li>Enter <span class="step-mark">c.)</span> your instance URL (for example <code>https://your-instance.service-now.com</code>) and press <strong>Enter</strong>.',
    '    <figure class="shot"><img data-shot="sc_vs_02_connect_url" alt="VS Code Lux Lab panel showing Lux Lab icon (a), Connect to ServiceNow button (b), and instance URL input (c)"/><figcaption>Open Lux Lab (a), click Connect to ServiceNow (b), and enter your instance URL (c).</figcaption></figure>',
    '  </li>',
    '  <li>Select <strong>OAuth</strong> when asked how to authenticate, enter a short alias (for example <code>perelandra-ll</code>), and press <strong>Enter</strong>.</li>',
    '  <li>Your browser opens the ServiceNow OAuth approval screen. Click <span class="step-mark">a.)</span> <strong>Allow</strong>.',
    '    <figure class="shot shot-md"><img data-shot="sc_vs_03_oauth_allow" alt="ServiceNow OAuth consent page highlighting the Allow button (a)"/><figcaption>Click Allow (a) to authorize Lux Lab via OAuth.</figcaption></figure>',
    '  </li>',
    '  <li>Back in VS Code, confirm <span class="step-mark">a.)</span> <strong>Instance Explorer</strong> lists <code>Experiences</code>, <code>Pages</code>, and <code>Widgets</code>, <span class="step-mark">b.)</span> <strong>+ New project</strong> is ready, and <span class="step-mark">c.)</span> your instance alias appears in the bottom status bar.',
    '    <figure class="shot"><img data-shot="sc_vs_04_luxlab_home" alt="Connected Lux Lab workspace showing Instance Explorer (a), New project (b), and connected alias in status bar (c)"/><figcaption>Connected state: Instance Explorer (a), + New project (b), and active instance in status bar (c).</figcaption></figure>',
    '  </li>',
    '</ol>',
    '<div class="note"><p><strong>Prefer Basic authentication?</strong> You can use <strong>Basic</strong> instead of OAuth if that is your preference. At the authentication prompt, select <strong>Basic</strong>, enter a short alias, then enter your ServiceNow username (for example <code>admin</code>) and password. Lux Lab stores the credentials encrypted locally and connects right away.</p></div>',

    '<h2 id="before-you-start">Step 2: Prerequisites</h2>',
    '<div class="tablewrap"><table>',
    '  <thead><tr><th>What you need</th><th>Why</th></tr></thead>',
    '  <tbody>',
    '    <tr><td>VS Code + Lux Lab extension connected via OAuth</td><td>Scaffolds, previews, and deploys your Lux app</td></tr>',
    '    <tr><td>Node.js 24+ and a local AI assistant (Claude Code)</td><td>Builds locally and runs the exercise prompts</td></tr>',
    '    <tr><td>An admin user with access to <code>incident</code>, <code>change_request</code>, and <code>problem</code></td><td>The dashboard shows items assigned to you</td></tr>',
    '    <tr><td>Now Assist installed (<code>sn_ia_now_assist</code>, <code>sn_ia</code>, <code>sn_aia</code>)</td><td>Needed for Exercise 4</td></tr>',
    '  </tbody>',
    '</table></div>',
    '<div class="warn"><p><strong>Use your own scope name.</strong> This guide lives in <code>x_snc_itsm_flightd</code> (URL path <code>itsm-flight-deck</code>). When you create your project in Exercise 2, pick a new scope and URL path with your initials (for example <code>x_snc_fd_lf</code> and <code>itsm-flight-deck-lf</code>) so you do not overwrite this guide.</p></div>',
] + shared_seed + [
    '<h2 id="exercise-1">Exercise 1: See what AIUX provides out of the box</h2>',
    '<h3 id="e1-goal">Goal</h3>',
    '<p>Inspect your connected instance and confirm what AIUX provides as building blocks before scaffolding your app.</p>',
    '<h3 id="e1-open">Check Instance Explorer or ask Claude Code</h3>',
    '<ol>',
    '  <li>In the <strong>Lux Lab</strong> sidebar, expand <strong>Instance Explorer &gt; Experiences (sys_aix_experience)</strong> to see every Lux experience currently installed on your instance.</li>',
    '  <li>Open <span class="step-mark">a.)</span> <strong>Claude Code</strong> in the left activity bar and click <span class="step-mark">b.)</span> <strong>+ New session</strong>, then paste the prompt below.',
    '    <figure class="shot"><img data-shot="sc_vs_05_claude_code" alt="VS Code showing Claude Code icon (a) and New session button (b)"/><figcaption>Open Claude Code (a) and start a new session (b).</figcaption></figure>',
    '  </li>',
    '</ol>',
    '<h3 id="e1-prompt">The prompt</h3>',
    '<div class="pre-wrap"><button type="button" class="copy-btn">Copy</button><pre><code>What out-of-box ITSM dashboard or experience does AIUX (Lux) ship',
    'that I could use or extend for a "my open work" view? Check the',
    'connected instance rather than answering from memory. Ignore custom',
    'x_snc_* lab/demo apps and check only out-of-box ServiceNow',
    '(sn_* / global) experiences.</code></pre></div>',
    '<h3 id="e1-pass">What to look for</h3>',
    '<ul>',
    '  <li>There is no out-of-box ITSM dashboard in <code>sys_aix_experience</code>.</li>',
    '  <li>Instead, AIUX provides reusable building blocks: connected lists (<code>aiux-list-connected</code>), record pages (<code>aiux-record-provider</code>), and shared components.</li>',
    '</ul>',

    '<h2 id="exercise-2">Exercise 2: Build your first Lux app (counts and lists)</h2>',
    '<h3 id="e2-goal">Goal</h3>',
    '<p>Scaffold a new standalone Lux project in Lux Lab, build summary counts and list pages with your local assistant, preview locally, and deploy to your instance.</p>',
    '<h3 id="e2-scaffold">Create a new standalone project in Lux Lab</h3>',
    '<ol>',
    '  <li>In the <strong>Lux Lab</strong> welcome tab (or <strong>Script Runner</strong>), click <strong>+ New project</strong> (or <strong>Create Lux Lab Project</strong>).</li>',
    '  <li>Select your connected instance, choose a new local folder, pick <strong>Standalone application</strong>, and enter a unique name and scope with your initials (for example <code>x_snc_fd_&lt;initials&gt;</code> and basename <code>itsm-flight-deck-&lt;initials&gt;</code>).</li>',
    '  <li>Open the new project folder in VS Code, open <strong>Claude Code</strong> (<strong>+ New session</strong>), and paste the prompt below.</li>',
    '</ol>',
    '<h3 id="e2-prompt">The prompt</h3>',
] + shared_e2_prompt + [
    '<h3 id="e2-deploy">Preview and deploy from Lux Lab Script Runner</h3>',
    '<ol>',
    '  <li>Switch back to the <strong>Lux Lab</strong> sidebar. Under <span class="step-mark">a.)</span> <strong>Script Runner</strong>, click <strong>Dev</strong> to preview locally, or click <strong>Build</strong> followed by <strong>Deploy</strong> to install on your ServiceNow instance.</li>',
    '  <li>Use <span class="step-mark">b.)</span> <strong>Quick Preview</strong> to jump straight to <code>home</code>, <code>list/[table]</code>, or <code>record/[table]/[id]</code>.',
    '    <figure class="shot"><img data-shot="sc_vs_06_script_runner" alt="Lux Lab sidebar showing Script Runner Dev/Build/Deploy (a) and Quick Preview pages (b)"/><figcaption>Run Dev, Build, and Deploy from Script Runner (a) and inspect pages in Quick Preview (b).</figcaption></figure>',
    '  </li>',
    '</ol>',
] + shared_e2_verify + [
    '<h2 id="exercise-3">Exercise 3: Add animated charts and a record page</h2>',
    '<h3 id="e3-goal">Goal</h3>',
    '<p>Upgrade the home page with animated D3 charts that link into filtered lists, and add a native Lux record view so clicking an incident stays inside your app.</p>',
    '<h3 id="e3-prompt">The prompt</h3>',
    '<p>In your Claude Code session inside the same project folder, paste this prompt, then run <strong>Build</strong> and <strong>Deploy</strong> from <strong>Script Runner</strong>:</p>',
] + shared_e3_prompt + shared_e3_verify + shared_e4_body + shared_tail

nav_ba = [
    {"id": "lab-sections", "text": "Lab Sections & Objectives", "icon": "list", "kids": []},
    {"id": "setup-step", "text": "1. Install Flux skills", "icon": "spark", "kids": []},
    {"id": "before-you-start", "text": "2. Prerequisites", "icon": "list", "kids": []},
    {"id": "seed-the-demo-data", "text": "3. Seed demo data", "icon": "data", "kids": [
        {"id": "seed-import", "text": "Import sample incidents"},
        {"id": "seed-verify", "text": "Verify imported rows"},
    ]},
    {"id": "exercise-1", "text": "4. Exercise 1: Explore AIUX", "icon": "spark", "kids": [
        {"id": "e1-goal", "text": "Goal"},
        {"id": "e1-open", "text": "Open Studio & Build Agent"},
        {"id": "e1-prompt", "text": "The prompt"},
        {"id": "e1-pass", "text": "What to look for"},
    ]},
    {"id": "exercise-2", "text": "5. Exercise 2: First Lux app", "icon": "list", "kids": [
        {"id": "e2-goal", "text": "Goal"},
        {"id": "e2-scaffold", "text": "Start a standalone app"},
        {"id": "e2-prompt", "text": "The prompt"},
        {"id": "e2-verify", "text": "Check your list route"},
        {"id": "e2-pass", "text": "Done when"},
    ]},
    {"id": "exercise-3", "text": "6. Exercise 3: Charts & record", "icon": "data", "kids": [
        {"id": "e3-goal", "text": "Goal"},
        {"id": "e3-prompt", "text": "The prompt"},
        {"id": "e3-verify", "text": "Check dashboard & record"},
        {"id": "e3-pass", "text": "Done when"},
    ]},
    {"id": "exercise-4", "text": "7. Exercise 4: Add Otto", "icon": "chat", "kids": [
        {"id": "e4-goal", "text": "Goal"},
        {"id": "e4-inspect", "text": "Existing chat channels"},
        {"id": "e4-prompt", "text": "The prompt"},
        {"id": "e4-pass", "text": "Done when"},
    ]},
    {"id": "if-you-get-stuck", "text": "If you get stuck", "icon": "link", "kids": []},
    {"id": "clean-up", "text": "8. Clean up", "icon": "list", "kids": []},
]

nav_luxlab = [
    {"id": "lab-sections", "text": "Lab Sections & Objectives", "icon": "list", "kids": []},
    {"id": "setup-step", "text": "1. VS Code & Lux Lab setup", "icon": "spark", "kids": [
        {"id": "vs-install", "text": "Download & install"},
        {"id": "vs-connect", "text": "Connect via OAuth"},
    ]},
    {"id": "before-you-start", "text": "2. Prerequisites", "icon": "list", "kids": []},
    {"id": "seed-the-demo-data", "text": "3. Seed demo data", "icon": "data", "kids": [
        {"id": "seed-import", "text": "Import sample incidents"},
        {"id": "seed-verify", "text": "Verify imported rows"},
    ]},
    {"id": "exercise-1", "text": "4. Exercise 1: Explore AIUX", "icon": "spark", "kids": [
        {"id": "e1-goal", "text": "Goal"},
        {"id": "e1-open", "text": "Instance Explorer & Claude"},
        {"id": "e1-prompt", "text": "The prompt"},
        {"id": "e1-pass", "text": "What to look for"},
    ]},
    {"id": "exercise-2", "text": "5. Exercise 2: First Lux app", "icon": "list", "kids": [
        {"id": "e2-goal", "text": "Goal"},
        {"id": "e2-scaffold", "text": "Create project in Lux Lab"},
        {"id": "e2-prompt", "text": "The prompt"},
        {"id": "e2-deploy", "text": "Preview & deploy"},
        {"id": "e2-verify", "text": "Check your list route"},
        {"id": "e2-pass", "text": "Done when"},
    ]},
    {"id": "exercise-3", "text": "6. Exercise 3: Charts & record", "icon": "data", "kids": [
        {"id": "e3-goal", "text": "Goal"},
        {"id": "e3-prompt", "text": "The prompt"},
        {"id": "e3-verify", "text": "Check dashboard & record"},
        {"id": "e3-pass", "text": "Done when"},
    ]},
    {"id": "exercise-4", "text": "7. Exercise 4: Add Otto", "icon": "chat", "kids": [
        {"id": "e4-goal", "text": "Goal"},
        {"id": "e4-inspect", "text": "Existing chat channels"},
        {"id": "e4-prompt", "text": "The prompt"},
        {"id": "e4-pass", "text": "Done when"},
    ]},
    {"id": "if-you-get-stuck", "text": "If you get stuck", "icon": "link", "kids": []},
    {"id": "clean-up", "text": "8. Clean up", "icon": "list", "kids": []},
]

shots_js = json.dumps(shots_map)
bodies_js = json.dumps({"ba": "\n".join(body_ba), "luxlab": "\n".join(body_luxlab)})
navs_js = json.dumps({"ba": nav_ba, "luxlab": nav_luxlab})

# Update tail scripts so dlXml and dlFlux bind cleanly via event delegation (works across flavour switches!)
tail_scripts = re.sub(
    r"var btn = document\.getElementById\('dlXml'\);\s*var hint = document\.getElementById\('dlHint'\);\s*if \(!btn\) return;\s*btn\.addEventListener\('click', function \(\) \{",
    "document.addEventListener('click', function (ev) {\n    var btn = ev.target && ev.target.closest ? ev.target.closest('#dlXml') : null;\n    if (!btn) return;\n    var hint = document.getElementById('dlHint');",
    tail_scripts,
)
tail_scripts = re.sub(
    r"var btn = document\.getElementById\('dlFlux'\);\s*var hint = document\.getElementById\('dlFluxHint'\);\s*if \(!btn\) return;\s*var label = btn\.textContent;\s*function say\(msg\) \{\s*if \(hint\) hint\.textContent = msg;\s*\}\s*function reset\(\) \{\s*btn\.disabled = false;\s*btn\.textContent = label;\s*\}",
    "var curBtn = null;\n  var label = 'Download flux-lux-skills-1.0.0.xml';\n  function say(msg) {\n    var h = document.getElementById('dlFluxHint');\n    if (h) h.textContent = msg;\n  }\n  function reset() {\n    if (curBtn) { curBtn.disabled = false; curBtn.textContent = label; }\n  }",
    tail_scripts,
)
tail_scripts = re.sub(
    r"btn\.addEventListener\('click', function \(\) \{\s*btn\.disabled = true;\s*btn\.textContent = 'Downloading\.\.\.';",
    "document.addEventListener('click', function (ev) {\n    var b = ev.target && ev.target.closest ? ev.target.closest('#dlFlux') : null;\n    if (!b) return;\n    curBtn = b;\n    label = b.textContent;\n    b.disabled = true;\n    b.textContent = 'Downloading...';",
    tail_scripts,
)

new_html = f"""{head_css}{extra_css}</style>
</head>
<body>
<div class="lab" id="lab">
  <header class="lab-top">
    <button class="lab-menu" type="button" aria-label="Menu" aria-expanded="false" id="menuBtn">&#9776;</button>
    <span class="lab-brand">ITSM Flight Deck Lab</span>
  </header>
  <nav class="lab-side" id="side" aria-label="Lab contents"></nav>
  <main id="top">
    <div class="lab-wrap" id="wrap">
      <div class="lab-banner" id="labBanner"></div>
      <span class="lab-pill">AIUX lab</span>
      <h1 class="lab-title" id="labTitle">ITSM Flight Deck: build an AIUX app</h1>
      <p class="lab-sub-title">Hands-on workshop: build a Lux (AIUX) ITSM dashboard from an empty app, add lists, animated charts, and a record view, then connect Otto (Now Assist).</p>
      <section class="lab-approach" aria-labelledby="lab-approach-title">
        <h3 id="lab-approach-title" class="lab-approach-title">Choose your approach</h3>
        <div class="lab-approach-options" role="radiogroup" aria-labelledby="lab-approach-title">
          <button type="button" role="radio" aria-checked="true" class="lab-approach-option is-selected" data-approach="ba">
            <span class="lab-approach-label">Build Agent (on instance)</span>
            <span class="lab-approach-blurb">Prompt ServiceNow Build Agent inside ServiceNow Studio using the Flux skills update set.</span>
          </button>
          <button type="button" role="radio" aria-checked="false" class="lab-approach-option" data-approach="luxlab">
            <span class="lab-approach-label">VS Code + Lux Lab (local)</span>
            <span class="lab-approach-blurb">Use VS Code with the ServiceNow Lux Lab extension and a local AI coding assistant (no Flux update set needed).</span>
          </button>
        </div>
        <p class="lab-approach-hint">The steps, screenshots, and sidebar below follow your choice and are remembered in this browser.</p>
      </section>
      <div class="lab-body" id="labBody"></div>
      <footer class="lab-foot" id="labFoot"></footer>
    </div>
  </main>
</div>

<script>
// Embedded public screenshots (WebP data URIs) so unauthenticated visitors see every image without login.
var SHOTS = {shots_js};
var BODIES = {bodies_js};
var NAVS = {navs_js};

var FOOT = [
  '<p>ITSM Flight Deck lab. Not an official ServiceNow guide.</p>',
  '<p>Prepared by <a href="https://www.linkedin.com/in/leojmfrancia/" target="_blank" rel="noopener noreferrer">Leo Francia</a>, not an official ServiceNow guide.</p>'
].join('\\n');

document.getElementById('labFoot').innerHTML = FOOT;

(function () {{
  var ICONS = {{
    home: '<path fill="currentColor" d="M10 1.9 2 8v10h6v-6h4v6h6V8z"/>',
    data: '<path fill="currentColor" d="M3 3h2v14H3zM7.5 8h2v9h-2zM12 5h2v12h-2zM16.5 10h2v7h-2z"/>',
    list: '<path fill="currentColor" d="M3 5h14v2H3zM3 9h14v2H3zM3 13h14v2H3z"/>',
    spark: '<path fill="currentColor" d="M10 1l2 5 5 2-5 2-2 5-2-5-5-2 5-2z"/>',
    chat: '<path fill="currentColor" d="M3 4h14v9H8l-5 4z"/>',
    link: '<path fill="currentColor" d="M8 11a3 3 0 0 1 0-4l2-2a3 3 0 0 1 4 4l-1 1-1-1 1-1a1.5 1.5 0 0 0-2-2l-2 2a1.5 1.5 0 0 0 0 2zm4-2a3 3 0 0 1 0 4l-2 2a3 3 0 0 1-4-4l1-1 1 1-1 1a1.5 1.5 0 0 0 2 2l2-2a1.5 1.5 0 0 0 0-2z"/>'
  }};

  var lab = document.getElementById('lab');
  var side = document.getElementById('side');
  var bodyEl = document.getElementById('labBody');
  var menuBtn = document.getElementById('menuBtn');
  var approachBtns = [].slice.call(document.querySelectorAll('.lab-approach-option'));
  var open = {{}};
  var active = 'top';
  var heads = [];
  var currentApproach = 'ba';

  function initialApproach() {{
    try {{
      var m = /[?&]approach=(ba|luxlab)/i.exec(window.location.search || '');
      if (m) return m[1].toLowerCase();
      var saved = window.localStorage.getItem('flight_deck_approach');
      if (saved === 'ba' || saved === 'luxlab') return saved;
    }} catch (e) {{}}
    return 'ba';
  }}

  function svg(name) {{
    return '<svg class="nav-svg" width="20" height="20" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true" focusable="false">' +
      (ICONS[name] || ICONS.link) + '</svg>';
  }}

  function closeMenu() {{
    lab.classList.remove('navopen');
    menuBtn.setAttribute('aria-expanded', 'false');
  }}

  function renderNav() {{
    var NAV = NAVS[currentApproach] || NAVS.ba;
    var html = '<a class="lab-item' + (active === 'top' ? ' active' : '') + '" href="#top" data-top="1"' +
      (active === 'top' ? ' aria-current="true"' : '') + '><span class="ico">' + svg('home') +
      '</span><span class="lbl">Overview</span></a>';

    NAV.forEach(function (g) {{
      var kidActive = g.kids.some(function (k) {{ return k.id === active; }});
      var isActive = active === g.id || kidActive;
      if (!g.kids.length) {{
        html += '<a class="lab-item' + (isActive ? ' active' : '') + '" href="#' + g.id + '"' +
          (isActive ? ' aria-current="true"' : '') + '><span class="ico">' + svg(g.icon) +
          '</span><span class="lbl">' + g.text + '</span></a>';
        return;
      }}
      var isOpen = !!open[g.id];
      html += '<div class="lab-group">' +
        '<button type="button" class="lab-item' + (isActive ? ' active' : '') + '" data-group="' + g.id + '"' +
        ' aria-expanded="' + (isOpen ? 'true' : 'false') + '">' +
        '<span class="ico">' + svg(g.icon) + '</span>' +
        '<span class="lbl">' + g.text + '</span>' +
        '<span class="chev' + (isOpen ? ' open' : '') + '">&#8250;</span></button>';
      if (isOpen) {{
        html += '<div class="lab-subs">';
        g.kids.forEach(function (k) {{
          html += '<a class="lab-sub' + (active === k.id ? ' active' : '') + '" href="#' + k.id + '"' +
            (active === k.id ? ' aria-current="true"' : '') + '>' + k.text + '</a>';
        }});
        html += '</div>';
      }}
      html += '</div>';
    }});
    side.innerHTML = html;
  }}

  function applyApproach(next) {{
    currentApproach = next === 'luxlab' ? 'luxlab' : 'ba';
    try {{ window.localStorage.setItem('flight_deck_approach', currentApproach); }} catch (e) {{}}
    approachBtns.forEach(function (b) {{
      var sel = b.getAttribute('data-approach') === currentApproach;
      b.classList.toggle('is-selected', sel);
      b.setAttribute('aria-checked', sel ? 'true' : 'false');
    }});
    bodyEl.innerHTML = BODIES[currentApproach];
    var imgs = bodyEl.querySelectorAll('img[data-shot]');
    for (var i = 0; i < imgs.length; i++) {{
      var k = imgs[i].getAttribute('data-shot');
      if (SHOTS[k]) imgs[i].src = SHOTS[k];
    }}
    heads = [].slice.call(document.querySelectorAll('main h2, main h3'));
    open = {{}};
    active = 'top';
    renderNav();
    spy();
  }}

  approachBtns.forEach(function (b) {{
    b.addEventListener('click', function () {{
      applyApproach(b.getAttribute('data-approach'));
    }});
  }});

  bodyEl.addEventListener('click', function (e) {{
    var img = e.target.closest('figure.shot img');
    if (img && img.src) {{
      var ov = document.createElement('div');
      ov.className = 'lab-zoom';
      ov.setAttribute('role', 'dialog');
      ov.setAttribute('aria-label', 'Zoomed screenshot');
      var big = document.createElement('img');
      big.src = img.src;
      big.alt = img.alt || '';
      ov.appendChild(big);
      function closeZoom() {{
        if (ov.parentNode) ov.parentNode.removeChild(ov);
        document.removeEventListener('keydown', onKey);
      }}
      function onKey(ev) {{ if (ev.key === 'Escape') closeZoom(); }}
      ov.addEventListener('click', closeZoom);
      document.addEventListener('keydown', onKey);
      document.body.appendChild(ov);
      return;
    }}
    var btn = e.target.closest('button.copy-btn');
    if (btn) {{
      var code = btn.parentNode.querySelector('code');
      if (!code) return;
      var text = code.innerText || code.textContent || '';
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(text).then(function () {{
          btn.textContent = 'Copied!';
          setTimeout(function () {{ btn.textContent = 'Copy'; }}, 1500);
        }});
      }}
    }}
  }});

  side.addEventListener('click', function (e) {{
    var btn = e.target.closest('button[data-group]');
    if (btn) {{
      var id = btn.getAttribute('data-group');
      var wasOpen = !!open[id];
      open[id] = !wasOpen;
      renderNav();
      if (!wasOpen) {{
        var el = document.getElementById(id);
        if (el) el.scrollIntoView();
      }}
      return;
    }}
    if (e.target.closest('a')) closeMenu();
  }});

  menuBtn.addEventListener('click', function () {{
    var nowOpen = !lab.classList.contains('navopen');
    lab.classList.toggle('navopen', nowOpen);
    menuBtn.setAttribute('aria-expanded', nowOpen ? 'true' : 'false');
  }});

  function spy() {{
    var NAV = NAVS[currentApproach] || NAVS.ba;
    var y = window.scrollY + 120;
    var cur = 'top';
    heads.forEach(function (h) {{ if (h.offsetTop <= y) cur = h.id; }});
    if (cur === active) return;
    active = cur;
    for (var i = 0; i < NAV.length; i++) {{
      var g = NAV[i];
      if (g.id === cur || g.kids.some(function (k) {{ return k.id === cur; }})) {{
        if (!open[g.id]) open[g.id] = true;
      }}
    }}
    renderNav();
  }}

  applyApproach(initialApproach());
  window.addEventListener('scroll', spy, {{ passive: true }});
}})();
</script>
{tail_scripts}"""

with open(LAB_HTML, "w", encoding="utf-8") as f:
    f.write(new_html)

print(f"Wrote {LAB_HTML} ({len(new_html) // 1024} KB)")
