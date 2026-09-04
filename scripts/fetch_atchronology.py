#!/usr/bin/env python3
"""Descarga atchronology.com resolviendo el challenge JS de cookie (__test)."""
import json, re, subprocess, sys, urllib.request, http.cookiejar, ssl, pathlib

RAW = pathlib.Path(__file__).resolve().parent.parent / "raw"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(jar),
    urllib.request.HTTPSHandler(context=CTX),
)
opener.addheaders = [("User-Agent", UA)]


def solve(html: str) -> str:
    nums = re.findall(r'toNumbers\("([0-9a-f]+)"\)', html)
    if len(nums) != 3:
        raise SystemExit("no encuentro el challenge")
    a, b, c = nums
    aes = (RAW / "aes.js").read_text()
    combined = RAW / "_challenge.js"
    body = aes + f'''
function toNumbers(d){{var e=[];d.replace(/(..)/g,function(d){{e.push(parseInt(d,16))}});return e}}
function toHex(){{for(var d=[],d=1==arguments.length&&arguments[0].constructor==Array?arguments[0]:arguments,e="",f=0;f<d.length;f++)e+=(16>d[f]?"0":"")+d[f].toString(16);return e.toLowerCase()}}
return toHex(slowAES.decrypt(toNumbers("{c}"),2,toNumbers("{a}"),toNumbers("{b}")));
'''
    # new Function ejecuta en modo sloppy: aes.js usa globals implicitos y falla en ESM estricto
    combined.write_text("const body = " + json.dumps(body) + ";\nconsole.log(new Function(body)());\n")
    out = subprocess.run(["deno", "run", "--allow-read", str(combined)],
                         capture_output=True, text=True, check=True)
    return out.stdout.strip().splitlines()[-1]


def get(url: str) -> str:
    html = opener.open(url, timeout=30).read().decode("utf-8", "replace")
    if "slowAES" in html:
        token = solve(html)
        jar.set_cookie(http.cookiejar.Cookie(
            0, "__test", token, None, False, "atchronology.com", False, False,
            "/", True, True, None, False, None, None, {}))
        sep = "&" if "?" in url else "?"
        html = opener.open(url + sep + "i=1", timeout=30).read().decode("utf-8", "replace")
    return html


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://atchronology.com/"
    dest = RAW / (sys.argv[2] if len(sys.argv) > 2 else "atchronology.html")
    html = get(url)
    dest.write_text(html)
    print(f"{dest.name}: {len(html)} bytes")
