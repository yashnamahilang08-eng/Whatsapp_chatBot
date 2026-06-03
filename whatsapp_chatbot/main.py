from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from google import genai
import os
import sqlite3
import json

app = FastAPI()

GEMINI_API_KEY = "AQ.Ab8RN6I3COa-SHCslgCyW9qQBzV8W0fVrM-G8V4ZR8ggpQ4ITQ"
client = genai.Client(api_key=GEMINI_API_KEY)

DB_FILE = "chat_history.db"

# Database aur Table banane ka function
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            sender TEXT,
            message TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Project start hote hi database check karo
init_db()

@app.get("/")
async def get():
    file_path = os.path.join(os.path.dirname(__file__), "index.html")
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    return {"error": "index.html nahi mili!"}

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException # HTTPException add kiya
# ... baaki code same rahega ...


@app.post("/clear-chat/{username}")
async def clear_chat(username: str):
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        # Sirf us user ki chat delete hogi
        cursor.execute("DELETE FROM messages WHERE username = ?", (username,))
        conn.commit()
        conn.close()
        return {"status": "success", "message": "Cleared!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
@app.websocket("/ws/chat/{username}")
async def websocket_endpoint(websocket: WebSocket, username: str):
    await websocket.accept()
    print(f"🟢 SERVER LOG: User '{username}' connect ho gaya!")
    
    # History load karte waqt bhi username filter lagao
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT sender, message FROM messages WHERE username = ? ORDER BY id ASC", (username,))
    history = cursor.fetchall()
    conn.close()
    
    for msg in history:
        await websocket.send_text(json.dumps({"sender": msg[0], "text": msg[1]}))

    try:
        while True:
            user_message = await websocket.receive_text()
            
            # Database me save karte waqt username bhi daalo
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO messages (username, sender, message) VALUES (?, ?, ?)", (username, "user", user_message))
            conn.commit()
            
            # Gemini AI Response (Yahan tum apna purana gemini code bhi rehne de sakti ho)
            try:
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=f"You are a friendly chatbot talking to {username}. Respond casually in Hinglish language. User says: {user_message}"
                )
                bot_reply = response.text
            except Exception as ai_error:
                print(f"🔴 AI Error: {ai_error}")
                bot_reply = "Sorry bhai, network dikkat hai."

            # Bot ka reply bhi username ke sath save karo
            cursor.execute("INSERT INTO messages (username, sender, message) VALUES (?, ?, ?)", (username, "bot", bot_reply))
            conn.commit()
            conn.close()

            await websocket.send_text(json.dumps({"sender": "bot", "text": bot_reply}))
            
    except WebSocketDisconnect:
        print(f"🔴 SERVER LOG: User '{username}' disconnect ho gaya")