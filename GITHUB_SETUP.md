# Инструкция по добавлению RAG проекта в GitHub

## 📋 Последовательность действий

### 1. Подготовка проекта

#### 1.1 Проверяем структуру файлов
```bash
# Убеждаемся, что мы в директории проекта
cd /home/ubuntu/RAG

# Проверяем, что .gitignore создан
ls -la .gitignore

# Проверяем, какие файлы будут добавлены в репозиторий
git status
```

#### 1.2 Инициализируем Git репозиторий
```bash
# Инициализируем Git репозиторий
git init

# Добавляем все файлы (с учетом .gitignore)
git add .

# Проверяем, что будет добавлено
git status
```

### 2. Создание первого коммита

#### 2.1 Настраиваем Git (если еще не настроен)
```bash
# Устанавливаем имя пользователя
git config --global user.name "Ваше Имя"

# Устанавливаем email
git config --global user.email "ваш.email@example.com"
```

#### 2.2 Создаем первый коммит
```bash
# Создаем коммит с описанием
git commit -m "Initial commit: RAG система для русских вопросов и ответов

- Создана полнофункциональная RAG система
- Русский датасет QA (15 пар вопрос-ответ)
- Векторная база данных ChromaDB
- Модели эмбеддингов и генерации на русском языке
- Полная документация и тестирование
- Оптимизация для GPU (RTX 3090)"
```

### 3. Создание репозитория на GitHub

