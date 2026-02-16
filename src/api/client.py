"""Класс для работы с Anthropic и OpenAI API через прокси."""

from typing import List, Dict, Optional, Tuple
import anthropic
from openai import OpenAI
from config.settings import Settings


class APIClient:
    """Универсальный класс для взаимодействия с Anthropic и OpenAI API."""
    
    def __init__(self, settings: Settings):
        """
        Инициализация клиента API.
        
        Args:
            settings: Объект настроек приложения.
        """
        self.settings = settings
        self.model = settings.model
        
        # Определяем провайдера по модели
        self.provider = self._detect_provider(self.model)
        
        # Инициализируем соответствующий клиент
        if self.provider == 'anthropic':
            # Убеждаемся что base_url правильный для Anthropic
            anthropic_base_url = settings.base_url.rstrip('/')
            if not anthropic_base_url.startswith('http'):
                anthropic_base_url = 'https://api.proxyapi.ru/anthropic'
            self.anthropic_client = anthropic.Anthropic(
                api_key=settings.api_key,
                base_url=anthropic_base_url
            )
            self.openai_client = None
        else:  # openai
            # Для OpenAI всегда используем прокси URL https://api.proxyapi.ru/openai/v1
            openai_base_url = 'https://api.proxyapi.ru/openai/v1'
            self.openai_client = OpenAI(
                api_key=settings.api_key,
                base_url=openai_base_url
            )
            self.anthropic_client = None
    
    def _detect_provider(self, model: str) -> str:
        """
        Определить провайдера по имени модели.
        
        Args:
            model: Имя модели.
            
        Returns:
            'anthropic' или 'openai'
        """
        openai_models = ['gpt-', 'o1', 'o3']
        if any(model.startswith(prefix) for prefix in openai_models):
            return 'openai'
        return 'anthropic'
    
    def _convert_messages_anthropic(self, messages: List[Dict[str, str]]) -> List[Dict]:
        """
        Конвертировать сообщения в формат Anthropic API.
        
        Args:
            messages: Список сообщений в формате [{"role": "user", "content": "..."}]
            
        Returns:
            Список сообщений в формате Anthropic API.
        """
        anthropic_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            anthropic_message = {
                "role": role,
                "content": [
                    {
                        "type": "text",
                        "text": content
                    }
                ]
            }
            anthropic_messages.append(anthropic_message)
        
        return anthropic_messages
    
    def _convert_messages_openai(self, messages: List[Dict[str, str]]) -> List[Dict]:
        """
        Конвертировать сообщения в формат OpenAI API.
        
        Args:
            messages: Список сообщений в формате [{"role": "user", "content": "..."}]
            
        Returns:
            Список сообщений в формате OpenAI API.
        """
        openai_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            openai_messages.append({
                "role": role,
                "content": content
            })
        
        return openai_messages
    
    def send_message(self, messages: List[Dict[str, str]]) -> Tuple[Optional[str], Optional[str]]:
        """
        Отправить сообщение в API и получить ответ.
        
        Args:
            messages: Список сообщений в формате [{"role": "user", "content": "..."}]
            
        Returns:
            Кортеж (текст ответа, thinking текст) или (None, None) в случае ошибки.
        """
        if self.provider == 'anthropic':
            return self._send_anthropic(messages)
        else:
            return self._send_openai(messages)
    
    def _send_anthropic(self, messages: List[Dict[str, str]]) -> Tuple[Optional[str], Optional[str]]:
        """Отправить запрос к Anthropic API."""
        try:
            # Проверяем, что клиент инициализирован
            if self.anthropic_client is None:
                self.anthropic_client = anthropic.Anthropic(
                    api_key=self.settings.api_key,
                    base_url=self.settings.base_url.rstrip('/')
                )
            
            anthropic_messages = self._convert_messages_anthropic(messages)
            
            # Проверяем base_url
            base_url = self.settings.base_url.rstrip('/')
            if not base_url.startswith('http'):
                base_url = 'https://api.proxyapi.ru/anthropic'
                self.anthropic_client = anthropic.Anthropic(
                    api_key=self.settings.api_key,
                    base_url=base_url
                )
            
            # Для думающих моделей убеждаемся, что thinking блоки включены
            is_thinking_model = 'sonnet-4-5' in self.model.lower()
            
            # Если используется короткое имя модели, пробуем полное имя для thinking блоков
            model_to_use = self.model
            if is_thinking_model and not model_to_use.endswith('20250929'):
                # Пробуем использовать полное имя модели для получения thinking блоков
                model_to_use = 'claude-sonnet-4-5-20250929'
            
            # Для думающих моделей включаем thinking блоки через параметр thinking
            # max_tokens должен быть больше чем thinking.budget_tokens
            if is_thinking_model:
                thinking_budget = 10000
                max_tokens_value = thinking_budget + 2000  # max_tokens должен быть больше budget_tokens
                request_params = {
                    "model": model_to_use,
                    "max_tokens": max_tokens_value,
                    "messages": anthropic_messages,
                    "thinking": {
                        "type": "enabled",
                        "budget_tokens": thinking_budget
                    }
                }
            else:
                request_params = {
                    "model": model_to_use,
                    "max_tokens": 1000,
                    "messages": anthropic_messages,
                }
            
            message = self.anthropic_client.messages.create(**request_params)
            
            thinking_text = None
            response_text = None
            
            # Обрабатываем содержимое ответа
            # Для думающих моделей thinking блоки имеют атрибут 'thinking'
            for content_block in message.content:
                # Проверяем тип блока и извлекаем данные
                block_type = getattr(content_block, 'type', None)
                
                # Проверяем наличие атрибута 'thinking' (ThinkingBlock)
                if hasattr(content_block, 'thinking'):
                    thinking_content = content_block.thinking
                    if thinking_content:
                        if thinking_text is None:
                            thinking_text = ""
                        thinking_text += thinking_content + "\n"
                
                # Также проверяем через тип блока
                if block_type == "thinking":
                    thinking_content = getattr(content_block, 'thinking', None)
                    if thinking_content and thinking_content not in (thinking_text or ""):
                        if thinking_text is None:
                            thinking_text = ""
                        thinking_text += thinking_content + "\n"
                
                # Проверяем наличие атрибута 'text' (TextBlock)
                if hasattr(content_block, 'text'):
                    text_content = content_block.text
                    if text_content:
                        if response_text is None:
                            response_text = ""
                        response_text += text_content
                
                # Также проверяем через тип блока
                if block_type == "text":
                    text_content = getattr(content_block, 'text', None)
                    if text_content and text_content not in (response_text or ""):
                        if response_text is None:
                            response_text = ""
                        response_text += text_content
            
            return response_text, thinking_text
                
        except anthropic.PermissionDeniedError as e:
            print(f"Error: Permission denied (403): {e}")
            return None, None
        except anthropic.APIError as e:
            print(f"Error: Anthropic API error: {e}")
            return None, None
        except Exception as e:
            print(f"Error: Failed to send request to Anthropic API: {e}")
            return None, None
    
    def _send_openai(self, messages: List[Dict[str, str]]) -> Tuple[Optional[str], Optional[str]]:
        """Отправить запрос к OpenAI API."""
        try:
            openai_messages = self._convert_messages_openai(messages)
            
            # Проверяем, что base_url правильный
            if not self.openai_client.base_url or not str(self.openai_client.base_url).startswith('http'):
                self.openai_client = OpenAI(
                    api_key=self.settings.api_key,
                    base_url='https://api.proxyapi.ru/openai/v1'
                )
            
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=openai_messages,
            )
            
            if response.choices and len(response.choices) > 0:
                response_text = response.choices[0].message.content
                # OpenAI не поддерживает thinking блоки
                return response_text, None
            
            return None, None
                
        except Exception as e:
            print(f"Error: Failed to send request to OpenAI API: {e}")
            return None, None
