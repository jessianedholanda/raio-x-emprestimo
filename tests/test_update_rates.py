"""The rows below are made up. They only test the rules, not the real rates."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import update_rates as u

NAMES = {"pessoal": "Crédito pessoal não consignado - Prefixado", "veiculo": "Aquisição de veículos - Prefixado",
         "inss": "Crédito pessoal consignado INSS - Prefixado", "publico": "Crédito pessoal consignado público - Prefixado",
         "privado": "Crédito pessoal consignado privado - Prefixado"}
BANKS = ["00360305", "00000000", "60701190", "60746948", "00416968", "99999999"]


def sample():
    daily = [{"InicioPeriodo": "2026-12-14", "FimPeriodo": "2026-12-18", "Segmento": "PESSOA FÍSICA", "Modalidade": n,
              "cnpj8": b, "TaxaJurosAoMes": 1 + i / 10} for n in NAMES.values() for i, b in enumerate(BANKS)]
    daily.append({**daily[0], "Segmento": "PESSOA JURÍDICA", "TaxaJurosAoMes": 9})
    monthly = [{"anoMes": "2026-11", "Modalidade": "Financiamento imobiliário com taxas reguladas - Pós-fixado referenciado em TR",
                "cnpj8": b, "TaxaJurosAoMes": .6 + i / 20} for i, b in enumerate(BANKS)]
    return {"daily": daily, "monthly": monthly, "cdi": {"valor": "13.65"}}


class Rules(unittest.TestCase):
    def test_reads_banks_and_middle(self):
        out = u.build(sample())
        self.assertEqual(set(out["loans"]), set(u.LOANS))
        self.assertEqual(out["loans"]["pessoal"]["banks"]["Caixa"], 1.0)
        self.assertEqual(out["loans"]["pessoal"]["middle"], 1.25)
        self.assertEqual(out["loans"]["casa"]["period"], ["2026-11"])

    def test_rejects_missing_loan(self):
        raw = sample()
        raw["daily"] = [r for r in raw["daily"] if "INSS" not in r["Modalidade"]]
        with self.assertRaises(ValueError):
            u.build(raw)

    def test_rejects_sudden_jump(self):
        before, raw = u.build(sample()), sample()
        for r in raw["daily"]:
            r["TaxaJurosAoMes"] *= 2.5
        with self.assertRaises(ValueError):
            u.build(raw, before)

    def test_ignores_zero_rates(self):
        raw = sample()
        raw["daily"].append({**raw["daily"][0], "cnpj8": "11111111", "TaxaJurosAoMes": 0.0})
        self.assertEqual(u.build(raw)["loans"]["pessoal"]["middle"], 1.25)

    def test_prefers_main_company_of_a_group(self):
        raw = sample()
        raw["daily"] += [{**raw["daily"][0], "cnpj8": c, "TaxaJurosAoMes": v} for c, v in (("61348538", 1.8), ("31872495", 2.7))]
        self.assertEqual(u.build(raw)["loans"]["pessoal"]["banks"]["C6"], 2.7)


if __name__ == "__main__":
    unittest.main()
