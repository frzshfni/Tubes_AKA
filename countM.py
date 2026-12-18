import pandas as pd

df = pd.read_csv("indonesian-news-title.csv")
data = df["title"].tolist()
n = 5
total_kata = sum(len(str(judul).split()) for judul in data[:n])
print(total_kata)