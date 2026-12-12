"""Multilingual static text (English, Hindi, Telugu, Urdu) and the safety knowledge base.

Translations are provided as a starting point and should be reviewed by native speakers before
public release (see docs/known-limitations.md).
"""
from __future__ import annotations

LANGUAGES = {"en": "English", "hi": "हिन्दी", "te": "తెలుగు", "ur": "اردو"}

SUMMARY = {
    "high": {
        "en": "This content looks HIGH risk ({score}/100). It shows several patterns commonly seen in scams.",
        "hi": "यह सामग्री उच्च जोखिम वाली प्रतीत होती है ({score}/100)। इसमें कई ऐसे संकेत हैं जो अक्सर धोखाधड़ी में देखे जाते हैं।",
        "te": "ఈ కంటెంట్ అధిక ప్రమాదం ఉన్నట్లు కనిపిస్తోంది ({score}/100). మోసాలలో తరచుగా కనిపించే అనేక సంకేతాలు ఇందులో ఉన్నాయి.",
        "ur": "یہ مواد زیادہ خطرے والا معلوم ہوتا ہے ({score}/100)۔ اس میں کئی ایسی علامات ہیں جو اکثر دھوکہ دہی میں دیکھی جاتی ہیں۔",
    },
    "medium": {
        "en": "This content shows some suspicious signs ({score}/100). Please check it carefully before acting.",
        "hi": "इस सामग्री में कुछ संदिग्ध संकेत हैं ({score}/100)। कार्रवाई करने से पहले कृपया सावधानी से जाँच करें।",
        "te": "ఈ కంటెంట్‌లో కొన్ని అనుమానాస్పద సంకేతాలు ఉన్నాయి ({score}/100). చర్య తీసుకునే ముందు దయచేసి జాగ్రత్తగా తనిఖీ చేయండి.",
        "ur": "اس مواد میں کچھ مشکوک علامات ہیں ({score}/100)۔ کوئی قدم اٹھانے سے پہلے براہِ کرم احتیاط سے جانچ کریں۔",
    },
    "low": {
        "en": "The rules found no strong warning signs ({score}/100), but that does not mean it is safe.",
        "hi": "नियमों को कोई मज़बूत चेतावनी संकेत नहीं मिला ({score}/100), लेकिन इसका मतलब यह नहीं कि यह सुरक्षित है।",
        "te": "నియమాల ప్రకారం బలమైన హెచ్చరిక సంకేతాలు కనిపించలేదు ({score}/100), కానీ ఇది సురక్షితమని అర్థం కాదు.",
        "ur": "قواعد کو کوئی مضبوط انتباہی علامت نہیں ملی ({score}/100)، لیکن اس کا مطلب یہ نہیں کہ یہ محفوظ ہے۔",
    },
}

FOOTER = {
    "en": "This is a heuristic estimate, not proof of fraud. Verify through an official channel you look up yourself.",
    "hi": "यह केवल एक अनुमानित जाँच है, धोखाधड़ी का प्रमाण नहीं। आधिकारिक माध्यम से स्वयं खोजकर पुष्टि करें।",
    "te": "ఇది కేవలం అంచనా మాత్రమే, మోసానికి రుజువు కాదు. మీరే వెతికి అధికారిక మార్గం ద్వారా ధృవీకరించుకోండి.",
    "ur": "یہ صرف ایک اندازہ ہے، دھوکہ دہی کا ثبوت نہیں۔ خود تلاش کر کے سرکاری ذرائع سے تصدیق کریں۔",
}

EVIDENCE_HEADING = {
    "en": "Signals found",
    "hi": "मिले संकेत",
    "te": "కనుగొన్న సంకేతాలు",
    "ur": "ملنے والی علامات",
}

