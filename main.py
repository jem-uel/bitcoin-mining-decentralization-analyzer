# Import Drafter components, routing and server startup.
from drafter import *
# Use dataclasses to group related values into records.
from dataclasses import dataclass
# Import the course testing helper to compare expected and actual results.
from bakery import assert_equal
# Use numeric validation, tolerant comparison and geometry for the chart.
from math import isfinite, isclose, sin, cos, radians
# Escape user-facing strings before inserting them into markup.
from html import escape

# Set the title displayed by the browser.
set_website_title("Bitcoin Mining Pools & Concentration")
# Record project authorship, sources and planning documents for Drafter.
set_site_information(
    # Identify the project developer.
    author="Jemuel Picol",
    # Describe the purpose of the website.
    description="Explore how bitcoin mining is distributed among mining pools and analyze mining concentration.",
    # Credit the supplied dataset and learning resources.
    sources="Mining pool snapshot supplied with the prior draft, attributed to mempool.space (7 days, Dec 3, 2026). Thanks to the Drafter docs and my study group.",
    # Name the earlier planning worksheets.
    planning=["CS1 Final Project 0 Pick a problem", "CS1 Final Project 1 Design"],
    # Provide the corresponding repository links.
    links=[
           "https://github.com/jem-uel/bitcoin-mining-decentralization-analyzer/blob/main/CS1%20Final%20Project%200_%20Pick%20a%20Problem.pdf",
           "https://github.com/jem-uel/bitcoin-mining-decentralization-analyzer/blob/main/CS1%20Final%20Project%201_%20Design.pdf"
           ]
)

# Hide Drafter debugging information from visitors.
hide_debug_information()
# Allow the dashboard to use the full available page width.
set_website_framed(False)
# The custom CSS below supplies the dark appearance.
# Disable page-wide fades where supported, without breaking older Drafter versions.
try:
    set_page_transition("none")
except NameError:
    pass

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------

# Label the fixed observation window.
DATA_PERIOD = "Past 7 days"
# Record the date attributed to the supplied snapshot.
DATA_RETRIEVED = "Dec 3, 2026"
# Link to the source mining dashboard.
SOURCE_URL = "https://mempool.space/mining"
# Link to the current seven-day mining API response.
DATA_URL = "https://mempool.space/api/v1/mining/pools/1w"
# Keep unattributed blocks distinct from identified pools.
UNKNOWN = "Unknown"
# Store the base URL for individual pool profiles.
POOL_PAGE_URL = "https://mempool.space/mining/pool/"
# Store the endpoint used to request the Bitcoin price.
PRICE_URL = "https://mempool.space/api/v1/prices"
# Use 100 squares so each represents roughly one percentage point.
MOSAIC_CELLS = 100
BITCOIN_LOGO = "data:image/webp;base64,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"  # Logo supplied in the project feedback.
# Use a neutral description for pools without a detailed profile.
DEFAULT_ABOUT = "A smaller or less-documented pool in this dataset. The mempool.space page linked below has more detail."

# Define block for the hover glossary.
TIP_BLOCK = "A block records a batch of Bitcoin transactions in the public ledger."
# Define mining pool for the hover glossary.
TIP_POOL = "A mining pool is a group of miners who combine their computing power and share the rewards."
# Explain the user-selected percentage benchmark.
TIP_THRESHOLD = "A percentage you choose as a benchmark for comparing the combined block share of the largest pools."
# Explain how new Bitcoin blocks are found.
TIP_MINING = "Mining is a race between computers to add the next block to Bitcoin's ledger."

