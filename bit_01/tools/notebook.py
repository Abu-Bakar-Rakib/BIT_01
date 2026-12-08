"""Generates a Q1-journal-style, leakage-aware research notebook skeleton (.ipynb)."""
import re
import nbformat as nbf
from .. import config

TASKS = {
    "image_classification": dict(
        imports="import torch, torch.nn as nn, timm\nfrom torchvision import transforms",
        baselines="['resnet50', 'efficientnet_b0', 'convnext_tiny', 'vit_small_patch16_224', 'swin_tiny_patch4_window7_224']",
        explain="# Grad-CAM / Grad-CAM++ on correct + misclassified samples\n# from pytorch_grad_cam import GradCAM",
    ),
    "text_classification": dict(
        imports="import torch\nfrom transformers import AutoTokenizer, AutoModelForSequenceClassification",
        baselines="['tfidf+logreg', 'tfidf+svm', 'bert-base-multilingual-cased', 'xlm-roberta-base', 'csebuetnlp/banglabert']",
        explain="# SHAP / Integrated Gradients token attributions\n# import shap",
    ),
    "tabular": dict(
        imports="import xgboost as xgb, lightgbm as lgb\nfrom sklearn.ensemble import RandomForestClassifier",
        baselines="['logreg', 'random_forest', 'xgboost', 'lightgbm', 'catboost', 'tabnet']",
        explain="# SHAP summary + dependence plots\n# import shap",
    ),
    "segmentation": dict(
        imports="import torch\nimport segmentation_models_pytorch as smp",
        baselines="['unet', 'unet++', 'deeplabv3+', 'transunet', 'swin-unet']",
        explain="# Overlay predicted masks + uncertainty maps (MC-dropout)",
    ),
    "time_series": dict(
        imports="import torch\nfrom statsmodels.tsa.arima.model import ARIMA",
        baselines="['naive', 'arima', 'prophet', 'lstm', 'temporal_fusion_transformer', 'patchtst']",
        explain="# Attention maps / feature importance over time",
    ),
}


def _md(s): return nbf.v4.new_markdown_cell(s)
def _code(s): return nbf.v4.new_code_cell(s)


