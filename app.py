import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, date
import os

# Page configuration
st.set_page_config(page_title="Sahulat Booking & Operations Tool", page_icon="🏠", layout="wide")

CSV_FILE = "bookings.csv"

# --- Helper Functions with Error Handling ---
def load_data(file_path):
    """CSV file load karta hai aur dates ko standard format mein convert karta hai."""
    try:
        if not os.path.exists(file_path):
            st.error(f"File '{file_path}' nahi mili! Meharbani karke file check karein.")
            return pd.DataFrame()
        df = pd.read_csv(file_path)
        df["quoted_price_pkr"] = pd.to_numeric(df["quoted_price_pkr"], errors="coerce").fillna(0)
        return df
    except Exception as e:
        st.error(f"Data load karne mein error aaya: {e}")
        return pd.DataFrame()

def save_data(df, file_path):
    """Updated data ko wapas CSV file mein save karta hai."""
    try:
        df.to_csv(file_path, index=False)
        return True
    except Exception as e:
        st.error(f"File save karne mein error aaya: {e}")
        return False

def calculate_booking_cost(base_price, hours_before_service, is_urgent=False):
    """Booking cost aur late-cancellation fee calculate karta hai."""
    urgent_fee = 500 if is_urgent else 0
    total_estimated = base_price + urgent_fee
    # Agar service se 2 ghante se kam waqt pehle cancel karein to 20% fee
    if hours_before_service < 2:
        cancellation_fee = round(total_estimated * 0.20, 2)
        policy_note = "Late Cancellation (< 2 hrs): 20% fee lagu hogi."
    else:
        cancellation_fee = 0.0
        policy_note = "Free Cancellation (>= 2 hrs): Koi fee nahi."
    return total_estimated, cancellation_fee, policy_note

# --- Load Dataset ---
df = load_data(CSV_FILE)

# --- Header (Roman Urdu + English) ---
st.title("🏠 Sahulat — Smart Booking Manager & Cost Estimator")
st.markdown("**Rozmarra ki gharelu services ki bookings, cost estimation aur operations dashboard.**")

if df.empty:
    st.warning("Koi data available nahi hai. `bookings.csv` ko isi folder mein rakhein.")
    st.stop()

# --- Sidebar Navigation ---
st.sidebar.header("📌 Menu (Intikhab Karein)")
menu = st.sidebar.radio(
    "Kaam chunein:",
    [
        "1. View & Filter Bookings (Bookings Dekhein)",
        "2. Add New Booking (Nayi Booking Karein)",
        "3. Cost & Cancellation Estimator (Kharcha Andaza)",
        "4. Visual Insights & Charts (3 Charts)"
    ]
)

# ==========================================
# TAB 1: VIEW & FILTER BOOKINGS
# ==========================================
if menu == "1. View & Filter Bookings (Bookings Dekhein)":
    st.subheader("📋 Sahulat Bookings Record")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        selected_area = st.selectbox("Area (Ilaqa) Chunein:", ["All"] + sorted(df["area"].dropna().unique().tolist()))
    with col2:
        selected_status = st.selectbox("Status Chunein:", ["All"] + sorted(df["status"].dropna().unique().tolist()))
    with col3:
        selected_channel = st.selectbox("Channel Chunein:", ["All"] + sorted(df["channel"].dropna().unique().tolist()))

    filtered_df = df.copy()
    if selected_area != "All":
        filtered_df = filtered_df[filtered_df["area"] == selected_area]
    if selected_status != "All":
        filtered_df = filtered_df[filtered_df["status"] == selected_status]
    if selected_channel != "All":
        filtered_df = filtered_df[filtered_df["channel"] == selected_channel]

    # Summary Metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Bookings", f"{len(filtered_df):,}")
    m2.metric("Average Price (PKR)", f"Rs. {filtered_df['quoted_price_pkr'].mean():,.0f}" if len(filtered_df) > 0 else "Rs. 0")
    m3.metric("Total Revenue (PKR)", f"Rs. {filtered_df['quoted_price_pkr'].sum():,.0f}")

    st.dataframe(filtered_df.tail(50), use_container_width=True)

    # Download filtered data (Stretch Goal)
    csv_export = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Report (CSV)",
        data=csv_export,
        file_name="sahulat_filtered_report.csv",
        mime="text/csv"
    )

