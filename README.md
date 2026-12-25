# Tabela handicap asiático: biblioteca Python para liquidar qualquer linha

A função `settle(line, goal_diff)` diz como fica uma aposta de handicap asiático: vitória, meia vitória, devolução, meia perda ou perda. O repositório também traz a tabela pronta de −3,5 a +3,5 em Markdown e CSV, gerada pelo mesmo código.

![Tabela handicap asiático: biblioteca Python que liquida qualquer linha](assets/banner.webp)

Conteúdo só para maiores de 18 anos. É uma ferramenta de cálculo, não uma recomendação nem uma promessa de ganho. Se apostar deixou de ser diversão, procure ajuda e pare.

Atualizado em 25 de dezembro de 2026.

## Instalação

São só três arquivos de Python, sem dependências além da biblioteca padrão (testado com Python 3.14). Clone o repositório ou copie `handicap_asiatico.py` para o seu projeto:

```bash
git clone https://github.com/nucleusexecutorwinch/tabela-handicap-asiatico.git
cd tabela-handicap-asiatico
python3 -m unittest discover -s tests
```

## Como liquidar uma aposta de handicap asiático

A linha é a do time em que você apostou, e a diferença de gols também é a dele: gols feitos menos gols sofridos.

```python
from handicap_asiatico import settle, lucro

s = settle(-0.75, 1)      # time com −0,75 vence por um gol
print(s.codigo, s.nome)   # MV meia vitória
print(s.ganho, s.devolvida, s.perdida)  # 1/2 1/2 0

print(lucro(-0.75, 1, 1.85, 100))  # 85/2
```

`lucro(linha, diferença, odd, stake)` devolve o resultado líquido com odd decimal, como fração exata (`85/2` é 42,5). Uma aposta de 100 a 1,85 na linha −0,75, com vitória por um gol, rende 42,50: metade da stake paga a odd e a outra metade volta.

Linhas fora do passo de 0,25 (como 0,3) levantam `ValueError`, e uma diferença de gols que não seja inteira levanta `TypeError`. Prefira passar a odd como número decimal normal; internamente `1.85` vira exatamente 185/100, sem ruído de ponto flutuante.

## Linhas de quarto de gol: metade em cada linha vizinha

Uma linha de quarto (0,25 ou 0,75, positiva ou negativa) divide a stake em duas apostas iguais nas linhas vizinhas de meio gol ou inteiras. A linha −0,75 vira metade em −0,5 e metade em −1:

| Diferença do seu time | Metade em −0,5 | Metade em −1 | Resultado total |
|---|---|---|---|
| derrota ou empate | perde | perde | perda |
| vitória por 1 gol | ganha | devolve | meia vitória |
| vitória por 2 ou mais | ganha | ganha | vitória |

