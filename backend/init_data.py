#!/usr/bin/env python3
"""
Скрипт для инициализации начальных данных
"""

import os
import sys
sys.path.append(os.path.dirname(__file__))

from data_manager import DataManager

def init_sample_data():
    """Создать примеры текстов для начальной работы"""
    
    dm = DataManager("data")
    
    # Регистрируем тестового пользователя
    dm.register_user("test@example.com", "password", "Тестовый пользователь")
    
    # Добавляем примеры текстов
    sample_texts = [
        "Привет, меня зовут Анна, и я живу в Москве.",
        "Сегодня прекрасная погода для прогулки в парке.",
        "Машинное обучение открывает новые возможности в технологиях.",
        "Русский язык богат и многообразен в своих выражениях.",
        "Искусственный интеллект помогает решать сложные задачи.",
        "Музыка способна передавать эмоции без слов.",
        "Книги расширяют наш кругозор и воображение.",
        "Путешествия знакомят нас с новыми культурами.",
        "Спорт укрепляет здоровье и дисциплинирует характер.",
        "Дружба - одна из самых важных ценностей в жизни."
    ]
    
    print("Добавляем примеры текстов...")
    for i, text in enumerate(sample_texts, 1):
        try:
            record_id = dm.add_text(text, "system")
            print(f"{i}. Добавлен текст с ID {record_id}: {text[:50]}...")
        except Exception as e:
            print(f"Ошибка при добавлении текста {i}: {e}")
    
    # Показываем статистику
    stats = dm.get_stats()
    print(f"\nСтатистика:")
    print(f"Всего текстов: {stats['total_texts']}")
    print(f"Записанных аудио: {stats['recorded_audio']}")
    print(f"Всего оценок: {stats['total_votes']}")
    
    print("\nИнициализация завершена!")
    print("Тестовый пользователь: test@example.com / password")

if __name__ == "__main__":
    init_sample_data()
