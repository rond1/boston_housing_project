import tkinter as tk
import torch
import requests
import sys
import json

with open('config.json', 'r', encoding='utf-8') as file:
    default_values_dict= json.load(file)
    DEFAULT_VALUES = [elem for elem in default_values_dict.values()]

def get_USD():
    try:
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url)
        return response.json()["rates"]["RUB"]
    except:
        return 79


def welcome_window(model, scaler):
    root = tk.Tk()
    root.geometry("900x400")
    root.title("Прогнозирование цен на жильё")
    root.resizable(False, False)
    root.configure(bg="#1b1b1b")

    def on_main_closing():
        root.quit()
        root.destroy()
        sys.exit(0)
    root.protocol("WM_DELETE_WINDOW", on_main_closing)

    welcome_text = tk.Label(
        root,
        text="Прогнозирование цен на жильё в Бостоне",
        font=("Arial", 24, "bold"),
        bg="#1b1b1b",
        fg="white",
        justify="center"
    )
    welcome_text.pack(pady=80)

    def on_start():
        data_window(root, model, scaler)

    start_button = tk.Button(
        root,
        text="Спрогнозировать",
        command=on_start,
        font=("Arial", 24, "bold"),
        bg="#0000fe",
        fg="white",
        width=15,
        height=2,
        borderwidth=0,
        relief="flat"
    )
    start_button.pack(pady=20)

    root.mainloop()


def data_window(root, model, scaler):
    data_root = tk.Toplevel(root)
    data_root.title("Ввод данных")
    data_root.geometry("600x750")
    data_root.resizable(False, False)
    data_root.configure(bg="#1b1b1b")


    def on_data_closing():
        data_root.destroy()
    data_root.protocol("WM_DELETE_WINDOW", on_data_closing)

    title_label = tk.Label(
        data_root,
        text="Введите значения признаков:",
        font=("Arial", 24, "bold"),
        bg="#1b1b1b",
        fg="white"
    )
    title_label.pack(pady=30)

    entries = []
    features = [
        '1.Уровень преступности на душу населения', '2.Доля земель под жилую застройку', '3.Доля акров под промышленную и бизнес-застройку', '4.Рядом с рекой?(1-да, 0-нет)', '5.Концентрация оксидов азота(parts per million)',
        '6.Среднее число комнат в доме', '7.Доля домов, построенных до 1940 года', '8.Взвешенные расстояния до пяти центров Бостона', '9.Индекс доступности радиальных магистралей', '10.Налог на недвижимость на $10,000',
        '11.Среднее число учеников на одного учителя в районе', '12.Индекс афроамериканцев', '13.Процент населения со статусом "низший"'
    ]

    for feature in features:
        frame = tk.Frame(data_root, bg="#1b1b1b")
        frame.pack(fill='x', padx=10, pady=5)

        label = tk.Label(
            frame,
            text=feature,
            font=("Arial", 12),
            bg="#1b1b1b",
            fg="white",
            anchor="w",
            width=48
        )
        label.pack(side='left')

        entry = tk.Entry(
            frame,
            fg="#FFFFFF",
            bg="#333333",
            font=("Arial", 12),
            insertbackground="white",
            width=15
        )
        entry.pack(side='right', padx=5)
        entries.append(entry)

    def on_predict():
        try:
            global DEFAULT_VALUES

            values = []

            for i, entry in enumerate(entries):
                value = entry.get().strip()
                if not value:
                    value = DEFAULT_VALUES[i]

                try:
                    num = float(value)
                except ValueError:
                    raise ValueError(f"В поле {i + 1} должно быть числом")

                if i == 0 and not (0<= num <= 100):
                    raise ValueError("Уровень преступности некорректен")
                elif i == 1 and not (0<= num <= 100):
                    raise ValueError("Доля земель под застройку некорректна")
                elif i == 2 and not (0<= num <= 100):
                    raise ValueError("Доля рабочих мест в сфере услуг некорректна")
                elif i == 3 and num not in [0,1]:
                    raise ValueError("Укажите 1 (да) или 0 (нет) для близости к реке")
                elif i == 4 and not (0.3<= num <= 0.9):
                    raise ValueError("Доля оксида азота в воздухе некорректна")
                elif i == 5 and not (1<= num <= 9):
                    raise ValueError("Число комнат должно быть от 1 до 9")
                elif i == 6 and not (2.9<= num <= 100):
                    raise ValueError("Некорректная доля старых домов")
                elif i == 7 and not (0<= num <= 12):
                    raise ValueError("Некорректная дистанция до деловых центров")
                elif i == 8 and not (1<= num <= 24):
                    raise ValueError("Некорректный индекс доступности шоссе")
                elif i == 9 and not (187<= num <= 711):
                    raise ValueError("Некорректный налог на недвижимость на $10k")
                elif i == 10 and not (12<= num <= 22):
                    raise ValueError("Некорректное соотношение учеников к учителям")
                elif i == 11 and not (0.3<= num <= 400):
                    raise ValueError("Некорректный индекс афроамериканцев")
                elif i == 12 and not (1<= num <= 38):
                    raise ValueError("Некорректный процент малообеспеченных")

                values.append(num)
            scaled_values = scaler.transform([values])
            tensor = torch.FloatTensor(scaled_values)
            with torch.no_grad():
                predicted_price = model(tensor).item()
            data_root.destroy()
            result_window(root, predicted_price, model, scaler)
        except ValueError as e:
            error_label.config(text=f"Ошибка ввода: {str(e)}", fg="red",font=("Arial", 14))
        except Exception as e:
            error_label.config(text="Ошибка при расчетах", fg="darkred", font=("Arial", 14))
            print(f"Ошибка: {type(e).__name__}: {e}")

    predict_button = tk.Button(
        data_root,
        text="Предсказать",
        command=on_predict,
        bg="#0000fe",
        fg="white",
        font=("Arial", 16),
        relief="flat"
    )
    predict_button.pack(pady=20)

    error_label = tk.Label(data_root, text="", fg="red", bg="#1b1b1b")
    error_label.pack()


