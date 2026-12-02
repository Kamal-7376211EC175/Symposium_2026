"""
Anomaly Detection Engine

Detects:

1. Amount Anomaly
2. Merchant Anomaly
3. Location Anomaly
4. Night Transaction Risk
5. Velocity Fraud
6. Merchant Category Risk

Output:
Structured anomaly report
"""

from datetime import datetime


class AnomalyEngine:

    MERCHANT_RISKS = {

        "Amazon": 10,
        "Uber": 5,
        "Netflix": 5,
        "Swiggy": 8,
        "Flipkart": 12,

        "Crypto Exchange": 95,
        "Gift Cards": 75,
        "Luxury Electronics": 80,
        "Unknown Merchant": 85
    }

    # ----------------------------------------
    # Amount Anomaly
    # ----------------------------------------

    @staticmethod
    def amount_anomaly(
            transaction,
            profile):

        avg_spend = profile["avg_spend"]

        if avg_spend == 0:

            return {
                "flag": False,
                "ratio": 1
            }

        ratio = (
            transaction["amount"] /
            avg_spend
        )

        return {

            "flag": ratio > 5,

            "ratio": round(
                ratio,
                2
            )
        }

    # ----------------------------------------
    # Merchant Anomaly
    # ----------------------------------------

    @staticmethod
    def merchant_anomaly(
            transaction,
            profile):

        return transaction[
            "merchant"
        ] != profile[
            "top_merchant"
        ]

    # ----------------------------------------
    # Geo Anomaly
    # ----------------------------------------

    @staticmethod
    def location_anomaly(
            transaction,
            profile):

        return transaction[
            "location"
        ] not in profile[
            "usual_locations"
        ]

    # ----------------------------------------
    # Night Transaction
    # ----------------------------------------

    @staticmethod
    def night_risk():

        hour = datetime.now().hour

        return (
            hour < 5
            or
            hour > 23
        )

    # ----------------------------------------
    # Merchant Category Risk
    # ----------------------------------------

    @classmethod
    def merchant_risk(
            cls,
            transaction):

        return cls.MERCHANT_RISKS.get(

            transaction[
                "merchant"
            ],

            40
        )

    # ----------------------------------------
    # Velocity Fraud
    # ----------------------------------------

    @staticmethod
    def velocity_risk(
            customer_df):

        if len(customer_df) >= 5:

            return True

        return False

    # ----------------------------------------
    # Main Detector
    # ----------------------------------------

    @classmethod
    def detect(
            cls,
            profile,
            customer_df,
            transaction):

        amount_info = (
            cls.amount_anomaly(
                transaction,
                profile
            )
        )

        merchant_flag = (
            cls.merchant_anomaly(
                transaction,
                profile
            )
        )

        geo_flag = (
            cls.location_anomaly(
                transaction,
                profile
            )
        )

        velocity_flag = (
            cls.velocity_risk(
                customer_df
            )
        )

        merchant_score = (
            cls.merchant_risk(
                transaction
            )
        )

        night_flag = (
            cls.night_risk()
        )

        findings = []

        # ----------------------------
        # Amount
        # ----------------------------

        if amount_info["flag"]:

            findings.append(

                f"""
Transaction amount is

{amount_info['ratio']}x

higher than customer's
average spend.
"""
            )

        # ----------------------------
        # Merchant
        # ----------------------------

        if merchant_flag:

            findings.append(

                """
Merchant differs from
usual customer behavior.
"""
            )

        # ----------------------------
        # Geography
        # ----------------------------

        if geo_flag:

            findings.append(

                """
Transaction location is
outside established
customer geography.
"""
            )

        # ----------------------------
        # Velocity
        # ----------------------------

        if velocity_flag:

            findings.append(

                """
High transaction velocity
detected.
"""
            )

        # ----------------------------
        # Night Risk
        # ----------------------------

        if night_flag:

            findings.append(

                """
Transaction occurred
during high-risk hours.
"""
            )

        return {

            "amount_anomaly":
            amount_info["flag"],

            "amount_ratio":
            amount_info["ratio"],

            "merchant_anomaly":
            merchant_flag,

            "location_anomaly":
            geo_flag,

            "velocity_risk":
            velocity_flag,

            "night_risk":
            night_flag,

            "merchant_risk":
            merchant_score,

            "findings":
            findings
        }