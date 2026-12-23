import random

def is_prime(n):
    """Проверка числа на простоту."""
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

def generate_system_params():
    """
    Генерация открытых параметров системы (p, g).
    Используются умеренные значения, чтобы таблица и промежуточные расчеты легко читались.
    """
    # Выбираем простое число p из диапазона [500, 1000]
    primes = [x for x in range(500, 1000) if is_prime(x)]
    p = random.choice(primes)
    # Первообразный корень / основание g (обычно небольшое число)
    g = random.choice([2, 3, 5, 7, 11, 13])
    return p, g

def generate_users_keys(n, p, g):
    """Генерация секретных и открытых ключей для n пользователей."""
    users = []
    for user_id in range(1, n + 1):
        # Секретный ключ x в диапазоне [2, p - 2]
        x = random.randint(2, p - 2)
        # Открытый ключ y = g^x mod p
        y = pow(g, x, p)
        users.append({
            "id": user_id,
            "secret": x,
            "public": y
        })
    return users

def print_table(p, g, users):
    """Вывод параметров и сгенерированных ключей в виде таблицы."""
    print("\n" + "=" * 55)
    print(f"ПАРАМЕТРЫ СИСТЕМЫ (открытые): p = {p}, g = {g}")
    print("=" * 55)
    print(f"{'Абонент':<10} | {'Секретный ключ (x)':<20} | {'Открытый ключ (y = g^x mod p)':<20}")
    print("-" * 55)
    for u in users:
        print(f"Пользователь {u['id']:<2} | {u['secret']:<20} | {u['public']:<20}")
    print("=" * 55)

def calculate_shared_key(user_a, user_b, p, g):
    """Вычисление общего ключа с выводом всех промежуточных действий."""
    x_a, y_a = user_a["secret"], user_a["public"]
    x_b, y_b = user_b["secret"], user_b["public"]

    print("\n--- ПРОМЕЖУТОЧНЫЕ ДЕЙСТВИЯ ---")
    print(f"Выбраны абоненты: Пользователь {user_a['id']} и Пользователь {user_b['id']}")
    print(f"1. Абонент {user_a['id']} берет открытый ключ абонента {user_b['id']}: y_{user_b['id']} = {y_b}")
    print(f"   и возводит его в степень своего секретного ключа x_{user_a['id']} = {x_a} по модулю p = {p}:")
    k_a = pow(y_b, x_a, p)
    print(f"   K_A = ({y_b}^{x_a}) mod {p} = {k_a}")

    print(f"\n2. Абонент {user_b['id']} берет открытый ключ абонента {user_a['id']}: y_{user_a['id']} = {y_a}")
    print(f"   и возводит его в степень своего секретного ключа x_{user_b['id']} = {x_b} по модулю p = {p}:")
    k_b = pow(y_a, x_b, p)
    print(f"   K_B = ({y_a}^{x_b}) mod {p} = {k_b}")

    print("\n--- РЕЗУЛЬТАТ ---")
    if k_a == k_b:
        print(f"Общий секретный ключ успешно сформирован: K = {k_a}")
        print(f"Проверка: g^(x_{user_a['id']} * x_{user_b['id']}) mod p = {g}^({x_a} * {x_b}) mod {p} = {pow(g, x_a * x_b, p)}")
    else:
        print("Ошибка: ключи не совпали!")

def main():
    print("=== Симуляция распределения ключей по протоколу Диффи-Хеллмана ===")

    # Ввод количества пользователей
    while True:
        try:
            n = int(input("Введите количество пользователей (минимум 2): "))
            if n >= 2:
                break
            print("Ошибка: необходимо хотя бы 2 пользователя.")
        except ValueError:
            print("Ошибка: введите целое число.")

    # Генерация параметров и ключей
    p, g = generate_system_params()
    users = generate_users_keys(n, p, g)

    print_table(p, g, users)

    # Цикл выбора абонентов
    while True:
        print("\nВыберите двух абонентов для генерации общего ключа.")
        print("Введите 0 для выхода из программы.")
        try:
            choice_a = int(input(f"Введите ID первого абонента (1-{n}) или 0 для выхода: "))
            if choice_a == 0:
                print("Выход из программы. До свидания!")
                break
            if not (1 <= choice_a <= n):
                print("Ошибка: неверный ID абонента.")
                continue

            choice_b = int(input(f"Введите ID второго абонента (1-{n}): "))
            if not (1 <= choice_b <= n):
                print("Ошибка: неверный ID абонента.")
                continue
            if choice_a == choice_b:
                print("Ошибка: выберите двух разных абонентов.")
                continue

            user_a = users[choice_a - 1]
            user_b = users[choice_b - 1]

            calculate_shared_key(user_a, user_b, p, g)

        except ValueError:
            print("Ошибка: введите корректное числовое значение.")

if __name__ == "__main__":
    main()