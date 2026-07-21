# Troubleshooting

## `tradebot: command not found`

You are not in the virtualenv.

```bash
cd trade-bot
source .venv/bin/activate   # Windows: .venv\Scripts\activate
which tradebot
```

If still missing: `pip install -e ".[dev]"`.

---

## `ModuleNotFoundError: yfinance` / `typer` / …

Dependencies not installed in this environment.

```bash
source .venv/bin/activate
pip install -e ".[dev]"
```

---

## `No price data for 'XYZ'`

- Check the ticker spelling.  
- EU stocks need exchange suffix: `SAP.DE`, `ASML.AS`, `MC.PA`.  
- Yahoo may be down — try later.  
- Offline unit tests should still pass: `pytest -m "not network" -q`.

---

## Research hangs or SEC errors

- Set a real `data.edgar_user_agent` email in `config.yaml`.  
- Don’t hammer EDGAR (the client already rate-limits).  
- Non-US symbols often have empty EDGAR sections — that’s normal.

---

## `Insufficient cash` / `Insufficient shares`

Local paper account limits. Check:

```bash
tradebot status
```

Reset: `rm data/paper.db`.

---

## Tests fail after pull

```bash
source .venv/bin/activate
pip install -e ".[dev]"
pytest -m "not network" -q
```

If only `network` tests fail, ignore them offline or wait for Yahoo/SEC.

---

## Wrong Python version

Prefer 3.10–3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

---

## `Permission denied: scripts/bootstrap.sh`

```bash
chmod +x scripts/bootstrap.sh
./scripts/bootstrap.sh
```

---

## Config not applied

- Run commands from the **project root** (`trade-bot/`).  
- Confirm you’re editing the `config.yaml` next to `README.md`.  
- Restart the command (config is cached per process).

---

## Want a clean machine state

```bash
rm -rf .venv data/paper.db reports/*.md
./scripts/bootstrap.sh
source .venv/bin/activate
```
