"""Fictional demonstration inputs. No real people, numbers or organizations' customers are depicted.

Demo records are produced by running these inputs through the REAL detection engine, stored with
source='demo', and excluded from statistics unless the user opts in.
"""

DEMO_MESSAGES = [
    "Dear customer, your bank account will be blocked today. Share your OTP immediately to complete KYC update: http://secure-kyc-update.example-demo.xyz/login",
    "Congratulations! You have won a lottery prize of Rs 25,00,000. Pay a processing fee of Rs 999 to claim your reward now.",
    "Hello, this is customer care. Please install AnyDesk and tell me the code so we can process your refund. Do not tell anyone about this call.",
    "Your parcel is on hold due to an incomplete address. Pay Rs 49 redelivery fee here: http://bit.ly/demo-parcel-fee",
    "Part time job: earn Rs 5000 per day from home. Join our Telegram group. Registration fee required.",
    "Your OTP is 123456 for login. Do not share it with anyone. Team Demo Bank.",
    "Hi, are we still meeting at 6 pm for dinner tomorrow?",
]

DEMO_URLS = [
    "http://paypa1.com/login/verify",
    "https://paypal.com.account-verify.example-demo.xyz/secure",
    "http://192.0.2.15:8080/netbanking/pay",
    "https://www.wikipedia.org/",
]
