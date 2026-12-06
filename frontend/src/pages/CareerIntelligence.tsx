
import { useState } from "react";

import {
  getCareerRecommendations,
  getCareerSkillGaps,
} from "../services/api";

import type {
  CareerRecommendationsResponse,
  CareerSkillGapsResponse,
  CareerSkillGap,
  MatchedSkillGap,
} from "../services/api";

import "./CareerIntelligence.css";

interface Props {
  resumeId: number | null;
}

function CareerIntelligence({ resumeId }: Props) {

  const [recommendations, setRecommendations] =
    useState<CareerRecommendationsResponse | null>(null);

  const [skillGaps, setSkillGaps] =
    useState<CareerSkillGapsResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [expandedCareer, setExpandedCareer] =
    useState<string | null>("Python Developer");

  // ---------------------------------
  // LOAD CAREER INTELLIGENCE
  // ---------------------------------

  async function loadCareerIntelligence() {
    if (resumeId === null) {
      setError("Upload a resume in Resume Studio, then select it above.");
      return;
    }
    const id = resumeId;

    try {
      setLoading(true);
      setError("");

      setRecommendations(null);
      setSkillGaps(null);

      const [recommendationData, gapData] = await Promise.all([
        getCareerRecommendations(id),
        getCareerSkillGaps(id),
      ]);

      setRecommendations(recommendationData);
      setSkillGaps(gapData);

      setExpandedCareer(
        recommendationData.career_recommendations[0]?.career_role ?? null
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load career intelligence."
      );
    } finally {
      setLoading(false);
    }
  }

  // ---------------------------------
  // DISPLAY HELPERS
  // ---------------------------------

  function getScoreClass(score: number) {
    if (score >= 70) return "score-high";
    if (score >= 40) return "score-medium";
    return "score-low";
  }

  function getReadinessClass(level: string) {
    switch (level?.toLowerCase()) {
      case "advanced":
        return "readiness-advanced";

      case "intermediate":
        return "readiness-intermediate";

      case "developing":
        return "readiness-developing";

      default:
        return "readiness-beginner";
    }
  }

  function getEvidenceClass(level: string) {
    switch (level?.toLowerCase()) {
      case "demonstrated":
        return "evidence-demonstrated";

      case "listed":
        return "evidence-listed";

      default:
        return "evidence-unclear";
    }
  }

  function getImportanceClass(level: string) {
    switch (level?.toLowerCase()) {
      case "critical":
        return "importance-critical";

      case "important":
        return "importance-important";

      default:
        return "importance-supporting";
    }
  }

  function getSkillStatusClass(status: string) {
    switch (status?.toLowerCase()) {
      case "meets requirement":
        return "score-high";

      case "below required proficiency":
        return "score-medium";

      default:
        return "score-low";
    }
  }

  function getCareerGap(role: string): CareerSkillGap | undefined {
    return skillGaps?.career_skill_gap_analysis.find(
      (item) => item.career_role === role
    );
  }

  // ---------------------------------
  // SKILL DETAIL
  // ---------------------------------

  function renderSkillDetail(skill: MatchedSkillGap) {
    return (
      <div className="ci-gap-skill ci-evidence-skill" key={skill.skill}>
        <div className="ci-skill-detail-content">

          <div className="ci-skill-title-row">
            <strong>{skill.skill}</strong>

            <span
              className={`ci-info-label ${getSkillStatusClass(
                skill.status
              )}`}
            >
             {skill.status === "Meets Requirement"
  ? "Self-reported proficiency meets requirement"
  : skill.status}
            </span>
          </div>

          <div className="ci-skill-metrics">
            <span>
              Proficiency match:{" "}
              <strong>{skill.skill_match_score}%</strong>
            </span>

            <span>
              Resume evidence:{" "}
              <strong>{skill.confidence_score}%</strong>
            </span>
          </div>

          <div className="ci-progress-track ci-small-progress">
            <div
              className="ci-progress-fill"
              style={{
                width: `${Math.min(
                  100,
                  Math.max(0, skill.skill_match_score)
                )}%`,
              }}
            />
          </div>

          <div className="ci-proficiency-details">
            <span>
              Required: {skill.required_proficiency}
            </span>

            <span>
              Your level: {skill.user_proficiency ?? "Not confirmed"}
            </span>
          </div>

       {skill.user_evidence && (
  <div className="ci-user-evidence">
    <strong>Your practical evidence:</strong>
    <p>{skill.user_evidence}</p>
  </div>
)}

          <div className="ci-label-row">
            <span
              className={`ci-info-label ${getEvidenceClass(
                skill.evidence_level
              )}`}
            >
              {skill.evidence_level}
            </span>

            <span
              className={`ci-info-label ${getImportanceClass(
                skill.importance_level
              )}`}
            >
              {skill.importance_level}
            </span>
          </div>

          <small className="ci-validation-note">
            {skill.independent_validation_status}
          </small>

        </div>
      </div>
    );
  }

  // ---------------------------------
  // PAGE
  // ---------------------------------

  return (
    <div className="career-intelligence-page">

      {/* HEADER */}

      <section className="ci-header">
        <div>
          <span className="ci-eyebrow">
            SKILLGRAPH CAREER ENGINE
          </span>

          <h1>Career Intelligence</h1>

          <p>
            Discover your career matches, evaluate your skill
            proficiency, and find the next skills to develop.
          </p>
        </div>
      </section>

      {/* SEARCH */}

      <section className="ci-search-panel">
        <button
          onClick={loadCareerIntelligence}
          disabled={loading}
        >
          {loading ? "Analyzing..." : "Analyze my career"}
        </button>
      </section>

      {/* ERROR */}

      {error && (
        <div className="ci-error" role="alert">
          {error}
        </div>
      )}

      {/* LOADING */}

      {loading && (
        <div className="ci-loading">
          Analyzing your resume, confirmed skills, and career opportunities...
        </div>
      )}

      {/* RESULTS */}

      {recommendations && skillGaps && (
        <>

          {/* SUMMARY */}

          <section className="ci-summary-grid">

            <article className="ci-summary-card">
              <span>Total resume skills</span>

              <strong>
                {recommendations.total_resume_skills}
              </strong>

              <small>
                Skills identified in your resume
              </small>
            </article>

            <article className="ci-summary-card">
              <span>Confirmed skills</span>

              <strong>
                {recommendations.total_confirmed_skills}
              </strong>

              <small>
                Self-confirmed proficiency records
              </small>
            </article>

            <article className="ci-summary-card">
              <span>Career paths analyzed</span>

              <strong>
                {recommendations.career_recommendations.length}
              </strong>

              <small>
                Career roles compared
              </small>
            </article>

          </section>

          {/* CAREER RECOMMENDATIONS */}

          <section className="ci-section">

            <div className="ci-section-heading">
              <div>
                <h2>Career recommendations</h2>

                <p>
                  Ranked using the shared weighted career-matching
                  algorithm.
                </p>
              </div>
            </div>

            <div className="ci-career-grid">

              {recommendations.career_recommendations.map(
                (career, index) => {
                  const gap = getCareerGap(career.career_role);
                  const gnnExperimental = (
                    career as typeof career & {
                      gnn_experimental?: {
                        available?: boolean;
                        reason?: string;
                      };
                    }
                  ).gnn_experimental;

                  return (
                    <article
                      className="ci-career-card"
                      key={career.career_role}
                    >

                      <div className="ci-card-top">
                        <span className="ci-rank">
                          #{index + 1}
                        </span>

                        <span
                          className={`ci-score ${getScoreClass(
                            career.match_score
                          )}`}
                        >
                          {career.match_score}%
                        </span>
                      </div>

                      <h3>{career.career_role}</h3>

                      <p className="ci-match-label">
                        Weighted career match
                      </p>

                      <div className="ci-progress-track">
                        <div
                          className="ci-progress-fill"
                          style={{
                            width: `${Math.min(
                              100,
                              Math.max(0, career.match_score)
                            )}%`,
                          }}
                        />
                      </div>

                      {/* CORRECTED SKILL COUNTS */}

                      <div className="ci-skill-counts">
                        <span>
                          Skills found: {career.total_matched_skills}
                        </span>

                        <span>
                          Missing: {career.total_missing_skills}
                        </span>
                      </div>
                      <div className="ci-skill-counts">
  <span>
    Required skill coverage: {career.required_skill_coverage_percent}%
  </span>
  <span>
    Present: {career.required_skills_present} / {career.total_required_skills}
  </span>
</div>

                      <div className="ci-skill-counts">
                        <span>
                         Self-reported proficiency meets requirements:
                          {career.skills_meeting_requirement.length}
                        </span>

                        <span>
                       Below required proficiency:
                          {career.skills_below_requirement.length}
                        </span>
                      </div>

                      {/* EXPERIMENTAL GNN SIGNAL */}

                      <div className="ci-skill-counts">
                        <span>
                          Experimental GNN:
                          {gnnExperimental?.available
                            ? " Available"
                            : " Unavailable"}
                        </span>

                        <span>
                          Production ready: No
                        </span>
                      </div>

                      {!gnnExperimental?.available && (
                        <p className="ci-match-label">
                          {gnnExperimental?.reason ??
                            "Experimental GNN predictions are not available."}
                        </p>
                      )}


                      {/* READINESS */}

                      {gap && (
                        <div className="ci-readiness-row">
                          <span>Readiness estimate</span>

                          <span
                            className={`ci-readiness ${getReadinessClass(
                              gap.readiness_level
                            )}`}
                          >
                            {gap.readiness_level}
                          </span>
                        </div>
                      )}

                      {/* EXPLANATION */}

                      {gap && (
                        <div className="ci-explanation">
                          <h4>Why this career?</h4>

                          <p>
                            {gap.career_explanation}
                          </p>
                        </div>
                      )}

                      {/* SKILLS FOUND */}

                      <div className="ci-skill-group">
                        <h4>Skills found</h4>

                        <div className="ci-tags">
                          {career.matched_skills.map((skill) => (
                            <span
                              className="ci-tag matched"
                              key={skill}
                            >
                              {skill}
                            </span>
                          ))}

                          {career.matched_skills.length === 0 && (
                            <small>
                              No matching skills found yet.
                            </small>
                          )}
                        </div>
                      </div>

                      {/* MISSING SKILLS */}

                      <div className="ci-skill-group">
                        <h4>Missing skills</h4>

                        <div className="ci-tags">
                          {career.missing_skills.map((skill) => (
                            <span
                              className="ci-tag missing"
                              key={skill}
                            >
                              {skill}
                            </span>
                          ))}

                          {career.missing_skills.length === 0 && (
                            <small>
                              No missing skills identified.
                            </small>
                          )}
                        </div>
                      </div>

                      {/* EXPAND DETAILS */}

                      <button
                        className="ci-details-button"
                        aria-expanded={
                          expandedCareer === career.career_role
                        }
                        onClick={() =>
                          setExpandedCareer(
                            expandedCareer === career.career_role
                              ? null
                              : career.career_role
                          )
                        }
                      >
                        {expandedCareer === career.career_role
                          ? "Hide skill analysis"
                          : "View skill analysis"}
                      </button>

                    </article>
                  );
                }
              )}

            </div>
          </section>

          {/* DETAILED SKILL GAP ANALYSIS */}

          <section className="ci-section">

            <div className="ci-section-heading">
              <div>
                <h2>Detailed skill gap analysis</h2>

                <p>
                  Explore skill evidence, proficiency requirements,
                  and learning priorities for every career.
                </p>
              </div>
            </div>

            {skillGaps.career_skill_gap_analysis.map(
              (career) => {
                const isExpanded =
                  expandedCareer === career.career_role;

                const belowRequirementCount =
                  career.skills_below_required_proficiency.length;

                const meetsRequirementCount =
                  career.matched_skills.filter(
                    (skill) =>
                      skill.status === "Meets Requirement"
                  ).length;

                return (
                  <article
                    className="ci-gap-card"
                    key={career.career_role}
                  >

                    {/* CAREER HEADER */}

                    <button
                      className="ci-gap-toggle"
                      aria-expanded={isExpanded}
                      onClick={() =>
                        setExpandedCareer(
                          isExpanded ? null : career.career_role
                        )
                      }
                    >
                      <div>
                        <h3>{career.career_role}</h3>

                        <small>
  {career.required_skills_present} of{" "}
  {career.total_required_skills} required skills present
  {" · "}
  {career.required_skill_coverage_percent}% coverage
  {" · "}
  {meetsRequirementCount} meet requirements
</small>
                      </div>

                      <div className="ci-gap-toggle-right">
                        <strong>
                          {career.weighted_match_score}%
                        </strong>

                        <span>
                          {isExpanded ? "−" : "+"}
                        </span>
                      </div>
                    </button>

                    {/* SCORE */}

                    <div className="ci-progress-track">
                      <div
                        className="ci-progress-fill"
                        style={{
                          width: `${Math.min(
                            100,
                            Math.max(0, career.weighted_match_score)
                          )}%`,
                        }}
                      />
                    </div>

                    {/* READINESS */}

                    <div className="ci-readiness-row">
                      <span>Career readiness estimate</span>

                      <span
                        className={`ci-readiness ${getReadinessClass(
                          career.readiness_level
                        )}`}
                      >
                        {career.readiness_level}
                      </span>
                    </div>

                    {/* EXPANDED DETAILS */}

                    {isExpanded && (
                      <div className="ci-gap-content">

                        {/* EXPLANATION */}

                        <div className="ci-explanation">
                          <h4>Career assessment</h4>

                          <p>
                            {career.career_explanation}
                          </p>
                        </div>

                        {/* REQUIREMENT SUMMARY */}

                        <div className="ci-skill-counts">
                          <span>
                         Self-reported proficiency meets requirements: {meetsRequirementCount}
                          </span>

                          <span>
                           Below required proficiency: {belowRequirementCount}
                          </span>

                          <span>
                            Missing: {career.missing_skills.length}
                          </span>
                        </div>

                        {/* SKILL COLUMNS */}

                        <div className="ci-gap-columns">

                          {/* AVAILABLE SKILLS */}

                          <div>
                            <h4>
                              Skills found ({career.matched_skills.length})
                            </h4>

                            {career.matched_skills.map((skill) =>
                              renderSkillDetail(skill)
                            )}

                            {career.matched_skills.length === 0 && (
                              <p className="ci-no-gaps">
                                No matched skills identified.
                              </p>
                            )}
                          </div>

                          {/* MISSING SKILLS */}

                          <div>
                            <h4>
                              Missing skills ({career.missing_skills.length})
                            </h4>

                            {career.missing_skills.map((skill) => (
                              <div
                                className="ci-gap-skill"
                                key={skill.skill}
                              >
                                <div>
                                  <strong>{skill.skill}</strong>

                                  <small>
                                    Required proficiency:{" "}
                                    {skill.required_proficiency}
                                  </small>

                                  <small>
                                    Importance: {skill.importance}
                                  </small>

                                  <div className="ci-label-row">
                                    <span
                                      className={`ci-info-label ${getImportanceClass(
                                        skill.importance_level
                                      )}`}
                                    >
                                      {skill.importance_level}
                                    </span>
                                  </div>
                                </div>

                                <span className="ci-missing">
                                  Missing
                                </span>
                              </div>
                            ))}

                            {career.missing_skills.length === 0 && (
                              <p className="ci-no-gaps">
                                No missing skills identified.
                              </p>
                            )}
                          </div>

                        </div>

                        {/* BELOW REQUIRED PROFICIENCY */}

                        {belowRequirementCount > 0 && (
                          <div className="ci-priority">
                            <h4>
                              Skills below required proficiency
                            </h4>

                            <p>
                              These skills are present, but your
                              selected proficiency is below the
                              career requirement.
                            </p>

                            <div className="ci-tags">
                              {career.skills_below_required_proficiency.map(
                                (skill) => (
                                  <span
                                    className="ci-tag priority"
                                    key={skill}
                                  >
                                    {skill}
                                  </span>
                                )
                              )}
                            </div>
                          </div>
                        )}

                        {/* VERIFICATION */}

                        {career.skills_requiring_verification.length > 0 && (
                          <div className="ci-priority">
                            <h4>
                              Skills requiring verification
                            </h4>

                            <div className="ci-tags">
                              {career.skills_requiring_verification.map(
                                (skill) => (
                                  <span
                                    className="ci-tag priority"
                                    key={skill}
                                  >
                                    {skill}
                                  </span>
                                )
                              )}
                            </div>
                          </div>
                        )}

                        {/* PRIORITY LEARNING */}

                        {career.priority_skills_to_learn.length > 0 && (
                          <div className="ci-priority">
                            <h4>
                              Priority skills to learn
                            </h4>

                            <div className="ci-tags">
                              {career.priority_skills_to_learn.map(
                                (skill) => (
                                  <span
                                    className="ci-tag priority"
                                    key={skill}
                                  >
                                    {skill}
                                  </span>
                                )
                              )}
                            </div>
                          </div>
                        )}

                      </div>
                    )}

                  </article>
                );
              }
            )}

          </section>

          {/* DISCLAIMER */}

          <p className="ci-disclaimer">
            Career match scores are calculated using resume evidence,
            selected skill proficiency, and career skill importance.
            Self-confirmed skills are not independently certified.
            Readiness levels are estimates, not guarantees of
            professional competence or employment outcomes.
          </p>

        </>
      )}

    </div>
  );
}

export default CareerIntelligence;
