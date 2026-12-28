"""Refresh data/rates.json with lending rates published by the Central Bank of Brazil.

Standard library only. If anything looks wrong, it exits with an error and leaves the last good file alone.
"""
import json
import re
import statistics
import sys
import unicodedata
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "rates.json"
RATES = "https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/"
SERIES = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados/ultimos/1?formato=json"

# loan type on the site: (dataset, pattern for the official loan name, highest believable monthly rate)
LOANS = {
    "pessoal": ("daily", r"credito pessoal nao[- ]consignado.*pre", 30),
    "veiculo": ("daily", r"aquisicao de veiculos.*pre", 10),
    "inss": ("daily", r"consignado inss.*pre", 5),
    "publico": ("daily", r"consignado publico.*pre", 8),
    "privado": ("daily", r"consignado privado.*pre", 15),
    "casa": ("monthly", r"financiamento imobiliario.*taxas reguladas.*tr\b", 3),
}
# name on the site: first 8 digits of the CNPJ, in order of preference when a group lists several companies
BANKS = {
    "Caixa": ["00360305"], "Banco do Brasil": ["00000000"], "Itaú": ["60701190", "60872504"], "Bradesco": ["60746948"],
    "Santander": ["90400888", "07707650"], "Nubank": ["30680829"], "Inter": ["00416968"], "C6": ["31872495", "61348538"],
    "Pan": ["59285411"], "BMG": ["61186680"], "Agibank": ["10664513"], "PicPay": ["09516419"],
    "Mercado Pago": ["37679449"], "Safra": ["58160789", "03017677", "45437547"], "BV": ["01858774", "59588111"],
    "Crefisa": ["60779196", "61033106"], "Banrisul": ["92702067"], "Sicredi": ["01181521"],
}


def plain(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text).strip().lower()


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "raio-x-emprestimo/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def query(dataset, **options):
    options["format"] = "json"
    return fetch(RATES + dataset + "?" + "&".join(f"%24{k}={urllib.parse.quote(str(v))}" for k, v in options.items()))["value"]


def download():
    daily, monthly = "TaxasJurosDiariaPorInicioPeriodo", "TaxasJurosMensalPorMes"
    start = query(daily, top=1, orderby="InicioPeriodo desc")[0]["InicioPeriodo"]
    month = query(monthly, top=1, orderby="anoMes desc")[0]["anoMes"]
    return {
        "daily": query(daily, top=10000, filter=f"InicioPeriodo eq '{start}'"),
        "monthly": query(monthly, top=10000, filter=f"anoMes eq '{month}'"),
        "cdi": fetch(SERIES.format(4389))[0],
    }


def build(raw, previous=None):
    loans = {}
    for key, (dataset, pattern, ceiling) in LOANS.items():
        rows = [r for r in raw[dataset] if re.search(pattern, plain(r["Modalidade"]))
                and (dataset == "monthly" or plain(r.get("Segmento", "")) == "pessoa fisica")]
        if len({r["Modalidade"] for r in rows}) != 1:
            raise ValueError(f"{key}: expected one loan name, found {sorted({r['Modalidade'] for r in rows})}")
        rows = [r for r in rows if 0 < float(r["TaxaJurosAoMes"]) <= ceiling]
        if len(rows) < 5:
            raise ValueError(f"{key}: only {len(rows)} usable institutions")
        banks = {}
        by_company = {str(r["cnpj8"]).zfill(8): float(r["TaxaJurosAoMes"]) for r in rows}
        for name, companies in BANKS.items():
            rate = next((by_company[c] for c in companies if c in by_company), None)
            if rate is not None:
                banks[name] = round(rate, 2)
        if len(banks) < 5:
            raise ValueError(f"{key}: only {len(banks)} known banks found")
        middle = round(statistics.median(float(r["TaxaJurosAoMes"]) for r in rows), 2)
        old = (previous or {}).get("loans", {}).get(key)
        if old and not 0.5 <= middle / old["middle"] <= 2:
            raise ValueError(f"{key}: middle rate jumped from {old['middle']} to {middle}")
        period = [rows[0]["InicioPeriodo"][:10], rows[0]["FimPeriodo"][:10]] if dataset == "daily" else [rows[0]["anoMes"]]
        loans[key] = {"middle": middle, "banks": banks, "period": period}
    cdi = float(raw["cdi"]["valor"])
    if not 1 < cdi < 40:
        raise ValueError(f"unexpected CDI: {cdi}")
    return {"updated": date.today().isoformat(), "cdi": cdi, "loans": loans}


def main():
    previous = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else None
    new = build(download(), previous)
    if previous and {**previous, "updated": ""} == {**new, "updated": ""}:
        print("No change.")
        return
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("Updated:", {k: v["middle"] for k, v in new["loans"].items()})


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"Kept the previous rates. {type(error).__name__}: {error}")
