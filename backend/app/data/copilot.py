"""
FraudLens Investigation Copilot
Step-by-step investigation guides per fraud pattern type.
Guides junior analysts through expert-level investigation methodology.
"""

COPILOT_STEPS = {
    "Velocity Attack": [
        {"step": 1, "title": "Check Transaction Velocity", "description": "Review how many transactions occurred in the last hour. More than 5 in 60 minutes is a strong indicator of automated fraud or account takeover.", "signal": "num_transactions_1h"},
        {"step": 2, "title": "Verify Device Fingerprint", "description": "Is this a new or unrecognized device? Check device age. A brand-new device combined with high velocity strongly suggests SIM swap or credential theft.", "signal": "device_age_days"},
        {"step": 3, "title": "Check for SIM Swap", "description": "Contact the customer's carrier or check internal records for recent SIM changes. SIM swaps within 48 hours of velocity spikes are a red flag.", "signal": "is_new_beneficiary"},
        {"step": 4, "title": "Review Geographic Pattern", "description": "Is the transaction originating from a location far from the customer's home? Check if the distance is physically possible given the time between transactions.", "signal": "distance_from_home_km"},
        {"step": 5, "title": "Contact Customer", "description": "Call the customer on their registered number (not the one currently on file). Verify if they are aware of the transactions.", "signal": None},
    ],
    "New Device": [
        {"step": 1, "title": "Confirm Device is Genuinely New", "description": "Check if the device has been seen on any other accounts. A device with 0 days age that appears on multiple accounts suggests a fraud farm.", "signal": "device_age_days"},
        {"step": 2, "title": "Check Login Pattern", "description": "Was the login from an expected IP range? Review the authentication method used — was it OTP, biometric, or password?", "signal": None},
        {"step": 3, "title": "Review Account Changes", "description": "Check if the customer recently changed their phone number, email, or password. These changes before a new device login suggest account takeover.", "signal": "account_age_days"},
        {"step": 4, "title": "Assess Transaction Normalcy", "description": "Compare this transaction to the customer's typical behavior — amount, merchant type, time of day. Significant deviations warrant deeper review.", "signal": "amount"},
    ],
    "New Beneficiary": [
        {"step": 1, "title": "Verify Beneficiary Details", "description": "Is this the first-ever transfer to this recipient? Check if the beneficiary account has been flagged on any fraud databases or mule account lists.", "signal": "is_new_beneficiary"},
        {"step": 2, "title": "Check for Social Engineering", "description": "Look for signs of authorized push payment (APP) fraud — was the customer contacted by phone or SMS before initiating the transfer? Urgency language is a red flag.", "signal": None},
        {"step": 3, "title": "Review Amount Against History", "description": "Is this amount significantly larger than the customer's usual transfers? First-time large transfers to new beneficiaries are the #1 APP fraud signal.", "signal": "amount"},
        {"step": 4, "title": "Apply Callback Verification", "description": "Contact the customer using their registered phone number to confirm they intended to make this transfer. Never use the number provided in the transaction request.", "signal": None},
    ],
    "Geographic Anomaly": [
        {"step": 1, "title": "Calculate Physical Feasibility", "description": "Can the customer physically be at this location given their last known transaction location and time? Impossible travel = strong fraud indicator.", "signal": "distance_from_home_km"},
        {"step": 2, "title": "Check VPN/Proxy Indicators", "description": "Is the IP address associated with a known VPN or proxy service? Fraudsters often use these to mask their true location.", "signal": None},
        {"step": 3, "title": "Review Country Risk", "description": "Is the transaction originating from or going to a high-risk jurisdiction? Check FATF grey/blacklists and internal country risk scores.", "signal": "country_risk_score"},
        {"step": 4, "title": "Cross-Reference with Travel Data", "description": "If available, check if the customer has booked any travel. Some banks integrate with airline/hotel data to reduce false positives on legitimate travel.", "signal": None},
    ],
    "Off-Hours Activity": [
        {"step": 1, "title": "Verify Transaction Time", "description": "Is this transaction occurring during unusual hours (midnight to 5 AM)? Most legitimate transactions happen during business hours. Night-time activity is 3x more likely to be fraud.", "signal": "time_of_day"},
        {"step": 2, "title": "Check Customer's Normal Pattern", "description": "Does this customer typically transact at odd hours? Some customers work night shifts. Compare against their 90-day behavioral baseline.", "signal": None},
        {"step": 3, "title": "Look for Combined Signals", "description": "Off-hours activity alone is weak. But combined with a new device, new beneficiary, or high velocity — it becomes a strong compound signal.", "signal": None},
    ],
    "High-Risk Country": [
        {"step": 1, "title": "Check FATF Status", "description": "Is the destination country on the FATF grey list or blacklist? High-risk jurisdictions require enhanced due diligence under AML regulations.", "signal": "country_risk_score"},
        {"step": 2, "title": "Review Transaction Purpose", "description": "What is the stated purpose of the transfer? International wires to high-risk countries for 'investment' or 'business services' are common money laundering patterns.", "signal": None},
        {"step": 3, "title": "Check SAR Threshold", "description": "Does this transaction trigger Suspicious Activity Report (SAR) filing requirements? Review regulatory reporting thresholds for the destination country.", "signal": "amount"},
        {"step": 4, "title": "Apply Enhanced Due Diligence", "description": "Collect additional documentation — source of funds, purpose of transfer, relationship with beneficiary. Required under RBI/FATF guidelines for high-risk corridors.", "signal": None},
    ],
    "New Account": [
        {"step": 1, "title": "Review Account Opening Details", "description": "How was the account opened? Online accounts with minimal KYC verification are higher risk. Check the documents submitted during onboarding.", "signal": "account_age_days"},
        {"step": 2, "title": "Check for Synthetic Identity", "description": "Is this a real person? Synthetic identities combine real and fabricated information. Cross-check name, date of birth, and address against multiple databases.", "signal": None},
        {"step": 3, "title": "Assess Bust-Out Risk", "description": "New accounts that rapidly increase transaction volume and amount are exhibiting bust-out behavior — building trust before committing fraud.", "signal": "num_transactions_1h"},
        {"step": 4, "title": "Review Credit Application", "description": "If credit was involved, check for application fraud indicators — inflated income, recently created email addresses, forwarded phone numbers.", "signal": "credit_score"},
    ],
    "Credit Risk": [
        {"step": 1, "title": "Review Credit Score Context", "description": "A low credit score alone doesn't indicate fraud, but it correlates with financial stress that increases vulnerability to mule recruitment or bust-out schemes.", "signal": "credit_score"},
        {"step": 2, "title": "Check Recent Credit Changes", "description": "Has the credit score dropped significantly recently? Rapid deterioration combined with unusual transactions suggests financial distress-driven fraud.", "signal": None},
        {"step": 3, "title": "Assess Mule Account Risk", "description": "Is this account being used to receive and forward funds? Check for rapid in-and-out transaction patterns typical of money mule activity.", "signal": "amount"},
    ],
    "Large Amount": [
        {"step": 1, "title": "Compare to Customer Baseline", "description": "Is this amount significantly larger than the customer's average transaction? Amounts 5x or more above the baseline are high-risk.", "signal": "amount"},
        {"step": 2, "title": "Check Family Guardian Status", "description": "If this is a customer transfer above £5,000, has it been approved by the designated family guardian? Unapproved large transfers should be held.", "signal": None},
        {"step": 3, "title": "Verify RBI Cooling Period", "description": "Is the cooling period still active? Large transfers have mandatory hold periods. Do not process until the cooling period has expired.", "signal": None},
        {"step": 4, "title": "Review Structuring Risk", "description": "Check if the customer has made multiple transactions just below reporting thresholds. Structuring (smurfing) is a money laundering technique.", "signal": None},
    ],
}

def get_copilot_steps(pattern: str) -> list[dict]:
    """Return investigation copilot steps for a given fraud pattern."""
    return COPILOT_STEPS.get(pattern, COPILOT_STEPS.get("New Beneficiary", []))
