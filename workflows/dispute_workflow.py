"""
Dispute Investigation Workflow

End-to-End Pipeline

Customer History
        ↓
Behaviour Profiling
        ↓
Anomaly Detection
        ↓
Risk Assessment
        ↓
AI Investigation
        ↓
Dashboard Response
"""

from database.db import (
    get_customer_transactions,
    get_dashboard_metrics as load_dashboard_metrics,
)

from services.behaviour_engine import (
    BehaviourEngine
)

from services.anomaly_engine import (
    AnomalyEngine
)

from services.risk_engine import (
    RiskEngine
)

from services.groq_service import (
    GroqInvestigator
)


class DisputeWorkflow:

    @staticmethod
    def get_dashboard_metrics():
        return load_dashboard_metrics()

    @staticmethod
    def run(
            customer_id,
            transaction):

        # ====================================
        # STEP 1
        # LOAD CUSTOMER HISTORY
        # ====================================

        history = (
            get_customer_transactions(
                customer_id
            )
        )

        # ====================================
        # STEP 2
        # BUILD CUSTOMER PROFILE
        # ====================================

        profile = (
            BehaviourEngine
            .build_customer_profile(
                history
            )
        )

        # ====================================
        # STEP 3
        # DETECT ANOMALIES
        # ====================================

        anomaly_report = (
            AnomalyEngine.detect(

                profile,

                history,

                transaction
            )
        )

        # ====================================
        # STEP 4
        # CALCULATE RISK
        # ====================================

        risk_assessment = (
            RiskEngine.assess(
                anomaly_report
            )
        )

        # ====================================
        # STEP 5
        # AI INVESTIGATION
        # ====================================

        investigation_report = (
            GroqInvestigator
            .investigate(

                transaction,

                profile,

                anomaly_report,

                risk_assessment
            )
        )

        # ====================================
        # STEP 6
        # FINAL RESPONSE
        # ====================================

        return {

            "customer_name": (
                history.iloc[0]["customer_name"]
                if not history.empty
                else f"Customer {customer_id}"
            ),

            "transaction": transaction,

            # --------------------
            # Customer Profile
            # --------------------

            "customer_profile":
            profile,

            # --------------------
            # Anomaly Findings
            # --------------------

            "anomaly_report":
            anomaly_report,

            # --------------------
            # Risk Assessment
            # --------------------

            "risk_assessment":
            risk_assessment,

            # --------------------
            # AI Investigation
            # --------------------

            "investigation_report":
            investigation_report
        }

    # ========================================
    # Executive Summary Builder
    # ========================================

    @staticmethod
    def executive_summary(
            result):

        risk = result[
            "risk_assessment"
        ]

        anomaly = result[
            "anomaly_report"
        ]

        return f"""
Executive Fraud Summary

Risk Level:
{risk['risk_level']}

Risk Score:
{risk['risk_score']}

Fraud Probability:
{risk['fraud_probability']}%

Dispute Probability:
{risk['dispute_probability']}%

Key Findings:

Amount Anomaly:
{anomaly['amount_anomaly']}

Amount Ratio:
{anomaly['amount_ratio']}x

Merchant Anomaly:
{anomaly['merchant_anomaly']}

Location Anomaly:
{anomaly['location_anomaly']}

Recommended Priority:

{risk['investigation_priority']}
"""