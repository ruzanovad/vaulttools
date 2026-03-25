"""
Tests for MCP Anki Server tools
"""
import sys
import pytest
from unittest.mock import Mock, patch, MagicMock

# Mock fastmcp and anki module before importing mcp_anki_server
mock_fastmcp = MagicMock()
mock_mcp_instance = MagicMock()

# Make the @mcp.tool decorator a no-op (return function unchanged)
def tool_decorator(func):
    return func
mock_mcp_instance.tool = tool_decorator
mock_fastmcp.FastMCP.return_value = mock_mcp_instance
sys.modules['fastmcp'] = mock_fastmcp

# Import anki module and add it to sys.modules so mcp_anki_server can import it
from src import anki as anki_module
sys.modules['anki'] = anki_module

from src.mcp_anki_server import (
    anki_is_connected, anki_sync,
    anki_get_deck_names, anki_get_deck_stats, anki_create_deck,
    anki_delete_deck, anki_change_deck,
    anki_get_model_names, anki_get_model_field_names, anki_create_model,
    anki_add_card, anki_add_cards, anki_update_note_fields, anki_delete_notes,
    anki_find_notes, anki_get_note_info, anki_search_cards,
    anki_get_tags, anki_add_tags, anki_remove_tags, anki_replace_tags,
    anki_store_media_file, anki_retrieve_media_file, anki_delete_media_file,
    anki_gui_browse, anki_gui_add_cards, anki_suspend_cards,
    anki_unsuspend_cards, anki_are_suspended
)
from src.anki import AnkiNote


