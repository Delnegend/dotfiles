---
name: interactive-html-visualization
description: Create a self-contained interactive HTML chart, simulation, diagram, or explainer with no build step.
---

# Interactive HTML visualization

Create one HTML file that opens offline in a browser. Inline styles, scripts, and data; use vanilla JavaScript with SVG or Canvas unless the user requests otherwise. Do not use CDN dependencies or runtime data fetches if offline use is required.

Clarify missing data, the intended interaction, or the insight only when necessary. Label sample data clearly. Include only controls that help the reader explore the topic.

Use responsive layout, labeled keyboard-accessible controls, readable contrast, and a caption or legend. Do not rely on color alone. Use pointer events for dragging and `requestAnimationFrame` for animations when appropriate.

Keep editable data in a clearly labeled section. Use an SVG `viewBox` or resize the canvas for responsive rendering. Update sliders on `input`; add reset, filtering, tooltips, or play/pause only when useful. Avoid unnecessary animation work. If the user explicitly permits online dependencies, pin their versions and disclose that offline use will not work.

Test the file in a browser where available: exercise controls, check errors, and inspect narrow and wide layouts. Report what was not tested. Create the requested file, or provide its full contents when no file is requested.
