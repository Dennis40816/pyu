# pyu

可用、簡潔、分層清晰的 Python 工具庫骨架。此專案聚焦四大核心能力：Logging、Progress、Signals、System Facilities（FS/SysEnv/IO/Concurrency），並以 api 層統一對外。

本 README 按 0–5 章節提供最詳細的可覆現說明，第一次接觸也能直接上手。

—

# 0 章｜通用要求（一次看懂）

- 語言與風格
  - 命名：snake_case（class 依 PEP8 用 CamelCase）；絕對匯入，嚴禁相對匯入（..）。
  - 風格：Linux 簡潔哲學（能小就小、各做一件事）；Windows 先可用。
  - 註解：在 code 區塊中一律使用英文註解。
  - 格式化：black；型別標註遵循 Python 3.12+。
- 工具與版本
  - 最低 Python 版本：3.12。
  - 套件管理與跨專案引用：以 uv 統一（或等效流程）。
  - 版本：自 1.0.0 起版（pyproject.toml 與 pyu/__init__.py 同步）。
- 日誌（logger）
  - 預設格式：[%(levelname)s] (%(funcName)s): %(message)s。
  - 所有 function 應埋入 pyu 的 logger；避免重複 handlers；集中管理於 pyu.core.logging。
- 進度條
  - 長任務必提供進度提示；支援 sync/async、巢狀；可與 Signals 協作。
- Signals（Ctrl+C）
  - 提供可巢狀的 SignalContext / AsyncSignalContext；收到中斷能即時退出並釋放資源。
- 系統操作與 I/O
  - 路徑一律用 Path；交易式檔案流程採 暫存 → Path.replace() 原子換檔。
  - 任何 I/O 預設允許 timeout，與 retry 分離。
  - 任何暫時性的工作目錄/環境變數/sys.path 變更，務必用 context manager 封裝。
- API 與分層
  - 低層在 src/pyu/core/...；對外穩定面由 src/pyu/api/... 統一 re-export；pyu/__init__.py 只做薄 re-export 與預設 logger 啟動。
  - 高層（application/services）不可反向依賴核心（core）。
- 文件與測試
  - README.md、docs/ 以 Markdown；保留 tests/unit 與 tests/integration 骨架。

—

# 1 章｜專案架構與分層說明

主要目錄（節錄）：

```
.
├─config/
├─data/
│  ├─raw/
│  └─processed/
├─docs/
├─scripts/
│  ├─run_checks.py
│  └─git_hook/
├─spec/
├─src/
│  └─pyu/
│     ├─__main__.py
│     ├─__init__.py
│     ├─api/
│     ├─application/
│     │  └─ap_example/
│     ├─cli/
│     ├─config/
│     ├─core/
│     │  ├─fs/
│     │  ├─logging/
│     │  ├─progress/
│     │  └─lib_example/
│     ├─infra/
│     ├─services/
│     └─utils/
└─tests/
   ├─unit/
   └─integration/
```

分層與依賴準則
- core：最低層、最穩定能力集合。任何上層可依賴 core；core 不依賴 application/services/infra。
- api：唯一對外穩定入口。只 re-export core 的 symbols，不寫業務邏輯。
- infra：與系統交互的底層封裝（檔案鎖、快取）。可依賴 core；上層可依賴 infra。
- services：以 core + infra 組合成服務單元。
- application：應用流程（pipeline、orchestration）。可依賴 services/infra/core。
- cli：命令列入口與 demo。每支子命令封裝為單例 class，由 CLIManager 掛載。
- utils：零星輕量工具。可視穩定性上移至 core。

—

# 2 章｜pyu 四大核心模組（目標 / Features / 設計理念 / API）

對外均由 src/pyu/api/ 匯出，並在 pyu/__init__.py 做少量 re-export 與預設 logger 啟動。

## 2.1 Logging（核心模組 #1）

- 目標：一致、極簡、可擴充；開箱即用；集中管理 handler。
- 主要 Features：
  - 函式門面 + 單例管理（LoggerManager）。
  - 格式切換：set_log_format；可擴充 JSON/preset。
  - 處理器管理：add_file_handler(path, rotate=...)；避免重複掛載；集中關閉。
  - 呼叫端追蹤：stacklevel=… 使 %(funcName)s 指向呼叫者。
- 設計理念：極簡預設、集中生命週期、對外以函式介面。
- API（api/logging_api.py）：
  - configure_logger(level=INFO, fmt=None) -> Logger
  - set_log_format(fmt)
  - add_file_handler(path, rotate=False, ...)
  - get_logger() -> Logger
  - debug/info/warning/error/critical(msg, ...)

使用片段：
```python
from pyu import info, set_log_format
info("start step A")  # [INFO] (<module>): start step A
set_log_format("[%(asctime)s] [%(levelname)s] (%(funcName)s): %(message)s")
```

## 2.2 Progress（核心模組 #2，已提供 sync 版）

