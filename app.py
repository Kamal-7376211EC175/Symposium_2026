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
    mark_current_transaction_email_sent,
)
from database.seed_data import (
    seed_transactions,
    seed_current_transactions,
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

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(ellipse at 85% 0%, #fff1f2 0, transparent 30%),
            #f7f8fc;
    }
    [data-testid="stSidebar"] {
        background: #111827;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: #f9fafb;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="input"] > div {
        background: #ffffff;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] *,
    [data-testid="stSidebar"] input {
        color: #111827 !important;
    }
    [data-baseweb="popover"] [role="option"] {
        color: #111827;
    }
    [data-testid="stSidebar"] .stButton > button {
        background: #dc2626;
        border: 1px solid #dc2626;
        color: #ffffff;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
        position: sticky;
        bottom: 0.5rem;
        z-index: 10;
    }
    [data-testid="stMetric"] {
        padding: 1rem 1.1rem;
        background: #ffffff;
        border: 1px solid #e8eaf0;
        border-radius: 14px;
        box-shadow: 0 4px 16px rgba(17, 24, 39, 0.04);
    }
    [data-testid="stMetricLabel"] {
        color: #667085;
    }
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: transform 120ms ease, box-shadow 120ms ease;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 5px 14px rgba(17, 24, 39, 0.12);
    }
    [data-testid="stDataFrame"] {
        border: 1px solid #e8eaf0;
        border-radius: 12px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

initialize_database()
seed_transactions()
seed_current_transactions()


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
        type="primary",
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
    st.caption("Live transaction monitoring and dispute operations")

    metrics = DisputeWorkflow.get_dashboard_metrics()

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Transactions Today",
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
        risk_icons = {
            "LOW": "🟢",
            "MEDIUM": "🟡",
            "HIGH": "🟠",
            "CRITICAL": "🔴",
        }
        st.markdown("#### Transactions · Email action")
        st.caption(
            "Email actions are available only for HIGH and CRITICAL "
            "transactions."
        )
        with st.container(height=420, border=True):
            column_widths = [1.35, 1.35, 1.2, 1.2, 1.25]
            headers = st.columns(column_widths)
            for column, heading in zip(
                headers,
                (
                    "Transaction / customer",
                    "Merchant / category",
                    "Amount / location",
                    "Risk / status",
                    "Email action",
                ),
            ):
                column.markdown(f"**{heading}**")
            st.divider()

            for transaction in current_transactions.itertuples(index=False):
                transaction_id = transaction.id
                row = st.columns(column_widths)
                row[0].markdown(
                    f"**#{transaction_id}**  \n{transaction.customer_name}"
                )
                row[1].markdown(
                    f"{transaction.merchant}  \n"
                    f"{transaction.merchant_category}"
                )
                row[2].markdown(
                    f"**₹{transaction.amount:,.2f}**  \n"
                    f"{transaction.location}"
                )
                row[3].markdown(
                    f"{risk_icons.get(transaction.risk_level, '')} "
                    f"**{transaction.risk_level}**  \n"
                    f"{transaction.status}"
                )
                st.caption(
                    f"Risk score {transaction.risk_score} · "
                    f"{transaction.transaction_time} · "
                    f"Email {'Sent' if transaction.email_sent else 'Not sent'}"
                )

                if transaction.risk_level in ("HIGH", "CRITICAL"):
                    preview_clicked = row[4].button(
                        "Email customer",
                        use_container_width=True,
                        key=f"email_customer_{transaction_id}",
                    )

                    if preview_clicked:
                        st.session_state.email_preview_transaction_id = (
                            transaction_id
                        )

                    if (
                        st.session_state.get("email_preview_transaction_id")
                        == transaction_id
                    ):
                        email_alert = AlertService.generate_customer_alert(
                            customer_name=transaction.customer_name,
                            amount=f"₹{transaction.amount:,.2f}",
                            risk_level=transaction.risk_level,
                            merchant=transaction.merchant,
                            location=transaction.location,
                            transaction_id=transaction_id,
                        )
                        st.markdown(email_alert["email_preview"])
                        recipient = st.text_input(
                            "Customer email address",
                            value=transaction.customer_email,
                            key=f"recipient_email_{transaction_id}",
                        )
                        already_sent = bool(transaction.email_sent)
                        if already_sent:
                            st.info(
                                f"An email was already sent for transaction "
                                f"#{transaction_id}."
                            )

                        send_clicked = st.button(
                            "Send email",
                            disabled=already_sent,
                            key=f"send_email_{transaction_id}",
                        )
                        if send_clicked:
                            if not re.fullmatch(
                                r"[^@\s]+@[^@\s]+\.[^@\s]+",
                                recipient.strip(),
                            ):
                                st.error(
                                    "Enter a valid customer email address."
                                )
                            else:
                                try:
                                    EmailService.send_customer_alert(
                                        recipient=recipient.strip(),
                                        subject=(
                                            "Security Alert - Transaction "
                                            "Verification Required"
                                        ),
                                        body=email_alert["email_preview"],
                                    )
                                except (
                                    OSError,
                                    RuntimeError,
                                    ValueError,
                                    smtplib.SMTPException,
                                ) as error:
                                    st.error(
                                        f"Email could not be sent: {error}"
                                    )
                                else:
                                    mark_current_transaction_email_sent(
                                        transaction_id
                                    )
                                    st.session_state.email_send_confirmation = (
                                        f"Email sent for transaction "
                                        f"#{transaction_id}."
                                    )
                                    st.rerun()
                else:
                    row[4].caption("—")

                st.divider()

        confirmation = st.session_state.pop(
            "email_send_confirmation",
            None,
        )
        if confirmation:
            st.success(confirmation)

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
        ["Overview", "🤖 AI Summary", "📧 Customer Communication"]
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

            profile_table = pd.DataFrame(
                profile_rows,
                columns=["Profile", "Value"],
            ).astype(str)
            st.dataframe(
                profile_table,
                hide_index=True,
                use_container_width=True,
            )

        with right:
            with st.container(border=True):
                st.subheader("Detected Anomalies")

                anomaly = result["anomaly_report"]
                findings = [
                    " ".join(finding.split())
                    for finding in anomaly["findings"]
                ]

                if findings:
                    st.warning(f"{len(findings)} risk indicators detected.")
                    st.markdown(
                        "\n".join(f"- {finding}" for finding in findings)
                    )
                else:
                    st.success("No anomalies detected.")

        with st.expander("Executive Summary"):
            st.markdown(DisputeWorkflow.executive_summary(result))

    with investigation_tab:
        st.subheader("Risk assessment")
        risk_summary_cols = st.columns(3)
        risk_summary_cols[0].metric(
            "Risk level",
            risk_data["risk_level"],
        )
        risk_summary_cols[1].metric(
            "Fraud probability",
            f"{risk_data['fraud_probability']}%",
        )
        risk_summary_cols[2].metric(
            "Dispute probability",
            f"{risk_data['dispute_probability']}%",
        )

        st.info(
            f"**Priority:** {risk_data['investigation_priority']}. "
            f"**Risk score:** {risk_data['risk_score']}/100."
        )

        anomaly = result["anomaly_report"]
        findings = [
            " ".join(finding.split())
            for finding in anomaly["findings"]
        ]
        with st.container(border=True):
            st.markdown("#### Key indicators")
            if findings:
                st.markdown(
                    "\n".join(f"- {finding}" for finding in findings[:3])
                )
            else:
                st.success("No notable indicators were detected.")

        with st.expander("Full AI investigation", expanded=False):
            investigation_report = result.get("investigation_report")
            if (
                isinstance(investigation_report, str)
                and investigation_report.strip()
            ):
                st.markdown(investigation_report)
            else:
                st.warning(
                    "The AI service returned an empty investigation. "
                    "Return to the dashboard and analyze the transaction "
                    "again to retry."
                )

    with communication_tab:
        if "transaction" not in result or "customer_name" not in result:
            st.info(
                "This investigation was created before transaction details "
                "were saved. Return to the dashboard and analyze the "
                "transaction again to generate an accurate communication "
                "preview."
            )
        else:
            transaction = result["transaction"]
            preview = AlertService.generate_customer_alert(
                customer_name=result["customer_name"],
                amount=f"₹{transaction['amount']:,.2f}",
                risk_level=risk_data["risk_level"],
                merchant=transaction["merchant"],
                location=transaction["location"],
            )

            st.markdown(preview["email_preview"])

            st.warning(
                """
Preview Mode Only

No email has been sent.
"""
            )