#### 3.1 Создаем репозиторий на GitHub
1. Переходим на [GitHub.com](https://github.com)
2. Нажимаем кнопку **"New"** или **"+"** → **"New repository"**
3. Заполняем форму:
   - **Repository name**: `rag-russian-qa` (или любое другое название)
   - **Description**: `RAG система для русских вопросов и ответов с использованием ChromaDB и русских моделей ИИ`
   - **Visibility**: Public (или Private, если хотите)
   - **НЕ** добавляем README, .gitignore, license (они уже есть)
4. Нажимаем **"Create repository"**

#### 3.2 Получаем URL репозитория
После создания репозитория GitHub покажет команды. Скопируйте URL репозитория (например: `https://github.com/username/rag-russian-qa.git`)

### 4. Подключение локального репозитория к GitHub

#### 4.1 Добавляем remote origin
```bash
# Заменяем URL на ваш реальный URL репозитория
git remote add origin https://github.com/ВАШ_USERNAME/rag-russian-qa.git

# Проверяем подключение
git remote -v
```

#### 4.2 Отправляем код на GitHub
```bash
# Отправляем код в основную ветку
git push -u origin main

# Если основная ветка называется master, используйте:
# git push -u origin master
```

### 5. Проверка и настройка репозитория

#### 5.1 Проверяем, что все загружено
1. Переходим на страницу репозитория на GitHub
2. Убеждаемся, что все файлы загружены
3. Проверяем, что README.md отображается корректно

#### 5.2 Настраиваем описание репозитория
1. На странице репозитория нажимаем **"Settings"**
2. В разделе **"About"** добавляем:
   - **Description**: `RAG система для русских вопросов и ответов`
   - **Topics**: `rag`, `russian`, `nlp`, `chromadb`, `huggingface`, `pytorch`, `ai`, `qa-system`
   - **Website**: (опционально)

### 6. Дополнительные настройки

#### 6.1 Создаем файл лицензии (опционально)
```bash
# Создаем MIT лицензию
cat > LICENSE << 'EOF'
MIT License

Copyright (c) 2025 [Ваше Имя]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF

# Добавляем лицензию в репозиторий
git add LICENSE
git commit -m "Add MIT license"
git push
```

#### 6.2 Создаем GitHub Actions для CI/CD (опционально)
```bash
# Создаем директорию для GitHub Actions
mkdir -p .github/workflows

# Создаем workflow для тестирования
cat > .github/workflows/test.yml << 'EOF'
name: Test RAG System

on:
  push:
    branches: [ main, master ]
  pull_request:
    branches: [ main, master ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Test system components
      run: |
        python russian_qa_dataset.py
        python -c "from vector_database import VectorDatabase; print('Vector DB OK')"
        python -c "from models import ModelManager; print('Models OK')"
EOF

# Добавляем workflow в репозиторий
git add .github/
git commit -m "Add GitHub Actions workflow for testing"
git push
```

### 7. Создание релиза (опционально)

#### 7.1 Создаем тег версии
```bash
# Создаем тег для первой версии
git tag -a v1.0.0 -m "Первая версия RAG системы"

# Отправляем тег на GitHub
git push origin v1.0.0
```

#### 7.2 Создаем релиз на GitHub
1. Переходим на страницу репозитория
2. Нажимаем **"Releases"** → **"Create a new release"**
3. Выбираем тег `v1.0.0`
4. Заголовок: `RAG System v1.0.0`
5. Описание:
```markdown
## 🎉 Первый релиз RAG системы

### ✨ Возможности:
- Полнофункциональная RAG система для русских вопросов и ответов
- Русский датасет QA (15 пар вопрос-ответ)
- Векторная база данных ChromaDB
- Модели эмбеддингов и генерации на русском языке
- GPU оптимизация (CUDA)
- Полная документация и тестирование

### 🚀 Быстрый старт:
```bash
git clone https://github.com/ВАШ_USERNAME/rag-russian-qa.git
cd rag-russian-qa
python3 -m venv rag_env
source rag_env/bin/activate
pip install -r requirements.txt
python run_rag.py
```

### 📊 Системные требования:
- Python 3.8+
- 8GB+ RAM
- NVIDIA GPU с 8GB+ VRAM (рекомендуется)
- 10GB+ свободного места на диске
```

### 8. Обновление репозитория

#### 8.1 Команды для обновления
```bash
# Добавляем изменения
git add .

# Создаем коммит
git commit -m "Описание изменений"

# Отправляем на GitHub
git push
```

#### 8.2 Примеры коммитов
```bash
# Добавление новых функций
git commit -m "feat: добавлена поддержка новых моделей"

# Исправление ошибок
git commit -m "fix: исправлена ошибка в генерации ответов"

# Обновление документации
git commit -m "docs: обновлена документация по установке"

# Улучшение производительности
git commit -m "perf: оптимизирована загрузка моделей"
```

## 🔍 Проверочный список

### ✅ Перед загрузкой на GitHub:
- [ ] `.gitignore` создан и настроен
- [ ] Виртуальное окружение `rag_env/` исключено
- [ ] Большие файлы моделей исключены
- [ ] README.md содержит актуальную информацию
- [ ] Все Python файлы работают корректно
- [ ] Документация полная и актуальная

### ✅ После загрузки на GitHub:
- [ ] Все файлы загружены корректно
- [ ] README.md отображается на главной странице
- [ ] Описание репозитория заполнено
- [ ] Topics добавлены
- [ ] Лицензия указана (если добавлена)

## 🚨 Важные замечания

### ⚠️ Безопасность:
- **НЕ** добавляйте API ключи или пароли в репозиторий
- **НЕ** добавляйте личные данные
- **НЕ** добавляйте большие файлы моделей (используйте Git LFS или внешние ссылки)

### 📁 Размер репозитория:
- Текущий размер проекта: ~5-10MB (без моделей)
- Модели загружаются автоматически при первом запуске
- Используйте `.gitignore` для исключения больших файлов

### 🔄 Обновления:
- Регулярно обновляйте зависимости в `requirements.txt`
- Обновляйте документацию при изменении функциональности
- Используйте семантическое версионирование для релизов

## 📞 Поддержка

Если возникли проблемы:
1. Проверьте логи ошибок
2. Убедитесь в правильности URL репозитория
3. Проверьте права доступа к репозиторию
4. Создайте issue в репозитории для получения помощи

---

**Удачного размещения проекта на GitHub! 🚀**