# Store the custom CSS in a multiline Python string.
STYLE = """<style>
/* Define reusable theme colors. */
:root { color-scheme: dark; --bm-bg:#080b10; --bm-panel:#111720; --bm-line:#28313e; --bm-text:#e9edf5; --bm-muted:#a5b0c0; --bm-orange:#f7931a; }
/* Style the whole page and scrolling behavior. */
html, body { background:var(--bm-bg) !important; color:var(--bm-text) !important; font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif !important; font-size:14px !important; line-height:1.55; }
/* Set the page-wide background or spacing. */
body { margin:0; } h1,h2,h3 {color:var(--bm-text)!important; font-family:inherit!important; line-height:1.25; } h1 {font-size:24px!important; margin:0 0 8px;} h2 {font-size:18px!important;margin:0 0 12px;} h3 {font-size:15px!important;margin:0 0 8px;}
/* Set default paragraph and control styling. */
p {margin:7px 0;} a {color:var(--bm-orange)!important; text-decoration:none;} a:hover {text-decoration:underline;} button,input,select {font:inherit!important; box-sizing:border-box;}
/* Style controls and their hover feedback. */
button,input[type=submit] {background:#f7931a!important; color:#11151c!important; border:1px solid #f7931a!important; border-radius:7px!important; padding:8px 13px!important; font-weight:650!important; cursor:pointer; margin:4px 5px 4px 0;}
/* Style controls and their hover feedback. */
button:hover,input[type=submit]:hover {background:#ffad48!important;} input:not([type=submit]):not([type=button]),select {background:#090e16!important;color:#eef2fa!important;border:1px solid #394454!important;border-radius:6px!important;padding:9px 10px!important;max-width:100%;}
/* Give keyboard users a visible focus outline. */
:focus-visible {outline:2px solid #f7931a;outline-offset:3px;}
/* Style the site logo and brand. */
.bm-brand {display:inline-flex; align-items:center;gap:9px;font-size:16px;font-weight:750; white-space:nowrap;} .bm-logo {display:inline-grid;place-items:center;background:#f7931a;color:#fff;border-radius:50%;width:30px;height:30px;font-size:23px;font-weight:750;transform:rotate(-12deg);line-height:1;}
/* Arrange and style top navigation. */
.bm-navlinks {display:flex; flex-wrap:wrap; gap:16px;align-items:center;} .bm-navlinks a {font-size:13px;color:#dbe1eb!important;font-weight:600;} .bm-navlinks a:hover {color:#f7931a!important;}
/* Style the small uppercase section label. */
.bm-eyebrow {color:#f7931a;font-size:11px;text-transform:uppercase;letter-spacing:.12em;font-weight:700;margin-bottom:6px;}
/* Style secondary text and the introductory layout. */
.bm-meta,.bm-hint,.bm-lab {color:var(--bm-muted);font-size:12px;} .bm-hero {display:flex;gap:20px;flex-wrap:wrap;justify-content:space-between;align-items:center;padding:16px 0 8px;}.bm-hero-text {flex:1 1 340px;max-width:660px;} .bm-ticker {border:1px solid var(--bm-line);background:var(--bm-panel);border-radius:10px;padding:12px 16px;min-width:190px;} .bm-ticker b {font-size:24px;display:block;color:#f7931a;}
/* Arrange overview statistics as responsive cards. */
.bm-stats {display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:10px 0 20px;} .bm-stats>div,.bm-panel {background:var(--bm-panel);border:1px solid var(--bm-line);border-radius:10px;padding:16px;min-width:0;box-sizing:border-box;} .bm-num {font-size:21px;font-weight:700;line-height:1.3;color:#f5f7fa;font-variant-numeric:tabular-nums;} .bm-panel {margin:12px 0;} .bm-panel h2 {display:flex;align-items:center;gap:8px;}
/* Style keyword definitions and hover behavior. */
.bm-tip {position:relative;border-bottom:1px dotted #f7931a;color:#f8aa49;cursor:help;display:inline;} .bm-tip:after {content:attr(data-definition);display:none;position:absolute;left:0;top:calc(100% + 7px);z-index:50;width:230px;max-width:70vw;white-space:normal;font-size:12px;font-weight:400;line-height:1.5;color:#f3f5f8;background:#202a37;border:1px solid #536173;border-radius:7px;padding:9px 11px;box-shadow:0 7px 20px #0008;} .bm-tip:hover:after,.bm-tip:focus:after {display:block;}
/* Arrange the distribution chart and related content. */
.bm-dist {display:grid;grid-template-columns:minmax(0,1.45fr) minmax(230px,1fr);gap:16px;align-items:start;} .bm-chartarea {display:grid;grid-template-columns:minmax(0,1fr) minmax(130px,1fr);gap:12px;align-items:center;} .bm-donut {width:100%;max-width:310px;display:block;margin:auto;overflow:visible;} .bm-donut circle.bm-slice {transition:opacity .15s,stroke-width .15s;} .bm-donut circle.bm-slice:hover,.bm-donut circle.bm-slice:focus {stroke-width:29;opacity:1!important;outline:none;}
/* Draw the responsive block grid and its cells. */
.bm-block {display:grid;grid-template-columns:repeat(10,minmax(0,1fr));width:100%;max-width:260px;gap:3px;padding:8px;background:#080b10;border:1px solid var(--bm-line);border-radius:7px;box-sizing:border-box;} .bm-cell {aspect-ratio:1;min-width:0;border-radius:2px;} .bm-cell:hover {outline:2px solid white;outline-offset:-1px;} .bm-dim {opacity:.20;} .bm-cell.bm-sel {outline:1px solid #fff;}
/* Style the color key and selected rows. */
.bm-legend {min-width:0;} .bm-leg-row {display:flex;align-items:center;gap:7px;padding:3px 5px;font-size:12px;border-radius:4px;} .bm-leg-row.bm-sel {background:#362614;color:#ffbb63;font-weight:700;} .bm-sw {width:10px;height:10px;flex:none;border-radius:3px;display:inline-block;} .bm-pct {margin-left:auto;white-space:nowrap;font-variant-numeric:tabular-nums;} .bm-cut {border-top:1px solid #4b3b28;margin:4px 0;padding:5px;color:#f8aa49;font-size:11px;font-weight:700;}
/* Style explanations beside the visualization. */
.bm-explain {background:#0b111a;border:1px solid var(--bm-line);padding:14px;border-radius:8px;} .bm-explain p {font-size:13px;color:#b7c2d0;} .bm-explain strong {color:#e9edf5;} .bm-maprow {display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:15px;align-items:start;margin-top:16px;border-top:1px solid var(--bm-line);padding-top:16px;}
/* Style threshold comparison results. */
.bm-verdict {border-left:4px solid #f7931a;background:#171d27;border-radius:7px;padding:12px 14px;margin:10px 0;font-size:14px;} .bm-over {border-left-color:#f7931a;} .bm-equal {border-left-color:#e5ba62;} .bm-under {border-left-color:#36b99a;} .bm-error {background:#351a21;border-left:4px solid #ff7777;padding:10px;border-radius:6px;color:#ffd2d2;}
/* Style the inspected pool’s details. */
.bm-detail {background:#0d131d;border:1px solid var(--bm-line);border-left:4px solid #f7931a;border-radius:8px;padding:12px;margin:10px 0;} .bm-detail p {font-size:13px;margin:5px 0;}
/* Style the whiteboard and stacked equations. */
.bm-board {background:#f4f5f0;color:#20252a;border:1px solid #d7dcd4;border-radius:9px;padding:16px 18px;display:grid;gap:15px;} .bm-board h3 {color:#20252a!important;} .bm-equation {display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px;font-family:Georgia,serif;font-size:17px;line-height:1.3;} .bm-frac {display:inline-flex;flex-direction:column;align-items:stretch;text-align:center;vertical-align:middle;max-width:100%;} .bm-frac span {padding:3px 8px;} .bm-frac span:first-child {border-bottom:1.6px solid #20252a;} .bm-answer {color:#9a5100;font-weight:bold;} .bm-board small {color:#505960;}
/* Keep the rankings readable on narrow screens. */
.bm-table-wrap {overflow-x:auto;} table {width:100%;border-collapse:collapse;font-size:13px!important;color:#e9edf5!important;} th,td {padding:8px 10px!important;border-bottom:1px solid #28313e!important;text-align:left;} th {background:#1a2230!important;color:#aeb9c9!important;font-size:12px!important;} td {background:#111720!important;} .bm-table-wrap td:nth-child(n+3),.bm-table-wrap th:nth-child(n+3) {text-align:right;font-variant-numeric:tabular-nums;}
/* Style expandable FAQ items. */
.bm-term {border-bottom:1px solid var(--bm-line);padding:11px 0;} .bm-term:last-child {border-bottom:0;} .bm-term summary {cursor:pointer;font-weight:650;font-size:14px;} .bm-term p {font-size:13px;color:#b7c2d0;margin:8px 0;} .bm-sources {display:flex;flex-wrap:wrap;gap:9px;margin:12px 0;} .bm-sources a {display:inline-flex;padding:8px 12px;border:1px solid #465264;border-radius:6px;background:#131c28;color:#f8aa49!important;font-size:12px;} .bm-footer {border-top:1px solid var(--bm-line);padding:15px 0;color:var(--bm-muted);font-size:12px;} [id^=bm-section-] {scroll-margin-top:18px;}
/* Adjust the layout or animation for device size and accessibility. */
@media(max-width:760px){.bm-dist{grid-template-columns:1fr;}.bm-chartarea{grid-template-columns:minmax(0,1fr) minmax(115px,1fr);}.bm-hero-text{min-width:0;}.bm-maprow{grid-template-columns:1fr;}.bm-panel{padding:12px;}}
/* Adjust the layout or animation for device size and accessibility. */
@media(max-width:440px){.bm-chartarea{grid-template-columns:1fr;}.bm-navlinks{gap:10px;}.bm-equation{font-size:15px;}.bm-stats{grid-template-columns:1fr 1fr;}}

/* Contrast, layout, smooth navigation and keyboard-friendly definitions. */
/* Style the whole page and scrolling behavior. */
html, body {scroll-behavior:smooth!important; scroll-padding-top:24px;}
/* Set the page-wide background or spacing. */
body {background:#0b0d10!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-brand, body .bm-brand span {color:#f5f6f8!important;font-size:17px!important;font-weight:750!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-brand {gap:10px;white-space:normal;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-logo-img {display:block;width:30px;height:30px;flex:none;object-fit:contain;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-navlinks {gap:18px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-navlinks a {font-size:13px!important;transition:color .18s ease;}
/* Make links visible against the dark theme. */
body a {color:#f8ab51!important;}
/* Keep body text readable on the dark background. */
body p, body label, body li, body summary, body strong, body b {color:#e4e8ee!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-panel, body .bm-hero, body .bm-detail, body .bm-explain, body .bm-verdict, body .bm-leg-row {color:#e4e8ee!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-panel p, body .bm-hero p, body .bm-detail p, body .bm-verdict p, body .bm-explain p {font-size:14px!important;line-height:1.65!important;color:#cbd2dc!important;margin:8px 0 14px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-panel h1, body .bm-hero h1 {font-size:clamp(24px,3vw,36px)!important;line-height:1.17!important;letter-spacing:-.035em;font-weight:750!important;color:#f5f6f8!important;margin:10px 0 14px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-panel h2, body #bm-section-analysis h2 {font-size:19px!important;line-height:1.3!important;color:#f1f3f6!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-panel h3, body .bm-explain h3, body .bm-detail h3 {font-size:15px!important;color:#f1f3f6!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-eyebrow {color:#f7931a!important;font-size:11px!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-meta, body .bm-hint, body .bm-lab, body p.bm-meta, body p.bm-hint {color:#aeb8c7!important;font-size:12px!important;line-height:1.55!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-hero {padding:30px 0 22px;gap:24px;border-bottom:1px solid #29313c;margin-bottom:18px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-hero-text {max-width:780px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-hero-text p:not(.bm-meta) {max-width:690px;font-size:15px!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-ticker b {color:#f7931a!important;font-size:23px!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-num {color:#f5f7fa!important;font-size:20px!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-panel {background:#111720;border-color:#303947;padding:20px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-tip {color:#ffb35a!important;text-decoration:none;transition:color .2s ease,border-color .2s ease;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-tip:after {display:block;visibility:hidden;opacity:0;pointer-events:none;transition:opacity .22s ease,visibility 0s linear .22s;z-index:1000;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-tip:hover:after, body .bm-tip:focus:after {visibility:visible;opacity:1;transition:opacity .22s ease .28s,visibility 0s linear .28s;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-tip:hover, body .bm-tip:focus {color:#ffd19a!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-leg-row span {color:inherit!important;font-size:12px!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-leg-row.bm-sel {color:#ffbb63!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-cut {color:#f8aa49!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-distribution-grid {display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.12fr);gap:16px;align-items:start;margin-top:16px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-subpanel {border:1px solid #303947;background:#0d121a;border-radius:9px;padding:16px;min-width:0;box-sizing:border-box;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-chartarea {display:block;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-donut {max-width:280px;margin:6px auto 14px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-chartarea .bm-legend {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px 8px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-chartarea .bm-cut {grid-column:1/-1;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-chartarea .bm-leg-row {gap:5px;min-width:0;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-chartarea .bm-leg-row span:nth-child(2) {overflow-wrap:anywhere;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-maprow {grid-template-columns:minmax(0,1fr) minmax(0,1.12fr);gap:16px;align-items:stretch;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-maprow .bm-block {margin:10px auto;max-width:245px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-explain {padding:16px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-table-wrap th, body .bm-table-wrap td {font-size:12px!important;padding:7px 8px!important;color:#e4e8ee!important;white-space:nowrap;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-table-wrap th {color:#aeb8c7!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-verdict strong {color:#f7f8fa!important;font-size:17px!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-board {background:#f4f5f0;color:#20252a!important;gap:18px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-board h3, body .bm-board strong, body .bm-board b {color:#20252a!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-board p, body .bm-board small {color:#46515a!important;font-size:13px!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-board .bm-equation, body .bm-board .bm-frac, body .bm-board .bm-frac span {color:#20252a!important;font-family:Georgia,serif!important;font-size:17px!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-board .bm-answer {color:#945000!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-board .bm-step {padding-top:12px;border-top:1px solid #d7dcd4;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-term summary {color:#e4e8ee!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-term p {color:#cbd2dc!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-error {color:#ffd2d2!important;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-sources {display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:12px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-sources a {display:block;padding:12px 14px;transition:background .2s ease,border-color .2s ease;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-sources a:hover {background:#222e3c;border-color:#f7931a;text-decoration:none;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-sources a span {display:block;color:#b8c2ce!important;font-size:12px!important;margin-top:4px;}
/* Override Drafter’s defaults for this dashboard component. */
body .bm-footer {color:#aeb8c7!important;}
/* Leave space above anchor destinations. */
[id^=bm-section-] {scroll-margin-top:24px;}
/* Adjust the layout or animation for device size and accessibility. */
@media(max-width:900px){body .bm-distribution-grid,body .bm-maprow {grid-template-columns:1fr;} }
/* Adjust the layout or animation for device size and accessibility. */
@media(max-width:480px){body .bm-tip:after {position:fixed;left:16px;right:16px;top:auto;bottom:18px;width:auto;max-width:none;box-sizing:border-box;} body .bm-panel {padding:13px;} body .bm-chartarea .bm-legend {grid-template-columns:1fr;} body .bm-navlinks {gap:10px;} body .bm-board .bm-equation,body .bm-board .bm-frac,body .bm-board .bm-frac span {font-size:14px!important;} }
/* Adjust the layout or animation for device size and accessibility. */
@media(prefers-reduced-motion:reduce){html,body{scroll-behavior:auto!important;} body .bm-tip:after,body .bm-tip:hover:after,body .bm-tip:focus:after {transition:none!important;transform:none!important;} }

/* Each wedge is a real filled SVG shape, so only its colored area responds. */
/* Override Drafter’s defaults for this dashboard component. */
body .bm-donut .bm-slice { cursor: help; transition: opacity .18s ease; }
body .bm-donut .bm-slice-group:hover .bm-slice,
body .bm-donut .bm-slice-group:focus-within .bm-slice { opacity: 1 !important; }
/* Override Drafter’s defaults for this dashboard component. */
body .bm-donut .bm-slice:focus-visible { outline: none; stroke: #fff; stroke-width: 1; }
/* The center label fades in; it cannot intercept the cursor. */
/* Override Drafter’s defaults for this dashboard component. */
body .bm-donut .bm-chart-hover { opacity: 0; pointer-events: none; transition: opacity .18s ease; }
body .bm-donut .bm-slice-group:hover .bm-chart-hover,
body .bm-donut .bm-slice-group:focus-within .bm-chart-hover { opacity: 1; }
/* Override Drafter’s defaults for this dashboard component. */
body .bm-example { background: #181e27; border-left: 3px solid #f7931a; padding: 12px 15px; border-radius: 6px; margin: 12px 0; }
/* Override Drafter’s defaults for this dashboard component. */
body .bm-example p { color: #dce3ed !important; font-size: 14px !important; margin: 6px 0; }
/* Override Drafter’s defaults for this dashboard component. */
body .bm-example strong { color: #ffb35a !important; }
/* Override Drafter’s defaults for this dashboard component. */
body .bm-question { font-size: 14px !important; color: #dce3ed !important; }
/* Adjust the layout or animation for device size and accessibility. */
@media(prefers-reduced-motion:reduce) { body .bm-donut .bm-chart-hover, body .bm-donut .bm-slice { transition: none; } }
/* Keep price updates in a stable area, without changing the page size. */
body #bm-price-source[hidden], body a[hidden] {display:none!important;}
body #bm-price-value {min-height:1.5em; font-variant-numeric:tabular-nums;}
body #bm-price-status {display:block;min-height:2.8em;max-width:230px;}
</style>"""
# Load the CSS into every Drafter page.
add_website_header(STYLE)

