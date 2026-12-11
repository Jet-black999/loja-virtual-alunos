# Aula 05 — Correção dos testes ruins

Atualizado em 11/12/2026 · Eduardo Padilha

## Contexto

Os 4 testes de `tests/test_ruins.py` passam mesmo com o código quebrado, porque nenhum deles diz qual resultado espera. O exercício da Aula 05 é provar isso com uma mudança errada no código e depois reescrever cada teste até que ele pegue essa mudança.

- **Branch de trabalho:** `lab-Eduardo-Eliana-aula05`, criada a partir de `aula05/testes-ruins` (commit `6d0d62a`).
- **Código testado:** `src/descontos/cupom.py`, `src/frete.py` e `src/carrinho.py`. Esses arquivos não mudam; só os testes são reescritos.
- **Diagnóstico inicial:** cada uma das 4 mudanças erradas abaixo foi aplicada sozinha, e os 4 testes passaram em todos os casos.

| Teste | Defeito do teste | Mudança errada que passa despercebida |
| --- | --- | --- |
| `test_aplica_cupom` | Compara a função com ela mesma (`x == x`) | PROMO10 com 90% de desconto em vez de 10% |
| `test_cupom_invalido` | Sem `assert`; `except Exception: pass` engole tudo | Cupom inexistente aceito sem erro |
| `test_frete` | `is not None` aceita qualquer número | Frete grátis cobrando R$ 999 |
| `test_total_carrinho` | Compara `total()` com ele mesmo | Total ignora a quantidade (30 em vez de 60) |

## Plano de implementação

Corrigimos um teste por vez, sempre no mesmo ciclo de 6 passos, e só passamos ao próximo quando o atual pega a sua mudança errada. A ordem vai do problema mais simples ao mais sutil.

**Ciclo para cada teste**

1. **Provar o defeito:** aplicar a mudança errada no código e rodar o teste antigo. Ele passa.
2. **Desfazer a mudança:** `git checkout -- src` e confirmar com `git status`.
3. **Reescrever o teste:** escrever o valor esperado à mão, a partir da regra de negócio, ou exigir a exceção certa com `pytest.raises`.
4. **Rodar com o código correto:** o teste novo tem que passar.
5. **Reaplicar a mudança errada:** o teste novo tem que falhar. Depois desfazer de novo.
6. **Registrar neste documento:** o teste novo, a saída do pytest com a falha e o que aprendemos.

**Ordem das correções**

| # | Teste | Status | Por que nesta ordem |
| --- | --- | --- | --- |
| 1 | `test_aplica_cupom` | Concluída | Caso mais direto: trocar `x == x` por um valor esperado |
| 2 | `test_total_carrinho` | Concluída | Mesmo defeito do 1, em outro módulo; fixa o padrão |
| 3 | `test_frete` | Concluída | Exige pensar nos dois lados da regra (grátis e cobrado) |
| 4 | `test_cupom_invalido` | Concluída | Testa uma exceção, e não um valor; usa `pytest.raises` |

**Comandos**

```bash
# rodar só os testes do exercício, sem cache de bytecode (ver "Armadilha" na Correção 1)
PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider tests/test_ruins.py

# desfazer uma mudança errada no código
git checkout -- src && git status
```

O `pytest` precisa estar instalado (`pip install -r requirements.txt`, de preferência num ambiente virtual).

## Correção 1: `test_aplica_cupom`

O teste compara `aplica_cupom` com ela mesma, então qualquer desconto errado passa. A correção é escrever o valor esperado: R$ 100 com 10% de desconto dá `90.0`.

**Teste antigo**

```python
def test_aplica_cupom():
    resultado = aplica_cupom(100, "PROMO10")
    assert resultado == aplica_cupom(100, "PROMO10")
```

**Mudança errada** em `src/descontos/cupom.py`:

```diff
-    "PROMO10": 0.10,
+    "PROMO10": 0.90,
```

As duas chamadas usam o mesmo código quebrado e devolvem `10.0`. Como `10.0 == 10.0`, o teste passa.

**Teste reescrito**

```python
def test_promo10_da_10_por_cento_de_desconto():
    assert aplica_cupom(100, "PROMO10") == 90.0
```

**Registro**

- [x] Mudança errada aplicada; teste antigo passou
- [x] Teste reescrito em `tests/test_ruins.py`
- [x] Teste novo passa com o código correto
- [x] Teste novo falha com a mudança errada

