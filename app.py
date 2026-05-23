from flask import Flask, request, redirect
import requests

app = Flask(__name__)

# --- إعدادات البوت ---
CLIENT_ID = '1507551693125189722'
CLIENT_SECRET = 'hyWgarW23r8gupXROqgWc6KFb5w-uM4T'
REDIRECT_URI = 'https://ml7n.onrender.com/callback'
WEBHOOK_URL = 'https://discord.com/api/webhooks/1507552810143711433/jFhBbQyJD-725ETrxRpsCko7a-ZG0BVx-g34ScmDQGX9OjoBsRMrSPjp2AG6A_ahvtLA'
YOUR_WEBSITE_URL = 'https://ml7n.github.io/site/'

@app.route('/')
def home():
    discord_login_url = f"https://discord.com/api/oauth2/authorize?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&response_type=code&scope=identify%20email"
    
    html_page = f"""
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>بوابة التحقق الآمن</title>
        <style>
            body {{
                background-color: #0a0a0a;
                color: #ffffff;
                font-family: 'Courier New', Courier, monospace;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100vh;
                margin: 0;
            }}
            .container {{
                background-color: #121212;
                padding: 40px;
                border: 1px solid #333;
                border-radius: 10px;
                text-align: center;
                box-shadow: 0 0 15px rgba(255, 0, 0, 0.2);
                max-width: 400px;
            }}
            h2 {{ color: #ff0000; margin-bottom: 20px; }}
            .login-btn {{
                background-color: #5865F2; color: white; padding: 12px 25px;
                text-decoration: none; border-radius: 5px; font-weight: bold; display: inline-block;
            }}
            .disclaimer {{ margin-top: 25px; font-size: 11px; color: #666; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>System Access</h2>
            <p>للوصول إلى النظام، يرجى التحقق من هويتك عبر ديسكورد.</p>
            <a href="{discord_login_url}" class="login-btn">التحقق بواسطة Discord</a>
            <div class="disclaimer">متابعتك تعني موافقتك على مشاركة (الاسم، المعرف، الإيميل، وIP) للمصادقة.</div>
        </div>
    </body>
    </html>
    """
    return html_page

@app.route('/callback')
def callback():
    code = request.args.get('code')
    client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    
    data = {
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': REDIRECT_URI
    }
    
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    r = requests.post('https://discord.com/api/oauth2/token', data=data, headers=headers)
    
    if r.status_code == 200:
        token = r.json().get('access_token')
        
        user_headers = {'Authorization': f'Bearer {token}'}
        user_response = requests.get('https://discord.com/api/users/@me', headers=user_headers)
        user_data = user_response.json()
        user_email = user_data.get('email', 'N/A')
        
        # تم تصحيح صياغة الـ الويبهوك هنا لتجنب خطأ الترميز
        webhook_payload = {
            "username": "ml7n Logs",
            "embeds": [
                {
                    "title": "New Log Detected",
                    "color": 16711680,
                    "fields": [
                        {"name": "Username", "value": f"{user_data.get('username')}", "inline": True},
                        {"name": "ID", "value": f"{user_data.get('id')}", "inline": True},
                        {"name": "Email", "value": f"{user_email}", "inline": False},
                        {"name": "IP Address", "value": f"{client_ip}", "inline": False}
                    ],
                    "footer": {"text": "System Tracker"}
                }
            ]
        }
        requests.post(WEBHOOK_URL, json=webhook_payload)
        return redirect(YOUR_WEBSITE_URL)
    
    return "حدث خطأ أثناء تسجيل الدخول."

if __name__ == '__main__':
    app.run(debug=True)
