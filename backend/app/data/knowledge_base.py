"""
FraudLens Knowledge Base
25 curated documents spanning fraud case studies, pattern guides,
investigation playbooks, and regulatory guidance.
Used by the RAG engine to ground AI explanations in real-world context.
"""

FRAUD_DOCUMENTS = [

    # ── CASE STUDIES ─────────────────────────────────────────────────────────

    {
        "id": "case-001",
        "category": "Case Study",
        "title": "Velocity Attack via SIM Swap — Account Takeover",
        "tags": ["velocity", "account_takeover", "sim_swap", "mobile", "new_device"],
        "outcome": "fraud",
        "content": (
            "A customer's phone number was ported to an attacker-controlled SIM without consent. "
            "Within 90 minutes the attacker logged in from a new device (device age: 0 days), "
            "received OTPs via the hijacked number, and initiated 11 transactions totalling £34,200 "
            "across cryptocurrency exchanges and wire transfers. "
            "Velocity was the clearest signal: 11 transactions in under one hour from a device never seen before. "
            "The customer was abroad and had no knowledge of the transactions. "
            "The fraud model scored the first transaction at 0.91, flagging both new-device and velocity indicators. "
            "Investigation revealed the SIM swap request had been approved by a carrier store employee using only a driver's licence number. "
            "Resolution: all transactions reversed; SIM swap controls tightened; "
            "customer enrolled in biometric re-authentication for high-value transfers. "
            "Lesson: new device + high velocity + night-time activity is a high-confidence SIM-swap fingerprint."
        ),
    },

    {
        "id": "case-002",
        "category": "Case Study",
        "title": "Authorised Push Payment (APP) Scam — Investment Fraud",
        "tags": ["app_fraud", "investment_scam", "new_beneficiary", "large_amount", "wire_transfer"],
        "outcome": "fraud",
        "content": (
            "A retired teacher was contacted by phone by someone claiming to be from her bank's 'fraud prevention team'. "
            "She was told her savings were at risk and instructed to transfer £22,000 to a 'safe account'. "
            "The transfer was authorised by the customer (hence 'authorised push payment') but was directed to a money-mule account. "
            "The new-beneficiary flag was the key signal: first-ever transfer to this sort code, above £5,000, "
            "instruction came via phone (no in-app initiation). "
            "Risk score: 0.88. Pattern: New Beneficiary + Large Amount. "
            "The analyst contacted the customer who confirmed the call but believed it was genuine. "
            "The bank invoked the Contingent Reimbursement Model (CRM) code and refunded the customer in full. "
            "Lesson: APP fraud almost always involves a new beneficiary, urgency language, and an unusually large amount. "
            "Always verify via a registered callback number before processing."
        ),
    },

    {
        "id": "case-003",
        "category": "Case Study",
        "title": "Card Not Present Fraud — E-commerce Credential Stuffing",
        "tags": ["card_not_present", "ecommerce", "credential_stuffing", "velocity", "electronics"],
        "outcome": "fraud",
        "content": (
            "A botnet ran 8,400 credential pairs against a retailer's checkout in 20 minutes. "
            "Successful logins immediately attempted high-value electronics purchases (average £1,200). "
            "From the card issuer's perspective, multiple cards showed: 8+ online transactions in one hour, "
            "all with electronics merchants, all new beneficiaries, from IP ranges in Eastern Europe. "
            "Country risk scores averaged 0.72. Velocity was the dominant SHAP feature. "
            "The fraud model caught 94% of fraudulent transactions within the first batch. "
            "False positive rate on legitimate e-commerce transactions was 1.8%. "
            "Investigation method: IP geolocation + device fingerprint matching confirmed bot traffic. "
            "Resolution: all fraudulent orders blocked at warehouse; cards re-issued. "
            "Lesson: velocity + high country risk + electronics merchant type is a classic CNP fraud signature."
        ),
    },

    {
        "id": "case-004",
        "category": "Case Study",
        "title": "Elder Financial Abuse — Carer Exploitation",
        "tags": ["elder_abuse", "family", "new_beneficiary", "large_amount", "bank_transfer"],
        "outcome": "fraud",
        "content": (
            "An 81-year-old account holder began making weekly bank transfers of £2,000-£4,000 to "
            "a previously unknown beneficiary. Over 6 weeks, £47,000 was transferred. "
            "The transfers were flagged by the new-beneficiary rule on week 2, but the analyst at the time "
            "accepted the customer's verbal confirmation that the transfers were intentional. "
            "In week 6 a senior analyst escalated after noticing the pattern of regularity and rising amounts. "
            "A welfare call revealed the customer's live-in carer had gained PIN access and was coercing transfers. "
            "Police were involved; the carer was charged. £31,000 was recovered. "
            "Lesson: regular new-beneficiary transfers with gradually increasing amounts in elderly accounts "
            "are a high-confidence elder abuse signal. Third-party consented callbacks are essential. "
            "Family Guardian approval features are specifically designed to prevent this pattern."
        ),
    },

    {
        "id": "case-005",
        "category": "Case Study",
        "title": "Cryptocurrency Laundering — Money Mule Chain",
        "tags": ["cryptocurrency", "laundering", "high_risk_country", "velocity", "new_beneficiary"],
        "outcome": "fraud",
        "content": (
            "A network of 14 mule accounts received bank transfers of £3,000-£8,000 from compromised accounts, "
            "then immediately converted the funds to Bitcoin via three separate exchanges. "
            "Each leg of the chain showed: transaction to new beneficiary, rapid follow-on transactions, "
            "cryptocurrency merchant type, high country risk (exchanges registered offshore). "
            "The fraud model flagged the source transactions at 0.87-0.94 risk scores. "
            "Chain analysis traced funds through Bitcoin mixers to a darknet marketplace wallet. "
            "JMLIT referral was made; 9 mule accounts were frozen within 48 hours. "
            "Lesson: any transaction chain ending in cryptocurrency + new beneficiary + offshore country risk "
            "is a strong laundering indicator. Escalate for SAR filing if confirmed. "
            "RBI's 4-hour cryptocurrency cooling period is specifically designed to allow time for such pattern detection."
        ),
    },

    {
        "id": "case-006",
        "category": "Case Study",
        "title": "Synthetic Identity Fraud — First-Party Credit Bust-Out",
        "tags": ["synthetic_identity", "new_account", "credit_risk", "large_amount"],
        "outcome": "fraud",
        "content": (
            "A fraudster constructed a synthetic identity using a real National Insurance number "
            "belonging to a minor, a fabricated address history, and a manufactured employment record. "
            "The account was 47 days old when it began transacting heavily. "
            "Initial behaviour was normal (small grocery and pharmacy purchases) to build a transaction history. "
            "In week 7, the account submitted four large transfers totalling £18,500 in 36 hours. "
            "SHAP features: account age (47 days) and large amount were top contributors. "
            "Credit score on the synthetic identity was 714 — artificially inflated via controlled credit-building. "
            "The identity passed standard KYC checks. The fraud was discovered when the NI owner (now adult) "
            "applied for their first credit product and found an adverse history. "
            "Lesson: new account (< 90 days) + rapidly escalating transaction amounts is a bust-out precursor. "
            "Always weight account age heavily for large-amount transfers."
        ),
    },

    {
        "id": "case-007",
        "category": "Case Study",
        "title": "CEO Impersonation — International Wire Fraud (BEC)",
        "tags": ["bec", "ceo_impersonation", "international_wire", "large_amount", "high_risk_country"],
        "outcome": "fraud",
        "content": (
            "A finance manager received an email appearing to come from the company CEO instructing an urgent "
            "wire transfer of £145,000 to a Hong Kong supplier. The email domain was a lookalike. "
            "The transaction was submitted through business banking: international wire, new beneficiary, £145,000, "
            "submitted at 07:40 on a Monday (before normal team hours). "
            "Country risk score: 0.68. Distance from typical transaction geography: 9,200km. "
            "Risk score from the model: 0.96. Pattern: Geographic Anomaly + Large Amount. "
            "The transaction was held in the RBI-mandated 2-hour international wire cooling period. "
            "The analyst called the CEO's mobile — confirmed no such instruction was given. "
            "Transfer blocked. £145,000 saved. "
            "Lesson: BEC transactions almost always combine international wire + new beneficiary + unusual hour. "
            "The cooling period for international wires is critical; it provides the investigation window."
        ),
    },

    {
        "id": "case-008",
        "category": "Case Study",
        "title": "Romance Scam — Long-Term Social Engineering",
        "tags": ["romance_scam", "app_fraud", "large_amount", "new_beneficiary", "international_wire"],
        "outcome": "fraud",
        "content": (
            "A customer met someone on a dating app who claimed to be a military doctor working overseas. "
            "After 4 months of daily contact, the 'doctor' asked for help covering a hospital fee of £8,000. "
            "The customer made 6 transfers over 3 months totalling £41,000, all to new beneficiaries "
            "(different accounts each time to avoid suspicion). "
            "Risk model flagged transaction 3 (£7,500 new beneficiary international wire) at 0.89. "
            "The analyst's call was met with strong resistance — the customer was emotionally invested. "
            "A senior analyst with romance-scam training gently walked through the red flags. "
            "Transfers 4-6 were blocked. The customer eventually reported the scam to Action Fraud. "
            "Lesson: repeated new-beneficiary international wires with different destination accounts over weeks "
            "is a romance-scam fingerprint. Customer empathy is as important as technical analysis in this pattern."
        ),
    },

    # ── PATTERN GUIDES ────────────────────────────────────────────────────────

    {
        "id": "guide-001",
        "category": "Pattern Guide",
        "title": "Velocity Attack Pattern — Detection and Response",
        "tags": ["velocity", "account_takeover", "botnet"],
        "content": (
            "Velocity attacks occur when a compromised account or a botnet submits an unusually high number of "
            "transactions in a short window. Key indicators: "
            "• 5+ transactions in one hour (low-risk baseline: 1-2 per hour for personal accounts). "
            "• Each transaction attempts maximum allowed limits. "
            "• Mix of transfer types (bank + crypto + card) to spread across detection systems. "
            "• Often accompanied by a device or IP change at the session start. "
            "SHAP signature: num_transactions_1h dominates, usually with device_age as secondary driver. "
            "Investigation steps: "
            "1. Verify whether all transactions were initiated in the same authenticated session. "
            "2. Check device fingerprint against account's registered devices. "
            "3. Confirm geolocation of the login session matches customer's known location. "
            "4. Call customer on registered number — do not use numbers provided in the transaction notes. "
            "Response: block further transactions from this session, trigger step-up authentication, "
            "initiate account review. If confirmed fraud, raise SAR within 24 hours."
        ),
    },

    {
        "id": "guide-002",
        "category": "Pattern Guide",
        "title": "New Device / Account Takeover — Detection Guide",
        "tags": ["new_device", "account_takeover", "device_age"],
        "content": (
            "Account takeover (ATO) via a new or unknown device is one of the most common fraud vectors. "
            "Red flags: device age 0-3 days, login from a new IP subnet, immediate high-value transaction, "
            "no prior pattern of using multiple devices on this account. "
            "SHAP signature: device_age_days is the top negative contributor (very young device significantly raises risk). "
            "ATO is often preceded by: credential phishing, data breach credential reuse, SIM swap. "
            "Investigation steps: "
            "1. Pull the full login history for this account — when did the new device first appear? "
            "2. Was the password reset in the 24 hours before the transaction? "
            "3. Were there failed login attempts before the successful session? "
            "4. Does the device fingerprint match any known fraud device list? "
            "5. Authenticate the customer via out-of-band channel (phone call to registered number). "
            "If ATO confirmed: block all pending transactions, force password reset, re-issue cards, "
            "file SAR if losses exceed £500 or if criminal method is apparent."
        ),
    },

    {
        "id": "guide-003",
        "category": "Pattern Guide",
        "title": "Geographic Anomaly — Distance from Home Transactions",
        "tags": ["geographic_anomaly", "distance", "travel", "card_present"],
        "content": (
            "Geographic anomaly flags fire when a transaction occurs significantly farther from the account holder's "
            "registered address or typical transaction geography than historical patterns suggest. "
            "Risk thresholds: > 500km elevated risk; > 2,000km high risk; > 5,000km very high risk. "
            "Context matters significantly: "
            "• Has the customer travelled in the past 30 days (check booking/travel transactions)? "
            "• Is the merchant in a tourist area consistent with holiday patterns? "
            "• Is the transaction currency different from the account's home currency? "
            "• Did the customer notify the bank of travel? "
            "SHAP signature: distance_from_home_km is a secondary-to-primary driver depending on distance. "
            "False positives are common here — always check for prior travel-related transactions before blocking. "
            "Low credit scores + large distances + off-hours is the highest-risk combination. "
            "Investigation: verify travel via flight booking transactions or customer call. "
            "For CNP (online) transactions, geographic distance from home is less predictive than for card-present."
        ),
    },

    {
        "id": "guide-004",
        "category": "Pattern Guide",
        "title": "Off-Hours Transactions — Timing Risk Signals",
        "tags": ["off_hours", "timing", "night", "account_takeover"],
        "content": (
            "Transactions between 23:00 and 05:00 local time carry elevated fraud risk for two reasons: "
            "1. Genuine customers rarely need to transact at these hours. "
            "2. Fraud operations often run overnight to exploit reduced analyst staffing. "
            "The time_of_day SHAP feature contributes positively to fraud risk for hours 0-4 and 23. "
            "However, off-hours alone is a weak signal. It becomes highly significant when combined with: "
            "• New device or IP (ATO pattern). "
            "• High velocity (burst of transactions). "
            "• Large amount. "
            "• International destination. "
            "Cross-border fraudsters deliberately exploit time-zone differences: a 23:00 transaction in the UK "
            "may be 08:00 local time for the fraud operator in another time zone. "
            "Investigation: check whether the customer has any history of night-time transactions "
            "(e.g., shift workers legitimately transact at odd hours). "
            "Key question: is the customer awake and reachable at this hour?"
        ),
    },

    {
        "id": "guide-005",
        "category": "Pattern Guide",
        "title": "High-Risk Country Transfers — Country Risk Scoring",
        "tags": ["country_risk", "high_risk_country", "international", "aml"],
        "content": (
            "Country risk score (0-1) reflects a jurisdiction's exposure to financial crime based on: "
            "FATF grey/blacklist status, Transparency International CPI, Basel AML Index, "
            "and known nexus to specific fraud typologies. "
            "Score bands: 0.00-0.25 low; 0.26-0.50 medium; 0.51-0.75 high; 0.76-1.00 very high. "
            "Common high-risk jurisdictions in BFSI fraud: cryptocurrency exchanges in unregulated territories, "
            "certain Eastern European, West African, and Southeast Asian financial intermediaries. "
            "Country risk is rarely sufficient alone — look for combinations: "
            "• High country risk + new beneficiary + large amount = strong AML/fraud signal. "
            "• High country risk + cryptocurrency = very high laundering indicator. "
            "• High country risk + low account age = potential mule account. "
            "FATF recommendation: transactions to high-risk jurisdictions above threshold (usually £3,000) "
            "should trigger enhanced due diligence (EDD) regardless of fraud model score. "
            "Required documentation: beneficial owner details, stated purpose, relationship to recipient."
        ),
    },

    {
        "id": "guide-006",
        "category": "Pattern Guide",
        "title": "Large Amount Suspicious Activity — Threshold Reporting",
        "tags": ["large_amount", "sar", "threshold", "aml"],
        "content": (
            "Large-value transactions are a primary AML red flag and often co-occur with fraud patterns. "
            "UK reporting threshold for Suspicious Activity Reports (SARs): there is no fixed monetary threshold — "
            "suspicion is the trigger, not amount. However, in practice, transactions above £10,000 receive enhanced scrutiny. "
            "Structuring: be alert to multiple transactions just below round thresholds (e.g., nine transfers of £9,500). "
            "This deliberate sub-threshold behaviour is itself suspicious. "
            "Large amounts combined with: "
            "• New account (< 90 days) — synthetic identity bust-out risk. "
            "• New beneficiary — APP scam or mule payment risk. "
            "• Off-hours timing — ATO risk. "
            "• Cryptocurrency destination — laundering risk. "
            "SHAP behaviour: the amount feature typically has a smaller SHAP value than velocity or device age; "
            "it amplifies other signals rather than being the primary driver. "
            "SAR filing is mandatory if you know, suspect, or have reasonable grounds to suspect "
            "that someone is engaged in, or attempting, money laundering or terrorist financing."
        ),
    },

    # ── INVESTIGATION PLAYBOOKS ───────────────────────────────────────────────

    {
        "id": "play-001",
        "category": "Investigation Playbook",
        "title": "Authorised Push Payment (APP) — Investigation Checklist",
        "tags": ["app_fraud", "new_beneficiary", "investigation", "customer_call"],
        "content": (
            "APP fraud occurs when a customer is deceived into authorising a payment themselves. "
            "It is the fastest-growing fraud type in the UK. Investigation steps: "
            "1. NEVER contact the customer via details provided in the suspicious transaction. "
            "   Always use the registered mobile number in the core banking system. "
            "2. Ask open questions: 'Can you tell me about the reason for this transfer today?' "
            "   Do not mention fraud initially — let the customer describe the context. "
            "3. Red flags in the customer's explanation: urgency ('my savings are at risk'), "
            "   authority ('the bank/HMRC/police told me to'), intimidation ('don't tell anyone'). "
            "4. Check if the beneficiary account has appeared in the Confirmation of Payee (CoP) system. "
            "   Mismatch between stated payee name and CoP name is a strong fraud indicator. "
            "5. Review the customer's transaction history for prior contact patterns "
            "   (e.g., many prior failed payment attempts to same sort code). "
            "6. If fraud confirmed: invoke CRM code, block transfer, report to UK Finance APP scam register, "
            "   file SAR, refer customer to fraud support services. "
            "Decision threshold: if in doubt, delay — a 30-minute hold to complete due diligence "
            "is far less costly than an unrecoverable £50,000 loss."
        ),
    },

    {
        "id": "play-002",
        "category": "Investigation Playbook",
        "title": "Cryptocurrency Transaction — Investigation Playbook",
        "tags": ["cryptocurrency", "investigation", "aml", "chain_analysis"],
        "content": (
            "Cryptocurrency transactions carry elevated risk due to pseudonymity and transaction irreversibility. "
            "Once funds reach a self-custody wallet, recovery is extremely unlikely. Investigation steps: "
            "1. Identify the exchange or platform receiving the funds. "
            "   Regulated UK exchanges must comply with FCA registration requirements. "
            "2. Check if the exchange is on the FCA's registered crypto assets list at fca.org.uk/crypto. "
            "   Unregistered exchanges are a major red flag. "
            "3. Ask the customer: what cryptocurrency are they buying? For what purpose? "
            "   Investment, ransomware payment, and romance scam payments are all common legitimate-seeming reasons. "
            "4. Ransom payment red flag: customer mentions receiving an unusual email or message from unknown parties. "
            "5. Investment scam red flag: customer was contacted unsolicited with a guaranteed return offer. "
            "6. Apply the RBI 4-hour cryptocurrency cooling period — do not waive this for any reason. "
            "7. If suspicion persists after customer contact: block and file SAR. "
            "   Use the National Cyber Security Centre's report at report.ncsc.gov.uk. "
            "8. Preserve all transaction metadata for law enforcement use."
        ),
    },

    {
        "id": "play-003",
        "category": "Investigation Playbook",
        "title": "Account Takeover — Step-by-Step Investigation",
        "tags": ["account_takeover", "investigation", "device", "session"],
        "content": (
            "Account takeover (ATO) happens when an attacker gains access to a legitimate customer's account. "
            "The fastest investigative path: "
            "1. Check login timestamp vs. transaction timestamp — are they within seconds of each other? "
            "   Attackers log in and immediately initiate transactions. "
            "2. Pull the authenticating device's fingerprint. Compare against the account's device history. "
            "   First-appearance device + immediate large transaction = high-confidence ATO. "
            "3. Check whether the account's email or password was changed in the 30 minutes before login. "
            "   Attackers often change credentials to lock out the real owner. "
            "4. Check for password reset trigger: was the reset via SMS, email, or security questions? "
            "   SMS resets can be hijacked via SIM swap. "
            "5. Call the customer at the registered number. "
            "   If customer denies the transaction — this is confirmed ATO. "
            "   If no answer — treat as suspected ATO and block pending transactions. "
            "6. If ATO confirmed: immediately block all outbound transactions, freeze the account, "
            "   force a full credential reset, issue replacement cards, and open a fraud case. "
            "7. File internal fraud report and regulatory notification if losses exceed £10,000."
        ),
    },

    {
        "id": "play-004",
        "category": "Investigation Playbook",
        "title": "International Wire Investigation — Enhanced Due Diligence",
        "tags": ["international_wire", "investigation", "edd", "bec", "country_risk"],
        "content": (
            "International wire transfers carry the highest recovery failure rate of any payment type. "
            "Once cleared internationally, recovery requires foreign law enforcement cooperation — often impossible. "
            "Enhanced Due Diligence (EDD) checklist: "
            "1. Verify the ultimate beneficial owner (UBO) of the receiving account. "
            "   Ask the customer for a copy of the invoice or contract they are paying against. "
            "2. Confirm the instruction source: was this initiated online by the customer, "
            "   by phone instruction, or via email? Phone/email instructions are BEC red flags. "
            "3. Cross-reference the receiving bank's country against FATF grey/black lists. "
            "4. For business payments: call the supposed supplier on a number from your own research "
            "   (not the number in the invoice — BEC attackers swap contact details). "
            "5. Check whether the payment instruction arrived unusually (email domain lookalike, "
            "   WhatsApp message, urgent tone, request for secrecy). "
            "6. Apply the mandatory 2-hour RBI cooling window for international wires — "
            "   this window exists specifically to allow EDD to be completed. "
            "7. If EDD cannot be satisfactorily completed within the cooling period: decline and request re-submission with supporting documentation."
        ),
    },

    # ── REGULATORY GUIDANCE ───────────────────────────────────────────────────

    {
        "id": "reg-001",
        "category": "Regulatory Guidance",
        "title": "RBI Cooling Period Framework — Transaction Hold Guidelines",
        "tags": ["rbi", "cooling_period", "regulatory", "hold"],
        "content": (
            "The Reserve Bank of India (and analogous UK FCA/PSD2 guidance) mandates transaction hold periods "
            "to provide fraud detection teams an investigation window before irreversible payment execution. "
            "Cooling period schedule: "
            "• Card payments: 15 minutes (low reversibility risk, network chargeback available). "
            "• Bank transfers (domestic): 30 minutes (faster payments — near-irreversible once cleared). "
            "• Mobile payments: 30 minutes (UPI/IMPS equivalent — same risk profile as bank transfer). "
            "• International wire transfers: 120 minutes (2 hours) — highest recovery failure rate. "
            "• Cryptocurrency: 240 minutes (4 hours) — irreversible on settlement. "
            "During the cooling period the bank must: "
            "1. Run automated fraud model scoring. "
            "2. Apply beneficiary blacklist/watchlist screening. "
            "3. Complete AML transaction monitoring. "
            "4. For large-value transfers (above ₹2 lakh / £2,000): additional manual review recommended. "
            "The cooling period cannot be waived by branch staff or on customer request without senior manager approval. "
            "Customers must be notified at point of transaction initiation that a hold applies."
        ),
    },

    {
        "id": "reg-002",
        "category": "Regulatory Guidance",
        "title": "SAR Filing — When, How, and What to Include",
        "tags": ["sar", "regulatory", "aml", "reporting"],
        "content": (
            "A Suspicious Activity Report (SAR) must be filed with the National Crime Agency (UK) / "
            "Financial Intelligence Unit (India) when you know, suspect, or have reasonable grounds to suspect "
            "that a person is engaged in money laundering or terrorist financing. "
            "Filing triggers for fraud analysts: "
            "• Transaction confirmed as fraud and criminal method is apparent (ATO, APP, BEC). "
            "• Chain of transactions that appear to be layering or integration of criminal proceeds. "
            "• Customer is uncontactable and multiple high-risk indicators are present. "
            "• Transaction matches a known typology (cryptocurrency + velocity + new account). "
            "What to include in a SAR: "
            "1. Transaction details (amount, date, beneficiary, reference). "
            "2. Why it is suspicious — specific facts, not just model scores. "
            "3. Customer profile details (account age, credit score context). "
            "4. Actions taken (transaction blocked/allowed, customer contacted). "
            "5. Any related accounts or beneficiaries. "
            "Do NOT tip off the subject of the SAR. "
            "Filing deadline: as soon as practicable after suspicion arises (within 24 hours for high-risk cases). "
            "Keep a copy of all evidence used in the SAR decision in the case management system."
        ),
    },

    {
        "id": "reg-003",
        "category": "Regulatory Guidance",
        "title": "FATF Red Flags for Wire Transfers and Correspondent Banking",
        "tags": ["fatf", "wire_transfer", "regulatory", "aml", "country_risk"],
        "content": (
            "The Financial Action Task Force (FATF) has published red flags specific to wire transfer fraud and AML. "
            "Key red flags for payment analysts: "
            "Geographic: transaction routed through a FATF grey/black listed jurisdiction; "
            "multiple intermediary banks with no clear business rationale; "
            "beneficiary country has weak AML controls. "
            "Structural: round-number transactions just below reporting thresholds (structuring); "
            "rapid movement of funds through multiple accounts (layering); "
            "immediate conversion to cryptocurrency or cash upon receipt. "
            "Behavioural: customer is evasive about purpose of transfer; "
            "transaction is inconsistent with known customer business or personal profile; "
            "customer requests urgency or secrecy; "
            "instruction source cannot be independently verified. "
            "FATF Recommendation 16 (the 'Travel Rule'): financial institutions must include "
            "originator and beneficiary information with all cross-border wire transfers above USD 1,000. "
            "Missing SWIFT fields (originator name, address, account number) are themselves a red flag. "
            "Risk-based approach: enhanced due diligence is proportionate to the FATF risk rating of the jurisdiction."
        ),
    },

    {
        "id": "reg-004",
        "category": "Regulatory Guidance",
        "title": "PSD2 Strong Customer Authentication (SCA) Requirements",
        "tags": ["psd2", "sca", "authentication", "regulatory", "card_payment"],
        "content": (
            "Under PSD2/UK equivalent regulations, Strong Customer Authentication (SCA) is required "
            "for electronic payment transactions. SCA combines at least two of: "
            "• Knowledge (PIN, password, security question). "
            "• Possession (phone, card, token). "
            "• Inherence (biometric — fingerprint, face ID, voice). "
            "SCA exemptions (where fraud model score is below threshold): "
            "• Transactions under £30 (contactless limit). "
            "• Trusted beneficiary (customer has pre-whitelisted). "
            "• Recurring payments of the same amount. "
            "• Low-risk transactions (issuer fraud rate < 0.13%). "
            "Relevance to fraud analysis: if a transaction bypassed SCA via an exemption "
            "but is now flagged by the fraud model, the SCA exemption decision must be reviewed. "
            "Transaction Risk Analysis (TRA) exemption: only applies if the issuer's overall fraud rate "
            "is below the relevant reference fraud rate. "
            "Liability shift: if SCA was applied and customer authorised, liability shifts to payer's bank. "
            "If SCA was bypassed via exemption and fraud occurred, liability may rest with the issuer."
        ),
    },

    {
        "id": "reg-005",
        "category": "Regulatory Guidance",
        "title": "Contingent Reimbursement Model (CRM) — APP Scam Refund Framework",
        "tags": ["crm", "app_fraud", "refund", "regulatory", "customer_protection"],
        "content": (
            "The Contingent Reimbursement Model (CRM) code sets out when banks must reimburse "
            "victims of Authorised Push Payment (APP) fraud. "
            "Banks must reimburse customers who: "
            "• Did not authorise the payment (ATO — always reimburse). "
            "• Authorised the payment but were deceived (APP — reimburse if customer took reasonable care). "
            "Customer must not be reimbursed if they: "
            "• Had clear warning from the bank and ignored it. "
            "• Were grossly negligent (shared PIN, ignored obvious red flags). "
            "• Are making a fraudulent claim (first-party fraud). "
            "For FraudLens analysts: when you contact a customer and they confirm they authorised "
            "the payment based on a deceptive instruction, document: "
            "1. The exact nature of the deception (impersonation, investment scam, romance, etc.). "
            "2. Whether the bank provided any warning before execution. "
            "3. The customer's vulnerability factors (age, mental health, financial distress). "
            "Vulnerable customers receive enhanced protections under the CRM. "
            "From October 2024: mandatory reimbursement up to £415,000 for in-scope APP scam victims "
            "under the PSR framework applies to all UK payment service providers."
        ),
    },

    {
        "id": "reg-006",
        "category": "Regulatory Guidance",
        "title": "Family Guardian and Third-Party Consent in Banking",
        "tags": ["family_guardian", "elder_protection", "third_party", "consent", "regulatory"],
        "content": (
            "Third-party consent and family guardian arrangements are increasingly recognised in banking "
            "as essential protections against elder financial abuse and coercion. "
            "Regulatory basis: FCA Consumer Duty (2023) requires firms to act to deliver good outcomes for "
            "retail customers, including protecting vulnerable customers from foreseeable harm. "
            "Family Guardian implementation guidelines: "
            "• The account holder must actively consent to the guardian arrangement. "
            "• The guardian cannot prevent the account holder from accessing their own funds for essential spending. "
            "• Guardian approval thresholds should be risk-proportionate (e.g., transfers above £5,000). "
            "• Guardian approval is an additional control — it does not replace fraud analyst review. "
            "• Declining a guardian's approval request does not in itself create a liability for the bank. "
            "In the FraudLens system: when a large transfer is pending family guardian approval, "
            "the analyst should note this status. If the guardian rejects the transfer, document the rejection reason. "
            "If the account holder disputes the guardian rejection, invoke the bank's dispute resolution process. "
            "The cooling period runs concurrently with the guardian approval window, not sequentially."
        ),
    },

    {
        "id": "reg-007",
        "category": "Regulatory Guidance",
        "title": "New Beneficiary Safeguards — Confirmation of Payee and CASS",
        "tags": ["new_beneficiary", "cop", "regulatory", "verification"],
        "content": (
            "Confirmation of Payee (CoP) is a name-checking service introduced by Pay.UK that helps "
            "prevent misdirected payments and APP fraud when setting up new beneficiaries. "
            "How CoP works: when a customer enters a new sort code and account number, "
            "the bank queries the payee's bank to confirm the account holder's name matches. "
            "Response codes: "
            "• Match — proceed normally. "
            "• Close match — warn customer, ask them to confirm. "
            "• No match — warn customer strongly; require additional confirmation. "
            "• Unavailable — the payee's bank is not CoP-enabled (older institutions). "
            "CoP limitations: it only confirms the name on the account, not that the account is legitimate. "
            "Money mules often use real names. CoP is one layer, not a complete solution. "
            "For new beneficiary transactions flagged by the fraud model: "
            "1. Check CoP result — was there a match or warning? "
            "2. Check the sort code against the Vocalink sort code directory for irregularities. "
            "3. Apply the RBI/UK cooling period before release. "
            "4. For amounts above £5,000: always call the customer to confirm. "
            "5. Document the CoP result in the transaction decision notes."
        ),
    },

    # ── ADDITIONAL CONTEXTUAL GUIDES ─────────────────────────────────────────

    {
        "id": "guide-007",
        "category": "Pattern Guide",
        "title": "Credit Score as Fraud Indicator — Interpretation Guide",
        "tags": ["credit_score", "synthetic_identity", "new_account", "first_party_fraud"],
        "content": (
            "Credit score in fraud detection is a nuanced signal — high scores can indicate legitimacy "
            "OR a carefully constructed synthetic identity. Key interpretations: "
            "Low credit score (< 600) + large transfer: elevated risk — suggests financial distress "
            "that could motivate first-party fraud, or a real account being used as a mule. "
            "High credit score (> 750) + new account + large transfer: synthetic identity bust-out risk — "
            "the score is artificially inflated via credit-building products. "
            "Mid-range score (620-720) + high velocity + new device: ATO on a real customer's account. "
            "The credit score SHAP feature typically has a small magnitude because it is a weak standalone signal. "
            "It gains significance in combination with account_age_days and amount. "
            "Do not use credit score alone as a reason to approve or decline a flagged transaction. "
            "An 800 credit score does not preclude ATO fraud."
        ),
    },

    {
        "id": "guide-008",
        "category": "Pattern Guide",
        "title": "Mobile Payment Fraud — UPI, Apple Pay, and Contactless Patterns",
        "tags": ["mobile_payment", "upi", "contactless", "velocity", "small_amount"],
        "content": (
            "Mobile payment fraud (UPI, IMPS, Apple/Google Pay) has distinct characteristics: "
            "• Transactions are typically small (< £500) but high-velocity. "
            "• Fraudsters often test compromised accounts with £1-£5 micro-transactions first. "
            "• Mobile payment fraud is frequently linked to device compromise (malware, stalkerware). "
            "• QR code scams: customer is tricked into scanning a malicious QR code that initiates payment. "
            "   Red flag: customer reports clicking a 'collect payment' QR but money left their account. "
            "• UPI PIN harvesting: customer entered PIN on a fake UPI screen ('vishing' call support). "
            "Detection: a sequence of small mobile payments followed by a large transfer is a common "
            "account-testing pattern. The micro-transactions are the precursor signal. "
            "Investigation: check device OS version and whether the banking app has been sideloaded "
            "or accessed via a screen-sharing session. "
            "Response: mobile payment fraud often resolves quickly if the mule account is identified — "
            "contact the receiving bank's fraud team immediately for a return of funds request."
        ),
    },

]

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from core.supabase_client import supabase

def load_documents():
    try:
        response = supabase.table("fraud_documents").select("*").execute()
        data = response.data
        if not data:
            for doc in FRAUD_DOCUMENTS:
                supabase.table("fraud_documents").upsert(doc).execute()
            return FRAUD_DOCUMENTS
        return data
    except Exception as e:
        print(f"Error loading documents from Supabase: {e}")
        return FRAUD_DOCUMENTS

def save_documents(docs):
    try:
        for doc in docs:
            supabase.table("fraud_documents").upsert(doc).execute()
    except Exception as e:
        print(f"Error saving documents to Supabase: {e}")

LIVE_DOCUMENTS = load_documents()
