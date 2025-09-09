#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Быстрый тест RAG системы
"""

import time
from rag_system import RAGSystem

def quick_test():
    """
    Быстрый тест основных функций RAG системы
    """
    print("🚀 БЫСТРЫЙ ТЕСТ RAG СИСТЕМЫ")
    print("="*50)
    
    # Инициализируем систему
    print("Инициализируем систему...")
    start_time = time.time()
    
    rag = RAGSystem()
    rag.load_dataset()
    
    init_time = time.time() - start_time
    print(f"✅ Система готова за {init_time:.2f} сек")
    
    # Тестовые вопросы
    test_questions = [
        "Что такое искусственный интеллект?",
        "Как работает машинное обучение?",
        "Что такое нейронные сети?"
    ]
    
    print(f"\nТестируем {len(test_questions)} вопросов...")
    print("-" * 50)
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{i}. ❓ {question}")
        
        start_time = time.time()
        result = rag.ask_question(question)
        end_time = time.time()
        
        print(f"💡 {result['answer']}")
        print(f"📊 Уверенность: {result['confidence']:.2f}")
        print(f"⏱️  Время: {end_time - start_time:.2f} сек")
    
    # Информация о системе
    info = rag.get_system_info()
    print(f"\n📊 Система:")
    print(f"   - Документов: {info['vector_database']['document_count']}")
    print(f"   - Устройство: {info['models']['embedding_model']['device']}")
    print(f"   - Модель эмбеддингов: {info['models']['embedding_model']['name']}")
    print(f"   - Модель генерации: {info['models']['generation_model']['name']}")
    
    print(f"\n✅ Тест завершен успешно!")

if __name__ == "__main__":
    quick_test()
