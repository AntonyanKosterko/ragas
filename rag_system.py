#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Основная RAG система для работы с русскими вопросами и ответами
"""

import os
import json
from typing import List, Dict, Any, Optional
from vector_database import VectorDatabase
from models import ModelManager

class RAGSystem:
    """
    Основная RAG система
    """
    
    def __init__(self, 
                 vector_db_path: str = "./chroma_db",
                 collection_name: str = "russian_qa",
                 embedding_model: str = "cointegrated/rubert-tiny2",
                 generation_model: str = "ai-forever/rugpt3small_based_on_gpt2"):
        """
        Инициализация RAG системы
        
        Args:
            vector_db_path: Путь к векторной базе данных
            collection_name: Название коллекции
            embedding_model: Модель для эмбеддингов
            generation_model: Модель для генерации текста
        """
        print("Инициализация RAG системы...")
        
        # Инициализируем компоненты
        self.vector_db = VectorDatabase(vector_db_path, collection_name)
        self.model_manager = ModelManager(embedding_model, generation_model)
        
        print("RAG система инициализирована успешно!")
    
    def load_dataset(self, dataset_path: str = "russian_qa_dataset.json"):
        """
        Загружает датасет в векторную базу данных
        
        Args:
            dataset_path: Путь к JSON файлу с датасетом
        """
        print(f"Загружаем датасет из {dataset_path}...")
        
        # Загружаем данные из JSON
        with open(dataset_path, 'r', encoding='utf-8') as f:
            documents = json.load(f)
        
        # Получаем эмбеддинги для контекстов
        contexts = [doc['context'] for doc in documents]
        embeddings = self.model_manager.get_embeddings(contexts)
        
        # Добавляем документы в векторную базу
        self.vector_db.add_documents(documents, embeddings)
        
        print(f"Датасет загружен: {len(documents)} документов")
    
    def ask_question(self, question: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Задает вопрос системе и получает ответ
        
        Args:
            question: Вопрос пользователя
            top_k: Количество релевантных документов для поиска
        
        Returns:
            Словарь с ответом и метаданными
        """
        print(f"Обрабатываем вопрос: {question}")
        
        # Получаем эмбеддинг вопроса
        question_embedding = self.model_manager.get_single_embedding(question)
        
        # Ищем релевантные документы
        similar_docs = self.vector_db.search_similar(
            question, 
            n_results=top_k, 
            embeddings=question_embedding
        )
        
        if not similar_docs:
            return {
                "question": question,
                "answer": "Извините, я не нашел релевантной информации для ответа на ваш вопрос.",
                "context": "",
                "similar_documents": [],
                "confidence": 0.0
            }
        
        # Проверяем, есть ли точное совпадение вопроса
        best_match = similar_docs[0]
        if best_match['distance'] < 0.3:  # Высокая схожесть
            # Используем готовый ответ из датасета
            answer = best_match['metadata']['answer']
            confidence = 0.9
        else:
            # Формируем контекст из найденных документов
            context_parts = []
            for doc in similar_docs:
                context_parts.append(doc['document'])
            
            context = "\n\n".join(context_parts)
            
            # Генерируем ответ
            answer = self.model_manager.generate_answer(question, context)
            
            # Вычисляем уверенность на основе расстояний
            distances = [doc['distance'] for doc in similar_docs if doc['distance'] is not None]
            if distances:
                # Преобразуем расстояния в уверенность (чем меньше расстояние, тем выше уверенность)
                avg_distance = sum(distances) / len(distances)
                confidence = max(0.0, min(1.0, 1.0 - avg_distance))
            else:
                confidence = 0.5
        
        return {
            "question": question,
            "answer": answer,
            "context": best_match['document'] if best_match['distance'] < 0.3 else context,
            "similar_documents": similar_docs,
            "confidence": confidence
        }
    
    def get_system_info(self) -> Dict[str, Any]:
        """
        Получает информацию о системе
        """
        vector_db_info = self.vector_db.get_collection_info()
        model_info = self.model_manager.get_model_info()
        
        return {
            "vector_database": vector_db_info,
            "models": model_info,
            "system_status": "ready"
        }
    
    def reset_system(self):
        """
        Сбрасывает систему (очищает векторную базу)
        """
        print("Сбрасываем систему...")
        self.vector_db.reset_collection()
        print("Система сброшена")

def test_rag_system():
    """
    Тестирование RAG системы
    """
    print("Тестирование RAG системы...")
    
    # Создаем RAG систему
    rag = RAGSystem()
    
    # Загружаем датасет
    rag.load_dataset()
    
    # Тестируем вопросы
    test_questions = [
        "Что такое искусственный интеллект?",
        "Как работает машинное обучение?",
        "Что такое нейронные сети?",
        "В чем разница между машинным обучением и глубоким обучением?",
        "Как работает система рекомендаций?"
    ]
    
    print("\n" + "="*50)
    print("ТЕСТИРОВАНИЕ ВОПРОСОВ")
    print("="*50)
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{i}. Вопрос: {question}")
        print("-" * 40)
        
        result = rag.ask_question(question)
        
        print(f"Ответ: {result['answer']}")
        print(f"Уверенность: {result['confidence']:.2f}")
        print(f"Найдено релевантных документов: {len(result['similar_documents'])}")
        
        if result['similar_documents']:
            print("Релевантные документы:")
            for j, doc in enumerate(result['similar_documents'][:2], 1):
                print(f"  {j}. Расстояние: {doc['distance']:.4f}")
                print(f"     Вопрос: {doc['metadata']['question']}")
    
    # Информация о системе
    print("\n" + "="*50)
    print("ИНФОРМАЦИЯ О СИСТЕМЕ")
    print("="*50)
    
    info = rag.get_system_info()
    print(f"Векторная база данных: {info['vector_database']}")
    print(f"Модели: {info['models']}")

if __name__ == "__main__":
    test_rag_system()
