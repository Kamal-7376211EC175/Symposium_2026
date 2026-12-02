"""
Risk Scoring Engine

Input:
- Customer Profile
- Anomaly Report

Output:
- Risk Score
- Risk Level
- Fraud Probability
- Dispute Probability
- Investigation Priority
"""

class RiskEngine:

    # ---------------------------------------
    # Risk Score Calculation
    # ---------------------------------------

    @staticmethod
    def calculate_risk(
            anomaly_report):

        score = 0

        # ----------------------
        # Amount Risk
        # ----------------------

        if anomaly_report[
            "amount_anomaly"
        ]:

            ratio = anomaly_report[
                "amount_ratio"
            ]

            if ratio > 20:

                score += 35

            elif ratio > 10:

                score += 25

            elif ratio > 5:

                score += 15

        # ----------------------
        # Merchant Risk
        # ----------------------

        if anomaly_report[
            "merchant_anomaly"
        ]:

            score += 15

        # ----------------------
        # Geo Risk
        # ----------------------

        if anomaly_report[
            "location_anomaly"
        ]:

            score += 20

        # ----------------------
        # Velocity Risk
        # ----------------------

        if anomaly_report[
            "velocity_risk"
        ]:

            score += 15

        # ----------------------
        # Night Risk
        # ----------------------

        if anomaly_report[
            "night_risk"
        ]:

            score += 10

        # ----------------------
        # Merchant Category Risk
        # ----------------------

        merchant_score = anomaly_report[
            "merchant_risk"
        ]

        if merchant_score >= 90:

            score += 25

        elif merchant_score >= 75:

            score += 20

        elif merchant_score >= 50:

            score += 10

        score = min(score, 100)

        return score

    # ---------------------------------------
    # Risk Band
    # ---------------------------------------

    @staticmethod
    def risk_level(
            risk_score):

        if risk_score >= 80:

            return "CRITICAL"

        if risk_score >= 60:

            return "HIGH"

        if risk_score >= 40:

            return "MEDIUM"

        return "LOW"

    # ---------------------------------------
    # Fraud Probability
    # ---------------------------------------

    @staticmethod
    def fraud_probability(
            risk_score):

        return min(

            99,

            round(
                risk_score * 1.1,
                0
            )
        )

    # ---------------------------------------
    # Dispute Probability
    # ---------------------------------------

    @staticmethod
    def dispute_probability(
            anomaly_report,
            risk_score):

        probability = risk_score

        if anomaly_report[
            "amount_anomaly"
        ]:

            probability += 10

        if anomaly_report[
            "merchant_anomaly"
        ]:

            probability += 5

        if anomaly_report[
            "location_anomaly"
        ]:

            probability += 5

        probability = min(
            probability,
            99
        )

        return round(
            probability,
            0
        )

    # ---------------------------------------
    # Investigation Priority
    # ---------------------------------------

    @staticmethod
    def investigation_priority(
            risk_score):

        if risk_score >= 80:

            return "IMMEDIATE"

        if risk_score >= 60:

            return "HIGH"

        if risk_score >= 40:

            return "NORMAL"

        return "MONITOR"

    # ---------------------------------------
    # Final Assessment
    # ---------------------------------------

    @classmethod
    def assess(
            cls,
            anomaly_report):

        risk_score = cls.calculate_risk(
            anomaly_report
        )

        level = cls.risk_level(
            risk_score
        )

        fraud_probability = (
            cls.fraud_probability(
                risk_score
            )
        )

        dispute_probability = (
            cls.dispute_probability(
                anomaly_report,
                risk_score
            )
        )

        priority = (
            cls.investigation_priority(
                risk_score
            )
        )

        return {

            "risk_score":
            risk_score,

            "risk_level":
            level,

            "fraud_probability":
            fraud_probability,

            "dispute_probability":
            dispute_probability,

            "investigation_priority":
            priority
        }