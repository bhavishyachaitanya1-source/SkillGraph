
import copy
import random
from pathlib import Path

import torch
import torch.nn as nn

from sklearn.model_selection import StratifiedKFold

from app.services.knowledge_graph.gnn_model import (
    initialize_gnn,
    build_edge_index
)


BASE_DIR = Path(__file__).resolve().parent
ARTIFACT_DIR = BASE_DIR / "artifacts"
CHECKPOINT_PATH = ARTIFACT_DIR / "skillgraph_gnn_v2.pt"


# ============================================================
# 1. BUILD TRAINING EXAMPLES
# ============================================================

def build_all_examples(graph, seed=42):
    """
    Build training labels only from human-reviewed relationships.

    APPROVED   -> positive label (1)
    IRRELEVANT -> negative label (0)
    PENDING    -> excluded
    UNREVIEWED -> excluded

    Missing relationships are never treated as negatives.
    """

    skill_nodes = {
        node["id"]
        for node in graph["nodes"]
        if node.get("type") == "skill"
    }

    career_nodes = {
        node["id"]
        for node in graph["nodes"]
        if node.get("type") == "career"
    }

    examples = []
    seen_pairs = set()

    for edge in graph["edges"]:

        if edge.get("relationship") not in {
            "REQUIRED_FOR",
            "PREFERRED_FOR",
            "OPTIONAL_FOR"
        }:
            continue

        status = edge.get("review_status")

        # Only human-reviewed relationships provide labels.
        if status not in {"APPROVED", "IRRELEVANT"}:
            continue

        skill = edge["source"]
        career = edge["target"]

        if skill not in skill_nodes or career not in career_nodes:
            raise ValueError(
                f"Invalid career-skill relationship: {edge}"
            )

        pair = (skill, career)

        if pair in seen_pairs:
            raise ValueError(
                f"Duplicate career-skill training pair: {pair}"
            )

        seen_pairs.add(pair)

        label = 1 if status == "APPROVED" else 0

        # Approved relationships must be verified.
        if label == 1 and edge.get("verified") is not True:
            raise ValueError(
                f"Approved relationship is not verified: {pair}"
            )

        # Irrelevant relationships must not be verified.
        if label == 0 and edge.get("verified") is True:
            raise ValueError(
                f"Irrelevant relationship cannot be verified: {pair}"
            )

        examples.append(
            (skill, career, label)
        )

    if not examples:
        raise ValueError(
            "GNN training stopped: no human-reviewed "
            "career-skill relationships are available."
        )

    return examples


# ============================================================
# 2. CONVERT PAIRS INTO TENSORS
# ============================================================

def pairs_to_tensors(pairs, node_mapping):

    if not pairs:
        raise ValueError(
            "Cannot create tensors from an empty dataset."
        )

    skill_indices = []
    career_indices = []
    labels = []

    for skill, career, label in pairs:
        if label not in (0, 1):
            raise ValueError(
                f"Invalid relationship label: {label}. "
                "Only 0 and 1 are allowed."
            )
        if skill not in node_mapping or career not in node_mapping:
            raise ValueError(
                f"Unknown node in training pair: {skill}, {career}"
            )

        skill_indices.append(
            node_mapping[skill]
        )

        career_indices.append(
            node_mapping[career]
        )

        labels.append(
            float(label)
        )

    return (
        torch.tensor(skill_indices, dtype=torch.long),
        torch.tensor(career_indices, dtype=torch.long),
        torch.tensor(labels, dtype=torch.float32)
    )


# ============================================================
# 3. PREPARE LEAKAGE-SAFE FOLD DATA
# ============================================================

