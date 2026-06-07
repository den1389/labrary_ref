# 📚 Library Management System

> Система управління бібліотекою з In-Memory сховищем, патернами GoF та повним CI/CD пайплайном.

[![CI Pipeline](https://github.com/YOUR_USERNAME/library-management-system/actions/workflows/ci-pipeline.yml/badge.svg)](https://github.com/YOUR_USERNAME/library-management-system/actions/workflows/ci-pipeline.yml)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=library-management-system&metric=coverage)](https://sonarcloud.io/dashboard?id=library-management-system)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=library-management-system&metric=alert_status)](https://sonarcloud.io/dashboard?id=library-management-system)
[![Bugs](https://sonarcloud.io/api/project_badges/measure?project=library-management-system&metric=bugs)](https://sonarcloud.io/dashboard?id=library-management-system)

---

## 👤 Автор

- **ПІБ**: Очеретний Денис Вадимович
- **Група**: ФЕП-32
- **Спеціальність**: F2 Інженерія програмного забезпечення

---

## 📌 Опис проєкту

Система управління бібліотекою реалізує повний цикл роботи з книгами:
видачу, повернення, резервування, нарахування штрафів та сповіщення.
Розроблена з використанням патернів GoF, принципів SOLID та In-Memory сховища.

---

## 🏗 Архітектура

```
src/
├── models/          — Чисті моделі даних (Book, User, Loan, Reservation, Fine)
├── services/        — Бізнес-логіка (LibraryService, Strategy, Observer)
├── storage/         — Інтерфейси та In-Memory реалізації
└── utils/           — Допоміжні утиліти
```

### Шари залежностей (зверху вниз)

```
LibraryService
    ↓
FineStrategy  EventBus
    ↓              ↓
IRepository   IObserver
    ↓
InMemoryRepository
    ↓
Models (Book, User, Loan, ...)
```

---

## 🔑 Реалізовані патерни GoF

| Патерн         | Де реалізовано          | Опис                             |
| -------------- | ----------------------- | -------------------------------- |
| **Strategy**   | `fine_strategy.py`      | 5 алгоритмів нарахування штрафів |
| **Observer**   | `observer.py`           | Сповіщення про події бібліотеки  |
| **Repository** | `storage/interfaces.py` | Абстракція доступу до даних      |

### Strategy — алгоритми штрафів

| Стратегія                       | Опис                             |
| ------------------------------- | -------------------------------- |
| `FlatDailyFineStrategy`         | Фіксована ставка за день         |
| `ProgressiveFineStrategy`       | Зростаюча ставка після порогу    |
| `PercentageOfValueFineStrategy` | Відсоток від вартості книги      |
| `WeekendExemptFineStrategy`     | Вихідні не враховуються          |
| `LostBookFineStrategy`          | Повна вартість + збір за обробку |

---

## 🎭 Актори та сценарії

### Актори

- **Читач (Reader)** — може брати, повертати, резервувати книги
- **Бібліотекар (Librarian)** — може скасовувати штрафи, блокувати читачів

### Ключові сценарії

1. Реєстрація користувача і видача книги
2. Повернення книги з нарахуванням штрафу за прострочення
3. Резервування книги з пріоритетною чергою
4. Блокування користувача при штрафі ≥ 50 грн
5. Автоматичне сповіщення про доступність книги
6. Скасування штрафу бібліотекарем
7. Отримання статистики системи

---

## 📊 Якість коду (SonarQube Quality Gate)

| Метрика         | Поріг | Статус      |
| --------------- | ----- | ----------- |
| Coverage        | ≥ 70% | ✅          |
| Bugs            | 0     | ✅          |
| Vulnerabilities | 0     | ✅          |
| Code Smells     | A/B   | ✅          |
| Tests           | 200+  | ✅ 261 тест |

---

## ▶️ Запуск

### Вимоги

- Python 3.11+

### Встановлення

```bash
git clone https://github.com/den1389/labrary_ref.git
cd library-management-system
pip install -r requirements.txt
```

### Запуск тестів

```bash
# Всі тести
python -m pytest tests/ -v

# З покриттям і HTML звітом
python -m pytest tests/ --cov=src --cov-report=html:reports/htmlcov

# Перевірка Quality Gate
python -m pytest tests/ --cov=src --cov-fail-under=70
```

### Docker

```bash
docker build -t library-system .
docker run --rm -v $(pwd)/reports:/app/reports library-system
```

Звіти будуть у папці `reports/`:

- `reports/junit.xml` — для SonarQube
- `reports/coverage.xml` — для SonarQube
- `reports/htmlcov/index.html` — HTML звіт покриття

---

## 📂 Структура репозиторію

```
library-management-system/
├── src/
│   ├── models/          — Book, User, Loan, Reservation, Fine
│   ├── services/        — LibraryService, FineStrategy, Observer
│   ├── storage/         — Інтерфейси + In-Memory реалізації
│   └── utils/           — helpers
├── tests/
│   ├── unit/            — 200+ модульних тестів
│   └── integration/     — Інтеграційні тести
├── docs/diagrams/       — UML діаграми
├── .cursor/rules/       — AI правила (architecture.md, testing_strategy.md)
├── .github/workflows/   — CI/CD пайплайн
├── .cursorrules         — Глобальні AI правила
├── Dockerfile           — Контейнеризація
├── setup.cfg            — Конфігурація pytest і coverage
├── sonar-project.properties — SonarQube конфігурація
└── requirements.txt
```

---

## 🔌 CI/CD Пайплайн

Пайплайн виконується при кожному push/PR:

```
1. Build     → встановлення залежностей
2. Test      → 261 тест, junit.xml + coverage.xml + htmlcov/
3. Artifacts → завантаження HTML/XML звітів (доступні 30 днів)
4. SonarCloud → статичний аналіз, Quality Gate
```

**Branch Protection:** PR не можна злити якщо покриття < 70% або є Bugs.

---

## 📋 Використані джерела

1. Gamma E. et al. _Design Patterns_. Addison-Wesley, 1994.
2. Martin R.C. _Clean Architecture_. Prentice Hall, 2017.
3. pytest документація — https://docs.pytest.org
4. SonarQube документація — https://docs.sonarqube.org
5. GitHub Actions документація — https://docs.github.com/en/actions
