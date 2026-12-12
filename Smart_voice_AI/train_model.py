"""Train and compare TF-IDF + SVM vs TF-IDF + Random Forest; save the best model."""
import joblib
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

from config import DATASET_PATH, MODEL_PATH
from src.make_dataset import build
from src.preprocessing import clean_text


def main() -> None:
    if not DATASET_PATH.exists():
        build(DATASET_PATH)
    df = pd.read_csv(DATASET_PATH)
    X, y = df["text"].map(clean_text), df["category"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    candidates = {
        "TF-IDF + SVM": make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                                      CalibratedClassifierCV(LinearSVC(), cv=3)),
        "TF-IDF + Random Forest": make_pipeline(TfidfVectorizer(ngram_range=(1, 2)),
                                                RandomForestClassifier(n_estimators=200, random_state=42)),
    }
    best_name, best_score, best_model = None, -1, None
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        score = f1_score(y_test, pred, average="weighted")
        print(f"\n{name} | weighted F1 = {score:.3f}\n{classification_report(y_test, pred)}")
        if score > best_score:
            best_name, best_score, best_model = name, score, model

    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)
    print(f"Saved best model: {best_name}")


if __name__ == "__main__":
    main()
