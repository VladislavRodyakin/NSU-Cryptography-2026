from colorama import just_fix_windows_console
just_fix_windows_console()

from typing import Optional, Tuple, List

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def print_group_table(p: int) -> None:
    print(f"ДЕМОНСТРАЦИЯ ГРУППОВОГО ЗАКОНА ДЛЯ УМНОЖЕНИЯ ОСТАТКОВ ПО МОДУЛЮ P={p}\n")

    # Ширина столбца
    width = len(str(p - 1)) + 2
    label_width = max(6, len(str(p)))

    # Заголовок таблицы
    header = f"{'*':>{label_width}} |" + "".join(
        f"{i:<{width}}" for i in range(1, p)
    )
    print(header)
    print("-" * len(header))

    # Строки
    for i in range(1, p):
        row = f"{i:>{label_width}} |" + \
                "".join( f"{(i * j) % p:<{width}}" for j in range(1, p) )
        print(row)


# ------------------------------------------------
# part 2
# ------------------------------------------------

def print_element_orders(p: int) -> None:
    # ANSI-код для фиолетового цвета (как на картинке)
    PURPLE = "\033[95m"
    RESET = "\033[0m"

    print("ПОРЯДОК ЧИСЛА В МУЛЬТИПЛИКАТИВНОЙ")
    print("ГРУППЕ ВЫЧЕТОВ\n")

    # Формирование заголовка таблицы
    header_powers = "".join(f"a^{k:<2}" for k in range(1, p))
    header = f"  a   |{header_powers}|"
    print(header)
    print("-" * len(header))

    generators = []

    for a in range(1, p):
        powers = []
        val = 1
        order = 0

        # Вычисляем степени a^k mod p до появления 1
        for k in range(1, p):
            val = (val * a) % p
            powers.append(val)
            if val == 1:
                order = k
                break

        is_generator = (order == p - 1)
        if is_generator:
            generators.append(a)

        # Форматирование строки степеней (ширина каждой ячейки 4 символа)
        powers_str = "".join(f"{x:<4}" for x in powers)
        # Добиваем пробелами до полной ширины столбца (p-1 элементов по 4 символа)
        total_width = 4 * (p - 1)
        powers_str = powers_str.ljust(total_width)

        row = f"  {a:<4} |{powers_str}| {order}"

        # Выделение генераторов цветом
        if is_generator:
            print(f"{PURPLE}{row}{RESET}")
        else:
            print(row)

    print("\nУ генераторов порядок числа равен числу")
    print("элементов группы")



# ------------------------------------------------
# part 3
# ------------------------------------------------

Point = Optional[Tuple[int, int]]  # None обозначает точку на бесконечности O

def point_add(P1: Point, P2: Point, a: int, p: int) -> Point:
    if P1 is None:
        return P2
    if P2 is None:
        return P1

    x1, y1 = P1
    x2, y2 = P2

    # P1 + (-P1) = O
    if x1 == x2 and (y1 + y2) % p == 0:
        return None

    # Вычисление углового коэффициента lambda
    if P1 == P2:
        if y1 == 0:
            return None
        lambd = ((3 * x1 * x1 + a) * mod_inv(2 * y1, p)) % p
    else:
        lambd = ((y2 - y1) * mod_inv(x2 - x1, p)) % p

    # Координаты результирующей точки
    x3 = (lambd * lambd - x1 - x2) % p
    y3 = (lambd * (x1 - x3) - y1) % p
    return (x3, y3)


def scalar_multiply(M: int, P: Point, a: int, p: int, verbose: bool = True) -> Point:
    """
    M-кратная композиция точки P: M * P.
    Алгоритм Double-and-Add.
    """
    if M < 0:
        raise ValueError("Множитель M должен быть неотрицательным.")
    if M == 0 or P is None:
        return None

    result: Point = None  # Нейтральный элемент
    addend: Point = P
    k = M

    if verbose:
        print(f"Вычисление {M} * P, где P = {P}:")

    step = 1
    while k > 0:
        if k & 1:  # младший бит == 1
            old_res = result
            result = point_add(result, addend, a, p)
            if verbose:
                print(f"  Шаг {step}: сложение -> {old_res} + {addend} = {result}")
        k >>= 1
        if k > 0:
            old_addend = addend
            addend = point_add(addend, addend, a, p)
            if verbose:
                print(f"  Шаг {step}: удвоение -> 2 * {old_addend} = {addend}")
        step += 1

    return result


