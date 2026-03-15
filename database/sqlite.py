"""Persistencia SQLite para horarios, mensagens e historico de envio."""

from __future__ import annotations

import hashlib
import sqlite3
from datetime import date, datetime
from pathlib import Path


def _hash_texto(valor: str) -> str:
    """Gera hash SHA-256 de um texto normalizado."""
    return hashlib.sha256(valor.encode("utf-8")).hexdigest()


def _normalizar_parte(valor: str | None) -> str:
    """Normaliza partes de texto para uso em chaves de deduplicacao."""
    return (valor or "").strip().lower()


def _criar_tabela_envios(cursor: sqlite3.Cursor) -> None:
    """Cria tabela de historico de envios com granularidade diaria."""
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS envios_whatsapp (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hash_mensagem TEXT NOT NULL,
            provider TEXT NOT NULL,
            destinatario TEXT NOT NULL,
            data_referencia TEXT NOT NULL,
            enviado_em TEXT NOT NULL,
            UNIQUE(hash_mensagem, provider, destinatario, data_referencia)
        )
        """
    )


def _coluna_existe(cursor: sqlite3.Cursor, tabela: str, coluna: str) -> bool:
    """Verifica se uma coluna existe na tabela."""
    linhas = cursor.execute(f"PRAGMA table_info({tabela})").fetchall()
    return any(linha[1] == coluna for linha in linhas)


def _migrar_envios_para_diario(cursor: sqlite3.Cursor) -> None:
    """Migra schema antigo de envios para permitir reenviar em dias diferentes."""
    tabelas = cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='envios_whatsapp'"
    ).fetchall()
    if not tabelas:
        _criar_tabela_envios(cursor)
        return

    if _coluna_existe(cursor, "envios_whatsapp", "data_referencia"):
        return

    cursor.execute("ALTER TABLE envios_whatsapp RENAME TO envios_whatsapp_legado")
    _criar_tabela_envios(cursor)

    cursor.execute(
        """
        INSERT OR IGNORE INTO envios_whatsapp (
            hash_mensagem,
            provider,
            destinatario,
            data_referencia,
            enviado_em
        )
        SELECT
            hash_mensagem,
            provider,
            destinatario,
            CASE
                WHEN length(enviado_em) >= 10 THEN substr(enviado_em, 1, 10)
                ELSE date('now')
            END,
            enviado_em
        FROM envios_whatsapp_legado
        """
    )

    cursor.execute("DROP TABLE envios_whatsapp_legado")


def inicializar_banco(caminho_banco: str = "database/cecilia.db") -> None:
    """Cria o banco e tabelas caso nao existam."""
    caminho = Path(caminho_banco)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(caminho) as conexao:
        cursor = conexao.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS horarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hash_horario TEXT NOT NULL UNIQUE,
                disciplina TEXT,
                periodo TEXT,
                horario TEXT,
                data_horario TEXT,
                predio TEXT,
                bloco TEXT,
                sala TEXT,
                professor TEXT,
                coletado_em TEXT NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS mensagens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hash_mensagem TEXT NOT NULL UNIQUE,
                mensagem TEXT NOT NULL,
                gerado_em TEXT NOT NULL
            )
            """
        )

        _migrar_envios_para_diario(cursor)
        conexao.commit()


