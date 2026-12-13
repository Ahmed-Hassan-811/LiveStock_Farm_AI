# config.py — Decoupled rules, limits, districts, and EN/UR localization

TRUSTED_DOMAINS = [
    "uvas.edu.pk",
    "cuvas.edu.pk",
    "punjab.gov.pk",
    "fao.org",
]

GROQ_PRIMARY_MODEL = "llama-3.3-70b-versatile"
GROQ_FALLBACK_MODEL = "llama-3.1-8b-instant"

PUNJAB_DISTRICTS = [
    "Lahore", "Faisalabad", "Rawalpindi", "Multan", "Gujranwala",
    "Sialkot", "Bahawalpur", "Sargodha", "Sheikhupura", "Rahim Yar Khan",
    "Jhang", "Dera Ghazi Khan", "Gujrat", "Sahiwal", "Wah Cantonment",
    "Kasur", "Okara", "Chiniot", "Kamoke", "Hafizabad", "Sadiqabad",
    "Burewala", "Khanewal", "Muzaffargarh", "Mandi Bahauddin", "Jhelum",
    "Khanpur", "Pakpattan", "Daska", "Gojra", "Muridke", "Bahawalnagar",
    "Samundri", "Jaranwala", "Chishtian", "Attock", "Vehari", "Kot Abdul Malik",
    "Ferozewala", "Chakwal", "Gujar Khan", "Kamalia", "Umerkot", "Ahmedpur East",
    "Kot Addu", "Wazirabad", "Layyah", "Taxila", "Khushab", "Mianwali",
    "Lodhran", "Hasilpur", "Arifwala", "Sambrial", "Jatoi", "Haroonabad",
    "Narowal", "Bhalwal", "Rajanpur", "Toba Tek Singh", "Nankana Sahib",
    "Bhakkar", "Kharian", "Pattoki"
]

# Illustrative Rules (PRD Section 6 & 11)
FEED_RULES = {
    "dry_matter_pct": 0.025,        # 2.5% of body weight (illustrative)
    "fresh_fodder_multiplier": 3.2, # Approx conversion from DM to fresh green fodder (~30% DM)
    "underfeed_threshold": 0.85,    # Alert if actual feed < 85% of target
    "overfeed_threshold": 1.20,     # Alert if actual feed > 120% of target
}

TEMP_RULES = {
    "heat_stress_c": 35.0,          # Inside shed temp > 35°C triggers heat alert
    "cold_stress_c": 8.0,           # Inside shed temp < 8°C triggers cold alert
}

