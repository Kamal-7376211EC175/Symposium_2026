# database/seed_data.py

import random
import sqlite3

from datetime import (
    datetime,
    timedelta
)

from database.db import get_connection



CUSTOMERS = {

    "John": {

        "city": "Pune",

        "avg_spend": 1500
    },

    "Priya": {

        "city": "Mumbai",

        "avg_spend": 2500
    },

    "Rahul": {

        "city": "Bangalore",

        "avg_spend": 1800
    },

    "Arjun": {

        "city": "Chennai",

        "avg_spend": 3200
    },

    "Sneha": {

        "city": "Hyderabad",

        "avg_spend": 2000
    }
}


MERCHANTS = [

    ("Amazon", "Shopping"),
    ("Uber", "Travel"),
    ("Netflix", "Subscription"),
    ("Swiggy", "Food"),
    ("Flipkart", "Shopping")
]


def generate_demo_risk_score():

    risk_range = random.choices(
        [
            (5, 39),
            (40, 59),
            (60, 79),
            (80, 100),
        ],
        weights=[70, 15, 10, 5],
        k=1,
    )[0]

    return random.randint(*risk_range)


def seed_transactions():

    conn = get_connection()

    cursor = conn.cursor()

    count = cursor.execute(
        "SELECT COUNT(*) FROM transactions"
    ).fetchone()[0]

    if count > 0:
        return

    start_date = (
        datetime.now()
        - timedelta(days=365)
    )

    transaction_id = 1

    for customer_id, (
        customer_name,
        profile
    ) in enumerate(
        CUSTOMERS.items(),
        start=1
    ):

        for _ in range(500):

            merchant, category = (
                random.choice(
                    MERCHANTS
                )
            )

            amount = round(
                random.normalvariate(
                    profile["avg_spend"],
                    profile["avg_spend"] * 0.3
                ),
                2
            )

            amount = max(
                100,
                amount
            )

            location = random.choice(
                [
                    profile["city"],
                    profile["city"],
                    profile["city"],
                    "Mumbai"
                ]
            )

            txn_time = (
                start_date
                + timedelta(
                    days=random.randint(0,365)
                )
            )

            cursor.execute("""

            INSERT INTO transactions(

                customer_id,

                customer_name,

                merchant,

                merchant_category,

                amount,

                location,

                transaction_time,

                status,

                device_id,

                risk_score

            )

            VALUES(
                ?,?,?,?,?,?,?,?,?,?
            )

            """,

            (

                customer_id,

                customer_name,

                merchant,

                category,

                amount,

                location,

                txn_time.isoformat(),

                "SUCCESS",

                f"DEV-{customer_id}",

                generate_demo_risk_score()
            )
            )

            transaction_id += 1

    conn.commit()

    conn.close()

    print(
        "Successfully seeded transactions"
    )


