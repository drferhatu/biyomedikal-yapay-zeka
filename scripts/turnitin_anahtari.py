#!/usr/bin/env python
"""Turnitin kayıt anahtarını her öğrencinin numarasıyla şifreler ve content/data/turnitin.json üretir.

Turnitin, anahtarın herkese açık bir siteye konmamasını ister ve anahtar 14 günde bir yenilenir.
Bu yüzden anahtar depoya düz metin olarak girmez: Yerel dosyadan okunur, proje kartlarıyla aynı
yöntemle (PBKDF2 + AES-256-GCM) şifrelenir ve proje sayfasında numara girilince görünür.

Yerel dosyalar (.gitignore'da): Yoklama/turnitin.json → {"anahtar": "XXXX-XXXX-XXXX-XXXX"}
ve Yoklama/projeler-atama.json (numara listesi, assign_projects.py üretir).

Anahtar yenilenirse Yoklama/turnitin.json içindeki değeri değiştirip yeniden çalıştırın:
  /opt/miniconda3/envs/ferhat_ml/bin/python scripts/turnitin_anahtari.py
"""
import base64
import json

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from assign_projects import KDF_ITER, OUT as KARTLAR, ROOT, SALT, encrypt, key_for

HEDEF = ROOT / "content" / "data" / "turnitin.json"


def karti_acar_mi(kart: dict, anahtar: bytes) -> bool:
    try:
        AESGCM(anahtar).decrypt(base64.b64decode(kart["iv"]), base64.b64decode(kart["ct"]), None)
        return True
    except InvalidTag:
        return False


def main():
    anahtar = json.loads((ROOT / "Yoklama" / "turnitin.json").read_text(encoding="utf-8"))["anahtar"]
    numaralar = [k["ogrenci_no"] for k in json.loads((ROOT / "Yoklama" / "projeler-atama.json").read_text(encoding="utf-8"))]
    yayin = json.loads(KARTLAR.read_text(encoding="utf-8"))
    assert (yayin["salt"], yayin["iter"]) == (SALT, KDF_ITER), "Tuz ya da tur sayısı kartlarla uyuşmuyor"
    # Sitedeki her kartın sahibi listede mi? Değilse o öğrenci anahtarı göremez.
    turetilen = [key_for(n) for n in numaralar]
    acilan = sum(any(karti_acar_mi(k, a) for a in turetilen) for k in yayin["projects"])
    if acilan != len(yayin["projects"]):
        raise SystemExit(f"Yalnızca {acilan}/{len(yayin['projects'])} kart açılıyor; numara listesini denetleyin")
    kayitlar = [encrypt({"anahtar": anahtar}, n) for n in numaralar]
    HEDEF.write_text(json.dumps({"kayitlar": kayitlar}, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {HEDEF.relative_to(ROOT)}: {len(kayitlar)} öğrenci için şifrelendi, {acilan} kartın hepsi eşleşti")


if __name__ == "__main__":
    main()
