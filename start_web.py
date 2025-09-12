#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для запуска веб-приложения RAG системы
"""

import os
import sys

def main():
    """Главная функция"""
    print("🌐 RAG СИСТЕМА - ВЕБ-ПРИЛОЖЕНИЕ")
    print("="*50)
    
    # Проверяем Flask
    try:
        import flask
        print("✅ Flask установлен")
    except ImportError:
        print("❌ Flask не установлен. Устанавливаем...")
        os.system(f"{sys.executable} -m pip install flask>=2.3.0")
        print("✅ Flask установлен")
    
    print("\n🚀 Запускаем веб-приложение...")
    print("📱 Откройте браузер: http://localhost:5000")
    print("⏱️  Первый запрос инициализирует систему (10-15 сек)")
    print("🛑 Для остановки нажмите Ctrl+C")
    print("="*50)
    
    try:
        from web_app import app
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\n👋 Веб-приложение остановлено")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")

if __name__ == "__main__":
    main()
