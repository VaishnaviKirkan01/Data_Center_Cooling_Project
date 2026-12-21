
import pandas as pd
import os

file_path = "data/raw/hotel_bookings.csv"

if not os.path.exists(file_path):
    print("Dataset file not found!")
else:
    df = pd.read_csv(file_path)

    print("Dataset loaded successfully!")
    print("Shape:", df.shape)

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nCancellation distribution:")
    print(df["is_canceled"].value_counts())
