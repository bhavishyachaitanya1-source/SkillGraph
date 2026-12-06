
import { useState } from "react";

import {
  getLearningProgress,
  initializeLearningProgress,
  updateLearningProgress,
  getLearningResources,
} from "../services/api";

import type {
  LearningProgressResponse,
  LearningSkillProgress,
  LearningResourcesResponse,
  LearningResourceStep,
} from "../services/api";

import "./LearningRoadmap.css";

type SkillStatus =
  | "Not Started"
  | "In Progress"
  | "Completed";

interface Props {
  resumeId: number | null;
}

function LearningRoadmap({ resumeId }: Props) {
  const [careerRole, setCareerRole] = useState("AI Engineer");

  const [progress, setProgress] =
    useState<LearningProgressResponse | null>(null);

  const [resources, setResources] =
    useState<LearningResourcesResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [updatingSkill, setUpdatingSkill] = useState("");

  const [hourDrafts, setHourDrafts] = useState<
    Record<string, string>
  >({});

  function validateInputs() {
    if (resumeId === null) {
      setError("Upload a resume in Resume Studio, then select it above.");
      return false;
    }

    if (!careerRole.trim()) {
      setError("Please enter a target career.");
      return false;
    }

    return true;
  }

  async function refreshProgress() {
    const data = await getLearningProgress(
      (resumeId ?? 0),
      careerRole.trim()
    );

    setProgress(data);

    setHourDrafts(
      Object.fromEntries(
        data.skills.map((skill) => [
          skill.skill,
          String(skill.completed_learning_hours),
        ])
      )
    );

    try {
      const resourceData = await getLearningResources(
        (resumeId ?? 0),
        careerRole.trim()
      );

      setResources(resourceData);
    } catch (resourceError) {
      console.error(
        "Unable to load learning resources:",
        resourceError
      );

      setResources(null);
    }

    return data;
  }

  async function loadProgress() {
    if (!validateInputs()) return;

    try {
      setLoading(true);
      setError("");
      setMessage("");

      await refreshProgress();

      setMessage(
        "Learning progress and resources loaded successfully."
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load learning progress."
      );
    } finally {
      setLoading(false);
    }
  }

  async function initializeRoadmap() {
    if (!validateInputs()) return;

    try {
      setLoading(true);
      setError("");
      setMessage("");

      const result = await initializeLearningProgress(
        (resumeId ?? 0),
        careerRole.trim()
      );

      await refreshProgress();

      setMessage(result.message);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to initialize roadmap."
      );
    } finally {
      setLoading(false);
    }
  }

  async function changeSkillStatus(
    skill: LearningSkillProgress,
    status: SkillStatus
  ) {
    try {
      setUpdatingSkill(skill.skill);
      setError("");
      setMessage("");

      let completedHours = skill.completed_learning_hours;

      if (status === "Completed") {
        completedHours = skill.estimated_learning_hours;
      }

      if (status === "Not Started") {
        completedHours = 0;
      }

      await updateLearningProgress(
        (resumeId ?? 0),
        careerRole.trim(),
        skill.skill,
        status,
        completedHours
      );

      await refreshProgress();

      setMessage(`${skill.skill} status updated successfully.`);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to update skill progress."
      );
    } finally {
      setUpdatingSkill("");
    }
  }

  async function saveCompletedHours(
    skill: LearningSkillProgress
  ) {
    const rawHours = hourDrafts[skill.skill];
    const completedHours = Number(rawHours);

    if (
      rawHours === undefined ||
      rawHours.trim() === "" ||
      !Number.isFinite(completedHours) ||
      completedHours < 0 ||
      completedHours > skill.estimated_learning_hours
    ) {
      setError(
        `Enter hours between 0 and ${skill.estimated_learning_hours} for ${skill.skill}.`
      );
      return;
    }

    let status: SkillStatus;

    if (completedHours === 0) {
      status = "Not Started";
    } else if (
      completedHours >= skill.estimated_learning_hours
    ) {
      status = "Completed";
    } else {
      status = "In Progress";
    }

    try {
      setUpdatingSkill(skill.skill);
      setError("");
      setMessage("");

      await updateLearningProgress(
        (resumeId ?? 0),
        careerRole.trim(),
        skill.skill,
        status,
        completedHours
      );

      await refreshProgress();

      setMessage(
        `${skill.skill}: ${completedHours} learning hours saved.`
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to save learning hours."
      );
    } finally {
      setUpdatingSkill("");
    }
  }

  function findResources(
    skillName: string
  ): LearningResourceStep | undefined {
    return resources?.learning_roadmap.learning_steps.find(
      (step) =>
        step.skill.toLowerCase() === skillName.toLowerCase()
    );
  }

  const summary = progress?.summary;

  return (
    <div className="learning-page">

      <header className="learning-heading">
        <div className="learning-heading-content">
          <span className="learning-eyebrow">
            PERSONALIZED CAREER DEVELOPMENT
          </span>

          <h1>My Learning Roadmap</h1>

          <p>
            Turn your career goals into achievable learning milestones.
            Build skills, track your progress and grow with every step.
          </p>
        </div>

        <div className="learning-heading-icon" aria-hidden="true">
          <span>✦</span>
        </div>
      </header>

      <section className="learning-controls">
        <div className="learning-field">
          <label htmlFor="learning-career">Target Career</label>

          <input
            id="learning-career"
            value={careerRole}
            onChange={(event) =>
              setCareerRole(event.target.value)
            }
            placeholder="AI Engineer"
          />
        </div>

        <button
          className="learning-primary-button"
          onClick={initializeRoadmap}
          disabled={loading || updatingSkill !== ""}
        >
          {loading ? "Please wait..." : "Initialize Roadmap"}
        </button>

        <button
          className="learning-secondary-button"
          onClick={loadProgress}
          disabled={loading || updatingSkill !== ""}
        >
          Load Progress
        </button>
      </section>

      {loading && (
        <div className="learning-message">
          <span className="learning-spinner" />
          Loading your learning roadmap and resources...
        </div>
      )}

      {error && (
        <div className="learning-error">
          <strong>Something went wrong</strong>
          <span>{error}</span>
        </div>
      )}

      {message && (
        <div className="learning-success">
          <span>✓</span>
          {message}
        </div>
      )}

      {summary && progress && (
        <>
          <section className="learning-overview">
            <article className="learning-stat-card">
              <div className="learning-stat-top">
                <span>Total Skills</span>
                <span className="learning-stat-icon icon-purple">✦</span>
              </div>
              <strong>{summary.total_skills}</strong>
              <small>Skills in your roadmap</small>
            </article>

            <article className="learning-stat-card">
              <div className="learning-stat-top">
                <span>Completed</span>
                <span className="learning-stat-icon icon-green">✓</span>
              </div>
              <strong className="stat-green">
                {summary.completed_skills}
              </strong>
              <small>Successfully completed</small>
            </article>

            <article className="learning-stat-card">
              <div className="learning-stat-top">
                <span>In Progress</span>
                <span className="learning-stat-icon icon-blue">↗</span>
              </div>
              <strong className="stat-blue">
                {summary.in_progress_skills}
              </strong>
              <small>Currently learning</small>
            </article>

            <article className="learning-stat-card">
              <div className="learning-stat-top">
                <span>Not Started</span>
                <span className="learning-stat-icon icon-orange">○</span>
              </div>
              <strong>
                {summary.not_started_skills}
              </strong>
              <small>Upcoming skills</small>
            </article>
          </section>

          <section className="learning-overview learning-hours-overview">
            <article className="learning-stat-card">
              <div className="learning-stat-top">
                <span>Estimated Hours</span>
                <span className="learning-stat-icon icon-purple">◷</span>
              </div>
              <strong>{summary.total_estimated_hours}h</strong>
              <small>Total learning estimate</small>
            </article>

            <article className="learning-stat-card">
              <div className="learning-stat-top">
                <span>Completed Hours</span>
                <span className="learning-stat-icon icon-green">✓</span>
              </div>
              <strong className="stat-green">
                {summary.completed_learning_hours}h
              </strong>
              <small>Hours you have completed</small>
            </article>

            <article className="learning-stat-card">
              <div className="learning-stat-top">
                <span>Remaining Hours</span>
                <span className="learning-stat-icon icon-blue">◷</span>
              </div>
              <strong>{summary.remaining_learning_hours}h</strong>
              <small>Estimated hours remaining</small>
            </article>
          </section>

          <section className="learning-progress-card">
            <div className="learning-progress-heading">
              <div>
                <span className="learning-eyebrow">
                  CAREER DEVELOPMENT
                </span>

                <h2>Overall Learning Progress</h2>

                <p>Your journey towards {careerRole}.</p>
              </div>

              <strong>
                {summary.progress_percentage.toFixed(2)}%
              </strong>
            </div>

            <div
              className="learning-progress-track"
              role="progressbar"
              aria-label="Overall learning progress"
              aria-valuenow={Math.min(
                100,
                Math.max(0, summary.progress_percentage)
              )}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <div
                className="learning-progress-fill"
                style={{
                  width: `${Math.min(
                    100,
                    Math.max(0, summary.progress_percentage)
                  )}%`,
                }}
              />
            </div>

            <div className="learning-progress-footer">
              <span>
                <strong>{summary.completed_learning_hours}h</strong>
                {" "}completed
              </span>

              <span>
                {summary.total_estimated_hours}h estimated
              </span>
            </div>
          </section>

          <section className="learning-skills-section">
            <div className="learning-section-heading">
              <div>
                <span className="learning-eyebrow">
                  YOUR PERSONALIZED PLAN
                </span>

                <h2>Your Learning Steps</h2>

                <p>
                  Track your study hours, update your skill status
                  and explore curated learning resources.
                </p>
              </div>

              <span className="learning-step-count">
                {progress.skills.length} Learning Steps
              </span>
            </div>

            {progress.skills.length === 0 ? (
              <div className="learning-empty">
                <h3>No learning steps found</h3>
                <p>
                  Initialize your roadmap to generate learning steps.
                </p>
              </div>
            ) : (
              <div className="learning-skill-list">
                {progress.skills.map((skill) => {
                  const percentage =
                    skill.estimated_learning_hours > 0
                      ? Math.min(
                          100,
                          Math.max(
                            0,
                            (skill.completed_learning_hours /
                              skill.estimated_learning_hours) *
                              100
                          )
                        )
                      : 0;

                  const isUpdating =
                    updatingSkill === skill.skill;

                  const resourceStep = findResources(skill.skill);

                  return (
                    <article
                      className="learning-skill-card"
                      key={skill.skill}
                    >
                      <div className="learning-step-number">
                        {String(skill.step).padStart(2, "0")}
                      </div>

                      <div className="learning-skill-details">
                        <div className="learning-skill-title-row">
                          <h3>{skill.skill}</h3>

                          <span
                            className={`learning-status ${
                              skill.status === "Completed"
                                ? "status-completed"
                                : skill.status === "In Progress"
                                  ? "status-progress"
                                  : "status-not-started"
                            }`}
                          >
                            {skill.status}
                          </span>
                        </div>

                        <p className="learning-hours-label">
                          {skill.completed_learning_hours} of{" "}
                          {skill.estimated_learning_hours} learning hours completed
                        </p>

                        <div className="learning-mini-track">
                          <div
                            className="learning-mini-fill"
                            style={{
                              width: `${percentage}%`,
                            }}
                          />
                        </div>

                        <span className="learning-skill-percentage">
                          {percentage.toFixed(0)}% complete
                        </span>

                        <div className="learning-hours-editor">
                          <div className="learning-field">
                            <label htmlFor={`hours-${skill.step}`}>
                              Completed learning hours
                            </label>

                            <input
                              id={`hours-${skill.step}`}
                              type="number"
                              min="0"
                              max={skill.estimated_learning_hours}
                              step="0.5"
                              value={
                                hourDrafts[skill.skill] ??
                                String(skill.completed_learning_hours)
                              }
                              disabled={isUpdating}
                              onChange={(event) =>
                                setHourDrafts((previous) => ({
                                  ...previous,
                                  [skill.skill]: event.target.value,
                                }))
                              }
                            />
                          </div>

                          <button
                            className="learning-save-button"
                            disabled={isUpdating}
                            onClick={() =>
                              saveCompletedHours(skill)
                            }
                          >
                            {isUpdating ? "Saving..." : "Save Hours"}
                          </button>
                        </div>

                        <div className="learning-resources">
                          <div className="learning-resources-heading">
                            <span className="learning-resource-icon">
                              ♧
                            </span>

                            <div>
                              <h4>Recommended Learning Resources</h4>
                              <p>
                                Curated materials to help you master this skill.
                              </p>
                            </div>
                          </div>

                          {resourceStep ? (
                            <>
                              <p className="learning-reason">
                                <strong>Why this skill?</strong>{" "}
                                {resourceStep.learning_reason}
                              </p>

                              {resourceStep.prerequisites.length > 0 && (
                                <p className="learning-prerequisites">
                                  <strong>Prerequisites:</strong>{" "}
                                  {resourceStep.prerequisites.join(", ")}
                                </p>
                              )}

                              {resourceStep.recommended_resources.length > 0 ? (
                                <div className="learning-resource-grid">
                                  {resourceStep.recommended_resources.map(
                                    (resource, index) => (
                                      <div
                                        className="learning-resource-card"
                                        key={`${resource.title}-${index}`}
                                      >
                                        <div className="learning-resource-card-top">
                                          <span className="learning-resource-book">
                                            ↗
                                          </span>

                                          <span className="learning-resource-type">
                                            {resource.type}
                                          </span>
                                        </div>

                                        <h5>{resource.title}</h5>

                                        <p className="learning-resource-platform">
                                          {resource.platform}
                                        </p>

                                        <div className="learning-resource-footer">
                                          <span
                                            className={`learning-cost ${
                                              resource.cost
                                                .toLowerCase()
                                                .includes("free")
                                                ? "cost-free"
                                                : "cost-paid"
                                            }`}
                                          >
                                            {resource.cost}
                                          </span>

                                          <a
                                            href={resource.url}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="learning-resource-link"
                                          >
                                            Open Resource <span>↗</span>
                                          </a>
                                        </div>
                                      </div>
                                    )
                                  )}
                                </div>
                              ) : (
                                <p className="learning-no-resources">
                                  No curated resources are available for this skill yet.
                                </p>
                              )}
                            </>
                          ) : (
                            <p className="learning-no-resources">
                              Resources are not available for this skill.
                              Try loading your roadmap again.
                            </p>
                          )}
                        </div>
                      </div>

                      <div className="learning-skill-actions">
                        <label htmlFor={`status-${skill.step}`}>
                          Update status
                        </label>

                        <select
                          id={`status-${skill.step}`}
                          value={skill.status}
                          disabled={isUpdating}
                          onChange={(event) =>
                            changeSkillStatus(
                              skill,
                              event.target.value as SkillStatus
                            )
                          }
                        >
                          <option value="Not Started">
                            Not Started
                          </option>

                          <option value="In Progress">
                            In Progress
                          </option>

                          <option value="Completed">
                            Completed
                          </option>
                        </select>
                      </div>
                    </article>
                  );
                })}
              </div>
            )}
          </section>
        </>
      )}

      {!progress && !loading && (
        <section className="learning-empty">
          <div className="learning-empty-icon">✦</div>
          <h3>Your learning dashboard is ready</h3>

          <p>
            Load your existing roadmap or initialize a new one
            to view your learning progress.
          </p>
        </section>
      )}
    </div>
  );
}

export default LearningRoadmap;
