import sqlite3
import pytest

from app.carrinho_db import (
    criar_tabela,
    adicionar_item,
    listar_itens,
    calcular_total,
    limpar_carrinho
)

# =========================
# FIXTURE (banco isolado)
# =========================
@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:")
    criar_tabela(conn)
    yield conn
    conn.close()


# =========================
# MISSÃO 1 — PERSISTÊNCIA
# =========================

def test_item_persiste_no_banco(db):
    # Arrange
    adicionar_item(db, "Notebook", 2500.00, 1)

    # Act
    itens = listar_itens(db)

    # Assert
    assert len(itens) == 1
    assert itens[0]["nome"] == "Notebook"
    assert itens[0]["preco"] == 2500.00
    assert itens[0]["quantidade"] == 1


def test_multiplos_itens_persistem(db):
    # Arrange
    adicionar_item(db, "Mouse", 100.00, 2)
    adicionar_item(db, "Teclado", 200.00, 1)
    adicionar_item(db, "Monitor", 800.00, 1)

    # Act
    itens = listar_itens(db)

    # Assert
    assert len(itens) == 3


def test_preco_negativo_lanca_value_error(db):
    # Assert
    with pytest.raises(ValueError):
        adicionar_item(db, "Produto Inválido", -10.00, 1)


# =========================
# MISSÃO 2 — TOTAL
# =========================

def test_carrinho_vazio_retorna_zero(db):
    # Arrange: banco vazio

    # Act
    total = calcular_total(db)

    # Assert
    assert total == 0.0


def test_total_considera_quantidade(db):
    # Arrange
    adicionar_item(db, "Produto", 50.00, 3)

    # Act
    total = calcular_total(db)

    # Assert
    assert total == 150.0


def test_total_multiplos_itens(db):
    # Arrange
    adicionar_item(db, "A", 10.00, 2)   # 20
    adicionar_item(db, "B", 5.00, 4)    # 20
    adicionar_item(db, "C", 2.50, 2)    # 5

    # Act
    total = calcular_total(db)

    # Assert
    assert total == 45.0


# =========================
# MISSÃO 3 — LIMPEZA
# =========================

def test_limpar_remove_todos_os_itens(db):
    # Arrange
    adicionar_item(db, "Item1", 10.00, 1)
    adicionar_item(db, "Item2", 20.00, 1)

    # Act
    limpar_carrinho(db)

    itens = listar_itens(db)
    total = calcular_total(db)

    # Assert
    assert itens == []
    assert total == 0.0


def test_pode_adicionar_apos_limpar(db):
    # Arrange
    adicionar_item(db, "Item Antigo", 10.00, 1)
    limpar_carrinho(db)

    adicionar_item(db, "Item Novo", 50.00, 2)

    # Act
    itens = listar_itens(db)

    # Assert
    assert len(itens) == 1
    assert itens[0]["nome"] == "Item Novo"
    assert itens[0]["preco"] == 50.00
    assert itens[0]["quantidade"] == 2