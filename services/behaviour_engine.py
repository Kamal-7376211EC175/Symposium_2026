"""
Customer Behaviour Profiling Engine

Purpose:
Build a customer spending profile from
historical transaction data.

Output:
- Average Spend
- Maximum Spend
- Average Monthly Spend
- Favorite Merchant
- Favorite Category
- Preferred Locations
- Peak Transaction Hours
- Monthly Transaction Volume
"""

import pandas as pd


class BehaviourEngine:

    @staticmethod
    def build_customer_profile(df):

        if df.empty:

            return {
                "avg_spend": 0,
                "max_spend": 0,
                "min_spend": 0,
                "monthly_avg_spend": 0,
                "top_merchant": None,
                "top_category": None,
                "usual_locations": [],
                "peak_hours": [],
                "txn_count": 0
            }

        df = df.copy()

        df["transaction_time"] = pd.to_datetime(
            df["transaction_time"]
        )

        profile = {

            "avg_spend": round(
                df["amount"].mean(),
                2
            ),

            "max_spend": round(
                df["amount"].max(),
                2
            ),

            "min_spend": round(
                df["amount"].min(),
                2
            ),

            "txn_count": len(df)
        }

        # -------------------------
        # Monthly Spend
        # -------------------------

        monthly_spend = (
            df.groupby(
                df["transaction_time"].dt.to_period("M")
            )["amount"]
            .sum()
            .mean()
        )

        profile[
            "monthly_avg_spend"
        ] = round(
            monthly_spend,
            2
        )

        # -------------------------
        # Top Merchant
        # -------------------------

        top_merchant = (
            df["merchant"]
            .value_counts()
            .idxmax()
        )

        profile[
            "top_merchant"
        ] = top_merchant

        # -------------------------
        # Top Category
        # -------------------------

        top_category = (
            df["merchant_category"]
            .value_counts()
            .idxmax()
        )

        profile[
            "top_category"
        ] = top_category

        # -------------------------
        # Preferred Locations
        # -------------------------

        profile[
            "usual_locations"
        ] = (
            df["location"]
            .value_counts()
            .head(5)
            .index
            .tolist()
        )

        # -------------------------
        # Peak Spending Hours
        # -------------------------

        df["hour"] = (
            df["transaction_time"]
            .dt.hour
        )

        profile[
            "peak_hours"
        ] = (
            df["hour"]
            .value_counts()
            .head(3)
            .index
            .tolist()
        )

        # -------------------------
        # Merchant Diversity
        # -------------------------

        profile[
            "unique_merchants"
        ] = (
            df["merchant"]
            .nunique()
        )

        # -------------------------
        # Category Diversity
        # -------------------------

        profile[
            "unique_categories"
        ] = (
            df["merchant_category"]
            .nunique()
        )

        return profile

    @staticmethod
    def customer_summary(profile):

        return f"""
Customer Profile

Average Spend:
₹{profile['avg_spend']}

Maximum Spend:
₹{profile['max_spend']}

Monthly Average Spend:
₹{profile['monthly_avg_spend']}

Top Merchant:
{profile['top_merchant']}

Top Category:
{profile['top_category']}

Usual Locations:
{', '.join(profile['usual_locations'])}

Total Transactions:
{profile['txn_count']}
"""