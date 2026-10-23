import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import { useAuth } from '../context/AuthContext';
import { formatMoney } from '../utils/money';

export function SupportDelivery({ request }) {
  const { user }=useAuth();
  const [progress,setProgress]=useState(null),[status,setStatus]=useState('in_progress'),[note,setNote]=useState(''),[error,setError]=useState(''),[saved,setSaved]=useState(''),[busy,setBusy]=useState(false);
  useEffect(()=>{if(user.role==='student')api.get(`/students/requests/${request.request_id}/delivery`).then(setProgress).catch(e=>setError(e.message));},[request.request_id,user.role]);
  return <section className="p-5 border rounded-2xl space-y-3 bg-white dark:bg-slate-900"><h3 className="font-bold">Support delivery progress</h3><p>Funding: {request.campaign_status}. Delivery: {(progress?.fulfillment_status||request.fulfillment_status||'historical_unknown').replaceAll('_',' ')}.</p><p>Funding and a recorded external payment do not themselves confirm delivery or bank settlement.</p><p>{progress?.fulfillment_note||request.fulfillment_note}</p>
    {error&&<p role="alert" className="text-red-700 dark:text-red-300">{error}</p>}{saved&&<p role="status">{saved}</p>}
    {progress&&<ul>{progress.payments?.map((p,index)=><li key={index} className="py-2 border-b">₦{formatMoney(p.amount)} · {p.status==='pending'?'awaiting payment evidence':p.status} · {p.purpose}</li>)}</ul>}
    {user.role==='student'&&request.application_status==='approved'&&<Link className="underline" to={`/enquiries?type=support_delivery&related=${request.request_id}`}>Ask About My Support</Link>}
    {user.role==='admin'&&user.is_super_admin&&request.application_status==='approved'&&<form className="space-y-3" onSubmit={async event=>{event.preventDefault();setBusy(true);setError('');try{const result=await api.put(`/admin/requests/${request.request_id}/fulfillment`,{status,note});setProgress(result);setSaved('Authorized delivery update recorded and student notified.');}catch(e){setError(e.message);}finally{setBusy(false);}}}><label className="block" htmlFor="delivery-status">Delivery status<select id="delivery-status" value={status} onChange={e=>setStatus(e.target.value)} className="block p-3 border rounded-xl w-full bg-white dark:bg-slate-950"><option value="in_progress">In progress — not yet confirmed delivered</option><option value="fulfilled">Confirmed delivered</option></select></label><label htmlFor="delivery-note" className="block">Recorded delivery confirmation or progress note (shared with the student; no bank details)<textarea id="delivery-note" required minLength={20} maxLength={1000} value={note} onChange={e=>setNote(e.target.value)} className="block p-3 border rounded-xl w-full bg-white dark:bg-slate-950"/></label><button disabled={busy} className="p-3 rounded-xl bg-blue-600 text-white">Record authorized delivery update</button></form>}
  </section>;
}
