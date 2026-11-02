# Project status logging

**Date:** 2026-11-01  
**POC:** Harshul Jain  
**TL;DR:** Use the shared Notion “Research - Conflicts” project and its existing “My Work Items” tasks for status. Update existing rows where they match; do not duplicate or treat harness output as research results.

## Current Notion record

The shared project is **Research - Conflicts**. Its board is filtered to this project. An existing task, **Seed data + pipeline + Annotation App**, is marked In Progress. The row contains both general pipeline and app work; keep it as the historical task and use separate, clearly scoped tasks for the newly agreed cross-paradigm and HL-Conflict work.

## Logging rules

- Record concrete changes, blockers, and the next action, with a date.
- Mark code/setup checks as **smoke tests** or **harness checks**, never as study findings.
- Do not paste placeholder metrics, unvalidated seed results, credentials, tokens, or sensitive annotation data into Notion.
- Reuse an existing task if the title/scope matches; do not create duplicate rows on each update.
- Update a status only after confirming the corresponding work is actually done or in progress.
- Link code/docs by their repository path or URL; Notion is the coordination log, while Git and versioned files remain the project record.

## Initial status recorded 2026-11-01

- Completed: cross-paradigm CPU seed smoke test with 15 authored passages and 8 seed questions generated into a temporary directory; default no-retrieval, generic-RAG, and paradigm-aware runners completed. Temporary outputs were deleted. This verifies the harness can execute only.
- Next: confirm text-first scope; construct a small source-verified pilot; validate scoring and freeze a grouped split; then run controlled comparisons.
- Parallel gate: review the HL-Conflict seed audit and decide whether a distinct benchmark paper is warranted. No physician annotation or large-scale curation has started.