import os
# เปลี่ยนจาก line_bot_api = LineBotApi('...') เป็น
line_bot_api = LineBotApi(os.environ['LINE_CHANNEL_ACCESS_TOKEN'])
handler = WebhookHandler(os.environ['LINE_CHANNEL_SECRET'])
genai.configure(api_key=os.environ['GOOGLE_API_KEY'])
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
import google.generativeai as genai

app = Flask(__name__)

# --- ตั้งค่าของคุณ ---
line_bot_api = LineBotApi('YOUR_CHANNEL_ACCESS_TOKEN')
handler = WebhookHandler('YOUR_CHANNEL_SECRET')
genai.configure(api_key='YOUR_GEMINI_API_KEY')

# --- การตั้งค่า AI (System Prompt) ---
system_instruction = """
คุณคือผู้ช่วยฝ่ายบริการลูกค้าของ [ชื่อธุรกิจของคุณ] 
หากลูกค้าแจ้งว่า "เติมเงินไม่เข้า" ให้ขอหลักฐาน (สลิป, วันที่, ยอดเงิน) 
หากคำถามทั่วไปให้ตอบกระชับ ถ้าไม่มีข้อมูลในคลังความรู้ให้แจ้งให้ติดต่อเจ้าหน้าที่มนุษย์ 
ลงท้ายประโยคด้วย "ครับ/ค่ะ" เสมอ
"""

model = genai.GenerativeModel('gemini-1.5-flash', 
                              system_instruction=system_instruction)

@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_message = event.message.text
    
    # ส่งข้อความไปถาม AI
    response = model.generate_content(user_message)
    reply_text = response.text
    
    # ส่งกลับไปที่ LINE
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_text)
    )

if __name__ == "__main__":
    app.run(port=5000)