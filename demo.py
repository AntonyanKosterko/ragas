#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Демонстрационный скрипт RAG системы
"""

import time
from rag_system import RAGSystem

def demo_rag_system():
    """
    Демонстрация возможностей RAG системы
    """
    print("🎯 ДЕМОНСТРАЦИЯ RAG СИСТЕМЫ")
    print("="*60)
    
    # Инициализируем систему
    print("Инициализируем систему...")
    start_time = time.time()
    
    rag = RAGSystem()
    rag.load_dataset()
    
    init_time = time.time() - start_time
    print(f"✅ Система готова за {init_time:.2f} сек")
    
    # Демонстрационные вопросы
    demo_questions = [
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
    
    print(f"\n🎪 Демонстрируем {len(demo_questions)} вопросов...")
    print("="*60)
    
    total_time = 0
    high_confidence_count = 0
    
    for i, question in enumerate(demo_questions, 1):
        print(f"\n{i}. ❓ {question}")
        print("-" * 50)
        
        start_time = time.time()
        result = rag.ask_question(question)
        end_time = time.time()
        
        processing_time = end_time - start_time
        total_time += processing_time
        
        # Показываем результат
        print(f"💡 {result['answer']}")
        print(f"📊 Уверенность: {result['confidence']:.2f}")
        print(f"⏱️  Время: {processing_time:.2f} сек")
        
        # Считаем высокую уверенность
        if result['confidence'] > 0.5:
            high_confidence_count += 1
        
        # Показываем релевантные документы для первых 3 вопросов
        if i <= 3 and result['similar_documents']:
            print(f"🔍 Релевантные документы:")
            for j, doc in enumerate(result['similar_documents'][:2], 1):
                print(f"  {j}. 📏 Расстояние: {doc['distance']:.4f}")
                print(f"     ❓ Вопрос: {doc['metadata']['question']}")
    
    # Статистика
    print("\n" + "="*60)
    print("📈 СТАТИСТИКА ДЕМОНСТРАЦИИ")
    print("="*60)
    
    avg_time = total_time / len(demo_questions)
    avg_confidence = high_confidence_count / len(demo_questions)
    
    print(f"⏱️  Общее время: {total_time:.2f} сек")
    print(f"📊 Среднее время на вопрос: {avg_time:.2f} сек")
    print(f"🎯 Вопросов с высокой уверенностью (>0.5): {high_confidence_count}/{len(demo_questions)}")
    print(f"📈 Процент высокой уверенности: {avg_confidence*100:.1f}%")
    
    # Информация о системе
    info = rag.get_system_info()
    print(f"\n🔧 Система:")
    print(f"   📚 Документов в базе: {info['vector_database']['document_count']}")
    print(f"   🖥️  Устройство: {info['models']['embedding_model']['device']}")
    print(f"   🧠 Модель эмбеддингов: {info['models']['embedding_model']['name']}")
    print(f"   ✍️  Модель генерации: {info['models']['generation_model']['name']}")
    print(f"   📏 Размерность эмбеддингов: {info['models']['embedding_model']['embedding_dim']}")
    
    print(f"\n✅ Демонстрация завершена успешно!")

if __name__ == "__main__":
    demo_rag_system()