# Drafter runs Page(js=...) after drawing each page. Header scripts added by
# browser-side Python can be inserted as HTML without actually being executed.
# This code is plain JavaScript, not an HTML script tag.
STABILITY_SCRIPT = r"""
(function () {
    // Preserve a single controller across Drafter page renders.
    if (window.__bmPriceController) {
        window.__bmPriceController.mount();
        return;
    }
    let lastPrice = null;
    let status = 'Click Refresh BTC price to retry.';
    let pending = false;
    let attempted = false;

    // Update only the price card, leaving the rest of the dashboard intact.
    function paint() {
        const value = document.getElementById('bm-price-value');
        const note = document.getElementById('bm-price-status');
        const button = document.getElementById('bm-price-refresh');
        const fallback = document.getElementById('bm-price-source');
        if (!value) return;
        if (lastPrice === null && Number(value.dataset.price) > 0) {
            lastPrice = Number(value.dataset.price);
            status = 'Price retrieved through Drafter.';
        }
        value.textContent = lastPrice !== null ?
            new Intl.NumberFormat('en-US', {style:'currency', currency:'USD', maximumFractionDigits:0}).format(lastPrice) :
            (pending ? 'Loading…' : 'Unavailable');
        if (note) note.textContent = status;
        if (button) button.disabled = pending;
        if (fallback) fallback.hidden = pending || lastPrice !== null;
        for (const link of document.querySelectorAll('a')) {
            if (link.textContent.trim() === 'Price refresh not working? Retry through Drafter') {
                link.hidden = pending || lastPrice !== null;
            }
        }
    }

    // A timeout covers both the network request and JSON parsing.
    async function readPrice(url, extract) {
        const controller = new AbortController();
        let timer;
        try {
            return await Promise.race([
                (async function () {
                    const response = await fetch(url, {signal:controller.signal, cache:'no-store'});
                    if (!response.ok) throw new Error('Price API unavailable');
                    const price = Number(extract(await response.json()));
                    if (!Number.isFinite(price) || price <= 0) throw new Error('Invalid price');
                    return price;
                })(),
                new Promise(function (_, reject) {
                    timer = setTimeout(function () {
                        controller.abort();
                        reject(new Error('Price request timed out'));
                    }, 5000);
                })
            ]);
        } finally {
            clearTimeout(timer);
        }
    }

    // Try Mempool first and Coinbase second. Do not erase a good old quote.
    async function requestPrice() {
        if (pending) return;
        pending = true;
        attempted = true;
        status = 'Updating Bitcoin price…';
        paint();
        try {
            try {
                lastPrice = await readPrice('https://mempool.space/api/v1/prices', data => data.USD);
                status = 'Latest USD price from mempool.space';
            } catch (error) {
                lastPrice = await readPrice('https://api.coinbase.com/v2/prices/BTC-USD/spot', data => data.data.amount);
                status = 'Latest USD spot price from Coinbase';
            }
        } catch (error) {
            status = lastPrice === null ? 'Price unavailable. Click Refresh to retry.' : 'Refresh failed. Showing last successful price.';
        } finally {
            pending = false;
            paint();
        }
    }

    // Repaint cached data whenever Drafter draws a new dashboard.
    function mount() {
        if (!document.getElementById('bm-price-value')) return;
        paint();
        if (!attempted) requestPrice();
    }
    window.__bmPriceController = {mount:mount};

    // Intercept price clicks and section navigation without changing routes.
    document.addEventListener('click', function (event) {
        const target = event.target;
        if (!target || !target.closest) return;
        if (target.closest('#bm-price-refresh')) {
            event.preventDefault();
            event.stopPropagation();
            requestPrice();
            return;
        }
        const link = target.closest('.bm-navlinks a[href^="#bm-section-"]');
        if (link && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
            const section = document.getElementById(link.getAttribute('href').slice(1));
            if (!section) return;
            event.preventDefault();
            event.stopPropagation();
            section.scrollIntoView({behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block:'start'});
        }
    }, true);
    mount();
    // Also try on the next frame in case Drafter is still inserting the page.
    requestAnimationFrame(mount);
})();
"""


# ----------------------------------------------------------------------------
# Data definitions
# ----------------------------------------------------------------------------

@dataclass
class MiningPool:
    """
    Store a mining pool's name, block count, observation period, share,
    mempool.space page name, display color, and a short description.
    """
    # Display name of a pool.
    name: str
    # Number of blocks attributed to this pool in the sample.
    blocks_mined: int
    # Observation window associated with this block count.
    period: str
    # Calculated percentage of all observed blocks.
    share: float
    # Identifier used for a possible pool profile URL.
    slug: str
    # Hex color shared by the chart, map and legend.
    color: str
    # Brief background information displayed when inspecting the pool.
    about: str

@dataclass
class GlossaryEntry:
    """
    Store a beginner-friendly term, its definition, and a Wikipedia link.
    """
    # Keyword displayed in the glossary.
    term: str
    # Plain-language explanation of the keyword.
    definition: str
    # External reading link for this glossary entry.
    link: str

@dataclass
class State:
    """
    Store the user's settings, mining pool data, analysis results,
    and the latest Bitcoin price (0.0 means the price could not be loaded).
    """
    # Number of largest identified pools selected by the visitor.
    top_count: int
    # Visitor-selected concentration benchmark, between 0 and 100.
    threshold: float
    # All observed categories, including unknown blocks.
    pools: list[MiningPool]
    # Name of the pool currently inspected; empty means no selection.
    selected_pool: str
    # Sum of the shares of the selected largest pools.
    combined_share: float
    # Latest retrieved USD price; zero indicates unavailable.
    btc_price: float


def build_pools() -> list[MiningPool]:
    """
    Create the mining pool dataset: blocks found per pool over the past
    7 days, using the supplied Dec 3, 2026 snapshot. Include the two
    unattributed blocks so percentages use the complete denominator.
    """
    return [
        # Create this record with its block count, initial share, display color and description.
        MiningPool("Foundry USA", 233, DATA_PERIOD, 0.0, "foundryusa", "#3979ed",
                   "Pool run by Foundry, a company based in the United States."),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("AntPool", 220, DATA_PERIOD, 0.0, "antpool", "#f7931a",
                   "A Bitcoin mining pool. Follow the source link for its current profile."),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("F2Pool", 150, DATA_PERIOD, 0.0, "f2pool", "#14b88a",
                   "One of the oldest Bitcoin pools, running since 2013."),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("SpiderPool", 78, DATA_PERIOD, 0.0, "spiderpool", "#ef5350", DEFAULT_ABOUT),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("ViaBTC", 77, DATA_PERIOD, 0.0, "viabtc", "#9564f6", DEFAULT_ABOUT),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("MARA Pool", 51, DATA_PERIOD, 0.0, "marapool", "#10b7d0",
                   "A mining pool associated with MARA. Follow the source link for current details."),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("Luxor", 50, DATA_PERIOD, 0.0, "luxor", "#fb8128",
                   "Pool run by Luxor, a US mining software and services company."),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("OCEAN", 43, DATA_PERIOD, 0.0, "ocean", "#e849a0",
                   "A pool that offers miners tools for choosing their own block templates."),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("SECPOOL", 31, DATA_PERIOD, 0.0, "secpool", "#96c93d", DEFAULT_ABOUT),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("Braiins Pool", 5, DATA_PERIOD, 0.0, "braiinspool", "#2999d2",
                   "Formerly called Slush Pool, often described as the first Bitcoin mining pool (2010)."),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("Poolin", 5, DATA_PERIOD, 0.0, "poolin", "#7d8cf3", DEFAULT_ABOUT),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("CloverPool", 2, DATA_PERIOD, 0.0, "cloverpool", "#15966d", DEFAULT_ABOUT),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("TrustPool", 2, DATA_PERIOD, 0.0, "trustpool", "#dba44d", DEFAULT_ABOUT),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("Braiins Solo", 1, DATA_PERIOD, 0.0, "braiinssolo", "#b992f7", DEFAULT_ABOUT),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("2Miners", 1, DATA_PERIOD, 0.0, "2miners", "#b2bac8", DEFAULT_ABOUT),
        # Create this record with its block count, initial share, display color and description.
        MiningPool(UNKNOWN, 2, DATA_PERIOD, 0.0, "", "#596573",
                   "The source could not identify who mined these blocks. This is not a single mining pool."),
    ]


def build_glossary() -> list[GlossaryEntry]:
    """
    Create the beginner's glossary shown on the guide page.
    """
    # Build direct links to Wikipedia articles.
    wiki = "https://en.wikipedia.org/wiki/"
    # Use Wikipedia search when a term does not have a direct article link.
    search = "https://en.wikipedia.org/wiki/Special:Search?go=Go&search="
    return [
        # Store this keyword with its definition and reading link.
        GlossaryEntry("Bitcoin",
                      "A digital currency with no central bank. Confirmed on-chain transactions are recorded in a public ledger that anyone can check.",
                      wiki + "Bitcoin"),
        # Store this keyword with its definition and reading link.
        GlossaryEntry("Block",
                      "A batch of recent payments added to the ledger together. A new block is added about every ten minutes. Whoever finds it earns a reward (currently 3.125 BTC plus transaction fees).",
                      wiki + "Blockchain"),
        # Store this keyword with its definition and reading link.
        GlossaryEntry("Mining",
                      "A race between computers to add the next block. The computers make trillions of guesses to solve a puzzle, and the first to solve it wins the block. This is called proof of work.",
                      wiki + "Proof_of_work"),
        # Store this keyword with its definition and reading link.
        GlossaryEntry("Mining pool",
                      "A group of miners who combine their computing power and split the rewards. A pool wins blocks more often than a lone miner, so payouts are steadier. In this site, each block is credited to the pool that found it.",
                      search + "Mining+pool"),
        # Store this keyword with its definition and reading link.
        GlossaryEntry("Hash rate",
                      "How many guesses per second a miner or pool makes. More hash rate means more blocks won over time, so a pool's share of blocks is an estimate of its share of computing power, especially over longer periods.",
                      search + "Hash+rate"),
        # Store this keyword with its definition and reading link.
        GlossaryEntry("Decentralization",
                      "Power spread across many independent parties instead of held by a few. Bitcoin is designed to be decentralized so that no single group can control it.",
                      wiki + "Decentralization"),
        # Store this keyword with its definition and reading link.
        GlossaryEntry("51% attack",
                      "If one group controlled a majority of mining power, it could censor transactions or reorganize recent blocks. It could not spend other people's bitcoin without their keys. This is why 50% is a common line to watch when you measure concentration.",
                      search + "51%25+attack"),
        # Store this keyword with its definition and reading link.
        GlossaryEntry("Concentration threshold",
                      "The share of all blocks that you decide is too much for a few pools to hold. You choose it in the concentration analyzer, and the analyzer checks whether the biggest pools pass it.",
                      search + "Nakamoto+coefficient"),
    ]


