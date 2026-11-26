from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/raw")


def load_csv(file_path: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / file_path)
