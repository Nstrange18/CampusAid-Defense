import { useRef } from 'react';
export function PrivateUpload({ id, selectedFile, onChange, ...props }) {
  const input = useRef(null);
  return <div className="space-y-2 rounded-xl border border-dashed border-teal-600/50 bg-teal-50 p-4 dark:bg-teal-950 dark:border-teal-500">
    <input {...props} ref={input} id={id} type="file" onChange={onChange} className="w-full min-w-0 text-sm file:mr-3 file:rounded-lg file:border-0 file:bg-teal-700 file:px-4 file:py-2 file:text-white focus-visible:outline-2 focus-visible:outline-teal-600" />
    <p className="text-xs text-teal-900 dark:text-teal-100">PDF, PNG or JPEG · maximum 5 MB. Private evidence only.</p>
    {selectedFile && <div className="flex flex-wrap items-center gap-3 text-sm"><span className="min-w-0 break-all">Selected: {selectedFile.name}</span><button type="button" className="underline font-semibold" onClick={()=>{input.current.value='';onChange({target:{files:[]}});}}>Remove selected file</button><span className="text-xs">Choose another file to replace it before uploading.</span></div>}
  </div>;
}
