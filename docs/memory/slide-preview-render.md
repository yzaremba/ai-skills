# Render a slide preview in a window 87px taller, then crop

**Recorded:** 2026-12-01, sprint 08
**Roles:** the implementer who changes a slide; the reviewer who compares its preview

## What

Headless Chrome shows the window's height less 87px. To get a preview of a given height, render the slide in a window 87px taller and crop the image to the top rows: for a 1360x1229 preview, a 1360x1316 window cropped to 1229 rows. Render once, and compare the result with the earlier preview by eye.

## Why

A preview rendered at the target height comes out cut off at the bottom. Sprint 08 re-rendered the previews in P4.5 and again in P5.5, and worked the offset out the first time.

## When it applies

Changing `docs/prd-implementation-slide.html` or `docs/roles-framework-slide.html`, each of which has a `-preview.png` beside it that is rendered again with the change.
