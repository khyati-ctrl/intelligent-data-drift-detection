import pandas as pd
from pathlib import Path

folder = Path("data/generated")

for file in folder.glob("*.csv"):
    df = pd.read_csv(file)

    print(f"\nFile: {file.name}")
    print("Shape:", df.shape)