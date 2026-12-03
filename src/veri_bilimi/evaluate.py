from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_model(model, X, y, model_name):
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]

    return {
        "model": model_name,
        "accuracy": float(accuracy_score(y, predictions)),
        "precision": float(precision_score(y, predictions, zero_division=0)),
        "recall": float(recall_score(y, predictions, zero_division=0)),
        "f1_score": float(f1_score(y, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(y, probabilities)),
    }


def save_confusion_matrix(model, X, y, model_name):
    output_dir = Path("reports/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    predictions = model.predict(X)
    matrix = confusion_matrix(y, predictions, labels=[0, 1])

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=["Not Canceled", "Canceled"],
    )

    display.plot(cmap="Blues")

    plt.title(f"{model_name} - Confusion Matrix")
    plt.tight_layout()

    filename = model_name.lower().replace(" ", "_")

    plt.savefig(
        output_dir / f"confusion_matrix_{filename}.png",
        dpi=150,
    )

    plt.close()


def save_comparison_chart(results):
    output_dir = Path("reports/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(results).set_index("model")

    df[
        [
            "accuracy",
            "precision",
            "recall",
            "f1_score",
            "roc_auc",
        ]
    ].plot(kind="bar", figsize=(12, 6))

    plt.title("Model Validation Performance Comparison")
    plt.ylabel("Score")
    plt.xlabel("Model")
    plt.ylim(0, 1.05)
    plt.xticks(rotation=0)
    plt.legend(loc="lower right")
    plt.tight_layout()

    plt.savefig(
        output_dir / "model_comparison.png",
        dpi=150,
    )

    plt.close()
