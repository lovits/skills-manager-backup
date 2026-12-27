---
name: mianjing-review
description: Use when the user studies interview questions from Feishu interview notes and a matching Feishu knowledge-base topic, especially when adding reviewed questions to a topic master document.
---

# Feishu Interview Review

Use this skill for source-grounded interview review from the user's Feishu notes and knowledge base.

## Workflow

1. Find the exact original question in the user's Feishu interview document. Preserve its wording and order; do not invent or silently add questions.
2. Read the relevant knowledge-base material and use it to explain the original question. Keep the question source and technical answer distinct in your reasoning; the saved document does not need a sources section.
3. Maintain one master document per topic, such as `计算机网络面经`. Add each new question as a section in that document rather than creating a separate document per question. Check the existing document before adding content so earlier questions remain intact.
   - Number questions consecutively in document order when the user asks to skip a source question. Omit the skipped question and shift later questions up; preserve source numbering only when the user asks for it.
4. For an existing document, match the current section hierarchy, numbering, and layout from an adjacent complete question. Use the structure below as the default for a new topic master.
   - The document title is the topic name.
   - Each exact interview question is an `H2` heading.
   - Under each question, use `H3` headings for `完整思路` and `经典背诵版`.
   - Write the reasoning as a concise ordered list with the key details preserved. Bold important terms. Use a comparison table when it makes distinctions clearer, such as TCP versus UDP.
   - Split the memorization answer into short numbered or bulleted statements. Bold the core term in each statement; avoid dense paragraphs.
   - Put a gray horizontal divider (`<hr/>`) between question sections.
   - The purpose of any diagram is to support memory and learning: it should help the learner recall the answer and explain it aloud, not merely decorate the document. Choose a list or table when that makes the idea easier to learn. Add a native Feishu whiteboard through Feishu CLI only when a visual makes the key relationship easier to understand and remember; do not force a diagram onto every question.
   - Match the visual to the question: use a flowchart for steps or sequence, a structure diagram for components and their interactions, a comparison table for similarities and differences, a cause-and-effect diagram for problems and remedies, and a relationship or state diagram for cycles and state changes. Keep each visual focused on one core idea, usually 3–6 keyword-labeled nodes or rows, so it can act as a cue for recall rather than a dense copy of the prose. When a whiteboard is included, place it after the answer without a heading that says `流程图`.
   - Keep source verification in working notes. Add a source only in a place the current document already uses for it, and only when it is needed and has not already been mentioned. Omit batch labels, source-question numbers, repeated links, standalone source sections, dates, download metadata, and Excalidraw or hand-drawn diagrams.
5. When updating an existing document, fetch its current blocks first and make targeted edits. Preserve all unrelated questions, comparison tables, and whiteboards. Verify the final heading levels, section order, separators, and number of boards.
6. When the user is doing oral practice, handle one original question at a time. Wait for their attempt before moving to the next question; give feedback and the concise reference answer for the current question first.

## Feishu operations

- Use `lark-cli` as the authenticated user for the user's Feishu documents and wiki.
- Follow the available `lark-doc` workflow for creating or editing the master document and the `lark-whiteboard` workflow for native whiteboards. Do not use draw.io or the Excalidraw Skill for this user's interview-review diagrams.
- Do not delete prior documents unless the user specifically asks. If the user asks to consolidate, create or update the topic master first and delete only the explicitly named documents.
