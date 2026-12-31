# 基于 MIT-BIH 数据库的心律失常（正常 vs 室早）分类

**课程：** 生物医学信号处理，2026 秋季学期 · 华侨大学
**学号：** 2315101005　**姓名：** 龚文锐
**数据集：** MIT-BIH Arrhythmia Database（PhysioNet）

## 研究问题

从单导联 ECG 心拍中检测室性早搏（PVC，室早），并将其与正常窦性心拍区分开。
本仓库实现了完整的生物医学信号处理链路：数据读取与理解 → 预处理 → 特征提取 → 分类 → 性能评估。

## 数据集说明

- **来源：** MIT-BIH 心律失常数据库，https://physionet.org/content/mitdb/1.0.0/
- 采样率 **360 Hz**，每条记录含双导联，本研究使用 MLII 导联。
- 共使用 43 条记录，合计 **92,923** 个标注心拍：
  - 正常（Normal）：85,771 个
  - 室早（PVC）：7,152 个
- 任务存在明显类别不平衡（约 12:1），因此除准确率外，还报告精确率、召回率与 F1 值。

## 处理流程

1. **数据读取**：读取本地 WFDB 记录与专家心拍标注（N、L、R、j、e 归为正常，对应 AAMI 的 N 类；V、E 归为室早，对应 AAMI 的 V 类；其余符号丢弃）。
2. **R 峰检测**：Pan-Tompkins 风格检测器（带通 5–15 Hz → 求导 → 平方 → 滑动积分 → 自适应阈值），并与专家标注对比评估。
3. **预处理**：0.5–40 Hz 零相位 Butterworth 带通滤波，去除基线漂移与肌电/肌肉噪声。
4. **心拍分割**：以每个 R 峰为中心，取前 0.25 s、后 0.45 s 窗口（360 Hz 下共 252 个样本）。
5. **特征提取**，每个心拍包含：
   - 时域：均值、标准差、方差、中位数、极值、峰峰值、RMS、能量、偏度、峭度、差分正值比例、峰值位置等；
   - 频域：0–5 / 5–10 / 10–15 / 15–20 / 20–40 Hz 各频段能量、主频、频谱总能量、低频占比；
   - 小波：db4 三层分解能量及能量比；
   - RR 间期（相邻心拍间隔）。
6. **分类**：RBF 核支持向量机（SVM）与随机森林，均采用类别权重平衡；按记录独立划分训练集与测试集。

## 环境与安装

- Python 3.12（64 位）
- 安装依赖：

```bash
pip install -r requirements.txt
```

## 运行方式

1. 数据已存放在 `data/` 目录；如需从头重新下载：

```bash
python -c "import wfdb; wfdb.dl_database('mitdb', dl_dir='data')"
```

2. 运行完整流程：

```bash
python main.py
```

3. 输出内容：
   - 结果图：`results/figures/`
   - 指标汇总：`results/metrics_summary.json`
   - 各模型分类报告：`results/metrics_report.txt`

## 目录结构

```
mitbih_arrhythmia/
├── data/                     # 本地 MIT-BIH 记录（.hea/.dat/.atr）
├── src/
│   ├── config.py             # 全部可调参数与路径
│   ├── data_loader.py        # 记录读取、标注映射、心拍分割
│   ├── preprocessing.py      # 带通滤波、Pan-Tompkins 检测与评估
│   ├── features.py           # 时域 / 频域 / 小波特征
│   ├── train_eval.py         # 记录级独立划分、模型与指标
│   └── visualization.py       # 全部结果图
├── results/
│   ├── figures/              # 输出图片
│   ├── metrics_summary.json  # 汇总指标
│   └── metrics_report.txt    # 分类报告
├── main.py                   # 程序入口
├── requirements.txt
└── README.md
```

## 主要结果

### R 峰检测（7 条记录汇总，共 18,156 个专家标注心拍）

| 灵敏度 | 阳性预测值 | F1 | TP | FP | FN |
|--------|-----------|-----|------|----|----|
| 98.24% | 99.74% | 0.9898 | 17,837 | 47 | 319 |

### 心拍分类（留出记录，测试集 n = 20,456，以室早为正类）

| 模型 | 准确率 | 精确率 | 召回率 | F1 |
|------|--------|--------|--------|-----|
| 支持向量机（RBF） | 93.86% | 72.11% | 94.88% | 0.8194 |
| 随机森林 | 96.07% | 84.07% | 90.42% | 0.8713 |

随机森林综合表现最佳，室早 F1 为 0.8713。

## 可复现说明

- 随机种子在 `src/config.py` 中固定（`RANDOM_STATE = 42`）。
- 划分按记录独立进行：训练集与测试集来自不同记录，同一记录的心拍不会同时出现在两侧。
- 类别不平衡通过 `class_weight="balanced"` 处理，未对测试集做重采样。
- 重新运行 `main.py` 即可复现全部图表与指标。

## 提交文件

- 报告 PDF：`BMSP_Project_2315101005_龚文锐.pdf`
- 代码 / 说明文档 PDF：`BMSP_Project_2315101005_龚文锐_Code.pdf`
- 代码仓库（GitHub）：https://github.com/zhuangrongkai/mitbih-arrhythmia
