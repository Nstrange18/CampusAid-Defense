import React, { useId, useRef } from 'react';

export const LogoutButton = ({ onConfirm, children, className }) => {
  const dialog = useRef(null);
  const cancelButton = useRef(null);
  const titleId = useId();
  const descriptionId = useId();

  return (
    <>
      <button type="button" className={className} onClick={() => {
        dialog.current.showModal();
        cancelButton.current.focus();
      }}>
        {children}
      </button>
      <dialog
        ref={dialog}
        role="alertdialog"
        aria-labelledby={titleId}
        aria-describedby={descriptionId}
        className="m-auto w-[calc(100%_-_2rem)] max-w-sm rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 text-slate-900 dark:text-slate-100 shadow-xl backdrop:bg-slate-950/60 open:animate-fade-in"
        onClick={(event) => {
          if (event.target === event.currentTarget) dialog.current.close();
        }}
      >
        <div>
          <h2 id={titleId} className="text-lg font-bold">Log out of CampusAid?</h2>
          <p id={descriptionId} className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            You’ll need to sign in again to access your account. Any unsaved changes may be lost.
          </p>
          <div className="mt-6 flex justify-end gap-3">
            <button ref={cancelButton} type="button" onClick={() => dialog.current.close()} className="rounded-xl border border-slate-300 dark:border-slate-600 px-4 py-2 text-sm font-semibold hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors">
              Cancel
            </button>
            <button type="button" onClick={() => {
              dialog.current.close();
              onConfirm();
            }} className="rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 transition-colors">
              Log out
            </button>
          </div>
        </div>
      </dialog>
    </>
  );
};