**Resultado (11/12/2026):** concluída. Com o código correto, o teste novo passa e a suíte inteira dá 19 passed. Com a mudança errada, ele falha:

```text
E       AssertionError: assert 10.0 == 90.0
E        +  where 10.0 = aplica_cupom(100, 'PROMO10')
1 failed
```

**Aprendizado:** a mensagem de falha já mostra o bug. O código deu 10.0 quando a regra manda 90.0.

**Armadilha encontrada:** na primeira tentativa, o teste novo falhou também com o código correto. A causa foi o cache do Python (`__pycache__`): a troca de `0.10` por `0.90` não muda o tamanho do arquivo, e o código foi restaurado no mesmo segundo, então o Python reaproveitou o `.pyc` com o bug. Para evitar isso, rode os testes com `PYTHONDONTWRITEBYTECODE=1` ou apague o `__pycache__` depois de desfazer a mudança.

## Correção 2: `test_total_carrinho`

O teste compara `total()` com ele mesmo, o mesmo defeito da Correção 1. A correção é escrever o total esperado: 2 canecas de R$ 30 dão `60.0`.

**Teste antigo**

```python
def test_total_carrinho():
    c = Carrinho()
    c.adicionar("caneca", preco=30.0, quantidade=2)
    assert c.total() == c.total()
```

**Mudança errada** em `src/carrinho.py`:

```diff
-            total += item.preco * item.quantidade
+            total += item.preco
```

O total passa a ser `30.0`. Como `30.0 == 30.0`, o teste passa.

**Teste reescrito**

```python
def test_total_multiplica_preco_pela_quantidade():
    c = Carrinho()
    c.adicionar("caneca", preco=30.0, quantidade=2)
    assert c.total() == 60.0
```

A quantidade precisa ser maior que 1. Com `quantidade=1`, o código errado daria o mesmo resultado e o teste não pegaria o bug.

**Registro**

- [x] Mudança errada aplicada; teste antigo passou
- [x] Teste reescrito em `tests/test_ruins.py`
- [x] Teste novo passa com o código correto
- [x] Teste novo falha com a mudança errada

**Resultado (11/12/2026):** concluída. Com o código correto, o teste novo passa e a suíte inteira dá 19 passed. Com a mudança errada, ele falha:

```text
E       assert 30.0 == 60.0
E        +  where 30.0 = total()
1 failed
```

**Aprendizado:** é o mesmo padrão da Correção 1, e os dados do teste também importam. O valor esperado só pega o bug porque a quantidade é 2. Com quantidade 1, preço e preço × quantidade dariam o mesmo número.

## Correção 3: `test_frete`

O teste só confere que o frete não é `None`, e qualquer número serve. A correção é testar os dois lados da regra: a partir de R$ 150 o frete é grátis; abaixo disso custa R$ 2,50 por kg.

**Teste antigo**

```python
def test_frete():
    assert calcula_frete(total=200, peso=3) is not None
```

**Mudança errada** em `src/frete.py`:

```diff
     if total >= FRETE_GRATIS_A_PARTIR_DE:
-        return 0.0
+        return 999.0
```

A função devolve `999.0`, que não é `None`, então o teste passa.

**Teste reescrito**

```python
def test_frete_gratis_a_partir_de_150():
    assert calcula_frete(total=200, peso=3) == 0.0


def test_frete_abaixo_de_150_cobra_por_peso():
    assert calcula_frete(total=100, peso=3) == 7.5  # 3 kg x R$ 2,50
```

Com um teste só, metade dos bugs passaria: um código que sempre devolve 0 passa no primeiro, e um que sempre cobra passa no segundo. Opcional: testar o limite exato, `total=150` deve dar `0.0`.

**Registro**

- [x] Mudança errada aplicada; teste antigo passou
- [x] Teste reescrito em `tests/test_ruins.py`
- [x] Testes novos passam com o código correto
- [x] Pelo menos um teste novo falha com a mudança errada

**Resultado (11/12/2026):** concluída. Os 2 testes novos passam com o código correto, e a suíte inteira passa a ter 20 testes, todos passando. Além da mudança errada principal, testamos dois bugs extras, e cada bug derruba exatamente um teste:

