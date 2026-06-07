# Testing Strategy — Library Management System

## Інструменти
- **pytest** — основний фреймворк
- **pytest-cov** — покриття коду
- **Звіти:** junit.xml (SonarQube), coverage.xml (SonarQube), htmlcov/ (людина)

## Запуск тестів

```bash
# Усі тести з покриттям
python -m pytest tests/ -v

# Тільки unit
python -m pytest tests/unit/ -v

# Тільки integration
python -m pytest tests/integration/ -v

# З HTML звітом
python -m pytest tests/ --cov=src --cov-report=html:reports/htmlcov

# Перевірка порогу покриття
python -m pytest tests/ --cov=src --cov-fail-under=70
```

## Структура тестів

```
tests/
├── unit/                    # Ізольовані тести без залежностей
│   ├── test_book.py         # Тести моделі Book
│   ├── test_user.py         # Тести моделі User
│   ├── test_loan.py         # Тести моделі Loan
│   ├── test_fine.py         # Тести моделі Fine
│   ├── test_fine_strategies.py  # Тести патерну Strategy
│   ├── test_observer.py     # Тести патерну Observer
│   ├── test_repositories.py # Тести In-Memory репозиторіїв
│   └── test_helpers.py      # Тести утиліт
└── integration/
    └── test_library_service.py  # Наскрізні тести LibraryService
```

## Правила написання тестів (для AI)

1. **Назва:** `test_<метод>_<умова>_<результат>` або `test_<сценарій>`
2. **Клас:** `class Test<ClassName>:` — групування за класом
3. **Fixture:** використовувати `setup_method` або `@pytest.fixture`
4. **Edge Cases** обов'язково:
   - Нульові значення
   - Від'ємні числа
   - Порожні колекції
   - Дублікати
   - Неіснуючі ID
5. **Ізоляція:** кожен тест незалежний, після тесту стан не зберігається
6. **Одна перевірка** на тест (принцип Single Assert)

## Критерії якості (SonarQube Quality Gate)
- Coverage >= 70%
- Bugs = 0
- Vulnerabilities = 0
- Code Smells <= рівень B
- Дублювання коду < 3%

## Генерація звітів для SonarQube

```bash
mkdir -p reports
python -m pytest tests/ \
  --junitxml=reports/junit.xml \
  --cov=src \
  --cov-report=xml:reports/coverage.xml \
  --cov-report=html:reports/htmlcov
```
