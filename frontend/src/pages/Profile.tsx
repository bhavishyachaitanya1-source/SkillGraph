
import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import {
  createProfile,
  getProfiles,
  updateProfile,
} from "../services/api";

import type { UserProfile } from "../services/api";

import "./Profile.css";

type SkillInput = {
  name: string;
  proficiency: string;
};

export default function Profile() {
  // Profile form state
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [education, setEducation] = useState("B.Tech");
  const [branch, setBranch] = useState("CSE (AI)");
  const [graduationYear, setGraduationYear] = useState(2027);
  const [targetRole, setTargetRole] = useState("AI Engineer");

  const [skills, setSkills] = useState<SkillInput[]>([
    { name: "", proficiency: "Beginner" },
  ]);

  // Application state
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  // Edit mode state
  const [editingProfileId, setEditingProfileId] =
    useState<number | null>(null);

  // Saved profiles state
  const [profiles, setProfiles] = useState<UserProfile[]>([]);
  const [profilesLoading, setProfilesLoading] = useState(true);
  const [profilesError, setProfilesError] = useState("");

  // Reset form fields
  function resetFormFields() {
    setFullName("");
    setEmail("");
    setEducation("B.Tech");
    setBranch("CSE (AI)");
    setGraduationYear(2027);
    setTargetRole("AI Engineer");
    setSkills([{ name: "", proficiency: "Beginner" }]);
  }

  // Load profiles from backend
  async function loadProfiles() {
    setProfilesLoading(true);
    setProfilesError("");

    try {
      const data = await getProfiles();
      setProfiles(data.profiles);
    } catch (err) {
      setProfilesError(
        err instanceof Error
          ? err.message
          : "Unable to load profiles."
      );
    } finally {
      setProfilesLoading(false);
    }
  }

  useEffect(() => {
    loadProfiles();
  }, []);

  // Add a new skill
  function addSkill() {
    setSkills((currentSkills) => [
      ...currentSkills,
      { name: "", proficiency: "Beginner" },
    ]);
  }

  // Update a skill
  function updateSkill(
    index: number,
    field: keyof SkillInput,
    value: string
  ) {
    setSkills((currentSkills) =>
      currentSkills.map((skill, i) =>
        i === index
          ? { ...skill, [field]: value }
          : skill
      )
    );
  }

  // Remove a skill
  function removeSkill(index: number) {
    setSkills((currentSkills) =>
      currentSkills.filter((_, i) => i !== index)
    );
  }

  // Load selected profile into form
  function handleEdit(profile: UserProfile) {
    setEditingProfileId(profile.id);

    setFullName(profile.full_name);
    setEmail(profile.email);
    setEducation(profile.education);
    setBranch(profile.branch);
    setGraduationYear(profile.graduation_year);
    setTargetRole(profile.target_role || "");

    setSkills(
      profile.skills.length > 0
        ? profile.skills.map((skill) => ({
            name: skill.name,
            proficiency: skill.proficiency,
          }))
        : [{ name: "", proficiency: "Beginner" }]
    );

    setMessage("");
    setError("");

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }

  // Cancel editing
  function cancelEdit() {
    setEditingProfileId(null);
    resetFormFields();
    setMessage("");
    setError("");
  }

  // Create or update profile
  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    setLoading(true);
    setMessage("");
    setError("");

    const isEditing = editingProfileId !== null;

    try {
      const skillList = skills
        .filter((skill) => skill.name.trim() !== "")
        .map((skill) => ({
          name: skill.name.trim(),
          proficiency: skill.proficiency,
        }));

      const profileData = {
        full_name: fullName.trim(),
        email: email.trim(),
        education,
        branch,
        graduation_year: graduationYear,
        target_role: targetRole.trim() || undefined,
        skills: skillList,
      };

      const result = isEditing
        ? await updateProfile(
            editingProfileId,
            profileData
          )
        : await createProfile(profileData);

      setMessage(
        result.message ||
          (isEditing
            ? "Profile updated successfully!"
            : "Profile created successfully!")
      );

      setEditingProfileId(null);
      resetFormFields();

      await loadProfiles();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="profile-page">

      {/* CREATE / EDIT PROFILE FORM */}

      <div className="profile-card">

        <h1>
          {editingProfileId !== null
            ? "Edit SkillGraph Profile"
            : "Create Your SkillGraph Profile"}
        </h1>

        <p className="profile-description">
          Tell us about your education, skills and career goals.
        </p>

        <form
          className="profile-form"
          onSubmit={handleSubmit}
        >

          {/* Full Name */}

          <div className="profile-field">
            <label>Full Name</label>

            <input
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Enter your full name"
              required
            />
          </div>

          {/* Email */}

          <div className="profile-field">
            <label>Email</label>

            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              required
            />
          </div>

          {/* Education */}

          <div className="profile-field">
            <label>Education</label>

            <input
              type="text"
              value={education}
              onChange={(e) => setEducation(e.target.value)}
              placeholder="B.Tech"
              required
            />
          </div>

          {/* Branch */}

          <div className="profile-field">
            <label>Branch</label>

            <input
              type="text"
              value={branch}
              onChange={(e) => setBranch(e.target.value)}
              placeholder="CSE (AI)"
              required
            />
          </div>

          {/* Graduation Year */}

          <div className="profile-field">
            <label>Graduation Year</label>

            <input
              type="number"
              value={graduationYear}
              onChange={(e) =>
                setGraduationYear(Number(e.target.value))
              }
              min="2000"
              max="2100"
              required
            />
          </div>

          {/* Target Career Role */}

          <div className="profile-field">
            <label>Target Career Role</label>

            <input
              type="text"
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
              placeholder="AI Engineer"
            />
          </div>

          {/* Skills and Proficiency */}

          <div className="profile-field">
            <label>Skills and Proficiency</label>

            {skills.map((skill, index) => (
              <div className="skill-row" key={index}>

                <input
                  type="text"
                  value={skill.name}
                  onChange={(e) =>
                    updateSkill(
                      index,
                      "name",
                      e.target.value
                    )
                  }
                  placeholder="Enter skill (e.g. Python)"
                />

                <select
                  value={skill.proficiency}
                  onChange={(e) =>
                    updateSkill(
                      index,
                      "proficiency",
                      e.target.value
                    )
                  }
                >
                  <option value="Beginner">Beginner</option>
                  <option value="Intermediate">Intermediate</option>
                  <option value="Advanced">Advanced</option>
                  <option value="Expert">Expert</option>
                </select>

                <button
                  type="button"
                  className="remove-skill"
                  onClick={() => removeSkill(index)}
                  disabled={skills.length === 1}
                >
                  Remove
                </button>

              </div>
            ))}

            <button
              type="button"
              className="add-skill"
              onClick={addSkill}
            >
              + Add Another Skill
            </button>
          </div>

          {/* SUCCESS MESSAGE */}

          {message && (
            <p className="success-message">
              {message}
            </p>
          )}

          {/* ERROR MESSAGE */}

          {error && (
            <p className="error-message">
              {error}
            </p>
          )}

          {/* SUBMIT BUTTON - MUST BE INSIDE FORM */}

          <button
            className="profile-submit"
            type="submit"
            disabled={loading}
          >
            {loading
              ? isEditingLabel(editingProfileId)
              : editingProfileId !== null
                ? "Save Changes"
                : "Create My Profile"}
          </button>

          {/* CANCEL EDITING BUTTON */}

          {editingProfileId !== null && (
            <button
              type="button"
              className="cancel-edit"
              onClick={cancelEdit}
              disabled={loading}
            >
              Cancel Editing
            </button>
          )}

        </form>
      </div>

      {/* SAVED PROFILES SECTION */}

      <div className="profile-card">

        <h2>Saved SkillGraph Profiles</h2>

        {profilesLoading && (
          <p>Loading profiles...</p>
        )}

        {profilesError && (
          <p className="error-message">
            {profilesError}
          </p>
        )}

        {!profilesLoading &&
          !profilesError &&
          profiles.length === 0 && (
            <p>No profiles found. Create your first profile.</p>
          )}

        {profiles.map((profile) => (
          <div
            key={profile.id}
            className="saved-profile"
          >

            <h3>{profile.full_name}</h3>

            <p>Email: {profile.email}</p>

            <p>Education: {profile.education}</p>

            <p>Branch: {profile.branch}</p>

            <p>
              Graduation Year: {profile.graduation_year}
            </p>

            <p>
              Target Role: {profile.target_role || "Not specified"}
            </p>

            {/* Saved Skills */}

            <div className="saved-skills">

              <strong>Skills:</strong>

              {profile.skills.length === 0 ? (
                <p>No skills added</p>
              ) : (
                profile.skills.map((skill, index) => (
                  <div
                    className="saved-skill-item"
                    key={index}
                  >
                    <span>{skill.name}</span>

                    <span className="skill-proficiency">
                      {skill.proficiency}
                    </span>
                  </div>
                ))
              )}

            </div>

            {/* EDIT PROFILE BUTTON */}

            <button
              type="button"
              className="edit-profile"
              onClick={() => handleEdit(profile)}
            >
              Edit Profile
            </button>

          </div>
        ))}

      </div>

    </div>
  );
}

// Loading button label
function isEditingLabel(profileId: number | null) {
  return profileId !== null
    ? "Saving Changes..."
    : "Creating Profile...";
}
