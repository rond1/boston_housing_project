import tkinter as tk
import torch

import requests
from scipy.stats import goodness_of_fit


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
    data_root.geometry("500x750")
    data_root.resizable(False, False)
    data_root.configure(bg="#1b1b1b")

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
        'CRIM', 'ZN', 'INDUS', 'CHAS', 'NOX',
        'RM', 'AGE', 'DIS', 'RAD', 'TAX',
        'PTRATIO', 'B', 'LSTAT'
    ]

    for feature in features:
        frame = tk.Frame(data_root, bg="#1b1b1b")
        frame.pack(fill='x', padx=10, pady=5)

        label = tk.Label(frame, text=feature, width=10, font=("Arial", 16), bg="#1b1b1b", fg="white")
        label.pack(side='left')

        entry = tk.Entry(frame, fg="#FFFFFF", bg="#333333",font=("Arial", 16), insertbackground="white")
        entry.pack(side='right', fill='x', expand=True)
        entries.append(entry)

    def on_predict(model, scaler):
        try:
            values = [float(e.get()) for e in entries]
            scaled_values = scaler.transform([values])
            tensor = torch.FloatTensor(scaled_values)
            with torch.no_grad():
                predicted_price = model(tensor).item()
            data_root.destroy()
            result_window(root, predicted_price, model, scaler)
        except ValueError:
            error_label.config(text="Ошибка: введите корректные данные", fg ="#FF3333", font=("Arial", 14))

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
    predicted_rub = predicted_price * USD

    price_rub_label = tk.Label(
        result_root,
        text=f"≈ {predicted_rub:.2f} тыс. ₽",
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

    exit_button = tk.Button(result_root, text="Выход", command=root.destroy, bg="#ff3333", fg="white", font=("Arial", 14), relief="flat")
    exit_button.pack(pady=10)



