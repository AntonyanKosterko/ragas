#!/bin/bash

# Скрипт для быстрого запуска RAG системы

echo "🚀 RAG СИСТЕМА - БЫСТРЫЙ ЗАПУСК"
echo "=================================="

# Проверяем виртуальное окружение
if [ ! -d "rag_env" ]; then
    echo "❌ Виртуальное окружение не найдено!"
    echo "Создайте его командой: python3 -m venv rag_env"
    exit 1
fi

# Активируем виртуальное окружение
echo "🔧 Активируем виртуальное окружение..."
source rag_env/bin/activate

# Проверяем зависимости
echo "📦 Проверяем зависимости..."
python -c "import torch, transformers, sentence_transformers, chromadb" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Не все зависимости установлены!"
    echo "Установите их командой: pip install -r requirements.txt"
    exit 1
fi

echo "✅ Все зависимости установлены"

# Проверяем GPU
echo "🖥️  Проверяем GPU..."
python -c "import torch; print('GPU доступен:' if torch.cuda.is_available() else 'GPU недоступен')"

# Запускаем систему
echo ""
echo "🎯 Запускаем RAG систему..."
echo "Для выхода введите 'quit' или 'exit'"
echo ""

python run_rag.py
