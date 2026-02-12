from flask import Flask, request
import requests
import os

app = Flask(__name__)

OPENAI_API_KEY = "TU_API_KEY_OPENAI"
WHATSAPP_TOKEN = "TU_TOKEN_WHATSAPP"
PHONE_NUMBER_ID = "TU_PHONE_NUMBER_ID"

def responder_whatsapp(numero, mensaje):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": numero,
        "text": {"body": mensaje}
    }
    requests.post(url, headers=headers, json=data)

def preguntar_chatgpt(texto):
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "Responde como si fueras Edez. Amable, directo, usa su forma de hablar."},
            {"role": "user", "content": texto}
        ]
    }
    r = requests.post(url, headers=headers, json=data)
    return r.json()['choices'][0]['message']['content']

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    mensaje = data['entry'][0]['changes'][0]['value']['messages'][0]['text']['body']
    numero = data['entry'][0]['changes'][0]['value']['messages'][0]['from']
    
    respuesta = preguntar_chatgpt(mensaje)
    responder_whatsapp(numero, respuesta)
    return "ok", 200

if __name__ == "__main__":
    app.run()
