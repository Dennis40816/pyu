# AI Coding Guidelines

這份文件是給 AI/自動化協作者的操作與風格規範，請遵循以下要求，確保程式品質與一致性。

## 風格與匯入

- 註解與 docstring：在 code 區塊中一律使用英文註解；為每個對外 function/class/module 提供清楚說明。
- 匯入方式：僅允許絕對匯入；禁止相對匯入（..）。
  - 推薦：`from pyu import ...`（頂層 re-export）。
  - 需要更細分領域時：`from pyu.api.<area>_api import ...`（只 re-export，無業務邏輯）。
- 命名：函式/變數 snake_case；Class 用 CamelCase（PEP 8）。
- 型別：全專案採 Python 3.12+ 型別標註；public API 必須有合理的 type hints。
- 格式：使用 black；避免過度巢狀與長行；以簡潔為優先。
- Commit：遵循 Conventional Commits；每個 commit 僅一個目標，內文明確描述動機與要點。

## 工具與版本

- Python 版本：3.12 以上。
- 套件與環境：統一使用 uv；安裝：`uv venv && uv pip install --editable . && uv sync`。
- 依賴：progress 模組正式依賴 `tqdm`；開發工具以 extras `dev` 安裝（pytest、black、ruff）。
- 版本管理：遵守 SemVer；`pyproject.toml` 與 `pyu/__init__.py:__version__` 同步。

## 架構與分層

- core：最低層能力（fs/sysenv/io/concurrency/logging/progress/signals）。不得依賴 application/services/infra。
- api：唯一對外穩定入口；只 re-export core 的 symbols，禁止業務邏輯。
- application/services/infra：可依賴 core 與 api；不得反向依賴。
- __init__：`pyu/__init__.py` 只做薄 re-export 與預設 logger 啟動。

## 程式設計規範（核心要點）

- Logging：預設格式 `[%(levelname)s] (%(funcName)s): %(message)s`；以單例 LoggerManager 管理 handlers；避免重複綁定；stacklevel 指向呼叫端。
- Progress：使用 `tqdm.auto` 提供漂亮預設（dynamic_ncols、smoothing、mininterval、leave=False、bar_format）；API：`progress/track/progress_wrap`。
- Signals：`SignalContext/AsyncSignalContext` 可巢狀且會還原；async 版本在不支援 add_signal_handler 時 fallback。
- FS：Path-only；atomic 寫入（同目錄 tmp → replace）；`clear_dir/temp_dir/temp_file`；`find_files` 等工具。
- SysEnv：`working_directory/temporary_env/sys_path_append` 以 context 管控副作用並可還原。
- IO：`read/write_text_atomic`、`read/write_json_atomic`；HTTP `http_get/http_download`；async 以 `asyncio.to_thread` 等價提供。
- Concurrency：`RetryPolicy/@retry/retry_call`（每次呼叫獨立）、`timeout/async_timeout/run_with_timeout`、`gather_limited`、`shielded`。
- Timeout 與 Retry：分離關注點；每次嘗試內自行 with 釋放資源；I/O 預設允許 timeout。

## 測試與品質

- 執行：在 repo 根執行 `pytest -q`；tests/conftest.py 已處理 import 路徑。
- 範圍：每個模組新增時必須附上完整單元測試；HTTP 測試以 urllib mocking；async 測試可用 `asyncio.run` 包裹避免外部插件依賴。
- 覆蓋：至少覆蓋主要 happy path 與關鍵邊界（錯誤/還原/巢狀/超時/重試）。
- 工具：建議 `uv sync --extra dev` 安裝 pytest/ruff/black；`python scripts/run_checks.py` 可一鍵 format/lint/test。

## Release Checklist（發佈前必讀）

1. 確認 tests 綠燈：`pytest -q` 全部通過（含單元與整合）。
2. 版本一致：`pyproject.toml` 與 `src/pyu/__init__.py:__version__` 均為 1.0.0。
3. 完成 CHANGELOG：將 Unreleased 條目整理到 `[1.0.0] - YYYY-MM-DD` 段落；必要時同步 README。
4. 執行檢查：`uv run python scripts/run_checks.py` 全數通過。
5. 建立 release commit：`chore: release 1.0.0`（僅包含版本與文檔更新）。
6. 建立標籤：`git tag v1.0.0`；或 `python scripts/release_check.py --tag v1.0.0 --require-highest` 進行核對。
7. 推送標籤與分支：CI 將自動更新 `latest` 與對應工作流（若有）。

以上規範旨在確保 AI/自動化修改不破壞分層與品質，並讓首次接觸者能直接覆現。若遇到需要調整的例外，請以最小變更原則、保持 commit 細粒度並更新 CHANGELOG。

## Git 分支與標籤命名規則

- 分支（釋出線）
  - 使用 `release/<major>.<minor>.x` 作為穩定維護分支，例如：`release/1.0.x`、`release/1.1.x`。
  - `main` 為主幹；功能開發可使用 `feat/...`、`fix/...` 等慣例分支名。
- 標籤（正式版本）
  - 使用 `v<semver>` 形式，例如：`v1.0.0`、`v1.1.0`。
  - 請避免分支名與標籤名相同（例如同時存在 `v1.0.0` 分支與 `v1.0.0` 標籤），以免 `git push origin v1.0.0` 產生歧義。
  - 推送標籤時建議使用不歧義語法：`git push origin refs/tags/v1.1.0`。
- 初始化專案（repo_init）
  - 由模板初始化時，應清除模板遺留的所有 `v*` 標籤，避免干擾後續 release 工作流；請在初始化腳本中處理（含同步刪除新 origin 上的標籤）。
