
import streamlit as st
import requests
import pandas as pd
import random
import time
from datetime import datetime, timedelta
import plotly.express as px
import json

API_KEY = "17d1f7c1b9eb37926f725d5c132b5d00"

st.set_page_config(
    page_title="✈️ SkyBook - Flight Booking",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown('''
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .price-badge {
        background: #10b981;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .info-box {
        background: #f0f9ff;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #3b82f6;
        margin: 1rem 0;
    }
    .stButton>button {
        border-radius: 8px;
    }
</style>
''', unsafe_allow_html=True)

# Initialize session state
if 'bookings' not in st.session_state:
    st.session_state.bookings = []
if 'search_results' not in st.session_state:
    st.session_state.search_results = None
if 'selected_flight' not in st.session_state:
    st.session_state.selected_flight = None
if 'passenger_data' not in st.session_state:
    st.session_state.passenger_data = {}
if 'search_params' not in st.session_state:
    st.session_state.search_params = {}

st.markdown('<div class="main-header"><h1>✈️ SkyBook Flight Booking Platform</h1><p>Book your next adventure with confidence</p></div>', unsafe_allow_html=True)

airports = {
    "DEL": "Delhi - Indira Gandhi International",
    "BOM": "Mumbai - Chhatrapati Shivaji Maharaj International",
    "BLR": "Bangalore - Kempegowda International",
    "MAA": "Chennai International",
    "CCU": "Kolkata - Netaji Subhas Chandra Bose International",
    "HYD": "Hyderabad - Rajiv Gandhi International",
    "GOI": "Goa - Dabolim Airport",
    "COK": "Kochi - Cochin International",
    "DXB": "Dubai International",
    "SIN": "Singapore - Changi Airport",
    "BKK": "Bangkok - Suvarnabhumi Airport",
    "LHR": "London - Heathrow",
    "JFK": "New York - John F. Kennedy International"
}

airport_list = [f"{code} – {name}" for code, name in airports.items()]

def extract_iata(selection):
    if "–" in selection:
        return selection.split("–")[0].strip()
    return selection.strip()

# Sidebar
st.sidebar.header("🔍 Search Flights")
trip_type = st.sidebar.radio("Trip Type", ["One Way", "Round Trip"], horizontal=True)

col1, col2 = st.sidebar.columns(2)
with col1:
    origin_display = st.selectbox("From", airport_list, index=0, key="origin_select")
with col2:
    destination_display = st.selectbox("To", airport_list, index=8, key="dest_select")

origin = extract_iata(origin_display)
destination = extract_iata(destination_display)

# Date and Time with better UI
st.sidebar.markdown("### 📅 Departure")
departure_date = st.sidebar.date_input("Date", datetime.now() + timedelta(days=7), key="dep_date")
departure_time = st.sidebar.time_input("Time ⏰", value=datetime.strptime("09:00", "%H:%M").time(), key="dep_time")

if trip_type == "Round Trip":
    st.sidebar.markdown("### 📅 Return")
    return_date = st.sidebar.date_input("Date", datetime.now() + timedelta(days=14), key="ret_date")
    return_time = st.sidebar.time_input("Time ⏰", value=datetime.strptime("18:00", "%H:%M").time(), key="ret_time")

# Passengers
st.sidebar.markdown("### 👥 Passengers")
col1, col2, col3 = st.sidebar.columns(3)
with col1:
    adults = st.number_input("Adults", 1, 9, 1, key="adults")
with col2:
    children = st.number_input("Children", 0, 9, 0, key="children")
with col3:
    infants = st.number_input("Infants", 0, 9, 0, key="infants")

travel_class = st.sidebar.selectbox("Class", ["Economy", "Premium Economy", "Business", "First Class"], key="class")

st.sidebar.markdown("### ✨ Filters")
price_range = st.sidebar.slider("Price Range (INR)", 0, 100000, (0, 100000), key="price_range")
airlines_filter = st.sidebar.multiselect("Airlines", ["All", "IndiGo", "Air India", "Vistara", "SpiceJet", "Emirates"], key="airlines")

search_clicked = st.sidebar.button("🔎 Search Flights", type="primary", use_container_width=True, key="search_btn")

if origin == destination:
    st.sidebar.error("⚠️ Origin and destination must be different")

# Main tabs
tab1, tab2, tab3 = st.tabs(["🛫 Flights", "🎫 My Bookings", "ℹ️ Travel Info"])

with tab1:
    # Handle search
    if search_clicked and origin != destination:
        with st.spinner("🔍 Searching for best flights..."):
            time.sleep(1)

            # Store search parameters
            st.session_state.search_params = {
                'origin': origin,
                'destination': destination,
                'departure_date': departure_date,
                'departure_time': departure_time,
                'adults': adults,
                'children': children,
                'infants': infants,
                'travel_class': travel_class
            }

            airlines_demo = ["IndiGo", "Air India", "Vistara", "SpiceJet", "Emirates", "Singapore Airlines"]
            flights = []

            for i in range(12):
                airline = random.choice(airlines_demo)
                flight_num = f"{airline[:2].upper()}{random.randint(100,999)}"

                # Generate flights based on selected time
                hour_offset = random.randint(-3, 8)
                dep_datetime = datetime.combine(departure_date, departure_time) + timedelta(hours=hour_offset)

                duration_hours = random.randint(2, 12)
                arr_datetime = dep_datetime + timedelta(hours=duration_hours, minutes=random.randint(0, 59))

                base_price = random.randint(5000, 40000)
                if travel_class == "Premium Economy":
                    base_price = int(base_price * 1.5)
                elif travel_class == "Business":
                    base_price = int(base_price * 3)
                elif travel_class == "First Class":
                    base_price = int(base_price * 5)

                flights.append({
                    "airline": {"name": airline},
                    "flight": {"iata": flight_num},
                    "departure": {
                        "airport": origin,
                        "scheduled": dep_datetime.isoformat(),
                        "terminal": str(random.randint(1,3))
                    },
                    "arrival": {
                        "airport": destination,
                        "scheduled": arr_datetime.isoformat(),
                        "terminal": str(random.randint(1,3))
                    },
                    "price": base_price,
                    "seats_available": random.randint(10, 150),
                    "stops": random.choice([0, 0, 0, 1]),
                    "aircraft": random.choice(["Boeing 737", "Airbus A320", "Boeing 777"]),
                    "baggage": "15 KG" if travel_class == "Economy" else "25 KG",
                    "refundable": random.choice([True, False])
                })

            st.session_state.search_results = flights

    # Display results
    if st.session_state.search_results and not st.session_state.selected_flight:
        flights = st.session_state.search_results
        params = st.session_state.search_params

        st.subheader(f"✈️ Available Flights: {airports[params['origin']]} → {airports[params['destination']]}")
        st.caption(f"📅 {params['departure_date'].strftime('%b %d, %Y')} at {params['departure_time'].strftime('%I:%M %p')} • {params['adults'] + params['children'] + params['infants']} Passengers • {params['travel_class']}")

        flights.sort(key=lambda x: x.get("price", 10000))

        displayed = 0
        for idx, flight in enumerate(flights):
            airline = flight["airline"]["name"]
            price = flight["price"]

            if price < price_range[0] or price > price_range[1]:
                continue
            if airlines_filter and "All" not in airlines_filter and airline not in airlines_filter:
                continue

            displayed += 1
            flight_num = flight["flight"]["iata"]
            dep_time = datetime.fromisoformat(flight["departure"]["scheduled"])
            arr_time = datetime.fromisoformat(flight["arrival"]["scheduled"])
            duration = arr_time - dep_time
            duration_str = f"{duration.seconds // 3600}h {(duration.seconds % 3600) // 60}m"

            with st.container():
                col1, col2, col3, col4 = st.columns([3, 2, 2, 2])

                with col1:
                    st.markdown(f"**{airline}** • {flight_num}")
                    st.caption(f"{flight['aircraft']}")
                    if flight['stops'] == 0:
                        st.markdown("🟢 **Non-stop**")
                    else:
                        st.markdown(f"🟡 **{flight['stops']} Stop**")

                with col2:
                    st.markdown(f"**{dep_time.strftime('%I:%M %p')}** → **{arr_time.strftime('%I:%M %p')}**")
                    st.caption(f"📅 {dep_time.strftime('%b %d, %Y')}")
                    st.caption(f"⏱️ {duration_str}")

                with col3:
                    st.markdown(f"<span class='price-badge'>₹{price:,}</span>", unsafe_allow_html=True)
                    st.caption(f"💼 {flight['baggage']}")
                    st.caption(f"{flight['seats_available']} seats left")

                with col4:
                    if st.button("Book Now →", key=f"book_btn_{idx}", type="primary", use_container_width=True):
                        st.session_state.selected_flight = flight
                        st.rerun()

                    with st.expander("✈️ Details"):
                        st.write(f"Terminal: {flight['departure']['terminal']}")
                        if flight['refundable']:
                            st.write("✅ Refundable")
                        else:
                            st.write("❌ Non-refundable")

                st.divider()

        if displayed == 0:
            st.warning("❌ No flights match your filters")
        else:
            st.success(f"✅ Showing {displayed} flights")

    # Passenger details page
    elif st.session_state.selected_flight and 'show_payment' not in st.session_state:
        flight = st.session_state.selected_flight
        params = st.session_state.search_params

        st.subheader("✈️ Enter Passenger Details")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("### 👤 Passenger Information")

            all_filled = True
            passenger_names = []

            for i in range(params['adults']):
                st.markdown(f"**Adult Passenger {i+1}**")
                col_a, col_b = st.columns(2)
                with col_a:
                    fname = st.text_input(f"First Name*", key=f"fname_{i}", placeholder="John")
                    if not fname:
                        all_filled = False
                with col_b:
                    lname = st.text_input(f"Last Name*", key=f"lname_{i}", placeholder="Doe")
                    if not lname:
                        all_filled = False
                passenger_names.append((fname, lname))
                st.markdown("---")

            st.markdown("### 📧 Contact Information")
            col_a, col_b = st.columns(2)
            with col_a:
                email = st.text_input("Email Address*", placeholder="john@example.com", key="email_input")
                if not email:
                    all_filled = False
            with col_b:
                phone = st.text_input("Phone Number*", placeholder="+91 98765 43210", key="phone_input")
                if not phone:
                    all_filled = False

            st.markdown("---")
            col_btn1, col_btn2 = st.columns(2)

            with col_btn1:
                if st.button("💳 Proceed to Payment", type="primary", use_container_width=True, key="proceed_payment"):
                    if all_filled:
                        st.session_state.passenger_data = {
                            'email': email,
                            'phone': phone,
                            'names': passenger_names
                        }
                        st.session_state.show_payment = True
                        st.rerun()
                    else:
                        st.error("⚠️ Please fill all required fields marked with *")

            with col_btn2:
                if st.button("← Back to Flights", use_container_width=True, key="back_to_flights"):
                    st.session_state.selected_flight = None
                    st.rerun()

        with col2:
            st.markdown("### 📋 Booking Summary")
            st.markdown(f"**Flight:** {flight['flight']['iata']}")
            st.markdown(f"**Airline:** {flight['airline']['name']}")
            st.markdown(f"**Route:** {params['origin']} → {params['destination']}")

            dep_time = datetime.fromisoformat(flight["departure"]["scheduled"])
            arr_time = datetime.fromisoformat(flight["arrival"]["scheduled"])

            st.markdown(f"**Departure:** {dep_time.strftime('%b %d, %I:%M %p')}")
            st.markdown(f"**Arrival:** {arr_time.strftime('%b %d, %I:%M %p')}")
            st.markdown(f"**Class:** {params['travel_class']}")

            price = flight["price"]
            base_fare = price * (params['adults'] + params['children'])
            taxes = int(base_fare * 0.12)
            total = base_fare + taxes + 300

            st.markdown("---")
            st.markdown(f"Base Fare: ₹{base_fare:,}")
            st.markdown(f"Taxes & Fees: ₹{taxes:,}")
            st.markdown(f"Convenience: ₹300")
            st.markdown(f"### **Total: ₹{total:,}**")

    # Payment page
    elif 'show_payment' in st.session_state and st.session_state.show_payment:
        flight = st.session_state.selected_flight
        params = st.session_state.search_params

        st.subheader("💳 Complete Your Payment")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("### 💰 Select Payment Method")

            payment_method = st.radio(
                "Choose your payment option:",
                ["💳 Credit/Debit Card", "📱 UPI", "🏦 Net Banking", "💵 Wallets"],
                horizontal=True,
                key="payment_method"
            )

            st.markdown("---")

            price = flight["price"]
            base_fare = price * (params['adults'] + params['children'])
            taxes = int(base_fare * 0.12)
            total = base_fare + taxes + 300

            # Card Payment
            if payment_method == "💳 Credit/Debit Card":
                st.markdown("#### 💳 Card Details")
                card_number = st.text_input("Card Number", placeholder="1234 5678 9012 3456", max_chars=16, key="card_num")

                col_a, col_b = st.columns(2)
                with col_a:
                    card_name = st.text_input("Cardholder Name", placeholder="JOHN DOE", key="card_name")
                with col_b:
                    expiry = st.text_input("Expiry (MM/YY)", placeholder="12/25", max_chars=5, key="card_exp")

                cvv = st.text_input("CVV", placeholder="123", type="password", max_chars=3, key="card_cvv")

                st.markdown("---")
                col_p1, col_p2 = st.columns(2)

                with col_p1:
                    if st.button("✅ Pay ₹{:,}".format(total), type="primary", use_container_width=True, key="pay_card"):
                        if card_number and card_name and expiry and cvv:
                            with st.spinner("Processing payment..."):
                                time.sleep(2)
                                booking_id = f"SB{random.randint(100000,999999)}"
                                st.session_state.bookings.append({
                                    "booking_id": booking_id,
                                    "flight": flight,
                                    "passengers": params['adults'] + params['children'] + params['infants'],
                                    "email": st.session_state.passenger_data.get('email'),
                                    "phone": st.session_state.passenger_data.get('phone'),
                                    "amount": total,
                                    "payment_method": "Credit/Debit Card",
                                    "booking_date": datetime.now(),
                                    "status": "Confirmed"
                                })
                                st.success(f"✅ Payment Successful! Booking ID: {booking_id}")
                                st.balloons()
                                time.sleep(2)
                                # Reset states
                                del st.session_state.show_payment
                                st.session_state.selected_flight = None
                                st.rerun()
                        else:
                            st.error("⚠️ Please fill all card details")

                with col_p2:
                    if st.button("← Back", use_container_width=True, key="back_from_card"):
                        del st.session_state.show_payment
                        st.rerun()

            # UPI Payment
            elif payment_method == "📱 UPI":
                st.markdown("#### 📱 UPI Payment")
                upi_id = st.text_input("Enter UPI ID", placeholder="yourname@paytm", key="upi_id")
                st.info("💡 Payment request will be sent to your UPI app")

                st.markdown("---")
                col_p1, col_p2 = st.columns(2)

                with col_p1:
                    if st.button("✅ Pay ₹{:,}".format(total), type="primary", use_container_width=True, key="pay_upi"):
                        if upi_id:
                            with st.spinner("Sending payment request..."):
                                time.sleep(2)
                                booking_id = f"SB{random.randint(100000,999999)}"
                                st.session_state.bookings.append({
                                    "booking_id": booking_id,
                                    "flight": flight,
                                    "passengers": params['adults'] + params['children'] + params['infants'],
                                    "email": st.session_state.passenger_data.get('email'),
                                    "phone": st.session_state.passenger_data.get('phone'),
                                    "amount": total,
                                    "payment_method": "UPI",
                                    "booking_date": datetime.now(),
                                    "status": "Confirmed"
                                })
                                st.success(f"✅ Payment Successful! Booking ID: {booking_id}")
                                st.balloons()
                                time.sleep(2)
                                del st.session_state.show_payment
                                st.session_state.selected_flight = None
                                st.rerun()
                        else:
                            st.error("⚠️ Please enter UPI ID")

                with col_p2:
                    if st.button("← Back", use_container_width=True, key="back_from_upi"):
                        del st.session_state.show_payment
                        st.rerun()

            # Net Banking
            elif payment_method == "🏦 Net Banking":
                st.markdown("#### 🏦 Select Your Bank")
                bank = st.selectbox("Choose Bank", [
                    "State Bank of India (SBI)",
                    "HDFC Bank",
                    "ICICI Bank",
                    "Axis Bank",
                    "Punjab National Bank",
                    "Bank of Baroda"
                ], key="bank_select")
                st.info("💡 You will be redirected to your bank's secure login page")

                st.markdown("---")
                col_p1, col_p2 = st.columns(2)

                with col_p1:
                    if st.button("✅ Pay ₹{:,}".format(total), type="primary", use_container_width=True, key="pay_netbank"):
                        with st.spinner(f"Redirecting to {bank}..."):
                            time.sleep(2)
                            booking_id = f"SB{random.randint(100000,999999)}"
                            st.session_state.bookings.append({
                                "booking_id": booking_id,
                                "flight": flight,
                                "passengers": params['adults'] + params['children'] + params['infants'],
                                "email": st.session_state.passenger_data.get('email'),
                                "phone": st.session_state.passenger_data.get('phone'),
                                "amount": total,
                                "payment_method": "Net Banking",
                                "booking_date": datetime.now(),
                                "status": "Confirmed"
                            })
                            st.success(f"✅ Payment Successful! Booking ID: {booking_id}")
                            st.balloons()
                            time.sleep(2)
                            del st.session_state.show_payment
                            st.session_state.selected_flight = None
                            st.rerun()

                with col_p2:
                    if st.button("← Back", use_container_width=True, key="back_from_netbank"):
                        del st.session_state.show_payment
                        st.rerun()

            # Wallets
            else:
                st.markdown("#### 💵 Select Wallet")
                wallet = st.selectbox("Choose Wallet", [
                    "Paytm",
                    "PhonePe",
                    "Google Pay",
                    "Amazon Pay",
                    "Mobikwik"
                ], key="wallet_select")
                st.info("💡 You will be redirected to your wallet app")

                st.markdown("---")
                col_p1, col_p2 = st.columns(2)

                with col_p1:
                    if st.button("✅ Pay ₹{:,}".format(total), type="primary", use_container_width=True, key="pay_wallet"):
                        with st.spinner(f"Opening {wallet}..."):
                            time.sleep(2)
                            booking_id = f"SB{random.randint(100000,999999)}"
                            st.session_state.bookings.append({
                                "booking_id": booking_id,
                                "flight": flight,
                                "passengers": params['adults'] + params['children'] + params['infants'],
                                "email": st.session_state.passenger_data.get('email'),
                                "phone": st.session_state.passenger_data.get('phone'),
                                "amount": total,
                                "payment_method": wallet,
                                "booking_date": datetime.now(),
                                "status": "Confirmed"
                            })
                            st.success(f"✅ Payment Successful! Booking ID: {booking_id}")
                            st.balloons()
                            time.sleep(2)
                            del st.session_state.show_payment
                            st.session_state.selected_flight = None
                            st.rerun()

                with col_p2:
                    if st.button("← Back", use_container_width=True, key="back_from_wallet"):
                        del st.session_state.show_payment
                        st.rerun()

            st.markdown("---")
            st.markdown('''
            <div style="text-align: center; padding: 1rem; background: #f8fafc; border-radius: 8px;">
                <p>🔒 <b>Secure Payment</b> | 256-bit SSL Encrypted</p>
                <p style="font-size: 0.9em; color: #64748b;">Your information is safe with us</p>
            </div>
            ''', unsafe_allow_html=True)

        with col2:
            st.markdown("### 📋 Payment Summary")
            st.markdown(f"**Flight:** {flight['flight']['iata']}")
            st.markdown(f"**Airline:** {flight['airline']['name']}")
            st.markdown(f"**Route:** {params['origin']} → {params['destination']}")
            st.markdown(f"**Passengers:** {params['adults'] + params['children'] + params['infants']}")

            dep_time = datetime.fromisoformat(flight["departure"]["scheduled"])
            arr_time = datetime.fromisoformat(flight["arrival"]["scheduled"])

            st.markdown(f"**Departure:** {dep_time.strftime('%b %d, %I:%M %p')}")
            st.markdown(f"**Arrival:** {arr_time.strftime('%b %d, %I:%M %p')}")

            st.markdown("---")
            st.markdown("### 💰 Fare Breakdown")
            st.markdown(f"Base Fare: ₹{base_fare:,}")
            st.markdown(f"Taxes & Fees: ₹{taxes:,}")
            st.markdown(f"Convenience Fee: ₹300")
            st.markdown("---")
            st.markdown(f"## **Total: ₹{total:,}**")

            st.markdown("---")
            st.markdown("### 📧 Contact Details")
            st.markdown(f"Email: {st.session_state.passenger_data.get('email', 'N/A')}")
            st.markdown(f"Phone: {st.session_state.passenger_data.get('phone', 'N/A')}")

    else:
        st.markdown('''
        <div style="text-align: center; padding: 3rem; margin-top: 2rem;">
            <h2>🌍 Ready to explore the world?</h2>
            <p style="font-size: 1.2em; color: #64748b;">Use the sidebar to search for flights</p>
            <br>
            <div style="font-size: 4em;">✈️</div>
            <p style="color: #94a3b8; margin-top: 1rem;">Select your origin, destination, date and time to begin</p>
        </div>
        ''', unsafe_allow_html=True)

with tab2:
    st.subheader("🎫 My Bookings")

    if st.session_state.bookings:
        st.success(f"✅ You have {len(st.session_state.bookings)} confirmed booking(s)")

        for idx, booking in enumerate(st.session_state.bookings):
            with st.expander(f"✈️ Booking {booking['booking_id']} - {booking['status']} 🟢", expanded=(idx==0)):
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("### Flight Information")
                    flight = booking['flight']
                    st.markdown(f"**Flight:** {flight['flight']['iata']}")
                    st.markdown(f"**Airline:** {flight['airline']['name']}")

                    dep_time = datetime.fromisoformat(flight["departure"]["scheduled"])
                    arr_time = datetime.fromisoformat(flight["arrival"]["scheduled"])

                    st.markdown(f"**Departure:** {dep_time.strftime('%b %d, %Y at %I:%M %p')}")
                    st.markdown(f"**Arrival:** {arr_time.strftime('%b %d, %Y at %I:%M %p')}")
                    st.markdown(f"**Terminal:** {flight['departure']['terminal']}")

                with col2:
                    st.markdown("### Booking Details")
                    st.markdown(f"**Status:** ✅ {booking['status']}")
                    st.markdown(f"**Passengers:** {booking['passengers']}")
                    st.markdown(f"**Email:** {booking['email']}")
                    st.markdown(f"**Phone:** {booking['phone']}")
                    st.markdown(f"**Payment:** {booking['payment_method']}")
                    st.markdown(f"**Amount Paid:** ₹{booking['amount']:,}")
                    st.markdown(f"**Booked on:** {booking['booking_date'].strftime('%d %b %Y, %I:%M %p')}")

                st.markdown("---")
                st.markdown("### Quick Actions")

                col_a, col_b, col_c, col_d = st.columns(4)
                with col_a:
                    if st.button("📧 Email Ticket", key=f"email_{idx}", use_container_width=True):
                        st.success("✅ E-ticket sent to your email!")
                with col_b:
                    if st.button("📥 Download PDF", key=f"download_{idx}", use_container_width=True):
                        st.success("✅ Downloading ticket...")
                with col_c:
                    if st.button("🔄 Modify", key=f"modify_{idx}", use_container_width=True):
                        st.info("📝 Modification request submitted")
                with col_d:
                    if st.button("❌ Cancel", key=f"cancel_{idx}", use_container_width=True):
                        st.warning("⚠️ Cancellation initiated")
    else:
        st.info("📭 No bookings yet!")
        st.markdown('''
        <div style="text-align: center; padding: 3rem;">
            <div style="font-size: 4em;">🎫</div>
            <h3>Start Your Journey</h3>
            <p style="color: #64748b;">Book your first flight and it will appear here</p>
        </div>
        ''', unsafe_allow_html=True)

with tab3:
    st.subheader("ℹ️ Travel Information & Guidelines")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('''
        ### 🛂 Check-in Guidelines

        **Web Check-in:**
        - Opens 48 hours before departure
        - Closes 1 hour before departure
        - Download boarding pass instantly

        **Airport Check-in:**
        - Domestic: 2 hours before departure
        - International: 3 hours before departure
        - Boarding gate closes 25 minutes before

        **Required Documents:**
        - Valid government-issued photo ID
        - Boarding pass (printed or mobile)
        - Vaccination certificate (if required)

        ---

        ### 🧳 Baggage Allowance

        **Cabin Baggage:**
        - Economy: 7 kg (55x35x25 cm)
        - Business: 10 kg (2 bags allowed)
        - 1 personal item (laptop bag/purse)

        **Check-in Baggage:**
        - Economy: 15-20 kg
        - Premium Economy: 25 kg
        - Business: 30 kg
        - First Class: 40 kg

        **Additional Charges:**
        - Extra baggage: ₹500-800 per kg
        - Sports equipment: Special rates apply

        ---

        ### 📋 Important Documents

        **Domestic Travel:**
        - Aadhaar Card / PAN Card
        - Driving License / Passport
        - Voter ID

        **International Travel:**
        - Passport (min 6 months validity)
        - Visa (check requirements)
        - Return ticket
        - Travel insurance (recommended)
        ''')

    with col2:
        st.markdown('''
        ### ❌ Prohibited Items

        **Not Allowed in Cabin:**
        - Sharp objects (scissors, knives)
        - Liquids over 100ml
        - Lighters and matches
        - Power banks over 20,000 mAh
        - Sporting equipment (bats, golf clubs)

        **Not Allowed in Check-in:**
        - Flammable liquids
        - Explosives and ammunition
        - Compressed gases
        - Lithium batteries (loose)
        - Toxic/infectious substances

        ---

        ### 🍽️ In-flight Services

        **Meals & Beverages:**
        - Complimentary meals on long flights
        - Special dietary requests available
        - Pre-book meals for preferences

        **Entertainment:**
        - In-flight entertainment system
        - Wi-Fi available (select flights)
        - Magazines and newspapers

        **Special Services:**
        - Wheelchair assistance
        - Unaccompanied minor service
        - Special meal requests
        - Pet travel arrangements

        ---

        ### 🔄 Cancellation & Refund Policy

        **Refundable Tickets:**
        - Cancel up to 4 hours before flight
        - Cancellation fee: ₹2,500-3,500
        - Refund processed in 7-14 days

        **Non-refundable Tickets:**
        - Only airport taxes refunded
        - Processing fee applicable

        **Modification:**
        - Date change fee: ₹2,000-3,000
        - Subject to fare difference
        - Request 24 hours before departure

        ---

        ### 📞 Customer Support

        **24/7 Helpline:**
        - 📞 Call: 1800-XXX-XXXX (Toll Free)
        - 📧 Email: support@skybook.com
        - 💬 WhatsApp: +91-XXXXX-XXXXX
        - 🌐 Website: www.skybook.com

        **Social Media:**
        - Twitter: @SkyBookSupport
        - Facebook: /SkyBookTravel
        - Instagram: @skybook_official
        ''')

    st.markdown("---")

    st.markdown('''
    <div class="info-box">
    <h3>⚠️ Important Travel Advisory</h3>
    <ul>
        <li><b>Arrive Early:</b> Reach airport well in advance to avoid last-minute rush</li>
        <li><b>Valid Documents:</b> Keep all travel documents ready for verification</li>
        <li><b>Visa Requirements:</b> Check visa requirements for your destination country</li>
        <li><b>Travel Insurance:</b> Highly recommended for international trips</li>
        <li><b>COVID-19 Guidelines:</b> Stay updated with latest travel restrictions</li>
        <li><b>Passport Validity:</b> Ensure minimum 6 months validity for international travel</li>
        <li><b>Health Precautions:</b> Carry necessary medications and prescriptions</li>
        <li><b>Local Regulations:</b> Familiarize yourself with destination country rules</li>
    </ul>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown("---")

    # FAQ Section
    st.markdown("### ❓ Frequently Asked Questions")

    with st.expander("How do I check my flight status?"):
        st.write("You can check your flight status by entering your booking ID in the 'My Bookings' tab or by visiting our website.")

    with st.expander("Can I change my travel dates?"):
        st.write("Yes, you can modify your booking up to 24 hours before departure. Date change fees and fare difference may apply.")

    with st.expander("What if my flight is cancelled?"):
        st.write("In case of flight cancellation by the airline, you will receive a full refund or can opt for an alternate flight at no extra cost.")

    with st.expander("How do I add extra baggage?"):
        st.write("Extra baggage can be added during web check-in or at the airport counter. Pre-booking online is usually cheaper.")

    with st.expander("Is travel insurance mandatory?"):
        st.write("Travel insurance is not mandatory for domestic flights but highly recommended for international travel.")

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("✈️ **SkyBook** - Your Trusted Travel Partner")
with col2:
    st.markdown("🔒 Secure Payments | SSL Encrypted")
with col3:
    st.markdown("📞 24/7 Customer Support Available")

st.markdown('<p style="text-align: center; color: #64748b; font-size: 0.9em; margin-top: 1rem;">© 2025 SkyBook Flight Booking Platform. All rights reserved.</p>', unsafe_allow_html=True)
