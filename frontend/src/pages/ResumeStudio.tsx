
import { useEffect, useState } from "react";
import {
  getProfiles,
  getResumeDocuments,
  createResumeDocument,
  updateResumeDocument,
  deleteResumeDocument,
  uploadResumeForStudio,
  downloadResumeDocx,
  type ResumeDocument,
  type ResumeDocumentInput,
} from "../services/api";

const initialForm = {
  profile_id: 0,
  source_resume_id: null as number | null,
  title: "My Professional Resume",
  template: "india" as "india" | "us",
  full_name: "",
  email: "",
  phone: "",
  location: "",
  linkedin: "",
  github: "",
  summary: "",
  skills: "",
  education: "",
  experience: "",
  projects: "",
  certifications: "",
};

type FormState = typeof initialForm;

const cardStyle: React.CSSProperties = {
  background: "#ffffff",
  border: "1px solid #e5e7eb",
  borderRadius: 12,
  padding: 20,
  marginBottom: 18,
};

const inputStyle: React.CSSProperties = {
  width: "100%",
  padding: "11px 12px",
  border: "1px solid #d1d5db",
  borderRadius: 8,
  fontSize: 14,
  boxSizing: "border-box",
  marginTop: 6,
  background: "#ffffff",
};

const buttonStyle: React.CSSProperties = {
  padding: "11px 18px",
  border: "none",
  borderRadius: 8,
  cursor: "pointer",
  fontWeight: 600,
};

function linesToItems(value: string) {
  const entries = value
    .split("\n")
    .map((item) => item.trim())
    .filter(Boolean);

  return [...new Set(entries)].map((item) => ({
    description: item,
  }));
}

function itemsToLines(items: Record<string, unknown>[]) {
  const entries = items
    .map((item) =>
      String(item.description || item.title || item.name || "").trim()
    )
    .filter(Boolean);

  return [...new Set(entries)].join("\n");
}

function extractedToLines(items: unknown): string {
  if (!items) return "";

  const values = Array.isArray(items) ? items : [items];

  const entries = values
    .map((item) => {
      if (typeof item === "string") {
        return item.trim();
      }

      if (item && typeof item === "object") {
        const obj = item as Record<string, unknown>;

        return Object.entries(obj)
          .filter(
            ([, value]) =>
              value !== null &&
              value !== undefined &&
              typeof value !== "object" &&
              String(value).trim() !== ""
          )
          .map(([key, value]) => `${key}: ${String(value)}`)
          .join(" | ");
      }

      return String(item).trim();
    })
    .filter(Boolean);

  return [...new Set(entries)].join("\n");
}

function getEntries(value: string) {
  return [...new Set(
    value
      .split("\n")
      .map((item) => item.trim())
      .filter(Boolean)
  )];
}

/**
 * Converts structured key/value text into a readable object.
 * Example: "degree: B.Tech | branch: AI"
 */
function parseStructuredEntry(entry: string) {
  const result: Record<string, string> = {};

  entry.split("|").forEach((part) => {
    const separator = part.indexOf(":");

    if (separator === -1) return;

    const key = part.slice(0, separator).trim().toLowerCase();
    const value = part.slice(separator + 1).trim();

    if (key && value) {
      result[key] = value;
    }
  });

  return result;
}

function getFirstValue(
  data: Record<string, string>,
  keys: string[]
) {
  for (const key of keys) {
    if (data[key]) return data[key];
  }

  return "";
}

