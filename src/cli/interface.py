"""Класс для CLI интерфейса приложения."""

from typing import Optional
import anthropic
from openai import OpenAI
from src.api.client import APIClient
from src.context.manager import ContextManager
from config.settings import Settings


class CLIInterface:
    """Класс для управления CLI интерфейсом приложения."""
    
    # Доступные модели для выбора
    AVAILABLE_MODELS = {
        '1': {'name': 'claude-sonnet-4-5-20250929', 'description': 'Claude Sonnet 4.5 (думающая модель)', 'provider': 'anthropic'},
        '2': {'name': 'gpt-5.2-chat-latest', 'description': 'GPT-5.2 Chat Latest (OpenAI)', 'provider': 'openai'},
    }
    
    def __init__(self, api_client: APIClient, context_manager: ContextManager, settings: Settings):
        """
        Инициализация CLI интерфейса.
        
        Args:
            api_client: Клиент для работы с API.
            context_manager: Менеджер контекста разговора.
            settings: Настройки приложения.
        """
        self.api_client = api_client
        self.context_manager = context_manager
        self.settings = settings
        self.running = False
        self.current_model = settings.model
    
    def start(self) -> None:
        """Запустить интерактивный CLI интерфейс."""
        self.running = True
        self._print_welcome()
        self._select_model()
        
        while self.running:
            try:
                user_input = input("\nВы: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'выход']:
                    self._handle_exit()
                    break
                
                if user_input.lower() in ['clear', 'очистить']:
                    self._handle_clear()
                    continue
                
                if user_input.lower() in ['help', 'помощь']:
                    self._print_help()
                    continue
                
                if user_input.lower() in ['model', 'модель', 'change', 'сменить']:
                    self._select_model()
                    continue
                
                self._handle_message(user_input)
                
            except KeyboardInterrupt:
                print("\n\nПрервано пользователем. До свидания!")
                break
            except EOFError:
                print("\n\nДо свидания!")
                break
    
    def _print_welcome(self) -> None:
        """Вывести приветственное сообщение."""
        print("=" * 60)
        print("Добро пожаловать в CLI приложение для работы с нейросетью!")
        print("=" * 60)
        print(f"Текущая модель: {self.current_model}")
        print(f"Контекст: {self.context_manager.get_message_count()} сообщений")
        print("Введите 'help' для списка команд или 'exit' для выхода")
        print("=" * 60)
    
    def _select_model(self) -> None:
        """Меню выбора модели."""
        print("\n" + "=" * 60)
        print("Выберите модель:")
        print("=" * 60)
        for key, model_info in self.AVAILABLE_MODELS.items():
            marker = "✓" if model_info['name'] == self.current_model else " "
            print(f"  {marker} {key}. {model_info['description']}")
        print("=" * 60)
        
        while True:
            choice = input("\nВведите номер модели (1 или 2): ").strip()
            
            if choice in self.AVAILABLE_MODELS:
                new_model = self.AVAILABLE_MODELS[choice]['name']
                if new_model != self.current_model:
                    self.current_model = new_model
                    self.api_client.model = new_model
                    # Обновляем провайдера в клиенте
                    self.api_client.provider = self.api_client._detect_provider(new_model)
                    # Переинициализируем клиент для нового провайдера
                    if self.api_client.provider == 'anthropic':
                        self.api_client.anthropic_client = anthropic.Anthropic(
                            api_key=self.settings.api_key,
                            base_url=self.settings.base_url.rstrip('/')
                        )
                        self.api_client.openai_client = None
                    else:  # openai
                        # Для OpenAI всегда используем прокси URL https://api.proxyapi.ru/openai/v1
                        openai_base_url = 'https://api.proxyapi.ru/openai/v1'
                        self.api_client.openai_client = OpenAI(
                            api_key=self.settings.api_key,
                            base_url=openai_base_url
                        )
                        self.api_client.anthropic_client = None
                    print(f"\n✓ Модель изменена на: {new_model} ({self.api_client.provider.upper()})")
                else:
                    # Даже если модель уже выбрана, убедимся что клиент правильно инициализирован
                    self.api_client.provider = self.api_client._detect_provider(new_model)
                    if self.api_client.provider == 'anthropic' and self.api_client.anthropic_client is None:
                        self.api_client.anthropic_client = anthropic.Anthropic(
                            api_key=self.settings.api_key,
                            base_url=self.settings.base_url.rstrip('/')
                        )
                        self.api_client.openai_client = None
                    elif self.api_client.provider == 'openai' and self.api_client.openai_client is None:
                        openai_base_url = 'https://api.proxyapi.ru/openai/v1'
                        self.api_client.openai_client = OpenAI(
                            api_key=self.settings.api_key,
                            base_url=openai_base_url
                        )
                        self.api_client.anthropic_client = None
                    print(f"\n✓ Модель уже выбрана: {new_model} ({self.api_client.provider.upper()})")
                break
            else:
                print("Неверный выбор. Введите 1 или 2.")
    
    def _print_help(self) -> None:
        """Вывести справку по командам."""
        print("\nДоступные команды:")
        print("  help, помощь     - Показать эту справку")
        print("  model, модель    - Выбрать модель нейросети")
        print("  clear, очистить  - Очистить контекст разговора")
        print("  exit, quit, выход - Выйти из приложения")
        print(f"\nТекущая модель: {self.current_model}")
        print("\nПросто введите ваш вопрос или сообщение для отправки нейросети.")
    
    def _handle_message(self, message: str) -> None:
        """
        Обработать сообщение пользователя.
        
        Args:
            message: Текст сообщения пользователя.
        """
        # Добавляем сообщение пользователя в контекст
        self.context_manager.add_message("user", message)
        
        # Получаем все сообщения из контекста
        messages = self.context_manager.get_messages()
        
        # Отправляем запрос к API
        print("\nОбработка...")
        response, thinking = self.api_client.send_message(messages)
        
        if response:
            # Если есть thinking блок, выводим его отдельно с красивым оформлением
            if thinking and thinking.strip():
                thinking_text = thinking.strip()
                print("\n" + "╔" + "═" * 78 + "╗")
                print("║" + " " * 25 + "PROCESSING THOUGHT" + " " * 37 + "║")
                print("╠" + "═" * 78 + "╣")
                # Выводим thinking текст с отступами
                for line in thinking_text.split('\n'):
                    if line.strip():
                        print("║ " + line[:76].ljust(76) + " ║")
                    else:
                        print("║" + " " * 78 + "║")
                print("╚" + "═" * 78 + "╝")
            
            print(f"\nAI: {response}")
            # Добавляем ответ нейросети в контекст (без thinking)
            self.context_manager.add_message("assistant", response)
        else:
            print("\nНе удалось получить ответ от нейросети.")
    
    def _handle_exit(self) -> None:
        """Обработать команду выхода."""
        print("\nДо свидания! Контекст сохранен.")
        self.running = False
    
    def _handle_clear(self) -> None:
        """Обработать команду очистки контекста."""
        self.context_manager.clear_context()
