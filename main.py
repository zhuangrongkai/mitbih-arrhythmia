# -*- coding: utf-8 -*-
"""
主流程：MIT-BIH 心律失常（正常 vs 室早）分类。
运行方式：py -3.12 main.py
输出：results/figures 下的图，results/metrics_summary.json 中的指标汇总。
"""
import json
import numpy as np

from src import config
from src.data_loader import load_all_beats, load_record, extract_beats, beat_samples
from src.preprocessing import pan_tompkins, evaluate_detection
from src import visualization as viz
from src.train_eval import build_dataset, train_models


def main():
    # 1. 加载全部心拍
    beats, used_records = load_all_beats(config.RECORD_LIST)
    print(f"[1] 已从 {len(used_records)} 条记录加载 {len(beats)} 个心拍")

    # 2. 信号级可视化（选取室早较多的记录作示意）
    demo = "200"
    record, ann = load_record(demo)
    demo_beats = extract_beats(record, ann, demo)
    viz.plot_raw_beats(record, ann, demo_beats)
    viz.plot_filter_comparison(record)
    viz.plot_detection(record)
    viz.plot_beat_examples(beats)
    viz.plot_class_distribution(beats)

    # 2b. R 波检测与专家标注对比（在多条记录上汇总）
    det_records = ["100", "105", "115", "200", "213", "221", "233"]
    agg = {"tp": 0, "fp": 0, "fn": 0, "n_annotated": 0, "n_detected": 0}
    for name in det_records:
        rec, a = load_record(name)
        lead = rec.p_signal[:, config.LEAD_IDX]
        peaks = pan_tompkins(lead)
        ev = evaluate_detection(peaks, beat_samples(a))
        for k in agg:
            agg[k] += ev[k]
    det_summary = {
        "sensitivity": round(agg["tp"] / (agg["tp"] + agg["fn"]), 4),
        "ppv": round(agg["tp"] / (agg["tp"] + agg["fp"]), 4),
        "tp": agg["tp"], "fp": agg["fp"], "fn": agg["fn"],
        "n_annotated": agg["n_annotated"], "n_detected": agg["n_detected"],
    }
    det_summary["f1"] = round(
        2 * det_summary["ppv"] * det_summary["sensitivity"] /
        (det_summary["ppv"] + det_summary["sensitivity"]), 4)
    print("[2] 信号级图已生成；检测结果：", det_summary)

    # 3. 构建特征并训练 / 评估模型
    X, y, records = build_dataset(beats)
    results, train_mask, test_mask = train_models(X, y, records)
    print(f"[3] 划分：训练集={train_mask.sum()}  测试集={test_mask.sum()}")

    # 4. 评估结果图
    viz.plot_confusion_matrices(results)
    viz.plot_metric_comparison(results)

    # 5. 保存指标汇总，供报告引用
    summary = {
        "n_records": len(used_records),
        "n_beats": len(beats),
        "class_counts": {config.LABEL_NAMES[k]: int((y == k).sum()) for k in config.LABEL_NAMES},
        "n_train": int(train_mask.sum()),
        "n_test": int(test_mask.sum()),
        "detection": det_summary,
        "models": {},
    }
    lines = []
    for name, res in results.items():
        m = res["metrics"]
        summary["models"][name] = {
            "accuracy": round(m["accuracy"], 4),
            "precision": round(m["precision"], 4),
            "recall": round(m["recall"], 4),
            "f1": round(m["f1"], 4),
            "confusion_matrix": m["cm"].tolist(),
        }
        lines.append(f"===== {name} =====\n")
        lines.append(res["report"])
        lines.append("\n")

    with open(f"{config.RESULTS_DIR}/metrics_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    with open(f"{config.RESULTS_DIR}/metrics_report.txt", "w", encoding="utf-8") as f:
        f.writelines(lines)

    print("\n".join(lines))
    print("[4] 指标已保存至 results/metrics_summary.json")


if __name__ == "__main__":
    main()