# ----------------------------------------------------------------------------
# Calculation functions
# ----------------------------------------------------------------------------

def calculate_total_blocks(pools: list[MiningPool]) -> int:
    """
    Calculates the total number of blocks in the mining pool dataset.
    """
    # Start the running block total at zero.
    total = 0

    for pool in pools:
        # Add the current pool’s block count to the running total.
        total = total + pool.blocks_mined
    # Return the final sum to the calling function.
    return total

def calculate_pool_shares(pools: list[MiningPool]) -> None:
    """
    Calculate each mining pool's percentage of the total observed blocks.
    """
    # Compute the denominator using every observed category.
    total_blocks = calculate_total_blocks(pools)

    for pool in pools:
        if total_blocks > 0:
            # Divide this pool’s count by all observed blocks, then convert to percent.
            pool.share = (pool.blocks_mined / total_blocks) * 100
        else:
            # Avoid division by zero if no blocks were observed.
            pool.share = 0.0

def named_pools(pools: list[MiningPool]) -> list[MiningPool]:
    """Return only identified pools, ranked by block count."""
    # Exclude the unknown category from rankings of identified pools.
    return rank_pools([pool for pool in pools if pool.name != UNKNOWN])


def calculate_combined_share(pools: list[MiningPool], top_count: int) -> float:
    """Compute the top identified pools' share of ALL observed blocks."""
    # Start the combined share at zero.
    combined = 0.0
    # Take only the requested number of highest-ranked identified pools.
    for pool in named_pools(pools)[:top_count]:
        # Add the current pool’s percentage to the running sum.
        combined += pool.share
    # Return the total percentage of the selected group.
    return combined


def calculate_cumulative_shares(pools: list[MiningPool]) -> list[float]:
    """Return the running share of the ranked, identified pools."""
    # Start a cumulative share at zero.
    running = 0.0
    # Create a list to store the cumulative share after each pool.
    totals = []
    for pool in named_pools(pools):
        # Add the next ranked pool’s share.
        running += pool.share
        # Save the cumulative total for this rank.
        totals.append(running)
    # Return the running totals for the ranking table.
    return totals


def pools_needed_to_reach(pools: list[MiningPool], threshold: float) -> int:
    """Return the number needed, or -1 when named pools cannot reach it."""
    # A zero threshold requires no pools.
    if threshold <= 0:
        return 0
    # Start a cumulative share at zero.
    running = 0.0
    # Initialize a counter before entering the loop.
    count = 0
    for pool in named_pools(pools):
        # Add the next ranked pool’s share.
        running += pool.share
        # Count the pool just included in the running sum.
        count += 1
        # Check whether the target has been reached, allowing for floating-point rounding.
        if running >= threshold or isclose(running, threshold, abs_tol=1e-9):
            return count
    # Use -1 to indicate that no matching result was found.
    return -1


def rank_pools(pools: list[MiningPool]) -> list[MiningPool]:
    """Sort by blocks mined, keeping the unattributed category last."""
    # Sort known pools largest first and keep Unknown last.
    return sorted(pools, key=lambda pool: (pool.name == UNKNOWN, -pool.blocks_mined))


def find_pool_index(pools: list[MiningPool], name: str) -> int:
    """
    Return the position of the pool with the given name, or -1 if not found.
    """
    # Begin the search at the first list position.
    index = 0
    for pool in pools:
        # Check whether the current name matches the requested one.
        if pool.name == name:
            # Return the zero-based position of the matching pool.
            return index
        # Move to the next position.
        index = index + 1
    # Use -1 to indicate that no matching result was found.
    return -1

def allocate_cells(pools: list[MiningPool], total_cells: int) -> list[str]:
    """
    Split a grid of squares among the pools in proportion to blocks mined.
    Returns one pool name per square, in ranked order. Uses the largest
    remainder method so the squares always add up to total_cells.
    """
    # Compute the denominator using every observed category.
    total_blocks = calculate_total_blocks(pools)
    # Return an empty map if there is no valid data or space.
    if total_blocks == 0 or total_cells <= 0:
        return []

    # Store each pool’s initial whole-square allocation.
    counts = []
    # Store the fractional parts for distributing leftover squares fairly.
    remainders = []
    for pool in pools:
        # Calculate the proportional number of squares before rounding.
        exact = pool.blocks_mined / total_blocks * total_cells
        # Round down to a whole square.
        whole = int(exact)
        # Record the initial number of squares for this pool.
        counts.append(whole)
        # Save the part lost by rounding down.
        remainders.append(exact - whole)

    # Find how many squares are still unassigned.
    leftover = total_cells - sum(counts)
    # Order the pools by the largest fractional remainders.
    order = sorted(range(len(pools)), key=lambda i: remainders[i], reverse=True)
    # Give the remaining squares to pools with the largest remainders.
    for i in order[:leftover]:
        # Add one extra square to this pool’s allocation.
        counts[i] = counts[i] + 1

    # Collect one pool name for each square of the grid.
    names = []
    # Visit each pool by list index.
    for i in range(len(pools)):
        # Repeat once per square assigned to the current pool.
        for step in range(counts[i]):
            # Store the pool name as the color-map cell identifier.
            names.append(pools[i].name)
    # Return the list of pool names used to build the map.
    return names

def validate_inputs(top_count: int, threshold: float, pools: list[MiningPool]) -> str:
    """
    Check user inputs and return an error message if any values are invalid.
    """
    # Reject selections with fewer than one pool.
    if top_count < 1:
        return "Error: Choose at least 1 mining pool."

    # Reject selections larger than the number of identified pools.
    if top_count > len(named_pools(pools)):
        return "Error: Choose between 1 and " + str(len(named_pools(pools))) + " identified mining pools."

    # Reject NaN, infinity and percentages outside the valid range.
    if not isfinite(threshold) or threshold < 0 or threshold > 100:
        return "Error: The threshold is a percentage, so it must be between 0 and 100. You entered " + str(threshold) + "."

    # An empty error string means validation succeeded.
    return ""


# ----------------------------------------------------------------------------
# Formatting helpers
# ----------------------------------------------------------------------------

def add_commas(number: int) -> str:
    """
    Format a whole number with thousands separators, like 93456 -> "93,456".
    """
    # Convert the number into characters for comma insertion.
    text = str(number)
    # Start building the formatted result.
    result = ""
    # Initialize a counter before entering the loop.
    count = 0
    # Read digits from right to left.
    for i in range(len(text) - 1, -1, -1):
        # Prepend the current digit to preserve its original position.
        result = text[i] + result
        # Count the processed character.
        count = count + 1
        # Insert a separator after each group of three, except at the beginning.
        if count % 3 == 0 and i != 0:
            # Add the thousands separator.
            result = "," + result
    # Return the formatted string.
    return result

def describe_price(price: float) -> str:
    """
    Turn a Bitcoin price into text, or explain that it is unavailable.
    """
    # Treat missing or invalid price values as unavailable.
    if not isfinite(price) or price <= 0:
        return "Live price unavailable right now"
    # Round the price to whole USD and add a currency symbol.
    return "$" + add_commas(int(round(price)))

def format_percent(value: float) -> str:
    """
    Format a percentage rounded to two decimal places.
    """
    # Display a percentage with two decimal places without changing its stored value.
    return f"{value:.2f}%"

def plural(count: int, word: str) -> str:
    """
    Return the count with the word, adding an s when the count is not 1.
    """
    # Use the singular noun for a count of one.
    if count == 1:
        return str(count) + " " + word
    return str(count) + " " + word + "s"

# ----------------------------------------------------------------------------
# HTML builders (small pieces of the page)
# ----------------------------------------------------------------------------

def term_tip(word: str, definition: str) -> str:
    """
    Wrap a word so that hovering over it shows a short definition.
    """
    return '<span class="bm-tip" tabindex="0" data-definition="' + escape(definition, quote=True) + '" aria-label="' + escape(word + ": " + definition, quote=True) + '">' + escape(word) + '</span>'

def stat_html(number: str, label: str) -> str:
    """
    Build one big number with a small label under it.
    """
    return '<div><div class="bm-num">' + number + '</div><div class="bm-lab">' + label + '</div></div>'

def block_grid_html(pools: list[MiningPool], selected_name: str) -> str:
    """
    Build the block map: a 10 by 10 grid where each square is about 1% of
    the observed blocks, colored by the pool that found it. Hovering a square
    shows the pool. If a pool is selected, the other squares fade.
    """
    # Create a mapping from pool names to pool records.
    lookup = {}
    for pool in pools:
        # Save the current record under its name for fast access.
        lookup[pool.name] = pool

    # Collect HTML for the 100 map cells.
    cells = ""
    # Iterate through the proportional square allocation.
    for name in allocate_cells(pools, MOSAIC_CELLS):
        # Retrieve the pool record to get its color and share.
        pool = lookup[name]
        # Start with the normal block-cell style.
        css = "bm-cell"
        # Only dim cells when the visitor has selected a pool.
        if selected_name != "":
            # Mark the currently selected pool’s cells.
            if name == selected_name:
                # Add the CSS class that highlights the selection.
                css = css + " bm-sel"
            else:
                # Add the CSS class that fades nonselected cells.
                css = css + " bm-dim"
        cells = cells + '<div class="' + css + '" style="background:' + pool.color + '" title="' + escape(pool.name, quote=True) + ': ' + format_percent(pool.share) + ' of observed blocks"></div>'
    # Wrap the cells inside the CSS grid.
    return '<div class="bm-block">' + cells + '</div>'

