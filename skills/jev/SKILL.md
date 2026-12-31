---
name: jev
description: >
  Use Jev for a typed decision before writing or reading broadly. Covers
  message sizing, routing, review gates, guardrails, citation checks, passage
  filters, scoring, classification, skill choice, and sorting leads, tickets,
  or invoices. Also save a new workflow when the same judgment repeats.
---

# Jev decides. You write.

> **State since 22 Dec 2026 (hm-7cv1n.2):** Clef is off on purpose, the GPUs of gpu-server-1 are rented out since 21 Dec 2026 (hm-8yed2.79.37). Do not call it, and do not use the paid TypeSafe API instead. Use the coded rule or decide yourself, and note `GAP: clef`. The text below applies when Clef is back.

Jev returns a choice, a score, or a yes/no probability. It does not write,
chat, reason through a plan, count, do maths, or compare dates. Those stay
with you. A wrong date or a wrong sum is your bug, not Jev's.

Anything you send leaves this computer and goes to TypeSafe. Do not send
private material unless the user just asked you to sort that material. The
message router stays off until they turn it on.

The API key stays in `TYPESAFE_API_KEY` or in Vault. Never print it.

## Confidence

Act on `choice`, `noul`, or `score`. If `unsure` is true, or confidence is
under 0.60, or a noul is near 0.5, you make the call. Put that item in a
"check these" pile. Do not invent a tighter threshold than the history supports.

If a Jev tool returns `skipped`, continue as if Jev were not there. Do not
retry in a loop and do not block the user.

## Router

Cursor cannot switch the chat model from a tool result. The closest honest
behavior is a note plus your own next step.

At the start of a user message, call `jev_router` with that message.

- `skipped` with `router_off` or `short_reply`: continue normally.
- `hand_off` true and size `tiny`: do the small edit yourself, no broad search.
- `everyday`: one focused change.
- `large` or `hardest`: then search and edit as usual.
- `hand_off` false: decide yourself.

`/jev on` calls `jev_router_set` true. `/jev off` sets it false. `/jev status`
calls `jev_status`. Leave it off for private work. While it is on, message
text is sent to TypeSafe.

## Sorting a pile

Call `jev_sort` with `kind` of `lead`, `ticket`, or `invoice`. Pass the texts
as a JSON list. It asks the three questions for that kind, ten items at a
time, in one Jev request per item.

Draft replies only for the hot leads or the tickets due today. For invoices,
put the riskiest first and say why. Nothing is paid, rejected, or sent on
Jev's word alone. You still check amounts and dates.

## Other workflows

`jev_list_workflows` shows the arguments. The built-in set is triage,
size_message, route_intent, should_review, guardrail, check_citation,
filter_passage, score_rubric, pick_option, classify, extract_span, pick_skill,
sort_lead, sort_ticket, and sort_invoice.

`pick_skill` takes `options_json.skills` as a list of `{name, description}`.
A Choice accepts at most 255 options, so `pick_skill` can take at most 254
named skills plus `none`. A Score accepts at most 10 levels. A larger list is
rejected. Under 0.60 confidence, you choose the skill.

## Grow it

When the same judgment shows up twice, `jev_add_workflow` saves the questions.
Later sessions run the name with `jev_run`. Read `jev_history` before changing
a question that is already in use.