def run_demo(p: int, a: int, b: int, P: Tuple[int, int], max_m: int) -> None:
    print(f"Кривая: y^2 = x^3 + {a}x + {b} (mod {p})")
    print(f"Базовая точка P = {P}\n")

    if not is_prime(p):
        print("Ошибка: p должно быть простым числом!")
        return
    if (4 * a**3 + 27 * b**2) % p == 0:
        print("Ошибка: кривая вырождена (дискриминант равен 0)!")
        return
    if not is_on_curve(P, a, b, p):
        print("Ошибка: точка P не принадлежит кривой!")
        return

    # Проверка полного цикла и демонстрация шагов для M = max_m
    scalar_multiply(max_m, P, a, p, verbose=True)
    print()

    # Таблица всех кратных точек от 1 до max_m
    print(f"{'M':>3} | {'M * P':<15}")
    print("-" * 20)
    for m in range(1, max_m + 1):
        res = scalar_multiply(m, P, a, p, verbose=False)
        print(f"{m:>3} | {str(res):<15}")




# ------------------------------------------------
# part 4
# ------------------------------------------------

def mod_inv(a: int, p: int) -> int:
    """Обратный элемент по модулю p (малая теорема Ферма)."""
    return pow(a % p, p - 2, p)

def is_on_curve(P: Point, a: int, b: int, p: int) -> bool:
    if P is None:
        return True
    x, y = P
    return (y * y - (x * x * x + a * x + b)) % p == 0


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def mod_inv(a: int, p: int) -> int:
    """Обратный элемент a^(-1) mod p."""
    return pow(a % p, p - 2, p)


def point_add(P1: Point, P2: Point, a: int, p: int) -> Point:
    """Сложение двух точек эллиптической кривой y^2 = x^3 + ax + b (mod p)."""
    if P1 is None:
        return P2
    if P2 is None:
        return P1

    x1, y1 = P1
    x2, y2 = P2

    # Взаимно обратные точки: P + (-P) = O
    if x1 == x2 and (y1 + y2) % p == 0:
        return None

    # Угловой коэффициент
    if P1 == P2:
        if y1 == 0:
            return None
        lam = ((3 * x1 * x1 + a) * mod_inv(2 * y1, p)) % p
    else:
        lam = ((y2 - y1) * mod_inv(x2 - x1, p)) % p

    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)


def scalar_mult(k: int, P: Point, a: int, p: int) -> Point:
    """k-кратное сложение точки P (бинарный метод)."""
    res: Point = None
    addend = P
    while k > 0:
        if k & 1:
            res = point_add(res, addend, a, p)
        addend = point_add(addend, addend, a, p)
        k >>= 1
    return res


def find_group_points(p: int, a: int, b: int) -> List[Tuple[int, int]]:
    """Находит все аффинные точки кривой y^2 = x^3 + ax + b над F_p."""
    points = []
    for x in range(p):
        rhs = (x**3 + a * x + b) % p
        for y in range(p):
            if (y * y) % p == rhs:
                points.append((x, y))
    return points


def format_curve(a: int, b: int, p: int) -> str:
    """Форматирует название кривой."""
    def term(coef, sym):
        if coef == 0:
            return ""
        if coef == 1:
            return f" + {sym}"
        if coef == -1:
            return f" - {sym}"
        return f" + {coef}{sym}" if coef > 0 else f" - {abs(coef)}{sym}"

    expr = f"Y^2 = X^3{term(a, 'X')}"
    if b != 0:
        expr += f" + {b}" if b > 0 else f" - {abs(b)}"
    return f"{expr} НАД ПОЛЕМ F_{p}"


def order_points_cyclically(affine_pts: List[Tuple[int, int]], p: int, a: int) -> List[Tuple[int, int]]:
    """
    Упорядочивает точки по циклу, порождаемому генератором (как на слайде),
    либо в лексикографическом порядке, если группа не циклическая.
    """
    n = len(affine_pts)
    # Ищем генератор максимального порядка
    best_gen = None
    best_order = 0
    for pt in affine_pts:
        cur = pt
        for k in range(1, n + 2):
            if cur is None:
                if k > best_order:
                    best_order = k
                    best_gen = pt
                break
            cur = point_add(cur, pt, a, p)

    if best_order == n:
        ordered = []
        cur = None  # O
        for _ in range(n):
            cur = point_add(cur, best_gen, a, p)
            ordered.append(cur)
        return ordered
    else:
        return sorted(affine_pts)