# ==========================================
# TAB 2: ADD NEW BOOKING (INPUT -> CSV SAVE)
# ==========================================
elif menu == "2. Add New Booking (Nayi Booking Karein)":
    st.subheader("➕ Nayi Service Booking Darj Karein")

    with st.form("booking_form"):
        c1, c2 = st.columns(2)
        with c1:
            customer_id = st.text_input("Customer ID (e.g., C01200)", value="C01200")
            provider_id = st.text_input("Provider ID (e.g., P0050)", value="P0050")
            service_id = st.selectbox("Service ID Chunein", sorted(df["service_id"].unique().tolist()))
            area = st.selectbox("Area (Ilaqa)", sorted(df["area"].unique().tolist()))
        with c2:
            scheduled_date = st.date_input("Scheduled Date (Tareekh)", min_value=date.today())
            status = st.selectbox("Booking Status", ["Pending", "In Progress", "Completed", "Cancelled"])
            channel = st.selectbox("Booking Channel", ["App", "Web", "AI Assistant"])
            price_pkr = st.number_input("Quoted Price (PKR)", min_value=100, max_value=100000, value=2500, step=100)

        submitted = st.form_submit_button("✅ Booking Save Karein")

        if submitted:
            if not customer_id.strip() or not provider_id.strip():
                st.error("Customer ID aur Provider ID khali nahi ho sakte!")
            else:
                # Auto-generate next booking_id
                next_num = len(df) + 1
                new_booking_id = f"B{next_num:06d}"
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                new_row = pd.DataFrame([{
                    "booking_id": new_booking_id,
                    "customer_id": customer_id.strip(),
                    "provider_id": provider_id.strip(),
                    "service_id": service_id,
                    "area": area,
                    "booked_at": now_str,
                    "scheduled_for": str(scheduled_date),
                    "status": status,
                    "quoted_price_pkr": int(price_pkr),
                    "channel": channel
                }])

                updated_df = pd.concat([df, new_row], ignore_index=True)
                if save_data(updated_df, CSV_FILE):
                    st.success(f"Mubarak! Booking **{new_booking_id}** successfully `{CSV_FILE}` mein save ho gayi hai!")
                    st.dataframe(new_row)

# ==========================================
# TAB 3: COST & CANCELLATION ESTIMATOR
# ==========================================
elif menu == "3. Cost & Cancellation Estimator (Kharcha Andaza)":
    st.subheader("🧮 Booking Cost & Late-Cancellation Fee Calculator")

    col1, col2 = st.columns(2)
    with col1:
        est_service = st.selectbox("Service ID:", sorted(df["service_id"].unique().tolist()))
        est_area = st.selectbox("Area:", sorted(df["area"].unique().tolist()))
        # Dataset se real average price nikalna
        subset = df[(df["service_id"] == est_service) & (df["area"] == est_area)]
        avg_rate = int(subset["quoted_price_pkr"].mean()) if not subset.empty else int(df["quoted_price_pkr"].mean())
        st.info(f"Is service aur area ka historical average rate: **Rs. {avg_rate:,}**")

    with col2:
        custom_price = st.number_input("Base Price (PKR):", min_value=100, value=avg_rate, step=50)
        is_urgent = st.checkbox("Urgent / Same-Day Service (+Rs. 500)")
        hours_left = st.slider("Service shuru hone mein kitne ghante baqi hain?", 0, 48, 5)

    total_cost, cancel_fee, note = calculate_booking_cost(custom_price, hours_left, is_urgent)

    st.divider()
    r1, r2 = st.columns(2)
    r1.metric("Estimated Total Cost", f"Rs. {total_cost:,.0f}")
    r2.metric("Cancellation Fee (Agar abhi cancel karein)", f"Rs. {cancel_fee:,.0f}")
    st.caption(f"Policy Note: {note}")

# ==========================================
# TAB 4: 3 CHARTS WITH ONE-LINE INSIGHTS
# ==========================================
elif menu == "4. Visual Insights & Charts (3 Charts)":
    st.subheader("📊 Sahulat Data Charts & Key Insights")

    # Chart 1: Bookings by Area
    st.markdown("### 1. Bookings by Area (Ilaqe ke mutabiq bookings)")
    fig1, ax1 = plt.subplots(figsize=(8, 4))
    area_counts = df["area"].value_counts()
    area_counts.plot(kind="bar", color="#1f77b4", ax=ax1)
    ax1.set_ylabel("Number of Bookings")
    ax1.set_xlabel("Karachi Area")
    plt.xticks(rotation=45, ha="right")
    st.pyplot(fig1)
    st.success(f"**Insight:** Sab se zyada bookings **{area_counts.idxmax()}** ({area_counts.max()} bookings) se aayi hain.")

    # Chart 2: Booking Status Distribution
    st.markdown("### 2. Booking Status Breakdown (Bookings ki haalat)")
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    status_counts = df["status"].value_counts()
    status_counts.plot(kind="barh", color="#2ca02c", ax=ax2)
    ax2.set_xlabel("Count")
    st.pyplot(fig2)
    completed_pct = (status_counts.get("Completed", 0) / len(df)) * 100
    st.success(f"**Insight:** Total bookings mein se **{completed_pct:.1f}%** mukammal (Completed) ho chuki hain.")

    # Chart 3: Channel Usage (App vs Web vs AI Assistant)
    st.markdown("### 3. Bookings by Channel (Kis zariye se booking hui)")
    fig3, ax3 = plt.subplots(figsize=(6, 4))
    channel_counts = df["channel"].value_counts()
    ax3.pie(channel_counts, labels=channel_counts.index, autopct="%1.1f%%", startangle=90, colors=["#ff7f0e", "#1f77b4", "#2ca02c"])
    ax3.axis("equal")
    st.pyplot(fig3)
    st.success(f"**Insight:** **{channel_counts.idxmax()}** sab se zyada istemal hone wala channel hai ({channel_counts.max()} bookings).")