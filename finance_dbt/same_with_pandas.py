import os
import numpy as np
import pandas as pd

SEEDS = "seeds"
OUT = "exports"
os.makedirs(OUT, exist_ok=True)

raw_customers = pd.read_csv(f"{SEEDS}/raw_customers.csv", parse_dates=["signup_date"])
raw_orders = pd.read_csv(f"{SEEDS}/raw_orders.csv", parse_dates=["order_date"])
raw_payments = pd.read_csv(f"{SEEDS}/raw_payments.csv")

stg_customers = raw_customers.rename(columns={"id": "customer_id"})
stg_orders = raw_orders.rename(columns={"id": "order_id", "user_id": "customer_id"})
stg_payments = raw_payments.rename(columns={"id": "payment_id"})
stg_payments["amount"] = (stg_payments["amount_cents"] / 100).round(2)
stg_payments = stg_payments.drop(columns="amount_cents")

fct_orders = stg_orders.merge(
    stg_payments[["order_id", "payment_method", "amount"]],
    on="order_id", how="left",
)

fct_orders["completed_amount"] = np.where(
    fct_orders["status"] == "completed", fct_orders["amount"].fillna(0), 0
)
customer_orders = fct_orders.groupby("customer_id").agg(
    first_order_date=("order_date", "min"),
    most_recent_order_date=("order_date", "max"),
    number_of_orders=("order_id", "count"),
    total_lifetime_value=("completed_amount", "sum"),
).reset_index()

dim_customers = stg_customers[["customer_id", "first_name", "last_name", "signup_date"]].merge(
    customer_orders, on="customer_id", how="left"
)
dim_customers["number_of_orders"] = dim_customers["number_of_orders"].fillna(0).astype(int)
dim_customers["total_lifetime_value"] = dim_customers["total_lifetime_value"].fillna(0).round(2)
fct_orders = fct_orders.drop(columns="completed_amount")

assert fct_orders["order_id"].is_unique, "order_id не унікальний"
assert fct_orders["order_id"].notna().all()
assert dim_customers["customer_id"].is_unique
assert fct_orders["customer_id"].isin(stg_customers["customer_id"]).all(), "є замовлення без клієнта"
assert fct_orders["status"].isin(["completed", "returned", "placed", "shipped"]).all()
print("Усі перевірки пройдені")

fct_orders.to_csv(f"{OUT}/fct_orders.csv", index=False)
dim_customers.to_csv(f"{OUT}/dim_customers.csv", index=False)
print(dim_customers.sort_values("total_lifetime_value", ascending=False).head(5))