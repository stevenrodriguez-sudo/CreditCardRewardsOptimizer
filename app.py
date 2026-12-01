# -*- coding: utf-8 -*-
"""
Credit Card Rewards Optimizer - Streamlit web app

Web version of the Fintech Credit Card Analysis Project.
Run locally:   streamlit run app.py
Deploy free:   share.streamlit.io (upload app.py + requirements.txt to GitHub first)
"""

from itertools import combinations

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Credit Card Rewards Optimizer", page_icon="💳", layout="wide")

categories = ["groceries", "dining", "gas", "travel", "online_shopping", "streaming", "other"]

# Friendly names shown on the page
category_labels = {
    "groceries": "Groceries",
    "dining": "Dining",
    "gas": "Gas",
    "travel": "Travel",
    "online_shopping": "Online shopping",
    "streaming": "Streaming",
    "other": "Other",
}

# ---------------------------------------------------------------------------
# Card database (same data as the original project)
# ---------------------------------------------------------------------------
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

default_spending = {
    "groceries": 300,
    "dining": 250,
    "gas": 100,
    "travel": 100,
    "online_shopping": 150,
    "streaming": 30,
    "other": 200,
}

# ---------------------------------------------------------------------------
# Sidebar: user inputs (replaces the input() prompts)
# ---------------------------------------------------------------------------
st.sidebar.header("Your monthly spending")
monthly_spending = {}
for category in categories:
    monthly_spending[category] = st.sidebar.number_input(
        f"{category_labels[category]} ($ per month)",
        min_value=0.0,
        value=float(default_spending[category]),
        step=10.0,
    )

st.sidebar.header("Options")
open_card_names = [card["name"] for card in cards if card["open"]]
excluded = st.sidebar.multiselect(
    "Leave out these cards",
    open_card_names,
    help="For example, cards you already have or don't want to apply for.",
)

# ---------------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------------
st.title("💳 Credit Card Rewards Optimizer")
st.caption("Find the highest-value card strategy for your spending, measured in dollars after annual fees.")

# ---------------------------------------------------------------------------
# Spending totals
# ---------------------------------------------------------------------------
monthly_array = np.array([monthly_spending[category] for category in categories])
yearly_array = monthly_array * 12
total_monthly = monthly_array.sum()
total_yearly = yearly_array.sum()
yearly_spending = dict(zip(categories, yearly_array))

if total_yearly == 0:
    st.info("Enter your monthly spending in the sidebar to see your recommendation.")
    st.stop()

# ---------------------------------------------------------------------------
# Dollar value of every card in every category (caps applied)
# ---------------------------------------------------------------------------
card_values = []
for card in cards:
    values = {}
    for category in categories:
        spend = yearly_spending[category]
        rate = card["rates"][category]

        bonus_spend = spend
        leftover_spend = 0
        cap_limit = card["caps"].get(category)
        if cap_limit is not None and spend > cap_limit:
            bonus_spend = cap_limit
            leftover_spend = spend - cap_limit

        points = (bonus_spend * rate) + (leftover_spend * 1)
        values[category] = points * card["point_value"] / 100
    card_values.append(values)

# Cards that are open and not left out by the user
eligible = [i for i, card in enumerate(cards) if card["open"] and card["name"] not in excluded]

if len(eligible) < 3:
    st.warning("Leave at least 3 cards available so the tool can compare combinations.")
    st.stop()

# ---------------------------------------------------------------------------
# Best single card (ongoing and first-year value)
# ---------------------------------------------------------------------------
single_names = []
single_ongoing = []
single_first_year = []

best_single_index = eligible[0]
best_single_value = -1000000

for index in eligible:
    card = cards[index]
    rewards = sum(card_values[index].values())
    ongoing = rewards - card["annual_fee"]

    # Sign-up bonus: does normal spending reach the requirement in time?
    bonus_value = 0
    spend_in_window = total_monthly * card["bonus_months"]
    if card["bonus_points"] > 0 and (card["bonus_spend"] == 0 or spend_in_window >= card["bonus_spend"]):
        bonus_value = card["bonus_points"] * card["point_value"] / 100

    single_names.append(card["name"])
    single_ongoing.append(ongoing)
    single_first_year.append(ongoing + bonus_value)

    if ongoing > best_single_value:
        best_single_value = ongoing
        best_single_index = index


# ---------------------------------------------------------------------------
# Best 2-card and 3-card combos
# ---------------------------------------------------------------------------
def combo_value(indices):
    """Use the best card in each category, then subtract every card's fee."""
    rewards = 0
    for category in categories:
        rewards += max(card_values[i][category] for i in indices)
    fees = sum(cards[i]["annual_fee"] for i in indices)
    return rewards - fees


def best_combo(size):
    best = None
    best_value = -1000000
    tested = 0
    for combo in combinations(eligible, size):
        tested += 1
        value = combo_value(combo)
        if value > best_value:
            best_value = value
            best = combo
    return best, best_value, tested


best_pair, best_pair_value, pairs_tested = best_combo(2)
best_trio, best_trio_value, trios_tested = best_combo(3)

# ---------------------------------------------------------------------------
# Recommendation
# ---------------------------------------------------------------------------
baseline_value = total_yearly * 0.01

best_value = best_single_value
best_strategy = "Best single card"
best_cards = (best_single_index,)
if best_pair_value > best_value:
    best_value = best_pair_value
    best_strategy = "Best 2-card combo"
    best_cards = best_pair
