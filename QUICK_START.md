# Quick Start: Using Anki MCP Server in Cursor

## 1. Install Dependencies

```bash
cd /home/kaiser/repos/vaulttools
pip install "requests>=2.31.0" "fastmcp>=3.0.0"
```

## 2. Ensure AnkiConnect is Running

- Install AnkiConnect plugin in Anki (Add-on code: `2055492159`)
- Make sure Anki is running

## 3. Configure Cursor

Open Cursor Settings (JSON) and add:

```json
{
  "mcp.servers": {
    "anki-mcp-server": {
      "command": "python",
      "args": ["/home/kaiser/repos/vaulttools/run_mcp_server.py"],
      "cwd": "/home/kaiser/repos/vaulttools"
    }
  }
}
```

**Important:** Update the path to match your actual project location!

## 4. Restart Cursor

After adding the configuration, restart Cursor completely.

## 5. Test It

In Cursor chat, try:
- "Check if Anki is connected"
- "List all my Anki decks"
- "Create a new deck called TestDeck"

## MCP Response Format

- Read tools return data as structured output.
- Mutation tools such as `anki_sync`, `anki_delete_deck`, `anki_add_tags`, and `anki_suspend_cards` return `{"ok": true}`.

For detailed instructions, see [CURSOR_SETUP.md](CURSOR_SETUP.md)