- 目標：長任務明確進度；sync/async 對等（MVP 先 sync）；可巢狀；與 Signals 協作。
- 表面：
  - progress(iterable, ...)
  - track(total, ...)
  - progress_wrap(desc=None, total=None)
- 設計：一致體驗、無侵入、最少依賴（tqdm.auto；缺席時 fallback）。
使用片段：
```python
from pyu import progress, track
for x in progress(range(3), desc="work"):
    ...
with track(total=2, desc="steps") as p:
    p.update(1); p.update(1)
```

## 2.3 Signals（核心模組 #3，規劃中）

- 目標：可巢狀、可預測的 SIGINT；即時拋出、確保還原；async 友好。
- API（規劃）：
  - class SignalContext: __enter__/__exit__
  - class AsyncSignalContext: __aenter__/__aexit__

## 2.4 System Facilities（核心模組 #4，部分已完成）

FS（已提供）：
- join_path/ensure_dir/resolve/find_files
- atomic_write/atomic_replace/atomic_copy（全有或全無）
- clear_dir（清空資料夾但保留目錄）
- temp_dir/temp_file（context，自動清理）

SysEnv/IO/Concurrency（規劃中）：
- SysEnv：working_directory/temporary_env/sys_path_append。
- IO：read/write_text/json（atomic）、http_get/http_download（先 stdlib）。
- Concurrency：RetryPolicy/@retry、timeout/async_timeout、gather_limited、shielded。

—

# 3 章｜API 匯出與初始化

- src/pyu/api/：分領域 API（logging_api.py、progress_api.py、fs_api.py 等）re-export core。
- pyu/__init__.py：薄 re-export（常用介面直接 from pyu import ...），並在 import 時 configure_logger() 啟動預設日誌。
- 單例原則：LoggerManager（logging）與 CLIManager 為單例；其它功能以單例 class 管理。

—

# 4 章｜快速上手與測試

安裝（推薦 editable）：
```bash
uv venv
uv pip install --editable .
uv sync              # 安裝必要依賴（含 tqdm）與鎖定版本
uv sync --extra dev  # 安裝開發工具（pytest/black/ruff），可選
```

執行 CLI（demo）：
```bash
uv run python -m pyu --name Alice
```

執行測試（專案根目錄）：
```bash
pytest -q
```
備註：tests/conftest.py 已確保 `src` 可被匯入，直接在 repo 根即可執行測試。

依賴：
- 進度模組正式依賴 tqdm，已於 pyproject.toml 中宣告；請執行 `uv sync` 以安裝。

典型使用片段：

```python
# comments are in English (as required)

# SysEnv: working directory and environment
from pyu import working_directory, temporary_env, sys_path_append
from pathlib import Path

here = Path.cwd()
with working_directory("data/raw"):
    assert Path.cwd().name == "raw"
assert Path.cwd() == here

with temporary_env({"APP_MODE": "DEV"}):
    import os
    assert os.environ["APP_MODE"] == "DEV"

with sys_path_append("src"):
    import importlib
    # src/ becomes importable within this block

# IO: atomic file and HTTP helpers
from pyu import write_text_atomic, read_text, write_json_atomic, read_json
from pyu import http_get, http_download, temp_dir

with temp_dir() as d:
    p = Path(d) / "config.json"
    write_json_atomic(p, {"ok": True})
    assert read_json(p)["ok"] is True

data = http_get("https://example.com", timeout=2.0)
with temp_dir() as d:
    out = http_download("https://example.com/x.bin", Path(d) / "x.bin")
    assert out.exists()

# Concurrency: retry, timeouts, and limited gather
from pyu import RetryPolicy, retry, retry_call, async_timeout, gather_limited
import asyncio

calls = {"n": 0}

@retry(RetryPolicy(max_attempts=3, backoff=0.1, jitter=0.0, retry_on=(ValueError,)))
def sometimes_fails() -> str:
    calls["n"] += 1
    if calls["n"] < 2:
        raise ValueError("boom")
    return "ok"

assert sometimes_fails() == "ok"

async def demo_async():
    async with async_timeout(0.05):
        await asyncio.sleep(0.01)

    async def work(i: int) -> int:
        await asyncio.sleep(0.01)
        return i

    results = await gather_limited((work(i) for i in range(3)), limit=2)
    assert results == [0, 1, 2]

asyncio.run(demo_async())
```

—

# 5 章｜版本與路線圖

- 版本：1.0.0（pyproject.toml、pyu/__init__.py 同步）。
- v1（MVP）：Logging、Progress（sync）、FS 完整可用；Signals 與其餘 System Facilities 規劃中。
- v1.1：可選 extras（aiohttp/aiofiles）、structured logging（JSON）預設 preset、更多 CLI demo 與應用範例。

—

附註
- AI-REQUIREMENT.md 提供 AI 協作者的共識規範。
- scripts/run_checks.py 可執行 format/lint/test，或直接 pytest -q 即可。
