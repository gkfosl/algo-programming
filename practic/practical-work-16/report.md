# Графы · тема 7.4

## Задача 3. Максимальный поток

### Ручное решение

| Шаг | Дополняющий путь | Свободные мощности на пути | Узкое место | Прибавка | Поток |
|-----|------------------|----------------------------|-------------|----------|-------|
| 1 | S→A→C→T | S→A = 4, A→C = 2, C→T = 2 | A→C и C→T = 2 | 2 | 2 |
| 2 | S→B→D→T | S→B = 3, B→D = 4, D→T = 5 | S→B = 3 | 3 | 5 |
| 3 | S→A→B→D→T | S→A = 4−2 = 2, A→B = 3, B→D = 4−3 = 1, D→T = 5−3 = 2 | B→D = 1 | 1 | 6 |

Насыщенные дуги (поток равен пропускной способности):

- после шага 1: A→C, C→T;
- после шага 2: S→B;
- после шага 3: B→D.

Итого насыщены дуги A→C, C→T, S→B, B→D. Остальные дуги загружены частично: S→A (3 из 4), A→B (1 из 3), D→T (4 из 5), C→D не используется.

После шага 3 дополняющих путей нет: из S выходит только дуга S→A (остаток 1), дальше из A можно перейти только в B (A→C насыщена), а из B выхода нет (B→D насыщена).

Максимальный поток = **6**.

**Проверка разрезом.** Разделим вершины на множества {S, A, B} и {C, D, T}. Дуги, идущие из первого множества во второе: A→C (2) и B→D (4). Пропускная способность разреза 2 + 4 = 6. Поток равен пропускной способности разреза, значит, поток максимален. Узкое место сети — разрез {A→C, B→D}.

### Программа на Python

```python
from collections import deque

edges = [('S', 'A', 4), ('S', 'B', 3), ('A', 'C', 2), ('A', 'B', 3),
         ('B', 'D', 4), ('C', 'D', 3), ('C', 'T', 2), ('D', 'T', 5)]

cap = {}
for u, v, c in edges:
    cap.setdefault(u, {})[v] = c
    cap.setdefault(v, {}).setdefault(u, 0)

def find_path(s, t):
    parent = {s: None}
    queue = deque([s])
    while queue:
        u = queue.popleft()
        for v, c in cap[u].items():
            if c > 0 and v not in parent:
                parent[v] = u
                queue.append(v)
    if t not in parent:
        return None
    path = [t]
    while path[-1] != s:
        path.append(parent[path[-1]])
    return path[::-1]

flow = 0
while True:
    path = find_path('S', 'T')
    if path is None:
        break
    bottleneck = min(cap[path[i]][path[i + 1]] for i in range(len(path) - 1))
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        cap[u][v] -= bottleneck
        cap[v][u] += bottleneck
    flow += bottleneck
    print("Путь:", "->".join(path), "| узкое место:", bottleneck, "| поток:", flow)
print("Максимальный поток:", flow)
```

### Вывод программы

```
Путь: S->A->C->T | узкое место: 2 | поток: 2
Путь: S->B->D->T | узкое место: 3 | поток: 5
Путь: S->A->B->D->T | узкое место: 1 | поток: 6
Максимальный поток: 6
```

![Вывод программы, задача 3](img/result3.png)

## Задача 4. Критический путь в сети PERT

### Ручное решение

| Вершина | Откуда смотрим | Расчёт | Ранний срок |
|---------|----------------|--------|-------------|
| 1 | — | старт | 0 |
| 2 | 1→2 | 0 + 7 | 7 |
| 3 | 1→3 | 0 + 6 | 6 |
| 4 | 2→4, 3→4 | max(7+4; 6+5) = max(11; 11) | 11 |
| 5 | 3→5, 4→5 | max(6+8; 11+4) = max(14; 15) | 15 |

Длительность всего комплекса — **15**.

**Обратный проход от стока**

| Вершина | Расчёт | Поздний срок |
|---------|--------|--------------|
| 5 | = раннему сроку | 15 |
| 4 | 15 − 4 | 11 |
| 3 | min(11 − 5; 15 − 8) = min(6; 7) | 6 |
| 2 | 11 − 4 | 7 |
| 1 | min(7 − 7; 6 − 6) = min(0; 0) | 0 |

Поздние сроки совпали с ранними во всех вершинах, значит, запаса нет ни у одной вершины.

### Программа на Python

```python
works = {(1, 2): 7, (1, 3): 6, (2, 4): 4, (3, 4): 5, (3, 5): 8, (4, 5): 4}
nodes = [1, 2, 3, 4, 5]

indeg = {v: 0 for v in nodes}
for a, b in works:
    indeg[b] += 1
order = []
ready = [v for v in nodes if indeg[v] == 0]
while ready:
    v = ready.pop(0)
    order.append(v)

    for a, b in works:
        if a == v:
            indeg[b] -= 1
            if indeg[b] == 0:
                ready.append(b)

early = {v: 0 for v in nodes}
for v in order:
    for (a, b), d in works.items():
        if b == v:
            early[v] = max(early[v], early[a] + d)

total = early[order[-1]]
late = {v: total for v in nodes}
for v in reversed(order):
    for (a, b), d in works.items():
        if a == v:
            late[v] = min(late[v], late[b] - d)

print("Длительность комплекса:", total)
print("Ранние сроки:", early)
print("Поздние сроки:", late)

slack = {}
for (a, b), d in works.items():
    slack[(a, b)] = late[b] - early[a] - d
    print(f"Работа {a}->{b}: резерв {slack[(a, b)]}")

def paths(v, path):
    if v == order[-1]:
        print("Критический путь:", "->".join(map(str, path)))
        return
    for (a, b) in works:
        if a == v and slack[(a, b)] == 0:
            paths(b, path + [b])

paths(order[0], [order[0]])
```

### Вывод программы

```
Длительность комплекса: 15
Ранние сроки: {1: 0, 2: 7, 3: 6, 4: 11, 5: 15}
Поздние сроки: {1: 0, 2: 7, 3: 6, 4: 11, 5: 15}
Работа 1->2: резерв 0
Работа 1->3: резерв 0
Работа 2->4: резерв 0
Работа 3->4: резерв 0
Работа 3->5: резерв 1
Работа 4->5: резерв 0
Критический путь: 1->2->4->5
Критический путь: 1->3->4->5
```

![Вывод программы, задача 4](img/result4.png)