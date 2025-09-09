#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для тестирования RAG системы
"""

import sys
import time
from rag_system import RAGSystem

def interactive_test():
    """
    Интерактивное тестирование RAG системы
    """
    print("="*60)
    print("RAG СИСТЕМА - ИНТЕРАКТИВНОЕ ТЕСТИРОВАНИЕ")
    print("="*60)
    print("Система загружается...")
    
    # Инициализируем RAG систему
    rag = RAGSystem()
    
    # Загружаем датасет
    print("Загружаем датасет...")
    rag.load_dataset()
    
    # Показываем информацию о системе
    info = rag.get_system_info()
    print(f"\nСистема готова!")
    print(f"Документов в базе: {info['vector_database']['document_count']}")
    print(f"Модель эмбеддингов: {info['models']['embedding_model']['name']}")
    print(f"Модель генерации: {info['models']['generation_model']['name']}")
    print(f"Устройство: {info['models']['embedding_model']['device']}")
    
    print("\n" + "="*60)
    print("Введите ваши вопросы (для выхода введите 'quit' или 'exit')")
    print("="*60)
    
    while True:
        try:
            question = input("\nВаш вопрос: ").strip()
            
            if question.lower() in ['quit', 'exit', 'выход']:
                print("До свидания!")
                break
            
            if not question:
                print("Пожалуйста, введите вопрос.")
                continue
            
            print("\nОбрабатываем ваш вопрос...")
            start_time = time.time()
            
            # Получаем ответ
            result = rag.ask_question(question)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            # Выводим результат
            print(f"\nОтвет: {result['answer']}")
            print(f"Уверенность: {result['confidence']:.2f}")
            print(f"Время обработки: {processing_time:.2f} сек")
            
            # Показываем релевантные документы
            if result['similar_documents']:
                print(f"\nНайдено {len(result['similar_documents'])} релевантных документов:")
                for i, doc in enumerate(result['similar_documents'][:3], 1):
                    print(f"  {i}. Расстояние: {doc['distance']:.4f}")
                    print(f"     Вопрос: {doc['metadata']['question']}")
                    print(f"     Контекст: {doc['document'][:100]}...")
                    print()
            
        except KeyboardInterrupt:
            print("\n\nПрограмма прервана пользователем.")
            break
        except Exception as e:
            print(f"\nОшибка: {e}")
            print("Попробуйте еще раз.")

def batch_test():
    """
    Пакетное тестирование с предопределенными вопросами
    """
    print("="*60)
    print("RAG СИСТЕМА - ПАКЕТНОЕ ТЕСТИРОВАНИЕ")
    print("="*60)
    
    # Инициализируем RAG систему
    rag = RAGSystem()
    
    # Загружаем датасет
    print("Загружаем датасет...")
    rag.load_dataset()
    
    # Тестовые вопросы
    test_questions = [
        "Что такое искусственный интеллект?",
        "Как работает машинное обучение?",
        "Что такое нейронные сети?",
        "В чем разница между машинным обучением и глубоким обучением?",
        "Как работает система рекомендаций?",
        "Что такое компьютерное зрение?",
        "Как работает алгоритм градиентного спуска?",
        "Что такое переобучение в машинном обучении?",
        "Как работает технология блокчейн?",
        "Что такое облачные вычисления?"
    ]
    
    print(f"\nТестируем {len(test_questions)} вопросов...")
    print("="*60)
    
    total_time = 0
    results = []
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{i}. Вопрос: {question}")
        print("-" * 50)
        
        start_time = time.time()
        result = rag.ask_question(question)
        end_time = time.time()
        
        processing_time = end_time - start_time
        total_time += processing_time
        
        print(f"Ответ: {result['answer']}")
        print(f"Уверенность: {result['confidence']:.2f}")
        print(f"Время: {processing_time:.2f} сек")
        
        results.append({
            'question': question,
            'answer': result['answer'],
            'confidence': result['confidence'],
            'time': processing_time
        })
    
    # Статистика
    print("\n" + "="*60)
    print("СТАТИСТИКА ТЕСТИРОВАНИЯ")
    print("="*60)
    
    avg_time = total_time / len(test_questions)
    avg_confidence = sum(r['confidence'] for r in results) / len(results)
    
    print(f"Общее время: {total_time:.2f} сек")
    print(f"Среднее время на вопрос: {avg_time:.2f} сек")
    print(f"Средняя уверенность: {avg_confidence:.2f}")
    
    # Сохраняем результаты
    with open('test_results.json', 'w', encoding='utf-8') as f:
        import json
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\nРезультаты сохранены в test_results.json")

def main():
    """
    Главная функция
    """
    if len(sys.argv) > 1 and sys.argv[1] == 'batch':
        batch_test()
    else:
        interactive_test()

if __name__ == "__main__":
    main()