| Mudança errada | Teste que falha | Falha |
| --- | --- | --- |
| A) Frete grátis cobra R$ 999 | `test_frete_gratis_a_partir_de_150` | `assert 999.0 == 0.0` |
| B) Sempre cobra (sem frete grátis) | `test_frete_gratis_a_partir_de_150` | `assert 7.5 == 0.0` |
| C) Nunca cobra | `test_frete_abaixo_de_150_cobra_por_peso` | `assert 0.0 == 7.5` |

**Aprendizado:** cada teste vigia um lado da regra. Sem o segundo teste, o bug C (frete sempre grátis) passaria despercebido.

## Correção 4: `test_cupom_invalido`

O teste não tem nenhum `assert` e engole qualquer exceção, então não existe resultado que o faça falhar. A correção é exigir a exceção certa, `CupomInvalido`, com `pytest.raises`.

**Teste antigo**

```python
def test_cupom_invalido():
    try:
        aplica_cupom(100, "XYZ")
    except Exception:
        pass
```

**Mudança errada** em `src/descontos/cupom.py`:

```diff
     if codigo_normalizado not in CUPONS:
-        raise CupomInvalido(f"Cupom inexistente: {codigo!r}")
+        return valor
```

Se a função lança erro, o `except` engole. Se não lança, o bloco termina normalmente. O teste passa nos dois casos.

**Teste reescrito**

```python
import pytest
from erros import CupomInvalido


def test_cupom_inexistente_lanca_cupom_invalido():
    with pytest.raises(CupomInvalido):
        aplica_cupom(100, "XYZ")
```

O tipo específico importa: com `pytest.raises(Exception)`, um erro qualquer, como um `TypeError` de um bug, também faria o teste passar. Opcional: `PRIMEIRACOMPRA` fora do primeiro pedido também deve lançar `CupomInvalido`.

**Registro**

- [x] Mudança errada aplicada; teste antigo passou
- [x] Teste reescrito em `tests/test_ruins.py`
- [x] Teste novo passa com o código correto
- [x] Teste novo falha com a mudança errada

**Resultado (11/12/2026):** concluída. Com o código correto, o teste novo passa. Testamos a mudança errada principal e um bug extra:

| Mudança errada | Com `pytest.raises(CupomInvalido)` | Com `pytest.raises(Exception)` |
| --- | --- | --- |
| A) Cupom inexistente aceito (`return valor`) | Falha: `DID NOT RAISE CupomInvalido` | Falha |
| B) Lança `ValueError` em vez de `CupomInvalido` | Falha: `ValueError: Cupom inexistente: 'XYZ'` | Passa (bug escapa) |

**Aprendizado:** `pytest.raises` exige que o erro aconteça. O tipo específico exige que seja o erro certo: o `ValueError` escaparia de um teste com `Exception` genérico.

## Verificação final e lições aprendidas

O exercício termina quando cada uma das 4 mudanças erradas faz pelo menos um teste falhar e a suíte inteira passa com o código correto.

- [x] Cada mudança errada, aplicada sozinha, derruba pelo menos um teste
- [x] `pytest -q` passa com o código correto: 20 passed, incluindo `test_carrinho.py`, `test_pedidos.py` e `test_quantidade.py`
- [x] `ruff check tests/test_ruins.py` sem avisos
- [x] `git status` mostra só `tests/test_ruins.py` e este documento alterados
- [ ] Commit na branch `lab-Eduardo-Eliana-aula05`

**Verificação final (11/12/2026):** as 4 mudanças erradas originais, aplicadas uma por vez contra o arquivo final:

| Mudança errada | Teste que falha | Resultado |
| --- | --- | --- |
| PROMO10 com 90% | `test_promo10_da_10_por_cento_de_desconto` | 1 failed, 4 passed |
| Total ignora quantidade | `test_total_multiplica_preco_pela_quantidade` | 1 failed, 4 passed |
| Frete grátis cobra R$ 999 | `test_frete_gratis_a_partir_de_150` | 1 failed, 4 passed |
| Cupom inexistente aceito | `test_cupom_inexistente_lanca_cupom_invalido` | 1 failed, 4 passed |

**Lições**

- Um teste só protege o código se disser qual resultado espera, calculado à mão a partir da regra.
- Comparar a saída do código com ela mesma (`x == x`) nunca falha.
- Para erros, usar `pytest.raises` com o tipo específico da exceção, e não `try/except`.
- Uma regra com dois lados (grátis e cobrado) precisa de um teste para cada lado.
- Para saber se um teste funciona, quebre o código de propósito e veja o teste falhar.
