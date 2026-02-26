# -*- coding: utf-8 -*-
"""
Created on Thu Feb 26 12:28:16 2026

@author: acer
"""

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

token = "stghn6axn4wddmoa"
instance = "instance161884"

# Endpoint específico para GRUPOS
url = f"https://api.ultramsg.com/{instance}/groups?token={token}"

print(f"🚀 Extrayendo lista completa de grupos de la instancia {instance}...")

try:
    response = requests.get(url, verify=False)
    grupos = response.json()

    if not grupos or len(grupos) == 0:
        print("❌ La API sigue sin reportar grupos. Posibles causas:")
        print("1. El bot NO está dentro del grupo (revisa participantes).")
        print("2. La instancia no está sincronizada (revisa el QR en UltraMsg).")
    else:
        print(f"--- GRUPOS DETECTADOS ({len(grupos)}) ---")
        for g in grupos:
            # Aquí te dará el nombre exacto y el ID @g.us
            print(f"📌 NOMBRE: {g.get('name')} | ID: {g.get('id')}")

except Exception as e:
    print(f"💥 Error: {e}")