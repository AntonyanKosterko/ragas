#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для проверки всех компонентов RAG системы
"""

import os
import sys
import time
import json
from datetime import datetime

def check_file_exists(filename, description):
    """Проверяет существование файла"""
    if os.path.exists(filename):
        print(f"✅ {description}: {filename}")
        return True
    else:
        print(f"❌ {description}: {filename} - НЕ НАЙДЕН")
        return False

def check_python_packages():
    """Проверяет установленные Python пакеты"""
    print("\n🔍 Проверяем Python пакеты...")
    
    required_packages = [
        'torch', 'transformers', 'sentence_transformers', 
        'chromadb', 'langchain', 'numpy', 'pandas'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - НЕ УСТАНОВЛЕН")
            missing_packages.append(package)
    
    return len(missing_packages) == 0

def check_gpu():
    """Проверяет доступность GPU"""
    print("\n🖥️  Проверяем GPU...")
    
    try:
        import torch
        if torch.cuda.is_available():
            gpu_count = torch.cuda.device_count()
            gpu_name = torch.cuda.get_device_name(0)
            print(f"✅ GPU доступен: {gpu_name}")
            print(f"✅ Количество GPU: {gpu_count}")
            return True
        else:
            print("⚠️  GPU недоступен, будет использоваться CPU")
            return False
    except ImportError:
        print("❌ PyTorch не установлен")
        return False

def check_system_resources():
    """Проверяет системные ресурсы"""
    print("\n💾 Проверяем системные ресурсы...")
    
    # Проверяем память
    try:
        with open('/proc/meminfo', 'r') as f:
            meminfo = f.read()
            for line in meminfo.split('\n'):
                if 'MemTotal' in line:
                    total_mem = int(line.split()[1]) // 1024 // 1024  # GB
                    print(f"✅ Общая память: {total_mem} GB")
                    if total_mem < 8:
                        print("⚠️  Рекомендуется минимум 8GB RAM")
                    break
    except:
        print("⚠️  Не удалось проверить память")
    
    # Проверяем диск
    try:
        import shutil
        total, used, free = shutil.disk_usage("/")
        free_gb = free // (1024**3)
        print(f"✅ Свободное место на диске: {free_gb} GB")
        if free_gb < 10:
            print("⚠️  Рекомендуется минимум 10GB свободного места")
    except:
        print("⚠️  Не удалось проверить диск")

def test_components():
    """Тестирует основные компоненты"""
    print("\n🧪 Тестируем компоненты...")
    
    results = {}
    
    # Тест 1: Создание датасета
    print("\n1. Тестируем создание датасета...")
    try:
        from russian_qa_dataset import create_russian_qa_dataset
        dataset = create_russian_qa_dataset()
        results['dataset'] = len(dataset) > 0
        print(f"✅ Датасет создан: {len(dataset)} документов")
    except Exception as e:
        print(f"❌ Ошибка создания датасета: {e}")
        results['dataset'] = False
    
    # Тест 2: Векторная база данных
    print("\n2. Тестируем векторную базу данных...")
    try:
        from vector_database import VectorDatabase
        db = VectorDatabase()
        results['vector_db'] = True
        print("✅ Векторная база данных работает")
    except Exception as e:
        print(f"❌ Ошибка векторной базы: {e}")
        results['vector_db'] = False
    
    # Тест 3: Модели
    print("\n3. Тестируем модели...")
    try:
        from models import ModelManager
        model_manager = ModelManager()
        test_embedding = model_manager.get_single_embedding("тест")
        results['models'] = len(test_embedding) > 0
        print("✅ Модели работают")
    except Exception as e:
        print(f"❌ Ошибка моделей: {e}")
        results['models'] = False
    
    # Тест 4: RAG система
    print("\n4. Тестируем RAG систему...")
    try:
        from rag_system import RAGSystem
        rag = RAGSystem()
        rag.load_dataset()
        result = rag.ask_question("Что такое ИИ?")
        results['rag_system'] = 'answer' in result
        print("✅ RAG система работает")
    except Exception as e:
        print(f"❌ Ошибка RAG системы: {e}")
        results['rag_system'] = False
    
    return results

def generate_report(results):
    """Генерирует отчет о проверке"""
    print("\n" + "="*60)
    print("📋 ОТЧЕТ О ПРОВЕРКЕ СИСТЕМЫ")
    print("="*60)
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"Дата проверки: {timestamp}")
    print(f"Python версия: {sys.version}")
    
    # Статус компонентов
    print(f"\n🔧 Статус компонентов:")
    for component, status in results.items():
        status_icon = "✅" if status else "❌"
        print(f"   {status_icon} {component}")
    
    # Общий статус
    all_working = all(results.values())
    if all_working:
        print(f"\n🎉 ВСЕ КОМПОНЕНТЫ РАБОТАЮТ КОРРЕКТНО!")
        print("Система готова к использованию.")
    else:
        print(f"\n⚠️  НЕКОТОРЫЕ КОМПОНЕНТЫ ТРЕБУЮТ ВНИМАНИЯ")
        print("Проверьте ошибки выше и исправьте их.")
    
    # Рекомендации
    print(f"\n📝 Рекомендации:")
    print("1. Запустите 'python run_rag.py' для интерактивного режима")
    print("2. Запустите 'python demo.py' для демонстрации")
    print("3. Запустите 'python test_rag.py batch' для пакетного тестирования")
    print("4. Изучите README.md для подробной документации")
    
    # Сохраняем отчет
    report_data = {
        'timestamp': timestamp,
        'python_version': sys.version,
        'components': results,
        'overall_status': all_working
    }
    
    with open('system_check_report.json', 'w', encoding='utf-8') as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 Отчет сохранен в system_check_report.json")

def main():
    """Главная функция"""
    print("🔍 ПРОВЕРКА RAG СИСТЕМЫ")
    print("="*60)
    
    # Проверяем файлы
    print("📁 Проверяем файлы...")
    files_to_check = [
        ('russian_qa_dataset.py', 'Скрипт создания датасета'),
        ('vector_database.py', 'Модуль векторной базы данных'),
        ('models.py', 'Модуль моделей'),
        ('rag_system.py', 'Основная RAG система'),
        ('test_rag.py', 'Скрипт тестирования'),
        ('run_rag.py', 'Главный скрипт'),
        ('requirements.txt', 'Файл зависимостей'),
        ('README.md', 'Документация')
    ]
    
    all_files_exist = True
    for filename, description in files_to_check:
        if not check_file_exists(filename, description):
            all_files_exist = False
    
    if not all_files_exist:
        print("\n❌ Некоторые файлы отсутствуют!")
        return
    
    # Проверяем пакеты
    if not check_python_packages():
        print("\n❌ Некоторые пакеты не установлены!")
        print("Запустите: pip install -r requirements.txt")
        return
    
    # Проверяем GPU
    gpu_available = check_gpu()
    
    # Проверяем ресурсы
    check_system_resources()
    
    # Тестируем компоненты
    results = test_components()
    
    # Генерируем отчет
    generate_report(results)

if __name__ == "__main__":
    main()
