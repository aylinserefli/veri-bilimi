import pandas as pd

from veri_bilimi.db import engine


def load_data():
    query = "SELECT * FROM public.bookings_clean"
    df = pd.read_sql(query, engine)
    return df


if __name__ == "__main__":
    df = load_data()

    print("\nIlk 5 satir:")
    print(df.head())

    print("\nVeri boyutu:")
    print(df.shape)

    print("\nSutun isimleri:")
    print(df.columns.tolist())

    print("\nVeri tipleri:")
    print(df.dtypes)

    print("\nEksik deger sayilari:")
    print(df.isnull().sum())
