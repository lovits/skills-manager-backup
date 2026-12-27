---
name: agent-paper-archival
description: Incrementally monitor the designated Agent-paper sources, archive only verified papers, and keep the Obsidian graph and state file consistent.
argument-hint: "[source run or paper identifier]"
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash, Browser
---

# Agent paper archival

## When to use

Use for the recurring `/Users/qianye/Downloads/毕业设计` workflow that checks the configured Bilibili and Xiaohongshu sources, downloads eligible Agent papers to `/Users/qianye/Downloads/Agent`, writes or updates Obsidian notes, and maintains the monitoring state. Do not use to infer source metadata from search snippets or titles, or to make a broad literature survey.

## Inputs and context

1. Read `/Users/qianye/Downloads/Agent/.agent-bilibili-monitor.json` before browsing; it is the idempotency record for source item IDs, paper IDs, PDF paths, note paths, and pending items.
2. For the separate `agent-obsidian` publication-gated workflow, check `/Users/qianye/.codex/automations/agent-obsidian/automation.toml` and the audit/checkpoint files before acting; do not confuse it with the older `agent` workflow. Check the existing note library at `/Users/qianye/Downloads/Agent/论文精读/AI Agent && LLM Post-training` and the automation guidance at `/Users/qianye/.codex/automations/agent/automation.toml`.
3. Reuse an already logged-in local Chrome session if the source requires login; do not treat an isolated-browser login wall as evidence of no updates.

## Procedure

1. Check only the configured source accounts. For `agent-obsidian`, discovery is limited to the specified Xiaohongshu/Bilibili accounts; Daily arXiv was removed. Official sites are for verification and full text, not additional discovery. Never advance a failed source cursor. Classify each unseen source item as eligible, irrelevant, or pending; record the exact item ID and visible publication-time precision.
2. Screen every qualifying new source post without a 3–5-paper cap; distinguish source-post date from paper publication date. For `agent-obsidian`, first require the specified Agent research scope and independently verified formal CCF A full-paper acceptance/publication or the exact current user journal whitelist (see `.agent-source-preferences.json`); insufficient evidence stays pending. For every eligible paper, cross-check title, authors, arXiv/DOI, version, venue, and source evidence. Download only a lawful public version and use a version-specific filename; do not overwrite a different existing version.
3. Validate the PDF with metadata/text extraction plus critical-page rendering when parsers warn. Record page count and, where useful, SHA-256.
4. Read the full paper before calling a note a full reading; record the exact version and page anchors for methods, equations, experiments, figures, ablations, and limitations. Excerpt-only notes must remain marked pending. Create or update the paper note with frontmatter, page/section/table/figure anchors for claims and numbers, methods, experiment boundaries, limitations, and source links. Separate paper evidence from a source post's wording.
5. Build semantic bidirectional Wiki links to real existing notes. Prefer method, task, baseline, dataset, training paradigm, and research-lineage relationships. Update duplicate/existing notes too; reject dangling, duplicate, or forced links.
6. Update the JSON state only after successful paper/note validation. Keep inaccessible source metadata in `pendingPapers` with a concrete reason; re-check it on later runs.
7. For the existing library audit, read `.download-records/2026-11-15-full-library-audit.json` and `.download-records/2026-11-18-verification-reading-progress.json`; as of 2026-12-06, 66 note/PDF pairs were verified and the specified reading batch was completed; 249 of 281 reviewed cases lacked qualifying publication evidence and remained outside the library. These are historical counts: refresh the checkpoint, track publication checks and full reads separately, and assert the qualified IDs equal both graph and index IDs. Recheck page references after PDF version changes.
8. Report newly archived papers, precise source metadata, graph relationships, absolute paths of existing modified notes, pending items, and validation results.

## Efficiency plan

- Start from the state file to avoid reprocessing. Search the note library before opening unrelated files.
- Use canonical paper metadata before spending time on notes. Cache verified identifiers and source IDs in state.
- For browser trouble, use bounded recovery on the same Chrome session; try visible-DOM inspection/clicking before giving up. Stop and mark pending when an ID/link/time cannot be verified.

## Pitfalls and fixes

- Login wall or one browser timeout -> do not write “no updates” and do not invent `itemId`, permanent URL, or exact time. Reuse the bound local Chrome session, retry through visible DOM, otherwise retain pending status and reason.
- Poppler `Unterminated string`, dictionary, or font warnings -> do not call the PDF corrupt solely from warnings. Combine `pdfinfo`, `pdftotext -layout`, and `pdftoppm` of key pages.
- Apparent semantic similarity -> never create a Wiki link unless the target Markdown exists and the relationship can be stated concretely.
- Cross-role planning agreement -> do not present it as proof of real feasibility; treat it as a heuristic until external evidence supports it.

## Verification checklist

- State JSON parses and reflects processed/pending items accurately.
- Canonical paper version, authors, venue, and PDF identity match the source evidence.
- Note frontmatter and page/table/figure anchors are present for key claims.
- All new Wiki links resolve, are bidirectional when intended, and no duplicate/forced links were added.
- Report distinguishes verified metadata, pending source metadata, and irrelevant source items.