def seed_current_transactions():

    conn = get_connection()
    cursor = conn.cursor()

    count = cursor.execute(
        "SELECT COUNT(*) FROM current_transactions"
    ).fetchone()[0]

    if count >= 250:
        conn.close()
        return

    customers = [
        ("John", "john.customer@example.com", "Pune"),
        ("Priya", "priya.customer@example.com", "Mumbai"),
        ("Rahul", "rahul.customer@example.com", "Bangalore"),
        ("Arjun", "arjun.customer@example.com", "Chennai"),
        ("Sneha", "sneha.customer@example.com", "Hyderabad"),
    ]
    merchants = [
        ("Amazon", "Shopping"),
        ("Uber", "Travel"),
        ("Netflix", "Subscription"),
        ("Swiggy", "Food"),
        ("Luxury Electronics", "Electronics"),
        ("Crypto Exchange", "Financial Services"),
        ("Gift Cards", "Shopping"),
    ]
    locations = [
        "Pune",
        "Mumbai",
        "Bangalore",
        "Chennai",
        "Hyderabad",
        "Dubai",
        "Singapore",
        "London",
    ]
    rng = random.Random(2026)
    risk_bands = (
        [(rng.randint(5, 39), "LOW") for _ in range(90)]
        + [(rng.randint(40, 59), "MEDIUM") for _ in range(70)]
        + [(rng.randint(60, 79), "HIGH") for _ in range(60)]
        + [(rng.randint(80, 100), "CRITICAL") for _ in range(30)]
    )
    rng.shuffle(risk_bands)
    now = datetime.now()
    first_id = (
        cursor.execute(
            "SELECT COALESCE(MAX(id), 0) + 1 FROM current_transactions"
        ).fetchone()[0]
    )

    records = []
    for transaction_id, (risk_score, risk_level) in enumerate(
        risk_bands,
        start=first_id,
    ):
        customer_id = rng.randint(1, len(customers))
        customer_name, customer_email, home_city = customers[customer_id - 1]
        merchant, category = rng.choice(merchants)
        location = rng.choice(
            [home_city, home_city, home_city, *locations]
        )
        amount = round(rng.uniform(250, 95000), 2)
        transaction_time = (
            now - timedelta(minutes=rng.randint(0, 24 * 60))
        ).isoformat(timespec="seconds")
        status = (
            "BLOCKED"
            if risk_level == "CRITICAL"
            else "REVIEW"
            if risk_level == "HIGH"
            else "APPROVED"
        )

        records.append(
            (
                transaction_id,
                customer_id,
                customer_name,
                customer_email,
                merchant,
                category,
                amount,
                location,
                transaction_time,
                status,
                risk_score,
                risk_level,
            )
        )

    cursor.executemany(
        """
        INSERT INTO current_transactions(
            id,
            customer_id,
            customer_name,
            customer_email,
            merchant,
            merchant_category,
            amount,
            location,
            transaction_time,
            status,
            risk_score,
            risk_level
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        records,
    )
    conn.commit()
    conn.close()


def seed_dispute_cases():

    conn = get_connection()
    cursor = conn.cursor()

    count = cursor.execute(
        "SELECT COUNT(*) FROM dispute_cases"
    ).fetchone()[0]

    if count >= 90:
        conn.close()
        return

    reasons = [
        "Unauthorized transaction",
        "Duplicate charge",
        "Incorrect amount or currency",
        "Goods or services not received",
        "Goods or services defective or not as described",
        "Refund or credit not processed",
        "Canceled recurring subscription charged",
        "ATM cash not dispensed or incorrect amount",
        "Friendly fraud (recognized purchase disputed)",
    ]
    case_states = [
        ("OPEN", "INTAKE", "NOT_STARTED", "PENDING"),
        ("UNDER_REVIEW", "INVESTIGATION", "IN_PROGRESS", "PENDING"),
        ("EVIDENCE_PENDING", "REPRESENTMENT", "NEEDS_DOCUMENTS", "PENDING"),
        ("SUBMITTED", "REPRESENTMENT", "READY", "PENDING"),
        ("CLOSED", "RESOLVED", "COMPLETE", None),
    ]
    transactions = cursor.execute(
        """
        SELECT t.id, t.transaction_time
        FROM current_transactions AS t
        LEFT JOIN dispute_cases AS d ON d.transaction_id = t.id
        WHERE d.id IS NULL
        ORDER BY t.id
        LIMIT 90
        """
    ).fetchall()

    if len(transactions) < 90 - count:
        conn.close()
        raise RuntimeError(
            "At least 90 current transactions are required to seed dispute cases."
        )

    rng = random.Random(2027)
    now = datetime.now()
    first_id = cursor.execute(
        "SELECT COALESCE(MAX(id), 0) + 1 FROM dispute_cases"
    ).fetchone()[0]
    records = []

    for index, (transaction_id, transaction_time) in enumerate(
        transactions[:90 - count]
    ):
        created_at = datetime.fromisoformat(transaction_time)
        created_at = min(
            now,
            created_at + timedelta(minutes=rng.randint(10, 120)),
        )
        response_deadline = created_at + timedelta(days=rng.randint(5, 14))
        case_status, stage, evidence_status, resolution = case_states[index % 5]
        if resolution is None:
            resolution = rng.choice(["WON", "LOST", "WITHDRAWN"])

        records.append(
            (
                first_id + index,
                transaction_id,
                reasons[index % len(reasons)],
                case_status,
                evidence_status,
                stage,
                response_deadline.isoformat(timespec="seconds"),
                resolution,
                created_at.isoformat(timespec="seconds"),
            )
        )

    cursor.executemany(
        """
        INSERT INTO dispute_cases(
            id,
            transaction_id,
            dispute_reason,
            case_status,
            evidence_status,
            chargeback_stage,
            response_deadline,
            resolution,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        records,
    )
    conn.commit()
    conn.close()