class TestMCPAnkiServer:
    """Test suite for MCP Anki Server tools"""
    
    @pytest.fixture
    def mock_anki_tools(self):
        """Create a mock AnkiTools instance"""
        return Mock()
    
    # === ПРОВЕРКА ПОДКЛЮЧЕНИЯ ===
    
    def test_anki_is_connected(self, mock_anki_tools):
        """Test anki_is_connected tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.is_connected.return_value = True
            result = anki_is_connected()
            assert result is True
            mock_anki_tools.is_connected.assert_called_once()
    
    def test_anki_sync(self, mock_anki_tools):
        """Test anki_sync tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.sync.return_value = None
            result = anki_sync()
            assert result == {"ok": True}
            mock_anki_tools.sync.assert_called_once()
    
    # === РАБОТА С КОЛОДАМИ ===
    
    def test_anki_get_deck_names(self, mock_anki_tools):
        """Test anki_get_deck_names tool"""
        expected_decks = ["Default", "Python", "Math"]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.get_deck_names.return_value = expected_decks
            result = anki_get_deck_names()
            assert result == expected_decks
            mock_anki_tools.get_deck_names.assert_called_once()
    
    def test_anki_get_deck_stats(self, mock_anki_tools):
        """Test anki_get_deck_stats tool"""
        expected_stats = {"new_count": 10, "learn_count": 5, "review_count": 20}
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.get_deck_stats.return_value = expected_stats
            result = anki_get_deck_stats("Default")
            assert result == expected_stats
            mock_anki_tools.get_deck_stats.assert_called_once_with("Default")
    
    def test_anki_create_deck(self, mock_anki_tools):
        """Test anki_create_deck tool"""
        deck_id = 12345
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.create_deck.return_value = deck_id
            result = anki_create_deck("TestDeck")
            assert result == deck_id
            mock_anki_tools.create_deck.assert_called_once_with("TestDeck")
    
    def test_anki_delete_deck(self, mock_anki_tools):
        """Test anki_delete_deck tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.delete_deck.return_value = None
            result = anki_delete_deck("TestDeck", cards_too=True)
            assert result == {"ok": True}
            mock_anki_tools.delete_deck.assert_called_once_with("TestDeck", True)
    
    def test_anki_change_deck(self, mock_anki_tools):
        """Test anki_change_deck tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.change_deck.return_value = None
            result = anki_change_deck([1, 2, 3], "NewDeck")
            assert result == {"ok": True}
            mock_anki_tools.change_deck.assert_called_once_with([1, 2, 3], "NewDeck")
    
    # === РАБОТА С МОДЕЛЯМИ ===
    
    def test_anki_get_model_names(self, mock_anki_tools):
        """Test anki_get_model_names tool"""
        expected_models = ["Basic", "Cloze"]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.get_model_names.return_value = expected_models
            result = anki_get_model_names()
            assert result == expected_models
            mock_anki_tools.get_model_names.assert_called_once()
    
    def test_anki_get_model_field_names(self, mock_anki_tools):
        """Test anki_get_model_field_names tool"""
        expected_fields = ["Front", "Back"]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.get_model_field_names.return_value = expected_fields
            result = anki_get_model_field_names("Basic")
            assert result == expected_fields
            mock_anki_tools.get_model_field_names.assert_called_once_with("Basic")
    
    def test_anki_create_model(self, mock_anki_tools):
        """Test anki_create_model tool"""
        model_id = 67890
        fields = ["Front", "Back"]
        templates = [{"Front": "{{Front}}", "Back": "{{Back}}"}]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.create_model.return_value = model_id
            result = anki_create_model("CustomModel", fields, templates)
            assert result == model_id
            mock_anki_tools.create_model.assert_called_once_with("CustomModel", fields, templates)
    
    # === СОЗДАНИЕ И ИЗМЕНЕНИЕ КАРТОЧЕК ===
    
    def test_anki_add_card_new(self, mock_anki_tools):
        """Test anki_add_card tool for new card"""
        note_id = 11111
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.add_note.return_value = note_id
            result = anki_add_card(
                deck_name="TestDeck",
                model_name="Basic",
                fields={"Front": "Q", "Back": "A"},
                tags=["test"]
            )
            assert result == note_id
            mock_anki_tools.add_note.assert_called_once()
            call_args = mock_anki_tools.add_note.call_args[0][0]
            assert isinstance(call_args, AnkiNote)
            assert call_args.deck_name == "TestDeck"
            assert call_args.model_name == "Basic"
            assert call_args.fields == {"Front": "Q", "Back": "A"}
            assert call_args.tags == ["test"]
    
    def test_anki_add_card_update(self, mock_anki_tools):
        """Test anki_add_card tool for updating existing card"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.update_note_fields.return_value = None
            result = anki_add_card(
                deck_name="TestDeck",
                model_name="Basic",
                fields={"Front": "Updated Q", "Back": "Updated A"},
                tags=["test"],
                note_id=12345
            )
            assert result == {"ok": True}
            mock_anki_tools.update_note_fields.assert_called_once_with(
                12345,
                {"Front": "Updated Q", "Back": "Updated A"}
            )
    
    def test_anki_add_cards(self, mock_anki_tools):
        """Test anki_add_cards tool"""
        note_ids = [11111, 22222, 33333]
        notes = [
            {
                "deck_name": "TestDeck",
                "model_name": "Basic",
                "fields": {"Front": f"Q{i}", "Back": f"A{i}"},
                "tags": ["test"]
            }
            for i in range(3)
        ]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.add_notes.return_value = note_ids
            result = anki_add_cards(notes)
            assert result == note_ids
            mock_anki_tools.add_notes.assert_called_once()
            call_args = mock_anki_tools.add_notes.call_args[0][0]
            assert len(call_args) == 3
            assert all(isinstance(note, AnkiNote) for note in call_args)
    
    def test_anki_update_note_fields(self, mock_anki_tools):
        """Test anki_update_note_fields tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.update_note_fields.return_value = None
            result = anki_update_note_fields(
                12345,
                {"Front": "New Q", "Back": "New A"}
            )
            assert result == {"ok": True}
            mock_anki_tools.update_note_fields.assert_called_once_with(
                12345,
                {"Front": "New Q", "Back": "New A"}
            )
    
    def test_anki_delete_notes(self, mock_anki_tools):
        """Test anki_delete_notes tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.delete_notes.return_value = None
            result = anki_delete_notes([1, 2, 3])
            assert result == {"ok": True}
            mock_anki_tools.delete_notes.assert_called_once_with([1, 2, 3])
    
    # === ПОИСК КАРТОЧЕК ===
    
    def test_anki_find_notes(self, mock_anki_tools):
        """Test anki_find_notes tool"""
        expected_ids = [1, 2, 3, 4, 5]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.find_notes.return_value = expected_ids
            result = anki_find_notes("deck:Default")
            assert result == expected_ids
            mock_anki_tools.find_notes.assert_called_once_with("deck:Default")
    
    def test_anki_get_note_info(self, mock_anki_tools):
        """Test anki_get_note_info tool"""
        expected_info = [
            {
                "noteId": 1,
                "fields": {"Front": {"value": "Q1"}, "Back": {"value": "A1"}},
                "tags": ["test"]
            }
        ]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.get_note_info.return_value = expected_info
            result = anki_get_note_info([1])
            assert result == expected_info
            mock_anki_tools.get_note_info.assert_called_once_with([1])
    
    def test_anki_search_cards(self, mock_anki_tools):
        """Test anki_search_cards tool"""
        expected_cards = [
            {
                "noteId": 1,
                "fields": {"Front": {"value": "Q1"}, "Back": {"value": "A1"}},
                "tags": ["test"]
            }
        ]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.find_and_get_notes.return_value = expected_cards
            result = anki_search_cards("tag:test")
            assert result == expected_cards
            mock_anki_tools.find_and_get_notes.assert_called_once_with("tag:test")
    
    # === РАБОТА С ТЕГАМИ ===
    
    def test_anki_get_tags(self, mock_anki_tools):
        """Test anki_get_tags tool"""
        expected_tags = ["python", "math", "test"]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.get_tags.return_value = expected_tags
            result = anki_get_tags()
            assert result == expected_tags
            mock_anki_tools.get_tags.assert_called_once()
    
    def test_anki_add_tags(self, mock_anki_tools):
        """Test anki_add_tags tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.add_tags.return_value = None
            result = anki_add_tags([1, 2, 3], ["important", "review"])
            assert result == {"ok": True}
            mock_anki_tools.add_tags.assert_called_once_with([1, 2, 3], ["important", "review"])
    
    def test_anki_remove_tags(self, mock_anki_tools):
        """Test anki_remove_tags tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.remove_tags.return_value = None
            result = anki_remove_tags([1, 2, 3], ["old", "deprecated"])
            assert result == {"ok": True}
            mock_anki_tools.remove_tags.assert_called_once_with([1, 2, 3], ["old", "deprecated"])
    
    def test_anki_replace_tags(self, mock_anki_tools):
        """Test anki_replace_tags tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.replace_tags.return_value = None
            result = anki_replace_tags([1, 2, 3], "old_tag", "new_tag")
            assert result == {"ok": True}
            mock_anki_tools.replace_tags.assert_called_once_with([1, 2, 3], "old_tag", "new_tag")
    
    # === РАБОТА С МЕДИАФАЙЛАМИ ===
    
    def test_anki_store_media_file(self, mock_anki_tools):
        """Test anki_store_media_file tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.store_media_file.return_value = None
            result = anki_store_media_file("test.jpg", "base64data")
            assert result == {"ok": True}
            mock_anki_tools.store_media_file.assert_called_once_with("test.jpg", "base64data")
    
    def test_anki_retrieve_media_file(self, mock_anki_tools):
        """Test anki_retrieve_media_file tool"""
        expected_data = "base64encodeddata"
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.retrieve_media_file.return_value = expected_data
            result = anki_retrieve_media_file("test.jpg")
            assert result == expected_data
            mock_anki_tools.retrieve_media_file.assert_called_once_with("test.jpg")
    
    def test_anki_delete_media_file(self, mock_anki_tools):
        """Test anki_delete_media_file tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.delete_media_file.return_value = None
            result = anki_delete_media_file("test.jpg")
            assert result == {"ok": True}
            mock_anki_tools.delete_media_file.assert_called_once_with("test.jpg")
    
    # === РАСШИРЕННЫЕ ФУНКЦИИ ===
    
    def test_anki_gui_browse(self, mock_anki_tools):
        """Test anki_gui_browse tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.gui_browse.return_value = None
            result = anki_gui_browse("deck:Default")
            assert result == {"ok": True}
            mock_anki_tools.gui_browse.assert_called_once_with("deck:Default")
    
    def test_anki_gui_add_cards_with_params(self, mock_anki_tools):
        """Test anki_gui_add_cards tool with parameters"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.gui_add_cards.return_value = None
            result = anki_gui_add_cards(
                deck_name="TestDeck",
                model_name="Basic",
                fields={"Front": "Q", "Back": "A"},
                tags=["test"]
            )
            assert result == {"ok": True}
            mock_anki_tools.gui_add_cards.assert_called_once()
            call_args = mock_anki_tools.gui_add_cards.call_args[0][0]
            assert isinstance(call_args, AnkiNote)
            assert call_args.deck_name == "TestDeck"
            assert call_args.model_name == "Basic"
            assert call_args.fields == {"Front": "Q", "Back": "A"}
            assert call_args.tags == ["test"]
    
    def test_anki_gui_add_cards_without_params(self, mock_anki_tools):
        """Test anki_gui_add_cards tool without parameters"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.gui_add_cards.return_value = None
            result = anki_gui_add_cards()
            assert result == {"ok": True}
            mock_anki_tools.gui_add_cards.assert_called_once_with(None)
    
    def test_anki_gui_add_cards_partial_params(self, mock_anki_tools):
        """Test anki_gui_add_cards tool with partial parameters"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.gui_add_cards.return_value = None
            result = anki_gui_add_cards(deck_name="TestDeck")
            assert result == {"ok": True}
            # Should be called with None if not all required params are provided
            mock_anki_tools.gui_add_cards.assert_called_once_with(None)
    
    def test_anki_suspend_cards(self, mock_anki_tools):
        """Test anki_suspend_cards tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.suspend_cards.return_value = None
            result = anki_suspend_cards([1, 2, 3])
            assert result == {"ok": True}
            mock_anki_tools.suspend_cards.assert_called_once_with([1, 2, 3])
    
    def test_anki_unsuspend_cards(self, mock_anki_tools):
        """Test anki_unsuspend_cards tool"""
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.unsuspend_cards.return_value = None
            result = anki_unsuspend_cards([1, 2, 3])
            assert result == {"ok": True}
            mock_anki_tools.unsuspend_cards.assert_called_once_with([1, 2, 3])
    
    def test_anki_are_suspended(self, mock_anki_tools):
        """Test anki_are_suspended tool"""
        expected = [True, False, True]
        with patch('src.mcp_anki_server.anki', mock_anki_tools):
            mock_anki_tools.are_suspended.return_value = expected
            result = anki_are_suspended([1, 2, 3])
            assert result == expected
            mock_anki_tools.are_suspended.assert_called_once_with([1, 2, 3])
