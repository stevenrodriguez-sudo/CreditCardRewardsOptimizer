# -*- coding: utf-8 -*-
"""Fintech Credit Card Analysis Project - Streamlit version

Same code as the original Colab notebook. The only changes:
  - input() is replaced with number boxes on the page
  - print() is replaced with st.write() so results show on the page
Run with: streamlit run app.py
"""

import numpy as np
import pandas as pd
import streamlit as st

# Page style (replaces config.toml). Change the hex codes here to change the look.
#   #F7F7F5 = off-white background   #0B1530 = dark navy text
#   #0021A5 = UF Blue                #FA4616 = UF Orange
#   #E3E9F8 = light blue boxes       #B8C3E6 = light blue lines
st.markdown("""
<style>
/* Page background and text */
.stApp { background-color: #F7F7F5; }
.stApp, .stApp p, .stApp label { color: #0B1530; }

/* Title in UF Blue, section headings in UF Orange */
h1 { color: #0021A5 !important; }
h2, h3 { color: #FA4616 !important; }

/* Number boxes: light blue with a UF Blue border, orange when clicked */
[data-testid="stNumberInputContainer"] { background-color: #E3E9F8 !important; border: 1px solid #0021A5 !important; }
[data-testid="stNumberInputContainer"]:focus-within { border-color: #FA4616 !important; }
.stNumberInput input { color: #0B1530 !important; }
/* Hide the + and - buttons */
.stNumberInput button { display: none !important; }

/* Tables: light blue header row, dark text, light blue lines */
table thead th { background-color: #E3E9F8 !important; font-weight: 600 !important; }
table th, table td { color: #0B1530 !important; border-color: #B8C3E6 !important; }
</style>
""", unsafe_allow_html=True)

st.title("Credit Card Rewards Optimizer")

categories = ["groceries", "dining", "gas", "travel", "online_shopping", "streaming", "other"]

# Display names for the page, e.g. "online_shopping" -> "Online shopping"
labels = [category.replace("_", " ").capitalize() for category in categories]
label = dict(zip(categories, labels))

