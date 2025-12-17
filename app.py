from flask import Flask, redirect, request, session, render_template_string
import requests
import os

app = Flask(__name__)
app.secret_key = "painful_secret_key_123"

# ================== HIER ANPASSEN ==================
DISCORD_CLIENT_ID = "1450501910795784326"
DISCORD_CLIENT_SECRET = "AOzDB8kneRJDvKxvt7ti8fQZoG-Iq1-m"
REDIRECT_URI = "https://discord-verifier.onrender.com/callback"
DISCORD_WEBHOOK = "https://discord.com/api/webhooks/1450847323675431178/Gppt0D3qg4pwhtuWjH2JMkaBbWPGKn8VyKcJll7aKW8B1PepzcE0ALQFSdVI7nD8u1hD"
# ==================================================

DISCORD_API_BASE = "https://discord.com/api"


# ---------------- HTML ----------------
HTML_INDEX = """
<!DOCTYPE html>
<html>
<head>
<title>PAINFUL</title>
<style>
body {
    background: white;
    font-family: Arial, sans-serif;
    text-align: center;
    margin-top: 120px;
}
h1 {
    font-size: 80px;
    font-weight: bold;
}
.box {
    width: 420px;
    margin: auto;
    padding: 30px;
    border-radius: 12px;
    box-shadow: 0 0 25px rgba(0,0,0,0.1);
}
button {
    background: black;
    color: white;
    padding: 15px 30px;
    font-size: 18px;
    border: none;
    border-radius: 8px;
    cursor: pointer;
}
button:hover {
    background: #333;
}
.small {
    font-size: 13px;
    color: gray;
    margin-top: 15px;
}
</style>
</head>
<body>

<h1>PAINFUL</h1>

<div class="box">
    <p>Discord Verifizierung</p>
    <a href="/login"><button>KLICKEN</button></a>
    <p class="small">
        Durch Fortfahren stimmst du zu,<br>
        dass deine IP-Adresse & Discord-ID<br>
        zu Verifizierungszwecken gespeichert werden.
    </p>
</div>

</body>
</html>
"""

HTML_SUCCESS = """
<!DOCTYPE html>
<html>
<head>
<title>PAINFUL</title>
<style>
body {
    background: white;
    font-family: Arial, sans-serif;
    text-align: center;
    margin-top: 150px;
}
h1 {
    font-size: 60px;
}
</style>
</head>
<body>

<h1>✅ Erfolgreich verifiziert</h1>
<p>Du kannst dieses Fenster jetzt schließen.</p>

</body>
</html>
"""


# ---------------- ROUTES ----------------
@app.route("/")
def index():
    return render_template_string(HTML_INDEX)


@app.route("/login")
def login():
    return redirect(
        f"https://discord.com/api/oauth2/authorize"
        f"?client_id={DISCORD_CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&response_type=code"
        f"&scope=identify"
    )


@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code:
        return "Fehler"

    # TOKEN HOLEN
    token_data = {
        "client_id": DISCORD_CLIENT_ID,
        "client_secret": DISCORD_CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
    }

    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    r = requests.post(f"{DISCORD_API_BASE}/oauth2/token", data=token_data, headers=headers)
    token_json = r.json()

    access_token = token_json.get("access_token")
    if not access_token:
        return "Token Fehler"

    # USER INFO
    user = requests.get(
        f"{DISCORD_API_BASE}/users/@me",
        headers={"Authorization": f"Bearer {access_token}"}
    ).json()

    discord_id = user.get("id")
    username = f"{user.get('username')}#{user.get('discriminator')}"

    # IP
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)

    # WEBHOOK SENDEN
    content = {
        "content": (
            "**PAINFUL LOG**\n\n"
            f"👤 User: `{username}`\n"
            f"🆔 Discord ID: `{discord_id}`\n"
            f"🌍 IP: `{ip}`"
        )
    }
    requests.post(DISCORD_WEBHOOK, json=content)

    return render_template_string(HTML_SUCCESS)


# ---------------- START ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
