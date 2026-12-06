import { useCallback, useEffect, useMemo, useState } from "react";

import {
  getAdminDetails,
  getAdminOverview,
  getAdminUsers,
  getAdminUser,
  getAdminActivities,
  updateAdminUserRole,
  type AdminDetails,
  type AdminOverview,
  type AdminUser,
  type AdminActivity,
} from "../services/api";

import {
  Users,
  ShieldCheck,
  UserRound,
  Search,
  RefreshCw,
  AlertCircle,
  CalendarDays,
  Mail,
  Eye,
  UserCog,
  X,
  CheckCircle2,
  TrendingUp,
  UserPlus,
} from "lucide-react";

import "./AdminDashboard.css";

type RoleFilter = "all" | "admin" | "user";

function AdminDashboard() {
  // STATE

  const [overview, setOverview] = useState<AdminOverview | null>(null);
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [activities, setActivities] = useState<AdminActivity[]>([]);
  const [currentAdmin, setCurrentAdmin] = useState<AdminDetails | null>(null);
  const [selectedUser, setSelectedUser] = useState<AdminUser | null>(null);

  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState<RoleFilter>("all");

  const [activitySearch, setActivitySearch] = useState("");
  const [activityActionFilter, setActivityActionFilter] = useState("all");
  const [activityAdminFilter, setActivityAdminFilter] = useState("all");

  const [loading, setLoading] = useState(true);
  const [actionLoadingId, setActionLoadingId] = useState<number | null>(null);
  const [detailsLoading, setDetailsLoading] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // LOAD ADMIN DASHBOARD DATA

  const loadAdminData = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const [
        adminData,
        overviewData,
        usersData,
        activitiesData,
      ] = await Promise.all([
        getAdminDetails(),
        getAdminOverview(),
        getAdminUsers(),
        getAdminActivities(),
      ]);

      setCurrentAdmin(adminData);
      setOverview(overviewData);
      setUsers(usersData);
      setActivities(activitiesData);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load administrator dashboard."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  // INITIAL DATA LOADING

  useEffect(() => {
    void loadAdminData();
  }, [loadAdminData]);

  // DATE FORMATTING

  const formatDate = (date: string | null) => {
    if (!date) return "—";

    const parsedDate = new Date(date);

    if (Number.isNaN(parsedDate.getTime())) return "—";

    return parsedDate.toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  };

  const formatDateTime = (date: string | null) => {
    if (!date) return "—";

    const parsedDate = new Date(date);

    if (Number.isNaN(parsedDate.getTime())) return "—";

    return parsedDate.toLocaleString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hour12: true,
    });
  };

  // ADMIN ACTIVITY FILTERS

  const filteredActivities = useMemo(() => {
    const normalizedSearch = activitySearch.trim().toLowerCase();

    return activities.filter((activity) => {
      const matchesSearch =
        activity.actor_email.toLowerCase().includes(normalizedSearch) ||
        activity.affected_email.toLowerCase().includes(normalizedSearch) ||
        String(activity.affected_user_id).includes(normalizedSearch);

      const matchesAction =
        activityActionFilter === "all" ||
        (activityActionFilter === "promotions" &&
          activity.new_role === "admin") ||
        (activityActionFilter === "demotions" &&
          activity.new_role === "user");

      const matchesAdmin =
        activityAdminFilter === "all" ||
        activity.actor_email === activityAdminFilter;

      return matchesSearch && matchesAction && matchesAdmin;
    });
  }, [
    activities,
    activitySearch,
    activityActionFilter,
    activityAdminFilter,
  ]);

  const activityAdministrators = useMemo(
    () => [...new Set(activities.map((activity) => activity.actor_email))],
    [activities]
  );

  // EXPORT ADMIN ACTIVITIES AS CSV

  const exportActivitiesCSV = () => {
    const headers = [
      "Activity ID",
      "Administrator Email",
      "Affected User Email",
      "Affected User ID",
      "Previous Role",
      "New Role",
      "Date and Time",
    ];

    const escapeCSV = (value: string | number) =>
      '"' + String(value).replace(/"/g, '""') + '"';

    const rows = filteredActivities.map((activity) => [
      activity.id,
      activity.actor_email,
      activity.affected_email,
      activity.affected_user_id,
      activity.old_role,
      activity.new_role,
      activity.created_at
        ? formatDateTime(activity.created_at)
        : "",
    ]);

    const csvContent = [
      headers.map(escapeCSV).join(","),
      ...rows.map((row) => row.map(escapeCSV).join(",")),
    ].join("\r\n");

    const blob = new Blob(["\uFEFF" + csvContent], {
      type: "text/csv;charset=utf-8;",
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download =
      "skillgraph-admin-activities-" +
      new Date().toISOString().slice(0, 10) +
      ".csv";

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    URL.revokeObjectURL(url);
  };

  // ACCOUNT FILTERS AND SEARCH

  const filteredUsers = useMemo(() => {
    const normalizedSearch = search.trim().toLowerCase();

    return users.filter((user) => {
      const matchesSearch =
        user.email.toLowerCase().includes(normalizedSearch) ||
        user.role.toLowerCase().includes(normalizedSearch) ||
        String(user.id).includes(normalizedSearch);

      const matchesRole =
        roleFilter === "all" || user.role === roleFilter;

      return matchesSearch && matchesRole;
    });
  }, [users, search, roleFilter]);

  const adminCount = users.filter(
    (user) => user.role === "admin"
  ).length;

  const regularUserCount = users.filter(
    (user) => user.role === "user"
  ).length;

  // REGISTRATION ANALYTICS: LAST SIX MONTHS

  const monthlyRegistrations = useMemo(() => {
    const now = new Date();

    const months = Array.from({ length: 6 }, (_, index) => {
      const date = new Date(
        now.getFullYear(),
        now.getMonth() - (5 - index),
        1
      );

      return {
       key: String(date.getFullYear()) + "-" + String(date.getMonth()),
        label: date.toLocaleDateString("en-IN", {
          month: "short",
        }),
        count: 0,
      };
    });

    users.forEach((user) => {
      if (!user.created_at) return;

      const date = new Date(user.created_at);

      if (Number.isNaN(date.getTime())) return;

      const key = String(date.getFullYear()) + "-" + String(date.getMonth());
      const month = months.find((item) => item.key === key);

      if (month) {
        month.count += 1;
      }
    });

    return months;
  }, [users]);

  const maximumRegistrations = Math.max(
    ...monthlyRegistrations.map((month) => month.count),
    1
  );

  const currentMonthRegistrations = useMemo(() => {
    const now = new Date();

    return users.filter((user) => {
      if (!user.created_at) return false;

      const date = new Date(user.created_at);

      return (
        !Number.isNaN(date.getTime()) &&
        date.getMonth() === now.getMonth() &&
        date.getFullYear() === now.getFullYear()
      );
    }).length;
  }, [users]);

  const recentUsers = useMemo(() => {
    return [...users]
      .sort((a, b) => {
        const dateA = a.created_at
          ? new Date(a.created_at).getTime()
          : 0;

        const dateB = b.created_at
          ? new Date(b.created_at).getTime()
          : 0;

        return dateB - dateA;
      })
      .slice(0, 5);
  }, [users]);

  // VIEW USER DETAILS

  const handleViewDetails = async (userId: number) => {
    try {
      setDetailsLoading(true);
      setError("");
      setSuccess("");

      const user = await getAdminUser(userId);

      setSelectedUser(user);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load user details."
      );
    } finally {
      setDetailsLoading(false);
    }
  };

  // PROMOTE / DEMOTE USER

  const handleRoleChange = async (user: AdminUser) => {
    const newRole: "admin" | "user" =
      user.role === "admin" ? "user" : "admin";

    if (user.id === currentAdmin?.id && newRole === "user") {
      setError("You cannot remove your own administrator access.");
      return;
    }

    const action = newRole === "admin" ? "promote" : "demote";

  const confirmed = window.confirm(
  "Are you sure you want to " +
    action +
    " " +
    user.email +
    (newRole === "admin"
      ? " to administrator?"
      : " to a regular user?")
);

    if (!confirmed) return;

    try {
      setActionLoadingId(user.id);
      setError("");
      setSuccess("");

      const result = await updateAdminUserRole(user.id, newRole);

      setSuccess(result.message);

      if (selectedUser?.id === user.id) {
        setSelectedUser({
          ...selectedUser,
          role: newRole,
        });
      }

      await loadAdminData();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to update user role."
      );
    } finally {
      setActionLoadingId(null);
    }
  };

  // RENDER

  return (
    <div className="admin-dashboard">

      {/* WELCOME HEADER */}

      <section className="admin-welcome">
        <div>
          <span className="admin-eyebrow">
            <ShieldCheck size={15} />
            ADMINISTRATOR WORKSPACE
          </span>

          <h1>Admin Dashboard</h1>

          <p>
            Monitor your SkillGraph platform, manage registered
            accounts and track platform growth.
          </p>
        </div>

        <button
          className="admin-refresh"
          onClick={() => void loadAdminData()}
          disabled={loading}
        >
          <RefreshCw size={17} />
          Refresh data
        </button>
      </section>

      {/* NOTIFICATIONS */}

      {error && (
        <div className="admin-error">
          <AlertCircle size={19} />
          {error}
        </div>
      )}

      {success && (
        <div className="admin-success">
          <CheckCircle2 size={19} />
          {success}
        </div>
      )}

      {/* ACCOUNT STATISTICS */}

      <section className="admin-stats-grid">

        <article className="admin-stat-card">
          <div className="admin-stat-icon users-icon">
            <Users size={22} />
          </div>

          <span>Total registered users</span>
          <strong>{loading ? "—" : overview?.total_users ?? 0}</strong>
          <small>All platform accounts</small>
        </article>

        <article className="admin-stat-card">
          <div className="admin-stat-icon admins-icon">
            <ShieldCheck size={22} />
          </div>

          <span>Administrators</span>
          <strong>{loading ? "—" : overview?.total_admins ?? 0}</strong>
          <small>Accounts with admin access</small>
        </article>

        <article className="admin-stat-card">
          <div className="admin-stat-icon regular-icon">
            <UserRound size={22} />
          </div>

          <span>Regular users</span>
          <strong>{loading ? "—" : overview?.regular_users ?? 0}</strong>
          <small>Registered user accounts</small>
        </article>

      </section>

      {/* REGISTRATION ANALYTICS */}

      <section className="admin-analytics-grid">

        <article className="admin-analytics-card admin-growth-card">
          <div className="admin-analytics-header">
            <div>
              <span className="admin-eyebrow">
                PLATFORM INSIGHTS
              </span>
              <h2>Registration growth</h2>
              <p>New account registrations over the last six months</p>
            </div>

            <div className="admin-analytics-icon">
              <TrendingUp size={21} />
            </div>
          </div>

          <div className="admin-growth-summary">
            <div>
              <strong>{users.length}</strong>
              <span>Total accounts</span>
            </div>

            <div>
              <strong>{currentMonthRegistrations}</strong>
              <span>This month</span>
            </div>
          </div>

          <div
            className="admin-chart"
            role="img"
            aria-label="Monthly user registrations for the last six months"
          >
            {monthlyRegistrations.map((month) => {
              const height =
                month.count === 0
                  ? 0
                  : Math.max(
                      (month.count / maximumRegistrations) * 100,
                      8
                    );

              return (
                <div
                  className="admin-chart-column"
                  key={month.key}
                >
                  <div className="admin-chart-bar-area">
                    {month.count > 0 && (
                      <span className="admin-chart-value">
                        {month.count}
                      </span>
                    )}

                    <div
                      className="admin-chart-bar"
                     style={{ height: String(height) + "%" }}
                    />
                  </div>

                  <span className="admin-chart-label">
                    {month.label}
                  </span>
                </div>
              );
            })}
          </div>

          <p className="admin-chart-footnote">
            Based on actual account registration dates.
          </p>
        </article>

        <article className="admin-analytics-card admin-recent-card">
          <div className="admin-analytics-header">
            <div>
              <span className="admin-eyebrow">
                LATEST ACTIVITY
              </span>
              <h2>Recent registrations</h2>
              <p>Latest registered platform accounts</p>
            </div>

            <div className="admin-analytics-icon">
              <UserPlus size={21} />
            </div>
          </div>

          <div className="admin-recent-list">
            {recentUsers.length === 0 ? (
              <div className="admin-empty">
                No registered accounts yet.
              </div>
            ) : (
              recentUsers.map((user) => (
                <div
                  className="admin-recent-user"
                  key={user.id}
                >
                  <div className="admin-recent-avatar">
                    {user.email.charAt(0).toUpperCase()}
                  </div>

                  <div className="admin-recent-info">
                    <strong>{user.email}</strong>
                    <span>
                      User #{user.id} · {formatDate(user.created_at)}
                    </span>
                  </div>

                  <span
                    className={`admin-role-badge ${
                      user.role === "admin"
                        ? "admin-role"
                        : "user-role"
                    }`}
                  >
                    {user.role}
                  </span>
                </div>
              ))
            )}
          </div>
        </article>

      </section>

      {/* REGISTERED USER MANAGEMENT */}

      <section className="admin-users-section">

        <div className="admin-section-header">
          <div>
            <span className="admin-eyebrow">
              PLATFORM MANAGEMENT
            </span>

            <h2>Registered users</h2>

            <p>
              View account information and manage administrator permissions.
            </p>
          </div>

          <span className="admin-user-count">
            {filteredUsers.length} of {users.length} accounts
          </span>
        </div>

        {/* SEARCH AND ROLE FILTERS */}

        <div className="admin-table-toolbar">
          <div className="admin-search">
            <Search size={18} />

            <input
              type="text"
              placeholder="Search email, role or user ID..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          <div
            className="admin-role-filters"
            aria-label="Filter accounts by role"
          >
            <button
              className={roleFilter === "all" ? "active" : ""}
              onClick={() => setRoleFilter("all")}
            >
              All ({users.length})
            </button>

            <button
              className={roleFilter === "admin" ? "active" : ""}
              onClick={() => setRoleFilter("admin")}
            >
              <ShieldCheck size={14} />
              Admins ({adminCount})
            </button>

            <button
              className={roleFilter === "user" ? "active" : ""}
              onClick={() => setRoleFilter("user")}
            >
              <UserRound size={14} />
              Users ({regularUserCount})
            </button>
          </div>
        </div>

        {/* USER TABLE */}

        {loading ? (
          <div className="admin-empty">
            Loading registered users...
          </div>
        ) : filteredUsers.length === 0 ? (
          <div className="admin-empty">
            No matching user accounts found.
          </div>
        ) : (
          <div className="admin-table-wrapper">
            <table className="admin-users-table">
              <thead>
                <tr>
                  <th>USER</th>
                  <th>USER ID</th>
                  <th>ROLE</th>
                  <th>REGISTERED ON</th>
                  <th>ACTIONS</th>
                </tr>
              </thead>

              <tbody>
                {filteredUsers.map((user) => (
                  <tr key={user.id}>
                    <td>
                      <div className="admin-user-cell">
                        <div className="admin-user-avatar">
                          {user.email.charAt(0).toUpperCase()}
                        </div>

                        <div className="admin-user-email">
                          <strong>{user.email}</strong>
                          <span>
                            <Mail size={12} />
                            Registered account
                          </span>
                        </div>
                      </div>
                    </td>

                    <td>#{user.id}</td>

                    <td>
                      <span
                        className={`admin-role-badge ${
                          user.role === "admin"
                            ? "admin-role"
                            : "user-role"
                        }`}
                      >
                        {user.role === "admin" ? (
                          <ShieldCheck size={13} />
                        ) : (
                          <UserRound size={13} />
                        )}

                        {user.role}
                      </span>
                    </td>

                    <td>
                      <span className="admin-date">
                        <CalendarDays size={14} />
                        {formatDate(user.created_at)}
                      </span>
                    </td>

                    <td>
                      <div className="admin-action-buttons">

                        <button
                          className="admin-view-button"
                          onClick={() =>
                            void handleViewDetails(user.id)
                          }
                          disabled={detailsLoading}
                          title="View user details"
                        >
                          <Eye size={15} />
                          Details
                        </button>

                        <button
                          className={`admin-role-action ${
                            user.role === "admin"
                              ? "demote-action"
                              : "promote-action"
                          }`}
                          onClick={() =>
                            void handleRoleChange(user)
                          }
                          disabled={
                            actionLoadingId === user.id ||
                            (user.id === currentAdmin?.id &&
                              user.role === "admin")
                          }
                          title={
                            user.id === currentAdmin?.id
                              ? "You cannot change your own administrator role"
                              : user.role === "admin"
                                ? "Demote to regular user"
                                : "Promote to administrator"
                          }
                        >
                          <UserCog size={15} />

                          {actionLoadingId === user.id
                            ? "Updating..."
                            : user.role === "admin"
                              ? "Demote"
                              : "Promote"}
                        </button>

                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

      </section>

      {/* USER DETAILS */}

      {selectedUser && (
        <section className="admin-user-details">

          <div className="admin-details-header">
            <div>
              <span className="admin-eyebrow">
                ACCOUNT INFORMATION
              </span>

              <h2>User details</h2>
            </div>

            <button
              className="admin-close-details"
              onClick={() => setSelectedUser(null)}
              aria-label="Close user details"
            >
              <X size={19} />
            </button>
          </div>

          <div className="admin-details-grid">
            <div>
              <span>Email address</span>
              <strong>{selectedUser.email}</strong>
            </div>

            <div>
              <span>User ID</span>
              <strong>#{selectedUser.id}</strong>
            </div>

            <div>
              <span>Account role</span>
              <strong>
                {selectedUser.role === "admin"
                  ? "Administrator"
                  : "Regular User"}
              </strong>
            </div>

            <div>
              <span>Registration date</span>
              <strong>{formatDate(selectedUser.created_at)}</strong>
            </div>
          </div>

        </section>
      )}

      {/* ADMIN ACTIVITY LOG */}

      <section className="admin-activity-section">

        <div className="admin-activity-header">
          <div>
            <span className="admin-eyebrow">
              PLATFORM SECURITY
            </span>

            <h2>Admin Activity Log</h2>

            <p>
              Track administrator actions and account permission changes.
            </p>
          </div>

          <span className="admin-activity-count">
            {activities.length} activities
          </span>

          <button
            type="button"
            className="admin-export-button"
            onClick={exportActivitiesCSV}
            disabled={filteredActivities.length === 0}
          >
            Export CSV
          </button>
        </div>

        {activities.length > 0 && (
          <div className="admin-activity-filters">

            <div className="admin-activity-search">
              <Search size={16} />

              <input
                type="text"
                placeholder="Search administrator, user or ID..."
                value={activitySearch}
                onChange={(event) =>
                  setActivitySearch(event.target.value)
                }
              />
            </div>

            <select
              value={activityActionFilter}
              onChange={(event) =>
                setActivityActionFilter(event.target.value)
              }
            >
              <option value="all">All actions</option>
              <option value="promotions">Promotions</option>
              <option value="demotions">Demotions</option>
            </select>

            <select
              value={activityAdminFilter}
              onChange={(event) =>
                setActivityAdminFilter(event.target.value)
              }
            >
              <option value="all">All administrators</option>

              {activityAdministrators.map((email) => (
                <option key={email} value={email}>
                  {email}
                </option>
              ))}
            </select>

          </div>
        )}

        {activities.length === 0 ? (
          <div className="admin-activity-empty">
            <ShieldCheck size={26} />

            <strong>No administrator activity yet</strong>

            <span>
              Role changes performed by administrators will appear here.
            </span>
          </div>
        ) : (
          <div className="admin-activity-list">

            {filteredActivities.length === 0 && (
              <div className="admin-activity-empty">
                <Search size={24} />

                <strong>No matching activities found</strong>

                <span>
                  Try changing your search or filters.
                </span>
              </div>
            )}

            {filteredActivities.map((activity) => (
              <div
                className="admin-activity-item"
                key={activity.id}
              >
                <div
                  className={`admin-activity-icon ${
                    activity.new_role === "admin"
                      ? "promoted"
                      : "demoted"
                  }`}
                >
                  <UserCog size={19} />
                </div>

                <div className="admin-activity-content">
                  <strong>
                    {activity.new_role === "admin"
                      ? "Promoted to administrator"
                      : "Changed to regular user"}
                  </strong>

                  <p>
                    <span>{activity.actor_email}</span>
                    {" changed the role of "}
                    <span>{activity.affected_email}</span>
                  </p>

                  <div className="admin-activity-meta">
                    <span>
                      {activity.old_role === "admin"
                        ? "Administrator"
                        : "Regular User"}
                      {" → "}
                      {activity.new_role === "admin"
                        ? "Administrator"
                        : "Regular User"}
                    </span>

                    <span>
                      User ID: #{activity.affected_user_id}
                    </span>
                  </div>
                </div>

                <time className="admin-activity-time">
                  {formatDateTime(activity.created_at)}
                </time>
              </div>
            ))}

          </div>
        )}

      </section>

      {/* SECURITY NOTE */}

      <div className="admin-security-note">
        <ShieldCheck size={18} />

        <p>
          Administrator workspace. Account information and role changes
          are handled through protected SkillGraph APIs.
        </p>
      </div>

    </div>
  );
}

export default AdminDashboard;
