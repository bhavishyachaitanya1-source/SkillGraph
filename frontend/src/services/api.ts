
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8001";

export interface SkillGraphNode {
  id: string;
  type: string;
  name: string;
  category?: string;
  parent_skill?: string;
}

export interface SkillGraphEdge {
  source: string;
  target: string;
  relationship: string;
  required_proficiency?: string;
  confidence?: number;
  confidence_level?: string;
  relationship_source?: string;
  verified?: boolean;
}

export interface PersonalSkillGraphResponse {
  resume_id: number;
  graph: {
    categories: Record<string, string[]>;
    skills: Record<string, {
      category: string;
      sub_skills: string[];
      career_roles: string[];
    }>;
    career_roles: Record<string, unknown>;
    career_skill_relationships: Record<string, unknown>;
    nodes: SkillGraphNode[];
    edges: SkillGraphEdge[];
  };
  resume_skill_mapping: {
  matched_skills: Array<{
  name: string;
  category: string;
  parent_skill: string | null;
  career_roles: string[];
  evidence_type: string;
  confidence_score: number;
  proficiency: string | null;
}>;
  unmatched_skills: string[];
    total_matched: number;
    total_unmatched: number;
    total_saved: number;
    resume_id: number;
  };
  verifications: Array<{
    skill_name: string;
    is_confirmed: boolean;
    proficiency: string | null;
    evidence: string | null;
    verification_status: string;
  }>;
  summary: {
    total_saved: number;
    total_matched: number;
    total_unmatched: number;
    total_confirmed: number;
  };
}


// -----------------------------
// DASHBOARD TYPES
// -----------------------------

export interface DashboardData {
  platform: string;
  message: string;
  modules: string[];
  profile_completed: boolean;
}

// -----------------------------
// PROFILE TYPES
// -----------------------------

export interface SkillInput {
  name: string;
  proficiency: string;
}

export interface ProfileInput {
  full_name: string;
  email: string;
  education: string;
  branch: string;
  graduation_year: number;
  target_role?: string;
  skills: SkillInput[];
}

export interface UserProfile extends ProfileInput {
  id: number;
}

export interface ProfilesResponse {
  total_profiles: number;
  profiles: UserProfile[];
}

// -----------------------------
// AUTHENTICATION TYPES
// -----------------------------

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

export interface RegisteredUser {
  id: number;
  email: string;
  role: string;
}

// -----------------------------
// AUTHENTICATION
// -----------------------------

export function saveAccessToken(token: string) {
  sessionStorage.setItem("skillgraph_access_token", token);
}

export function getAccessToken(): string | null {
  return sessionStorage.getItem("skillgraph_access_token");
}

export function logout() {
  sessionStorage.removeItem("skillgraph_access_token");
}

export async function registerUser(
  email: string,
  password: string
): Promise<RegisteredUser> {
  const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to register.");
  }

  return response.json();
}
export interface AdminDetails {
  id: number;
  email: string;
  role: string;
}

export interface AdminOverview {
  total_users: number;
  total_admins: number;
  regular_users: number;
}

export interface AdminUser extends RegisteredUser {
  created_at: string | null;
}
export interface AdminActivity {
  id: number;
  actor_user_id: number;
  actor_email: string;
  affected_user_id: number;
  affected_email: string;
  old_role: "admin" | "user";
  new_role: "admin" | "user";
  created_at: string | null;
}
export interface CareerSkillRelationship {
  id: number;
  career_name: string;
  skill_name: string;
  relationship: string;
  proficiency: string;
  confidence: number;
  source: string;
  review_status: "PENDING";
}

export interface PendingCareerSkillReviewsResponse {
  total: number;
  relationships: CareerSkillRelationship[];
}

export interface CareerSkillReviewResponse {
  message: string;
  relationship_id: number;
  career_name: string;
  skill_name: string;
  review_status: "APPROVED" | "IRRELEVANT";
  is_verified: boolean;
  reviewed_by: number;
}
export async function loginUser(
  email: string,
  password: string
): Promise<AuthResponse> {
  const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to login.");
  }

  const data: AuthResponse = await response.json();

  saveAccessToken(data.access_token);

  return data;
}

// -----------------------------
// AUTHENTICATED API HEADERS
// -----------------------------