TEXT = {
    "en": {
        "app_title": "LiveStock AI — Punjab Cattle Assistant",
        "safety_banner": "⚠️ Demonstration only; advice not yet expert-reviewed. Do not use for medical diagnosis or prescription.",
        "sidebar_settings": "Farm & Demo Settings",
        "select_lang": "Language / زبان",
        "select_district": "District (Punjab)",
        "reset_demo": "Reset Sample Demo Data",
        "nav_batch": "1. Cattle Batch & Feed",
        "nav_log": "2. Daily Log & Alerts",
        "nav_ai": "3. Local AI Advisor",
        "nav_trends": "4. Batch History & Trends",
        "batch_header": "Add or Select Cattle Batch",
        "batch_name": "Batch Name / Pen ID",
        "head_count": "Number of Cattle (Head)",
        "avg_age": "Average Age (Months)",
        "avg_weight": "Average Weight per Animal (kg)",
        "save_batch": "Save Batch",
        "batch_saved": "Batch saved successfully!",
        "feed_card_title": "Daily Feed Estimate (Illustrative Example)",
        "dm_label": "Dry Matter (DM) / Day",
        "fresh_label": "Est. Fresh Fodder / Day",
        "feed_note": "Formula: 2.5% of body weight in Dry Matter. Fresh fodder varies by moisture; confirm with a nutritionist.",
        "log_header": "Log Today's Feeding & Shed Conditions",
        "active_batch": "Active Batch",
        "log_date": "Date",
        "feed_given": "Total Dry Matter Feed Given (kg)",
        "temp_in": "Inside Shed Temp (°C)",
        "temp_out": "Outside Temp (°C)",
        "weather": "Weather Condition",
        "weather_opts": ["Clear / Sunny", "Cold / Foggy", "Hot / Dry", "Humid / Monsoon", "Rainy"],
        "humidity": "Humidity % (Optional)",
        "health_notes": "Observations / Health Notes (Optional)",
        "submit_log": "Save Daily Log & Check Alerts",
        "log_saved": "Daily log recorded!",
        "alerts_title": "Active Rule-Based Alerts",
        "no_alerts": "✅ All logged values are within normal illustrative thresholds.",
        "alert_heat": "🔥 HIGH SHED TEMPERATURE ALERT: Inside temperature exceeds 35°C. Risk of heat stress and reduced feed intake. Ensure shade, ventilation, and cool clean water.",
        "alert_cold": "❄️ LOW SHED TEMPERATURE ALERT: Inside temperature is below 8°C. Cold stress increases energy needs. Block cold drafts and keep bedding dry.",
        "alert_underfeed": "📉 LOW FEED ALERT: Feed given is more than 15% below the illustrative daily target. Check trough access, water availability, or appetite loss.",
        "alert_overfeed": "📈 HIGH FEED ALERT: Feed given is more than 20% above the illustrative target. Sudden overfeeding can cause digestive upset (acidosis).",
        "ai_header": "Area-Specific AI Advisor (Punjab Verified Sources)",
        "ai_sub": "Ask about your latest alert, seasonal feeding, or shed management. Grounded in UVAS, CUVAS, Punjab Livestock & FAO.",
        "quick_prompt_btn": "Explain My Latest Alert & Next Steps",
        "chat_placeholder": "Ask a question about your cattle batch in this district...",
        "sources_label": "Verified Local & Institutional Sources:",
        "no_sources": "No specific local web sources matched this query; answering with general safety guidance.",
        "expert_notice": "👨‍⚕️ Expert Recommendation: Consult a registered veterinarian or animal nutritionist (e.g., UVAS/CUVAS extension services) before changing rations or treating symptoms.",
        "trends_header": "Batch History & Trends",
        "chart_feed": "Feed Given vs. Target (kg DM)",
        "chart_temp": "Inside vs. Outside Temperature (°C)",
    },
    "ur": {
        "app_title": "لائیو اسٹاک اے آئی — پنجاب مویشی معاون",
        "safety_banner": "⚠️ صرف مظاہرے (ڈیمو) کے لیے؛ اس مشورے کی ابھی ماہرین نے تصدیق نہیں کی۔ اسے بیماری کی تشخیص یا علاج کے لیے استعمال نہ کریں۔",
        "sidebar_settings": "فارم اور ڈیمو سیٹنگز",
        "select_lang": "زبان / Language",
        "select_district": "ضلع (پنجاب)",
        "reset_demo": "نمونہ ڈیٹا دوبارہ لوڈ کریں",
        "nav_batch": "1. مویشیوں کا بیچ اور خوراک",
        "nav_log": "2. روزانہ ریکارڈ اور الرٹس",
        "nav_ai": "3. علاقائی اے آئی مشیر",
        "nav_trends": "4. بیچ کا ریکارڈ اور چارٹ",
        "batch_header": "نیا بیچ شامل کریں یا منتخب کریں",
        "batch_name": "بیچ کا نام / باڑہ نمبر",
        "head_count": "جانوروں کی تعداد",
        "avg_age": "اوسط عمر (مہینوں میں)",
        "avg_weight": "فی جانور اوسط وزن (کلوگرام)",
        "save_batch": "بیچ محفوظ کریں",
        "batch_saved": "بیچ کامیابی سے محفوظ ہو گیا!",
        "feed_card_title": "روزانہ خوراک کا اندازہ (صرف مثال)",
        "dm_label": "خشک مادہ (Dry Matter) روزانہ",
        "fresh_label": "اندازاً سبز چارہ روزانہ",
        "feed_note": "فارمولا: جسمانی وزن کا 2.5% خشک مادہ۔ سبز چارے کا وزن نمی کے مطابق بدلتا ہے؛ ماہرِ غذائیت سے تصدیق کریں۔",
        "log_header": "آج کی خوراک اور شیڈ کا درجہ حرارت درج کریں",
        "active_batch": "منتخب بیچ",
        "log_date": "تاریخ",
        "feed_given": "دی گئی کل خشک خوراک (کلوگرام)",
        "temp_in": "شیڈ کے اندر درجہ حرارت (°C)",
        "temp_out": "باہر کا درجہ حرارت (°C)",
        "weather": "موسم کی صورتحال",
        "weather_opts": ["صاف / دھوپ", "سرد / دھند", "گرم / خشک", "نمی / حبس", "بارش"],
        "humidity": "نمی کا تناسب % (اختیاری)",
        "health_notes": "مشاہدات / صحت کے نوٹس (اختیاری)",
        "submit_log": "ریکارڈ محفوظ کریں اور الرٹ چیک کریں",
        "log_saved": "روزانہ کا ریکارڈ محفوظ ہو گیا!",
        "alerts_title": "فعال الرٹس (طے شدہ اصول)",
        "no_alerts": "✅ تمام درج کردہ معلومات معمول کی حد کے اندر ہیں۔",
        "alert_heat": "🔥 شدید گرمی کا الرٹ: شیڈ کے اندر درجہ حرارت 35°C سے زیادہ ہے۔ گرمی کے دباؤ اور خوراک کم ہونے کا خطرہ ہے۔ سایہ، ہوا اور ٹھنڈے صاف پانی کا انتظام کریں۔",
        "alert_cold": "❄️ شدید سردی کا الرٹ: شیڈ کے اندر درجہ حرارت 8°C سے کم ہے۔ سردی میں جانوروں کو زیادہ توانائی چاہیے۔ ٹھنڈی ہوا روکیں اور بچھالی خشک رکھیں۔",
        "alert_underfeed": "📉 کم خوراک کا الرٹ: دی گئی خوراک روزانہ کے اندازے سے 15% سے زیادہ کم ہے۔ کھرلی، پانی کی دستیابی یا بھوک کی کمی چیک کریں۔",
        "alert_overfeed": "📈 زیادہ خوراک کا الرٹ: دی گئی خوراک روزانہ کے اندازے سے 20% سے زیادہ ہے۔ اچانک زیادہ خوراک بدہضمی کا باعث بن سکتی ہے۔",
        "ai_header": "علاقائی اے آئی مشیر (مستند پاکستانی ادارے)",
        "ai_sub": "اپنے حالیہ الرٹ، موسمی خوراک یا شیڈ کے انتظام کے بارے میں پوچھیں۔ معلومات UVAS، CUVAS، محکمہ لائیو اسٹاک پنجاب اور FAO سے لی جاتی ہیں۔",
        "quick_prompt_btn": "میرے حالیہ الرٹ کی وضاحت اور اگلا قدم بتائیں",
        "chat_placeholder": "اس ضلع میں اپنے مویشیوں کے بیچ کے بارے میں سوال پوچھیں...",
        "sources_label": "مستند مقامی اور تحقیقی ذرائع:",
        "no_sources": "اس سوال کے لیے مخصوص مقامی ویب لنک نہیں ملا؛ عمومی حفاظتی اصولوں کے مطابق جواب دیا جا رہا ہے۔",
        "expert_notice": "👨‍⚕️ ماہر کا مشورہ: خوراک میں بڑی تبدیلی یا کسی علامت کے علاج سے پہلے مستند ویٹرنری ڈاکٹر یا ماہرِ غذائیت (مثلاً UVAS/CUVAS) سے ضرور مشورہ کریں۔",
        "trends_header": "بیچ کا پرانا ریکارڈ اور رجحانات",
        "chart_feed": "دی گئی خوراک بمقابلہ ہدف (کلوگرام)",
        "chart_temp": "اندرونی بمقابلہ بیرونی درجہ حرارت (°C)",
    }
}