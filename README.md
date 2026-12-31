# Jev for Cursor

Jev makes the fast decision. Cursor writes.

This plugin sends text and typed questions to [TypeSafe Jev](https://docs.typesafe.ai) and returns a choice, a score, or a yes/no probability. Output tokens are free. Input is priced by TypeSafe, about $0.042 per million tokens. The message router is **off** until you turn it on, because message text leaves your computer.

Cursor cannot switch the chat model from a hook. The router returns a size. The agent follows it. That is the closest thing that actually works.

## Install

```bash
agent plugin marketplace add https://github.com/thanakijwanavit/cursor-jev
```

Then install **jev** from `/plugins`.

Set a key from [console.typesafe.ai](https://console.typesafe.ai):

```bash
export TYPESAFE_API_KEY="your-key"
```

Or store the value in Vault at `cursor/data/TYPESAFE_API_KEY` and keep a read-only token in the macOS Keychain under `VAULT_JEV_DOCONNECT`. The server never prints the key.

Reload MCP servers after install.

## Use it

| You say | What runs |
|---|---|
| `/jev on` | Router starts sizing messages |
| `/jev off` | Router stops |
| `/jev status` | Counts per size, and cost |
| "use Jev to sort these" | `jev_sort` for leads, tickets, or invoices |

Under 0.60 confidence, the agent decides. A slow call or a missing key is skipped, and the agent continues.

Jev does not write, count, or compare dates. It does not pay an invoice or send a reply. You do.

## Workflows

`triage`, `size_message`, `route_intent`, `should_review`, `guardrail`, `check_citation`, `filter_passage`, `score_rubric`, `pick_option`, `classify`, `extract_span`, `pick_skill`, `sort_lead`, `sort_ticket`, `sort_invoice`.

A Choice accepts at most 255 options, including `none` or `other`. A Score accepts at most 10 levels. The plugin rejects a larger list instead of dropping items or sending a request the API will refuse.

`jev_add_workflow` saves another one in `~/.config/cursor-jev/`. `jev_history` stores the decision and the cost, not the message text and not the key.

## Develop

```bash
uv run --with 'mcp>=1.9,<2' python server.py
python3 -m unittest discover -s tests -v
```