def prepare_fold_data(
    train_pairs,
    seed=42,
    context_ratio=0.4
):
    """
    Split training positives into:

    1. Context edges: used only for message passing.
    2. Supervised positives: used only as prediction targets.

    A positive relationship is never used in both places.

    Only explicitly reviewed irrelevant relationships are
    accepted as negative training examples.

    Validation relationships are not supplied to this function.
    """

    rng = random.Random(seed)

    positive_pairs = [
        (skill, career, label)
        for skill, career, label in train_pairs
        if label == 1
    ]

    negative_pairs = [
        (skill, career, label)
        for skill, career, label in train_pairs
        if label == 0
    ]

    if len(positive_pairs) < 2:
        raise ValueError(
            "Not enough training positives for context separation"
        )

    rng.shuffle(positive_pairs)

    context_count = int(
        len(positive_pairs) * context_ratio
    )

    # Keep at least one positive for supervised learning.
    context_count = min(
        context_count,
        len(positive_pairs) - 1
    )

    context_pairs = positive_pairs[:context_count]

    supervised_positive_pairs = positive_pairs[context_count:]

    if not supervised_positive_pairs:
        raise ValueError(
            "No supervised positive examples remain"
        )

    if not negative_pairs:
        raise ValueError(
            "No explicitly reviewed irrelevant examples available"
        )

    # Balance supervised positive and negative examples.
    negative_count = min(
        len(negative_pairs),
        len(supervised_positive_pairs)
    )

    supervised_negative_pairs = rng.sample(
        negative_pairs,
        negative_count
    )

    supervised_pairs = (
        supervised_positive_pairs
        + supervised_negative_pairs
    )

    rng.shuffle(supervised_pairs)

    # Only positive training relationships become context edges.
    context_edges = [
        (skill, career)
        for skill, career, _ in context_pairs
    ]

    # Safety assertion: no supervised positive is a context edge.
    context_set = set(context_edges)

    for skill, career, label in supervised_pairs:

        if label == 1 and (skill, career) in context_set:
            raise RuntimeError(
                "Target leakage detected in training data"
            )

    # Explicitly irrelevant relationships must never be context.
    for skill, career, label in negative_pairs:

        if (skill, career) in context_set:
            raise RuntimeError(
                "Irrelevant relationship entered message-passing context"
            )

    return supervised_pairs, context_edges


# ============================================================
# 4. EVALUATION METRICS
# ============================================================

def calculate_metrics(logits, labels):

    if logits.numel() == 0 or labels.numel() == 0:
        raise ValueError(
            "Cannot calculate metrics for empty predictions or labels."
        )

    if logits.shape != labels.shape:
        raise ValueError(
            "Predictions and labels must have identical shapes."
        )

    if not torch.all((labels == 0) | (labels == 1)):
        raise ValueError(
            "Metric labels must contain only 0 and 1."
        )

    probabilities = torch.sigmoid(logits)

    predictions = (
        probabilities >= 0.5
    ).float()

    tp = (
        (predictions == 1) & (labels == 1)
    ).sum().item()

    tn = (
        (predictions == 0) & (labels == 0)
    ).sum().item()

    fp = (
        (predictions == 1) & (labels == 0)
    ).sum().item()

    fn = (
        (predictions == 0) & (labels == 1)
    ).sum().item()

    accuracy = (
        (tp + tn) / max(tp + tn + fp + fn, 1)
    )

    precision = tp / max(tp + fp, 1)

    recall = tp / max(tp + fn, 1)

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall > 0
        else 0.0
    )

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1
    }


# ============================================================
# 5. MODEL EVALUATION
# ============================================================

def evaluate_model(
    model,
    edge_index,
    node_features,
    pair_tensors
):
    skill_indices, career_indices, labels = pair_tensors

    if labels.numel() == 0:
        raise ValueError(
            "Cannot evaluate an empty dataset."
        )

    if not (
        skill_indices.numel()
        == career_indices.numel()
        == labels.numel()
    ):
        raise ValueError(
            "Skill indices, career indices, and labels "
            "must have equal lengths."
        )

    if not torch.all((labels == 0) | (labels == 1)):
        raise ValueError(
            "Evaluation labels must contain only 0 and 1."
        )

    model.eval()


    with torch.no_grad():

        embeddings = model(
            edge_index,
            node_features
        )

        logits = model.predict_match(
            embeddings[skill_indices],
            embeddings[career_indices]
        )

        loss = nn.functional.binary_cross_entropy_with_logits(
            logits,
            labels
        ).item()

        metrics = calculate_metrics(
            logits,
            labels
        )

    return loss, metrics


# ============================================================
# 6. TRAIN ONE CROSS-VALIDATION FOLD
# ============================================================

