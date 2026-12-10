# MindCare AI - Setup Guide

## 1. Folder layout
Unzip, then in VS Code choose File > Open Folder > mental_health_chatbot

    mental_health_chatbot/
      app.py             (the Python server)
      .env               (your secret key)
      requirements.txt   (list of packages)
      templates/index.html
      static/style.css
      static/script.js

## 2. Get a Gemini API key
1. Go to https://aistudio.google.com/apikey and sign in with Google.
2. Click "Create API key" and copy it.
3. Open .env and replace paste_your_key_here with your key.
   No quotes, no spaces. Save with Ctrl+S.
Never share this key or upload .env anywhere.

## 3. Install (VS Code: Terminal > New Terminal)
Windows:

    python -m venv venv
    venv\Scripts\python -m pip install -r requirements.txt

Mac / Linux:

    python3 -m venv venv
    venv/bin/python -m pip install -r requirements.txt

## 4. Run
Windows:   venv\Scripts\python app.py
Mac/Linux: venv/bin/python app.py

Open http://127.0.0.1:5000 in your browser. Stop with Ctrl+C.
After changing .env or app.py, stop and run again.

## 5. Common errors (read the terminal)
| You see | Fix |
|---|---|
| python is not recognized | Install Python from python.org and tick "Add to PATH" |
| No module named flask / google | Run the install command again, and run app.py with the venv command |
| No Gemini API key found | Check the file is named exactly .env (not .env.txt) and is saved |
| API key not valid / 400 | Copy the key again |
| 403 PERMISSION_DENIED | Create a new key in AI Studio |
| 404 NOT_FOUND | Model name is wrong or retired. Change GEMINI_MODEL in .env |
| 429 RESOURCE_EXHAUSTED | Free limit reached. Wait and try later |
| 503 UNAVAILABLE | Google is busy. Try again |
| Connection or timeout error | Check internet, VPN or college Wi-Fi blocking |
| TemplateNotFound | index.html must be inside the templates folder |
| Page has no colours | style.css must be inside static. Press Ctrl+F5 |
| Address already in use | Close the other terminal running the app |

## 6. How it works (for your viva)
1. You type a message. script.js sends it to /chat.
2. app.py first checks for crisis words. If found, it replies with helplines.
3. Otherwise app.py sends the message and recent chat to Gemini.
4. The reply goes back to the browser. The API key never leaves the server.

## Limitations
The crisis check uses a small list of phrases (mostly English), so it can miss
messages or flag harmless ones. This is a college demo, not a medical product.
