"""One-off check: can a GitHub runner read the Central Bank of Brazil's public APIs? Read only."""
import json, urllib.request, urllib.parse
O = "https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/"
def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "raio-x-emprestimo/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as x:
        return x.status, x.headers.get("Access-Control-Allow-Origin"), json.loads(x.read())
def show(name, u, f):
    try:
        s, cors, d = get(u); print("OK", name, s, "CORS:", cors); f(d)
    except Exception as e:
        print("FAIL", name, type(e).__name__, e, (e.read()[:300] if hasattr(e, "read") else ""))
def q(**k): return "?" + "&".join(f"%24{a}={urllib.parse.quote(str(b))}" for a, b in k.items())
for s in (432, 4389):
    show(f"SGS {s}", f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{s}/dados/ultimos/1?formato=json", print)
last = {}
def dia(d):
    v = d["value"]; print(v[:1]); last["i"] = v[0]["InicioPeriodo"] if v else None
show("last day", O + "TaxasJurosDiariaPorInicioPeriodo" + q(format="json", top=1, orderby="InicioPeriodo desc"), dia)
if last.get("i"):
    show("day", O + "TaxasJurosDiariaPorInicioPeriodo" + q(format="json", top=10000, filter=f"InicioPeriodo eq '{last['i']}'"),
         lambda d: [print("  D|%s|%s|%s|%s|%s" % (v["Segmento"], v["Modalidade"], v.get("cnpj8"), v["InstituicaoFinanceira"], v["TaxaJurosAoMes"])) for v in d["value"] if "SICA" in v["Segmento"].upper()])
def mes(d):
    print(d["value"]); last["m"] = d["value"][0]["anoMes"]
show("month", O + "TaxasJurosMensalPorMes" + q(format="json", top=1, orderby="anoMes desc"), mes)
if last.get("m"):
    show("months", O + "TaxasJurosMensalPorMes" + q(format="json", top=10000, filter=f"anoMes eq '{last['m']}'"),
         lambda d: [print("  M|%s|%s|%s|%s" % (v["Modalidade"], v.get("cnpj8"), v["InstituicaoFinanceira"], v["TaxaJurosAoMes"])) for v in d["value"]])
