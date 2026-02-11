import json
import time
import re

USERNAME_RE = re.compile(r"instagram\.com/(?:_u/)?([^/?#]+)")

# --- CONFIGURACIÓN ---
MESES_DUDOSO = 6
SEGUNDOS_MES = 30 * 24 * 60 * 60
UMBRAL = MESES_DUDOSO * SEGUNDOS_MES
AHORA = int(time.time())

def load_followers(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    followers = set()
    for entry in data:
        sld = entry.get("string_list_data", [])
        if not sld:
            continue

        value = sld[0].get("value","").lower()
        href = sld[0].get("href","")

        if value:
            followers.add(value)
        
        m = USERNAME_RE.search(href)
        if m:
            followers.add(m.group(1).lower())

    return followers


def load_excluded(path="miembros_que_no_valen.txt"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return {line.strip().lower() for line in f if line.strip()}
    except FileNotFoundError:
        return set()


with open("following.json", "r", encoding="utf-8") as f:
    following_data = json.load(f)["relationships_following"]

followers = load_followers("followers_1.json")
excluded = load_excluded()

seguros = set()
dudosos = set()

for entry in following_data:
    title = entry.get("title", "").lower()
    sld = entry.get("string_list_data", [])

    if not title or not sld:
        continue

    timestamp = sld[0].get("timestamp", 0)
    href = sld[0].get("href", "")

    m = USERNAME_RE.search(href)
    href_user = m.group(1).lower() if m else None

    users = {u for u in [title, href_user] if u}

    # si alguno te sigue, fuera
    if any(u in followers for u in users):
        continue

    # excluidos manuales
    if any(u in excluded for u in users):
        continue

    antiguedad = AHORA - timestamp

    if antiguedad > UMBRAL:
        dudosos.update(users)
    else:
        seguros.update(users)

# limpiar solapamientos
dudosos -= seguros

# --- SALIDAS ---
with open("no_te_siguen_SEGUROS.txt", "w", encoding="utf-8") as f:
    for u in sorted (seguros):
        f.write(u + "\n")

with open("no_te_siguen_DUDOSOS.txt", "w", encoding="utf-8") as f:
    for u in sorted (dudosos):
        f.write(u + "\n")

print("RESULTADO FINAL")
print(f"No te siguen (SEGUROS): {len(seguros)}")
print(f"No te siguen (DUDOSOS): {len(dudosos)}")
print("Archivos creados:")
print("- no_te_siguen_SEGUROS.txt")
print("- no_te_siguen_DUDOSOS.txt")
