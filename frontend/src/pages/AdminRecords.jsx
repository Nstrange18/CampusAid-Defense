import React, { useEffect, useState } from "react";
import { ContentSkeleton } from "../components/Loading";
import { api } from "../api";
import { formatMoney } from "../utils/money";
import { recordsQuery as queryString } from "../utils/recordFilters";

const inputClass =
  "w-full border border-slate-300 dark:border-slate-700 rounded-xl bg-white dark:bg-slate-950 p-2.5 text-sm";

export const AdminRecords = ({ onReportSaved }) => {
  const [summary, setSummary] = useState(null);
  const [financialFilters, setFinancialFilters] = useState({
    campaign_id: "",
    start: "",
    end: "",
  });
  const [filters, setFilters] = useState({
    kind: "applications",
    q: "",
    state: "",
    start: "",
    end: "",
    faculty: "",
    department: "",
  });
  const [archive, setArchive] = useState(null);
  const [history, setHistory] = useState(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  const run = async (work) => {
    setError("");
    setStatus("");
    setBusy(true);
    try {
      await work();
    } catch (failure) {
      setError(failure.message || "Unable to load records");
    } finally {
      setBusy(false);
    }
  };
  const loadSummary = () =>
    run(async () =>
      setSummary(
        await api.get(
          "/admin/records/financial-summary?" + queryString(financialFilters),
        ),
      ),
    );
  const loadArchive = (offset = 0) =>
    run(async () => {
      setHistory(null);
      setArchive(
        await api.get(
          "/admin/records/archive?" +
            queryString({ ...filters, offset, limit: 50 }),
        ),
      );
    });
  useEffect(() => {
    let active = true;
    api
      .get("/admin/records/financial-summary")
      .then((result) => {
        if (active) setSummary(result);
      })
      .catch((failure) => {
        if (active)
          setError(failure.message || "Unable to load financial records");
      })
      .finally(() => {
        if (active) setBusy(false);
      });
    return () => {
      active = false;
    };
  }, []);
  const exportCsv = () =>
    run(async () => {
      const blob = await api.download(
        "/admin/records/financial-summary.csv?" + queryString(financialFilters),
      );
      const url = URL.createObjectURL(blob),
        link = document.createElement("a");
      link.href = url;
      link.download = "campusaid-recorded-finances.csv";
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
      setStatus(
        "Financial CSV prepared; check your browser downloads. It excludes names, matric numbers, banking details, medical evidence and private notes.",
      );
    });
  const exportExcel = () =>
    run(async () => {
      const blob = await api.download(
        "/admin/records/financial-summary.xlsx?" +
          queryString(financialFilters),
      );
      const url = URL.createObjectURL(blob),
        link = document.createElement("a");
      link.href = url;
      link.download = "campusaid-recorded-finances.xlsx";
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
      setStatus("Excel workbook prepared, Check your browser downloads.");
    });
  const field = (name, label, group, setter, type = "text") => (
    <label
      key={name}
      className="block text-sm space-y-1"
      htmlFor={`${group}-${name}`}
    >
      <span>{label}</span>
      <input
        id={`${group}-${name}`}
        className={inputClass}
        type={type}
        value={(group === "finance" ? financialFilters : filters)[name]}
        onChange={(event) =>
          setter((previous) => ({ ...previous, [name]: event.target.value }))
        }
        maxLength={150}
      />
    </label>
  );
  const buttonClass =
    "rounded-xl bg-blue-600 text-white px-4 py-2.5 text-sm font-semibold disabled:opacity-50";

  return (
    <section aria-labelledby="records-title" className="space-y-6">
      <h3 id="records-title" className="text-xl font-bold">
        Calculated Reports and Secure Archive
      </h3>
      <p className="text-sm text-slate-600 dark:text-slate-300">
        Internal coordination across recorded faculties and departments. This
        does not connect to external university systems.
      </p>
      {error && (
        <p
          role="alert"
          className="shadow-xs shadow-transparent bg-green-950 rounded-xl p-3 text-red-700 dark:text-red-300"
        >
          {error}
        </p>
      )}
      {status && (
        <p
          role="status"
          className="shadow-xs shadow-transparent bg-green-700 rounded-xl p-3 text-white dark:text-white"
        >
          {status}
        </p>
      )}
      {busy && <ContentSkeleton variant="table" message="Loading records" />}

      <div className="border border-slate-200 dark:border-slate-700 rounded-2xl p-4 sm:p-6 space-y-4">
        <h4 className="font-bold">Recorded financial activity</h4>
        <form
          onSubmit={(event) => {
            event.preventDefault();
            loadSummary();
          }}
          className="grid sm:grid-cols-3 gap-3"
        >
          {field(
            "campaign_id",
            "Campaign ID (optional)",
            "finance",
            setFinancialFilters,
            "number",
          )}
          {field(
            "start",
            "From date (UTC)",
            "finance",
            setFinancialFilters,
            "date",
          )}
          {field(
            "end",
            "Through date (UTC)",
            "finance",
            setFinancialFilters,
            "date",
          )}
          <div className="sm:col-span-3 flex flex-wrap gap-2">
            <button className={buttonClass} disabled={busy}>
              Calculate summary
            </button>
            <button
              type="button"
              className={buttonClass}
              onClick={exportCsv}
              disabled={busy}
            >
              Export financial CSV
            </button>
            <button
              type="button"
              className={buttonClass}
              onClick={exportExcel}
              disabled={busy}
            >
              Export Excel
            </button>
            <button
              type="button"
              className={buttonClass}
              disabled={busy}
              onClick={() =>
                run(async () => {
                  const result = await api.post(
                    "/admin/records/financial-reports?" +
                      queryString(financialFilters),
                    {},
                  );
                  setStatus(
                    `Calculated snapshot saved as report #${result.report_id}.`,
                  );
                  await onReportSaved?.();
                })
              }
            >
              Save calculated snapshot
            </button>
          </div>
        </form>
        {summary && (
          <>
            <p className="text-sm text-slate-600 dark:text-slate-300">
              {summary.notice} Calculated: {summary.calculated_at} UTC.
            </p>
            <dl className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {Object.entries(summary.totals).map(([key, value]) => (
                <div
                  key={key}
                  className="rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm p-3 min-w-0"
                >
                  <dt className="capitalize text-sm">
                    {key === "remaining_verified"
                      ? "Verified Funds Remaining"
                      : key.replaceAll("_", " ")}
                  </dt>
                  <dd className="font-bold text-lg wrap-break-word">
                    ₦{formatMoney(value)}
                  </dd>
                </div>
              ))}
            </dl>
            <h5 className="font-semibold">Per-campaign totals</h5>
            <div
              className="overflow-x-auto"
              tabIndex={0}
              role="region"
              aria-label="Campaign financial totals"
            >
              <table className="w-full text-sm text-left">
                <caption className="sr-only">
                  Recorded campaign finances
                </caption>
                <thead>
                  <tr>
                    {[
                      "Campaign ID",
                      "State",
                      "Verified",
                      "Pending",
                      "Rejected",
                      "Recorded disbursed",
                      "Remaining verified",
                    ].map((label) => (
                      <th scope="col" className="p-2" key={label}>
                        {label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {summary.campaigns.map((row) => (
                    <tr key={row.request_id} className="border-t">
                      <td className="p-2">{row.request_id}</td>
                      <td className="p-2">
                        {row.campaign_status}
                        {row.reconciliation_required &&
                          ": reconciliation required"}
                      </td>
                      {[
                        "verified",
                        "pending",
                        "rejected",
                        "recorded_disbursed",
                        "remaining_verified",
                      ].map((key) => (
                        <td className="p-2 whitespace-nowrap" key={key}>
                          ₦{formatMoney(row[key])}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <details>
              <summary className="cursor-pointer font-semibold">
                Financial transaction trail ({summary.transactions.length})
              </summary>
              <p className="text-sm">
                First 100 records displayed; CSV includes the complete filtered
                trail. IDs link to authorized source records through the
                archive.
              </p>
              <ul className="space-y-2 mt-3">
                {summary.transactions.slice(0, 100).map((row) => (
                  <li
                    key={`${row.kind}-${row.record_id}`}
                    className="border rounded-xl p-3 text-sm"
                  >
                    {row.kind} #{row.record_id}; campaign #{row.request_id};{" "}
                    {row.status}; ₦{formatMoney(row.amount)}; {row.recorded_at}{" "}
                    UTC
                  </li>
                ))}
              </ul>
            </details>
          </>
        )}
      </div>

      <div className="border border-slate-200 dark:border-slate-700 rounded-2xl p-4 sm:p-6 space-y-4">
        <h4 className="font-bold">
          Authorized archive and faculty coordination
        </h4>
        <form
          onSubmit={(event) => {
            event.preventDefault();
            loadArchive();
          }}
          className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3"
        >
          <label htmlFor="archive-kind" className="text-sm space-y-1">
            <span>Record type</span>
            <select
              id="archive-kind"
              value={filters.kind}
              className={inputClass}
              onChange={(event) =>
                setFilters((previous) => ({
                  ...previous,
                  kind: event.target.value,
                }))
              }
            >
              {[
                "students",
                "applications",
                "campaigns",
                "donations",
                "verification",
                "disbursements",
                "reports",
              ].map((kind) => (
                <option key={kind}>{kind}</option>
              ))}
            </select>
          </label>
          {field(
            "q",
            "Search ID, title, matric number or payment reference",
            "archive",
            setFilters,
          )}
          {field(
            "state",
            "Exact status / report type (optional)",
            "archive",
            setFilters,
          )}
          {field("faculty", "Exact faculty (optional)", "archive", setFilters)}
          {field(
            "department",
            "Exact department (optional)",
            "archive",
            setFilters,
          )}
          {field(
            "start",
            "From record date (UTC)",
            "archive",
            setFilters,
            "date",
          )}
          {field(
            "end",
            "Through record date (UTC)",
            "archive",
            setFilters,
            "date",
          )}
          <button className={buttonClass} disabled={busy}>
            Search archive
          </button>
        </form>
        <p className="text-sm text-slate-600 dark:text-slate-300">
          Matriculation search is administrator-only. Results omit medical
          statements, bank details and evidence URLs. Student profiles have no
          submission date; stored reports have no faculty/department
          attribution.
        </p>
        {archive && (
          <>
            <p role="status">
              {archive.total} matching {archive.kind} records.
            </p>
            <ul className="grid md:grid-cols-2 gap-3">
              {archive.items.map((row) => (
                <li
                  key={row.id}
                  className="border rounded-xl p-3 space-y-2 text-sm min-w-0"
                >
                  <dl>
                    {Object.entries(row).map(([key, value]) => (
                      <div key={key} className="wrap-break-word">
                        <dt className="inline font-semibold">
                          {key.replaceAll("_", " ")}:{" "}
                        </dt>
                        <dd className="inline">
                          {String(value ?? "Not provided")}
                        </dd>
                      </div>
                    ))}
                  </dl>
                  {row.student_id && (
                    <button
                      type="button"
                      className={buttonClass}
                      disabled={busy}
                      onClick={() =>
                        run(async () =>
                          setHistory(
                            await api.get(
                              `/admin/records/coordination/${row.student_id}`,
                            ),
                          ),
                        )
                      }
                    >
                      Review student assistance history
                    </button>
                  )}
                </li>
              ))}
            </ul>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                disabled={busy || archive.offset === 0}
                className={buttonClass}
                onClick={() => loadArchive(Math.max(0, archive.offset - 50))}
              >
                Previous records
              </button>
              <button
                type="button"
                disabled={
                  busy || archive.offset + archive.limit >= archive.total
                }
                className={buttonClass}
                onClick={() => loadArchive(archive.offset + 50)}
              >
                Next records
              </button>
            </div>
          </>
        )}
        {history && (
          <section
            aria-label="Previous assistance"
            className="space-y-3 border-t pt-3"
          >
            <h5 className="font-bold">
              Student #{history.student_id}: {history.faculty} /{" "}
              {history.department}
            </h5>
            <p className="text-sm">{history.policy}</p>
            {history.requests.map((row) => (
              <p key={row.request_id} className="text-sm border rounded-xl p-3">
                Request #{row.request_id}; {row.application_status}/
                {row.campaign_status};{" "}
                {row.requested_support_type || row.purpose}; verified ₦
                {formatMoney(row.verified)}; recorded disbursed ₦
                {formatMoney(row.recorded_disbursed)}
              </p>
            ))}
          </section>
        )}
      </div>
    </section>
  );
};
