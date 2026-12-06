from statistics import mean

from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline

from app.services.knowledge_graph.training.gnn_trainer_v2 import (
    build_all_examples,
)


LABEL_POLICY = {
    "positive": "APPROVED",
    "negative": "IRRELEVANT",
    "excluded": ["PENDING", "UNREVIEWED"],
}


def build_pair_features(graph, examples):
    """
    Build independent categorical features for skill-career pairs.

    Deliberately excludes review status, verification state,
    relationship type, and review-derived confidence.
    """

    nodes = {
        node["id"]: node
        for node in graph["nodes"]
    }

    features = []

    for skill_id, career_id, label in examples:

        skill = nodes.get(skill_id)
        career = nodes.get(career_id)

        if skill is None or skill.get("type") != "skill":
            raise ValueError(
                f"Invalid skill node: {skill_id}"
            )

        if career is None or career.get("type") != "career":
            raise ValueError(
                f"Invalid career node: {career_id}"
            )

        category = skill.get("category")

        if not isinstance(category, str) or not category.strip():
            raise ValueError(
                f"Missing category for skill: {skill_id}"
            )

        features.append({
            "skill_id": skill_id,
            "career_id": career_id,
            "skill_category": category,
            "career_category": f"{career_id}::{category}",
        })

    return features


def _build_pipeline(classifier):
    """Create a fresh feature encoder and classifier for each fold."""

    return Pipeline([
        ("features", DictVectorizer()),
        ("classifier", classifier),
    ])


def _calculate_metrics(model, test_features, test_labels):
    predictions = model.predict(test_features)

    return {
        "accuracy": accuracy_score(
            test_labels, predictions
        ),
        "precision": precision_score(
            test_labels, predictions, zero_division=0
        ),
        "recall": recall_score(
            test_labels, predictions, zero_division=0
        ),
        "f1": f1_score(
            test_labels, predictions, zero_division=0
        ),
    }


def evaluate_baselines(graph, folds=3, seed=42):
    """
    Evaluate non-GNN baselines using human-reviewed labels.

    This is transductive pair-level evaluation:
    skills and careers may appear in multiple folds,
    but each supervised relationship pair is evaluated
    only when held out from its training fold.
    """

    if not isinstance(folds, int) or folds < 2:
        raise ValueError("folds must be an integer >= 2")

    examples = build_all_examples(
        graph,
        seed=seed,
    )

    labels = [example[2] for example in examples]

    positive_count = labels.count(1)
    negative_count = labels.count(0)

    if min(positive_count, negative_count) < folds:
        raise ValueError(
            "Baseline evaluation blocked: insufficient "
            "human-reviewed positive and negative relationships. "
            f"Found {positive_count} approved and "
            f"{negative_count} irrelevant relationships. "
            "Review more relationships before evaluation."
        )

    pair_features = build_pair_features(
        graph,
        examples,
    )

    splitter = StratifiedKFold(
        n_splits=folds,
        shuffle=True,
        random_state=seed,
    )

    model_factories = {
        "dummy_classifier": lambda: DummyClassifier(
            strategy="most_frequent"
        ),
        "logistic_regression": lambda: LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=seed,
        ),
    }

    model_results = {}

    for model_name, classifier_factory in model_factories.items():

        fold_results = []

        for fold_number, (train_indices, test_indices) in enumerate(
            splitter.split(pair_features, labels),
            start=1,
        ):

            train_features = [
                pair_features[index]
                for index in train_indices
            ]

            test_features = [
                pair_features[index]
                for index in test_indices
            ]

            train_labels = [
                labels[index]
                for index in train_indices
            ]

            test_labels = [
                labels[index]
                for index in test_indices
            ]

            model = _build_pipeline(
                classifier_factory()
            )

            model.fit(
                train_features,
                train_labels,
            )

            metrics = _calculate_metrics(
                model,
                test_features,
                test_labels,
            )

            fold_results.append({
                "fold": fold_number,
                **metrics,
            })

        metric_names = (
            "accuracy",
            "precision",
            "recall",
            "f1",
        )

        average_metrics = {
            metric: mean(
                row[metric] for row in fold_results
            )
            for metric in metric_names
        }

        model_results[model_name] = {
            "fold_metrics": fold_results,
            "average_metrics": average_metrics,
        }

    return {
        "evaluation_method": (
            "Stratified K-fold cross-validation"
        ),
        "evaluation_scope": (
            "Transductive career-skill pair prediction"
        ),
        "label_policy": LABEL_POLICY,
        "training_examples": len(examples),
        "positive_examples": positive_count,
        "negative_examples": negative_count,
        "folds": folds,
        "feature_policy": [
            "skill identity",
            "career identity",
            "skill category",
            "career-category combination",
        ],
        "excluded_features": [
            "review_status",
            "verified",
            "relationship",
            "review-derived confidence",
        ],
        "models": model_results,
    }
