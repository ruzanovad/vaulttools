"""
Tests for AnkiTools class
"""
import asyncio
import importlib
import json
import sys
import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from src.anki import AnkiTools, AnkiNote, AnkiConnectError


class TestAnkiTools:
    """Test suite for AnkiTools class"""
    
    @pytest.fixture
    def anki_tools(self):
        """Create AnkiTools instance for testing"""
        return AnkiTools(url="http://localhost:8765", timeout=30)
    
    @pytest.fixture
    def mock_response_success(self):
        """Mock successful API response"""
        mock = Mock()
        mock.json.return_value = {"result": None, "error": None}
        mock.raise_for_status.return_value = None
        return mock
    
    @pytest.fixture
    def mock_response_with_result(self):
        """Mock API response with result"""
        def _create_mock(result_value):
            mock = Mock()
            mock.json.return_value = {"result": result_value, "error": None}
            mock.raise_for_status.return_value = None
            return mock
        return _create_mock
    
    # === ПРОВЕРКА ПОДКЛЮЧЕНИЯ ===
    
    def test_is_connected_success(self, anki_tools, mock_response_with_result):
        """Test successful connection check"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(6)
            assert anki_tools.is_connected() is True
    
    def test_is_connected_wrong_version(self, anki_tools, mock_response_with_result):
        """Test connection check with wrong version"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(5)
            assert anki_tools.is_connected() is False
    
    def test_is_connected_failure(self, anki_tools):
        """Test connection check when AnkiConnect is unavailable"""
        with patch('requests.post') as mock_post:
            mock_post.side_effect = requests.exceptions.RequestException("Connection failed")
            assert anki_tools.is_connected() is False
    
    def test_sync(self, anki_tools, mock_response_success):
        """Test sync operation"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.sync()
            assert result is None
            mock_post.assert_called_once()
    
    # === РАБОТА С КОЛОДАМИ ===
    
    def test_get_deck_names(self, anki_tools, mock_response_with_result):
        """Test getting deck names"""
        expected_decks = ["Default", "Python", "Math"]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected_decks)
            result = anki_tools.get_deck_names()
            assert result == expected_decks
    
    def test_get_deck_stats(self, anki_tools, mock_response_with_result):
        """Test getting deck statistics"""
        expected_stats = {
            "new_count": 10,
            "learn_count": 5,
            "review_count": 20
        }
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected_stats)
            result = anki_tools.get_deck_stats("Default")
            assert result == expected_stats
    
    def test_create_deck(self, anki_tools, mock_response_with_result):
        """Test creating a deck"""
        deck_id = 12345
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(deck_id)
            result = anki_tools.create_deck("TestDeck")
            assert result == deck_id
    
    def test_delete_deck(self, anki_tools, mock_response_success):
        """Test deleting a deck"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.delete_deck("TestDeck", cards_too=True)
            assert result is None
    
    def test_change_deck(self, anki_tools, mock_response_success):
        """Test changing card deck"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.change_deck([1, 2, 3], "NewDeck")
            assert result is None
    
    # === РАБОТА С МОДЕЛЯМИ ===
    
    def test_get_model_names(self, anki_tools, mock_response_with_result):
        """Test getting model names"""
        expected_models = ["Basic", "Basic (and reversed card)", "Cloze"]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected_models)
            result = anki_tools.get_model_names()
            assert result == expected_models
    
    def test_get_model_field_names(self, anki_tools, mock_response_with_result):
        """Test getting model field names"""
        expected_fields = ["Front", "Back"]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected_fields)
            result = anki_tools.get_model_field_names("Basic")
            assert result == expected_fields
    
    def test_create_model(self, anki_tools, mock_response_with_result):
        """Test creating a model"""
        model_id = 67890
        fields = ["Front", "Back"]
        templates = [{"Front": "{{Front}}", "Back": "{{Back}}"}]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(model_id)
            result = anki_tools.create_model("CustomModel", fields, templates)
            assert result == model_id
    
    # === СОЗДАНИЕ И ИЗМЕНЕНИЕ КАРТОЧЕК ===
    
    def test_add_note(self, anki_tools, mock_response_with_result):
        """Test adding a single note"""
        note_id = 11111
        note = AnkiNote(
            deck_name="TestDeck",
            model_name="Basic",
            fields={"Front": "Question", "Back": "Answer"},
            tags=["test"]
        )
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(note_id)
            result = anki_tools.add_note(note)
            assert result == note_id
    
    def test_add_notes(self, anki_tools, mock_response_with_result):
        """Test adding multiple notes"""
        note_ids = [11111, 22222, 33333]
        notes = [
            AnkiNote(
                deck_name="TestDeck",
                model_name="Basic",
                fields={"Front": f"Q{i}", "Back": f"A{i}"},
                tags=["test"]
            )
            for i in range(3)
        ]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(note_ids)
            result = anki_tools.add_notes(notes)
            assert result == note_ids
    
    def test_update_note_fields(self, anki_tools, mock_response_success):
        """Test updating note fields"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.update_note_fields(
                12345,
                {"Front": "Updated Question", "Back": "Updated Answer"}
            )
            assert result is None
    
    def test_delete_notes(self, anki_tools, mock_response_success):
        """Test deleting notes"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.delete_notes([1, 2, 3])
            assert result is None
    
    # === ПОИСК КАРТОЧЕК ===
    
    def test_find_notes(self, anki_tools, mock_response_with_result):
        """Test finding notes by query"""
        expected_ids = [1, 2, 3, 4, 5]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected_ids)
            result = anki_tools.find_notes("deck:Default")
            assert result == expected_ids
    
    def test_get_note_info(self, anki_tools, mock_response_with_result):
        """Test getting note information"""
        expected_info = [
            {
                "noteId": 1,
                "fields": {"Front": {"value": "Q1"}, "Back": {"value": "A1"}},
                "tags": ["test"]
            }
        ]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected_info)
            result = anki_tools.get_note_info([1])
            assert result == expected_info
    
    def test_find_and_get_notes(self, anki_tools, mock_response_with_result):
        """Test finding and getting notes"""
        note_ids = [1, 2, 3]
        note_info = [
            {
                "noteId": i,
                "fields": {"Front": {"value": f"Q{i}"}, "Back": {"value": f"A{i}"}},
                "tags": ["test"]
            }
            for i in note_ids
        ]
        with patch('requests.post') as mock_post:
            # First call returns note IDs, second returns note info
            mock_post.side_effect = [
                mock_response_with_result(note_ids),
                mock_response_with_result(note_info)
            ]
            result = anki_tools.find_and_get_notes("tag:test")
            assert len(result) == 3
            assert result == note_info
    
    def test_find_and_get_notes_empty(self, anki_tools, mock_response_with_result):
        """Test finding notes when none are found"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result([])
            result = anki_tools.find_and_get_notes("deck:NonExistent")
            assert result == []
    
    # === РАБОТА С ТЕГАМИ ===
    
    def test_get_tags(self, anki_tools, mock_response_with_result):
        """Test getting all tags"""
        expected_tags = ["python", "math", "test"]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected_tags)
            result = anki_tools.get_tags()
            assert result == expected_tags
    
    def test_add_tags(self, anki_tools, mock_response_success):
        """Test adding tags to notes"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.add_tags([1, 2, 3], ["important", "review"])
            assert result is None
    
    def test_remove_tags(self, anki_tools, mock_response_success):
        """Test removing tags from notes"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.remove_tags([1, 2, 3], ["old", "deprecated"])
            assert result is None
    
    def test_replace_tags(self, anki_tools, mock_response_success):
        """Test replacing tags"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.replace_tags([1, 2, 3], "old_tag", "new_tag")
            assert result is None
    
    # === РАБОТА С МЕДИАФАЙЛАМИ ===
    
    def test_store_media_file(self, anki_tools, mock_response_success):
        """Test storing media file"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.store_media_file("test.jpg", "base64data")
            assert result is None
    
    def test_retrieve_media_file(self, anki_tools, mock_response_with_result):
        """Test retrieving media file"""
        expected_data = "base64encodeddata"
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected_data)
            result = anki_tools.retrieve_media_file("test.jpg")
            assert result == expected_data
    
    def test_delete_media_file(self, anki_tools, mock_response_success):
        """Test deleting media file"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.delete_media_file("test.jpg")
            assert result is None
    
    # === РАСШИРЕННЫЕ ФУНКЦИИ ===
    
    def test_gui_browse(self, anki_tools, mock_response_success):
        """Test GUI browse"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.gui_browse("deck:Default")
            assert result is None
    
    def test_gui_add_cards_with_note(self, anki_tools, mock_response_success):
        """Test GUI add cards with note"""
        note = AnkiNote(
            deck_name="TestDeck",
            model_name="Basic",
            fields={"Front": "Q", "Back": "A"},
            tags=["test"]
        )
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.gui_add_cards(note)
            assert result is None
    
    def test_gui_add_cards_without_note(self, anki_tools, mock_response_success):
        """Test GUI add cards without note"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.gui_add_cards()
            assert result is None
    
    def test_suspend_cards(self, anki_tools, mock_response_success):
        """Test suspending cards"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.suspend_cards([1, 2, 3])
            assert result is None
    
    def test_unsuspend_cards(self, anki_tools, mock_response_success):
        """Test unsuspending cards"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_success
            result = anki_tools.unsuspend_cards([1, 2, 3])
            assert result is None
    
    def test_are_suspended(self, anki_tools, mock_response_with_result):
        """Test checking if cards are suspended"""
        expected = [True, False, True]
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(expected)
            result = anki_tools.are_suspended([1, 2, 3])
            assert result == expected


def test_mcp_find_notes_exposes_structured_output():
    """Regression test for FastMCP 3.x structured output wrapping."""
    mocked_fastmcp = sys.modules.get("fastmcp")
    cached_server_module = sys.modules.get("src.mcp_anki_server")

    try:
        sys.modules.pop("fastmcp", None)
        real_fastmcp = importlib.import_module("fastmcp")
        sys.modules["fastmcp"] = real_fastmcp
        sys.modules.pop("src.mcp_anki_server", None)
        real_server = importlib.import_module("src.mcp_anki_server")
        mcp = real_server.mcp

        async def _run_check():
            with patch.object(real_server.anki, "find_notes", return_value=[1, 2, 3]):
                tools = await mcp.list_tools()
                find_notes_tool = next(t for t in tools if t.name == "anki_find_notes")
                assert find_notes_tool.output_schema is not None
                assert find_notes_tool.output_schema.get("x-fastmcp-wrap-result") is True

                result = await mcp.call_tool("anki_find_notes", {"query": "MaskFormer"})
                assert result.structured_content == {"result": [1, 2, 3]}

        asyncio.run(_run_check())
    finally:
        sys.modules.pop("src.mcp_anki_server", None)
        if cached_server_module is not None:
            sys.modules["src.mcp_anki_server"] = cached_server_module
        if mocked_fastmcp is not None:
            sys.modules["fastmcp"] = mocked_fastmcp
        else:
            sys.modules.pop("fastmcp", None)


def test_mcp_sync_exposes_structured_ok_response():
    """Mutation tools should expose an object schema under FastMCP 3.x."""
    mocked_fastmcp = sys.modules.get("fastmcp")
    cached_server_module = sys.modules.get("src.mcp_anki_server")

    try:
        sys.modules.pop("fastmcp", None)
        real_fastmcp = importlib.import_module("fastmcp")
        sys.modules["fastmcp"] = real_fastmcp
        sys.modules.pop("src.mcp_anki_server", None)
        real_server = importlib.import_module("src.mcp_anki_server")
        mcp = real_server.mcp

        async def _run_check():
            with patch.object(real_server.anki, "sync", return_value=None):
                tools = await mcp.list_tools()
                sync_tool = next(t for t in tools if t.name == "anki_sync")
                assert sync_tool.output_schema is not None
                assert sync_tool.output_schema.get("type") == "object"

                result = await mcp.call_tool("anki_sync", {})
                assert result.structured_content == {"ok": True}

        asyncio.run(_run_check())
    finally:
        sys.modules.pop("src.mcp_anki_server", None)
        if cached_server_module is not None:
            sys.modules["src.mcp_anki_server"] = cached_server_module
        if mocked_fastmcp is not None:
            sys.modules["fastmcp"] = mocked_fastmcp
        else:
            sys.modules.pop("fastmcp", None)
    
    # === ОБРАБОТКА ОШИБОК ===
    
    def test_invoke_connection_error(self, anki_tools):
        """Test handling connection errors"""
        with patch('requests.post') as mock_post:
            mock_post.side_effect = requests.exceptions.RequestException("Connection failed")
            with pytest.raises(AnkiConnectError, match="Connection failed"):
                anki_tools.get_deck_names()
    
    def test_invoke_json_decode_error(self, anki_tools):
        """Test handling JSON decode errors"""
        mock_response = Mock()
        mock_response.json.side_effect = json.JSONDecodeError("Invalid JSON", "", 0)
        mock_response.raise_for_status.return_value = None
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response
            with pytest.raises(AnkiConnectError, match="Invalid JSON response"):
                anki_tools.get_deck_names()
    
    def test_invoke_api_error(self, anki_tools):
        """Test handling API errors"""
        mock_response = Mock()
        mock_response.json.return_value = {"result": None, "error": "Invalid deck name"}
        mock_response.raise_for_status.return_value = None
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response
            with pytest.raises(AnkiConnectError, match="AnkiConnect error"):
                anki_tools.get_deck_names()
    
    def test_invoke_payload_structure(self, anki_tools, mock_response_with_result):
        """Test that _invoke creates correct payload structure"""
        with patch('requests.post') as mock_post:
            mock_post.return_value = mock_response_with_result(["Default"])
            anki_tools.get_deck_names()
            
            # Verify the payload structure
            call_args = mock_post.call_args
            assert call_args[1]['json']['action'] == 'deckNames'
            assert call_args[1]['json']['version'] == 6
            assert 'params' in call_args[1]['json']
