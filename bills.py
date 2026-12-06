from datetime import date, datetime
from uuid import uuid4
import pandas as pd

COLUMNS=["bill_id","person_name","person_id","direction","category","provider","billing_month","amount","due_date","status","payment_date","created_at"]
LEGACY_COLUMNS=["bill_id","category","provider","billing_month","amount","due_date","status","payment_date","created_at"]

def validate_bill(category,provider,billing_month,amount,due_date,status,payment_date=None,person_name="",person_id="",direction="Sent to person"):
    if not str(person_name).strip(): raise ValueError("Person name cannot be empty.")
    if not str(person_id).strip(): raise ValueError("Person ID cannot be empty.")
    if direction not in ("Sent to person","Received from person"): raise ValueError("Select a valid bill direction.")
    if not str(category).strip(): raise ValueError("Please select a bill category.")
    if not str(provider).strip(): raise ValueError("Provider name cannot be empty.")
    if not str(billing_month).strip(): raise ValueError("Billing month cannot be empty.")
    try: amount=float(amount)
    except (TypeError,ValueError): raise ValueError("Amount must be a valid number.")
    if amount<=0: raise ValueError("Amount must be greater than zero.")
    if status not in ("Paid","Unpaid"): raise ValueError("Payment status must be Paid or Unpaid.")
    if status=="Paid" and payment_date is None: raise ValueError("A payment date is required for a paid bill.")
    if due_date is None: raise ValueError("A due date is required.")
    return amount

def add_bill(df,category,provider,billing_month,amount,due_date,status,payment_date=None,person_name="",person_id="",direction="Sent to person"):
    amount=validate_bill(category,provider,billing_month,amount,due_date,status,payment_date,person_name,person_id,direction)
    row={"bill_id":str(uuid4())[:8].upper(),"person_name":str(person_name).strip(),"person_id":str(person_id).strip(),
         "direction":direction,"category":str(category).strip(),"provider":str(provider).strip(),
         "billing_month":str(billing_month).strip(),"amount":amount,"due_date":due_date.isoformat(),
         "status":status,"payment_date":payment_date.isoformat() if payment_date else "",
         "created_at":datetime.now().isoformat(timespec="seconds")}
    return pd.concat([df.copy(),pd.DataFrame([row])],ignore_index=True).reindex(columns=COLUMNS)

def mark_bill_paid(df,bill_id,payment_date):
    result=df.copy();matches=result.bill_id.astype(str)==str(bill_id)
    if not matches.any(): raise ValueError("The selected bill could not be found.")
    result.loc[matches,"status"]="Paid";result.loc[matches,"payment_date"]=payment_date.isoformat()
    return result

def get_overdue_bills(df,today=None):
    if df.empty:return df.copy()
    today=today or date.today();result=df.copy()
    due=pd.to_datetime(result.due_date,errors="coerce").dt.date
    unpaid=result.status.astype(str).str.lower()!="paid"
    return result[unpaid & due.notna() & (due<today)].copy()

def get_dashboard_summary(df,today=None):
    if df.empty:return {"total_bills":0,"total_amount":0.0,"paid_bills":0,"pending_bills":0,"overdue_bills":0,"outstanding_amount":0.0}
    amount=pd.to_numeric(df.amount,errors="coerce").fillna(0);paid=df.status.astype(str).str.lower()=="paid";overdue=get_overdue_bills(df,today)
    return {"total_bills":int(len(df)),"total_amount":float(amount.sum()),"paid_bills":int(paid.sum()),
            "pending_bills":int((~paid).sum()),"overdue_bills":int(len(overdue)),"outstanding_amount":float(amount[~paid].sum())}
