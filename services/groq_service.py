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

Write a plain-language response of at most 120 words with exactly these
sections:

### Assessment
One sentence summarizing the risk and the strongest reason.

### Key indicators
Up to three short bullets based only on the supplied data.

### Recommended actions
Up to three specific, concise actions.

Do not repeat all supplied metrics or add unsupported assumptions.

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

Write clear, concise summaries for
banking operations teams.
"""
                    },

                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0.2,

                reasoning_effort="low",

                reasoning_format="hidden",

                max_completion_tokens=1200
            )

            choice = response.choices[0]
            content = choice.message.content
            if not isinstance(content, str) or not content.strip():
                raise RuntimeError(
                    "The AI provider returned no text "
                    f"(finish reason: {choice.finish_reason or 'unknown'})."
                )

            return content.strip()

        except Exception as e:

            return f"""
# Investigation Service Error

Unable to generate AI investigation.

Error Details:

{str(e)}
"""