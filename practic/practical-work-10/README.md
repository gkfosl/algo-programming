# Лабораторная работа: «Экспериментальное исследование хеш-таблицы с линейным рехешированием»

## Цель работы

Исследовать поведение хеш-таблицы на основе линейного рехеширования: оценить, как коэффициент заполнения влияет на среднее число проб при поиске, и проанализировать равномерность распределения ключей по ячейкам.

---

## Исходные данные и базовый код

В качестве основы используется реализация хеш-таблицы с тремя состояниями ячеек (EMPTY, OCCUPIED, DELETED) и линейным рехешированием.

```python
from enum import Enum, auto
import random

class CellState(Enum):
    EMPTY = auto()
    OCCUPIED = auto()
    DELETED = auto()

class HashEntry:
    __slots__ = ("key", "value", "state")
    def __init__(self):
        self.key = None
        self.value = None
        self.state = CellState.EMPTY

class LinearProbingHashTable:
    def __init__(self, capacity: int, step: int = 1):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.step = step
        self.table = [HashEntry() for _ in range(capacity)]
        self.size = 0

    @property
    def load_factor(self) -> float:
        return self.size / self.capacity if self.capacity > 0 else 0.0

    def _addr(self, key: int, attempt: int) -> int:
        h = key % self.capacity
        return (h + self.step * attempt) % self.capacity

    def insert(self, key: int, value: any) -> bool:
        if self.size >= self.capacity:
            return False
        i = 0
        while i < self.capacity:
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY or cell.state == CellState.DELETED:
                cell.key = key
                cell.value = value
                cell.state = CellState.OCCUPIED
                self.size += 1
                return True
            if cell.state == CellState.OCCUPIED and cell.key == key:
                cell.value = value
                return True
            i += 1
        return False

    def search(self, key: int) -> any:
        i = 0
        probes = 0
        while i < self.capacity:
            probes += 1
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY:
                return None
            if cell.state == CellState.OCCUPIED and cell.key == key:
                return cell.value
            i += 1
        return None

    def delete(self, key: int) -> bool:
        i = 0
        while i < self.capacity:
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY:
                return False
            if cell.state == CellState.OCCUPIED and cell.key == key:
                cell.state = CellState.DELETED
                self.size -= 1
                return True
            i += 1
        return False

    def stats_probes(self, keys: list[int]) -> float:
        total_probes = 0
        for k in keys:
            i = 0
            probes = 0
            while i < self.capacity:
                probes += 1
                addr = self._addr(k, i)
                cell = self.table[addr]
                if cell.state == CellState.EMPTY:
                    break
                if cell.state == CellState.OCCUPIED and cell.key == k:
                    break
                i += 1
            total_probes += probes
        return total_probes / len(keys) if keys else 0.0

    def distribution(self) -> list[int]:
        hits = [0] * self.capacity
        keys = [cell.key for cell in self.table if cell.state == CellState.OCCUPIED]
        for k in keys:
            i = 0
            while i < self.capacity:
                addr = self._addr(k, i)
                hits[addr] += 1
                cell = self.table[addr]
                if cell.state == CellState.EMPTY:
                    break
                if cell.state == CellState.OCCUPIED and cell.key == k:
                    break
                i += 1
        return hits
```

---

## Эксперимент 1. Зависимость среднего числа проб от коэффициента заполнения

**Что нужно сделать:**

1. Создать хеш-таблицу размера `capacity = 97`, шаг `step = 1`.
2. Генерировать случайные ключи (например, в диапазоне 0–10 000) и вставлять их партиями по 5 штук.
3. После каждой партии фиксировать:
   1. текущее число ключей,
   2. коэффициент заполнения (load_factor),
   3. среднее число проб для поиска всех уже вставленных ключей (через stats_probes).

**Формат результатов — таблица:**

| Число ключей | load_factor | Среднее число проб |
|---|---|---|
| 5 | | |
| 10 | | |
| 15 | | |
| … | | |
| 85 | | |

**Построение графика:**

- Ось X: load_factor.
- Ось Y: «Среднее число проб».
- График можно построить в Excel/Google Sheets либо через matplotlib.

Пример минимального кода для сбора данных и построения графика:

```python
if __name__ == "__main__":
    capacity = 97
    ht = LinearProbingHashTable(capacity, step=1)
    keys_inserted = []
    results = []  # (load_factor, avg_probes)

    random.seed(42)
    for n_keys in range(5, 86, 5):
        for _ in range(5):
            k = random.randint(0, 10_000)
            ht.insert(k, f"val_{k}")
            keys_inserted.append(k)
        lf = ht.load_factor
        avg_p = ht.stats_probes(keys_inserted)
        results.append((lf, avg_p))
        print(f"load_factor={lf:.3f}, avg_probes={avg_p:.3f}")

    # Для matplotlib (если установлен)
    # import matplotlib.pyplot as plt
    # xs = [r[0] for r in results]
    # ys = [r[1] for r in results]
    # plt.plot(xs, ys, marker="o")
    # plt.xlabel("load_factor")
    # plt.ylabel("avg_probes")
    # plt.grid()
    # plt.show()
```