if best_trio_value > best_value:
    best_value = best_trio_value
    best_strategy = "Best 3-card combo"
    best_cards = best_trio

effective_rate = best_value / total_yearly * 100

st.subheader("Your recommendation")
col1, col2, col3 = st.columns(3)
col1.metric("Strategy", best_strategy.replace("Best ", "").capitalize())
col2.metric(
    "Yearly value after fees",
    f"${best_value:,.2f}",
    f"+${best_value - baseline_value:,.2f} vs. a basic 1% card",
)
col3.metric("Effective rewards rate", f"{effective_rate:.2f}%", f"{effective_rate - 1:+.2f} pts vs. 1%")

st.markdown("**Cards to carry:** " + " + ".join(cards[i]["name"] for i in best_cards))

# Cheat sheet for the recommended cards
cheat_rows = []
for category in categories:
    best_card = None
    best_category_value = -1
    for index in best_cards:
        if card_values[index][category] > best_category_value:
            best_category_value = card_values[index][category]
            best_card = cards[index]["name"]
    cheat_rows.append({
        "Category": category_labels[category],
        "Use this card": best_card,
        "Yearly spending": yearly_spending[category],
        "Yearly rewards": best_category_value,
    })

st.markdown("##### Use this card for…")
cheat_sheet = pd.DataFrame(cheat_rows)
st.dataframe(
    cheat_sheet.style.format({"Yearly spending": "${:,.0f}", "Yearly rewards": "${:,.2f}"}),
    hide_index=True,
    width="stretch",
)

# ---------------------------------------------------------------------------
# Strategy comparison
# ---------------------------------------------------------------------------
st.subheader("How the strategies compare")

# Numbered labels keep the chart bars in this order
summary = pd.DataFrame({
    "Strategy": ["1. Basic 1% card", "2. Best single card", "3. Best 2-card combo", "4. Best 3-card combo"],
    "Cards": [
        "Any 1% card, no fee",
        cards[best_single_index]["name"],
        " + ".join(cards[i]["name"] for i in best_pair),
        " + ".join(cards[i]["name"] for i in best_trio),
    ],
    "Yearly value after fees": [baseline_value, best_single_value, best_pair_value, best_trio_value],
})
summary["Extra vs. 1% card"] = summary["Yearly value after fees"] - baseline_value

chart_col, table_col = st.columns([2, 3])
with chart_col:
    st.bar_chart(summary.set_index("Strategy")["Yearly value after fees"], y_label="$ per year after fees")
with table_col:
    st.dataframe(
        summary.style.format({"Yearly value after fees": "${:,.2f}", "Extra vs. 1% card": "${:,.2f}"}),
        hide_index=True,
        width="stretch",
    )
    st.caption(f"Tested {len(eligible)} cards, {pairs_tested:,} pairs and {trios_tested:,} three-card combos.")

# ---------------------------------------------------------------------------
# Details in tabs
# ---------------------------------------------------------------------------
tab_cards, tab_spending, tab_about = st.tabs(["Top single cards", "Your spending", "How it works"])

with tab_cards:
    ongoing_series = pd.Series(single_ongoing, index=single_names, name="Ongoing yearly value")
    first_year_series = pd.Series(single_first_year, index=single_names, name="First-year value")

    left, right = st.columns(2)
    with left:
        st.markdown("**Top 10 by ongoing yearly value**")
        st.dataframe(
            ongoing_series.sort_values(ascending=False).head(10).to_frame().style.format("${:,.2f}"),
            width="stretch",
        )
    with right:
        st.markdown("**Top 10 by first-year value** (includes sign-up bonus)")
        st.dataframe(
            first_year_series.sort_values(ascending=False).head(10).to_frame().style.format("${:,.2f}"),
            width="stretch",
        )
    st.caption("A sign-up bonus is counted only if your normal spending meets the requirement within the time window.")

with tab_spending:
    spending_table = pd.DataFrame({
        "Category": [category_labels[c] for c in categories],
        "Monthly": monthly_array,
        "Yearly": yearly_array,
        "% of spending": yearly_array / total_yearly * 100,
    })
    left, right = st.columns([3, 2])
    with left:
        st.bar_chart(spending_table.set_index("Category")["Yearly"], y_label="$ per year")
    with right:
        st.dataframe(
            spending_table.style.format({"Monthly": "${:,.2f}", "Yearly": "${:,.2f}", "% of spending": "{:.1f}%"}),
            hide_index=True,
            width="stretch",
        )
        st.markdown(f"**Total:** ${total_monthly:,.2f} per month · ${total_yearly:,.2f} per year")

with tab_about:
    st.markdown(
        """
**How each card is valued**
- Monthly spending × 12 = yearly spending in each category.
- Points = spending × earn rate. Spending above a cap earns 1x.
- Dollars = points × point value (in cents) ÷ 100.
- Ongoing value = total rewards − annual fee.

**How combos are valued**
- Each category goes to whichever card pays the most, then every card's annual fee is subtracted.
- A bigger combo is recommended only if it beats the smaller one.

**Limitations**
- Card terms are hard-coded and change often. Check current terms before applying.
- Perks and credits, interest (APR), approval odds and flexible point transfers aren't included.
- Some caps are simplified and rotating categories aren't modeled.
- Membership costs (Costco, Amazon Prime) aren't counted. Robinhood Gold's subscription is counted as a $50 fee.

*This is a student project and an estimate, not financial advice.*
"""
    )
