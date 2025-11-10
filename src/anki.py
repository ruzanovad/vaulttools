# anki_tools.py
import requests
import json
from typing import  Optional, Any
from dataclasses import dataclass
import time

@dataclass
class AnkiNote:
    """Структура для карточки Anki"""
    deck_name: str
    model_name: str
    fields: dict[str, str]
    tags: list[str] = None
    note_id: Optional[int] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []

class AnkiConnectError(Exception):
    """Кастомное исключение для ошибок AnkiConnect"""
    pass

class AnkiTools:
    """
    Полнофункциональная обёртка для AnkiConnect API
    Документация: https://foosoft.net/projects/anki-connect/
    """
    
    def __init__(self, url: str = "http://localhost:8765", timeout: int = 30):
        self.url = url
        self.timeout = timeout
        self.version = 6
        
    def _invoke(self, action: str, **params) -> Any:
        """Базовый метод для всех запросов к AnkiConnect"""
        payload = {
            "action": action,
            "version": self.version,
            "params": params
        }
        
        try:
            response = requests.post(
                self.url, 
                json=payload, 
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
        except requests.exceptions.RequestException as e:
            raise AnkiConnectError(f"Connection failed: {e}")
        except json.JSONDecodeError as e:
            raise AnkiConnectError(f"Invalid JSON response: {e}")
        
        if result.get("error"):
            raise AnkiConnectError(f"AnkiConnect error: {result['error']}")
        
        return result.get("result")
    
    # === ПРОВЕРКА ПОДКЛЮЧЕНИЯ ===
    
    def is_connected(self) -> bool:
        """Проверить, доступен ли AnkiConnect"""
        try:
            version = self._invoke("version")
            return version == self.version
        except:
            return False
    
    def sync(self):
        """Синхронизировать с AnkiWeb"""
        return self._invoke("sync")
    
    # === РАБОТА С КОЛОДАМИ ===
    
    def get_deck_names(self) -> list[str]:
        """Получить список всех колод"""
        return self._invoke("deckNames")
    
    def get_deck_stats(self, deck_name: str) -> dict:
        """Получить статистику по колоде"""
        return self._invoke("getDeckStats", deck=deck_name)
    
    def create_deck(self, deck_name: str) -> int:
        """Создать новую колоду"""
        return self._invoke("createDeck", deck=deck_name)
    
    def delete_deck(self, deck_name: str, cards_too: bool = True):
        """Удалить колоду"""
        return self._invoke("deleteDecks", 
                          decks=[deck_name], 
                          cardsToo=cards_too)
    
    def change_deck(self, card_ids: list[int], deck_name: str):
        """Переместить карточки в другую колоду"""
        return self._invoke("changeDeck", cards=card_ids, deck=deck_name)
    
    # === РАБОТА С МОДЕЛЯМИ (ШАБЛОНАМИ) ===
    
    def get_model_names(self) -> list[str]:
        """Получить список всех моделей (типов карточек)"""
        return self._invoke("modelNames")
    
    def get_model_field_names(self, model_name: str) -> list[str]:
        """Получить поля для модели"""
        return self._invoke("modelFieldNames", modelName=model_name)
    
    def create_model(self, model_name: str, fields: list[str], 
                    card_templates: list[dict]):
        """Создать новую модель карточки"""
        return self._invoke("createModel",
                          modelName=model_name,
                          inOrderFields=fields,
                          cardTemplates=card_templates)
    
    # === СОЗДАНИЕ И ИЗМЕНЕНИЕ КАРТОЧЕК ===
    
    def add_note(self, note: AnkiNote) -> Optional[int]:
        """Добавить одну карточку"""
        note_dict = {
            "deckName": note.deck_name,
            "modelName": note.model_name,
            "fields": note.fields,
            "tags": note.tags,
            "options": {
                "allowDuplicate": False,
                "duplicateScope": "deck"
            }
        }
        return self._invoke("addNote", note=note_dict)
    
    def add_notes(self, notes: list[AnkiNote]) -> list[Optional[int]]:
        """Добавить несколько карточек пакетно"""
        notes_dicts = [
            {
                "deckName": note.deck_name,
                "modelName": note.model_name,
                "fields": note.fields,
                "tags": note.tags
            }
            for note in notes
        ]
        return self._invoke("addNotes", notes=notes_dicts)
    
    def update_note_fields(self, note_id: int, fields: dict[str, str]):
        """Обновить поля существующей карточки"""
        note = {
            "id": note_id,
            "fields": fields
        }
        return self._invoke("updateNoteFields", note=note)
    
    def delete_notes(self, note_ids: list[int]):
        """Удалить карточки"""
        return self._invoke("deleteNotes", notes=note_ids)
    
    # === ПОИСК КАРТОЧЕК ===
    
    def find_notes(self, query: str) -> list[int]:
        """
        Найти карточки по запросу
        Примеры запросов:
        - 'deck:Default'
        - 'tag:important'
        - 'front:*python*'
        - 'deck:ML tag:algorithms'
        """
        return self._invoke("findNotes", query=query)
    
    def get_note_info(self, note_ids: list[int]) -> list[dict]:
        """Получить полную информацию о карточках"""
        return self._invoke("notesInfo", notes=note_ids)
    
    def find_and_get_notes(self, query: str) -> list[dict]:
        """Найти карточки и получить их информацию"""
        note_ids = self.find_notes(query)
        if not note_ids:
            return []
        return self.get_note_info(note_ids)
    
    # === РАБОТА С ТЕГАМИ ===
    
    def get_tags(self) -> list[str]:
        """Получить все теги"""
        return self._invoke("getTags")
    
    def add_tags(self, note_ids: list[int], tags: list[str]):
        """Добавить теги к карточкам"""
        return self._invoke("addTags", notes=note_ids, tags=" ".join(tags))
    
    def remove_tags(self, note_ids: list[int], tags: list[str]):
        """Удалить теги с карточек"""
        return self._invoke("removeTags", notes=note_ids, tags=" ".join(tags))
    
    def replace_tags(self, note_ids: list[int], 
                     old_tag: str, new_tag: str):
        """Заменить тег"""
        return self._invoke("replaceTags",
                          notes=note_ids,
                          tag_to_replace=old_tag,
                          replace_with_tag=new_tag)
    
    # === РАБОТА С МЕДИАФАЙЛАМИ ===
    
    def store_media_file(self, filename: str, data: str):
        """
        Сохранить медиафайл
        data - base64 encoded строка
        """
        return self._invoke("storeMediaFile",
                          filename=filename,
                          data=data)
    
    def retrieve_media_file(self, filename: str) -> str:
        """Получить медиафайл (base64)"""
        return self._invoke("retrieveMediaFile", filename=filename)
    
    def delete_media_file(self, filename: str):
        """Удалить медиафайл"""
        return self._invoke("deleteMediaFile", filename=filename)
    
    # === РАСШИРЕННЫЕ ФУНКЦИИ ===
    
    def gui_browse(self, query: str):
        """Открыть браузер карточек в Anki с запросом"""
        return self._invoke("guiBrowse", query=query)
    
    def gui_add_cards(self, note: Optional[AnkiNote] = None):
        """Открыть окно добавления карточки в Anki"""
        if note:
            return self._invoke("guiAddCards", note={
                "deckName": note.deck_name,
                "modelName": note.model_name,
                "fields": note.fields,
                "tags": note.tags
            })
        return self._invoke("guiAddCards")
    
    def suspend_cards(self, card_ids: list[int]):
        """Приостановить изучение карточек"""
        return self._invoke("suspend", cards=card_ids)
    
    def unsuspend_cards(self, card_ids: list[int]):
        """Возобновить изучение карточек"""
        return self._invoke("unsuspend", cards=card_ids)
    
    def are_suspended(self, card_ids: list[int]) -> list[bool]:
        """Проверить, приостановлены ли карточки"""
        return self._invoke("areSuspended", cards=card_ids)

# === ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ ===

if __name__ == "__main__":
    # Создать клиент
    anki = AnkiTools()
    
    # Проверить подключение
    if not anki.is_connected():
        print("❌ Anki не запущен или AnkiConnect не установлен")
        exit(1)
    
    print("✅ Подключено к Anki")
    
    # Получить все колоды
    decks = anki.get_deck_names()
    print(f"📚 Колоды: {decks}")
    
    # Создать тестовую колоду
    anki.create_deck("Test::Python")
    
    # Добавить карточки
    notes = [
        AnkiNote(
            deck_name="Test::Python",
            model_name="Basic",
            fields={"Front": "Что такое list comprehension?", 
                   "Back": "Краткий способ создания списков: [x*2 for x in range(10)]"},
            tags=["python", "basics"]
        ),
        AnkiNote(
            deck_name="Test::Python",
            model_name="Basic",
            fields={"Front": "Что такое lambda?", 
                   "Back": "Анонимная функция: lambda x: x*2"},
            tags=["python", "functions"]
        )
    ]
    
    note_ids = anki.add_notes(notes)
    print(f"✅ Добавлено карточек: {len([n for n in note_ids if n])}")
    
    # Найти все карточки с тегом python
    found_ids = anki.find_notes("tag:python")
    print(f"🔍 Найдено карточек с тегом 'python': {len(found_ids)}")
    
    # Получить информацию о карточках
    notes_info = anki.get_note_info(found_ids[:5])
    for info in notes_info:
        print(f"  - {info['fields']['Front']['value']}")