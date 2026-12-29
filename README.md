# ChargeNest 充电预约台 · 初始工作区

当前目录是 ChargeNest v1：FastAPI + SQLAlchemy + SQLite 后端，React 18 + TypeScript + Vite 前端。它已经支持会员与充电桩列表、创建预约、查看预约、取消预约和调整充电桩费率。

待完成的 B5 需求变更写在同目录的 `TASK.md`，请先完整阅读。

## 运行后端

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

首次启动会创建 `backend/data/chargenest.db` 并写入 6 位会员和 6 个充电桩。可用环境变量：

- `CHARGENEST_DB_PATH`：SQLite 文件路径。
- `CHARGENEST_NOW`：带时区的 ISO-8601 时间，用于固定服务端时钟；不设置时使用当前 UTC 时间。

## 运行前端

```powershell
cd frontend
npm ci
npm run dev
```

开发服务默认监听 `http://127.0.0.1:5173`，并把 `/api` 代理到 `http://127.0.0.1:8000`。目标地址可用 `CHARGENEST_API_TARGET` 覆盖。

## 现有测试

```powershell
.venv\Scripts\python.exe -m pytest backend\tests
cd frontend
npm test
```

现有测试只覆盖 v1 的既有契约；B5 的新增规则与新交互需要自行补测。提交时请保留现有接口的兼容字段与页面主流程。