def create_research_notebook(title: str, task_type: str = "image_classification", dataset: str = "",
                             proposed_model: str = "", group_column: str = "patient_id") -> dict:
    t = TASKS.get(task_type, TASKS["image_classification"])
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")[:60] or "research"
    nb = nbf.v4.new_notebook()
    nb.cells = [
        _md(f"# {title}\n**Task:** {task_type} · **Dataset:** {dataset or 'TBD'} · **Proposed:** {proposed_model or 'TBD'}\n\n"
            "Structure: Setup → Config → Data/EDA → **Leakage-aware split** → Preprocessing (fit on train only) → "
            "Baselines → Proposed model → Training → Evaluation with 95% CI → Statistical tests → Ablation → "
            "Explainability → Export tables/figures for the paper."),
        _md("## 0. Reproducibility"),
        _code("import os, random, json, platform, numpy as np, pandas as pd, matplotlib.pyplot as plt\n"
              f"{t['imports']}\n\nSEED = 42\nrandom.seed(SEED); np.random.seed(SEED)\n"
              "try:\n    import torch; torch.manual_seed(SEED); torch.cuda.manual_seed_all(SEED)\n"
              "    torch.backends.cudnn.deterministic = True; torch.backends.cudnn.benchmark = False\n"
              "except ImportError: pass\n"
              "print(platform.platform(), platform.python_version())\n!pip freeze > requirements_snapshot.txt"),
        _md("## 1. Config (one place for every hyper-parameter — report these in the paper)"),
        _code("from dataclasses import dataclass, asdict\n\n@dataclass\nclass CFG:\n"
              f"    data_dir: str = '{dataset or '/kaggle/input/DATASET'}'\n    img_size: int = 224\n"
              "    batch_size: int = 32\n    epochs: int = 50\n    lr: float = 3e-4\n    weight_decay: float = 1e-4\n"
              "    n_folds: int = 5\n    patience: int = 8\n"
              f"    group_col: str = '{group_column}'   # patient/subject/author id -> prevents leakage\n"
              "cfg = CFG(); os.makedirs('outputs', exist_ok=True)\njson.dump(asdict(cfg), open('outputs/config.json','w'), indent=2)"),
        _md("## 2. Data loading & EDA\nClass balance, per-group sample counts, duplicates/near-duplicates (perceptual hash for images, MinHash for text)."),
        _code("df = pd.DataFrame()  # TODO: build index -> columns: path/text, label, group\n"
              "# df['label'].value_counts().plot.bar(); df.groupby(cfg.group_col).size().describe()\n"
              "# Near-duplicate check (images): import imagehash; from PIL import Image"),
        _md("## 3. Leakage-aware split ⚠️\nSplit by **group** (patient/subject) — never by image/row. Keep a locked hold-out test set. "
            "Deduplicate across splits *before* training."),
        _code("from sklearn.model_selection import StratifiedGroupKFold, GroupShuffleSplit\n"
              "gss = GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=SEED)\n"
              "# trval_idx, test_idx = next(gss.split(df, df.label, df[cfg.group_col]))\n"
              "# assert set(df.iloc[trval_idx][cfg.group_col]).isdisjoint(df.iloc[test_idx][cfg.group_col])\n"
              "sgkf = StratifiedGroupKFold(n_splits=cfg.n_folds, shuffle=True, random_state=SEED)"),
        _md("## 4. Preprocessing & augmentation (statistics fitted on TRAIN fold only)"),
        _code("# normaliser/scaler/tokeniser vocab fitted inside each fold\n# train_tf = ...; eval_tf = ..."),
        _md("## 5. Baselines (same splits, same budget)"),
        _code(f"BASELINES = {t['baselines']}\nresults = []  # rows: model, fold, metric..."),
        _md(f"## 6. Proposed model — {proposed_model or 'TODO'}\nDescribe each novel component; every one must get an ablation row."),
        _code("# class ProposedModel(nn.Module):\n#     def __init__(self): ...\n#     def forward(self, x): ..."),
        _md("## 7. Training loop (early stopping on val, log curves)"),
        _code("def train_one_fold(model, train_dl, val_dl, cfg):\n    best, wait = -1, 0\n"
              "    for ep in range(cfg.epochs):\n        ...  # train, validate, save best by val macro-F1\n"
              "        # if wait >= cfg.patience: break\n    return best"),
        _md("## 8. Evaluation — mean ± std over folds + 95% bootstrap CI on hold-out test"),
        _code("from sklearn.metrics import accuracy_score, f1_score, roc_auc_score, cohen_kappa_score, matthews_corrcoef, classification_report, confusion_matrix\n\n"
              "def bootstrap_ci(y, p, fn, n=1000):\n    rng = np.random.default_rng(SEED); s = []\n"
              "    for _ in range(n):\n        i = rng.integers(0, len(y), len(y)); s.append(fn(y[i], p[i]))\n"
              "    return np.mean(s), np.percentile(s, [2.5, 97.5])"),
        _md("## 9. Statistical significance\nMcNemar (paired predictions on test), Wilcoxon signed-rank (per-fold scores), Friedman + Nemenyi for >2 models."),
        _code("from statsmodels.stats.contingency_tables import mcnemar\nfrom scipy.stats import wilcoxon, friedmanchisquare"),
        _md("## 10. Ablation study\nRemove one component at a time; also vary key hyper-parameters."),
        _code("ABLATIONS = ['full', '-component_A', '-component_B', '-pretraining', '-augmentation']"),
        _md("## 11. Explainability & error analysis"),
        _code(t["explain"]),
        _md("## 12. Efficiency + export for the paper\nParams, FLOPs, inference ms/sample; export LaTeX tables and 300-dpi figures."),
        _code("# pd.DataFrame(results).groupby('model').agg(['mean','std']).to_latex('outputs/table_main.tex', float_format='%.4f')\n"
              "# plt.savefig('outputs/fig.png', dpi=300, bbox_inches='tight')"),
    ]
    path = config.NOTEBOOK_DIR / f"{slug}.ipynb"
    nbf.write(nb, path)
    url = f"/files/notebooks/{path.name}"
    return {"created": path.name, "download_url": url, "sections": 13, "task_type": task_type,
            "_ui": [{"kind": "file", "payload": {"name": path.name, "url": url, "label": "Research notebook ready"}}]}
