# Architecture Rules — Library Management System

## Архітектурний підхід: In-Memory Layered Architecture

Система розділена на чотири чіткі шари. Залежності йдуть **тільки зверху вниз**.

```
┌─────────────────────────────────┐
│         LibraryService          │  ← Бізнес-логіка, оркестрація
├─────────────────────────────────┤
│  Strategy  │  Observer          │  ← GoF патерни
├─────────────────────────────────┤
│   IBookRepo │ IUserRepo │ ...   │  ← Абстрактні інтерфейси (ABC)
├─────────────────────────────────┤
│  InMemoryBookRepo │ ...         │  ← Конкретні реалізації
├─────────────────────────────────┤
│  Book │ User │ Loan │ Fine │ …  │  ← Чисті моделі даних
└─────────────────────────────────┘
```

## Правила для кожного шару

### src/models/
- Тільки dataclass або звичайні класи
- Методи тільки для внутрішнього стану (is_available, borrow, return)
- БЕЗ залежностей від інших шарів
- БЕЗ бізнес-логіки (розрахунок штрафів, перевірки лімітів — це в services)

### src/storage/interfaces.py
- Абстрактні класи (ABC) з @abstractmethod
- Назви: IBookRepository, IUserRepository, ILoanRepository, ...
- Тільки CRUD + фільтрація

### src/storage/in_memory.py
- Реалізує інтерфейси
- Використовує Dict[str, Model] як сховище
- Thread-safe за замовчуванням (для майбутнього)
- Метод clear() для очищення між тестами

### src/services/library_service.py
- Єдина точка входу для всіх операцій
- Приймає залежності через конструктор (DI)
- Видає події через EventBus
- НЕ знає деталей реалізації репозиторіїв

### src/services/fine_strategy.py
- Патерн Strategy
- Кожна стратегія — окремий клас що реалізує FineCalculationStrategy
- Метод calculate(days_overdue, book_value) → float

### src/services/observer.py
- Патерн Observer
- EventBus — центральний видавець
- ILibraryObserver — інтерфейс підписника
- Реалізації: EmailNotificationObserver, AuditLogObserver, OverdueAlertObserver

## Заборонені залежності
- models/ НЕ імпортує з services/
- storage/ НЕ імпортує з services/
- Циклічні імпорти ЗАБОРОНЕНІ
