
import torch
import torch.nn as nn
import torch.nn.functional as F

from torch_geometric.nn import SAGEConv


NODE_TYPE_DIM = 4

NODE_TYPES = {
    "category": 0,
    "skill": 1,
    "subskill": 2,
    "career": 3
}

STRUCTURAL_RELATIONSHIPS = {
    "CONTAINS",
    "HAS_SUBSKILL"
}

CAREER_SKILL_RELATIONSHIP = "REQUIRED_FOR"


class SkillGraphGNN(nn.Module):
    """
    GraphSAGE model for SkillGraph.

    Supports leakage-safe link prediction by allowing
    training-only career-skill edges in message passing.
    """

    def __init__(
        self,
        num_nodes,
        input_dim=32,
        hidden_dim=64,
        embedding_dim=32,
        dropout=0.2
    ):
        super().__init__()

        self.node_embeddings = nn.Embedding(
            num_nodes,
            input_dim
        )

        nn.init.xavier_uniform_(
            self.node_embeddings.weight
        )

        self.input_projection = nn.Linear(
            input_dim + NODE_TYPE_DIM,
            hidden_dim
        )

        self.conv1 = SAGEConv(
            hidden_dim,
            hidden_dim
        )

        self.conv2 = SAGEConv(
            hidden_dim,
            embedding_dim
        )

        self.dropout = dropout

        self.classifier = nn.Sequential(
            nn.Linear(
                embedding_dim * 2,
                hidden_dim
            ),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, 1)
        )

    def forward(
        self,
        edge_index,
        node_features
    ):
        x = torch.cat(
            [
                self.node_embeddings.weight,
                node_features
            ],
            dim=1
        )

        x = self.input_projection(x)
        x = F.relu(x)

        x = self.conv1(x, edge_index)
        x = F.relu(x)

        x = F.dropout(
            x,
            p=self.dropout,
            training=self.training
        )

        x = self.conv2(x, edge_index)

        return x

    def predict_match(
        self,
        skill_embedding,
        career_embedding
    ):
        combined = torch.cat(
            [
                skill_embedding,
                career_embedding
            ],
            dim=-1
        )

        return self.classifier(combined).squeeze(-1)


def build_edge_index(
    graph,
    node_mapping,
    training_edges=None
):
    """
    Construct bidirectional message-passing edges.

    Always includes structural relationships:
        CONTAINS
        HAS_SUBSKILL

    Includes REQUIRED_FOR relationships only when
    explicitly supplied through training_edges.

    Validation and test relationships must never
    be passed to this function.
    """

    edges = []

    # Structural graph relationships.
    for edge in graph["edges"]:

        relationship = edge.get("relationship")

        if relationship not in STRUCTURAL_RELATIONSHIPS:
            continue

        source = node_mapping.get(
            edge["source"]
        )

        target = node_mapping.get(
            edge["target"]
        )

        if source is None or target is None:
            continue

        edges.append([source, target])
        edges.append([target, source])

    # Training-only career-skill relationships.
    if training_edges is not None:

        for edge in training_edges:

            if isinstance(edge, dict):

                if edge.get("relationship") != CAREER_SKILL_RELATIONSHIP:
                    continue

                source_id = edge["source"]
                target_id = edge["target"]

            else:
                source_id, target_id = edge

            source = node_mapping.get(source_id)
            target = node_mapping.get(target_id)

            if source is None or target is None:
                raise ValueError(
                    "Training edge references an unknown node: "
                    f"{source_id} -> {target_id}"
                )

            edges.append([source, target])
            edges.append([target, source])

    if not edges:
        return torch.empty(
            (2, 0),
            dtype=torch.long
        )

    # Remove duplicate edges.
    edges = list({
        (source, target)
        for source, target in edges
    })

    return torch.tensor(
        edges,
        dtype=torch.long
    ).t().contiguous()


def build_node_features(graph):

    nodes = graph["nodes"]

    node_mapping = {
        node["id"]: index
        for index, node in enumerate(nodes)
    }

    features = torch.zeros(
        (len(nodes), NODE_TYPE_DIM),
        dtype=torch.float32
    )

    for index, node in enumerate(nodes):

        node_type = NODE_TYPES.get(
            node.get("type")
        )

        if node_type is not None:
            features[index, node_type] = 1.0

    edge_index = build_edge_index(
        graph,
        node_mapping
    )

    return (
        features,
        edge_index,
        node_mapping
    )


def initialize_gnn(graph):

    features, edge_index, node_mapping = (
        build_node_features(graph)
    )

    model = SkillGraphGNN(
        num_nodes=len(graph["nodes"]),
        input_dim=32,
        hidden_dim=64,
        embedding_dim=32
    )

    return {
        "model": model,
        "features": features,
        "edge_index": edge_index,
        "node_mapping": node_mapping
    }


def generate_graph_embeddings(
    graph,
    model=None
):

    components = initialize_gnn(graph)

    if model is None:
        model = components["model"]

    model.eval()

    with torch.no_grad():

        embeddings = model(
            components["edge_index"],
            components["features"]
        )

    return {
        "embeddings": embeddings,
        "node_mapping": components["node_mapping"],
        "model": model
    }
