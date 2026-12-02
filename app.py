import streamlit as st
import pandas as pd
import smtplib
import re

import plotly.express as px
import plotly.graph_objects as go

from database.db import (
    initialize_database,
    get_dashboard_chart_data,
    get_current_transactions,
    get_dispute_cases,
    mark_current_transaction_email_sent,
)
from database.seed_data import (
    seed_transactions,
    seed_current_transactions,
    seed_dispute_cases,
)
from workflows.dispute_workflow import DisputeWorkflow
from services.alert_service import AlertService
from services.email_service import EmailService


if "show_report" not in st.session_state:
    st.session_state.show_report = False

if "workflow_result" not in st.session_state:
    st.session_state.workflow_result = None


st.set_page_config(
    page_title="Fraud Intelligence Center",
    page_icon="🏦",
    layout="wide",
)

initialize_database()
seed_transactions()
seed_current_transactions()
seed_dispute_cases()


with st.sidebar:
    st.title("Transaction Simulator")

    customer_id = st.selectbox(
        "Customer",
        [1, 2, 3, 4, 5],
    )

    amount = st.number_input(
        "Amount",
        value=1000,
    )

    merchant = st.selectbox(
        "Merchant",
        [
            "Amazon",
            "Uber",
            "Swiggy",
            "Luxury Electronics",
            "Crypto Exchange",
            "Gift Cards",
        ],
    )

    location = st.selectbox(
        "Location",
        [
            "Pune",
            "Mumbai",
            "Dubai",
            "Singapore",
            "London",
        ],
    )

    analyze = st.button(
        "🔍 Analyze Transaction",
        use_container_width=True,
    )

    if analyze:
        txn = {
            "amount": amount,
            "merchant": merchant,
            "location": location,
        }

        result = DisputeWorkflow.run(customer_id, txn)

        st.session_state.workflow_result = result
        st.session_state.show_report = True
        st.rerun()