function formatEducation(entry: string) {
  const data = parseStructuredEntry(entry);

  if (!Object.keys(data).length) {
    return {
      title: entry,
      details: "",
      remaining: "",
    };
  }

  const degree = getFirstValue(data, [
    "degree",
    "qualification",
    "course",
  ]);

  const branch = getFirstValue(data, [
    "branch",
    "specialization",
    "major",
    "field",
    "stream",
  ]);

  const institution = getFirstValue(data, [
    "institution",
    "college",
    "university",
    "school",
  ]);

  const year = getFirstValue(data, [
    "graduation_year",
    "graduation year",
    "year",
    "passing_year",
    "end_year",
  ]);

  const knownKeys = [
    "degree",
    "qualification",
    "course",
    "branch",
    "specialization",
    "major",
    "field",
    "stream",
    "institution",
    "college",
    "university",
    "school",
    "graduation_year",
    "graduation year",
    "year",
    "passing_year",
    "end_year",
  ];

  const remaining = Object.entries(data)
    .filter(([key]) => !knownKeys.includes(key))
    .map(([key, value]) => `${key}: ${value}`)
    .join(" | ");

  const title = [degree, branch]
    .filter(Boolean)
    .join(" — ");

  const details = [institution, year]
    .filter(Boolean)
    .join(" | ");

  return {
    title: title || entry,
    details,
    remaining,
  };
}

function formatCertification(entry: string) {
  const data = parseStructuredEntry(entry);

  if (!Object.keys(data).length) {
    return {
      title: entry.replace(/^name:\s*/i, "").trim(),
      details: "",
    };
  }

  const title = getFirstValue(data, [
    "name",
    "certification",
    "title",
  ]);

  const issuer = getFirstValue(data, [
    "issuer",
    "organization",
    "provider",
    "issued_by",
  ]);

  const remaining = Object.entries(data)
    .filter(
      ([key]) =>
        ![
          "name",
          "certification",
          "title",
          "issuer",
          "organization",
          "provider",
          "issued_by",
        ].includes(key)
    )
    .map(([key, value]) => `${key}: ${value}`);

  return {
    title: title || entry,
    details: [issuer, ...remaining].filter(Boolean).join(" | "),
  };
}

interface Props {
  onResumeUploaded?: (resumeId: number) => void;
}

