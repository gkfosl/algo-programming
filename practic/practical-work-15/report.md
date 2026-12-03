# Графы · тема 7.3

## Программа

```python
from collections import deque

g = {1: [2, 3], 2: [1, 3], 3: [1, 2, 4, 5], 4: [3, 6], 5: [3, 6], 6: [4, 5]}

#Задача 1.
def dfs(v):
    mark[v] = 1
    order.append(v)
    for u in g[v]:
        if not mark[u]:
            dfs(u)

mark = {v: 0 for v in g}
order = []
for v in g:
    if not mark[v]:
        dfs(v)
print("Задача 1. ", *order)

#Задача 2.
mark = {v: 0 for v in g}
prev = {}
order = []
for s in g:
    if mark[s]:
        continue
    queue = deque([s])
    mark[s] = 1
    while queue:
        v = queue.popleft()
        order.append(v)
        for u in g[v]:
            if not mark[u]:
                mark[u] = 1
                prev[u] = v
                queue.append(u)
print("Задача 2. ", *order)

a, b = 1, 6
path = [b]
while path[-1] != a:
    path.append(prev[path[-1]])
path.reverse()
print(f"Кратчайшая цепь {a} -> {b}: длина {len(path) - 1}, путь:", *path)

# Задача 3.
def dfs2(v):
    for u in g[v]:
        if not mark[u]:
            mark[u] = v
            dfs2(u)

a, b = 1, 6
mark = {v: 0 for v in g}
mark[a] = a
dfs2(a)
if mark[b]:
    path = [b]
    while path[-1] != a:
        path.append(mark[path[-1]])
    path.reverse()
    print("Задача 3. Цепь есть. Длина:", len(path) - 1, "Путь:", *path)
else:
    print("Задача 3. Цепи нет")

# Задача 4.
S = [[0, 1, 1, 0, 0],
     [1, 0, 0, 1, 0],
     [1, 0, 0, 1, 1],
     [0, 1, 1, 0, 1],
     [0, 0, 1, 1, 0]]
n = len(S)

C = [[S[i][j] if S[i][j] else 999 for j in range(n)] for i in range(n)]
for i in range(n):
    C[i][i] = 0

for k in range(n):
    for i in range(n):
        for j in range(n):
            if C[i][j] > C[i][k] + C[k][j]:
                C[i][j] = C[i][k] + C[k][j]

print("Задача 4. Матрица кратчайших путей C:")
for row in C:
    print(*row)

a, b = 1, 5
x, y = a - 1, b - 1
path = [a]
while x != y:
    for j in range(n):
        if S[x][j] == 1 and C[j][y] == C[x][y] - 1:
            x = j
            break
    path.append(x + 1)
print(f"Кратчайший путь {a} -> {b}: длина {C[a - 1][b - 1]}, путь:", *path)
```

## Результаты

```
Задача 1.  1 2 3 4 6 5
Задача 2.  1 2 3 4 5 6
Кратчайшая цепь 1 -> 6: длина 3, путь: 1 3 4 6
Задача 3. Цепь есть. Длина: 4 Путь: 1 2 3 4 6
Задача 4. Матрица кратчайших путей C:
0 1 1 2 2
1 0 2 1 2
1 2 0 1 1
2 1 1 0 1
2 2 1 1 0
Кратчайший путь 1 -> 5: длина 2, путь: 1 3 5
```

![Вывод программы](img/result.png)