def legend_html(pools: list[MiningPool], selected_name: str, top_count: int) -> str:
    """
    Build the color key beside the block map. If top_count is more than 0,
    a line after that many pools shows their combined share.
    """
    # Accumulate HTML rows for the color legend.
    rows = ""
    # Start display ranks at one.
    rank = 1
    for pool in pools:
        # Apply the standard legend-row styling.
        css = "bm-leg-row"
        # Highlight the legend entry matching the selection.
        if pool.name == selected_name:
            # Add the CSS class that highlights the selection.
            css = css + " bm-sel"
        rows = rows + '<div class="' + css + '"><span class="bm-sw" style="background:' + pool.color + '"></span><span>' + pool.name + '</span><span class="bm-pct">' + format_percent(pool.share) + '</span></div>'
        # Insert a subtotal immediately after the selected number of identified pools.
        if pool.name != UNKNOWN and rank == top_count:
            # Compute the selected pools’ total for the subtotal row.
            combined = calculate_combined_share(pools, top_count)
            rows = rows + '<div class="bm-cut">Top ' + str(top_count) + ' together: ' + format_percent(combined) + '</div>'
        # Advance the displayed rank.
        rank = rank + 1
    # Wrap all legend rows in their container.
    return '<div class="bm-legend">' + rows + '</div>'

def pool_detail_html(pool: MiningPool, rank: int) -> str:
    """
    Build the details panel for one mining pool.
    """
    # Treat unattributed blocks differently from named pools.
    if pool.name == UNKNOWN:
        # Build the displayed label with attribution or rank.
        label = pool.name + ' (unattributed)'
        # Point readers to the source dashboard.
        url = SOURCE_URL
    else:
        # Build the displayed label with attribution or rank.
        label = pool.name + ' (rank ' + str(rank) + ')'
        # Point readers to the source dashboard.
        url = SOURCE_URL
    return ('<div class="bm-detail" style="border-left-color:' + pool.color + '">' +
            '<h3>' + label + '</h3>' +
            '<p><b>Blocks mined:</b> ' + str(pool.blocks_mined) + '</p>' +
            '<p><b>Observation period:</b> ' + pool.period + '</p>' +
            '<p><b>Share of observed blocks:</b> ' + format_percent(pool.share) + '</p>' +
            '<p>' + pool.about + '</p>' +
            '<p><a href="' + url + '" target="_blank" rel="noopener">Explore pool statistics on mempool.space</a></p>' +
            '</div>')

def glossary_html(entries: list[GlossaryEntry]) -> str:
    """
    Build the clickable glossary. Each term opens to show its definition
    and a link to read more on Wikipedia.
    """
    # Initialize the accumulated HTML string.
    html = ""
    # Build one expandable section per glossary entry.
    for entry in entries:
        html = html + ('<details class="bm-term"><summary>' + entry.term + '</summary>' +
                       '<p>' + entry.definition + ' <a href="' + entry.link + '" target="_blank" rel="noopener">Read more on Wikipedia</a></p>' +
                       '</details>')
    # Return the completed HTML fragment.
    return html


# ----------------------------------------------------------------------------
# Dashboard components and routes
# ----------------------------------------------------------------------------

# Explain hashrate and the limits of estimated share.
TIP_HASH = "Hashrate is the number of mining guesses made per second. Block share estimates how computing power is distributed."
# Explain Bitcoin in beginner-friendly terms.
TIP_BTC = "Bitcoin is a digital currency with a public transaction ledger and no central issuing bank."
# Explain what the percentage represents.
TIP_SHARE = "A pool's block count divided by every observed block, including unattributed blocks."
# Explain decentralization in the context of mining.
TIP_DECENTRAL = "The distribution of mining activity among independent participants instead of a few dominant groups."


def navigation(on_home: bool):
    """Keep navigation at the top. Section links stay on the dashboard."""
    brand = RawHTML('<span class="bm-brand"><img class="bm-logo-img" src="' + BITCOIN_LOGO + '" alt="Bitcoin logo">Bitcoin Mining Pools</span>')
    # Use section anchors only when already on the dashboard.
    if on_home:
        # Create the top navigation anchors for smooth section scrolling.
        sections = RawHTML('<nav class="bm-navlinks" aria-label="Dashboard sections">'
                           '<a href="#bm-section-home">Overview</a><a href="#bm-section-distribution">Distribution</a>'
                           '<a href="#bm-section-analysis">Analyze</a><a href="#bm-section-math">Math</a><a href="#bm-section-faq">FAQ &amp; Guide</a></nav>')
        links = Row(sections, Link("About", "about"), style_gap="16px", style_flex_wrap="wrap")
    else:
        links = Row(Link("Home / Dashboard", "index"), Link("About", "about"), style_gap="16px", style_flex_wrap="wrap")
    return Row(brand, links, style_justify_content="space-between", style_flex_wrap="wrap",
               style_gap="12px", style_padding="14px 0", style_border_bottom="1px solid #28313e")


def snapshot_note() -> str:
    return ('<p class="bm-meta">7-day snapshot &middot; ' + DATA_RETRIEVED +
            ' &middot; Mining data attributed to mempool.space &middot; Fixed sample, not a live feed.</p>')


def ring_point(radius: float, angle: float) -> str:
    """Convert a radius and angle into an SVG x,y coordinate."""
    # SVG's origin is at the top left. The center of this chart is (100, 100).
    angle_rad = radians(angle - 90)  # Start the chart at twelve o'clock.
    x = 100 + radius * cos(angle_rad)  # Horizontal coordinate.
    y = 100 + radius * sin(angle_rad)  # Vertical coordinate.
    return f"{x:.8f} {y:.8f}"  # SVG uses a space between x and y.


def ring_sector(start: float, end: float) -> str:
    """Create the SVG path for one donut slice, using angles in degrees."""
    outer = 84.5  # The outer edge of the ring.
    inner = 59.5  # The inner edge leaves room for the hover label.
    # SVG cannot draw a full circle with one arc; draw two half arcs if needed.
    if end - start >= 359.999999:
        middle = start + 180
        return (f'M {ring_point(outer, start)} A {outer} {outer} 0 0 1 {ring_point(outer, middle)} '
                f'A {outer} {outer} 0 0 1 {ring_point(outer, end)} L {ring_point(inner, end)} '
                f'A {inner} {inner} 0 0 0 {ring_point(inner, middle)} '
                f'A {inner} {inner} 0 0 0 {ring_point(inner, start)} Z')
    large_arc = 1 if end - start > 180 else 0  # SVG flag for arcs over half a circle.
    # M moves to the start, A draws an arc, L draws a line, and Z closes the shape.
    return (f'M {ring_point(outer, start)} A {outer} {outer} 0 {large_arc} 1 {ring_point(outer, end)} '
            f'L {ring_point(inner, end)} A {inner} {inner} 0 {large_arc} 0 {ring_point(inner, start)} Z')


def donut_html(pools: list[MiningPool], selected_name: str) -> str:
    """Draw the donut and show the hovered pool's name, share and block count."""
    offset = 0.0  # Starting angle in degrees.
    arcs = ''  # Collect the SVG shapes and their hover labels.
    for pool in pools:  # Use the same data as the ranking table.
        share = pool.share  # The pool's percentage of every observed block.
        if share <= 0:  # A zero share has no visible slice.
            continue
        end = offset + share * 3.6  # One percentage point is 3.6 degrees.
        opacity = '0.22' if selected_name and selected_name != pool.name else '1'
        # Escape text before inserting it in HTML or SVG attributes.
        name = escape(pool.name)
        percent = format_percent(share)
        blocks = add_commas(pool.blocks_mined)
        description = escape(pool.name + ': ' + percent + ' (' + blocks + ' blocks)', quote=True)
        # A filled sector avoids hover events on the invisible parts of dashed circles.
        # The group also contains a custom label in the center of the donut.
        # The label is drawn above the default text and does not receive pointer events.
        arcs += (f'<g class="bm-slice-group">'
                 f'<path class="bm-slice" d="{ring_sector(offset, end)}" fill="{pool.color}" '
                 f'opacity="{opacity}" tabindex="0" role="img" aria-label="{description}"/>'
                 f'<g class="bm-chart-hover" aria-hidden="true">'
                 f'<circle cx="100" cy="100" r="58" fill="#0d121a"/>'
                 f'<text x="100" y="84" text-anchor="middle" fill="#e4e8ee" font-size="10.5" font-weight="600">{name}</text>'
                 f'<text x="100" y="104" text-anchor="middle" fill="#f5f7fa" font-size="19" font-weight="700">{percent}</text>'
                 f'<text x="100" y="120" text-anchor="middle" fill="#aeb8c7" font-size="10">{blocks} blocks</text>'
                 '</g></g>')
        offset = end  # The next sector begins where this sector ends.
    total = add_commas(calculate_total_blocks(pools))  # Default center label.
    # A normal center label is displayed until a wedge receives hover or keyboard focus.
    return ('<svg class="bm-donut" viewBox="0 0 200 200" role="group" aria-label="Distribution of observed Bitcoin blocks. Focus a slice for its details.">'
            '<circle cx="100" cy="100" r="72" fill="none" stroke="#28313e" stroke-width="25"/>'
            '<g pointer-events="none"><text x="100" y="99" text-anchor="middle" fill="#f0f3f8" font-size="23" font-weight="700">' + total + '</text>'
            '<text x="100" y="116" text-anchor="middle" fill="#a5b0c0" font-size="10">observed blocks</text></g>' + arcs + '</svg>')


def concentration_question(top_count: int, threshold: float, total: int) -> str:
    """Turn the chosen inputs into a question a beginner can understand."""
    # Spell out small counts for natural phrasing, including the user's example.
    words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
    count = words[top_count] if 0 <= top_count < len(words) else str(top_count)
    group = 'largest mining pool' if top_count == 1 else count + ' largest mining pools'
    # Use a compact number so 70.0 is displayed as 70%, but decimals still work.
    return 'Did the ' + group + ' mine at least ' + str(float(threshold)).removesuffix('.0') + '% of all ' + add_commas(total) + ' observed blocks?'


