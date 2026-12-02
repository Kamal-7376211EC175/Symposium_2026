"""
Groq Investigation Service

Uses GPT-OSS to generate:

1. Executive Fraud Narrative
2. Fraud Probability Analysis
3. Dispute Probability Analysis
4. Investigation Summary
5. Recommended Actions
"""

import os

from groq import Groq

from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv(
        "GROQ_API_KEY"
    )
)


class GroqInvestigator:

    MODEL = "openai/gpt-oss-20b"

    # ---------------------------------------
    # Build Investigation Prompt
    # ---------------------------------------

    @staticmethod
    def build_prompt(
            transaction,
            customer_profile,
            anomaly_report,
            risk_assessment):

        return f"""

You are a Senior Banking Fraud Investigator.

Analyze the following transaction.

=====================================
CUSTOMER PROFILE
=====================================

Average Spend:
₹{customer_profile['avg_spend']}

Maximum Spend:
₹{customer_profile['max_spend']}

Monthly Average Spend:
₹{customer_profile['monthly_avg_spend']}

Top Merchant:
{customer_profile['top_merchant']}

Top Category:
{customer_profile['top_category']}

Usual Locations:
{', '.join(customer_profile['usual_locations'])}

Total Transactions:
{customer_profile['txn_count']}

=====================================
CURRENT TRANSACTION
=====================================

Amount:
₹{transaction['amount']}

Merchant:
{transaction['merchant']}

Location:
{transaction['location']}

=====================================
DETECTED ANOMALIES
=====================================

Amount Anomaly:
{anomaly_report['amount_anomaly']}

Amount Ratio:
{anomaly_report['amount_ratio']}x

Merchant Anomaly:
{anomaly_report['merchant_anomaly']}

Location Anomaly:
{anomaly_report['location_anomaly']}

Velocity Risk:
{anomaly_report['velocity_risk']}

Night Transaction:
{anomaly_report['night_risk']}

Merchant Risk Score:
{anomaly_report['merchant_risk']}

=====================================
RISK ENGINE RESULTS
=====================================

Risk Score:
{risk_assessment['risk_score']}

Risk Level:
{risk_assessment['risk_level']}

Fraud Probability:
{risk_assessment['fraud_probability']}%

Dispute Probability:
{risk_assessment['dispute_probability']}%

Investigation Priority:
{risk_assessment['investigation_priority']}

=====================================
TASK
=====================================

Provide:

1. Executive Summary
2. Fraud Assessment
3. Dispute Risk Assessment
4. Key Findings
5. Recommended Actions

Keep response concise and professional.

Return in markdown format.

"""
    # ---------------------------------------
    # Investigation Report
    # ---------------------------------------

    @classmethod
    def investigate(
            cls,
            transaction,
            customer_profile,
            anomaly_report,
            risk_assessment):

        prompt = cls.build_prompt(
            transaction,
            customer_profile,
            anomaly_report,
            risk_assessment
        )

        try:

            response = client.chat.completions.create(

                model=cls.MODEL,

                messages=[
                    {
                        "role": "system",
                        "content": """
You are an expert banking
fraud investigation officer.

Provide concise,
executive-level summaries.
"""
                    },

                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0.2,

                max_tokens=1200
            )

            return (
                response
                .choices[0]
                .message.content
            )

        except Exception as e:

            return f"""
# Investigation Service Error

Unable to generate AI investigation.

Error Details:

{str(e)}
"""