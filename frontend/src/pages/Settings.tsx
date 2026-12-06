
import { useEffect, useState } from "react";
import {
  getUserSettings,
  updateUserSettings,
} from "../services/api";
import type { UserSettings } from "../services/api";
import "./Settings.css";
type SettingsPreferences = Omit<UserSettings, "user_id" | "email" | "updated_at">;type SettingsPageProps = {
  onThemeChange: (theme: "Light" | "Dark") => void;
};

const defaultSettings: SettingsPreferences = {
  theme: "Light",
  learning_reminders: true,
  career_updates: true,
  profile_visibility: "Private",
};

export default function SettingsPage({ onThemeChange }: SettingsPageProps) {
  const [settings, setSettings] =
    useState<SettingsPreferences>(defaultSettings);
  const [userId, setUserId] = useState<number | null>(null);
  const [accountEmail, setAccountEmail] = useState(""); 
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadSettings() {
      try {
        const data = await getUserSettings();

        if (active) {
          setSettings({
            theme: data.theme,
            learning_reminders: data.learning_reminders,
            career_updates: data.career_updates,
            profile_visibility: data.profile_visibility,
          });
          setUserId(data.user_id);
          setAccountEmail(data.email);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load settings."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadSettings();

    return () => {
      active = false;
    };
  }, []);

  function updatePreference<K extends keyof SettingsPreferences>(
    key: K,
    value: SettingsPreferences[K]
  ) {
    setSettings((current) => ({
      ...current,
      [key]: value,
    }));
    setMessage("");
    setError("");
  }

  async function handleSave() {
    setSaving(true);
    setMessage("");
    setError("");

    try {
      const saved = await updateUserSettings(settings);

      setSettings({
        theme: saved.theme,
        learning_reminders: saved.learning_reminders,
        career_updates: saved.career_updates,
        profile_visibility: saved.profile_visibility,
      });
onThemeChange(saved.theme);

      setMessage("Your settings have been saved.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to save settings."
      );
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return <div className="settings-page">Loading settings...</div>;
  }

  return (
    <main className="settings-page">
      <header className="settings-header">
        <h1>Settings</h1>
        <p>Manage your SkillGraph preferences and account settings.</p>
      </header>

      <section className="settings-card">
        <h2>Appearance</h2>
        <p className="settings-description">
          Choose how SkillGraph looks on your device.
        </p>

        <label className="settings-field">
          <span>Application theme</span>
          <select
            value={settings.theme}
            onChange={(event) =>
              updatePreference(
                "theme",
                event.target.value as SettingsPreferences["theme"]
              )
            }
          >
            <option value="Light">Light</option>
            <option value="Dark">Dark</option>
          </select>
        </label>
      </section>

      <section className="settings-card">
        <h2>Notifications</h2>
        <p className="settings-description">
          Manage your notification preferences.
        </p>

        <label className="settings-toggle">
          <span>
            <strong>Learning reminders</strong>
            <small>Preference for reminders about your learning progress.</small>
          </span>
          <input
            type="checkbox"
            checked={settings.learning_reminders}
            onChange={(event) =>
              updatePreference("learning_reminders", event.target.checked)
            }
          />
        </label>

        <label className="settings-toggle">
          <span>
            <strong>Career updates</strong>
            <small>Preference for career recommendations and updates.</small>
          </span>
          <input
            type="checkbox"
            checked={settings.career_updates}
            onChange={(event) =>
              updatePreference("career_updates", event.target.checked)
            }
          />
        </label>
      </section>

      <section className="settings-card">
        <h2>Privacy</h2>
        <p className="settings-description">
          Choose your profile visibility preference.
        </p>

        <label className="settings-field">
          <span>Profile visibility</span>
          <select
            value={settings.profile_visibility}
            onChange={(event) =>
              updatePreference(
                "profile_visibility",
                event.target.value as SettingsPreferences["profile_visibility"]
              )
            }
          >
            <option value="Private">Private</option>
            <option value="Public">Public</option>
          </select>
        </label>
      </section>

      <section className="settings-card">
        <h2>Account</h2>
        <p className="settings-description">
          Your authenticated SkillGraph account.
        </p>
        <div className="settings-account-row">
          <span>Email</span>
          <strong>{accountEmail || "Unavailable"}</strong>
        </div>

        <div className="settings-account-row">
          <span>Account ID</span>
          <strong>{userId ?? "Unavailable"}</strong>
        </div>
        <div className="settings-account-row">
          <span>Account status</span>
          <strong>Signed in</strong>
        </div>
      </section>

      {message && <p className="settings-success">{message}</p>}
      {error && <p className="settings-error">{error}</p>}

      <button
        className="settings-save"
        onClick={handleSave}
        disabled={saving}
      >
        {saving ? "Saving..." : "Save changes"}
      </button>
    </main>
  );
}