def concentration_example_html(pools: list[MiningPool]) -> str:
    """Build a fixed 3-pool, 70% example using the actual snapshot counts."""
    total = calculate_total_blocks(pools)  # Includes unattributed blocks.
    top = named_pools(pools)[:3]  # The largest identified pools, not Unknown.
    blocks = sum(pool.blocks_mined for pool in top)  # Add their block counts.
    share = calculate_combined_share(pools, 3)  # Convert the count to a share.
    question = concentration_question(3, 70, total)
    answer = 'Yes' if share >= 70 else 'No'  # At least includes equality.
    return ('<div class="bm-example"><strong>Example: 3 mining pools and a 70% threshold</strong>'
            '<p>If you select 3 for the mining pools and 70% for the threshold, you are asking:</p>'
            '<p><strong>“' + escape(question) + '”</strong></p>'
            '<p>' + answer + '. Together, the three largest pools mined ' + add_commas(blocks) + ' of ' + add_commas(total) +
            ' blocks (' + format_percent(share) + ').</p></div>')


def ranking_html(state: State) -> str:
    """Build the ranked table for display next to the donut chart."""
    # Create the ranked list of identified pools.
    identified = named_pools(state.pools)
    # Calculate running percentages for the table.
    cumulative = calculate_cumulative_shares(state.pools)
    # Collect the HTML rows of the ranking table.
    rows = ''
    # Build one numbered ranking row for each identified pool.
    for i, pool in enumerate(identified):
        # Append cells containing rank, name, count and percentages.
        rows += ('<tr><td>' + str(i+1) + '</td><td><span class="bm-sw" style="background:' + pool.color + '"></span> ' + escape(pool.name) +
                 '</td><td>' + str(pool.blocks_mined) + '</td><td>' + format_percent(pool.share) + '</td><td>' + format_percent(cumulative[i]) + '</td></tr>')
    for pool in state.pools:
        # Treat unattributed blocks differently from named pools.
        if pool.name == UNKNOWN:
            # Append cells containing rank, name, count and percentages.
            rows += '<tr><td>—</td><td>Unknown</td><td>' + str(pool.blocks_mined) + '</td><td>' + format_percent(pool.share) + '</td><td>—</td></tr>'
    return ('<section class="bm-subpanel"><h3>Mining pool rankings</h3><p class="bm-hint">Ranked by observed blocks, not measured hashrate.</p><div class="bm-table-wrap"><table><thead><tr>'
               '<th>Rank</th><th>Pool</th><th>Blocks</th><th>Share</th><th>Cumulative</th></tr></thead><tbody>' + rows + '</tbody></table></div></section>')


def distribution_html(state: State) -> str:
    """Show the distribution chart beside the ranked table, with a guide beside the block map."""
    return ('<section class="bm-panel" id="bm-section-distribution">'
            '<h2>Bitcoin mining pool distribution</h2><p class="bm-hint">Observed block share by pool &middot; approximate ' +
            term_tip('hashrate', TIP_HASH) + ' distribution &middot; Seven-day snapshot</p>'
            '<div class="bm-distribution-grid"><div class="bm-subpanel"><h3>Share of observed blocks</h3>'
            '<p class="bm-hint">Hover over any colored slice to see its pool name, percentage and block count in the center. You can also use Tab to focus a slice.</p>'
            '<div class="bm-chartarea">' + donut_html(state.pools, state.selected_pool) +
            legend_html(state.pools, state.selected_pool, state.top_count) + '</div></div>' + ranking_html(state) + '</div>'
            '<div class="bm-maprow"><div class="bm-subpanel"><h3>100-square block map</h3>' + block_grid_html(state.pools, state.selected_pool) +
            '<p class="bm-hint">Each square is roughly 1% of the observed blocks, not a fraction of one block. Tiny categories may not receive a square.</p></div>'
            '<aside class="bm-explain"><h3>What does it mean?</h3>'
            '<p><strong>Big slices and groups of squares:</strong> A larger colored area means that pool found more of the observed blocks.</p>'
            '<p><strong>' + term_tip('Concentration', 'How much of the total observed mining activity is attributed to a small number of pools.') + '</strong>: If a few pools account for most blocks, mining activity is less evenly spread.</p>'
            '<p><strong>Not proof of control:</strong> A high combined share does not prove that independent pools coordinate.</p>'
            '<p><strong>Unknown:</strong> Some blocks could not be attributed to an identified pool. They still count in the total.</p>'
            '</aside></div></section>')


def fraction_html(numerator: str, denominator: str) -> str:
    return '<span class="bm-frac"><span>' + escape(numerator) + '</span><span>' + escape(denominator) + '</span></span>'


def math_board_html(state: State) -> str:
    """Show worked fractions and explain the meaning of the threshold comparison."""
    # Select the top pools for the worked math example.
    top = named_pools(state.pools)[:state.top_count]
    # Use the largest pool as the individual example.
    pool = top[0]
    # Include all observed blocks in the denominator.
    total = calculate_total_blocks(state.pools)
    # Add the block counts of the selected group.
    selected_blocks = sum(p.blocks_mined for p in top)
    # Join block counts to display the addition in the numerator.
    counts = ' + '.join(str(p.blocks_mined) for p in top)
    # Use the summed count for long expressions so they fit the screen.
    if len(top) > 5:
        # Replace the long addition with its total.
        counts = str(selected_blocks)
    # Calculate the signed difference in percentage points.
    difference = state.combined_share - state.threshold
    # Allow a small rounding tolerance for exact equality.
    if isclose(difference, 0.0, abs_tol=1e-9):
        # Write the interpretation matching the calculation.
        comparison = 'The selected pools exactly meet your threshold.'
    # A positive difference means the selected group is above the threshold.
    elif difference > 0:
        # Write the interpretation matching the calculation.
        comparison = 'The selected pools exceed your threshold by ' + f'{difference:.2f}' + ' percentage points.'
    else:
        # Write the interpretation matching the calculation.
        comparison = 'The selected pools are ' + f'{abs(difference):.2f}' + ' percentage points below your threshold.'
    return ('<section class="bm-panel" id="bm-section-math"><h2>How the math works</h2>'
            '<p>Follow the calculations using the current analysis settings. The examples update when you run the analyzer.</p><div class="bm-board">'
            '<div><h3>1. Individual pool share</h3><p>Divide the blocks found by one pool by all observed blocks, then multiply by 100.</p><div class="bm-equation">Pool share = ' +
            fraction_html('Blocks mined by pool', 'Total observed blocks') + ' × 100</div>'
            '<div class="bm-equation">' + escape(pool.name) + ' = ' +
            fraction_html(str(pool.blocks_mined), str(total)) + ' × 100 = <span class="bm-answer">' + format_percent(pool.share) + '</span></div>'
            '<p>This means ' + escape(pool.name) + ' found approximately ' + format_percent(pool.share) + ' of all blocks in this sample.</p></div>'
            '<div class="bm-step"><h3>2. Combined share of the top ' + str(state.top_count) + ' pools</h3>'
            '<p>Add the block counts of the selected largest pools before dividing by the total.</p><div class="bm-equation">Combined share = ' +
            fraction_html('Blocks mined by selected pools', 'Total observed blocks') + ' × 100</div>'
            '<div class="bm-equation">' + fraction_html(counts, str(total)) + ' × 100 = <span class="bm-answer">' +
            format_percent(state.combined_share) + '</span></div><p>Together, these pools found ' + add_commas(selected_blocks) + ' of the ' + add_commas(total) + ' observed blocks.</p></div>'
            '<div class="bm-step"><h3>3. Compare with your concentration threshold</h3>'
            '<div class="bm-equation">' + format_percent(state.combined_share) + ' − ' + format_percent(state.threshold) +
            ' = <span class="bm-answer">' + f'{difference:+.2f}' + ' percentage points</span></div><p>' + comparison +
            ' This is a measure of observed concentration, not evidence that pools act together.</p>'
            '<small>Calculations use unrounded shares and include unattributed blocks in the total.</small></div></div></section>')


def faq_html() -> str:
    # Define FAQ question-and-answer pairs.
    items = [
        ("What is the purpose of this analyzer?", "It shows how observed Bitcoin blocks are distributed and compares the combined share of the largest pools against a threshold you choose."),
        ("What is a mining pool?", TIP_POOL),
        ("What does the concentration analyzer measure?", "It adds the shares of the largest pools you choose and compares that total with your threshold. It measures how concentrated observed block production is, not ownership or coordinated control."),
        ("What should I enter for the threshold?", "Try 50% to compare the largest pools with half of all observed blocks, or 70% to try the worked example. You can enter any percentage between 0 and 100."),
        ("Does exceeding 50% mean Bitcoin is controlled by one group?", "No. Separate pools may not coordinate, and miners can switch pools. A combined share above 50% is an indicator to investigate, not proof of control."),
        ("Why is the chart called an estimate of hashrate?", "A pool's observed block share approximates its share of mining power. Short samples vary because mining is probabilistic."),
        ("Is the mining dataset live?", "No. This version uses a seven-day snapshot dated December 3, 2026. The Bitcoin price is requested separately on the first dashboard load or when you click Refresh BTC price."),
        ("What does Unknown mean?", "The source could not identify the pool for those blocks. Unknown is included in the denominator but is not ranked as a single pool."),
    ]
    html = '<section class="bm-panel" id="bm-section-faq"><h2>Frequently asked questions</h2>'
    # Create an expandable panel for each FAQ.
    for question, answer in items:
        # Append an expandable question or glossary section.
        html += '<details class="bm-term"><summary>' + escape(question) + '</summary><p>' + escape(answer) + '</p></details>'
    # Append an expandable question or glossary section.
    html += '<details class="bm-term"><summary>More Bitcoin definitions and reading</summary>' + glossary_html(build_glossary()) + '</details>'
    return html + '</section>'


def source_cards_html() -> str:
    return ('<section class="bm-panel"><h2>Sources and documentation</h2>'
            '<p class="bm-hint">Open the original source or its current API response. Current API values may differ from the saved snapshot.</p>'
            '<div class="bm-sources">'
            '<a href="' + SOURCE_URL + '" target="_blank" rel="noopener">Mining dashboard ↗<span>Explore current mining pool statistics.</span></a>'
            '<a href="' + DATA_URL + '" target="_blank" rel="noopener">Mining data API ↗<span>View the current seven-day JSON response.</span></a>'
            '<a href="' + PRICE_URL + '" target="_blank" rel="noopener">Price API ↗<span>View the latest available price response.</span></a></div></section>')


