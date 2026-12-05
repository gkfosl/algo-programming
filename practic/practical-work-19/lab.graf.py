# -*- coding: utf-8 -*-
"""Лабораторная работа «Графы». Запуск: python lab_graphs.py            (ФИО по умолчанию — БЕЛОСЛУДЦЕВА ВАЛЕРИЯ)
        python lab_graphs.py "ФАМИЛИЯ ИМЯ"  (любое другое ФИО)"""
import sys, time, random
from collections import deque

ALPHA = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
def pos(ch): return ALPHA.index(ch) + 1          # А=1, Б=2, ...
INF = float('inf')

# ---------- Этап 2. Построение графа ----------
def build_graph(text):
    words = text.upper().split()
    edges = set()
    for w in words:                               # соседние буквы в слове
        for a, b in zip(w, w[1:]):
            if a != b: edges.add(frozenset((a, b)))
    for w1, w2 in zip(words, words[1:]):          # стык слов
        if w1[-1] != w2[0]: edges.add(frozenset((w1[-1], w2[0])))
    V = sorted({c for w in words for c in w}, key=pos)
    E = sorted((tuple(sorted(e, key=pos)) for e in edges), key=lambda e: (pos(e[0]), pos(e[1])))
    adj = {v: [] for v in V}
    for a, b in E:
        adj[a].append(b); adj[b].append(a)
    for v in V: adj[v].sort(key=pos)              # соседи по алфавиту
    idx = {v: i for i, v in enumerate(V)}
    n = len(V)
    S = [[0]*n for _ in range(n)]
    for a, b in E: S[idx[a]][idx[b]] = S[idx[b]][idx[a]] = 1
    return V, E, adj, S

def incidence(V, E):
    idx = {v: i for i, v in enumerate(V)}
    H = [[0]*len(E) for _ in V]
    for j, (a, b) in enumerate(E): H[idx[a]][j] = H[idx[b]][j] = 1
    return H

# ---------- Этап 3. Обходы ----------
def dfs_all(adj, V):
    """Алгоритм 7.1. Возвращает порядок, счётчик просмотров, родителей."""
    seen, order, cnt, parent = {v: False for v in V}, [], [0], {}
    def rec(v):
        seen[v] = True; order.append(v)
        for u in adj[v]:
            cnt[0] += 1
            if not seen[u]:
                parent[u] = v; rec(u)
    for v in V:                                    # наименьшая непройденная
        if not seen[v]: rec(v)
    return order, cnt[0], parent

def dfs_from(adj, V, s):
    seen, order, cnt, parent = {v: False for v in V}, [], [0], {s: None}
    def rec(v):
        seen[v] = True; order.append(v)
        for u in adj[v]:
            cnt[0] += 1
            if not seen[u]:
                parent[u] = v; rec(u)
    rec(s)
    return order, cnt[0], parent

def bfs_from(adj, V, s):
    """Алгоритм 7.2. Пометка при попадании в очередь."""
    seen = {v: False for v in V}; seen[s] = True
    parent, order, cnt, q = {s: None}, [], 0, deque([s])
    while q:
        v = q.popleft(); order.append(v)
        for u in adj[v]:
            cnt += 1
            if not seen[u]:
                seen[u] = True; parent[u] = v; q.append(u)
    return order, cnt, parent

def chain(parent, t):
    if t not in parent: return None
    p = []
    while t is not None: p.append(t); t = parent[t]
    return p[::-1]

# ---------- Этап 4. Флойд ----------
def weight_matrix(V, E):
    n, idx = len(V), {v: i for i, v in enumerate(V)}
    C = [[INF]*n for _ in range(n)]
    for i in range(n): C[i][i] = 0
    for a, b in E: C[idx[a]][idx[b]] = C[idx[b]][idx[a]] = abs(pos(a) - pos(b))
    return C

