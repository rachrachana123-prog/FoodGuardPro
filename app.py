from flask import Flask, render_template, request, redirect, url_for
from twilio.rest import Client

app = Flask(__name__)

# =========================
# 🔑 TWILIO CONFIG (EDIT HERE)
# =========================
ACCOUNT_SID = "YOUR_ACCOUNT_SID"
AUTH_TOKEN = "YOUR_AUTH_TOKEN"
MESSAGING_SERVICE_SID = "YOUR_MESSAGING_SERVICE_SID"
TO_PHONE = "+91XXXXXXXXXX"   # 👈 your verified number

client = Client(ACCOUNT_SID, AUTH_TOKEN)

# =========================
# 📩 SEND SMS FUNCTION
# =========================
def send_sms(message):
    try:
        client.messages.create(
            body=message,
            messaging_service_sid=MESSAGING_SERVICE_SID,
            to=TO_PHONE
        )
        print("✅ SMS sent successfully")
    except Exception as e:
        print("❌ SMS Error:", e)


# =========================
# 🌈 FOOD DATABASE
# =========================
food_data = {
    "milk": [
        {"name": "iodine", "label": "🧪 Iodine Test"},
        {"name": "detergent", "label": "🫧 Foam Test"}
    ],
    "turmeric": [
        {"name": "acid", "label": "🧪 Acid Test"}
    ],
    "honey": [
        {"name": "water", "label": "💧 Water Test"}
    ],
    "salt": [
        {"name": "chalk", "label": "🧂 Chalk Test"}
    ],
    "sugar": [
        {"name": "chalk", "label": "🍬 Chalk Test"}
    ],
    "coffee": [
        {"name": "water", "label": "☕ Chicory Test"}
    ],
    "tea": [
        {"name": "color", "label": "🍵 Color Test"}
    ],
    "ghee": [
        {"name": "vanaspati", "label": "🧈 Vanaspati Test"}
    ],
    "chilli": [
        {"name": "brick", "label": "🌶️ Brick Powder Test"}
    ]
}


# =========================
# 🧠 ANALYSIS ENGINE
# =========================
def analyse(food, test, result):

    if food == "milk" and test == "iodine":
        return (result == "changed", "Starch detected" if result=="changed" else "Milk is pure")

    if food == "milk" and test == "detergent":
        return (result == "foam", "Detergent detected" if result=="foam" else "Milk is safe")

    if food == "turmeric":
        return (result == "changed", "Metanil yellow detected" if result=="changed" else "Turmeric is pure")

    if food == "honey":
        return (result == "dissolves", "Sugar syrup adulteration" if result=="dissolves" else "Pure honey")

    if food in ["salt", "sugar"]:
        return (result == "residue", "Chalk powder detected" if result=="residue" else "Pure sample")

    if food == "coffee":
        return (result == "floats", "Chicory detected" if result=="floats" else "Pure coffee")

    if food == "tea":
        return (result == "reaction", "Artificial dye detected" if result=="reaction" else "Natural tea")

    if food == "ghee":
        return (result == "changed", "Vanaspati mixed" if result=="changed" else "Pure ghee")

    if food == "chilli":
        return (result == "settles", "Brick powder contamination" if result=="settles" else "Pure chilli")

    return False, "Test unclear"


# =========================
# 🏠 ROUTES
# =========================
@app.route('/')
def home():
    return render_template('home.html')


@app.route('/food')
def food():
    return render_template('food_select.html', foods=list(food_data.keys()))


@app.route('/test/<food>', methods=['GET', 'POST'])
def test_select(food):
    tests = food_data.get(food, [])

    if request.method == 'POST':
        selected_test = request.form.get('test')
        return redirect(url_for('result_input', food=food, test=selected_test))

    return render_template('test_select.html', food=food, tests=tests)


@app.route('/result/<food>/<test>', methods=['GET', 'POST'])
def result_input(food, test):

    if request.method == 'POST':
        result = request.form.get('result')

        adulterated, reason = analyse(food, test, result)

        return redirect(url_for(
            'notify',
            food=food,
            adulterated=adulterated,
            reason=reason
        ))

    return render_template('result_input.html', food=food, test=test)


# =========================
# 🔔 NOTIFY + SMS
# =========================
@app.route('/notify')
def notify():
    food = request.args.get('food')
    adulterated = request.args.get('adulterated') == "True"
    reason = request.args.get('reason')

    # 📩 SMS MESSAGE (beautiful format)
    sms_message = f"""
📢 FoodGuardPro Alert

Food: {food}
Status: {"❌ ADULTERATED" if adulterated else "✅ SAFE"}
Reason: {reason}

Stay Safe! 🚨
"""

    # SEND SMS
    send_sms(sms_message)

    return render_template(
        'notify.html',
        food=food,
        adulterated=adulterated,
        reason=reason
    )


# =========================
# ▶ RUN
# =========================
if __name__ == '__main__':
    app.run(debug=True)