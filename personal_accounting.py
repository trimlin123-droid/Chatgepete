#!/usr/bin/env python3
"""CLI para contabilidad personal."""

from __future__ import annotations

import argparse
import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable


DEFAULT_DB = "contabilidad.db"


@dataclass
class Movimiento:
    fecha: str
    tipo: str
    categoria: str
    monto: float
    descripcion: str


class ContabilidadDB:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS movimientos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT NOT NULL,
                    tipo TEXT NOT NULL CHECK(tipo IN ('ingreso','gasto')),
                    categoria TEXT NOT NULL,
                    monto REAL NOT NULL CHECK(monto > 0),
                    descripcion TEXT DEFAULT ''
                )
                """
            )
            conn.commit()

    def agregar_movimiento(
        self,
        tipo: str,
        monto: float,
        categoria: str,
        descripcion: str,
        fecha: str | None = None,
    ) -> None:
        fecha_final = fecha or date.today().isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO movimientos (fecha, tipo, categoria, monto, descripcion)
                VALUES (?, ?, ?, ?, ?)
                """,
                (fecha_final, tipo, categoria, monto, descripcion),
            )
            conn.commit()

    def listar_movimientos(self, limite: int = 20) -> list[Movimiento]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT fecha, tipo, categoria, monto, descripcion
                FROM movimientos
                ORDER BY fecha DESC, id DESC
                LIMIT ?
                """,
                (limite,),
            ).fetchall()
        return [Movimiento(**dict(row)) for row in rows]

    def resumen(self, desde: str | None = None, hasta: str | None = None) -> dict[str, float]:
        clausulas = []
        params: list[str] = []
        if desde:
            clausulas.append("fecha >= ?")
            params.append(desde)
        if hasta:
            clausulas.append("fecha <= ?")
            params.append(hasta)

        where = f"WHERE {' AND '.join(clausulas)}" if clausulas else ""

        query = f"""
            SELECT
                SUM(CASE WHEN tipo='ingreso' THEN monto ELSE 0 END) AS ingresos,
                SUM(CASE WHEN tipo='gasto' THEN monto ELSE 0 END) AS gastos
            FROM movimientos
            {where}
        """
        with self._connect() as conn:
            row = conn.execute(query, params).fetchone()

        ingresos = float(row["ingresos"] or 0)
        gastos = float(row["gastos"] or 0)
        return {
            "ingresos": ingresos,
            "gastos": gastos,
            "balance": ingresos - gastos,
        }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Programa de contabilidad personal")
    parser.add_argument("--db", default=DEFAULT_DB, help="Ruta del archivo SQLite")

    subparsers = parser.add_subparsers(dest="comando", required=True)

    ingreso = subparsers.add_parser("agregar-ingreso", help="Registrar un ingreso")
    _add_movimiento_args(ingreso)

    gasto = subparsers.add_parser("agregar-gasto", help="Registrar un gasto")
    _add_movimiento_args(gasto)

    listar = subparsers.add_parser("listar", help="Listar movimientos recientes")
    listar.add_argument("--limite", type=int, default=20, help="Cantidad máxima de registros")

    resumen = subparsers.add_parser("resumen", help="Mostrar resumen financiero")
    resumen.add_argument("--desde", help="Fecha inicio (YYYY-MM-DD)")
    resumen.add_argument("--hasta", help="Fecha fin (YYYY-MM-DD)")

    return parser.parse_args()


def _add_movimiento_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--monto", type=float, required=True, help="Monto positivo")
    parser.add_argument("--categoria", required=True, help="Categoría del movimiento")
    parser.add_argument("--descripcion", default="", help="Descripción opcional")
    parser.add_argument("--fecha", help="Fecha (YYYY-MM-DD), por defecto hoy")


def _validar_fecha(fecha: str) -> None:
    try:
        date.fromisoformat(fecha)
    except ValueError as exc:
        raise SystemExit(f"Fecha inválida: {fecha}. Usa formato YYYY-MM-DD") from exc


def _validar_monto(monto: float) -> None:
    if monto <= 0:
        raise SystemExit("El monto debe ser mayor a 0")


def _imprimir_tabla(movimientos: Iterable[Movimiento]) -> None:
    print(f"{'Fecha':<12} {'Tipo':<8} {'Categoría':<15} {'Monto':>10} Descripción")
    print("-" * 70)
    for mov in movimientos:
        print(
            f"{mov.fecha:<12} {mov.tipo:<8} {mov.categoria:<15} "
            f"{mov.monto:>10.2f} {mov.descripcion}"
        )


def main() -> None:
    args = _parse_args()
    db = ContabilidadDB(args.db)

    if args.comando in {"agregar-ingreso", "agregar-gasto"}:
        _validar_monto(args.monto)
        if args.fecha:
            _validar_fecha(args.fecha)

        tipo = "ingreso" if args.comando == "agregar-ingreso" else "gasto"
        db.agregar_movimiento(
            tipo=tipo,
            monto=args.monto,
            categoria=args.categoria,
            descripcion=args.descripcion,
            fecha=args.fecha,
        )
        print(f"OK: {tipo} registrado correctamente.")
        return

    if args.comando == "listar":
        movimientos = db.listar_movimientos(args.limite)
        if not movimientos:
            print("No hay movimientos registrados.")
            return
        _imprimir_tabla(movimientos)
        return

    if args.comando == "resumen":
        if args.desde:
            _validar_fecha(args.desde)
        if args.hasta:
            _validar_fecha(args.hasta)

        data = db.resumen(desde=args.desde, hasta=args.hasta)
        print("Resumen financiero")
        print(f"Ingresos: {data['ingresos']:.2f}")
        print(f"Gastos:   {data['gastos']:.2f}")
        print(f"Balance:  {data['balance']:.2f}")
        return

    raise SystemExit("Comando no soportado")


if __name__ == "__main__":
    main()
