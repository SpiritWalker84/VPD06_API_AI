"""Класс для управления настройками приложения из переменных окружения."""

import os
from typing import Optional
from dotenv import load_dotenv


class Settings:
    """Класс для загрузки и хранения настроек из переменных окружения."""
    
    def __init__(self, env_file: Optional[str] = None):
        """
        Инициализация настроек.
        
        Args:
            env_file: Путь к файлу .env. Если None, используется .env в корне проекта.
        """
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()
        
        self.api_key: str = self._get_required_env('API_KEY')
        # По умолчанию используем прокси без /v1, клиент добавит его автоматически
        self.base_url: str = self._get_env('BASE_URL', 'https://api.proxyapi.ru/anthropic')
        self.model: str = self._get_env('MODEL', 'claude-sonnet-4-5-20250929')
        self.context_file: str = self._get_env('CONTEXT_FILE', 'context.json')
        
    
    def _get_required_env(self, key: str) -> str:
        """
        Получить обязательную переменную окружения.
        
        Args:
            key: Ключ переменной окружения.
            
        Returns:
            Значение переменной окружения.
            
        Raises:
            ValueError: Если переменная не найдена.
        """
        value = os.getenv(key)
        if not value:
            raise ValueError(f"Переменная окружения {key} не установлена")
        return value
    
    def _get_env(self, key: str, default: str) -> str:
        """
        Получить переменную окружения с значением по умолчанию.
        
        Args:
            key: Ключ переменной окружения.
            default: Значение по умолчанию.
            
        Returns:
            Значение переменной окружения или значение по умолчанию.
        """
        return os.getenv(key, default)
