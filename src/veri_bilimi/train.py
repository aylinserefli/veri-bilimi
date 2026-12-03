import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from veri_bilimi.evaluate import (
    evaluate_model,
    save_comparison_chart,
    save_confusion_matrix,
)
from veri_bilimi.preprocessing import (
    FEATURES,
    create_preprocessor,
    prepare_data,
    split_data,
)


def train_models():
    print("Veriler hazirlaniyor.", flush=True)

    X, y = prepare_data()

    X_train, X_test, y_train, y_test = split_data(X, y)

    X_fit, X_val, y_fit, y_val = train_test_split(
        X_train,
        y_train,
        test_size=0.20,
        random_state=42,
        stratify=y_train,
    )

    models_dir = Path("models")
    reports_dir = Path("reports")

    models_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    models = {
        "Dummy Classifier": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=42,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=18,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=2,
        ),
    }

    results = []
    trained_models = {}

    for model_name, model in models.items():
        print(f"\n{model_name} egitiliyor.", flush=True)

        pipeline = Pipeline(
            steps=[
                ("preprocessor", create_preprocessor()),
                ("model", model),
            ]
        )

        pipeline.fit(X_fit, y_fit)

        print(f"{model_name} egitimi tamamlandi.")

        metrics = evaluate_model(
            pipeline,
            X_val,
            y_val,
            model_name,
        )

        results.append(metrics)
        trained_models[model_name] = pipeline

        save_confusion_matrix(
            pipeline,
            X_val,
            y_val,
            f"{model_name} Validation",
        )

        for metric, value in metrics.items():
            if metric != "model":
                print(f"{metric}: {value:.4f}")

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by="f1_score",
        ascending=False,
    )

    results_df.to_csv(
        reports_dir / "model_comparison.csv",
        index=False,
    )

    save_comparison_chart(results)

    candidates = [result for result in results if result["model"] != "Dummy Classifier"]

    best_result = max(
        candidates,
        key=lambda result: result["f1_score"],
    )

    best_model_name = best_result["model"]
    best_model = trained_models[best_model_name]

    print(f"\nSecilen model: {best_model_name}")
    print("Secilen model tum egitim verisiyle egitiliyor.")

    best_model.fit(X_train, y_train)

    test_metrics = evaluate_model(
        best_model,
        X_test,
        y_test,
        best_model_name,
    )

    save_confusion_matrix(
        best_model,
        X_test,
        y_test,
        f"{best_model_name} Test",
    )

    joblib.dump(
        best_model,
        models_dir / "best_model.joblib",
    )

    metadata = {
        "best_model": best_model_name,
        "features": FEATURES,
        "total_records": len(X),
        "training_records": len(X_train),
        "validation_records": len(X_val),
        "test_records": len(X_test),
        "validation_results": results,
        "test_metrics": test_metrics,
    }

    with open(
        models_dir / "model_metadata.json",
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(metadata, file, indent=4)

    pd.DataFrame([test_metrics]).to_csv(
        reports_dir / "test_metrics.csv",
        index=False,
    )

    print("\nMODEL KARSILASTIRMASI")
    print(results_df.to_string(index=False))

    print("\nEN IYI MODEL:", best_model_name)

    print("\nFINAL TEST SONUCLARI")

    for metric, value in test_metrics.items():
        if metric != "model":
            print(f"{metric}: {value:.4f}")

    print("\nModel kaydedildi: models/best_model.joblib")
    print("Model egitimi basariyla tamamlandi.")


if __name__ == "__main__":
    train_models()
