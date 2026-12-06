
import random
from pathlib import Path

import torch
import torch.nn as nn

from app.services.knowledge_graph.gnn_model import (
    initialize_gnn
)


BASE_DIR = Path(__file__).resolve().parent
ARTIFACT_DIR = BASE_DIR / "artifacts"
CHECKPOINT_PATH = ARTIFACT_DIR / "skillgraph_gnn.pt"


def build_training_examples(
    graph,
    seed=42,
    validation_fraction=0.20
):
    """
    Build positive and weak-negative skill-career pairs.

    Missing taxonomy relationships are treated only as
    sampled weak negatives, not verified incompatibilities.

    Each career receives a role-wise train/validation split.
    """

    rng = random.Random(seed)

    skill_nodes = [
        node["id"]
        for node in graph["nodes"]
        if node.get("type") == "skill"
    ]

    career_nodes = [
        node["id"]
        for node in graph["nodes"]
        if node.get("type") == "career"
    ]

    positive_by_career = {
        career_id: []
        for career_id in career_nodes
    }

    for edge in graph["edges"]:

        if edge.get("relationship") != "REQUIRED_FOR":
            continue

        if (
            edge["source"] not in skill_nodes
            or edge["target"] not in career_nodes
        ):
            raise ValueError(
                f"Invalid training edge: {edge}"
            )

        positive_by_career[
            edge["target"]
        ].append(edge["source"])

    train_pairs = []
    validation_pairs = []

    for career_id in career_nodes:

        positives = positive_by_career[career_id]

        if len(positives) < 2:
            raise ValueError(
                f"Not enough positive examples for {career_id}"
            )

        positive_set = set(positives)

        available_negatives = [
            skill_id
            for skill_id in skill_nodes
            if skill_id not in positive_set
        ]

        if len(available_negatives) < len(positives):
            raise ValueError(
                f"Not enough candidate weak negatives for {career_id}"
            )

        negatives = rng.sample(
            available_negatives,
            len(positives)
        )

        rng.shuffle(positives)
        rng.shuffle(negatives)

        validation_count = max(
            1,
            round(len(positives) * validation_fraction)
        )

        # Keep at least one positive in training.
        validation_count = min(
            validation_count,
            len(positives) - 1
        )

        train_positives = positives[validation_count:]
        validation_positives = positives[:validation_count]

        train_negatives = negatives[validation_count:]
        validation_negatives = negatives[:validation_count]

        for skill_id in train_positives:
            train_pairs.append(
                (skill_id, career_id, 1.0)
            )

        for skill_id in train_negatives:
            train_pairs.append(
                (skill_id, career_id, 0.0)
            )

        for skill_id in validation_positives:
            validation_pairs.append(
                (skill_id, career_id, 1.0)
            )

        for skill_id in validation_negatives:
            validation_pairs.append(
                (skill_id, career_id, 0.0)
            )

    rng.shuffle(train_pairs)
    rng.shuffle(validation_pairs)

    return train_pairs, validation_pairs


def pairs_to_tensors(pairs, node_mapping):

    skill_indices = []
    career_indices = []
    labels = []

    for skill_id, career_id, label in pairs:

        if skill_id not in node_mapping:
            raise ValueError(
                f"Unknown skill node: {skill_id}"
            )

        if career_id not in node_mapping:
            raise ValueError(
                f"Unknown career node: {career_id}"
            )

        skill_indices.append(
            node_mapping[skill_id]
        )

        career_indices.append(
            node_mapping[career_id]
        )

        labels.append(label)

    return (
        torch.tensor(skill_indices, dtype=torch.long),
        torch.tensor(career_indices, dtype=torch.long),
        torch.tensor(labels, dtype=torch.float32)
    )


def evaluate_model(
    model,
    edge_index,
    node_features,
    pair_tensors,
    criterion
):

    model.eval()

    skill_indices, career_indices, labels = pair_tensors

    with torch.no_grad():

        embeddings = model(
            edge_index,
            node_features
        )

        logits = model.predict_match(
            embeddings[skill_indices],
            embeddings[career_indices]
        )

        loss = criterion(
            logits,
            labels
        )

        predictions = (
            torch.sigmoid(logits) >= 0.5
        ).float()

        accuracy = (
            predictions == labels
        ).float().mean().item()

    return loss.item(), accuracy


