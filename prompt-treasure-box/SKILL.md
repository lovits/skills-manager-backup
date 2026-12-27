---
name: prompt-treasure-box
description: >-
  Proactively recommend 1–2 useful prompts and let the user decide whether to apply them. Trigger on substantive ambiguity, repeated rework, unclear root causes, design tradeoffs, performance regressions, legacy-code reviews, verifiable acceptance, or claims that need evidence. Also trigger when a project, milestone, or substantial multi-turn task has clearly finished and the work revealed an evidenced, reusable lesson. Recognize these signals even when the user never mentions prompts, skills, or the toolbox. Skip straightforward requests that do not benefit.
---

# Prompt 藏宝箱

The canonical local toolbox is `/Users/qianye/Documents/Codex/2026-11-18/prompt-chatgpt-conversation-6afd4470-8104-83ee-2/outputs/Prompt-Treasure-Box.md`. Read its index and the relevant template. If unavailable, use the bundled [reference copy](references/Prompt-Treasure-Box.md); it may be out of date.

## While working

1. Match the current obstacle to the index. For example, repeated rework suggests P03, an unclear deliverable suggests P01, and a measurable regression suggests P09. Recommend only when applying a template materially helps.
2. Offer a primary option with one sentence on why it fits and what it yields. Add a second only when it addresses a distinct need. Let the user choose or skip. Continue independent work. Apply the selected prompt after the choice, or immediately if already selected or explicitly authorized.
3. Mention an option once per stage. Directly handle simple requests.

## At completion

1. When delivery is verified, a milestone ends, or the user signals closure, use P15 to check the available conversation, changes, and test results for reusable lessons. Complete outstanding work before treating it as done.
2. After reporting the result, show up to three evidenced candidates. Each needs a trigger, next action, scope, verification, and a brief redacted evidence note. Indicate whether it extends an existing prompt or merits a new one. Skip the suggestion if the work yielded no substantive reusable lesson.
3. Let the user choose what to save, unless they already asked to save the lessons directly. On selection, update the canonical local toolbox and its index. If it is unavailable, report that saving failed rather than silently creating a separate version. Report explicitly if saving fails. Consider approved additions when recommending prompts in later matching situations.