def dashboard(state: State, count_text: str = "", threshold_text: str = "", error: str = "") -> Page:
    """Render all analysis features together, regardless of which action ran."""
    # Create the ranked list of identified pools.
    identified = named_pools(state.pools)
    # Recompute the combined share from the current settings.
    state.combined_share = calculate_combined_share(state.pools, state.top_count)
    # Read the highest-ranked identified pool for the overview.
    top_pool = identified[0]
    # Include all observed blocks in the denominator.
    total = calculate_total_blocks(state.pools)
    # Use stored settings unless invalid input needs to remain visible.
    if not error:
        # Convert the saved pool count to input text.
        count_text = str(state.top_count)
        # Convert the saved threshold to input text.
        threshold_text = str(state.threshold)
    # Compare the combined share to the threshold with rounding tolerance.
    if isclose(state.combined_share, state.threshold, abs_tol=1e-9):
        # Choose the CSS style and comparison wording for the result.
        verdict_class, comparison = 'bm-equal', 'equals'
    # Check whether the selected share exceeds the benchmark.
    elif state.combined_share > state.threshold:
        # Choose the CSS style and comparison wording for the result.
        verdict_class, comparison = 'bm-over', 'exceeds'
    else:
        # Choose the CSS style and comparison wording for the result.
        verdict_class, comparison = 'bm-under', 'is below'
    # Determine the minimum number of ranked pools needed for this threshold.
    needed = pools_needed_to_reach(state.pools, state.threshold)
    # Explain when even all identified pools cannot reach the benchmark.
    if needed == -1:
        # Build the explanatory text about how many pools are required.
        reach = 'No combination of identified pools reaches this threshold.'
    # Explain the special case of a zero benchmark.
    elif needed == 0:
        # Build the explanatory text about how many pools are required.
        reach = 'A 0% threshold is already reached without selecting any pools.'
    else:
        # Build the explanatory text about how many pools are required.
        reach = 'At least ' + plural(needed, 'pool') + ' from the top of the ranking reach this threshold.'
    # Build the introductory section and separate price display.
    hero = ('<section class="bm-hero" id="bm-section-home"><div class="bm-hero-text">'
            '<div class="bm-eyebrow">Bitcoin mining pools</div><h1>Bitcoin Mining Pool Stats &amp; Concentration</h1>'
            '<p>Explore how ' + term_tip('Bitcoin', TIP_BTC) + ' ' + term_tip('blocks', TIP_BLOCK) +
            ' are distributed among ' + term_tip('mining pools', TIP_POOL) + '. Measure ' + term_tip('decentralization', TIP_DECENTRAL) +
            ' by comparing their observed block shares. See which pools find the most blocks and how much of the network’s observed mining activity they account for.</p>' + snapshot_note() + '</div>'
            '<div class="bm-ticker"><span class="bm-lab">₿ Bitcoin / USD</span>'
            '<b id="bm-price-value" data-price="' + str(state.btc_price) + '">' +
            (describe_price(state.btc_price) if state.btc_price > 0 else 'Unavailable') + '</b>' +
            '<span class="bm-hint" id="bm-price-status" role="status">' +
            ('Price retrieved through Drafter.' if state.btc_price > 0 else 'Click Refresh BTC price to request a quote.') + '</span>' +
            '<button id="bm-price-refresh" type="button">Refresh BTC price</button>' +
            '<a id="bm-price-source" href="' + PRICE_URL + '" target="_blank" rel="noopener" style="display:block;font-size:12px">View price source ↗</a></div></section>')
    # Build the four summary statistics displayed above the distribution.
    stats = ('<div class="bm-stats">' + stat_html(add_commas(total), 'Observed blocks') +
             stat_html(str(len(identified)), 'Identified pools') + stat_html(escape(top_pool.name), 'Largest pool · ' + format_percent(top_pool.share)) +
             stat_html(format_percent(calculate_combined_share(state.pools, 3)), 'Top 3 combined share') + '</div>')
    # Start the analyzer with its explanation and worked example.
    controls = [RawHTML('<div id="bm-section-analysis"><h2>Concentration analyzer</h2><p class="bm-hint">Choose how many of the largest pools to study and a percentage to compare them against.</p><p>The <strong>concentration analyzer</strong> adds the block shares of the largest pools you select. It shows whether that group accounts for more or less than your chosen threshold. A high share suggests concentration, not necessarily coordinated control.</p></div>'), RawHTML(concentration_example_html(state.pools))]
    # Display an error message if input validation failed.
    if error:
        # Show the error in the analysis panel, keeping the rest of the dashboard.
        controls.append(RawHTML('<p class="bm-error" role="alert">' + escape(error) + '</p>'))
    # Add the input fields or action buttons to the analyzer.
    controls.append(Row(
        Div(RawHTML('<p>Largest ' + term_tip('mining pools', TIP_POOL) + ' (1–' + str(len(identified)) + ')</p>'), TextBox('top_count', count_text), style_flex='1 1 160px'),
        Div(RawHTML('<p>Concentration ' + term_tip('threshold', TIP_THRESHOLD) + ' (0–100%)</p>'), TextBox('threshold', threshold_text), style_flex='1 1 160px'),
        style_gap='16px', style_flex_wrap='wrap'))
    # Add the input fields or action buttons to the analyzer.
    controls.append(Row(Button('Run analysis', 'analyze'), Button('Reset', 'reset_settings'), style_flex_wrap='wrap'))
    # Restate the actual submitted settings as a question, then show its answer.
    question = concentration_question(state.top_count, state.threshold, total)
    # Treat equality as meeting an at-least threshold.
    meets = state.combined_share >= state.threshold or isclose(state.combined_share, state.threshold, abs_tol=1e-9)
    # Show the current question above the result.
    controls.append(RawHTML('<p class="bm-question"><strong>Your analysis question:</strong> ' + escape(question) + '</p>'))
    # Build the result box with the answer and supporting comparison.
    controls.append(RawHTML('<div class="bm-verdict ' + verdict_class + '"><strong>Top ' + str(state.top_count) + ' combined: ' +
                            format_percent(state.combined_share) + '</strong><p>This ' + comparison + ' your ' + format_percent(state.threshold) +
                            ' threshold. <strong>' + ('Yes, the selected pools meet the threshold.' if meets else 'No, the selected pools do not meet the threshold.') + '</strong> ' + escape(reach) + '</p><span class="bm-hint">Observed concentration is not proof of coordinated control.</span></div>'))
    # Collect the selectable pool names.
    names = [pool.name for pool in state.pools]
    # Locate the selected pool’s record if one exists.
    position = find_pool_index(state.pools, state.selected_pool)
    # Choose a valid default for the dropdown.
    choice = state.selected_pool if position >= 0 else names[0]
    # Build the mining-pool inspection controls.
    inspect = [RawHTML('<h2>Inspect a mining pool</h2><p class="bm-hint">Select a pool to highlight its chart segments and view its details.</p>'),
               Row(SelectBox('selected_pool', names, choice), Button('Inspect pool', 'inspect_pool'), Button('Clear selection', 'clear_selection'), style_gap='8px', style_flex_wrap='wrap')]
    # Show a details panel only when the selection is valid.
    if position >= 0:
        inspect.append(RawHTML(pool_detail_html(state.pools[position], position + 1)))
    # Share consistent inline styling between the two interactive panels.
    panel_style = dict(style_background='#111720', style_border='1px solid #28313e', style_border_radius='10px', style_padding='16px', style_margin='12px 0')
    # Assemble the complete homepage from all panels and retain the state.
    return Page(state, [navigation(True), RawHTML(hero), Link("Price refresh not working? Retry through Drafter", "refresh_price"), RawHTML(stats),
                        RawHTML(distribution_html(state)), Div(*controls, **panel_style), Div(*inspect, **panel_style),
                        RawHTML(math_board_html(state)), RawHTML(faq_html()),
                        RawHTML('<footer class="bm-footer">Bitcoin Mining Pools · Educational project · Seven-day data snapshot</footer>')], js=STABILITY_SCRIPT)


# Register the following function as a Drafter route.
@route
# Handle an initial homepage visit.
def index(state: State, top_count: str = "", threshold: str = "", selected_pool: str = "") -> Page:
    # The browser loads the price separately, without blocking this route.
    # Render the same homepage with the current state.
    return dashboard(state)


# Register the following function as a Drafter route.
@route
# Process submitted inputs, validate them, then display the updated analysis.
def analyze(state: State, top_count: str = "", threshold: str = "", selected_pool: str = "") -> Page:
    try:
        # Parse the pool count as a whole number.
        count = int(str(top_count).strip())
        # Parse the threshold, accepting an optional percent sign.
        limit = float(str(threshold).strip().removesuffix('%').strip())
    # Handle invalid numeric text without crashing the page.
    except ValueError:
        return dashboard(state, str(top_count), str(threshold), 'Enter a whole number of pools and a numeric percentage.')
    # Check that the parsed settings are in range.
    error = validate_inputs(count, limit, state.pools)
    # Display an error message if input validation failed.
    if error:
        return dashboard(state, str(top_count), str(threshold), error)
    # Save the valid new pool count.
    state.top_count = count
    # Save the valid new threshold.
    state.threshold = limit
    # Clear the highlighted pool.
    state.selected_pool = ''
    # Render the same homepage with the current state.
    return dashboard(state)


# Register the following function as a Drafter route.
@route
# Handle a pool selection without leaving the dashboard.
def inspect_pool(state: State, selected_pool: str = "", top_count: str = "", threshold: str = "") -> Page:
    # Save the selected pool only if it is present in the data.
    state.selected_pool = selected_pool if find_pool_index(state.pools, selected_pool) >= 0 else ''
    # Render the same homepage with the current state.
    return dashboard(state)


# Register the following function as a Drafter route.
@route
# Remove the current pool highlight.
def clear_selection(state: State, selected_pool: str = "", top_count: str = "", threshold: str = "") -> Page:
    # Clear the highlighted pool.
    state.selected_pool = ''
    # Render the same homepage with the current state.
    return dashboard(state)


# Register the following function as a Drafter route.
@route
# Restore the original analysis settings.
def reset_settings(state: State, top_count: str = "", threshold: str = "", selected_pool: str = "") -> Page:
    # Restore the default of three largest pools.
    state.top_count = 3
    # Restore the default 50% threshold.
    state.threshold = 50.0
    # Clear the highlighted pool.
    state.selected_pool = ''
    # Render the same homepage with the current state.
    return dashboard(state)


