#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Главный скрипт для запуска RAG системы
"""

import sys
import os
import time
from rag_system import RAGSystem

def check_system_requirements():
    """
    Проверяет системные требования
    """
    print("Проверяем системные требования...")
    
    # Проверяем Python версию
    if sys.version_info < (3, 8):
        print("❌ Требуется Python 3.8 или выше")
        return False
    else:
        print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Проверяем доступность GPU
    try:
        import torch
        if torch.cuda.is_available():
            gpu_count = torch.cuda.device_count()
            gpu_name = torch.cuda.get_device_name(0)
            print(f"✅ GPU доступен: {gpu_name} (устройств: {gpu_count})")
        else:
            print("⚠️  GPU недоступен, будет использоваться CPU")
    except ImportError:
        print("❌ PyTorch не установлен")
        return False
    
    # Проверяем доступность основных библиотек
    required_libs = ['transformers', 'sentence_transformers', 'chromadb']
    for lib in required_libs:
        try:
            __import__(lib)
            print(f"✅ {lib} установлен")
        except ImportError:
            print(f"❌ {lib} не установлен")
            return False
    
    return True

def initialize_system():
    """
    Инициализирует RAG систему
    """
    print("\n" + "="*60)
    print("ИНИЦИАЛИЗАЦИЯ RAG СИСТЕМЫ")
    print("="*60)
    
    # Проверяем наличие датасета
    dataset_path = "russian_qa_dataset.json"
    if not os.path.exists(dataset_path):
        print(f"Создаем датасет {dataset_path}...")
        from russian_qa_dataset import create_russian_qa_dataset, save_dataset_to_json
        dataset = create_russian_qa_dataset()
        save_dataset_to_json(dataset)
        print(f"✅ Датасет создан: {len(dataset)} документов")
    else:
        print(f"✅ Датасет найден: {dataset_path}")
    
    # Инициализируем RAG систему
    print("\nИнициализируем RAG систему...")
    start_time = time.time()
    
    rag = RAGSystem()
    
    init_time = time.time() - start_time
    print(f"✅ RAG система инициализирована за {init_time:.2f} секунд")
    
    # Загружаем датасет
    print("\nЗагружаем датасет в векторную базу...")
    start_time = time.time()
    
    rag.load_dataset(dataset_path)
    
    load_time = time.time() - start_time
    print(f"✅ Датасет загружен за {load_time:.2f} секунд")
    
    return rag

def show_system_info(rag):
    """
    Показывает информацию о системе
    """
    print("\n" + "="*60)
    print("ИНФОРМАЦИЯ О СИСТЕМЕ")
    print("="*60)
    
    info = rag.get_system_info()
    
    # Информация о векторной базе
    db_info = info['vector_database']
    print(f"📊 Векторная база данных:")
    print(f"   - Название: {db_info['name']}")
    print(f"   - Документов: {db_info['document_count']}")
    print(f"   - Путь: {db_info['persist_directory']}")
    
    # Информация о моделях
    models_info = info['models']
    print(f"\n🤖 Модели:")
    print(f"   - Эмбеддинги: {models_info['embedding_model']['name']}")
    print(f"   - Генерация: {models_info['generation_model']['name']}")
    print(f"   - Устройство: {models_info['embedding_model']['device']}")
    print(f"   - Размерность эмбеддингов: {models_info['embedding_model']['embedding_dim']}")
    
    # Информация о GPU
    if models_info['cuda_available']:
        print(f"   - GPU устройств: {models_info['cuda_device_count']}")
    else:
        print(f"   - GPU: недоступен")

def interactive_mode(rag):
    """
    Интерактивный режим работы
    """
    print("\n" + "="*60)
    print("ИНТЕРАКТИВНЫЙ РЕЖИМ")
    print("="*60)
    print("Введите ваши вопросы (для выхода введите 'quit', 'exit' или 'выход')")
    print("Доступные команды:")
    print("  - 'info' - показать информацию о системе")
    print("  - 'reset' - сбросить систему")
    print("  - 'help' - показать справку")
    
    while True:
        try:
            question = input("\n❓ Ваш вопрос: ").strip()
            
            if question.lower() in ['quit', 'exit', 'выход']:
                print("👋 До свидания!")
                break
            
            if not question:
                print("⚠️  Пожалуйста, введите вопрос.")
                continue
            
            # Обработка команд
            if question.lower() == 'info':
                show_system_info(rag)
                continue
            elif question.lower() == 'reset':
                print("🔄 Сбрасываем систему...")
                rag.reset_system()
                rag.load_dataset()
                print("✅ Система сброшена и перезагружена")
                continue
            elif question.lower() == 'help':
                print("\n📖 Справка:")
                print("  - Задавайте вопросы на русском языке")
                print("  - Система найдет релевантную информацию и сгенерирует ответ")
                print("  - Используйте команды: info, reset, help")
                print("  - Для выхода: quit, exit, выход")
                continue
            
            # Обрабатываем вопрос
            print("\n🔄 Обрабатываем ваш вопрос...")
            start_time = time.time()
            
            result = rag.ask_question(question)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            # Выводим результат
            print(f"\n💡 Ответ: {result['answer']}")
            print(f"📊 Уверенность: {result['confidence']:.2f}")
            print(f"⏱️  Время обработки: {processing_time:.2f} сек")
            
            # Показываем релевантные документы
            if result['similar_documents']:
                print(f"\n🔍 Найдено {len(result['similar_documents'])} релевантных документов:")
                for i, doc in enumerate(result['similar_documents'][:3], 1):
                    print(f"  {i}. 📏 Расстояние: {doc['distance']:.4f}")
                    print(f"     ❓ Вопрос: {doc['metadata']['question']}")
                    print(f"     📄 Контекст: {doc['document'][:100]}...")
                    print()
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Программа прервана пользователем.")
            break
        except Exception as e:
            print(f"\n❌ Ошибка: {e}")
            print("🔄 Попробуйте еще раз.")

def main():
    """
    Главная функция
    """
    print("🚀 RAG СИСТЕМА ДЛЯ РУССКИХ ВОПРОСОВ И ОТВЕТОВ")
    print("="*60)
    
    # Проверяем системные требования
    if not check_system_requirements():
        print("\n❌ Системные требования не выполнены!")
        print("Установите недостающие компоненты и попробуйте снова.")
        sys.exit(1)
    
    try:
        # Инициализируем систему
        rag = initialize_system()
        
        # Показываем информацию о системе
        show_system_info(rag)
        
        # Запускаем интерактивный режим
        interactive_mode(rag)
        
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        print("Проверьте логи и попробуйте снова.")
        sys.exit(1)

if __name__ == "__main__":
    main()