if not st.session_state.show_report:
    st.title("🏦 Fraud Intelligence Center")

    metrics = DisputeWorkflow.get_dashboard_metrics()

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Transactions",
        metrics["transactions_today"],
    )

    c2.metric(
        "High Risk",
        metrics["high_risk_alerts"],
    )

    c3.metric(
        "Fraud Probability",
        f"{metrics['fraud_probability_avg']}%",
    )

    c4.metric(
        "Disputes Prevented",
        (
            metrics["disputes_prevented"]
            if metrics["disputes_prevented"] is not None
            else "Not tracked"
        ),
    )

    c5.metric(
        "Protected Amount",
        (
            metrics["protected_amount"]
            if metrics["protected_amount"] is not None
            else "Not tracked"
        ),
    )

    chart_data = get_dashboard_chart_data()
    left, right = st.columns(2)

    with left:
        fig = px.pie(
            pd.DataFrame(chart_data["risk_distribution"]),
            values="Count",
            names="Risk",
            hole=0.55,
            title="Stored Transaction Risk Distribution",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    with right:
        fig = px.bar(
            pd.DataFrame(chart_data["merchant_risk"]),
            x="Merchant",
            y="Risk",
            color="Risk",
            title="Average Stored Risk Score by Merchant",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    st.subheader("Current Transactions")
    st.caption(
        "Seeded demo activity with risk flags. Email preview and sending "
        "are available only for HIGH and CRITICAL transactions."
    )

    current_transactions = get_current_transactions()
    if current_transactions.empty:
        st.info("There are no current transactions to display.")
    else:
        display_transactions = current_transactions[
            [
                "id",
                "customer_name",
                "merchant",
                "merchant_category",
                "amount",
                "location",
                "transaction_time",
                "risk_score",
                "risk_level",
                "status",
                "email_sent",
            ]
        ].copy()
        risk_icons = {
            "LOW": "🟢",
            "MEDIUM": "🟡",
            "HIGH": "🟠",
            "CRITICAL": "🔴",
        }
        display_transactions["Risk flag"] = display_transactions[
            "risk_level"
        ].map(lambda level: f"{risk_icons.get(level, '')} {level}")
        display_transactions["Email"] = display_transactions[
            "email_sent"
        ].map({0: "Not sent", 1: "Sent"})
        display_transactions = display_transactions.rename(
            columns={
                "id": "Transaction ID",
                "customer_name": "Customer",
                "merchant": "Merchant",
                "merchant_category": "Category",
                "amount": "Amount (₹)",
                "location": "Location",
                "transaction_time": "Transaction time",
                "risk_score": "Risk score",
                "status": "Status",
            }
        )
        display_transactions = display_transactions.drop(
            columns=["risk_level", "email_sent"]
        )
        st.dataframe(
            display_transactions,
            hide_index=True,
            use_container_width=True,
            height=420,
        )

        eligible_transactions = current_transactions[
            current_transactions["risk_level"].isin(["HIGH", "CRITICAL"])
        ]
        if not eligible_transactions.empty:
            st.markdown("#### Customer email actions")
            transaction_by_id = eligible_transactions.set_index("id")

            def format_transaction_option(transaction_id):
                transaction = transaction_by_id.loc[transaction_id]
                return (
                    f"#{transaction_id} · {transaction['customer_name']} · "
                    f"{transaction['risk_level']} · "
                    f"{transaction['merchant']}"
                )

            selected_id = st.selectbox(
                "Select a HIGH or CRITICAL transaction",
                eligible_transactions["id"].tolist(),
                format_func=format_transaction_option,
                key="email_transaction_id",
            )
            selected_transaction = transaction_by_id.loc[selected_id]
            recipient = st.text_input(
                "Customer email address",
                value=selected_transaction["customer_email"],
                key=f"recipient_email_{selected_id}",
            )
            preview_col, send_col = st.columns(2)

            with preview_col:
                preview_clicked = st.button(
                    "Preview email",
                    use_container_width=True,
                    key=f"preview_email_{selected_id}",
                )

            if preview_clicked:
                st.session_state.email_preview_transaction_id = selected_id

            preview_is_current = (
                st.session_state.get("email_preview_transaction_id")
                == selected_id
            )
            email_alert = AlertService.generate_customer_alert(
                customer_name=selected_transaction["customer_name"],
                amount=f"₹{selected_transaction['amount']:,.2f}",
                risk_level=selected_transaction["risk_level"],
                merchant=selected_transaction["merchant"],
                location=selected_transaction["location"],
                transaction_id=selected_id,
            )
            if preview_is_current:
                st.markdown(email_alert["email_preview"])

            already_sent = bool(selected_transaction["email_sent"])
            with send_col:
                send_clicked = st.button(
                    "Send email",
                    use_container_width=True,
                    disabled=not preview_is_current or already_sent,
                    key=f"send_email_{selected_id}",
                )

            if already_sent:
                st.info(
                    f"An email was already sent for transaction #{selected_id}."
                )

            if send_clicked:
                if not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+",
                    recipient.strip(),
                ):
                    st.error("Enter a valid customer email address.")
                else:
                    try:
                        EmailService.send_customer_alert(
                            recipient=recipient.strip(),
                            subject=(
                                "Security Alert - Transaction Verification "
                                "Required"
                            ),
                            body=email_alert["email_preview"],
                        )
                    except (
                        OSError,
                        RuntimeError,
                        ValueError,
                        smtplib.SMTPException,
                    ) as error:
                        st.error(f"Email could not be sent: {error}")
                    else:
                        mark_current_transaction_email_sent(selected_id)
                        st.session_state.email_send_confirmation = (
                            f"Email sent for transaction #{selected_id}."
                        )
                        st.rerun()

            confirmation = st.session_state.pop(
                "email_send_confirmation",
                None,
            )
            if confirmation:
                st.success(confirmation)

    st.subheader("Dispute Cases")
    st.caption(
        "Seeded examples cover common cardholder dispute reasons and "
        "chargeback workflow stages."
    )
    dispute_cases = get_dispute_cases()
    if dispute_cases.empty:
        st.info("There are no dispute cases to display.")
    else:
        dispute_cases = dispute_cases.rename(
            columns={
                "case_id": "Case ID",
                "transaction_id": "Transaction ID",
                "customer_name": "Customer",
                "merchant": "Merchant",
                "amount": "Amount (₹)",
                "dispute_reason": "Dispute reason",
                "case_status": "Case status",
                "evidence_status": "Evidence status",
                "chargeback_stage": "Chargeback stage",
                "response_deadline": "Response deadline",
                "resolution": "Resolution",
            }
        )
        st.dataframe(
            dispute_cases,
            hide_index=True,
            use_container_width=True,
            height=360,
        )

else:
    result = st.session_state.workflow_result

    left, right = st.columns([5, 1])

    with left:
        st.title("🔍 Investigation Workspace")

    with right:
        if st.button("⬅ Dashboard"):
            st.session_state.show_report = False
            st.rerun()

    risk_data = result["risk_assessment"]
    gauge_col, summary_col = st.columns([1, 2])

    with gauge_col:
        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=risk_data["risk_score"],
                gauge={
                    "axis": {
                        "range": [0, 100],
                    }
                },
            )
        )

        gauge.update_layout(
            height=220,
            margin=dict(l=20, r=20, t=20, b=0),
        )

        st.plotly_chart(
            gauge,
            use_container_width=True,
        )

    with summary_col:
        st.metric(
            "Risk Level",
            risk_data["risk_level"],
        )

        fraud_col, dispute_col = st.columns(2)

        fraud_col.metric(
            "Fraud Probability",
            f"{risk_data['fraud_probability']}%",
        )

        dispute_col.metric(
            "Dispute Probability",
            f"{risk_data['dispute_probability']}%",
        )

    overview_tab, investigation_tab, communication_tab = st.tabs(
        ["Overview", "🤖 AI Investigation", "📧 Customer Communication"]
    )

    with overview_tab:
        left, right = st.columns(2)

        with left:
            st.subheader("Customer Profile")

            profile = result["customer_profile"]
            profile_rows = [
                ("Average spend", f"₹{profile['avg_spend']:,.2f}"),
                ("Maximum spend", f"₹{profile['max_spend']:,.2f}"),
                ("Minimum spend", f"₹{profile['min_spend']:,.2f}"),
                ("Monthly average spend", f"₹{profile['monthly_avg_spend']:,.2f}"),
                ("Top merchant", profile.get("top_merchant") or "—"),
                ("Top category", profile.get("top_category") or "—"),
                (
                    "Usual locations",
                    ", ".join(profile.get("usual_locations", [])) or "—",
                ),
                (
                    "Peak transaction hours",
                    ", ".join(
                        f"{hour:02d}:00"
                        for hour in profile.get("peak_hours", [])
                    ) or "—",
                ),
                ("Transactions", profile["txn_count"]),
                ("Unique merchants", profile.get("unique_merchants", 0)),
                ("Unique categories", profile.get("unique_categories", 0)),
            ]

            st.dataframe(
                pd.DataFrame(profile_rows, columns=["Profile", "Value"]),
                hide_index=True,
                use_container_width=True,
            )

        with right:
            st.subheader("Detected Anomalies")

            anomaly = result["anomaly_report"]

            if anomaly["findings"]:
                st.markdown(
                    "\n".join(f"- {finding}" for finding in anomaly["findings"])
                )
            else:
                st.success("No anomalies detected.")

        with st.expander("Executive Summary"):
            st.markdown(DisputeWorkflow.executive_summary(result))

    with investigation_tab:
        st.markdown(result["investigation_report"])

    with communication_tab:
        preview = AlertService.generate_customer_alert(
            customer_name="Customer",
            amount="₹95,000",
            risk_level=risk_data["risk_level"],
            merchant="Luxury Electronics",
            location="Dubai",
        )

        st.markdown(preview["email_preview"])

        st.warning(
            """
Preview Mode Only

No email has been sent.
"""
        )
