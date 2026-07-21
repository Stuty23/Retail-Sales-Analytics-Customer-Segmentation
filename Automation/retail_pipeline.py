# ==========================================================
# RETAIL SALES ANALYTICS AUTOMATION PIPELINE
# Author : Stuty Das
# Project : Retail Sales Analytics & Customer Segmentation
# ==========================================================

# -----------------------------
# Import Libraries
# -----------------------------

import time
import os
import logging
import warnings

import numpy as np
import pandas as pd

from sqlalchemy import create_engine

warnings.filterwarnings("ignore")


# -----------------------------
# Logging Configuration
# -----------------------------

logging.basicConfig(

    filename="pipeline.log",

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s"

)


# -----------------------------
# MySQL Configuration
# -----------------------------

MYSQL_USER = "root"

MYSQL_PASSWORD = "Stuty@3799"

MYSQL_HOST = "localhost"

MYSQL_PORT = "3306"

MYSQL_DATABASE = "retail_analytics"


# -----------------------------
# Create MySQL Engine
# -----------------------------

def get_engine():

    connection_string = (

        f"mysql+pymysql://{MYSQL_USER}:"
        f"{MYSQL_PASSWORD.replace('@','%40')}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/"
        f"{MYSQL_DATABASE}"

    )

    engine = create_engine(connection_string)

    return engine


# -----------------------------
# Project Paths
# -----------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR,
    "Data",
    "Superstore.csv"
)

CLEANED_DATA_PATH = os.path.join(
    BASE_DIR,
    "Output",
    "cleaned_superstore.csv"
)

RFM_OUTPUT_PATH = os.path.join(
    BASE_DIR,
    "Output",
    "rfm_table.csv"
)


# -----------------------------
# Load Dataset
# -----------------------------

def load_dataset():

    logging.info("Loading Dataset...")

    print("Reading Dataset...")

    try:
        df = pd.read_csv(DATA_PATH, encoding="cp1252")

    except Exception as e:
        print("Error while loading dataset:", e)
        raise

    print("Dataset Loaded Successfully")

    logging.info("Dataset Loaded Successfully")

    return df


# -----------------------------
# Data Cleaning
# -----------------------------

def clean_data(df):

    logging.info("Cleaning Dataset...")

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    df["order_date"] = pd.to_datetime(df["order_date"])

    df["ship_date"] = pd.to_datetime(df["ship_date"])

    logging.info("Cleaning Completed")

    return df


# -----------------------------
# Feature Engineering
# -----------------------------

def feature_engineering(df):

    logging.info("Creating Features...")

    df["year"] = df["order_date"].dt.year

    df["month"] = df["order_date"].dt.month

    df["month_name"] = df["order_date"].dt.month_name()

    df["quarter"] = df["order_date"].dt.quarter

    df["day"] = df["order_date"].dt.day

    df["delivery_days"] = (

        df["ship_date"] -
        df["order_date"]

    ).dt.days

    logging.info("Feature Engineering Completed")

    # Save cleaned dataset
    df.to_csv(CLEANED_DATA_PATH, index=False)

    print("Cleaned dataset saved successfully.")

    logging.info("Cleaned Dataset Saved")

    return df


# -----------------------------
# Create RFM Table
# -----------------------------

