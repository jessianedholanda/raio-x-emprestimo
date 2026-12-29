# Raio-x do empréstimo

A phone costs R$ 2,000. The offer is 30 installments of R$ 155, and R$ 155 sounds fine.

Now multiply. The phone costs R$ 4,650.

**Raio-x do empréstimo ("Loan X-ray") puts both numbers on the same page.** Enter the amount you received and the installments. It works out the interest rate, how much of what you paid went to interest, and what that money could have bought.

[Open the site](https://jessianedholanda.github.io/raio-x-emprestimo/) (in Brazilian Portuguese) · [Leia em português](README.pt-BR.md)

![Example: a R$ 2,000 phone paid in 30 installments costs R$ 4,650](docs/desktop.png)

## The number in the drawer

In 1960, US senator Paul Douglas wrote a four-page bill asking lenders to state the yearly interest rate. It took eight years to become law. By then he had lost his seat.

Brazil has its own version of that number. Since March 2008, lenders must show the total effective cost (CET) before a person signs. Then the contract goes into a drawer, and the installment comes back every month.

This tool starts from what people still remember, and works its way back to the number.

Sources: [Cambridge](https://www.cambridge.org/core/product/BC4F9CA2396C891DD820F18066D88ADB), [EBSCO](https://ebsco.com/research-starters/history/congress-passes-consumer-credit-protection-act), [Central Bank of Brazil](https://www.bcb.gov.br/pre/normativos/res/2007/pdf/res_3517_v1_o.pdf).

## What it does

- **Finds the rate.** Works for fixed installments, installments that fall every month (SAC), and irregular histories with late or early payments.
- **Splits what you already paid.** Shows interest, principal and an estimated payoff amount. Type the contract's monthly rate for a closer payoff.
- **Compares.** Places your rate next to bank averages for personal, vehicle, payroll and housing loans.
- **Explains.** A second page uses drawings and charts to show why interest is so high in Brazil.

There is no sign-up. Your numbers stay in your browser and are never stored or sent. The page loads its font from Google Fonts.

## How accurate is it?

We tried to prove it wrong. We took the total effective cost (CET) published for real offers and simulations, and compared it with the rate the page finds. Monthly rates, differences in percentage points.

| Loan | Published | Calculated | Difference |
|---|---|---|---|
| Personal, Aro, 4 installments | 15.52% | 15.52% | 0.00 |
| Vehicle, BYD illustration, 48 | 2.13% | 2.13% | 0.00 |
| INSS payroll, Agibank, 96 | 1.94% | 1.91% | -0.03 |
| Civil servant payroll, Inter, 96 | 1.57% | 1.59% | +0.02 |
| Private payroll, 48 | 5.98% | 5.98% | 0.00 |
| Mortgage, Caixa, fixed, 360 | 0.98% | 0.95% | -0.03 |
| Mortgage, Caixa, SAC, 360 | 0.98% | 0.94% | -0.04 |
| Personal, Itaú, 18 | 4.88% | 4.87% | inferred¹ |
| Private payroll, Creediti, 18 | 5.83% | 5.54% | -0.29¹ |
| Nubank, 13 installments prepaid | 3.21% | 3.37% | +0.16 |
| Vehicle-backed loan, 6 | 13.10% | 11.22% | -1.88, unexplained |

¹ The source does not state the first due date. We chose the one that came closest, so these two rows are not independent evidence.

Sources: aro.ia.br, senanegocios.com, agibank.com.br, inter.co, spimovel.com.br, caoe.com.br, creediti.com.br, editalconcursosbrasil.com.br and finaton.com. The 48-installment payroll case is an example published by Carrera Carneiro.

The Itaú case taught us the most. The first version said 6.11%. The formula was right, but the form never asked when the first installment was due. Now it does. The vehicle-backed loan is still a mystery, and it stays in the tests until someone solves it.

## Limits

- **Housing totals run low.** They leave out the TR index and rising insurance. For one Caixa simulation, the page shows R$ 945,000 against a published R$ 1,031,331.
- **Only lending rates and the CDI update by themselves.** Prices, the Selic and the explanations are snapshots from late 2026. The Central Bank publishes lending rates with a delay of about two weeks.
- **A higher rate is not proof of abuse.** It can reflect credit score, collateral, fees or insurance.
- **Without the contract rate, the payoff can run low.** Banks must discount the remaining installments at the contract rate ([Resolution CMN 5,004/2022, article 7](https://www.bcb.gov.br/estabilidadefinanceira/exibenormativo?tipo=Resolu%C3%A7%C3%A3o%20CMN&numero=5004)). The page only knows the full cost, which includes tax and fees. In [three examples](https://github.com/Tokens4Humanity/taxdaq/pull/16) checked by @Eduardo-Ferraz, the gap was 2% to 3%, or 6% to 7% with insurance added to the loan.
- **Not financial or legal advice.** Ask the bank for the exact payoff amount.
- Checked in headless Chromium at desktop and phone sizes. Not checked on a physical phone, in Safari or Firefox, or with a screen reader.

## Run and test

Open `index.html` in a browser. There is nothing to install or build. With Node.js 20 or later:

```sh
node --test
```

The tests cover nine of the rates above and check that interest paid never exceeds the total paid. The SAC and prepayment cases were run through the page. Another 16 tests build loans with a known rate and a grace period of up to 17 extra months, with interest either paid monthly or added to the debt, and check that the page recovers the rate.

## Where the rates come from

Every Monday, GitHub runs [`scripts/update_rates.py`](scripts/update_rates.py). It reads the [Central Bank's open data](https://dadosabertos.bcb.gov.br/dataset/taxas-de-juros-de-operacoes-de-credito) and saves [`data/rates.json`](data/rates.json). The site shows the dates of the data. If a loan type is missing, too few banks appear or the middle rate halves or doubles, the script stops and the last good rates stay in place.

```sh
python3 -m unittest discover -s tests
python3 scripts/update_rates.py
```

## Contribute

The most useful help is a real contract: amount received, dates, installments and the CET printed on it. Remove names, CPF and contract numbers first. Corrections to rates, sources and wording are welcome too.

## Credit and license

Created by [@jessianedholanda](https://github.com/jessianedholanda). Claude (Opus 5.6) wrote the code, ran the tests and drafted this document. No independent person has reproduced the results yet.

Inspired by [Tokens4Humanity](https://tokens4humanity.com). This is an independent project. Most icons come from [Phosphor](https://phosphoricons.com) (MIT, see [NOTICE](NOTICE)). Code is under [Apache 2.0](LICENSE).
