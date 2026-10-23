// Keep creation and file upload explicitly separate, with a reusable saved record.
export async function saveThenUpload({ saved, create, findExisting, onSaved, upload }) {
  let record = saved;
  if (!record) {
    try { record = await create(); }
    catch (error) {
      record = findExisting ? await findExisting().catch(() => null) : null;
      if (!record) throw error;
    }
    onSaved(record);
  }
  try { if (upload) await upload(record); }
  catch (error) {
    const failure = new Error(`Record saved. Evidence upload failed: ${error.message}. Retry the upload for this saved record; do not record the payment again.`);
    failure.savedRecord = record;
    throw failure;
  }
  return record;
}
