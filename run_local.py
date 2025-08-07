#!/usr/bin/env python3
"""
Скрипт для локального запуска приложения без Docker
"""

import os
import sys
import subprocess

def install_requirements():
    """Установить зависимости"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Зависимости установлены")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка установки зависимостей: {e}")
        return False

def init_data():
    """Инициализировать тестовые данные"""
    try:
        sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
        from init_data import init_sample_data
        init_sample_data()
        print("✅ Тестовые данные созданы")
        return True
    except Exception as e:
        print(f"❌ Ошибка инициализации данных: {e}")
        return False

def run_app():
    """Запустить приложение"""
    try:
        # Добавляем текущую директорию в PYTHONPATH
        env = os.environ.copy()
        env['PYTHONPATH'] = os.path.dirname(__file__)
        
        # Запускаем приложение
        app_path = os.path.join(os.path.dirname(__file__), 'frontend', 'app.py')
        subprocess.run([sys.executable, app_path], env=env)
    except KeyboardInterrupt:
        print("\n👋 Приложение остановлено")
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")

def main():
    print("🚀 Запуск Common Voice UI")
    print("=" * 40)
    
    # Проверяем и устанавливаем зависимости
    if not install_requirements():
        return
    
    # Инициализируем данные
    if not init_data():
        print("⚠️  Продолжаем без тестовых данных")
    
    print("\n🌐 Запуск веб-интерфейса...")
    print("Интерфейс будет доступен по адресу: http://localhost:8081")
    print("Для остановки нажмите Ctrl+C")
    print("=" * 40)
    
    # Запускаем приложение
    run_app()

if __name__ == "__main__":
    main()
