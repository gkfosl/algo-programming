import bisect, heapq, itertools, math, os, random, shutil, sys, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = "tmp_work"
os.makedirs(D, exist_ok=True)
P = [0]  # счётчик проходов по данным


def wr(path, nums):
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(f"{x}\n" for x in nums)


def rd(path):
    with open(path, encoding="utf-8") as f:
        return [int(x) for x in f]


def _count_lines(path):
    with open(path, encoding="utf-8") as f:
        return sum(1 for _ in f)


def direct_read(path, i, record_size):
    with open(path, "rb") as f:
        f.seek((i - 1) * record_size)
        return f.read(record_size)


def build_sparse_index(src, block_size, key=int):
    index = []
    with open(src, encoding="utf-8") as f:
        for no, line in enumerate(f):
            if no % block_size == 0:
                index.append((key(line), no // block_size))
    return index


def isam_lookup(src, index, block_size, x, key=int):
    keys = [k for k, _ in index]
    i = bisect.bisect_right(keys, x) - 1
    if i < 0:
        return None
    start = index[i][1] * block_size
    with open(src, encoding="utf-8") as f:
        for line in itertools.islice(f, start, start + block_size):
            if key(line) == x:
                return line.strip()
    return None


def merge_sorted_files(f1, f2, dst):
    count = 0
    with open(f1, encoding="utf-8") as a, open(f2, encoding="utf-8") as b, \
            open(dst, "w", encoding="utf-8") as out:
        x1, x2 = a.readline(), b.readline()
        while x1 and x2:
            count += 1
            if int(x1) <= int(x2):
                out.write(x1)
                x1 = a.readline()
            else:
                out.write(x2)
                x2 = b.readline()
        out.write(x1 or x2)
        out.writelines(a if x2 == "" else b)
    return count


def simple_merge_sort(src, dst, key=int, verbose=False):
    n = _count_lines(src)
    if n <= 1:
        shutil.copyfile(src, dst)
        return
    t1, t2 = dst + ".1", dst + ".2"
    work, run_len = src, 1
    while run_len < n:
        with open(work, encoding="utf-8") as f, open(t1, "w", encoding="utf-8") as a, \
                open(t2, "w", encoding="utf-8") as b:
            out, i = a, 0
            for line in f:
                out.write(line)
                i += 1
                if i == run_len:
                    out, i = (b if out is a else a), 0  
        P[0] += 1
        if verbose:
            print(f"  серии {run_len}: f1 = {rd(t1)} f2 = {rd(t2)}")
        with open(t1, encoding="utf-8") as a, open(t2, encoding="utf-8") as b, \
                open(dst, "w", encoding="utf-8") as out:
            while True:
                r1 = list(itertools.islice(a, run_len))
                r2 = list(itertools.islice(b, run_len))
                if not r1 and not r2:
                    break
                out.writelines(heapq.merge(r1, r2, key=key))
        P[0] += 1
        if verbose:
            print("  слияние ->", rd(dst))
        work, run_len = dst, run_len * 2
    os.remove(t1)
    os.remove(t2)


def one_phase_merge_sort(src, dst, key=int):
    n = _count_lines(src)
    if n <= 1:
        shutil.copyfile(src, dst)
        return
    t1, t2, u1, u2 = (dst + s for s in (".i1", ".i2", ".o1", ".o2"))
    with open(src, encoding="utf-8") as f, open(t1, "w", encoding="utf-8") as a, \
            open(t2, "w", encoding="utf-8") as b:
        out = a
        for line in f:
            out.write(line)
            out = b if out is a else a 
    P[0] += 1
    run_len = 1
    while run_len < n:
        with open(t1, encoding="utf-8") as a, open(t2, encoding="utf-8") as b, \
                open(u1, "w", encoding="utf-8") as w1, open(u2, "w", encoding="utf-8") as w2:
            k = 0
            while True:
                r1 = list(itertools.islice(a, run_len))
                r2 = list(itertools.islice(b, run_len))
                if not r1 and not r2:
                    break
                (w1 if k % 2 == 0 else w2).writelines(heapq.merge(r1, r2, key=key))
                k += 1
        P[0] += 1
        if k <= 1:  # одна серия — файл отсортирован
            break
        t1, t2, u1, u2 = u1, u2, t1, t2
        run_len *= 2
    os.replace(u1 if k <= 1 else t1, dst)
    for p in (t1, t2, u1, u2):
        if os.path.exists(p):
            os.remove(p)


def runs_of(f, key=int):
    prev, run = None, []
    for line in f:
        v = key(line)
        if prev is not None and v < prev:
            yield run
            run = []
        run.append(line)
        prev = v
    if run:
        yield run


def natural_merge_pass(f1, f2, out, key=int):
    g1, g2 = runs_of(f1, key), runs_of(f2, key)
    while True:
        r1, r2 = next(g1, None), next(g2, None)
        if r1 is None and r2 is None:
            break
        out.writelines(heapq.merge(r1 or [], r2 or [], key=key))


def natural_merge_sort(src, dst, key=int):
    t1, t2 = dst + ".t1", dst + ".t2"
    while True:
        breaks = 0
        with open(src, encoding="utf-8") as f, open(t1, "w", encoding="utf-8") as a, \
                open(t2, "w", encoding="utf-8") as b:
            out, prev = a, None
            for line in f:
                v = key(line)
                if prev is not None and v < prev:
                    out = b if out is a else a
                    breaks += 1
                out.write(line)
                prev = v
        if breaks == 0:
            break
        with open(t1, encoding="utf-8") as f1, open(t2, encoding="utf-8") as f2, \
                open(dst, "w", encoding="utf-8") as out:
            natural_merge_pass(f1, f2, out, key)
        P[0] += 1
        src = dst
    if src != dst:
        shutil.copyfile(src, dst)  
    os.remove(t1)
    os.remove(t2)


def replacement_selection_runs(seq, memory_size):
    seq = iter(seq)
    heap = []
    for _ in range(memory_size):
        x = next(seq, None)
        if x is None:
            break
        heapq.heappush(heap, (0, x))
    runs, current, run_id = [], [], 0
    while heap:
        rid, x = heapq.heappop(heap)
        if rid != run_id:
            runs.append(current)
            current, run_id = [], rid
        current.append(x)
        y = next(seq, None)
        if y is not None:
            heapq.heappush(heap, (rid if y >= x else rid + 1, y))
    if current:
        runs.append(current)
    return runs

def swaps(a, far=False):
    """10% перестановок: соседних элементов (по умолчанию) или произвольных пар."""
    n = len(a)
    for _ in range(n // 10):
        if far:
            i, j = random.randrange(n), random.randrange(n)
        else:
            i = random.randrange(n - 1)
            j = i + 1
        a[i], a[j] = a[j], a[i]
    return a


def rnd_list(n):
    return [random.randrange(10 ** 9) for _ in range(n)]


def sorted_list(n):
    return sorted(random.randrange(10 ** 9) for _ in range(n))


# задачи 
def task1():
    S, A0, i = 200, 10 ** 6, 12345
    path = f"{D}/rec.bin"
    with open(path, "wb") as f:
        for k in range(1, 50001):
            f.write((f"{k:05d}" * 40).encode())  # 5 цифр * 40 = 200 байт
    print("A =", A0 + S * (i - 1), "| смещение в файле:", S * (i - 1),
          "| запись верна:", direct_read(path, i, S) == b"12345" * 40)


def task2():
    random.seed(2)
    path = f"{D}/keys.txt"
    keys = sorted(random.sample(range(10 ** 7), 10 ** 5))
    wr(path, keys)
    index = build_sparse_index(path, 100)
    full = set(rd(path))  # один полный проход по файлу
    tests = random.sample(keys, 500) + [random.randrange(10 ** 7) for _ in range(500)]
    bad = sum((isam_lookup(path, index, 100, x) is not None) != (x in full) for x in tests)
    print("записей индекса:", len(index), "байт:", len(index) * 8,
          "| найдено:", sum(x in full for x in tests), "| расхождений:", bad)


def task3():
    random.seed(3)
    cnt = []
    for _ in range(100):
        a = sorted(random.randrange(10 ** 6) for _ in range(1000))
        b = sorted(random.randrange(10 ** 6) for _ in range(1000))
        wr(f"{D}/a", a)
        wr(f"{D}/b", b)
        cnt.append(merge_sorted_files(f"{D}/a", f"{D}/b", f"{D}/c"))
        assert rd(f"{D}/c") == sorted(a + b)
    print(f"сравнений: min={min(cnt)} среднее={sum(cnt) / 100:.1f} max={max(cnt)} "
          f"(предел 1999), раз достигнут предел: {cnt.count(1999)}")


def task4():
    wr(f"{D}/s", [33, 11, 44, 55, 22, 31, 43, 56])
    P[0] = 0
    simple_merge_sort(f"{D}/s", f"{D}/d", verbose=True)
    print("итог:", rd(f"{D}/d"), "| проходов (фаз):", P[0])


def task5():
    random.seed(5)
    a = rnd_list(10 ** 5)
    wr(f"{D}/s", a)
    P[0] = 0
    simple_merge_sort(f"{D}/s", f"{D}/d2")
    p2 = P[0]
    P[0] = 0
    one_phase_merge_sort(f"{D}/s", f"{D}/d1")
    p1 = P[0]
    ok = rd(f"{D}/d2") == sorted(a) == rd(f"{D}/d1")
    print(f"двухфазное: {p2}, однофазное: {p1}, экономия: {p2 - p1}, верно: {ok}")


def task6():
    n = 10 ** 6
    random.seed(6)
    data = [("случайный", rnd_list(n)), ("отсортированный", sorted_list(n)),
            ("почти отсортированный", swaps(sorted_list(n)))]
    for name, a in data:
        wr(f"{D}/s", a)
        runs = 1 + sum(a[i] < a[i - 1] for i in range(1, n))
        P[0], t = 0, time.time()
        natural_merge_sort(f"{D}/s", f"{D}/d")
        print(f"{name}: серий {runs}, s0={n / runs:.1f}, проходов слияния {P[0]}, "
              f"log2 r={math.ceil(math.log2(runs)) if runs > 1 else 0}, "
              f"{time.time() - t:.1f} c, верно: {rd(f'{D}/d') == sorted(a)}")


def task7():
    n, M = 10 ** 5, 1000
    print("демо из текста:", replacement_selection_runs([3, 1, 4, 1, 5, 9, 2, 6], 3))
    for name, mk in [("случайный", lambda: rnd_list(n)),
                     ("почти упорядоченный", lambda: swaps(sorted_list(n))),
                     ("произвольные пары", lambda: swaps(sorted_list(n), far=True))]:
        cnt = []
        for t in range(10):
            random.seed(100 + t)
            cnt.append(len(replacement_selection_runs(mk(), M)))
        c = sum(cnt) / 10
        print(f"{name}: серий {c:.1f}, средняя длина n/серий = {n / c:.0f} (2M = {2 * M})")


def task8():
    n, M, B = 10 ** 5, 1000, 10
    random.seed(8)
    a = rnd_list(n)
    blocks = lambda runs: sum(math.ceil(len(x) / B) for x in runs)

    def merge(runs, k):  # блочные передачи слияния группами по k серий
        t = 0
        while len(runs) > 1:
            new = []
            for i in range(0, len(runs), k):
                g = runs[i:i + k]
                out = list(heapq.merge(*g))
                if len(g) > 1:
                    t += blocks(g) + blocks([out])  # чтение серий + запись результата
                new.append(out)
            runs = new
        return t

    naive = [sorted(a[i:i + M]) for i in range(0, n, M)]
    rs = replacement_selection_runs(a, M)
    base = lambda runs: math.ceil(n / B) + blocks(runs)  # чтение входа + запись серий
    k = M // B
    res = {"а": base(naive) + merge(naive, 2), "б": base(naive) + merge(naive, k),
           "в": base(rs) + merge(rs, k), "б'": base(naive) + merge(naive, k - 1),
           "в'": base(rs) + merge(rs, k - 1)}
    print("серий:", len(naive), "и", len(rs), "| передач:", res)
    plt.bar(res.keys(), res.values())
    plt.ylabel("блочных передач")
    plt.title(f"n={n}, M={M}, B={B}")
    plt.savefig("transfers.png", dpi=120)


if __name__ == "__main__":
    for t in sys.argv[1:] or "1 2 3 4 5 7 8".split():
        print(f" Задача {t} ", flush=True)
        globals()["task" + t]()
    shutil.rmtree(D, ignore_errors=True)