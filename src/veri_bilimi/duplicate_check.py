from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from veri_bilimi.evaluate import evaluate_model
from veri_bilimi.preprocessing import create_preprocessor, prepare_data, split_data

PROJECT_DIR = Path(__file__).resolve().parents[2]


def run(X, y, label):
    X_train, X_test, y_train, y_test = split_data(X, y)

    model = Pipeline(
        steps=[
            ("preprocessor", create_preprocessor()),
            (
                "model",
                RandomForestClassifier(
                    n_estimators=100,
                    max_depth=18,
                    min_samples_leaf=2,
                    random_state=42,
                    n_jobs=2,
                ),
            ),
        ]
    )
    model.fit(X_train, y_train)

    metrics = evaluate_model(model, X_test, y_test, label)
    metrics["rows"] = len(X)
    return metrics


def main():
    X, y = prepare_data()

    data = X.copy()
    data["is_canceled"] = y
    keep = ~data.duplicated()

    results = [
        run(X, y, "Tekrarlar dahil"),
        run(X[keep], y[keep], "Tekrarlar silinmis"),
    ]

    df = pd.DataFrame(results)
    print(df.to_string(index=False))

    output = PROJECT_DIR / "reports" / "duplicate_check.csv"
    df.to_csv(output, index=False)
    print("Kaydedildi:", output)


if __name__ == "__main__":
    main()
