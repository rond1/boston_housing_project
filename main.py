from src.dataset_preprocessing import *
from src.gui import *

X, y = data_loader("data/boston.csv")

if __name__ == "__main__":
    welcome_window()

print(X, y)