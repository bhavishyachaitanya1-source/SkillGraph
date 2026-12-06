import { useEffect, useMemo, useState } from "react";
import {
  Background,
  Controls,
  MiniMap,
  ReactFlow,
  type Edge,
  type Node,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";

import {
  getPersonalSkillGraph,
  type PersonalSkillGraphResponse,
} from "../services/api";

import "./MySkillGraph.css";

interface Props {
  resumeId: number | null;
}

export default function MySkillGraph({ resumeId }: Props) {
  const [graphData, setGraphData] =
    useState<PersonalSkillGraphResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);

  useEffect(() => {
    if (resumeId === null) {
      setGraphData(null);
      setError("Upload and select a resume to view your skill graph.");
      return;
    }

    const selectedResumeId: number = resumeId;
    let cancelled = false;

    async function loadGraph() {
      try {
        setLoading(true);
        setError("");
        setGraphData(null);

        const data = await getPersonalSkillGraph(selectedResumeId);

        if (!cancelled) {
          setGraphData(data);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load your skill graph."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void loadGraph();

    return () => {
      cancelled = true;
    };
  }, [resumeId]);

 
  const graphElements = useMemo(() => {
    if (!graphData) {
      return {
        nodes: [] as Node[],
        edges: [] as Edge[],
      };
    }

    const matchedSkills = graphData.resume_skill_mapping.matched_skills;

    const categoryNames = [
      ...new Set(matchedSkills.map((skill) => skill.category)),
    ];

    const careerNames = [
      ...new Set(
        matchedSkills.flatMap((skill) => skill.career_roles)
      ),
    ];

    const skillNames = matchedSkills.map((skill) => skill.name);

    const selectedIds = new Set<string>();

    categoryNames.forEach((name) =>
      selectedIds.add(`category:${name}`)
    );

    skillNames.forEach((name) => {
      selectedIds.add(`skill:${name}`);

      const details = graphData.graph.skills[name];

      details?.sub_skills.forEach((subSkill) => {
        selectedIds.add(`subskill:${name}:${subSkill}`);
      });
    });

    careerNames.forEach((name) =>
      selectedIds.add(`career:${name}`)
    );

    const verificationMap = new Map(
      graphData.verifications.map((item) => [
        item.skill_name.toLowerCase(),
        item,
      ])
    );

    const categoryNodes = graphData.graph.nodes.filter(
      (node) =>
        node.type === "category" && selectedIds.has(node.id)
    );

    const skillNodes = graphData.graph.nodes.filter(
      (node) =>
        node.type === "skill" && selectedIds.has(node.id)
    );

    const subskillNodes = graphData.graph.nodes.filter(
      (node) =>
        node.type === "subskill" && selectedIds.has(node.id)
    );

    const careerNodes = graphData.graph.nodes.filter(
      (node) =>
        node.type === "career" && selectedIds.has(node.id)
    );

    const createNodes = (
      items: typeof graphData.graph.nodes,
      x: number,
      color: string,
      getLabel?: (name: string) => string
    ): Node[] =>
      items.map((item, index) => ({
        id: item.id,
        position: {
          x,
          y: index * 110,
        },
        data: {
          label: getLabel ? getLabel(item.name) : item.name,
        },
        style: {
          background: color,
          color: "#172b4d",
          border: "1px solid #cbd5e1",
          borderRadius: "10px",
          padding: "12px",
          width: 190,
          fontSize: "12px",
          fontWeight: 600,
        },
      }));

    const nodes: Node[] = [
      ...createNodes(categoryNodes, 0, "#dbeafe"),

      ...createNodes(
        skillNodes,
        320,
        "#ccfbf1",
        (name) => {
          const verification = verificationMap.get(
            name.toLowerCase()
          );

          return verification?.is_confirmed
            ? `${name} • ${verification.proficiency}`
            : `${name} • Unconfirmed`;
        }
      ),

      ...createNodes(subskillNodes, 640, "#f1f5f9"),

      ...createNodes(careerNodes, 960, "#fef3c7"),
    ];

    const edges: Edge[] = graphData.graph.edges
      .filter(
        (edge) =>
          selectedIds.has(edge.source) &&
          selectedIds.has(edge.target)
      )
      .map((edge, index) => ({
        id: `edge-${index}`,
        source: edge.source,
        target: edge.target,
        label: edge.relationship,
        animated: false,
        style: {
          stroke: "#94a3b8",
          strokeWidth: 1.5,
        },
      }));

    return { nodes, edges };
  }, [graphData]);
    const selectedGraphNode = selectedNode
    ? graphData?.graph.nodes.find(
        (node) => node.id === selectedNode.id
      )
    : undefined;

  const selectedVerification =
    selectedGraphNode?.type === "skill"
      ? graphData?.verifications.find(
          (item) =>
            item.skill_name.toLowerCase() ===
            selectedGraphNode.name.toLowerCase()
        )
      : undefined;

  const relatedSkills = selectedGraphNode
    ? graphData?.resume_skill_mapping.matched_skills.filter(
        (skill) => {
          if (selectedGraphNode.type === "career") {
            return skill.career_roles.includes(selectedGraphNode.name);
          }

          if (selectedGraphNode.type === "category") {
            return skill.category === selectedGraphNode.name;
          }

          return false;
        }
      ) ?? []
    : [];
      const graphCanvasHeight = Math.max(
    650,
    ...graphElements.nodes.map((node) => node.position.y + 160)
  );


  if (loading) {
    return (
      <main className="my-skill-graph-page">
        <p>Loading your skill graph...</p>
      </main>
    );
  }

  if (error) {
    return (
      <main className="my-skill-graph-page">
        <h1>My Skill Graph</h1>
        <p>{error}</p>
      </main>
    );
  }

  if (!graphData) {
    return null;
  }

  return (
    <main className="my-skill-graph-page">
      <header className="msg-header">
        <div>
          <span className="msg-eyebrow">CAREER KNOWLEDGE GRAPH</span>
          <h1>My Skill Graph</h1>
          <p>
            Explore your skills, proficiency evidence and career connections.
          </p>
        </div>
      </header>

      <section className="msg-summary">
        <div className="msg-summary-card">
          <span>Total Skills</span>
          <strong>{graphData.summary.total_saved}</strong>
        </div>

        <div className="msg-summary-card">
          <span>Matched Skills</span>
          <strong>{graphData.summary.total_matched}</strong>
        </div>

        <div className="msg-summary-card">
          <span>Confirmed Skills</span>
          <strong>{graphData.summary.total_confirmed}</strong>
        </div>

        <div className="msg-summary-card">
          <span>Unmatched Skills</span>
          <strong>{graphData.summary.total_unmatched}</strong>
        </div>
      </section>

      <section className="msg-graph-panel">
        <div className="msg-panel-heading">
          <h2>Knowledge Graph</h2>
          <p>Explore the connections between skills and careers.</p>
        </div>

      <div
  className="msg-graph-canvas"
  style={{ height: `${graphCanvasHeight}px` }}
>
       <ReactFlow
  nodes={graphElements.nodes}
  edges={graphElements.edges}
  fitView
  onNodeClick={(_, node) => setSelectedNode(node)}
>
            <Background />
            <Controls />
            <MiniMap />
          </ReactFlow>
        </div>
                {selectedGraphNode && (
          <div className="msg-node-details">
            <h3>{selectedGraphNode.name}</h3>

            <p>
              <strong>Node type:</strong>{" "}
              {selectedGraphNode.type}
            </p>

            {selectedGraphNode.type === "skill" && (
              <>
                <p>
                  <strong>Verification:</strong>{" "}
                  {selectedVerification?.is_confirmed
                    ? "Confirmed"
                    : "Not confirmed"}
                </p>

                <p>
                  <strong>Proficiency:</strong>{" "}
                  {selectedVerification?.proficiency ?? "Not available"}
                </p>

                <p>
                  <strong>Evidence:</strong>{" "}
                  {selectedVerification?.evidence || "No evidence provided."}
                </p>
              </>
            )}

            {selectedGraphNode.type === "subskill" && (
              <p>
                <strong>Parent skill:</strong>{" "}
                {selectedGraphNode.parent_skill ?? "Not available"}
              </p>
            )}

            {relatedSkills.length > 0 && (
              <div>
                <strong>Related skills:</strong>
                <ul>
                  {relatedSkills.map((skill) => (
                    <li key={skill.name}>{skill.name}</li>
                  ))}
                </ul>
              </div>
            )}

            <button
              type="button"
              onClick={() => setSelectedNode(null)}
            >
              Clear selection
            </button>
          </div>
        )}
      </section>
    </main>
  );
}
