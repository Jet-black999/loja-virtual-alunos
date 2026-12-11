"""Testes "que não testam": exercício da Aula 05.

Todos passam. Prove, alterando o código para uma versão errada, que
eles não protegem nada. Depois reescreva cada um.
"""

import pytest

from carrinho import Carrinho
from descontos.cupom import aplica_cupom
from erros import CupomInvalido
from frete import calcula_frete


def test_promo10_da_10_por_cento_de_desconto():
    assert aplica_cupom(100, "PROMO10") == 90.0


def test_cupom_inexistente_lanca_cupom_invalido():
    with pytest.raises(CupomInvalido):
        aplica_cupom(100, "XYZ")


def test_frete_gratis_a_partir_de_150():
    assert calcula_frete(total=200, peso=3) == 0.0


def test_frete_abaixo_de_150_cobra_por_peso():
    assert calcula_frete(total=100, peso=3) == 7.5  # 3 kg x R$ 2,50


def test_total_multiplica_preco_pela_quantidade():
    c = Carrinho()
    c.adicionar("caneca", preco=30.0, quantidade=2)
    assert c.total() == 60.0
