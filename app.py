
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date
from bills import add_bill, mark_bill_paid, get_dashboard_summary, get_overdue_bills
from storage import load_bills, save_bills, export_summary


# PAGE CONFIGURATION

st.set_page_config(
    page_title="Sahulat | Bill Management",
    layout="wide",
    initial_sidebar_state="expanded"
)


# PREMIUM MIDNIGHT + CHAMPAGNE GOLD THEME

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    --bg: #111827;
    --panel: #1F2937;
    --line: #374151;
    --text: #F5F1E8;
    --muted: #A8B0BC;
    --gold: #D6B878;
    --gold-hover: #E7CC91;
}

.stApp {
    background: var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(17,24,39,0.95);
}

[data-testid="stSidebar"] {
    background: #151E2D;
    border-right: 1px solid #374151;
}

[data-testid="stSidebar"] * {
    color: var(--text);
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif !important;
    color: #F5F1E8 !important;
    letter-spacing: -0.035em;
}

p, label, [data-testid="stCaptionContainer"] {
    color: var(--muted);
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #263448, #1B2636);
    border: 1px solid #455064;
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.15);
}

div[data-testid="stMetricLabel"] {
    color: #C2C8D1;
}

div[data-testid="stMetricValue"] {
    color: #E8D5A6;
    font-family: 'Manrope', sans-serif;
}

