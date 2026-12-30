---
name: make-google-doc
description: Lay out an approved draft in Google Docs using a supplied style or template, then check the result. Use for a new Doc or a specifically requested update to an existing one.
---

# Make a Google Doc

## Inputs

Start with the approved text, a title, the requested destination and any template or style preferences. In quills, use `styles/google-doc.md` for any preferences the reader has filled in. Preserve the wording unless editing is part of the request.

## Requires

Creating a Doc needs an authorised Google Docs connection with write access. Check the account, folder, document, tab and who can see the destination before writing. If access is missing, offer a local Markdown preview, list the layout choices and say what remains undone.

## Method

1. Match the supplied template where possible. If asked to use it for a new Doc, work on a copy. Use the account’s default styles for unspecified choices.
2. Use native headings, lists, links and tables. Keep the source order. If page numbers are requested, use a paged document with a native page number field if supported.
3. For an existing Doc, confine edits to the agreed section. If another edit has arrived since you read it, reconcile it before writing.
4. Read back the finished text, headings, links, list items and table cells. Compare them with the source and check style settings against the request. Inspect the page layout if a preview is available.

## Outputs and checks

Return the link, what you verified and any remaining checks. If the tool cannot insert page numbers or inspect page breaks, say so. Never type a fixed number in place of a page field. Leave sharing settings alone and send no messages.
