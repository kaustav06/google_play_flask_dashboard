import pandas as pd

def load_clean_data():
    df = pd.read_csv("data/apps.csv")

    df.drop_duplicates(inplace=True)

    df["Installs"] = df["Installs"].str.replace("[+,]", "", regex=True)
    df["Installs"] = pd.to_numeric(df["Installs"], errors="coerce")

    df["Price"] = df["Price"].str.replace("$", "")
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")

    df.dropna(subset=["Rating"], inplace=True)

    return df
