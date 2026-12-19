import json
import urllib.request
from datetime import datetime, timezone

def fetch_energy_charts_monthly(country_code: str, year: int = 2026):
    url = f"https://api.energy-charts.info/public_power_shares?country={country_code}&year={year}"
    req = urllib.request.Request(url, headers={"User-Agent": "EnergySCurveTracker/3.2"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main():
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    print(f"[{now_iso}] Starte Update für Global Energy & Mobility S-Curve Tracker...")
    
    # Laden der bestehenden world_data.json als Basis (erhält kuratierte Werte wie E-2W / Off-Grid-PV)
    try:
        with open("world_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        data = {"meta": {}, "countries": {}}

    data["meta"]["lastAutoSync"] = now_iso
    data["meta"]["cadence"] = {
        "ee": "annual (plus optional TTM rolling)",
        "evNewReg": "monthly",
        "evStockAndTrucks": "quarterly/annual",
        "twoWheelersAndOffGrid": "quarterly (curated)"
    }

    # Beispiel-Abruf für DE / DK / NO über Energy-Charts (mit sicherem Fallback)
    for code, key in [("de", "DE"), ("dk", "DK"), ("no", "NO")]:
        try:
            ec = fetch_energy_charts_monthly(code, 2026)
            if key in data["countries"]:
                data["countries"][key]["eeLastApiCheck"] = now_iso
                data["countries"][key]["eeApiSource"] = "Energy-Charts"
            print(f"  OK: {key} via Energy-Charts geprüft.")
        except Exception as e:
            print(f"  WARNUNG: {key} API-Abruf fehlgeschlagen ({e}) -> Fallback auf kuratierten Stand.")

    with open("world_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[{now_iso}] world_data.json erfolgreich aktualisiert.")

if __name__ == "__main__":
    main()
