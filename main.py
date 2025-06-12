import torch
from src.model import BostonHousingModel
from sklearn.preprocessing import StandardScaler
import pandas as pd

from src.gui import welcome_window
import tkinter as tk


df = pd.read_csv("data/boston.csv")
X = df.drop("PRICE", axis=1)

scaler = StandardScaler()
scaler.fit(X.values)

input_dim = X.shape[1]
model = BostonHousingModel(input_dim=13)
model.load_state_dict(torch.load("models/model6.pth", map_location=torch.device('cpu')))
model.eval()


def start_gui(model, scaler):
    root = tk.Tk()
    root.withdraw()
    welcome_window(model, scaler)
    root.mainloop()


if __name__ == "__main__":
    start_gui(model, scaler)