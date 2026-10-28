import { Truck, Wallet, Info, MessageSquare } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../context/AuthContext";
import { formatMoney } from "../utils/money";

export function SupportDelivery({ request }) {
  const { user } = useAuth();
  const [progress, setProgress] = useState(null),
    [status, setStatus] = useState("in_progress"),
    [note, setNote] = useState(""),
    [error, setError] = useState(""),
    [saved, setSaved] = useState(""),
    [busy, setBusy] = useState(false);
  useEffect(() => {
    if (user.role === "student")
      api
        .get(`/students/requests/${request.request_id}/delivery`)
        .then(setProgress)
        .catch((e) => setError(e.message));
  }, [request.request_id, user.role]);
  return (
    <section aria-labelledby="support-delivery-heading" className="p-5 sm:p-6 border border-slate-200 dark:border-slate-800 rounded-2xl space-y-5 bg-white dark:bg-slate-900 shadow-sm">
      <div className="flex items-center gap-3">
        <span className="aid-icon-tile"><Truck aria-hidden="true" size={22} /></span>
        <h3 id="support-delivery-heading" className="font-bold text-slate-800 dark:text-slate-100">Support delivery progress</h3>
      </div>
      <dl className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950/40 border border-slate-200 dark:border-slate-800">
          <dt className="flex items-center gap-2 text-xs font-semibold text-slate-600 dark:text-slate-300"><Wallet aria-hidden="true" size={16} /> Funding status</dt>
          <dd className="mt-2 font-semibold capitalize">{(request.campaign_status || "unpublished").replaceAll("_", " ")}</dd>
        </div>
        <div className="p-4 rounded-xl bg-teal-50 dark:bg-teal-950/30 border border-teal-200 dark:border-teal-900">
          <dt className="flex items-center gap-2 text-xs font-semibold text-slate-600 dark:text-slate-300"><Truck aria-hidden="true" size={16} /> Delivery status</dt>
          <dd className="mt-2 font-semibold capitalize">{(
            progress?.fulfillment_status || request.fulfillment_status || "historical_unknown"
          ).replaceAll("_", " ")}</dd>
        </div>
      </dl>
      <div className="flex items-start gap-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
        <Info aria-hidden="true" size={16} className="shrink-0 mt-1" />
        <p>Funding and a recorded external payment do not themselves confirm delivery or bank settlement.</p>
      </div>
      {(progress?.fulfillment_note || request.fulfillment_note) && (
        <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-700">
          <p className="text-xs font-semibold text-slate-600 dark:text-slate-300">Latest delivery update</p>
          <p className="mt-2 text-sm whitespace-pre-wrap wrap-break-word">{progress?.fulfillment_note || request.fulfillment_note}</p>
        </div>
      )}
      {error && (
        <p role="alert" className="text-red-700 dark:text-red-300">
          {error}
        </p>
      )}
      {saved && <p role="status">{saved}</p>}
      {!!progress?.payments?.length && (
        <ul aria-label="Recorded provider payments" className="divide-y divide-slate-200 dark:divide-slate-700">
          {progress.payments?.map((p, index) => (
            <li key={index} className="py-3 text-sm leading-relaxed">
              ₦{formatMoney(p.amount)} ·{" "}
              {p.status === "pending" ? "awaiting payment evidence" : p.status}{" "}
              · {p.purpose}
            </li>
          ))}
        </ul>
      )}
      {user.role === "student" && request.application_status === "approved" && (
        <Link
          className="aid-secondary-link"
          to={`/enquiries?type=support_delivery&related=${request.request_id}`}
        >
          <MessageSquare aria-hidden="true" size={16} /> Ask About My Support
        </Link>
      )}
      {user.role === "admin" &&
        user.is_super_admin &&
        request.application_status === "approved" && (
          <form
            className="space-y-3"
            onSubmit={async (event) => {
              event.preventDefault();
              setBusy(true);
              setError("");
              try {
                const result = await api.put(
                  `/admin/requests/${request.request_id}/fulfillment`,
                  { status, note },
                );
                setProgress(result);
                setSaved(
                  "Authorized delivery update recorded and student notified.",
                );
              } catch (e) {
                setError(e.message);
              } finally {
                setBusy(false);
              }
            }}
          >
            <label className="block" htmlFor="delivery-status">
              Delivery status
              <select
                id="delivery-status"
                value={status}
                onChange={(e) => setStatus(e.target.value)}
                className="block p-3 border rounded-xl w-full bg-white dark:bg-slate-950"
              >
                <option value="in_progress">
                  In progress: not yet confirmed delivered
                </option>
                <option value="fulfilled">Confirmed delivered</option>
              </select>
            </label>
            <label htmlFor="delivery-note" className="block">
              Recorded delivery confirmation or progress note (shared with the
              student; no bank details)
              <textarea
                id="delivery-note"
                required
                minLength={20}
                maxLength={1000}
                value={note}
                onChange={(e) => setNote(e.target.value)}
                className="block p-3 border rounded-xl w-full bg-white dark:bg-slate-950"
              />
            </label>
            <button
              disabled={busy}
              className="p-3 rounded-xl bg-blue-600 text-white"
            >
              Record authorized delivery update
            </button>
          </form>
        )}
    </section>
  );
}
