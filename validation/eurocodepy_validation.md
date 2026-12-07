# Validação do eurocodepy — índice

Suite de validação do pacote `eurocodepy`: cada `validation_*.py` chama
diretamente as funções de baixo nível do pacote (não um adaptador de outro
projeto) e compara o resultado com a mesma fórmula do Eurocódigo, escrita à
mão, dentro do próprio script — número a número, não copiado de outro
documento. Onde os dois caminhos batem certo há confirmação cruzada por dois
caminhos independentes; onde uma função cobre um procedimento com mais
passos do que uma fórmula fechada consegue reproduzir à mão, isso fica
assinalado no próprio documento — não escondido nem forçado a bater certo.

As validações do dimensionamento de elementos (EC2, EC3, EC5, EC7) deixaram
de fazer parte deste pacote na versão 2027.1.0.

Cada `validation_*.py` gera o `.md` correspondente ao correr. Os `.md` são
Markdown simples (tabelas, sem HTML) para poderem ser exportados para Word
(por exemplo com Pandoc) sem reformatação.

## Como correr

Requer o `eurocodepy` instalado a partir do código-fonte real do
repositório (não a versão publicada no PyPI — ver nota nos scripts
individuais quando a API diverge).

```
cd eurocodepy
python validation/validation_actions.py
python validation/validation_seismic.py
```

## Lista de ficheiros

| Eurocódigo | Script | Documento | Casos | Estado |
|---|---|---|---|---|
| EN 1990 / EN 1991 (ações) | `validation_actions.py` | `validation_actions.md` | 11 | 11/11 ✓ |
| EN 1998-1 (ação sísmica) | `validation_seismic.py` | `validation_seismic.md` | 11 | 11/11 ✓ |
| **Total** | | | **22** | **22/22 ✓** |

## O que cada ficheiro cobre

**EC1 — ações** (`validation_actions.py`): pressão dinâmica de pico do vento
q_p(z) (EN 1991-1-4 §4, terreno plano, categoria II), tensões principais 3D
(decomposição espectral, usada nas verificações de placas/cascas), uma
combinação ULS simples (EN 1990 Eq. 6.10: 1.35G+1.5Q). O módulo
`eurocodepy.ec1.snow` está vazio no código atual — confirmado por
introspeção, não por suposição — e fica registado como sem cobertura, não
omitido.

**EC8 — ação sísmica** (`validation_seismic.py`): fator de correção de
amortecimento η, espetro elástico Se(T) e espetro de cálculo Sd(T), nas
quatro ramificações cada (T<T_B, T_B≤T<T_C, T_C≤T<T_D, T≥T_D) — mesma
estrutura de referência independente já usada em `tests/test_elastic_
spectrum.py` do próprio repositório do eurocodepy.

## Extensões possíveis (fora do âmbito desta ronda)

- EC8: espetro vertical, deslocamento entre pisos (drift), fatores de
  comportamento q por sistema estrutural.
