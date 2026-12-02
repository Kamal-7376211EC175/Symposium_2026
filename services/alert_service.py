"""
Customer Communication Agent

Purpose:
Generate customer-facing fraud alerts.

Capabilities:

1. Email Preview
2. SMS Preview
3. Verification Request
4. Recommended Customer Action
"""

from services.groq_service import (
    GroqInvestigator
)


class AlertService:

    # ======================================
    # Default Alerts
    # ======================================

    @staticmethod
    def generate_default_alerts():

        return [

            {
                "customer": "John",

                "amount": "₹89,000",

                "risk": "HIGH",

                "merchant":
                "Luxury Electronics",

                "location":
                "Dubai"
            },

            {
                "customer": "Priya",

                "amount": "₹72,500",

                "risk": "HIGH",

                "merchant":
                "Crypto Exchange",

                "location":
                "Singapore"
            },

            {
                "customer": "Rahul",

                "amount": "₹54,000",

                "risk": "MEDIUM",

                "merchant":
                "Gift Cards",

                "location":
                "Mumbai"
            }
        ]

    # ======================================
    # Email Preview
    # ======================================

    @staticmethod
    def generate_email_preview(

            customer_name,

            amount,

            merchant,

            location,

            risk_level):

        return f"""
### Subject:
Security Alert - Transaction Verification Required

Dear {customer_name},

We detected an unusual transaction
on your card account.

Transaction Details

Amount:
{amount}

Merchant:
{merchant}

Location:
{location}

Risk Level:
{risk_level}

As a precaution, please verify whether
this transaction was authorized by you.

If you recognize this activity,
no further action is required.

If you do not recognize this activity,
please contact our Fraud Prevention Team
immediately.

Thank you,

Fraud Intelligence Center
"""

    # ======================================
    # SMS Preview
    # ======================================

    @staticmethod
    def generate_sms_preview(

            customer_name,

            amount,

            merchant):

        return f"""
ALERT:

Unusual card activity detected.

Amount: {amount}

Merchant: {merchant}

Reply YES if authorized.

Contact Fraud Team if unauthorized.
"""

    # ======================================
    # Action Recommendation
    # ======================================

    @staticmethod
    def recommendation(

            risk_level):

        mapping = {

            "LOW":
            "Continue Monitoring",

            "MEDIUM":
            "Verify Customer",

            "HIGH":
            "Immediate Customer Verification",

            "CRITICAL":
            "Block Transaction and Verify"
        }

        return mapping.get(

            risk_level,

            "Review Required"
        )

    # ======================================
    # Full Preview Package
    # ======================================

    @classmethod
    def generate_customer_alert(

            cls,

            customer_name,

            amount,

            risk_level,

            merchant,

            location,

            transaction_id=None):

        email_preview = (

            cls.generate_email_preview(

                customer_name,

                amount,

                merchant,

                location,

                risk_level
            )
        )

        sms_preview = (

            cls.generate_sms_preview(

                customer_name,

                amount,

                merchant
            )
        )

        recommendation = (

            cls.recommendation(
                risk_level
            )
        )

        return {

            "customer_name":
            customer_name,

            "amount":
            amount,

            "merchant":
            merchant,

            "location":
            location,

            "risk_level":
            risk_level,

            "transaction_id":
            transaction_id,

            "email_preview":
            email_preview,

            "sms_preview":
            sms_preview,

            "recommended_action":
            recommendation,

            "email_sent":
            False
        }

    # ======================================
    # AI Generated Customer Communication
    # ======================================

    @staticmethod
    def generate_ai_notification(

            customer_name,

            workflow_result):

        try:

            risk = workflow_result[
                "risk_assessment"
            ]

            profile = workflow_result[
                "customer_profile"
            ]

            report = workflow_result[
                "investigation_report"
            ]

            return f"""
Customer:
{customer_name}

Risk Level:
{risk['risk_level']}

Fraud Probability:
{risk['fraud_probability']}%

Dispute Probability:
{risk['dispute_probability']}%

AI Investigation Summary:

{report}

Recommended Customer Action:

Please verify the transaction immediately.
"""

        except Exception:

            return """
Unable to generate AI customer notification.
"""