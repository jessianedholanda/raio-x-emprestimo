# Raio-x do empréstimo

Um celular custa R$ 2.000. A oferta é de 30 parcelas de R$ 155, e R$ 155 parece caber.

Agora multiplique. O celular sai por R$ 4.650.

**O Raio-x do empréstimo põe os dois números na mesma página.** Coloque quanto você recebeu e as parcelas. O site calcula a taxa, mostra quanto do que você pagou virou juros e o que dava para comprar com esse dinheiro.

[Abrir o site](https://jessianedholanda.github.io/raio-x-emprestimo/) · [Read in English](README.md)

![Exemplo: um celular de R$ 2.000 em 30 vezes sai por R$ 4.650](docs/desktop.png)

## O número da gaveta

Desde março de 2008, o banco precisa mostrar o custo efetivo total (CET) antes de você assinar ([Banco Central](https://www.bcb.gov.br/pre/normativos/res/2007/pdf/res_3517_v1_o.pdf)). Depois, o contrato vai para a gaveta. A parcela volta todo mês.

Este site parte do que você ainda lembra e faz o caminho de volta até o número.

## O que ele faz

- Descobre a taxa com parcelas iguais, que diminuem todo mês (SAC), atrasadas ou antecipadas.
- Separa o que virou juros do que diminuiu a dívida e estima o valor para quitar.
- Compara com a média dos bancos em empréstimo pessoal, veículo, consignado e casa.
- Explica, com desenhos e gráficos, por que o juro é tão alto no Brasil.

Não tem cadastro. Seus números ficam só no seu navegador. A página carrega a fonte do Google Fonts.

## Limites

- **O total da casa sai por baixo.** Faltam a TR e o aumento do seguro.
- **Só as taxas dos bancos e o CDI se atualizam sozinhos**, toda semana, com dados abertos do Banco Central. Preços e a Selic são do fim de 2026.
- **Taxa acima da média não prova abuso.** Ela pode refletir score, garantia, tarifas ou seguro.
- **Sem a taxa do contrato, o valor para quitar pode sair baixo.** O banco desconta as parcelas pela taxa do contrato (Resolução CMN 5.004/2022, artigo 7º), e a página só conhece o custo total, com imposto e tarifas. Coloque essa taxa no formulário para chegar mais perto.
- **Não é conselho financeiro nem jurídico.** Peça ao banco o valor exato para quitar.

Os testes, as diferenças encontradas e as fontes estão no [README em inglês](README.md).

## Como ajudar

O que mais ajuda é um contrato real: valor recebido, datas, parcelas e o CET escrito nele. Apague nome, CPF e número do contrato antes de enviar.

Criado por [@jessianedholanda](https://github.com/jessianedholanda). O Claude (Opus 5.6) escreveu o código, rodou os testes e fez a primeira versão deste texto. Licença [Apache 2.0](LICENSE).