**Что анализировать по графику и таблице:**

- Как ведёт себя среднее число проб при `load_factor` до 0.7 и после 0.8.
- В какой зоне рост становится резким — это и есть область, где эффективность резко падает.
- Сформулировать практический вывод: при каком load_factor таблицу лучше расширять, чтобы не терять производительность.

---

## Эксперимент 2. Равномерность распределения нагрузки по ячейкам

**Что нужно сделать:**

После финального заполнения таблицы (например, при 85 ключах) вызвать `hits = ht.distribution()` и посчитать:

- `min_hits` — минимальное число попаданий в ячейку,
- `max_hits` — максимальное число попаданий,
- `avg_hits` — среднее число попаданий (sum(hits) / capacity),
- `variance` — дисперсия нагрузки по ячейкам.

**Формула дисперсии:**

$$variance = \frac{1}{n} \sum_{i=1}^{n} (x_i - avg)^2$$

**Дисперсия** — это число, которое показывает, насколько значения «разбросаны» вокруг среднего. Чем выше дисперсия — тем сильнее разброс.

**Пример**: Представь, что хеш-таблица из 10 ячеек, и ты посчитал, сколько раз при поиске «заглядывали» в каждую ячейку. Получился такой список: `[3, 3, 4, 3, 2, 3, 4, 3, 3, 4]`

1. **Среднее**: (3+3+4+3+2+3+4+3+3+4)/10=3,2. В среднем в ячейку заглядывали 3,2 раза.
2. **Отклонения от среднего** (насколько каждая ячейка отличается от 3,2): [−0,2,−0,2,0,8,−0,2,−1,2,−0,2,0,8,−0,2,−0,2,0,8]
3. **Квадраты отклонений** (чтобы минусы не гасили плюсы): [0,04,0,04,0,64,0,04,1,44,0,04,0,64,0,04,0,04,0,64]
4. **Сумма квадратов**: 3,63
5. **Дисперсия**: 3,6/10=0,36

Это **низкая дисперсия**: нагрузка почти одинаковая, хеш-функция работает хорошо.

Теперь другой вариант — «плохой» случай: `[1, 1, 1, 1, 1, 1, 1, 1, 1, 22]`

- Среднее: (1*9+22)/10=31/10=3,1
- Но девять ячеек почти не используются, а одна — перегружена.
- Дисперсия здесь будет большой (можно посчитать по той же формуле).

**Что это значит для хеш-таблицы:**

- Низкая дисперсия → ключи лежат равномерно, поиск быстрый и предсказуемый.
- Высокая дисперсия → есть «горячие» ячейки, в них скапливаются коллизии, поиск замедляется, особенно при линейном рехешировании.

**Что анализировать в работе:**

- Если `max_hits` существенно больше `avg_hits` (в 3–5 раз и выше), это признак «горячих» участков: хеш-функция даёт неравномерное распределение.
- Низкая дисперсия говорит о хорошей равномерности.
- Сравнить эти показатели с теоретическим ожиданием: при идеальном распределении все ячейки должны быть примерно одинаково нагружены.

---

## Эксперимент 3. Влияние размера таблицы

**Идея:** сравнить поведение таблицы при разных размерах:

- простое число (например, 97),
- степень двойки (например, 128).

Для каждого размера провести серию вставок, собрать `load_factor` и `avg_probes`, а также посчитать дисперсию распределения.

**Вывод:** простое число при методе деления (`key % capacity`) обычно даёт более равномерное распределение, чем степень двойки.

---

## Требования к отчёту

В отчёте должны быть:

1. **Таблица** с `load_factor` и средним числом проб.
2. **График** зависимости среднего числа проб от `load_factor`.
3. **Статистика распределения**: `min`, `max`, `avg`, `variance`.
4. **Аналитические выводы** (по пунктам):
   - Как меняется среднее число проб с ростом заполненности и где начинается резкий рост. Объяснить, почему это происходит (коллизии, длинные цепочки линейного рехеширования).
   - Насколько равномерно распределены ключи. Если есть сильные перекосы — указать, на что это влияет (производительность поиска, предсказуемость времени ответа).
   - Практическая рекомендация: какой `load_factor` считать предельным для такой хеш-таблицы и что делать при его превышении (расширение таблицы, рехеширование).
5. **Ответы на контрольные вопросы** (см. ниже).

---

## Контрольные вопросы для защиты (анализ и понимание)

1. По вашему графику, в какой зоне начинается резкий рост числа проб? Объясните, почему именно там это происходит (связь с коллизиями и кластеризацией при линейном рехешировании).
2. Что означает высокий максимум нагрузки в распределении? Как это отражается на времени поиска?
3. Почему при удалении нельзя ставить ячейку в состояние EMPTY? Приведите пример, когда поиск сломается.
4. Какой коэффициент заполнения вы бы рекомендовали для этой хеш-таблицы и почему?
5. Как можно улучшить реализацию, чтобы держать высокий load_factor без сильного падения производительности? (варианты: другой метод рехеширования, увеличение размера, другая хеш-функция).