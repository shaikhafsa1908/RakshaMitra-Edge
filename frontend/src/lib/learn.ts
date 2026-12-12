export interface Topic { id: string; title: string; summary: string; flags: string[]; example: string; steps: string[] }

export const TOPICS: Topic[] = [
  { id: "phishing", title: "Phishing awareness", summary: "Phishing messages imitate a trusted sender to make you click a link or reveal information.",
    flags: ["Unexpected message asking you to 'verify' or 'update' something", "Generic greeting such as 'Dear customer'", "Link whose real domain differs from the brand it claims", "Pressure to act within hours"],
    example: "“Your account is locked. Verify now: http://secure-login.example-demo.xyz”  (fictional)", steps: ["Do not tap the link.", "Open the official app or type the website address yourself.", "Report and delete the message."] },
  { id: "otp", title: "OTP scams", summary: "A one-time password approves a login or payment. Scammers trick you into reading it out so they can approve it.",
    flags: ["Anyone asking you to share, read out or forward an OTP", "A caller who says they 'sent an OTP by mistake'", "OTP request combined with a threat or a prize"],
    example: "“I am from the bank. Tell me the 6-digit code you just received to stop the fraud.”  (fictional)", steps: ["Never share an OTP with anyone.", "Hang up and call your bank on the number printed on your card.", "If you already shared one, call the bank immediately."] },
  { id: "upi", title: "UPI fraud", summary: "You never need to enter a UPI PIN to receive money. Fraudsters send 'collect requests' or QR codes that actually take money from you.",
    flags: ["'Enter your PIN to receive the refund'", "Buyer asks you to scan a QR code to get paid", "Collect request from an unknown person"],
    example: "“I have sent Rs 5,000. Approve the request and enter your PIN to receive it.”  (fictional)", steps: ["Decline unexpected collect requests.", "Check payments only inside your own UPI app.", "Report at your bank and on the national cybercrime portal."] },
  { id: "job", title: "Fake job offers", summary: "Scam job offers promise easy money and then ask for fees, deposits or personal documents.",
    flags: ["Registration, training or 'security deposit' fees", "Recruiter contacts you first on a chat app", "Very high pay for simple tasks", "Tasks that begin with you sending money"],
    example: "“Earn Rs 5,000 per day liking videos. Join our Telegram group. Registration fee required.”  (fictional)", steps: ["Verify the company on its official website.", "Never pay to get a job.", "Do not share ID documents until the employer is verified."] },
  { id: "delivery", title: "Delivery scams", summary: "Fake courier messages claim a parcel is stuck and ask for a small fee or your card details.",
    flags: ["Unexpected parcel you did not order", "'Incomplete address' with a link", "Small 'redelivery' or 'customs' fee"],
    example: "“Parcel on hold. Pay Rs 49 redelivery fee: http://bit.ly/demo-fee”  (fictional)", steps: ["Check status in the official courier or shopping app.", "Do not pay fees through message links.", "Delete the message."] },
  { id: "bank", title: "Banking impersonation", summary: "Scammers pose as bank staff, police or tax officials and say there is a problem with your account.",
    flags: ["Threat of blocking, arrest or penalties", "Request to update KYC through a link", "Caller ID that 'looks' official (it can be faked)"],
    example: "“Your KYC has expired and your account will be blocked today.”  (fictional)", steps: ["Hang up and call the number on your card.", "Banks do not ask for PINs, passwords or OTPs.", "Use only the official app or website."] },
  { id: "remote", title: "Remote-access scams", summary: "Fake support asks you to install a screen-sharing app, which lets them see your screen and OTPs and control your phone.",
    flags: ["Request to install AnyDesk, TeamViewer or a 'support' APK", "Caller asks you to read a code shown in the app", "'Do not disconnect the call'"],
    example: "“Install this app so we can process your refund.”  (fictional)", steps: ["Do not install the app.", "If you did, uninstall it and disconnect from the internet.", "Call your bank and change passwords."] },
  { id: "social", title: "Social engineering", summary: "Manipulation that uses urgency, fear, authority or secrecy to get you to act without thinking.",
    flags: ["Urgency ('within one hour')", "Authority ('police', 'bank officer')", "Secrecy ('do not tell anyone')", "A family member suddenly 'in trouble' on a new number"],
    example: "“Hi Mom, this is my new number. Please send money, I will explain later.”  (fictional)", steps: ["Slow down.", "Call the person on the number you already know.", "Talk to someone you trust before paying."] },
  { id: "links", title: "Safe link verification", summary: "You can learn a lot from a link without opening it.",
    flags: ["The real site is the part right before .com / .in / .org, not the beginning", "Brand name used as a sub-domain of another site", "Numbers swapped for letters (paypa1)", "IP addresses, unusual ports, '@' in the address"],
    example: "paypal.com.account-verify.example-demo.xyz  → the real domain is account-verify.example-demo.xyz  (fictional)", steps: ["Scan the link with the Link Scanner (it is not opened).", "Type the official address yourself.", "Never enter passwords on a page reached from a message."] },
  { id: "after", title: "If you shared sensitive information", summary: "Fast action limits the damage.",
    flags: [], example: "", steps: ["Call your bank immediately on the number on your card to block cards or UPI.", "Change passwords of affected accounts and enable two-step verification.", "In India, report at cybercrime.gov.in or call 1930.", "Keep screenshots and messages as evidence.", "Tell a trusted person."] },
];

export interface Q { q: string; options: string[]; answer: number; why: string }
export const QUIZ: Q[] = [
  { q: "A caller says they are from your bank and asks for the OTP you just received. What should you do?", options: ["Read it out to stop the fraud", "Never share it; hang up and call your bank on the card number", "Share only the first 3 digits"], answer: 1, why: "Banks never ask for OTPs. Anyone who does may be trying to approve a payment from your account." },
  { q: "To RECEIVE money by UPI you need to…", options: ["Enter your UPI PIN", "Scan the sender's QR code", "Do nothing - no PIN is needed to receive money"], answer: 2, why: "A PIN is only for sending money. Requests that ask for it to 'receive' money are scams." },
  { q: "Which link is most likely to be fake for PayPal?", options: ["https://www.paypal.com/signin", "https://paypal.com.account-verify.xyz/login", "https://paypal.me/shop"], answer: 1, why: "The real domain is the part before .xyz (account-verify.xyz). 'paypal.com' is only a sub-domain there." },
  { q: "A job offer asks for a Rs 1,500 registration fee before joining. This is…", options: ["Normal for good companies", "A common scam sign", "Fine if they have a website"], answer: 1, why: "Genuine employers do not charge candidates to hire them." },
  { q: "A stranger asks you to install a screen-sharing app to 'fix' your refund. You should…", options: ["Install it quickly", "Refuse; end the call and contact the company officially", "Install it but only share the screen"], answer: 1, why: "Screen-sharing exposes your OTPs and lets them operate your banking apps." },
  { q: "You already shared your card details with a scammer. What is the first step?", options: ["Wait and see", "Call your bank immediately to block the card", "Delete the chat"], answer: 1, why: "Speed matters. Block the card first, then change passwords and report the incident." },
];