def train_gnn(
    graph,
    epochs=200,
    learning_rate=0.005,
    weight_decay=0.0001,
    patience=25,
    seed=42
):
    """
    Train GraphSAGE using known taxonomy relationships.

    Validation metrics are experimental because the dataset
    is small and sampled non-edges are weak negatives.
    """

    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

    components = initialize_gnn(graph)

    model = components["model"]
    edge_index = components["edge_index"]
    node_features = components["features"]
    node_mapping = components["node_mapping"]

    # Explicitly verify that target edges are excluded.
    allowed_relationships = {
        "CONTAINS",
        "HAS_SUBSKILL"
    }

    for edge in graph["edges"]:

        if edge.get("relationship") not in (
            allowed_relationships | {"REQUIRED_FOR"}
        ):
            raise ValueError(
                f"Unexpected graph relationship: {edge}"
            )

    expected_message_edges = sum(
        2
        for edge in graph["edges"]
        if edge.get("relationship") in allowed_relationships
    )

    if edge_index.shape[1] != expected_message_edges:
        raise ValueError(
            "Message-passing edge count does not match "
            "the allowed relationships."
        )

    train_pairs, validation_pairs = build_training_examples(
        graph,
        seed=seed
    )

    train_tensors = pairs_to_tensors(
        train_pairs,
        node_mapping
    )

    validation_tensors = pairs_to_tensors(
        validation_pairs,
        node_mapping
    )

    criterion = nn.BCEWithLogitsLoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=learning_rate,
        weight_decay=weight_decay
    )

    ARTIFACT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    best_validation_loss = float("inf")
    best_epoch = 0
    epochs_without_improvement = 0

    history = []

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

        training_loss = criterion(
            logits,
            labels
        )

        training_loss.backward()

        optimizer.step()

        validation_loss, validation_accuracy = evaluate_model(
            model,
            edge_index,
            node_features,
            validation_tensors,
            criterion
        )

        history.append({
            "epoch": epoch,
            "training_loss": training_loss.item(),
            "validation_loss": validation_loss,
            "validation_accuracy": validation_accuracy
        })

        if validation_loss < best_validation_loss:

            best_validation_loss = validation_loss
            best_epoch = epoch
            epochs_without_improvement = 0

            torch.save(
                {
                    "model_state_dict": model.state_dict(),
                    "node_mapping": node_mapping,
                    "node_ids": [
                        node["id"]
                        for node in graph["nodes"]
                    ],
                    "input_dim": 32,
                    "hidden_dim": 64,
                    "embedding_dim": 32,
                    "seed": seed,
                    "best_epoch": best_epoch,
                    "validation_loss": best_validation_loss,
                    "training_method": "GraphSAGE link prediction",
                    "negative_label_warning": (
                        "Sampled non-edges are weak negatives, "
                        "not verified incompatibilities."
                    )
                },
                CHECKPOINT_PATH
            )

        else:

            epochs_without_improvement += 1

        if epochs_without_improvement >= patience:
            break

    # Restore the best validation checkpoint.
    checkpoint = torch.load(
        CHECKPOINT_PATH,
        map_location="cpu",
        weights_only=True
    )

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    final_validation_loss, final_validation_accuracy = (
        evaluate_model(
            model,
            edge_index,
            node_features,
            validation_tensors,
            criterion
        )
    )

    return {
        "model": model,
        "checkpoint_path": str(CHECKPOINT_PATH),
        "training_samples": len(train_pairs),
        "validation_samples": len(validation_pairs),
        "positive_relationships": sum(
            pair[2] == 1.0
            for pair in train_pairs + validation_pairs
        ),
        "weak_negative_samples": sum(
            pair[2] == 0.0
            for pair in train_pairs + validation_pairs
        ),
        "message_passing_edges": edge_index.shape[1],
        "best_epoch": best_epoch,
        "epochs_completed": len(history),
        "best_validation_loss": final_validation_loss,
        "validation_accuracy": final_validation_accuracy,
        "history": history
    }
