# Awatcher

轻量级量化查询终端，支持 A 股、港股、ETF、指数的技术分析。

## 支持资产

| 类型 | 代码示例 | 数据源 |
|------|----------|--------|
| A 股股票 | 000725、600519 | 腾讯 |
| ETF | 510300、159915 | 新浪 |
| 指数 | 000001、000300 | 腾讯 |
| 港股 | 00700、09988 | 新浪 |

## 功能

- K 线 + 成交量
- MA5/10/20/60/120 均线（可开关）
- MACD（DIF/DEA/柱状图，独立副图，可开关）
- RSI、布林带
- 波动率、最大回撤、ATR
- 估值（PE/PB/百分位）
- AI 趋势研判

## 快速开始

### 后端

```bash
pip install -r requirements.txt
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:3000

## 技术栈

- 后端：FastAPI + AKShare + pandas
- 前端：Next.js + lightweight-charts + Tailwind CSS
