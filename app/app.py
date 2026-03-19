from flask import Flask, request, jsonify
import socket
import qrcode
import io
import base64
import webbrowser
import threading

app = Flask(__name__)

shared_text = ""


def open_browser():
    webbrowser.open(URL)

# Get local IP (important for hotspot use)
def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

PC_IP = get_local_ip()
PORT = 5000
URL = f"http://{PC_IP}:{PORT}"

def generate_qr():
    qr = qrcode.make(URL)
    buf = io.BytesIO()
    qr.save(buf, format='PNG')
    return base64.b64encode(buf.getvalue()).decode()

QR_CODE = generate_qr()

@app.route("/")
def index():
    return f"""
    <html>
    <head>
        <title>Offline Paste</title>
        <style>
            body {{
                font-family: Arial;
                text-align: center;
                padding: 20px;
                background: #111;
                color: #fff;
            }}
            textarea {{
                width: 90%;
                height: 200px;
                font-size: 16px;
                padding: 10px;
                border-radius: 10px;
                border: none;
            }}
            button {{
                padding: 10px 20px;
                font-size: 16px;
                margin-top: 10px;
                border-radius: 10px;
                border: none;
                cursor: pointer;
            }}
        </style>
    </head>

    <body>
        <h2>📡 Offline Pastebin</h2>
        <p>Scan QR from mobile</p>
        <img src="data:image/png;base64,{QR_CODE}" width="200"/>
        <h3>{URL}</h3>

        <textarea id="text" oninput="sendText()"></textarea><br>

        <script>
            let isTyping = false;

            async function sendText() {{
                isTyping = true;
                let text = document.getElementById("text").value;

                await fetch("/send", {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{ text }})
                }});

                setTimeout(() => isTyping = false, 500);
            }}

            async function fetchText() {{
                if (isTyping) return;

                let res = await fetch("/get");
                let data = await res.json();

                let textarea = document.getElementById("text");
                if (textarea.value !== data.text) {{
                    textarea.value = data.text;
                }}
            }}

            // 🔥 Auto sync every 1 second
            setInterval(fetchText, 1000);
        </script>
    </body>
    </html>
    """

@app.route("/send", methods=["POST"])
def send():
    global shared_text
    shared_text = request.json.get("text", "")
    return "OK"

@app.route("/get")
def get():
    return jsonify({"text": shared_text})

if __name__ == "__main__":
    print(f"Running on {URL}")
    threading.Timer(1.5, open_browser).start()
    app.run(host="0.0.0.0", port=PORT)