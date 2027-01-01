"""Her gerçek klibin kare sayısı çekim süresine yetiyor mu? klip_kontrol.py <çalışma klasörü>"""
import json, os, sys
W = sys.argv[1]; k = 0
for s in json.load(open(f"{W}/bolum.json"))["sahneler"]:
    b = 0
    for c in s["cekim"]:
        d = (c["son"] - b) * s["d"]; b = c["son"]
        if c["s"] == "klip":
            n = len(os.listdir(f"{W}/f/{c['src']}")); g = int((c.get("ss", 0) + d * c.get("hiz", 1)) * 30) + 1
            if g > n: k += 1; print("KISA", s["id"], c["src"], "gereken", g, "var", n)
        if c["s"] == "foto" and not os.path.exists(f"{W}/f/{c['src']}"): k += 1; print("YOK", s["id"], c["src"])
print("klip kontrolü:", "sorunsuz" if not k else f"{k} sorun")
