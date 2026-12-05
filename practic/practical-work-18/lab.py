import random
import statistics
import sys
import time
from dataclasses import dataclass

SEED = 42


def measure(func, repeats=5):
    """Медиана времени выполнения func() в секундах."""
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        func()
        times.append(time.perf_counter() - start)
    return statistics.median(times)


#  ЗАДАНИЕ 1. Сортировка вставками 

@dataclass
class Book:
    inv: int        # инвентарный номер (ключ)
    author: str
    year: int
    price: float


def insertion_sort_by_key(records, attr="inv"):
    a = list(records)
    for i in range(1, len(a)):
        cur = a[i]
        j = i - 1
        while j >= 0 and getattr(a[j], attr) > getattr(cur, attr):
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cur
    return a


def count_comparisons(records, attr="inv"):
    """Та же сортировка, но считает сравнения ключей."""
    a = list(records)
    count = 0
    for i in range(1, len(a)):
        cur = a[i]
        j = i - 1
        while j >= 0:
            count += 1
            if getattr(a[j], attr) <= getattr(cur, attr):
                break
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cur
    return count


def make_books(n):
    letters = "АБВГДЕЖЗИКЛМНОПРСТУФ"
    numbers = random.sample(range(1, 10 * n), n)   # номера без повторов
    books = []
    for inv in numbers:
        author = "".join(random.choice(letters) for _ in range(8))
        books.append(Book(inv, author, random.randint(1950, 2026),
                          round(random.uniform(100, 3000), 2)))
    return books


def almost_sorted(sorted_books, swaps=5):
    a = list(sorted_books)
    # 5 соседних пар, которые не пересекаются друг с другом
    for i in random.sample(range(0, len(a) - 1, 2), swaps):
        a[i], a[i + 1] = a[i + 1], a[i]
    return a


def task1():
    random.seed(SEED)
    print("=== ЗАДАНИЕ 1 ===")
    for attr in ("inv", "author"):
        print(f"\nКлюч: {attr} (время в мс; сравнений)")
        for n in (1000, 2000, 4000):
            books = make_books(n)
            ordered = sorted(books, key=lambda b: getattr(b, attr))
            inputs = {
                "случайные": books,
                "отсортированные": ordered,
                "обратные": ordered[::-1],
                "почти отсорт.": almost_sorted(ordered),
            }
            print(f"n={n}")
            for name, data in inputs.items():
                result = insertion_sort_by_key(data, attr)
                assert [getattr(b, attr) for b in result] == \
                    [getattr(b, attr) for b in ordered]
                ms = measure(lambda: insertion_sort_by_key(data, attr)) * 1000
                print(f"  {name:16} {ms:10.2f}   {count_comparisons(data, attr)}")


#  ЗАДАНИЕ 2. Множества 

def char_func(s, m):
    """Характеристическая функция: строка из T и F."""
    return "".join("T" if d in s else "F" for d in range(1, m + 1))


def to_bits(s):
    """Битовая маска: бит номер d-1 соответствует элементу d."""
    mask = 0
    for d in s:
        mask |= 1 << (d - 1)
    return mask


# Все представления строятся ЗАРАНЕЕ, замеряется только проверка.
# В каждой функции один и тот же цикл, отличается только проверка.
def check_list(queries, items):
    found = 0
    for x in queries:
        if x in items:
            found += 1
    return found


def check_char(queries, cf):
    found = 0
    for x in queries:
        if cf[x - 1] == "T":
            found += 1
    return found


def check_bits(queries, mask):
    found = 0
    for x in queries:
        if (mask >> (x - 1)) & 1:
            found += 1
    return found


def check_set(queries, s):
    found = 0
    for x in queries:
        if x in s:
            found += 1
    return found


