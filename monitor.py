import os
import requests

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
BMKG_URL = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"
STATE_FILE = "last_quake.txt"

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()

def check_earthquake():
    headers = {"User-Agent": "DevOps-BMKG-Monitor/1.0"}
    res = requests.get(BMKG_URL, headers=headers, timeout=10)
    res.raise_for_status()
    
    gempa = res.json()["Infogempa"]["gempa"]
    quake_id = f"{gempa['Tanggal']}_{gempa['Jam']}"
    
    last_id = ""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            last_id = f.read().strip()
            
    if quake_id != last_id:
        pesan = (
            f"🚨 *INFO GEMPA TERKINI BMKG* 🚨\n\n"
            f"📅 *Waktu:* {gempa['Tanggal']} - {gempa['Jam']}\n"
            f"📈 *Magnitudo:* {gempa['Magnitude']} SR\n"
            f"🌊 *Kedalaman:* {gempa['Kedalaman']}\n"
            f"📍 *Lokasi:* {gempa['Wilayah']}\n"
            f"⚠️ *Potensi:* {gempa['Potensi']}\n"
            f"🏘️ *Dirasakan:* {gempa.get('Dirasakan', '-')}"
        )
        send_telegram(pesan)
        with open(STATE_FILE, "w") as f:
            f.write(quake_id)
        print("Alert terkirim dan state diperbarui.")
    else:
        print("Belum ada data gempa baru.")

if __name__ == "__main__":
    check_earthquake()