function getAuthHeaders(): HeadersInit {
  const token = getAccessToken();

  if (!token) {
    throw new Error("Please log in to continue.");
  }

  return {
    Authorization: `Bearer ${token}`,
  };
}
// -----------------------------
// ADMIN API
// -----------------------------

export async function getAdminDetails(): Promise<AdminDetails> {
  const response = await fetch(`${API_BASE_URL}/api/admin/me`, {
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    throw new Error("Unable to load administrator details.");
  }

  return response.json();
}

export async function getAdminOverview(): Promise<AdminOverview> {
  const response = await fetch(`${API_BASE_URL}/api/admin/overview`, {
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    throw new Error("Unable to load admin statistics.");
  }

  return response.json();
}

export async function getAdminUsers(): Promise<AdminUser[]> {
  const response = await fetch(`${API_BASE_URL}/api/admin/users`, {
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    throw new Error("Unable to load registered users.");
  }

  return response.json();
}
export async function getAdminActivities(): Promise<AdminActivity[]> {
  const response = await fetch(
    `${API_BASE_URL}/api/admin/activities`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    throw new Error("Unable to load administrator activity history.");
  }

  return response.json();
}
export async function getPendingCareerSkillReviews(): Promise<PendingCareerSkillReviewsResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/admin/career-relationships`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(
      error.detail || "Unable to load career-skill reviews."
    );
  }

  return response.json();
}

export async function reviewCareerSkillRelationship(
  relationshipId: number,
  decision: "APPROVED" | "IRRELEVANT",
  comment?: string
): Promise<CareerSkillReviewResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/admin/career-relationships/${relationshipId}/review`,
    {
      method: "PATCH",
      headers: {
        ...getAuthHeaders(),
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ decision, comment }),
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(
      error.detail || "Unable to review career-skill relationship."
    );
  }

  return response.json();
}
export async function getAdminUser(
  userId: number
): Promise<AdminUser> {
  const response = await fetch(
    `${API_BASE_URL}/api/admin/users/${userId}`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(
      error.detail || "Unable to load user details."
    );
  }

  return response.json();
}

export async function updateAdminUserRole(
  userId: number,
  role: "admin" | "user"
): Promise<{
  message: string;
  user: AdminUser;
}> {
  const response = await fetch(
    `${API_BASE_URL}/api/admin/users/${userId}/role`,
    {
      method: "PATCH",
      headers: {
        ...getAuthHeaders(),
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ role }),
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(
      error.detail || "Unable to update user role."
    );
  }

  return response.json();
}
// -----------------------------
// DASHBOARD
// -----------------------------

export async function getDashboard(): Promise<DashboardData> {
  const response = await fetch(`${API_BASE_URL}/api/dashboard`);

  if (!response.ok) {
    throw new Error("Unable to load dashboard data.");
  }

  return response.json();
}

// -----------------------------
// PROFILE MANAGEMENT
// -----------------------------

export async function createProfile(profile: ProfileInput) {
  const response = await fetch(`${API_BASE_URL}/api/profile/`, {
    method: "POST",
    headers: {
      ...getAuthHeaders(),
      "Content-Type": "application/json",
    },
    body: JSON.stringify(profile),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to create profile.");
  }

  return response.json();
}

export async function getProfiles(): Promise<ProfilesResponse> {
  const response = await fetch(`${API_BASE_URL}/api/profile/`, {
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to retrieve profiles.");
  }

  return response.json();
}

export async function updateProfile(
  profileId: number,
  profile: ProfileInput
) {
  const response = await fetch(
    `${API_BASE_URL}/api/profile/${profileId}`,
    {
      method: "PUT",
      headers: {
        ...getAuthHeaders(),
        "Content-Type": "application/json",
      },
      body: JSON.stringify(profile),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to update profile.");
  }

  return response.json();
}

// -----------------------------
// LEARNING PROGRESS
// -----------------------------

export interface LearningProgressSummary {
  total_skills: number;
  completed_skills: number;
  in_progress_skills: number;
  not_started_skills: number;
  total_estimated_hours: number;
  completed_learning_hours: number;
  remaining_learning_hours: number;
  progress_percentage: number;
}

export interface LearningSkillProgress {
  step: number;
  skill: string;
  estimated_learning_hours: number;
  completed_learning_hours: number;
  status: "Not Started" | "In Progress" | "Completed";
}

export interface LearningProgressResponse {
  summary: LearningProgressSummary;
  skills: LearningSkillProgress[];
}

export interface InitializeLearningProgressResponse {
  message: string;
  resume_id: number;
  career_role: string;
  saved_skills: number;
}

export async function getLearningProgress(
  resumeId: number,
  careerRole: string
): Promise<LearningProgressResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/learning-progress/${resumeId}/${encodeURIComponent(careerRole)}`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to load learning progress.");
  }

  return response.json();
}

export async function initializeLearningProgress(
  resumeId: number,
  careerRole: string
): Promise<InitializeLearningProgressResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/learning-progress/${resumeId}/${encodeURIComponent(careerRole)}/initialize`,
    {
      method: "POST",
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to initialize learning progress.");
  }

  return response.json();
}

export async function updateLearningProgress(
  resumeId: number,
  careerRole: string,
  skillName: string,
  status: "Not Started" | "In Progress" | "Completed",
  completedHours?: number
) {
  const response = await fetch(
    `${API_BASE_URL}/api/learning-progress/${resumeId}/${encodeURIComponent(careerRole)}/${encodeURIComponent(skillName)}`,
    {
      method: "PUT",
      headers: {
        ...getAuthHeaders(),
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        status,
        completed_hours: completedHours,
      }),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to update learning progress.");
  }

  return response.json();
}

// -----------------------------
// CAREER INTELLIGENCE TYPES
// -----------------------------

export interface CareerSkillDetail {
  skill: string;
  required_proficiency: string;
  user_proficiency: string | null;
  self_confirmed: boolean;
  resume_confidence: number;
  skill_match_score: number;
  status: string;
}

export interface GNNExperimentalPrediction {
  skill: string;
  career_role: string;
  relevance_probability: number;
  signal_type: string;
  production_ready: boolean;
}

export interface GNNExperimentalResult {
  available: boolean;
  production_ready: boolean;
  predictions: GNNExperimentalPrediction[];
  reason?: string;
}

export interface CareerRecommendation {
  career_role: string;
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
   total_required_skills: number;
  required_skills_present: number;
  required_skill_coverage_percent: number;
  total_matched_skills: number;
  total_missing_skills: number;
  skills_meeting_requirement: string[];
  skills_below_requirement: string[];
  skill_details: CareerSkillDetail[];
  gnn_experimental?: GNNExperimentalResult;
}

export interface CareerRecommendationsResponse {
  resume_id: number;
  total_resume_skills: number;
  total_confirmed_skills: number;
  career_recommendations: CareerRecommendation[];
}

export interface MatchedSkillGap {
  skill: string;
  confidence_score: number;
  importance: number;
  importance_level: string;
  required_proficiency: string;
  user_proficiency: string | null;
  self_confirmed: boolean;
  user_evidence: string | null;
  proficiency_factor: number | null;
  skill_match_score: number;
  evidence_factor: number;
  evidence_level: string;
  evidence_description: string;
  verification_required: boolean;
  independent_validation_status: string;
  status: string;
}

export interface MissingSkillGap {
  skill: string;
  importance: number;
  importance_level: string;
  required_proficiency: string;
  status: string;
}

export interface CareerSkillGap {
  career_role: string;
  weighted_match_score: number;
  readiness_level: string;
  career_explanation: string;
  matched_skills: MatchedSkillGap[];
  missing_skills: MissingSkillGap[];
   total_required_skills: number;
  required_skills_present: number;
  required_skill_coverage_percent: number;
  total_matched_skills: number;
  total_missing_skills: number;
  skills_requiring_verification: string[];
  skills_below_required_proficiency: string[];
  priority_skills_to_learn: string[];
}

export interface CareerSkillGapsResponse {
  resume_id: number;
  total_resume_skills: number;
  total_confirmed_skills: number;
  career_skill_gap_analysis: CareerSkillGap[];
}

// -----------------------------
// CAREER INTELLIGENCE API
// -----------------------------

export async function getCareerRecommendations(
  resumeId: number
): Promise<CareerRecommendationsResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/career-intelligence/${resumeId}/recommendations`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(
      error.detail || "Unable to load career recommendations."
    );
  }

  return response.json();
}

export async function getCareerSkillGaps(
  resumeId: number
): Promise<CareerSkillGapsResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/career-intelligence/${resumeId}/skill-gaps`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(
      error.detail || "Unable to load career skill gaps."
    );
  }

  return response.json();
}

// -----------------------------
// SKILL VERIFICATION
// -----------------------------

export interface ResumeExtractedSkill {
  id: number;
  name: string;
  category: string;
  evidence_type: string;
  confidence_score: number;
  evidence: string | string[] | Record<string, unknown>;
  proficiency: string | null;
  sub_skills: string[];
}

export interface ResumeSkillsResponse {
  resume_id: number;
  total_skills: number;
  skills: ResumeExtractedSkill[];
}

export interface SkillVerification {
  id: number;
  user_id: number;
  resume_id: number;
  skill_name: string;
  is_confirmed: boolean;
  proficiency: string | null;
  evidence: string | null;
  verification_status: string;
  created_at: string;
  updated_at: string;
}

export interface SkillVerificationInput {
  skill_name: string;
  is_confirmed: boolean;
  proficiency?: string | null;
  evidence?: string | null;
}

export interface UploadedResume {
  id: number;
  original_filename: string;
  file_type: string;
  file_size_bytes: number;
  uploaded_at: string | null;
  skill_count: number;
}

export interface UploadedResumesResponse {
  total: number;
  resumes: UploadedResume[];
}

export async function getUploadedResumes(): Promise<UploadedResumesResponse> {
  const response = await fetch(`${API_BASE_URL}/api/resume/`, {
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Unable to load uploaded resumes.");
  }

  return response.json();
}

export async function getResumeSkills(
  resumeId: number
): Promise<ResumeSkillsResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/resume/${resumeId}/skills`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to load resume skills.");
  }

  return response.json();
}

export async function getSkillVerifications(
  resumeId: number
): Promise<SkillVerification[]> {
  const response = await fetch(
    `${API_BASE_URL}/api/skill-verification/${resumeId}`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to load skill verifications.");
  }

  return response.json();
}

export async function getPersonalSkillGraph(
  resumeId: number
): Promise<PersonalSkillGraphResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/skill-graph/${resumeId}`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to load your skill graph.");
  }

  return response.json();
}


