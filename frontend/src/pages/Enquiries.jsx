import {
  Plus,
  Send,
  X,
  ArrowLeft,
  ArrowUpRight,
  MessageSquare,
  FileText,
  LockKeyhole,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { ContentSkeleton } from "../components/Loading";
import {
  Link,
  useNavigate,
  useParams,
  useSearchParams,
} from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../context/AuthContext";

const statusLabels = {
  open: "Open",
  in_review: "In Review",
  waiting_user: "Awaiting Response",
  resolved: "Resolved",
};
const stamp = (value) =>
  new Date(
    /(?:Z|[+-]\d{2}:\d{2})$/.test(value) ? value : value + "Z",
  ).toLocaleString();
const input =
  "w-full p-3 mt-2 border border-slate-300 dark:border-slate-700 rounded-xl bg-white dark:bg-slate-950";
const button =
  "px-4 py-3 rounded-xl bg-blue-600 text-white font-semibold disabled:opacity-60";
export function Enquiries() {
  const { id } = useParams(),
    [query] = useSearchParams(),
    navigate = useNavigate(),
    { user } = useAuth();
  const [rows, setRows] = useState([]),
    [thread, setThread] = useState(null),
    [text, setText] = useState(""),
    [file, setFile] = useState(null);
  const [status, setStatus] = useState("open"),
    [resolution, setResolution] = useState(""),
    [busy, setBusy] = useState(true),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [retry, setRetry] = useState(null);
  const key = useRef(crypto.randomUUID()),
    heading = useRef(null);
  const type = query.get("type"),
    related = Number(query.get("related"));
  const creating =
    !id && ["donor_payment", "support_delivery"].includes(type) && related > 0;
  useEffect(() => {
    let active = true;
    setBusy(true);
    setThread(null);
    api
      .get(id ? `/enquiries/${id}` : "/enquiries")
      .then((data) => {
        if (active) {
          if (id) {
            setThread(data);
            setStatus(data.status);
          } else setRows(data);
        }
      })
      .catch((e) => {
        if (active) setError(e.message);
      })
      .finally(() => {
        if (active) {
          setBusy(false);
          heading.current?.focus();
        }
      });
    return () => {
      active = false;
    };
  }, [id]);
  const run = async (work) => {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await work();
    } catch (e) {
      setError(e.message || "Unable to update this enquiry.");
    } finally {
      setBusy(false);
    }
  };
  const attach = async (saved, message) => {
    if (!file) return;
    try {
      const data = await api.uploadFile(
        `/enquiries/${saved.enquiry_id}/messages/${message.message_id}/evidence`,
        file,
      );
      setThread(data);
      setFile(null);
      setRetry(null);
    } catch (e) {
      setRetry({
        enquiry: saved.enquiry_id,
        message: message.message_id,
        file,
      });
      throw Error(
        `Your message is saved. Evidence upload failed; retry the attachment below without posting another message. ${e.message}`,
      );
    }
  };
  const send = (event) => {
    event.preventDefault();
    run(async () => {
      const data = await api.post(
        id ? `/enquiries/${id}/messages` : "/enquiries",
        {
          message: text,
          client_key: key.current,
          ...(!id ? { enquiry_type: type, related_id: related } : {}),
        },
      );
      setThread(data);
      setText("");
      key.current = crypto.randomUUID();
      if (!id) navigate(`/enquiries/${data.enquiry_id}`, { replace: true });
      await attach(data, data.messages.at(-1));
      setNotice(
        "Message saved. This enquiry does not change financial records.",
      );
    });
  };
  const viewFile = (message) =>
    run(async () => {
      const access = await api.get(
        `/enquiries/${thread.enquiry_id}/messages/${message.message_id}/evidence/access`,
      );
      await api.openPrivateFile(access.url);
    });
  return (
    <section className="max-w-4xl mx-auto space-y-5 pb-8">
      <header className="aid-page-intro">
        <span className="aid-eyebrow">
          <LockKeyhole aria-hidden="true" size={14} /> Private support
        </span>
        <h2 ref={heading} tabIndex={-1} className="text-2xl font-bold mt-2">
          {thread
            ? `${thread.enquiry_type === "donor_payment" ? "Payment" : "Support Delivery"} Enquiry`
            : "Private enquiries"}
        </h2>
        <p className="mt-2 text-slate-600 dark:text-slate-300">
          Saved conversations with Administrators, not live chat. Do not include
          bank passwords, diagnoses or unnecessary medical details.
        </p>
        {(id || creating) && (
          <Link to="/enquiries" className="aid-secondary-link mt-4">
            <ArrowLeft aria-hidden="true" size={16} />
            Back to Enquiries
          </Link>
        )}
      </header>
      {error && (
        <p
          role="alert"
          className="p-4 border border-red-300 rounded-xl text-red-700 dark:text-red-300"
        >
          {error}
        </p>
      )}
      {notice && (
        <p role="status" className="p-4 border rounded-xl">
          {notice}
        </p>
      )}
      {retry && (
        <button
          type="button"
          disabled={busy}
          className={button}
          onClick={() =>
            run(async () => {
              const data = await api.uploadFile(
                `/enquiries/${retry.enquiry}/messages/${retry.message}/evidence`,
                retry.file,
              );
              setThread(data);
              setRetry(null);
              setFile(null);
              setNotice("Private attachment saved to your existing message.");
            })
          }
        >
          Retry saved message attachment
        </button>
      )}
      {busy && !thread ? (
        <ContentSkeleton
          variant="conversation"
          message="Loading private conversations"
        />
      ) : thread ? (
        <>
          <section
            aria-label="Enquiry summary"
            className="aid-enquiry-summary flex flex-wrap items-start justify-between gap-4"
          >
            <div className="min-w-0 space-y-1">
              <p className="aid-eyebrow">
                <FileText aria-hidden="true" size={14} />
                Related support request
              </p>
              <p className="font-semibold wrap-break-word">
                {thread.request_title || "Linked support request"}
              </p>
              {thread.transaction_reference && (
                <p className="text-sm break-all">
                  Transaction reference: {thread.transaction_reference}
                </p>
              )}
            </div>
            <span className="shrink-0 rounded-full bg-teal-100 text-teal-950 dark:bg-teal-900 dark:text-teal-50 px-3 py-1 text-sm font-semibold">
              {statusLabels[thread.status] || thread.status}
            </span>
            {thread.resolution && (
              <details className="w-full text-sm">
                <summary className="cursor-pointer font-semibold">
                  Resolution / latest status note
                </summary>
                <p className="mt-2 whitespace-pre-wrap wrap-break-word">
                  {thread.resolution}
                </p>
              </details>
            )}
            {thread.status !== "resolved" && (
              <a href="#enquiry-reply" className="aid-secondary-link">Write a reply</a>
            )}
            <details className="aid-conversation-info w-full text-xs text-slate-600 dark:text-slate-300">
              <summary className="cursor-pointer">
                About this saved conversation
              </summary>
              <p className="mt-2">
                An enquiry or reply cannot verify a donation, initiate payment
                or change a campaign balance.
              </p>
            </details>
          </section>
          <ol aria-label="Message history" className="space-y-3">
            {thread.messages.map((message) =>
              message.is_status_event ? (
                <li
                  key={message.message_id}
                  className="mx-auto max-w-prose text-center text-xs text-slate-600 dark:text-slate-300 py-3"
                >
                  <p className="font-semibold">
                    Status update · {stamp(message.created_at)}
                  </p>
                  <p className="mt-1 wrap-break-word">{message.message}</p>
                </li>
              ) : (
                <li
                  key={message.message_id}
                  className={`max-w-[92%] sm:max-w-[78%] p-4 sm:p-5 rounded-2xl border ${message.sender_role === "admin" ? "ml-auto bg-teal-100 text-teal-950 border-teal-200 dark:bg-teal-900 dark:text-teal-50 dark:border-teal-700 rounded-tr-sm" : "mr-auto bg-white text-slate-900 border-slate-300 dark:bg-slate-800 dark:text-slate-100 dark:border-slate-600 rounded-tl-sm"}`}
                >
                  <p className="text-sm font-semibold">
                    {message.sender_role === "admin"
                      ? "Administrator"
                      : message.sender_role === "donor"
                        ? "Donor"
                        : "Student"}{" "}
                    · {stamp(message.created_at)}
                  </p>
                  <p className="mt-3 whitespace-pre-wrap wrap-break-word">
                    {message.message}
                  </p>
                  {message.evidence_available && (
                    <button
                      type="button"
                      disabled={busy}
                      className="underline mt-3"
                      onClick={() => viewFile(message)}
                    >
                      Open attached evidence
                    </button>
                  )}
                </li>
              ),
            )}
          </ol>
          {thread.status === "resolved" && (
            <p role="status" className="aid-conversation-info text-sm">
              This enquiry is resolved. Replies are closed until an Administrator reopens it using Manage Enquiry Status.
            </p>
          )}
          {user.role === "admin" && (
            <details className="border rounded-xl p-4">
              <summary className="cursor-pointer font-semibold">
                Manage Enquiry Status
              </summary>
              <p className="mt-2 text-sm">
                Changing status is separate from replying. It records a status
                event, not a chat reply.
              </p>
              <form
                className="p-5 border rounded-2xl space-y-3"
                onSubmit={(event) => {
                  event.preventDefault();
                  run(async () => {
                    const result = await api.put(`/enquiries/${id}/status`, {
                      status,
                      resolution: resolution || null,
                    });
                    setThread(result);
                    setNotice(
                      "Status saved; the requester is notified of a meaningful change.",
                    );
                  });
                }}
              >
                <h3 className="sr-only">Administrator resolution</h3>
                <label htmlFor="enquiry-status" className="block">
                  Status
                  <select
                    id="enquiry-status"
                    className={input}
                    value={status}
                    onChange={(e) => setStatus(e.target.value)}
                  >
                    {["open", "in_review", "waiting_user", "resolved"].map(
                      (value) => (
                        <option key={value} value={value}>
                          {statusLabels[value]}
                        </option>
                      ),
                    )}
                  </select>
                </label>
                <label htmlFor="resolution" className="block">
                  Resolution or status explanation (required for resolution)
                  <textarea
                    id="resolution"
                    value={resolution}
                    onChange={(e) => setResolution(e.target.value)}
                    required={status === "resolved"}
                    minLength={10}
                    maxLength={1000}
                    className={input}
                  />
                </label>
                <button disabled={busy} className={button}>
                  Save Status
                </button>
              </form>
            </details>
          )}
        </>
      ) : !creating ? (
        <ul className="space-y-3">
          {rows.map((row) => (
            <li key={row.enquiry_id}>
              <Link
                className="aid-enquiry-card"
                to={`/enquiries/${row.enquiry_id}`}
              >
                <span className="aid-icon-tile">
                  <MessageSquare aria-hidden="true" size={22} />
                </span>
                <span className="min-w-0 flex-1">
                  <span className="block font-semibold">
                    {row.enquiry_type === "donor_payment"
                      ? "Payment"
                      : "Support delivery"}{" "}
                    enquiry
                  </span>
                  <span className="block text-sm mt-1 wrap-break-word">
                    {row.request_title || "Linked support request"}
                  </span>
                  <span className="aid-enquiry-meta">
                    <span className={`aid-status aid-status--${row.status}`}>
                      {statusLabels[row.status] || row.status}
                    </span>
                    <span>
                      {row.messages.length}{" "}
                      {row.messages.length === 1 ? "message" : "messages"}
                    </span>
                  </span>
                </span>
                <ArrowUpRight
                  aria-hidden="true"
                  size={18}
                  className="shrink-0"
                />
              </Link>
            </li>
          ))}
          {!rows.length && (
            <li className="aid-empty-enquiries">
              <MessageSquare aria-hidden="true" size={28} />
              <h3 className="font-semibold mt-3">No private enquiries yet</h3>
              <p className="text-sm mt-2">
                Use Report a Payment Issue from Donation History, or Ask About
                My Support from an approved request.
              </p>
            </li>
          )}
        </ul>
      ) : null}
      {(creating || (thread && thread.status !== "resolved")) && (
        <form
          onSubmit={send}
          id="enquiry-reply" className="aid-enquiry-composer p-4 sm:p-5 border border-teal-600/30 bg-white dark:bg-slate-900 rounded-2xl space-y-3"
        >
          <h3 className="font-bold">
            {creating
              ? type === "donor_payment"
                ? "Report a Payment Issue"
                : "Ask About My Support"
              : "Reply to this enquiry"}
          </h3>
          {creating && (
            <p>
              Linked{" "}
              {type === "donor_payment"
                ? "donation"
                : "approved support request"}{" "}
              #{related}; ownership is checked by the server.
            </p>
          )}
          <div className="aid-composer-controls">
            <div className="shrink-0">
              <label
                htmlFor="enquiry-file"
                className="relative inline-flex p-3 rounded-xl border cursor-pointer focus-within:ring-2 focus-within:ring-teal-600"
              >
                <Plus aria-hidden="true" className="h-5 w-5" />
                <span className="sr-only">
                  Attach private evidence, PDF PNG or JPEG, maximum 5 MB
                </span>
                <input
                  id="enquiry-file"
                  type="file"
                  accept=".pdf,.png,.jpg,.jpeg"
                  className="sr-only"
                  disabled={busy || !!retry}
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                />
              </label>
            </div>
            <label htmlFor="enquiry-message" className="aid-composer-message min-w-0">
              <span className="block text-sm font-semibold">Your message</span>
              <textarea
                id="enquiry-message"
                value={text}
                onChange={(e) => setText(e.target.value)}
                required
                minLength={10}
                maxLength={3000}
                rows={2}
                className={input}
                placeholder="Type your message here…"
                aria-describedby="composer-help"
              />
            </label>
            <button disabled={busy || !!retry} className={button + " aid-composer-send inline-flex items-center justify-center"}>
              <Send aria-hidden="true" className="h-4 w-4 inline mr-1" />
              <span>Send</span>
            </button>
          </div>
          <p
            id="composer-help"
            className="text-xs text-slate-600 dark:text-slate-300"
          >
            10–3000 characters. Optional PDF, PNG or JPEG up to 5 MB. Messages
            are saved, not live chat.
          </p>
          {file && (
            <div className="flex gap-3 items-center text-sm">
              <span className="min-w-0 break-all">{file.name}</span>
              <button
                type="button"
                aria-label="Remove selected attachment"
                disabled={busy || !!retry}
                className="shrink-0 p-2 rounded-lg border"
                onClick={() => {
                  setFile(null);
                  document.getElementById("enquiry-file").value = "";
                }}
              >
                <X aria-hidden="true" className="h-4 w-4" />
              </button>
            </div>
          )}
        </form>
      )}
    </section>
  );
}
export default Enquiries;
