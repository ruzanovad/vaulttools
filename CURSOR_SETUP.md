# Setting up Anki MCP Server in Cursor

This guide will help you configure the Anki MCP server to work with Cursor.

## Prerequisites

1. **Anki Desktop** must be installed and running
2. **AnkiConnect** plugin must be installed in Anki
   - Open Anki → Tools → Add-ons → Get Add-ons
   - Enter code: `2055492159`
   - Restart Anki

## Installation

1. **Install dependencies:**
   ```bash
   cd /home/kaiser/repos/vaulttools
   pip install -e .
   ```

   Or install dependencies manually:
   ```bash
   pip install "requests>=2.31.0" "fastmcp>=3.0.0"
   ```

2. **Verify AnkiConnect is running:**
   ```bash
   # Test if AnkiConnect is accessible
   curl http://localhost:3141 -X POST -H "Content-Type: application/json" -d '{"action":"version","version":6}'
   ```
   You should get a response with version 6.

## Cursor Configuration

1. **Open Cursor Settings:**
   - Press `Cmd/Ctrl + ,` to open settings
   - Or go to: `File → Preferences → Settings`

2. **Navigate to MCP Settings:**
   - Search for "MCP" in settings
   - Or manually edit the settings JSON: `Cmd/Ctrl + Shift + P` → "Preferences: Open User Settings (JSON)"

3. **Add MCP Server Configuration:**

   Add this to your Cursor settings JSON:

   ```json
   {
     "mcp.servers": {
       "anki-mcp-server": {
         "command": "python",
         "args": [
           "/home/kaiser/repos/vaulttools/run_mcp_server.py"
         ],
         "cwd": "/home/kaiser/repos/vaulttools"
       }
     }
   }
   ```

   **Alternative configuration** (using module syntax):

   ```json
   {
     "mcp.servers": {
       "anki-mcp-server": {
         "command": "python",
         "args": [
           "-m",
           "src.mcp_anki_server"
         ],
         "cwd": "/home/kaiser/repos/vaulttools",
         "env": {
           "PYTHONPATH": "/home/kaiser/repos/vaulttools"
         }
       }
     }
   }
   ```

   **Note:** Replace `/home/kaiser/repos/vaulttools` with your actual project path.

4. **Restart Cursor** to load the MCP server configuration.

## Verification

After restarting Cursor:

1. Open the MCP panel (usually accessible via the command palette)
2. You should see "anki-mcp-server" listed
3. Try using one of the Anki tools in a chat:
   - "Check if Anki is connected"
   - "Get all deck names"
   - "Create a new deck called TestDeck"

## Available Tools

The MCP server provides the following tools:

Response format on `fastmcp 3.x`:
- Read tools return structured data.
- Mutation tools return `{"ok": true}`.

### Connection & Sync
- `anki_is_connected` - Check if AnkiConnect is available
- `anki_sync` - Sync with AnkiWeb

### Decks
- `anki_get_deck_names` - Get all deck names
- `anki_get_deck_stats` - Get deck statistics
- `anki_create_deck` - Create a new deck
- `anki_delete_deck` - Delete a deck
- `anki_change_deck` - Move cards to another deck

### Models
- `anki_get_model_names` - Get all model names
- `anki_get_model_field_names` - Get fields for a model
- `anki_create_model` - Create a new card model

### Cards
- `anki_add_card` - Add a single card
- `anki_add_cards` - Add multiple cards
- `anki_update_note_fields` - Update card fields
- `anki_delete_notes` - Delete cards
- `anki_find_notes` - Find cards by query
- `anki_get_note_info` - Get card information
- `anki_search_cards` - Search and get card info

### Tags
- `anki_get_tags` - Get all tags
- `anki_add_tags` - Add tags to cards
- `anki_remove_tags` - Remove tags from cards
- `anki_replace_tags` - Replace tags

### Media
- `anki_store_media_file` - Store media file
- `anki_retrieve_media_file` - Retrieve media file
- `anki_delete_media_file` - Delete media file

### Advanced
- `anki_gui_browse` - Open Anki browser
- `anki_gui_add_cards` - Open add cards window
- `anki_suspend_cards` - Suspend cards
- `anki_unsuspend_cards` - Unsuspend cards
- `anki_are_suspended` - Check if cards are suspended

## Troubleshooting

### Server not connecting
- Make sure Anki is running
- Verify AnkiConnect plugin is installed and enabled
- Check that AnkiConnect is listening on `http://localhost:8765`

### Import errors
- Make sure you've installed the package: `pip install -e .`
- Check that `PYTHONPATH` includes the project root
- Verify all dependencies are installed: `pip install "requests>=2.31.0" "fastmcp>=3.0.0"`

### MCP server not showing in Cursor
- Check Cursor's MCP logs (usually in Output panel)
- Verify the path in settings is correct
- Try using absolute paths instead of relative paths
- Restart Cursor after configuration changes

## Example Usage in Cursor

Once configured, you can use the MCP server in Cursor chat:

```
"Create a new Anki card in the Default deck with front 'What is Python?' and back 'A programming language'"

"Show me all my Anki decks"

"Find all cards with the tag 'python'"

"Add a tag 'important' to card ID 12345"
```

The AI assistant in Cursor will automatically use the available MCP tools to interact with Anki.