# Register the following function as a Drafter route.
@route
# Request the price again without changing the mining sample.
def refresh_price(state: State, top_count: str = "", threshold: str = "", selected_pool: str = "") -> Page:
    # Native fallback for a browser that cannot execute the price-card script.
    # A manual retry may redraw the dashboard, but normal price updates do not.
    try:
        import json
        try:
            from pyodide.http import open_url
        except ImportError:
            from urllib.request import urlopen
            with urlopen(PRICE_URL, timeout=5) as response:
                data = json.load(response)
        else:
            data = json.loads(open_url(PRICE_URL).read())
        price = float(data['USD'])
        if isfinite(price) and price > 0:
            state.btc_price = price
    except Exception:
        # Leave any previous price intact if the retry fails.
        pass
    return dashboard(state)


# Register the following function as a Drafter route.
@route
# Render project background, methods and sources.
def about(state: State, top_count: str = "", threshold: str = "", selected_pool: str = "") -> Page:
    # Assemble the About page with its documentation and source cards.
    return Page(state, [navigation(False), RawHTML('<section class="bm-panel"><div class="bm-eyebrow">About the project</div>'
        '<h1>Bitcoin Mining Pools &amp; Concentration</h1>''<p>Created by Jemuel Picol for CISC106.</p>'
        # Displays a clickable email address that opens an email draft.
        '<p><a href="mailto:jemuel@udel.edu">jemuel@udel.edu</a></p>'
        + snapshot_note() +
        '<h2>Purpose</h2><p>Make mining concentration easier to understand, especially for visitors unfamiliar with Bitcoin.</p>'
        '<h2>Method</h2><p>We divide each pool’s block count by all observed blocks, including unattributed blocks. The analyzer ranks identified pools and compares the selected largest pools against a user-defined threshold.</p>'
        '<h2>Limitations</h2><p>The saved seven-day sample was supplied in the prior draft and attributed to mempool.space; it was not independently verified by this app. Mining outcomes vary over short periods. Observed block share is not proof of common control. The price is requested from mempool.space, with Coinbase spot price as a backup. It may be unavailable if the browser cannot reach either API.</p></section>'),
        RawHTML(math_board_html(state)), RawHTML(source_cards_html()), RawHTML('<footer class="bm-footer">CISC106 final project · Educational use</footer>')])


# Compatibility routes: old URLs still open the dashboard, without extra screens.
# Register the following function as a Drafter route.
@route
# Keep the old settings URL working by returning the dashboard.
def configure(state: State, top_count: str = "", threshold: str = "", selected_pool: str = "") -> Page:
    # Render the same homepage with the current state.
    return dashboard(state)


# Register the following function as a Drafter route.
@route
# Keep the old results URL working by returning the dashboard.
def results(state: State, top_count: str = "", threshold: str = "", selected_pool: str = "") -> Page:
    # Render the same homepage with the current state.
    return dashboard(state)


# Register the following function as a Drafter route.
@route
# Keep the old guide URL working by returning the dashboard.
def learn(state: State, top_count: str = "", threshold: str = "", selected_pool: str = "") -> Page:
    # Render the same homepage with the current state.
    return dashboard(state)


# ----------------------------------------------------------------------------
# Tests
# ----------------------------------------------------------------------------

def make_test_pools() -> list[MiningPool]:
    """
    Create three small pools (50, 30, and 20 blocks) for testing.
    """
    return [
        # Create this record with its block count, initial share, display color and description.
        MiningPool("A", 50, "Test", 0.0, "a", "#000000", "Test pool"),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("B", 30, "Test", 0.0, "b", "#000000", "Test pool"),
        # Create this record with its block count, initial share, display color and description.
        MiningPool("C", 20, "Test", 0.0, "c", "#000000", "Test pool"),
    ]

# Check the expected result of calculate_total_blocks().
assert_equal(calculate_total_blocks(make_test_pools()), 100)
# Check the expected result of calculate_total_blocks().
assert_equal(calculate_total_blocks([]), 0)

# Create a small predictable test dataset.
test_pools = make_test_pools()
# Calculate test percentages before checking them.
calculate_pool_shares(test_pools)
# Check the expected result of round().
assert_equal(round(test_pools[0].share, 2), 50.0)
# Check the expected result of round().
assert_equal(round(test_pools[1].share, 2), 30.0)
# Check the expected result of round().
assert_equal(round(test_pools[2].share, 2), 20.0)

# Check the expected result of calculate_combined_share().
assert_equal(round(calculate_combined_share(test_pools, 2), 2), 80.0)
# Check the expected result of calculate_combined_share().
assert_equal(round(calculate_combined_share(test_pools, 1), 2), 50.0)
# Check that this computed value or condition matches the expected result.
assert_equal([round(total, 2) for total in calculate_cumulative_shares(test_pools)], [50.0, 80.0, 100.0])

# Check the expected result of pools_needed_to_reach().
assert_equal(pools_needed_to_reach(test_pools, 50.0), 1)
# Check the expected result of pools_needed_to_reach().
assert_equal(pools_needed_to_reach(test_pools, 60.0), 2)
# Check the expected result of pools_needed_to_reach().
assert_equal(pools_needed_to_reach(test_pools, 100.0), 3)

# Check that this computed value or condition matches the expected result.
assert_equal([pool.name for pool in rank_pools([make_test_pools()[2], make_test_pools()[0], make_test_pools()[1]])], ["A", "B", "C"])
# Check the expected result of find_pool_index().
assert_equal(find_pool_index(test_pools, "B"), 1)
# Check the expected result of find_pool_index().
assert_equal(find_pool_index(test_pools, "Z"), -1)

# Check the expected result of allocate_cells().
assert_equal(allocate_cells(test_pools, 10), ["A", "A", "A", "A", "A", "B", "B", "B", "C", "C"])
# Check the expected result of allocate_cells().
assert_equal(allocate_cells([], 10), [])
# Check the expected result of allocate_cells().
assert_equal(len(allocate_cells(rank_pools(build_pools()), MOSAIC_CELLS)), MOSAIC_CELLS)

# Check the expected result of validate_inputs().
assert_equal(validate_inputs(3, 50.0, test_pools), "")
# Check the expected result of validate_inputs().
assert_equal(validate_inputs(0, 50.0, test_pools) != "", True)
# Check the expected result of validate_inputs().
assert_equal(validate_inputs(4, 50.0, test_pools) != "", True)
# Check the expected result of validate_inputs().
assert_equal(validate_inputs(2, 300.0, test_pools) != "", True)
# Check the expected result of validate_inputs().
assert_equal(validate_inputs(2, -1.0, test_pools) != "", True)

# Check the expected result of add_commas().
assert_equal(add_commas(7), "7")
# Check the expected result of add_commas().
assert_equal(add_commas(1000), "1,000")
# Check the expected result of add_commas().
assert_equal(add_commas(93456), "93,456")
# Check the expected result of add_commas().
assert_equal(add_commas(1234567), "1,234,567")
# Check the expected result of describe_price().
assert_equal(describe_price(0.0), "Live price unavailable right now")
# Check the expected result of describe_price().
assert_equal(describe_price(93456.4), "$93,456")
# Check the expected result of format_percent().
assert_equal(format_percent(24.5499), "24.55%")
# Check the expected result of plural().
assert_equal(plural(1, "pool"), "1 pool")
# Check the expected result of plural().
assert_equal(plural(3, "pool"), "3 pools")

# The supplied snapshot: 15 identified pools, 2 unattributed blocks.
assert_equal(len(named_pools(build_pools())), 15)
# Check the expected result of build_pools().
assert_equal(len(build_pools()), 16)
# Check the expected result of calculate_total_blocks().
assert_equal(calculate_total_blocks(build_pools()), 951)
# Check the expected result of pools_needed_to_reach().
assert_equal(pools_needed_to_reach(test_pools, 0.0), 0)
# Check the expected result of validate_inputs().
assert_equal(validate_inputs(2, float("nan"), test_pools) != "", True)
# Check the expected result of validate_inputs().
assert_equal(validate_inputs(2, float("inf"), test_pools) != "", True)
# Check the expected result of allocate_cells().
assert_equal(allocate_cells(test_pools, 0), [])
# Create a fresh copy of the saved data for snapshot tests.
snapshot_test = build_pools()
# Populate the saved snapshot’s percentage fields for testing.
calculate_pool_shares(snapshot_test)
# Check the expected result of calculate_combined_share().
assert_equal(round(calculate_combined_share(snapshot_test, 3), 2), 63.41)
# Check the expected result of pools_needed_to_reach().
assert_equal(pools_needed_to_reach(snapshot_test, 100.0), -1)
# Check the expected result of sum().
assert_equal(round(sum(pool.share for pool in snapshot_test), 8), 100.0)
# Check the expected result of rank_pools().
assert_equal(rank_pools(snapshot_test)[-1].name, UNKNOWN)


# Test the new question and worked example using the saved dataset.
assert_equal(concentration_question(3, 70, 951), "Did the three largest mining pools mine at least 70% of all 951 observed blocks?")
# Check the expected result of concentration_question().
assert_equal(concentration_question(1, 70.5, 951), "Did the largest mining pool mine at least 70.5% of all 951 observed blocks?")
# Check the expected result of concentration_question().
assert_equal(concentration_question(3, 100.0, 951), "Did the three largest mining pools mine at least 100% of all 951 observed blocks?")
# Check that this computed value or condition matches the expected result.
assert_equal("63.41%" in concentration_example_html(snapshot_test), True)
# Check that this computed value or condition matches the expected result.
assert_equal("603" in concentration_example_html(snapshot_test), True)
# Check the expected result of donut_html().
assert_equal(donut_html(snapshot_test, "").count('class="bm-slice"'), 16)
# Check that this computed value or condition matches the expected result.
assert_equal("Foundry USA: 24.50%" in donut_html(snapshot_test, ""), True)


# ----------------------------------------------------------------------------
# Start the website
# ----------------------------------------------------------------------------

# Load the fixed dataset once when starting the app.
starting_pools = build_pools()
# Calculate the percentages before displaying any page.
calculate_pool_shares(starting_pools)
# Sort the startup records into their display order.
starting_pools = rank_pools(starting_pools)

# Start Drafter with the default count, threshold, data, selection and price.
start_server(State(3, 50.0, starting_pools, "",
                   calculate_combined_share(starting_pools, 3), 0.0),
             # Stop the local development server from automatically reloading on file changes.
             use_reloader=False)


