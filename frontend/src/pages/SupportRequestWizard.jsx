import { CheckCircle2, ArrowUpRight, PlusCircle } from "lucide-react";
import { PrivateUpload } from "../components/PrivateUpload";
import { useEffect, useRef, useState } from "react";
import { ContentSkeleton } from "../components/Loading";
import { Link } from "react-router-dom";
import { api, API_URL } from "../api";
import { formatMoney } from "../utils/money";
import {
  supportCategories,
  validateSupportDetails,
} from "../utils/supportRequest.js";

const initial = {
  title: "",
  category: "",
  custom_support: "",
  amount: "",
  urgency: "medium",
  explanation: "",
  functional_impact: "",
  institutional_verification: false,
  public_story: "",
  public_display_preference: "first_name_initial",
  public_consent: false,
};
const control =
  "w-full mt-2 p-3 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-800 dark:text-slate-100";
const button =
  "px-4 py-3 rounded-xl bg-blue-600 text-white font-semibold disabled:opacity-60";
const steps = [
  "Support Request Details",
  "Verification Evidence",
  "Public Campaign Information",
  "Review & Submit",
];
const evidenceTypes = {
  student_id_card: "Student ID card",
  matriculation_evidence: "Matriculation evidence",
  admission_registration: "Admission / registration evidence",
  university_support_office:
    "University disability/support office confirmation",
  medical_professional_report: "Medical or rehabilitation professional report",
  government_disability_certificate: "Government disability certificate",
  accessibility_assessment: "Accessibility assessment",
  support_cost_quote: "Support cost quote (additional only)",
};

