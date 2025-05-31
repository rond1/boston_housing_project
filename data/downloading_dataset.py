from sklearn.datasets import fetch_openml
import pandas as pd


boston = fetch_openml(name='boston', version=1, as_frame=True)
df = boston.frame
df.rename(columns={'MEDV': 'PRICE'}, inplace=True)
df.to_csv('boston.csv', index=False)

