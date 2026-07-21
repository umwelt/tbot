# Setup on a new machine

Goal: after clone, you can run `tradebot analyze AAPL` in under 10 minutes.

## Requirements

| Tool | Version | Notes |
|---|---|---|
| Python | **3.10 – 3.12 preferred** (3.13+ often OK) | `python3 --version` |
| git | any recent | to clone/pull |
| pip | comes with venv | |
| Internet | for live prices / research | offline tests work without net |

**macOS:** Xcode CLT sometimes needed (`xcode-select --install`).  
**Windows:** install [Python from python.org](https://www.python.org/downloads/) and tick **“Add python.exe to PATH”**. Use Git Bash or PowerShell.  
**Linux:** `sudo apt install python3 python3-venv python3-pip git` (Debian/Ubuntu).

---

## Path A — bootstrap script (recommended)

```bash
git clone <YOUR_REPO_URL> trade-bot
cd trade-bot
chmod +x scripts/bootstrap.sh
./scripts/bootstrap.sh
source .venv/bin/activate
tradebot --help
```

The script:

1. Creates `.venv`  
2. `pip install -e ".[dev]"`  
3. Ensures `config.yaml` exists  
4. Runs offline tests (`pytest -m "not network"`)  

---

## Path B — manual

```bash
git clone <YOUR_REPO_URL> trade-bot
cd trade-bot

python3 -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1

python -m pip install -U pip
pip install -e ".[dev]"

# optional clean config
# cp config.example.yaml config.yaml

pytest -m "not network" -q
tradebot analyze AAPL
```

---

## Verify install

```bash
source .venv/bin/activate
which tradebot          # should point inside .venv
tradebot --help
pytest -m "not network" -q    # expect all passed
```

Optional live-data checks (need internet; may flake):

```bash
pytest -m network -q
tradebot research AAPL
```

---

## After `git pull` on an existing machine

```bash
cd trade-bot
source .venv/bin/activate
git pull
pip install -e ".[dev]"    # picks up new deps
pytest -m "not network" -q
```

---

## What is *not* shared between machines

| Path | In git? | Why |
|---|---|---|
| `.venv/` | no | machine-specific |
| `data/paper.db` | no | your fake portfolio |
| `reports/*.md` | no | generated locally |
| `.env` | no | secrets |

So: **code is shared; paper money balances are personal.**

---

## Edit once after setup

In `config.yaml`:

```yaml
data:
  edgar_user_agent: "tradebot your.real.email@example.com"
```

SEC asks for a real contact string. Use a family email.

---

## Push this project to GitHub (first time)

On the machine that has the code:

```bash
cd trade-bot
git status                    # should already be a repo
# if not: git init && git add -A && git commit -m "Initial tradebot"
# create empty repo on GitHub, then:
git remote add origin git@github.com:YOU/trade-bot.git
git branch -M main
git push -u origin main
```

On the student’s machine: only `git clone` + bootstrap.
