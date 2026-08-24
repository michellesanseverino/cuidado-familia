import os
from twilio.rest import Client

# Credenciais da Twilio (obtidamente no painel da plataforma)
ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_NUMBER = "whatsapp:+14155238886"  # Número do Sandbox

client = Client(ACCOUNT_SID, AUTH_TOKEN)

def send_whatsapp_audio_alert(to_number: str, audio_url: str, message_text: str):
    """
    Envia uma mensagem de texto com o arquivo de áudio anexado via WhatsApp.
    to_number formato: 'whatsapp:+5547999999999'
    """
    try:
        message = client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            body=message_text,
            media_url=[audio_url],  # Link acessível publicamente para o MP3
            to=to_number
        )
        print(f"Mensagem enviada com sucesso! SID: {message.sid}")
        return True
    except Exception as e:
        print(f"Erro ao enviar mensagem no WhatsApp: {e}")
        return False