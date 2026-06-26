# Strict Visual Checklist

Use this checklist for any visual deliverable: diagrams, flowcharts, PPT figures, UI diagrams, information graphics, process maps, architecture maps, and annotated charts.

## Source And Intent

- Confirm latest user/client instructions.
- Identify required content and forbidden/obsolete content.
- Ask a multiple-choice question for unclear content, style, topology, priority, or wording.
- Map modules, labels, icons/images, arrows, annotations, legends, and hierarchy.
- For each requirement, mark it verified from evidence, answered by the user, or unresolved. Unresolved requirements block delivery.

## Information Accuracy

- Every label and metric is accurate.
- No old requirement remains after a newer instruction supersedes it.
- No facts are invented to make a layout prettier.
- Abbreviations, units, capitalization, and terminology are consistent.

## Layout And Spacing

- No overlap, clipping, or text/border collision.
- Similar modules align and use consistent dimensions.
- Padding is balanced inside every container.
- Blank space is intentional, not accidental.
- Dense areas remain readable at the final size.
- Text baselines and line breaks look deliberate.

## Arrows And Lines

- Every expected connector exists.
- No extra connector is introduced.
- Arrow direction and endpoint are correct.
- Line weight, arrowhead size, and color are consistent.
- Lines do not protrude or create tiny stubs.
- Connectors do not adhere to borders or pass through text/icons.

## Color, Typography, And Assets

- Colors are role-based and harmonious.
- Font hierarchy is clear and consistent.
- Icons/images support nearby content and are not piled decoratively.
- Icon style is coherent.
- Images are sharp enough and properly cropped.

## Strict Scoring

- Every local crop must score at least 95%.
- Every full page/slide/canvas must score at least 95%.
- Use actual visual inspection whenever a screenshot/render/app preview is possible; code-level inspection alone is not enough.
- Check after each local region edit before moving to unrelated regions.
- One visible flaw caps the score at 94.
- Information error, missing/wrong arrow, overlap, clipping, border adhesion, or connector/text collision is an automatic fail until fixed.
- Subagent scoring must be itemized: each requirement checked, pass/fail evidence, penalty, and fix recommendation.
- Subagents must deduct for every failed, doubtful, or unverified item; one serious failed item blocks approval regardless of the average.
- A subagent score below 95 blocks delivery.

## Final Gate

Do not deliver if any of these remain:

- Unresolved uncertainty that should have been asked as a multiple-choice question.
- Stale preview after editing.
- Unopened/unverified final file.
- Temporary files, lock files, or `._*` AppleDouble files.
