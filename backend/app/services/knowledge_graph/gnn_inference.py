
from pathlib import Path

import torch

from app.services.knowledge_graph.graph_builder import build_skill_graph
from app.services.knowledge_graph.gnn_model import (
    SkillGraphGNN,
    build_node_features,
    build_edge_index,
)


DEFAULT_CHECKPOINT = (
    Path(__file__).resolve().parent
    / "training"
    / "artifacts"
    / "skillgraph_gnn_v2.pt"
)


class SkillGraphInference:
    """
    Experimental GNN inference for skill-career relevance.

    This module does not replace the existing weighted
    career matching system.
    """

    def __init__(
        self,
        graph=None,
        checkpoint_path=DEFAULT_CHECKPOINT,
    ):
        self.graph = graph or build_skill_graph()

        self.checkpoint_path = Path(checkpoint_path)

        if not self.checkpoint_path.exists():
            raise FileNotFoundError(
                f"GNN checkpoint not found: {self.checkpoint_path}"
            )

        self.checkpoint = torch.load(
            self.checkpoint_path,
            map_location="cpu",
            weights_only=False,
        )

        expected_label_policy = {
            "positive": "APPROVED",
            "negative": "IRRELEVANT",
            "excluded": ["PENDING", "UNREVIEWED"],
        }

        if self.checkpoint.get("label_policy") != expected_label_policy:
            raise ValueError(
                "GNN checkpoint uses an outdated or missing label policy. "
                "A checkpoint trained with the current human-reviewed "
                "relationship labels is required."
            )

        self._validate_graph_compatibility()

        self.features, structural_edges, self.node_mapping = (
            build_node_features(self.graph)
        )

        context_edges = self.checkpoint.get(
            "best_fold_context_edges"
        )

        if not context_edges:
            raise ValueError(
                "Checkpoint does not contain saved context edges."
            )

        self._validate_context_edges(context_edges)

        self.edge_index = build_edge_index(
            self.graph,
            self.node_mapping,
            training_edges=context_edges,
        )

        self.model = SkillGraphGNN(
            num_nodes=len(self.graph["nodes"]),
            input_dim=self.checkpoint["input_dim"],
            hidden_dim=self.checkpoint["hidden_dim"],
            embedding_dim=self.checkpoint["embedding_dim"],
        )

        self.model.load_state_dict(
            self.checkpoint["model_state_dict"],
            strict=True,
        )

        self.model.eval()

        with torch.no_grad():
            self.embeddings = self.model(
                self.edge_index,
                self.features,
            )

        self.skill_nodes = {
            node["name"].strip().lower(): node["id"]
            for node in self.graph["nodes"]
            if node.get("type") == "skill"
        }

        self.career_nodes = {
            role_name.strip().lower(): f"career:{role_name}"
            for role_name in self.graph["career_roles"]
        }

    def _validate_context_edges(self, context_edges):
        """
        Ensure checkpoint context edges are currently approved
        and verified in the database-backed graph.
        """

        approved_edges = {
            (edge["source"], edge["target"])
            for edge in self.graph["edges"]
            if (
                edge["relationship"]
                not in {"CONTAINS", "HAS_SUBSKILL"}
                and edge.get("review_status") == "APPROVED"
                and edge.get("verified") is True
            )
        }

        for pair in context_edges:
            if (
                not isinstance(pair, (tuple, list))
                or len(pair) != 2
            ):
                raise ValueError(
                    "Invalid context edge format in checkpoint."
                )

            edge = tuple(pair)

            if edge not in approved_edges:
                raise ValueError(
                    "Checkpoint contains a context relationship "
                    "that is not currently approved and verified: "
                    f"{edge}"
                )

    def _validate_graph_compatibility(self):
        current_node_ids = [
            node["id"]
            for node in self.graph["nodes"]
        ]

        saved_node_ids = self.checkpoint.get("node_ids")

        if current_node_ids != saved_node_ids:
            raise ValueError(
                "Graph node IDs or ordering do not match "
                "the saved GNN checkpoint."
            )

        _, _, current_mapping = build_node_features(
            self.graph
        )

        saved_mapping = self.checkpoint.get("node_mapping")

        if current_mapping != saved_mapping:
            raise ValueError(
                "Graph node mapping does not match "
                "the saved GNN checkpoint."
            )

    def score_skill_career(
        self,
        skill_name,
        career_role,
    ):
        """
        Predict experimental relevance for one skill-career pair.
        """

        if not isinstance(skill_name, str) or not skill_name.strip():
            raise ValueError(
                "skill_name must be a non-empty string."
            )

        if not isinstance(career_role, str) or not career_role.strip():
            raise ValueError(
                "career_role must be a non-empty string."
            )

        skill_key = skill_name.strip().lower()
        career_key = career_role.strip().lower()

        skill_id = self.skill_nodes.get(skill_key)
        career_id = self.career_nodes.get(career_key)

        if skill_id is None:
            raise ValueError(
                f"Unknown taxonomy skill: {skill_name}"
            )

        if career_id is None:
            raise ValueError(
                f"Unknown career role: {career_role}"
            )

        skill_index = self.node_mapping[skill_id]
        career_index = self.node_mapping[career_id]

        with torch.no_grad():
            logits = self.model.predict_match(
                self.embeddings[skill_index],
                self.embeddings[career_index],
            )

            probability = torch.sigmoid(logits).item()

        return {
            "skill": skill_name,
            "career_role": career_role,
            "relevance_probability": round(
                probability,
                6,
            ),
            "signal_type": "experimental_gnn_link_prediction",
            "production_ready": False,
        }

    def score_skills_for_career(
        self,
        skill_names,
        career_role,
    ):
        """
        Score multiple skills independently for one career.
        """

        results = [
            self.score_skill_career(
                skill_name,
                career_role,
            )
            for skill_name in skill_names
        ]

        return sorted(
            results,
            key=lambda item: item["relevance_probability"],
            reverse=True,
        )

    def get_model_information(self):
        return {
            "training_method": self.checkpoint.get(
                "training_method"
            ),
            "graph_nodes": len(self.graph["nodes"]),
            "career_roles": len(self.graph["career_roles"]),
            "context_edges": len(
                self.checkpoint["best_fold_context_edges"]
            ),
            "validation_metrics": self.checkpoint.get(
                "average_metrics"
            ),
            "warning": (
                "Experimental model. Predictions are not "
                "validated measures of job readiness."
            ),
        }

def load_gnn_inference(
    graph=None,
    checkpoint_path=DEFAULT_CHECKPOINT,
):
    """
    Load the inference engine using the supplied graph.
    """

    return SkillGraphInference(
        graph=graph,
        checkpoint_path=checkpoint_path,
    )