.stButton>button,
.stFormSubmitButton>button,
.stDownloadButton>button {
    background: #D6B878;
    color: #151E2D;
    border: 1px solid #E5CA8C;
    border-radius: 10px;
    min-height: 2.7rem;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton>button:hover,
.stFormSubmitButton>button:hover,
.stDownloadButton>button:hover {
    background: #E7CC91;
    border-color: #F0DDAF;
    color: #111827;
    transform: translateY(-1px);
}

div[data-testid="stForm"] {
    background: #1F2937;
    border: 1px solid #455064;
    border-radius: 16px;
    padding: 22px;
}

div[data-baseweb="input"]>div,
div[data-baseweb="select"]>div,
textarea {
    background: #151E2D !important;
    border-color: #455064 !important;
    color: #F5F1E8 !important;
    border-radius: 9px !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #455064;
    border-radius: 12px;
    overflow: hidden;
}

hr {
    border-color: #374151;
}

section[data-testid="stSidebar"] .stRadio label {
    background: #202C3D;
    border: 1px solid #374151;
    border-radius: 10px;
    padding: 9px 12px;
    margin: 5px 0;
    width: 100%;
}

section[data-testid="stSidebar"] .stRadio label:hover {
    border-color: #D6B878;
}

.brand {
    font-family: 'Manrope', sans-serif;
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -0.06em;
    color: #F5F1E8;
}

.brand span {
    color: #D6B878;
}

.eyebrow {
    color: #D6B878;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
}

.hero {
    background: linear-gradient(120deg, #263448, #1B2636 65%, #3A3428);
    border: 1px solid #685C42;
    border-radius: 18px;
    padding: 25px 28px;
    margin-bottom: 22px;
}

.hero p {
    margin-bottom: 0;
}

.stSelectbox label,
.stTextInput label,
.stNumberInput label,
.stDateInput label {
    color: #D6D0C2 !important;
}

[data-testid="stSidebar"] .brand {
    color: #F5F1E8;
}

</style>
""", unsafe_allow_html=True)


# SIDEBAR

st.sidebar.markdown(
    '<div class="brand">SAHULAT<span>.</span></div>',
    unsafe_allow_html=True
)

st.sidebar.caption("BILL MANAGEMENT PLATFORM")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Admin",
        "Add Bill",
        "View Bills",
        "Manage Payments",
        "Analytics"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Organized billing. Clear records.")


# LOAD DATA

try:
    bills_df = load_bills()

    for col in ["due_date", "payment_date"]:
        if col in bills_df.columns:
            bills_df[col] = pd.to_datetime(
                bills_df[col],
                errors="coerce"
            )

except (OSError, ValueError, pd.errors.ParserError) as exc:
    st.error(f"Could not load bill records: {exc}")
    bills_df = pd.DataFrame()


# HELPER FUNCTIONS

def refresh_data():
    st.cache_data.clear()
    st.rerun()


def show_table(df):

    cols = [
        "bill_id",
        "direction",
        "person_name",
        "person_id",
        "category",
        "provider",
        "billing_month",
        "amount",
        "due_date",
        "status",
        "payment_date"
    ]

    view = df[
        [c for c in cols if c in df.columns]
    ].rename(columns={
        "bill_id": "Bill ID",
        "direction": "Direction",
        "person_name": "Person name",
        "person_id": "Person ID",
        "category": "Category",
        "provider": "Provider",
        "billing_month": "Billing month",
        "amount": "Amount (PKR)",
        "due_date": "Due date",
        "status": "Status",
        "payment_date": "Payment date"
    })

    st.dataframe(
        view,
        use_container_width=True,
        hide_index=True
    )


# DASHBOARD SUMMARY

summary = get_dashboard_summary(bills_df)


# DASHBOARD

if page == "Dashboard":

    st.markdown(
        '<div class="hero"><div class="eyebrow">OVERVIEW</div>'
        '<h1>Good day.</h1>'
        '<p>Your billing activity, organized in one place. Review payments, track outstanding bills and stay up to date.</p></div>',
        unsafe_allow_html=True
    )

    a, b, c, d = st.columns(4)

    a.metric("Total bills", summary["total_bills"])
    b.metric("Total amount", f"PKR {summary['total_amount']:,.0f}")
    c.metric("Paid bills", summary["paid_bills"])
    d.metric("Unpaid bills", summary["pending_bills"])

    e, f = st.columns(2)

    e.metric("Overdue bills", summary["overdue_bills"])
    f.metric(
        "Outstanding amount",
        f"PKR {summary['outstanding_amount']:,.0f}"
    )

    st.subheader("Recent billing activity")

    if bills_df.empty:
        st.info("No bill records yet. Add a bill to start tracking activity.")

    else:
        show_table(
            bills_df.sort_values(
                "created_at",
                ascending=False
            ).head(8)
        )


# ADMIN

elif page == "Admin":

    st.markdown(
        '<div class="eyebrow">ADMINISTRATION</div>',
        unsafe_allow_html=True
    )

    st.title("Admin overview")

    st.write(
        "A consolidated view of sent and received bills, contact records and payment status."
    )

    if bills_df.empty:
        st.info("There are no records to administer yet.")

    else:

        sent = bills_df[
            bills_df.direction == "Sent to person"
        ]

        received = bills_df[
            bills_df.direction == "Received from person"
        ]

        x, y, z = st.columns(3)

        x.metric("Bills sent", len(sent))
        y.metric("Bills received", len(received))

        z.metric(
            "Unique contacts",
            bills_df["person_id"].replace("", pd.NA).nunique()
        )

        st.subheader("Unpaid by person")

        unpaid = bills_df[bills_df.status != "Paid"]

        if unpaid.empty:

            st.success("All recorded bills are paid.")

        else:

            grouped = unpaid.groupby(
                ["person_name", "person_id", "direction"],
                dropna=False
            ).agg(
                unpaid_bills=("bill_id", "count"),
                outstanding=("amount", "sum")
            ).reset_index()

            grouped["outstanding"] = grouped.outstanding.map(
                lambda v: f"PKR {v:,.2f}"
            )

            st.dataframe(
                grouped.rename(columns={
                    "person_name": "Person",
                    "person_id": "Person ID",
                    "direction": "Direction",
                    "unpaid_bills": "Unpaid bills",
                    "outstanding": "Outstanding"
                }),
                use_container_width=True,
                hide_index=True
            )

        st.subheader("All contact-linked records")
        show_table(bills_df)


# ADD BILL

elif page == "Add Bill":

    st.markdown(
        '<div class="eyebrow">BILL ENTRY</div>',
        unsafe_allow_html=True
    )

    st.title("Add a bill")

    st.write(
        "Record the person's identity, bill direction and payment details."
    )

    with st.form("add_bill_form", clear_on_submit=True):

        st.subheader("Person details")

        p1, p2 = st.columns(2)

        person_name = p1.text_input(
            "Person name",
            placeholder="Enter full name"
        )

        person_id = p2.text_input(
            "Person ID",
            placeholder="Enter unique ID"
        )

        direction = st.selectbox(
            "Bill direction",
            ["Sent to person", "Received from person"]
        )

        st.divider()
        st.subheader("Bill details")

        left, right = st.columns(2)

        category = left.selectbox(
            "Bill category",
            ["Electricity", "Gas", "Water", "Internet", "Mobile", "Other"]
        )

        provider = right.text_input(
            "Provider / company",
            placeholder="e.g. K-Electric"
        )

        billing_month = left.text_input(
            "Billing month",
            placeholder="e.g. December 2026"
        )

        amount = right.number_input(
            "Amount (PKR)",
            min_value=0.01,
            step=100.0,
            format="%.2f"
        )

        due_date = left.date_input(
            "Due date",
            value=date.today()
        )

        status = right.selectbox(
            "Payment status",
            ["Unpaid", "Paid"]
        )

        payment_date = (
            st.date_input("Payment date", value=date.today())
            if status == "Paid"
            else None
        )

        submitted = st.form_submit_button(
            "Save bill record",
            use_container_width=True
        )

    if submitted:

        try:

            save_bills(
                add_bill(
                    bills_df,
                    category,
                    provider,
                    billing_month,
                    amount,
                    due_date,
                    status,
                    payment_date,
                    person_name=person_name,
                    person_id=person_id,
                    direction=direction
                )
            )

            st.success("Bill record saved.")
            refresh_data()

        except (ValueError, OSError) as exc:
            st.error(str(exc))


# VIEW BILLS

elif page == "View Bills":

    st.markdown(
        '<div class="eyebrow">RECORDS</div>',
        unsafe_allow_html=True
    )

    st.title("View bills")

    if bills_df.empty:

        st.info("No bill records found.")

    else:

        f1, f2, f3 = st.columns(3)

        names = ["All"] + sorted(
            bills_df.person_name.dropna().astype(str).unique().tolist()
        )

        person_filter = f1.selectbox(
            "Filter by person",
            names
        )

        status_filter = f2.selectbox(
            "Filter by payment status",
            ["All", "Paid", "Unpaid"]
        )

        direction_filter = f3.selectbox(
            "Filter by direction",
            ["All", "Sent to person", "Received from person"]
        )

        view = bills_df.copy()

        if person_filter != "All":
            view = view[view.person_name == person_filter]

        if status_filter != "All":
            view = view[view.status == status_filter]

        if direction_filter != "All":
            view = view[view.direction == direction_filter]

        show_table(view)

        st.caption(
            f"Showing {len(view)} of {len(bills_df)} records."
        )

        st.download_button(
            "Export visible records",
            view.to_csv(index=False).encode("utf-8"),
            "sahulat_bills.csv",
            "text/csv"
        )


# MANAGE PAYMENTS

elif page == "Manage Payments":

    st.markdown(
        '<div class="eyebrow">PAYMENT CONTROL</div>',
        unsafe_allow_html=True
    )

    st.title("Manage payments")

    unpaid = (
        bills_df[bills_df.status != "Paid"]
        if not bills_df.empty
        else bills_df
    )

    if unpaid.empty:

        st.success("There are no unpaid bills to update.")

    else:

        options = {
            f"{r.bill_id} | {r.person_name} ({r.person_id}) | {r.direction} | PKR {float(r.amount):,.2f}": r.bill_id
            for r in unpaid.itertuples()
        }

        selected = st.selectbox(
            "Select unpaid bill",
            list(options.keys())
        )

        paid_on = st.date_input(
            "Payment date",
            value=date.today()
        )

        if st.button("Mark as paid", use_container_width=True):

            try:

                paid_on = pd.to_datetime(paid_on)

                updated_df = mark_bill_paid(
                    bills_df.copy(),
                    options[selected],
                    paid_on
                )

                updated_df["payment_date"] = pd.to_datetime(
                    updated_df["payment_date"],
                    errors="coerce"
                )

                save_bills(updated_df)

                st.success("Payment status updated.")
                refresh_data()

            except (ValueError, OSError, TypeError) as exc:

                st.error(f"Could not update payment: {exc}")

    st.subheader("Overdue bills")

    overdue = get_overdue_bills(bills_df)

    if overdue.empty:

        st.info("No overdue unpaid bills.")

    else:

        show_table(overdue)


# ANALYTICS

elif page == "Analytics":

    st.markdown(
        '<div class="eyebrow">REPORTING</div>',
        unsafe_allow_html=True
    )

    st.title("Expense analytics")

    if bills_df.empty:

        st.info("Add bills to view analytics.")

    else:

        chart = bills_df.copy()

        chart["amount"] = pd.to_numeric(
            chart.amount,
            errors="coerce"
        ).fillna(0)

        l, r = st.columns(2)

        # CATEGORY CHART

        by_cat = chart.groupby(
            "category",
            as_index=False
        ).amount.sum()

        fig1 = px.bar(
            by_cat,
            x="category",
            y="amount",
            title="Amount by category",
            color_discrete_sequence=["#D6B878"],
            template="plotly_dark"
        )

        fig1.update_layout(
            paper_bgcolor="#1F2937",
            plot_bgcolor="#1F2937",
            font_color="#F5F1E8"
        )

        l.plotly_chart(
            fig1,
            use_container_width=True
        )

        # PAYMENT STATUS CHART

        by_status = chart.groupby(
            "status",
            as_index=False
        ).amount.sum()

        fig2 = px.pie(
            by_status,
            names="status",
            values="amount",
            title="Paid vs unpaid",
            color_discrete_sequence=["#D6B878", "#526780"],
            template="plotly_dark"
        )

        fig2.update_layout(
            paper_bgcolor="#1F2937",
            font_color="#F5F1E8"
        )

        r.plotly_chart(
            fig2,
            use_container_width=True
        )

        # BILL DIRECTION CHART

        by_direction = chart.groupby(
            "direction",
            as_index=False
        ).amount.sum()

        fig3 = px.bar(
            by_direction,
            x="direction",
            y="amount",
            title="Sent vs received bills",
            color_discrete_sequence=["#D6B878"],
            template="plotly_dark"
        )

        fig3.update_layout(
            paper_bgcolor="#1F2937",
            plot_bgcolor="#1F2937",
            font_color="#F5F1E8"
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

        # EXPORT SUMMARY

        st.download_button(
            "Download summary CSV",
            export_summary(chart).to_csv(index=False).encode("utf-8"),
            "sahulat_monthly_summary.csv",
            "text/csv"
        )
