#!/usr/bin/env python3
"""Vltavska kaskada: jednou za hodinu precte 5 verejnych stranek Povodi Vltavy a ulozi z nich maly soubor vltava.json.

Pouziti:   python3 vltava.py /cesta/k/webu/vltava.json
Spousti ho kazdou hodinu GitHub Actions, viz .github/workflows/nacti.yml
Nic neinstaluje, nepotrebuje roota, nikam nic neodesila. Pri chybe necha posledni platny udaj.
"""
import html, json, os, re, ssl, sys, time, urllib.request
from datetime import datetime, timedelta

# Server Povodi neposila mezilehly certifikat sve autority, proto je prilozeny tady. Overovani zustava zapnute.
MEZILEHLY = """-----BEGIN CERTIFICATE-----
MIIGITCCBAmgAwIBAgIRAKZyV9GJog2rQ/Aa84oDN+AwDQYJKoZIhvcNAQEMBQAw
XzELMAkGA1UEBhMCR0IxGDAWBgNVBAoTD1NlY3RpZ28gTGltaXRlZDE2MDQGA1UE
AxMtU2VjdGlnbyBQdWJsaWMgU2VydmVyIEF1dGhlbnRpY2F0aW9uIFJvb3QgUjQ2
MB4XDTI1MDMyNzAwMDAwMFoXDTM1MDMyNjIzNTk1OVowRjELMAkGA1UEBhMCQ1ox
FjAUBgNVBAoTDUFscGlybyBzLnIuby4xHzAdBgNVBAMTFkFscGlybyBSU0EgRFYg
U1NMIENBIDIwggGiMA0GCSqGSIb3DQEBAQUAA4IBjwAwggGKAoIBgQDUx47MPW7Y
BVt2znX2Y8FbnYTLLajF9b4WYVcBK3IojDSeNONXkVvjMIi4koo570V4DBlrhugp
XKB6YFj4X9zJ25vXNOG5KckxIwXEHAQCgxm2yE04abViDCIMIrQvJO04dCgfrqwE
kdyGxyOT0Mt2YHUGeBUlsUg3Pnp8fuVc9bCk6CsPkQ/WdaRWnHP5uOG7VQBXpa58
ZIQYAmJTh4AwLGGRT3mnMlvXDICDJP6SiHISGzYEmq2Z/WdQuKP3G9z4tHOKcjo6
AGNCRs+pDaFyqLHZjc9w/ksrypUh6XYA4xGsmReRFYOppVVdj77O2w9b1tAucpe6
p1GFXAYcHwtEkEznV+skxFG3VCn96gK0AMiSfvF2kOSok8g+0n4eFOnyz4U7hM3n
JLIh3dxJeax3IAZb/FLJHxMu+0Bb/6LIFv7kRmM3YMIWY9fQAZ3qwVBA1OQjmDNs
ZqQ4Bcjuf7b6462ingkX2LscilNBPmQl3iRVflzvc+uPYblwd249uPkCAwEAAaOC
AW8wggFrMB8GA1UdIwQYMBaAFFZzWGSV+ZIasBIqBGJ5oUAViCFJMB0GA1UdDgQW
BBR1CNT4yIybtYpS46aNIt7KR4u2fTAOBgNVHQ8BAf8EBAMCAYYwEgYDVR0TAQH/
BAgwBgEB/wIBADATBgNVHSUEDDAKBggrBgEFBQcDATATBgNVHSAEDDAKMAgGBmeB
DAECATBUBgNVHR8ETTBLMEmgR6BFhkNodHRwOi8vY3JsLnNlY3RpZ28uY29tL1Nl
Y3RpZ29QdWJsaWNTZXJ2ZXJBdXRoZW50aWNhdGlvblJvb3RSNDYuY3JsMIGEBggr
BgEFBQcBAQR4MHYwTwYIKwYBBQUHMAKGQ2h0dHA6Ly9jcnQuc2VjdGlnby5jb20v
U2VjdGlnb1B1YmxpY1NlcnZlckF1dGhlbnRpY2F0aW9uUm9vdFI0Ni5wN2MwIwYI
KwYBBQUHMAGGF2h0dHA6Ly9vY3NwLnNlY3RpZ28uY29tMA0GCSqGSIb3DQEBDAUA
A4ICAQBQPX41avzHSSAVaFJPCr6GLxgeqj5XSl5GflqEZYnUMi11ZFb5R0DBEHIE
ec/Og7pgUi3ehKt1OZ4hbjhrkhdNqYY260Go4Jf5XxmVLSHz1k1A6q+biCLo2eh1
w8/TeTLus4opPh7VQHzYAYvHopiaof/QPoJlZFGvquzlnSA94Ffukse1fV+c3Xhz
niz3wcf/bkTETz3C3cq2/0GJi0SIIoYMVbL0bLrZvO4REvYKk9dfozMBijIo1NDd
sYQR79DplE3jzycMcGoVsJa2FFRF9N9qCkmFQ4x5BjRYR0NcJXqupV/aFU80ud39
H0ZZOHNAQryjw+3YTK2gh6YT1iklUbtX2hNL4PwSnu0LPipyzK9smCY9P6BlSOd+
gj6pUW/7d7I6hBnwpyk+/iZNFH4ViOMrmOJGiY5lJbH6TOP9e/FbiK51NTK4NPoE
RvxyaKDpbIfZgi7AZGmAG3vQW2h+kugixbhK7z7qTkKOG9JTuHV7Px/xqIB6Wgse
ddqZCVdZQamPCMtwdtZe7zG9Y7F8VBH5/78hsI7yqn3MRH1JPhlOrth17fyxR+dK
iLg2lctsv/v2MpDcR/rhASt3TUbTDjT/VnS9/+xPoxl352FHBnME4D7puZWCt+d1
OING0BUMXPhKecUb3wu27AtmJ06Cfuinj3ifnqfqP4xh5ZFEWQ==
-----END CERTIFICATE-----"""
STRANKY = {"L": "VLL1&oid=1", "L2": "VLL2&oid=1", "O": "VLOR&oid=2", "S": "VLSL&oid=2", "V": "VLVE&oid=2"}
URL = "https://www.pvl.cz/portal/Nadrze/cz/pc/Mereni.aspx?id="