def result_window(root, predicted_price, model, scaler):
    result_root = tk.Toplevel(root)
    result_root.title("Результат прогноза")
    result_root.geometry("600x400")
    result_root.resizable(False, False)
    result_root.configure(bg="#1b1b1b")


    def on_result_closing():
        result_root.destroy()
    result_root.protocol("WM_DELETE_WINDOW", on_result_closing)

    title_label = tk.Label(
        result_root,
        text="Результат прогноза",
        font=("Arial", 16, "bold"),
        bg="#1b1b1b",
        fg="white"
    )
    title_label.pack(pady=25)

    price_usd_label = tk.Label(
        result_root,
        text=f"Прогнозируемая цена: ${predicted_price:.2f} тыс.",
        font=("Arial", 24, "bold"),
        fg="green",
        bg="#1b1b1b"
    )
    price_usd_label.pack(pady=15)

    USD = get_USD()
    predicted_rub = predicted_price * USD /1000

    price_rub_label = tk.Label(
        result_root,
        text=f"≈ {predicted_rub:.2f} млн. ₽",
        font=("Arial", 24),
        fg="cyan",
        bg="#1b1b1b"
    )
    price_rub_label.pack(pady=10)

    def on_retry():
        result_root.destroy()
        data_window(root, model, scaler)

    retry_button = tk.Button(
        result_root,
        text="Новый прогноз",
        command=on_retry,
        bg="#0000ff",
        fg="white",
        font=("Arial", 16),
        relief="flat"
    )
    retry_button.pack(pady=20)

    def exit_app():
        result_root.destroy()
        root.destroy()
        sys.exit(0)

    exit_button = tk.Button(
        result_root,
        text="Выход",
        command=exit_app,
        bg="#ff3333",
        fg="white",
        font=("Arial", 14),
        relief="flat"
    )
    exit_button.pack(pady=10)