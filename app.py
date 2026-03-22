import google.generativeai as genai
import os
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import json

# 1. Configuration (Already done by you)
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

model = genai.GenerativeModel(
    model_name="models/gemini-2.5-flash",
    system_instruction="You are a helpful school assistant of school named Satyam Stars International School. Use a friendly tone. "
                       "If a student asks a question not related to school or education, "
                       "politely tell them you can only help with school-related topics."
)

app = Flask(__name__)

# 2. Load FAQ data
with open("faq.json") as f:
    faq = json.load(f)

# 3. UPDATED Chatbot logic with AI Fallback
def chatbot_reply(msg):
    msg_clean = msg.lower().strip()

    # First: Check the local FAQ JSON
    for key in faq:
        if key in msg_clean:
            return faq[key]

    # Second: If not in FAQ, call the AI Model
    try:
        # This sends the user's question to Gemini
        response = model.generate_content(msg)
        return response.text
    except Exception as e:
        print(f"AI Error: {e}")
        return f"AI Error: {e}" # This will send the real error to your WhatsApp

# 4. Route (Remains the same, but now uses the smarter logic)
@app.route("/bot", methods=["GET", "POST"])
def bot():
    incoming_msg = request.values.get('Body', '')
    
    # We call our updated function here
    reply = chatbot_reply(incoming_msg)
    
    resp = MessagingResponse()
    resp.message(reply)
    return str(resp)

if __name__ == "__main__":
    print("Starting Flask server with AI Integration...")
    app.run(host="0.0.0.0", port=5000, debug=True)