cards = [
  # ---------------- Chase ----------------
  {"name": "Chase Sapphire Preferred", "issuer": "Chase", "annual_fee": 95, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 3, "gas": 3, "travel": 2, "online_shopping": 1, "streaming": 3, "other": 1},
   "caps": {}, "bonus_points": 75000, "bonus_spend": 5000, "bonus_months": 3, "open": True},
  {"name": "Chase Sapphire Reserve", "issuer": "Chase", "annual_fee": 795, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 3, "gas": 1, "travel": 4, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 100000, "bonus_spend": 5000, "bonus_months": 3, "open": True},
  {"name": "Chase Freedom Unlimited", "issuer": "Chase", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1.5, "dining": 3, "gas": 1.5, "travel": 1.5, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 500, "bonus_months": 3, "open": True},
  {"name": "Chase Freedom Flex", "issuer": "Chase", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 3, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 500, "bonus_months": 3, "open": True},
  {"name": "Chase Freedom Rise", "issuer": "Chase", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1.5, "dining": 1.5, "gas": 1.5, "travel": 1.5, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 2500, "bonus_spend": 0, "bonus_months": 0, "open": True},
  # Prime Visa: assumes online shopping is mostly Amazon (5%)
  {"name": "Prime Visa", "issuer": "Chase", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 2, "gas": 2, "travel": 1, "online_shopping": 5, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 15000, "bonus_spend": 0, "bonus_months": 0, "open": True},
  {"name": "United Explorer Card", "issuer": "Chase", "annual_fee": 150, "point_value": 1.2,
   "rates": {"groceries": 1, "dining": 2, "gas": 1, "travel": 2, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 60000, "bonus_spend": 3000, "bonus_months": 3, "open": True},
  {"name": "Southwest Rapid Rewards Plus", "issuer": "Chase", "annual_fee": 99, "point_value": 1.3,
   "rates": {"groceries": 1, "dining": 1, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 50000, "bonus_spend": 1000, "bonus_months": 3, "open": True},
  # Marriott Boundless: real card has a combined $6,000 cap on the 3x categories (not modeled)
  {"name": "Marriott Bonvoy Boundless", "issuer": "Chase", "annual_fee": 95, "point_value": 0.7,
   "rates": {"groceries": 3, "dining": 3, "gas": 3, "travel": 2, "online_shopping": 2, "streaming": 2, "other": 2},
   "caps": {}, "bonus_points": 85000, "bonus_spend": 3000, "bonus_months": 3, "open": True},
  {"name": "IHG One Rewards Premier", "issuer": "Chase", "annual_fee": 99, "point_value": 0.5,
   "rates": {"groceries": 3, "dining": 5, "gas": 5, "travel": 5, "online_shopping": 3, "streaming": 3, "other": 3},
   "caps": {}, "bonus_points": 140000, "bonus_spend": 3000, "bonus_months": 3, "open": True},
  {"name": "World of Hyatt Credit Card", "issuer": "Chase", "annual_fee": 95, "point_value": 1.5,
   "rates": {"groceries": 1, "dining": 2, "gas": 1, "travel": 2, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 30000, "bonus_spend": 3000, "bonus_months": 3, "open": True},

  # ---------------- American Express ----------------
  {"name": "Amex Platinum", "issuer": "American Express", "annual_fee": 895, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 1, "gas": 1, "travel": 5, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {"travel": 500000}, "bonus_points": 80000, "bonus_spend": 8000, "bonus_months": 6, "open": True},
  {"name": "Amex Gold", "issuer": "American Express", "annual_fee": 325, "point_value": 1.0,
   "rates": {"groceries": 4, "dining": 4, "gas": 1, "travel": 3, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {"dining": 50000, "groceries": 25000}, "bonus_points": 60000, "bonus_spend": 8000, "bonus_months": 6, "open": True},
  {"name": "Amex Green", "issuer": "American Express", "annual_fee": 150, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 3, "gas": 1, "travel": 3, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 40000, "bonus_spend": 3000, "bonus_months": 6, "open": True},
  {"name": "Amex Blue Cash Preferred", "issuer": "American Express", "annual_fee": 95, "point_value": 1.0,
   "rates": {"groceries": 6, "dining": 1, "gas": 3, "travel": 1, "online_shopping": 1, "streaming": 6, "other": 1},
   "caps": {"groceries": 6000}, "bonus_points": 25000, "bonus_spend": 3000, "bonus_months": 6, "open": True},
  {"name": "Amex Blue Cash Everyday", "issuer": "American Express", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 3, "dining": 1, "gas": 3, "travel": 1, "online_shopping": 3, "streaming": 1, "other": 1},
   "caps": {"groceries": 6000, "gas": 6000, "online_shopping": 6000}, "bonus_points": 20000, "bonus_spend": 2000, "bonus_months": 6, "open": True},
  {"name": "Delta SkyMiles Gold Amex", "issuer": "American Express", "annual_fee": 150, "point_value": 1.1,
   "rates": {"groceries": 2, "dining": 2, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 50000, "bonus_spend": 2000, "bonus_months": 6, "open": True},
  {"name": "Delta SkyMiles Platinum Amex", "issuer": "American Express", "annual_fee": 350, "point_value": 1.1,
   "rates": {"groceries": 2, "dining": 2, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 60000, "bonus_spend": 3000, "bonus_months": 6, "open": True},
  {"name": "Hilton Honors Amex", "issuer": "American Express", "annual_fee": 0, "point_value": 0.5,
   "rates": {"groceries": 5, "dining": 5, "gas": 5, "travel": 3, "online_shopping": 3, "streaming": 3, "other": 3},
   "caps": {}, "bonus_points": 100000, "bonus_spend": 2000, "bonus_months": 6, "open": True},
  {"name": "Hilton Honors Surpass Amex", "issuer": "American Express", "annual_fee": 150, "point_value": 0.5,
   "rates": {"groceries": 6, "dining": 6, "gas": 6, "travel": 3, "online_shopping": 4, "streaming": 3, "other": 3},
   "caps": {}, "bonus_points": 130000, "bonus_spend": 3000, "bonus_months": 6, "open": True},
  {"name": "Marriott Bonvoy Brilliant Amex", "issuer": "American Express", "annual_fee": 650, "point_value": 0.7,
   "rates": {"groceries": 2, "dining": 3, "gas": 2, "travel": 3, "online_shopping": 2, "streaming": 2, "other": 2},
   "caps": {}, "bonus_points": 95000, "bonus_spend": 6000, "bonus_months": 6, "open": True},

  # ---------------- Capital One ----------------
  {"name": "Capital One Venture X", "issuer": "Capital One", "annual_fee": 395, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 2, "gas": 2, "travel": 2, "online_shopping": 2, "streaming": 2, "other": 2},
   "caps": {}, "bonus_points": 75000, "bonus_spend": 4000, "bonus_months": 3, "open": True},
  {"name": "Capital One Venture", "issuer": "Capital One", "annual_fee": 95, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 2, "gas": 2, "travel": 2, "online_shopping": 2, "streaming": 2, "other": 2},
   "caps": {}, "bonus_points": 75000, "bonus_spend": 4000, "bonus_months": 3, "open": True},
  {"name": "Capital One VentureOne", "issuer": "Capital One", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1.25, "dining": 1.25, "gas": 1.25, "travel": 1.25, "online_shopping": 1.25, "streaming": 1.25, "other": 1.25},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 500, "bonus_months": 3, "open": True},
  {"name": "Capital One Savor", "issuer": "Capital One", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 3, "dining": 3, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 3, "other": 1},
   "caps": {}, "bonus_points": 25000, "bonus_spend": 500, "bonus_months": 3, "open": True},
  {"name": "Capital One Quicksilver", "issuer": "Capital One", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 3, "dining": 1.5, "gas": 3, "travel": 1.5, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 500, "bonus_months": 3, "open": True},
  {"name": "Capital One QuicksilverOne", "issuer": "Capital One", "annual_fee": 39, "point_value": 1.0,
   "rates": {"groceries": 3, "dining": 1.5, "gas": 3, "travel": 1.5, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},

  # ---------------- Discover ----------------
  # Discover it rotating 5% categories and first-year Cashback Match are not modeled
  {"name": "Discover it Cash Back", "issuer": "Discover", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 1, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},
  {"name": "Discover it Miles", "issuer": "Discover", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1.5, "dining": 1.5, "gas": 1.5, "travel": 1.5, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},
  # Discover it Chrome: real cap is $1,000 per quarter combined across dining and gas
  {"name": "Discover it Chrome", "issuer": "Discover", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 2, "gas": 2, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {"dining": 4000, "gas": 4000}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},

  # ---------------- Citi ----------------
  {"name": "Citi Double Cash", "issuer": "Citi", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 2, "gas": 2, "travel": 2, "online_shopping": 2, "streaming": 2, "other": 2},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 1500, "bonus_months": 6, "open": True},
  {"name": "Citi Custom Cash", "issuer": "Citi", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 1, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": False},
  {"name": "Citi Strata Premier", "issuer": "Citi", "annual_fee": 95, "point_value": 1.0,
   "rates": {"groceries": 3, "dining": 3, "gas": 3, "travel": 3, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 60000, "bonus_spend": 4000, "bonus_months": 3, "open": True},
  {"name": "Citi Strata", "issuer": "Citi", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 3, "dining": 2, "gas": 3, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 1000, "bonus_months": 3, "open": True},
  {"name": "Citi Strata Elite", "issuer": "Citi", "annual_fee": 595, "point_value": 1.0,
   "rates": {"groceries": 1.5, "dining": 3, "gas": 1.5, "travel": 1.5, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 100000, "bonus_spend": 6000, "bonus_months": 3, "open": True},
  {"name": "Citi AAdvantage Platinum Select", "issuer": "Citi", "annual_fee": 99, "point_value": 1.3,
   "rates": {"groceries": 1, "dining": 2, "gas": 2, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 50000, "bonus_spend": 2500, "bonus_months": 3, "open": True},
  # Costco Anywhere Visa: requires a Costco membership
  {"name": "Costco Anywhere Visa", "issuer": "Citi", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 3, "gas": 4, "travel": 3, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {"gas": 7000}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},

  # ---------------- Wells Fargo ----------------
  {"name": "Wells Fargo Active Cash", "issuer": "Wells Fargo", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 2, "gas": 2, "travel": 2, "online_shopping": 2, "streaming": 2, "other": 2},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 500, "bonus_months": 3, "open": True},
  {"name": "Wells Fargo Autograph", "issuer": "Wells Fargo", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 3, "gas": 3, "travel": 3, "online_shopping": 1, "streaming": 3, "other": 1},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 1000, "bonus_months": 3, "open": True},
  {"name": "Wells Fargo Autograph Journey", "issuer": "Wells Fargo", "annual_fee": 95, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 3, "gas": 1, "travel": 4, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 60000, "bonus_spend": 4000, "bonus_months": 3, "open": True},

  # ---------------- Bank of America ----------------
  # Customized Cash: real cap is $2,500 per quarter combined across the 3% and 2% categories
  {"name": "BofA Customized Cash Rewards", "issuer": "Bank of America", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 1, "gas": 3, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {"gas": 10000, "groceries": 10000}, "bonus_points": 20000, "bonus_spend": 1000, "bonus_months": 3, "open": True},
  {"name": "BofA Unlimited Cash Rewards", "issuer": "Bank of America", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1.5, "dining": 1.5, "gas": 1.5, "travel": 1.5, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 1000, "bonus_months": 3, "open": True},
  {"name": "BofA Travel Rewards", "issuer": "Bank of America", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1.5, "dining": 1.5, "gas": 1.5, "travel": 1.5, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 25000, "bonus_spend": 1000, "bonus_months": 3, "open": True},
  {"name": "BofA Premium Rewards", "issuer": "Bank of America", "annual_fee": 95, "point_value": 1.0,
   "rates": {"groceries": 1.5, "dining": 2, "gas": 1.5, "travel": 2, "online_shopping": 1.5, "streaming": 1.5, "other": 1.5},
   "caps": {}, "bonus_points": 60000, "bonus_spend": 4000, "bonus_months": 3, "open": True},

  # ---------------- U.S. Bank ----------------
  {"name": "U.S. Bank Altitude Go", "issuer": "U.S. Bank", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 4, "gas": 2, "travel": 1, "online_shopping": 1, "streaming": 2, "other": 1},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 1000, "bonus_months": 3, "open": True},
  # Cash+: the user-chosen 5% categories are not modeled
  {"name": "U.S. Bank Cash+", "issuer": "U.S. Bank", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 1, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 20000, "bonus_spend": 1000, "bonus_months": 3, "open": True},

  # ---------------- Others ----------------
  # Apple Card: 2% assumes paying with Apple Pay
  {"name": "Apple Card", "issuer": "Goldman Sachs", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 2, "gas": 2, "travel": 2, "online_shopping": 2, "streaming": 2, "other": 2},
   "caps": {}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},
  {"name": "Bilt Blue Card", "issuer": "Bilt", "annual_fee": 0, "point_value": 1.0,
   "rates": {"groceries": 1, "dining": 1, "gas": 1, "travel": 1, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},
  {"name": "Bilt Obsidian Card", "issuer": "Bilt", "annual_fee": 95, "point_value": 1.0,
   "rates": {"groceries": 3, "dining": 3, "gas": 1, "travel": 2, "online_shopping": 1, "streaming": 1, "other": 1},
   "caps": {"groceries": 25000}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},
  {"name": "Bilt Palladium Card", "issuer": "Bilt", "annual_fee": 495, "point_value": 1.0,
   "rates": {"groceries": 2, "dining": 2, "gas": 2, "travel": 2, "online_shopping": 2, "streaming": 2, "other": 2},
   "caps": {}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},
  # Robinhood Gold Card: $0 card fee, but requires Robinhood Gold (about $50/year), so we use 50
  {"name": "Robinhood Gold Card", "issuer": "Robinhood", "annual_fee": 50, "point_value": 1.0,
   "rates": {"groceries": 3, "dining": 3, "gas": 3, "travel": 3, "online_shopping": 3, "streaming": 3, "other": 3},
   "caps": {}, "bonus_points": 0, "bonus_spend": 0, "bonus_months": 0, "open": True},
]

total_cards = 0
open_cards = 0
issuers = set()

for card in cards:
  total_cards += 1
  issuers.add(card["issuer"])
  if card["open"]:
    open_cards += 1

st.write(f"Cards in database: {total_cards} ({open_cards} open to new applicants) from {len(issuers)} issuers")

monthly_spending = {
    "groceries": 300,
    "dining": 250,
    "gas": 100,
    "travel": 100,
    "online_shopping": 150,
    "streaming": 30,
    "other": 200
}

# Number boxes on the page replace input()
st.header("Your monthly spending")
for category in categories:
  monthly_spending[category] = st.number_input(f"How much do you spend per month on {label[category].lower()}? ($)",
                                               min_value=0.0, value=float(monthly_spending[category]), step=10.0)

monthly_list = []
for category in categories:
  monthly_list.append(monthly_spending[category])

monthly_array = np.array(monthly_list)
yearly_array = monthly_array * 12

total_monthly = 0
total_yearly = 0
yearly_spending = {}
for index, category in enumerate(categories):
  yearly_spending[category] = yearly_array[index]
  total_monthly += monthly_array[index]
  total_yearly += yearly_array[index]

# Stop here if nothing has been entered yet (avoids dividing by zero)
if total_yearly == 0:
  st.write("Enter your spending above to see results.")
  st.stop()

percent_of_spending = (yearly_array / total_yearly) * 100

st.header("Your spending")
st.table(pd.Series(yearly_array, index=labels, name="Yearly spending ($)").to_frame().style.format("${:,.2f}"))
st.table(pd.Series(percent_of_spending, index=labels, name="% of spending").to_frame().style.format("{:.1f}%"))
st.write(f"Total monthly spending: \\${total_monthly:,.2f}")
st.write(f"Total yearly spending: \\${total_yearly:,.2f}")
st.write(f"Average spending per category per month: \\${np.mean(monthly_array):,.2f}")

card_values = []

for card in cards:
  values = {}
  for category in categories:
    spend = yearly_spending[category]
    rate = card["rates"][category]

    bonus_spend = spend
    leftover_spend = 0
    for cap_category, cap_limit in card["caps"].items():
      if cap_category == category and spend > cap_limit:
        bonus_spend = cap_limit
        leftover_spend = spend - cap_limit

    points = (bonus_spend * rate) + (leftover_spend * 1)
    dollars = points * card["point_value"] / 100
    values[category] = dollars

  card_values.append(values)

single_names = []
single_ongoing = []
single_first_year = []

best_single_index = 0
best_single_value = -1000000

for index, card in enumerate(cards):
  if card["open"]:
    rewards = 0
    for category in categories:
      rewards += card_values[index][category]
    ongoing = rewards - card["annual_fee"]

    # Sign-up bonus: does normal spending reach the requirement in time?
    bonus_value = 0
    spend_in_window = total_monthly * card["bonus_months"]
    if card["bonus_points"] > 0 and (card["bonus_spend"] == 0 or spend_in_window >= card["bonus_spend"]):
      bonus_value = card["bonus_points"] * card["point_value"] / 100
    first_year = ongoing + bonus_value

    single_names.append(card["name"])
    single_ongoing.append(ongoing)
    single_first_year.append(first_year)

    if ongoing > best_single_value:
      best_single_value = ongoing
      best_single_index = index

ongoing_series = pd.Series(single_ongoing, index=single_names, name="Ongoing yearly value ($)")
first_year_series = pd.Series(single_first_year, index=single_names, name="First-year value ($)")

st.header("Top 10 cards by ongoing yearly value")
st.table(ongoing_series.sort_values(ascending=False).head(10).to_frame().style.format("${:,.2f}"))
st.header("Top 10 cards by first-year value (includes sign-up bonus)")
st.table(first_year_series.sort_values(ascending=False).head(10).to_frame().style.format("${:,.2f}"))
st.write(f"**Best single card:** {cards[best_single_index]['name']} (\\${best_single_value:,.2f} per year)")

best_pair = (0, 0)
best_pair_value = -1000000
pairs_tested = 0

for i, card_a in enumerate(cards):
  for j, card_b in enumerate(cards):
    if j > i and card_a["open"] and card_b["open"]:
      pairs_tested += 1
      rewards = 0
      for category in categories:
        value_a = card_values[i][category]
        value_b = card_values[j][category]
        if value_a >= value_b:
          rewards += value_a
        else:
          rewards += value_b
      total = rewards - card_a["annual_fee"] - card_b["annual_fee"]

      if total > best_pair_value:
        best_pair_value = total
        best_pair = (i, j)

st.header("Best combos")
st.write(f"Pairs tested: {pairs_tested:,}")
st.write(f"**Best 2-card combo:** {cards[best_pair[0]]['name']} + {cards[best_pair[1]]['name']}")
st.write(f"Yearly value after fees: \\${best_pair_value:,.2f}")

best_trio = (0, 0, 0)
best_trio_value = -1000000
trios_tested = 0

for i, card_a in enumerate(cards):
  for j, card_b in enumerate(cards):
    if j > i and card_a["open"] and card_b["open"]:
      for k, card_c in enumerate(cards):
        if k > j and card_c["open"]:
          trios_tested += 1
          rewards = 0
          for category in categories:
            value_a = card_values[i][category]
            value_b = card_values[j][category]
            value_c = card_values[k][category]
            if value_a >= value_b and value_a >= value_c:
              rewards += value_a
            elif value_b >= value_c:
              rewards += value_b
            else:
              rewards += value_c
          total = rewards - card_a["annual_fee"] - card_b["annual_fee"] - card_c["annual_fee"]

          if total > best_trio_value:
            best_trio_value = total
            best_trio = (i, j, k)

st.write(f"Combos tested: {trios_tested:,}")
st.write(f"**Best 3-card combo:** {cards[best_trio[0]]['name']} + {cards[best_trio[1]]['name']} + {cards[best_trio[2]]['name']}")
st.write(f"Yearly value after fees: \\${best_trio_value:,.2f}")

cheat_sheet = {}

for category in categories:
  best_card_name = ""
  best_category_value = -1
  for index in best_trio:
    if card_values[index][category] > best_category_value:
      best_category_value = card_values[index][category]
      best_card_name = cards[index]["name"]
  cheat_sheet[category] = best_card_name

st.header("Use this card for...")
for key, value in cheat_sheet.items():
  st.write(f"**{label[key]}:** {value}")

baseline_value = total_yearly * 0.01

strategies = ["Basic 1% card", "Best single card", "Best 2-card combo", "Best 3-card combo"]
strategy_values = np.array([baseline_value, best_single_value, best_pair_value, best_trio_value])
extra_vs_baseline = strategy_values - baseline_value

summary = pd.Series(strategy_values, index=strategies, name="Yearly value after fees ($)")
st.header("Summary")
st.table(summary.to_frame().style.format("${:,.2f}"))
st.table(pd.Series(extra_vs_baseline, index=strategies, name="Extra vs. basic 1% card ($)").to_frame().style.format("${:,.2f}"))

best_value = best_single_value
best_strategy = "Best single card"
if best_pair_value > best_value:
  best_value = best_pair_value
  best_strategy = "Best 2-card combo"
if best_trio_value > best_value:
  best_value = best_trio_value
  best_strategy = "Best 3-card combo"

st.header("Recommendation")
st.write(f"**Strategy:** {best_strategy}")
st.write(f"You'd earn \\${best_value:,.2f} per year after fees.")
st.write(f"That's \\${best_value - baseline_value:,.2f} more per year than a basic 1% card.")
st.write(f"Effective rewards rate: {(best_value / total_yearly) * 100:.2f}% of your spending.")