def salvar_horarios(
    horarios: list[dict[str, str]], caminho_banco: str = "database/cecilia.db"
) -> dict[str, int]:
    """Salva horarios no banco com deduplicacao por hash."""
    agora = datetime.now().isoformat(timespec="seconds")
    inseridos = 0

    with sqlite3.connect(caminho_banco) as conexao:
        cursor = conexao.cursor()

        for aula in horarios:
            chave = "|".join(
                [
                    _normalizar_parte(aula.get("data")),
                    _normalizar_parte(aula.get("dia_semana")),
                    _normalizar_parte(aula.get("disciplina")),
                    _normalizar_parte(aula.get("hora_inicio")),
                    _normalizar_parte(aula.get("hora_fim")),
                    _normalizar_parte(aula.get("periodo")),
                    _normalizar_parte(aula.get("horario")),
                    _normalizar_parte(aula.get("data_horario")),
                    _normalizar_parte(aula.get("predio")),
                    _normalizar_parte(aula.get("bloco")),
                    _normalizar_parte(aula.get("sala")),
                    _normalizar_parte(aula.get("professor")),
                ]
            )
            hash_horario = _hash_texto(chave)

            cursor.execute(
                """
                INSERT OR IGNORE INTO horarios (
                    hash_horario,
                    disciplina,
                    periodo,
                    horario,
                    data_horario,
                    predio,
                    bloco,
                    sala,
                    professor,
                    coletado_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    hash_horario,
                    aula.get("disciplina", ""),
                    aula.get("periodo", ""),
                    aula.get("horario", ""),
                    aula.get("data", "") or aula.get("data_horario", ""),
                    aula.get("predio", ""),
                    aula.get("bloco", ""),
                    aula.get("sala", ""),
                    aula.get("professor", ""),
                    agora,
                ),
            )

            if cursor.rowcount > 0:
                inseridos += 1

        conexao.commit()
        total = cursor.execute("SELECT COUNT(*) FROM horarios").fetchone()[0]

    return {"inseridos": inseridos, "total": total}


def salvar_mensagens(
    mensagens: list[str], caminho_banco: str = "database/cecilia.db"
) -> dict[str, int]:
    """Salva mensagens no banco com deduplicacao por hash."""
    agora = datetime.now().isoformat(timespec="seconds")
    inseridas = 0

    with sqlite3.connect(caminho_banco) as conexao:
        cursor = conexao.cursor()

        for mensagem in mensagens:
            texto = (mensagem or "").strip()
            if not texto:
                continue

            hash_mensagem = _hash_texto(texto)
            cursor.execute(
                """
                INSERT OR IGNORE INTO mensagens (hash_mensagem, mensagem, gerado_em)
                VALUES (?, ?, ?)
                """,
                (hash_mensagem, texto, agora),
            )

            if cursor.rowcount > 0:
                inseridas += 1

        conexao.commit()
        total = cursor.execute("SELECT COUNT(*) FROM mensagens").fetchone()[0]

    return {"inseridas": inseridas, "total": total}


def _data_referencia_hoje() -> str:
    """Retorna data atual no formato ISO (YYYY-MM-DD)."""
    return date.today().isoformat()


def ja_enviou_resumo_hoje(
    mensagem_resumo: str,
    provider: str,
    destinatario: str,
    caminho_banco: str = "database/cecilia.db",
    data_referencia: str | None = None,
) -> bool:
    """Informa se o mesmo resumo ja foi enviado hoje para o destinatario."""
    texto = (mensagem_resumo or "").strip()
    if not texto:
        return False

    data_chave = data_referencia or _data_referencia_hoje()
    hash_mensagem = _hash_texto(texto)

    with sqlite3.connect(caminho_banco) as conexao:
        cursor = conexao.cursor()
        existe = cursor.execute(
            """
            SELECT 1
            FROM envios_whatsapp
            WHERE hash_mensagem = ?
              AND provider = ?
              AND destinatario = ?
              AND data_referencia = ?
            LIMIT 1
            """,
            (hash_mensagem, provider, destinatario, data_chave),
        ).fetchone()

    return bool(existe)


def filtrar_mensagens_pendentes_envio(
    mensagens: list[str],
    provider: str,
    destinatario: str,
    caminho_banco: str = "database/cecilia.db",
    data_referencia: str | None = None,
    limite_diario: int = 1,
) -> list[str]:
    """Retorna mensagens ainda nao enviadas no dia para provider+destinatario."""
    pendentes: list[str] = []
    data_chave = data_referencia or _data_referencia_hoje()

    with sqlite3.connect(caminho_banco) as conexao:
        cursor = conexao.cursor()
        total_enviado_hoje = cursor.execute(
            """
            SELECT COUNT(*)
            FROM envios_whatsapp
            WHERE provider = ?
              AND destinatario = ?
              AND data_referencia = ?
            """,
            (provider, destinatario, data_chave),
        ).fetchone()[0]

        restante_hoje = max(limite_diario - total_enviado_hoje, 0)
        if restante_hoje <= 0:
            return []

        for mensagem in mensagens:
            texto = (mensagem or "").strip()
            if not texto:
                continue

            hash_mensagem = _hash_texto(texto)
            existe = cursor.execute(
                """
                SELECT 1
                FROM envios_whatsapp
                WHERE hash_mensagem = ?
                  AND provider = ?
                  AND destinatario = ?
                  AND data_referencia = ?
                LIMIT 1
                """,
                (hash_mensagem, provider, destinatario, data_chave),
            ).fetchone()

            if not existe:
                pendentes.append(texto)

    return pendentes[:restante_hoje]


def registrar_mensagens_enviadas(
    mensagens_enviadas: list[str],
    provider: str,
    destinatario: str,
    caminho_banco: str = "database/cecilia.db",
    data_referencia: str | None = None,
) -> dict[str, int]:
    """Registra mensagens enviadas no historico diario de envios."""
    agora = datetime.now().isoformat(timespec="seconds")
    data_chave = data_referencia or _data_referencia_hoje()
    registradas = 0

    with sqlite3.connect(caminho_banco) as conexao:
        cursor = conexao.cursor()

        for mensagem in mensagens_enviadas:
            texto = (mensagem or "").strip()
            if not texto:
                continue

            hash_mensagem = _hash_texto(texto)
            cursor.execute(
                """
                INSERT OR IGNORE INTO envios_whatsapp (
                    hash_mensagem,
                    provider,
                    destinatario,
                    data_referencia,
                    enviado_em
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (hash_mensagem, provider, destinatario, data_chave, agora),
            )

            if cursor.rowcount > 0:
                registradas += 1

        conexao.commit()
        total = cursor.execute("SELECT COUNT(*) FROM envios_whatsapp").fetchone()[0]

    return {"registradas": registradas, "total": total}