export default function ResumeStudio({ onResumeUploaded }: Props) {
  const [form, setForm] = useState<FormState>(initialForm);

  const [profiles, setProfiles] = useState<
    { id: number; full_name: string; email: string }[]
  >([]);

  const [documents, setDocuments] = useState<ResumeDocument[]>([]);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [importing, setImporting] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    loadStudio();
  }, []);

  async function loadStudio() {
    setLoading(true);
    setError("");

    try {
      const [profileResult, resumeResult] = await Promise.all([
        getProfiles(),
        getResumeDocuments(),
      ]);

      setProfiles(profileResult.profiles);
      setDocuments(resumeResult.resumes);

      if (profileResult.profiles.length > 0) {
        const profile = profileResult.profiles[0];

        setForm((current) => ({
          ...current,
          profile_id: profile.id,
          full_name: profile.full_name || "",
          email: profile.email || "",
        }));
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load Resume Studio."
      );
    } finally {
      setLoading(false);
    }
  }

  function updateField<K extends keyof FormState>(
    key: K,
    value: FormState[K]
  ) {
    setForm((current) => ({
      ...current,
      [key]: value,
    }));
  }

  function resetForm() {
    const profile = profiles[0];

    setEditingId(null);

    setForm({
      ...initialForm,
      profile_id: profile?.id || 0,
      full_name: profile?.full_name || "",
      email: profile?.email || "",
    });

    setMessage("");
    setError("");
  }

  async function importResume(file: File) {
    setError("");
    setMessage("");

    if (!form.profile_id) {
      setError("Please select a profile before importing a resume.");
      return;
    }

    const extension = file.name.split(".").pop()?.toLowerCase();

    if (!["pdf", "docx"].includes(extension || "")) {
      setError("Please select a PDF or DOCX file.");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setError("File size must not exceed 5 MB.");
      return;
    }

    setImporting(true);

    try {
      const result = await uploadResumeForStudio(
        form.profile_id,
        file
      );

      onResumeUploaded?.(result.resume_id);

      const profile = profiles.find(
        (item) => item.id === form.profile_id
      );

      setEditingId(null);

      setForm((current) => ({
        ...current,
        source_resume_id: result.resume_id,
        title: `${result.original_filename.replace(/\.(pdf|docx)$/i, "")} - Imported`,
        full_name: current.full_name || profile?.full_name || "",
        email: current.email || profile?.email || "",
        skills: (result.detected_skills || [])
          .map((skill) => skill.name)
          .filter(Boolean)
          .join(", "),
        education: extractedToLines(
          result.structured_data?.education
        ),
        experience: extractedToLines(
          result.structured_data?.experience
        ),
        projects: extractedToLines(
          result.structured_data?.projects
        ),
        certifications: extractedToLines(
          result.structured_data?.certifications
        ),
      }));

      setMessage(
        `Resume imported successfully. ${result.total_skills_detected} skills detected. Review the extracted information and click Save Resume to create your editable copy.`
      );

      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to import resume."
      );
    } finally {
      setImporting(false);
    }
  }

  function loadDocument(document: ResumeDocument) {
    const contact = document.contact || {};

    setEditingId(document.id);

    setForm({
      ...initialForm,
      profile_id: document.profile_id,
      source_resume_id:
        (document as ResumeDocument & {
          source_resume_id?: number | null;
        }).source_resume_id ?? null,
      title: document.title,
      template: document.template,
      full_name: String(contact.full_name || ""),
      email: String(contact.email || ""),
      phone: String(contact.phone || ""),
      location: String(contact.location || ""),
      linkedin: String(contact.linkedin || ""),
      github: String(contact.github || ""),
      summary: document.summary || "",
      skills: document.skills
        .map((item) => String(item.name || ""))
        .filter(Boolean)
        .join(", "),
      education: itemsToLines(document.education),
      experience: itemsToLines(document.experience),
      projects: itemsToLines(document.projects),
      certifications: itemsToLines(document.certifications),
    });

    setMessage("");
    setError("");

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }

  async function saveResume() {
    setError("");
    setMessage("");

    if (!form.profile_id) {
      setError("Please create a profile before creating a resume.");
      return;
    }

    if (!form.full_name.trim() || !form.email.trim()) {
      setError("Full name and email are required.");
      return;
    }

    setSaving(true);

    const data: ResumeDocumentInput & {
      source_resume_id: number | null;
    } = {
      profile_id: form.profile_id,
      source_resume_id: form.source_resume_id,
      title: form.title,
      template: form.template,
      contact: {
        full_name: form.full_name,
        email: form.email,
        phone: form.phone,
        location: form.location,
        linkedin: form.linkedin,
        github: form.github,
      },
      summary: form.summary,
      skills: form.skills
        .split(",")
        .map((name) => name.trim())
        .filter(Boolean)
        .map((name) => ({ name })),
      education: linesToItems(form.education),
      experience: linesToItems(form.experience),
      projects: linesToItems(form.projects),
      certifications: linesToItems(form.certifications),
    };

    try {
      if (editingId) {
        await updateResumeDocument(editingId, data);
        setMessage("Resume updated successfully.");
      } else {
        const created = await createResumeDocument(data);
        setEditingId(created.resume.id);
        setMessage("Resume created successfully.");
      }

      const result = await getResumeDocuments();
      setDocuments(result.resumes);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to save resume."
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleDownloadDocx() {
    if (!editingId) {
      setError("Save this resume first, then download the DOCX.");
      return;
    }

    setError("");
    setMessage("");
    setDownloading(true);

    try {
      await downloadResumeDocx(editingId);
      setMessage("DOCX downloaded successfully.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to download DOCX."
      );
    } finally {
      setDownloading(false);
    }
  }

  async function removeResume(id: number) {
    if (!window.confirm("Delete this Resume Studio document?")) {
      return;
    }

    try {
      await deleteResumeDocument(id);

      setDocuments((current) =>
        current.filter((document) => document.id !== id)
      );

      if (editingId === id) {
        resetForm();
      }

      setMessage("Resume document deleted.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to delete resume."
      );
    }
  }

  if (loading) {
    return <div style={{ padding: 30 }}>Loading Resume Studio...</div>;
  }

  if (profiles.length === 0) {
    return (
      <div style={{ padding: 30 }}>
        <h2>Resume Studio</h2>
        <p>Please create your profile first, then return to Resume Studio.</p>
      </div>
    );
  }

  const field = (
    label: string,
    key: keyof FormState,
    placeholder = ""
  ) => (
    <label className="resume-field">
      {label}
      <input
        style={inputStyle}
        value={String(form[key] ?? "")}
        placeholder={placeholder}
        onChange={(event) =>
          updateField(key, event.target.value as never)
        }
      />
    </label>
  );

  const textArea = (
    label: string,
    key: keyof FormState,
    placeholder: string
  ) => (
    <label className="resume-field">
      {label}
      <textarea
        style={{
          ...inputStyle,
          minHeight: 105,
          resize: "vertical",
          fontFamily: "inherit",
        }}
        value={String(form[key] ?? "")}
        placeholder={placeholder}
        onChange={(event) =>
          updateField(key, event.target.value as never)
        }
      />
    </label>
  );

  const previewSection = (heading: string, value: string) => {
    const entries = getEntries(value);

    if (!entries.length) return null;

    return (
      <section className="resume-section" key={heading}>
        <h3>{heading}</h3>

        {entries.map((entry, index) => {
          if (heading === "Education") {
            const education = formatEducation(entry);

            return (
              <div className="resume-entry resume-education" key={index}>
                <strong className="resume-entry-title">
                  {education.title}
                </strong>

                {education.details && (
                  <p className="resume-entry-details">
                    {education.details}
                  </p>
                )}

                {education.remaining && (
                  <p className="resume-entry-details">
                    {education.remaining}
                  </p>
                )}
              </div>
            );
          }

          if (heading === "Certifications") {
            const certification = formatCertification(entry);

            return (
              <div className="resume-entry resume-certification" key={index}>
                <strong className="resume-entry-title">
                  {certification.title}
                </strong>

                {certification.details && (
                  <p className="resume-entry-details">
                    {certification.details}
                  </p>
                )}
              </div>
            );
          }

          if (heading === "Projects") {
            const structuredMatch = entry.match(
              /^(?:title:\s*)?(.+?)\s*\|\s*description:\s*([\s\S]*)$/i
            );

            const simpleMatch = !structuredMatch
              ? entry.match(/^(.+?)\s+[—–]\s+([\s\S]+)$/)
              : null;

            const match = structuredMatch || simpleMatch;

            if (match) {
              return (
                <div className="resume-entry resume-project" key={index}>
                  <strong className="resume-project-title">
                    {match[1].replace(/^title:\s*/i, "").trim()}
                  </strong>
                  <p className="resume-project-description">
                    {match[2].trim()}
                  </p>
                </div>
              );
            }
          }

          return (
            <p className="resume-entry" key={index}>
              {entry}
            </p>
          );
        })}
      </section>
    );
  };

  const skillItems = form.skills
    .split(",")
    .map((skill) => skill.trim())
    .filter(Boolean);

  return (
    <div
      className="resume-studio"
      style={{ padding: 24, maxWidth: 1500, margin: "0 auto" }}
    >
      <style>{`
        .resume-studio {
          color: #1e293b;
        }

        .resume-studio h1,
        .resume-studio h2,
        .resume-studio h3,
        .resume-studio p {
          margin-top: 0;
        }

        .resume-field {
          display: block;
          margin-bottom: 14px;
          color: #334155;
          font-size: 13px;
          font-weight: 600;
        }

        .resume-workspace {
          display: grid;
          grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
          gap: 22px;
          align-items: start;
        }

        .resume-paper {
          width: 100%;
          max-width: 816px;
          min-height: 1056px;
          margin: 0 auto;
          padding: 48px 55px;
          box-sizing: border-box;
          background: #ffffff;
          color: #1f2937;
          border: 1px solid #dbe1e8;
          box-shadow: 0 5px 22px rgba(15, 23, 42, 0.08);
          font-family: Arial, Helvetica, sans-serif;
          font-size: 13px;
          line-height: 1.55;
          overflow-wrap: anywhere;
        }

        .resume-paper.india {
          max-width: 794px;
          min-height: 1123px;
        }

        .resume-name {
          margin: 0 0 8px;
          text-align: center;
          font-size: 27px;
          line-height: 1.2;
          letter-spacing: 0.8px;
          font-weight: 700;
          color: #111827;
          text-transform: uppercase;
        }

        .resume-contact {
          text-align: center;
          color: #475569;
          font-size: 11px;
          margin-bottom: 5px;
          line-height: 1.6;
        }

        .resume-links {
          text-align: center;
          color: #334155;
          font-size: 10px;
          margin-bottom: 17px;
          overflow-wrap: anywhere;
        }

        .resume-section {
          margin-top: 14px;
          break-inside: auto;
          page-break-inside: auto;
        }

        .resume-section h3 {
          font-size: 13px;
          letter-spacing: 0.8px;
          font-weight: 700;
          color: #1e3a5f;
          border-bottom: 1.5px solid #64748b;
          padding-bottom: 5px;
          margin-bottom: 8px;
          text-transform: uppercase;
        }

        .resume-section p {
          margin-bottom: 6px;
          white-space: pre-wrap;
        }

        .resume-entry {
          padding-left: 2px;
          margin-bottom: 7px;
          overflow-wrap: anywhere;
        }

        .resume-entry-title {
          display: block;
          color: #172b4d;
          font-size: 13px;
          line-height: 1.4;
          margin-bottom: 2px;
        }

        .resume-entry-details {
          margin: 0 0 4px !important;
          padding-left: 2px;
          color: #475569;
          font-size: 12px;
          line-height: 1.45;
        }

        .resume-education,
        .resume-certification {
          margin-bottom: 8px;
          break-inside: avoid;
          page-break-inside: avoid;
        }

        .resume-summary {
          white-space: pre-wrap;
          margin-bottom: 0;
        }

        .resume-project {
          margin-bottom: 10px;
          break-inside: avoid;
          page-break-inside: avoid;
        }

        .resume-project-title {
          display: block;
          color: #172b4d;
          font-size: 13px;
          font-weight: 700;
          line-height: 1.4;
          margin-bottom: 3px;
        }

        .resume-project-description {
          margin: 0 0 5px !important;
          padding-left: 2px;
          line-height: 1.5;
        }

        .resume-skills {
          display: flex;
          flex-wrap: wrap;
          gap: 7px;
        }

        .resume-skill {
          display: inline-block;
          background: #f1f5f9;
          border: 1px solid #dbe3ed;
          border-radius: 4px;
          padding: 4px 8px;
          font-size: 11px;
          color: #334155;
        }

        .resume-actions {
          display: flex;
          flex-wrap: wrap;
          gap: 9px;
          margin-top: 16px;
        }

        .resume-saved-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 12px;
          padding: 14px 0;
          border-bottom: 1px solid #e5e7eb;
        }

        @media (max-width: 950px) {
          .resume-workspace {
            grid-template-columns: 1fr;
          }

          .resume-paper {
            min-height: auto;
            padding: 30px 24px;
          }
        }

        @media (max-width: 550px) {
          .resume-saved-item {
            align-items: flex-start;
            flex-direction: column;
          }
        }

        @media print {
          @page {
            size: A4 portrait;
            margin: 8mm;
          }

          .app-shell {
            display: block !important;
            width: 100% !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            background: #ffffff !important;
          }

          .sidebar {
            display: none !important;
          }

          .main-content {
            display: block !important;
            width: 100% !important;
            max-width: none !important;
            margin: 0 !important;
            padding: 0 !important;
          }

          .topbar {
            display: none !important;
          }

          .resume-studio {
            display: block !important;
            width: 100% !important;
            max-width: none !important;
            margin: 0 !important;
            padding: 0 !important;
            box-sizing: border-box !important;
          }

          html,
          body,
          #root {
            width: 100% !important;
            height: auto !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: visible !important;
            background: #ffffff !important;
          }

          body * {
            visibility: hidden !important;
          }

          .resume-workspace {
            display: block !important;
            width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
          }

          .resume-editor {
            display: none !important;
          }

          .resume-preview-shell {
            display: block !important;
            width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
            visibility: visible !important;
          }

          .resume-preview-shell > div {
            display: block !important;
            position: static !important;
            width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
            border: none !important;
            box-shadow: none !important;
            background: #ffffff !important;
            visibility: visible !important;
          }

          .resume-preview-shell .resume-actions {
            display: none !important;
          }

          .resume-preview-shell > div > p {
            display: none !important;
          }

          .resume-paper,
          .resume-paper * {
            visibility: visible !important;
          }

          .resume-paper {
            display: block !important;
            position: static !important;
            width: 100% !important;
            max-width: 100% !important;
            min-width: 0 !important;
            height: auto !important;
            min-height: 0 !important;
            max-height: none !important;
            margin: 0 !important;
            padding: 5mm !important;
            box-sizing: border-box !important;
            border: none !important;
            border-radius: 0 !important;
            box-shadow: none !important;
            background: #ffffff !important;
            color: #111827 !important;
            font-family: Arial, Helvetica, sans-serif !important;
            font-size: 10.5pt !important;
            line-height: 1.45 !important;
            overflow: visible !important;
            transform: none !important;
            zoom: 1 !important;
            break-before: auto !important;
            break-after: avoid !important;
            page-break-before: auto !important;
            page-break-after: avoid !important;
          }

          .resume-paper.india {
            min-height: 0 !important;
            height: auto !important;
            max-width: 100% !important;
          }

          .resume-paper .resume-name {
            font-size: 22px !important;
            margin-bottom: 5px !important;
          }

          .resume-paper .resume-contact {
            font-size: 10px !important;
            margin-bottom: 3px !important;
          }

          .resume-paper .resume-links {
            font-size: 9px !important;
            margin-bottom: 8px !important;
          }

          .resume-paper .resume-section {
            margin-top: 9px !important;
            break-inside: auto !important;
            page-break-inside: auto !important;
          }

          .resume-paper .resume-section h3 {
            font-size: 10px !important;
            margin-bottom: 5px !important;
            padding-bottom: 3px !important;
          }

          .resume-paper .resume-entry {
            font-size: 10pt !important;
            margin-bottom: 5px !important;
            break-inside: avoid !important;
            page-break-inside: avoid !important;
          }

          .resume-paper .resume-entry-title {
            font-size: 10.5pt !important;
          }

          .resume-paper .resume-entry-details {
            font-size: 9.5pt !important;
          }

          .resume-paper .resume-project {
            margin-bottom: 7px !important;
            break-inside: avoid !important;
            page-break-inside: avoid !important;
          }

          .resume-paper .resume-project-title {
            font-size: 10.5pt !important;
            margin-bottom: 2px !important;
          }

          .resume-paper .resume-project-description {
            font-size: 10pt !important;
            line-height: 1.4 !important;
            margin-bottom: 4px !important;
          }

          .resume-paper .resume-skill {
            font-size: 9.5px !important;
            padding: 2px 5px !important;
          }

          .resume-paper img {
            max-width: 100% !important;
          }

          .resume-header,
          .resume-saved {
            display: none !important;
          }
        }
      `}</style>

      <div className="resume-header" style={{ marginBottom: 24 }}>
        <h1 style={{ marginBottom: 6 }}>Resume Studio</h1>
        <p style={{ color: "#64748b" }}>
          Create, edit and manage professional resumes in one place.
        </p>
      </div>

      {message && (
        <p style={{ color: "#15803d", fontWeight: 600 }}>{message}</p>
      )}

      {error && (
        <p style={{ color: "#dc2626", fontWeight: 600 }}>{error}</p>
      )}

      <div className="resume-workspace">
        <div className="resume-editor">
          <div style={cardStyle}>
            <h2>Import Existing Resume</h2>
            <p style={{ color: "#64748b", fontSize: 13 }}>
              Upload a PDF or DOCX file. SkillGraph will extract available
              information so you can review and edit it.
            </p>

            <label className="resume-field">
              Choose PDF or DOCX file
              <input
                type="file"
                accept=".pdf,.docx"
                style={inputStyle}
                disabled={importing}
                onChange={async (event) => {
                  const file = event.target.files?.[0];
                  event.target.value = "";

                  if (file) {
                    await importResume(file);
                  }
                }}
              />
            </label>

            <p style={{ color: "#64748b", fontSize: 12, marginBottom: 0 }}>
              Maximum file size: 5 MB. Your uploaded original is stored
              separately from your editable Resume Studio document.
            </p>

            {importing && (
              <p style={{ color: "#2563eb", fontWeight: 600 }}>
                Importing and analyzing your resume...
              </p>
            )}
          </div>

          <div style={cardStyle}>
            <h2>{editingId ? "Edit Resume" : "Create New Resume"}</h2>

            <label className="resume-field">
              Profile
              <select
                style={inputStyle}
                value={form.profile_id}
                onChange={(event) => {
                  const id = Number(event.target.value);
                  const profile = profiles.find((item) => item.id === id);

                  setForm((current) => ({
                    ...current,
                    profile_id: id,
                    full_name: profile?.full_name || current.full_name,
                    email: profile?.email || current.email,
                  }));
                }}
              >
                {profiles.map((profile) => (
                  <option key={profile.id} value={profile.id}>
                    {profile.full_name}
                  </option>
                ))}
              </select>
            </label>

            {field("Resume title", "title")}

            <label className="resume-field">
              Resume format
              <select
                style={inputStyle}
                value={form.template}
                onChange={(event) =>
                  updateField(
                    "template",
                    event.target.value as "india" | "us"
                  )
                }
              >
                <option value="india">Indian Resume</option>
                <option value="us">US Resume</option>
              </select>
            </label>
          </div>

          <div style={cardStyle}>
            <h3>Personal Information</h3>
            {field("Full name", "full_name")}
            {field("Email", "email")}
            {field("Phone", "phone")}
            {field("Location", "location", "City, Country")}
            {field("LinkedIn URL", "linkedin")}
            {field("GitHub / Portfolio URL", "github")}
          </div>

          <div style={cardStyle}>
            <h3>Professional Summary</h3>
            {textArea(
              "Summary",
              "summary",
              "Write a short professional introduction..."
            )}
          </div>

          <div style={cardStyle}>
            <h3>Skills</h3>
            {textArea(
              "Skills (comma separated)",
              "skills",
              "Python, SQL, React, Machine Learning"
            )}
          </div>

          <div style={cardStyle}>
            <h3>Education</h3>
            {textArea(
              "One entry per line",
              "education",
              "Degree, institution, graduation year"
            )}
          </div>

          <div style={cardStyle}>
            <h3>Experience</h3>
            {textArea(
              "One entry per line",
              "experience",
              "Role, organization, dates and responsibilities"
            )}
          </div>

          <div style={cardStyle}>
            <h3>Projects</h3>
            {textArea(
              "One entry per line",
              "projects",
              "Project name, technologies and your contribution"
            )}
          </div>

          <div style={cardStyle}>
            <h3>Certifications</h3>
            {textArea(
              "One entry per line",
              "certifications",
              "Certification name and issuing organization"
            )}
          </div>

          <div className="resume-actions">
            <button
              type="button"
              style={{
                ...buttonStyle,
                background: "#2563eb",
                color: "white",
              }}
              onClick={saveResume}
              disabled={saving || importing || downloading}
            >
              {saving
                ? "Saving..."
                : editingId
                  ? "Update Resume"
                  : "Save Resume"}
            </button>

            <button
              type="button"
              style={{
                ...buttonStyle,
                background: "#e5e7eb",
                color: "#1e293b",
              }}
              onClick={resetForm}
            >
              New Resume
            </button>
          </div>
        </div>

        <div className="resume-preview-shell">
          <div
            style={{
              ...cardStyle,
              position: "sticky",
              top: 15,
              padding: 16,
            }}
          >
            <div
              className="resume-actions"
              style={{
                justifyContent: "space-between",
                alignItems: "center",
                marginTop: 0,
                marginBottom: 16,
              }}
            >
              <h2 style={{ margin: 0 }}>Live Resume Preview</h2>

              <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                <button
                  type="button"
                  style={{
                    ...buttonStyle,
                    background: "#0f172a",
                    color: "#ffffff",
                  }}
                  onClick={() => window.print()}
                >
                  Print / Save as PDF
                </button>

                <button
                  type="button"
                  style={{
                    ...buttonStyle,
                    background: "#107c10",
                    color: "#ffffff",
                    opacity: !editingId || downloading ? 0.6 : 1,
                  }}
                  onClick={handleDownloadDocx}
                  disabled={!editingId || downloading}
                >
                  {downloading ? "Preparing DOCX..." : "Download DOCX"}
                </button>
              </div>
            </div>

            <div className={`resume-paper ${form.template}`}>
              <header>
                <h1 className="resume-name">
                  {form.full_name || "YOUR NAME"}
                </h1>

                <div className="resume-contact">
                  {[form.email, form.phone, form.location]
                    .filter(Boolean)
                    .join(" | ")}
                </div>

                <div className="resume-links">
                  {[form.linkedin, form.github]
                    .filter(Boolean)
                    .join(" | ")}
                </div>
              </header>

              {form.summary.trim() && (
                <section className="resume-section">
                  <h3>Professional Summary</h3>
                  <p className="resume-summary">{form.summary}</p>
                </section>
              )}

              {skillItems.length > 0 && (
                <section className="resume-section">
                  <h3>Technical Skills</h3>
                  <div className="resume-skills">
                    {skillItems.map((skill, index) => (
                      <span className="resume-skill" key={index}>
                        {skill}
                      </span>
                    ))}
                  </div>
                </section>
              )}

              {previewSection("Education", form.education)}
              {previewSection("Professional Experience", form.experience)}
              {previewSection("Projects", form.projects)}
              {previewSection("Certifications", form.certifications)}
            </div>

            <p
              style={{
                color: "#64748b",
                fontSize: 12,
                marginTop: 14,
                marginBottom: 0,
              }}
            >
              Your preview updates as you type. Use Print / Save as PDF to
              open your browser's print dialog, or download an editable DOCX.
              Actual page count depends on the amount of content.
            </p>
          </div>
        </div>
      </div>

      <div className="resume-saved" style={cardStyle}>
        <h2>My Saved Resumes</h2>

        {documents.length === 0 ? (
          <p>No saved resumes yet.</p>
        ) : (
          documents.map((document) => (
            <div className="resume-saved-item" key={document.id}>
              <div>
                <strong>{document.title}</strong>
                <div style={{ color: "#64748b", fontSize: 12 }}>
                  {document.template.toUpperCase()} format · Resume #
                  {document.id}
                </div>
              </div>

              <div style={{ display: "flex", gap: 8 }}>
                <button
                  type="button"
                  style={{
                    ...buttonStyle,
                    background: "#e0ecff",
                    color: "#1d4ed8",
                  }}
                  onClick={() => loadDocument(document)}
                >
                  Edit
                </button>

                <button
                  type="button"
                  style={{
                    ...buttonStyle,
                    background: "#fee2e2",
                    color: "#b91c1c",
                  }}
                  onClick={() => removeResume(document.id)}
                >
                  Delete
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
