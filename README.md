# vaulttools
MCP &amp; RAG based system for generating and gathering knowledge from Obsidian Vault and Anki cards

# MCP Contract

This project is adapted for `fastmcp>=3.0.0`.

- Read tools return structured data. For scalar and list responses, FastMCP exposes them as wrapped structured output like `{"result": ...}`.
- Mutation tools return a structured status object: `{"ok": true}`.

# Example Responses

`anki_find_notes`

```json
{
  "result": [101, 102, 103]
}
```

`anki_sync`

```json
{
  "ok": true
}
```

`anki_add_card` when creating a new note

```json
{
  "result": 1234567890
}
```

`anki_add_card` when updating an existing note via `note_id`

```json
{
  "ok": true
}
```

# Scheme 
<img width="3771" height="1807" alt="Mermaid Chart - Create complex, visual diagrams with text -2025-11-09-173349" src="https://github.com/user-attachments/assets/da2ac948-cdfb-4a9b-86c0-712e8a523719" />
