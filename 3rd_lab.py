from statistics import median
from time import perf_counter

PRICE = 5
COINS = (1, 2, 5)
DEMO = (1, 2, 2, 5, 2, 5, 1, 1, 1, 1, 5)


def check_coin(coin):
    if coin not in COINS:
        raise ValueError("Можно внести только 1, 2 или 5 рублей.")


class MooreMachine:
    # S0–S4 — накопленная сумма, S5–S9 — выдача товара и сдачи.
    outputs = (
        "Баланс 0 руб.", "Баланс 1 руб.", "Баланс 2 руб.",
        "Баланс 3 руб.", "Баланс 4 руб.", "Товар без сдачи",
        "Товар и 1 руб.", "Товар и 2 руб.", "Товар и 3 руб.", "Товар и 4 руб."
    )

    def __init__(self):
        self.state = 0

    def process(self, coin):
        check_coin(coin)
        # После выдачи новая монета начинает следующую покупку.
        if self.state >= PRICE:
            self.state = 0
        self.state += coin

    def get_output(self):
        return self.outputs[self.state]


class MealyMachine:
    def __init__(self):
        self.state = 0

    def process(self, coin):
        check_coin(coin)
        total = self.state + coin
        if total < PRICE:
            self.state = total
            return f"Баланс {total} руб."

        self.state = 0
        change = total - PRICE
        if change == 0:
            return "Товар без сдачи"
        return f"Товар и {change} руб."


def demo():
    moore = MooreMachine()
    mealy = MealyMachine()
    print("Вариант 43. Торговый автомат. Цена товара 5 руб.")
    print("Монета | Мур | Мили | Действие обоих автоматов")
    for coin in DEMO:
        moore.process(coin)
        action = moore.get_output()
        result = mealy.process(coin)
        assert action == result
        print(f"{coin:6} | S{moore.state}  | B{mealy.state}   | {action}")


def run_moore(events):
    machine = MooreMachine()
    for event in events:
        machine.process(event)
        machine.get_output()


def run_mealy(events):
    machine = MealyMachine()
    for event in events:
        machine.process(event)


def benchmark():
    # Готовим один и тот же набор входов до запуска таймера.
    events = (DEMO * (10000 // len(DEMO) + 1))[:10000]
    times = {run_moore: [], run_mealy: []}
    for i in range(10):
        order = [run_moore, run_mealy]
        if i % 2:
            order.reverse()
        for run in order:
            start = perf_counter()
            run(events)
            times[run].append((perf_counter() - start) * 1000)

    moore = median(times[run_moore])
    mealy = median(times[run_mealy])
    print("\n10 000 событий, медиана 10 запусков")
    print(f"Мур: {moore:.4f} мс. Мили: {mealy:.4f} мс.")
    if round(moore, 4) == round(mealy, 4):
        print("При данном округлении время совпало.")
    else:
        print("Быстрее в этом тесте:", "Мур" if moore < mealy else "Мили")
    print("Мур вызывает get_output() и берёт готовую строку из таблицы.")
    print("Мили формирует строки при обработке монет. Результат зависит от ПК.")


def markov(bits):
    """Перевод двоичного числа в палочки по правилам Маркова."""
    if not bits or any(ch not in "01" for ch in bits):
        raise ValueError("Нужна строка из нулей и единиц.")
    word = "#" + bits
    rules = [
        ("|A", "Aaa"), ("|B", "Baa"),
        ("A", "@"), ("B", "|@"), ("@a", "|@"), ("@", "#"),
        ("#0", "A"), ("#1", "B"), ("#", "")
    ]
    while True:
        for left, right in rules:
            if left in word:
                word = word.replace(left, right, 1)
                if left == "#":  # Заключительная подстановка
                    return word
                break


if __name__ == "__main__":
    demo()
    benchmark()
    print("\nАлгоритм Маркова. Одна палочка соответствует одному рублю.")
    for bits in ("0", "101", "111", "1001"):
        sticks = markov(bits)
        print(f"{bits} -> {sticks or '(пусто)'} ({len(sticks)} руб.)")
