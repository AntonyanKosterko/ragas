// JavaScript для RAG веб-приложения

class RAGApp {
    constructor() {
        this.questionsCount = 0;
        this.totalTime = 0;
        this.isSystemReady = false;
        this.isTyping = false;
        
        this.initializeElements();
        this.bindEvents();
        this.checkSystemStatus();
    }
    
    initializeElements() {
        this.chatContainer = document.getElementById('chat-container');
        this.questionInput = document.getElementById('question-input');
        this.sendButton = document.getElementById('send-button');
        this.systemStatus = document.getElementById('system-status');
        this.systemStatusDetails = document.getElementById('system-status-details');
        this.questionsCountEl = document.getElementById('questions-count');
        this.avgTimeEl = document.getElementById('avg-time');
        this.similarDocsEl = document.getElementById('similar-documents');
        this.clearChatBtn = document.getElementById('clear-chat');
        this.systemInfoBtn = document.getElementById('system-info');
        this.resetSystemBtn = document.getElementById('reset-system');
    }
    
    bindEvents() {
        // Отправка вопроса
        this.sendButton.addEventListener('click', () => this.sendQuestion());
        this.questionInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendQuestion();
            }
        });
        
        // Примеры вопросов
        document.querySelectorAll('.example-question').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const question = e.target.getAttribute('data-question');
                this.questionInput.value = question;
                this.sendQuestion();
            });
        });
        
        // Очистка чата
        this.clearChatBtn.addEventListener('click', () => this.clearChat());
        
        // Информация о системе
        this.systemInfoBtn.addEventListener('click', () => this.showSystemInfo());
        
        // Сброс системы
        this.resetSystemBtn.addEventListener('click', () => this.resetSystem());
    }
    
    async checkSystemStatus() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();
            
            if (data.ready) {
                this.isSystemReady = true;
                this.updateSystemStatus('ready', 'Система готова');
                this.enableInput();
                this.loadSystemInfo();
            } else if (data.error) {
                this.updateSystemStatus('error', 'Ошибка инициализации');
                this.showError('Ошибка инициализации системы: ' + data.error);
                // Добавляем кнопку перезапуска
                this.addRestartButton();
                return;
            } else {
                const progress = data.progress || 'Инициализация...';
                this.updateSystemStatus('loading', progress);
                // Проверяем снова через 2 секунды
                setTimeout(() => this.checkSystemStatus(), 2000);
            }
        } catch (error) {
            this.updateSystemStatus('error', 'Ошибка подключения');
            this.showError('Ошибка подключения к серверу: ' + error.message);
            // При ошибке сети проверяем снова через 5 секунд
            setTimeout(() => this.checkSystemStatus(), 5000);
        }
    }
    
    updateSystemStatus(status, message) {
        const statusClass = status === 'ready' ? 'ready' : status === 'error' ? 'error' : 'loading';
        const icon = status === 'ready' ? 'fa-check-circle' : status === 'error' ? 'fa-exclamation-circle' : 'fa-spinner fa-spin';
        
        this.systemStatus.innerHTML = `
            <span class="status-indicator ${statusClass}"></span>
            <i class="fas ${icon} me-1"></i>
            ${message}
        `;
    }
    
    enableInput() {
        this.questionInput.disabled = false;
        this.sendButton.disabled = false;
        this.questionInput.focus();
    }
    
    async sendQuestion() {
        const question = this.questionInput.value.trim();
        if (!question || !this.isSystemReady) return;
        
        // Добавляем вопрос пользователя в чат
        this.addMessage('user', question);
        this.questionInput.value = '';
        this.sendButton.disabled = true;
        
        // Показываем индикатор печати
        this.showTypingIndicator();
        
        try {
            const response = await fetch('/api/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: question })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                // Убираем индикатор печати
                this.hideTypingIndicator();
                
                // Добавляем ответ в чат
                this.addMessage('assistant', data.answer, {
                    confidence: data.confidence,
                    processingTime: data.processing_time,
                    similarDocuments: data.similar_documents
                });
                
                // Обновляем статистику
                this.updateStatistics(data.processing_time);
                
                // Показываем релевантные документы
                this.showSimilarDocuments(data.similar_documents);
                
            } else {
                this.hideTypingIndicator();
                this.showError(data.error || 'Ошибка обработки вопроса');
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.showError('Ошибка сети: ' + error.message);
        } finally {
            this.sendButton.disabled = false;
        }
    }
    
    addMessage(type, content, metadata = {}) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        
        let confidenceBar = '';
        if (metadata.confidence !== undefined) {
            const confidencePercent = Math.round(metadata.confidence * 100);
            confidenceBar = `
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${confidencePercent}%"></div>
                </div>
            `;
        }
        
        let metaInfo = '';
        if (metadata.processingTime !== undefined) {
            metaInfo = `
                <div class="message-meta">
                    Уверенность: ${Math.round(metadata.confidence * 100)}% | 
                    Время: ${metadata.processingTime.toFixed(2)}с
                </div>
            `;
        }
        
        messageDiv.innerHTML = `
            <div class="message-content">
                ${content}
                ${confidenceBar}
            </div>
            ${metaInfo}
        `;
        
        this.chatContainer.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    showTypingIndicator() {
        if (this.isTyping) return;
        
        this.isTyping = true;
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message assistant typing-message';
        typingDiv.id = 'typing-indicator';
        typingDiv.innerHTML = `
            <div class="message-content">
                <div class="typing-indicator">
                    <span>Система печатает</span>
                    <div class="typing-dots">
                        <span></span>
                        <span></span>
                        <span></span>
                    </div>
                </div>
            </div>
        `;
        
        this.chatContainer.appendChild(typingDiv);
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
        this.isTyping = false;
    }
    
    showSimilarDocuments(documents) {
        if (!documents || documents.length === 0) {
            this.similarDocsEl.innerHTML = '<p class="text-muted text-center">Релевантные документы не найдены</p>';
            return;
        }
        
        let html = '';
        documents.forEach((doc, index) => {
            const distance = doc.distance ? doc.distance.toFixed(4) : 'N/A';
            const question = doc.metadata?.question || 'Неизвестно';
            const context = doc.document ? doc.document.substring(0, 100) + '...' : '';
            
            html += `
                <div class="similar-doc">
                    <div class="doc-distance">Расстояние: ${distance}</div>
                    <div class="doc-question">${question}</div>
                    <div class="doc-context">${context}</div>
                </div>
            `;
        });
        
        this.similarDocsEl.innerHTML = html;
    }
    
    updateStatistics(processingTime) {
        this.questionsCount++;
        this.totalTime += processingTime;
        
        this.questionsCountEl.textContent = this.questionsCount;
        this.avgTimeEl.textContent = (this.totalTime / this.questionsCount).toFixed(2);
    }
    
    clearChat() {
        const welcomeMessage = this.chatContainer.querySelector('.welcome-message');
        this.chatContainer.innerHTML = '';
        if (welcomeMessage) {
            this.chatContainer.appendChild(welcomeMessage);
        }
        
        this.questionsCount = 0;
        this.totalTime = 0;
        this.questionsCountEl.textContent = '0';
        this.avgTimeEl.textContent = '-';
        this.similarDocsEl.innerHTML = '<p class="text-muted text-center">Выберите вопрос для просмотра релевантных документов</p>';
    }
    
    async loadSystemInfo() {
        try {
            const response = await fetch('/api/system_info');
            const data = await response.json();
            
            if (response.ok) {
                this.systemStatusDetails.innerHTML = `
                    <div class="row">
                        <div class="col-6">
                            <strong>Документов:</strong><br>
                            <span class="text-primary">${data.vector_database.document_count}</span>
                        </div>
                        <div class="col-6">
                            <strong>Устройство:</strong><br>
                            <span class="text-success">${data.models.embedding_model.device}</span>
                        </div>
                    </div>
                    <hr>
                    <div class="row">
                        <div class="col-12">
                            <strong>Модель эмбеддингов:</strong><br>
                            <small class="text-muted">${data.models.embedding_model.name}</small>
                        </div>
                    </div>
                    <div class="row mt-2">
                        <div class="col-12">
                            <strong>Модель генерации:</strong><br>
                            <small class="text-muted">${data.models.generation_model.name}</small>
                        </div>
                    </div>
                `;
            }
        } catch (error) {
            console.error('Ошибка загрузки информации о системе:', error);
        }
    }
    
    async showSystemInfo() {
        const modal = new bootstrap.Modal(document.getElementById('systemInfoModal'));
        
        try {
            const response = await fetch('/api/system_info');
            const data = await response.json();
            
            if (response.ok) {
                document.getElementById('system-info-content').innerHTML = `
                    <div class="row">
                        <div class="col-md-6">
                            <h6>Векторная база данных</h6>
                            <ul class="list-unstyled">
                                <li><strong>Название:</strong> ${data.vector_database.name}</li>
                                <li><strong>Документов:</strong> ${data.vector_database.document_count}</li>
                                <li><strong>Путь:</strong> ${data.vector_database.persist_directory}</li>
                            </ul>
                        </div>
                        <div class="col-md-6">
                            <h6>Модели</h6>
                            <ul class="list-unstyled">
                                <li><strong>Эмбеддинги:</strong> ${data.models.embedding_model.name}</li>
                                <li><strong>Генерация:</strong> ${data.models.generation_model.name}</li>
                                <li><strong>Устройство:</strong> ${data.models.embedding_model.device}</li>
                                <li><strong>Размерность:</strong> ${data.models.embedding_model.embedding_dim}</li>
                            </ul>
                        </div>
                    </div>
                    <div class="row mt-3">
                        <div class="col-12">
                            <h6>Система</h6>
                            <ul class="list-unstyled">
                                <li><strong>Статус:</strong> <span class="text-success">Готова</span></li>
                                <li><strong>CUDA доступен:</strong> ${data.models.cuda_available ? 'Да' : 'Нет'}</li>
                                <li><strong>GPU устройств:</strong> ${data.models.cuda_device_count}</li>
                            </ul>
                        </div>
                    </div>
                `;
            } else {
                document.getElementById('system-info-content').innerHTML = `
                    <div class="alert alert-danger">
                        Ошибка загрузки информации: ${data.error}
                    </div>
                `;
            }
        } catch (error) {
            document.getElementById('system-info-content').innerHTML = `
                <div class="alert alert-danger">
                    Ошибка сети: ${error.message}
                </div>
            `;
        }
        
        modal.show();
    }
    
    async resetSystem() {
        if (!confirm('Вы уверены, что хотите сбросить систему? Это очистит все данные.')) {
            return;
        }
        
        try {
            const response = await fetch('/api/reset', {
                method: 'POST'
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.showSuccess('Система успешно сброшена');
                this.clearChat();
                this.loadSystemInfo();
            } else {
                this.showError('Ошибка сброса системы: ' + data.error);
            }
        } catch (error) {
            this.showError('Ошибка сети: ' + error.message);
        }
    }
    
    showError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.innerHTML = `<i class="fas fa-exclamation-triangle me-2"></i>${message}`;
        this.chatContainer.appendChild(errorDiv);
        this.scrollToBottom();
    }
    
    showSuccess(message) {
        const successDiv = document.createElement('div');
        successDiv.className = 'success-message';
        successDiv.innerHTML = `<i class="fas fa-check-circle me-2"></i>${message}`;
        this.chatContainer.appendChild(successDiv);
        this.scrollToBottom();
    }
    
    scrollToBottom() {
        this.chatContainer.scrollTop = this.chatContainer.scrollHeight;
    }
    
    addRestartButton() {
        // Проверяем, есть ли уже кнопка перезапуска
        if (document.getElementById('restart-button')) return;
        
        const restartBtn = document.createElement('button');
        restartBtn.id = 'restart-button';
        restartBtn.className = 'btn btn-warning btn-sm mt-2';
        restartBtn.innerHTML = '<i class="fas fa-redo me-1"></i>Перезапустить инициализацию';
        restartBtn.addEventListener('click', () => this.restartInitialization());
        
        this.systemStatusDetails.appendChild(restartBtn);
    }
    
    async restartInitialization() {
        try {
            const response = await fetch('/api/restart', {
                method: 'POST'
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.showSuccess('Инициализация перезапущена');
                // Убираем кнопку перезапуска
                const restartBtn = document.getElementById('restart-button');
                if (restartBtn) restartBtn.remove();
                
                // Сбрасываем состояние
                this.isSystemReady = false;
                this.updateSystemStatus('loading', 'Перезапускаем инициализацию...');
                this.disableInput();
                
                // Начинаем проверку статуса снова
                setTimeout(() => this.checkSystemStatus(), 2000);
            } else {
                this.showError('Ошибка перезапуска: ' + data.error);
            }
        } catch (error) {
            this.showError('Ошибка сети: ' + error.message);
        }
    }
    
    disableInput() {
        this.questionInput.disabled = true;
        this.sendButton.disabled = true;
    }
}

// Инициализация приложения при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    new RAGApp();
});
