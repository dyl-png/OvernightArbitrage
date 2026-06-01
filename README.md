# OvernightArbitrage

> A股尾盘隔夜套利策略 — 基于信号评分系统的量化回测框架

## 策略概述

本策略在A股交易日收盘前30分钟买入满足多维度条件的候选股，次日开盘卖出，赚取隔夜价差收益。核心思想：

- **T日尾盘买入**：筛选当日涨幅适中、量能放大、形态强势的中小盘股
- **T+1日开盘卖出**：利用A股T+1制度下尾盘至次日开盘的动量延续效应

## 功能特性

### v6 信号评分系统（100分）

| 维度 | 满分 | 逻辑 |
|------|------|------|
| 动量得分 | 30 | 涨幅处于3.5-4.5%最佳区间 |
| 量能得分 | 30 | 换手率7-10% + 量比1.5-3x |
| 形态得分 | 20 | 收盘价/最高价比值 |
| 涨停密度 | 20 | 近20日涨停次数 |

### 8步选股法

1. **涨幅过滤**：3%-5%（避免追涨停也避免弱势股）
2. **一字板排除**：排除开盘即涨停的股票
3. **涨停历史**：近20日至少1-2次涨停（自适应降级）
4. **MA5上方**：价格站上5日均线
5. **换手率**：5%-12%（活跃但非异常）
6. **量比过滤**：≥1.0，数据缺失时自动跳过
7. **日内新高**：收盘价接近当日最高价（容差5%）
8. **综合评分**：四维打分后按总分排名取Top N

### 自适应机制

- **涨停过滤自适应**：严格≥2次涨停，淘汰率>80%时自动降为≥1次
- **量比数据容错**：westock-data 部分股票 volume=0 时跳过过滤
- **市场热度感知**：连续冷市（市场热度<15%）暂停买入
- **半Kelly仓位**：积累20笔交易后根据胜率/盈亏比动态调整仓位

### 分档卖出

| 开盘涨跌幅 | 操作 |
|------------|------|
| ≤ -2.5% | 直接止损 |
| ≥ +3.0% | 立即锁利 |
| 其他 | 开盘价卖出 |

## 技术架构

```
overnight_arbitrage.py
├── Config          # 全局参数配置（资金/选股/卖出/仓位）
├── DataFetcher     # WeStock CLI数据获取（含磁盘缓存）
├── StockSelector   # 8步选股 + 信号评分引擎
├── BacktestEngine  # 回测引擎（交易模拟/统计）
└── main()          # 命令行入口（支持演示/全量/自定义天数）
```

## 环境要求

| 组件 | 版本 |
|------|------|
| Python | 3.8+ |
| Node.js | 18+ |
| westock-data CLI | 已内置脚本调用 |

### 安装

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/OvernightArbitrage.git
cd OvernightArbitrage

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

# 安装Python依赖
pip install -r requirements.txt
```

### 配置 westock-data

脚本通过 westock-data CLI 获取A股行情数据。需在脚本中配置路径：

```python
# overnight_arbitrage.py 顶部
NODE_EXE = r'C:\path\to\node.exe'
CLI_PATH = r'C:\path\to\westock-data\scripts\index.js'
```

## 使用方法

```bash
# 演示模式（前20天，快速验证）
python overnight_arbitrage.py

# 自定义天数回测
python overnight_arbitrage.py --days 60 --stocks 300

# 全量回测（近3年，约664个交易日）
python overnight_arbitrage.py --full --stocks 400

# 将输出保存到文件
python overnight_arbitrage.py --days 60 --stocks 300 > backtest.log 2>&1
```

### 命令行参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--full` | False | 全量近3年回测 |
| `--days N` | 20 | 回测前N个交易日 |
| `--stocks N` | 500 | 候选股票池大小 |

## 关键参数

在 `Config` 类中可自定义：

```python
# 资金配置
INITIAL_CAPITAL = 100000        # 初始本金 (CNY)
MAX_POSITION_PER_STOCK = 0.30   # 单只最大仓位
MAX_TOTAL_POSITION = 0.90       # 总仓位上限

# 成本模型（万1佣金 + 千0.5印花税 + 0.1%滑点）
COST_MODEL = {
    'commission': 0.0001,
    'stamp_tax': 0.0005,
    'slippage': 0.001,
}
```

## 回测结果示例

### 短期验证（20天）

| 指标 | v5（旧版） | v6.1（优化版） |
|------|-----------|---------------|
| 总收益率 | -4.40% | **+1.82%** |
| 胜率 | 28.6% | **44.4%** |
| 盈亏比 | 1.39:1 | **3.58:1** |
| 最大回撤 | -5.61% | **-0.99%** |

### 数据源说明

- **行情数据**：通过 [westock-data](https://github.com/Tencent) CLI 获取，覆盖沪深/科创/北交所
- **候选股池**：603/605/002/000/003 系列中小市值活跃股
- **有效数据区间**：2023-09-05 起（westock K线最多回溯约500交易日）

## 输出文件

| 文件 | 说明 |
|------|------|
| `backtest_trades_v6.csv` | 完整交易记录（买卖价格、收益、评分） |
| `backtest_daily_v6.csv` | 每日资金状况（总资产、持仓、累计收益） |

## 项目结构

```
OvernightArbitrage/
├── overnight_arbitrage.py       # 主回测脚本
├── run_quick_test.py            # 快速验证脚本
├── run_backtest.bat              # Windows 一键运行
├── requirements.txt              # Python 依赖
├── .gitignore                   # Git 忽略规则
├── LICENSE                       # MIT 许可证
└── README.md                     # 本文件
```

## 免责声明

本策略仅供学习研究使用，不构成任何投资建议。股市有风险，入市需谨慎。回测结果基于历史数据，不代表未来表现。

## License

[MIT](LICENSE)

## Author

**Dylan**
