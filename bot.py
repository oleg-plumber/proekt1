import json
import os
from datetime import datetime

FILE_NAME = "budget_data.json"
DATE_FMT = "%d-%m-%Y"


def load_data():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as file:
                return json.load(file)
        except Exception:
            print("Файл пошкоджено. Створюється новий файл.")
    return {"budget": 0.0, "expenses": []}


def save_data(data):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def input_amount(text):
    while True:
        value = input(text).strip().replace(",", ".").replace("-", "")
        try:
            number = float(value)
            if number <= 0:
                print("Сума повинна бути більшою за нуль.")
                continue
            return number
        except ValueError:
            print("Введіть число. Наприклад: 100 або 25.5")


def input_date(text):
    while True:
        value = input(text).strip()
        if value == "":
            return datetime.today().strftime(DATE_FMT)
        try:
            datetime.strptime(value, DATE_FMT)
            return value
        except ValueError:
            print(f"Невірний формат дати. Використовуйте ДД-ММ-РРРР")


def total_expenses(data):
    return sum(item["amount"] for item in data["expenses"])


def check_budget_warning(data):
    if data["budget"] <= 0:
        return

    spent = total_expenses(data)
    left = data["budget"] - spent

    if left < 0:
        print(f"Увага. Бюджет перевищено на {abs(left):.2f} грн")
    elif left <= data["budget"] * 0.1:
        percent = left / data["budget"] * 100
        print(f"Залишилось лише {left:.2f} грн ({percent:.0f}% бюджету)")


def format_expense(expense, num=None):
    prefix = f"{num}. " if num else ""
    comment = f" ({expense['comment']})" if expense.get("comment") else ""
    return f"{prefix}{expense['date']}  {expense['category']}  {expense['amount']} грн{comment}"


def show_help():
    print("\nСписок команд")
    print("1 - задати бюджет")
    print("2 - додати витрату")
    print("3 - видалити витрату")
    print("4 - показати всі витрати")
    print("5 - фільтр витрат")
    print("6 - показати залишок бюджету")
    print("7 - звіт по категоріях")
    print("допомога - показати список команд")
    print("вийти - завершити програму")


def set_budget(data):
    print("\nВстановлення бюджету")
    amount = input_amount("Введіть суму бюджету: ")
    data["budget"] = amount
    save_data(data)
    print(f"Бюджет встановлено: {amount:.2f} грн")


def add_expense(data):
    print("\nДодавання витрати")

    amount = input_amount("Сума: ")
    category = input("Категорія: ").strip() or "інше"
    date = input_date("Дата (Enter = сьогодні): ")
    comment = input("Коментар (можна пропустити): ")

    new_expense = {
        "id": data["expenses"][-1]["id"] + 1 if data["expenses"] else 1,
        "amount": amount,
        "category": category.lower(),
        "date": date,
        "comment": comment
    }

    data["expenses"].append(new_expense)
    save_data(data)

    print(f"Додано витрату: {amount:.2f} грн, категорія {category}, дата {date}")
    check_budget_warning(data)


def delete_expense(data):
    print("\nВидалення витрати")

    if not data["expenses"]:
        print("Витрат ще немає.")
        return

    for i, item in enumerate(data["expenses"], 1):
        print(format_expense(item, i))

    while True:
        choice = input("Введіть номер витрати для видалення (Enter - скасувати): ").strip()

        if choice == "":
            return

        if choice.isdigit():
            index = int(choice)
            if 1 <= index <= len(data["expenses"]):
                break

        print("Невірний номер.")

    exp = data["expenses"][index - 1]
    print("Обрана витрата:", format_expense(exp))

    confirm = input("Підтвердити видалення? (так): ").lower()

    if confirm == "так":
        data["expenses"].pop(index - 1)
        save_data(data)
        print("Витрату видалено.")
        check_budget_warning(data)


def show_expenses(data, expenses=None, title="Витрати"):
    print(f"\n{title}")

    items = expenses if expenses is not None else data["expenses"]

    if not items:
        print("Список витрат порожній.")
    else:
        for i, e in enumerate(items, 1):
            print(format_expense(e, i))

        total = sum(x["amount"] for x in items)
        print(f"Загальна сума: {total:.2f} грн. Кількість записів: {len(items)}")


def filter_expenses(data):
    print("\nФільтр витрат")
    print("1 - за датою")
    print("2 - за періодом")
    print("3 - за категорією")
    print("4 - повернутися")

    choice = input("Оберіть варіант: ")

    if choice == "1":
        date = input_date("Введіть дату: ")
        result = [e for e in data["expenses"] if e["date"] == date]
        show_expenses(data, result, f"Витрати за {date}")

    elif choice == "2":
        d1 = input_date("Дата від: ")
        d2 = input_date("Дата до: ")

        if d1 > d2:
            d1, d2 = d2, d1

        result = [e for e in data["expenses"] if d1 <= e["date"] <= d2]
        show_expenses(data, result, f"Витрати з {d1} до {d2}")

    elif choice == "3":
        cats = sorted({e["category"] for e in data["expenses"]})

        if not cats:
            print("Витрат ще немає.")
            return

        print("Доступні категорії:", ", ".join(cats))
        cat = input("Введіть категорію: ").lower()

        result = [e for e in data["expenses"] if e["category"] == cat]
        show_expenses(data, result, f"Категорія {cat}")


def show_balance(data):
    print("\nЗалишок бюджету")

    if data["budget"] <= 0:
        print("Бюджет ще не встановлено.")
        return

    spent = total_expenses(data)
    left = data["budget"] - spent

    print(f"Бюджет: {data['budget']:.2f} грн")
    print(f"Витрачено: {spent:.2f} грн")

    if left >= 0:
        print(f"Залишок: {left:.2f} грн")
    else:
        print(f"Перевищення бюджету: {abs(left):.2f} грн")


def category_report(data):
    print("\nЗвіт по категоріях")

    if not data["expenses"]:
        print("Витрат ще немає.")
        return

    report = {}

    for e in data["expenses"]:
        report[e["category"]] = report.get(e["category"], 0) + e["amount"]

    total = sum(report.values())

    for cat, amount in sorted(report.items(), key=lambda x: -x[1]):
        percent = amount / total * 100
        print(f"{cat}: {amount:.2f} грн ({percent:.1f}%)")

    print(f"Загальна сума витрат: {total:.2f} грн")


COMMANDS = {
    1: set_budget,
    2: add_expense,
    3: delete_expense,
    4: show_expenses,
    5: filter_expenses,
    6: show_balance,
    7: category_report,
    "допомога": show_help
}


def main():
    data = load_data()

    print("Програма обліку витрат")
    print(f"Файл даних: {FILE_NAME}")

    if data["budget"] > 0:
        rest = data["budget"] - total_expenses(data)
        print(f"Поточний бюджет: {data['budget']:.2f} грн")
        print(f"Залишок коштів: {rest:.2f} грн")

    print("Введіть 'допомога', щоб побачити список команд")

    while True:
        try:
            cmd = input("\nВведіть команду: ")
        except (KeyboardInterrupt, EOFError):
            print("\nПрограму завершено")
            break

        if cmd.isdigit():
            cmd = int(cmd)

        if cmd == "вийти":
            print("Завершення роботи програми")
            break

        if cmd in COMMANDS:
            func = COMMANDS[cmd]

            if cmd == "допомога":
                func()
            else:
                func(data)
        else:
            print("Невідома команда. Введіть 'допомога'.")


if __name__ == "__main__":
    main()