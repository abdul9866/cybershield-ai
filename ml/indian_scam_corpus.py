"""Clearly-labeled supplemental Indian Cyber Fraud corpus for CyberShield AI.

PURPOSE:
The classic public UCI SMS Spam Collection (Almeida & Hidalgo, 2011) contains
5,574 real English SMS messages (ham vs spam) from 2011, which predate modern
Indian cybercrime modalities such as Digital Arrest threats, fake KYC/PAN
suspension SMS, UPI collect scams, and fake WFH/Telegram job offers.

IMPORTANT ACADEMIC DISCLOSURE:
- This module is a curated, clearly labeled supplemental demonstration corpus
  for Indian scam coverage and false-positive reduction on benign Indian bank/UPI alerts.
- Our training script ALWAYS evaluates and reports metrics SEPARATELY on:
  (1) Pure held-out UCI SMS Spam Collection test set (uncontaminated public benchmark)
  (2) Combined held-out test set (UCI + this supplemental corpus)
"""

from __future__ import annotations

# Tuples of (label: 1=fraud / 0=legitimate, category, message)
INDIAN_SCAM_SUPPLEMENT: list[tuple[int, str, str]] = [
    # --- Digital Arrest Scams (fraud = 1) ---
    (1, "digital_arrest", "URGENT: CBI Mumbai Police has registered a money laundering case against your Aadhaar. You are placed under digital arrest. Join Skype video verification immediately or face arrest warrant."),
    (1, "digital_arrest", "TRAI Alert: Your mobile number will be disconnected in 2 hours due to illegal activities. Press 9 to speak with Narcotics Control Bureau officer for clearance."),
    (1, "digital_arrest", "Customs Department Delhi: A FedEx parcel in your name containing drugs and passports was seized. Contact officer immediately for digital arrest clearance and security deposit."),
    (1, "digital_arrest", "Enforcement Directorate Notice: Suspicious hawala transactions linked to your PAN card. Stay on video call for digital arrest verification and transfer refundable amount to RBI safe account."),
    (1, "digital_arrest", "Supreme Court virtual summons issued under PMLA act. Do not disconnect or inform family. Verify bank funds by transferring to government supervision account immediately."),
    (1, "digital_arrest", "Cyber Crime Cell Notice: FIR filed against your phone number for extortion. Complete online arrest verification via WhatsApp video call within 30 minutes."),
    (1, "digital_arrest", "FedEx International: Illegal items detected in your courier to Taiwan. Transfer Rs. 50000 to avoid police warrant and asset freeze."),
    (1, "digital_arrest", "Mumbai Crime Branch: Arrest warrant active on your Aadhaar ID. Cooperate on video call immediately and move savings to court verification account."),
    (1, "digital_arrest", "Income Tax & ED joint raid order: Your bank accounts are under investigation. Pay refundable verification deposit within 1 hour to stop arrest."),
    (1, "digital_arrest", "Police Department Urgent: Your SIM card was used in human trafficking scam. You must remain under digital house arrest until clearance payment is verified."),
    (1, "digital_arrest", "NCB Alert: Drugs seized in parcel booked with your ID. Join official Skype hearing now or local police will arrest you today."),
    (1, "digital_arrest", "TRAI Telecom Notice: Your number is flagged for spam and fraud FIR. Call investigating officer immediately to prevent legal arrest."),
    (1, "digital_arrest", "RBI Vigilance Cell: Transfer funds to secure escrow account for digital investigation. Amount will be refunded after clearance."),
    (1, "digital_arrest", "High Court Cyber Bench: Non-bailable warrant generated against your PAN. Stay connected on video call and do not speak to anyone."),
    (1, "digital_arrest", "CBI Officer here: Your identity was misused by a scammer in HDFC money laundering. Complete remote digital arrest verification right now."),
    (1, "digital_arrest", "Customs Clearance Fraud Alert: Your seized DHL shipment contains banned narcotics. Pay penalty immediately via UPI to close FIR."),

    # --- Fake KYC Update Scams (fraud = 1) ---
    (1, "fake_kyc", "Dear customer, your SBI account will be blocked today due to expired KYC. Update your PAN card immediately at http://sbi-kyc-update.xyz/login"),
    (1, "fake_kyc", "ALERT: Your HDFC NetBanking is suspended because KYC is pending. Click here to complete e-KYC within 24 hours: http://hdfc-verify.top/kyc"),
    (1, "fake_kyc", "Dear Paytm user, your wallet KYC has expired. Your account will be permanently blocked tonight. Update KYC now: http://bit.ly/paytm-kyc-fix"),
    (1, "fake_kyc", "ICICI Bank Alert: PAN link incomplete. Account debit frozen. Verify Aadhaar and PAN immediately at http://icici-pan-update.click"),
    (1, "fake_kyc", "Your PhonePe KYC verification failed. Update details now to continue UPI payments: http://phonepe-kyc-help.online"),
    (1, "fake_kyc", "Dear customer, your electricity connection will be disconnected tonight at 9:30 PM because previous month bill was not updated. Call officer 9876543210 immediately."),
    (1, "fake_kyc", "BESCOM Urgent: Power supply will be cut in 2 hours due to unpaid bill update. Download app and pay Rs 10 verification fee now."),
    (1, "fake_kyc", "Axis Bank Notice: Your YONO/NetBanking KYC expires in 1 hour. Share OTP or click link http://axis-kyc-renew.info to avoid suspension."),
    (1, "fake_kyc", "Dear Customer, your SIM card KYC is incomplete. SIM will be blocked in 24 hours. Call customer care 9123456789 to verify Aadhaar."),
    (1, "fake_kyc", "PAN-Aadhaar linking deadline missed. Rs 10000 penalty applied. Click http://incometax-ekyc-verify.site to submit bank details now."),
    (1, "fake_kyc", "Kotak Bank Alert: Complete video KYC urgently by entering card number, CVV and OTP at http://kotak-kyc.vip"),
    (1, "fake_kyc", "PNB customer, your debit card and account will be closed today. Update KYC immediately using link http://pnb-secure-kyc.link"),
    (1, "fake_kyc", "Your FASTag KYC is deactivated. Update vehicle RC and bank OTP immediately at http://fastag-kyc-update.xyz"),
    (1, "fake_kyc", "Canara Bank Alert: Account frozen due to missing KYC. Download AnyDesk app and call our executive to unblock immediately."),
    (1, "fake_kyc", "EPFO Alert: Your PF KYC is rejected. Re-verify Aadhaar and OTP at http://epfo-member-kyc.shop within 12 hours."),
    (1, "fake_kyc", "India Post: KYC address update required for pending delivery. Click http://indiapost-verify.live and pay Rs 25 redelivery fee."),

    # --- Bank Account Suspension & Impersonation (fraud = 1) ---
    (1, "bank_impersonation", "URGENT: Your bank account has been suspended due to suspicious activity. Verify your ATM PIN and CVV immediately at http://bank-secure-login.xyz"),
    (1, "bank_impersonation", "Dear User, Rs 49,999 debit initiated from your SBI account. If not done by you, click http://sbi-cancel-txn.top immediately and enter OTP."),
    (1, "bank_impersonation", "HDFC Security Warning: Unauthorized login detected from unknown device. Confirm your NetBanking password now to secure account."),
    (1, "bank_impersonation", "Your credit card reward points worth Rs 9,850 are expiring today! Redeem directly to bank account at http://card-rewards-claim.click"),
    (1, "bank_impersonation", "ICICI Card Blocked: Temporary hold placed on your credit card. Call helpline 9988776655 and share card expiry and OTP to reactivate."),
    (1, "bank_impersonation", "Bank of Baroda: Dear customer your account is deactivated. Download QuickSupport app to reactivate online banking immediately."),
    (1, "bank_impersonation", "Axis Credit Card limit increased to Rs 3,50,000. To activate click http://axis-limit-upgrade.online and submit CVV."),
    (1, "bank_impersonation", "RBI Warning: Your account will be seized for verification unless you validate debit card details within 60 minutes."),
    (1, "bank_impersonation", "Your YONO SBI password has expired today. Reset immediately to avoid account lock: http://yono-sbi-reset.site"),
    (1, "bank_impersonation", "ALERT: Suspicious international transaction of Rs 85000 pending. Reply YES or click link to block by verifying OTP."),
    (1, "bank_impersonation", "Dear customer your cheque book and UPI access are suspended. Call bank manager immediately on 9000112233."),
    (1, "bank_impersonation", "Union Bank Alert: Account blocked due to failed biometric login. Click http://unionbank-verify.vip now."),

    # --- OTP & Credential Theft Scams (fraud = 1) ---
    (1, "otp_scam", "Hi, I mistakenly sent my 6-digit verification code to your phone number. Please send the OTP back to me urgently."),
    (1, "otp_scam", "Customer care executive calling from courier department. Please share the 6 digit OTP you just received to confirm parcel delivery."),
    (1, "otp_scam", "Your WhatsApp account is being registered on another device. Send us the 6-digit OTP immediately to secure your chats."),
    (1, "otp_scam", "OLX Buyer: I have sent Rs 15000 advance. Please enter your UPI PIN and share OTP to receive money into your bank account."),
    (1, "otp_scam", "Cashback confirmation pending! Share the OTP received on your registered mobile number to credit Rs 2500 into Paytm wallet."),
    (1, "otp_scam", "Government subsidy Rs 6000 approved under PM scheme. Reply with your bank account number and OTP to release transfer."),
    (1, "otp_scam", "To cancel your unauthorized Amazon Prime renewal of Rs 1499, tell the OTP received on your mobile to our support agent."),
    (1, "otp_scam", "Final warning: Share OTP with bank security officer within 5 minutes or your Rs 2,00,000 FD will be closed."),
    (1, "otp_scam", "Free 5G SIM upgrade approved! Read out the 4 digit OTP to activate high speed data immediately."),
    (1, "otp_scam", "Insurance bonus Rs 45,000 ready. Share Aadhaar OTP to disburse funds directly to your account."),

    # --- Fake Job Offers & Task Scams (fraud = 1) ---
    (1, "fake_job", "Congratulations! Work from home part-time job: Earn Rs 3000 to Rs 8000 daily by liking YouTube videos and rating hotels. Contact HR on Telegram now!"),
    (1, "fake_job", "Amazon Hiring! Flexible WFH data entry job, salary Rs 45000/month. Pay Rs 1500 refundable registration fee to start today."),
    (1, "fake_job", "Urgent vacancy for Flipkart packing work from home. Earn Rs 1500 per day. Message us on WhatsApp 9876501234 immediately."),
    (1, "fake_job", "Dear candidate, you are shortlisted for TCS remote job. Deposit Rs 3500 laptop security fee to receive official offer letter."),
    (1, "fake_job", "Telegram Task Job: Complete 3 prepaid tasks and earn guaranteed 30% commission immediately. Daily income Rs 5000 guaranteed."),
    (1, "fake_job", "Google Maps Review job! Just rate 5 stars and get Rs 150 per review paid instantly via UPI. Join WhatsApp group now."),
    (1, "fake_job", "Selected for international airline job without interview! Send Rs 9999 visa processing fee to confirm seat immediately."),
    (1, "fake_job", "Part-time mobile typing job: No experience needed, earn Rs 25000 weekly. Click http://easy-wfh-income.xyz to pay joining fee."),
    (1, "fake_job", "Infosys direct joining offer! Pay Rs 4999 refundable training deposit to HR UPI ID before 5 PM today."),
    (1, "fake_job", "Earn Rs 50000 per month from your smartphone! Crypto trading VIP group guaranteed double returns. Join Telegram link."),
    (1, "fake_job", "Congratulations you passed our resume screening for online order processing. Deposit Rs 2000 for ID card activation."),
    (1, "fake_job", "Work 2 hours daily and earn Rs 2000 to Rs 5000! Limited seats for Telegram rating job. Reply HI on WhatsApp."),

    # --- Suspicious Payment Requests & UPI Scams (fraud = 1) ---
    (1, "payment_scam", "Scan this QR code and enter your UPI PIN to receive Rs 12000 Army officer rent advance immediately."),
    (1, "payment_scam", "You have received a payment request of Rs 4999 cashback from PhonePe. Approve collect request and enter PIN to receive money."),
    (1, "payment_scam", "Refund approved for your failed order! Click http://refund-upi-claim.top and scan QR with UPI PIN to credit amount."),
    (1, "payment_scam", "Urgent! Pay Rs 199 customs duty via UPI immediately to release your held foreign gift parcel."),
    (1, "payment_scam", "OLX Seller scam alert: Accept Rs 8000 UPI collect request to receive buyer advance directly to bank."),
    (1, "payment_scam", "Guaranteed 5x return stock market tip! Transfer Rs 10000 via UPI to VIP advisor account for instant profit withdrawal."),
    (1, "payment_scam", "Instant personal loan of Rs 5,00,000 approved with 0% interest! Pay Rs 2999 processing fee via UPI now."),
    (1, "payment_scam", "Pay Rs 499 via QR code to activate your pre-approved credit limit of Rs 1,50,000 today."),
    (1, "payment_scam", "Hi uncle/aunt, I am in hospital emergency and my UPI stopped working. Please send Rs 15000 to my friend's number immediately."),
    (1, "payment_scam", "Boss urgent: I am in a client meeting. Buy 5 Amazon gift cards worth Rs 5000 each and send codes right away."),
    (1, "payment_scam", "Your electricity rebate Rs 2500 is ready. Approve the UPI collect request on GPay and enter PIN to claim."),
    (1, "payment_scam", "Crypto double offer! Send Rs 5000 worth USDT or UPI and receive Rs 10000 back within 20 minutes guaranteed."),

    # --- Lottery / Prize / Reward Scams (fraud = 1) ---
    (1, "lottery_scam", "CONGRATULATIONS! You have won Rs 25,00,000 in KBC Jio Lucky Draw 2026! Contact lottery manager on WhatsApp 9876543219 to claim prize."),
    (1, "lottery_scam", "Lucky Winner! Your mobile number won an iPhone 16 Pro in Amazon Anniversary Contest. Pay Rs 1499 delivery charge at http://amazon-prize-win.xyz"),
    (1, "lottery_scam", "You won Rs 50 Lakhs in WhatsApp International Lottery! Send processing tax Rs 7500 to release cheque immediately."),
    (1, "lottery_scam", "Congratulations! You are selected for free Tata Nexon car prize. Claim within 24 hours by paying registration fee."),
    (1, "lottery_scam", "Special Diwali Jackpot! You have won Rs 10,00,000 cash reward. Click http://jackpot-claim-india.vip to submit bank details."),
    (1, "lottery_scam", "Dream11 Mega Prize Winner: Claim Rs 1 Crore bonus immediately by paying GST clearance fee via UPI."),
    (1, "lottery_scam", "Free Scratch Card unlocked! You won Rs 4999 cashback on Google Pay. Tap link http://gpay-scratch-win.link to claim."),
    (1, "lottery_scam", "Your number won Rs 5,00,000 in Reliance Digital Lucky Draw. Call helpline now and deposit Rs 3000 security fee."),

    # --- Legitimate Indian Transactional & Everyday Messages (legitimate = 0) ---
    (0, "legitimate", "Rs. 450.00 debited from your HDFC Bank A/c XX4821 on 12-03-26 to SWIGGY via UPI Ref 607123456789. If not done by you, call HDFC official helpline 18002586161."),
    (0, "legitimate", "Dear Customer, Rs. 12,500.00 credited to your SBI A/c XX9012 by NEFT. Available balance is Rs. 45,320.50."),
    (0, "legitimate", "Your OTP for HDFC NetBanking login is 482910. Valid for 10 minutes. NEVER share this OTP with anyone. Bank employees never ask for OTP."),
    (0, "legitimate", "Info: Your Amazon order #405-1234567-8901234 has been shipped and will arrive by Friday. Track it inside the Amazon app."),
    (0, "legitimate", "Dear user, your monthly airtel prepaid pack of Rs 299 is active. Validity ends in 28 days. Data balance: 1.5GB/day."),
    (0, "legitimate", "Reminder: Your electricity bill of Rs 1,240 for consumer ID 10045678 is due on 20th of this month. Pay via official TSSPDCL app or website."),
    (0, "legitimate", "Hey, are we still meeting at the college library at 4 PM to finalize the project slides?"),
    (0, "legitimate", "Mom asked to pick up milk and vegetables on your way home from campus tonight."),
    (0, "legitimate", "Your Flipkart delivery partner will arrive between 11 AM and 2 PM today. Share the delivery code only at the time of handover."),
    (0, "legitimate", "IRCTC Alert: Ticket PNR 4521896543 confirmed. Train 12727 GODAVARI EXP departs 17:15 from HYB. Have a safe journey."),
    (0, "legitimate", "Dear SBI Customer, thank you for using ATM. Withdrawn Rs 2,000.00 on 15-03-26. Balance: Rs 18,450.00."),
    (0, "legitimate", "UPI Alert: You have paid Rs 180.00 to RAMU TEA STALL using PhonePe. UPI Ref: 608912345678."),
    (0, "legitimate", "Hi team, I have pushed the latest backend changes to the GitHub repository. Please pull before our 10 AM standup."),
    (0, "legitimate", "Your appointment with Dr. Rao is confirmed for tomorrow at 10:30 AM at Apollo Clinic."),
    (0, "legitimate", "Thank you for completing your annual health checkup. Your lab report will be available on the hospital portal tomorrow."),
    (0, "legitimate", "Jio Alert: You have consumed 90% of your daily 2GB high-speed data quota. Speed will adjust after 100% usage."),
    (0, "legitimate", "College Notice: Final year project review Phase 2 is scheduled for next Monday at 9:30 AM in CSE Seminar Hall."),
    (0, "legitimate", "Axis Bank Info: Your credit card statement for March 2026 is generated. Total due Rs 6,420.00. Due date 05-04-2026."),
    (0, "legitimate", "Dear customer, your KYC update submitted at the SBI branch has been successfully processed. No further action is required."),
    (0, "legitimate", "Reminder: Please submit your internship report PDF on Google Classroom before Friday 5 PM."),
    (0, "legitimate", "Your Zomato order from Paradise Biryani is being prepared and will be delivered in approximately 25 minutes."),
    (0, "legitimate", "Google verification code: 739184. Never share this code with anyone. If you did not request it, ignore this message."),
    (0, "legitimate", "ICICI Bank Info: Recurring deposit installment of Rs 5,000.00 processed successfully for A/c XX3310."),
    (0, "legitimate", "Hello, I reached Vijayawada safely. Will call you after dinner."),
    (0, "legitimate", "Your Uber ride with Ravi (TS09AB1234) is arriving in 3 minutes. Check the app for live location."),
    (0, "legitimate", "Happy Birthday! Wishing you a great year ahead filled with health, happiness and success."),
    (0, "legitimate", "Your bus ticket from Hyderabad to Tirupati is booked successfully. Boarding point: Miyapur at 9:30 PM."),
    (0, "legitimate", "Bank Alert: Your cheque #245890 for Rs 10,000 has been cleared successfully."),
    (0, "legitimate", "Dear student, exam hall tickets are now downloadable from the official university portal."),
    (0, "legitimate", "Your Swiggy Instamart order has been delivered at your doorstep. Thank you for shopping with us."),
    (0, "legitimate", "NPCI Safety Tip: Never enter your UPI PIN to receive money. UPI PIN is only required for sending money."),
    (0, "legitimate", "RBI Kehta Hai: Banks never call or SMS asking for your OTP, PIN, CVV, or password. Stay alert against cyber fraud."),
    (0, "legitimate", "Salary of Rs 52,000.00 has been credited to your account XX1109. Available balance Rs 64,210.00."),
    (0, "legitimate", "Your Aadhaar authentication was successfully performed at a bank branch on 10-03-2026."),
    (0, "legitimate", "Your parcel has been picked up by BlueDart courier. Estimated delivery is within 3 business days."),
    (0, "legitimate", "Hi Priya, let's share the notes from today's Machine Learning lecture after class."),
    (0, "legitimate", "Kotak Bank: Auto-debit of Rs 799.00 for Netflix subscription succeeded on 01-03-26."),
    (0, "legitimate", "Library Reminder: Book 'Introduction to Machine Learning' is due in 2 days. Return or renew on the portal."),
    (0, "legitimate", "Weather Alert: Light rain expected in Hyderabad this evening. Carry an umbrella."),
    (0, "legitimate", "Your passport verification appointment is scheduled at PSK Begumpet on 22nd at 11:00 AM."),
]