def cislo(s):
    try:
        return float(re.sub(r"\s", "", s).replace(",", "."))
    except ValueError:
        return None


def cas(s):
    m = re.search(r"(\d\d)\.(\d\d)\.(\d{4})\s+(\d\d):(\d\d)", s)
    return datetime(int(m[3]), int(m[2]), int(m[1]), int(m[4]), int(m[5])) if m else None


def radky(text, ident):
    a = text.find('id="%s"' % ident)
    if a < 0:
        return []
    t = text[a:text.find("</table>", a)]
    cista = lambda c: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", "", "<" + c))).strip()
    return [[cista(c) for c in re.split(r"<t[dh]\b", r, flags=re.I)[1:]] for r in re.split(r"<tr\b", t, flags=re.I)[1:]]


def precti(text):
    akt = [r for r in radky(text, "AktualniHodnotyDV") if r]
    hod = lambda k: next((cislo(r[1]) for r in akt if len(r) > 1 and r[0].startswith(k)), None)
    t, hladina = cas(" ".join(r[0] for r in akt)), hod("Hladina")
    if t is None or hladina is None:
        raise ValueError("stranka ma jiny format")
    odtoky = []
    for r in radky(text, "dataMereni24hGV"):
        d = cas(r[0]) if len(r) > 2 else None
        q = cislo(r[2]) if d else None
        if d and q is not None and d.minute == 0 and t - d < timedelta(hours=25):
            odtoky.append(q)
    odtoky = odtoky[:24]
    # hladiny v 7:00 za posledni dny, doplni pripadnou mezeru po vypadku
    rano = {}
    for r in radky(text, "dataMereni24hGV"):
        d = cas(r[0]) if len(r) > 1 else None
        if d and d.hour == 7 and d.minute == 0 and cislo(r[1]) is not None:
            rano[d.strftime("%Y-%m-%d")] = cislo(r[1])
    return {"t": t.strftime("%Y-%m-%d %H:%M"), "h": hladina, "v": hod("Objem"), "i": hod("P\u0159\u00edtok"), "o": hod("Odtok"),
            "oa": round(sum(odtoky) / len(odtoky), 2) if len(odtoky) >= 12 else None, "om": max(odtoky) if odtoky else None, "rano": rano}


def main(cil):
    ctx = ssl.create_default_context()
    ctx.load_verify_locations(cadata=MEZILEHLY)
    try:
        with open(cil, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    chyby = {}
    for k, ident in STRANKY.items():
        try:
            pozadavek = urllib.request.Request(URL + ident, headers={"User-Agent": "vltavska-kaskada.pages.dev (nacitani 1x za hodinu)"})
            with urllib.request.urlopen(pozadavek, timeout=30, context=ctx) as r:
                data[k] = precti(r.read().decode("utf-8", "replace"))
        except Exception as e:
            chyby[k] = str(e)[:120]
        time.sleep(1)
    data["nacteno"], data["chyby"] = datetime.now().strftime("%Y-%m-%d %H:%M"), chyby
    with open(cil + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    os.chmod(cil + ".tmp", 0o644)
    os.replace(cil + ".tmp", cil)
    print("Hotovo:", ", ".join("%s %s" % (k, data[k]["h"]) for k in STRANKY if k in data), "| chyby:", chyby or "zadne")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
