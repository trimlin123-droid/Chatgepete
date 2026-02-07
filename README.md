# Contabilidad personal (CLI)

Este repositorio incluye un programa en Python para llevar tu contabilidad personal desde terminal.

## Requisitos

- Python 3.10+

## Uso rápido

```bash
python personal_accounting.py --db datos/mi_contabilidad.db agregar-ingreso --monto 1500 --categoria salario --descripcion "Nómina"
python personal_accounting.py --db datos/mi_contabilidad.db agregar-gasto --monto 80 --categoria transporte --descripcion "Gasolina"
python personal_accounting.py --db datos/mi_contabilidad.db listar --limite 10
python personal_accounting.py --db datos/mi_contabilidad.db resumen
```

## Comandos

- `agregar-ingreso`: registra un ingreso.
- `agregar-gasto`: registra un gasto.
- `listar`: muestra movimientos recientes.
- `resumen`: muestra ingresos, gastos y balance; acepta `--desde` y `--hasta`.

## Pruebas

```bash
python -m unittest discover -s tests
```
