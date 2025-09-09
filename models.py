#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для работы с моделями эмбеддингов и генерации текста
"""

import torch
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from typing import List, Dict, Any
import numpy as np

class EmbeddingModel:
    """
    Класс для работы с моделью эмбеддингов
    """
    
    def __init__(self, model_name: str = "cointegrated/rubert-tiny2"):
        """
        Инициализация модели эмбеддингов
        
        Args:
            model_name: Название модели для эмбеддингов
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        print(f"Загружаем модель эмбеддингов: {model_name}")
        print(f"Устройство: {self.device}")
        
        # Загружаем модель
        self.model = SentenceTransformer(model_name, device=self.device)
        
        # Получаем размерность эмбеддингов
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        print(f"Размерность эмбеддингов: {self.embedding_dim}")
    
    def encode_texts(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Кодирует тексты в эмбеддинги
        
        Args:
            texts: Список текстов для кодирования
            batch_size: Размер батча для обработки
        
        Returns:
            Список эмбеддингов
        """
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_tensor=False,
            show_progress_bar=True
        )
        
        return embeddings.tolist()
    
    def encode_single_text(self, text: str) -> List[float]:
        """
        Кодирует один текст в эмбеддинг
        
        Args:
            text: Текст для кодирования
        
        Returns:
            Эмбеддинг текста
        """
        embedding = self.model.encode([text], convert_to_tensor=False)
        return embedding[0].tolist()

class TextGenerationModel:
    """
    Класс для работы с моделью генерации текста
    """
    
    def __init__(self, model_name: str = "ai-forever/rugpt3small_based_on_gpt2"):
        """
        Инициализация модели генерации текста
        
        Args:
            model_name: Название модели для генерации
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        print(f"Загружаем модель генерации: {model_name}")
        print(f"Устройство: {self.device}")
        
        # Загружаем токенизатор и модель
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            device_map="auto" if self.device == "cuda" else None
        )
        
        # Настраиваем паддинг токен
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Создаем пайплайн для генерации
        self.generator = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
        )
    
    def generate_answer(self, question: str, context: str, max_length: int = 150) -> str:
        """
        Генерирует ответ на основе вопроса и контекста
        
        Args:
            question: Вопрос пользователя
            context: Контекст для генерации ответа
            max_length: Максимальная длина генерируемого текста
        
        Returns:
            Сгенерированный ответ
        """
        # Формируем более структурированный промпт
        prompt = f"Контекст: {context}\n\nВопрос: {question}\n\nОтвет:"
        
        # Генерируем ответ с улучшенными параметрами
        result = self.generator(
            prompt,
            max_new_tokens=100,
            num_return_sequences=1,
            temperature=0.3,
            do_sample=True,
            top_p=0.9,
            top_k=50,
            repetition_penalty=1.2,
            pad_token_id=self.tokenizer.eos_token_id,
            eos_token_id=self.tokenizer.eos_token_id,
            truncation=True
        )
        
        # Извлекаем сгенерированный текст
        generated_text = result[0]['generated_text']
        
        # Убираем промпт из результата
        answer = generated_text[len(prompt):].strip()
        
        # Очищаем ответ от лишних символов и обрезаем по первому предложению
        sentences = answer.split('.')
        if len(sentences) > 1:
            answer = sentences[0] + '.'
        
        # Убираем лишние пробелы и переносы строк
        answer = ' '.join(answer.split())
        
        return answer

class ModelManager:
    """
    Менеджер для управления моделями
    """
    
    def __init__(self, embedding_model_name: str = "cointegrated/rubert-tiny2", 
                 generation_model_name: str = "ai-forever/rugpt3small_based_on_gpt2"):
        """
        Инициализация менеджера моделей
        
        Args:
            embedding_model_name: Название модели эмбеддингов
            generation_model_name: Название модели генерации
        """
        self.embedding_model = EmbeddingModel(embedding_model_name)
        self.generation_model = TextGenerationModel(generation_model_name)
    
    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Получает эмбеддинги для списка текстов
        """
        return self.embedding_model.encode_texts(texts)
    
    def get_single_embedding(self, text: str) -> List[float]:
        """
        Получает эмбеддинг для одного текста
        """
        return self.embedding_model.encode_single_text(text)
    
    def generate_answer(self, question: str, context: str) -> str:
        """
        Генерирует ответ на основе вопроса и контекста
        """
        return self.generation_model.generate_answer(question, context)
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Получает информацию о загруженных моделях
        """
        return {
            "embedding_model": {
                "name": self.embedding_model.model_name,
                "device": self.embedding_model.device,
                "embedding_dim": self.embedding_model.embedding_dim
            },
            "generation_model": {
                "name": self.generation_model.model_name,
                "device": self.generation_model.device
            },
            "cuda_available": torch.cuda.is_available(),
            "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0
        }

def test_models():
    """
    Тестирование моделей
    """
    print("Тестирование моделей...")
    
    # Создаем менеджер моделей
    model_manager = ModelManager()
    
    # Тестируем эмбеддинги
    test_texts = [
        "Что такое искусственный интеллект?",
        "Как работает машинное обучение?",
        "Что такое нейронные сети?"
    ]
    
    print("\nТестируем эмбеддинги...")
    embeddings = model_manager.get_embeddings(test_texts)
    print(f"Получено {len(embeddings)} эмбеддингов размерности {len(embeddings[0])}")
    
    # Тестируем генерацию
    print("\nТестируем генерацию...")
    question = "Что такое ИИ?"
    context = "Искусственный интеллект - это область компьютерных наук, которая занимается созданием интеллектуальных машин."
    
    answer = model_manager.generate_answer(question, context)
    print(f"Вопрос: {question}")
    print(f"Контекст: {context}")
    print(f"Ответ: {answer}")
    
    # Информация о моделях
    info = model_manager.get_model_info()
    print(f"\nИнформация о моделях: {info}")

if __name__ == "__main__":
    test_models()
