
from copy import deepcopy

from app.models.career_skill_relationship import (
    CareerSkillRelationshipDB
)
from app.services.knowledge_graph.skill_taxonomy import (
    SKILL_TAXONOMY,
    CAREER_ROLES,
    CAREER_SKILL_RELATIONSHIPS,
    RELATIONSHIP_TYPES,
    RELATIONSHIP_CONFIDENCE_LEVELS
)


ALLOWED_PROFICIENCY = {
    "Beginner",
    "Intermediate",
    "Advanced",
    "Expert"
}


def build_skill_graph(db=None):
    """
    Build the SkillGraph knowledge graph.

    Preserves the existing graph structure and legacy career
    requirements while adding explicit relationship metadata.

    Unverified legacy relationships remain distinguishable
    from industry-verified relationships.
    """

    graph = {
        "categories": {},
        "skills": {},
        "career_roles": {},
        "career_skill_relationships": {},
        "nodes": [],
        "edges": []
    }
        # Load administrative relationship reviews without
    # modifying the global static taxonomy.
    database_relationships = {}

    if db is not None:
        records = (
            db.query(CareerSkillRelationshipDB)
            .all()
        )

        database_relationships = {
            (record.career_name, record.skill_name): record
            for record in records
        }

    node_ids = set()

    def add_node(node_id, node_type, name, **attributes):
        if node_id in node_ids:
            return

        node_ids.add(node_id)

        graph["nodes"].append({
            "id": node_id,
            "type": node_type,
            "name": name,
            **attributes
        })

    def add_edge(source, target, relationship, **attributes):
        graph["edges"].append({
            "source": source,
            "target": target,
            "relationship": relationship,
            **attributes
        })

    # --------------------------------------------------------
    # 1. BUILD CATEGORY, SKILL AND SUBSKILL NODES
    # --------------------------------------------------------

    for category, skills in SKILL_TAXONOMY.items():

        category_id = f"category:{category}"

        graph["categories"][category] = []

        add_node(
            category_id,
            "category",
            category
        )

        for skill, sub_skills in skills.items():

            skill_id = f"skill:{skill}"

            graph["categories"][category].append(skill)

            graph["skills"][skill] = {
                "category": category,
                "sub_skills": sub_skills,
                "career_roles": []
            }

            add_node(
                skill_id,
                "skill",
                skill,
                category=category
            )

            add_edge(
                category_id,
                skill_id,
                "CONTAINS"
            )

            # Build subskill nodes and relationships.
            for sub_skill in sub_skills:

                sub_skill_id = (
                    f"subskill:{skill}:{sub_skill}"
                )

                add_node(
                    sub_skill_id,
                    "subskill",
                    sub_skill,
                    parent_skill=skill,
                    category=category
                )

                add_edge(
                    skill_id,
                    sub_skill_id,
                    "HAS_SUBSKILL"
                )

    # --------------------------------------------------------
    # 2. BUILD CAREER NODES AND RELATIONSHIP METADATA
    # --------------------------------------------------------

    for role, requirements in CAREER_ROLES.items():

        if not isinstance(requirements, dict):
            raise ValueError(
                f"Career role '{role}' must define "
                "skill proficiency requirements."
            )

        role_id = f"career:{role}"

        required_skills = list(requirements.keys())
        role_relationships = deepcopy(
            CAREER_SKILL_RELATIONSHIPS.get(role, {})
        )

        for skill, metadata in role_relationships.items():

            record = database_relationships.get(
                (role, skill)
            )

            metadata["review_status"] = (
                record.review_status if record else "UNREVIEWED"
            )

            metadata["reviewed_by"] = (
                record.reviewed_by if record else None
            )

            metadata["reviewed_at"] = (
                record.reviewed_at.isoformat()
                if record and record.reviewed_at
                else None
            )

            metadata["review_comment"] = (
                record.review_comment if record else None
            )

            if record is not None:
                metadata.update({
                    "relationship": record.relationship,
                    "proficiency": record.proficiency,
                    "confidence": record.confidence,
                    "confidence_level": record.confidence_level,
                    "source": record.source,
                    "verified": record.is_verified
                })

        graph["career_roles"][role] = {
            "required_skills": required_skills,
            "skill_requirements": requirements,
            "skill_relationships": role_relationships
        }

        graph["career_skill_relationships"][role] = (
            role_relationships
        )

        add_node(
            role_id,
            "career",
            role
        )

        for skill, required_level in requirements.items():

            if skill not in graph["skills"]:
                raise ValueError(
                    f"Career role '{role}' requires skill '{skill}', "
                    f"but it is missing from SKILL_TAXONOMY."
                )

            metadata = role_relationships.get(skill)

            if metadata is None:
                raise ValueError(
                    f"Missing relationship metadata: "
                    f"{role} -> {skill}"
                )

            graph["skills"][skill]["career_roles"].append(
                role
            )

            relationship = metadata["relationship"]

            add_edge(
                f"skill:{skill}",
                role_id,
                relationship,
                required_proficiency=required_level,
                confidence=metadata["confidence"],
                confidence_level=metadata["confidence_level"],
               relationship_source=metadata["source"],
                verified=metadata["verified"],
                                review_status=metadata["review_status"],
                reviewed_by=metadata["reviewed_by"],
                reviewed_at=metadata["reviewed_at"]
            )

    return graph


