#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Упрощенное веб-приложение для RAG системы
"""

import os
import json
import time
from datetime import datetime
from flask import Flask, render_template, request, jsonify

# Инициализируем Flask приложение
app = Flask(__name__)
app.secret_key = 'rag_system_secret_key_2025'

# Глобальная переменная для RAG системы
rag_system = None

def init_rag_system():
    """Инициализирует RAG систему"""
    global rag_system
    if rag_system is None:
        print("🔄 Инициализируем RAG систему...")
        from rag_system import RAGSystem
        rag_system = RAGSystem()
        rag_system.load_dataset()
        print("✅ RAG система готова!")

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@app.route('/api/status')
def api_status():
    """API для проверки статуса системы"""
    global rag_system
    
    if rag_system is None:
        try:
            init_rag_system()
            return jsonify({
                'ready': True,
                'error': None,
                'message': 'Система инициализирована',
                'timestamp': datetime.now().isoformat()
            })
        except Exception as e:
            return jsonify({
                'ready': False,
                'error': str(e),
                'message': 'Ошибка инициализации',
                'timestamp': datetime.now().isoformat()
            })
    else:
        return jsonify({
            'ready': True,
            'error': None,
            'message': 'Система готова',
            'timestamp': datetime.now().isoformat()
        })

@app.route('/api/ask', methods=['POST'])
def api_ask():
    """API для отправки вопроса"""
    global rag_system
    
    if rag_system is None:
        try:
            init_rag_system()
        except Exception as e:
            return jsonify({
                'error': f'Ошибка инициализации: {str(e)}',
                'ready': False
            }), 503
    
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({
                'error': 'Вопрос не может быть пустым'
            }), 400
        
        # Обрабатываем вопрос
        start_time = time.time()
        result = rag_system.ask_question(question)
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        return jsonify({
            'question': result['question'],
            'answer': result['answer'],
            'confidence': result['confidence'],
            'processing_time': processing_time,
            'similar_documents': result['similar_documents'][:3],
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Ошибка обработки вопроса: {str(e)}'
        }), 500

@app.route('/api/system_info')
def api_system_info():
    """API для получения информации о системе"""
    global rag_system
    
    if rag_system is None:
        return jsonify({
            'error': 'Система не инициализирована'
        }), 503
    
    try:
        info = rag_system.get_system_info()
        return jsonify(info)
    except Exception as e:
        return jsonify({
            'error': f'Ошибка получения информации: {str(e)}'
        }), 500

if __name__ == '__main__':
    # Создаем директорию для шаблонов
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    print("🚀 Запускаем упрощенное веб-приложение RAG системы...")
    print("📱 Откройте браузер и перейдите по адресу: http://localhost:5000")
    print("🔄 Система инициализируется при первом запросе")
    
    # Запускаем Flask приложение
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