export function SupportRequestWizard() {
  const [data, setData] = useState(initial),
    [draft, setDraft] = useState(null),
    [step, setStep] = useState(0);
  const [busy, setBusy] = useState(true),
    [error, setError] = useState(""),
    [status, setStatus] = useState(""),
    [errors, setErrors] = useState({});
  const [file, setFile] = useState(null),
    [kind, setKind] = useState("student_id_card");
  const [loadFailed, setLoadFailed] = useState(false),
    [reload, setReload] = useState(0);
  const revision = useRef(0),
    heading = useRef(null);
  const accept = (result) => {
    revision.current = result.revision;
    setDraft(result);
    return result;
  };
  useEffect(() => {
    let active = true;
    setBusy(true);
    setLoadFailed(false);
    setError("");
    api
      .get("/students/support-draft")
      .then((result) => {
        if (active) {
          accept(result);
          setData({ ...initial, ...result.data });
        }
      })
      .catch((e) => {
        if (active) {
          setError(e.message);
          setLoadFailed(true);
        }
      })
      .finally(() => {
        if (active) setBusy(false);
      });
    return () => {
      active = false;
    };
  }, [reload]);
  const change = (name, value) =>
    setData((previous) => ({ ...previous, [name]: value }));
  const move = (index) => {
    setStep(index);
    setError("");
    setErrors({});
    setTimeout(() => heading.current?.focus(), 0);
  };
  const run = async (work) => {
    setBusy(true);
    setError("");
    setStatus("");
    try {
      await work();
    } catch (e) {
      setError(
        e.message ||
          "Unable to complete this step. Your saved draft remains available.",
      );
    } finally {
      setBusy(false);
    }
  };
  const save = async () =>
    accept(
      await api.put("/students/support-draft", {
        revision: revision.current,
        data,
      }),
    );
  const next = () =>
    run(async () => {
      if (step === 0) {
        const issues = validateSupportDetails(data);
        setErrors(issues);
        if (Object.keys(issues).length) {
          setTimeout(
            () => document.getElementById(Object.keys(issues)[0])?.focus(),
            0,
          );
          return;
        }
      }
      await save();
      if (step === 0)
        accept(await api.post("/students/support-draft/prepare", {}));
      move(Math.min(step + 1, 3));
    });
  const upload = () =>
    run(async () => {
      if (!file) throw Error("Choose a PDF, PNG or JPEG first.");
      if (!draft?.request_id)
        throw Error("Save valid details in Step 1 before uploading.");
      await api.uploadFile(
        `/students/requests/${draft.request_id}/documents`,
        file,
        { document_type: kind },
      );
      accept(await api.get("/students/support-draft"));
      setFile(null);
      const input = document.getElementById("support-file");
      if (input) input.value = "";
      setStatus(
        "Private evidence saved. Failed uploads can be retried here without creating another request.",
      );
    });
  const submit = () =>
    run(async () => {
      await save();
      const result = accept(
        await api.post("/students/support-draft/submit", {}),
      );
      setStatus(
        result.application_status === "awaiting_institutional_verification"
          ? "Your support request is awaiting institutional verification. This is not successful verification or approval."
          : "Your support request has been submitted for administrator review. You can track its status from your dashboard.",
      );
    });
  const openDocument = (id) =>
    run(async () => {
      const access = await api.get(`/students/documents/${id}/access`);
      await api.openPrivateFile(access.url);
    });
  const field = (name, label, hint, textarea = false, optional = false) => (
    <div>
      <label htmlFor={name} className="font-semibold text-sm">
        {label}
        {optional ? " (optional)" : ""}
      </label>
      <p
        id={`${name}-help`}
        className="text-sm text-slate-600 dark:text-slate-300 mt-1"
      >
        {hint}
      </p>
      {textarea ? (
        <textarea
          required={!optional}
          id={name}
          value={data[name]}
          onChange={(e) => change(name, e.target.value)}
          rows={4}
          maxLength={name === "public_story" ? 3000 : 5000}
          className={control}
          aria-invalid={!!errors[name]}
          aria-describedby={`${name}-help${errors[name] ? ` ${name}-error` : ""}`}
        />
      ) : (
        <input
          required={!optional}
          id={name}
          value={data[name]}
          onChange={(e) => change(name, e.target.value)}
          maxLength={
            name === "title" ? 150 : name === "custom_support" ? 100 : 20
          }
          inputMode={name === "amount" ? "decimal" : undefined}
          className={control}
          aria-invalid={!!errors[name]}
          aria-describedby={`${name}-help${errors[name] ? ` ${name}-error` : ""}`}
        />
      )}
      {errors[name] && (
        <p
          id={`${name}-error`}
          role="alert"
          className="text-red-700 dark:text-red-300 mt-1"
        >
          {errors[name]}
        </p>
      )}
    </div>
  );
  if (busy && !draft)
    return (
      <ContentSkeleton
        variant="form"
        message="Loading your saved support request"
      />
    );
  if (loadFailed)
    return (
      <section className="max-w-2xl mx-auto p-6 border rounded-2xl space-y-4">
        <h2 className="text-xl font-bold">
          We couldn’t load your saved request
        </h2>
        <p role="alert">{error}</p>
        <p className="text-sm">
          Your saved information has not been replaced. Check the backend
          connection and database setup, then retry before editing.
        </p>
        <button
          type="button"
          className={button}
          onClick={() => setReload((value) => value + 1)}
        >
          Try loading again
        </button>
      </section>
    );
  return (
    <section className="max-w-4xl mx-auto space-y-6 pb-8">
      <header className="aid-page-intro">
        <p className="aid-eyebrow">Student support</p>
        <h2 className="text-2xl font-bold mt-1">New Support Request</h2>
        <p className="mt-2 text-slate-600 dark:text-slate-300">
          For students with physical disabilities. Explain the support you need,
          not your diagnosis. Payments remain under institutional control.
        </p>
      </header>
      {error && (
        <p
          role="alert"
          className="p-4 border border-red-300 rounded-xl text-red-700 dark:text-red-300"
        >
          {error}
        </p>
      )}
      {status && (
        <p role="status" className="p-4 border rounded-xl">
          {status}
        </p>
      )}
      {draft?.submitted_at ? (
        <div className="aid-submitted-request space-y-4">
          <span className="aid-icon-tile">
            <CheckCircle2 aria-hidden="true" size={24} />
          </span>
          <h3 className="font-bold text-xl">
            {draft.application_status === "awaiting_institutional_verification"
              ? "Your request is awaiting university verification"
              : `Your Support Request: ${draft.application_status.replaceAll("_", " ")}`}
          </h3>
          <p className="text-sm leading-relaxed">
            {draft.application_status === "approved"
              ? "Your request has been approved. Track funding, institution-managed payments and delivery from your dashboard."
              : "Your request is saved for administrator review. Nothing is published simply by submitting."}
          </p>
          <div className="flex flex-col sm:flex-row sm:flex-wrap gap-3">
          <Link className="aid-action-link" to="/student/dashboard">
            Track your support request
            <ArrowUpRight aria-hidden="true" size={17} />
          </Link>
          <button
            type="button"
            className="aid-secondary-link flex-wrap"
            onClick={() => {
              setData(initial);
              setDraft((previous) => ({
                ...previous,
                request_id: null,
                submitted_at: null,
                documents: [],
              }));
              move(0);
            }}
          >
            <PlusCircle aria-hidden="true" size={17} />
            Start another support request
          </button>
          </div>
          <p className="text-xs text-slate-600 dark:text-slate-300">
            A new request can only be submitted after existing support is
            closed.
          </p>
        </div>
      ) : (
        <>
          <nav aria-label="Support request steps">
            <ol className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              {steps.map((label, index) => (
                <li key={label}>
                  <button
                    type="button"
                    disabled={busy || index > step}
                    aria-current={index === step ? "step" : undefined}
                    onClick={() => move(index)}
                    className={`text-left w-full p-3 rounded-xl border ${index === step ? "border-blue-600 bg-blue-50 dark:bg-blue-950" : "border-slate-300 dark:border-slate-700"}`}
                  >
                    <span className="block text-xs">Step {index + 1}</span>
                    <span className="text-sm font-semibold">{label}</span>
                  </button>
                </li>
              ))}
            </ol>
          </nav>
          <p className="sr-only" role="status" aria-live="polite">
            Step {step + 1} of 4: {steps[step]}
          </p>
          <div className="p-5 sm:p-7 border border-slate-200 dark:border-slate-700 rounded-2xl bg-white dark:bg-slate-900 space-y-5">
            <h3 ref={heading} tabIndex={-1} className="text-xl font-bold">
              {steps[step]}
            </h3>
            {step === 0 && (
              <>
                {field(
                  "title",
                  "Request Title",
                  "For example: Accessible transport to lectures this semester",
                )}
                <div>
                  <label htmlFor="category" className="font-semibold text-sm">
                    What do you need support for?
                  </label>
                  <select
                    required
                    id="category"
                    value={data.category}
                    onChange={(e) => change("category", e.target.value)}
                    className={control}
                    aria-invalid={!!errors.category}
                    aria-describedby={
                      errors.category ? "category-error" : undefined
                    }
                  >
                    <option value="">Choose a support category</option>
                    {Object.entries(supportCategories).map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                  {errors.category && (
                    <p id="category-error" role="alert">
                      {errors.category}
                    </p>
                  )}
                </div>
                {data.category === "other" &&
                  field(
                    "custom_support",
                    "Please specify the support you need.",
                    "For example: An adapted workstation for practical classes",
                  )}
                <div className="grid sm:grid-cols-2 gap-5">
                  {field(
                    "amount",
                    "Amount Needed (₦)",
                    "For example: 150000.00",
                  )}
                  <div>
                    <label htmlFor="urgency" className="font-semibold text-sm">
                      Urgency Level
                    </label>
                    <select
                      id="urgency"
                      value={data.urgency}
                      onChange={(e) => change("urgency", e.target.value)}
                      className={control}
                    >
                      <option value="low">Low: planning ahead</option>
                      <option value="medium">
                        Medium: needed within one month
                      </option>
                      <option value="high">
                        High: urgently needed for studies or campus access
                      </option>
                    </select>
                  </div>
                </div>
                {field(
                  "explanation",
                  "Explain why you need this support",
                  data.category === "tuition"
                    ? "For example: Explain how your physical-disability-related circumstances affect your tuition/support need and continued study. Financial hardship alone does not establish eligibility. Avoid diagnoses and medical record numbers."
                    : "For example: My current mobility device needs replacement so I can travel between my accommodation and lecture halls. Explain the disability-related connection; do not include diagnoses or medical record numbers.",
                  true,
                )}
                {field(
                  "functional_impact",
                  "How does your disability-related situation affect this support need?",
                  "Add only a different practical barrier not already explained above, such as access to a laboratory or accommodation. Leave blank if this would repeat your explanation.",
                  true,
                  true,
                )}
              </>
            )}
            {step === 1 && (
              <>
                <p>
                  Provide <strong>A. Student-status evidence</strong> (ID,
                  matriculation or registration record), and{" "}
                  <strong>B. ONE disability-support pathway</strong> (support
                  office, professional report, government certificate or
                  accessibility assessment). Quotes are additional cost
                  evidence, not disability proof. A disability photograph is
                  never required.
                </p>
                <p className="font-semibold">
                  Don't have a document to verify your disability-related
                  support needs?
                </p>
                <label className="flex gap-3 p-4 border rounded-xl">
                  <input
                    type="checkbox"
                    checked={data.institutional_verification}
                    onChange={(e) => {
                      change("institutional_verification", e.target.checked);
                      setKind("student_id_card");
                      setFile(null);
                    }}
                    className="mt-1 shrink-0"
                  />
                  <span>
                    I don't currently have acceptable supporting documents. I'd
                    like my university to help verify my eligibility.
                    <span className="block text-sm mt-1">
                      Authorized university personnel must independently verify
                      eligibility. Your request remains private and pending
                      until verified. Student-status verification is separate.
                      Previously uploaded documents are retained.
                    </span>
                  </span>
                </label>
                <div>
                  <label htmlFor="evidence-kind" className="font-semibold">
                    Document category
                  </label>
                  <select
                    id="evidence-kind"
                    value={kind}
                    onChange={(e) => setKind(e.target.value)}
                    className={control}
                  >
                    {Object.entries(evidenceTypes)
                      .filter(
                        ([value]) =>
                          !data.institutional_verification ||
                          [
                            "student_id_card",
                            "matriculation_evidence",
                            "admission_registration",
                          ].includes(value),
                      )
                      .map(([value, label]) => (
                        <option key={value} value={value}>
                          {label}
                        </option>
                      ))}
                  </select>
                </div>
                <label htmlFor="support-file" className="block font-semibold">
                  Choose private evidence (PDF, PNG, JPEG, up to 5 MB)
                </label>
                <PrivateUpload
                  selectedFile={file}
                  id="support-file"
                  type="file"
                  accept=".pdf,.png,.jpg,.jpeg"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  className={control}
                />
                <button
                  type="button"
                  disabled={busy || !file}
                  onClick={upload}
                  className={button}
                >
                  Upload / retry private evidence
                </button>
                <ul className="space-y-2">
                  {draft?.documents?.map((d) => (
                    <li
                      key={d.document_id}
                      className="flex flex-wrap gap-3 justify-between border rounded-xl p-3"
                    >
                      <span>
                        {evidenceTypes[d.document_type] || d.document_type}
                      </span>
                      <button
                        type="button"
                        disabled={busy}
                        className="aid-inline-action"
                        onClick={() => openDocument(d.document_id)}
                      >
                        View {evidenceTypes[d.document_type] || "Document"}
                      </button>
                    </li>
                  ))}
                </ul>
              </>
            )}
            {step === 2 && (
              <>
                <p>
                  Your private explanation and evidence remain separate. Only an
                  approved, consented public story may appear to donors. You can
                  decline publication and still submit for private review.
                </p>
                {field(
                  "public_story",
                  "Tell donors how this support would help you.",
                  "Explain what you hope to achieve with this support and how it could improve your participation in university life. Avoid medical diagnoses, personal identification numbers or private medical records.",
                  true,
                  true,
                )}
                <label htmlFor="public-name" className="block font-semibold">
                  Public Name Display
                  <select
                    id="public-name"
                    value={data.public_display_preference}
                    onChange={(e) =>
                      change("public_display_preference", e.target.value)
                    }
                    className={control}
                  >
                    <option value="first_name_initial">
                      First name and last initial
                    </option>
                    <option value="anonymous">Anonymous student</option>
                    <option value="full_name">Full name</option>
                  </select>
                </label>
                <label className="flex gap-3 p-4 border rounded-xl">
                  <input
                    type="checkbox"
                    checked={data.public_consent}
                    onChange={(e) => change("public_consent", e.target.checked)}
                    className="mt-1 shrink-0"
                  />
                  <span>
                    I explicitly consent to publication of this public story and
                    selected name format after approval. My private explanation
                    and evidence must not be published.
                  </span>
                </label>
              </>
            )}
            {step === 3 && (
              <>
                <dl className="space-y-4 wrap-break-word">
                  {[
                    ["Request title", data.title],
                    [
                      "Support category",
                      supportCategories[data.category] +
                        (data.category === "other"
                          ? `: ${data.custom_support}`
                          : ""),
                    ],
                    ["Amount", `₦${formatMoney(data.amount || "0")}`],
                    ["Urgency", data.urgency],
                    ["Private explanation", data.explanation],
                    [
                      "Additional functional impact",
                      data.functional_impact || "Not provided (optional)",
                    ],
                    [
                      "Verification evidence",
                      draft?.documents
                        ?.map(
                          (d) =>
                            evidenceTypes[d.document_type] || d.document_type,
                        )
                        .join("; ") || "No uploaded evidence",
                    ],
                    [
                      "Institutional verification requested",
                      data.institutional_verification
                        ? "Yes: not yet verified"
                        : "No",
                    ],
                    [
                      "Public campaign story",
                      data.public_story || "No public story",
                    ],
                    [
                      "Public name preference",
                      data.public_display_preference.replaceAll("_", " "),
                    ],
                    [
                      "Publication consent",
                      data.public_consent
                        ? "Explicitly granted"
                        : "Not granted: request remains private",
                    ],
                  ].map(([label, value]) => (
                    <div key={label}>
                      <dt className="font-semibold">{label}</dt>
                      <dd className="mt-1 whitespace-pre-wrap">{value}</dd>
                    </div>
                  ))}
                </dl>
                <p className="text-sm">
                  Submission is not approval. A missing-evidence request
                  explicitly choosing institutional verification will remain
                  private and awaiting that check.
                </p>
              </>
            )}
          </div>
          <footer className="flex flex-wrap gap-3 justify-between">
            <div className="flex flex-wrap gap-3">
              <button
                type="button"
                disabled={busy}
                onClick={() =>
                  run(async () => {
                    await save();
                    setStatus(
                      "Draft saved securely. You can leave and resume from your dashboard.",
                    );
                  })
                }
                className="px-4 py-3 rounded-xl border font-semibold"
              >
                Save draft
              </button>
              <Link to="/student/dashboard" className="aid-secondary-link p-3">
                Exit to dashboard (save first)
              </Link>
            </div>
            <div className="flex gap-3">
              {step > 0 && (
                <button
                  type="button"
                  disabled={busy}
                  className="px-4 py-3 border rounded-xl"
                  onClick={() => move(step - 1)}
                >
                  Previous step
                </button>
              )}
              {step < 3 ? (
                <button
                  type="button"
                  disabled={busy}
                  className={button}
                  onClick={next}
                >
                  Save & continue
                </button>
              ) : (
                <button
                  type="button"
                  disabled={busy}
                  className={button}
                  onClick={submit}
                >
                  Submit Support Request
                </button>
              )}
            </div>
          </footer>
          <p className="text-sm text-slate-600 dark:text-slate-300">
            {busy
              ? "Saving or uploading…"
              : "Private drafts are stored on the server, not in browser local storage. Save before leaving."}
          </p>
        </>
      )}
    </section>
  );
}
export default SupportRequestWizard;