def train_fold(
    graph,
    train_pairs,
    validation_pairs,
    seed=42,
    epochs=150,
    learning_rate=0.001,
    weight_decay=0.01,
    patience=15
):

    torch.manual_seed(seed)
    random.seed(seed)

    # Build node features and the original structural graph.
    components = initialize_gnn(graph)

    model = components["model"]

    node_features = components["features"]

    node_mapping = components["node_mapping"]

    # Separate message-passing context from supervised targets.
    supervised_pairs, context_edges = prepare_fold_data(
        train_pairs,
        seed=seed
    )

    # Add ONLY training context relationships.
    edge_index = build_edge_index(
        graph,
        node_mapping,
        training_edges=context_edges
    )

    train_tensors = pairs_to_tensors(
        supervised_pairs,
        node_mapping
    )

    validation_tensors = pairs_to_tensors(
        validation_pairs,
        node_mapping
    )

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=learning_rate,
        weight_decay=weight_decay
    )

    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer,
        mode="min",
        factor=0.5,
        patience=5
    )

    best_loss = float("inf")
    best_state = None
    best_epoch = 0

    waiting = 0
    history = []

    # --------------------------------------------------------
    # Training loop
    # --------------------------------------------------------

    for epoch in range(1, epochs + 1):

        model.train()

        optimizer.zero_grad()

        embeddings = model(
            edge_index,
            node_features
        )

        skill_indices, career_indices, labels = train_tensors

        logits = model.predict_match(
            embeddings[skill_indices],
            embeddings[career_indices]
        )

        loss = nn.functional.binary_cross_entropy_with_logits(
            logits,
            labels
        )

        loss.backward()

        torch.nn.utils.clip_grad_norm_(
            model.parameters(),
            max_norm=1.0
        )

        optimizer.step()

        validation_loss, metrics = evaluate_model(
            model,
            edge_index,
            node_features,
            validation_tensors
        )

        scheduler.step(validation_loss)

        history.append({
            "epoch": epoch,
            "training_loss": loss.item(),
            "validation_loss": validation_loss,
            **metrics
        })

        if validation_loss < best_loss - 1e-5:

            best_loss = validation_loss

            best_epoch = epoch

            best_state = copy.deepcopy(
                model.state_dict()
            )

            waiting = 0

        else:
            waiting += 1

        if waiting >= patience:
            break

    if best_state is None:
        raise RuntimeError(
            "Training failed to produce a checkpoint"
        )

    model.load_state_dict(best_state)

    final_loss, final_metrics = evaluate_model(
        model,
        edge_index,
        node_features,
        validation_tensors
    )

    return {
        "model": model,
        "best_state": best_state,
        "best_epoch": best_epoch,
        "epochs_completed": len(history),
        "validation_loss": final_loss,
        "metrics": final_metrics,
        "history": history,
        "node_mapping": node_mapping,
        "context_edges": context_edges,
        "message_passing_edge_count": edge_index.shape[1],
        "supervised_training_examples": len(supervised_pairs)
    }


# ============================================================
# 7. REPEATED STRATIFIED CROSS-VALIDATION
# ============================================================