def floyd(C, with_path=False):
    n = len(C); C = [r[:] for r in C]
    nxt = [[j if C[i][j] < INF else None for j in range(n)] for i in range(n)] if with_path else None
    for k in range(n):
        Ck = C[k]
        for i in range(n):
            Ci, cik = C[i], C[i][k]
            if cik == INF: continue
            for j in range(n):
                if cik + Ck[j] < Ci[j]:
                    Ci[j] = cik + Ck[j]
                    if with_path: nxt[i][j] = nxt[i][k]
    return (C, nxt) if with_path else C

def shortest(V, C, nxt, a, b):
    idx = {v: i for i, v in enumerate(V)}
    i, j = idx[a], idx[b]
    if C[i][j] == INF: return INF, None
    path = [a]
    while i != j:
        i = nxt[i][j]; path.append(V[i])
    return C[idx[a]][idx[b]], path

# ---------- Этап 5. Эйлеровость ----------
def euler_check(adj):
    odd = [v for v in adj if len(adj[v]) % 2]
    V = list(adj); order, _, _ = dfs_from(adj, V, V[0])
    if len(order) != len(V): return "граф несвязен — эйлерова пути нет", odd
    if len(odd) == 0: return "эйлеров цикл существует", odd
    if len(odd) == 2: return "эйлеров путь существует (между %s и %s)" % tuple(odd), odd
    return "эйлерова пути нет", odd

def show(M):
    for r in M: print(" ".join("%3s" % ("∞" if x == INF else x) for x in r))

# ---------- Эксперименты ----------
def prefix_graph(text, n):
    """Граф по минимальному префиксу текста, содержащему n уникальных букв."""
    seen, out = set(), ""
    for ch in text.upper():
        if ch == " ": out += ch; continue
        if ch not in seen and len(seen) == n: break
        seen.add(ch); out += ch
    return build_graph(out.strip())

def exp3(fio):
    text = fio + " СЕМЬ РАЗ ОТМЕРЬ ОДИН РАЗ ОТРЕЖЬ ТИХО ЕДЕШЬ ДАЛЬШЕ БУДЕШЬ"
    rows = []
    for n in (5, 10, 15, 20):
        V, E, adj, S = prefix_graph(text, n); C = weight_matrix(V, E)
        reps = 2000; t0 = time.perf_counter()
        for _ in range(reps): floyd(C)
        rows.append((len(V), len(E), (time.perf_counter() - t0) / reps))
    return rows, text

