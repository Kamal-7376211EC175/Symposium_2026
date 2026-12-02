# database/db.py

import sqlite3
import os
import pandas as pd

DB_NAME = "data/bank.db"


def get_connection():

    os.makedirs(
        "data",
        exist_ok=True
    )

    conn = sqlite3.connect(
        DB_NAME,
        check_same_thread=False
    )

    return conn


def initialize_database():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions(

        id INTEGER PRIMARY KEY,

        customer_id INTEGER,

        customer_name TEXT,

        merchant TEXT,

        merchant_category TEXT,

        amount REAL,

        location TEXT,

        transaction_time TEXT,

        status TEXT,

        device_id TEXT,

        risk_score REAL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS current_transactions(
        id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        customer_name TEXT NOT NULL,
        customer_email TEXT NOT NULL,
        merchant TEXT NOT NULL,
        merchant_category TEXT NOT NULL,
        amount REAL NOT NULL,
        location TEXT NOT NULL,
        transaction_time TEXT NOT NULL,
        status TEXT NOT NULL,
        risk_score REAL NOT NULL,
        risk_level TEXT NOT NULL,
        email_sent INTEGER NOT NULL DEFAULT 0,
        email_sent_at TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dispute_cases(
        id INTEGER PRIMARY KEY,
        transaction_id INTEGER NOT NULL UNIQUE,
        dispute_reason TEXT NOT NULL,
        case_status TEXT NOT NULL,
        evidence_status TEXT NOT NULL,
        chargeback_stage TEXT NOT NULL,
        response_deadline TEXT NOT NULL,
        resolution TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (transaction_id) REFERENCES current_transactions(id)
    )
    """)

    conn.commit()

    conn.close()


def get_current_transactions():

    conn = get_connection()

    try:
        return pd.read_sql_query(
            """
            SELECT *
            FROM current_transactions
            ORDER BY transaction_time DESC, id DESC
            """,
            conn,
        )
    finally:
        conn.close()


def get_dispute_cases():

    conn = get_connection()

    try:
        return pd.read_sql_query(
            """
            SELECT
                d.id AS case_id,
                d.transaction_id,
                t.customer_name,
                t.merchant,
                t.amount,
                d.dispute_reason,
                d.case_status,
                d.evidence_status,
                d.chargeback_stage,
                d.response_deadline,
                d.resolution
            FROM dispute_cases AS d
            JOIN current_transactions AS t
                ON t.id = d.transaction_id
            ORDER BY d.response_deadline, d.id
            """,
            conn,
        )
    finally:
        conn.close()


def mark_current_transaction_email_sent(transaction_id):

    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            UPDATE current_transactions
            SET email_sent = 1, email_sent_at = ?
            WHERE id = ?
            """,
            (
                pd.Timestamp.now().isoformat(),
                transaction_id,
            ),
        )

        if cursor.rowcount != 1:
            raise ValueError(
                f"Current transaction {transaction_id} was not found."
            )

        conn.commit()
    finally:
        conn.close()


def get_customer_transactions(
        customer_id):

    conn = get_connection()

    query = """

    SELECT *

    FROM transactions

    WHERE customer_id = ?

    """

    df = pd.read_sql(
        query,
        conn,
        params=(customer_id,)
    )

    conn.close()

    return df


def get_dashboard_metrics():

    conn = get_connection()

    try:
        metrics = conn.execute("""
            SELECT
                COUNT(
                    CASE
                        WHEN date(transaction_time) = date('now', 'localtime')
                        THEN 1
                    END
                ),
                COUNT(
                    CASE
                        WHEN risk_score >= 60
                        THEN 1
                    END
                ),
                AVG(
                    CASE
                        WHEN risk_score IS NOT NULL
                        THEN MIN(99, risk_score * 1.1)
                    END
                )
            FROM current_transactions
        """).fetchone()
    finally:
        conn.close()

    return {
        "transactions_today": metrics[0],
        "high_risk_alerts": metrics[1],
        "fraud_probability_avg": round(metrics[2] or 0),
        "disputes_prevented": None,
        "protected_amount": None,
    }


def get_dashboard_chart_data():

    conn = get_connection()
    cursor = conn.cursor()

    risk_rows = cursor.execute("""
        SELECT
            CASE
                WHEN risk_score >= 80 THEN 'CRITICAL'
                WHEN risk_score >= 60 THEN 'HIGH'
                WHEN risk_score >= 40 THEN 'MEDIUM'
                ELSE 'LOW'
            END AS risk_band,
            COUNT(*)
        FROM transactions
        WHERE risk_score IS NOT NULL
        GROUP BY risk_band
    """).fetchall()

    merchant_rows = cursor.execute("""
        SELECT merchant, AVG(risk_score) AS average_risk
        FROM transactions
        WHERE merchant IS NOT NULL
          AND risk_score IS NOT NULL
        GROUP BY merchant
        ORDER BY average_risk DESC
        LIMIT 5
    """).fetchall()

    conn.close()

    risk_counts = {
        "LOW": 0,
        "MEDIUM": 0,
        "HIGH": 0,
        "CRITICAL": 0,
    }

    for risk_band, count in risk_rows:
        risk_counts[risk_band] = count

    return {
        "risk_distribution": [
            {"Risk": risk_band.title(), "Count": count}
            for risk_band, count in risk_counts.items()
        ],
        "merchant_risk": [
            {"Merchant": merchant, "Risk": round(average_risk, 2)}
            for merchant, average_risk in merchant_rows
        ],
    }