KB: dict[str, dict[str, str]] = {
    "otp": {
        "en": "Never share an OTP with anyone. Banks, delivery companies and government offices will never ask you to read out or forward an OTP. If someone asks, it is a warning sign. If you already shared one, call your bank right away using the number on your card.",
        "hi": "OTP किसी के साथ साझा न करें। बैंक, कूरियर कंपनी या सरकारी कार्यालय कभी आपसे OTP बताने या भेजने को नहीं कहते। अगर कोई माँगे तो यह चेतावनी का संकेत है। अगर आपने OTP बता दिया है, तो तुरंत अपने कार्ड पर छपे नंबर से बैंक को कॉल करें।",
        "te": "OTP ను ఎవరితోనూ పంచుకోవద్దు. బ్యాంకులు, కొరియర్ సంస్థలు లేదా ప్రభుత్వ కార్యాలయాలు OTP చెప్పమని లేదా పంపమని ఎప్పుడూ అడగవు. ఎవరైనా అడిగితే అది హెచ్చరిక సంకేతం. మీరు ఇప్పటికే చెప్పి ఉంటే, మీ కార్డుపై ఉన్న నంబర్‌తో వెంటనే బ్యాంకుకు ఫోన్ చేయండి.",
        "ur": "OTP کسی کے ساتھ شیئر نہ کریں۔ بینک، کوریئر کمپنیاں یا سرکاری دفاتر کبھی OTP بتانے یا بھیجنے کو نہیں کہتے۔ اگر کوئی مانگے تو یہ خطرے کی علامت ہے۔ اگر آپ نے بتا دیا ہے تو فوراً اپنے کارڈ پر درج نمبر سے بینک کو کال کریں۔",
    },
    "upi": {
        "en": "You never need to enter your UPI PIN to receive money. A 'collect request' asks you to PAY, so decline requests you did not expect, and never scan a QR code to 'receive' money. Check payments only in your own bank or UPI app.",
        "hi": "पैसे प्राप्त करने के लिए आपको कभी UPI PIN डालने की ज़रूरत नहीं होती। 'कलेक्ट रिक्वेस्ट' में आपसे पैसे देने को कहा जाता है, इसलिए अनचाहे अनुरोध अस्वीकार करें और पैसे 'पाने' के लिए कभी QR कोड स्कैन न करें। भुगतान अपने ही बैंक या UPI ऐप में जाँचें।",
        "te": "డబ్బు స్వీకరించడానికి మీరు UPI PIN నమోదు చేయాల్సిన అవసరం ఎప్పుడూ ఉండదు. 'కలెక్ట్ రిక్వెస్ట్' మిమ్మల్ని చెల్లించమని అడుగుతుంది, కాబట్టి ఊహించని అభ్యర్థనలను తిరస్కరించండి మరియు డబ్బు 'అందుకోవడానికి' ఎప్పుడూ QR కోడ్ స్కాన్ చేయవద్దు. చెల్లింపులను మీ స్వంత బ్యాంక్ లేదా UPI యాప్‌లోనే తనిఖీ చేయండి.",
        "ur": "رقم وصول کرنے کے لیے آپ کو کبھی UPI PIN درج کرنے کی ضرورت نہیں ہوتی۔ 'کلیکٹ ریکوئسٹ' میں آپ سے ادائیگی کرنے کو کہا جاتا ہے، اس لیے غیر متوقع درخواستیں مسترد کریں اور رقم 'وصول' کرنے کے لیے کبھی QR کوڈ اسکین نہ کریں۔ ادائیگیاں صرف اپنی بینک یا UPI ایپ میں چیک کریں۔",
    },
    "phishing": {
        "en": "Do not open links from unexpected messages. Look at the real domain (the part just before .com, .in etc.), watch for look-alike spellings, and type the website address yourself or use the official app. Never enter passwords or card details on a page you reached through a message link.",
        "hi": "अनचाहे संदेशों के लिंक न खोलें। असली डोमेन (.com, .in आदि से ठीक पहले का हिस्सा) देखें, मिलते-जुलते वर्तनी से सावधान रहें, और वेबसाइट का पता खुद टाइप करें या आधिकारिक ऐप इस्तेमाल करें। संदेश के लिंक से खुले पेज पर कभी पासवर्ड या कार्ड की जानकारी न डालें।",
        "te": "ఊహించని సందేశాల్లోని లింక్‌లను తెరవవద్దు. అసలు డొమైన్‌ను (.com, .in వంటి వాటికి ముందున్న భాగం) చూడండి, అదే రూపంలో ఉన్న తప్పు స్పెల్లింగ్‌ల పట్ల జాగ్రత్తగా ఉండండి, వెబ్‌సైట్ చిరునామాను మీరే టైప్ చేయండి లేదా అధికారిక యాప్‌ను ఉపయోగించండి. సందేశంలోని లింక్ ద్వారా తెరిచిన పేజీలో పాస్‌వర్డ్‌లు లేదా కార్డ్ వివరాలు ఎప్పుడూ నమోదు చేయవద్దు.",
        "ur": "غیر متوقع پیغامات میں موجود لنک نہ کھولیں۔ اصل ڈومین (.com، .in وغیرہ سے ٹھیک پہلے کا حصہ) دیکھیں، ملتے جلتے ہجے سے خبردار رہیں، اور ویب سائٹ کا پتہ خود ٹائپ کریں یا سرکاری ایپ استعمال کریں۔ پیغام کے لنک سے کھلنے والے صفحے پر کبھی پاس ورڈ یا کارڈ کی معلومات درج نہ کریں۔",
    },
    "job": {
        "en": "Genuine employers do not ask you to pay registration, training or 'security' fees. Be careful with offers that promise high daily earnings for simple tasks, recruit through chat apps, or ask you to deposit money first. Verify the company on its official website before sharing documents.",
        "hi": "असली नियोक्ता पंजीकरण, प्रशिक्षण या 'सिक्योरिटी' शुल्क नहीं माँगते। सरल कामों के लिए ऊँची दैनिक कमाई का वादा करने वाले, चैट ऐप से भर्ती करने वाले या पहले पैसे जमा करवाने वाले ऑफ़र से सावधान रहें। दस्तावेज़ देने से पहले कंपनी को उसकी आधिकारिक वेबसाइट पर जाँचें।",
        "te": "నిజమైన యజమానులు రిజిస్ట్రేషన్, శిక్షణ లేదా 'సెక్యూరిటీ' ఫీజులు అడగరు. సులభమైన పనులకు అధిక రోజువారీ ఆదాయం హామీ ఇచ్చే, చాట్ యాప్‌ల ద్వారా నియమించే లేదా ముందుగా డబ్బు జమ చేయమని అడిగే ఆఫర్ల పట్ల జాగ్రత్తగా ఉండండి. పత్రాలు ఇవ్వడానికి ముందు కంపెనీని దాని అధికారిక వెబ్‌సైట్‌లో ధృవీకరించుకోండి.",
        "ur": "حقیقی آجر رجسٹریشن، تربیت یا 'سیکیورٹی' فیس نہیں مانگتے۔ آسان کاموں پر زیادہ روزانہ کمائی کا وعدہ کرنے والی، چیٹ ایپس کے ذریعے بھرتی کرنے والی یا پہلے رقم جمع کروانے والی پیشکشوں سے محتاط رہیں۔ دستاویزات دینے سے پہلے کمپنی کو اس کی سرکاری ویب سائٹ پر جانچیں۔",
    },
    "delivery": {
        "en": "Check parcel status inside the official courier or shopping app, not through a link in a message. Do not pay small 'redelivery' or 'customs' fees through unfamiliar links, and do not share card details to 'confirm' an address.",
        "hi": "पार्सल की स्थिति आधिकारिक कूरियर या शॉपिंग ऐप में देखें, संदेश के लिंक से नहीं। अनजान लिंक के ज़रिए छोटे 'रीडिलीवरी' या 'कस्टम' शुल्क का भुगतान न करें, और पता 'पुष्टि' करने के लिए कार्ड की जानकारी न दें।",
        "te": "పార్సెల్ స్థితిని సందేశంలోని లింక్ ద్వారా కాకుండా అధికారిక కొరియర్ లేదా షాపింగ్ యాప్‌లో చూడండి. తెలియని లింక్‌ల ద్వారా చిన్న 'రీడెలివరీ' లేదా 'కస్టమ్స్' రుసుములు చెల్లించవద్దు, చిరునామా 'నిర్ధారించడానికి' కార్డ్ వివరాలు ఇవ్వవద్దు.",
        "ur": "پارسل کی حالت سرکاری کوریئر یا شاپنگ ایپ میں دیکھیں، پیغام کے لنک سے نہیں۔ انجان لنکس کے ذریعے چھوٹی 'ری ڈیلیوری' یا 'کسٹمز' فیس ادا نہ کریں، اور پتہ 'تصدیق' کرنے کے لیے کارڈ کی معلومات نہ دیں۔",
    },
    "remote": {
        "en": "Never install screen-sharing or remote-control apps because someone contacted you, even if they say they are from your bank or tech support. These apps let a stranger see your screen and OTPs and control your phone. If you installed one, uninstall it and call your bank.",
        "hi": "किसी के संपर्क करने पर स्क्रीन-शेयरिंग या रिमोट-कंट्रोल ऐप कभी इंस्टॉल न करें, चाहे वे खुद को आपका बैंक या टेक सपोर्ट बताएँ। इन ऐप से कोई अजनबी आपकी स्क्रीन और OTP देख सकता है और आपके फ़ोन को नियंत्रित कर सकता है। अगर आपने इंस्टॉल कर लिया है तो उसे हटाएँ और बैंक को कॉल करें।",
        "te": "ఎవరైనా సంప్రదించారని స్క్రీన్-షేరింగ్ లేదా రిమోట్-కంట్రోల్ యాప్‌లను ఎప్పుడూ ఇన్‌స్టాల్ చేయవద్దు, వారు మీ బ్యాంక్ లేదా టెక్ సపోర్ట్ అని చెప్పినా సరే. ఈ యాప్‌ల ద్వారా అపరిచిత వ్యక్తి మీ స్క్రీన్‌ను, OTPలను చూడగలడు మరియు మీ ఫోన్‌ను నియంత్రించగలడు. మీరు ఇన్‌స్టాల్ చేసి ఉంటే, దాన్ని తొలగించి బ్యాంకుకు ఫోన్ చేయండి.",
        "ur": "کسی کے رابطہ کرنے پر اسکرین شیئرنگ یا ریموٹ کنٹرول ایپس کبھی انسٹال نہ کریں، چاہے وہ خود کو آپ کا بینک یا ٹیک سپورٹ بتائیں۔ ان ایپس سے کوئی اجنبی آپ کی اسکرین اور OTP دیکھ سکتا ہے اور آپ کا فون کنٹرول کر سکتا ہے۔ اگر آپ نے انسٹال کر لی ہے تو اسے ہٹا دیں اور بینک کو کال کریں۔",
    },
    "kyc": {
        "en": "Banks do not ask you to update KYC, verify your account or share details through SMS links or unexpected calls. If you are worried, open your bank's official app or call the number printed on your card or passbook.",
        "hi": "बैंक SMS लिंक या अनचाहे कॉल के ज़रिए KYC अपडेट करने, खाता सत्यापित करने या जानकारी साझा करने को नहीं कहते। चिंता हो तो अपने बैंक का आधिकारिक ऐप खोलें या कार्ड/पासबुक पर छपे नंबर पर कॉल करें।",
        "te": "SMS లింక్‌లు లేదా ఊహించని కాల్స్ ద్వారా KYC అప్‌డేట్ చేయమని, ఖాతాను ధృవీకరించమని లేదా వివరాలు పంచుకోమని బ్యాంకులు అడగవు. ఆందోళన ఉంటే, మీ బ్యాంక్ అధికారిక యాప్‌ను తెరవండి లేదా కార్డ్/పాస్‌బుక్‌పై ముద్రించిన నంబర్‌కు ఫోన్ చేయండి.",
        "ur": "بینک SMS لنکس یا غیر متوقع کالز کے ذریعے KYC اپ ڈیٹ کرنے، اکاؤنٹ کی تصدیق کرنے یا معلومات شیئر کرنے کو نہیں کہتے۔ اگر فکر ہو تو اپنے بینک کی سرکاری ایپ کھولیں یا کارڈ/پاس بک پر درج نمبر پر کال کریں۔",
    },
    "after": {
        "en": "If you shared sensitive information: 1) call your bank right away using the number on your card to block cards or UPI, 2) change passwords for affected accounts and turn on two-step verification, 3) in India, report it at cybercrime.gov.in or call 1930, and 4) keep screenshots as evidence.",
        "hi": "अगर आपने संवेदनशील जानकारी साझा कर दी है: 1) तुरंत कार्ड पर छपे नंबर से बैंक को कॉल करके कार्ड या UPI ब्लॉक करवाएँ, 2) प्रभावित खातों के पासवर्ड बदलें और टू-स्टेप वेरिफिकेशन चालू करें, 3) भारत में cybercrime.gov.in पर शिकायत करें या 1930 पर कॉल करें, 4) सबूत के लिए स्क्रीनशॉट सुरक्षित रखें।",
        "te": "మీరు సున్నితమైన సమాచారం పంచుకుంటే: 1) మీ కార్డుపై ఉన్న నంబర్‌తో వెంటనే బ్యాంకుకు ఫోన్ చేసి కార్డ్‌లు లేదా UPI బ్లాక్ చేయించండి, 2) ప్రభావితమైన ఖాతాల పాస్‌వర్డ్‌లు మార్చి టూ-స్టెప్ వెరిఫికేషన్ ఆన్ చేయండి, 3) భారతదేశంలో cybercrime.gov.in లో ఫిర్యాదు చేయండి లేదా 1930కి ఫోన్ చేయండి, 4) ఆధారాల కోసం స్క్రీన్‌షాట్‌లను భద్రపరచండి.",
        "ur": "اگر آپ نے حساس معلومات شیئر کر دی ہیں: 1) فوراً اپنے کارڈ پر درج نمبر سے بینک کو کال کر کے کارڈ یا UPI بلاک کروائیں، 2) متاثرہ اکاؤنٹس کے پاس ورڈ تبدیل کریں اور ٹو اسٹیپ ویریفیکیشن آن کریں، 3) بھارت میں cybercrime.gov.in پر شکایت درج کریں یا 1930 پر کال کریں، 4) ثبوت کے لیے اسکرین شاٹس محفوظ رکھیں۔",
    },
    "general": {
        "en": "I can explain common scams (OTP, UPI, phishing links, job offers, delivery, remote access, KYC) and what to do if you shared information. Ask about one of these, or open an analysis and ask me to explain it.",
        "hi": "मैं आम धोखाधड़ी (OTP, UPI, फ़िशिंग लिंक, नौकरी ऑफ़र, डिलीवरी, रिमोट एक्सेस, KYC) और जानकारी साझा हो जाने पर क्या करें, यह समझा सकता हूँ। इनमें से किसी के बारे में पूछें।",
        "te": "నేను సాధారణ మోసాల గురించి (OTP, UPI, ఫిషింగ్ లింక్‌లు, ఉద్యోగ ఆఫర్లు, డెలివరీ, రిమోట్ యాక్సెస్, KYC) మరియు సమాచారం పంచుకుంటే ఏమి చేయాలో వివరించగలను. వీటిలో ఏదైనా అడగండి.",
        "ur": "میں عام دھوکہ دہی (OTP، UPI، فشنگ لنکس، ملازمت کی پیشکش، ڈیلیوری، ریموٹ ایکسیس، KYC) اور معلومات شیئر ہو جانے پر کیا کریں، یہ سمجھا سکتا ہوں۔ ان میں سے کسی کے بارے میں پوچھیں۔",
    },
}

