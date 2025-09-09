#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для работы с векторной базой данных ChromaDB
"""

import os
import json
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any
import uuid

class VectorDatabase:
    """
    Класс для работы с векторной базой данных ChromaDB
    """
    
    def __init__(self, persist_directory: str = "./chroma_db", collection_name: str = "russian_qa"):
        """
        Инициализация векторной базы данных
        
        Args:
            persist_directory: Директория для сохранения базы данных
            collection_name: Название коллекции
        """
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        
        # Создаем директорию если не существует
        os.makedirs(persist_directory, exist_ok=True)
        
        # Инициализируем ChromaDB
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Получаем или создаем коллекцию
        try:
            self.collection = self.client.get_collection(name=collection_name)
            print(f"Загружена существующая коллекция: {collection_name}")
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Русский датасет вопросов и ответов"}
            )
            print(f"Создана новая коллекция: {collection_name}")
    
    def add_documents(self, documents: List[Dict[str, str]], embeddings: List[List[float]] = None):
        """
        Добавляет документы в векторную базу данных
        
        Args:
            documents: Список документов с полями 'question', 'answer', 'context'
            embeddings: Предвычисленные эмбеддинги (опционально)
        """
        if not documents:
            print("Нет документов для добавления")
            return
        
        # Подготавливаем данные
        ids = [str(uuid.uuid4()) for _ in documents]
        texts = [doc['context'] for doc in documents]
        metadatas = [
            {
                'question': doc['question'],
                'answer': doc['answer'],
                'context': doc['context']
            }
            for doc in documents
        ]
        
        # Добавляем в коллекцию
        if embeddings is not None:
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas
            )
        else:
            self.collection.add(
                ids=ids,
                documents=texts,
                metadatas=metadatas
            )
        
        print(f"Добавлено {len(documents)} документов в коллекцию")
    
    def search_similar(self, query: str, n_results: int = 5, embeddings: List[float] = None):
        """
        Поиск похожих документов по запросу
        
        Args:
            query: Текстовый запрос
            n_results: Количество результатов для возврата
            embeddings: Предвычисленные эмбеддинги запроса (опционально)
        
        Returns:
            Список похожих документов с метаданными и расстояниями
        """
        if embeddings is not None:
            results = self.collection.query(
                query_embeddings=[embeddings],
                n_results=n_results
            )
        else:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
        
        # Форматируем результаты
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'document': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None,
                    'id': results['ids'][0][i]
                })
        
        return formatted_results
    
    def get_collection_info(self):
        """
        Получает информацию о коллекции
        """
        count = self.collection.count()
        return {
            'name': self.collection_name,
            'document_count': count,
            'persist_directory': self.persist_directory
        }
    
    def reset_collection(self):
        """
        Очищает коллекцию
        """
        self.client.delete_collection(name=self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"description": "Русский датасет вопросов и ответов"}
        )
        print(f"Коллекция {self.collection_name} очищена")
    
    def load_from_json(self, json_file: str):
        """
        Загружает документы из JSON файла
        
        Args:
            json_file: Путь к JSON файлу с датасетом
        """
        with open(json_file, 'r', encoding='utf-8') as f:
            documents = json.load(f)
        
        self.add_documents(documents)
        print(f"Загружено {len(documents)} документов из {json_file}")

def test_vector_database():
    """
    Тестирование векторной базы данных
    """
    print("Тестирование векторной базы данных...")
    
    # Создаем экземпляр базы данных
    db = VectorDatabase()
    
    # Загружаем тестовые данные
    test_documents = [
        {
            "question": "Что такое ИИ?",
            "answer": "Искусственный интеллект - это технология создания умных машин.",
            "context": "Искусственный интеллект представляет собой область компьютерных наук, занимающуюся созданием интеллектуальных систем."
        },
        {
            "question": "Как работает машинное обучение?",
            "answer": "Машинное обучение использует алгоритмы для обучения на данных.",
            "context": "Машинное обучение - это метод анализа данных, который автоматизирует построение аналитических моделей."
        }
    ]
    
    # Добавляем документы
    db.add_documents(test_documents)
    
    # Тестируем поиск
    results = db.search_similar("Что такое искусственный интеллект?", n_results=2)
    
    print("\nРезультаты поиска:")
    for i, result in enumerate(results):
        print(f"{i+1}. Расстояние: {result['distance']:.4f}")
        print(f"   Документ: {result['document'][:100]}...")
        print(f"   Вопрос: {result['metadata']['question']}")
        print()
    
    # Информация о коллекции
    info = db.get_collection_info()
    print(f"Информация о коллекции: {info}")

if __name__ == "__main__":
    test_vector_database()