def task2():
    random.seed(SEED)
    print("\n=== ЗАДАНИЕ 2 ===")

    # дни работы двух банкоматов
    atm_a = {1, 4, 8, 15, 16, 23, 30}
    atm_b = {4, 6, 15, 21, 23, 31}
    print("A      ", char_func(atm_a, 31))
    print("B      ", char_func(atm_b, 31))
    print("A или B", char_func(atm_a | atm_b, 31))
    print("A и B  ", char_func(atm_a & atm_b, 31))
    print("A - B  ", char_func(atm_a - atm_b, 31))

    sizes = [10, 31, 100, 300, 1000]
    results = {"Линейный просмотр": [], "Хар. функция": [],
               "Битовая маска": [], "set": []}
    print("\n100 000 проверок, мс (список / хар. функция / маска / set)")
    for m in sizes:
        s = set(random.sample(range(1, m + 1), m * 2 // 5))   # 40% элементов
        items = list(s)
        random.shuffle(items)
        cf = char_func(s, m)
        mask = to_bits(s)
        queries = [random.randint(1, m) for _ in range(100_000)]

        # все четыре способа должны давать одинаковый ответ
        assert check_list(queries, items) == check_char(queries, cf) \
            == check_bits(queries, mask) == check_set(queries, s)

        row = [
            measure(lambda: check_list(queries, items), 7) * 1000,
            measure(lambda: check_char(queries, cf), 7) * 1000,
            measure(lambda: check_bits(queries, mask), 7) * 1000,
            measure(lambda: check_set(queries, s), 7) * 1000,
        ]
        for name, value in zip(results, row):
            results[name].append(value)
        print(f"m={m:5}", "  ".join(f"{v:8.2f}" for v in row))

    # память при m = 31 (только сам контейнер, без объектов чисел)
    s = set(random.sample(range(1, 32), 12))
    print("\nПамять при m=31, 12 элементов, байт (sys.getsizeof):")
    print("список", sys.getsizeof(list(s)), " строка T/F", sys.getsizeof(char_func(s, 31)),
          " маска", sys.getsizeof(to_bits(s)), " set", sys.getsizeof(s))
    draw_graph(sizes, results)


def draw_graph(sizes, results):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib не установлен, график пропущен")
        return
    plt.figure(figsize=(8, 5))
    for (name, values), marker in zip(results.items(), "os^d"):
        plt.plot(sizes, values, marker=marker, label=name)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Кардинальное число m")
    plt.ylabel("Время 100 000 проверок, мс")
    plt.title("Проверка принадлежности x ∈ S")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig("graph.png", dpi=130)
    plt.close()


#  ЗАДАНИЯ 3 и 4. Связная строка 

class LinkedString:
    # X[1] - ссылка на первое звено, X[2] - первый свободный элемент
    # звено: X[k] - ссылка на следующее, X[k+1] - символ

    def __init__(self, capacity):
        self.X = [0] * (2 * capacity + 4)
        self.X[1], self.X[2], self.last = 0, 3, 0

    def new_link(self, ref, ch):
        """Создаёт звено после ячейки-ссылки ref (ref=1 - в начало)."""
        new = self.X[2]
        if new + 1 >= len(self.X):
            raise MemoryError("в массиве нет свободных ячеек")
        self.X[new], self.X[new + 1] = self.X[ref], ch
        self.X[ref] = new
        self.X[2] = new + 2
        if self.X[new] == 0:        # новое звено стало последним
            self.last = new
        return new

    def append(self, ch):
        self.new_link(self.last if self.X[1] else 1, ch)

    def links(self):
        k = self.X[1]
        while k:
            yield k, self.X[k + 1]
            k = self.X[k]

    def __str__(self):
        return "".join(ch for _, ch in self.links())

    def insert_substring(self, k, sub):
        """а) Вставка подстроки после звена k (k=0 - в начало): O(m)."""
        ref = k if k else 1
        for ch in reversed(sub):
            self.new_link(ref, ch)

    def delete_all(self, ch_del):
        """б) Удаление всех вхождений символа перелинковкой."""
        prev = 1                    # X[1] ведёт себя как ссылка перед строкой
        k = self.X[1]
        while k:
            nxt = self.X[k]
            if self.X[k + 1] == ch_del:
                self.X[prev] = nxt
            else:
                prev = k
            k = nxt
        self.last = prev if self.X[1] else 0


# --- последовательное представление: X[0] - длина, дальше символы ---

def make_seq(text, reserve=0):
    return [len(text)] + list(text) + [""] * reserve


def seq_str(X):
    return "".join(X[1:X[0] + 1])


def seq_walk(X):
    count = 0
    for i in range(1, X[0] + 1):
        if X[i]:
            count += 1
    return count


def linked_walk(ls):
    X = ls.X
    count = 0
    k = X[1]
    while k:
        if X[k + 1]:
            count += 1
        k = X[k]
    return count


def seq_insert(X, pos, ch):
    """Вставка в позицию pos со сдвигом вправо (вручную, как в массиве)."""
    for i in range(X[0], pos - 1, -1):
        X[i + 1] = X[i]
    X[pos] = ch
    X[0] += 1


def make_linked(text, extra=0):
    ls = LinkedString(len(text) + extra)
    for ch in text:
        ls.append(ch)
    return ls


def mixed(n, inserts, walks, linked):
    """10 циклов: inserts вставок в середину, затем walks проходов."""
    text = "К" * n
    if linked:
        ls = make_linked(text, 10 * inserts)
        middle = 3 + 2 * (n // 2 - 1)       # звено в середине строки
    else:
        X = make_seq(text, 10 * inserts)
    start = time.perf_counter()
    for _ in range(10):
        for _ in range(inserts):
            if linked:
                ls.new_link(middle, "А")
            else:
                seq_insert(X, n // 2 + 1, "А")
        for _ in range(walks):
            if linked:
                linked_walk(ls)
            else:
                seq_walk(X)
    return (time.perf_counter() - start) * 1000


def task3():
    print("\n=== ЗАДАНИЕ 3 ===")
    word = "СЕССИЯ"
    codes = list(word.encode("cp1251"))
    print("Последовательное: X[0] =", len(word), " коды:", codes)
    ls = make_linked(word, 2)
    print("Связное: X[1..14] =", ls.X[1:15])

    print("\nПроход строки, мкс (послед. / связное)")
    for n in (2000, 8000, 32000):
        X = make_seq("К" * n)
        chain = make_linked("К" * n)
        t1 = measure(lambda: seq_walk(X), 51) * 1e6
        t2 = measure(lambda: linked_walk(chain), 51) * 1e6
        print(f"n={n:6}  {t1:9.1f}  {t2:9.1f}  в {t2 / t1:.2f} раза   "
              f"ячеек {n} / {2 * n}")

    print("\nСмешанный сценарий, n=5000, мс (послед. / связное)")
    for ins, walks in ((1, 20), (1, 10), (1, 5), (1, 2), (1, 1), (5, 1), (20, 1)):
        a, b = [], []
        for _ in range(31):                 # замеры чередуются, берём медиану
            a.append(mixed(5000, ins, walks, False))
            b.append(mixed(5000, ins, walks, True))
        t1, t2 = statistics.median(a), statistics.median(b)
        share = 100 * ins / (ins + walks)
        print(f"вставок:проходов = {ins:2}:{walks:2}  доля {share:5.1f}%  "
              f"{t1:8.2f}  {t2:8.2f}")


def seq_delete_all(X, ch_del):
    """Удаление всех вхождений уплотнением за один проход."""
    w = 1
    for r in range(1, X[0] + 1):
        if X[r] != ch_del:
            X[w] = X[r]
            w += 1
    X[0] = w - 1


def seq_delete_first(X, ch_del):
    """Удаление первого вхождения со сдвигом хвоста влево."""
    for i in range(1, X[0] + 1):
        if X[i] == ch_del:
            for j in range(i, X[0]):
                X[j] = X[j + 1]
            X[0] -= 1
            return


def linked_delete_first(ls, ch_del):
    X = ls.X
    prev, k = 1, X[1]
    while k:
        if X[k + 1] == ch_del:
            X[prev] = X[k]
            if k == ls.last:
                ls.last = prev if X[1] else 0
            return
        prev, k = k, X[k]


def check_correct():
    for text in ("АТАКА", "ААААА", "АБВГД", "БВГДА", ""):
        ls = make_linked(text, 5)
        ls.delete_all("А")
        X = make_seq(text)
        seq_delete_all(X, "А")
        assert str(ls) == seq_str(X) == text.replace("А", "")
        ls.append("Я")                      # после удаления можно дописывать
        assert str(ls) == text.replace("А", "") + "Я"
        print(f"удаление 'А': {text!r} -> {text.replace('А', '')!r}  OK")

    empty = LinkedString(10)
    empty.insert_substring(0, "ЖБЕ")
    empty.append("Я")
    assert str(empty) == "ЖБЕЯ"
    print("вставка в пустую строку: ЖБЕ  OK")

    ls = make_linked("ТОЧКА", 5)
    ls.insert_substring(ls.X[1], "ЖБЕ")
    assert str(ls) == "ТЖБЕОЧКА"
    ls.insert_substring(ls.last, "!")       # вставка после последнего звена
    ls.append("?")
    assert str(ls) == "ТЖБЕОЧКА!?"
    print("вставка в середину и в конец: OK")


def task4():
    random.seed(SEED)
    print("\n=== ЗАДАНИЕ 4 ===")
    check_correct()

    mass, single = [], []
    for n in (1000, 5000, 20000):
        chars = ["А"] * (n // 5) + ["К"] * (n - n // 5)   # ровно 20% букв А
        random.shuffle(chars)
        text = "".join(chars)

        # каждый замер на свежей копии, построение строки не замеряется
        times = {"ms": [], "ml": [], "ss": [], "sl": []}
        for _ in range(7):
            for key in times:
                obj = make_seq(text) if key[1] == "s" else make_linked(text)
                start = time.perf_counter()
                if key == "ms":
                    seq_delete_all(obj, "А")
                elif key == "ml":
                    obj.delete_all("А")
                else:
                    for _ in range(100):
                        if key == "ss":
                            seq_delete_first(obj, "А")
                        else:
                            linked_delete_first(obj, "А")
                        # "использование" строки между удалениями не замеряется
                times[key].append((time.perf_counter() - start) * 1000)
                result = seq_str(obj) if key[1] == "s" else str(obj)
                left = 0 if key[0] == "m" else n // 5 - 100
                assert result.count("А") == left
        med = {key: statistics.median(v) for key, v in times.items()}
        mass.append((n, med["ms"], med["ml"]))
        single.append((n, med["ss"], med["sl"]))

    print("\nМассовое удаление, мс (уплотнение / перелинковка)")
    for n, a, b in mass:
        print(f"n={n:6}  {a:8.3f}  {b:8.3f}")
    print("\n100 одиночных удалений, мс (сдвиг / перелинковка)")
    for n, a, b in single:
        print(f"n={n:6}  {a:8.3f}  {b:8.3f}  в {a / b:.1f} раза")


if __name__ == "__main__":
    task1()
    task2()
    task3()
    task4()