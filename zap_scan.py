import json
import time
import urllib.parse
import urllib.request

ZAP = "http://zap:8090"
APP = "http://jenkins:5000"
TARGET = APP + "/hello?name=TEST"


def get(path, **params):
    url = ZAP + path + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def api(path, **params):
    return json.loads(get(path, **params))


def wait(component, scan_id):
    while int(api(f"/JSON/{component}/view/status/", scanId=scan_id)["status"]) < 100:
        time.sleep(5)


print("Preparando sesion de ZAP")
api("/JSON/core/action/newSession/", overwrite="true")
api("/JSON/core/action/accessUrl/", url=TARGET)

print("Ejecutando spider")
wait("spider", api("/JSON/spider/action/scan/", url=TARGET)["scan"])

print("Ejecutando escaneo activo")
wait("ascan", api("/JSON/ascan/action/scan/", url=TARGET)["scan"])

while int(api("/JSON/pscan/view/recordsToScan/")["recordsToScan"]) > 0:
    time.sleep(2)

with open("zap-report.html", "wb") as report:
    report.write(get("/OTHER/core/other/htmlreport/"))

alerts = api("/JSON/core/view/alerts/", baseurl=APP)["alerts"]
found = sorted({(a["risk"], a["alert"]) for a in alerts})
print(f"Tipos de alerta encontrados: {len(found)}")
for risk, name in found:
    print(f"- {risk}: {name}")

if not found:
    raise SystemExit("ZAP no devolvio alertas: revisar que la app este arriba")
