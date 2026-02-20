import os
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
import yfinance as yf

app = Flask(__name__)

# --- ใส่ข้อมูลของป๊าตรงนี้ ---
LINE_ACCESS_TOKEN = "ใส่ Access Token ของป๊า"
LINE_CHANNEL_SECRET = "cb8ed9da80ac2f4d7428184148b0d591"

line_bot_api = LineBotApi(LINE_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

def get_gold_price():
    try:
        gold = yf.Ticker("GC=F")
        current_price = gold.fast_info['last_price']
        return f"💰 ราคาทองล่าสุด: {current_price:.2f} USD\n📊 แนะนำ: ย่อซื้อ (Buy on Dip) ครับป๊า"
    except Exception as e:
        return f"❌ เกิดข้อผิดพลาด: {str(e)}"

@app.route("/", methods=['GET'])
def index():
    return "Bot is running!"

@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers.get('X-Line-Signature', '')
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    msg = event.message.text.lower()
    if msg in ["!gold", "ทอง", "gold"]:
        reply = get_gold_price()
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)