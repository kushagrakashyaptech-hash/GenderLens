from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import numpy as np
import logging

logger = logging.getLogger(__name__)

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.svm import LinearSVC
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.pipeline import Pipeline
    from sklearn.model_selection import StratifiedKFold
    from sklearn.preprocessing import LabelEncoder
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logger.warning("scikit-learn not available")


@dataclass
class BaselineConfig:
    max_features: int = 50000
    ngram_range: Tuple[int, int] = (1, 2)
    min_df: int = 2
    max_df: float = 0.95
    sublinear_tf: bool = True
    lr_C: float = 1.0
    lr_max_iter: int = 1000
    lr_class_weight: str = "balanced"
    svm_C: float = 1.0
    svm_class_weight: str = "balanced"
    svm_max_iter: int = 2000
    nb_alpha: float = 1.0
    cv_folds: int = 5
    random_state: int = 42
    n_jobs: int = -1


@dataclass
class BaselineResult:
    model_name: str
    best_params: Dict[str, Any]
    cv_scores: Dict[str, float]
    train_time: float
    pipeline: Any = None


class BaselineTrainer:
    def __init__(self, config=None):
        if not SKLEARN_AVAILABLE:
            raise ImportError("scikit-learn is required")
        self.config = config or BaselineConfig()
        self.label_encoder = LabelEncoder()
        self.results = {}

    def create_pipelines(self):
        tfidf = TfidfVectorizer(
            max_features=self.config.max_features,
            ngram_range=self.config.ngram_range,
            min_df=self.config.min_df,
            max_df=self.config.max_df,
            sublinear_tf=self.config.sublinear_tf,
        )
        pipelines = {
            "tfidf_logistic": Pipeline([
                ("tfidf", tfidf),
                ("clf", LogisticRegression(
                    C=self.config.lr_C, max_iter=self.config.lr_max_iter,
                    class_weight=self.config.lr_class_weight,
                    random_state=self.config.random_state,
                    n_jobs=self.config.n_jobs,
                )),
            ]),
            "tfidf_svm": Pipeline([
                ("tfidf", tfidf),
                ("clf", LinearSVC(
                    C=self.config.svm_C, class_weight=self.config.svm_class_weight,
                    max_iter=self.config.svm_max_iter,
                    random_state=self.config.random_state,
                )),
            ]),
            "tfidf_nb": Pipeline([
                ("tfidf", tfidf),
                ("clf", MultinomialNB(alpha=self.config.nb_alpha)),
            ]),
        }
        return pipelines

    def train(self, X_train, y_train, X_val=None, y_val=None):
        import time
        from sklearn.model_selection import cross_validate, StratifiedKFold
        
        y_train_enc = self.label_encoder.fit_transform(y_train)
        pipelines = self.create_pipelines()
        
        for name, pipeline in pipelines.items():
            logger.info("Training " + name + "...")
            start_time = time.time()
            
            cv = StratifiedKFold(
                n_splits=self.config.cv_folds,
                shuffle=True,
                random_state=self.config.random_state,
            )
            
            cv_results = cross_validate(
                pipeline, X_train, y_train_enc,
                cv=cv,
                scoring=["accuracy", "f1_macro", "f1_weighted", "precision_macro", "recall_macro"],
                n_jobs=self.config.n_jobs,
                return_train_score=False,
            )
            
            cv_scores = {
                "accuracy": float(np.mean(cv_results["test_accuracy"])),
                "f1_macro": float(np.mean(cv_results["test_f1_macro"])),
                "f1_weighted": float(np.mean(cv_results["test_f1_weighted"])),
                "precision_macro": float(np.mean(cv_results["test_precision_macro"])),
                "recall_macro": float(np.mean(cv_results["test_recall_macro"])),
                "accuracy_std": float(np.std(cv_results["test_accuracy"])),
                "f1_macro_std": float(np.std(cv_results["test_f1_macro"])),
            }
            
            pipeline.fit(X_train, y_train_enc)
            train_time = time.time() - start_time
            
            self.results[name] = BaselineResult(
                model_name=name, best_params={}, cv_scores=cv_scores,
                train_time=train_time, pipeline=pipeline,
            )
            
            logger.info(name + ": CV F1-macro = " + str(round(cv_scores["f1_macro"], 4)))
        
        return self.results

    def evaluate(self, X_test, y_test, model_name=None):
        from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, classification_report, confusion_matrix
        
        y_test_enc = self.label_encoder.transform(y_test)
        models_to_eval = {model_name: self.results[model_name]} if model_name else self.results
        eval_results = {}
        
        for name, result in models_to_eval.items():
            pipeline = result.pipeline
            y_pred = pipeline.predict(X_test)
            
            eval_results[name] = {
                "accuracy": float(accuracy_score(y_test_enc, y_pred)),
                "f1_macro": float(f1_score(y_test_enc, y_pred, average="macro")),
                "f1_weighted": float(f1_score(y_test_enc, y_pred, average="weighted")),
                "precision_macro": float(precision_score(y_test_enc, y_pred, average="macro", zero_division=0)),
                "recall_macro": float(recall_score(y_test_enc, y_pred, average="macro", zero_division=0)),
                "classification_report": classification_report(y_test_enc, y_pred, target_names=self.label_encoder.classes_, output_dict=True, zero_division=0),
                "confusion_matrix": confusion_matrix(y_test_enc, y_pred).tolist(),
            }
        
        return eval_results

    def predict(self, texts, model_name="tfidf_logistic"):
        if model_name not in self.results:
            raise ValueError("Model " + model_name + " not trained")
        
        pipeline = self.results[model_name].pipeline
        y_pred = pipeline.predict(texts)
        y_proba = pipeline.predict_proba(texts)
        
        labels = self.label_encoder.inverse_transform(y_pred)
        return labels, y_proba

    def get_feature_importance(self, model_name="tfidf_logistic", top_k=20):
        if model_name not in self.results:
            raise ValueError("Model " + model_name + " not trained")
        
        pipeline = self.results[model_name].pipeline
        clf = pipeline.named_steps["clf"]
        tfidf = pipeline.named_steps["tfidf"]
        
        if not hasattr(clf, "coef_"):
            raise ValueError("Model " + model_name + " does not have feature coefficients")
        
        feature_names = tfidf.get_feature_names_out()
        importance = {}
        
        for i, class_name in enumerate(self.label_encoder.classes_):
            coef = clf.coef_[i]
            top_indices = np.argsort(coef)[-top_k:][::-1]
            importance[class_name] = [
                (feature_names[idx], float(coef[idx])) for idx in top_indices
            ]
        
        return importance