def exp3_big():
    random.seed(1); rows = []
    for n in (20, 40, 80, 160):
        C = [[INF]*n for _ in range(n)]
        for i in range(n): C[i][i] = 0
        for i in range(n - 1):
            w = random.randint(1, 9); C[i][i+1] = C[i+1][i] = w
        for _ in range(2*n):
            a, b = random.sample(range(n), 2); C[a][b] = C[b][a] = random.randint(1, 9)
        reps = max(1, 20000 // n**2 // 4); t0 = time.perf_counter()
        for _ in range(reps): floyd(C)
        rows.append((n, (time.perf_counter() - t0) / reps))
    return rows

def exp4(text):
    V, E, adj, S = prefix_graph(text, 20); n = len(V); random.seed(2)
    pairs = [(random.randrange(n), random.randrange(n)) for _ in range(1000)]
    R = 200
    t0 = time.perf_counter()
    for _ in range(R):
        for i, j in pairs: S[i][j]
    tm = (time.perf_counter() - t0) / R
    L = [[V.index(u) for u in adj[v]] for v in V]
    t0 = time.perf_counter()
    for _ in range(R):
        for i, j in pairs: j in L[i]
    tl = (time.perf_counter() - t0) / R
    return tm, tl, n

if __name__ == "__main__":
    fio = sys.argv[1] if len(sys.argv) > 1 else "БЕЛОСЛУДЦЕВА ВАЛЕРИЯ"
    V, E, adj, S = build_graph(fio); H = incidence(V, E); n, m = len(V), len(E)
    print("ФИО:", fio); print("V =", V); print("E =", ["%s–%s" % e for e in E])
    print("\nМатрица смежности:"); print("   " + " ".join("%3s" % v for v in V))
    for v, r in zip(V, S): print("%2s " % v + " ".join("%3d" % x for x in r))
    print("\nМатрица инцидентности:"); print("   " + " ".join("%3s" % ("%s%s" % e) for e in E))
    for v, r in zip(V, H): print("%2s " % v + " ".join("%3d" % x for x in r))
    print("\nСписки смежности:"); [print(v, "→", adj[v]) for v in V]
    deg = {v: len(adj[v]) for v in V}
    print("\nСтепени:", deg, "сумма =", sum(deg.values()), "2m =", 2*m)
    print("Память: S = n² = %d; H = n·m = %d; списки = n+2m = %d" % (n*n, n*m, n + 2*m))

    o, c1, _ = dfs_all(adj, V); print("\nDFS:", o, "просмотров:", c1)
    o2, c2, par2 = bfs_from(adj, V, V[0]); print("BFS от", V[0], ":", o2, "просмотров:", c2)
    s, t = fio.split()[0][0], fio.split()[0][-1]
    od, cd, pd = dfs_from(adj, V, s); ob, cb, pb = bfs_from(adj, V, s)
    cdp, cbp = chain(pd, t), chain(pb, t)
    print("Цепь %s→%s  DFS: %s (длина %d)  BFS: %s (длина %d)" % (s, t, cdp, len(cdp)-1, cbp, len(cbp)-1))
    for t2 in V:
        a, b = chain(pd, t2), chain(pb, t2)
        if len(a) != len(b): print("  цель %s: DFS %d, BFS %d" % (t2, len(a)-1, len(b)-1), a, b)
    ok = all(len(chain(pb, x)) <= len(chain(pd, x)) for x in V)
    print("BFS ≤ DFS для всех целей от", s, ":", ok)

    C0 = weight_matrix(V, E); C, nxt = floyd(C0, True)
    print("\nМатрица кратчайших путей C:"); print("   " + " ".join("%3s" % v for v in V))
    for v, r in zip(V, C): print("%2s " % v + " ".join("%3s" % ("∞" if x == INF else x) for x in r))
    d, p = shortest(V, C, nxt, s, t); print("Путь %s→%s: длина %s, %s" % (s, t, d, p))
    best = max(((C[i][j], V[i], V[j]) for i in range(n) for j in range(i+1, n)))
    print("Диаметр (по весам):", best)
    print("Эйлер:", euler_check(adj))

    print("\n=== Эксперимент 2: диаметры ===")
    for name in (fio, "ИВАНОВ ИВА", "ПЕТРОВ ПЕТР", "СИДОРОВА АННА", "КУЗНЕЦОВ ДМИТРИЙ"):
        Vn, En, an, Sn = build_graph(name); Cn = floyd(weight_matrix(Vn, En))
        dm = max(Cn[i][j] for i in range(len(Vn)) for j in range(len(Vn)) if Cn[i][j] < INF)
        print(name, "n=%d m=%d диаметр=%s" % (len(Vn), len(En), dm))

    print("\n=== Эксперимент 3 ===")
    rows, text = exp3(fio)
    for n_, m_, t_ in rows: print("n=%2d m=%2d n³=%5d t=%.1f мкс" % (n_, m_, n_**3, t_*1e6))
    big = exp3_big()
    for (n_, t_), prev in zip(big, [None] + big[:-1]):
        print("n=%3d n³=%8d t=%.2f мс" % (n_, n_**3, t_*1e3), "" if not prev else "×%.1f к прошлому" % (t_/prev[1]))
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        xs = [n_**3 for n_, _ in big]; ys = [t_*1e3 for _, t_ in big]
        plt.plot(xs, ys, "o-"); plt.xlabel("n³"); plt.ylabel("время, мс"); plt.grid()
        plt.title("Алгоритм Флойда: время от n³"); plt.savefig("/mnt/user-data/outputs/exp3.png", dpi=120)
    except Exception as e: print("matplotlib:", e)
    tm, tl, n_ = exp4(text)
    print("\n=== Эксперимент 4 === n=%d; матрица %.1f мкс, списки %.1f мкс на 1000 проверок, ×%.2f" % (n_, tm*1e6, tl*1e6, tl/tm))