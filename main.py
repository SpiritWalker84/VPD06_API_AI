"""Точка входа в приложение."""

import sys
from config.settings import Settings
from src.api.client import APIClient
from src.context.manager import ContextManager
from src.cli.interface import CLIInterface


def main():
    """Главная функция приложения."""
    try:
        # Инициализация настроек
        settings = Settings()
        
        # Инициализация компонентов
        api_client = APIClient(settings)
        context_manager = ContextManager(settings)
        cli_interface = CLIInterface(api_client, context_manager, settings)
        
        # Запуск CLI интерфейса
        cli_interface.start()
        
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