def create_rfm(df):

    logging.info("Creating RFM Table...")

    print("\nCreating RFM Table...")

    # Analysis Date
    analysis_date = df["order_date"].max() + pd.Timedelta(days=1)

    # Create RFM Table
    rfm = df.groupby("customer_id").agg({

        "order_date": lambda x: (analysis_date - x.max()).days,

        "order_id": "nunique",

        "sales": "sum"

    }).reset_index()

    # Rename Columns
    rfm.columns = [

        "customer_id",

        "recency",

        "frequency",

        "monetary"

    ]

    print("Basic RFM Table Created")


    # -----------------------------
    # R Score
    # -----------------------------

    rfm["R_Score"] = pd.qcut(
        rfm["recency"],
        q=5,
        labels=[5,4,3,2,1]
    ).astype(int)


    # -----------------------------
    # F Score
    # -----------------------------

    rfm["F_Score"] = pd.qcut(
        rfm["frequency"].rank(method="first"),
        q=5,
        labels=[1,2,3,4,5]
    ).astype(int)


    # -----------------------------
    # M Score
    # -----------------------------

    rfm["M_Score"] = pd.qcut(
        rfm["monetary"],
        q=5,
        labels=[1,2,3,4,5]
    ).astype(int)


    # -----------------------------
    # Total RFM Score
    # -----------------------------

    rfm["RFM_Score"] = (

        rfm["R_Score"].astype(str)

        +

        rfm["F_Score"].astype(str)

        +

        rfm["M_Score"].astype(str)

    )

    print("RFM Scores Calculated")


    # -----------------------------
    # Customer Segmentation
    # -----------------------------

    def customer_segment(row):

        if row["R_Score"] >= 4 and row["F_Score"] >= 4 and row["M_Score"] >= 4:
            return "Champions"

        elif row["R_Score"] >= 3 and row["F_Score"] >= 3:
            return "Loyal Customers"

        elif row["R_Score"] >= 4 and row["F_Score"] <= 2:
            return "Potential Loyalists"

        elif row["R_Score"] >= 3 and row["F_Score"] <= 2:
            return "Promising"

        elif row["R_Score"] <= 2 and row["F_Score"] >= 4:
            return "At Risk"

        elif row["R_Score"] <= 2 and row["M_Score"] >= 4:
            return "Cannot Lose Them"

        elif row["R_Score"] == 1:
            return "Lost"

        else:
            return "Others"

    rfm["customer_segment"] = rfm.apply(
        customer_segment,
        axis=1
    )

    print("Customer Segmentation Completed")


    # -----------------------------
    # Save CSV
    # -----------------------------

    print("\nSaving RFM Table to:")
    print(RFM_OUTPUT_PATH)

    rfm.to_csv(
        RFM_OUTPUT_PATH,
        index=False
    )

    print("RFM Table Saved Successfully")

    logging.info("RFM Table Saved Successfully")

    return rfm


# -----------------------------
# Upload Tables to MySQL
# -----------------------------

def upload_to_mysql(df, rfm):

    print("\nConnecting to MySQL...")

    logging.info("Connecting to MySQL")

    engine = get_engine()

    print("Connected Successfully")

    # Upload Sales Data
    df.to_sql(
        name="sales_data",
        con=engine,
        if_exists="replace",
        index=False
    )

    print("sales_data uploaded successfully.")

    logging.info("sales_data uploaded.")

    # Upload RFM Table
    rfm.to_sql(
        name="rfm_table",
        con=engine,
        if_exists="replace",
        index=False
    )

    print("rfm_table uploaded successfully.")

    logging.info("rfm_table uploaded.")

    print("\nMySQL Upload Completed Successfully")


# -----------------------------
# Generate Pipeline Report
# -----------------------------

def generate_report(df, rfm):

    report_path = os.path.join(
        BASE_DIR,
        "Reports",
        "pipeline_summary.txt"
    )

    with open(report_path, "w") as file:

        file.write("="*60 + "\n")
        file.write("RETAIL SALES ANALYTICS PIPELINE REPORT\n")
        file.write("="*60 + "\n\n")

        file.write(f"Total Orders : {len(df)}\n")

        file.write(f"Unique Customers : {df['customer_id'].nunique()}\n")

        file.write(f"Total Sales : ${df['sales'].sum():,.2f}\n")

        file.write(f"Total Profit : ${df['profit'].sum():,.2f}\n")

        file.write(f"Average Discount : {df['discount'].mean():.2f}\n\n")

        file.write("Customer Segments\n")
        file.write("-"*30 + "\n")

        segment_count = rfm["customer_segment"].value_counts()

        for segment, count in segment_count.items():

            file.write(f"{segment} : {count}\n")

    print("\nPipeline Report Generated Successfully")

    logging.info("Pipeline Report Generated")


if __name__ == "__main__":

    start = time.time()

    try:

        print("="*60)
        print("Retail Sales Analytics Automation Pipeline")
        print("="*60)

        # Load Dataset
        df = load_dataset()

        # Clean Dataset
        df = clean_data(df)

        # Feature Engineering
        df = feature_engineering(df)

        # Create RFM Table
        rfm = create_rfm(df)

        # Upload to MySQL
        upload_to_mysql(df, rfm)

        # Generate Report
        generate_report(df, rfm)

        print("\nPipeline Completed Successfully")

    except Exception as e:

            print("\nPipeline Failed!")
            print(e)
            logging.error(str(e))

    finally:

        end = time.time()

        print(f"\nExecution Time : {end-start:.2f} seconds")
