
import { useCallback, useEffect, useState } from "react";

import {
  getCareerRecommendations,
  getCareerSkillGaps,
} from "../services/api";

import type {
  CareerRecommendationsResponse,
  CareerRecommendation,
  CareerSkillGapsResponse,
  CareerSkillGap,
} from "../services/api";

import "./Opportunities.css";

interface Props {
  resumeId: number | null;
}

function Opportunities({ resumeId }: Props) {
  const [data, setData] =
    useState<CareerRecommendationsResponse | null>(null);

  const [gapData, setGapData] =
    useState<CareerSkillGapsResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [expandedCareer, setExpandedCareer] =
    useState<string | null>(null);

 const loadOpportunities = useCallback(async () => {
    if (resumeId === null) {
      setData(null);
      setGapData(null);
      setExpandedCareer(null);
      setError(
        "Upload a resume in Resume Studio, then select it above."
      );
      return;
    }

    try {
      setLoading(true);
      setError("");
      setData(null);
      setGapData(null);

      const [result, gapResult] = await Promise.all([
        getCareerRecommendations(resumeId),
        getCareerSkillGaps(resumeId),
      ]);

      setData(result);
      setGapData(gapResult);

      setExpandedCareer(
        result.career_recommendations[0]?.career_role ?? null
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load career opportunities."
      );
    } finally {
      setLoading(false);
    }
  }, [resumeId]);
  useEffect(() => {
  void loadOpportunities();
}, [loadOpportunities]);

  function getScoreClass(score: number) {
    if (score >= 70) return "op-score-high";
    if (score >= 40) return "op-score-medium";
    return "op-score-low";
  }

  function renderCareerCard(career: CareerRecommendation) {
    const expanded =
      expandedCareer === career.career_role;

    const careerGap: CareerSkillGap | undefined =
      gapData?.career_skill_gap_analysis.find(
        (item) => item.career_role === career.career_role
      );

    return (
      <article
        className="opportunity-card"
        key={career.career_role}
      >
        <button
          type="button"
          className="opportunity-card-header"
          onClick={() =>
            setExpandedCareer(
              expanded ? null : career.career_role
            )
          }
          aria-expanded={expanded}
        >
          <div className="opportunity-card-title">
            <h2>{career.career_role}</h2>
            <span>
              {career.total_matched_skills} matched skills
            </span>
          </div>

          <div className="opportunity-card-score">
            <strong className={getScoreClass(career.match_score)}>
              {career.match_score.toFixed(1)}%
            </strong>
            <span>Career match</span>
          </div>
        </button>

        <div className="opportunity-coverage">
          <div>
            <span>Required skill coverage</span>
            <strong>
              {career.required_skill_coverage_percent.toFixed(1)}%
            </strong>
          </div>

          <div className="opportunity-progress-track">
            <div
              className="opportunity-progress-fill"
              style={{
                width: `${Math.min(
                  100,
                  Math.max(
                    0,
                    career.required_skill_coverage_percent
                  )
                )}%`,
              }}
            />
          </div>
        </div>

        {expanded && (
          <div className="opportunity-details">

            {/* Career readiness */}
            {careerGap && (
              <div className="opportunity-readiness">
                <h3>Career readiness</h3>

                <p>
                  <strong>
                    {careerGap.readiness_level}
                  </strong>
                  {" · "}
                  {careerGap.weighted_match_score.toFixed(1)}%
                  {" readiness score"}
                </p>

                <p>{careerGap.career_explanation}</p>
              </div>
            )}

            {/* Skills awaiting confirmation */}
            {careerGap &&
              careerGap.skills_requiring_verification.length > 0 && (
                <div>
                  <h3>Skills awaiting confirmation</h3>

                  <div className="opportunity-tags">
                    {careerGap.skills_requiring_verification.map(
                      (skill) => (
                        <span
                          className="opportunity-tag improve"
                          key={skill}
                        >
                          {skill}
                        </span>
                      )
                    )}
                  </div>
                </div>
              )}

            {/* Skills already present */}
            <div>
              <h3>Skills you have</h3>

              {career.matched_skills.length > 0 ? (
                <div className="opportunity-tags">
                  {career.matched_skills.map((skill) => (
                    <span
                      className="opportunity-tag matched"
                      key={skill}
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              ) : (
                <p>No matched skills yet.</p>
              )}
            </div>

            {/* Missing skills */}
            <div>
              <h3>Skills to develop</h3>

              {career.missing_skills.length > 0 ? (
                <div className="opportunity-tags">
                  {career.missing_skills.map((skill) => (
                    <span
                      className="opportunity-tag missing"
                      key={skill}
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              ) : (
                <p>No missing skills identified.</p>
              )}
            </div>

            {/* Below-required proficiency */}
            {career.skills_below_requirement.length > 0 && (
              <div>
                <h3>Improve proficiency</h3>

                <div className="opportunity-tags">
                  {career.skills_below_requirement.map(
                    (skill) => (
                      <span
                        className="opportunity-tag improve"
                        key={skill}
                      >
                        {skill}
                      </span>
                    )
                  )}
                </div>
              </div>
            )}

            {/* Priority learning skills */}
            {careerGap &&
              careerGap.priority_skills_to_learn.length > 0 && (
                <div>
                  <h3>Priority skills to learn</h3>

                  <div className="opportunity-tags">
                    {careerGap.priority_skills_to_learn.map(
                      (skill) => (
                        <span
                          className="opportunity-tag missing"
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

  return (
    <main className="opportunities-page">
      <header className="opportunities-header">
        <div>
          <span className="opportunities-eyebrow">
            SKILLGRAPH CAREER DISCOVERY
          </span>

          <h1>Career Opportunities</h1>

          <p>
            Discover career paths that match your skills and
            identify what you need to improve.
          </p>
        </div>

        <button
          type="button"
          className="opportunities-load-button"
          onClick={loadOpportunities}
          disabled={loading}
        >
          {loading
            ? "Analyzing..."
            : "Explore opportunities"}
        </button>
      </header>

      <section className="opportunities-info">
        <strong>Personalized career matches</strong>

        <p>
          These are career-path recommendations based on your
          resume and confirmed skills, not live job vacancies.
        </p>
      </section>

      {error && (
        <div
          className="opportunities-message error"
          role="alert"
        >
          {error}
        </div>
      )}

      {loading && (
        <div className="opportunities-message">
          Analyzing your skills and finding matching career paths...
        </div>
      )}

      {!loading && data && (
        <>
          <section className="opportunities-summary">
            <div>
              <strong>
                {data.career_recommendations.length}
              </strong>
              <span>Career matches</span>
            </div>

            <div>
              <strong>{data.total_resume_skills}</strong>
              <span>Resume skills</span>
            </div>

            <div>
              <strong>{data.total_confirmed_skills}</strong>
              <span>Confirmed skills</span>
            </div>
          </section>

          <section className="opportunities-results">
            <h2>Your recommended career paths</h2>

            {data.career_recommendations.length > 0 ? (
              data.career_recommendations.map(
                renderCareerCard
              )
            ) : (
              <p>
                No career matches are available for this resume yet.
              </p>
            )}
          </section>
        </>
      )}
    </main>
  );
}

export default Opportunities;