TOPIC_KEYWORDS: list[tuple[str, list[str]]] = [
    ("after", ["shared", "already gave", "i gave", "lost money", "what to do", "report", "cyber crime", "1930", "साझा कर", "बता दिया", "रिपोर्ट", "పంచుకు", "చెప్పేశ", "ఫిర్యాదు", "شیئر کر", "بتا دیا", "شکایت"]),
    ("otp", ["otp", "one time", "verification code", "ओटीपी", "ఓటీపీ", "او ٹی پی", "اوٹی پی"]),
    ("upi", ["upi", "qr", "collect request", "phonepe", "gpay", "google pay", "paytm", "यूपीआई", "యూపీఐ", "یو پی آئی"]),
    ("remote", ["anydesk", "teamviewer", "remote", "screen shar", "रिमोट", "రిమోట్", "ریموٹ"]),
    ("job", ["job", "work from home", "recruit", "salary", "नौकरी", "ఉద్యోగ", "ملازمت", "نوکری"]),
    ("delivery", ["parcel", "courier", "delivery", "package", "customs", "पार्सल", "कूरियर", "డెలివరీ", "పార్సెల్", "پارسل", "کوریئر"]),
    ("kyc", ["kyc", "bank", "account blocked", "account suspended", "बैंक", "బ్యాంక్", "బ్యాంకు", "بینک"]),
    ("phishing", ["link", "url", "website", "phishing", "domain", "लिंक", "फ़िशिंग", "లింక్", "ఫిషింగ్", "لنک", "فشنگ"]),
]


def route_topic(question: str) -> str:
    q = (question or "").lower()
    for topic, words in TOPIC_KEYWORDS:
        if any(w in q for w in words):
            return topic
    return "general"


def lang_or_default(language: str | None) -> str:
    return language if language in LANGUAGES else "en"
