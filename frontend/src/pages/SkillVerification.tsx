
import { useEffect, useState } from "react";
import {
  getResumeSkills,
  getSkillVerifications,
  saveSkillVerification,
  type ResumeExtractedSkill,
  type SkillVerification,
} from "../services/api";
import "./SkillVerification.css";

interface Props {
  resumeId: number | null;
}

export default function SkillVerification({ resumeId }: Props) {
  const [skills, setSkills] = useState<ResumeExtractedSkill[]>([]);
  const [verifications, setVerifications] = useState<SkillVerification[]>([]);
  const [proficiencies, setProficiencies] = useState<Record<string, string>>({});
  const [evidence, setEvidence] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  // Automatically load skills whenever the active resume changes.
  useEffect(() => {
    if (resumeId === null) {
      setSkills([]);
      setVerifications([]);
      setProficiencies({});
      setEvidence({});
      setLoading(false);
      setError("");
      setMessage("");
      return;
    }

    let isActive = true;

  async function loadSkills() {
  if (resumeId === null) return;

  const currentResumeId = resumeId;

  setLoading(true);
  setError("");
  setMessage("");

  try {
    const [resumeData, verificationData] = await Promise.all([
      getResumeSkills(currentResumeId),
      getSkillVerifications(currentResumeId),
    ]);
        if (!isActive) return;

        setSkills(resumeData.skills);
        setVerifications(verificationData);

        const proficiencyValues: Record<string, string> = {};
        const evidenceValues: Record<string, string> = {};

        resumeData.skills.forEach((skill) => {
          const existing = verificationData.find(
            (item) =>
              item.skill_name.toLowerCase() === skill.name.toLowerCase()
          );

          // Never assume Beginner when proficiency is unknown.
          proficiencyValues[skill.name] =
            existing?.proficiency || skill.proficiency || "";

          evidenceValues[skill.name] = existing?.evidence || "";
        });

        setProficiencies(proficiencyValues);
        setEvidence(evidenceValues);
      } catch (err) {
        if (isActive) {
          setError(
            err instanceof Error ? err.message : "Unable to load skills."
          );
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    }

    void loadSkills();

    return () => {
      isActive = false;
    };
  }, [resumeId, reloadKey]);

  async function handleSave(
    skill: ResumeExtractedSkill,
    confirmed: boolean
  ) {
    if (resumeId === null) {
      setError("Select an uploaded resume before saving verification.");
      return;
    }

    if (confirmed && !proficiencies[skill.name]) {
      setError(`Please select your proficiency for ${skill.name}.`);
      return;
    }

    const targetResumeId = resumeId;

    setSaving(skill.name);
    setError("");
    setMessage("");

    try {
      const result = await saveSkillVerification(targetResumeId, {
        skill_name: skill.name,
        is_confirmed: confirmed,
        proficiency: confirmed ? proficiencies[skill.name] : null,
        evidence: evidence[skill.name]?.trim() || null,
      });

      // Ignore results if the user has switched to another resume.
      if (targetResumeId !== resumeId) return;

      setVerifications((previous) => {
        const updated = previous.filter(
          (item) =>
            item.skill_name.toLowerCase() !== skill.name.toLowerCase()
        );

        return [...updated, result];
      });

      setMessage(
        confirmed
          ? `${skill.name} has been confirmed successfully.`
          : `${skill.name} is marked as awaiting confirmation.`
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to save verification."
      );
    } finally {
      setSaving(null);
    }
  }

  const confirmedCount = skills.filter((skill) =>
    verifications.some(
      (item) =>
        item.skill_name.toLowerCase() === skill.name.toLowerCase() &&
        item.is_confirmed
    )
  ).length;

  const awaitingCount = skills.length - confirmedCount;

  return (
    <div className="verification-page">
      <div className="verification-header">
        <div>
          <span className="verification-eyebrow">
            SKILLGRAPH INTELLIGENCE
          </span>

          <h1>Skill Verification</h1>

          <p>
            Review the skills extracted from your active resume and confirm
            your actual proficiency.
          </p>
        </div>
      </div>

      <div className="verification-search">
        <button
          onClick={() => setReloadKey((current) => current + 1)}
          disabled={loading || resumeId === null}
        >
          {loading ? "Loading..." : "Refresh Skills"}
        </button>
      </div>

      {error && <div className="verification-error">{error}</div>}
      {message && <div className="verification-success">{message}</div>}

      {resumeId === null && (
        <div className="verification-empty">
          <h2>No Active Resume</h2>
          <p>
            Upload a resume in Resume Studio and select it from the Active
            Resume selector above.
          </p>
        </div>
      )}

      {loading && (
        <div className="verification-empty">
          <h2>Analyzing Your Skills</h2>
          <p>Loading extracted skills and your previous confirmations...</p>
        </div>
      )}

      {!loading && skills.length > 0 && (
        <>
          <div className="verification-stats">
            <div className="verification-stat">
              <span>Total Extracted Skills</span>
              <strong>{skills.length}</strong>
            </div>

            <div className="verification-stat">
              <span>Self-Confirmed Skills</span>
              <strong>{confirmedCount}</strong>
            </div>

            <div className="verification-stat">
              <span>Awaiting Confirmation</span>
              <strong>{awaitingCount}</strong>
            </div>
          </div>

          <div className="verification-section-heading">
            <div>
              <h2>Extracted Skills</h2>
              <p>
                Review the resume evidence, select your actual proficiency,
                and confirm each skill.
              </p>
            </div>
          </div>

          <div className="verification-list">
            {skills.map((skill) => {
              const verification = verifications.find(
                (item) =>
                  item.skill_name.toLowerCase() === skill.name.toLowerCase()
              );

              const isConfirmed = verification?.is_confirmed === true;

              return (
                <article className="verification-card" key={skill.id}>
                  <div className="verification-card-top">
                    <div>
                      <h3>{skill.name}</h3>

                      <span className="verification-category">
                        {skill.category || "General Skill"}
                      </span>
                    </div>

                    <span
                      className={`verification-status ${
                        isConfirmed ? "confirmed" : "pending"
                      }`}
                    >
                      {isConfirmed
                        ? "Self-confirmed"
                        : "Awaiting confirmation"}
                    </span>
                  </div>

                  <div className="verification-details">
                    <div>
                      <span>AI Confidence</span>
                      <strong>
                        {typeof skill.confidence_score === "number"
                          ? `${(
                              skill.confidence_score <= 1
                                ? skill.confidence_score * 100
                                : skill.confidence_score
                            ).toFixed(0)}%`
                          : "Not available"}
                      </strong>
                    </div>

                    <div>
                      <span>Evidence Type</span>
                      <strong>
                        {skill.evidence_type || "Not specified"}
                      </strong>
                    </div>

                    <div>
                      <span>Resume Proficiency</span>
                      <strong>{skill.proficiency || "Not specified"}</strong>
                    </div>
                  </div>

                  <div className="verification-evidence">
                    <span>Resume Evidence</span>
                    <p>
                      {typeof skill.evidence === "string"
                        ? skill.evidence
                        : skill.evidence
                          ? JSON.stringify(skill.evidence)
                          : "No evidence available"}
                    </p>
                  </div>

                  <div className="verification-form">
                    <label htmlFor={`proficiency-${skill.id}`}>
                      Your Proficiency
                    </label>

                    <select
                      id={`proficiency-${skill.id}`}
                      value={proficiencies[skill.name] || ""}
                      onChange={(event) =>
                        setProficiencies((previous) => ({
                          ...previous,
                          [skill.name]: event.target.value,
                        }))
                      }
                    >
                      <option value="">Select your proficiency</option>
                      <option value="Beginner">Beginner</option>
                      <option value="Intermediate">Intermediate</option>
                      <option value="Advanced">Advanced</option>
                      <option value="Expert">Expert</option>
                    </select>

                    <label htmlFor={`evidence-${skill.id}`}>
                      Your Practical Experience
                    </label>

                    <textarea
                      id={`evidence-${skill.id}`}
                      placeholder="Describe a project, task, or practical experience..."
                      value={evidence[skill.name] || ""}
                      onChange={(event) =>
                        setEvidence((previous) => ({
                          ...previous,
                          [skill.name]: event.target.value,
                        }))
                      }
                    />

                    <div className="verification-actions">
                      <button
                        className="confirm-button"
                        onClick={() => handleSave(skill, true)}
                        disabled={
                          saving === skill.name ||
                          !proficiencies[skill.name]
                        }
                      >
                        {saving === skill.name
                          ? "Saving..."
                          : isConfirmed
                            ? "Update Confirmation"
                            : "Confirm Skill"}
                      </button>

                      <button
                        className="unconfirm-button"
                        onClick={() => handleSave(skill, false)}
                        disabled={saving === skill.name}
                      >
                        Not Confirmed
                      </button>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        </>
      )}

      {!loading &&
        resumeId !== null &&
        skills.length === 0 &&
        !error && (
          <div className="verification-empty">
            <h2>No Extracted Skills Found</h2>
            <p>
              This resume does not currently have extracted skills. Check
              Resume Studio and try refreshing.
            </p>
          </div>
        )}
    </div>
  );
}