def train_gnn_v2(
    graph,
    folds=3,
    repeats=3,
    seed=42,
    epochs=150,
    patience=15
):
    """
    Experimental GraphSAGE training.

    Label policy:
    - APPROVED relationships are positive labels.
    - IRRELEVANT relationships are negative labels.
    - PENDING and UNREVIEWED relationships are excluded.

    Leakage controls:
    - Validation positives are excluded from message passing.
    - Training context positives are not supervised targets.
    - Explicitly irrelevant relationships are never context edges.
    - Structural edges remain available.

    This is transductive evaluation on a small graph.
    It is not a production accuracy guarantee.
    """

    examples = build_all_examples(
        graph,
        seed=seed
    )

    labels = [
        example[2]
        for example in examples
    ]

    positive_count = labels.count(1)
    negative_count = labels.count(0)

    if min(positive_count, negative_count) < folds:

        raise ValueError(
            "GNN training blocked: insufficient human-reviewed "
            "positive and negative relationships. "
            f"Found {positive_count} approved and "
            f"{negative_count} irrelevant relationships. "
            "Review more career-skill relationships before training."
        )

    # Verify structural edge construction.
    components = initialize_gnn(graph)

    allowed_relationships = {
        "CONTAINS",
        "HAS_SUBSKILL"
    }

    expected_edges = sum(
        2
        for edge in graph["edges"]
        if edge.get("relationship") in allowed_relationships
    )

    if components["edge_index"].shape[1] != expected_edges:

        raise ValueError(
            "Unexpected structural message-passing edge count"
        )

    ARTIFACT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []
    best_result = None
    best_run_metadata = None

    run_number = 0
    # --------------------------------------------------------
    # Repeated stratified folds
    # --------------------------------------------------------

    for repeat in range(repeats):

        splitter = StratifiedKFold(
            n_splits=folds,
            shuffle=True,
            random_state=seed + repeat
        )

        for fold_number, (train_indices, validation_indices) in enumerate(
            splitter.split(examples, labels),
            start=1
        ):
            run_number += 1

            train_pairs = [
                examples[i]
                for i in train_indices
            ]

            validation_pairs = [
                examples[i]
                for i in validation_indices
            ]

            result = train_fold(
                graph,
                train_pairs,
                validation_pairs,
                seed=seed + run_number,
                epochs=epochs,
                patience=patience
            )

            row = {
                "run": run_number,
                "best_epoch": result["best_epoch"],
                "epochs_completed": result["epochs_completed"],
                "validation_loss": result["validation_loss"],
                "accuracy": result["metrics"]["accuracy"],
                "precision": result["metrics"]["precision"],
                "recall": result["metrics"]["recall"],
                "f1": result["metrics"]["f1"],
                "context_edges": len(result["context_edges"]),
                "supervised_examples": result[
                    "supervised_training_examples"
                ]
            }

            results.append(row)

            print(
                f"Run {run_number}/{folds * repeats}: "
                f"loss={row['validation_loss']:.4f}, "
                f"accuracy={row['accuracy']:.3f}, "
                f"precision={row['precision']:.3f}, "
                f"recall={row['recall']:.3f}, "
                f"F1={row['f1']:.3f}, "
                f"context_edges={row['context_edges']}"
            )

            if (
                best_result is None
                or result["validation_loss"]
                < best_result["validation_loss"]
            ):

                best_result = result

                best_run_metadata = {
                    "run": run_number,
                    "repeat": repeat + 1,
                    "fold": fold_number,
                    "best_epoch": result["best_epoch"],
                    "validation_metrics": dict(result["metrics"]),
                    "validation_loss": result["validation_loss"],
                }

    # --------------------------------------------------------
    # Average evaluation metrics
    # --------------------------------------------------------

    metric_names = (
        "validation_loss",
        "accuracy",
        "precision",
        "recall",
        "f1"
    )

    average_metrics = {
        metric: sum(
            row[metric]
            for row in results
        ) / len(results)
        for metric in metric_names
    }

    # --------------------------------------------------------
    # Save experimental checkpoint
    # --------------------------------------------------------

    checkpoint = {
        "model_state_dict": best_result["best_state"],

        "node_mapping": best_result["node_mapping"],

        "node_ids": [
            node["id"]
            for node in graph["nodes"]
        ],

        "input_dim": 32,
        "hidden_dim": 64,
        "embedding_dim": 32,

        "seed": seed,

        "training_method": (
            "GraphSAGE repeated stratified cross-validation "
            "with fold-specific training context edges"
        ),

        "label_policy": {
            "positive": "APPROVED",
            "negative": "IRRELEVANT",
            "excluded": ["PENDING", "UNREVIEWED"]
        },

        "folds": folds,
        "repeats": repeats,

        "average_metrics": average_metrics,
        "best_fold_metadata": best_run_metadata,

        "best_fold_context_edges": (
            best_result["context_edges"]
        ),

        "best_fold_validation_loss": (
            best_result["validation_loss"]
        ),

        "message_passing_edge_count": (
            best_result["message_passing_edge_count"]
        ),

        "negative_label_warning": (
            "Negative labels come only from explicitly reviewed "
            "IRRELEVANT career-skill relationships."
        ),

        "model_usage_warning": (
            "Experimental best-fold checkpoint. "
            "Not a final production-trained model."
        )
    }

    torch.save(
        checkpoint,
        CHECKPOINT_PATH
    )

    return {
        "checkpoint_path": str(CHECKPOINT_PATH),
        "runs": results,
        "average_metrics": average_metrics,
        "best_epoch": best_result["best_epoch"],
        "training_examples": len(examples),
        "positive_examples": positive_count,
        "negative_examples": negative_count,
        "message_passing_edges": (
            best_result["message_passing_edge_count"]
        ),
        "context_edges": len(
            best_result["context_edges"]
        ),
        "supervised_training_examples": (
            best_result["supervised_training_examples"]
        )
    }