def demonstrate_group_law(p: int, a: int, b: int) -> None:
    if not is_prime(p):
        print("Ошибка: P должно быть простым числом.")
        return
    if (4 * a**3 + 27 * b**2) % p == 0:
        print("Ошибка: кривая вырождена (дискриминант равен 0).")
        return

    affine_pts = find_group_points(p, a, b)
    ordered_affine = order_points_cyclically(affine_pts, p, a)

    # Символ для нулевого/нейтрального элемента (на слайде — (0,0))
    zero_label = (0, 0) if (0, 0) not in affine_pts else (-1, -1)
    if zero_label == (-1, -1):
        print("Примечание: (0,0) лежит на кривой, нулевой элемент обозначен как O.")
        display_zero = "O"
    else:
        display_zero = "(0,0)"

    # Список всех элементов группы: [O, P1, P2, ...]
    group_points: List[Point] = [None] + ordered_affine

    def fmt(pt: Point) -> str:
        if pt is None:
            return display_zero
        return f"({pt[0]},{pt[1]})"

    labels = [fmt(pt) for pt in group_points]
    col_width = max(len(s) for s in labels) + 1

    print("ДЕМОНСТРАЦИЯ ГРУППОВОГО ЗАКОНА")
    print(f"КРИВАЯ {format_curve(a, b, p)}\n")

    # Заголовок таблицы
    header = "     + |" + "".join(f"{s:<{col_width}}" for s in labels)
    print(header)
    print("-" * len(header))

    # Строки таблицы
    for pt1 in group_points:
        row_label = f"{fmt(pt1):>7} |"
        row_cells = []
        for pt2 in group_points:
            res = point_add(pt1, pt2, a, p)
            row_cells.append(f"{fmt(res):<{col_width}}")
        print(row_label + "".join(row_cells))

    print("\nСумма любых точек из группы")
    print(" ".join(labels))
    print("принадлежит группе")

    # Поиск примера обратных элементов
    inv_example = None
    for pt in reversed(ordered_affine):
        inv_pt = (pt[0], (-pt[1]) % p)
        if pt != inv_pt and inv_pt in affine_pts:
            inv_example = (pt, inv_pt)
            break
    if inv_example is None and ordered_affine:
        # Самодвойственная точка (y = 0)
        for pt in ordered_affine:
            if pt[1] == 0:
                inv_example = (pt, pt)
                break

    print("Для каждого элемента есть обратный, сумма")
    print("которых равна нулевому элементу. Например,")
    if inv_example:
        p1, p2 = inv_example
        print(f"({p1[0]},{p1[1]})+({p2[0]},{p2[1]})={display_zero}")
    else:
        print(f"{display_zero}+{display_zero}={display_zero}")





# ------------------------------------------------
# part 5
# ------------------------------------------------

def find_affine_points(p: int, a: int, b: int) -> List[Tuple[int, int]]:
    """Находит все аффинные точки кривой y^2 = x^3 + ax + b над F_p."""
    points = []
    for x in range(p):
        rhs = (x**3 + a * x + b) % p
        for y in range(p):
            if (y * y) % p == rhs:
                points.append((x, y))
    return points


def order_point(Q: Point, group_size: int, a: int, p: int) -> int:
    """Вычисляет порядок точки Q (наименьшее k >= 1, при котором k*Q = O)."""
    if Q is None:
        return 1
    cur: Point = None
    for k in range(1, group_size + 1):
        cur = point_add(cur, Q, a, p)
        if cur is None:
            return k
    return -1


def order_points_cyclically_t5(affine_pts: List[Tuple[int, int]], group_size: int, a: int, p: int) -> List[Tuple[int, int]]:
    """Упорядочивает точки по циклу генератора (как в таблице на слайде)."""
    for pt in affine_pts:
        if order_point(pt, group_size, a, p) == group_size:
            ordered = []
            cur: Point = None
            for _ in range(group_size):
                cur = point_add(cur, pt, a, p)
                if cur is not None:
                    ordered.append(cur)
            # Убедимся, что все точки учтены
            if len(ordered) == len(affine_pts):
                return ordered
    return sorted(affine_pts)


