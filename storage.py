from pathlib import Path
import pandas as pd
from bills import COLUMNS

DATA_DIR=Path(__file__).parent/"data"
BILLS_FILE=DATA_DIR/"bills.csv"

def load_bills(path=BILLS_FILE):
    path=Path(path)
    if not path.exists(): return pd.DataFrame(columns=COLUMNS)
    try: df=pd.read_csv(path,dtype={"person_id":str})
    except pd.errors.EmptyDataError: return pd.DataFrame(columns=COLUMNS)
    except (OSError,pd.errors.ParserError) as exc: raise OSError(f"Unable to read {path}: {exc}") from exc
    defaults={"person_name":"Not assigned","person_id":"Legacy","direction":"Received from person"}
    for col in COLUMNS:
        if col not in df.columns: df[col]=defaults.get(col,"")
    return df[COLUMNS]

def save_bills(df,path=BILLS_FILE):
    path=Path(path)
    try:
        path.parent.mkdir(parents=True,exist_ok=True);df.reindex(columns=COLUMNS).to_csv(path,index=False)
    except OSError as exc: raise OSError(f"Unable to save bill records: {exc}") from exc

def export_summary(df):
    if df.empty:return pd.DataFrame(columns=["category","status","total_amount"])
    work=df.copy();work["amount"]=pd.to_numeric(work.amount,errors="coerce").fillna(0)
    return work.groupby(["category","status"],as_index=False).amount.sum().rename(columns={"amount":"total_amount"})