É isso que `settle` faz por baixo: soma o que cada metade ganha, devolve e perde, com frações exatas. As três partes (`ganho`, `devolvida`, `perdida`) sempre somam 1. A explicação geral de como as casas dividem a stake nesse formato está na [página em inglês sobre Asian handicap na Wikipédia](https://en.wikipedia.org/wiki/Asian_handicap).

## Tabela handicap asiático gerada de −3,5 a +3,5

```bash
python3 tabela.py
```

O comando grava [`tabela.md`](tabela.md) e [`tabela.csv`](tabela.csv): 29 linhas em passos de 0,25 e nove colunas de diferença de gols, de −4 a +4. Um trecho:

| Linha | −2 | −1 | 0 | +1 | +2 |
|---|---|---|---|---|---|
| −1,25 | P | P | P | MP | V |
| −1 | P | P | P | D | V |
| −0,75 | P | P | P | MV | V |
| −0,5 | P | P | P | V | V |
| −0,25 | P | P | MP | V | V |
| 0 | P | P | D | V | V |
| +0,25 | P | P | MV | V | V |
| +0,5 | P | P | V | V | V |

Legenda: V = vitória, MV = meia vitória, D = devolução, MP = meia perda, P = perda. Para ver a tabela no terminal, rode `python3 tabela.py --stdout`. O arquivo CSV serve para abrir em planilha ou filtrar com pandas. A mesma tabela, para consulta rápida e com exemplos em reais, está na página [tabela de handicap asiático com todas as linhas](https://nucleusexecutorwinch.github.io/api-futebol-gratis/tabela-handicap-asiatico/?utm_source=github&utm_medium=readme&utm_campaign=nucleusexecutorwinch).

## Exemplo com o Brasileirão 2026

`frequencias.py` lê os 380 jogos da Série A de 2026 em `dados/serie-a-2026.json`, conta as diferenças de gols do mandante e liquida uma aposta fictícia no mandante em cada linha.

```bash
python3 frequencias.py
```

Diferença de gols do mandante (casa menos fora) nos 380 jogos:

| Diferença | Jogos | Parte |
|---|---|---|
| −4 | 5 | 1,3% |
| −3 | 12 | 3,2% |
| −2 | 17 | 4,5% |
| −1 | 61 | 16,1% |
| 0 | 100 | 26,3% |
| +1 | 102 | 26,8% |
| +2 | 55 | 14,5% |
| +3 | 20 | 5,3% |
| +4 | 6 | 1,6% |
| +5 | 2 | 0,5% |

Com essa distribuição, o resultado de apostar no mandante em algumas linhas foi:

| Linha do mandante | V | MV | D | MP | P |
|---|---|---|---|---|---|
| −1 | 83 | 0 | 102 | 0 | 195 |
| −0,75 | 83 | 102 | 0 | 0 | 195 |
| −0,5 | 185 | 0 | 0 | 0 | 195 |
| −0,25 | 185 | 0 | 0 | 100 | 95 |
| 0 | 185 | 0 | 100 | 0 | 95 |
| +0,25 | 185 | 100 | 0 | 0 | 95 |
| +0,5 | 285 | 0 | 0 | 0 | 95 |

O mandante ganhou 185 dos 380 jogos, empatou 100 e perdeu 95, e por isso a linha 0 devolve 100 apostas. Já em −0,75 a aposta só se paga por inteiro nas 83 vitórias por dois gols ou mais. Esses números descrevem um campeonato e não dizem nada sobre o próximo jogo.

## Testes

```bash
python3 -m unittest discover -s tests
```

São 33 testes: linhas inteiras, de meio gol e de quarto, simetria entre os dois lados da aposta (o que um ganha o outro perde), monotonia (um gol a mais nunca piora o resultado), cálculo de lucro, validação de entradas, o formato da tabela e a contagem de jogos do exemplo.

## Perguntas frequentes

### O que acontece se o jogo termina empatado numa linha de 0?

A aposta é devolvida por inteiro. Com linha 0 só há perda ou vitória se alguém vencer o jogo.

### Como funciona handicap asiático com 0,25 e 0,75?

A stake se divide em duas metades, cada uma numa linha vizinha. Na linha +0,25 com empate, metade ganha (linha +0,5) e metade volta (linha 0), o que dá meia vitória.

### A linha vale para o mandante ou para o visitante?

Para o time em que você apostou. `settle(-0.75, 1)` é o time com −0,75 vencendo por um gol. Quem aposta no rival usa a linha com sinal trocado e a diferença com sinal trocado: `settle(0.75, -1)`.

### A tabela cobre linhas além de 3,5?

A tabela gerada vai de −3,5 a +3,5. A função `settle` aceita qualquer múltiplo de 0,25, e `python3 -c "from handicap_asiatico import settle; print(settle(-4.5, 5).codigo)"` imprime `V`.

### Dá para usar a biblioteca para saber qual aposta compensa?

Não. Ela só liquida o que já aconteceu. Nenhuma linha tem retorno garantido.

## Dados e licença

O código é MIT (arquivo `LICENSE`). Os placares em `dados/serie-a-2026.json` são cópia do arquivo do [Simulador do Brasileirão](https://nucleusexecutorwinch.github.io/simulador-brasileirao/data/serie-a-2026.json), que combina o [openfootball/football.json](https://github.com/openfootball/football.json) (CC0-1.0) com os placares das súmulas oficiais da CBF. Para entender o que cada linha significa antes de calcular, veja o [guia de handicap asiático](https://nucleusexecutorwinch.github.io/api-futebol-gratis/handicap-asiatico/?utm_source=github&utm_medium=readme&utm_campaign=nucleusexecutorwinch).
