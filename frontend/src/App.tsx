
import { useEffect, useState } from "react";

import {
  getDashboard,
  getAccessToken,
  getAdminDetails,
  getUploadedResumes,
  getUserSettings,
  logout,
} from "./services/api";
import type { DashboardData, UploadedResume } from "./services/api";

import {
  FluentProvider,
  webLightTheme,
  webDarkTheme,
} from "@fluentui/react-components";
import Profile from "./pages/Profile";
import LearningRoadmap from "./pages/LearningRoadmap";
import SkillVerification from "./pages/SkillVerification";
import Auth from "./pages/Auth";
import CareerIntelligence from "./pages/CareerIntelligence";
import Opportunities from "./pages/Opportunities";
import ResumeStudio from "./pages/ResumeStudio";
import AdminDashboard from "./pages/AdminDashboard";
import MySkillGraph from "./pages/MySkillGraph";
import SettingsPage from "./pages/Settings";

import {
  BrainCircuit,
  Network,
  Route,
  FileUser,
  Search,
  Bell,
  ArrowUpRight,
  Sparkles,
  LayoutDashboard,
  Compass,
  Settings,
  ChevronRight,
  BriefcaseBusiness,
  Upload,
  ChartNoAxesCombined,
  Menu,
  X,
  UserRound,
  LogOut,
  ShieldCheck,
} from "lucide-react";

import "./App.css";

// -----------------------------
// NAVIGATION
// -----------------------------

const navigation = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "Career Explorer", icon: Compass },
  { name: "My Skill Graph", icon: Network },
  { name: "Learning Roadmap", icon: Route },
  { name: "Skill Verification", icon: ShieldCheck },
  { name: "Resume Studio", icon: FileUser },
  { name: "Opportunities", icon: BriefcaseBusiness },
  { name: "My Profile", icon: UserRound },
];

// -----------------------------
// MAIN APPLICATION
// -----------------------------

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(
    () => Boolean(getAccessToken())
  );

  const [activePage, setActivePage] = useState("Overview");
  const [appTheme, setAppTheme] = useState<"Light" | "Dark">("Light");
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchText, setSearchText] = useState("");

  const [dashboardData, setDashboardData] =
    useState<DashboardData | null>(null);

  const [dashboardLoading, setDashboardLoading] = useState(false);
  const [dashboardError, setDashboardError] = useState("");
  const [isAdmin, setIsAdmin] = useState(false);

  const [uploadedResumes, setUploadedResumes] = useState<UploadedResume[]>([]);
  const [selectedResumeId, setSelectedResumeId] = useState<number | null>(null);
  const [resumeListLoading, setResumeListLoading] = useState(false);
  const [resumeListError, setResumeListError] = useState("");

  async function refreshUploadedResumes(preferredResumeId?: number) {
    try {
      setResumeListLoading(true);
      setResumeListError("");
      const result = await getUploadedResumes();
      setUploadedResumes(result.resumes);

      setSelectedResumeId((currentId) => {
        if (
          preferredResumeId !== undefined &&
          result.resumes.some((resume) => resume.id === preferredResumeId)
        ) return preferredResumeId;

        if (
          currentId !== null &&
          result.resumes.some((resume) => resume.id === currentId)
        ) return currentId;

        return result.resumes[0]?.id ?? null;
      });
    } catch (error) {
      setResumeListError(
        error instanceof Error ? error.message : "Unable to load uploaded resumes."
      );
    } finally {
      setResumeListLoading(false);
    }
  }
  const visibleNavigation = isAdmin
  ? [
      ...navigation,
      { name: "Admin Dashboard", icon: ShieldCheck },
    ]
  : navigation;
  useEffect(() => {
  if (!isAuthenticated) {
    setAppTheme("Light");
    return;
  }

  let isActive = true;

  getUserSettings()
    .then((settings) => {
      if (isActive) {
        setAppTheme(settings.theme);
      }
    })
    .catch((error) => {
      console.error("Unable to load application theme:", error);
    });

  return () => {
    isActive = false;
  };
}, [isAuthenticated]);

  // -----------------------------
  // LOAD DASHBOARD
  // -----------------------------

  useEffect(() => {
    if (!isAuthenticated) {
      setDashboardData(null);
      setDashboardLoading(false);
      return;
    }

    let isActive = true;

    async function loadDashboard() {
      try {
        setDashboardLoading(true);
        setDashboardError("");

        const data = await getDashboard();

        if (isActive) {
          setDashboardData(data);
        }
      } catch (error) {
        if (isActive) {
          setDashboardError(
            error instanceof Error
              ? error.message
              : "Unable to connect to SkillGraph backend"
          );
        }
      } finally {
        if (isActive) {
          setDashboardLoading(false);
        }
      }
    }

    loadDashboard();

    return () => {
      isActive = false;
    };
  }, [isAuthenticated]);

  useEffect(() => {
    if (!isAuthenticated) {
      setUploadedResumes([]);
      setSelectedResumeId(null);
      setResumeListError("");
      return;
    }
    void refreshUploadedResumes();
  }, [isAuthenticated]);

  // -----------------------------
