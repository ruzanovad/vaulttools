# mcp_anki_server.py
"""
MCP Server для интеграции AnkiConnect с Claude
"""
from mcp.server import Server
from mcp.types import Tool, TextContent
from anki_tools import AnkiTools, AnkiNote
import json

# Создать MCP сервер
server = Server("anki-mcp-server")
anki = AnkiTools()

@server.list_tools()
async def list_tools() -> list[Tool]:
    """Список доступных инструментов"""
    return [
        Tool(
            name="anki_add_card",
            description="Добавить карточку в Anki",
            inputSchema={
                "type": "object",
                "properties": {
                    "deck": {"type": "string", "description": "Название колоды"},
                    "front": {"type": "string", "description": "Лицевая сторона"},
                    "back": {"type": "string", "description": "Обратная сторона"},
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Теги"
                    }
                },
                "required": ["deck", "front", "back"]
            }
        ),
        Tool(
            name="anki_search_cards",
            description="Найти карточки в Anki",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Поисковый запрос (например: 'deck:Python tag:basics')"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="anki_list_decks",
            description="Получить список всех колод",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="anki_get_deck_stats",
            description="Получить статистику по колоде",
            inputSchema={
                "type": "object",
                "properties": {
                    "deck": {"type": "string", "description": "Название колоды"}
                },
                "required": ["deck"]
            }
        ),
        Tool(
            name="anki_generate_cards",
            description="Сгенерировать карточки из текста с помощью AI",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Текст для генерации"},
                    "deck": {"type": "string", "description": "Целевая колода"},
                    "num_cards": {
                        "type": "integer",
                        "description": "Количество карточек",
                        "default": 5
                    },
                    "card_type": {
                        "type": "string",
                        "enum": ["basic", "cloze"],
                        "description": "Тип карточек",
                        "default": "basic"
                    }
                },
                "required": ["text", "deck"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Выполнить инструмент"""
    
    if name == "anki_add_card":
        note = AnkiNote(
            deck_name=arguments["deck"],
            model_name="Basic",
            fields={
                "Front": arguments["front"],
                "Back": arguments["back"]
            },
            tags=arguments.get("tags", [])
        )
        note_id = anki.add_note(note)
        
        return [TextContent(
            type="text",
            text=f"✅ Карточка добавлена с ID: {note_id}"
        )]
    
    elif name == "anki_search_cards":
        notes = anki.find_and_get_notes(arguments["query"])
        
        result = f"Найдено карточек: {len(notes)}\n\n"
        for i, note in enumerate(notes[:10], 1):
            fields = note.get("fields", {})
            front = fields.get("Front", {}).get("value", "N/A")
            result += f"{i}. {front}\n"
        
        return [TextContent(type="text", text=result)]
    
    elif name == "anki_list_decks":
        decks = anki.get_deck_names()
        
        result = f"📚 Колоды ({len(decks)}):\n\n"
        for deck in sorted(decks):
            result += f"  • {deck}\n"
        
        return [TextContent(type="text", text=result)]
    
    elif name == "anki_get_deck_stats":
        stats = anki.get_deck_stats(arguments["deck"])
        note_ids = anki.find_notes(f'deck:"{arguments["deck"]}"')
        
        result = f"📊 Статистика: {arguments['deck']}\n\n"
        result += f"Всего карточек: {len(note_ids)}\n"
        result += f"Новые: {stats.get('new_count', 0)}\n"
        result += f"На изучении: {stats.get('learn_count', 0)}\n"
        result += f"Повторение: {stats.get('review_count', 0)}\n"
        
        return [TextContent(type="text", text=result)]
    
    elif name == "anki_generate_cards":
        # Здесь можно интегрировать SmartCardGenerator
        # или использовать Claude для генерации
        
        return [TextContent(
            type="text",
            text="🤖 Генерация карточек через AI (требуется реализация)"
        )]
    
    else:
        return [TextContent(
            type="text",
            text=f"❌ Неизвестный инструмент: {name}"
        )]

# Запуск сервера
if __name__ == "__main__":
    import asyncio
    from mcp.server.stdio import stdio_server
    
    async def main():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options()
            )
    
    asyncio.run(main())