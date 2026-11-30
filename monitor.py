import json
import os
import xml.etree.ElementTree as ET
import requests

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
TARGET_PROVINCE = os.environ.get("TARGET_PROVINCE", "Jawa Barat")

BMKG_QUAKE_URLS = [
    "https://bmkg.go.id",
    "https://bmkg.go.id",
]
BMKG_WEATHER_RSS = "https://bmkg.go.id"
STATE_FILE = "state.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
}


def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            pass
    return {"last_quake_id": "", "last_weather_id": ""}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def send_telegram(message):
    if not BOT_TOKEN or not CHAT_ID:
        print("[TELEGRAM] Token atau Chat ID kosong, melewati pengiriman.")
        return
    url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    response = requests.post(url, json=payload, timeout=15)
    response.raise_for_status()


def check_earthquake(state):
    for url in BMKG_QUAKE_URLS:
        try:
            res = requests.get(url, headers=HEADERS, timeout=15)
            print(f"[GEMPA] URL: {url} | Status: {res.status_code} | Panjang Body: {len(res.text)}")
            if not res.text.strip():
                print("[GEMPA] Respons kosong dari server BMKG (kemungkinan geo-block IP luar negeri).")
                continue

            data = res.json()["Infogempa"]["gempa"]
            gempa = data[0] if isinstance(data, list) else data
            quake_id = f"{gempa['Tanggal']}_{gempa['Jam']}"

            if quake_id != state.get("last_quake_id"):
                pesan = (
                    f"🚨 *INFO GEMPA TERKINI BMKG* 🚨\n\n"
                    f"📅 *Waktu:* {gempa['Tanggal']} - {gempa['Jam']}\n"
                    f"📈 *Magnitudo:* {gempa['Magnitude']} SR\n"
                    f"🌊 *Kedalaman:* {gempa['Kedalaman']}\n"
                    f"📍 *Lokasi:* {gempa['Wilayah']}\n"
                    f"⚠️ *Potensi:* {gempa.get('Potensi', '-')}\n"
                    f"🏘️ *Dirasakan:* {gempa.get('Dirasakan', '-')}"
                )
                send_telegram(pesan)
                state["last_quake_id"] = quake_id
                print(f"[GEMPA] Alert terkirim: {quake_id}")
                return True

            print("[GEMPA] Belum ada data gempa baru.")
            return False
        except Exception as e:
            print(f"[GEMPA] Gagal memproses {url}: {e}")
    return False


def check_extreme_weather(state):
    try:
        res = requests.get(BMKG_WEATHER_RSS, headers=HEADERS, timeout=15)
        print(f"[CUACA] Status: {res.status_code} | Panjang Body: {len(res.text)}")
        if not res.text.strip():
            print("[CUACA] Respons RSS kosong dari server BMKG.")
            return False

        root = ET.fromstring(res.content)
        for item in root.findall("./channel/item"):
            title = item.findtext("title", default="")
            description = item.findtext("description", default="")
            pub_date = item.findtext("pubDate", default="")
            link = item.findtext("link", default="")

            if TARGET_PROVINCE.lower() in title.lower() or TARGET_PROVINCE.lower() in description.lower():
                weather_id = f"{title}_{pub_date}"
                if weather_id != state.get("last_weather_id"):
                    pesan = (
                        f"⛈️ *PERINGATAN DINI CUACA EKSTREM BMKG* ⛈️\n\n"
                        f"🗺️ *Wilayah:* {TARGET_PROVINCE}\n"
                        f"📢 *Info:* {title}\n"
                        f"🕒 *Rilis:* {pub_date}\n"
                        f"📝 *Detail:* {description[:350]}...\n"
                        f"🔗 [Detail Resmi BMKG]({link})"
                    )
                    send_telegram(pesan)
                    state["last_weather_id"] = weather_id
                    print(f"[CUACA] Alert terkirim: {weather_id}")
                    return True
                break

        print(f"[CUACA] Tidak ada peringatan baru untuk {TARGET_PROVINCE}.")
    except Exception as e:
        print(f"[CUACA] Gagal mengambil feed cuaca (non-fatal): {e}")
    return False


if __name__ == "__main__":
    current_state = load_state()
    quake_updated = check_earthquake(current_state)
    weather_updated = check_extreme_weather(current_state)

    if quake_updated or weather_updated or not os.path.exists(STATE_FILE):
        save_state(current_state)