def demonstrate_generators(p: int, a: int, b: int) -> None:
    if not is_prime(p):
        print("Ошибка: P должно быть простым числом.")
        return
    if (4 * a**3 + 27 * b**2) % p == 0:
        print("Ошибка: кривая вырождена.")
        return

    affine_pts = find_affine_points(p, a, b)
    group_size = len(affine_pts) + 1  # +1 за бесконечно удалённую точку O
    ordered_affine = order_points_cyclically_t5(affine_pts, group_size, a, p)

    # Обозначение нулевого элемента (как на слайде: (0,0))
    if (0, 0) not in affine_pts:
        zero_label = "(0,0)"
    else:
        zero_label = "O"

    group_points: List[Point] = [None] + ordered_affine

    def fmt(pt: Point) -> str:
        if pt is None:
            return zero_label
        return f"({pt[0]},{pt[1]})"

    col_width = max(len(fmt(pt)) for pt in group_points) + 1
    label_width = max(5, col_width)

    PURPLE = "\033[95m"
    RESET = "\033[0m"

    print("ПОНЯТИЕ ГЕНЕРАТОРА В ГРУППЕ ТОЧЕК")
    print("НА ЭЛЛИПТИЧЕСКОЙ КРИВОЙ\n")

    # Заголовок таблицы
    header = f"{'P':<{label_width - 2}} |" + "".join(
        f"[{k}]P".ljust(col_width) for k in range(1, group_size + 1)
    )
    print(header)
    print("-" * len(header))

    generators = []

    # Строки таблицы
    for pt in group_points:
        row_label = f"{fmt(pt):<{label_width - 2}} |"
        cells = []
        for k in range(1, group_size + 1):
            res = scalar_mult(k, pt, a, p)
            cells.append(fmt(res).ljust(col_width))

        pt_order = order_point(pt, group_size, a, p)
        # Генератор: порядок равен размеру группы (на слайде: group_size == p - 1)
        is_generator = (pt_order == group_size) and (group_size == p - 1)
        if is_generator:
            generators.append(pt)
            print(f"{PURPLE}{row_label}{''.join(cells)}{RESET}")
        else:
            print(f"{row_label}{''.join(cells)}")

    print()
    if generators:
        gen_str = ", ".join(fmt(g) for g in generators)
        print(f"Точки {gen_str} являются генераторами группы,")
        print("поскольку все значения их m-кратной композиции различны и,")
        print(" следовательно,генерируют все элементы группы.")
    else:
        print("В данной группе нет генераторов с порядком P-1")
        print("(группа не циклическая или её размер не равен P-1).")


if __name__ == "__main__":
    try:
        P = int(input("Введите простое число P: "))
        if not is_prime(P):
            print("Ошибка: введенное число не является простым!")
        else:
            print('Задание 1')
            print_group_table(P)
            print()
            print('Задание 2')
            print_element_orders(P)
    except ValueError:
        print("Ошибка: необходимо ввести целое число.")

    print()
    print('Задание 3')

    print("--- Тест 1: Кривая y^2 = x^3 + x + 1 (mod 23), P = (3, 10) ---")
    run_demo(p=23, a=1, b=1, P=(3, 10), max_m=7)
    print("\n" + "=" * 55 + "\n")
    print("--- Тест 2: Кривая y^2 = x^3 + 2x + 2 (mod 17), P = (5, 1) ---")
    run_demo(p=17, a=2, b=2, P=(5, 1), max_m=6)

    print()
    print('Задание 4')

    print("Введите параметры эллиптической кривой Y^2 = X^3 + A*X + B (mod P):")
    try:
        P = int(input("Простое число P (например, 7): "))
        A = int(input("Коэффициент A (например, 1): "))
        B = int(input("Коэффициент B (например, 3): "))
        print()
        demonstrate_group_law(P, A, B)
    except ValueError:
        print("Ошибка ввода: необходимо вводить целые числа.")

    print()
    print('Задание 5')

    print("Введите параметры кривой Y^2 = X^3 + A*X + B (mod P):")
    try:
        P = int(input("Простое число P (например, 7): "))
        A = int(input("Коэффициент A (например, 1): "))
        B = int(input("Коэффициент B (например, 3): "))
        print()
        demonstrate_generators(P, A, B)
    except ValueError:
        print("Ошибка: введите целые числа.")
