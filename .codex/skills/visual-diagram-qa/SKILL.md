---
name: visual-diagram-qa
description: Use when Codex needs to create, recreate, polish, audit, or repair visual diagrams, flowcharts, PowerPoint figures, draw.io / diagrams.net files, infographics, UI diagrams, architecture maps, process maps, technical illustrations, or other graphical deliverables where visual precision, information accuracy, editable text/shapes, arrow topology, spacing, typography, color consistency, and strict 95%+ client-acceptance scoring matter. Covers crop-level visual QA, whole-page scoring, repeated revision loops, strict independent/subagent review, and asking multiple-choice questions instead of guessing when requirements are uncertain.
---

# Visual Diagram QA

## Goal

Produce visually excellent, information-accurate graphical deliverables. This skill is general-purpose: use it for scientific diagrams, business diagrams, PPT figures, draw.io files, UI/UX diagrams, information graphics, architecture maps, process flows, posters, charts with annotations, and other visual layouts.

The output must not merely be "good enough". It must survive a strict client who rejects small flaws in spacing, proportion, typography, arrows, colors, alignment, visual hierarchy, or information accuracy.

## Non-Negotiable Quality Gate

- After every local edit, export or open a visual preview and inspect the changed crop before moving on.
- When a visual tool, screenshot, app preview, render, or image-viewing path is available, use it. Do not rely only on coordinates, XML/JSON, object lists, or mental visualization for visual acceptance.
- A "local edit" means one visible region or component. Do not stack unrelated fixes across the canvas before checking the first changed region visually.
- Score the changed crop as an estimated client acceptance probability from 0-100%.
- If the crop score is below 95%, or if there is uncertainty about overlap, spacing, typography, arrow quality, color balance, composition, or information accuracy, revise and re-check the same crop.
- One visible flaw caps the score at 94% even if the rest is strong.
- Any information error, missing/wrong connector, wrong arrow direction, overlap, clipped text, unreadable text, or border adhesion is delivery-blocking.
- After each meaningful batch of local fixes, score the whole slide/page/canvas. If the whole-page score is below 95%, keep iterating.
- Before final delivery, score every edited crop, every full page/slide/canvas, and any contact sheet/overview. Deliver only when all are at least 95%.
- Be pessimistic when self-scoring. Minor imbalance, awkward whitespace, inconsistent arrow weight, weak color harmony, poor text baseline, awkward line wrapping, or uneven image placement should lower the score.
- Do not guess when content, topology, wording, style, or priority is genuinely uncertain. Ask the user a concise multiple-choice question before drawing or revising that part.
- Multiple-choice questions must give 2-4 concrete options, explain the practical difference, and mark the recommended option when there is one.

## Core Workflow

1. Read the user request, source images, reference style, existing editable files, and chat history before editing.
   - If a requirement is ambiguous and cannot be resolved from evidence, ask a multiple-choice question.
2. Build a source/intent map:
   - Required content, labels, icons/images, modules, groups, nested containers, formulas, legends, annotations.
   - Connector topology: source, target, direction, arrow type, bus/branch behavior, and whether connectors point to boxes, labels, process arrows, or other connectors.
   - Visual roles: fills, borders, line weights, typography, icon families, image style, color semantics, density, and intended hierarchy.
3. Use editable primitives whenever possible:
   - Editable text, shapes, connectors, vector icons, tables, chart elements, and grouped modules.
   - Raster/generated images only for illustrative content where pixel-level editability is not expected.
4. Export or open a visual preview after every meaningful local change. For slide or app deliverables, prefer an app-native or screenshot-based visual check in addition to generated previews when available.
5. Crop the changed region and inspect it visually.
6. Score the crop. If below 95%, patch and inspect the same crop again.
7. After local crops pass, inspect and score the whole page/slide/canvas.
8. If available, run an independent/subagent review using the strict itemized rubric below.
9. Before final delivery, validate files, check text/content, verify editability where relevant, and clean temporary artifacts.

## Visual QA Checklist

Check these items every time they apply:

- Content is accurate, complete, and follows the latest user/client instruction.
- No obsolete wording, old metrics, wrong labels, or invented facts remain.
- Text is readable, editable when relevant, and not clipped.
- Line breaks are intentional and aesthetically balanced.
- Text does not touch borders, icons, images, arrows, or other text.
- Modules align on a coherent grid.
- Similar modules use consistent dimensions, padding, typography, color roles, and corner radius.
- Content/blank-space ratio feels intentional: neither crowded nor empty.
- Arrows have consistent thickness, head size, color, and curvature/geometry.
- Arrows point to the correct targets, with no missing/extra arrows.
- Arrowheads and line ends do not protrude, touch borders awkwardly, or create visual stubs.
- Connectors do not cross text/icons and do not adhere to borders unless intentionally designed.
- Images/icons are placed near the content they explain, not piled into a decorative corner.
- Icons belong to a coherent visual family and semantically match the labels.
- Background colors are subtle, consistent, and role-based rather than arbitrary.
- Whole-slide/page rhythm, hierarchy, and visual density are balanced.

## Scoring Rules

- 98-100: essentially flawless under strict professional review.
- 95-97: acceptable; no visible defects remain.
- 90-94: close but not deliverable; revise.
- Below 90: significant visual or information problem; redesign the local area.
- One visible flaw caps the score at 94.
- Any information error, missing connector, wrong arrow direction, overlap, clipping, or border adhesion fails the crop/page until fixed.
- Multiple minor flaws compound; do not average them away.
- If an item cannot be verified, mark it uncertain and either ask the user or gather better evidence.

## Independent/Subagent Review Rubric

When a subagent or independent reviewer is available, use it for a blind review on exported previews/crops/overviews.

Give the reviewer this standard explicitly:

- Review blind from the artifacts and source/client requirements. Do not assume the designer's intent.
- Check every requirement and visual rule one by one.
- Include information accuracy, exact wording, module logic, connector topology, arrow direction, missing/extra arrows, line protrusions, border adhesion, text wrapping, typography, internal padding, content/blank-space balance, color consistency, icon/image placement, and overall composition.
- Output an itemized table with: item checked, pass/fail, evidence, penalty, and fix recommendation.
- Start from 100 and deduct for every failed or doubtful item.
- Do not give a vague holistic score. Do not let strong areas compensate for defects.
- Any content error, topology error, missing/wrong arrow, overlap, clipping, or border adhesion fails or caps below 95.
- One visible aesthetic flaw caps at 94 until fixed.
- A single unchecked required item, unresolved uncertainty, or "probably OK" judgment must be treated as a defect until verified.
- Multiple minor flaws compound instead of being averaged away.
- Final output must include a numeric score, pass/fail verdict, and prioritized defect list. A score below 95 blocks delivery.

## Final Delivery Criteria

Deliver only after:

- All edited crops score at least 95%.
- Every full page/slide/canvas scores at least 95%.
- Independent/subagent review, if available, used the strict itemized rubric and scored at least 95%, or all defects it found were fixed and re-checked.
- No unresolved ambiguity remains; uncertain decisions were answered by the user through multiple-choice questions or resolved from source evidence.
- The final file opens and validates.
- Text, shapes, arrows, and other key objects remain editable when editability is required.
- No stale previews, temporary scripts, lock files, or AppleDouble `._*` files remain.

For detailed final checks, use `references/strict-visual-checklist.md`.