// VERIFY ADMINISTRATOR ACCESS
// -----------------------------

useEffect(() => {
  if (!isAuthenticated) {
    setIsAdmin(false);
    return;
  }

  let isActive = true;

  async function verifyAdmin() {
    try {
      const admin = await getAdminDetails();

      if (isActive) {
        setIsAdmin(admin.role === "admin");
      }
    } catch {
      if (isActive) {
        setIsAdmin(false);
      }
    }
  }

  void verifyAdmin();

  return () => {
    isActive = false;
  };
}, [isAuthenticated]);

  // -----------------------------
  // NAVIGATION
  // -----------------------------

  const navigate = (page: string) => {
    setActivePage(page);
    setMenuOpen(false);
  };

  // -----------------------------
  // LOGOUT
  // -----------------------------

  const handleLogout = () => {
    logout();

    setIsAuthenticated(false);
    setActivePage("Overview");
    setDashboardData(null);
    setDashboardError("");
    setSearchText("");
    setIsAdmin(false);
    setUploadedResumes([]);
    setSelectedResumeId(null);
    setResumeListError("");
  };

  // -----------------------------
  // AUTHENTICATION
  // -----------------------------

  if (!isAuthenticated) {
    return (
      <FluentProvider theme={appTheme === "Dark" ? webDarkTheme : webLightTheme}>
        <Auth
          onAuthSuccess={() => {
            setIsAuthenticated(true);
          }}
        />
      </FluentProvider>
    );
  }

  // -----------------------------
  // DASHBOARD
  // -----------------------------

  return (
    <FluentProvider theme={webLightTheme}>
      <div className={`app-shell ${appTheme === "Dark" ? "theme-dark" : "theme-light"}`}>

        {/* SIDEBAR */}

        <aside className={`sidebar ${menuOpen ? "sidebar-open" : ""}`}>

          <div className="brand">
            <div className="brand-mark">
              <Network size={22} />
            </div>

            <span>SkillGraph</span>

            <button
              className="mobile-close"
              onClick={() => setMenuOpen(false)}
              aria-label="Close menu"
            >
              <X size={19} />
            </button>
          </div>

          <div className="workspace-label">
            WORKSPACE
          </div>

          {/* NAVIGATION */}

          <nav className="navigation">
            {visibleNavigation.map((item) => {
              const Icon = item.icon;

              return (
                <button
                  key={item.name}
                  className={`nav-item ${
                    activePage === item.name ? "active" : ""
                  }`}
                  onClick={() => navigate(item.name)}
                >
                  <Icon size={18} strokeWidth={1.8} />

                  <span>{item.name}</span>

                  {activePage === item.name && (
                    <span className="active-indicator" />
                  )}
                </button>
              );
            })}
          </nav>

          {/* SIDEBAR FOOTER */}

          <div className="sidebar-footer">

            <button
              className="nav-item"
              onClick={() => navigate("Settings")}
            >
              <Settings size={18} />
              <span>Settings</span>
            </button>

            <button
              className="nav-item"
              onClick={handleLogout}
            >
              <LogOut size={18} />
              <span>Logout</span>
            </button>

            <div className="profile-mini">
              <div className="avatar">
                SG
              </div>

              <div className="profile-info">
                <strong>My Workspace</strong>
                <small>Student account</small>
              </div>
            </div>

          </div>

        </aside>

        {/* MOBILE OVERLAY */}

        {menuOpen && (
          <button
            className="mobile-overlay"
            aria-label="Close navigation"
            onClick={() => setMenuOpen(false)}
          />
        )}

        {/* MAIN CONTENT */}

        <main className="main-content">

          {/* TOPBAR */}

          <header className="topbar">

            <div className="topbar-left">

              <button
                className="mobile-menu"
                onClick={() => setMenuOpen(true)}
                aria-label="Open navigation"
              >
                <Menu size={20} />
              </button>

              <div className="breadcrumb">
                Workspace
                <ChevronRight size={14} />
                <strong>{activePage}</strong>
              </div>

            </div>

            <div className="top-actions">

              <div className="active-resume-control">
                <label htmlFor="active-resume-select">Active resume</label>
                <select
                  id="active-resume-select"
                  value={selectedResumeId ?? ""}
                  onChange={(event) =>
                    setSelectedResumeId(
                      event.target.value ? Number(event.target.value) : null
                    )
                  }
                  disabled={resumeListLoading || uploadedResumes.length === 0}
                  title={resumeListError || "Choose the resume used by SkillGraph"}
                >
                  {uploadedResumes.length === 0 ? (
                    <option value="">
                      {resumeListLoading ? "Loading resumes..." : "No uploaded resumes"}
                    </option>
                  ) : (
                    uploadedResumes.map((resume) => (
                     <option key={resume.id} value={resume.id}>
  {resume.original_filename} (ID: {resume.id})
  {resume.uploaded_at
    ? ` | ${new Date(resume.uploaded_at).toLocaleDateString()}`
    : ""}
</option>
                    ))
                  )}
                </select>
                {uploadedResumes.length === 0 && !resumeListLoading && (
                  <button
                    type="button"
                    className="resume-upload-shortcut"
                    onClick={() => navigate("Resume Studio")}
                  >
                    Upload
                  </button>
                )}
              </div>

              <div className="search-box">
                <Search size={17} />

                <input
                  placeholder="Search skills, careers..."
                  value={searchText}
                  onChange={(event) =>
                    setSearchText(event.target.value)
                  }
                />

                <kbd>Ctrl K</kbd>
              </div>

              <button
                className="icon-button"
                aria-label="Notifications"
              >
                <Bell size={19} />
                <span className="notification-dot" />
              </button>

              <div className="avatar top-avatar">
                SG
              </div>

            </div>

          </header>

          {/* PAGE CONTENT */}

          {activePage === "Overview" ? (

            <>

              <section className="welcome">

                <div className="welcome-content">

                  <div className="eyebrow">
                    <Sparkles size={15} />
                    YOUR AI CAREER WORKSPACE
                  </div>

                  <h1>
                    Discover where your
                    <br />
                    skills can take you.
                  </h1>

                  <p>
                    Connect your experience, discover opportunities,
                    and build your future with intelligent career guidance.
                  </p>

                  <button
                    className="primary-button"
                    onClick={() => navigate("Career Explorer")}
                  >
                    Explore my career
                    <ArrowUpRight size={17} />
                  </button>

                </div>

                <div className="welcome-art">
                  <div className="orbit orbit-one" />
                  <div className="orbit orbit-two" />

                  <div className="orbit-core">
                    <BrainCircuit size={43} />
                  </div>

                  <span className="orbit-node node-one">
                    AI
                  </span>

                  <span className="orbit-node node-two">
                    Skills
                  </span>

                  <span className="orbit-node node-three">
                    Careers
                  </span>
                </div>

              </section>

              <section className="section-heading">

                <div>
                  <h2>Your career toolkit</h2>
                  <p>
                    Everything you need to make your next move.
                  </p>
                </div>

                <button
                  className="text-button"
                  onClick={() => navigate("Career Explorer")}
                >
                  Explore all
                  <ArrowUpRight size={15} />
                </button>

              </section>

              <section className="feature-grid">

                <article className="insight-card">

                  <div className="panel-icon teal-icon">
                    <ChartNoAxesCombined size={20} />
                  </div>

                  <div>
                    <h3>Your career intelligence</h3>

                    {dashboardLoading && (
                      <p>Connecting to SkillGraph...</p>
                    )}

                    {dashboardError && (
                      <>
                        <p>{dashboardError}</p>

                        <span className="status-label">
                          Backend unavailable
                        </span>
                      </>
                    )}

                    {dashboardData && (
                      <>
                        <p>{dashboardData.message}</p>

                        <span className="status-label">
                          {dashboardData.profile_completed
                            ? "Profile completed"
                            : "Profile setup pending"}
                        </span>

                        <p>
                          <strong>Available modules:</strong>{" "}
                          {dashboardData.modules.join(", ")}
                        </p>
                      </>
                    )}
                  </div>

                </article>

              </section>

              <section className="insights-grid">

                <article className="upload-card">

                  <div className="panel-icon">
                    <Upload size={20} />
                  </div>

                  <div>
                    <h3>Start with your resume</h3>

                    <p>
                      Upload your resume to begin extracting skills
                      and experience.
                    </p>

                    <button
                      className="secondary-button"
                      onClick={() => navigate("Resume Studio")}
                    >
                      Upload resume
                      <ArrowUpRight size={15} />
                    </button>
                  </div>

                </article>

                <article className="insight-card">

                  <div className="panel-icon teal-icon">
                    <ChartNoAxesCombined size={20} />
                  </div>

                  <div>
                    <h3>Your career intelligence</h3>

                    <p>
                      Your personalized skill analysis will appear
                      here once your profile is ready.
                    </p>

                    <span className="status-label">
                      Waiting for profile setup
                    </span>
                  </div>

                </article>

              </section>

              <section className="bottom-banner">

                <div>
                  <span className="eyebrow">
                    <Sparkles size={14} />
                    YOUR NEXT STEP
                  </span>

                  <h2>
                    Your journey begins with your skills.
                  </h2>

                  <p>
                    Build your profile and let SkillGraph help you
                    explore your potential.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => navigate("My Profile")}
                >
                  Build my profile
                  <ArrowUpRight size={16} />
                </button>

              </section>

            </>

        ) : activePage === "My Skill Graph" ? (

  <MySkillGraph resumeId={selectedResumeId} />

) : activePage === "Learning Roadmap" ? (

  <LearningRoadmap resumeId={selectedResumeId} />

          ) : activePage === "Career Explorer" ? (

            <CareerIntelligence resumeId={selectedResumeId} />

          ) : activePage === "My Profile" ? (

            <Profile />

          ) : activePage === "Skill Verification" ? (

            <SkillVerification resumeId={selectedResumeId} />
           ) : activePage === "Resume Studio" ? (
  <ResumeStudio
    onResumeUploaded={(resumeId) => void refreshUploadedResumes(resumeId)}
  />
) : activePage === "Opportunities" ? (
  <Opportunities resumeId={selectedResumeId} />
) : activePage === "Admin Dashboard" && isAdmin ? (
  <AdminDashboard />

) : activePage === "Settings" ? (

 <SettingsPage onThemeChange={setAppTheme} />

) : (

            <section className="placeholder-page">

              <div className="placeholder-icon">
                <Sparkles size={29} />
              </div>

              <span className="eyebrow">
                SKILLGRAPH WORKSPACE
              </span>

              <h1>{activePage}</h1>

              <p>
                This workspace is being prepared. Its functionality
                will be connected step by step as we develop SkillGraph.
              </p>

              <button
                className="primary-button"
                onClick={() => navigate("Overview")}
              >
                Back to overview
                <ArrowUpRight size={16} />
              </button>

            </section>

          )}

          {/* FOOTER */}

          <footer className="app-footer">
            <span>SkillGraph</span>

            <span>
              Career intelligence, intelligently connected.
            </span>
          </footer>

        </main>

      </div>
    </FluentProvider>
  );
}

export default App;
