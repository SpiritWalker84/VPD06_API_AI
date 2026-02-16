"""Класс для управления контекстом разговора."""

import json
import os
from typing import List, Dict, Optional
from config.settings import Settings


class ContextManager:
    """Класс для управления историей разговора с нейросетью."""
    
    def __init__(self, settings: Settings):
        """
        Инициализация менеджера контекста.
        
        Args:
            settings: Объект настроек приложения.
        """
        self.settings = settings
        self.context_file = settings.context_file
        self.messages: List[Dict[str, str]] = []
        self._load_context()
    
    def _load_context(self) -> None:
        """Загрузить контекст из файла, если он существует."""
        if os.path.exists(self.context_file):
            try:
                with open(self.context_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.messages = data.get('messages', [])
                    print(f"Контекст загружен из {self.context_file} ({len(self.messages)} сообщений)")
            except Exception as e:
                print(f"Ошибка при загрузке контекста: {e}")
                self.messages = []
        else:
            self.messages = []
    
    def _save_context(self) -> None:
        """Сохранить контекст в файл."""
        try:
            with open(self.context_file, 'w', encoding='utf-8') as f:
                json.dump({'messages': self.messages}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка при сохранении контекста: {e}")
    
    def add_message(self, role: str, content: str) -> None:
        """
        Добавить сообщение в контекст.
        
        Args:
            role: Роль отправителя ('user' или 'assistant').
            content: Текст сообщения.
        """
        self.messages.append({
            "role": role,
            "content": content
        })
        self._save_context()
    
    def get_messages(self) -> List[Dict[str, str]]:
        """
        Получить все сообщения из контекста.
        
        Returns:
            Список сообщений.
        """
        return self.messages.copy()
    
    def clear_context(self) -> None:
        """Очистить весь контекст разговора."""
        self.messages = []
        self._save_context()
        print("Контекст очищен")
    
    def get_message_count(self) -> int:
        """
        Получить количество сообщений в контексте.
        
        Returns:
            Количество сообщений.
        """
        return len(self.messages)