def validate_skill_graph(graph):

    errors = []

    known_skills = set(graph["skills"].keys())
    known_categories = set(graph["categories"].keys())
    known_roles = set(graph["career_roles"].keys())

    # --------------------------------------------------------
    # 1. VALIDATE SKILL CATEGORIES AND SUBSKILLS
    # --------------------------------------------------------

    for skill, details in graph["skills"].items():

        category = details.get("category")

        if category not in known_categories:
            errors.append(
                f"Skill '{skill}' has unknown category: {category}"
            )

        if not isinstance(details.get("sub_skills"), list):
            errors.append(
                f"Skill '{skill}' has invalid subskills."
            )

    # --------------------------------------------------------
    # 2. VALIDATE CAREER REQUIREMENTS AND METADATA
    # --------------------------------------------------------

    for role, details in graph["career_roles"].items():

        required_skills = details.get(
            "required_skills", []
        )

        skill_requirements = details.get(
            "skill_requirements", {}
        )

        skill_relationships = details.get(
            "skill_relationships", {}
        )

        for skill in required_skills:

            if skill not in known_skills:
                errors.append(
                    f"{role} requires missing skill: {skill}"
                )
                continue

            required_level = skill_requirements.get(skill)

            if required_level not in ALLOWED_PROFICIENCY:
                errors.append(
                    f"{role} has invalid proficiency requirement "
                    f"for {skill}: {required_level}"
                )

            metadata = skill_relationships.get(skill)

            if not isinstance(metadata, dict):
                errors.append(
                    f"{role} has missing metadata for {skill}"
                )
                continue

            relationship = metadata.get("relationship")

            if relationship not in RELATIONSHIP_TYPES:
                errors.append(
                    f"{role} has invalid relationship for "
                    f"{skill}: {relationship}"
                )

            confidence = metadata.get("confidence")

            if (
                not isinstance(confidence, (int, float))
                or isinstance(confidence, bool)
                or not 0 <= confidence <= 1
            ):
                errors.append(
                    f"{role} has invalid confidence for {skill}"
                )

            confidence_level = metadata.get(
                "confidence_level"
            )

            if confidence_level not in RELATIONSHIP_CONFIDENCE_LEVELS:
                errors.append(
                    f"{role} has invalid confidence level "
                    f"for {skill}"
                )

            if not isinstance(metadata.get("source"), str) or not metadata.get("source").strip():
                errors.append(
                    f"{role} has missing metadata source for {skill}"
                )

            if not isinstance(metadata.get("verified"), bool):
                errors.append(
                    f"{role} has invalid verification status for {skill}"
                )

    # --------------------------------------------------------
    # 3. VALIDATE GRAPH EDGES
    # --------------------------------------------------------

    node_ids = {
        node["id"]
        for node in graph.get("nodes", [])
    }

    for edge in graph.get("edges", []):

        if edge["source"] not in node_ids:
            errors.append(
                f"Edge has unknown source: {edge['source']}"
            )

        if edge["target"] not in node_ids:
            errors.append(
                f"Edge has unknown target: {edge['target']}"
            )

    return errors


if __name__ == "__main__":

    skill_graph = build_skill_graph()

    print("SKILLGRAPH KNOWLEDGE GRAPH")
    print("--------------------------")

    print("Categories:", len(skill_graph["categories"]))
    print("Skills:", len(skill_graph["skills"]))
    print("Career roles:", len(skill_graph["career_roles"]))
    print("Graph nodes:", len(skill_graph["nodes"]))
    print("Graph edges:", len(skill_graph["edges"]))

    errors = validate_skill_graph(skill_graph)

    print("\nGraph validation:")

    if errors:
        for error in errors:
            print("ERROR:", error)
    else:
        print("All graph relationships are valid!")

    print("\nAI ENGINEER REQUIREMENTS:")

    ai_requirements = skill_graph["career_roles"].get(
        "AI Engineer", {}
    )

    for skill, level in ai_requirements.get(
        "skill_requirements", {}
    ).items():
        print(f"{skill}: {level}")

    print("\nAI ENGINEER RELATIONSHIP METADATA:")

    for skill, metadata in ai_requirements.get(
        "skill_relationships", {}
    ).items():
        print(skill, metadata)

    print("\nPYTHON RELATIONSHIPS:")
    print(skill_graph["skills"]["Python"])

    print("\nSAMPLE GRAPH EDGES:")

    for edge in skill_graph["edges"][:10]:
        print(edge)
