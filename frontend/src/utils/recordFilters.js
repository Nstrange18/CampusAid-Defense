import { cents } from './money.js';

export const recordsQuery = values => new URLSearchParams(Object.entries(values).filter(([,value]) => value !== '' && value !== null && value !== undefined)).toString();

// Read only the known safe monetary projection of a saved calculated snapshot.
// Legacy narrative report notes keep their separate, explicitly manual UI.
export function snapshotTotals(description) {
  try {
    const snapshot = JSON.parse(description);
    if (snapshot.schema_version !== 1) return null;
    const fields = ['verified','pending','rejected','recorded_disbursed','reserved','remaining_verified','available_verified'];
    return Object.fromEntries(fields.map(key => {
      const value = snapshot.totals[key];
      if (typeof value !== "string" && typeof value !== "number") throw new Error("Missing monetary field");
      cents(value);
      return [key, String(value)];
    }));
  } catch { return null; }
}