export async function saveSkillVerification(
  resumeId: number,
  data: SkillVerificationInput
): Promise<SkillVerification> {
  const response = await fetch(
    `${API_BASE_URL}/api/skill-verification/${resumeId}`,
    {
      method: "POST",
      headers: {
        ...getAuthHeaders(),
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to save skill verification.");
  }

  return response.json();
}

export async function deleteSkillVerification(
  resumeId: number,
  skillName: string
) {
  const response = await fetch(
    `${API_BASE_URL}/api/skill-verification/${resumeId}/${encodeURIComponent(skillName)}`,
    {
      method: "DELETE",
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to delete skill verification.");
  }

  return response.json();
}

// -----------------------------
// LEARNING RESOURCES
// -----------------------------

export interface LearningResource {
  title: string;
  platform: string;
  url: string;
  type: string;
  cost: string;
}

export interface LearningResourceStep {
  step: number;
  skill: string;
  estimated_learning_hours: number;
  prerequisites: string[];
  learning_reason: string;
  priority: string;
  status: string;
  recommended_resources: LearningResource[];
  resource_count: number;
}

export interface LearningResourcesResponse {
  resume_id: number;
  career_role: string;
  current_match_score: number;
  learning_roadmap: {
    total_missing_skills: number;
    total_learning_skills: number;
    total_estimated_hours: number;
    learning_steps: LearningResourceStep[];
  };
}

export async function getLearningResources(
  resumeId: number,
  careerRole: string
): Promise<LearningResourcesResponse> {

  const response = await fetch(
    `${API_BASE_URL}/api/learning-progress/${resumeId}/${encodeURIComponent(careerRole)}/resources`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();

    throw new Error(
      error.detail || "Unable to load learning resources."
    );
  }

  return response.json();
}

// ==========================================
// RESUME STUDIO API
// ==========================================

export interface ResumeDocument {
  id: number;
  profile_id: number;
  source_resume_id: number | null;
  title: string;
  template: "india" | "us";
  contact: Record<string, unknown>;
  summary: string;
  education: Record<string, unknown>[];
  projects: Record<string, unknown>[];
  experience: Record<string, unknown>[];
  certifications: Record<string, unknown>[];
  skills: Record<string, unknown>[];
  created_at: string;
  updated_at: string;
}

export interface ResumeDocumentInput {
  profile_id: number;
  source_resume_id?: number | null;
  title: string;
  template: "india" | "us";
  contact: Record<string, unknown>;
  summary: string;
  education: Record<string, unknown>[];
  projects: Record<string, unknown>[];
  experience: Record<string, unknown>[];
  certifications: Record<string, unknown>[];
  skills: Record<string, unknown>[];
}

export interface ResumeDocumentsResponse {
  total: number;
  resumes: ResumeDocument[];
}

export async function createResumeDocument(
  data: ResumeDocumentInput
): Promise<{ message: string; resume: ResumeDocument }> {
  const response = await fetch(`${API_BASE_URL}/api/resume/studio`, {
    method: "POST",
    headers: {
      ...getAuthHeaders(),
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to create resume.");
  }

  return response.json();
}

export async function getResumeDocuments(): Promise<ResumeDocumentsResponse> {
  const response = await fetch(`${API_BASE_URL}/api/resume/studio`, {
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to load resumes.");
  }

  return response.json();
}

export async function getResumeDocument(
  documentId: number
): Promise<ResumeDocument> {
  const response = await fetch(
    `${API_BASE_URL}/api/resume/studio/${documentId}`,
    { headers: getAuthHeaders() }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to retrieve resume.");
  }

  return response.json();
}

export async function updateResumeDocument(
  documentId: number,
  data: Partial<ResumeDocumentInput>
): Promise<{ message: string; resume: ResumeDocument }> {
  const response = await fetch(
    `${API_BASE_URL}/api/resume/studio/${documentId}`,
    {
      method: "PUT",
      headers: {
        ...getAuthHeaders(),
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to update resume.");
  }

  return response.json();
}

export async function deleteResumeDocument(
  documentId: number
): Promise<{ message: string }> {
  const response = await fetch(
    `${API_BASE_URL}/api/resume/studio/${documentId}`,
    {
      method: "DELETE",
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to delete resume.");
  }

  return response.json();
}

// ==========================================
// RESUME STUDIO - IMPORT EXISTING RESUME
// ==========================================

export interface ResumeUploadResult {
  message: string;
  resume_id: number;
  profile_id: number;
  original_filename: string;
  total_skills_detected: number;
  detected_skills: {
    name: string;
    category: string;
    confidence_score: number;
    proficiency?: string;
  }[];
  structured_data: {
    education: unknown[];
    projects: unknown[];
    experience: unknown[];
    certifications: unknown[];
  };
}

export async function uploadResumeForStudio(
  profileId: number,
  file: File
): Promise<ResumeUploadResult> {
  const formData = new FormData();

  formData.append("profile_id", String(profileId));
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/api/resume/upload`, {
    method: "POST",
    headers: getAuthHeaders(),
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Unable to import resume.");
  }

  return response.json();
}

export async function downloadResumeDocx(
  documentId: number
): Promise<void> {
  const response = await fetch(
    `${API_BASE_URL}/api/resume/studio/${documentId}/download-docx`,
    {
      method: "GET",
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Unable to download DOCX.");
  }

  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);

  const link = document.createElement("a");
  link.href = url;
  link.download = `SkillGraph_Resume_${documentId}.docx`;

  document.body.appendChild(link);
  link.click();
  link.remove();

  window.URL.revokeObjectURL(url);
}

// -----------------------------
// USER SETTINGS API
// -----------------------------

export interface UserSettings {
  user_id: number;
  email: string;
  theme: "Light" | "Dark";
  learning_reminders: boolean;
  career_updates: boolean;
  profile_visibility: "Private" | "Public";
  updated_at: string;
}

export async function getUserSettings(): Promise<UserSettings> {
  const response = await fetch(`${API_BASE_URL}/api/settings/`, {
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Unable to load settings.");
  }

  return response.json();
}

export async function updateUserSettings(
  settings:Omit<UserSettings, "user_id" | "email" | "updated_at">
): Promise<UserSettings> {
  const response = await fetch(`${API_BASE_URL}/api/settings/`, {
    method: "PUT",
    headers: {
      ...getAuthHeaders(),
      "Content-Type": "application/json",
    },
    body: JSON.stringify(settings),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Unable to save settings.");
  }

  return response.json();
}

